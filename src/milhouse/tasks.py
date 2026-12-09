"""The task file: parse, validate, save."""

import contextlib
import os
import re
import tempfile
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

import yaml

from milhouse.durations import parse_duration
from milhouse.errors import TaskFileError, quote

PENDING = "pending"
FAILED = "failed"
COMPLETED = "completed"


class RunResult(StrEnum):
    """How a run ended, as the run log and the exit code tell it."""

    COMPLETED = "completed"
    FAILED = "failed"
    RUN_FAILED = "run_failed"
    STOPPED = "stopped"


_STATES = (PENDING, COMPLETED, FAILED)
_DURATION_HINT = "must be a duration string such as 90s or 10m"
_MAX_ID = 32767
_ID_ERROR = f"id: must be a positive integer no greater than {_MAX_ID}"
_ROUNDS_ERROR = "shared.max_task_review_rounds: must be a whole number of at least 1"

_TAG = "tag:yaml.org,2002:"
_STR = _TAG + "str"
_INT = _TAG + "int"
_BOOL = _TAG + "bool"

# Any other tag, explicit or custom, is rejected before anything is read. The
# merge tag is left out on purpose: a `<<` key would otherwise be dropped
# without a word, along with what it merges in.
_ALLOWED_TAGS = frozenset(
    _TAG + name
    for name in ("str", "int", "float", "bool", "null", "map", "seq", "timestamp")
)

# A YAML escape such as "\ud800" produces one, and text holding it cannot be
# written out as UTF-8.
_LONE_SURROGATE = re.compile("[\ud800-\udfff]")

# YAML reads these as line breaks and folds them in every style but a
# double-quoted one, which escapes them.
_UNICODE_BREAKS = frozenset("\x85\u2028\u2029")

# Control characters in a name garble the log; a tab is ordinary spacing.
_CONTROL = re.compile("[\x00-\x08\x0a-\x1f\x7f-\x9f]")


@dataclass
class Action:
    """One command milhouse runs itself, never sent to the session.

    Which list it sits in says when it runs: a task's own `actions` after that
    task's session, `shared.after_task` after every task, `shared.after_run`
    once at the end.
    """

    command: str
    timeout: str = ""


@dataclass(frozen=True)
class Finding:
    """One thing a review found wrong, with the rule it breaks and why.

    It lives here, not beside the findings file's reader, because the run log's
    events carry it and the record package cannot import the engine.
    """

    file: str
    line: int
    rule: str
    why: str


@dataclass
class Task:
    id: int
    name: str
    prompt: str
    state: str = PENDING
    error: str = ""
    actions: list[Action] = field(default_factory=list)
    task_review: bool = False

    def text(self) -> str:
        """The task as it is sent to the session."""
        return f"{self.id}: {self.name}\n\n{self.prompt}".strip()


@dataclass
class Shared:
    """What every task in the file shares: the prompt and the two action lists.

    `after_task` is None when the file has no such key (not decided yet) and a
    list, possibly empty, when it has one (decided), so a save can keep the
    difference. `after_run` has no undecided state: None and [] both mean none,
    and a save still keeps the key as it was written.
    """

    prompt: str
    after_task: list[Action] | None = None
    after_run: list[Action] | None = None
    max_task_review_rounds: int | None = None


# The stand-in task that output from the `after_run` actions is reported under.
# Task ids are positive integers, so id 0 can never be a real task.
RUN_SCOPE = Task(id=0, name="after the run", prompt="")


@dataclass
class TaskList:
    """A whole task file."""

    shared: Shared
    tasks: list[Task]

    def after_task_list(self) -> list[Action]:
        """The file's actions, empty when the key is absent."""
        if self.shared.after_task is None:
            return []

        return self.shared.after_task

    def after_run_list(self) -> list[Action]:
        """The file's after-run actions, empty when the key is absent."""
        if self.shared.after_run is None:
            return []

        return self.shared.after_run

    def actions_for(self, task: Task) -> list[Action]:
        """Every action that runs after the task's session: its own first, then the shared ones."""
        return task.actions + self.after_task_list()

    def own_actions_for(self, task: Task) -> list[Action]:
        """Only the task's own actions, for a task whose shared ones wait until its review is done."""
        return task.actions


