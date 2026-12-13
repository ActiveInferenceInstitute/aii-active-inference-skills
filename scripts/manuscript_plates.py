"""Render the catalog atlas, workflow handoffs, and scope-of-evidence plates."""

from __future__ import annotations

import math
from collections import Counter
from pathlib import Path
from typing import TypedDict

from visual_theme import BLACK, GRAY, PALE, RED, RULE, WHITE

PLATES = {
    "00a_workflow.md": "question-to-workflow",
    "00b_package.md": "portable-skill",
    "00c_evidence.md": "run-to-claim",
}
GNN_ROUTE = "gnn-strict-parser"
GNN_RUN = "gnn-strict-validation"
PACK_LABELS = {
    "core": "Core",
    "applications": "Applications",
    "research-audit": "Research audit",
    "cogsec-evidence": "CogSec evidence",
}

# Short editorial labels and outputs. The manifest supplies the roster, pack,
# prerequisite relationships, and the full skill names and outputs.
SKILL_COPY = {
    "aii-choose-learning-path": ("Choose a learning path", "Lesson sequence and checkpoint"),
    "aii-gaussian-perception": ("Explain Gaussian perception", "Hand check of mean and precision"),
    "aii-discrete-perception": ("Run discrete perception", "Observed and edited belief traces"),
    "aii-explain-policy-selection": ("Explain policy selection", "Normalized policy comparison"),
    "aii-validate-gnn": ("Validate a GNN model", "Strict parser and type diagnostics"),
    "aii-validate-gnn-model-record": (
        "Validate a GNN model record",
        "Digest, read and gate outcomes",
    ),
    "aii-compare-inference": ("Compare inference results", "Input alignment and tolerance"),
    "aii-inspect-language-trace": (
        "Inspect a language-model trace",
        "Forecast and observation events",
    ),
    "aii-run-computeference": (
        "Run Computeference",
        "Model status and analytic posterior",
    ),
    "aii-run-spatial-inference": ("Run spatial inference", "H3 cell and free-energy terms"),
    "aii-trace-research-claim": ("Trace a research claim", "Versioned source-to-claim trail"),
    "aii-reproduce-artifact": ("Reproduce an artifact", "Integrity, replay and render verdicts"),
    "aii-check-readiness": ("Check repository readiness", "Tier and criterion report"),
    "aii-check-release-compatibility": (
        "Check release compatibility",
        "Consumer compatibility matrix",
    ),
    "aii-author-skill": ("Author a reusable skill", "Manifest, workflow and source decision"),
    "aii-audit-route-evidence": ("Audit route evidence", "Profile and receipt coverage"),
    "aii-plan-repository-skill-bundle": (
        "Plan a repository bundle",
        "Scoped export and conflict plan",
    ),
    "aii-qualify-learning-exercise": (
        "Qualify a learning exercise",
        "Checked answer and tolerance",
    ),
    "aii-audit-game-decisions": (
        "Audit game decisions",
        "Legal policies and terminal replay",
    ),
    "aii-replay-federated-beliefs": (
        "Replay federated beliefs",
        "Consensus and solver diagnostics",
    ),
    "aii-run-ecological-control": ("Run ecological control", "Seeded state and control trajectory"),
    "aii-audit-field-transfer": (
        "Audit field-transfer evidence",
        "Matrix hash and recomputed statistic",
    ),
    "aii-audit-nanopublications": ("Audit a nanopublication", "RDF graphs and a checked score"),
    "aii-check-finite-evolution": ("Check finite evolution", "Probability and moment checks"),
    "aii-cogsec-citation-integrity": (
        "Audit citation integrity",
        "Assertion-level support verdicts",
    ),
    "aii-cogsec-claim-provenance": (
        "Trace claim provenance",
        "Observed, inferred and missing links",
    ),
    "aii-cogsec-source-credibility": ("Assess source credibility", "Source and claim judgments"),
}


class FigureDescription(TypedDict):
    alt_text: str
    long_description: str


