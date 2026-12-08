"""The findings file a review writes and the remediation reads."""

from pathlib import Path
from typing import Any

import yaml

from milhouse.errors import FindingsFileError
from milhouse.tasks import Finding

_FIELDS = {"file", "line", "rule", "why"}


def read_findings(path: Path) -> list[Finding]:
    """Read the findings file; an empty list means a clean review, anything unusable raises."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise _refuse(path, f"cannot be read: {exc}") from exc

    try:
        document = yaml.safe_load(text)
        # The composed nodes keep how each value was written, which the loaded
        # values lose: PyYAML turns 0x1F and 1:30 into plain integers.
        root = yaml.compose(text, Loader=yaml.SafeLoader)
    except yaml.YAMLError as exc:
        raise _refuse(path, f"is not valid yaml: {exc}") from exc

    if not isinstance(document, list) or not isinstance(root, yaml.SequenceNode):
        raise _refuse(path, "must hold a list of findings, or [] when there are none")

    return [
        _read_finding(path, position, entry, node)
        for position, (entry, node) in enumerate(
            zip(document, root.value, strict=True), start=1
        )
    ]


def fill_findings_path(prompt: str, findings_path: Path) -> str:
    """Put the findings file's path where the prompt has its {findings_file} marker."""
    return prompt.replace("{findings_file}", str(findings_path))


def _read_finding(path: Path, position: int, entry: Any, node: yaml.Node) -> Finding:
    where = f"finding {position}"
    if not isinstance(entry, dict) or not isinstance(node, yaml.MappingNode):
        raise _refuse(path, f"{where} must be a mapping")

    _refuse_repeated_key(path, where, node)

    if set(entry) != _FIELDS:
        raise _refuse(path, f"{where} must have exactly file, line, rule, and why")

    line = entry["line"]
    # bool is a subclass of int, so `line: true` would pass an int check.
    if isinstance(line, bool) or not isinstance(line, int):
        raise _refuse(path, f"{where} line must be a whole number")

    _refuse_unusable_line(path, where, node)

    for name in ("file", "rule", "why"):
        value = entry[name]
        if not isinstance(value, str) or not value.strip():
            raise _refuse(path, f"{where} {name} must be non-empty text")

    return Finding(file=entry["file"], line=line, rule=entry["rule"], why=entry["why"])


def _refuse_repeated_key(path: Path, where: str, node: yaml.MappingNode) -> None:
    # Loading keeps only the last of a repeated key, so the first is lost silently.
    keys = [key_node.value for key_node, _ in node.value]
    if len(keys) != len(set(keys)):
        raise _refuse(path, f"{where} repeats a key")


def _refuse_unusable_line(path: Path, where: str, node: yaml.MappingNode) -> None:
    written = ""
    for key_node, value_node in node.value:
        if key_node.value == "line":
            written = value_node.value

    if not written.isdigit() or int(written) < 1:
        raise _refuse(
            path, f"{where} line must be plain digits and at least 1, not {written}"
        )


def _refuse(path: Path, reason: str) -> FindingsFileError:
    return FindingsFileError(f"findings file {path} {reason}")
