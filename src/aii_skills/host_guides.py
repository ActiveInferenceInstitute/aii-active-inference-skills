"""Refresh recognized generated rows in a host-owned bundle reader guide."""

from __future__ import annotations

import re

from aii_skills.catalog import SKILL_ID, TASK_ID

_SKILL_HEADER = "| Skill | Observable output | Role |"
_ROUTE_HEADER = "## Choose a workflow"
_INSTALL_HEADER = "## Install or refresh"
_CATALOG_SOURCE = "https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/"
_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
_COMMENT_TOKEN = re.compile(r"<!--|-->")
_LINK = re.compile(r"https://github\.com/[^\s()<>]+")
_CODE = re.compile(r"[^`\r\n]+")


def _skill_rows(selection: dict, files: dict[str, bytes], bundle: str) -> list[str]:
    direct = set(selection["direct_skills"])
    rows = ["| --- | --- | --- |"]
    for slug in sorted(direct | set(selection["prerequisite_skills"])):
        if not SKILL_ID.fullmatch(slug):
            raise ValueError("Unsupported skill row")
        text = files[f"{bundle}/{slug}/SKILL.md"].decode().replace("\r\n", "\n")
        title = re.search(r"(?m)^# ([^\r\n]+)$", text)
        output = re.search(r"(?m)^## Expected outputs\n\n- ([^\r\n]+)$", text)
        if not title or not output or any(character in title[1] for character in "|[]"):
            raise ValueError("Unknown portable skill row format")
        role = "Task skill" if slug in direct else "Prerequisite"
        observed = output[1].replace("|", r"\|")
        rows.append(f"| [{title[1]}]({slug}/SKILL.md) | {observed} | {role} |")
    return rows


def _route_rows(selection: dict, *, legacy: bool = False) -> list[str]:
    heading = "Catalogue status" if legacy else "Catalog status"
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
        rows.append(f"- [{label}]({url}) uses `{runtime}`. {heading} `{status}`. {suffix}")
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


def guide_rows(
    content: bytes,
    bundle: str,
    previous: dict,
    selection: dict,
    before: dict[str, bytes],
    after: dict[str, bytes],
    revisions: tuple[str, str],
) -> tuple[str, bytes, dict[str, str] | None]:
    """Match generated fields against the verified payload and selection before replacing them."""
    if not selection:
        return "explicit-selection", content, None
    lines = content.decode().splitlines(keepends=True)
    plain = [line.rstrip("\r\n") for line in lines]
    repository = selection["repository"].rsplit("/", 1)[-1]
    title = f"# Active Inference Skills for {repository}"
    # A preserved example may contain exact markers but has no active rows to replace.
    # Keep it out of the legacy broad source-pin update as well.
    generated = any(heading in plain for heading in (title, _SKILL_HEADER, _ROUTE_HEADER))
    if not generated:
        return "review-format", content, None

    candidate = lines.copy()
    try:
        skills = _update_block(
            candidate,
            _SKILL_HEADER,
            _skill_rows(previous, before, bundle),
            _skill_rows(selection, after, bundle),
        )
        updated = _route_rows(selection)
        routes = _update_block(candidate, _ROUTE_HEADER, _route_rows(previous), updated, gap=True)
        # Match the complete prior template. Mixed wording or local notes need review.
        if routes == "unsupported":
            routes = _update_block(
                candidate, _ROUTE_HEADER, _route_rows(previous, legacy=True), updated, gap=True
            )
    except KeyError, TypeError, ValueError:
        skills, routes = "unsupported", "unsupported"
    review = {
        section: result for section, result in (("skills", skills), ("routes", routes)) if result
    }
    if review:
        status = "review-format"
    else:
        status = "updated" if candidate != lines else "unchanged"
        lines = candidate

    install = _update_block(
        lines,
        _INSTALL_HEADER,
        _install_rows(revisions[0], previous["repository"]),
        _install_rows(revisions[1], selection["repository"]),
        gap=True,
    )
    if install:
        review["install"] = install
    return status, "".join(lines).encode(), review
