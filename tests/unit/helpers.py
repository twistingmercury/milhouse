"""Helpers for the unit tests.

Plain functions live here and fixtures in conftest.py. pytest puts this folder
on sys.path for every run, so any test module can `from helpers import ...`.
Test modules never import each other.
"""

import asyncio
import errno
import json
import os
import signal
import stat
import subprocess
import sys
import time
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

from milhouse import tasks
from milhouse.config import ReviewSettings
from milhouse.engine import loop
from milhouse.engine.frontend import FrontEnd
from milhouse.engine.sandbox import bypass_args
from milhouse.engine.stop import Stop
from milhouse.errors import RunCancelledError
from milhouse.plain.frontend import PlainFrontEnd
from milhouse.tasks import RunResult, Shared, TaskList

SHARED = Shared(prompt="shared")
MILHOUSE = Path(sys.executable).parent / "milhouse"


def write_file(path: Path, content: str) -> str:
    """Write content to path and return the path as the text the command line takes."""
    path.write_text(content, encoding="utf-8")
    return str(path)


@contextmanager
def chmodded(path: Path, mode: int) -> Iterator[None]:
    """Give path a mode for the length of the block, then put the old mode back.

    The old mode comes back even when the block fails, so pytest can still
    remove the folder afterwards.
    """
    original = stat.S_IMODE(path.stat().st_mode)
    path.chmod(mode)
    try:
        yield
    finally:
        path.chmod(original)


def write_nested_file(path: Path, content: str) -> Path:
    """Write content to path, making its folders first, and return the path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def block_saving(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every save of a task file fail, for any user, root included.

    A read-only folder would not do: the release build runs the tests as root,
    which ignores folder permissions. The save still runs for real, writes its
    temporary file, and fails only at the final replace, so a save that wrote
    the target directly would not fail and the test using this would notice.
    """

    def refuse(src: object, dst: object) -> None:
        raise PermissionError(errno.EACCES, "Permission denied")

    monkeypatch.setattr(os, "replace", refuse)


def refuse_removal(*_: object, **__: object) -> None:
    """Stand in for Path.unlink or Path.rmdir where the removal must fail.

    A read-only folder would not do: the release build runs the tests as root.
    """
    raise PermissionError(errno.EACCES, "Permission denied")


def saved_tasks(path: Path) -> TaskList:
    return tasks.parse_tasks(path.read_text(encoding="utf-8"))


def without_session_id(argv: list[str]) -> list[str]:
    """The argv without its trailing --session-id and id, after checking both."""
    assert argv[-2] == "--session-id", argv
    assert uuid.UUID(argv[-1]).version == 4, argv
    # UUID() also accepts the hyphenless form; claude is given the canonical one.
    assert str(uuid.UUID(argv[-1])) == argv[-1], argv
    return argv[:-2]


def script_fake_claude(
    monkeypatch: pytest.MonkeyPatch, folder: Path, steps: list[dict[str, str]]
) -> None:
    """Give every fake claude call its own step: call n runs with steps[n - 1] as extra environment.

    A call past the last step fails, so a session the test did not expect shows up.
    """
    script = folder / "fakeclaude-script.json"
    script.write_text(json.dumps(steps), encoding="utf-8")
    monkeypatch.setenv("FAKECLAUDE_SCRIPT", str(script))


def fake_claude_records(path: Path) -> list[dict[str, Any]]:
    """Every fake claude call so far, in order; none when it was never started."""
    if not path.exists():
        return []

    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line]


class RecordingFrontEnd(PlainFrontEnd):
    """The plain front end that notes how the run ended and what it said."""

    def __init__(self) -> None:
        super().__init__()
        self.done: list[str | None] = []
        self.endings: list[tuple[RunResult, int]] = []

    def run_done(
        self, error: str | None, seconds: float, result: RunResult, exit_code: int
    ) -> None:
        self.done.append(error)
        self.endings.append((result, exit_code))


async def run_loop(
    task_list: TaskList,
    tasks_file: Path,
    *,
    action_timeout: str = "",
    session_args: list[str] | None = None,
    front_end: FrontEnd | None = None,
    stop: Stop | None = None,
    review: ReviewSettings | None = None,
    run_folder: Path | None = None,
) -> None:
    """Run the loop on task_list, with the plain front end unless front_end is given."""
    options = loop.RunOptions(
        tasks_file=str(tasks_file),
        action_timeout=action_timeout,
        session_args=bypass_args() if session_args is None else session_args,
        stop=stop or Stop(),
        log_dir=str(tasks_file.parent / "logs"),
        review=review,
        run_folder="" if run_folder is None else str(run_folder),
    )
    await loop.run(
        task_list, options, PlainFrontEnd() if front_end is None else front_end
    )


