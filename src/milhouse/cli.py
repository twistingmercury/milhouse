"""Command line: flags, startup checks, routing."""

import argparse
import asyncio
import platform
import signal
import sys
from collections.abc import Callable, Coroutine
from functools import partial
from importlib import metadata
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from milhouse.config import (
    Config,
    ReviewSettings,
    SandboxDefault,
    config_dir,
    config_folder_exists,
    create_folder,
    load,
    paths_to_create,
    refresh_placeholder_prompts,
    review_settings,
)
from milhouse.engine.loop import read_tasks
from milhouse.engine.sandbox import bypass_args, sandbox_args, settings_args
from milhouse.engine.stop import Stop
from milhouse.errors import (
    CONFIG_SETUP_MISSING,
    TASK_FILE_WARNINGS,
    MilhouseError,
    RefusedError,
    RunCancelledError,
    TaskFileError,
    UsageError,
)
from milhouse.plain.dryrun import dry_run
from milhouse.plain.start import start
from milhouse.plain.terminal import outliving_its_terminal
from milhouse.review import review
from milhouse.sandboxes import (
    check_can_add_missing,
    find,
    is_shipped_sandbox,
    names_text,
    pending_changes,
    read_text,
    sync_shipped,
)
from milhouse.skillinstall import SkillChange, pending, sync
from milhouse.tasks import parse_timeout
from milhouse.tui.app import run_app
from milhouse.tui.settings import Permissions, RunSettings

_INTERRUPTED = "error: interrupted"
# The config's sandbox default that is not a sandbox name (see milhouse.config).
_YOLO = "yolo"
_YES_ANSWERS = ("y", "yes")
# A closed terminal or a dropped ssh session sends SIGHUP. A task session has its
# own process group, so the hangup never reaches it; milhouse must stop it, or it
# outlives milhouse. A SIGHUP that is already ignored at start (as nohup leaves it) is
# the owner's way to keep a run alive after the terminal closes, so it stays ignored.
_RUN_SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
_REVIEW_SKIPPED = "review skipped: the dry run found problems; fix them and run again"
_GATE_TIMEOUT_RENAMED = "--gate-timeout: renamed to --action-timeout"
_COMMIT_REMOVED = "--commit: removed; a commit is an action now: put it in shared.after_task, see the README (Migrating from commit modes and gates)"


def main(argv: list[str] | None = None) -> int:
    """Run the command and return its exit code."""
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        return _main(parser, args)
    except KeyboardInterrupt:
        # Ctrl-C during the startup checks, before the run handles signals itself.
        print(_INTERRUPTED, file=sys.stderr)
        return Stop().exit_code()


def _parser() -> argparse.ArgumentParser:
    # Abbreviations are off because gralph does not expand a flag prefix.
    parser = argparse.ArgumentParser(
        prog="milhouse", allow_abbrev=False, formatter_class=_BareMetavarFormatter
    )
    parser.add_argument(
        "-v",
        "--version",
        action="store_true",
        help="Show the current version of milhouse",
    )
    parser.add_argument(
        "-d",
        "--dir",
        metavar="",
        default="",
        help="Run folder holding tasks.yaml; required with --plain, --dry-run, or --validate, and the full-screen view asks for it when it is missing",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate the tasks file and report failed tasks without running anything",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Run the dry run, then have Claude review the task file",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="With --dry-run, refuse when the checks find a warning",
    )
    # Hidden: only here to refuse the old name with a message naming the new one.
    parser.add_argument(
        "--gate-timeout", default=None, help=argparse.SUPPRESS, metavar=""
    )
    # None, not "", so an empty value given on purpose can be told apart.
    parser.add_argument(
        "--action-timeout",
        metavar="",
        default=None,
        help="Limit for every action, such as 90s or 10m; overrides each action's own timeout (default: the action's timeout, else 10m)",
    )
    parser.add_argument(
        "--plain",
        action="store_true",
        help="Use plain output instead of the full-screen view",
    )
    parser.add_argument(
        "--reset-failed",
        action="store_true",
        help="Set every failed task back to pending before the run, without asking",
    )
    parser.add_argument(
        "--sandbox-settings",
        metavar="",
        default="",
        help="Path to a Claude Code settings JSON file; sessions run in Claude's sandbox with it. A run needs this, --sandbox, or --yolo",
    )
    parser.add_argument(
        "--sandbox",
        default=None,
        metavar="<name>",
        help="Sandbox sessions with the named file from ~/.local/milhouse/sandboxes/",
    )
    parser.add_argument(
        "--yolo",
        action="store_true",
        help="Run sessions with no sandbox and no permission checks (claude --dangerously-skip-permissions); what they do is on you",
    )
    # Hidden: only here to refuse the old flag with a message naming the replacement.
    parser.add_argument("--commit", default=None, help=argparse.SUPPRESS, metavar="")
    return parser


