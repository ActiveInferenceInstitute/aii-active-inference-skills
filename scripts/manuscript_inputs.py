"""Admit the manuscript sources and retained data before rendering."""

from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import tomllib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from manuscript_plates import GNN_ROUTE, GNN_RUN, PLATES
from manuscript_skill_inventory import (
    inventory_markdown,
    markdown_text,
    pack_groups,
    pack_matrix,
    skill_inventory,
)
from visual_theme import RED
from worked_visuals import FIXTURE, OBSERVATIONS, LessonFigures, load_lessons

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "manuscript"
CATALOGUE = ROOT / "src" / "aii_skills" / "data" / "repositories.json"
EVIDENCE = ROOT / "evidence" / "runs.json"
ROUTES = ROOT / "src/aii_skills/data/routes.json"
SKILLS = ROOT / "src/aii_skills/data/skills.json"
COVER = Path("assets/cover.png")
MANUSCRIPT_LICENSES = {
    "institute-apache-2.0.txt": ROOT / "LICENSE",
    "institute-notice.txt": ROOT / "NOTICE",
    "mathjax-newcm-notice.txt": SOURCE / "assets" / "mathjax-newcm-notice.txt",
    "gust-font-license.txt": SOURCE / "assets" / "gust-font-license.txt",
    "lppl-1.3c.txt": SOURCE / "assets" / "lppl-1.3c.txt",
}
PROJECT = ROOT / "pyproject.toml"
TEMPLATE_VERSION = "5.0.0"
TEMPLATE_COMMIT = "e932a5d2a4f5c75f354352b43e54039eac9f63cf"
TOKEN = re.compile(r"\{\{([^{}\n]+)\}\}")
NUMBERED_SECTION = re.compile(r"\d\d_.*\.md")
FIGURE_PATH = re.compile(r"\.\./figures/[a-z0-9]+(?:-[a-z0-9]+)*\.png")
HTML_DOWNLOADS = {"runs.json": "sec:evidence", "skill-inventory.json": "sec:inventory"}
SECTION = re.compile(r"^# .+ \{#(sec:[a-z-]+)(?: \.unnumbered)?\}$", re.MULTILINE)
CITE = re.compile(r"@([a-zA-Z][a-zA-Z0-9_-]+)")
SECTION_REF = re.compile(r"(?<![\w@])@(sec:[a-z-]+)(?![\w-])")
HEX_DIGEST = re.compile(r"[a-f0-9]{64}")
REPO_CATEGORIES = ("learn", "model", "apply", "audit", "maintain")
REPO_STATES = ("active", "archived", "self")


@dataclass(frozen=True)
class Manuscript:
    """One snapshot of source, metadata, and inputs for both output formats."""

    contents: dict[str, str]
    repositories: list[dict]
    runs: list[dict]
    skills: list[dict]
    profiles: list[dict]
    gnn_route: dict
    gnn_run: dict
    learning_run: dict
    lessons: LessonFigures
    cover: bytes
    json_assets: dict[str, bytes]
    version: str
    inputs: dict[str, str]


def is_rendered_section(name: str) -> bool:
    """Template receives the configured plates and numbered Markdown sections."""
    return name in PLATES or NUMBERED_SECTION.fullmatch(name) is not None


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_records(data: bytes, schema: str, key: str, identifier: str) -> list[dict]:
    payload = json.loads(data)
    if not isinstance(payload, dict) or payload.get("schema") != schema:
        raise ValueError(f"{key} must declare {schema}")
    records = payload.get(key)
    if not isinstance(records, list) or not records:
        raise ValueError(f"{key} must be a nonempty array")
    ids = set()
    for record in records:
        if not isinstance(record, dict):
            raise ValueError(f"{key} records must be objects")
        value = record.get(identifier)
        if not isinstance(value, str) or not value.strip() or value in ids:
            raise ValueError(f"{key} contains a missing or repeated {identifier}: {value!r}")
        ids.add(value)
    return records


