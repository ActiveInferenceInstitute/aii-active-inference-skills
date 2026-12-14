"""Refresh recognized generated rows in a host-owned bundle reader guide."""

from __future__ import annotations

import re

from aii_skills.catalog import SKILL_ID, TASK_ID

_SKILL_HEADER = "| Skill | Observable output | Role |"
_ROUTE_HEADER = "## Choose a workflow"
_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
_LINK = re.compile(r"https://github\.com/[^\s()<>]+")
_CODE = re.compile(r"[^`\r\n]+")


def _skill_rows(selection: dict, skills: dict[str, dict]) -> list[str]:
    direct = set(selection["direct_skills"])
    rows = ["| --- | --- | --- |"]
    for slug in sorted(direct | set(selection["prerequisite_skills"])):
        skill = skills[slug]
        role = "Task skill" if slug in direct else "Prerequisite"
        title, output = skill["title"], skill["outputs"][0]
        if not SKILL_ID.fullmatch(slug) or any(character in title + output for character in "\r\n"):
            raise ValueError("Unsupported skill row")
        output = output.replace("|", r"\|")
        rows.append(f"| [{title}]({slug}/SKILL.md) | {output} | {role} |")
    return rows


def _route_rows(selection: dict) -> list[str]:
    rows = []
    seen = set()
    if not isinstance(selection.get("routes"), list):
        raise TypeError("Unsupported route list")
    for route in selection["routes"]:
        label, url, status, runs = (
            route[key] for key in ("route_id", "url", "qualification", "run_ids")
        )
        runtime = route["runtime"] or "unspecified runtime"
        if (
            not TASK_ID.fullmatch(label)
            or label in seen
            or not _LINK.fullmatch(url)
            or not TASK_ID.fullmatch(status)
            or not _CODE.fullmatch(runtime)
            or not isinstance(runs, list)
            or not all(TASK_ID.fullmatch(run) for run in runs)
        ):
            raise ValueError("Unsupported route row")
        seen.add(label)
        detail = ", ".join(f"`{run}`" for run in runs)
        suffix = f"Recorded run IDs {detail}." if detail else "Documentary route."
        rows.append(f"- [{label}]({url}) uses `{runtime}`. Catalogue status `{status}`. {suffix}")
    return rows


def _heading_positions(lines: list[str], heading: str) -> list[int]:
    positions = []
    fence = ""
    for index, line in enumerate(lines):
        if match := _FENCE.fullmatch(line):
            marker, rest = match.groups()
            if not fence:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence) and not rest.strip():
                fence = ""
        elif not fence and line == heading:
            positions.append(index)
    return positions


def _update_block(
    lines: list[str], heading: str, expected: list[str], updated: list[str], *, gap: bool = False
) -> str:
    plain = [line.rstrip("\r\n") for line in lines]
    matches = _heading_positions(plain, heading)
    if not matches:
        return "missing"
    if len(matches) != 1 or not expected or not updated:
        return "unsupported"
    start = matches[0] + 1
    if gap:
        if plain[start : start + 1] != [""]:
            return "unsupported"
        start += 1
    end = start + len(expected)
    if plain[start:end] != expected or (end < len(plain) and plain[end]):
        return "unsupported"
    if updated != expected:
        first = lines[start][len(plain[start]) :]
        last = lines[end - 1][len(plain[end - 1]) :]
        newline = first or "\n"
        lines[start:end] = [row + newline for row in updated[:-1]] + [updated[-1] + last]
    return ""


def align_reader_guide(
    content: str, prior: dict, selection: dict, skills: dict[str, dict]
) -> tuple[str, dict[str, str]]:
    """Replace only exact prior generated blocks, preserving surrounding guide bytes."""
    lines = content.splitlines(keepends=True)
    review = {}
    for name in ("skills", "routes"):
        try:
            if name == "skills":
                result = _update_block(
                    lines, _SKILL_HEADER, _skill_rows(prior, skills), _skill_rows(selection, skills)
                )
            else:
                result = _update_block(
                    lines, _ROUTE_HEADER, _route_rows(prior), _route_rows(selection), gap=True
                )
        except KeyError, TypeError, ValueError:
            result = "unsupported"
        if result:
            review[name] = result
    return "".join(lines), review
