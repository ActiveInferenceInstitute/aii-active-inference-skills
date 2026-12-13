"""Draw distinct task, prerequisite, and evidence plates from admitted records."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import TypedDict

from worked_visuals import INK, OCHRE, PAPER, SLATE, TEAL, LessonFigures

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


def draw_graphical_abstracts(
    directory: Path,
    *,
    route: dict,
    run: dict,
    skills: list[dict],
    learning_run: dict,
    lessons: LessonFigures,
) -> dict[str, FigureDescription]:
    # Import the plotting toolkit only when rendering.
    from matplotlib import pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    def start(kicker: str, title: str):
        figure, axis = plt.subplots(figsize=(8.7, 6.6), facecolor=PAPER)
        figure.subplots_adjust(left=0, right=1, top=1, bottom=0)
        axis.set(xlim=(0, 100), ylim=(0, 100))
        axis.set_axis_off()
        axis.text(7, 92, kicker.upper(), color=TEAL, fontsize=12, fontweight="bold")
        axis.text(7, 82.5, title, color=INK, fontsize=22, fontweight="bold")
        axis.plot((7, 93), (78, 78), color="#C6D4CC", linewidth=1.15)
        return figure, axis

    def card(axis, x, y, w, h, label, body, *, accent=TEAL, body_size=13, fill="white"):
        axis.add_patch(
            FancyBboxPatch(
                (x, y),
                w,
                h,
                boxstyle="round,pad=0.4,rounding_size=1.2",
                facecolor=fill,
                edgecolor="#C6D4CC",
                linewidth=0.9,
            )
        )
        axis.text(
            x + 2.6,
            y + h - 3.4,
            label.upper(),
            va="top",
            color=accent,
            fontsize=10.3,
            fontweight="bold",
        )
        axis.text(
            x + 2.6, y + h - 9, body, va="top", color=INK, fontsize=body_size, linespacing=1.25
        )

    def arrow(axis, start_point, end_point, *, ink=TEAL):
        axis.add_patch(
            FancyArrowPatch(
                start_point,
                end_point,
                arrowstyle="-|>",
                color=ink,
                mutation_scale=15,
                linewidth=1.9,
            )
        )

    def save(figure, name):
        figure.savefig(directory / f"{name}.png", dpi=240, facecolor=PAPER)
        plt.close(figure)

    route_id = route["id"]
    skill_id = run["skill_id"]
    variables = run["metrics"]["variables"]
    connections = run["metrics"]["connections"]
    outcome = f"{variables} variables and {connections} connections"

    figure, axis = start("A model validation workflow", "Turn a question into a check")
    card(axis, 7, 47, 36, 24, "Question", "Which workflow checks\nthis discrete GNN model?")
    card(axis, 57, 47, 36, 24, "Route", f"{route_id}\nLocal parser profile")
    card(axis, 57, 14, 36, 24, "Skill", f"{skill_id}\nOpen the parser reference")
    card(
        axis,
        7,
        14,
        36,
        24,
        "Recorded check",
        f"{variables} variables\n{connections} connections",
        accent=OCHRE,
        fill="#F7EDE0",
    )
    arrow(axis, (45, 59), (55, 59))
    arrow(axis, (75, 45.5), (75, 39.5))
    arrow(axis, (55, 26), (45, 26))
    axis.text(
        7,
        6,
        f"Strict parser at {run['revision'][:12]} · scoped to the recorded fixture.",
        color=SLATE,
        fontsize=10.5,
    )
    save(figure, "question-to-workflow")

    figure, axis = start("Portable skills and their prerequisites", "How the four packs connect")
    edges = prerequisite_edges(skills)
    skill_packs = {skill["id"]: skill["pack"] for skill in skills}
    pack_counts = Counter(skill_packs.values())
    edge_counts = Counter(
        (skill_packs[source], skill_packs[required]) for source, required in edges
    )
    node_centers = {
        "applications": (22, 57),
        "research-audit": (22, 26),
        "core": (56, 44),
        "cogsec-evidence": (82, 65),
    }
    node_width = {"applications": 29, "research-audit": 29, "core": 26, "cogsec-evidence": 23}
    for (source, prerequisite), count in sorted(edge_counts.items()):
        if source == prerequisite:
            continue
        sx, sy = node_centers[source]
        tx, ty = node_centers[prerequisite]
        width = node_width[source] / 2
        target_width = node_width[prerequisite] / 2
        sign = 1 if tx > sx else -1
        start_point, end_point = (sx + sign * width, sy), (tx - sign * target_width, ty)
        arrow(axis, start_point, end_point)
        axis.text(
            (start_point[0] + end_point[0]) / 2,
            (sy + ty) / 2 + 2,
            str(count),
            color=TEAL,
            fontsize=12,
            weight="bold",
            ha="center",
            bbox={"facecolor": PAPER, "edgecolor": "none", "pad": 1.5},
        )
    for pack, label in PACK_LABELS.items():
        x, y = node_centers[pack]
        w = node_width[pack]
        card(
            axis,
            x - w / 2,
            y - 10,
            w,
            20,
            label,
            f"{pack_counts[pack]} skills\n{edge_counts[pack, pack]} internal links",
            accent=OCHRE if pack == "core" else TEAL,
            body_size=11.3,
            fill="#F7EDE0" if pack == "core" else "white",
        )
    axis.text(
        7,
        8,
        "Arrows point to the prerequisite pack. Counts are declared skill links.",
        color=SLATE,
        fontsize=10.5,
    )
    save(figure, "portable-skill")

    figure, axis = start(
        "Evidence lineage · Gaussian and categorical perception", "Trace a claim to its fixture"
    )
    axis.plot([11, 11], [27, 65], color="#B9CBC4", lw=2.5)
    gaussian_values = [row["mean"] for row in lessons.gaussian]
    categorical_values = [row["posterior"] for row in lessons.categorical]
    gaussian_line = " → ".join(f"{mean:g}" for mean in gaussian_values)
    categorical_line = " → ".join(
        "(" + ", ".join(f"{probability:.4f}" for probability in posterior) + ")"
        for posterior in categorical_values
    )
    lineages = (
        (
            66,
            "Pinned source and fixture",
            f"START revision {learning_run['revision'][:12]}  ·  SHA-256 {learning_run['fixture_sha256'][:12]}",
        ),
        (
            48,
            "Recorded check",
            "Alternate Gaussian precision and two observations from a held-out sensor",
        ),
        (
            30,
            "Retained observation",
            f"Gaussian means {gaussian_line}\nCategorical posteriors {categorical_line}",
        ),
    )
    for y, label, detail in lineages:
        axis.scatter([11], [y], s=113, color=TEAL, edgecolor=PAPER, linewidth=2, zorder=3)
        axis.text(16, y + 1.0, label.upper(), color=TEAL, fontsize=10.5, weight="bold")
        axis.text(16, y - 4, detail, color=INK, fontsize=12.1, va="top", linespacing=1.28)
    axis.axhspan(6, 16, xmin=0.075, xmax=0.93, color="#F7EDE0")
    axis.text(
        10,
        11,
        "Scope: agreement on these fixed exercises. Learning gains were not measured.",
        color=OCHRE,
        fontsize=10.7,
        weight="bold",
        va="center",
    )
    save(figure, "run-to-claim")

    full_edges = "; ".join(f"{source} requires {required}" for source, required in edges)
    full_packs = ", ".join(f"{label} ({pack_counts[pack]})" for pack, label in PACK_LABELS.items())
    return {
        "question-to-workflow": {
            "alt_text": "A GNN validation question leads to a route, skill, and recorded parser check.",
            "long_description": (
                f"The question asks which workflow checks a discrete GNN specification. Route "
                f"{route_id} selects skill {skill_id}. The documented local procedure uses "
                f"revision {run['revision']}. The retained result reports {outcome}."
            ),
        },
        "portable-skill": {
            "alt_text": "The four packs are shown with counts of internal and cross-pack prerequisites.",
            "long_description": (
                f"The {len(skills)} skills are grouped as {full_packs}. "
                f"The {len(edges)} declared links are {full_edges}. "
                "Exports include the packaged prerequisites."
            ),
        },
        "run-to-claim": {
            "alt_text": "The learning transfer receipt connects a pinned fixture to recorded perception results.",
            "long_description": (
                f"The START revision is {learning_run['revision']} for receipt {learning_run['id']}. "
                f"The fixture SHA-256 is {learning_run['fixture_sha256']}. Recorded command: "
                f"{learning_run['command']}. Expected result: {learning_run['expected']} "
                f"Observed result: {learning_run['observed']} "
                f"The recorded absolute tolerance is {lessons.tolerance:.0e}. "
                "The result applies to the fixed exercises. Human learning outcomes were not measured."
            ),
        },
    }