def verify_runs(runs: list[dict]) -> None:
    fields = ("skill_id", "status", "revision", "command", "runtime")
    for run in runs:
        for field in fields:
            if not isinstance(run.get(field), str) or not run[field].strip():
                raise ValueError(f"{run['id']} requires a nonempty {field}")
        fixture = run.get("fixture_sha256")
        if not isinstance(fixture, str) or not HEX_DIGEST.fullmatch(fixture):
            raise ValueError(f"{run['id']} requires a SHA-256 fixture digest")
        if "expected" not in run or "observed" not in run:
            raise ValueError(f"{run['id']} requires explicit expected and observed entries")


def language_trace(runs: list[dict]) -> tuple[str, list[str], list[float]]:
    trace = next((run for run in runs if run["id"] == "ailm-public-quickstart"), None)
    if trace is None or trace["status"] != "pass":
        raise ValueError("the manuscript requires the passing language-model trace")
    metrics = trace["metrics"]
    word = metrics["word"]
    phones = metrics["top_phones"]
    probabilities = metrics["top_probabilities"]
    if (
        not isinstance(word, str)
        or not word
        or not isinstance(phones, list)
        or not isinstance(probabilities, list)
        or len(word) != metrics["live_positions"]
        or len(phones) != len(word)
        or len(probabilities) != len(word)
        or not all(isinstance(phone, str) and phone for phone in phones)
        or not all(
            type(value) in (float, int) and math.isfinite(value) and 0 <= value <= 1
            for value in probabilities
        )
    ):
        raise ValueError(
            "invalid recorded word, phones, or probabilities for the language-model figure"
        )
    return word, phones, probabilities


def evidence_summary(runs: list[dict], profiles: list[dict], skills: list[dict]) -> str:
    """Describe counts of distinct units without conflating catalog entries with receipts."""
    run_counts = Counter(run["status"] for run in runs)
    profile_counts = Counter(profile["qualification"] for profile in profiles)
    unspecified = sum(profile.get("runtime") is None for profile in profiles)
    evidenced = len({run["skill_id"] for run in runs})
    return "\n".join(
        (
            "| Unit | Recorded scope |",
            "|:---|:---|",
            (
                f"| Checks | {run_counts['pass']} pass, {run_counts['fail']} fail, "
                f"{run_counts['unavailable']} unavailable |"
            ),
            f"| Skill IDs | {evidenced} of {len(skills)} have a recorded check |",
            (
                f"| Route profiles | {profile_counts['pass']} pass, {profile_counts['fail']} fail, "
                f"{profile_counts['unavailable']} unavailable, {profile_counts['reference']} reference |"
            ),
            f"| Runtime | {unspecified} of {len(profiles)} route profiles do not declare one |",
        )
    )


def verified_profiles(
    routes: list[dict], runs: list[dict], skills: list[dict], repositories: list[dict]
) -> list[dict]:
    # The pinned Template environment does not install the Skills wheel.
    source_root = str(ROOT / "src")
    if source_root not in sys.path:
        sys.path.insert(0, source_root)
    from aii_skills.catalog import Catalog

    catalog = Catalog(CATALOGUE.parent)
    catalog.verify()
    if (
        catalog.runs != runs
        or catalog.task_profiles != routes
        or catalog.skills != skills
        or catalog.repositories != repositories
    ):
        raise ValueError("the package catalog differs from the manuscript source snapshot")
    return [catalog.task(profile) for profile in routes]


def retained_lessons(inputs: dict[Path, bytes], runs: list[dict]) -> tuple[dict, LessonFigures]:
    fixture_hash = digest(inputs[FIXTURE])
    selected = {
        run["id"]: run
        for run in runs
        if run["id"] in {"learning-perception-transfer", "college101-policy-selection"}
    }
    if set(selected) != {"learning-perception-transfer", "college101-policy-selection"} or any(
        run["status"] != "pass" or run["fixture_sha256"] != fixture_hash
        for run in selected.values()
    ):
        raise ValueError("the lesson figures require passing receipts bound to the frozen fixture")
    return selected["learning-perception-transfer"], load_lessons(
        inputs[FIXTURE], inputs[OBSERVATIONS]
    )