class _BareMetavarFormatter(argparse.HelpFormatter):
    """Drop the stray space argparse leaves after a flag whose metavar is empty."""

    def _format_action_invocation(self, action: argparse.Action) -> str:
        return super()._format_action_invocation(action).replace(" ,", ",").rstrip()


def _main(parser: argparse.ArgumentParser, args: argparse.Namespace) -> int:
    """Apply the startup checks in gralph's order, then start the dry run or the real run."""
    if args.gate_timeout is not None:
        print(f"error: {_GATE_TIMEOUT_RENAMED}", file=sys.stderr)
        return UsageError.exit_code

    if args.commit is not None:
        print(f"error: {_COMMIT_REMOVED}", file=sys.stderr)
        return UsageError.exit_code

    if args.version:
        print(_version_line())
        print("“Everything's coming up Milhouse!”")
        return 0

    started = _startup_checks(parser, args)
    if isinstance(started, int):
        return started

    return _route(args, started)


def _version_line() -> str:
    """Return the --version line: the version, then the OS and architecture."""
    system = platform.system().lower()
    return f"milhouse version: {metadata.version('milhouse')} {system}/{platform.machine()}"


@dataclass(frozen=True)
class Answer:
    """What the permission flags settle: a settings file, with the sandbox's name when it was picked by name, or the skip choice."""

    sandbox_file: str
    skip: bool
    sandbox_name: str


@dataclass(frozen=True)
class _Startup:
    """What the startup checks resolved for a run that goes on: the tasks file, the permission answer, the session's flags, and the review settings."""

    tasks_file: str
    answer: Answer
    session: list[str]
    review: ReviewSettings | None


def _startup_checks(
    parser: argparse.ArgumentParser, args: argparse.Namespace
) -> _Startup | int:
    """Run the checks before any run; return an exit code to stop with, or what the run needs."""
    # --validate is a dry run that also syncs the skills and reviews, so every
    # check below that decides on a dry run decides the same for it.
    if args.validate:
        args.dry_run = True

    try:
        # Before anything else a real run does, so no later refusal hides the question.
        if not config_folder_exists():
            return _handle_missing_config_folder(args.dry_run)

        _sync_or_report_pending(args)

        tasks_file = resolve_dir(args.dir)
        _note_ignored_folder_sandbox(args.dir)
        config = load(dry_run=args.dry_run)
        # A real run replaces a stale placeholder prompt before it reads the prompts; a dry run writes nothing.
        if not args.dry_run:
            _refresh_prompts(config)

        apply_sandbox_default(args, config.sandbox)
        answer = resolve_permissions(
            args.sandbox_settings, args.yolo, args.sandbox, args.dry_run
        )
        # An explicitly empty value counts as passed, and is bad.
        if args.action_timeout is not None:
            check_action_timeout(args.action_timeout)

        check_reset_flag(args.reset_failed, args.dry_run, args.validate)
        check_strict_flag(args.strict, args.dry_run)
        review = _review_for(config, tasks_file, args.dry_run)
        if wants_tui(args):
            return _open_view(args, tasks_file, answer, review, config)

        if not tasks_file:
            _report_missing_dir(parser)
            return UsageError.exit_code

        session = session_args(answer, args.dry_run)
    except MilhouseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return exc.exit_code

    return _Startup(tasks_file, answer, session, review)


