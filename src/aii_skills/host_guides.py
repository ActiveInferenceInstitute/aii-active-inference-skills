"""Refresh recognized generated rows in a host-owned bundle reader guide."""

from __future__ import annotations

import re
from collections.abc import Callable

from aii_skills.catalog import SKILL_ID, TASK_ID

_SKILL_HEADER = "| Skill | Observable output | Role |"
_ROUTE_HEADER = "## Choose a workflow"
_INSTALL_HEADER = "## Install or refresh"
_CATALOG_SOURCE = "https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/"
_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
_COMMENT_TOKEN = re.compile(r"<!--|-->")
_LINK = re.compile(r"https://github\.com/[^\s()<>]+")
_CODE = re.compile(r"[^`\r\n]+")


def _skill_rows(selection: dict, skills: dict[str, dict]) -> list[str]:
    direct = set(selection["direct_skills"])
    rows = ["| --- | --- | --- |"]
    for slug in sorted(direct | set(selection["prerequisite_skills"])):
        skill = skills[slug]
        role = "Task skill" if slug in direct else "Prerequisite"
        title, output = skill["title"], skill["outputs"][0]
        if (
            not SKILL_ID.fullmatch(slug)
            or any(character in title for character in "|[]")
            or any(character in title + output for character in "\r\n")
        ):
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


def _install_rows(revision: str, repository: str) -> list[str]:
    return [
        (
            f"Use the [pinned Active Inference Skills source]({_CATALOG_SOURCE}{revision}) "
            "with Python 3.14 or 3.15. Set the source and destination to your checkouts. "
            "Review the dry run before installing in a project."
        ),
        "",
        "```sh",
        "skills_source=/path/to/aii-active-inference-skills",
        "project=/path/to/agent-project",
        f'test "$(git -C "$skills_source" rev-parse HEAD)" = "{revision}" && \\',
        'PYTHONPATH="$skills_source/src" python3.14 -m aii_skills export \\',
        f'  --target codex --out "$project" --repository {repository} --dry-run',
        "```",
    ]


def _heading_positions(lines: list[str], heading: str) -> list[int]:
    positions = []
    fence = ""
    comment = False
    for index, line in enumerate(lines):
        if not comment and (match := _FENCE.fullmatch(line)):
            marker, rest = match.groups()
            if not fence:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence) and not rest.strip():
                fence = ""
            continue
        if fence:
            continue
        if not comment and line == heading:
            positions.append(index)
        for token in _COMMENT_TOKEN.finditer(line):
            comment = token[0] == "<!--"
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
    content: str,
    prior: dict,
    selection: dict,
    skills: dict[str, dict],
    revisions: tuple[str, str],
) -> tuple[str, dict[str, str], bool]:
    """Replace only exact prior generated blocks, preserving surrounding guide bytes."""
    lines = content.splitlines(keepends=True)
    plain = [line.rstrip("\r\n") for line in lines]
    repository = str(selection.get("repository", "")).rsplit("/", 1)[-1]
    title = f"# Active Inference Skills for {repository}"
    # A preserved example may contain exact markers but has no active rows to replace.
    # Keep it out of the legacy broad source-pin update as well.
    generated = any(heading in plain for heading in (title, _SKILL_HEADER, _ROUTE_HEADER))
    if not generated:
        return content, {"skills": "missing", "routes": "missing"}, False

    review: dict[str, str] = {}

    def update(
        name: str,
        heading: str,
        renderer: Callable[[], tuple[list[str], list[str]]],
        *,
        gap: bool = False,
    ) -> None:
        try:
            result = _update_block(lines, heading, *renderer(), gap=gap)
        except KeyError, TypeError, ValueError, IndexError:
            result = "unsupported"
        if result:
            review[name] = result

    update(
        "skills",
        _SKILL_HEADER,
        lambda: (_skill_rows(prior, skills), _skill_rows(selection, skills)),
    )
    update("routes", _ROUTE_HEADER, lambda: (_route_rows(prior), _route_rows(selection)), gap=True)
    update(
        "install",
        _INSTALL_HEADER,
        lambda: (
            _install_rows(revisions[0], prior["repository"]),
            _install_rows(revisions[1], selection["repository"]),
        ),
        gap=True,
    )
    return "".join(lines), review, True