def strict_parser_example(
    routes: list[dict], runs: list[dict], skills: list[dict]
) -> tuple[dict, dict]:
    """Bind frontmatter claims to a passing route, skill, and recorded result."""
    route = next((record for record in routes if record["id"] == GNN_ROUTE), None)
    run = next((record for record in runs if record["id"] == GNN_RUN), None)
    if (
        route is None
        or run is None
        or run["status"] != "pass"
        or run["id"] not in route["evidence"]
        or run["skill_id"] not in route["skills"]
        or run["skill_id"] not in {skill["id"] for skill in skills}
        or run["revision"] != route["revision"]
        or not re.fullmatch(r"[a-f0-9]{40}", run["revision"])
    ):
        raise ValueError("the graphical abstracts require a matching passing strict GNN check")
    for metric in ("variables", "connections"):
        value = run["metrics"].get(metric)
        if type(value) is not int or value < 0:
            raise ValueError(f"the recorded strict GNN check requires a nonnegative {metric} count")
    return route, run


def worked_case_values(runs: list[dict]) -> dict[str, str]:
    """Project the measurements shown in the worked examples from passing receipts."""
    passing = {run["id"]: run for run in runs if run["status"] == "pass"}
    required = ("gnn-transition-axis-parity", "card-replay", "field-aggregate")
    if missing := set(required) - passing.keys():
        raise ValueError(f"worked examples require passing checks: {', '.join(sorted(missing))}")
    axis, card, field = (passing[run_id]["metrics"] for run_id in required)
    swap_error = min(axis["pymdp_swapped_max_abs_error"], axis["rxinfer_swapped_max_abs_error"])

    def scientific(value: float) -> str:
        coefficient, exponent = f"{value:.1e}".split("e")
        if coefficient == "1.0":
            return rf"10^{{{int(exponent)}}}"
        return rf"{float(coefficient):g} \times 10^{{{int(exponent)}}}"

    return {
        "AXIS_POSTERIORS": ", ".join(f"{row[0]:.6f}" for row in axis["expected"]),
        "AXIS_ERROR": scientific(axis["backend_max_abs_error"]),
        "AXIS_TOLERANCE": scientific(axis["absolute_tolerance"]),
        "AXIS_SWAP_BOUND": f"{math.floor(swap_error * 10_000) / 10_000:.4f}",
        "CARD_SEED": str(card["seed"]),
        "CARD_DECISIONS": str(card["gnn_decisions"]),
        "CARD_FIRST_ACTION": card["first_action"],
        "CARD_PAYOFF_ZERO": f"{card['payoffs']['0']:+g}",
        "CARD_PAYOFF_ONE": f"{card['payoffs']['1']:+g}",
        "FIELD_PAIRS": str(field["unique_pairs"]),
        "FIELD_DIAGONAL": str(field["diagonal_pairs"]),
        "FIELD_STAGE_COUNT": str(len(field["stage_completions"])),
        "FIELD_CORRELATION": f"{field['dissertation_grant_words_pearson_r']:.6f}",
    }


def boundary_case_matrix(runs: list[dict]) -> str:
    """Show the distinct GNN claims with the expectations and observations that bind them."""
    cases = {
        "gnn-dot-roundtrip-controls": "DOT structural fidelity",
        "gnn-two-state-admission-controls": "Two-state admission planning",
        "gnn-router-thermometer-controls": "Label-aligned belief routing",
        "gnn-viz-beacon-trace-controls": "Offline trace review",
    }
    passing = {run["id"]: run for run in runs if run["status"] == "pass"}
    if missing := cases.keys() - passing.keys():
        raise ValueError(
            f"boundary comparisons require passing checks: {', '.join(sorted(missing))}"
        )

    rows = [
        "| Check | Declared expectation | Retained observation |",
        "|:---|:---|:---|",
    ]
    for run_id, name in cases.items():
        record = passing[run_id]
        expected, observed = (
            markdown_text(record[key]).replace("|", r"\|").replace("\n", " ")
            for key in ("expected", "observed")
        )
        rows.append(f"| {name} | {expected} | {observed} |")
    run_ids = ", ".join(f"`{run_id}`" for run_id in cases)
    return "\n".join([*rows, "", f"Run IDs in row order are {run_ids}."])