def _review_for(
    config: Config, tasks_file: str, dry_run: bool
) -> ReviewSettings | None:
    """Read the review prompts when a task opts in; no opt-in leaves them unread."""
    if not _any_task_opts_in(tasks_file):
        return None

    # A dry run checks the prompts like a real run, so a bad one shows before the real run; it starts no session, so it drops the settings.
    checked = review_settings(config, dry_run=dry_run)
    if dry_run:
        return None

    return checked


def _any_task_opts_in(tasks_file: str) -> bool:
    """Report whether a task in the file has task_review: true.

    A file that cannot be read or parsed counts as no opt-in, so its own error
    is the one the user sees, from the same place as before.
    """
    if not tasks_file:
        return False

    try:
        task_list = read_tasks(tasks_file)
    except TaskFileError:
        return False

    return any(task.task_review for task in task_list.tasks)


def _handle_missing_config_folder(dry_run: bool) -> int:
    """Offer the setup on a real run at a terminal, and refuse everywhere else.

    A dry run never asks and never writes (requirement 9), and without a
    terminal nobody can answer, so both refuse instead of offering the setup.
    """
    if dry_run or not _terminal_attached():
        raise _setup_missing("run milhouse in a terminal once to create it")

    return _set_up_config()


def _terminal_attached() -> bool:
    """Report whether a person can answer: stdin and stdout are both terminals."""
    return sys.stdin.isatty() and sys.stdout.isatty()


def _setup_missing(advice: str) -> RefusedError:
    """Build the refusal for a config folder that is not set up, ending in what to do about it."""
    return RefusedError(
        CONFIG_SETUP_MISSING,
        f"the config setup is missing ({config_dir()}); {advice}",
    )


def _set_up_config() -> int:
    """Ask before creating the config folder, then stop so the user starts the run themselves.

    Nothing is created without a typed yes. The questions and answers go to
    stdout, so a refusal stays the first thing on stderr.
    """
    print(_setup_notice())
    answer = _read_answer("Create them? [y/N] ")
    if answer.strip().lower() not in _YES_ANSWERS:
        print("Nothing was created.")
        raise _setup_missing("run milhouse again and answer y to create it")

    create_folder()
    print(
        f"The configuration is set up in {config_dir()}. "
        "Run milhouse again to start your run."
    )
    return 0


def _setup_notice() -> str:
    """Say every folder and file setting up the configuration creates, and where."""
    listing = "\n".join(f"  {path}" for path in paths_to_create())
    return f"milhouse needs to set up its configuration before it can run. It will create:\n{listing}"


def _read_answer(prompt: str) -> str:
    """Ask on the terminal and return the reply; the end of input counts as an empty reply.

    The prompt is printed here and input() gets none: without the readline
    module, input() writes its prompt to stderr, and a refusal must be the
    first thing on stderr.
    """
    print(prompt, end="", flush=True)
    try:
        return input()
    except EOFError:
        # End the question's line, so the next message does not follow the prompt on it.
        print()
        return ""


def _sync_or_report_pending(args: argparse.Namespace) -> None:
    """Sync the shipped sandboxes and skills, or only report what a real run would change."""
    # A plain dry run writes nothing (requirement 9): it refuses what the real
    # run's add would refuse, reports what the real run would change, and reads
    # a missing shipped file from the package instead. --validate syncs as a
    # real run does, so the review reads a sandbox file that is up to date and
    # uses the skill that came with this milhouse.
    if args.dry_run and not args.validate:
        check_can_add_missing()
        _report_pending_sandboxes()
        _report_pending_skills()
        return

    _sync_sandboxes()
    _sync_skills()


def _report_pending_sandboxes() -> None:
    """Say which shipped sandbox files a real run would change; a dry run writes nothing (requirement 9)."""
    for change in pending_changes():
        # A symlink at the name is reported as updated, like a differing file.
        reason = f"{change.verb.lower()} on a real run"
        print(f"sandbox: {change.path} ({reason})")


def _report_pending_skills() -> None:
    """Say which skills a real run would change; a dry run writes nothing (requirement 9)."""
    for change in pending():
        print(f"skill: {change.path} ({_pending_reason(change)})")


