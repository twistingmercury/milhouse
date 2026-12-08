"""The run loop: each pending task in a fresh Claude session, saved as soon as it ends."""

import asyncio
import time
import uuid
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import NamedTuple

from milhouse.config import ReviewSettings
from milhouse.engine.frontend import FrontEnd, SessionResult
from milhouse.engine.actions import action_env, run_actions
from milhouse.engine.findings import fill_findings_path, read_findings
from milhouse.engine.issues import file_issues
from milhouse.engine.result import (
    RESULT_REQUEST,
    last_result_line,
    outcome,
    parse_result,
)
from milhouse.engine.stop import Stop
from milhouse.errors import (
    FAILED_TASKS_MESSAGE,
    TASK_FILE_UNWRITABLE,
    AfterRunFailedError,
    MilhouseError,
    FailedTasksError,
    FindingsFileError,
    RefusedError,
    RunCancelledError,
    RunError,
    RunLogError,
    TaskFileError,
    quote,
)
from milhouse.tasks import (
    COMPLETED,
    FAILED,
    PENDING,
    RUN_SCOPE,
    Finding,
    RunResult,
    Task,
    TaskList,
    parse_tasks,
    save_tasks,
)

__all__ = ["FAILED_TASKS_MESSAGE", "RunOptions", "read_tasks", "run"]

# What a stop that carries no task of its own is recorded as; a stop inside a
# task says "task N: name: stopped" through RunCancelledError.
_STOPPED = "stopped"

# A real run always has the settings; only a caller that never meant to run a
# review leaves them out, and its opted-in task must not pass unreviewed.
_NO_REVIEW_SETTINGS = (
    "task_review is on for this task but the run has no review settings"
)


class _Outcome(NamedTuple):
    """What a task ended as: the state and error to save."""

    state: str
    error: str


class _TaskEnd(NamedTuple):
    """What running a task produced: its outcome and the findings still open."""

    ended: _Outcome
    open_findings: list[Finding]


@dataclass(frozen=True)
class RunOptions:
    """What a run needs besides the tasks."""

    tasks_file: str

    action_timeout: str
    """The --action-timeout value; empty when the flag was not passed."""

    session_args: Sequence[str]
    """The Claude flags that set what a session may do."""

    log_dir: str
    """The folder the run folders go in, beside the task file; given to every action, logging or not."""

    stop: Stop = field(default_factory=Stop)
    """Which signal stopped the run; the caller that handles signals fills it in."""

    review: ReviewSettings | None = None
    """The prompts and round cap an opted-in task's review uses; None for a caller that runs no review."""

    run_folder: str = ""
    """The run's own log folder, where the findings files go; empty when the run has none."""


def read_tasks(path: str) -> TaskList:
    """Read and validate the task file, failed tasks and all."""
    try:
        # Strict: the file is saved back, and a replacement character would
        # overwrite the user's byte on the first save.
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise TaskFileError(
            f"tasks file {quote(path)} is not accessible: {exc.strerror}"
        ) from exc
    except UnicodeDecodeError as exc:
        raise TaskFileError(f"tasks file {quote(path)} is not valid UTF-8") from exc

    try:
        task_list = parse_tasks(text)
    except TaskFileError as exc:
        raise TaskFileError(f"failed to parse tasks yaml: {exc}") from exc

    return task_list


def refuse_failed(task_list: TaskList) -> None:
    """Refuse a list that holds a failed task."""
    if any(task.state == FAILED for task in task_list.tasks):
        raise FailedTasksError(task_list)


def reset_in_memory(task_list: TaskList) -> int:
    """Set every failed task back to pending, in the list only, and return how many there were."""
    failed = [task for task in task_list.tasks if task.state == FAILED]
    for task in failed:
        task.state, task.error = PENDING, ""

    return len(failed)


def reset_failed(tasks_file: str) -> int:
    """Set every failed task back to pending and return how many there were.

    The file is rewritten only when something was reset, so a file with
    nothing failed stays exactly as the user left it.
    """
    task_list = read_tasks(tasks_file)
    count = reset_in_memory(task_list)
    if count == 0:
        return 0

    save_tasks(tasks_file, task_list)
    return count


def save_for_start(tasks_file: str, task_list: TaskList) -> None:
    """Save the changes a start made to the list; a file that cannot be written refuses the run."""
    try:
        save_tasks(tasks_file, task_list)
    except TaskFileError as exc:
        raise RefusedError(TASK_FILE_UNWRITABLE, str(exc)) from exc


