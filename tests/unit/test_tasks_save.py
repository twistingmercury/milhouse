import os
import random
from pathlib import Path

import pytest
from helpers import block_saving

from milhouse import tasks
from milhouse.errors import TaskFileError, quote
from milhouse.tasks import (
    COMPLETED,
    FAILED,
    PENDING,
    Action,
    Shared,
    Task,
    TaskList,
)

SHARED = Shared(prompt="shared")
PROMPT = 'Line one: with "quotes" and a colon\n\n  indented line\nhéllo — done\n'


def _saved(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _one_task_list() -> TaskList:
    return TaskList(shared=SHARED, tasks=[Task(id=1, name="a", prompt="p")])


@pytest.mark.parametrize(
    ("want", "existing"),
    [
        pytest.param(
            TaskList(
                shared=SHARED,
                tasks=[
                    Task(
                        id=1,
                        name="First",
                        prompt="p",
                        state=FAILED,
                        error="exit status 1",
                    )
                ],
            ),
            None,
            id="error text",
        ),
        pytest.param(
            TaskList(
                shared=SHARED,
                tasks=[
                    Task(
                        id=3,
                        name="Third",
                        prompt="Do the third thing.\nAcross\nmultiple lines.\n",
                        state=FAILED,
                    ),
                    Task(id=1, name="First", prompt="Do the first thing."),
                    Task(id=2, name="Second", prompt="Do the second.", state=COMPLETED),
                ],
            ),
            None,
            id="ids, multi-line prompts, states, and file order",
        ),
        pytest.param(
            TaskList(
                shared=SHARED,
                tasks=[Task(id=1, name="Only", prompt="p", state=COMPLETED)],
            ),
            "stale contents",
            id="over an existing file",
        ),
        pytest.param(
            TaskList(
                shared=Shared(
                    prompt="shared",
                    after_task=[
                        Action(command="go test ./..."),
                        Action(command='echo one\necho "two"\n'),
                    ],
                ),
                tasks=[Task(id=1, name="First", prompt="p")],
            ),
            None,
            id="actions",
        ),
        pytest.param(
            TaskList(
                shared=Shared(prompt='Line one.\n\nLine two: with "quotes"'),
                tasks=[Task(id=1, name="First", prompt="p")],
            ),
            None,
            id="multi-line shared prompt",
        ),
        pytest.param(
            TaskList(
                shared=SHARED,
                tasks=[
                    Task(
                        id=1,
                        name="First",
                        prompt="p",
                        actions=[
                            Action(command="uv run pytest", timeout="15m"),
                            Action(command="markdownlint README.md"),
                        ],
                    ),
                    Task(id=2, name="Second", prompt="q"),
                ],
            ),
            None,
            id="a task's own actions survive the save",
        ),
    ],
)
def test_save_tasks_round_trip(
    tmp_path: Path, want: TaskList, existing: str | None
) -> None:
    path = tmp_path / "tasks.yaml"
    if existing is not None:
        path.write_text(existing, encoding="utf-8")

    tasks.save_tasks(str(path), want)

    assert sorted(tmp_path.iterdir()) == [path], "no temporary file is left"
    assert tasks.parse_tasks(_saved(path)) == want


def test_save_tasks_writes_actions_between_prompt_and_state_and_omits_an_empty_list(
    tmp_path: Path,
) -> None:
    path = tmp_path / "tasks.yaml"
    task_list = TaskList(
        shared=Shared(prompt="p"),
        tasks=[
            Task(
                id=1, name="With", prompt="a", actions=[Action(command="uv run pytest")]
            ),
            Task(id=2, name="Without", prompt="b", actions=[]),
        ],
    )

    tasks.save_tasks(str(path), task_list)

    text = path.read_text(encoding="utf-8")
    assert (
        "    prompt: a\n    actions:\n      - action: uv run pytest\n    state: pending\n"
        in text
    )
    assert text.count("actions:") == 1


def test_save_tasks_is_readable_by_the_owner_only(tmp_path: Path) -> None:
    # The file can hold prompts and commands. A save replaces the file, so an
    # old file's looser mode must not carry over.
    path = tmp_path / "tasks.yaml"
    path.write_text("old\n", encoding="utf-8")
    path.chmod(0o644)

    tasks.save_tasks(
        str(path), TaskList(shared=SHARED, tasks=[Task(id=1, name="a", prompt="p")])
    )

    assert path.stat().st_mode & 0o777 == 0o600


def test_save_tasks_path_is_directory(tmp_path: Path) -> None:
    target = tmp_path / "tasks.yaml"
    target.mkdir(mode=0o700)

    with pytest.raises(TaskFileError) as excinfo:
        tasks.save_tasks(
            str(target),
            TaskList(shared=SHARED, tasks=[Task(id=1, name="a", prompt="p")]),
        )

    assert isinstance(excinfo.value.__cause__, OSError)
    assert quote(str(target)) in str(excinfo.value)
    assert target.is_dir()
    assert sorted(tmp_path.iterdir()) == [target], "no temporary file is left"


def test_save_tasks_failed_save_leaves_existing_file_untouched(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The file itself stays writable; only the final replace fails. A save that
    # wrote to the target directly would never replace, so it would succeed and
    # change the contents: this passes only when the write goes to a sibling
    # file first.
    path = tmp_path / "tasks.yaml"
    original = TaskList(shared=SHARED, tasks=[Task(id=1, name="Original", prompt="p")])
    tasks.save_tasks(str(path), original)
    before = path.read_bytes()
    block_saving(monkeypatch)

    changed = TaskList(
        shared=SHARED,
        tasks=[Task(id=1, name="Changed", prompt="p", state=FAILED, error="boom")],
    )
    with pytest.raises(TaskFileError) as excinfo:
        tasks.save_tasks(str(path), changed)

    assert quote(str(path)) in str(excinfo.value)
    assert "failed to save tasks to" in str(excinfo.value)
    assert path.read_bytes() == before


def test_save_tasks_failed_save_leaves_no_temporary_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The temporary name is unique, so a leftover would never be reused: it
    # would stay as litter beside the user's file.
    path = tmp_path / "tasks.yaml"
    path.write_text("old\n", encoding="utf-8")
    block_saving(monkeypatch)

    with pytest.raises(TaskFileError):
        tasks.save_tasks(str(path), _one_task_list())

    assert sorted(tmp_path.iterdir()) == [path]


def test_save_tasks_removes_its_temporary_file_when_the_failure_is_not_an_oserror(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "tasks.yaml"

    def explode(src: object, dst: object) -> None:
        raise RuntimeError("not an OSError")

    monkeypatch.setattr(os, "replace", explode)

    with pytest.raises(RuntimeError):
        tasks.save_tasks(str(path), _one_task_list())

    assert list(tmp_path.iterdir()) == []


def test_save_tasks_cannot_make_its_temporary_file(tmp_path: Path) -> None:
    missing = tmp_path / "nowhere" / "tasks.yaml"

    with pytest.raises(TaskFileError) as excinfo:
        tasks.save_tasks(str(missing), _one_task_list())

    assert quote(str(missing)) in str(excinfo.value)
    assert isinstance(excinfo.value.__cause__, OSError)


def test_save_tasks_keeps_a_users_own_tmp_file_after_a_save(tmp_path: Path) -> None:
    path = tmp_path / "tasks.yaml"
    users = tmp_path / "tasks.yaml.tmp"
    users.write_bytes(b"precious\n")

    tasks.save_tasks(str(path), _one_task_list())

    assert users.read_bytes() == b"precious\n"
    assert sorted(tmp_path.iterdir()) == [path, users], "no temporary file is left"


def test_save_tasks_keeps_a_users_own_tmp_file_after_a_failed_save(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "tasks.yaml"
    path.write_text("old\n", encoding="utf-8")
    users = tmp_path / "tasks.yaml.tmp"
    users.write_bytes(b"precious\n")
    block_saving(monkeypatch)

    with pytest.raises(TaskFileError):
        tasks.save_tasks(str(path), _one_task_list())

    assert users.read_bytes() == b"precious\n"
    assert sorted(tmp_path.iterdir()) == [path, users]


def test_save_tasks_writes_two_space_indent(tmp_path: Path) -> None:
    # People edit the task file by hand between runs, so its layout is part of
    # what a save promises; a round-trip through parse_tasks cannot see
    # indentation.
    path = tmp_path / "tasks.yaml"
    task_list = TaskList(
        shared=Shared(
            prompt="Be careful.",
            after_task=[
                Action(command="go test ./...", timeout="90s"),
                Action(command="echo one"),
            ],
        ),
        tasks=[
            Task(id=1, name="First", prompt="p", state=PENDING),
            Task(id=2, name="Second", prompt="q", state=FAILED, error="boom"),
        ],
    )

    tasks.save_tasks(str(path), task_list)

    saved = _saved(path)
    assert tasks.parse_tasks(saved) == task_list
    assert saved.startswith(
        "shared:\n  prompt: Be careful.\n  after_task:\n"
        "    - action: go test ./...\n      timeout: 90s\n"
    )
    assert "\n    - action: echo one\ntasks:\n  - id: 1\n    name: First\n" in saved
    assert saved.endswith(
        "\n  - id: 2\n    name: Second\n    prompt: q\n    state: failed\n    error: boom\n"
    )


@pytest.mark.parametrize(
    ("text", "present", "absent"),
    [
        pytest.param(
            "shared:\n  prompt: shared\ntasks:\n  - id: 1\n    name: First\n    prompt: do it\n    state: pending\n",
            "tasks:",
            "actions",
            id="absent",
        ),
        pytest.param(
            "shared:\n  prompt: shared\n  after_task: []\ntasks:\n  - id: 1\n    name: First\n    prompt: do it\n    state: pending\n",
            "  after_task: []\n",
            "error:",
            id="empty",
        ),
    ],
)
def test_save_tasks_keeps_actions_absent_empty_or_set(
    tmp_path: Path, text: str, present: str, absent: str
) -> None:
    path = tmp_path / "tasks.yaml"
    task_list = tasks.parse_tasks(text)

    tasks.save_tasks(str(path), task_list)

    saved = _saved(path)
    assert tasks.parse_tasks(saved) == task_list
    assert present in saved
    assert absent not in saved


@pytest.mark.parametrize(
    "prompt",
    [
        pytest.param(PROMPT, id="plain"),
        pytest.param("a\tb\nc\n", id="tab"),
        pytest.param("\tleading tab\nsecond line\n", id="leading tab"),
    ],
)
def test_save_tasks_writes_multi_line_prompt_as_block(
    tmp_path: Path, prompt: str
) -> None:
    path = tmp_path / "tasks.yaml"
    tasks.save_tasks(
        str(path), TaskList(shared=SHARED, tasks=[Task(id=1, name="a", prompt=prompt)])
    )

    saved = _saved(path)
    assert "prompt: |" in saved
    assert "\\n" not in saved
    assert tasks.parse_tasks(saved).tasks[0].prompt == prompt


@pytest.mark.parametrize(
    "name",
    ["yes", "~", "0o17", "12:30", "1e3"],
)
def test_save_tasks_keeps_awkward_names_as_strings(tmp_path: Path, name: str) -> None:
    path = tmp_path / "tasks.yaml"
    tasks.save_tasks(
        str(path), TaskList(shared=SHARED, tasks=[Task(id=1, name=name, prompt="p")])
    )

    assert tasks.parse_tasks(_saved(path)).tasks[0].name == name


def _round_trips(tmp_path: Path, name: str, prompt: str) -> tuple[str, str]:
    path = tmp_path / "tasks.yaml"
    tasks.save_tasks(
        str(path), TaskList(shared=SHARED, tasks=[Task(id=1, name=name, prompt=prompt)])
    )
    got = tasks.parse_tasks(_saved(path)).tasks[0]
    return got.name, got.prompt


@pytest.mark.parametrize("char", ["\x85", "\u2028", "\u2029"])
def test_save_tasks_round_trips_unicode_line_breaks(tmp_path: Path, char: str) -> None:
    # YAML reads these as line breaks and folds them, so they must be escaped.
    # Only the prompt may hold a break: a task name must be a single line.
    text = f"line one\n{char}line two\n"

    assert _round_trips(tmp_path, "name", text) == ("name", text)


def test_save_tasks_round_trips_random_strings(tmp_path: Path) -> None:
    alphabet = list("abcXYZ019  \t\n\n\r:#-'\"\x85é")
    rng = random.Random(0)
    for _ in range(3000):
        text = "".join(rng.choices(alphabet, k=rng.randint(1, 12)))
        if not text.strip():
            continue

        # A name cannot hold a line break, so only the prompt keeps them.
        name = "".join(text.splitlines())
        if not name.strip():
            continue

        assert _round_trips(tmp_path, name, text) == (name, text), repr(text)


@pytest.mark.parametrize(
    ("shared", "want"),
    [
        pytest.param(Shared(prompt="p"), "shared:\n  prompt: p\ntasks:", id="absent"),
        pytest.param(
            Shared(prompt="p", after_task=[], after_run=[]),
            "shared:\n  prompt: p\n  after_task: []\n  after_run: []\ntasks:",
            id="empty",
        ),
        pytest.param(
            Shared(
                prompt="p",
                after_task=[Action("a", "5m")],
                after_run=[Action("b")],
            ),
            "shared:\n  prompt: p\n  after_task:\n    - action: a\n      timeout: 5m\n"
            "  after_run:\n    - action: b\ntasks:",
            id="set, in prompt, after_task, after_run order",
        ),
    ],
)
def test_save_tasks_writes_after_task_and_after_run(
    tmp_path: Path, shared: Shared, want: str
) -> None:
    path = tmp_path / "tasks.yaml"
    task_list = TaskList(shared=shared, tasks=[Task(id=1, name="n", prompt="x")])

    tasks.save_tasks(str(path), task_list)

    assert want in _saved(path)
    assert tasks.parse_tasks(_saved(path)).shared == shared


def test_task_review_true_is_read_and_saved(tmp_path: Path) -> None:
    path = tmp_path / "tasks.yaml"
    task_list = TaskList(
        shared=SHARED, tasks=[Task(id=1, name="a", prompt="p", task_review=True)]
    )

    tasks.save_tasks(str(path), task_list)

    assert "    task_review: true\n" in _saved(path)
    assert tasks.parse_tasks(_saved(path)).tasks[0].task_review is True


def test_max_task_review_rounds_is_read_and_saved(tmp_path: Path) -> None:
    path = tmp_path / "tasks.yaml"
    shared = Shared(prompt="p", max_task_review_rounds=2)
    task_list = TaskList(shared=shared, tasks=[Task(id=1, name="a", prompt="p")])

    tasks.save_tasks(str(path), task_list)

    assert "  max_task_review_rounds: 2\n" in _saved(path)
    assert tasks.parse_tasks(_saved(path)).shared.max_task_review_rounds == 2


def test_a_file_without_the_review_keys_does_not_gain_them(tmp_path: Path) -> None:
    path = tmp_path / "tasks.yaml"

    tasks.save_tasks(str(path), _one_task_list())

    assert "task_review" not in _saved(path)
    assert "max_task_review_rounds" not in _saved(path)
