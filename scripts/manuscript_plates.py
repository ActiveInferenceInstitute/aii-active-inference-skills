"""Render the catalog atlas, workflow handoffs, and scope-of-evidence plates."""

from __future__ import annotations

import math
from collections import Counter
from pathlib import Path
from typing import TypedDict

from manuscript_skill_inventory import pack_groups
from visual_theme import BLACK, GRAY, PALE, RED, RULE, WHITE

PLATES = {
    "00a_workflow.md": "question-to-workflow",
    "00b_package.md": "portable-skill",
    "00c_evidence.md": "run-to-claim",
}
GNN_ROUTE = "gnn-strict-parser"
GNN_RUN = "gnn-strict-validation"
WORKFLOW_LABELS = {
    "aii-validate-gnn": "Validate a GNN model",
    "aii-compare-inference": "Compare inference results",
    "aii-trace-research-claim": "Trace a research claim",
    "aii-reproduce-artifact": "Reproduce an artifact",
    "aii-audit-field-transfer": "Audit field-transfer evidence",
}

# Short captions for representative tasks. The atlas checks each ID against its pack.
ATLAS_EXAMPLES = {
    "core": ("aii-validate-gnn", "Validate a GNN model", "Parser and type diagnostics"),
    "applications": (
        "aii-audit-game-decisions",
        "Audit game decisions",
        "Legal policies and terminal replay",
    ),
    "research-audit": (
        "aii-audit-field-transfer",
        "Audit field-transfer evidence",
        "Matrix digest and recomputed statistic",
    ),
    "cogsec-evidence": (
        "aii-cogsec-citation-integrity",
        "Audit citation integrity",
        "Assertion-level support verdicts",
    ),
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
        self.text(3.5, 96, kicker.upper(), size=12, weight="bold", color=RED)
        self.text(3.5, 90, title, size=24, weight="bold")
        self.text(3.5, 82, premise, size=11.4, color=GRAY)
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
    groups = pack_groups(skills)
    cards = [(label, rows, ATLAS_EXAMPLES.get(key)) for key, label, rows in groups[:4]]
    omitted = groups[3:] if len(groups) > 4 else []
    if omitted:
        cards[3] = ("Additional packs", [row for _, _, rows in omitted for row in rows], None)

    plate = Plate(
        "Skill atlas",
        f"{len(skills)} skills across {len(groups)} packs",
        "Pack sizes, declared prerequisites, and sample outputs help readers choose a starting point.",
        height=7.25,
    )
    plate.vertical(50, 72.5, 11.5)
    plate.rule(3.5, 96.5, 41.2)
    descriptions = []
    for index, (label, rows, example) in enumerate(cards):
        row, column = divmod(index, 2)
        x, y = (3.5, 53.0)[column], (72.5, 37)[row]
        count = len(rows)
        needs_prerequisites = sum(bool(skill["prerequisites"]) for skill in rows)
        prerequisite_summary = f"{needs_prerequisites} with declared prerequisites"
        heading = label.upper()
        if len(heading) > 23:
            heading = heading[:22].rstrip() + "…"
        plate.text(x, y, heading, size=11.2, weight="bold", color=RED)
        plate.text(
            x, y - 4.2, f"{count} {'skill' if count == 1 else 'skills'}", size=21, weight="bold"
        )
        plate.text(x, y - 10.6, prerequisite_summary, size=10.5, color=GRAY)
        plate.bar(x, y - 15.3, 40, count / len(skills))
        description = f"{label} contains {count} skills, {prerequisite_summary}."
        if example and any(skill["id"] == example[0] for skill in rows):
            _, task, output = example
            plate.text(x, y - 19.0, task, size=13.1, weight="bold")
            plate.text(x, y - 23.8, f"Output: {output}", size=11, color=GRAY)
            description += f" Example task: {task}. Output: {output}."
        elif omitted and index == 3:
            plate.text(x, y - 19.0, f"{len(omitted)} packs in this group", size=12.1, weight="bold")
            description += (
                " Includes "
                + ", ".join(f"{name} ({len(members)})" for _, name, members in omitted)
                + "."
            )
        descriptions.append(description)
    plate.rule(3.5, 96.5, 7.5)
    plate.text(
        3.5,
        5.3,
        "Bars show each pack’s share of the catalog. The structured inventory lists every skill and output.",
        size=9.5,
        color=GRAY,
    )
    plate.save(directory, "question-to-workflow")
    return {
        "alt_text": (
            f"An atlas summarizes {len(skills)} skills across {len(groups)} packs "
            "with skill counts, prerequisite counts, and example outputs."
        ),
        "long_description": " ".join(descriptions),
    }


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
    plate.text(x, y, role.upper(), size=10.6, weight="bold", color=RED)
    plate.text(x, y - 3.65, title, size=13.6, weight="bold")
    plate.text(x, y - 7.7, detail, size=10.3, color=BLACK, linespacing=1.3)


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
        "Each skill prepares an artifact that the next step can inspect.",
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
        "Model → parser diagnostics",
        WORKFLOW_LABELS[parser],
        f"Check a discrete specification with a strict parser.\nRecorded fixture has {parser_metrics['variables']} variables and {parser_metrics['connections']} connections.",
    )
    _workflow_node(
        plate,
        3.5,
        49.2,
        "Aligned tape → posterior trace",
        WORKFLOW_LABELS[comparison],
        "Align tensor axes and observations, then compare\nPyMDP and RxInfer with an analytic posterior.",
        prerequisite=True,
    )
    _workflow_node(
        plate,
        3.5,
        31.7,
        "Comparison → checked tolerance",
        f"{error:.1e} maximum backend difference",
        f"The action-axis swap yields at least {swap_bound:.4f} maximum\nerror against the expected trajectory in each backend.",
    )

    _workflow_node(
        plate,
        53,
        66.7,
        "Claim → evidence scope",
        WORKFLOW_LABELS[trace],
        "Identify a claim, its source and its scope.",
    )
    _workflow_node(
        plate,
        53,
        49.2,
        "Reference → verified fixture",
        WORKFLOW_LABELS[replay],
        "Recover the fixture and verify its identity.",
        prerequisite=True,
    )
    _workflow_node(
        plate,
        53,
        31.7,
        "Matrix → checked aggregate",
        WORKFLOW_LABELS[audit],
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

    plate.text(3.5, 73.8, "CATALOG AND LEDGER", size=12, weight="bold")
    for index, (label, numerator, denominator, interpretation) in enumerate(counts):
        y = 67.3 - 7.2 * index
        plate.text(3.5, y + 1.1, label, size=12.1, weight="bold")
        plate.bar(31, y, 31, numerator / denominator)
        plate.text(
            65.2, y + 1.15, f"{numerator} of {denominator}", size=12.4, weight="bold", color=RED
        )
        plate.text(78.6, y + 0.7, interpretation, size=9.65, color=GRAY)
    plate.text(
        3.5,
        48,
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
    plate.rule(3.5, 96.5, 44.8)
    plate.text(3.5, 42.8, "ONE LANGUAGE-TRACE SKILL, TWO ROUTES", size=11.3, weight="bold")

    plate.vertical(50, 38, 23.5)
    plate.text(3.5, 37.9, "Offline phoneme prediction", size=13.1, weight="bold")
    plate.text(
        3.5,
        33.3,
        f"Local runtime · {offline['qualification'].title()} qualification",
        size=10.6,
        color=RED,
    )
    plate.text(
        3.5,
        29,
        f"Recorded CPU predictions at all {positions}\npositions in “{word}”.",
        size=10.75,
        color=GRAY,
        linespacing=1.25,
    )
    plate.text(53, 37.9, "Connected language trace", size=13.1, weight="bold")
    qualifier = connected["qualification"]
    plate.text(
        53, 33.3, f"Connected runtime · {qualifier.title()} qualification", size=10.6, color=GRAY
    )
    connection_detail = (
        f"{len(connected_runs)} retained records link to this profile."
        if connected_runs
        else "This route specifies a trace procedure.\nIts profile has no retained receipt."
    )
    plate.text(53, 29, connection_detail, size=10.75, color=GRAY, linespacing=1.25)

    plate.rule(3.5, 96.5, 20.2)
    plate.text(3.5, 17.5, "HOMEWARD EXERCISE · REFERENCE PROFILE", size=11.3, weight="bold")
    plate.text(
        3.5, 12.6, "Changed cue probability → surprisal comparison → figure", size=11.9, color=RED
    )
    plate.text(
        3.5,
        7.8,
        "The separate location derivation and citation-only guide stay unflagged.",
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
            "Three denominators summarize coverage. Two language-trace routes have separate "
            "evidence. The Homeward example traces a change through two dependent records."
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
            "Each qualifying result applies to its own recorded execution scope. "
            "In the illustrative Homeward reference route, a changed cue probability flags "
            "its own record, the surprisal comparison and the figure. The separate location "
            "derivation and the citation-only guide stay unflagged."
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