def parse_tasks(text: str) -> TaskList:
    """Parse and validate a task file.

    Any invalid element rejects the whole file; errors name the task as
    tasks[<index>] (id <id>) and the field.
    """
    try:
        doc = yaml.compose(text, Loader=yaml.SafeLoader)
    except yaml.YAMLError as exc:
        raise TaskFileError(f"failed to parse yaml tasks: {exc}") from exc

    if doc is not None:
        _check_tags(doc, set())

    shared_node, seq = _root_nodes(doc)

    # The shared block is checked before the tasks so a file with an error in
    # each reports the same one whatever order its keys are in.
    shared = _check_shared(shared_node)
    tasks: list[Task] = []
    ids: dict[int, int] = {}
    names: dict[str, int] = {}
    for i, el in enumerate(seq.value):
        task = _parse_task(i, el)
        _check_duplicate(ids, names, i, task)
        tasks.append(task)

    return TaskList(shared=shared, tasks=tasks)


def parse_timeout(text: str) -> float:
    """Parse an action timeout into seconds.

    The task file and the --action-timeout flag both use this, so one set of
    rules applies. The error text is the bare problem; callers prefix where
    the value came from.
    """
    try:
        seconds = parse_duration(text)
    except ValueError as exc:
        raise ValueError(_DURATION_HINT) from exc

    if seconds <= 0:
        raise ValueError("must be greater than zero")

    return seconds


def _check_tags(node: yaml.Node, seen: set[int]) -> None:
    """Reject any node carrying a tag outside the allowed set."""
    # An alias is the same node again, and an anchor can point back into itself.
    if id(node) in seen:
        return

    seen.add(id(node))
    if node.tag not in _ALLOWED_TAGS:
        raise TaskFileError(
            f"line {node.start_mark.line + 1}: tag {_short_tag(node.tag)} is not allowed"
        )

    for child in _children(node):
        _check_tags(child, seen)


def _short_tag(tag: str) -> str:
    if tag.startswith(_TAG):
        return "!!" + tag.removeprefix(_TAG)

    return tag


def _children(node: yaml.Node) -> list[yaml.Node]:
    if isinstance(node, yaml.SequenceNode):
        return node.value

    if isinstance(node, yaml.MappingNode):
        return [child for pair in node.value for child in pair]

    return []


def _root_nodes(doc: yaml.Node | None) -> tuple[yaml.Node, yaml.SequenceNode]:
    """Return the shared node and the non-empty sequence under the tasks key.

    Any other root key is an error: a typo or a top-level gates list left over
    from an older file must not be dropped, or a run would have no checks.
    """
    if not isinstance(doc, yaml.MappingNode):
        raise TaskFileError("shared: is required")

    roots: dict[str, yaml.Node] = {}
    for key_node, value in doc.value:
        key = _key_text(key_node)
        _check_root_key(key, roots)
        roots[key] = value

    shared = roots.get("shared")
    if shared is None:
        raise TaskFileError("shared: is required")

    seq = roots.get("tasks")
    if seq is None:
        raise TaskFileError("tasks: is required")

    if not isinstance(seq, yaml.SequenceNode):
        raise TaskFileError("tasks: must be a sequence")

    if not seq.value:
        raise TaskFileError("tasks: must contain at least one task")

    return shared, seq


def _key_text(key_node: yaml.Node) -> str:
    """A key's text; a sequence or mapping used as a key reads as empty."""
    if not isinstance(key_node, yaml.ScalarNode):
        return ""

    return key_node.value


def _check_root_key(key: str, seen: dict[str, yaml.Node]) -> None:
    if key == "gates":
        raise TaskFileError(
            "gates: gates are set under shared now, as shared.after_task; see the README (Migrating from commit modes and gates)"
        )

    if key not in ("shared", "tasks"):
        raise TaskFileError(
            f"{key}: unknown key; a task file has only shared and tasks"
        )

    if key in seen:
        raise TaskFileError(f"{key}: duplicate key")


def _check_shared(node: yaml.Node) -> Shared:
    """Check the shared mapping and build it, with the prompt trimmed."""
    if not isinstance(node, yaml.MappingNode):
        raise TaskFileError("shared: must be a mapping")

    fields = _fields("shared", node)
    _check_shared_keys(fields)
    prompt = _text_node("shared.prompt", fields.get("prompt"), required=True)

    # `after_task: []` stays an empty list, not None, so a save writes the key back.
    return Shared(
        prompt=prompt.strip(),
        after_task=_optional_actions("after_task", fields),
        after_run=_optional_actions("after_run", fields),
        max_task_review_rounds=_max_task_review_rounds(fields),
    )


def _fields(where: str, el: yaml.MappingNode) -> dict[str, yaml.Node]:
    """Map each key of the mapping to its value node, rejecting a repeated key."""
    fields: dict[str, yaml.Node] = {}
    for key_node, value in el.value:
        key = _key_text(key_node)
        if key in fields:
            raise TaskFileError(f"{where}: {key}: duplicate key")

        fields[key] = value

    return fields


