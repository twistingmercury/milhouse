"""prepare: the checks a run starts with, run again on Start, and nothing written before they pass."""

import json
from dataclasses import replace
from pathlib import Path

import pytest
from helpers import block_saving, write_file

from milhouse.config import ReviewSettings
from milhouse.engine.sandbox import sandbox_args
from milhouse.engine.stop import Stop
from milhouse.errors import (
    INVALID_CONFIG,
    TASK_FILE_UNWRITABLE,
    FailedTasksError,
    RefusedError,
    RunLogError,
)
from milhouse.record.runlog import RunLog
from milhouse.sandboxes import sandboxes_dir
from milhouse.tasks import Action, parse_tasks
from milhouse.tui.prepare import prepare
from milhouse.tui.settings import Permissions, RunSettings

TASKS = """shared:
  prompt: do it
tasks:
  - id: 1
    name: First
    prompt: p
"""


def _settings(folder: Path, **changes: object) -> RunSettings:
    tasks_file = write_file(folder / "run" / "tasks.yaml", TASKS)
    settings = RunSettings(
        tasks_file=tasks_file, permissions=Permissions.SKIP, logging=False
    )
    return replace(settings, **changes)


async def test_prepare_puts_the_apps_stop_into_the_run_options(
    work_dir: Path,
) -> None:
    stop = Stop()

    prepared = await prepare(_settings(work_dir), stop)

    assert prepared.options.stop is stop


async def test_prepare_returns_the_options_for_a_valid_setup(work_dir: Path) -> None:
    settings = _settings(work_dir)

    prepared = await prepare(settings)

    assert prepared.options.tasks_file == settings.tasks_file
    assert prepared.log is None
    prepared.close()


async def test_closing_a_prepared_run_twice_is_harmless(work_dir: Path) -> None:
    prepared = await prepare(_settings(work_dir, logging=True))

    prepared.close()
    prepared.close()


async def test_prepare_gives_the_run_the_log_folder_even_with_logging_off(
    work_dir: Path,
) -> None:
    settings = _settings(work_dir, logging=False)

    prepared = await prepare(settings)

    assert prepared.options.log_dir == str(settings.log_folder())
    prepared.close()


async def test_prepare_saves_edited_actions_once_every_check_passes(
    work_dir: Path,
) -> None:
    settings = _settings(work_dir, after_task=[Action(command="true", timeout="5s")])

    prepared = await prepare(settings)

    saved = parse_tasks(Path(settings.tasks_file).read_text(encoding="utf-8"))
    assert saved.after_task_list() == [Action(command="true", timeout="5s")]
    assert prepared.task_list.after_task_list() == saved.after_task_list()


async def test_prepare_saves_edited_after_run_actions_alone(work_dir: Path) -> None:
    settings = _settings(work_dir, after_run=[Action(command="make build")])

    await prepare(settings)

    saved = parse_tasks(Path(settings.tasks_file).read_text(encoding="utf-8"))
    assert saved.after_run_list() == [Action(command="make build")]


async def test_prepare_save_keeps_a_users_own_tmp_file(work_dir: Path) -> None:
    settings = _settings(work_dir, after_task=[Action(command="true")])
    users = Path(f"{settings.tasks_file}.tmp")
    users.write_text("precious", encoding="utf-8")

    await prepare(settings)

    saved = parse_tasks(Path(settings.tasks_file).read_text(encoding="utf-8"))
    assert saved.after_task_list() == [Action(command="true")]
    assert users.read_bytes() == b"precious"


async def test_prepare_opens_the_run_log_in_an_ignored_folder(work_dir: Path) -> None:
    settings = _settings(work_dir, logging=True)

    prepared = await prepare(settings)
    prepared.close()

    assert prepared.log is not None
    assert list((work_dir / "run" / "logs").glob("*/run.jsonl"))