async def run(task_list: TaskList, options: RunOptions, front_end: FrontEnd) -> None:
    """Run every pending task in file order, saving the file after each one."""
    started = time.monotonic()
    error: str | None = None
    ended: BaseException | None = None
    result, exit_code = RunResult.COMPLETED, 0
    try:
        await _run_loop(task_list, options, front_end)
    except BaseException as exc:
        # Whatever ends the run is recorded, so a crash never reads as a clean finish.
        ended = exc
        error = _error_text(exc)
        result, exit_code = _ending(exc, options.stop)
        raise
    finally:
        _close_record(
            front_end, ended, error, time.monotonic() - started, result, exit_code
        )


async def _run_loop(
    task_list: TaskList, options: RunOptions, front_end: FrontEnd
) -> None:
    for task in task_list.tasks:
        if task.state == COMPLETED:
            front_end.task_skipped(task)
            continue

        await _run_and_save(task, task_list, options, front_end)

    await _run_after_run(task_list, options, front_end)


async def _run_and_save(
    task: Task,
    task_list: TaskList,
    options: RunOptions,
    front_end: FrontEnd,
) -> None:
    # The front end gets copies, so nothing it keeps changes under it.
    front_end.task_started(replace(task))
    started = time.monotonic()
    ended, open_findings = await _run_task(task, task_list, options, front_end)
    task.state, task.error = ended.state, ended.error
    failure = (
        None
        if ended.state == COMPLETED
        else f"task {task.id}: {task.name} failed: {ended.error}"
    )
    _save(task, task_list, options.tasks_file, failure)
    front_end.task_finished(replace(task), failure, time.monotonic() - started)
    if failure is not None:
        raise RunError(failure)

    await _file_open_findings(task, open_findings, front_end)


async def _file_open_findings(
    task: Task, open_findings: list[Finding], front_end: FrontEnd
) -> None:
    """File the issues only after the task is saved, so a stop here never reruns it.

    A failure to file never changes the task's outcome.
    """
    try:
        await file_issues(replace(task), open_findings, front_end)
    except asyncio.CancelledError:
        raise RunCancelledError(
            f"task {task.id}: {task.name}: stopped while filing issues"
        ) from None


async def _run_task(
    task: Task,
    task_list: TaskList,
    options: RunOptions,
    front_end: FrontEnd,
) -> _TaskEnd:
    """Run the task's session, then its own actions and the shared after_task ones.

    A task that opted in to a review runs its rounds between the two lists
    (ADR-030). Returns the state and error to save, and the findings still open.
    """
    stdin_text = f"{task_list.shared.prompt}\n\n{task.text()}\n"
    started = time.monotonic()
    try:
        result = await _session_result(task, stdin_text, options, front_end)
    except asyncio.CancelledError:
        # Nothing is saved, so the next run picks the task up again.
        raise RunCancelledError(f"task {task.id}: {task.name}: stopped") from None

    state, error = outcome(result.error, last_result_line(result.text))
    front_end.session_finished(
        replace(task, state=state, error=error), time.monotonic() - started
    )
    if state != COMPLETED:
        return _TaskEnd(_Outcome(state, error), [])

    env = action_env(task, options.tasks_file, options.log_dir)
    if task.task_review:
        return await _run_reviewed_task(task, task_list, options, front_end, env)

    state, error = await run_actions(
        replace(task),
        task_list.actions_for(task),
        options.action_timeout,
        front_end,
        env,
    )
    return _TaskEnd(_Outcome(state, error), [])


async def _run_reviewed_task(
    task: Task,
    task_list: TaskList,
    options: RunOptions,
    front_end: FrontEnd,
    env: Mapping[str, str],
) -> _TaskEnd:
    """Run an opted-in task's own actions, its review rounds, then the shared after_task actions.

    The shared actions wait for the last review, so what they commit is the
    reviewed code. The findings still open come back with the outcome and are
    filed by the caller once the task is saved.
    """
    ended = await _run_own_actions(task, task_list, options, front_end, env)
    if ended.state != COMPLETED:
        return _TaskEnd(ended, [])

    ended, open_findings = await _review_rounds(
        task, task_list, options, front_end, env
    )
    if ended.state != COMPLETED:
        return _TaskEnd(ended, [])

    state, error = await run_actions(
        replace(task),
        task_list.after_task_list(),
        options.action_timeout,
        front_end,
        env,
    )
    if state != COMPLETED:
        return _TaskEnd(_Outcome(state, error), [])

    return _TaskEnd(_Outcome(state, error), open_findings)


async def _run_own_actions(
    task: Task,
    task_list: TaskList,
    options: RunOptions,
    front_end: FrontEnd,
    env: Mapping[str, str],
) -> _Outcome:
    state, error = await run_actions(
        replace(task),
        task_list.own_actions_for(task),
        options.action_timeout,
        front_end,
        env,
    )
    return _Outcome(state, error)


