"""Filing an issue for each open finding through gh: when it runs, and what it reports."""

import os
import stat
import sys
from pathlib import Path

import pytest

from milhouse.engine.issues import file_issues
from milhouse.plain.frontend import PlainFrontEnd
from milhouse.tasks import Finding, Task

FIRST = Finding(file="a.py", line=3, rule="Never-nester", why="nests four deep")
SECOND = Finding(file="b.py", line=9, rule="Named callbacks", why="inline lambda")

# A gh that records every call. FAKEGH_AUTH_FAIL fails `auth status`, and
# FAKEGH_CREATE_FAIL_ON fails the create whose title holds that text.
FAKE_GH = """\
import os
import sys

argv = sys.argv[1:]
with open(os.environ["FAKEGH_RECORD_FILE"], "a", encoding="utf-8") as record:
    record.write("\\t".join(argv).replace("\\n", " ") + "\\n")

if argv[:2] == ["auth", "status"]:
    if os.environ.get("FAKEGH_AUTH_FAIL"):
        print("You are not logged into any GitHub hosts.", file=sys.stderr)
        sys.exit(1)
    sys.exit(0)

title = argv[argv.index("--title") + 1]
if os.environ.get("FAKEGH_CREATE_FAIL_ON", "\\0") in title:
    print("could not create the issue", file=sys.stderr)
    sys.exit(1)

print("https://github.com/example/repo/issues/" + str(len(title)))
"""


class _IssueFrontEnd(PlainFrontEnd):
    """The plain front end that notes what was filed and what was skipped."""

    def __init__(self) -> None:
        super().__init__()
        self.filed: list[tuple[Finding, str | None, str | None]] = []
        self.skipped: list[str] = []

    def issue_filed(
        self, task: Task, finding: Finding, url: str | None, error: str | None
    ) -> None:
        self.filed.append((finding, url, error))
        super().issue_filed(task, finding, url, error)

    def issues_skipped(self, task: Task, reason: str) -> None:
        self.skipped.append(reason)
        super().issues_skipped(task, reason)


@pytest.fixture
def gh_record(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Put a fake `gh` first on PATH and return the file it records its calls in."""
    bin_dir = tmp_path / "ghbin"
    bin_dir.mkdir()
    script = bin_dir / "gh"
    script.write_text(f"#!{sys.executable}\n{FAKE_GH}", encoding="utf-8")
    script.chmod(script.stat().st_mode | stat.S_IXUSR)
    record = tmp_path / "gh-record.log"
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ.get('PATH', '')}")
    monkeypatch.setenv("FAKEGH_RECORD_FILE", str(record))
    return record


def _calls(record: Path) -> list[list[str]]:
    if not record.exists():
        return []

    lines = record.read_text(encoding="utf-8").splitlines()
    return [line.split("\t") for line in lines]


def _task() -> Task:
    return Task(id=1, name="Only", prompt="p")


async def test_no_findings_runs_nothing(gh_record: Path) -> None:
    front_end = _IssueFrontEnd()

    await file_issues(_task(), [], front_end)

    assert _calls(gh_record) == []
    assert front_end.filed == []
    assert front_end.skipped == []


async def test_auth_failure_skips_everything_and_says_why(
    gh_record: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FAKEGH_AUTH_FAIL", "1")
    front_end = _IssueFrontEnd()

    await file_issues(_task(), [FIRST, SECOND], front_end)

    assert _calls(gh_record) == [["auth", "status"]]
    assert front_end.filed == []
    assert len(front_end.skipped) == 1
    assert "not logged into" in front_end.skipped[0]


async def test_missing_gh_skips_everything(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", "")
    front_end = _IssueFrontEnd()

    await file_issues(_task(), [FIRST], front_end)

    assert front_end.filed == []
    assert front_end.skipped == ["gh: not found on PATH"]


async def test_one_issue_per_finding_with_the_url_reported(gh_record: Path) -> None:
    front_end = _IssueFrontEnd()

    await file_issues(_task(), [FIRST, SECOND], front_end)

    calls = _calls(gh_record)
    assert [call[:2] for call in calls] == [
        ["auth", "status"],
        ["issue", "create"],
        ["issue", "create"],
    ]
    first_title = calls[1][calls[1].index("--title") + 1]
    assert "Never-nester" in first_title
    assert "a.py" in first_title
    body = calls[1][calls[1].index("--body") + 1]
    for field in ("a.py", "3", "Never-nester", "nests four deep"):
        assert field in body

    assert [(finding, error) for finding, _, error in front_end.filed] == [
        (FIRST, None),
        (SECOND, None),
    ]
    urls = [url for _, url, _ in front_end.filed]
    assert all(url and url.startswith("https://github.com/") for url in urls)
    assert front_end.skipped == []


async def test_a_failed_create_does_not_stop_the_others(
    gh_record: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FAKEGH_CREATE_FAIL_ON", "a.py")
    front_end = _IssueFrontEnd()

    await file_issues(_task(), [FIRST, SECOND], front_end)

    assert len(_calls(gh_record)) == 3
    first, second = front_end.filed
    assert first == (FIRST, None, "could not create the issue")
    assert second[0] == SECOND
    assert second[1] is not None
    assert second[2] is None
