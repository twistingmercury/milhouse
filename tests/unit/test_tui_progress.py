"""The status line's progress: driven only by run events and a fake clock."""

import pytest

from milhouse.record.events import (
    Activity,
    ActionFinished,
    ActionStarted,
    ReviewStepFinished,
    RunDone,
    SessionFinished,
    TaskFinished,
    TaskStarted,
)
from milhouse.tasks import RUN_SCOPE, Action, Task
from milhouse.tui.progress import Progress

FIRST = Task(id=3, name="First", prompt="p")
SECOND = Task(id=7, name="Second", prompt="p")
FORMAT = Action("uv run ruff format --check")
TESTS = Action("uv run pytest -n auto tests/unit")


class FakeClock:
    """A clock the test moves by hand, so nothing sleeps."""

    def __init__(self, now: float = 100.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def progress(clock: FakeClock) -> Progress:
    return Progress(total_tasks=12, shared_action_count=2, clock=clock)


def test_text_is_empty_before_any_event(progress: Progress) -> None:
    assert progress.text() == ""


def test_text_is_empty_until_the_first_task_starts(progress: Progress) -> None:
    progress.feed(Activity(FIRST, "warming up"))

    assert progress.text() == ""


def test_session_shows_the_task_number_and_session(
    progress: Progress, clock: FakeClock
) -> None:
    progress.feed(TaskStarted(FIRST))
    clock.advance(5)

    assert progress.text() == "task 1 of 12 · session · 5.0s · run 5.0s"


def test_activity_keeps_the_session_step(progress: Progress, clock: FakeClock) -> None:
    progress.feed(TaskStarted(FIRST))
    clock.advance(2)
    progress.feed(Activity(FIRST, "→ read a.py"))
    clock.advance(3)

    assert progress.text() == "task 1 of 12 · session · 5.0s · run 5.0s"


def test_action_shows_its_number_and_command(
    progress: Progress, clock: FakeClock
) -> None:
    progress.feed(TaskStarted(FIRST))
    clock.advance(10)
    progress.feed(SessionFinished(FIRST, 10.0))
    progress.feed(ActionStarted(FIRST, FORMAT))
    clock.advance(1)
    progress.feed(ActionFinished(FIRST, FORMAT, "", None, False, 1.0))
    progress.feed(ActionStarted(FIRST, TESTS))
    clock.advance(31)

    assert progress.text() == (
        "task 1 of 12 · action 2 of 2: uv run pytest -n auto tests/unit · 31.0s · run 42.0s"
    )


def test_action_with_several_lines_shows_only_the_first(progress: Progress) -> None:
    progress.feed(TaskStarted(FIRST))
    progress.feed(ActionStarted(FIRST, Action("make lint\nmake test\nmake docs")))

    assert (
        progress.text() == "task 1 of 12 · action 1 of 2: make lint · 0.0s · run 0.0s"
    )


def test_step_timer_restarts_on_each_step(progress: Progress, clock: FakeClock) -> None:
    progress.feed(TaskStarted(FIRST))
    clock.advance(20)
    progress.feed(ActionStarted(FIRST, FORMAT))

    assert (
        progress.text()
        == "task 1 of 12 · action 1 of 2: uv run ruff format --check · 0.0s · run 20.0s"
    )


def test_next_task_counts_up_and_restarts_action_numbers(
    progress: Progress, clock: FakeClock
) -> None:
    progress.feed(TaskStarted(FIRST))
    progress.feed(ActionStarted(FIRST, FORMAT))
    progress.feed(ActionStarted(FIRST, TESTS))
    progress.feed(TaskFinished(FIRST, None, 30.0))
    clock.advance(30)
    progress.feed(TaskStarted(SECOND))
    clock.advance(1)
    progress.feed(ActionStarted(SECOND, FORMAT))

    assert (
        progress.text()
        == "task 2 of 12 · action 1 of 2: uv run ruff format --check · 0.0s · run 31.0s"
    )


def test_run_timer_counts_from_the_first_event(
    progress: Progress, clock: FakeClock
) -> None:
    progress.feed(Activity(FIRST, "before the task"))
    clock.advance(40)
    progress.feed(TaskStarted(FIRST))
    clock.advance(720)

    assert progress.text() == "task 1 of 12 · session · 12m 0s · run 12m 40s"


def test_text_follows_the_clock_without_new_events(
    progress: Progress, clock: FakeClock
) -> None:
    progress.feed(TaskStarted(FIRST))
    clock.advance(1)
    first = progress.text()
    clock.advance(1)

    assert (first, progress.text()) == (
        "task 1 of 12 · session · 1.0s · run 1.0s",
        "task 1 of 12 · session · 2.0s · run 2.0s",
    )


def test_run_done_clears_the_line(progress: Progress, clock: FakeClock) -> None:
    progress.feed(TaskStarted(FIRST))
    clock.advance(5)
    progress.feed(RunDone(None, 5.0))

    assert progress.text() == ""


def test_default_clock_is_monotonic() -> None:
    progress = Progress(total_tasks=1, shared_action_count=0)
    progress.feed(TaskStarted(FIRST))

    assert progress.text().startswith("task 1 of 1 · session · ")


def test_action_that_starts_with_a_newline_reads_like_the_action_marker(
    progress: Progress,
) -> None:
    progress.feed(TaskStarted(FIRST))
    progress.feed(ActionStarted(FIRST, Action("\nmake lint")))

    assert progress.text() == "task 1 of 12 · action 1 of 2:  · 0.0s · run 0.0s"


def test_long_action_is_cut_with_an_ellipsis_so_the_timers_fit(
    progress: Progress, clock: FakeClock
) -> None:
    progress.feed(TaskStarted(FIRST))
    progress.feed(
        ActionStarted(FIRST, Action("uv run pytest " + "-k very_long_name " * 8))
    )
    clock.advance(75)

    text = progress.text(width=60)

    assert len(text) == 60
    assert text.startswith("task 1 of 12 · action 1 of 2: uv run …")
    assert text.endswith("… · 1m 15s · run 1m 15s")


def test_action_that_fits_is_not_cut(progress: Progress) -> None:
    progress.feed(TaskStarted(FIRST))
    progress.feed(ActionStarted(FIRST, FORMAT))

    assert progress.text(width=200) == progress.text()


def test_line_exactly_as_wide_as_the_room_is_not_cut(progress: Progress) -> None:
    progress.feed(TaskStarted(FIRST))
    progress.feed(ActionStarted(FIRST, FORMAT))
    whole = progress.text()

    assert progress.text(width=len(whole)) == whole
    assert progress.text(width=len(whole) - 1).count("…") == 1


def test_task_finished_clears_the_step_and_its_timer(
    progress: Progress, clock: FakeClock
) -> None:
    progress.feed(TaskStarted(FIRST))
    progress.feed(ActionStarted(FIRST, FORMAT))
    clock.advance(9)
    progress.feed(TaskFinished(FIRST, None, 9.0))
    clock.advance(2)

    assert progress.text() == "task 1 of 12 · run 11.0s"


def test_next_task_start_brings_the_step_back(
    progress: Progress, clock: FakeClock
) -> None:
    progress.feed(TaskStarted(FIRST))
    progress.feed(TaskFinished(FIRST, None, 1.0))
    clock.advance(3)
    progress.feed(TaskStarted(SECOND))

    assert progress.text() == "task 2 of 12 · session · 0.0s · run 3.0s"


def test_no_step_is_shown_once_the_last_task_has_finished(clock: FakeClock) -> None:
    progress = Progress(total_tasks=1, shared_action_count=1, clock=clock)
    progress.feed(TaskStarted(FIRST))
    progress.feed(TaskFinished(FIRST, None, 4.0))
    clock.advance(4)

    assert progress.text() == "task 1 of 1 · run 4.0s"


def test_after_run_action_is_labelled_after_the_run_and_leaves_the_task_actions_alone(
    progress: Progress, clock: FakeClock
) -> None:
    progress.feed(TaskStarted(FIRST))
    progress.feed(ActionStarted(FIRST, FORMAT))
    progress.feed(TaskFinished(FIRST, None, 1.0))
    progress.feed(ActionStarted(RUN_SCOPE, TESTS))
    clock.advance(4)

    assert progress.text() == (
        "task 1 of 12 · after the run: uv run pytest -n auto tests/unit · 4.0s · run 4.0s"
    )


def test_after_run_action_with_no_task_actions_is_still_labelled_after_the_run(
    clock: FakeClock,
) -> None:
    progress = Progress(total_tasks=1, shared_action_count=0, clock=clock)
    progress.feed(TaskStarted(FIRST))
    progress.feed(TaskFinished(FIRST, None, 1.0))
    progress.feed(ActionStarted(RUN_SCOPE, FORMAT))

    assert "after the run: uv run ruff format --check" in progress.text()
    assert "action" not in progress.text().replace("after the run", "")


def test_after_run_shows_progress_when_no_task_was_pending(
    progress: Progress, clock: FakeClock
) -> None:
    progress.feed(ActionStarted(RUN_SCOPE, TESTS))
    clock.advance(65)

    assert progress.text() == (
        "after the run: uv run pytest -n auto tests/unit · 1m 5s · run 1m 5s"
    )


def test_the_step_count_is_the_running_tasks_own_actions_plus_the_shared_ones() -> None:
    progress = Progress(total_tasks=2, shared_action_count=1)
    first = Task(id=1, name="With", prompt="p", actions=[Action(command="own")])
    second = Task(id=2, name="Without", prompt="p")

    progress.feed(TaskStarted(task=first))
    progress.feed(ActionStarted(task=first, action=Action(command="own")))
    assert "action 1 of 2: own" in progress.text()

    progress.feed(TaskFinished(first, None, 1.0))
    progress.feed(TaskStarted(task=second))
    progress.feed(ActionStarted(task=second, action=Action(command="shared")))
    assert "action 1 of 1: shared" in progress.text()


def _review_step(task: Task) -> ReviewStepFinished:
    return ReviewStepFinished(task, "review", 1, None, 1, 1.0)


def test_review_task_restarts_the_action_number_after_a_review_step() -> None:
    progress = Progress(total_tasks=1, shared_action_count=0)
    own = [Action(command="own one"), Action(command="own two")]
    task = Task(id=1, name="Reviewed", prompt="p", actions=own, task_review=True)

    progress.feed(TaskStarted(task=task))
    progress.feed(ActionStarted(task=task, action=own[0]))
    progress.feed(ActionStarted(task=task, action=own[1]))
    assert "action 2 of 2: own two" in progress.text()

    progress.feed(_review_step(task))
    progress.feed(ActionStarted(task=task, action=own[0]))
    assert "action 1 of 2: own one" in progress.text()

    progress.feed(ActionStarted(task=task, action=own[1]))
    assert "action 2 of 2: own two" in progress.text()


def test_review_task_counts_shared_actions_against_the_shared_count() -> None:
    progress = Progress(total_tasks=1, shared_action_count=1)
    own = [Action(command="own one"), Action(command="own two")]
    shared = Action(command="shared")
    task = Task(id=1, name="Reviewed", prompt="p", actions=own, task_review=True)

    progress.feed(TaskStarted(task=task))
    progress.feed(ActionStarted(task=task, action=own[0]))
    progress.feed(_review_step(task))
    progress.feed(ActionStarted(task=task, action=shared))

    assert "action 1 of 1: shared" in progress.text()


def test_shared_action_equal_to_an_own_action_counts_against_the_shared_list() -> None:
    progress = Progress(total_tasks=1, shared_action_count=1)
    own = [Action(command="same"), Action(command="own two")]
    # Equal to own[0] but not the same object, as a shared action read from the file is.
    shared = Action(command="same")
    task = Task(id=1, name="Reviewed", prompt="p", actions=own, task_review=True)

    progress.feed(TaskStarted(task=task))
    progress.feed(ActionStarted(task=task, action=own[0]))
    progress.feed(_review_step(task))
    progress.feed(ActionStarted(task=task, action=shared))

    assert "action 1 of 1: same" in progress.text()


def test_task_without_review_is_labelled_as_before() -> None:
    progress = Progress(total_tasks=1, shared_action_count=1)
    own = Action(command="own")
    shared = Action(command="shared")
    task = Task(id=1, name="Plain", prompt="p", actions=[own])

    progress.feed(TaskStarted(task=task))
    progress.feed(ActionStarted(task=task, action=own))
    assert "action 1 of 2: own" in progress.text()

    progress.feed(ActionStarted(task=task, action=shared))
    assert "action 2 of 2: shared" in progress.text()
