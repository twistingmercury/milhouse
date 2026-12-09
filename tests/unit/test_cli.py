"""The command line: flags, startup checks in gralph's order, routing, and stopping on a signal."""

import asyncio
import io
import json
import os
import platform
import pty
import re
import shutil
import signal
import subprocess
import sys
from collections.abc import Callable, Coroutine, Iterator
from contextlib import AbstractContextManager, contextmanager
from pathlib import Path
from typing import Any

import pytest
from helpers import (
    MILHOUSE,
    chmodded,
    fake_claude_records,
    start_milhouse,
    wait_for_exit,
    wait_for_file,
)

from milhouse import cli
from milhouse.config import Config, ReviewSettings, SandboxDefault
from milhouse.engine.sandbox import sandbox_args
from milhouse.engine.stop import Stop
from milhouse.errors import MilhouseError, RefusedError, RunCancelledError, UsageError
from milhouse.skillinstall import skills_folder, sync
from milhouse.tui.settings import Permissions, RunSettings

ONE_TASK_YAML = (
    "shared:\n  prompt: shared\ntasks:\n  - id: 1\n    name: a\n    prompt: p\n"
)
# ONE_TASK_YAML, but with a prompt that passes every dry-run rule, for the test
# that checks the dry run's printed lines.
CLEAN_ONE_TASK_YAML = """shared:
  prompt: shared
  after_task: []
tasks:
  - id: 1
    name: a
    prompt: |
      Do it.

      Completion criteria:
      - it is done

      Finish:
      Reply in one line.
"""
SANDBOXED = [
    "--permission-mode",
    "acceptEdits",
    "--settings",
    '{"sandbox":{"enabled":true,"allowUnsandboxedCommands":false,"failIfUnavailable":true,"autoAllowBashIfSandboxed":true}}',
]
BOTH_PERMISSIONS = "--sandbox-settings and --yolo cannot be used together"
PRESET_CONFLICT = "--sandbox cannot be used with --sandbox-settings or --yolo"
NO_PERMISSIONS = (
    "pass --sandbox <name>, --sandbox-settings <path>, or --yolo "
    "to run without a sandbox; the sandboxes are: large, tight"
)
BAD_DURATION = "--action-timeout: must be a duration string such as 90s or 10m"
ACTION_TIMEOUT_FLAG = "--action-timeout"


@pytest.fixture
def settings(tmp_path: Path) -> str:
    path = tmp_path / "sandbox.json"
    path.write_text("{}", encoding="utf-8")
    return str(path)


@pytest.mark.parametrize(
    ("skip", "dry_run", "want"),
    [
        pytest.param(False, True, SANDBOXED, id="dry run, sandbox file"),
    ],
)
def test_session_args_sandbox_file(
    settings: str, skip: bool, dry_run: bool, want: list[str]
) -> None:
    assert cli.session_args(cli.Answer(settings, skip, ""), dry_run) == want


@pytest.mark.parametrize(
    ("file", "skip", "dry_run", "error", "want"),
    [
        pytest.param(
            "sandbox.json", True, True, UsageError, BOTH_PERMISSIONS, id="dry run, both"
        ),
        pytest.param(
            "missing.json",
            False,
            True,
            RefusedError,
            "--sandbox-settings {path}: is not accessible",
            id="dry run, bad file",
        ),
    ],
)
def test_session_args_errors(
    tmp_path: Path,
    file: str,
    skip: bool,
    dry_run: bool,
    error: type[MilhouseError],
    want: str,
) -> None:
    path = str(tmp_path / file) if file else ""

    with pytest.raises(error) as caught:
        cli.session_args(cli.Answer(path, skip, ""), dry_run)

    assert want.format(path=path) in str(caught.value)


# Go's TestSessionArgs_WizardLeavesTheChoiceOpen is not ported: milhouse has no wizard.


@pytest.mark.parametrize(
    ("value", "want"),
    [
        pytest.param("0s", ACTION_TIMEOUT_FLAG, id="zero"),
        pytest.param("-5m", ACTION_TIMEOUT_FLAG, id="negative"),
    ],
)
def test_check_action_timeout_errors(value: str, want: str) -> None:
    with pytest.raises(UsageError) as caught:
        cli.check_action_timeout(value)

    assert want in str(caught.value)


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """A run folder holding only the task file."""
    path = tmp_path / "run"
    path.mkdir()
    (path / "tasks.yaml").write_text(ONE_TASK_YAML, encoding="utf-8")
    return path


def test_resolve_dir_without_a_folder_gives_no_path() -> None:
    assert cli.resolve_dir("") == ""


def test_resolve_dir_names_the_folders_task_file(folder: Path) -> None:
    assert cli.resolve_dir(str(folder)) == str(folder / "tasks.yaml")