async def _review_rounds(
    task: Task,
    task_list: TaskList,
    options: RunOptions,
    front_end: FrontEnd,
    env: Mapping[str, str],
) -> tuple[_Outcome, list[Finding]]:
    """Review and remediate up to the round cap; a cap spent with findings open gets one last review.

    Returns the state and error to save, and the findings still open. A task
    that failed has none, because a failed task files no issues.
    """
    settings = options.review
    if settings is None:
        return _Outcome(FAILED, _NO_REVIEW_SETTINGS), []

    max_rounds = _round_cap(task_list, settings)
    for round_number in range(1, max_rounds + 1):
        ended, findings = await _review_round(
            task, task_list, round_number, settings, options, front_end, env
        )
        if ended.state != COMPLETED:
            return ended, []

        # A clean review ends the rounds early, with no remediation after it.
        if not findings:
            return ended, []

    # The rounds ran out with findings open, so the last remediation is
    # reviewed too: what is left is what the code holds now.
    final_round = max_rounds + 1
    ended, findings = await _review_step(
        task,
        "final review",
        final_round,
        settings.review_prompt,
        _findings_path(options, task, "final"),
        options,
        front_end,
    )
    return ended, findings


def _round_cap(task_list: TaskList, settings: ReviewSettings) -> int:
    """The review round cap: the task file's own, else the config's.

    The task file wins so a run's author can set the cap for that run alone.
    """
    shared_cap = task_list.shared.max_task_review_rounds
    if shared_cap is not None:
        return shared_cap

    return settings.max_rounds


async def _review_round(
    task: Task,
    task_list: TaskList,
    round_number: int,
    settings: ReviewSettings,
    options: RunOptions,
    front_end: FrontEnd,
    env: Mapping[str, str],
) -> tuple[_Outcome, list[Finding]]:
    """One review and, when it finds anything, one remediation and the task's own actions again.

    Returns the findings the review made: none for a clean review, and none
    for a review that failed, which the outcome tells apart.
    """
    findings_path = _findings_path(options, task, f"round{round_number}")
    ended, findings = await _review_step(
        task,
        "review",
        round_number,
        settings.review_prompt,
        findings_path,
        options,
        front_end,
    )
    if ended.state != COMPLETED or not findings:
        return ended, findings

    ended = await _remediation_step(
        task,
        round_number,
        settings.remediation_prompt,
        findings_path,
        len(findings),
        options,
        front_end,
    )
    if ended.state != COMPLETED:
        return ended, findings

    ended = await _run_own_actions(task, task_list, options, front_end, env)
    return ended, findings


async def _review_step(
    task: Task,
    kind: str,
    round_number: int,
    prompt: str,
    findings_path: Path,
    options: RunOptions,
    front_end: FrontEnd,
) -> tuple[_Outcome, list[Finding]]:
    """Run one review session, then read the findings file it wrote.

    The session is judged by its result line first: a review that failed fails
    the task even when its findings file is valid.
    """
    started = time.monotonic()
    ended = await _step_session(task, prompt, findings_path, options, front_end)
    findings: list[Finding] = []
    if ended.state == COMPLETED:
        ended, findings = _read_review_findings(findings_path)

    front_end.review_step_finished(
        replace(task),
        kind,
        round_number,
        _step_error(ended),
        len(findings),
        time.monotonic() - started,
    )
    return ended, findings


async def _remediation_step(
    task: Task,
    round_number: int,
    prompt: str,
    findings_path: Path,
    handed: int,
    options: RunOptions,
    front_end: FrontEnd,
) -> _Outcome:
    """Run one remediation session; it is given the round's findings file and nothing else from the review."""
    started = time.monotonic()
    ended = await _step_session(task, prompt, findings_path, options, front_end)
    # The count is what the remediation was handed, since it reads no file back.
    front_end.review_step_finished(
        replace(task),
        "remediation",
        round_number,
        _step_error(ended),
        handed,
        time.monotonic() - started,
    )
    return ended


async def _step_session(
    task: Task,
    prompt: str,
    findings_path: Path,
    options: RunOptions,
    front_end: FrontEnd,
) -> _Outcome:
    """Run a review or remediation as a fresh session and judge it by its result line, as a task's is."""
    stdin_text = f"{fill_findings_path(prompt, findings_path)}\n\n{task.text()}\n"
    # The findings file may sit outside the project, where a sandboxed session
    # cannot write unless it is given that folder.
    added_dirs = [str(findings_path.parent)]
    try:
        result = await _session_result(task, stdin_text, options, front_end, added_dirs)
    except asyncio.CancelledError:
        # Nothing is saved, so the next run picks the task up again.
        raise RunCancelledError(f"task {task.id}: {task.name}: stopped") from None

    state, error = outcome(result.error, last_result_line(result.text))
    return _Outcome(state, error)


def _read_review_findings(findings_path: Path) -> tuple[_Outcome, list[Finding]]:
    """Read a review's findings file; one that is missing or unusable fails the task with the reason."""
    try:
        findings = read_findings(findings_path)
    except FindingsFileError as exc:
        return _Outcome(FAILED, str(exc)), []

    return _Outcome(COMPLETED, ""), findings


