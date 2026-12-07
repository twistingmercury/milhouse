"""The plain front end: what a run without the full-screen view does with each process."""

import asyncio
import sys
from asyncio.subprocess import PIPE
from collections.abc import Callable, Mapping, Sequence
from typing import BinaryIO

from milhouse.engine import proc
from milhouse.engine.frontend import SessionResult
from milhouse.engine.actions import first_line, merged_env
from milhouse.record.events import (
    Activity,
    Event,
    ActionFinished,
    ActionStarted,
    IssueFiled,
    IssuesSkipped,
    ResultRetried,
    ReviewStepFinished,
    RunDone,
    SessionFinished,
    TaskFinished,
    TaskStarted,
)
from milhouse.tasks import Action, Finding, RunResult, Task

_READ_SIZE = 64 * 1024


class PlainFrontEnd:
    """Shows everything on the terminal as it happens; reports to a recorder, if given."""

    session_flags: Sequence[str] = ()

    def __init__(self, record: Callable[[Event], None] | None = None) -> None:
        self._record = record

    def _report(self, event: Event) -> None:
        if self._record is not None:
            self._record(event)

    def task_skipped(self, task: Task) -> None:
        print(f"task {task.id}: {task.name} already completed, skipping", flush=True)

    def task_started(self, task: Task) -> None:
        self._report(TaskStarted(task))

    async def run_session(
        self, task: Task, argv: Sequence[str], stdin_text: str
    ) -> SessionResult:
        # gralph prints the prompt with Println, so its trailing newline is followed by one more.
        print(stdin_text, flush=True)
        try:
            # Both outputs are piped so each line can reach the run log.
            process = await proc.start(argv, stdin=PIPE, stdout=PIPE, stderr=PIPE)
        except OSError as exc:
            return SessionResult(text="", error=proc.start_failed_text(argv[0], exc))

        chunks: list[bytes] = []
        on_line = self._raw_line(task)
        error = await proc.finish(
            process, _pump(process, stdin_text.encode(), chunks, on_line)
        )
        return SessionResult(
            text=b"".join(chunks).decode("utf-8", errors="replace"), error=error
        )

    def session_finished(self, task: Task, seconds: float) -> None:
        self._report(SessionFinished(task, seconds))

    def result_retried(self, task: Task, session_id: str, recovered: bool) -> None:
        self._report(ResultRetried(task, session_id, recovered))

    def review_step_finished(
        self,
        task: Task,
        kind: str,
        round: int,
        error: str | None,
        findings: int,
        seconds: float,
    ) -> None:
        step = f"{kind} round {round}"
        if error:
            print(f"task {task.id}: {step} failed: {error}", flush=True)
        else:
            print(f"task {task.id}: {step} finished, findings: {findings}", flush=True)

        self._report(ReviewStepFinished(task, kind, round, error, findings, seconds))

    def issue_filed(
        self, task: Task, finding: Finding, url: str | None, error: str | None
    ) -> None:
        if error:
            where = f"{finding.file}:{finding.line}"
            print(
                f"task {task.id}: could not file an issue for {where}: {error}",
                flush=True,
            )
        else:
            print(f"task {task.id}: filed {url}", flush=True)

        self._report(IssueFiled(task, finding, url, error))

    def issues_skipped(self, task: Task, reason: str) -> None:
        print(f"task {task.id}: no issues filed: {reason}", flush=True)
        self._report(IssuesSkipped(task, reason))

    async def run_action(
        self, task: Task, action: Action, env: Mapping[str, str]
    ) -> str | None:
        # Flushed, so the line stays ahead of the action's own output.
        print(f"action: {action.command}", flush=True)
        self._report(Activity(task, "→ action " + first_line(action.command)))
        self._report(ActionStarted(task, action))
        return await self._run_command(task, ["sh", "-c", action.command], env=env)

    def action_finished(
        self,
        task: Task,
        action: Action,
        limit: str,
        error: str | None,
        timed_out: bool,
        seconds: float,
    ) -> None:
        self._report(ActionFinished(task, action, limit, error, timed_out, seconds))

    def task_finished(self, task: Task, error: str | None, seconds: float) -> None:
        self._report(TaskFinished(task, error, seconds))

    def run_done(
        self, error: str | None, seconds: float, result: RunResult, exit_code: int
    ) -> None:
        self._report(RunDone(error, seconds, result, exit_code))

    async def _run_command(
        self,
        task: Task,
        argv: Sequence[str],
        *,
        env: Mapping[str, str] | None = None,
    ) -> str | None:
        """Run an action: show its output as it comes and report each line."""
        # No stdin. Both outputs are piped so each line can reach the run log.
        try:
            process = await proc.start(
                argv,
                stdout=PIPE,
                stderr=PIPE,
                env=None if env is None else merged_env(env),
            )
        except OSError as exc:
            return proc.start_failed_text(argv[0], exc)

        # Bounded: an action's own exit is its result, so a descendant
        # that outlives it and holds the pipes must not hold up the run.
        return await proc.finish(
            process,
            _pump_outputs(process, self._raw_line(task)),
            bounded=True,
        )

    def _raw_line(self, task: Task) -> Callable[[bytes], None]:
        def report_line(line: bytes) -> None:
            text = line.decode("utf-8", errors="replace").rstrip("\r\n")
            self._report(Activity(task, text))

        return report_line


