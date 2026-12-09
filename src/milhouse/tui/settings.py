"""What a full-screen run is set up with, and whether it can start yet."""

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from milhouse.config import ReviewSettings
from milhouse.engine.sandbox import bypass_args, sandbox_args
from milhouse.tasks import Action


class Permissions(StrEnum):
    """How sessions run; UNSET until the user chooses, so nobody runs unsandboxed by accident."""

    UNSET = "unset"
    SANDBOX = "sandbox"
    SKIP = "skip"


@dataclass
class RunSettings:
    """The values the flags and the dialogs fill, and the run is started from."""

    tasks_file: str = ""
    sandbox_file: str = ""
    permissions: Permissions = Permissions.UNSET
    logging: bool = True

    sandbox_name: str = ""
    """The sandbox picked by name, whose file is sandbox_file; empty for skip and for a --sandbox-settings file."""

    reset_failed: bool = False
    """--reset-failed: failed tasks go back to pending when the file is first read."""

    action_timeout: str = ""
    after_task: list[Action] | None = None
    """Actions edited in the view; None when they were not touched."""

    after_run: list[Action] | None = None
    """The run's own actions edited in the view; None when they were not touched."""

    review: ReviewSettings | None = None
    """What an opted-in task's review needs from the config, read at startup."""

    review_loader: Callable[[], ReviewSettings] | None = None
    """Reads the review prompts when the run's task file opts in and review is still None; a file chosen in the view is only known then."""

    def missing(self) -> str | None:
        """Say what stops a run from starting, or None when nothing does."""
        if not self.tasks_file:
            return "choose a run folder"

        if self.permissions is Permissions.UNSET:
            return "choose how sessions run"

        if self.permissions is Permissions.SANDBOX and not self.sandbox_file:
            return "choose a sandbox settings file"

        return None

    def session_args(self) -> list[str]:
        """Return the Claude flags for the chosen permissions; the settings file is read here."""
        if self.permissions is Permissions.SKIP:
            return bypass_args()

        return sandbox_args(self.sandbox_file, self.sandbox_name)

    def permissions_text(self) -> str:
        """Say how sessions run, for the strip: not chosen, skip, or sandbox with its name or file."""
        if self.permissions is Permissions.UNSET:
            return "not chosen"

        if self.permissions is Permissions.SKIP:
            return "skip"

        return f"sandbox ({self.sandbox_name or self.sandbox_file})"

    def log_folder(self) -> Path:
        """Where the run's log folder goes: beside the task file."""
        return Path(self.tasks_file).parent / "logs"