def _check_shared_keys(fields: dict[str, yaml.Node]) -> None:
    """Reject a key shared does not have, naming the replacement for `gates`.

    A file with both `gates` and `after_task` is refused too, never half-read.
    """
    if "gates" in fields:
        raise TaskFileError(
            "shared.gates: renamed to shared.after_task; see the README (Migrating from commit modes and gates)"
        )

    for key in fields:
        if key not in (
            "prompt",
            "after_task",
            "after_run",
            "max_task_review_rounds",
        ):
            raise TaskFileError(
                f"shared.{key}: unknown key; "
                "shared has only prompt, after_task, after_run, "
                "and max_task_review_rounds"
            )


def _max_task_review_rounds(fields: dict[str, yaml.Node]) -> int | None:
    """Read the review round cap; None when the key is absent.

    A boolean is a different YAML tag from an integer, so `true` is refused
    here and never read as 1.
    """
    node = fields.get("max_task_review_rounds")
    if node is None:
        return None

    rounds = _int_value(node)
    if rounds is None or rounds < 1:
        raise TaskFileError(_ROUNDS_ERROR)

    return rounds


def _text_node(label: str, node: yaml.Node | None, *, required: bool = False) -> str:
    """Read a string node, naming it by label in errors; "" when it is absent and not required."""
    if node is None and required:
        raise TaskFileError(f"{label}: is required")

    if node is None:
        return ""

    if not _is_string(node):
        raise TaskFileError(f"{label}: must be a string")

    if required and node.value.strip() == "":
        raise TaskFileError(f"{label}: must not be empty or whitespace")

    if _LONE_SURROGATE.search(node.value):
        raise TaskFileError(f"{label}: must not contain a lone surrogate")

    return node.value


def _is_string(node: yaml.Node) -> bool:
    return isinstance(node, yaml.ScalarNode) and node.tag == _STR


def _optional_actions(key: str, fields: dict[str, yaml.Node]) -> list[Action] | None:
    """The actions under shared.<key>, or None when the key is absent."""
    node = fields.get(key)
    if node is None:
        return None

    return _check_actions(f"shared.{key}", node)


def _check_actions(label: str, node: yaml.Node) -> list[Action]:
    """Check an action sequence, named by label in errors, and build its actions.

    One checker serves the shared lists and a task's own list, so every list
    gets the same rules. A malformed action must reject the file: reading only
    what is recognized would drop the rest, and the next save would then erase it.
    """
    if not isinstance(node, yaml.SequenceNode):
        raise TaskFileError(f"{label}: must be a sequence")

    return [_check_action(f"{label}[{j}]", el) for j, el in enumerate(node.value)]


def _check_action(where: str, el: yaml.Node) -> Action:
    """Check one action, allowing only the action and timeout keys.

    A misspelled or invented option is an error instead of an action that
    quietly does less than its author meant. The old `cmd` key is named, so an
    old file is told what to change.
    """
    if not isinstance(el, yaml.MappingNode):
        raise TaskFileError(f"{where}: must be a mapping")

    fields = _fields(where, el)
    for key in fields:
        _check_action_key(where, key)

    command = _text(where, fields, "action", required=True)
    return Action(
        command=command, timeout=_check_action_timeout(where, fields.get("timeout"))
    )


def _check_action_key(where: str, key: str) -> None:
    if key == "cmd":
        raise TaskFileError(
            f"{where}: cmd: renamed to action; see the README (Migrating from commit modes and gates)"
        )

    if key not in ("action", "timeout"):
        raise TaskFileError(
            f"{where}: {key}: unknown key; an action has only action and timeout"
        )


def _text(
    where: str, fields: dict[str, yaml.Node], name: str, *, required: bool = False
) -> str:
    """Read a string field; "" when the key is absent and not required."""
    return _text_node(f"{where}: {name}", fields.get(name), required=required)


def _check_action_timeout(where: str, node: yaml.Node | None) -> str:
    """Check an action's timeout and return its text as written.

    The tag is checked as well as the text because `timeout: 30` is a YAML
    integer, and a bare number has no unit to read. The run parses the text
    again when the action runs.
    """
    if node is None:
        return ""

    if not _is_string(node):
        raise TaskFileError(f"{where}: timeout: {_DURATION_HINT}")

    try:
        parse_timeout(node.value)
    except ValueError as exc:
        raise TaskFileError(f"{where}: timeout: {exc}") from exc

    return node.value