def prerequisite_edges(skills: list[dict]) -> list[tuple[str, str]]:
    """Read declared edges and leave prerequisite admission to the catalog verifier."""
    ids = {skill["id"] for skill in skills}
    edges = sorted(
        (skill["id"], dependency) for skill in skills for dependency in skill["prerequisites"]
    )
    if any(dependency not in ids for _, dependency in edges):
        raise ValueError("prerequisite map contains an unknown skill")
    return edges


class Plate:
    """White publication canvas with percent coordinates and common type styles."""

    def __init__(self, kicker: str, title: str, premise: str, *, height: float = 7.0):
        from matplotlib import pyplot as plt

        self.figure, self.axis = plt.subplots(figsize=(8.8, height), facecolor=WHITE)
        self.figure.subplots_adjust(left=0, right=1, top=1, bottom=0)
        self.axis.set(xlim=(0, 100), ylim=(0, 100))
        self.axis.set_axis_off()
        self.text(3.5, 95, kicker.upper(), size=11, weight="bold", color=RED)
        self.text(3.5, 89.5, title, size=23, weight="bold")
        self.text(3.5, 81.5, premise, size=10.6, color=GRAY)
        self.rule(3.5, 96.5, 77)

    def text(self, x, y, value, *, size=11.2, weight="normal", color=BLACK, **kwargs):
        return self.axis.text(
            x, y, value, fontsize=size, fontweight=weight, va="top", color=color, **kwargs
        )

    def rule(self, start, end, y, *, color=RULE, width=0.9):
        self.axis.plot((start, end), (y, y), color=color, linewidth=width)

    def vertical(self, x, top, bottom):
        self.axis.plot((x, x), (bottom, top), color=RULE, linewidth=0.85)

    def bar(self, x, y, total_width, fraction):
        self.axis.barh(y, total_width, left=x, height=2.0, color=PALE, linewidth=0)
        self.axis.barh(y, total_width * fraction, left=x, height=2.0, color=RED, linewidth=0)

    def save(self, directory: Path, name: str) -> None:
        from matplotlib import pyplot as plt

        self.figure.savefig(directory / f"{name}.png", dpi=300, facecolor=WHITE)
        plt.close(self.figure)


def _atlas(directory: Path, skills: list[dict]) -> FigureDescription:
    roster = {skill["id"]: skill for skill in skills}
    if roster.keys() != SKILL_COPY.keys():
        raise ValueError("refresh the skill atlas labels for the changed catalog roster")
    by_pack = {
        pack: [slug for slug in SKILL_COPY if roster[slug]["pack"] == pack] for pack in PACK_LABELS
    }
    if len(by_pack["core"]) > 18 or any(
        len(group) > 3 for pack, group in by_pack.items() if pack != "core"
    ):
        raise ValueError("refresh the skill atlas layout for the changed pack sizes")
    plate = Plate(
        "Skill atlas",
        f"{len(skills)} skills and their outputs",
        "Core methods cover learning, modeling, and research. Optional packs extend specific tasks.",
        height=7.25,
    )
    plate.vertical(66, 74.5, 10.0)
    core = by_pack["core"]
    plate.text(3.5, 74.1, f"CORE  /  {len(core)} SKILLS", size=11.8, weight="bold", color=RED)
    plate.rule(3.5, 63.5, 70.3, color=RED, width=0.8)
    rows_per_column = math.ceil(len(core) / 2)
    row_step = min(7.45, 54 / max(1, rows_per_column - 1))
    for index, slug in enumerate(core):
        column, row = divmod(index, rows_per_column)
        x, y = (3.5, 34.7)[column], 67.2 - row_step * row
        _atlas_row(plate, x, y, slug)
        if row + 1 < rows_per_column and index + 1 < len(core):
            plate.rule(x, x + 28.7, y - row_step + 1.2, width=0.45)

    for pack, y in (("applications", 74.1), ("research-audit", 51.8), ("cogsec-evidence", 29.5)):
        x = 68.5
        label = PACK_LABELS[pack]
        group = by_pack[pack]
        plate.text(x, y, f"{label.upper()}  /  {len(group)}", size=11.3, weight="bold", color=RED)
        plate.rule(x, 96.5, y - 3.8, color=RED, width=0.8)
        for row, slug in enumerate(group):
            _atlas_row(plate, x, y - 6.5 - 4.9 * row, slug)
    plate.rule(3.5, 96.5, 7.5)
    plate.text(
        3.5,
        5.3,
        "Each row names a skill and a representative output. Full identifiers appear in the catalog.",
        size=9.5,
        color=GRAY,
    )
    plate.save(directory, "question-to-workflow")
    descriptions = []
    for pack, label in PACK_LABELS.items():
        group = by_pack[pack]
        members = " ".join(
            f"{roster[slug]['title']} ({slug}) yields a result such as “{SKILL_COPY[slug][1]}”."
            for slug in group
        )
        descriptions.append(f"{label} contains {len(group)} skills. {members}")
    return {
        "alt_text": f"An atlas lists all {len(skills)} skills across four packs, each with an example output.",
        "long_description": " ".join(descriptions),
    }


