"""Review host-owned digest declarations and regenerate only known reader rows."""

from __future__ import annotations

import ast
import hashlib
import json
import re

HEADER = "| Skill | Observable output | Role |\n| --- | --- | --- |\n"
WORKFLOWS = "\n## Choose a workflow\n\n"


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


def _assignment(text: str, fmt: str, field: str, value: str) -> tuple[int, int]:
    """Find one literal declaration. Do not reformat or run a validator."""
    if fmt == "json-fields":
        raw = json.loads(text, object_pairs_hook=_distinct)
        if not isinstance(raw, dict) or raw.get(field) != value:
            raise ValueError(f"Missing or stale host pin: {field}")
        pattern = rf'"{field}"\s*:\s*"({value})"'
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
    result = text.encode()
    return {
        "status": "review" if result != content else "unchanged",
        "path": config["path"],
        "command": config["command"],
        "pins": pins,
    }, result


def _route(row: dict) -> str:
    runs = ", ".join(f"`{name}`" for name in row["run_ids"])
    evidence = f"Recorded run IDs {runs}." if runs else "Documentary route."
    return (
        f"- [{row['route_id']}]({row['url']}) uses `{row['runtime'] or 'unspecified runtime'}`. "
        f"Catalogue status `{row['qualification']}`. {evidence}\n"
    )


def _rows(selection: dict, files: dict[str, bytes], bundle: str) -> str:
    rows = []
    direct = selection["direct_skills"]
    for slug in sorted(direct + selection["prerequisite_skills"]):
        path = f"{slug}/SKILL.md"
        text = files[f"{bundle}/{path}"].decode()
        title = re.search(r"(?m)^# (.+)$", text)
        output = re.search(r"(?m)^## Expected outputs\n\n- (.+)$", text)
        if not title or not output:
            raise ValueError("Unknown portable skill format")
        role = "Task skill" if slug in direct else "Prerequisite"
        rows.append(f"| [{title[1]}]({path}) | {output[1]} | {role} |\n")
    return "".join(rows)


def guide_rows(
    content: bytes,
    bundle: str,
    previous: dict,
    selection: dict,
    before: dict[str, bytes],
    after: dict[str, bytes],
) -> tuple[str, bytes]:
    """Match old generated rows against both the receipt and the verified payload."""
    guide = content.decode()
    if not selection:
        return "explicit-selection", content
    if guide.count(HEADER) != 1 or guide.count(WORKFLOWS) != 1:
        return "review-format", content
    try:
        old_skills, new_skills = _rows(previous, before, bundle), _rows(selection, after, bundle)
        old_routes, new_routes = ("".join(map(_route, s["routes"])) for s in (previous, selection))
    except TypeError, KeyError, ValueError:
        return "review-format", content
    for heading, old, new in [
        (HEADER, old_skills, new_skills),
        (WORKFLOWS, old_routes, new_routes),
    ]:
        prefix, _, body = guide.partition(heading)
        if (
            not old
            or not body.startswith(old)
            or not body[len(old) :].startswith("\n")
            or prefix.count("```") % 2
            or prefix.count("~~~") % 2
        ):
            return "review-format", content
        guide = prefix + heading + new + body[len(old) :]
    return ("updated" if guide != content.decode() else "unchanged"), guide.encode()