def _findings_path(options: RunOptions, task: Task, name: str) -> Path:
    """Name the findings file of one review: `round<n>` for a round's, `final` for the last."""
    return Path(options.run_folder) / f"findings-task{task.id}-{name}.yaml"


def _step_error(ended: _Outcome) -> str | None:
    """The failure text a step reports, none when the step passed."""
    if ended.state == COMPLETED:
        return None

    return ended.error


async def _session_result(
    task: Task,
    stdin_text: str,
    options: RunOptions,
    front_end: FrontEnd,
    added_dirs: Sequence[str] = (),
) -> SessionResult:
    """Run the task's session; when it dropped its result line, ask once for only that line."""
    session_id = new_session_id()
    argv = _session_argv(front_end, options, "--session-id", session_id, added_dirs)
    result = await front_end.run_session(replace(task), argv, stdin_text)
    if result.error is not None:
        return result

    if parse_result(last_result_line(result.text)) is not None:
        return result

    # The same id and flags resume the same conversation under the same sandbox.
    resume_argv = _session_argv(front_end, options, "--resume", session_id, added_dirs)
    follow_up = await front_end.run_session(
        replace(task), resume_argv, f"{RESULT_REQUEST}\n"
    )
    recovered = (
        follow_up.error is None
        and parse_result(last_result_line(follow_up.text)) is not None
    )
    front_end.result_retried(replace(task), session_id, recovered)
    # A follow-up with an error or no valid line is no better than the session's own.
    if not recovered:
        return result

    return follow_up


def _session_argv(
    front_end: FrontEnd,
    options: RunOptions,
    id_flag: str,
    session_id: str,
    added_dirs: Sequence[str] = (),
) -> list[str]:
    argv = [
        "claude",
        "--print",
        *front_end.session_flags,
        *options.session_args,
        id_flag,
        session_id,
    ]
    if not added_dirs:
        return argv

    # --add-dir takes a list, so it goes last and keeps later flags out of it.
    return [*argv, "--add-dir", *added_dirs]


def new_session_id() -> str:
    """A fresh id for one Claude session, so a later call can resume it."""
    return str(uuid.uuid4())


def _save(
    task: Task,
    task_list: TaskList,
    tasks_file: str,
    failure: str | None,
) -> None:
    try:
        save_tasks(tasks_file, task_list)
    except TaskFileError as exc:
        if failure is None:
            raise RunError(
                f"task {task.id}: {task.name}: failed to save task state: {exc}"
            ) from exc

        # Both, each on its own line: the failure alone would hide that the
        # file still says pending, the save error alone why the run stopped.
        raise RunError(f"{failure}\n{exc}") from exc


async def _run_after_run(
    task_list: TaskList, options: RunOptions, front_end: FrontEnd
) -> None:
    """Run the file's after_run actions once; a failure ends the run with its own exit code.

    The tasks are already saved completed, so nothing here changes them. It
    runs even when every task was already completed, so a rerun after a
    failure here tries again.
    """
    actions = task_list.after_run_list()
    if not actions:
        return

    env = action_env(None, options.tasks_file, options.log_dir)
    state, error = await run_actions(
        RUN_SCOPE, actions, options.action_timeout, front_end, env
    )
    if state == COMPLETED:
        return

    raise AfterRunFailedError(error)


def _error_text(exc: BaseException) -> str:
    if isinstance(exc, RunError):
        return str(exc)

    # A stop is not a crash, so it must not read like one in the record.
    if isinstance(exc, asyncio.CancelledError | KeyboardInterrupt):
        return _STOPPED

    name = type(exc).__name__
    return f"{name}: {exc}" if str(exc) else name


def _ending(exc: BaseException, stop: Stop) -> tuple[RunResult, int]:
    """Name how the run ended and the code milhouse will exit with."""
    if isinstance(exc, RunCancelledError | asyncio.CancelledError | KeyboardInterrupt):
        return RunResult.STOPPED, stop.exit_code()

    if isinstance(exc, AfterRunFailedError):
        return RunResult.RUN_FAILED, exc.exit_code

    if isinstance(exc, MilhouseError):
        return RunResult.FAILED, exc.exit_code

    return RunResult.FAILED, 1


def _close_record(
    front_end: FrontEnd,
    ended: BaseException | None,
    error: str | None,
    seconds: float,
    result: RunResult,
    exit_code: int,
) -> None:
    """Write the run's end; a log that cannot take it must not hide the error that ended the run."""
    try:
        front_end.run_done(error, seconds, result, exit_code)
    except RunLogError as exc:
        if ended is None:
            raise

        ended.add_note(f"the run log could not record the end of the run: {exc}")
