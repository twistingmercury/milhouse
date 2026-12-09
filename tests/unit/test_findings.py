from importlib.resources import files
from pathlib import Path

import pytest

from milhouse.engine.findings import Finding, fill_findings_path, read_findings
from milhouse.errors import FindingsFileError, RunError

_VALID_ENTRY = "- {file: a.py, line: 3, rule: Never-nester, why: nests four deep}\n"


def test_a_findings_file_error_is_a_run_error() -> None:
    assert issubclass(FindingsFileError, RunError)


def test_empty_list_is_no_findings(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text("[]\n")

    assert read_findings(path) == []


def test_findings_are_read_in_order(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text(
        "- file: b.py\n"
        "  line: 9\n"
        "  rule: Comments explain why\n"
        "  why: the comment says what\n"
        "- file: a.py\n"
        "  line: 1\n"
        "  rule: Fix, do not suppress\n"
        "  why: it carries a noqa\n"
    )

    assert read_findings(path) == [
        Finding("b.py", 9, "Comments explain why", "the comment says what"),
        Finding("a.py", 1, "Fix, do not suppress", "it carries a noqa"),
    ]


UNUSABLE = {
    "empty file": "",
    "invalid yaml": "- {file: a.py\n",
    "top level is a mapping": "file: a.py\nline: 1\nrule: r\nwhy: w\n",
    "entry is not a mapping": "- just text\n",
    "entry missing a field": "- {file: a.py, line: 1, rule: r}\n",
    "entry with an extra field": (
        "- {file: a.py, line: 1, rule: r, why: w, severity: high}\n"
    ),
    "line is a string": "- {file: a.py, line: '3', rule: r, why: w}\n",
    "line is a bool": "- {file: a.py, line: true, rule: r, why: w}\n",
    "file is empty": "- {file: '', line: 1, rule: r, why: w}\n",
    "file is not a string": "- {file: 7, line: 1, rule: r, why: w}\n",
}


@pytest.mark.parametrize("text", UNUSABLE.values(), ids=UNUSABLE.keys())
def test_unusable_file_raises(tmp_path: Path, text: str) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text(text)

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    assert str(path) in str(raised.value)


def test_missing_file_raises(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    assert str(path) in str(raised.value)


def test_a_valid_entry_before_a_bad_one_does_not_rescue_the_file(
    tmp_path: Path,
) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text(_VALID_ENTRY + "- {file: a.py}\n")

    with pytest.raises(FindingsFileError):
        read_findings(path)


def _finding_with_line(line: str) -> str:
    return f"- {{file: a.py, line: {line}, rule: r, why: w}}\n"


@pytest.mark.parametrize("line", ["-3", "0"])
def test_line_below_one_is_refused(tmp_path: Path, line: str) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text(_VALID_ENTRY + _finding_with_line(line))

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    assert str(path) in str(raised.value)
    assert "finding 2" in str(raised.value)


def test_hex_line_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text(_finding_with_line("0x1F"))

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    assert str(path) in str(raised.value)
    assert "finding 1" in str(raised.value)


def test_sexagesimal_line_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text(_finding_with_line("1:30"))

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    assert str(path) in str(raised.value)
    assert "finding 1" in str(raised.value)


def test_repeated_key_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text("- file: a.py\n  line: 3\n  line: 4\n  rule: r\n  why: w\n")

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    assert str(path) in str(raised.value)
    assert "finding 1" in str(raised.value)


@pytest.mark.parametrize("line", ["012", "010"])
def test_leading_zero_line_is_refused(tmp_path: Path, line: str) -> None:
    # YAML 1.1 reads a leading zero as octal, so 012 would load as 10.
    path = tmp_path / "findings.yaml"
    path.write_text(_VALID_ENTRY + _finding_with_line(line))

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    assert str(path) in str(raised.value)
    assert "finding 2" in str(raised.value)


def test_non_ascii_digit_line_is_refused(tmp_path: Path) -> None:
    # str.isdigit and int() both accept Arabic-Indic digits that look like text.
    path = tmp_path / "findings.yaml"
    path.write_text(_finding_with_line('!!int "\u0663"'))

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    assert str(path) in str(raised.value)
    assert "finding 1" in str(raised.value)


def test_merge_key_is_refused(tmp_path: Path) -> None:
    # A merge key pulls fields in from another mapping, so the written text of
    # the finding no longer shows what was loaded.
    path = tmp_path / "findings.yaml"
    path.write_text(_VALID_ENTRY + "- {<<: {file: a.py, rule: r, why: w}, line: 3}\n")

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    assert str(path) in str(raised.value)
    assert "finding 2" in str(raised.value)


def test_huge_number_is_a_findings_error(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text(_finding_with_line("9" * 5000))

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    assert str(path) in str(raised.value)


def test_huge_number_is_called_a_number(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text(_finding_with_line("9" * 5000))

    with pytest.raises(FindingsFileError, match="holds a number that cannot be read"):
        read_findings(path)


def test_impossible_date_nested_in_a_list_is_still_refused(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text("- {file: a.py, line: 1, rule: r, why: [x, [2001-02-30]]}\n")

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    message = str(raised.value)
    assert "cannot be loaded" in message
    assert "number" not in message


def test_unconvertible_int_is_a_findings_error(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text(_finding_with_line('!!int "\u00b2"'))

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    assert str(path) in str(raised.value)


def test_deeply_nested_findings_file_is_a_findings_error(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text("[" * 5000)

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    assert str(path) in str(raised.value)


def test_impossible_date_is_refused_without_calling_it_a_number(
    tmp_path: Path,
) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text("- {file: a.py, line: 1, rule: r, why: 2001-02-30}\n")

    with pytest.raises(FindingsFileError) as raised:
        read_findings(path)

    message = str(raised.value)
    assert str(path) in message
    assert "cannot be loaded" in message
    assert "number" not in message


def test_plain_line_still_reads(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text(_finding_with_line("12"))

    assert read_findings(path) == [Finding("a.py", 12, "r", "w")]


def _shipped_prompt(name: str) -> str:
    return (files("milhouse") / "defaults" / "prompts" / name).read_text(
        encoding="utf-8"
    )


PROMPT_NAMES = ["task_review.md", "task_remediation.md"]


@pytest.mark.parametrize("name", PROMPT_NAMES)
def test_shipped_prompts_are_not_placeholders(name: str) -> None:
    text = _shipped_prompt(name)

    assert "plan replaces this placeholder" not in text
    # The tool never assumes a build script exists in the project it runs on.
    assert "build.sh" not in text


@pytest.mark.parametrize("name", PROMPT_NAMES)
def test_both_prompts_name_the_findings_file(name: str) -> None:
    assert "{findings_file}" in _shipped_prompt(name)


@pytest.mark.parametrize(
    "phrase",
    ["assume", "reproduce", "code-shape", "obvious", "do not change", "git"],
)
def test_review_prompt_carries_the_required_instructions(phrase: str) -> None:
    text = _shipped_prompt("task_review.md").lower()

    assert phrase in text


def _review_prompt_example() -> str:
    text = _shipped_prompt("task_review.md")
    after_fence = text.split("```yaml\n", 1)[1]

    return after_fence.split("```", 1)[0]


def test_review_prompt_example_is_a_valid_findings_file(tmp_path: Path) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text(_review_prompt_example(), encoding="utf-8")

    findings = read_findings(path)

    assert len(findings) == 1


def test_review_prompt_tells_the_reviewer_to_quote_text_values() -> None:
    # A value that starts with a backtick is invalid YAML unquoted, and the
    # reviewer quotes code constantly, so the prompt must ask for quotes.
    text = _shipped_prompt("task_review.md").lower()

    assert "double quotes" in text


def test_review_prompt_tells_the_reviewer_to_double_each_backslash() -> None:
    # In a double-quoted YAML value a single backslash starts an escape, so a
    # regex such as \d makes the file invalid and fails the task.
    text = _shipped_prompt("task_review.md")

    assert "write each backslash as two" in text


def test_quoted_value_with_doubled_backslash_and_escaped_quote_reads(
    tmp_path: Path,
) -> None:
    path = tmp_path / "findings.yaml"
    path.write_text(
        '- file: "a.py"\n'
        "  line: 3\n"
        '  rule: "Correctness"\n'
        '  why: "The regex \\\\d+ never matches \\"x\\"."\n',
        encoding="utf-8",
    )

    findings = read_findings(path)

    assert findings[0].why == 'The regex \\d+ never matches "x".'


def test_review_prompt_never_reports_a_test_of_the_stated_behavior() -> None:
    # A task remediation adds a test for every behavior bug it fixes, even when
    # the task limits its tests. A review that reported that test would send the
    # next remediation to delete it.
    text = _shipped_prompt("task_review.md")

    assert "never a finding" in text


def test_review_prompt_asks_to_name_an_untested_behavior_bug() -> None:
    assert "no existing test catches" in _shipped_prompt("task_review.md")


def test_remediation_prompt_asks_for_a_regression_test() -> None:
    text = _shipped_prompt("task_remediation.md")

    assert "fails without your fix and passes with it" in text


def test_remediation_prompt_says_fix_only_the_findings() -> None:
    assert "only" in _shipped_prompt("task_remediation.md").lower()


def test_remediation_prompt_frames_the_task_text() -> None:
    text = _shipped_prompt("task_remediation.md")

    last_line = text.strip().splitlines()[-1]

    assert last_line == "## The task's own prompt"


def test_fill_findings_path_replaces_every_marker() -> None:
    prompt = "Read {findings_file}, then say {findings_file} is done."

    filled = fill_findings_path(prompt, Path("/logs/findings-1.yaml"))

    assert filled == (
        "Read /logs/findings-1.yaml, then say /logs/findings-1.yaml is done."
    )
