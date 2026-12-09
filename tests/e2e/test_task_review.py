"""Task review: an opted-in task is reviewed, remediated, reviewed again, and its open findings are filed as issues."""

import stat
from pathlib import Path

import pytest
import yaml

from e2e_helpers import (
    fake_claude_records,
    read_tasks_yaml,
    run_args,
    run_log,
    run_milhouse,
    shared_block,
    task_states,
    write_tasks_yaml,
)

ISSUE_URL = "https://github.com/example/project/issues/7"

FINDING = yaml.safe_dump(
    [
        {
            "file": "src/app.py",
            "line": 12,
            "rule": "Never-nester",
            "why": "The loop body nests three levels deep.",
        }
    ]
)

TASK_FILE = yaml.safe_dump(
    {
        "tasks": [
            {
                "id": 1,
                "name": "First task",
                "prompt": "Do the thing.",
                "task_review": True,
            }
        ]
    },
    sort_keys=False,
)

# Records each call on its own line, and prints a URL for a new issue.
FAKE_GH = (
    "#!/bin/sh\n"
    'echo "$*" >> "$FAKEGH_RECORD_FILE"\n'
    'if [ "$1" = "issue" ]; then\n'
    f"    echo {ISSUE_URL}\n"
    "fi\n"
)


@pytest.fixture
def fake_gh(fake_claude: Path) -> Path:
    """Put a fake `gh` beside the fake claude and return the file its calls are recorded in."""
    script = fake_claude / "gh"
    script.write_text(FAKE_GH, encoding="utf-8")
    script.chmod(script.stat().st_mode | stat.S_IXUSR)
    return fake_claude.parent / "gh-record.txt"


def test_findings_that_stay_open_are_reviewed_remediated_and_filed(
    tmp_path: Path, fake_claude: Path, fake_gh: Path
) -> None:
    tasks_path = write_tasks_yaml(tmp_path, shared_block() + TASK_FILE)
    record_file = tmp_path / "record.ndjson"

    res = run_milhouse(
        *run_args(tasks_path),
        env={
            "FAKECLAUDE_RECORD_FILE": str(record_file),
            "FAKECLAUDE_FINDINGS_TEXT": FINDING,
            "FAKEGH_RECORD_FILE": str(fake_gh),
        },
    )

    assert res.code == 0, res
    assert task_states(read_tasks_yaml(tasks_path)) == {1: "completed"}

    # The task, its review, the remediation, and the final review.
    stdins = [record["stdin"] for record in fake_claude_records(record_file)]
    assert len(stdins) == 4, stdins
    assert stdins[1].startswith("# Task review")
    assert stdins[2].startswith("# Task remediation")
    assert stdins[3].startswith("# Task review")

    events = run_log(tmp_path)
    steps = [
        (event["kind"], event["round"], event["findings"])
        for event in events
        if event["event"] == "review_step_finished"
    ]
    assert steps == [("review", 1, 1), ("remediation", 1, 1), ("final review", 2, 1)]

    # One issue, though two reviews found the finding: only what is open at the end is filed.
    gh_calls = fake_gh.read_text(encoding="utf-8").splitlines()
    assert gh_calls[0] == "auth status"
    created = [call for call in gh_calls if call.startswith("issue create")]
    assert len(created) == 1, gh_calls

    filed = [event for event in events if event["event"] == "issue_filed"]
    assert len(filed) == 1
    assert filed[0]["url"] == ISSUE_URL
