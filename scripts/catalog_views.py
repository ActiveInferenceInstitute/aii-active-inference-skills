"""Read-only catalog projections shared by the repository guides and offline explorer."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from aii_skills.catalog import CATEGORIES, Catalog, repository_url

ROOT = Path(__file__).resolve().parents[1]
CATEGORY_TITLES = dict(
    zip(
        CATEGORIES,
        (
            "Learn and teach",
            "Model and implement",
            "Apply active inference",
            "Research and audit",
            "Maintain the ecosystem",
        ),
        strict=True,
    )
)
QUALIFICATIONS = {
    "pass": "Recorded pass",
    "fail": "Recorded failure",
    "unavailable": "Recorded unavailable",
    "reference": "Reference only",
}


@dataclass(frozen=True, slots=True)
class CatalogView:
    """Keep routes, skills, repositories, and observations as separate populations."""

    routes: tuple[dict, ...]
    skills: tuple[dict, ...]
    repositories: tuple[dict, ...]
    runs: tuple[dict, ...]
    packs: tuple[str, ...]


def _replay_guides(repository_root: Path) -> dict[str, str]:
    """Associate each authored ledger with its corresponding directory guide, if present."""
    guides = {}
    for ledger in sorted((repository_root / "evidence").glob("*-runs.json")):
        group = ledger.name.removesuffix("-runs.json")
        candidate = Path("evidence") / group / "README.md"
        guide = candidate if (repository_root / candidate).is_file() else Path("evidence/README.md")
        for run in json.loads(ledger.read_text(encoding="utf-8"))["runs"]:
            guides[run["id"]] = guide.as_posix()
    return guides


def _run_source(run: dict) -> str:
    url = run["source"]
    parsed = urlsplit(url)
    # Some original ledgers give a repository URL and the pin in a separate field.
    if parsed.netloc == "github.com" and len(parsed.path.strip("/").split("/")) == 2:
        return f"{url.rstrip('/')}/tree/{run['revision']}"
    return url


def project(catalog: Catalog, repository_root: Path = ROOT) -> CatalogView:
    """Project admitted catalog records using Catalog.task's route-scoped observations."""
    replay_guides = _replay_guides(repository_root)
    skills = tuple(sorted(catalog.skills, key=lambda row: row["id"]))
    routes = tuple(
        {
            **row,
            "route_id": profile["id"],
            "runtime": profile.get("runtime") or "unspecified",
            "minutes": profile.get("minutes"),
            "packs": sorted({catalog.by_id[skill]["pack"] for skill in row["skills"]}),
            "run_ids": [run["id"] for run in row["runs"]],
        }
        for profile in sorted(catalog.task_profiles, key=lambda row: row["id"])
        for row in [catalog.task(profile)]
        # General repository fields are also merged into Catalog.task. Access metadata
        # describes the specific task profile, not its enclosing repository.
    )
    repositories = tuple(
        {**row, "url": repository_url(row)}
        for row in sorted(catalog.repositories, key=lambda row: row["name"].casefold())
    )
    runs = tuple(
        {
            **run,
            "pinned_url": _run_source(run),
            "replay_guide": replay_guides.get(run["id"], "evidence/README.md"),
        }
        for run in sorted(catalog.runs, key=lambda run: run["id"])
    )
    return CatalogView(routes, skills, repositories, runs, tuple(sorted(catalog.packs)))


def _plain(value: object) -> str:
    return re.sub(r"([\\`*_[\]<>|])", r"\\\1", " ".join(str(value).split()))


def _skill_link(slug: str) -> str:
    return f"[{slug}](../../src/aii_skills/data/skills/{slug}/SKILL.md)"


def _run_link(run_id: str) -> str:
    return f"[{run_id}](catalog-evidence.md#run-{run_id})"