def _parse_task(i: int, el: yaml.Node) -> Task:
    """Check element i of the tasks sequence and build its task.

    The fields are checked in a fixed order, so the first error reported does
    not depend on key order in the file.
    """
    if not isinstance(el, yaml.MappingNode):
        raise TaskFileError(f"tasks[{i}]: must be a mapping")

    fields = _fields(f"tasks[{i}]", el)
    task_id = _task_id(i, fields)
    where = _where(i, task_id)
    name = _task_name(where, fields)
    prompt = _text(where, fields, "prompt", required=True)
    state = _task_state(where, fields)
    error = _text(where, fields, "error")
    _refuse_task_gates(where, fields)
    _refuse_shared_action_keys(where, fields)
    actions = _task_actions(where, fields)
    task_review = _task_review(where, fields)
    _check_task_keys(where, fields)
    return Task(
        id=task_id,
        name=name,
        prompt=prompt,
        state=state or PENDING,
        error=error,
        actions=actions,
        task_review=task_review,
    )


def _task_id(i: int, fields: dict[str, yaml.Node]) -> int:
    """Read the id; only a YAML integer from 1 to 32767 is accepted."""
    node = fields.get("id")
    if node is None:
        raise TaskFileError(f"tasks[{i}]: id: is required")

    task_id = _int_value(node)
    if task_id is None or not 0 < task_id <= _MAX_ID:
        raise TaskFileError(f"tasks[{i}]: {_ID_ERROR}")

    return task_id


def _int_value(node: yaml.Node) -> int | None:
    """Convert an int-tagged scalar as PyYAML's safe constructor does.

    None for any other node, and for text an explicit !!int tag cannot read.
    """
    if not isinstance(node, yaml.ScalarNode) or node.tag != _INT:
        return None

    try:
        return yaml.SafeLoader("").construct_yaml_int(node)
    except (ValueError, IndexError):
        return None


def _where(i: int, task_id: int) -> str:
    return f"tasks[{i}] (id {task_id})"


def _task_name(where: str, fields: dict[str, yaml.Node]) -> str:
    """Read the name; it must be one line with no control characters."""
    name = _text(where, fields, "name", required=True)

    # The name becomes a one-line log field; splitlines
    # knows every Unicode line break, and drops a trailing one, hence the compare.
    if name.splitlines() != [name]:
        raise TaskFileError(f"{where}: name: must be a single line")

    if _CONTROL.search(name):
        raise TaskFileError(f"{where}: name: must not contain control characters")

    return name


def _task_state(where: str, fields: dict[str, yaml.Node]) -> str:
    """Read the state; empty (absent) or one of the known states."""
    state = _text(where, fields, "state")
    if state != "" and state not in _STATES:
        raise TaskFileError(
            f"{where}: state: must be pending, completed, or failed, got {quote(state)}"
        )

    return state


def _refuse_task_gates(where: str, fields: dict[str, yaml.Node]) -> None:
    """Refuse a per-task `gates` key, telling the author where it moved.

    Checked before the unknown-key refusal so an old file is told where the
    key moved, not just that it is unknown.
    """
    if "gates" in fields:
        raise TaskFileError(
            f"{where}: gates: gates are set once for the whole file, "
            "as shared.after_task; see the README (Migrating from commit modes and gates)"
        )


def _refuse_shared_action_keys(where: str, fields: dict[str, yaml.Node]) -> None:
    """Refuse `after_task` and `after_run` on a task; they belong under shared.

    The same plausible mistake as `gates`, so the same early check and its own
    message.
    """
    for key in ("after_task", "after_run"):
        if key in fields:
            raise TaskFileError(
                f"{where}: {key}: not a task key; a task's own actions go under "
                f"actions, and {key} goes under shared"
            )


def _task_actions(where: str, fields: dict[str, yaml.Node]) -> list[Action]:
    """The task's own actions; an absent key and an empty list both mean none."""
    node = fields.get("actions")
    if node is None:
        return []

    return _check_actions(f"{where}: actions", node)


def _task_review(where: str, fields: dict[str, yaml.Node]) -> bool:
    """Read the review opt-in; an absent key means no review."""
    node = fields.get("task_review")
    if node is None:
        return False

    if not isinstance(node, yaml.ScalarNode) or node.tag != _BOOL:
        raise TaskFileError(f"{where}: task_review: must be true or false")

    return yaml.SafeLoader("").construct_yaml_bool(node)


def _check_task_keys(where: str, fields: dict[str, yaml.Node]) -> None:
    """Refuse a key a task does not have.

    A dropped key would run the task without its checks (`action:` typed for
    `actions:`) and the next save would erase the evidence.
    """
    for key in fields:
        if key not in (
            "id",
            "name",
            "prompt",
            "state",
            "error",
            "actions",
            "task_review",
        ):
            raise TaskFileError(
                f"{where}: {key}: unknown key; "
                "a task has only id, name, prompt, state, error, actions, "
                "and task_review"
            )