def _pending_reason(change: SkillChange) -> str:
    """The words a dry run uses for one skill: added, updated, or what it would replace."""
    if change.replaced:
        return f"replaces a {change.replaced} on a real run"

    return f"{change.verb.lower()} on a real run"


def _sync_sandboxes() -> None:
    """Make the shipped sandbox files match the installed milhouse, saying what changed.

    A file that cannot be added is a refusal, raised by sync_shipped, because a
    run cannot pick a sandbox that is not there. A file that cannot be updated is
    only a warning, since the run can still use the file that is there. Warnings
    go to stderr and the Added and Updated lines to stdout; the two streams are
    not ordered against each other, as ADR-037 words it.
    """
    report = sync_shipped()
    for warning in report.warnings:
        print(f"warning: {warning}", file=sys.stderr)

    for change in report.changes:
        print(f"{change.verb} {change.path}")


def _sync_skills() -> None:
    """Make the bundled skills match the installed milhouse, saying what changed.

    A skill that cannot be synced is a warning, never an error: an unwritable
    skills folder must not stop a run. Warnings go to stderr and the Added and
    Updated lines to stdout; the two streams are not ordered against each
    other, as ADR-035 words it.
    """
    report = sync()
    for warning in report.warnings:
        print(f"warning: {warning}", file=sys.stderr)

    for change in report.changes:
        print(f"{change.verb} {change.path}")


def _refresh_prompts(config: Config) -> None:
    """Replace each prompt file that is still a v0.6.x placeholder, saying which."""
    for path in refresh_placeholder_prompts(config):
        print(f"Updated {path}")


def resolve_dir(dir: str) -> str:
    """Turn a run folder into the task file path; no folder gives no path.

    The name is fixed, so the folder is all the command line says.
    """
    if not dir:
        return ""

    path = Path(dir) / "tasks.yaml"
    if not path.exists():
        raise UsageError(f"--dir: no tasks.yaml in {dir}")

    return str(path)


def _note_ignored_folder_sandbox(dir: str) -> None:
    """Tell a user upgrading that the run folder's sandbox.json no longer answers the permission question.

    The file is left alone and the run goes on as if it were absent.
    """
    if not dir:
        return

    path = Path(dir) / "sandbox.json"
    if path.is_file():
        print(f"{path} is no longer read; pick a sandbox with --sandbox <name>")


def apply_sandbox_default(
    args: argparse.Namespace, default: SandboxDefault | None
) -> None:
    """Fill in the permission flag nobody passed from the config's sandbox default.

    It sets the same fields the real flags set, so the dry run, the view, and
    start need no change. A flag wins; with one, or with no default, nothing
    changes. The default applies with or without --dir: no file in the run
    folder can answer the question any more.

    _main runs this at startup, before resolve_permissions.
    """
    if default is None:
        return

    if args.sandbox is not None or args.sandbox_settings or args.yolo:
        return

    if default.name == _YOLO:
        args.yolo = True
        return

    args.sandbox = default.name


def resolve_permissions(
    sandbox_settings: str, skip: bool, name: str | None, dry_run: bool
) -> Answer:
    """Return the permissions the flags choose; --sandbox turns a name into the file it names.

    The conflicts are refused before the name is looked up, so a typo beside
    --yolo is reported as the conflict it is.
    """
    if name is None:
        return Answer(sandbox_settings, skip, "")

    if sandbox_settings or skip:
        raise UsageError("--sandbox cannot be used with --sandbox-settings or --yolo")

    return Answer(str(find(name, dry_run=dry_run)), False, name)


def check_action_timeout(value: str) -> None:
    """Apply the same rules to --action-timeout as to an action's timeout in the file."""
    try:
        parse_timeout(value)
    except ValueError as exc:
        raise UsageError(f"--action-timeout: {exc}") from exc


def check_reset_flag(reset_failed: bool, dry_run: bool, validate: bool) -> None:
    """Refuse --reset-failed with --dry-run or --validate, which must not change the task file."""
    if not (reset_failed and dry_run):
        return

    if validate:
        raise UsageError(
            "--reset-failed cannot be used with --validate"
            " (it changes the task file, which --validate only reads)"
        )

    raise UsageError(
        "--reset-failed cannot be used with --dry-run (a dry run writes nothing)"
    )