async def _pump(
    process: asyncio.subprocess.Process,
    stdin: bytes,
    chunks: list[bytes],
    on_line: Callable[[bytes], None],
) -> None:
    """Feed stdin and tee both outputs at the same time, so a full pipe never blocks the session.

    Only stdout is kept in chunks: the engine parses the result line from it,
    and stderr must never end up there.
    """
    if process.stdin is None or process.stdout is None or process.stderr is None:
        raise RuntimeError("the session was started without stdin and output pipes")

    await asyncio.gather(
        proc.feed_stdin(process.stdin, stdin),
        _tee(process.stdout, sys.stdout.buffer, on_line, chunks),
        _tee(process.stderr, sys.stderr.buffer, on_line),
    )


async def _pump_outputs(
    process: asyncio.subprocess.Process, on_line: Callable[[bytes], None]
) -> None:
    """Tee stdout and stderr at the same time, so a full pipe never blocks the command."""
    if process.stdout is None or process.stderr is None:
        raise RuntimeError("the command was started without output pipes")

    await asyncio.gather(
        _tee(process.stdout, sys.stdout.buffer, on_line),
        _tee(process.stderr, sys.stderr.buffer, on_line),
    )


async def _tee(
    reader: asyncio.StreamReader,
    out: BinaryIO,
    on_line: Callable[[bytes], None],
    chunks: list[bytes] | None = None,
) -> None:
    """Copy a stream to out as raw bytes, keeping the chunks if asked (the result line needs them).

    Each line also goes to on_line as it completes, and a last line with no
    newline goes when the stream ends.
    """
    # Pieces of the partial line, joined only when it completes, so a very
    # long line is not copied again for every chunk.
    pieces: list[bytes] = []
    while chunk := await reader.read(_READ_SIZE):
        out.write(chunk)
        out.flush()
        if chunks is not None:
            chunks.append(chunk)

        _report_lines(chunk, pieces, on_line)

    if pieces:
        on_line(b"".join(pieces))


def _report_lines(
    chunk: bytes,
    pieces: list[bytes],
    on_line: Callable[[bytes], None],
) -> None:
    """Send each line the chunk completes to on_line, and keep the partial tail in pieces."""
    *ends, rest = chunk.split(b"\n")
    for end in ends:
        on_line(b"".join([*pieces, end]))
        pieces.clear()

    if rest:
        pieces.append(rest)