def load_manuscript(source_revision: str = "main") -> Manuscript:
    inputs = {
        file: file.read_bytes()
        for file in (PROJECT, CATALOGUE, EVIDENCE, ROUTES, SKILLS, FIXTURE, OBSERVATIONS)
    }
    version = tomllib.loads(inputs[PROJECT].decode())["project"]["version"]
    repositories = read_records(inputs[CATALOGUE], "aii-repositories/v1", "repositories", "name")
    runs = read_records(inputs[EVIDENCE], "aii-evidence/v1", "runs", "id")
    verify_runs(runs)
    routes = read_records(inputs[ROUTES], "aii-routes/v1", "routes", "id")
    language_trace(runs)
    skills = read_records(inputs[SKILLS], "aii-skills/v1", "skills", "id")
    profiles = verified_profiles(routes, runs, skills, repositories)
    inventory = skill_inventory(skills, profiles, runs)
    qualified = sum(profile["qualification"] == "pass" for profile in profiles)
    gnn_route, gnn_run = strict_parser_example(routes, runs, skills)
    learning_run, lessons = retained_lessons(inputs, runs)
    cover_path = SOURCE / COVER
    if cover_path.is_symlink() or not cover_path.is_file():
        raise ValueError(f"the manuscript cover must be a regular source file: {COVER}")
    cover = cover_path.read_bytes()
    if not cover.startswith(bytes.fromhex("89504e470d0a1a0a")):
        raise ValueError("the manuscript cover must be a PNG")
    inputs[cover_path] = cover
    for path in MANUSCRIPT_LICENSES.values():
        inputs[path] = path.read_bytes()
    for record in repositories:
        if record.get("category") not in REPO_CATEGORIES or record.get("status") not in REPO_STATES:
            raise ValueError(f"{record['name']} has an unknown repository category or status")
    states = Counter(record["status"] for record in repositories)
    values = {
        "PACKAGE_VERSION": version,
        "TEMPLATE_VERSION": TEMPLATE_VERSION,
        "REPOSITORY_COUNT": str(len(repositories)),
        "ACTIVE_COUNT": str(states["active"]),
        "ARCHIVED_COUNT": str(states["archived"]),
        "SELF_COUNT": str(states["self"]),
        "RUN_COUNT": str(len(runs)),
        "TASK_ROUTE_COUNT": str(len(routes)),
        "QUALIFIED_ROUTE_COUNT": str(qualified),
        "PASS_COUNT": str(sum(run["status"] == "pass" for run in runs)),
        "EVIDENCED_SKILL_COUNT": str(len({run["skill_id"] for run in runs})),
        "RUN_SUMMARY": evidence_summary(runs, profiles, skills),
        "GNN_CONTROL_MATRIX": boundary_case_matrix(runs),
        "SKILL_COUNT": str(len(skills)),
        "PACK_COUNT": str(len(pack_groups(skills))),
        "LINK_COLOR_HEX": RED[1:],
        "REFERENCE_FILE_COUNT": str(sum(len(row["references"]) for row in inventory)),
        "PACK_MATRIX": pack_matrix(inventory),
        "SKILL_INVENTORY": inventory_markdown(inventory, source_revision),
        "GNN_VARIABLES": str(gnn_run["metrics"]["variables"]),
        "GNN_CONNECTIONS": str(gnn_run["metrics"]["connections"]),
        "GNN_COMMAND": gnn_run["command"],
        **worked_case_values(runs),
    }

    sections = sorted(path for path in SOURCE.glob("*.md") if NUMBERED_SECTION.fullmatch(path.name))
    if (
        len(sections) < 2
        or sections[0].name != "00_abstract.md"
        or not sections[-1].name.startswith("99_")
    ):
        raise ValueError(
            "numbered manuscript sources must start with the abstract and end with references"
        )
    plates = [SOURCE / name for name in PLATES]
    labels = set()
    citations = set()
    section_refs = set()
    contents = {}
    used = set()

    def inject(match: re.Match[str]) -> str:
        name = match[1]
        if name not in values:
            raise ValueError(f"unknown manuscript variable {name!r}")
        used.add(name)
        return values[name]

    supplemental = [SOURCE / name for name in ("config.yaml", "preamble.md", "references.bib")]
    for path in [*plates, *sections, *supplemental]:
        inputs[path] = path.read_bytes()
        source = inputs[path].decode()
        if path.suffix == ".bib":
            contents[path.name] = source
            continue
        contents[path.name] = TOKEN.sub(inject, source)
        if TOKEN.search(contents[path.name]):
            raise ValueError(f"unexpected variable in hydrated {path.name}")
        if path in sections:
            headings = SECTION.findall(contents[path.name])
            if len(headings) != 1 or headings[0] in labels:
                raise ValueError(f"{path.name} requires exactly one unique section label")
            labels.update(headings)
            section_refs.update(SECTION_REF.findall(contents[path.name]))
            citations.update(CITE.findall(SECTION_REF.sub("", contents[path.name])))
        if path in plates:
            figure = PLATES[path.name]
            if not re.fullmatch(
                r"#[^\n]+\n\n!\[[^\n]+\]\(\.\./figures/"
                + re.escape(figure)
                + r"\.png\)\{#fig:"
                + re.escape(figure)
                + r"\}\s*",
                contents[path.name],
            ):
                raise ValueError(
                    f"{path.name} requires one heading and one labeled {figure} figure"
                )
    if unresolved := section_refs - labels:
        raise ValueError(f"unknown manuscript section links: {sorted(unresolved)}")
    if unused := values.keys() - used:
        raise ValueError(f"unused manuscript variables: {', '.join(sorted(unused))}")
    bibliography = re.findall(r"@\w+\{([^,\s]+),", contents["references.bib"])
    if len(set(bibliography)) != len(bibliography) or citations != set(bibliography):
        raise ValueError(
            f"citation or bibliography mismatch: {sorted(citations ^ set(bibliography))}"
        )
    for name in (
        "scripts/render_manuscript.py",
        "scripts/manuscript_inputs.py",
        "scripts/manuscript_figures.py",
        "scripts/manuscript_plates.py",
        "scripts/manuscript_cover.py",
        "scripts/manuscript_skill_inventory.py",
        "scripts/visual_theme.py",
        "scripts/worked_visuals.py",
        "src/aii_skills/catalog.py",
        "src/aii_skills/routing.py",
        "evidence/learning-v02/check_exercises.py",
    ):
        path = ROOT / name
        inputs[path] = path.read_bytes()
    return Manuscript(
        contents=contents,
        repositories=repositories,
        runs=runs,
        skills=skills,
        profiles=profiles,
        gnn_route=gnn_route,
        gnn_run=gnn_run,
        learning_run=learning_run,
        lessons=lessons,
        cover=cover,
        json_assets={
            **{path.name: inputs[path] for path in (CATALOGUE, EVIDENCE, ROUTES, SKILLS)},
            "learning-fixtures.json": inputs[FIXTURE],
            "learning-observed.json": inputs[OBSERVATIONS],
            "skill-inventory.json": (
                json.dumps(
                    {"schema": "aii-skills-manuscript-inventory/v1", "skills": inventory},
                    ensure_ascii=False,
                    indent=2,
                    sort_keys=True,
                )
                + "\n"
            ).encode("utf-8"),
        },
        version=version,
        inputs={str(path.relative_to(ROOT)): digest(data) for path, data in sorted(inputs.items())},
    )
