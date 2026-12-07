"""The findings file a review writes and the remediation reads."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from milhouse.errors import FindingsFileError

_FIELDS = {"file", "line", "rule", "why"}


@dataclass(frozen=True)
class Finding:
    """One thing a review found wrong, with the rule it breaks and why."""

    file: str
    line: int
    rule: str
    why: str


def read_findings(path: Path) -> list[Finding]:
    """Read the findings file; an empty list means a clean review, anything unusable raises."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise _refuse(path, f"cannot be read: {exc}") from exc

    try:
        document = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise _refuse(path, f"is not valid yaml: {exc}") from exc

    if not isinstance(document, list):
        raise _refuse(path, "must hold a list of findings, or [] when there are none")

    return [
        _read_finding(path, position, entry)
        for position, entry in enumerate(document, start=1)
    ]


def fill_findings_path(prompt: str, findings_path: Path) -> str:
    """Put the findings file's path where the prompt has its {findings_file} marker."""
    return prompt.replace("{findings_file}", str(findings_path))


def _read_finding(path: Path, position: int, entry: Any) -> Finding:
    where = f"finding {position}"
    if not isinstance(entry, dict):
        raise _refuse(path, f"{where} must be a mapping")

    if set(entry) != _FIELDS:
        raise _refuse(path, f"{where} must have exactly file, line, rule, and why")

    line = entry["line"]
    # bool is a subclass of int, so `line: true` would pass an int check.
    if isinstance(line, bool) or not isinstance(line, int):
        raise _refuse(path, f"{where} line must be a whole number")

    for name in ("file", "rule", "why"):
        value = entry[name]
        if not isinstance(value, str) or not value.strip():
            raise _refuse(path, f"{where} {name} must be non-empty text")

    return Finding(file=entry["file"], line=line, rule=entry["rule"], why=entry["why"])


def _refuse(path: Path, reason: str) -> FindingsFileError:
    return FindingsFileError(f"findings file {path} {reason}")
