"""The run loop: loading the inputs, one session per pending task, a save after each."""

import asyncio
import contextlib
import os
import signal
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path

import pytest
from helpers import (
    SHARED,
    block_saving,
    cancel_run,
    fake_claude_records,
    run_loop,
    saved_tasks,
    script_fake_claude,
    without_session_id,
    write_file,
)

from milhouse import tasks
from milhouse.config import ReviewSettings
from milhouse.engine import loop
from milhouse.engine.frontend import SessionResult
from milhouse.engine.result import RESULT_REQUEST
from milhouse.engine.sandbox import bypass_args
from milhouse.engine.stop import Stop
from milhouse.errors import (
    AfterRunFailedError,
    FailedTasksError,
    RefusedError,
    RunError,
    RunLogError,
    TaskFileError,
    quote,
)
from milhouse.plain.frontend import PlainFrontEnd
from milhouse.tasks import (
    COMPLETED,
    FAILED,
    PENDING,
    Action,
    Finding,
    RunResult,
    Shared,
    Task,
    TaskList,
)

VALID_TASKS_YAML = """shared:
  prompt: shared
tasks:
  - id: 1
    name: First task
    prompt: Do the first thing.
  - id: 2
    name: Second task
    prompt: Do the second thing.
"""
BOGUS_STATE_YAML = (
    "shared:\n  prompt: shared\ntasks:\n  - {id: 1, name: a, prompt: p, state: bogus}\n"
)
TWO_PENDING_YAML = (
    "shared:\n  prompt: shared\ntasks:\n"
    "  - {id: 1, name: First, prompt: p1, state: pending}\n"
    "  - {id: 2, name: Second, prompt: p2, state: pending}\n"
)


async def _wait_until(condition: Callable[[], bool], what: str) -> None:
    deadline = asyncio.get_running_loop().time() + 5
    while not condition():
        if asyncio.get_running_loop().time() > deadline:
            pytest.fail(what)

        await asyncio.sleep(0.01)


def test_read_tasks_missing_file(tmp_path: Path) -> None:
    path = str(tmp_path / "missing.yaml")

    with pytest.raises(TaskFileError, match="not accessible"):
        loop.read_tasks(path)


def test_read_tasks_invalid_yaml(tmp_path: Path) -> None:
    path = write_file(tmp_path / "tasks.yaml", BOGUS_STATE_YAML)

    with pytest.raises(TaskFileError, match="failed to parse tasks yaml"):
        loop.read_tasks(path)


def test_read_tasks_rejects_a_file_that_is_not_utf8(tmp_path: Path) -> None:
    # A Latin-1 e-acute; reading it leniently would let the next save replace it.
    content = (
        b"shared:\n  prompt: shared\ntasks:\n  - {id: 1, name: Caf\xe9, prompt: p}\n"
    )
    path = tmp_path / "tasks.yaml"
    path.write_bytes(content)

    with pytest.raises(TaskFileError, match="is not valid UTF-8") as caught:
        loop.read_tasks(str(path))

    assert quote(str(path)) in str(caught.value)
    assert path.read_bytes() == content


def test_read_tasks_success(tmp_path: Path) -> None:
    path = write_file(tmp_path / "tasks.yaml", VALID_TASKS_YAML)

    got = loop.read_tasks(path)

    assert [task.id for task in got.tasks] == [1, 2]


FAILED_AND_COMPLETED_YAML = (
    "shared:\n  prompt: shared\ntasks:\n"
    "  - {id: 1, name: Done, prompt: p, state: completed}\n"
    "  - {id: 2, name: Broke, prompt: p, state: failed, error: boom}\n"
    "  - {id: 3, name: Later, prompt: p}\n"
)


def test_read_tasks_accepts_a_file_with_a_failed_task(tmp_path: Path) -> None:
    path = write_file(tmp_path / "tasks.yaml", FAILED_AND_COMPLETED_YAML)

    got = loop.read_tasks(path)

    assert [task.state for task in got.tasks] == [COMPLETED, FAILED, PENDING]


def test_read_tasks_still_rejects_a_bad_file(tmp_path: Path) -> None:
    path = write_file(tmp_path / "tasks.yaml", BOGUS_STATE_YAML)

    with pytest.raises(TaskFileError, match="failed to parse tasks yaml"):
        loop.read_tasks(path)


def test_reset_failed_resets_only_failed_tasks_and_clears_their_error(
    tmp_path: Path,
) -> None:
    path = write_file(tmp_path / "tasks.yaml", FAILED_AND_COMPLETED_YAML)

    count = loop.reset_failed(path)

    saved = saved_tasks(Path(path))
    assert count == 1
    assert [(task.state, task.error) for task in saved.tasks] == [
        (COMPLETED, ""),
        (PENDING, ""),
        (PENDING, ""),
    ]


def test_reset_failed_with_nothing_failed_leaves_the_file_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = write_file(tmp_path / "tasks.yaml", VALID_TASKS_YAML)

    def forbidden(*_: object) -> None:
        raise AssertionError("the file must not be rewritten")

    monkeypatch.setattr(loop, "save_tasks", forbidden)

    assert loop.reset_failed(path) == 0
    assert Path(path).read_text(encoding="utf-8") == VALID_TASKS_YAML


def test_refuse_failed_names_the_list_it_found_a_failed_task_in(
    tmp_path: Path,
) -> None:
    path = write_file(tmp_path / "tasks.yaml", FAILED_AND_COMPLETED_YAML)
    task_list = loop.read_tasks(path)

    with pytest.raises(FailedTasksError) as caught:
        loop.refuse_failed(task_list)

    assert caught.value.task_list is task_list
    assert caught.value.reason == "failed-tasks"


def test_refuse_failed_lets_a_list_without_one_through(tmp_path: Path) -> None:
    path = write_file(tmp_path / "tasks.yaml", VALID_TASKS_YAML)

    loop.refuse_failed(loop.read_tasks(path))


def test_reset_in_memory_resets_only_failed_tasks_and_writes_nothing(
    tmp_path: Path,
) -> None:
    path = write_file(tmp_path / "tasks.yaml", FAILED_AND_COMPLETED_YAML)
    task_list = loop.read_tasks(path)

    count = loop.reset_in_memory(task_list)

    assert count == 1
    assert [(task.state, task.error) for task in task_list.tasks] == [
        (COMPLETED, ""),
        (PENDING, ""),
        (PENDING, ""),
    ]
    assert Path(path).read_text(encoding="utf-8") == FAILED_AND_COMPLETED_YAML


def test_save_for_start_saves_the_list(tmp_path: Path) -> None:
    path = write_file(tmp_path / "tasks.yaml", FAILED_AND_COMPLETED_YAML)
    task_list = loop.read_tasks(path)
    loop.reset_in_memory(task_list)

    loop.save_for_start(path, task_list)

    assert [task.state for task in saved_tasks(Path(path)).tasks] == [
        COMPLETED,
        PENDING,
        PENDING,
    ]