def _check_duplicate(
    ids: dict[int, int], names: dict[str, int], i: int, task: Task
) -> None:
    """Reject a task whose id or name repeats an earlier one, recording both.

    Names compare ignoring case and surrounding whitespace.
    """
    where = _where(i, task.id)
    if task.id in ids:
        raise TaskFileError(f"{where}: id: duplicates tasks[{ids[task.id]}]")

    ids[task.id] = i
    name = task.name.lower().strip()
    if name in names:
        raise TaskFileError(
            f"{where}: name: duplicates the name of tasks[{names[name]}]"
        )

    names[name] = i


def save_tasks(path: str, task_list: TaskList) -> None:
    """Write the task file as YAML.

    The text goes to a temporary file that is renamed over path, so a failed
    save leaves the original file untouched.
    """
    text = yaml.dump(
        _document(task_list),
        Dumper=_TaskDumper,
        sort_keys=False,
        allow_unicode=True,
        width=float("inf"),
    )
    target = Path(path)
    try:
        _replace_with(target, text)
    except OSError as exc:
        raise TaskFileError(
            f"failed to save tasks to {quote(str(target))}: {exc.strerror}"
        ) from exc


def _replace_with(target: Path, text: str) -> None:
    """Write text beside target and rename it over target.

    The name is unique, so a file of the user's own is never touched. Whatever
    goes wrong, only that temporary file is removed.
    """
    # The task file can hold prompts and commands, so only its owner may read
    # it; mkstemp makes the file 0o600.
    fd, name = tempfile.mkstemp(
        dir=target.parent, prefix=f"{target.name}.", suffix=".tmp"
    )
    tmp = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            file.write(text)

        tmp.replace(target)
    except BaseException:
        with contextlib.suppress(OSError):
            tmp.unlink()

        raise


class _TaskDumper(yaml.SafeDumper):
    """Writes the task file with lists indented under their key and multi-line text as blocks."""

    def increase_indent(self, flow: bool = False, indentless: bool = False) -> None:
        # PyYAML leaves a list under a key unindented; the task file indents it.
        super().increase_indent(flow, False)

    def analyze_scalar(self, scalar: str) -> yaml.emitter.ScalarAnalysis:
        analysis = super().analyze_scalar(scalar)
        # PyYAML counts a tab as a special character that only a double-quoted
        # string may hold, but a block scalar keeps it as it is.
        if "\t" in scalar and not analysis.allow_block:
            analysis.allow_block = (
                super().analyze_scalar(scalar.replace("\t", "x")).allow_block
            )

        return analysis


def _represent_str(dumper: yaml.SafeDumper, value: str) -> yaml.ScalarNode:
    style = None
    if _UNICODE_BREAKS.intersection(value):
        style = '"'
    elif "\n" in value:
        style = "|"

    return dumper.represent_scalar(_STR, value, style=style)


_TaskDumper.add_representer(str, _represent_str)


def _document(task_list: TaskList) -> dict[str, object]:
    """Lay the task list out as it is written: shared above tasks, empty optional keys left out."""
    shared: dict[str, object] = {"prompt": task_list.shared.prompt}
    for key, actions in (
        ("after_task", task_list.shared.after_task),
        ("after_run", task_list.shared.after_run),
    ):
        if actions is not None:
            shared[key] = [_action_entry(action) for action in actions]

    if task_list.shared.max_task_review_rounds is not None:
        shared["max_task_review_rounds"] = task_list.shared.max_task_review_rounds

    return {
        "shared": shared,
        "tasks": [_task_entry(task) for task in task_list.tasks],
    }


def _action_entry(action: Action) -> dict[str, str]:
    entry = {"action": action.command}
    if action.timeout:
        entry["timeout"] = action.timeout

    return entry


def _task_entry(task: Task) -> dict[str, int | str | bool | list[dict[str, str]]]:
    entry: dict[str, int | str | bool | list[dict[str, str]]] = {
        "id": task.id,
        "name": task.name,
        "prompt": task.prompt,
    }
    # Only true is written: false is the same as the key being absent.
    if task.task_review:
        entry["task_review"] = True

    # An empty list is not written: a task's actions have no undecided state
    # to record, unlike the shared lists (ADR-029).
    if task.actions:
        entry["actions"] = [_action_entry(action) for action in task.actions]

    entry["state"] = task.state
    if task.error:
        entry["error"] = task.error

    return entry
