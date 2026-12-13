"""Render manuscript figures and their accessible descriptions."""

from __future__ import annotations

import importlib
import json
from collections import Counter
from pathlib import Path

from manuscript_inputs import REPO_CATEGORIES, REPO_STATES, Manuscript, language_trace
from manuscript_plates import FigureDescription, draw_graphical_abstracts


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def draw_figures(manuscript: Manuscript, directory: Path) -> dict[str, FigureDescription]:
    matplotlib = importlib.import_module("matplotlib")
    matplotlib.use("Agg")
    plt = importlib.import_module("matplotlib.pyplot")
    directory.mkdir(parents=True)
    colors = {"active": "#0E685F", "archived": "#1F4774", "self": "#8C421B"}
    canvas = "#F6F8FC"
    ink = "#18263C"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "text.color": ink})

    def panel(title: str, subtitle: str, height: float):
        figure, axes = plt.subplots(figsize=(8.4, height), facecolor=canvas)
        axes.set_facecolor(canvas)
        figure.subplots_adjust(left=0.17, top=0.68, right=0.92, bottom=0.19)
        figure.text(0.035, 0.92, title, size=19, weight="bold", va="top")
        figure.text(0.035, 0.79, subtitle, size=10.5, va="top")
        axes.spines[["top", "right", "left", "bottom"]].set_visible(False)
        axes.tick_params(axis="both", length=0, labelcolor=ink)
        axes.set_axisbelow(True)
        axes.grid(axis="x", color="#CCD6E1", linewidth=0.65)
        return figure, axes

    def save(figure, filename: str) -> None:
        figure.savefig(directory / filename, dpi=240, facecolor=canvas)
        plt.close(figure)

    counts = Counter((record["category"], record["status"]) for record in manuscript.repositories)
    figure, axes = panel(
        "Public repository inventory",
        f"{len(manuscript.repositories)} entries by primary category and catalogue status",
        4.1,
    )
    axes.invert_yaxis()
    categories = [category.title() for category in REPO_CATEGORIES]
    left = [0] * len(categories)
    for state in REPO_STATES:
        widths = [counts[category, state] for category in REPO_CATEGORIES]
        bars = axes.barh(categories, widths, left=left, color=colors[state], label=state.title())
        for bar, width in zip(bars, widths, strict=True):
            if width:
                axes.text(
                    bar.get_x() + width / 2,
                    bar.get_y() + bar.get_height() / 2,
                    str(width),
                    ha="center",
                    va="center",
                    color="white",
                    size=10,
                    weight="bold",
                )
        left = [subtotal + width for subtotal, width in zip(left, widths, strict=True)]
    axes.legend(loc="upper center", bbox_to_anchor=(0.5, -0.19), ncols=3, frameon=False)
    axes.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    save(figure, "repository-coverage.png")

    word, phones, probabilities = language_trace(manuscript.runs)
    figure, axes = panel(
        f'Inference trace for "{word}"',
        "Highest-probability phone, by letter position, from the recorded CPU run",
        5.2,
    )
    figure.subplots_adjust(left=0.15, top=0.73, right=0.85, bottom=0.13)
    axes.invert_yaxis()
    axes.set_xlim(0, 1)
    axes.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0", "0.25", "0.50", "0.75", "1.00"])
    axes.set_xlabel("Top phone probability", labelpad=8)
    bars = axes.barh(
        [f"{index}  {letter}" for index, letter in enumerate(word.upper(), 1)],
        probabilities,
        color=colors["active"],
        height=0.60,
    )
    axes.bar_label(
        bars,
        labels=[
            f"{phone}  {value:.3f}" for phone, value in zip(phones, probabilities, strict=True)
        ],
        padding=7,
        color=ink,
        fontweight="bold",
    )
    save(figure, "language-trace.png")

    descriptions = draw_graphical_abstracts(
        directory,
        route=manuscript.gnn_route,
        run=manuscript.gnn_run,
        skills=manuscript.skills,
        learning_run=manuscript.learning_run,
        lessons=manuscript.lessons,
    )
    descriptions.update(
        {
            "repository-coverage": {
                "alt_text": "Stacked bars show repository entries by primary category and catalog status.",
                "long_description": ". ".join(
                    f"{category.title()}: "
                    + ", ".join(f"{counts[category, state]} {state}" for state in REPO_STATES)
                    for category in REPO_CATEGORIES
                )
                + ".",
            },
            "language-trace": {
                "alt_text": f"Horizontal bars show the highest-probability phone per position in {word}.",
                "long_description": f"For {word}: "
                + ", ".join(
                    f"position {index} {letter.upper()} yields {phone} at {probability:.3f}"
                    for index, (letter, phone, probability) in enumerate(
                        zip(word, phones, probabilities, strict=True), 1
                    )
                )
                + ".",
            },
        }
    )
    write_json(
        directory / "figure_registry.json",
        {
            "figures": [
                {"label": f"fig:{name}", "filename": f"{name}.png", **description}
                for name, description in descriptions.items()
            ],
        },
    )
    return descriptions