def check_strict_flag(strict: bool, dry_run: bool) -> None:
    """Refuse --strict without --dry-run: a real run runs no warning rule."""
    if strict and not dry_run:
        raise UsageError("--strict can only be used with --dry-run")


def wants_tui(args: argparse.Namespace) -> bool:
    """Report whether this run opens the full-screen view: a terminal, no --plain, no dry run."""
    if args.plain or args.dry_run:
        return False

    return _terminal_attached()


def _open_view(
    args: argparse.Namespace,
    tasks_file: str,
    answer: Answer,
    review: ReviewSettings | None,
    config: Config,
) -> int:
    """Open the full-screen view with what the flags already answer.

    The view gets a loader for the review prompts too: a task file chosen or
    fixed there can opt in after startup looked.
    """
    # Validates a given settings file; no run starts here.
    session_args(answer, dry_run=True)
    sandbox_file = answer.sandbox_file
    settings = RunSettings(
        tasks_file=tasks_file,
        sandbox_file=sandbox_file,
        sandbox_name=answer.sandbox_name,
        permissions=_permissions(sandbox_file, args.yolo),
        action_timeout=args.action_timeout or "",
        reset_failed=args.reset_failed,
        review=review,
        review_loader=partial(review_settings, config),
    )
    return run_app(settings)


def session_args(answer: Answer, dry_run: bool) -> list[str]:
    """Return the claude flags that set what a session may do.

    A run must choose a sandbox or ask by name to go without one: there is no
    default, so nobody runs unsandboxed by accident. A dry run starts no
    session and needs neither, but its sandbox file is still checked.
    """
    if answer.sandbox_file and answer.skip:
        raise UsageError("--sandbox-settings and --yolo cannot be used together")

    if answer.sandbox_file:
        return _sandbox_flags(answer, dry_run)

    if answer.skip:
        return bypass_args()

    if dry_run:
        return []

    raise UsageError(
        "pass --sandbox <name>, --sandbox-settings <path>, or --yolo to run without a sandbox; "
        f"the sandboxes are: {names_text()}"
    )


def _sandbox_flags(answer: Answer, dry_run: bool) -> list[str]:
    """Return the flags for a sandboxed session, reading the settings from the file or, for a dry run, the package.

    A dry run reads a shipped sandbox in the folder as the shipped text, whether
    the file is missing or edited, because a real run would sync it first.
    """
    path = Path(answer.sandbox_file)
    if dry_run and is_shipped_sandbox(path):
        return settings_args(
            read_text(path, dry_run=True),
            answer.sandbox_file,
            answer.sandbox_name,
        )

    return sandbox_args(answer.sandbox_file, answer.sandbox_name)


def _permissions(sandbox_file: str, skip: bool) -> Permissions:
    """Name the answer the flags give: skip, a sandbox from a file, or none yet."""
    if skip:
        return Permissions.SKIP

    return Permissions.SANDBOX if sandbox_file else Permissions.UNSET


def _report_missing_dir(parser: argparse.ArgumentParser) -> None:
    print("error: required flag --dir not set", file=sys.stderr)
    print(file=sys.stderr)
    parser.print_usage(sys.stderr)


def _route(args: argparse.Namespace, started: _Startup) -> int:
    """Start the dry run, the validate run, or the real run."""
    tasks_file = started.tasks_file
    answer = started.answer
    action_timeout = args.action_timeout or ""
    stop = Stop()
    if args.dry_run:
        checks = dry_run(
            sys.stdout,
            tasks_file,
            action_timeout,
            answer.sandbox_file,
            answer.sandbox_name,
            _added_on_real_run(answer, args.dry_run),
            args.strict,
        )
        if args.validate:
            validating = _validate(
                checks, tasks_file, answer.sandbox_file, action_timeout, stop
            )
            return _run(validating, stop)

        return _run(checks, stop)

    return _run(
        start(
            tasks_file,
            action_timeout,
            started.session,
            args.reset_failed,
            sandbox_settings=answer.sandbox_file,
            stop=stop,
            review=started.review,
        ),
        stop,
    )


