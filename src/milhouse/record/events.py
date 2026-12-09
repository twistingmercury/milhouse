"""Progress reports from a run on the stream path."""

from dataclasses import dataclass

from milhouse.tasks import Action, Finding, RunResult, Task


@dataclass(frozen=True)
class TaskStarted:
    task: Task


@dataclass(frozen=True)
class Activity:
    task: Task
    line: str


@dataclass(frozen=True)
class SessionFinished:
    task: Task  # carries the session's state and error
    seconds: float


@dataclass(frozen=True)
class ResultRetried:
    task: Task
    session_id: str
    recovered: bool  # the follow-up gave a valid result line, whatever its state


@dataclass(frozen=True)
class ReviewStepFinished:
    task: Task
    kind: str  # "review", "remediation" or "final review"
    round: int
    error: str | None  # the step's failure text, None when it succeeded
    findings: int  # how many findings the review left
    seconds: float


@dataclass(frozen=True)
class IssueFiled:
    task: Task
    finding: Finding
    url: str | None  # set when the issue was filed
    error: str | None  # set when filing it failed


@dataclass(frozen=True)
class IssuesSkipped:
    task: Task
    reason: str


@dataclass(frozen=True)
class ActionStarted:
    task: Task
    action: Action


@dataclass(frozen=True)
class ActionFinished:
    task: Task
    action: Action
    limit: str  # the timeout the action ran under, as written
    error: str | None  # None when the action passed or timed out
    timed_out: bool
    seconds: float


@dataclass(frozen=True)
class TaskFinished:
    task: Task  # carries the final state and error
    error: str | None  # the run's failure text when the task failed
    seconds: float


@dataclass(frozen=True)
class RunDone:
    error: str | None
    seconds: float
    result: RunResult = RunResult.COMPLETED
    exit_code: int = 0


Event = (
    TaskStarted
    | Activity
    | SessionFinished
    | ResultRetried
    | ReviewStepFinished
    | IssueFiled
    | IssuesSkipped
    | ActionStarted
    | ActionFinished
    | TaskFinished
    | RunDone
)