def test_save_for_start_refuses_when_the_file_cannot_be_saved(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = write_file(tmp_path / "tasks.yaml", FAILED_AND_COMPLETED_YAML)
    task_list = loop.read_tasks(path)
    block_saving(monkeypatch)

    with pytest.raises(RefusedError) as caught:
        loop.save_for_start(path, task_list)

    assert caught.value.reason == "task-file-unwritable"
    assert "failed to save tasks to" in caught.value.message
    assert Path(path).read_text(encoding="utf-8") == FAILED_AND_COMPLETED_YAML


def test_read_tasks_parse_error_is_not_err_failed_tasks(tmp_path: Path) -> None:
    path = write_file(tmp_path / "tasks.yaml", BOGUS_STATE_YAML)

    with pytest.raises(TaskFileError) as caught:
        loop.read_tasks(path)

    assert not isinstance(caught.value, FailedTasksError)


async def test_run_loop_happy_path_invokes_in_order_with_exact_stdin(
    record: Path, tmp_path: Path
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    prompt = "Follow the runbook."
    task_list = TaskList(
        shared=Shared(prompt=prompt),
        tasks=[
            Task(id=1, name="First", prompt="Do the first thing."),
            Task(id=2, name="Second", prompt="Do the second thing."),
            Task(id=3, name="Third", prompt="Do the third thing."),
        ],
    )

    await run_loop(task_list, tasks_file)

    records = fake_claude_records(record)
    assert len(records) == 3
    for call, task in zip(records, task_list.tasks, strict=True):
        assert call["stdin"] == f"{prompt}\n\n{task.text()}\n"

    assert [task.state for task in saved_tasks(tasks_file).tasks] == [COMPLETED] * 3


async def test_run_loop_non_zero_exit_stops_at_first_task(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    monkeypatch.setenv("FAKECLAUDE_EXIT_CODE", "1")
    task_list = TaskList(
        shared=SHARED,
        tasks=[
            Task(id=1, name="First", prompt="p1"),
            Task(id=2, name="Second", prompt="p2"),
        ],
    )

    with pytest.raises(RunError) as caught:
        await run_loop(task_list, tasks_file)

    assert str(caught.value) == "task 1: First failed: exit status 1"
    assert len(fake_claude_records(record)) == 1, (
        "expected the second task never to run"
    )
    assert [task.state for task in saved_tasks(tasks_file).tasks] == [FAILED, PENDING]


async def test_run_loop_claude_missing_from_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # An empty directory: no claude anywhere on PATH.
    monkeypatch.setenv("PATH", str(tmp_path))
    tasks_file = tmp_path / "tasks.yaml"
    task_list = TaskList(shared=SHARED, tasks=[Task(id=1, name="Only", prompt="p")])

    with pytest.raises(RunError) as caught:
        await run_loop(task_list, tasks_file)

    assert "claude" in str(caught.value)
    saved = saved_tasks(tasks_file)
    assert [task.state for task in saved.tasks] == [FAILED]


async def test_run_loop_claude_that_cannot_be_executed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # No execute bit at all, which exec refuses even for root.
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "claude").write_text("#!/bin/sh\n", encoding="utf-8")
    (bin_dir / "claude").chmod(0o644)
    monkeypatch.setenv("PATH", str(bin_dir))
    tasks_file = tmp_path / "tasks.yaml"
    task_list = TaskList(shared=SHARED, tasks=[Task(id=1, name="Only", prompt="p")])

    with pytest.raises(RunError) as caught:
        await run_loop(task_list, tasks_file)

    assert "claude" in str(caught.value)
    saved = saved_tasks(tasks_file)
    assert [task.state for task in saved.tasks] == [FAILED]


async def test_run_loop_context_already_cancelled(record: Path, tmp_path: Path) -> None:
    # Deliberately never created.
    tasks_file = tmp_path / "tasks.yaml"
    task_list = TaskList(shared=SHARED, tasks=[Task(id=1, name="Only", prompt="p")])

    run = asyncio.ensure_future(run_loop(task_list, tasks_file))
    # A coroutine that has not started cannot turn the cancel into its own error.
    await asyncio.sleep(0)
    await cancel_run(run)

    assert fake_claude_records(record) == [], "expected claude never to be invoked"
    assert not tasks_file.exists(), "expected the tasks file never to be written"


async def test_run_loop_prints_prompt_to_stdout(
    record: Path, tmp_path: Path, capfd: pytest.CaptureFixture[str]
) -> None:
    task_list = TaskList(
        shared=Shared(prompt="Follow the runbook."),
        tasks=[
            Task(id=1, name="First", prompt="Do the first thing."),
            Task(id=2, name="Second", prompt="Do the second thing."),
        ],
    )

    await run_loop(task_list, tmp_path / "tasks.yaml")

    output = capfd.readouterr().out
    for task in task_list.tasks:
        assert task.text() in output


async def test_run_loop_empty_task_list(record: Path, tmp_path: Path) -> None:
    await run_loop(TaskList(shared=SHARED, tasks=[]), tmp_path / "tasks.yaml")

    assert fake_claude_records(record) == []


async def test_run_loop_skips_completed_tasks(
    record: Path, tmp_path: Path, capfd: pytest.CaptureFixture[str]
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    task_list = TaskList(
        shared=SHARED,
        tasks=[
            Task(id=1, name="First", prompt="p1", state=COMPLETED),
            Task(id=2, name="Second", prompt="p2", state=PENDING),
        ],
    )

    await run_loop(task_list, tasks_file)

    output = capfd.readouterr().out
    assert "task 1: First already completed, skipping" in output
    assert "p1" not in output, "a completed task's prompt must not be echoed"
    assert len(fake_claude_records(record)) == 1, (
        "claude must only run for the pending task"
    )
    assert [task.state for task in saved_tasks(tasks_file).tasks] == [
        COMPLETED,
        COMPLETED,
    ]


async def test_run_loop_gives_each_session_its_own_session_id(
    record: Path, tmp_path: Path
) -> None:
    task_list = TaskList(
        shared=SHARED,
        tasks=[
            Task(id=1, name="First", prompt="Do the first thing."),
            Task(id=2, name="Second", prompt="Do the second thing."),
        ],
    )

    await run_loop(task_list, tmp_path / "tasks.yaml")

    calls = fake_claude_records(record)
    assert len(calls) == 2
    for call in calls:
        assert without_session_id(call["argv"]) == ["--print", *bypass_args()]

    assert calls[0]["argv"][-1] != calls[1]["argv"][-1]


async def test_run_task_plain_argv_is_print_then_session_args(
    record: Path, tmp_path: Path
) -> None:
    session_args = [
        "--permission-mode",
        "acceptEdits",
        "--settings",
        '{"sandbox":{"enabled":true}}',
    ]
    task_list = TaskList(
        shared=SHARED, tasks=[Task(id=1, name="First", prompt="Do the first thing.")]
    )

    await run_loop(task_list, tmp_path / "tasks.yaml", session_args=session_args)

    assert [
        without_session_id(call["argv"]) for call in fake_claude_records(record)
    ] == [["--print", *session_args]]


@pytest.mark.parametrize(
    ("exit_code", "output", "want_state", "want_error"),
    [
        pytest.param("", None, COMPLETED, "", id="zero exit, completed result"),
        pytest.param(
            "1",
            '{"state":"failed","error":"the build broke"}\n',
            FAILED,
            "the build broke",
            id="non-zero exit, valid result with error",
        ),
        pytest.param(
            "",
            '```json\n{"state":"completed","error":""}\n```\n',
            COMPLETED,
            "",
            id="fenced result line is still found",
        ),
    ],
)
async def test_run_loop_result_line_outcomes(
    record: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    exit_code: str,
    output: str | None,
    want_state: str,
    want_error: str,
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    if exit_code:
        monkeypatch.setenv("FAKECLAUDE_EXIT_CODE", exit_code)

    if output is not None:
        monkeypatch.setenv("FAKECLAUDE_OUTPUT", output)

    task_list = TaskList(shared=SHARED, tasks=[Task(id=1, name="Only", prompt="p")])

    if want_state == COMPLETED:
        await run_loop(task_list, tasks_file)
    else:
        with pytest.raises(RunError) as caught:
            await run_loop(task_list, tasks_file)

        assert want_error in str(caught.value)

    saved = saved_tasks(tasks_file)
    assert [(task.state, task.error) for task in saved.tasks] == [
        (want_state, want_error)
    ]


async def test_run_loop_clears_stale_error_when_task_completes(
    record: Path, tmp_path: Path
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    task_list = TaskList(
        shared=SHARED,
        tasks=[
            Task(id=1, name="Only", prompt="p", state=PENDING, error="exit status 1")
        ],
    )

    await run_loop(task_list, tasks_file)

    assert "error:" not in tasks_file.read_text(encoding="utf-8"), (
        "a cleared error must be omitted from the saved yaml, not written empty"
    )
    saved = saved_tasks(tasks_file)
    assert [(task.state, task.error) for task in saved.tasks] == [(COMPLETED, "")]


async def test_run_loop_result_line_failure_stops_later_tasks(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    monkeypatch.setenv(
        "FAKECLAUDE_OUTPUT", '{"state":"failed","error":"tests failed"}\n'
    )
    task_list = TaskList(
        shared=SHARED,
        tasks=[
            Task(id=1, name="First", prompt="p1"),
            Task(id=2, name="Second", prompt="p2"),
        ],
    )

    with pytest.raises(RunError, match="tests failed"):
        await run_loop(task_list, tasks_file)

    assert len(fake_claude_records(record)) == 1, (
        "the second task must never run after the first fails via its result line"
    )
    saved = saved_tasks(tasks_file)
    assert [(task.state, task.error) for task in saved.tasks] == [
        (FAILED, "tests failed"),
        (PENDING, ""),
    ]


COMPLETED_LINE = '{"state":"completed","error":""}'
NAMED_ERROR = "session exited 0 but wrote no result line, even after one follow-up"


def _one_task_list() -> TaskList:
    return TaskList(shared=SHARED, tasks=[Task(id=1, name="Only", prompt="p")])


async def test_run_loop_recovers_a_dropped_result_line(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    monkeypatch.setenv("FAKECLAUDE_OUTPUT", "")
    monkeypatch.setenv("FAKECLAUDE_RESUME_OUTPUT", COMPLETED_LINE)

    await run_loop(_one_task_list(), tasks_file)

    calls = fake_claude_records(record)
    assert len(calls) == 2
    session_id = calls[0]["argv"][-1]
    assert calls[1]["argv"][-2:] == ["--resume", session_id]
    assert "--session-id" not in calls[1]["argv"]
    assert calls[1]["stdin"] == f"{RESULT_REQUEST}\n"
    assert [task.state for task in saved_tasks(tasks_file).tasks] == [COMPLETED]


class _FlaggedFrontEnd(PlainFrontEnd):
    """A plain front end that, like the view, adds a flag of its own to every session."""

    session_flags = ("--verbose",)


async def test_run_loop_the_follow_up_carries_the_sessions_flags_and_args(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    session_args = ["--permission-mode", "acceptEdits", "--settings", "sandbox.json"]
    monkeypatch.setenv("FAKECLAUDE_OUTPUT", "")
    monkeypatch.setenv("FAKECLAUDE_RESUME_OUTPUT", COMPLETED_LINE)

    await run_loop(
        _one_task_list(),
        tmp_path / "tasks.yaml",
        session_args=session_args,
        front_end=_FlaggedFrontEnd(),
    )

    calls = fake_claude_records(record)
    assert len(calls) == 2
    want = ["--print", "--verbose", *session_args]
    assert without_session_id(calls[0]["argv"]) == want
    assert calls[1]["argv"][:-2] == want


async def test_run_loop_recovers_a_fenced_result_line(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    monkeypatch.setenv("FAKECLAUDE_OUTPUT", "")
    monkeypatch.setenv("FAKECLAUDE_RESUME_OUTPUT", f"```json\n{COMPLETED_LINE}\n```\n")

    await run_loop(_one_task_list(), tasks_file)

    assert [task.state for task in saved_tasks(tasks_file).tasks] == [COMPLETED]


async def test_run_loop_a_follow_up_that_says_failed_fails_the_task(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    monkeypatch.setenv("FAKECLAUDE_OUTPUT", "")
    monkeypatch.setenv(
        "FAKECLAUDE_RESUME_OUTPUT", '{"state":"failed","error":"tests broke"}'
    )

    with pytest.raises(RunError, match="tests broke"):
        await run_loop(_one_task_list(), tasks_file)

    assert len(fake_claude_records(record)) == 2
    saved = saved_tasks(tasks_file)
    assert [(task.state, task.error) for task in saved.tasks] == [
        (FAILED, "tests broke")
    ]


@pytest.mark.parametrize(
    ("resume_output", "resume_exit_code"),
    [
        pytest.param("", "", id="follow-up writes nothing"),
        pytest.param(COMPLETED_LINE, "1", id="follow-up exits non-zero with a line"),
        pytest.param("not json at all", "", id="follow-up is not JSON"),
    ],
)
async def test_run_loop_a_dropped_result_line_not_recovered_fails_with_the_named_error(
    record: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    resume_output: str,
    resume_exit_code: str,
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    monkeypatch.setenv("FAKECLAUDE_OUTPUT", "")
    monkeypatch.setenv("FAKECLAUDE_RESUME_OUTPUT", resume_output)
    if resume_exit_code:
        monkeypatch.setenv("FAKECLAUDE_RESUME_EXIT_CODE", resume_exit_code)

    with pytest.raises(RunError, match=NAMED_ERROR):
        await run_loop(_one_task_list(), tasks_file)

    assert len(fake_claude_records(record)) == 2
    saved = saved_tasks(tasks_file)
    assert [(task.state, task.error) for task in saved.tasks] == [(FAILED, NAMED_ERROR)]


async def test_run_loop_a_first_session_that_exits_non_zero_gets_no_follow_up(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    monkeypatch.setenv("FAKECLAUDE_EXIT_CODE", "1")

    with pytest.raises(RunError, match="exit status 1"):
        await run_loop(_one_task_list(), tasks_file)

    assert len(fake_claude_records(record)) == 1


@pytest.mark.parametrize(
    "line",
    [
        pytest.param(COMPLETED_LINE, id="completed"),
        pytest.param('{"state":"failed","error":"boom"}', id="failed"),
    ],
)
async def test_run_loop_a_first_valid_line_gets_no_follow_up(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, line: str
) -> None:
    monkeypatch.setenv("FAKECLAUDE_OUTPUT", line)

    # A failed line ends the run with an error; only the call count matters here.
    with contextlib.suppress(RunError):
        await run_loop(_one_task_list(), tmp_path / "tasks.yaml")

    assert len(fake_claude_records(record)) == 1


class _FollowUpFrontEnd(PlainFrontEnd):
    """The plain front end that notes each follow-up report and each finished session."""

    def __init__(self) -> None:
        super().__init__()
        self.retries: list[tuple[int, str, bool]] = []
        self.finished: list[int] = []

    def result_retried(self, task: Task, session_id: str, recovered: bool) -> None:
        self.retries.append((task.id, session_id, recovered))

    def session_finished(self, task: Task, seconds: float) -> None:
        self.finished.append(task.id)


@pytest.mark.parametrize(
    ("first_output", "resume_output", "expected_retries"),
    [
        pytest.param("", COMPLETED_LINE, [True], id="recovered"),
        pytest.param(
            "", '{"state":"failed","error":"boom"}', [True], id="recovered as failed"
        ),
        pytest.param("", "not json at all", [False], id="not recovered"),
        pytest.param(COMPLETED_LINE, "", [], id="first line valid"),
    ],
)
async def test_run_loop_reports_the_follow_up_to_the_front_end(
    record: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    first_output: str,
    resume_output: str,
    expected_retries: list[bool],
) -> None:
    monkeypatch.setenv("FAKECLAUDE_OUTPUT", first_output)
    monkeypatch.setenv("FAKECLAUDE_RESUME_OUTPUT", resume_output)
    front_end = _FollowUpFrontEnd()

    # A failed or unrecovered line ends the run with an error; only the reports matter.
    with contextlib.suppress(RunError):
        await run_loop(_one_task_list(), tmp_path / "tasks.yaml", front_end=front_end)

    calls = fake_claude_records(record)
    session_id = calls[0]["argv"][-1]
    assert front_end.retries == [(1, session_id, ok) for ok in expected_retries]
    assert front_end.finished == [1]


async def test_run_loop_stop_during_the_follow_up_leaves_the_task_pending(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    monkeypatch.setenv("FAKECLAUDE_OUTPUT", "")
    monkeypatch.setenv("FAKECLAUDE_BLOCK_ON", "Reply with only the result line")
    write_file(tasks_file, TWO_PENDING_YAML)
    task_list = tasks.parse_tasks(TWO_PENDING_YAML)

    run = asyncio.ensure_future(run_loop(task_list, tasks_file))
    # The first session exits at once, so the second record is the follow-up.
    await _wait_until(
        lambda: len(fake_claude_records(record)) == 2,
        "fake claude never started the follow-up",
    )
    error = await cancel_run(run)

    assert "task 1" in str(error)
    assert [task.state for task in saved_tasks(tasks_file).tasks] == [PENDING, PENDING]


async def test_run_loop_cancel_mid_task_stops_quickly(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ready = tmp_path / "ready"
    tasks_file = tmp_path / "tasks.yaml"
    monkeypatch.setenv("FAKECLAUDE_BLOCK", "1")
    monkeypatch.setenv("FAKECLAUDE_READY_FILE", str(ready))
    write_file(tasks_file, TWO_PENDING_YAML)
    task_list = tasks.parse_tasks(TWO_PENDING_YAML)

    run = asyncio.ensure_future(run_loop(task_list, tasks_file))
    await _wait_until(ready.exists, "fake claude never became ready")
    error = await cancel_run(run)

    assert "task 1" in str(error)
    # The fake records a call before it blocks, so one record is the blocked task.
    assert len(fake_claude_records(record)) == 1, (
        "expected the second task never to start"
    )
    assert tasks_file.read_text(encoding="utf-8") == TWO_PENDING_YAML, (
        "the tasks file must be unchanged after a mid-task cancel"
    )


async def test_run_loop_saves_after_each_completed_task(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    monkeypatch.setenv("FAKECLAUDE_BLOCK_ON", "block-second")
    tasks_yaml = TWO_PENDING_YAML.replace("p2", "block-second")
    write_file(tasks_file, tasks_yaml)
    task_list = tasks.parse_tasks(tasks_yaml)

    run = asyncio.ensure_future(run_loop(task_list, tasks_file))
    # The fake's ready file is written by every call, so the second record is
    # what shows that task 2's session has started.
    await _wait_until(
        lambda: len(fake_claude_records(record)) == 2,
        "fake claude never started task 2",
    )
    error = await cancel_run(run)

    assert "task 2" in str(error)
    assert [task.state for task in saved_tasks(tasks_file).tasks] == [
        COMPLETED,
        PENDING,
    ]


def _unsavable_tasks_file(tmp_path: Path) -> tuple[Path, TaskList]:
    """A two-task list and a task file path whose folder is gone.

    A read-only folder would not do: the Docker build runs the tests as root,
    which ignores folder permissions, so the save would succeed there.
    """
    return tmp_path / "removed" / "tasks.yaml", tasks.parse_tasks(TWO_PENDING_YAML)


async def test_run_loop_failed_save_after_completed_task_stops_run(
    record: Path, tmp_path: Path
) -> None:
    tasks_file, task_list = _unsavable_tasks_file(tmp_path)

    with pytest.raises(RunError, match="task 1: First: failed to save task state"):
        await run_loop(task_list, tasks_file)

    assert len(fake_claude_records(record)) == 1, (
        "task 2 must never start once the save has failed"
    )


async def test_run_loop_failed_save_after_failed_task_reports_both(
    fake_claude: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FAKECLAUDE_OUTPUT", '{"state":"failed","error":"boom"}')
    tasks_file, task_list = _unsavable_tasks_file(tmp_path)

    with pytest.raises(RunError) as caught:
        await run_loop(task_list, tasks_file)

    assert "task 1: First failed: boom" in str(caught.value)
    assert "failed to save tasks to" in str(caught.value)


async def test_plain_session_survives_output_that_is_not_utf8(
    fake_claude: Path, tmp_path: Path, capfd: pytest.CaptureFixture[str]
) -> None:
    script = fake_claude / "claude"
    script.write_text(
        '#!/bin/sh\ncat >/dev/null\nprintf \'\\377\\376 binary\\n{"state":"completed","error":""}\\n\'\n'
    )
    tasks_file = tmp_path / "tasks.yaml"
    task_list = TaskList(shared=SHARED, tasks=[Task(id=1, name="a", prompt="p")])
    tasks.save_tasks(str(tasks_file), task_list)

    await run_loop(task_list, tasks_file, session_args=[])

    assert task_list.tasks[0].state == COMPLETED
    assert " binary\n" in capfd.readouterr().out


class _RecordingFrontEnd(PlainFrontEnd):
    """The plain front end that notes run_done and can fail in task_started."""

    def __init__(self, crash: BaseException | None = None) -> None:
        super().__init__()
        self.crash = crash
        self.done: list[str | None] = []
        self.endings: list[tuple[RunResult, int]] = []

    def task_started(self, task: Task) -> None:
        if self.crash is not None:
            raise self.crash

        super().task_started(task)

    def run_done(
        self, error: str | None, seconds: float, result: RunResult, exit_code: int
    ) -> None:
        self.done.append(error)
        self.endings.append((result, exit_code))


async def test_run_done_names_a_crash_and_the_crash_propagates(
    record: Path, tmp_path: Path
) -> None:
    front_end = _RecordingFrontEnd(crash=RuntimeError("boom"))
    task_list = tasks.parse_tasks(TWO_PENDING_YAML)

    with pytest.raises(RuntimeError, match="boom"):
        await run_loop(task_list, tmp_path / "tasks.yaml", front_end=front_end)

    assert len(front_end.done) == 1
    assert "boom" in str(front_end.done[0])


@pytest.mark.parametrize(
    "stop", [asyncio.CancelledError(), KeyboardInterrupt()], ids=["cancel", "ctrl-c"]
)
async def test_run_done_records_a_stop_as_a_stop(
    record: Path, tmp_path: Path, stop: BaseException
) -> None:
    front_end = _RecordingFrontEnd(crash=stop)
    task_list = tasks.parse_tasks(TWO_PENDING_YAML)

    with pytest.raises(type(stop)):
        await run_loop(task_list, tmp_path / "tasks.yaml", front_end=front_end)

    assert front_end.done == ["stopped"]


class _BrokenLogFrontEnd(_RecordingFrontEnd):
    """A front end whose run log cannot take the closing record."""

    def run_done(
        self, error: str | None, seconds: float, result: RunResult, exit_code: int
    ) -> None:
        raise RunLogError("disk full")


async def test_a_run_log_error_does_not_hide_the_error_that_ended_the_run(
    record: Path, tmp_path: Path
) -> None:
    crash = AfterRunFailedError("action failed: hook said no")
    front_end = _BrokenLogFrontEnd(crash=crash)

    with pytest.raises(AfterRunFailedError) as exc:
        await run_loop(
            tasks.parse_tasks(TWO_PENDING_YAML),
            tmp_path / "tasks.yaml",
            front_end=front_end,
        )

    assert exc.value is crash
    assert any("disk full" in note for note in exc.value.__notes__)


async def test_a_run_log_error_alone_still_ends_the_run(
    record: Path, tmp_path: Path
) -> None:
    with pytest.raises(RunLogError, match="disk full"):
        await run_loop(
            tasks.parse_tasks(TWO_PENDING_YAML),
            tmp_path / "tasks.yaml",
            front_end=_BrokenLogFrontEnd(),
        )


async def test_run_done_reports_a_failed_task_and_a_clean_run(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tasks_file = tmp_path / "tasks.yaml"
    clean = _RecordingFrontEnd()
    await run_loop(tasks.parse_tasks(TWO_PENDING_YAML), tasks_file, front_end=clean)

    assert clean.done == [None]

    monkeypatch.setenv("FAKECLAUDE_EXIT_CODE", "1")
    failed = _RecordingFrontEnd()
    with pytest.raises(RunError):
        await run_loop(
            tasks.parse_tasks(TWO_PENDING_YAML), tasks_file, front_end=failed
        )

    assert len(failed.done) == 1
    assert failed.done[0] is not None


async def test_a_clean_run_ends_completed_with_exit_0(
    record: Path, tmp_path: Path
) -> None:
    front_end = _RecordingFrontEnd()

    await run_loop(
        tasks.parse_tasks(TWO_PENDING_YAML),
        tmp_path / "tasks.yaml",
        front_end=front_end,
    )

    assert front_end.endings == [(RunResult.COMPLETED, 0)]


async def test_a_failed_task_ends_failed_with_exit_1(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FAKECLAUDE_EXIT_CODE", "1")
    front_end = _RecordingFrontEnd()

    with pytest.raises(RunError):
        await run_loop(
            tasks.parse_tasks(TWO_PENDING_YAML),
            tmp_path / "tasks.yaml",
            front_end=front_end,
        )

    assert front_end.endings == [(RunResult.FAILED, 1)]


async def test_a_crash_that_is_not_an_milhouse_error_ends_failed_with_exit_1(
    record: Path, tmp_path: Path
) -> None:
    front_end = _RecordingFrontEnd(crash=RuntimeError("boom"))

    with pytest.raises(RuntimeError, match="boom"):
        await run_loop(
            tasks.parse_tasks(TWO_PENDING_YAML),
            tmp_path / "tasks.yaml",
            front_end=front_end,
        )

    assert front_end.endings == [(RunResult.FAILED, 1)]


@pytest.mark.parametrize(
    ("stop", "exit_code"),
    [(Stop(), 130), (Stop(signal.SIGTERM), 143)],
    ids=["sigint", "sigterm"],
)
async def test_a_stop_ends_stopped_with_the_signals_exit(
    record: Path, tmp_path: Path, stop: Stop, exit_code: int
) -> None:
    front_end = _RecordingFrontEnd(crash=asyncio.CancelledError())

    with pytest.raises(asyncio.CancelledError):
        await run_loop(
            tasks.parse_tasks(TWO_PENDING_YAML),
            tmp_path / "tasks.yaml",
            front_end=front_end,
            stop=stop,
        )

    assert front_end.endings == [(RunResult.STOPPED, exit_code)]


# The task review: the prompts are short and carry a marker each, so a test can
# tell from a session's stdin which kind of session it was.
REVIEW_SETTINGS = ReviewSettings(
    review_prompt="REVIEW PROMPT: write the findings to {findings_file}",
    remediation_prompt="REMEDIATION PROMPT: fix the findings in {findings_file}",
    max_rounds=1,
)
OPEN_FINDING_YAML = (
    "- {file: a.py, line: 3, rule: Never-nester, why: nests four deep}\n"
)
OPEN_FINDING = Finding(file="a.py", line=3, rule="Never-nester", why="nests four deep")
FAILED_LINE = '{"state":"failed","error":"could not read the diff"}'

# One step of the fake claude's script per session. An empty step is a session
# that just completes; the others also write the findings file the prompt names.
PLAIN_SESSION: dict[str, str] = {}
REVIEW_WITH_FINDING = {"FAKECLAUDE_FINDINGS": OPEN_FINDING_YAML}
CLEAN_REVIEW = {"FAKECLAUDE_FINDINGS": "[]\n"}


class _ReviewFrontEnd(PlainFrontEnd):
    """The plain front end that notes, in order, every session, action, and review step."""

    def __init__(self) -> None:
        super().__init__()
        self.events: list[str] = []
        self.steps: list[tuple[str, int, str | None, int]] = []

    async def run_session(
        self, task: Task, argv: Sequence[str], stdin_text: str
    ) -> SessionResult:
        self.events.append(_session_kind(stdin_text))
        return await super().run_session(task, argv, stdin_text)

    async def run_action(
        self, task: Task, action: Action, env: Mapping[str, str]
    ) -> str | None:
        self.events.append(f"action {action.command}")
        return await super().run_action(task, action, env)

    def review_step_finished(
        self,
        task: Task,
        kind: str,
        round: int,
        error: str | None,
        findings: int,
        seconds: float,
    ) -> None:
        self.steps.append((kind, round, error, findings))
        super().review_step_finished(task, kind, round, error, findings, seconds)


def _session_kind(stdin_text: str) -> str:
    """Name a session from what it was sent: task, review, final review, remediation, or a follow-up."""
    if stdin_text == f"{RESULT_REQUEST}\n":
        return "follow-up"

    if "REMEDIATION PROMPT" in stdin_text:
        return "remediation"

    if "-final.yaml" in stdin_text:
        return "final review"

    if "REVIEW PROMPT" in stdin_text:
        return "review"

    return "task"


def _reviewed_task_list(
    own: list[Action] | None = None,
    after_task: list[Action] | None = None,
    shared_cap: int | None = None,
) -> TaskList:
    task = Task(id=1, name="Only", prompt="p", task_review=True, actions=own or [])
    shared = Shared(
        prompt="shared", after_task=after_task, max_task_review_rounds=shared_cap
    )
    return TaskList(shared=shared, tasks=[task])


def _findings_path(tmp_path: Path, name: str) -> Path:
    """Where the loop puts a review's findings file: `round1`, `final`, and so on."""
    return tmp_path / "run" / f"findings-task1-{name}.yaml"


def _saved_states(tmp_path: Path) -> list[tuple[str, str]]:
    """The state and error of every task in the saved task file."""
    saved = saved_tasks(tmp_path / "tasks.yaml")
    return [(task.state, task.error) for task in saved.tasks]


async def _run_reviewed(
    tmp_path: Path,
    task_list: TaskList,
    front_end: PlainFrontEnd,
    max_rounds: int = 1,
) -> None:
    """Run the loop with the task review on and the run's folder at tmp_path / run."""
    (tmp_path / "run").mkdir(exist_ok=True)
    await run_loop(
        task_list,
        tmp_path / "tasks.yaml",
        front_end=front_end,
        review=replace(REVIEW_SETTINGS, max_rounds=max_rounds),
        run_folder=tmp_path / "run",
    )


async def test_clean_review_completes_with_no_remediation(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script_fake_claude(monkeypatch, tmp_path, [PLAIN_SESSION, CLEAN_REVIEW])
    task_list = _reviewed_task_list()
    front_end = _ReviewFrontEnd()

    await _run_reviewed(tmp_path, task_list, front_end)

    calls = fake_claude_records(record)
    findings_path = _findings_path(tmp_path, "round1")
    task = task_list.tasks[0]
    assert front_end.events == ["task", "review"]
    assert calls[1]["stdin"] == (
        f"REVIEW PROMPT: write the findings to {findings_path}\n\n{task.text()}\n"
    )
    assert front_end.steps == [("review", 1, None, 0)]
    assert _saved_states(tmp_path) == [(COMPLETED, "")]


async def test_review_session_gets_the_run_folder_as_an_added_dir(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script_fake_claude(monkeypatch, tmp_path, [PLAIN_SESSION, CLEAN_REVIEW])

    await _run_reviewed(tmp_path, _reviewed_task_list(), _ReviewFrontEnd())

    review_argv = fake_claude_records(record)[1]["argv"]
    # --add-dir takes a list, so it is the last flag and the folder is the last word.
    assert review_argv[-2:] == ["--add-dir", str(tmp_path / "run")]


async def test_resume_retry_of_a_review_keeps_the_added_dir(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    dropped_result_line = {"FAKECLAUDE_FINDINGS": "[]\n", "FAKECLAUDE_OUTPUT": ""}
    script_fake_claude(
        monkeypatch, tmp_path, [PLAIN_SESSION, dropped_result_line, PLAIN_SESSION]
    )

    await _run_reviewed(tmp_path, _reviewed_task_list(), _ReviewFrontEnd())

    calls = fake_claude_records(record)
    assert len(calls) == 3
    review_argv = calls[1]["argv"]
    resume_argv = calls[2]["argv"]
    assert "--session-id" in review_argv
    assert "--resume" in resume_argv
    assert resume_argv[-2:] == ["--add-dir", str(tmp_path / "run")]


async def test_remediation_session_gets_the_run_folder_as_an_added_dir(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    steps = [PLAIN_SESSION, REVIEW_WITH_FINDING, PLAIN_SESSION, CLEAN_REVIEW]
    script_fake_claude(monkeypatch, tmp_path, steps)
    front_end = _ReviewFrontEnd()

    await _run_reviewed(tmp_path, _reviewed_task_list(), front_end, max_rounds=2)

    calls = fake_claude_records(record)
    assert front_end.events == ["task", "review", "remediation", "review"]
    run_folder = str(tmp_path / "run")
    for index in (1, 2, 3):
        assert calls[index]["argv"][-2:] == ["--add-dir", run_folder]


async def test_task_session_argv_is_unchanged(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script_fake_claude(monkeypatch, tmp_path, [PLAIN_SESSION, CLEAN_REVIEW])

    await _run_reviewed(tmp_path, _reviewed_task_list(), _ReviewFrontEnd())

    task_argv = fake_claude_records(record)[0]["argv"]
    assert "--add-dir" not in task_argv
    assert without_session_id(task_argv) == ["--print", *bypass_args()]


async def test_findings_then_clean_second_review_stops_early(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    steps = [PLAIN_SESSION, REVIEW_WITH_FINDING, PLAIN_SESSION, CLEAN_REVIEW]
    script_fake_claude(monkeypatch, tmp_path, steps)
    front_end = _ReviewFrontEnd()

    await _run_reviewed(tmp_path, _reviewed_task_list(), front_end, max_rounds=2)

    assert front_end.events == ["task", "review", "remediation", "review"]
    assert front_end.steps == [
        ("review", 1, None, 1),
        ("remediation", 1, None, 1),
        ("review", 2, None, 0),
    ]
    assert _findings_path(tmp_path, "round1").exists()
    assert _findings_path(tmp_path, "round2").exists()
    assert not _findings_path(tmp_path, "final").exists()


async def test_session_order_with_one_round(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    steps = [PLAIN_SESSION, REVIEW_WITH_FINDING, PLAIN_SESSION, REVIEW_WITH_FINDING]
    script_fake_claude(monkeypatch, tmp_path, steps)
    own = [Action(command="echo own")]
    after_task = [Action(command="echo shared")]
    task_list = _reviewed_task_list(own, after_task)
    front_end = _ReviewFrontEnd()

    await _run_reviewed(tmp_path, task_list, front_end)

    calls = fake_claude_records(record)
    assert [_session_kind(call["stdin"]) for call in calls] == [
        "task",
        "review",
        "remediation",
        "final review",
    ]
    round_one = str(_findings_path(tmp_path, "round1"))
    final = str(_findings_path(tmp_path, "final"))
    assert round_one in calls[1]["stdin"]
    assert round_one in calls[2]["stdin"]
    assert final in calls[3]["stdin"]
    # The task's own actions run before the first review and after the
    # remediation; the shared ones once, after the last review.
    assert front_end.events == [
        "task",
        "action echo own",
        "review",
        "remediation",
        "action echo own",
        "final review",
        "action echo shared",
    ]
    assert front_end.steps == [
        ("review", 1, None, 1),
        ("remediation", 1, None, 1),
        ("final review", 2, None, 1),
    ]


async def test_shared_cap_overrides_the_config_cap(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    steps = [
        PLAIN_SESSION,
        REVIEW_WITH_FINDING,
        PLAIN_SESSION,
        REVIEW_WITH_FINDING,
        PLAIN_SESSION,
        REVIEW_WITH_FINDING,
    ]
    script_fake_claude(monkeypatch, tmp_path, steps)
    task_list = _reviewed_task_list(shared_cap=2)
    front_end = _ReviewFrontEnd()

    await _run_reviewed(tmp_path, task_list, front_end, max_rounds=1)

    assert front_end.events == [
        "task",
        "review",
        "remediation",
        "review",
        "remediation",
        "final review",
    ]
    assert front_end.steps == [
        ("review", 1, None, 1),
        ("remediation", 1, None, 1),
        ("review", 2, None, 1),
        ("remediation", 2, None, 1),
        ("final review", 3, None, 1),
    ]


async def test_shared_cap_below_the_config_cap(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    steps = [PLAIN_SESSION, REVIEW_WITH_FINDING, PLAIN_SESSION, REVIEW_WITH_FINDING]
    script_fake_claude(monkeypatch, tmp_path, steps)
    task_list = _reviewed_task_list(shared_cap=1)
    front_end = _ReviewFrontEnd()

    await _run_reviewed(tmp_path, task_list, front_end, max_rounds=3)

    assert front_end.events == ["task", "review", "remediation", "final review"]
    assert front_end.steps == [
        ("review", 1, None, 1),
        ("remediation", 1, None, 1),
        ("final review", 2, None, 1),
    ]


async def test_after_task_runs_once_after_the_last_review(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    steps = [PLAIN_SESSION, REVIEW_WITH_FINDING, PLAIN_SESSION, CLEAN_REVIEW]
    script_fake_claude(monkeypatch, tmp_path, steps)
    own = [Action(command="echo own")]
    after_task = [Action(command="echo shared")]
    front_end = _ReviewFrontEnd()

    await _run_reviewed(
        tmp_path, _reviewed_task_list(own, after_task), front_end, max_rounds=2
    )

    assert front_end.events == [
        "task",
        "action echo own",
        "review",
        "remediation",
        "action echo own",
        "review",
        "action echo shared",
    ]


async def test_remediation_prompt_holds_only_the_findings(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    task_reply = f"TASK-SUMMARY all done\n{COMPLETED_LINE}"
    review_reply = f"REVIEW-PRAISE looks good\n{COMPLETED_LINE}"
    steps = [
        {"FAKECLAUDE_OUTPUT": task_reply},
        {**REVIEW_WITH_FINDING, "FAKECLAUDE_OUTPUT": review_reply},
        PLAIN_SESSION,
        CLEAN_REVIEW,
    ]
    script_fake_claude(monkeypatch, tmp_path, steps)
    task_list = _reviewed_task_list()

    await _run_reviewed(tmp_path, task_list, _ReviewFrontEnd(), max_rounds=2)

    remediation = fake_claude_records(record)[2]["stdin"]
    findings_path = _findings_path(tmp_path, "round1")
    task = task_list.tasks[0]
    assert findings_path.exists()
    assert remediation == (
        f"REMEDIATION PROMPT: fix the findings in {findings_path}\n\n{task.text()}\n"
    )
    assert "TASK-SUMMARY" not in remediation
    assert "REVIEW-PRAISE" not in remediation
    assert "shared" not in remediation


async def test_review_reporting_failed_fails_the_task(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The findings file is valid and clean; the failed result line still wins.
    failed_review = {**CLEAN_REVIEW, "FAKECLAUDE_OUTPUT": FAILED_LINE}
    script_fake_claude(monkeypatch, tmp_path, [PLAIN_SESSION, failed_review])
    front_end = _ReviewFrontEnd()

    with pytest.raises(RunError, match="could not read the diff"):
        await _run_reviewed(tmp_path, _reviewed_task_list(), front_end)

    assert front_end.steps == [("review", 1, "could not read the diff", 0)]
    assert _saved_states(tmp_path) == [(FAILED, "could not read the diff")]


@pytest.mark.parametrize(
    ("steps", "want_error"),
    [
        pytest.param(
            [{**CLEAN_REVIEW, "FAKECLAUDE_EXIT_CODE": "3"}],
            "exit status 3",
            id="exits non-zero",
        ),
        pytest.param(
            [{**CLEAN_REVIEW, "FAKECLAUDE_OUTPUT": ""}, {"FAKECLAUDE_OUTPUT": ""}],
            "wrote no result line",
            id="no result line even after the follow-up",
        ),
    ],
)
async def test_review_that_exits_badly_or_drops_its_result_line_fails_the_task(
    record: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    steps: list[dict[str, str]],
    want_error: str,
) -> None:
    script_fake_claude(monkeypatch, tmp_path, [PLAIN_SESSION, *steps])
    front_end = _ReviewFrontEnd()

    with pytest.raises(RunError, match=want_error):
        await _run_reviewed(tmp_path, _reviewed_task_list(), front_end)

    [(state, error)] = _saved_states(tmp_path)
    assert state == FAILED
    assert want_error in error
    assert "remediation" not in front_end.events


@pytest.mark.parametrize(
    ("remediation", "want_error"),
    [
        pytest.param(
            [{"FAKECLAUDE_OUTPUT": FAILED_LINE}],
            "could not read the diff",
            id="reports failed",
        ),
        pytest.param(
            [{"FAKECLAUDE_EXIT_CODE": "3"}], "exit status 3", id="exits non-zero"
        ),
        pytest.param(
            [{"FAKECLAUDE_OUTPUT": ""}, {"FAKECLAUDE_OUTPUT": ""}],
            "wrote no result line",
            id="no result line even after the follow-up",
        ),
    ],
)
async def test_remediation_that_fails_fails_the_task_with_no_more_work(
    record: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    remediation: list[dict[str, str]],
    want_error: str,
) -> None:
    steps = [PLAIN_SESSION, REVIEW_WITH_FINDING, *remediation]
    script_fake_claude(monkeypatch, tmp_path, steps)
    task_list = _reviewed_task_list([Action(command="echo own")])
    front_end = _ReviewFrontEnd()

    with pytest.raises(RunError, match=want_error):
        await _run_reviewed(tmp_path, task_list, front_end, max_rounds=2)

    # The own actions ran once, before the review, and nothing followed the
    # failure; a follow-up that asked for the result line is part of the remediation.
    sessions_and_actions = [e for e in front_end.events if e != "follow-up"]
    assert sessions_and_actions == ["task", "action echo own", "review", "remediation"]
    [(state, error)] = _saved_states(tmp_path)
    assert state == FAILED
    assert want_error in error


UNUSABLE_FINDINGS = {
    "no file written": None,
    "empty file": "",
    "invalid yaml": "- {file: a.py\n",
    "top level is a mapping": "file: a.py\nline: 1\nrule: r\nwhy: w\n",
    "line is a string": "- {file: a.py, line: '3', rule: r, why: w}\n",
    "a field is missing": "- {file: a.py, line: 3, rule: r}\n",
    "an extra field": "- {file: a.py, line: 3, rule: r, why: w, extra: x}\n",
}


@pytest.mark.parametrize(
    "findings", UNUSABLE_FINDINGS.values(), ids=UNUSABLE_FINDINGS.keys()
)
async def test_unparseable_findings_file_fails_the_task(
    record: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    findings: str | None,
) -> None:
    review = PLAIN_SESSION if findings is None else {"FAKECLAUDE_FINDINGS": findings}
    script_fake_claude(monkeypatch, tmp_path, [PLAIN_SESSION, review])
    front_end = _ReviewFrontEnd()
    findings_path = str(_findings_path(tmp_path, "round1"))

    with pytest.raises(RunError, match="findings file"):
        await _run_reviewed(tmp_path, _reviewed_task_list(), front_end)

    # The reason is in the saved error and in the review step's own record.
    [(state, saved_error)] = _saved_states(tmp_path)
    assert state == FAILED
    assert findings_path in saved_error
    [(kind, _, step_error, _)] = front_end.steps
    assert kind == "review"
    assert step_error is not None
    assert findings_path in step_error
    assert front_end.events == ["task", "review"]


async def test_unusable_findings_file_from_the_final_review_fails_the_task(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    steps = [PLAIN_SESSION, REVIEW_WITH_FINDING, PLAIN_SESSION, PLAIN_SESSION]
    script_fake_claude(monkeypatch, tmp_path, steps)

    with pytest.raises(RunError, match="findings-task1-final.yaml"):
        await _run_reviewed(tmp_path, _reviewed_task_list(), _ReviewFrontEnd())

    [(state, _)] = _saved_states(tmp_path)
    assert state == FAILED


async def test_actions_failing_after_remediation_fails_the_task(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    steps = [PLAIN_SESSION, REVIEW_WITH_FINDING, PLAIN_SESSION]
    script_fake_claude(monkeypatch, tmp_path, steps)
    # Passes the first time it runs and fails every time after.
    marker = tmp_path / "ran-once"
    once = Action(command=f"test ! -e '{marker}' && touch '{marker}'")
    front_end = _ReviewFrontEnd()

    with pytest.raises(RunError, match="failed: exit status 1"):
        await _run_reviewed(
            tmp_path, _reviewed_task_list([once]), front_end, max_rounds=2
        )

    # Two rounds were allowed, and still no second review came.
    assert front_end.events == [
        "task",
        f"action {once.command}",
        "review",
        "remediation",
        f"action {once.command}",
    ]
    assert len(fake_claude_records(record)) == 3
    [(state, error)] = _saved_states(tmp_path)
    assert state == FAILED
    assert "action" in error


async def test_actions_failing_before_the_review_skip_the_review(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script_fake_claude(monkeypatch, tmp_path, [PLAIN_SESSION])
    task_list = _reviewed_task_list([Action(command="false")])
    front_end = _ReviewFrontEnd()

    with pytest.raises(RunError, match="action"):
        await _run_reviewed(tmp_path, task_list, front_end)

    assert front_end.events == ["task", "action false"]
    assert front_end.steps == []


async def test_after_task_failing_fails_the_reviewed_task(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script_fake_claude(monkeypatch, tmp_path, [PLAIN_SESSION, CLEAN_REVIEW])
    task_list = _reviewed_task_list(after_task=[Action(command="false")])
    front_end = _ReviewFrontEnd()

    with pytest.raises(RunError, match="action"):
        await _run_reviewed(tmp_path, task_list, front_end)

    assert front_end.events == ["task", "review", "action false"]
    [(state, _)] = _saved_states(tmp_path)
    assert state == FAILED


async def test_task_without_opt_in_runs_one_actions_call(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lists: list[list[str]] = []
    real_run_actions = loop.run_actions

    async def counting_run_actions(
        task: Task,
        actions: Sequence[Action],
        override: str,
        front_end: PlainFrontEnd,
        env: Mapping[str, str],
    ) -> tuple[str, str]:
        lists.append([action.command for action in actions])
        return await real_run_actions(task, actions, override, front_end, env)

    monkeypatch.setattr(loop, "run_actions", counting_run_actions)
    task = Task(id=1, name="Only", prompt="p", actions=[Action(command="echo own")])
    shared = Shared(prompt="shared", after_task=[Action(command="echo shared")])
    front_end = _ReviewFrontEnd()

    # Review settings are given, as in a real run; the task simply does not opt in.
    await run_loop(
        TaskList(shared=shared, tasks=[task]),
        tmp_path / "tasks.yaml",
        front_end=front_end,
        review=REVIEW_SETTINGS,
        run_folder=tmp_path,
    )

    assert lists == [["echo own", "echo shared"]]
    assert front_end.events == ["task", "action echo own", "action echo shared"]
    assert front_end.steps == []
    assert len(fake_claude_records(record)) == 1


@pytest.mark.parametrize(
    ("blocked", "steps"),
    [
        pytest.param(
            "REVIEW PROMPT", [PLAIN_SESSION, PLAIN_SESSION], id="during the review"
        ),
        pytest.param(
            "REMEDIATION PROMPT",
            [PLAIN_SESSION, REVIEW_WITH_FINDING, PLAIN_SESSION],
            id="during the remediation",
        ),
    ],
)
async def test_stop_during_review_leaves_task_pending(
    record: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    blocked: str,
    steps: list[dict[str, str]],
) -> None:
    task_list = _reviewed_task_list()
    tasks.save_tasks(str(tmp_path / "tasks.yaml"), task_list)
    script_fake_claude(monkeypatch, tmp_path, steps)
    monkeypatch.setenv("FAKECLAUDE_BLOCK_ON", blocked)

    run = asyncio.ensure_future(_run_reviewed(tmp_path, task_list, _ReviewFrontEnd()))
    await _wait_until(
        lambda: len(fake_claude_records(record)) == len(steps),
        f"fake claude never reached the session that blocks on {blocked}",
    )
    error = await cancel_run(run)

    assert "task 1" in str(error)
    assert _saved_states(tmp_path) == [(PENDING, "")]


@pytest.mark.parametrize(
    ("steps", "want"),
    [
        pytest.param([CLEAN_REVIEW], [], id="a clean review"),
        pytest.param(
            [REVIEW_WITH_FINDING, PLAIN_SESSION, CLEAN_REVIEW],
            [],
            id="clean after a remediation",
        ),
        pytest.param(
            [REVIEW_WITH_FINDING, PLAIN_SESSION, REVIEW_WITH_FINDING],
            [OPEN_FINDING],
            id="still open after the final review",
        ),
    ],
)
async def test_review_rounds_return_the_findings_left_open(
    record: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    steps: list[dict[str, str]],
    want: list[Finding],
) -> None:
    script_fake_claude(monkeypatch, tmp_path, steps)
    (tmp_path / "run").mkdir()
    task_list = _reviewed_task_list()
    options = loop.RunOptions(
        tasks_file=str(tmp_path / "tasks.yaml"),
        action_timeout="",
        session_args=bypass_args(),
        log_dir=str(tmp_path / "logs"),
        review=REVIEW_SETTINGS,
        run_folder=str(tmp_path / "run"),
    )

    ended, open_findings = await loop._review_rounds(
        task_list.tasks[0], task_list, options, PlainFrontEnd(), {}
    )

    assert ended == loop._Outcome(COMPLETED, "")
    assert open_findings == want


async def test_opted_in_task_without_review_settings_fails(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script_fake_claude(monkeypatch, tmp_path, [PLAIN_SESSION])

    with pytest.raises(RunError, match="review settings"):
        await run_loop(_reviewed_task_list(), tmp_path / "tasks.yaml")

    assert len(fake_claude_records(record)) == 1


def _fake_gh(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, sleep_on_create: bool = False
) -> Path:
    """Put a gh on PATH that records its first two arguments and succeeds; return the record file.

    With sleep_on_create, `gh issue create` records itself and then hangs, so a
    test can stop the run while an issue is being filed.
    """
    bin_dir = tmp_path / "ghbin"
    bin_dir.mkdir()
    record = tmp_path / "gh-record.log"
    script = bin_dir / "gh"
    hang = 'if [ "$2" = create ]; then sleep 30; fi\n' if sleep_on_create else ""
    script.write_text(
        "#!/bin/sh\n"
        'printf "%s %s\\n" "$1" "$2" >> "$GH_RECORD"\n'
        f"{hang}"
        "echo https://github.com/example/repo/issues/1\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ.get('PATH', '')}")
    monkeypatch.setenv("GH_RECORD", str(record))
    return record


async def test_failed_task_files_no_issues(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    gh_record = _fake_gh(tmp_path, monkeypatch)
    failing_remediation = {"FAKECLAUDE_OUTPUT": FAILED_LINE}
    script_fake_claude(
        monkeypatch,
        tmp_path,
        [PLAIN_SESSION, REVIEW_WITH_FINDING, failing_remediation],
    )

    with pytest.raises(RunError):
        await _run_reviewed(tmp_path, _reviewed_task_list(), _ReviewFrontEnd())

    assert not gh_record.exists()


async def test_completed_task_with_open_findings_files_them(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    gh_record = _fake_gh(tmp_path, monkeypatch)
    # One round, so the final review lists the finding again.
    script_fake_claude(
        monkeypatch,
        tmp_path,
        [PLAIN_SESSION, REVIEW_WITH_FINDING, PLAIN_SESSION, REVIEW_WITH_FINDING],
    )

    await _run_reviewed(tmp_path, _reviewed_task_list(), _ReviewFrontEnd())

    assert gh_record.read_text().splitlines() == ["auth status", "issue create"]
    assert _saved_states(tmp_path) == [(COMPLETED, "")]


async def test_every_open_finding_is_filed(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    gh_record = _fake_gh(tmp_path, monkeypatch)
    three_findings = {
        "FAKECLAUDE_FINDINGS": (
            "- {file: a.py, line: 1, rule: First rule, why: first reason}\n"
            "- {file: b.py, line: 2, rule: Second rule, why: second reason}\n"
            "- {file: c.py, line: 3, rule: Third rule, why: third reason}\n"
        )
    }
    # One round, so the final review lists all three findings again.
    steps = [PLAIN_SESSION, three_findings, PLAIN_SESSION, three_findings]
    script_fake_claude(monkeypatch, tmp_path, steps)

    await _run_reviewed(tmp_path, _reviewed_task_list(), _ReviewFrontEnd())

    assert gh_record.read_text().splitlines() == ["auth status"] + ["issue create"] * 3


async def test_completed_task_with_no_findings_runs_no_gh(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    gh_record = _fake_gh(tmp_path, monkeypatch)
    script_fake_claude(monkeypatch, tmp_path, [PLAIN_SESSION, CLEAN_REVIEW])

    await _run_reviewed(tmp_path, _reviewed_task_list(), _ReviewFrontEnd())

    assert not gh_record.exists()


async def test_stop_during_issue_filing_leaves_the_task_completed(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    gh_record = _fake_gh(tmp_path, monkeypatch, sleep_on_create=True)
    steps = [PLAIN_SESSION, REVIEW_WITH_FINDING, PLAIN_SESSION, REVIEW_WITH_FINDING]
    script_fake_claude(monkeypatch, tmp_path, steps)
    task_list = _reviewed_task_list()
    tasks.save_tasks(str(tmp_path / "tasks.yaml"), task_list)

    run = asyncio.ensure_future(_run_reviewed(tmp_path, task_list, _ReviewFrontEnd()))
    await _wait_until(
        lambda: gh_record.exists() and "issue create" in gh_record.read_text(),
        "gh never reached issue create",
    )
    error = await cancel_run(run)

    assert str(error) == "task 1: Only: stopped while filing issues"
    assert _saved_states(tmp_path) == [(COMPLETED, "")]

    # A rerun skips the finished task: no session starts.
    sessions_before = len(fake_claude_records(record))
    await _run_reviewed(
        tmp_path,
        tasks.parse_tasks((tmp_path / "tasks.yaml").read_text()),
        PlainFrontEnd(),
    )

    assert len(fake_claude_records(record)) == sessions_before


async def test_failed_after_task_files_no_issues(
    record: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    gh_record = _fake_gh(tmp_path, monkeypatch)
    # One round, so the final review leaves the finding open.
    script_fake_claude(
        monkeypatch,
        tmp_path,
        [PLAIN_SESSION, REVIEW_WITH_FINDING, PLAIN_SESSION, REVIEW_WITH_FINDING],
    )
    task_list = _reviewed_task_list(after_task=[Action(command="false")])

    with pytest.raises(RunError, match="action"):
        await _run_reviewed(tmp_path, task_list, _ReviewFrontEnd())

    assert not gh_record.exists()
    [(state, _)] = _saved_states(tmp_path)
    assert state == FAILED