def _added_on_real_run(answer: Answer, dry_run: bool) -> bool:
    """Report whether a dry run names a shipped sandbox whose file a real run would add first.

    A sandbox found by name but absent from the folder can only be that: find
    refuses every other missing name.
    """
    if not dry_run or not answer.sandbox_name:
        return False

    return not Path(answer.sandbox_file).exists()


async def _validate(
    checks: Coroutine[Any, Any, int],
    tasks_file: str,
    sandbox_file: str,
    action_timeout: str,
    stop: Stop,
) -> None:
    """Await the dry run, then the review when the dry run was clean.

    Both run in this one coroutine, so a stop at any point is the same
    cancellation: _run turns it into the signal's exit code.

    Under --strict a warning is a refusal, which carries no count, so the
    refusal's reason is what says there was one.
    """
    try:
        warnings = await checks
    except RefusedError as exc:
        if exc.reason == TASK_FILE_WARNINGS:
            print(_REVIEW_SKIPPED)

        raise

    if warnings:
        print(_REVIEW_SKIPPED)
        return

    await review(sys.stdout, tasks_file, sandbox_file, action_timeout, stop)


def _run(coro: Coroutine[Any, Any, object], stop: Stop) -> int:
    """Run coro to the end; a stop signal cancels it, which stops the run.

    A stop exits with the code of the first signal, which _stop_once records in stop.
    """
    try:
        with outliving_its_terminal():
            asyncio.run(_with_signals(coro, stop))
    except asyncio.CancelledError:
        # The stop landed while no task was running, so there is no task to name.
        _print_to_stderr(_INTERRUPTED)
        return stop.exit_code()
    except RunCancelledError as exc:
        _print_to_stderr(f"error: {exc}")
        return stop.exit_code()
    except MilhouseError as exc:
        _print_to_stderr(f"error: {exc}")
        return exc.exit_code

    return 0


async def _with_signals(coro: Coroutine[Any, Any, object], stop: Stop) -> None:
    loop = asyncio.get_running_loop()
    task = asyncio.current_task()
    if task is None:
        raise RuntimeError("no running task")

    handler = _stop_once(task, stop)
    for sig in _handled_signals(_RUN_SIGNALS):
        loop.add_signal_handler(sig, handler, sig)

    await coro


def _stop_once(task: asyncio.Task[None], stop: Stop) -> Callable[[int], None]:
    """Return a signal handler that cancels task the first time and does nothing after.

    The first signal is also the one recorded in stop, so a later one cannot
    change the exit code.

    A stop kills each process group at once, but waits for the exit. A second
    cancel would interrupt that wait and let milhouse exit with a child still
    running, so an impatient second Ctrl-C is ignored; the stop already under
    way is short.
    """
    stopped = False

    def handle(sig: int) -> None:
        nonlocal stopped
        if stopped:
            return

        stopped = True
        stop.signum = sig
        task.cancel()

    return handle


def _handled_signals(
    signals: tuple[signal.Signals, ...],
) -> tuple[signal.Signals, ...]:
    """Return signals without a SIGHUP that is ignored now, so it stays ignored.

    Only SIGHUP gets this rule; SIGINT and SIGTERM are always handled.
    """
    hangup_ignored = signal.getsignal(signal.SIGHUP) == signal.SIG_IGN
    if not hangup_ignored:
        return signals

    return tuple(sig for sig in signals if sig != signal.SIGHUP)


def _print_to_stderr(line: str) -> None:
    """Print one line on stderr, after flushing stdout so output captured on one pipe keeps its order.

    stdout is buffered when it is not a terminal and stderr is not, so without
    the flush an error would come out ahead of the lines printed before it.

    A dead terminal (a hangup that takes it along) fails the flush or the print
    with OSError. The line has nowhere to go, and raising would replace the
    exit code of the stop with a traceback.
    """
    try:
        sys.stdout.flush()
        print(line, file=sys.stderr)
    except OSError:
        return