def markdown_routes(view: CatalogView) -> str:
    sections = [
        "# Public repository routes",
        "",
        "<!-- Generated from the validated catalog by scripts/build_catalog.py. -->",
        "",
        (
            "Choose a route by goal. Each entry gives its expected output, access requirements, "
            "supporting skills, and evidence for the selected source revision."
        ),
        "",
        (
            "A reference-only route points to a public procedure. It has no linked observation. "
            "An unspecified runtime or duration needs checking in the source."
        ),
        "",
        " · ".join(
            f"[{title}](#{title.lower().replace(' ', '-')})" for title in CATEGORY_TITLES.values()
        ),
        "",
        "See the [skill and evidence index](catalog-evidence.md) for the complete ledger and replay guides.",
    ]
    for category, title in CATEGORY_TITLES.items():
        sections.extend(("", f"## {title}"))
        for route in view.routes:
            if route["category"] != category:
                continue
            route_id = route["route_id"]
            if route_id.startswith("repo-"):
                label = route["repository"].split("/", 1)[1]
            else:
                label = route_id
            skills = ", ".join(_skill_link(slug) for slug in route["skills"])
            records = ", ".join(_run_link(run_id) for run_id in route["run_ids"])
            duration = (
                f"{route['minutes']} minutes"
                if route["minutes"] is not None
                else "Duration unspecified"
            )
            sections.extend(
                (
                    "",
                    f'<a id="route-{route_id}"></a>',
                    "",
                    f"### {_plain(label)}",
                    "",
                    f"{_plain(route['task'])} **Expected output** — {_plain(route['expected'])}",
                    "",
                    f"- **Access** — {_plain(route['runtime'])}. {duration}.",
                    f"- **Skills** — {skills}.",
                    f"- **Evidence** — {QUALIFICATIONS[route['qualification']]}"
                    + (f" · {records}." if records else "."),
                )
            )
            requirements = ", ".join(_plain(item) for item in route["prerequisites"])
            if requirements:
                sections.append(f"- **Requirements** — {requirements}.")
            sections.append(f"- [Pinned source]({route['url']})")
    archived = [row for row in view.repositories if row["status"] == "archived"]
    if archived:
        sections.extend(("", "## Historical repositories", ""))
        for row in archived:
            name = _plain(row["name"].split("/", 1)[1])
            successor = (
                f" · [Successor]({row['migration_url']})" if row.get("migration_url") else ""
            )
            sections.append(f"- {name} · [Archived source]({row['url']}){successor}")
    return "\n".join(sections) + "\n"


def markdown_evidence(view: CatalogView) -> str:
    routes = len(view.routes)
    passing_routes = sum(route["qualification"] == "pass" for route in view.routes)
    covered_skills = len({run["skill_id"] for run in view.runs})
    records = len(view.runs)
    sections = [
        "# Skills and recorded evidence",
        "",
        "<!-- Generated from the validated catalog by scripts/build_catalog.py. -->",
        "",
        (
            f"{passing_routes} of {routes} routes have a recorded pass in their linked observations. "
            f"The ledger has {records} runs associated with {covered_skills} of {len(view.skills)} skills."
        ),
        "",
        (
            "The ledger tracks observations at a specific revision, input, command, and runtime. "
            "Use the result for that scope. A skill can reference a published method without having a recorded run."
        ),
        "",
        (
            "[Browse routes](repository-routes.md) · [Full machine-readable ledger](../../evidence/runs.json) "
            "· [Replay guide](../../evidence/README.md)"
        ),
        "",
        "## Skills by pack",
    ]
    by_skill: dict[str, list[str]] = {row["id"]: [] for row in view.skills}
    for run in view.runs:
        by_skill[run["skill_id"]].append(run["id"])
    for pack in view.packs:
        sections.extend(("", f"### {pack}", ""))
        for skill in view.skills:
            slug = skill["id"]
            if skill["pack"] != pack:
                continue
            runs = ", ".join(_run_link(run_id) for run_id in by_skill[slug])
            sections.append(
                f"- {_skill_link(slug)} · {_plain(skill['description'])} "
                f"{'Recorded runs · ' + runs if runs else 'No linked run in this ledger.'}"
            )
    sections.extend(("", "## Recorded runs"))
    for run in view.runs:
        run_id = run["id"]
        fixture = run.get("fixture_sha256") or "Not recorded"
        sections.extend(
            (
                "",
                f'<a id="run-{run_id}"></a>',
                "",
                f"### {run_id}",
                "",
                f"- **Skill and status** — {_skill_link(run['skill_id'])} · {QUALIFICATIONS[run['status']]}.",
                f"- **Revision and fixture** — `{_plain(run['revision'])}` · SHA-256 `{_plain(fixture)}`.",
                f"- **Runtime and command** — {_plain(run['runtime'])} · {_plain(run['command'])}.",
                f"- **Expected** — {_plain(run['expected'])}",
                f"- **Observed** — {_plain(run['observed'])}",
                f"- [Pinned public source or deposit]({run['pinned_url']}) · [Replay guide](../../{run['replay_guide']})",
            )
        )
    return "\n".join(sections) + "\n"
