"""File one GitHub issue per finding a completed task left open, through the gh command."""

import asyncio
import re
from collections.abc import Sequence
from dataclasses import dataclass
from subprocess import PIPE

from milhouse.engine import proc
from milhouse.engine.frontend import FrontEnd
from milhouse.tasks import Finding, Task

# A gh call that hangs must not hold the run; a minute is far beyond a normal one.
_GH_LIMIT_SECONDS = 60.0

# GitHub rejects or mangles a longer title.
_TITLE_LIMIT = 256

# An @ that starts a mention: not part of a word (an email address is not one)
# and followed by the first character of a name.
_MENTION = re.compile(r"(?<!\w)@(?=[A-Za-z0-9])")

# Invisible, so the text reads the same, but it breaks the @name pattern.
_ZERO_WIDTH_SPACE = "\u200b"


@dataclass(frozen=True)
class _GhResult:
    """How one gh call ended: the failure text, none when it passed, and what it printed."""

    error: str | None
    stdout: str


async def file_issues(
    task: Task, findings: Sequence[Finding], front_end: FrontEnd
) -> None:
    """File an issue for each finding, or say why none were filed.

    gh is checked once, before the first issue, so a machine without a usable
    gh costs one call and a single note instead of a failure per finding.
    One issue that cannot be filed is reported and the rest still go on.
    """
    if not findings:
        return

    auth = await _run_gh(["auth", "status"])
    if auth.error is not None:
        front_end.issues_skipped(task, auth.error)
        return

    for finding in findings:
        await _file_issue(task, finding, front_end)


async def _file_issue(task: Task, finding: Finding, front_end: FrontEnd) -> None:
    title = _issue_title(f"{finding.rule}: {finding.file}")
    body = _defuse_mentions(
        f"File: {finding.file}\n"
        f"Line: {finding.line}\n"
        f"Rule: {finding.rule}\n"
        f"Why: {finding.why}\n"
    )
    created = await _run_gh(["issue", "create", "--title", title, "--body", body])
    if created.error is not None:
        front_end.issue_filed(task, finding, None, created.error)
        return

    # gh can print progress text before the URL, so the URL is the last line.
    printed = [line.strip() for line in created.stdout.splitlines() if line.strip()]
    if not printed:
        front_end.issue_filed(
            task, finding, None, "gh issue create printed no issue URL"
        )
        return

    front_end.issue_filed(task, finding, printed[-1], None)


def _issue_title(text: str) -> str:
    """One line of at most 256 characters, cut with an ellipsis, with no mention that pings."""
    one_line = " ".join(text.split())
    safe = _defuse_mentions(one_line)
    if len(safe) <= _TITLE_LIMIT:
        return safe

    return safe[: _TITLE_LIMIT - 1] + "…"


def _defuse_mentions(text: str) -> str:
    """Put a zero-width space after each @ that starts a mention.

    Finding text comes from a model reading arbitrary files, so it can hold an
    @name; filed as it is, GitHub would notify that user or team.
    """
    return _MENTION.sub("@" + _ZERO_WIDTH_SPACE, text)


async def _run_gh(arguments: Sequence[str]) -> _GhResult:
    """Run gh with the arguments and return how it ended, never raising for a gh that fails."""
    try:
        process = await proc.start(["gh", *arguments], stdout=PIPE, stderr=PIPE)
    except OSError as exc:
        return _GhResult(proc.start_failed_text("gh", exc), "")

    assert process.stdout is not None
    assert process.stderr is not None
    out_chunks: list[bytes] = []
    err_chunks: list[bytes] = []
    drain = _drain(process.stdout, out_chunks, process.stderr, err_chunks)
    try:
        exit_error = await proc.finish(
            process, drain, bounded=True, limit=_GH_LIMIT_SECONDS
        )
    except TimeoutError:
        return _GhResult(f"gh {arguments[0]} timed out", "")

    stdout = b"".join(out_chunks).decode("utf-8", errors="replace")
    stderr = b"".join(err_chunks).decode("utf-8", errors="replace")
    if exit_error is None:
        return _GhResult(None, stdout)

    return _GhResult(_failure_text(stderr, stdout, exit_error), stdout)


async def _drain(
    stdout: asyncio.StreamReader,
    out_chunks: list[bytes],
    stderr: asyncio.StreamReader,
    err_chunks: list[bytes],
) -> None:
    """Read both pipes to the end together, so neither fills and blocks gh."""
    await asyncio.gather(
        proc.read_lines(stdout, out_chunks.append),
        proc.read_lines(stderr, err_chunks.append),
    )


def _failure_text(stderr: str, stdout: str, exit_error: str) -> str:
    """The last line gh printed to stderr, else to stdout, else how it exited.

    Older gh versions print the auth status to stdout, so both are looked at.
    """
    for text in (stderr, stdout):
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if lines:
            return lines[-1]

    return exit_error