def _atlas_row(plate: Plate, x: float, y: float, slug: str) -> None:
    label, output = SKILL_COPY[slug]
    plate.text(x, y, label, size=11.4, weight="bold")
    plate.text(x, y - 2.58, output, size=9.4, color=GRAY)


def _recorded_run(profiles: dict, route: str, run: str) -> dict:
    profile = profiles[route]
    records = {item["id"]: item for item in profile["runs"]}
    if run not in records or records[run]["status"] != "pass":
        raise ValueError(f"{route} requires a passing bound run {run}")
    return records[run]


def _workflow_node(
    plate: Plate,
    x: float,
    y: float,
    role: str,
    title: str,
    detail: str,
    *,
    prerequisite: bool = False,
) -> None:
    if prerequisite:
        plate.axis.annotate(
            "",
            xy=(x + 0.8, y + 1.0),
            xytext=(x + 0.8, y + 5.0),
            arrowprops={"arrowstyle": "-|>", "color": RED, "lw": 1.35, "mutation_scale": 11},
        )
    plate.text(x, y, role.upper(), size=9.7, weight="bold", color=RED)
    plate.text(x, y - 3.25, title, size=13, weight="bold")
    plate.text(x, y - 7, detail, size=10.1, color=GRAY, linespacing=1.3)