async def test_prepare_leaves_the_task_file_alone_when_the_log_cannot_open(
    work_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(path: Path, info: object) -> RunLog:
        raise RunLogError("no room")

    monkeypatch.setattr(RunLog, "open", refuse)
    settings = _settings(work_dir, logging=True, after_task=[Action(command="true")])
    before = Path(settings.tasks_file).read_bytes()

    with pytest.raises(RunLogError):
        await prepare(settings)

    assert Path(settings.tasks_file).read_bytes() == before


async def test_prepare_refuses_and_removes_the_run_folder_when_saving_the_actions_fails(
    work_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(work_dir, logging=True, after_task=[Action(command="true")])
    block_saving(monkeypatch)
    before = Path(settings.tasks_file).read_bytes()

    with pytest.raises(RefusedError) as caught:
        await prepare(settings)

    assert caught.value.reason == "task-file-unwritable"
    assert "failed to save tasks to" in caught.value.message
    assert Path(settings.tasks_file).read_bytes() == before
    assert not (work_dir / "run" / "logs").exists(), "the logs/ it made is removed too"


async def test_prepare_keeps_a_logs_folder_that_was_there_when_saving_the_actions_fails(
    work_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(work_dir, logging=True, after_task=[Action(command="true")])
    (work_dir / "run" / "logs").mkdir()
    block_saving(monkeypatch)

    with pytest.raises(RefusedError):
        await prepare(settings)

    assert list((work_dir / "run" / "logs").iterdir()) == [], "only the run folder goes"


FAILED_TASKS = TASKS + "    state: failed\n    error: boom\n"


def _failed_settings(folder: Path, **changes: object) -> RunSettings:
    settings = _settings(folder, **changes)
    Path(settings.tasks_file).write_text(FAILED_TASKS, encoding="utf-8")
    return settings


async def test_prepare_reset_failed_resets_the_list_and_saves_the_file(
    work_dir: Path,
) -> None:
    settings = _failed_settings(work_dir, reset_failed=True)

    prepared = await prepare(settings)

    saved = parse_tasks(Path(settings.tasks_file).read_text(encoding="utf-8"))
    assert [(task.state, task.error) for task in prepared.task_list.tasks] == [
        ("pending", "")
    ]
    assert [(task.state, task.error) for task in saved.tasks] == [("pending", "")]


async def test_prepare_reset_failed_and_edited_actions_are_saved_together(
    work_dir: Path,
) -> None:
    settings = _failed_settings(
        work_dir, reset_failed=True, after_task=[Action(command="true")]
    )

    await prepare(settings)

    saved = parse_tasks(Path(settings.tasks_file).read_text(encoding="utf-8"))
    assert saved.tasks[0].state == "pending"
    assert saved.after_task_list() == [Action(command="true")]


async def test_prepare_reset_failed_leaves_the_file_alone_when_the_log_cannot_open(
    work_dir: Path,
) -> None:
    settings = _failed_settings(work_dir, reset_failed=True, logging=True)
    # A file where the log folder belongs fails for every user, root included.
    (work_dir / "run" / "logs").write_text("a file, not a folder", encoding="utf-8")

    with pytest.raises(RefusedError) as caught:
        await prepare(settings)

    assert caught.value.reason == "log-unwritable"
    assert Path(settings.tasks_file).read_text(encoding="utf-8") == FAILED_TASKS


async def test_prepare_reset_failed_that_cannot_save_refuses_and_removes_the_run_folder(
    work_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _failed_settings(work_dir, reset_failed=True, logging=True)
    block_saving(monkeypatch)

    with pytest.raises(RefusedError) as caught:
        await prepare(settings)

    assert caught.value.reason == "task-file-unwritable"
    assert Path(settings.tasks_file).read_text(encoding="utf-8") == FAILED_TASKS
    assert not (work_dir / "run" / "logs").exists(), "the logs/ it made is removed too"


async def test_prepare_reset_failed_that_cannot_save_keeps_a_logs_folder_that_was_there(
    work_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _failed_settings(work_dir, reset_failed=True, logging=True)
    (work_dir / "run" / "logs").mkdir()
    block_saving(monkeypatch)

    with pytest.raises(RefusedError):
        await prepare(settings)

    assert list((work_dir / "run" / "logs").iterdir()) == [], "only the run folder goes"


async def test_prepare_reset_failed_that_cannot_save_refuses_without_a_log(
    work_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _failed_settings(work_dir, reset_failed=True, logging=False)
    block_saving(monkeypatch)

    with pytest.raises(RefusedError) as caught:
        await prepare(settings)

    assert caught.value.reason == "task-file-unwritable"


async def test_prepare_refuses_a_failed_task_and_writes_nothing(
    work_dir: Path,
) -> None:
    # Edited actions too: a refusal must not save them either.
    settings = _failed_settings(
        work_dir, logging=True, after_task=[Action(command="true")]
    )

    with pytest.raises(FailedTasksError):
        await prepare(settings)

    assert Path(settings.tasks_file).read_text(encoding="utf-8") == FAILED_TASKS
    assert not (work_dir / "run" / "logs").exists()


def _sandbox_settings(folder: Path, **changes: object) -> RunSettings:
    """A run that picked the sandbox called tight, which lives in the config folder."""
    base = _settings(folder, logging=True)
    return replace(
        base,
        permissions=Permissions.SANDBOX,
        sandbox_file=str(sandboxes_dir() / "tight.json"),
        sandbox_name="tight",
        **changes,
    )


def _refuse_the_task_file_save(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(tasks_file: str, task_list: object) -> None:
        raise RefusedError(TASK_FILE_UNWRITABLE, "failed to save tasks")

    monkeypatch.setattr("milhouse.tui.prepare.save_for_start", refuse)


async def test_prepare_saves_the_task_file_and_writes_no_sandbox_json(
    work_dir: Path,
) -> None:
    settings = _sandbox_settings(work_dir, after_task=[Action(command="true")])

    prepared = await prepare(settings)
    prepared.close()

    assert not (work_dir / "run" / "sandbox.json").exists()
    assert parse_tasks(
        Path(settings.tasks_file).read_text(encoding="utf-8")
    ).shared.after_task


async def test_prepare_runs_a_named_sandbox_from_its_file_as_it_is_now(
    work_dir: Path,
) -> None:
    settings = _sandbox_settings(work_dir)
    # Edited after the dialog picked it: the run reads the file again on Start.
    Path(settings.sandbox_file).write_text(
        '{"sandbox": {"marker": 1}}', encoding="utf-8"
    )

    prepared = await prepare(settings)
    prepared.close()

    args = prepared.options.session_args
    assert args == sandbox_args(settings.sandbox_file)
    assert json.loads(args[args.index("--settings") + 1])["sandbox"]["marker"] == 1


async def test_prepare_logs_the_named_sandbox_files_path(work_dir: Path) -> None:
    settings = _sandbox_settings(work_dir)

    prepared = await prepare(settings)
    prepared.close()

    (ledger,) = (work_dir / "run" / "logs").glob("*/run.jsonl")
    started = json.loads(ledger.read_text(encoding="utf-8").splitlines()[0])
    assert started["sandbox_settings"] == str(sandboxes_dir() / "tight.json")


async def test_prepare_leaves_the_sandbox_file_alone_when_the_save_fails(
    work_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _sandbox_settings(work_dir, after_task=[Action(command="true")])
    sandbox = Path(settings.sandbox_file)
    sandbox.write_bytes(b"{}")
    _refuse_the_task_file_save(monkeypatch)

    with pytest.raises(RefusedError) as caught:
        await prepare(settings)

    assert caught.value.reason == "task-file-unwritable"
    assert sandbox.read_bytes() == b"{}"
    assert not (work_dir / "run" / "logs").exists()


async def test_prepare_writes_nothing_for_a_file_answer(work_dir: Path) -> None:
    sandbox = work_dir / "run" / "sandbox.json"
    sandbox.write_bytes(b'{"sandbox": {"enabled": true}}')
    settings = _settings(
        work_dir,
        permissions=Permissions.SANDBOX,
        sandbox_file=str(sandbox),
        after_task=[Action(command="true")],
    )

    prepared = await prepare(settings)
    prepared.close()

    assert sandbox.read_bytes() == b'{"sandbox": {"enabled": true}}'


OPTED_IN_TASKS = """shared:
  prompt: do it
tasks:
  - id: 1
    name: First
    prompt: p
    task_review: true
"""


async def test_opted_in_task_forces_logging_on(work_dir: Path) -> None:
    settings = _settings(work_dir, logging=False)
    write_file(Path(settings.tasks_file), OPTED_IN_TASKS)

    prepared = await prepare(settings)

    assert prepared.log is not None
    assert prepared.options.run_folder == str(prepared.log.path)
    prepared.close()


async def test_logging_stays_off_without_an_opted_in_task(work_dir: Path) -> None:
    settings = _settings(work_dir, logging=False)

    prepared = await prepare(settings)

    assert prepared.log is None
    assert prepared.options.run_folder == ""
    prepared.close()


async def test_prepare_carries_the_review_settings(work_dir: Path) -> None:
    review = ReviewSettings(
        review_prompt="review", remediation_prompt="remediate", max_rounds=2
    )
    settings = _settings(work_dir, review=review)

    prepared = await prepare(settings)

    assert prepared.options.review is review
    prepared.close()


async def test_prepare_reads_the_review_settings_when_a_task_opts_in(
    work_dir: Path,
) -> None:
    loaded = ReviewSettings(
        review_prompt="review", remediation_prompt="remediate", max_rounds=3
    )
    settings = _settings(work_dir, review_loader=lambda: loaded)
    write_file(Path(settings.tasks_file), OPTED_IN_TASKS)

    prepared = await prepare(settings)

    assert prepared.options.review is loaded
    assert settings.review is loaded
    prepared.close()


async def test_prepare_never_calls_the_loader_without_an_opted_in_task(
    work_dir: Path,
) -> None:
    calls: list[str] = []

    def loader() -> ReviewSettings:
        calls.append("called")
        raise AssertionError("the loader must not run")

    settings = _settings(work_dir, review_loader=loader)

    prepared = await prepare(settings)

    assert calls == []
    assert prepared.options.review is None
    prepared.close()


async def test_prepare_refuses_when_the_loader_refuses(work_dir: Path) -> None:
    def loader() -> ReviewSettings:
        raise RefusedError(INVALID_CONFIG, "task_review.md has no marker")

    settings = _settings(work_dir, review_loader=loader)
    write_file(Path(settings.tasks_file), OPTED_IN_TASKS)

    with pytest.raises(RefusedError, match="task_review.md"):
        await prepare(settings)


async def test_prepare_keeps_review_settings_that_were_already_read(
    work_dir: Path,
) -> None:
    already = ReviewSettings(
        review_prompt="review", remediation_prompt="remediate", max_rounds=1
    )

    def loader() -> ReviewSettings:
        raise AssertionError("settings were already read")

    settings = _settings(work_dir, review=already, review_loader=loader)
    write_file(Path(settings.tasks_file), OPTED_IN_TASKS)

    prepared = await prepare(settings)

    assert prepared.options.review is already
    prepared.close()


async def test_prepare_writes_nothing_when_the_loader_refuses(work_dir: Path) -> None:
    def loader() -> ReviewSettings:
        raise RefusedError(INVALID_CONFIG, "task_review.md has no marker")

    settings = _settings(
        work_dir, review_loader=loader, after_task=[Action(command="true")]
    )
    write_file(Path(settings.tasks_file), OPTED_IN_TASKS)
    before = Path(settings.tasks_file).read_bytes()

    with pytest.raises(RefusedError):
        await prepare(settings)

    assert Path(settings.tasks_file).read_bytes() == before
    assert not settings.log_folder().exists()
    assert settings.review is None