def test_version_prints_the_version_then_the_quote(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert cli.main(["--version"]) == 0

    out = capsys.readouterr().out
    assert re.fullmatch(
        r"milhouse version: \S+ [a-z]+/\S+\n“Everything's coming up Milhouse!”\n", out
    )


@pytest.mark.parametrize(
    ("system", "machine", "expected"),
    [("Linux", "x86_64", "linux/x86_64"), ("Darwin", "arm64", "darwin/arm64")],
)
def test_version_line_shows_os_and_arch(
    monkeypatch: pytest.MonkeyPatch, system: str, machine: str, expected: str
) -> None:
    monkeypatch.setattr(platform, "system", lambda: system)
    monkeypatch.setattr(platform, "machine", lambda: machine)

    assert cli._version_line().endswith(f" {expected}")


def test_missing_required_flags_are_each_named(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert cli.main([]) == 2

    err = capsys.readouterr().err
    assert err.startswith("error: required flag --dir not set\n")
    assert err.count("required flag") == 1


def test_a_bad_flag_value_exits_2(folder: Path) -> None:
    assert cli.main(["--plain", "--action-timeout", "soon", "-d", str(folder)]) == 2


def test_a_missing_dir_exits_2(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["--plain"]) == 2
    assert capsys.readouterr().err.startswith("error: required flag --dir not set\n")


@pytest.mark.parametrize("flag", ["-p", "--prompt"])
def test_prompt_flag_is_an_unknown_argument(
    flag: str, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli.main([flag, "x", "--dry-run"])

    assert exit_info.value.code == 2
    err = capsys.readouterr().err
    assert "unrecognized arguments" in err
    assert "required flag" not in err


def test_no_tui_flag_is_an_unknown_argument(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["--no-tui", "--dry-run"])

    assert exit_info.value.code == 2
    assert "unrecognized arguments: --no-tui" in capsys.readouterr().err


def test_skip_permissions_flag_is_an_unknown_argument(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["-d", str(folder), "--skip-permissions"])

    assert exit_info.value.code == 2
    assert "unrecognized arguments: --skip-permissions" in capsys.readouterr().err


@pytest.mark.parametrize("flag", ["-t", "--tasks"])
def test_tasks_flag_is_an_unknown_argument(
    flag: str, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli.main([flag, str(folder / "tasks.yaml"), "--dry-run"])

    assert exit_info.value.code == 2
    assert f"unrecognized arguments: {flag}" in capsys.readouterr().err


@pytest.mark.parametrize("flag", ["-d", "--dir"])
def test_dir_with_only_tasks_yaml_dry_runs(
    flag: str, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (folder / "tasks.yaml").write_text(CLEAN_ONE_TASK_YAML, encoding="utf-8")

    assert cli.main([flag, str(folder), "--dry-run", "--plain"]) == 0
    assert f"{folder / 'tasks.yaml'} is valid" in capsys.readouterr().out


@pytest.mark.usefixtures("fake_claude")
def test_dir_with_only_tasks_yaml_runs(folder: Path) -> None:
    assert cli.main(["-d", str(folder), "--yolo"]) == 0


def test_both_permission_flags_are_refused(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = cli.main(
        [
            "-d",
            str(folder),
            "--sandbox-settings",
            "s.json",
            "--yolo",
        ]
    )

    assert code == 2
    assert capsys.readouterr().err == f"error: {BOTH_PERMISSIONS}\n"


def test_a_real_run_needs_a_permission_flag(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["-d", str(folder)]) == 2
    assert capsys.readouterr().err == f"error: {NO_PERMISSIONS}\n"


def test_log_dir_flag_is_an_unknown_argument(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["-d", str(folder), "--yolo", "--log-dir", "logs"])

    assert exit_info.value.code == 2
    assert "unrecognized arguments: --log-dir" in capsys.readouterr().err


def test_empty_action_timeout_is_bad(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["-d", str(folder), "--dry-run", "--action-timeout", ""]) == 2
    assert f"error: {BAD_DURATION}" in capsys.readouterr().err


# gralph checks --dir, then --action-timeout, then the required flags.
def test_startup_checks_run_in_gralphs_order(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["-d", str(tmp_path), "--action-timeout", "30"]) == 2
    assert capsys.readouterr().err == f"error: --dir: no tasks.yaml in {tmp_path}\n"

    assert cli.main(["--action-timeout", "30"]) == 2
    assert capsys.readouterr().err == f"error: {BAD_DURATION}\n"


def test_a_run_error_is_one_error_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # A task file that cannot be read: a folder where tasks.yaml should be.
    (tmp_path / "tasks.yaml").mkdir()

    assert cli.main(["-d", str(tmp_path), "--dry-run"]) == 3

    err = capsys.readouterr().err
    assert err.startswith("error: refused: invalid-task-file: ")
    assert err.count("\n") == 1


def test_flag_prefixes_are_not_expanded() -> None:
    with pytest.raises(SystemExit):
        cli.main(["--dry", "-d", "x"])


def test_a_stop_with_no_task_running_is_one_error_line(
    capsys: pytest.CaptureFixture[str],
) -> None:
    async def stopped() -> None:
        raise asyncio.CancelledError

    assert cli._run(stopped(), Stop()) == 130
    assert capsys.readouterr().err == "error: interrupted\n"


class OrderedStream(io.StringIO):
    """A stream that notes its flushes and writes in a list shared with its twin."""

    def __init__(self, name: str, events: list[str]) -> None:
        super().__init__()
        self.name = name
        self.events = events

    def flush(self) -> None:
        self.events.append(f"{self.name} flushed")

    def write(self, text: str, /) -> int:
        self.events.append(f"{self.name} wrote {text!r}")
        return len(text)


async def _cancelled_with_no_task() -> None:
    raise asyncio.CancelledError


async def _cancelled_in_a_task() -> None:
    raise RunCancelledError("task 1: a: stopped")


async def _refused() -> None:
    raise RefusedError("reason", "message")


@pytest.mark.parametrize(
    ("failing", "text"),
    [
        (_cancelled_with_no_task, "error: interrupted"),
        (_cancelled_in_a_task, "error: task 1: a: stopped"),
        (_refused, "error: refused: reason: message"),
    ],
)
def test_run_flushes_stdout_before_each_error_branch(
    monkeypatch: pytest.MonkeyPatch,
    failing: Callable[[], Coroutine[Any, Any, None]],
    text: str,
) -> None:
    events: list[str] = []
    monkeypatch.setattr("sys.stdout", OrderedStream("stdout", events))
    monkeypatch.setattr("sys.stderr", OrderedStream("stderr", events))

    cli._run(failing(), Stop())

    # Output captured on one pipe keeps its order only if stdout is flushed first.
    assert events == ["stdout flushed", f"stderr wrote {text!r}", "stderr wrote '\\n'"]


@pytest.mark.parametrize(("sig", "code"), [(signal.SIGINT, 130), (signal.SIGTERM, 143)])
def test_a_signal_sets_the_exit_code(sig: signal.Signals, code: int) -> None:
    async def stopped_by() -> None:
        os.kill(os.getpid(), sig)
        await asyncio.sleep(60)

    assert cli._run(stopped_by(), Stop()) == code


def test_a_sighup_stops_a_run_like_a_sigterm() -> None:
    async def hung_up() -> None:
        os.kill(os.getpid(), signal.SIGHUP)
        await asyncio.sleep(60)

    stop = Stop()

    assert cli._run(hung_up(), stop) == 129
    assert stop.signum == signal.SIGHUP


def test_an_ignored_sighup_is_left_ignored() -> None:
    async def hung_up_and_went_on() -> None:
        os.kill(os.getpid(), signal.SIGHUP)
        # Long enough for a handler, if one were installed, to cancel the run.
        await asyncio.sleep(0.1)

    before = signal.signal(signal.SIGHUP, signal.SIG_IGN)
    try:
        assert cli._run(hung_up_and_went_on(), Stop()) == 0
        assert signal.getsignal(signal.SIGHUP) == signal.SIG_IGN
    finally:
        signal.signal(signal.SIGHUP, before)


@pytest.mark.parametrize(
    ("sighup", "handled"),
    [
        (signal.SIG_DFL, (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)),
        (signal.SIG_IGN, (signal.SIGINT, signal.SIGTERM)),
    ],
    ids=["hangup-default", "hangup-ignored"],
)
def test_only_an_ignored_sighup_is_left_out_of_the_handled_signals(
    sighup: signal.Handlers, handled: tuple[signal.Signals, ...]
) -> None:
    before = signal.signal(signal.SIGHUP, sighup)
    try:
        assert cli._handled_signals(cli._RUN_SIGNALS) == handled
    finally:
        signal.signal(signal.SIGHUP, before)


@pytest.mark.parametrize(
    ("ignored", "sent", "code"),
    [
        (signal.SIGHUP, signal.SIGTERM, 143),
        (signal.SIGHUP, signal.SIGINT, 130),
        (signal.SIGINT, signal.SIGINT, 130),
        (signal.SIGTERM, signal.SIGTERM, 143),
    ],
    ids=[
        "sigterm-after-ignored-hangup",
        "sigint-after-ignored-hangup",
        "ignored-sigint",
        "ignored-sigterm",
    ],
)
def test_sigint_and_sigterm_stop_a_run_even_when_they_were_ignored_at_start(
    ignored: signal.Signals, sent: signal.Signals, code: int
) -> None:
    async def stopped() -> None:
        os.kill(os.getpid(), sent)
        await asyncio.sleep(60)

    before = signal.signal(ignored, signal.SIG_IGN)
    try:
        assert cli._run(stopped(), Stop()) == code
    finally:
        signal.signal(ignored, before)


def test_only_the_first_signal_sets_the_exit_code() -> None:
    async def stopped_twice() -> None:
        os.kill(os.getpid(), signal.SIGTERM)
        os.kill(os.getpid(), signal.SIGINT)
        await asyncio.sleep(60)

    stop = Stop()

    assert cli._run(stopped_twice(), stop) == 143
    assert stop.signum == signal.SIGTERM


def test_a_stop_inside_a_task_exits_with_the_signals_code(
    capsys: pytest.CaptureFixture[str],
) -> None:
    async def stopped_in_a_task() -> None:
        os.kill(os.getpid(), signal.SIGTERM)
        try:
            await asyncio.sleep(60)
        except asyncio.CancelledError:
            raise RunCancelledError("task 1: a: stopped") from None

    assert cli._run(stopped_in_a_task(), Stop()) == 143
    assert capsys.readouterr().err == "error: task 1: a: stopped\n"


def test_sigint_during_the_startup_checks_is_one_error_line(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def interrupted(*_: object) -> str:
        raise KeyboardInterrupt

    monkeypatch.setattr(cli, "resolve_dir", interrupted)

    assert cli.main(["-d", "x", "--dry-run"]) == 130
    assert capsys.readouterr().err == "error: interrupted\n"


@pytest.mark.parametrize("stop", [signal.SIGINT, signal.SIGTERM])
@pytest.mark.usefixtures("fake_claude")
def test_a_signal_leaves_no_traceback_and_no_change(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stop: signal.Signals
) -> None:
    ready = tmp_path / "ready"
    tasks_file = tmp_path / "tasks.yaml"
    tasks_file.write_text(ONE_TASK_YAML, encoding="utf-8")
    monkeypatch.setenv("FAKECLAUDE_BLOCK", "1")
    monkeypatch.setenv("FAKECLAUDE_READY_FILE", str(ready))

    process = start_milhouse("-d", str(tmp_path), "--yolo")
    try:
        claude_pid = int(wait_for_file(ready))
        process.send_signal(stop)
        _, err = process.communicate(timeout=10)
    finally:
        process.kill()

    assert process.returncode == 128 + stop
    assert err == "error: loop error: task 1: a: stopped\n"
    assert tasks_file.read_text(encoding="utf-8") == ONE_TASK_YAML
    with pytest.raises(ProcessLookupError):
        os.kill(claude_pid, 0)


def _capture_start(monkeypatch: pytest.MonkeyPatch) -> list[list[str]]:
    """Replace the real run with one that records its session flags."""
    sessions: list[list[str]] = []

    async def fake_start(
        tasks_file: str,
        action_timeout: str,
        session: list[str],
        reset_failed: bool,
        sandbox_settings: str = "",
        stop: Stop | None = None,
        review: ReviewSettings | None = None,
    ) -> None:
        sessions.append(session)

    monkeypatch.setattr(cli, "start", fake_start)
    return sessions


@pytest.fixture
def sessions(monkeypatch: pytest.MonkeyPatch) -> list[list[str]]:
    """Capture the session flags a real run starts with, without running it."""
    return _capture_start(monkeypatch)


def _add_sandbox(folder: Path, content: str = "{}") -> Path:
    """Put a sandbox.json in a run folder, where milhouse no longer looks."""
    path = folder / "sandbox.json"
    path.write_text(content, encoding="utf-8")
    return path


def _sandboxes(home: Path) -> Path:
    """The folder the sandbox files live in."""
    return home / ".local" / "milhouse" / "sandboxes"


def _write_sandbox(home: Path, name: str, content: str = "{}") -> Path:
    """Add a sandbox file of the user's own."""
    path = _sandboxes(home) / f"{name}.json"
    path.write_text(content, encoding="utf-8")
    return path


def _notice(folder: Path) -> str:
    """The line milhouse prints for a run folder that still holds a sandbox.json."""
    return f"{folder}/sandbox.json is no longer read; pick a sandbox with --sandbox <name>\n"


def _first_logged_event(folder: Path) -> dict[str, Any]:
    """The run_started event of the one run logged in a run folder."""
    (log,) = (folder / "logs").glob("*/run.jsonl")
    return json.loads(log.read_text(encoding="utf-8").splitlines()[0])


def test_a_folders_sandbox_json_is_not_read_and_the_notice_is_printed_once(
    folder: Path, sessions: list[list[str]], capsys: pytest.CaptureFixture[str]
) -> None:
    # Not valid settings: reading it would end the run with exit 3.
    _add_sandbox(folder, "[]")

    assert cli.main(["-d", str(folder), "--yolo"]) == 0
    assert sessions == [["--dangerously-skip-permissions"]]
    captured = capsys.readouterr()
    assert captured.out == _notice(folder)
    assert captured.err == ""


def test_a_folders_sandbox_json_no_longer_answers_the_permission_question(
    folder: Path, sessions: list[list[str]], capsys: pytest.CaptureFixture[str]
) -> None:
    _add_sandbox(folder)

    assert cli.main(["-d", str(folder)]) == 2
    assert sessions == []
    captured = capsys.readouterr()
    assert captured.err == f"error: {NO_PERMISSIONS}\n"
    assert captured.out == _notice(folder)


def test_a_folder_without_a_sandbox_json_prints_no_notice(
    folder: Path, sessions: list[list[str]], capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["-d", str(folder), "--yolo"]) == 0
    assert capsys.readouterr().out == ""


def test_a_directory_named_sandbox_json_is_not_noticed(
    folder: Path, sessions: list[list[str]], capsys: pytest.CaptureFixture[str]
) -> None:
    (folder / "sandbox.json").mkdir()

    assert cli.main(["-d", str(folder), "--yolo"]) == 0
    assert capsys.readouterr().out == ""


def test_a_dry_run_prints_the_notice_and_names_no_sandbox(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _add_sandbox(folder)

    assert cli.main(["-d", str(folder), "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert out.count("is no longer read") == 1
    assert "sandbox settings:" not in out


def test_a_named_sandbox_leaves_the_folders_sandbox_json_alone(
    folder: Path, record: Path
) -> None:
    mine = '{"mine": true}'
    _add_sandbox(folder, mine)

    assert cli.main(["-d", str(folder), "--plain", "--sandbox", "large"]) == 0
    assert (folder / "sandbox.json").read_text(encoding="utf-8") == mine


def test_sandbox_settings_flag_runs_the_given_file_and_not_the_folders(
    folder: Path, tmp_path: Path, sessions: list[list[str]]
) -> None:
    _add_sandbox(folder, '{"permissions": {"deny": ["WebFetch"]}}')
    other = tmp_path / "other.json"
    other.write_text("{}", encoding="utf-8")

    assert cli.main(["-d", str(folder), "--sandbox-settings", str(other)]) == 0
    assert sessions == [SANDBOXED]


@pytest.mark.parametrize("content", ["[]"])
def test_a_bad_named_sandbox_file_fails_and_never_runs_unsandboxed(
    content: str,
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = _write_sandbox(home, "my_sandbox", content)

    assert cli.main(["-d", str(folder), "--sandbox", "my_sandbox"]) == 3
    assert sessions == []
    first_line = capsys.readouterr().err.splitlines()[0]
    assert first_line == (
        "error: refused: invalid-sandbox-settings: "
        f"--sandbox my_sandbox: {path}: must be a JSON object"
    )


def test_an_unreadable_named_sandbox_file_fails(
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = _write_sandbox(home, "my_sandbox")
    read_text = Path.read_text

    def refuse(self: Path, *args: Any, **kwargs: Any) -> str:
        # chmod 0 would not stop root, so the refusal is made here instead.
        if self.name == "my_sandbox.json":
            raise PermissionError(13, "Permission denied")

        return read_text(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", refuse)

    assert cli.main(["-d", str(folder), "--sandbox", "my_sandbox"]) == 3
    assert sessions == []
    err = capsys.readouterr().err
    assert err == (
        "error: refused: invalid-sandbox-settings: "
        f"--sandbox my_sandbox: {path}: is not accessible: Permission denied\n"
    )


def test_a_real_run_names_the_sandboxes_when_no_flag_chose(
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    _write_sandbox(home, "my_sandbox")

    assert cli.main(["-d", str(folder)]) == 2
    assert sessions == []
    assert capsys.readouterr().err == (
        "error: pass --sandbox <name>, --sandbox-settings <path>, or --yolo "
        "to run without a sandbox; the sandboxes are: large, my_sandbox, tight\n"
    )


def test_dry_run_names_a_sandbox_settings_file_as_given(
    folder: Path, settings: str, capsys: pytest.CaptureFixture[str]
) -> None:
    code = cli.main(["-d", str(folder), "--dry-run", "--sandbox-settings", settings])

    assert code == 0
    assert f"sandbox settings: {settings}\n" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("flags", "tty", "want"),
    [
        ([], True, True),
        ([], False, False),
        (["--plain"], True, False),
        (["--dry-run"], True, False),
    ],
    ids=["terminal", "no terminal", "--plain", "--dry-run"],
)
def test_wants_tui(
    flags: list[str], tty: bool, want: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys.stdin, "isatty", lambda: tty)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: tty)

    assert cli.wants_tui(cli._parser().parse_args(flags)) is want


def _capture_view(monkeypatch: pytest.MonkeyPatch) -> list[RunSettings]:
    seen: list[RunSettings] = []

    def run_app(settings: RunSettings) -> int:
        seen.append(settings)
        return 0

    monkeypatch.setattr("milhouse.cli.wants_tui", lambda args: True)
    monkeypatch.setattr("milhouse.cli.run_app", run_app)
    return seen


def test_the_view_gets_the_resolved_flags(
    monkeypatch: pytest.MonkeyPatch, folder: Path, settings: str
) -> None:
    seen = _capture_view(monkeypatch)

    code = cli.main(
        ["-d", str(folder), "--sandbox-settings", settings, "--action-timeout", "5m"]
    )

    assert code == 0
    assert seen[0].tasks_file == str(folder / "tasks.yaml")
    assert seen[0].permissions is Permissions.SANDBOX
    assert seen[0].sandbox_file == settings
    assert seen[0].sandbox_name == ""
    assert seen[0].action_timeout == "5m"


def test_the_view_leaves_the_permissions_unset_beside_a_folders_sandbox_json(
    monkeypatch: pytest.MonkeyPatch, folder: Path
) -> None:
    seen = _capture_view(monkeypatch)
    _add_sandbox(folder)

    assert cli.main(["-d", str(folder)]) == 0
    assert seen[0].permissions is Permissions.UNSET
    assert seen[0].sandbox_file == ""


def test_the_view_takes_skip(monkeypatch: pytest.MonkeyPatch, folder: Path) -> None:
    seen = _capture_view(monkeypatch)

    code = cli.main(["-d", str(folder), "--yolo"])

    assert code == 0
    assert seen[0].permissions is Permissions.SKIP


def test_the_view_asks_for_a_missing_dir_flag(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen = _capture_view(monkeypatch)

    assert cli.main([]) == 0
    assert seen[0].tasks_file == ""
    assert seen[0].permissions is Permissions.UNSET


def test_the_view_still_refuses_both_permission_flags(
    monkeypatch: pytest.MonkeyPatch,
    folder: Path,
    settings: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    seen = _capture_view(monkeypatch)

    code = cli.main(["-d", str(folder), "--sandbox-settings", settings, "--yolo"])

    assert code == 2
    assert BOTH_PERMISSIONS in capsys.readouterr().err
    assert seen == []


def test_the_view_still_checks_a_given_settings_file(
    monkeypatch: pytest.MonkeyPatch,
    folder: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    seen = _capture_view(monkeypatch)
    bad = tmp_path / "bad.json"
    bad.write_text("not json", encoding="utf-8")

    code = cli.main(["-d", str(folder), "--sandbox-settings", str(bad)])

    assert code == 3
    assert capsys.readouterr().err.startswith(
        f"error: refused: invalid-sandbox-settings: --sandbox-settings {bad}: "
    )
    assert seen == []


def test_install_skill_is_an_unknown_flag() -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["--install-skill"])

    assert exit_info.value.code == 2


def _empty_skills_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point Claude's config folder at one that does not exist yet and return its skills folder.

    The autouse home already holds the synced skills, so a skill test needs a
    skills folder somewhere else to see anything change.
    """
    config = tmp_path / "cfg"
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(config))
    return config / "skills"


def test_a_real_run_adds_the_skills_and_says_so(
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    skills = _empty_skills_folder(tmp_path, monkeypatch)

    assert cli.main(["-d", str(folder), "--yolo"]) == 0

    captured = capsys.readouterr()
    task_skill = skills / "milhouse-task-file"
    review_skill = skills / "milhouse-task-review"
    assert captured.out == f"Added {task_skill}\nAdded {review_skill}\n"
    assert captured.err == ""
    assert (task_skill / "SKILL.md").is_file()
    assert (review_skill / "SKILL.md").is_file()


def test_a_second_real_run_says_nothing_about_skills(
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _empty_skills_folder(tmp_path, monkeypatch)
    assert cli.main(["-d", str(folder), "--yolo"]) == 0
    capsys.readouterr()

    assert cli.main(["-d", str(folder), "--yolo"]) == 0

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_a_real_run_updates_an_edited_skill(
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    skills = _empty_skills_folder(tmp_path, monkeypatch)
    sync()
    edited = skills / "milhouse-task-file" / "SKILL.md"
    bundled_text = edited.read_text(encoding="utf-8")
    edited.write_text("my own edit\n", encoding="utf-8")

    assert cli.main(["-d", str(folder), "--yolo"]) == 0

    captured = capsys.readouterr()
    assert captured.out == f"Updated {skills / 'milhouse-task-file'}\n"
    assert captured.err == ""
    assert edited.read_text(encoding="utf-8") == bundled_text


def test_a_symlink_at_a_skill_name_is_replaced_with_a_warning_and_an_updated_line(
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    skills = _empty_skills_folder(tmp_path, monkeypatch)
    skills.mkdir(parents=True)
    linked_target = tmp_path / "versioned-skill"
    linked_target.mkdir()
    (linked_target / "SKILL.md").write_text("mine\n", encoding="utf-8")
    link = skills / "milhouse-task-file"
    link.symlink_to(linked_target, target_is_directory=True)

    assert cli.main(["-d", str(folder), "--yolo"]) == 0

    captured = capsys.readouterr()
    warning = f"warning: {link} was a symlink; replaced it with the bundled skill"
    assert warning in captured.err.splitlines()
    assert f"Updated {link}" in captured.out.splitlines()
    assert not link.is_symlink()
    assert (link / "SKILL.md").is_file()
    assert (linked_target / "SKILL.md").read_text(encoding="utf-8") == "mine\n"


def test_a_plain_file_at_a_skill_name_is_replaced_with_a_warning_and_an_updated_line(
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    skills = _empty_skills_folder(tmp_path, monkeypatch)
    skills.mkdir(parents=True)
    plain_file = skills / "milhouse-task-file"
    plain_file.write_text("not a folder", encoding="utf-8")

    assert cli.main(["-d", str(folder), "--yolo"]) == 0

    captured = capsys.readouterr()
    warning = f"warning: {plain_file} was a file; replaced it with the bundled skill"
    assert warning in captured.err.splitlines()
    assert f"Updated {plain_file}" in captured.out.splitlines()
    assert (plain_file / "SKILL.md").is_file()


def test_dry_run_says_updated_for_a_differing_skill(
    folder: Path,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    skills = _empty_skills_folder(tmp_path, monkeypatch)
    sync()
    edited = skills / "milhouse-task-file" / "SKILL.md"
    edited.write_text("my own edit\n", encoding="utf-8")

    assert cli.main(["-d", str(folder), "--dry-run", "--plain"]) == 0

    out = capsys.readouterr().out
    assert f"skill: {skills / 'milhouse-task-file'} (updated on a real run)\n" in out
    assert "milhouse-task-review" not in out
    assert edited.read_text(encoding="utf-8") == "my own edit\n"


@pytest.mark.parametrize("kind", ["symlink", "file"])
def test_dry_run_says_what_it_would_replace(
    folder: Path,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    kind: str,
) -> None:
    skills = _empty_skills_folder(tmp_path, monkeypatch)
    sync()
    target = skills / "milhouse-task-file"
    shutil.rmtree(target)
    linked_target = tmp_path / "versioned-skill"
    linked_target.mkdir()
    if kind == "symlink":
        target.symlink_to(linked_target, target_is_directory=True)
    else:
        target.write_text("not a folder", encoding="utf-8")

    assert cli.main(["-d", str(folder), "--dry-run", "--plain"]) == 0

    captured = capsys.readouterr()
    assert f"skill: {target} (replaces a {kind} on a real run)\n" in captured.out
    assert captured.err == ""
    assert target.is_symlink() == (kind == "symlink")
    assert target.is_file() == (kind == "file")
    assert list(linked_target.iterdir()) == []


def test_the_skills_sync_before_the_task_file_is_resolved(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    skills = _empty_skills_folder(tmp_path, monkeypatch)
    no_task_file = tmp_path / "empty-run"
    no_task_file.mkdir()

    code = cli.main(["-d", str(no_task_file), "--yolo"])

    assert code == 2
    assert "no tasks.yaml" in capsys.readouterr().err
    assert (skills / "milhouse-task-file" / "SKILL.md").is_file()
    assert (skills / "milhouse-task-review" / "SKILL.md").is_file()


def test_a_skills_folder_that_cannot_be_written_warns_and_the_run_goes_on(
    folder: Path,
    record: Path,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = tmp_path / "cfg"
    config.write_text("a file, not a folder", encoding="utf-8")
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(config))

    code = cli.main(["-d", str(folder), "--yolo"])

    err = capsys.readouterr().err
    assert "warning: skill milhouse-task-file: " in err
    assert "warning: skill milhouse-task-review: " in err
    assert record.is_file()
    # The run's own code: a warning must not turn a good run into a failure.
    assert code == 0


def test_dry_run_reports_the_skills_and_writes_nothing(
    folder: Path,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (folder / "tasks.yaml").write_text(CLEAN_ONE_TASK_YAML, encoding="utf-8")
    skills = _empty_skills_folder(tmp_path, monkeypatch)

    assert cli.main(["-d", str(folder), "--dry-run", "--plain"]) == 0

    out = capsys.readouterr().out
    task_skill = skills / "milhouse-task-file"
    review_skill = skills / "milhouse-task-review"
    assert out.startswith(
        f"skill: {task_skill} (added on a real run)\n"
        f"skill: {review_skill} (added on a real run)\n"
    )
    assert not (tmp_path / "cfg").exists()


def test_dry_run_says_nothing_when_the_skills_are_identical(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (folder / "tasks.yaml").write_text(CLEAN_ONE_TASK_YAML, encoding="utf-8")

    assert cli.main(["-d", str(folder), "--dry-run", "--plain"]) == 0

    assert "skill:" not in capsys.readouterr().out


def test_version_does_not_sync(
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _empty_skills_folder(tmp_path, monkeypatch)

    assert cli.main(["--version"]) == 0

    assert "Added" not in capsys.readouterr().out
    assert not (tmp_path / "cfg").exists()


@pytest.mark.parametrize("extra", [[], ["--plain"]], ids=["view", "plain"])
def test_reset_failed_with_dry_run_is_a_usage_error(
    folder: Path, capsys: pytest.CaptureFixture[str], extra: list[str]
) -> None:
    code = cli.main(["-d", str(folder), "--dry-run", "--reset-failed", *extra])

    assert code == 2
    assert capsys.readouterr().err == (
        "error: --reset-failed cannot be used with --dry-run (a dry run writes nothing)\n"
    )


@pytest.mark.parametrize("extra", [[], ["--plain"]], ids=["view", "plain"])
def test_strict_without_dry_run_is_a_usage_error(
    folder: Path, capsys: pytest.CaptureFixture[str], extra: list[str]
) -> None:
    code = cli.main(["-d", str(folder), "--strict", *extra])

    assert code == 2
    assert capsys.readouterr().err == (
        "error: --strict can only be used with --dry-run\n"
    )


def test_the_strict_flag_is_in_the_parser() -> None:
    args = cli._parser().parse_args(["--dry-run", "--strict"])

    assert args.strict is True
    assert cli._parser().parse_args([]).strict is False
    assert "With --dry-run, refuse when the checks find a warning" in " ".join(
        cli._parser().format_help().split()
    )


def test_a_strict_dry_run_with_a_warning_exits_3(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = cli.main(["-d", str(folder), "--dry-run", "--strict", "--yolo"])

    captured = capsys.readouterr()
    assert code == 3
    assert captured.err.startswith("error: refused: task-file-warnings: ")
    assert "is valid" not in captured.out


@pytest.mark.usefixtures("fake_claude")
def test_a_plain_run_with_reset_failed_runs_a_failed_task(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    tasks = folder / "tasks.yaml"
    tasks.write_text(
        ONE_TASK_YAML.replace("prompt: p\n", "prompt: p\n    state: failed\n"),
        encoding="utf-8",
    )

    code = cli.main(["-d", str(folder), "--yolo", "--reset-failed"])

    assert code == 0
    assert "failed" not in capsys.readouterr().out
    assert "state: completed" in tasks.read_text(encoding="utf-8")


def test_a_plain_run_without_reset_failed_still_refuses_a_failed_task(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (folder / "tasks.yaml").write_text(
        ONE_TASK_YAML.replace("prompt: p\n", "prompt: p\n    state: failed\n"),
        encoding="utf-8",
    )

    code = cli.main(["-d", str(folder), "--yolo"])

    assert code == 3
    assert "Some tasks failed previous runs:" in capsys.readouterr().out


def test_the_view_gets_the_reset_failed_flag(
    monkeypatch: pytest.MonkeyPatch, folder: Path
) -> None:
    seen = _capture_view(monkeypatch)

    cli.main(["-d", str(folder), "--yolo", "--reset-failed"])

    assert seen[0].reset_failed is True


@pytest.mark.parametrize(
    ("placeholder", "usage_token", "help_option"),
    [
        ("DIR", "[-d]", "-d, --dir "),
        ("ACTION_TIMEOUT", "[--action-timeout]", "--action-timeout "),
        ("SANDBOX_SETTINGS", "[--sandbox-settings]", "--sandbox-settings "),
    ],
)
def test_value_flags_show_no_placeholder_in_the_help(
    placeholder: str, usage_token: str, help_option: str
) -> None:
    parser = cli._parser()

    usage = parser.format_usage()
    help_text = parser.format_help()

    assert placeholder not in usage
    assert placeholder not in help_text
    assert usage_token in usage
    assert help_option in help_text


@pytest.mark.parametrize("value", ["5m", ""])
def test_the_old_gate_timeout_flag_is_refused_naming_its_replacement(
    folder: Path, capsys: pytest.CaptureFixture[str], value: str
) -> None:
    code = cli.main(["-d", str(folder), "--dry-run", "--gate-timeout", value])

    assert code == 2
    assert (
        capsys.readouterr().err
        == "error: --gate-timeout: renamed to --action-timeout\n"
    )


def test_the_old_gate_timeout_flag_is_refused_before_any_other_check(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert cli.main(["--gate-timeout", "5m", "--version"]) == 2
    assert "renamed to --action-timeout" in capsys.readouterr().err


def test_commit_flag_is_refused_with_the_replacement(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = cli.main(["--plain", "-d", str(folder), "--yolo", "--commit", "task"])

    assert code == 2
    err = capsys.readouterr().err
    assert "--commit: removed; a commit is an action now" in err
    assert "shared.after_task" in err


def test_commit_flag_is_refused_before_any_other_check(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert cli.main(["--commit", "run", "--version"]) == 2
    assert "--commit: removed" in capsys.readouterr().err


def test_commit_flag_is_hidden_from_help(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        cli.main(["--help"])

    assert "--commit" not in capsys.readouterr().out


def test_the_old_gate_timeout_flag_is_hidden_from_help(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit):
        cli.main(["--help"])

    out = capsys.readouterr().out
    assert "--gate-timeout" not in out
    assert "--action-timeout" in out


@pytest.mark.parametrize("other", ["--sandbox-settings=x.json", "--yolo"])
def test_sandbox_with_another_permission_flag_exits_2(
    other: str, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["-d", str(folder), "--sandbox", "tight", other]) == 2
    assert capsys.readouterr().err == f"error: {PRESET_CONFLICT}\n"


def test_a_conflict_is_reported_before_an_unknown_name(
    folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["-d", str(folder), "--sandbox", "huge", "--yolo"]) == 2
    assert capsys.readouterr().err == f"error: {PRESET_CONFLICT}\n"


def test_an_unknown_sandbox_name_exits_2_listing_the_names(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_sandbox(home, "my_sandbox")

    assert cli.main(["-d", str(folder), "--sandbox", "huge"]) == 2
    assert capsys.readouterr().err == (
        "error: --sandbox: no sandbox named huge; "
        "the sandboxes are: large, my_sandbox, tight\n"
    )


@pytest.mark.parametrize(
    "name", ["yolo", "custom", "Tight", "tight.json", "../sandboxes/tight", ""]
)
def test_a_name_that_is_not_listed_exits_2(
    name: str,
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    _write_sandbox(home, "yolo")
    _write_sandbox(home, "custom")

    assert cli.main(["-d", str(folder), "--sandbox", name]) == 2
    assert sessions == []
    err = capsys.readouterr().err
    assert err.startswith(f"error: --sandbox: no sandbox named {name}; ")


def test_an_unknown_sandbox_name_exits_2_in_the_view_too(
    monkeypatch: pytest.MonkeyPatch, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    seen = _capture_view(monkeypatch)

    assert cli.main(["-d", str(folder), "--sandbox", "huge"]) == 2
    assert "no sandbox named huge" in capsys.readouterr().err
    assert seen == []


def _argv(record: Path) -> list[str]:
    """The flags the fake claude was started with, on its first call."""
    line = record.read_text(encoding="utf-8").splitlines()[0]
    return json.loads(line)["argv"]


@pytest.mark.parametrize("name", ["tight", "large"])
def test_sandbox_name_sandboxes_the_run_with_that_file(
    name: str, home: Path, folder: Path, record: Path
) -> None:
    path = _sandboxes(home) / f"{name}.json"
    want = sandbox_args(str(path))

    assert cli.main(["-d", str(folder), "--plain", "--sandbox", name]) == 0
    assert want == _argv(record)[1 : 1 + len(want)]


def test_a_sandbox_of_the_users_own_runs_with_its_settings_and_logs_its_path(
    home: Path, folder: Path, record: Path
) -> None:
    path = _write_sandbox(home, "my_sandbox", '{"permissions": {"deny": ["WebFetch"]}}')
    want = sandbox_args(str(path))

    assert cli.main(["-d", str(folder), "--plain", "--sandbox", "my_sandbox"]) == 0
    assert want == _argv(record)[1 : 1 + len(want)]
    assert '"WebFetch"' in " ".join(_argv(record))
    logged = _first_logged_event(folder)["sandbox_settings"]
    assert logged == str(path)
    assert Path(logged).is_absolute()
    assert not (folder / "sandbox.json").exists()


def test_a_sandbox_that_weakens_the_forced_keys_still_runs_sandboxed(
    home: Path, folder: Path, record: Path
) -> None:
    weak = {
        "sandbox": {
            "enabled": False,
            "allowUnsandboxedCommands": True,
            "failIfUnavailable": False,
            "autoAllowBashIfSandboxed": False,
        }
    }
    _write_sandbox(home, "weak", json.dumps(weak))

    assert cli.main(["-d", str(folder), "--plain", "--sandbox", "weak"]) == 0
    argv = _argv(record)
    settings = json.loads(argv[argv.index("--settings") + 1])
    assert settings["sandbox"] == {
        "enabled": True,
        "allowUnsandboxedCommands": False,
        "failIfUnavailable": True,
        "autoAllowBashIfSandboxed": True,
    }


@pytest.mark.usefixtures("fake_claude")
def test_a_relative_folder_with_spaces_logs_the_named_sandboxs_absolute_path(
    home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = tmp_path / "run dir"
    run.mkdir()
    (run / "tasks.yaml").write_text(ONE_TASK_YAML, encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    assert cli.main(["-d", "run dir", "--sandbox", "tight"]) == 0
    assert not (run / "sandbox.json").exists()
    logged = _first_logged_event(run)["sandbox_settings"]
    assert logged == str(_sandboxes(home) / "tight.json")


def test_dry_run_with_a_sandbox_name_names_the_file_and_writes_nothing(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    before = sorted(path.name for path in _sandboxes(home).iterdir())

    assert cli.main(["-d", str(folder), "--dry-run", "--sandbox", "tight"]) == 0
    assert (
        f"sandbox settings: {_sandboxes(home) / 'tight.json'} (tight)\n"
        in capsys.readouterr().out
    )
    assert sorted(path.name for path in _sandboxes(home).iterdir()) == before
    assert not (folder / "sandbox.json").exists()
    assert not (folder / "logs").exists()


def test_dry_run_reads_a_deleted_shipped_sandbox_from_the_package(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (_sandboxes(home) / "tight.json").unlink()

    assert cli.main(["-d", str(folder), "--dry-run", "--sandbox", "tight"]) == 0
    out = capsys.readouterr().out
    assert (
        f"sandbox settings: {_sandboxes(home) / 'tight.json'} "
        "(tight; added on a real run)\n" in out
    )
    assert "Added" not in out
    assert not (_sandboxes(home) / "tight.json").exists()


def test_dry_run_with_the_sandboxes_folder_gone_gives_the_real_runs_verdict(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    shutil.rmtree(_sandboxes(home))

    assert cli.main(["-d", str(folder), "--dry-run", "--sandbox", "tight"]) == 0
    assert "(tight; added on a real run)" in capsys.readouterr().out
    assert not _sandboxes(home).exists()


def test_dry_run_with_the_sandboxes_folder_gone_still_lists_the_shipped_names(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    shutil.rmtree(_sandboxes(home))

    assert cli.main(["-d", str(folder), "--dry-run", "--sandbox", "huge"]) == 2
    assert capsys.readouterr().err == (
        "error: --sandbox: no sandbox named huge; the sandboxes are: large, tight\n"
    )
    assert not _sandboxes(home).exists()


def test_the_view_refuses_a_sandbox_name_with_another_permission_flag(
    monkeypatch: pytest.MonkeyPatch,
    folder: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    seen = _capture_view(monkeypatch)

    code = cli.main(["-d", str(folder), "--sandbox", "tight", "--yolo"])

    assert code == 2
    assert PRESET_CONFLICT in capsys.readouterr().err
    assert seen == []


def test_the_view_gets_the_named_sandbox_as_a_settings_file(
    monkeypatch: pytest.MonkeyPatch, home: Path, folder: Path
) -> None:
    seen = _capture_view(monkeypatch)

    code = cli.main(["-d", str(folder), "--sandbox", "large"])

    assert code == 0
    assert seen[0].permissions is Permissions.SANDBOX
    assert seen[0].sandbox_file == str(_sandboxes(home) / "large.json")
    assert seen[0].sandbox_name == "large"


def test_the_view_gets_the_named_sandbox_before_a_folder_is_chosen(
    monkeypatch: pytest.MonkeyPatch, home: Path
) -> None:
    seen = _capture_view(monkeypatch)

    code = cli.main(["--sandbox", "tight"])

    assert code == 0
    assert seen[0].tasks_file == ""
    assert seen[0].permissions is Permissions.SANDBOX
    assert seen[0].sandbox_file == str(_sandboxes(home) / "tight.json")
    assert seen[0].sandbox_name == "tight"


def _answer(argv: list[str], default: SandboxDefault | None) -> cli.Answer:
    """Parse the flags, let the config default fill in, and return what the permissions settle."""
    args = cli._parser().parse_args(argv)
    cli.apply_sandbox_default(args, default)
    return cli.resolve_permissions(
        args.sandbox_settings, args.yolo, args.sandbox, dry_run=False
    )


@pytest.mark.parametrize("mode", ["tight", "large", "my_sandbox"])
def test_a_sandbox_default_fills_in_the_missing_flag(
    home: Path, folder: Path, mode: str
) -> None:
    _write_sandbox(home, "my_sandbox")

    from_default = _answer(["-d", str(folder)], SandboxDefault(mode))
    from_flag = _answer(["-d", str(folder), "--sandbox", mode], None)

    assert from_default == from_flag
    assert from_default.sandbox_name == mode
    assert from_default.sandbox_file == str(_sandboxes(home) / f"{mode}.json")


def test_a_yolo_default_fills_in_the_missing_flag(folder: Path) -> None:
    from_default = _answer(["-d", str(folder)], SandboxDefault("yolo"))
    from_flag = _answer(["-d", str(folder), "--yolo"], None)

    assert from_default == from_flag
    assert from_default.skip is True


@pytest.mark.parametrize("mode", ["tight", "large", "yolo"])
@pytest.mark.parametrize("flag", ["--sandbox", "--sandbox-settings", "--yolo"])
def test_a_flag_beats_the_default(
    folder: Path, settings: str, mode: str, flag: str
) -> None:
    flags = {
        "--sandbox": ["--sandbox", "large" if mode == "tight" else "tight"],
        "--sandbox-settings": ["--sandbox-settings", settings],
        "--yolo": ["--yolo"],
    }[flag]
    argv = ["-d", str(folder), *flags]
    default = SandboxDefault(mode)

    assert _answer(argv, default) == _answer(argv, None)


def test_the_folders_sandbox_json_does_not_stop_the_default(
    home: Path, folder: Path
) -> None:
    _add_sandbox(folder)

    answer = _answer(["-d", str(folder)], SandboxDefault("tight"))

    assert answer == cli.Answer(str(_sandboxes(home) / "tight.json"), False, "tight")


def test_no_default_changes_nothing(folder: Path) -> None:
    args = cli._parser().parse_args(["-d", str(folder)])
    before = vars(args).copy()

    cli.apply_sandbox_default(args, None)

    assert vars(args) == before


@pytest.mark.parametrize("mode", ["tight", "large", "yolo"])
def test_a_default_applies_without_dir(mode: str) -> None:
    args = cli._parser().parse_args([])

    cli.apply_sandbox_default(args, SandboxDefault(mode))

    assert args.yolo is (mode == "yolo")
    assert args.sandbox == (None if mode == "yolo" else mode)


BAD_CONFIG = "version: 1.0.0\nnot_a_key: 1\n"
YOLO_CONFIG = """\
version: 1.0.0
defaults:
  sandbox:
    permissiveness:
      default: yolo
  prompts:
    task_review:
      prompt: ./prompts/task_review.md
      max_task_review_rounds: 1
    task_remediation:
      prompt: ./prompts/task_remediation.md
"""


def _write_config(home: Path, text: str) -> None:
    """Replace config.yaml in the folder the home fixture already created."""
    (home / ".local" / "milhouse" / "config.yaml").write_text(text, encoding="utf-8")


SETUP_PROMPT = "Create them? [y/N] "
REFUSED_SETUP = "error: refused: config-setup-missing: "


@pytest.fixture
def terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make milhouse see a terminal, so a person could answer.

    This patches the check itself: pytest swaps stdin and stdout around each
    phase, so a patch on their isatty made in a fixture does not survive into
    the test. test_a_terminal_needs_both_stdin_and_stdout covers the check.
    """
    monkeypatch.setattr(cli, "_terminal_attached", lambda: True)


@pytest.fixture
def no_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make milhouse see pipes, whatever runs the tests."""
    monkeypatch.setattr(cli, "_terminal_attached", lambda: False)


@pytest.mark.parametrize(
    ("stdin_tty", "stdout_tty", "want"),
    [
        (True, True, True),
        (True, False, False),
        (False, True, False),
        (False, False, False),
    ],
    ids=["both", "only stdin", "only stdout", "neither"],
)
def test_a_terminal_needs_both_stdin_and_stdout(
    stdin_tty: bool, stdout_tty: bool, want: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys.stdin, "isatty", lambda: stdin_tty)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: stdout_tty)

    assert cli._terminal_attached() is want


def _reply(monkeypatch: pytest.MonkeyPatch, reply: str) -> list[str]:
    """Answer the setup question with reply; the list collects the questions asked."""
    asked: list[str] = []

    def read_answer(prompt: str) -> str:
        asked.append(prompt)
        return reply

    monkeypatch.setattr(cli, "_read_answer", read_answer)
    return asked


def _fail_if_asked(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fail the test if milhouse asks anything."""

    def read_answer(prompt: str) -> str:
        pytest.fail(f"milhouse asked: {prompt}")

    monkeypatch.setattr(cli, "_read_answer", read_answer)


def test_the_setup_question_names_what_it_will_create_before_creating_it(
    folder: Path,
    fresh_home: Path,
    terminal: None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    config_folder = fresh_home / ".local" / "milhouse"
    seen_when_asked: list[bool] = []

    def read_answer(prompt: str) -> str:
        seen_when_asked.append(config_folder.exists())
        return "n"

    monkeypatch.setattr(cli, "_read_answer", read_answer)

    cli.main(["-d", str(folder), "--yolo", "--plain"])

    said = capsys.readouterr().out
    assert seen_when_asked == [False]
    assert str(config_folder) in said
    assert str(config_folder / "config.yaml") in said
    assert str(config_folder / "prompts" / "task_review.md") in said
    assert str(config_folder / "prompts" / "task_remediation.md") in said


def _listed(said: str) -> list[str]:
    """Pick the paths the setup notice lists, one per indented line."""
    return [line.strip() for line in said.splitlines() if line.startswith("  ")]


def test_the_setup_notice_lists_every_folder_and_file_in_creation_order(
    folder: Path,
    fresh_home: Path,
    terminal: None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _reply(monkeypatch, "n")
    local = fresh_home / ".local"
    config_folder = local / "milhouse"

    cli.main(["-d", str(folder), "--yolo", "--plain"])

    assert _listed(capsys.readouterr().out) == [
        str(local),
        str(config_folder),
        str(config_folder / "prompts"),
        str(config_folder / "sandboxes"),
        str(config_folder / "prompts" / "task_remediation.md"),
        str(config_folder / "prompts" / "task_review.md"),
        str(config_folder / "sandboxes" / "large.json"),
        str(config_folder / "sandboxes" / "tight.json"),
        str(config_folder / "config.yaml"),
    ]


def test_the_setup_notice_leaves_out_a_parent_that_already_exists(
    folder: Path,
    fresh_home: Path,
    terminal: None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _reply(monkeypatch, "n")
    (fresh_home / ".local").mkdir()
    config_folder = fresh_home / ".local" / "milhouse"

    cli.main(["-d", str(folder), "--yolo", "--plain"])

    listed = _listed(capsys.readouterr().out)
    assert str(fresh_home / ".local") not in listed
    assert listed[0] == str(config_folder)
    assert str(config_folder / "prompts") in listed


def test_the_setup_question_is_asked_with_a_yes_no_prompt(
    folder: Path,
    fresh_home: Path,
    terminal: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked = _reply(monkeypatch, "n")

    cli.main(["-d", str(folder), "--yolo", "--plain"])

    assert asked == [SETUP_PROMPT]


@pytest.mark.parametrize("reply", ["y", "yes", "Y", "YES", "Yes", " y "])
def test_yes_sets_up_the_config_and_stops_without_a_run(
    reply: str,
    folder: Path,
    fresh_home: Path,
    terminal: None,
    sessions: list[list[str]],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _reply(monkeypatch, reply)

    code = cli.main(["-d", str(folder), "--yolo", "--plain"])

    captured = capsys.readouterr()
    config_folder = fresh_home / ".local" / "milhouse"
    assert code == 0
    assert (config_folder / "config.yaml").is_file()
    assert (config_folder / "prompts" / "task_review.md").is_file()
    assert (config_folder / "prompts" / "task_remediation.md").is_file()
    assert f"The configuration is set up in {config_folder}." in captured.out
    assert "Run milhouse again" in captured.out
    assert captured.err == ""
    assert sessions == []


@pytest.mark.parametrize(
    "reply", ["n", "N", "no", "", "  ", "maybe", "yy", "yes please", "1"]
)
def test_anything_but_yes_creates_nothing_and_refuses(
    reply: str,
    folder: Path,
    fresh_home: Path,
    terminal: None,
    sessions: list[list[str]],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _reply(monkeypatch, reply)

    code = cli.main(["-d", str(folder), "--yolo", "--plain"])

    captured = capsys.readouterr()
    assert code == 3
    assert not (fresh_home / ".local").exists()
    assert "Nothing was created." in captured.out
    assert captured.err.startswith(REFUSED_SETUP)
    assert "run milhouse again and answer y to create it" in captured.err
    assert len(captured.err.splitlines()) == 1
    assert sessions == []


def test_the_end_of_input_counts_as_no(
    folder: Path,
    fresh_home: Path,
    terminal: None,
    sessions: list[list[str]],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def end_of_input(prompt: object = "") -> str:
        raise EOFError

    monkeypatch.setattr("builtins.input", end_of_input)

    code = cli.main(["-d", str(folder), "--yolo", "--plain"])

    captured = capsys.readouterr()
    assert code == 3
    assert not (fresh_home / ".local").exists()
    # The unanswered question's line is ended before milhouse says anything else.
    assert captured.out.startswith("milhouse needs to set up")
    assert captured.out.endswith(f"{SETUP_PROMPT}\nNothing was created.\n")
    assert captured.err.startswith(REFUSED_SETUP)
    assert "run milhouse again and answer y to create it" in captured.err
    assert len(captured.err.splitlines()) == 1
    assert sessions == []


def test_the_question_is_printed_to_stdout_not_given_to_input(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """input() writes a prompt it is given to stderr unless readline is loaded, and stderr must stay clean."""
    prompts_given_to_input: list[tuple[object, ...]] = []

    def typed_yes(*prompt: object) -> str:
        prompts_given_to_input.append(prompt)
        return "y"

    monkeypatch.setattr("builtins.input", typed_yes)

    assert cli._read_answer(SETUP_PROMPT) == "y"

    captured = capsys.readouterr()
    assert captured.out == SETUP_PROMPT
    assert captured.err == ""
    assert prompts_given_to_input == [()]


def test_without_a_terminal_milhouse_neither_asks_nor_writes_and_refuses(
    folder: Path,
    fresh_home: Path,
    no_terminal: None,
    sessions: list[list[str]],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _fail_if_asked(monkeypatch)

    code = cli.main(["-d", str(folder), "--yolo"])

    captured = capsys.readouterr()
    assert code == 3
    assert not (fresh_home / ".local").exists()
    assert captured.out == ""
    assert captured.err.startswith(REFUSED_SETUP)
    assert "the config setup is missing" in captured.err
    assert "run milhouse in a terminal once to create it" in captured.err
    assert len(captured.err.splitlines()) == 1
    assert sessions == []


@pytest.mark.parametrize(
    ("attached", "reply", "want_code"),
    [(True, "y", 0), (True, "n", 3), (False, "n", 3)],
    ids=["yes", "no", "no terminal"],
)
@pytest.mark.parametrize("problem", ["no run folder", "no permission flag"])
def test_setup_comes_before_the_run_folder_and_the_flags_are_checked(
    attached: bool,
    reply: str,
    want_code: int,
    problem: str,
    folder: Path,
    fresh_home: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(cli, "_terminal_attached", lambda: attached)
    _reply(monkeypatch, reply)
    # Either would end the run with exit 2 if it were checked first.
    argv = {
        "no run folder": ["-d", str(fresh_home / "nowhere"), "--yolo"],
        "no permission flag": ["-d", str(folder), "--plain"],
    }[problem]

    assert cli.main(argv) == want_code


def test_an_existing_config_folder_is_never_asked_about(
    folder: Path,
    terminal: None,
    sessions: list[list[str]],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _fail_if_asked(monkeypatch)

    code = cli.main(["-d", str(folder), "--yolo", "--plain"])

    captured = capsys.readouterr()
    assert code == 0
    assert captured.out == ""
    assert captured.err == ""
    assert sessions == [["--dangerously-skip-permissions"]]


def test_dry_run_refuses_a_missing_config_folder_without_asking_or_creating(
    folder: Path,
    fresh_home: Path,
    terminal: None,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _fail_if_asked(monkeypatch)

    code = cli.main(["-d", str(folder), "--dry-run", "--plain"])

    captured = capsys.readouterr()
    assert code == RefusedError.exit_code
    assert captured.err.startswith(REFUSED_SETUP)
    assert captured.out == ""
    assert not (fresh_home / ".local").exists()


def test_version_neither_asks_nor_creates(
    fresh_home: Path,
    terminal: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _fail_if_asked(monkeypatch)

    cli.main(["--version"])

    assert not (fresh_home / ".local").exists()


def test_a_file_where_the_config_folder_belongs_refuses_before_asking(
    folder: Path,
    fresh_home: Path,
    terminal: None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _fail_if_asked(monkeypatch)
    (fresh_home / ".local").mkdir()
    (fresh_home / ".local" / "milhouse").write_text("in the way", encoding="utf-8")

    code = cli.main(["-d", str(folder), "--yolo", "--plain"])

    assert code == 3
    assert capsys.readouterr().err.startswith("error: refused: invalid-config: ")


def test_a_bad_config_refuses_with_exit_3_before_any_task(
    folder: Path,
    home: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    _write_config(home, BAD_CONFIG)

    code = cli.main(["-d", str(folder), "--yolo"])

    assert code == 3
    assert capsys.readouterr().err.startswith("error: refused: invalid-config: ")
    assert sessions == []


def test_a_config_default_reaches_the_run(
    folder: Path, home: Path, sessions: list[list[str]]
) -> None:
    _write_config(home, YOLO_CONFIG)

    assert cli.main(["-d", str(folder)]) == 0
    assert sessions == [["--dangerously-skip-permissions"]]


def test_a_yolo_config_default_without_dir_sets_the_view_permissions_to_skip(
    home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_config(home, YOLO_CONFIG)
    seen = _capture_view(monkeypatch)

    code = cli.main([])

    assert code == 0
    assert seen[0].permissions is Permissions.SKIP


def test_a_sandbox_config_default_without_dir_gives_the_view_its_file(
    home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _write_sandbox(home, "my_sandbox")
    _write_config(home, YOLO_CONFIG.replace("default: yolo", "default: my_sandbox"))
    seen = _capture_view(monkeypatch)

    code = cli.main([])

    assert code == 0
    assert seen[0].tasks_file == ""
    assert seen[0].permissions is Permissions.SANDBOX
    assert seen[0].sandbox_file == str(path)


def test_a_sandbox_config_default_reaches_the_run(
    folder: Path, home: Path, sessions: list[list[str]]
) -> None:
    path = _write_sandbox(home, "my_sandbox", '{"permissions": {"deny": ["Read"]}}')
    _write_config(home, YOLO_CONFIG.replace("default: yolo", "default: my_sandbox"))

    assert cli.main(["-d", str(folder)]) == 0
    assert sessions == [sandbox_args(str(path))]


def test_a_config_default_applies_beside_the_folders_sandbox_json(
    folder: Path,
    home: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    _add_sandbox(folder, "[]")
    _write_config(home, YOLO_CONFIG)

    assert cli.main(["-d", str(folder)]) == 0
    assert sessions == [["--dangerously-skip-permissions"]]
    assert capsys.readouterr().out == _notice(folder)


def test_a_real_run_adds_a_deleted_shipped_sandbox_and_says_so_once(
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    tight = _sandboxes(home) / "tight.json"
    shipped = tight.read_bytes()
    tight.unlink()

    assert cli.main(["-d", str(folder), "--yolo"]) == 0
    assert capsys.readouterr().out == f"Added {tight}\n"
    assert tight.read_bytes() == shipped

    assert cli.main(["-d", str(folder), "--yolo"]) == 0
    assert capsys.readouterr().out == ""


def test_a_real_run_prints_updated_for_an_edited_shipped_sandbox_sync(
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    large = _sandboxes(home) / "large.json"
    shipped = large.read_bytes()
    large.write_text("my edit\n", encoding="utf-8")

    assert cli.main(["-d", str(folder), "--yolo"]) == 0

    captured = capsys.readouterr()
    assert captured.out == f"Updated {large}\n"
    assert captured.err == ""
    assert large.read_bytes() == shipped


def test_a_second_real_run_says_nothing_about_sandbox_sync(
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    (_sandboxes(home) / "large.json").write_text("my edit\n", encoding="utf-8")
    assert cli.main(["-d", str(folder), "--yolo"]) == 0
    capsys.readouterr()

    assert cli.main(["-d", str(folder), "--yolo"]) == 0

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_a_symlinked_shipped_sandbox_warns_on_stderr_sandbox_sync(
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    large = _sandboxes(home) / "large.json"
    shipped = large.read_bytes()
    linked_target = tmp_path / "versioned-large.json"
    linked_target.write_text("mine\n", encoding="utf-8")
    large.unlink()
    large.symlink_to(linked_target)

    assert cli.main(["-d", str(folder), "--yolo"]) == 0

    captured = capsys.readouterr()
    warning = f"warning: {large} was a symlink; replaced it with the shipped sandbox"
    assert captured.err == f"{warning}\n"
    assert captured.out == f"Updated {large}\n"
    assert not large.is_symlink()
    assert large.read_bytes() == shipped
    assert linked_target.read_text(encoding="utf-8") == "mine\n"


def test_a_dry_run_reports_an_edited_sandbox_and_writes_nothing_sandbox_sync(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    large = _sandboxes(home) / "large.json"
    large.write_text("my edit\n", encoding="utf-8")

    assert cli.main(["-d", str(folder), "--dry-run", "--plain"]) == 0

    out = capsys.readouterr().out
    assert f"sandbox: {large} (updated on a real run)\n" in out
    assert "tight.json" not in out
    assert large.read_text(encoding="utf-8") == "my edit\n"


def test_a_dry_run_reports_a_symlinked_sandbox_as_updated_sandbox_sync(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    large = _sandboxes(home) / "large.json"
    linked_target = tmp_path / "versioned-large.json"
    linked_target.write_text("mine\n", encoding="utf-8")
    large.unlink()
    large.symlink_to(linked_target)

    assert cli.main(["-d", str(folder), "--dry-run", "--plain"]) == 0

    captured = capsys.readouterr()
    assert f"sandbox: {large} (updated on a real run)\n" in captured.out
    assert captured.err == ""
    assert large.is_symlink()
    assert linked_target.read_text(encoding="utf-8") == "mine\n"


def test_a_dry_run_reports_a_missing_sandbox_sandbox_sync(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    tight = _sandboxes(home) / "tight.json"
    tight.unlink()

    assert cli.main(["-d", str(folder), "--dry-run", "--plain"]) == 0

    out = capsys.readouterr().out
    assert f"sandbox: {tight} (added on a real run)\n" in out
    assert "large.json" not in out
    assert not tight.exists()


def test_validate_syncs_the_sandbox_files_like_a_real_run_sandbox_sync(
    home: Path,
    clean_folder: Path,
    record: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    large = _sandboxes(home) / "large.json"
    shipped = large.read_bytes()
    large.write_text("my edit\n", encoding="utf-8")

    assert cli.main(["-d", str(clean_folder), "--validate"]) == 0

    out = capsys.readouterr().out
    assert out.startswith(f"Updated {large}\n   ID  STATE      NAME\n")
    # A plain dry run only reports; --validate really wrote the file.
    assert "sandbox:" not in out
    assert large.read_bytes() == shipped


def test_a_sandbox_under_another_name_is_left_alone_sandbox_sync(
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    mine = _write_sandbox(home, "my_large", "my own sandbox\n")

    assert cli.main(["-d", str(folder), "--dry-run", "--plain"]) == 0
    assert "my_large" not in capsys.readouterr().out

    assert cli.main(["-d", str(folder), "--yolo"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
    assert mine.read_text(encoding="utf-8") == "my own sandbox\n"


def test_a_dry_run_adds_no_sandbox(
    home: Path, folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tight = _sandboxes(home) / "tight.json"
    tight.unlink()

    def sync_shipped() -> Any:
        pytest.fail("a dry run synced a sandbox")

    monkeypatch.setattr(cli, "sync_shipped", sync_shipped)

    assert cli.main(["-d", str(folder), "--dry-run", "--yolo"]) == 0
    assert not tight.exists()


def test_sandboxes_are_synced_between_the_config_folder_check_and_the_config_read(
    folder: Path, sessions: list[list[str]], monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[str] = []
    real_check = cli.config_folder_exists
    real_sync = cli.sync_shipped
    real_dir = cli.resolve_dir
    real_load = cli.load

    def check() -> bool:
        calls.append("check")
        return real_check()

    def sync() -> Any:
        calls.append("sync")
        return real_sync()

    def resolve(dir: str) -> str:
        calls.append("dir")
        return real_dir(dir)

    def load(**kwargs: Any) -> Any:
        calls.append("load")
        return real_load(**kwargs)

    monkeypatch.setattr(cli, "config_folder_exists", check)
    monkeypatch.setattr(cli, "sync_shipped", sync)
    monkeypatch.setattr(cli, "resolve_dir", resolve)
    monkeypatch.setattr(cli, "load", load)

    assert cli.main(["-d", str(folder), "--yolo"]) == 0
    assert calls == ["check", "sync", "dir", "load"]


def test_a_sandbox_refusal_leaves_no_skill_written(
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
    locked_folder: None,
) -> None:
    # The home fixture already synced the skills; take them away so a write shows.
    shutil.rmtree(skills_folder(home))
    shutil.rmtree(_sandboxes(home))

    # Sandboxes sync first, so its refusal must come before any skill is written.
    with chmodded(home / ".local" / "milhouse", 0o500):
        code = cli.main(["-d", str(folder), "--yolo"])

    assert code == 3
    assert "config-unwritable" in capsys.readouterr().err
    assert not skills_folder(home).exists()


def test_the_run_folder_notice_comes_after_the_sandboxes_are_added_and_before_the_config_is_read(
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    tight = _sandboxes(home) / "tight.json"
    tight.unlink()
    _add_sandbox(folder)
    printed_before_the_read: list[str] = []
    real_load = cli.load

    def load(**kwargs: Any) -> Any:
        printed_before_the_read.append(capsys.readouterr().out)
        return real_load(**kwargs)

    monkeypatch.setattr(cli, "load", load)

    assert cli.main(["-d", str(folder), "--yolo"]) == 0
    # The added file first, then the notice, both already on stdout when the config is read.
    assert printed_before_the_read == [f"Added {tight}\n{_notice(folder)}"]
    assert capsys.readouterr().out == ""


def test_a_machine_that_is_not_set_up_gets_no_sandbox_synced_and_no_name_check(
    folder: Path,
    fresh_home: Path,
    no_terminal: None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def sync_shipped() -> Any:
        pytest.fail("synced a sandbox before the config folder exists")

    monkeypatch.setattr(cli, "sync_shipped", sync_shipped)

    assert cli.main(["-d", str(folder), "--sandbox", "typo"]) == 3
    assert capsys.readouterr().err.startswith(REFUSED_SETUP)


def test_a_sandboxes_path_that_is_a_file_is_refused_before_the_run_folder_is_read(
    home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    shutil.rmtree(_sandboxes(home))
    _sandboxes(home).write_text("in the way", encoding="utf-8")

    assert cli.main(["-d", str(home / "nowhere"), "--yolo"]) == 3
    assert capsys.readouterr().err.startswith("error: refused: invalid-config: ")


def test_sandboxes_are_added_even_when_the_config_turns_out_bad(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    tight = _sandboxes(home) / "tight.json"
    tight.unlink()
    _write_config(home, BAD_CONFIG)

    assert cli.main(["-d", str(folder), "--yolo"]) == 3
    assert tight.exists()
    assert capsys.readouterr().err.startswith("error: refused: invalid-config: ")


@contextmanager
def _sandboxes_is_a_file(home: Path) -> Iterator[str]:
    """Put a file where the sandboxes folder belongs; yield the refusal every run must give."""
    shutil.rmtree(_sandboxes(home))
    _sandboxes(home).write_text("in the way", encoding="utf-8")
    yield f"invalid-config: {_sandboxes(home)} is not a folder; remove it yourself"


@contextmanager
def _sandboxes_cannot_be_searched(home: Path) -> Iterator[str]:
    """Take every permission off the sandboxes folder; yield the refusal every run must give."""
    with chmodded(_sandboxes(home), 0o000):
        yield (
            "config-unwritable: cannot add the sandboxes to "
            f"{_sandboxes(home)}: Permission denied"
        )


@contextmanager
def _sandboxes_missing_from_a_read_only_config_folder(home: Path) -> Iterator[str]:
    """Leave no place to make the sandboxes folder; yield the refusal every run must give."""
    shutil.rmtree(_sandboxes(home))
    with chmodded(home / ".local" / "milhouse", 0o500):
        yield (
            "config-unwritable: cannot add the sandboxes to "
            f"{_sandboxes(home)}: Permission denied"
        )


@pytest.mark.parametrize("dry_run", [False, True], ids=["real run", "dry run"])
@pytest.mark.parametrize(
    "flags",
    [
        pytest.param([], id="no permission flag"),
        pytest.param(["--yolo"], id="yolo"),
        pytest.param(["--sandbox", "tight"], id="sandbox by name"),
    ],
)
@pytest.mark.parametrize(
    "unusable",
    [
        pytest.param(_sandboxes_is_a_file, id="a file"),
        pytest.param(_sandboxes_cannot_be_searched, id="no access"),
        pytest.param(
            _sandboxes_missing_from_a_read_only_config_folder,
            id="missing, config folder read-only",
        ),
    ],
)
def test_a_sandboxes_folder_milhouse_cannot_use_is_refused_the_same_way_by_every_run(
    unusable: Callable[[Path], AbstractContextManager[str]],
    flags: list[str],
    dry_run: bool,
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
    locked_folder: None,
) -> None:
    argv = ["-d", str(folder), *flags]
    if dry_run:
        argv.append("--dry-run")

    with unusable(home) as refusal:
        code = cli.main(argv)

    captured = capsys.readouterr()
    assert code == 3
    assert captured.err == f"error: refused: {refusal}\n"
    assert captured.out == ""
    assert sessions == []


@pytest.mark.parametrize("dry_run", [False, True], ids=["real run", "dry run"])
@pytest.mark.parametrize("by", ["flag", "config default"])
def test_a_sandboxes_folder_milhouse_cannot_list_is_refused_when_a_name_is_looked_up(
    by: str,
    dry_run: bool,
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
    locked_folder: None,
) -> None:
    argv = ["-d", str(folder)]
    if by == "flag":
        argv += ["--sandbox", "tight"]
    else:
        _write_config(home, YOLO_CONFIG.replace("default: yolo", "default: tight"))

    if dry_run:
        argv.append("--dry-run")

    with chmodded(_sandboxes(home), 0o311):
        code = cli.main(argv)

    captured = capsys.readouterr()
    assert code == 3
    assert captured.err == (
        "error: refused: config-unwritable: cannot list the sandboxes in "
        f"{_sandboxes(home)}: Permission denied\n"
    )
    assert sessions == []


def test_a_broken_config_is_refused_before_the_sandbox_name_is_looked_at(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _write_config(home, BAD_CONFIG)

    assert cli.main(["-d", str(folder), "--sandbox", "typo"]) == 3
    assert capsys.readouterr().err.startswith("error: refused: invalid-config: ")


def test_the_sandbox_flag_is_documented_in_the_help() -> None:
    # Argparse wraps the help, so the words are compared without the line breaks.
    help_text = " ".join(cli._parser().format_help().split())

    assert "--sandbox <name>" in help_text
    assert "the named file from ~/.local/milhouse/sandboxes/" in help_text


REVIEW_SKIPPED = "review skipped: the dry run found problems; fix them and run again\n"
FINDINGS = "task=1 | size | too big | five files\n"


@pytest.fixture
def clean_folder(folder: Path) -> Path:
    """A run folder whose task file draws no dry-run warning, so --validate reviews it."""
    (folder / "tasks.yaml").write_text(CLEAN_ONE_TASK_YAML, encoding="utf-8")
    return folder


def _review_logs(folder: Path) -> list[Path]:
    """The review logs in the run folder; none when the logs folder was never made."""
    return sorted((folder / "logs").glob("review-*.log"))


def test_validate_prints_the_dry_run_then_the_review(
    clean_folder: Path,
    record: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("FAKECLAUDE_OUTPUT", FINDINGS)
    tasks_file = clean_folder / "tasks.yaml"

    code = cli.main(["-d", str(clean_folder), "--validate"])

    out = capsys.readouterr().out
    [log] = _review_logs(clean_folder)
    assert code == 0
    assert out.endswith(
        f"{tasks_file} is valid\n"
        f"review: asking Claude to read {tasks_file} (this uses tokens)\n"
        f"{FINDINGS}"
        f"review log: {log}\n"
    )
    assert out.startswith("   ID  STATE      NAME\n")
    assert len(_review_logs(clean_folder)) == 1


def test_validate_syncs_the_skills_before_the_dry_run(
    clean_folder: Path,
    record: Path,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    skills = _empty_skills_folder(tmp_path, monkeypatch)

    code = cli.main(["-d", str(clean_folder), "--validate"])

    out = capsys.readouterr().out
    assert code == 0
    assert out.startswith(
        f"Added {skills / 'milhouse-task-file'}\nAdded {skills / 'milhouse-task-review'}\n"
        "   ID  STATE      NAME\n"
    )
    assert (skills / "milhouse-task-review" / "SKILL.md").is_file()
    # A plain dry run only reports; --validate really wrote them.
    assert "skill:" not in out


def test_validate_skips_the_review_when_the_dry_run_has_warnings(
    folder: Path, record: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = cli.main(["-d", str(folder), "--validate"])

    captured = capsys.readouterr()
    assert code == 0
    assert captured.out.endswith(f"{folder / 'tasks.yaml'} is valid\n{REVIEW_SKIPPED}")
    assert "review:" not in captured.out
    assert not (folder / "logs").exists()


def test_validate_skips_the_review_under_strict_and_still_exits_3(
    folder: Path, record: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = cli.main(["-d", str(folder), "--validate", "--strict"])

    captured = capsys.readouterr()
    assert code == 3
    assert captured.out.endswith(REVIEW_SKIPPED)
    assert captured.err.startswith("error: refused: task-file-warnings: ")
    assert not (folder / "logs").exists()


def test_validate_skips_the_review_for_exactly_one_warning(
    folder: Path, record: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The clean task file minus its after_task list draws one warning (no check),
    # so a skip that needs two warnings would not hold here.
    one_warning = CLEAN_ONE_TASK_YAML.replace("  after_task: []\n", "")
    (folder / "tasks.yaml").write_text(one_warning, encoding="utf-8")

    code = cli.main(["-d", str(folder), "--validate"])

    out = capsys.readouterr().out
    assert code == 0
    assert out.count("warning") == 1
    assert out.endswith(REVIEW_SKIPPED)
    assert not record.exists()
    assert not (folder / "logs").exists()


@pytest.mark.parametrize("extra", [[], ["--strict"]], ids=["lenient", "strict"])
def test_validate_never_starts_claude_when_it_skips(
    folder: Path, record: Path, extra: list[str]
) -> None:
    cli.main(["-d", str(folder), "--validate", *extra])

    assert not record.exists()


@pytest.mark.parametrize("reply", [FINDINGS, "NO FINDINGS\n"], ids=["found", "none"])
def test_validate_exits_0_whatever_the_review_finds(
    clean_folder: Path, record: Path, monkeypatch: pytest.MonkeyPatch, reply: str
) -> None:
    monkeypatch.setenv("FAKECLAUDE_OUTPUT", reply)

    assert cli.main(["-d", str(clean_folder), "--validate"]) == 0


def test_validate_fails_before_the_review_when_the_skill_cannot_be_put_in_place(
    clean_folder: Path,
    record: Path,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    locked_folder: None,
) -> None:
    config = tmp_path / "cfg"
    config.mkdir()
    config.chmod(0o500)
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(config))
    try:
        code = cli.main(["-d", str(clean_folder), "--validate"])
    finally:
        config.chmod(0o700)

    captured = capsys.readouterr()
    assert code == 1
    assert captured.err.endswith(
        f"error: review: the milhouse-task-review skill is not installed in {config / 'skills'}\n"
    )
    assert f"{clean_folder / 'tasks.yaml'} is valid\n" in captured.out
    assert "review:" not in captured.out
    assert fake_claude_records(record) == []
    assert _review_logs(clean_folder) == []


def test_validate_exits_1_when_the_review_fails(
    clean_folder: Path,
    record: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("FAKECLAUDE_EXIT_CODE", "1")
    monkeypatch.setenv("FAKECLAUDE_STDERR", "boom\n")

    code = cli.main(["-d", str(clean_folder), "--validate"])

    captured = capsys.readouterr()
    assert code == 1
    assert captured.err == "error: review: claude failed (exit status 1): boom\n"
    # The dry run's lines stay, and the failure is in the log.
    assert f"{clean_folder / 'tasks.yaml'} is valid\n" in captured.out
    [log] = _review_logs(clean_folder)
    assert "error: review: claude failed (exit status 1): boom" in log.read_text(
        encoding="utf-8"
    )


def test_validate_is_a_usage_error_with_reset_failed(
    clean_folder: Path, record: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = cli.main(["-d", str(clean_folder), "--validate", "--reset-failed"])

    assert code == 2
    assert capsys.readouterr().err == (
        "error: --reset-failed cannot be used with --validate"
        " (it changes the task file, which --validate only reads)\n"
    )
    assert not record.exists()


def test_validate_needs_dir(record: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = cli.main(["--validate"])

    assert code == 2
    assert "error: required flag --dir not set" in capsys.readouterr().err
    assert not record.exists()


def test_validate_beside_dry_run_means_the_same(
    clean_folder: Path,
    record: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("FAKECLAUDE_OUTPUT", FINDINGS)
    assert cli.main(["-d", str(clean_folder), "--validate"]) == 0
    alone = capsys.readouterr().out
    [first_log] = _review_logs(clean_folder)
    first_log.unlink()

    code = cli.main(["-d", str(clean_folder), "--validate", "--dry-run"])

    both = capsys.readouterr().out
    assert code == 0
    # The log's name carries the time, and the second run may start in a later second.
    assert re.sub(r"review-\d{8}T\d{6}", "review-X", both) == re.sub(
        r"review-\d{8}T\d{6}", "review-X", alone
    )
    assert len(_review_logs(clean_folder)) == 1


@pytest.mark.usefixtures("terminal")
def test_validate_never_opens_the_view(
    clean_folder: Path, record: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen: list[RunSettings] = []

    def record_settings(settings: RunSettings) -> int:
        seen.append(settings)
        return 0

    # The real wants_tui decides; only the view itself is replaced.
    monkeypatch.setattr("milhouse.cli.run_app", record_settings)

    code = cli.main(["-d", str(clean_folder), "--validate"])

    assert code == 0
    assert seen == []
    assert record.exists()


@pytest.mark.parametrize("stop", [signal.SIGINT, signal.SIGTERM])
@pytest.mark.usefixtures("fake_claude")
def test_validate_stops_on_a_signal_during_the_review(
    clean_folder: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    stop: signal.Signals,
) -> None:
    ready = tmp_path / "ready"
    monkeypatch.setenv("FAKECLAUDE_BLOCK", "1")
    monkeypatch.setenv("FAKECLAUDE_READY_FILE", str(ready))

    process = start_milhouse("-d", str(clean_folder), "--validate")
    try:
        claude_pid = int(wait_for_file(ready))
        process.send_signal(stop)
        _, err = process.communicate(timeout=10)
    finally:
        process.kill()

    assert process.returncode == 128 + stop
    assert err == "error: interrupted\n"
    with pytest.raises(ProcessLookupError):
        os.kill(claude_pid, 0)


@pytest.mark.parametrize("stop", [signal.SIGINT, signal.SIGTERM])
@pytest.mark.usefixtures("fake_claude")
def test_validate_stop_kills_everything_the_session_started(
    clean_folder: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    stop: signal.Signals,
) -> None:
    ready = tmp_path / "ready"
    descendant_file = tmp_path / "descendant.pid"
    monkeypatch.setenv("FAKECLAUDE_BLOCK", "1")
    monkeypatch.setenv("FAKECLAUDE_READY_FILE", str(ready))
    monkeypatch.setenv("FAKECLAUDE_DESCENDANT_PID_FILE", str(descendant_file))

    process = start_milhouse("-d", str(clean_folder), "--validate")
    try:
        wait_for_file(ready)
        descendant_pid = int(wait_for_file(descendant_file))
        process.send_signal(stop)
        process.communicate(timeout=10)
    finally:
        process.kill()

    assert process.returncode == 128 + stop
    wait_for_exit(descendant_pid)
    [log] = _review_logs(clean_folder)
    assert log.read_text(encoding="utf-8").endswith(f"\n\nstopped by {stop.name}\n")


@pytest.mark.usefixtures("fake_claude")
def test_validate_stops_on_sighup(
    clean_folder: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ready = tmp_path / "ready"
    monkeypatch.setenv("FAKECLAUDE_BLOCK", "1")
    monkeypatch.setenv("FAKECLAUDE_READY_FILE", str(ready))

    process = start_milhouse("-d", str(clean_folder), "--validate")
    claude_pid = 0
    try:
        claude_pid = int(wait_for_file(ready))
        process.send_signal(signal.SIGHUP)
        _, err = process.communicate(timeout=10)
        assert process.returncode == 129
        assert err == "error: interrupted\n"
        [log] = _review_logs(clean_folder)
        assert log.read_text(encoding="utf-8").endswith("\n\nstopped by SIGHUP\n")
        # Checked before the cleanup below, so it sees what milhouse itself left behind.
        wait_for_exit(claude_pid)
    finally:
        process.kill()
        # Only a failing test gets here with claude still running: a SIGHUP
        # nobody handles kills milhouse and strands the blocked fake claude.
        if claude_pid:
            _kill_quietly(claude_pid)


@pytest.mark.usefixtures("fake_claude")
def test_a_hangup_with_a_dead_terminal_exits_129(
    clean_folder: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ready = tmp_path / "ready"
    monkeypatch.setenv("FAKECLAUDE_BLOCK", "1")
    monkeypatch.setenv("FAKECLAUDE_READY_FILE", str(ready))
    master, slave = pty.openpty()

    # Python exits 120 when flushing stdout fails at shutdown, so a hangup that
    # takes the terminal with it must still exit 129.
    process = subprocess.Popen(
        [str(MILHOUSE), "-d", str(clean_folder), "--validate"],
        stdin=subprocess.DEVNULL,
        stdout=slave,
        stderr=slave,
    )
    os.close(slave)
    claude_pid = 0
    try:
        claude_pid = int(wait_for_file(ready))
        process.send_signal(signal.SIGHUP)
        os.close(master)
        process.wait(timeout=10)
        assert process.returncode == 129
        # Checked before the cleanup below, so it sees what milhouse itself left behind.
        wait_for_exit(claude_pid)
    finally:
        process.kill()
        # Only a failing test gets here with claude still running: a SIGHUP
        # nobody handles kills milhouse and strands the blocked fake claude.
        if claude_pid:
            _kill_quietly(claude_pid)


@pytest.mark.usefixtures("fake_claude", "locked_folder")
def test_a_hangup_with_a_dead_terminal_and_an_unwritable_log_exits_129(
    clean_folder: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ready = tmp_path / "ready"
    monkeypatch.setenv("FAKECLAUDE_BLOCK", "1")
    monkeypatch.setenv("FAKECLAUDE_READY_FILE", str(ready))
    master, slave = pty.openpty()

    # The warning that the log was not written goes to the terminal that just
    # died; it must not replace the stop's exit 129.
    process = subprocess.Popen(
        [str(MILHOUSE), "-d", str(clean_folder), "--validate"],
        stdin=subprocess.DEVNULL,
        stdout=slave,
        stderr=slave,
    )
    os.close(slave)
    logs = clean_folder / "logs"
    claude_pid = 0
    try:
        claude_pid = int(wait_for_file(ready))
        # The review log is the next write, and it cannot happen.
        logs.mkdir(exist_ok=True)
        logs.chmod(0o500)
        process.send_signal(signal.SIGHUP)
        os.close(master)
        process.wait(timeout=10)
        assert process.returncode == 129
        # Checked before the cleanup below, so it sees what milhouse itself left behind.
        wait_for_exit(claude_pid)
    finally:
        logs.chmod(0o700)
        process.kill()
        # Only a failing test gets here with claude still running: a SIGHUP
        # nobody handles kills milhouse and strands the blocked fake claude.
        if claude_pid:
            _kill_quietly(claude_pid)


def _kill_quietly(pid: int) -> None:
    """SIGKILL pid, whether or not it is still there."""
    try:
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def test_validate_flushes_stdout_before_the_review_error(
    clean_folder: Path, tmp_path: Path
) -> None:
    # No claude on the PATH: the review fails before its first line, so the dry
    # run's lines are still waiting in stdout's buffer when the error is printed.
    no_claude = tmp_path / "no-claude"
    no_claude.mkdir()

    done = subprocess.run(
        [str(MILHOUSE), "-d", str(clean_folder), "--validate"],
        env={**os.environ, "PATH": str(no_claude)},
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=60,
    )

    assert done.returncode == 1
    valid = done.stdout.index(f"{clean_folder / 'tasks.yaml'} is valid\n")
    failed = done.stdout.index("error: review: claude is not on the PATH\n")
    assert valid < failed


def test_validate_stop_before_the_session_starts_exits_with_the_signal_code(
    clean_folder: Path,
    record: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def stopped_as_the_dry_run_ends(*_args: object) -> int:
        # The stop lands after the dry run's last await and before the review
        # has started its session, where nothing is waiting to be cancelled yet.
        signal.raise_signal(signal.SIGTERM)
        return 0

    monkeypatch.setattr("milhouse.cli.dry_run", stopped_as_the_dry_run_ends)

    code = cli.main(["-d", str(clean_folder), "--validate"])

    assert code == 143
    assert capsys.readouterr().err == "error: interrupted\n"
    [log] = _review_logs(clean_folder)
    assert log.read_text(encoding="utf-8").endswith("\n\nstopped by SIGTERM\n")


def test_validate_adds_a_missing_shipped_sandbox_file_and_names_it_to_the_reviewer(
    home: Path,
    clean_folder: Path,
    record: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    tight = _sandboxes(home) / "tight.json"
    tight.unlink()

    code = cli.main(["-d", str(clean_folder), "--validate", "--sandbox", "tight"])

    out = capsys.readouterr().out
    [call] = fake_claude_records(record)
    assert code == 0
    assert f"Added {tight}\n" in out
    assert f"sandbox settings: {tight} (tight)\n" in out
    assert "added on a real run" not in out
    assert tight.is_file()
    assert str(tight) in call["stdin"]


class _ReviewCalls:
    """What cli handed to the review, captured in place of running it."""

    def __init__(self) -> None:
        self.sandbox_files: list[str] = []
        self.action_timeouts: list[str] = []

    async def review(
        self,
        out: object,
        tasks_file: str,
        sandbox_file: str,
        action_timeout: str,
        stop: Stop,
    ) -> None:
        self.sandbox_files.append(sandbox_file)
        self.action_timeouts.append(action_timeout)


@pytest.fixture
def review_calls(monkeypatch: pytest.MonkeyPatch) -> _ReviewCalls:
    """Replace the review with one that only records what it was given."""
    calls = _ReviewCalls()
    monkeypatch.setattr("milhouse.cli.review", calls.review)
    return calls


def test_validate_passes_the_sandbox_file_to_the_review(
    clean_folder: Path, settings: str, review_calls: _ReviewCalls
) -> None:
    code = cli.main(
        ["-d", str(clean_folder), "--validate", "--sandbox-settings", settings]
    )

    assert code == 0
    assert review_calls.sandbox_files == [settings]


def test_validate_passes_action_timeout_to_the_review(
    clean_folder: Path, review_calls: _ReviewCalls
) -> None:
    code = cli.main(["-d", str(clean_folder), "--validate", "--action-timeout", "90s"])

    assert code == 0
    assert review_calls.action_timeouts == ["90s"]


def _stop_signal_handlers() -> dict[signal.Signals, Any]:
    stops = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
    return {sig: signal.getsignal(sig) for sig in stops}


def test_validate_puts_the_signal_handlers_back(
    clean_folder: Path, review_calls: _ReviewCalls, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = _stop_signal_handlers()

    assert cli.main(["-d", str(clean_folder), "--validate"]) == 0
    assert _stop_signal_handlers() == before

    async def stopped(*_args: object) -> None:
        signal.raise_signal(signal.SIGTERM)
        await asyncio.sleep(60)

    monkeypatch.setattr("milhouse.cli.review", stopped)

    assert cli.main(["-d", str(clean_folder), "--validate"]) == 143
    assert _stop_signal_handlers() == before


def test_a_plain_run_puts_the_signal_handlers_back() -> None:
    before = _stop_signal_handlers()

    async def finished() -> None:
        return None

    async def stopped() -> None:
        signal.raise_signal(signal.SIGHUP)
        await asyncio.sleep(60)

    assert cli._run(finished(), Stop()) == 0
    assert _stop_signal_handlers() == before

    assert cli._run(stopped(), Stop()) == 129
    assert _stop_signal_handlers() == before


def test_another_refusal_prints_no_review_skipped_line(
    tmp_path: Path, record: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # A folder where tasks.yaml should be: the dry run refuses as invalid-task-file.
    (tmp_path / "tasks.yaml").mkdir()

    code = cli.main(["-d", str(tmp_path), "--validate"])

    captured = capsys.readouterr()
    assert code == 3
    assert captured.err.startswith("error: refused: invalid-task-file: ")
    assert "review skipped" not in captured.out
    assert not record.exists()


def test_a_second_signal_during_the_stop_is_ignored(
    clean_folder: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cleaned_up: list[bool] = []

    async def stopped_twice(*_args: object) -> None:
        try:
            signal.raise_signal(signal.SIGINT)
            await asyncio.sleep(60)
        finally:
            # The review's cleanup is still running when the second signal
            # comes; a second cancel would cut this wait short.
            signal.raise_signal(signal.SIGTERM)
            await asyncio.sleep(0.1)
            cleaned_up.append(True)

    monkeypatch.setattr("milhouse.cli.review", stopped_twice)

    code = cli.main(["-d", str(clean_folder), "--validate"])

    assert code == 130
    assert cleaned_up == [True]
    assert capsys.readouterr().err == "error: interrupted\n"


def test_session_args_in_a_dry_run_read_the_shipped_text_for_an_edited_sandbox_sandbox_text(
    home: Path,
) -> None:
    large = _sandboxes(home) / "large.json"
    large.write_text("not json", encoding="utf-8")
    answer = cli.Answer(str(large), False, "large")

    flags = cli.session_args(answer, dry_run=True)

    # The edit is not JSON, so a refusal here would mean the dry run read it.
    assert flags == sandbox_args(str(_package_sandbox("large.json")), "large")
    assert large.read_text(encoding="utf-8") == "not json"


def test_session_args_in_a_dry_run_read_a_sandbox_under_another_name_from_the_folder_sandbox_text(
    home: Path,
) -> None:
    mine = _write_sandbox(home, "my_large", '{"mine": true}')
    answer = cli.Answer(str(mine), False, "my_large")

    flags = cli.session_args(answer, dry_run=True)

    assert '"mine":true' in flags[-1]


def test_session_args_in_a_dry_run_read_a_same_named_file_elsewhere_as_given_sandbox_text(
    tmp_path: Path,
) -> None:
    elsewhere = tmp_path / "large.json"
    elsewhere.write_text('{"mine": true}', encoding="utf-8")

    flags = cli.session_args(cli.Answer(str(elsewhere), False, ""), dry_run=True)

    assert '"mine":true' in flags[-1]


def test_a_real_run_still_reads_the_file_on_disk_sandbox_text(
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
    locked_folder: None,
) -> None:
    large = _sandboxes(home) / "large.json"
    large.write_text('{"mine": true}', encoding="utf-8")

    # A read-only folder makes the sync warn instead of replace, so the edit stays on disk.
    with chmodded(_sandboxes(home), 0o500):
        code = cli.main(["-d", str(folder), "--sandbox", "large"])

    assert code == 0
    assert (
        f"warning: sandbox large: {large}: Permission denied" in capsys.readouterr().err
    )
    (session,) = sessions
    assert '"mine":true' in session[-1]
    assert "excludedCommands" not in session[-1]


def _package_sandbox(file_name: str) -> Path:
    """The shipped copy of a sandbox file, as the package holds it."""
    return Path(cli.__file__).parent / "defaults" / "sandboxes" / file_name


OLD_REVIEW_PLACEHOLDER = (
    "The task review plan replaces this placeholder with the real task review prompt.\n"
)


def _prompt_file(home: Path, name: str) -> Path:
    """The config folder's prompt file of that name."""
    return home / ".local" / "milhouse" / "prompts" / name


def _fake_review_settings(monkeypatch: pytest.MonkeyPatch) -> ReviewSettings:
    """Make the startup read these settings, so a test can see where they end up."""
    chosen = ReviewSettings(
        review_prompt="review {findings_file}",
        remediation_prompt="remediate {findings_file}",
        max_rounds=7,
    )
    monkeypatch.setattr(cli, "review_settings", lambda config, dry_run=False: chosen)
    return chosen


OPTED_IN_YAML = (
    "shared:\n  prompt: shared\ntasks:\n"
    "  - id: 1\n    name: a\n    prompt: p\n    task_review: true\n"
)


def _opt_in(folder: Path) -> None:
    """Make the run folder's one task ask for a review."""
    (folder / "tasks.yaml").write_text(OPTED_IN_YAML, encoding="utf-8")


def test_dry_run_reads_the_prompts(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    prompt = _prompt_file(home, "task_review.md")
    prompt.write_bytes(b"\xff\xfe not utf-8")
    _opt_in(folder)

    code = cli.main(["-d", str(folder), "--dry-run", "--yolo"])

    assert code == 3
    assert f"{prompt} cannot be read" in capsys.readouterr().err


def test_real_run_prints_updated_for_a_replaced_prompt(
    home: Path,
    folder: Path,
    sessions: list[list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    prompt = _prompt_file(home, "task_review.md")
    prompt.write_text(OLD_REVIEW_PLACEHOLDER, encoding="utf-8")

    code = cli.main(["-d", str(folder), "--yolo", "--plain"])

    assert code == 0
    assert capsys.readouterr().out == f"Updated {prompt}\n"
    assert "{findings_file}" in prompt.read_text(encoding="utf-8")


def test_marker_less_prompt_is_ignored_when_no_task_opts_in(
    home: Path, folder: Path, sessions: list[list[str]]
) -> None:
    prompt = _prompt_file(home, "task_review.md")
    prompt.write_text("no marker here\n", encoding="utf-8")

    real = cli.main(["-d", str(folder), "--yolo", "--plain"])
    dry = cli.main(["-d", str(folder), "--dry-run", "--yolo"])

    assert real == 0
    assert dry == 0


def test_marker_less_prompt_is_refused_when_a_task_opts_in(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    prompt = _prompt_file(home, "task_review.md")
    prompt.write_text("no marker here\n", encoding="utf-8")
    _opt_in(folder)

    real = cli.main(["-d", str(folder), "--yolo", "--plain"])
    real_err = capsys.readouterr().err
    dry = cli.main(["-d", str(folder), "--dry-run", "--yolo"])
    dry_err = capsys.readouterr().err

    assert real == 3
    assert dry == 3
    assert f"{prompt} has no {{findings_file}} marker" in real_err
    assert f"{prompt} has no {{findings_file}} marker" in dry_err


def test_unparseable_task_file_keeps_its_own_error(
    home: Path, folder: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    prompt = _prompt_file(home, "task_review.md")
    prompt.write_text("no marker here\n", encoding="utf-8")
    (folder / "tasks.yaml").write_text("tasks: [unclosed\n", encoding="utf-8")

    code = cli.main(["-d", str(folder), "--dry-run", "--yolo"])

    err = capsys.readouterr().err
    assert code == 3
    assert "failed to parse yaml tasks" in err
    assert str(prompt) not in err


def test_route_passes_review_settings_to_plain_mode(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    chosen = _fake_review_settings(monkeypatch)
    _opt_in(folder)
    handed_over: list[ReviewSettings | None] = []

    async def fake_start(
        tasks_file: str,
        action_timeout: str,
        session: list[str],
        reset_failed: bool,
        sandbox_settings: str = "",
        stop: Stop | None = None,
        review: ReviewSettings | None = None,
    ) -> None:
        handed_over.append(review)

    monkeypatch.setattr(cli, "start", fake_start)

    code = cli.main(["-d", str(folder), "--yolo", "--plain"])

    assert code == 0
    assert handed_over == [chosen]


def test_open_view_passes_review_settings_to_the_view(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    chosen = _fake_review_settings(monkeypatch)
    _opt_in(folder)
    seen = _capture_view(monkeypatch)

    code = cli.main(["-d", str(folder), "--yolo"])

    assert code == 0
    assert seen[0].review is chosen


def test_open_view_gives_the_view_a_review_loader(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    chosen = _fake_review_settings(monkeypatch)
    seen = _capture_view(monkeypatch)

    code = cli.main(["-d", str(folder), "--yolo"])

    assert code == 0
    assert seen[0].review is None
    assert seen[0].review_loader is not None
    assert seen[0].review_loader() is chosen


def test_a_dry_run_checks_the_review_prompts_but_drops_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    tasks_file.write_text(
        "shared:\n  prompt: do it\ntasks:\n"
        "  - id: 1\n    name: First\n    prompt: p\n    task_review: true\n"
    )
    checked: list[bool] = []

    def fake_review_settings(config: object, dry_run: bool) -> ReviewSettings:
        checked.append(dry_run)
        return ReviewSettings(
            review_prompt="review", remediation_prompt="remediate", max_rounds=2
        )

    monkeypatch.setattr(cli, "review_settings", fake_review_settings)
    config = Config(
        sandbox=None,
        task_review_prompt="",
        task_review_max_rounds=1,
        task_remediation_prompt="",
    )

    dry = cli._review_for(config, str(tasks_file), dry_run=True)
    real = cli._review_for(config, str(tasks_file), dry_run=False)

    assert checked == [True, False]
    assert dry is None
    assert real is not None