async def cancel_run(run: asyncio.Future[None]) -> RunCancelledError:
    """Cancel a run and return the error it ends with."""
    run.cancel()
    with pytest.raises(RunCancelledError) as caught:
        await asyncio.wait_for(run, 5)

    return caught.value


def _written_text(path: Path) -> str:
    """What path holds, or nothing; an empty file is one its writer has not yet filled."""
    return path.read_text(encoding="utf-8").strip() if path.exists() else ""


def wait_for_file(path: Path, timeout: float = 10) -> str:
    """Poll until path holds something, for tests with no event loop, and return it."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if text := _written_text(path):
            return text

        time.sleep(0.01)

    pytest.fail(f"timed out after {timeout}s waiting for {path} to appear")


async def wait_for_text(path: Path, timeout: float = 5) -> str:
    """Wait for a child to write something to path and return it."""
    # Always yield once: when the file is already there, a task the caller just
    # created would otherwise never get to run before the caller cancels it,
    # and cancelling a task that has not started stops nothing it would start.
    await asyncio.sleep(0)
    deadline = asyncio.get_running_loop().time() + timeout
    while asyncio.get_running_loop().time() < deadline:
        if text := _written_text(path):
            return text

        await asyncio.sleep(0.01)

    pytest.fail(f"timed out after {timeout}s waiting for {path} to appear")


def process_is_running(pid: int) -> bool:
    """Report whether pid is a live process that is not a zombie.

    A signal 0 alone is not enough on Linux: it still succeeds for a process
    that has exited but is not reaped yet, which an orphaned descendant can
    briefly be.
    """
    if not _probe(pid):
        return False

    try:
        stat = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
    except OSError:
        # No /proc (macOS), or the process was reaped between the signal probe
        # and this read; probe again to tell the two apart.
        return _probe(pid)

    # The state follows the command name, which is in parentheses and may hold spaces.
    fields = stat.rpartition(")")[2].split()
    return not fields or fields[0] not in ("Z", "X")


def _probe(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        # The process exists; it just belongs to someone else.
        pass

    return True


def wait_for_exit(pid: int, timeout: float = 5) -> None:
    """The same wait for a test with no event loop: fail unless pid stops running in time.

    A process that was sent SIGKILL is not gone the instant the signal is sent,
    so a test that checks right away would be racing the kernel.
    """
    deadline = time.monotonic() + timeout
    while process_is_running(pid):
        if time.monotonic() > deadline:
            pytest.fail(f"process {pid} remained running")

        time.sleep(0.01)


async def wait_until_gone(pid: int, timeout: float = 2) -> None:
    """The same wait for a test that runs an event loop, which a sleep must not block."""
    deadline = asyncio.get_running_loop().time() + timeout
    while process_is_running(pid):
        if asyncio.get_running_loop().time() > deadline:
            pytest.fail(f"process {pid} remained running")

        await asyncio.sleep(0.01)


async def kill_holder_and_let_pipes_close(pid_file: Path) -> None:
    """Kill the background process whose pid a child wrote to pid_file.

    The pid file may appear a moment late, so it is waited for first.
    """
    await wait_for_text(pid_file)
    os.kill(int(pid_file.read_text()), signal.SIGKILL)
    # Closing the pipes lets asyncio finish with the transport; one left open
    # would only be cleaned up after the loop is gone, with a warning.
    await asyncio.sleep(0.05)


async def until(condition: Callable[[], object]) -> None:
    """Poll until the condition is truthy, failing the test after a few seconds.

    The wait yields to the event loop in small steps, so the app under test keeps
    running, and the bound means a condition that never holds fails with a message
    rather than hanging the run.
    """
    for _ in range(300):
        if condition():
            return

        await asyncio.sleep(0.02)

    pytest.fail("timed out waiting for the condition")


def start_milhouse(
    *args: str, env: dict[str, str] | None = None
) -> subprocess.Popen[str]:
    """Start the real milhouse command without waiting for it, for the signal tests."""
    return subprocess.Popen(
        [str(MILHOUSE), *args],
        env={**os.environ, **(env or {})},
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


class HandClock:
    """A clock the test moves by hand, so the view's timers need no waiting."""

    def __init__(self) -> None:
        self.now = 100.0

    def __call__(self) -> float:
        return self.now
