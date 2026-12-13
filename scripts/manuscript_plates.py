"""Draw the three graphical abstracts from the admitted manuscript records."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import TypedDict

PLATES = {
    "00a_workflow.md": "question-to-workflow",
    "00b_package.md": "portable-skill",
    "00c_evidence.md": "run-to-claim",
}
GNN_ROUTE = "gnn-strict-parser"
GNN_RUN = "gnn-strict-validation"
INK = "#162E42"
TEAL = "#0B6155"
OCHRE = "#81461F"
SLATE = "#41586D"
PAPER = "#F1F5F3"


class FigureDescription(TypedDict):
    alt_text: str
    long_description: str


def draw_graphical_abstracts(
    directory: Path,
    *,
    route: dict,
    run: dict,
    skills: list[dict],
) -> dict[str, FigureDescription]:
    # These imports are needed for rendering only. The source checker is stdlib-only.
    from matplotlib import pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    def start(kicker: str, title: str):
        figure, axis = plt.subplots(figsize=(8.4, 7.3), facecolor=PAPER)
        figure.subplots_adjust(left=0, right=1, top=1, bottom=0)
        axis.set(xlim=(0, 100), ylim=(0, 100))
        axis.set_axis_off()
        axis.text(7, 93, kicker.upper(), color=TEAL, fontsize=12, fontweight="bold")
        axis.text(7, 85, title, color=INK, fontsize=23, fontweight="bold")
        axis.plot((7, 93), (81, 81), color="#C5D6CE", linewidth=1.2)
        return figure, axis

    def rectangle(axis, x, y, w, h, *, fill="white", border="#D0DED6"):
        axis.add_patch(
            FancyBboxPatch(
                (x, y),
                w,
                h,
                boxstyle="round,pad=0.38,rounding_size=1.3",
                facecolor=fill,
                edgecolor=border,
                linewidth=0.8,
            )
        )

    def card(axis, x, y, w, h, label, body, *, accent=TEAL, mono=False, body_size=14):
        rectangle(axis, x, y, w, h)
        axis.text(
            x + 3,
            y + h - 3.1,
            label.upper(),
            va="top",
            color=accent,
            fontsize=9.8,
            fontweight="bold",
        )
        axis.text(
            x + 3,
            y + h - 7.4,
            body,
            va="top",
            color=INK,
            fontsize=body_size,
            family="monospace" if mono else "sans-serif",
            linespacing=1.23,
        )

    def arrow(axis, start_point, end_point):
        axis.add_patch(
            FancyArrowPatch(
                start_point,
                end_point,
                arrowstyle="-|>",
                color=TEAL,
                mutation_scale=12,
                linewidth=1.5,
            )
        )

    def footer(axis, text):
        rectangle(axis, 7.5, 5, 85, 9, fill=INK, border=INK)
        axis.text(10.3, 9.5, text, color="white", fontsize=11, va="center", fontweight="bold")

    def save(figure, name):
        figure.savefig(directory / f"{name}.png", dpi=240, facecolor=PAPER)
        plt.close(figure)

    route_id = route["id"]
    skill_id = run["skill_id"]
    short_revision = run["revision"][:12]
    variables = run["metrics"]["variables"]
    connections = run["metrics"]["connections"]
    outcome = f"{variables} variables and {connections} connections"

    figure, axis = start(
        "Task routing · Generalized Notation Notation", "Validate a discrete model"
    )
    card(axis, 9, 61, 81, 15, "Question", "Which workflow checks this GNN specification?")
    card(axis, 9, 44, 81, 14, "Catalog route", route_id, mono=True)
    card(axis, 9, 27, 81, 14, "Portable skill", skill_id, mono=True)
    card(
        axis,
        9,
        10,
        81,
        14,
        "Pinned procedure",
        f"Strict parser at {short_revision}  ·  {outcome}",
        accent=OCHRE,
        body_size=12,
    )
    for top in (61, 44, 27):
        arrow(axis, (50, top - 0.35), (50, top - 2.95))
    save(figure, "question-to-workflow")

    figure, axis = start(
        "Authoring and distribution · Agent Skills", "One source, three install layouts"
    )
    card(axis, 8, 41, 24, 34, "Author", "Workflow\nReferences\nSource pins", body_size=13)
    card(axis, 38, 41, 24, 34, "Build", "SKILL.md\nReferences\nLicenses", body_size=13)
    card(
        axis,
        68,
        41,
        24,
        34,
        "Export",
        "Codex\nClaude Code\nPlain skills",
        accent=OCHRE,
        body_size=13,
    )
    arrow(axis, (33, 58), (37, 58))
    arrow(axis, (63, 58), (67, 58))
    pack_counts = Counter(skill["pack"] for skill in skills)
    friendly_packs = {
        "core": "Core",
        "applications": "Applications",
        "research-audit": "Research audit",
        "cogsec-evidence": "CogSec evidence",
    }
    packs = []
    for index, (pack, label) in enumerate(friendly_packs.items()):
        count = pack_counts[pack]
        packs.append(f"{label} ({count})")
        card(axis, 8 + (index % 2) * 43.5, 28 - (index // 2) * 11, 40.5, 8, label, "", body_size=10)
        axis.text(
            45 + (index % 2) * 43.5,
            32 - (index // 2) * 11,
            str(count),
            va="center",
            ha="right",
            fontsize=15,
            fontweight="bold",
            color=INK,
        )
    footer(axis, f"{len(skills)} skills across {len(pack_counts)} packs")
    save(figure, "portable-skill")

    figure, axis = start(
        "Recorded observation · GNN strict validation", "Evidence travels with the claim"
    )
    card(axis, 8, 59, 40, 17, "Source revision", short_revision, mono=True)
    card(axis, 52, 59, 40, 17, "Fixture SHA-256 prefix", run["fixture_sha256"][:12], mono=True)
    card(axis, 8, 40, 84, 16, "Command", "gnn validate <fixture> --strict", mono=True)
    card(axis, 8, 20, 40, 17, "Expected", "Valid discrete model\nand zero exit", body_size=12)
    card(
        axis,
        52,
        20,
        40,
        17,
        "Observed",
        f"Valid model: {variables} variables\nand {connections} connections",
        accent=OCHRE,
        body_size=12,
    )
    footer(axis, "Scope: the recorded specification, parser, and fixture.")
    save(figure, "run-to-claim")

    return {
        "question-to-workflow": {
            "alt_text": "Four steps connect a GNN validation question to the recorded parser result.",
            "long_description": (
                f"The question asks which workflow checks a discrete GNN specification. Route "
                f"{route_id} selects skill {skill_id}. The documented local procedure uses "
                f"revision {run['revision']}. The retained result reports {outcome}."
            ),
        },
        "portable-skill": {
            "alt_text": "Authored workflows and references become skills in three export layouts.",
            "long_description": (
                f"The authored workflows, references, and source pins become an entry point with "
                f"linked references and applicable licenses. Codex, Claude Code, and plain skills "
                f"are export targets. The {len(skills)} skills are grouped as {', '.join(packs)}."
            ),
        },
        "run-to-claim": {
            "alt_text": "The strict GNN check links an exact source and fixture to expected and observed results.",
            "long_description": (
                f"The source revision is {run['revision']} and the fixture SHA-256 is "
                f"{run['fixture_sha256']}. Recorded command: {run['command']}. "
                f"Expected result: {run['expected']} Observed result: {run['observed']} "
                "The claim applies to this recorded specification, parser, and fixture."
            ),
        },
    }