def _workflows(directory: Path, skills: list[dict], profiles: dict) -> FigureDescription:
    edges = set(prerequisite_edges(skills))
    parser, comparison = "aii-validate-gnn", "aii-compare-inference"
    trace, replay, audit = (
        "aii-trace-research-claim",
        "aii-reproduce-artifact",
        "aii-audit-field-transfer",
    )
    if not {(comparison, parser), (replay, trace), (audit, replay)} <= edges:
        raise ValueError("reconcile the two workflow chains with the declared prerequisites")
    parser_check = _recorded_run(profiles, GNN_ROUTE, GNN_RUN)
    comparison_check = _recorded_run(
        profiles, "gnn-native-transition-axes", "gnn-transition-axis-parity"
    )
    audit_check = _recorded_run(profiles, "fieldshifter-public-matrix", "field-aggregate")
    parser_metrics = parser_check["metrics"]
    comparison_metrics = comparison_check["metrics"]
    audit_metrics = audit_check["metrics"]
    error = comparison_metrics["backend_max_abs_error"]
    swap_error = min(
        comparison_metrics["pymdp_swapped_max_abs_error"],
        comparison_metrics["rxinfer_swapped_max_abs_error"],
    )
    swap_bound = math.floor(swap_error * 10_000) / 10_000
    correlation = audit_metrics["dissertation_grant_words_pearson_r"]

    plate = Plate(
        "Composing skills",
        "How prerequisites shape a workflow",
        "Two declared dependency paths connect preparation to checks with different outputs.",
    )
    plate.vertical(50, 73.5, 15)
    plate.text(3.5, 73.3, "MODEL INTEROPERABILITY", size=12.6, weight="bold")
    plate.text(53, 73.3, "RESEARCH AUDIT", size=12.6, weight="bold")
    plate.rule(3.5, 47, 69.9, color=RED, width=1.1)
    plate.rule(53, 96.5, 69.9, color=RED, width=1.1)

    _workflow_node(
        plate,
        3.5,
        66.7,
        "Required skill",
        SKILL_COPY[parser][0],
        f"Check a discrete specification with a strict parser.\nRecorded fixture has {parser_metrics['variables']} variables and {parser_metrics['connections']} connections.",
    )
    _workflow_node(
        plate,
        3.5,
        49.2,
        "Selected skill",
        SKILL_COPY[comparison][0],
        "Align tensor axes and observations, then compare\nPyMDP and RxInfer with an analytic posterior.",
        prerequisite=True,
    )
    _workflow_node(
        plate,
        3.5,
        31.7,
        "Recorded comparison",
        f"{error:.1e} maximum backend difference",
        f"The action-axis swap yields at least {swap_bound:.4f} maximum\nerror against the expected trajectory in each backend.",
    )

    _workflow_node(
        plate,
        53,
        66.7,
        "Required skill",
        SKILL_COPY[trace][0],
        "Identify a claim, its source and its scope.",
    )
    _workflow_node(
        plate,
        53,
        49.2,
        "Required skill",
        SKILL_COPY[replay][0],
        "Recover the fixture and verify its identity.",
        prerequisite=True,
    )
    _workflow_node(
        plate,
        53,
        31.7,
        "Selected skill",
        SKILL_COPY[audit][0],
        f"The deposit contains {audit_metrics['unique_pairs']:,} ordered pairs, including\n{audit_metrics['diagonal_pairs']} diagonal pairs. Recomputed Pearson r = {correlation:.4f}.",
        prerequisite=True,
    )

    plate.rule(3.5, 96.5, 12)
    plate.text(
        3.5,
        9.1,
        "Arrows connect declared prerequisites to the skills that use them. Each result has its own pinned fixture.",
        size=9.2,
        color=GRAY,
    )
    plate.save(directory, "portable-skill")
    return {
        "alt_text": (
            "Two workflows show how skills support model validation, backend comparison, claim tracing, "
            "artifact reproduction, and field-transfer audit."
        ),
        "long_description": (
            f"Model interoperability. The {comparison} skill requires {parser}. "
            f"The parser receipt {parser_check['id']} records {parser_check['observed']} "
            f"At the separately pinned revision {comparison_check['revision']}, receipt "
            f"{comparison_check['id']} reports {comparison_check['observed']} "
            f"The maximum backend difference is {error:.8g}. Against the expected trajectory, "
            f"the action-axis swap produces a maximum error of at least {swap_bound:.4f} in each backend."
            f" Research audit. The {audit} skill requires {replay}, which requires {trace}. "
            f"The {audit_check['id']} receipt for the public deposit {audit_metrics['doi']} records "
            f"{audit_check['observed']} Each receipt applies to its own source and fixture."
        ),
    }


