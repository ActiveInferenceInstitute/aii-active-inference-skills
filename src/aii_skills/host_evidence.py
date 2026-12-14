"""Review host-owned digest declarations without executing native validators."""

from __future__ import annotations

import ast
import hashlib
import json
import re


def _distinct(pairs: list[tuple]) -> dict:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate key in host pin declaration")
    return result


def declaration(data: bytes) -> dict:
    doc = json.loads(data, object_pairs_hook=_distinct)
    if (
        not isinstance(doc, dict)
        or set(doc) != {"schema", "path", "format", "command", "fields"}
        or doc["schema"] != "aii-host-pins/v1"
        or not isinstance(doc["path"], str)
        or doc["format"] not in ("python-constants", "json-fields")
        or not isinstance(doc["fields"], dict)
        or not doc["fields"]
        or not doc["fields"].keys() <= {"manifest", "receipt"}
        or not all(
            isinstance(s, str) and re.fullmatch("[a-zA-Z_][a-zA-Z_0-9]*", s)
            for s in doc["fields"].values()
        )
        or len(set(doc["fields"].values())) != len(doc["fields"])
        or not isinstance(doc["command"], list)
        or not doc["command"]
        or not all(isinstance(s, str) and s.strip() and s.isprintable() for s in doc["command"])
    ):
        raise ValueError("Invalid host digest pin declaration")
    return doc


def _validate_pin(text: str, fmt: str, field: str, value: str) -> None:
    if fmt == "json-fields":
        raw = json.loads(text, object_pairs_hook=_distinct)
        if not isinstance(raw, dict) or raw.get(field) != value:
            raise ValueError(f"Missing or stale host pin: {field}")
    else:
        try:
            tree = ast.parse(text)
        except SyntaxError as error:
            raise ValueError("Invalid host pin source") from error
        assignments = [
            n
            for n in tree.body
            if isinstance(n, ast.Assign)
            and len(n.targets) == 1
            and isinstance(n.targets[0], ast.Name)
            and n.targets[0].id == field
        ]
        if (
            len(assignments) != 1
            or sum(
                isinstance(n, ast.Name)
                and n.id == field
                and isinstance(n.ctx, (ast.Store, ast.Del))
                for n in ast.walk(tree)
            )
            != 1
            or not isinstance(assignments[0].value, ast.Constant)
            or assignments[0].value.value != value
        ):
            raise ValueError(f"Missing or stale host pin: {field}")


def _assignment(text: str, fmt: str, field: str, value: str) -> tuple[int, int]:
    """Find one supported literal for a verified top-level declaration."""
    _validate_pin(text, fmt, field, value)
    if fmt == "json-fields":
        pattern = rf'"{field}"\s*:\s*"({value})"'
    else:
        pattern = rf"""(?m)^{field}[ \t]*=[ \t]*["']({value})["'][ \t]*(?:#.*)?\r?$"""
    matches = list(re.finditer(pattern, text))
    if len(matches) != 1:
        raise ValueError(f"Ambiguous or unsupported host pin: {field}")
    return matches[0].span(1)


def pin_preview(
    config: dict, content: bytes, files: dict[str, tuple[bytes, bytes]]
) -> tuple[dict, bytes]:
    text = content.decode()
    pins = {}
    for kind, field in config["fields"].items():
        old, new = (hashlib.sha256(x).hexdigest() for x in files[kind])
        start, end = _assignment(text, config["format"], field, old)
        text = text[:start] + new + text[end:]
        pins[kind] = {"field": field, "previous": old, "candidate": new}
    for pin in pins.values():
        try:
            _validate_pin(text, config["format"], pin["field"], pin["candidate"])
        except ValueError as error:
            raise ValueError(
                f"Host pin patch does not match the top-level field: {pin['field']}"
            ) from error
    result = text.encode()
    return {
        "status": "review" if result != content else "unchanged",
        "path": config["path"],
        "command": config["command"],
        "pins": pins,
    }, result