def _evidence(
    directory: Path, skills: list[dict], profiles: dict, runs: list[dict]
) -> FigureDescription:
    seen = {run["skill_id"] for run in runs}
    status_counts = Counter(profile["qualification"] for profile in profiles.values())
    run_status = Counter(run["status"] for run in runs)
    counts = (
        ("Recorded checks", run_status["pass"], len(runs), "passed the recorded check"),
        ("Skill coverage", len(seen), len(skills), "have a retained receipt"),
        (
            "Route qualification",
            status_counts["pass"],
            len(profiles),
            "have a passing status",
        ),
    )
    plate = Plate(
        "Evidence scope",
        "Evidence attaches to specific routes",
        "A check, a skill, and a task route are different units in the catalog.",
    )

    plate.text(3.5, 73.8, "CATALOG AND LEDGER", size=11.6, weight="bold")
    for index, (label, numerator, denominator, interpretation) in enumerate(counts):
        y = 67.3 - 8.5 * index
        plate.text(3.5, y + 1.1, label, size=12.1, weight="bold")
        plate.bar(31, y, 31, numerator / denominator)
        plate.text(
            65.2, y + 1.15, f"{numerator} of {denominator}", size=12.4, weight="bold", color=RED
        )
        plate.text(78.6, y + 0.7, interpretation, size=9.65, color=GRAY)
    plate.text(
        3.5,
        44.6,
        f"Route statuses · {status_counts['pass']} pass · {status_counts['reference']} reference · "
        f"{status_counts['fail']} fail · {status_counts['unavailable']} unavailable",
        size=10.3,
        color=GRAY,
    )

    offline = profiles["ailm-offline-g2p"]
    connected = profiles["ailm-connected-trace"]
    skill_id = "aii-inspect-language-trace"
    if offline["skills"] != [skill_id] or connected["skills"] != offline["skills"]:
        raise ValueError("update the evidence contrast for the new language-trace route bindings")
    example = _recorded_run(profiles, "ailm-offline-g2p", "ailm-public-quickstart")
    positions = example["metrics"]["live_positions"]
    word = example["metrics"]["word"]
    connected_runs = connected["runs"]
    plate.rule(3.5, 96.5, 39.3)
    plate.text(3.5, 35.6, "ONE LANGUAGE-TRACE SKILL, TWO ROUTES", size=11.3, weight="bold")

    plate.vertical(50, 31, 11.5)
    plate.text(3.5, 29.4, "Offline phoneme prediction", size=13.4, weight="bold")
    plate.text(
        3.5,
        25.1,
        f"Local runtime · {offline['qualification'].title()} qualification",
        size=10.6,
        color=RED,
    )
    plate.text(
        3.5,
        20.6,
        f"The recorded CPU run produced predictions\nat all {positions} positions in “{word}”.",
        size=10.75,
        color=GRAY,
        linespacing=1.25,
    )
    plate.text(53, 29.4, "Connected language trace", size=13.4, weight="bold")
    qualifier = connected["qualification"]
    plate.text(
        53, 25.1, f"Connected runtime · {qualifier.title()} qualification", size=10.6, color=GRAY
    )
    connection_detail = (
        f"{len(connected_runs)} retained records link to this profile."
        if connected_runs
        else "This route specifies a trace procedure.\nIts profile has no retained receipt."
    )
    plate.text(53, 20.6, connection_detail, size=10.75, color=GRAY, linespacing=1.25)

    plate.rule(3.5, 96.5, 9)
    plate.text(
        3.5,
        6.3,
        "A passing receipt covers its recorded revision, fixture, command, and runtime.",
        size=10,
        color=GRAY,
    )
    plate.save(directory, "run-to-claim")
    unit_summary = " ".join(
        f"{label}. {numerator} of {denominator} {interpretation}."
        for label, numerator, denominator, interpretation in counts
    )
    return {
        "alt_text": (
            "Three denominators summarize coverage. Two language-trace routes have separate evidence."
        ),
        "long_description": (
            f"{unit_summary} Of the task routes, {status_counts['pass']} have a passing "
            f"qualification, {status_counts['reference']} are references, {status_counts['fail']} "
            f"are failed, and {status_counts['unavailable']} are unavailable. "
            f"The shared skill is {skill_id}. The {offline['route_id']} profile links "
            f"receipt {example['id']} for revision {example['revision']}, fixture SHA-256 "
            f"{example['fixture_sha256']}. The fixed CPU run produced top phonemes at all "
            f"{positions} letter positions in {word}. The {connected['route_id']} profile "
            f"has a {qualifier} qualification and {len(connected_runs)} linked receipts. "
            "Each qualifying result applies to its own recorded execution scope."
        ),
    }


def draw_graphical_abstracts(
    directory: Path,
    *,
    skills: list[dict],
    profiles: list[dict],
    runs: list[dict],
) -> dict[str, FigureDescription]:
    by_route = {profile["route_id"]: profile for profile in profiles}
    return {
        "question-to-workflow": _atlas(directory, skills),
        "portable-skill": _workflows(directory, skills, by_route),
        "run-to-claim": _evidence(directory, skills, by_route, runs),
    }
