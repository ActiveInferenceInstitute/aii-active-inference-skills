#!/usr/bin/env python3
"""Read retained lesson results and draw the downloadable guide figures."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "evidence" / "learning-v02" / "fixtures.json"
OBSERVATIONS = FIXTURE.with_name("observed.json")
GUIDE_ASSETS = ROOT / "docs" / "guides" / "assets"
INK = "#162E42"
TEAL = "#086655"
OCHRE = "#8C421B"
SLATE = "#41586D"
PAPER = "#FAF8F3"


@dataclass(frozen=True)
class LessonFigures:
    prior_mean: float
    observation: float
    gaussian: tuple[dict, ...]
    categorical: tuple[dict, ...]
    policy: tuple[dict, ...]
    policy_costs: tuple[float, ...]
    tolerance: float


def load_lessons(fixture: bytes, observations: bytes) -> LessonFigures:
    """Match the recorded values to fixture expectations without rerunning an experiment."""
    expected = json.loads(fixture)
    retained = json.loads(observations)
    if retained.get("schema") != "aii-learning-exercise-observation/v1":
        raise ValueError("unsupported retained lesson observation schema")
    tolerance = retained["absolute_tolerance"]
    if not math.isfinite(tolerance) or not 0 < tolerance <= 1e-9:
        raise ValueError("invalid retained lesson tolerance")

    def match(actual: float, target: float) -> None:
        if not math.isclose(actual, target, abs_tol=tolerance, rel_tol=0):
            raise ValueError("retained lesson value differs from the fixture expectation")

    gaussian, categorical = expected["gaussian"], expected["categorical"]
    for row, precision, mean, variance in zip(
        retained["gaussian"],
        gaussian["sensory_precisions"],
        gaussian["expected_means"],
        gaussian["expected_variances"],
        strict=True,
    ):
        match(row["precision"], precision)
        match(row["mean"], mean)
        match(row["standard_deviation"], math.sqrt(variance))

    for index, (row, evidence, posterior) in enumerate(
        zip(
            retained["categorical"],
            categorical["expected_evidence"],
            categorical["expected_posteriors"],
            strict=True,
        )
    ):
        if row["observation"] != index:
            raise ValueError("retained categorical observations are out of order")
        match(row["evidence"], evidence)
        for probability, expected_probability in zip(row["posterior"], posterior, strict=True):
            match(probability, expected_probability)

    policy = expected["policy"]
    if tuple(row["preferred"] for row in retained["policy"]["comparisons"]) != tuple(
        policy["expected_preferred_policies"]
    ):
        raise ValueError("retained preferred policies differ from the fixture expectation")
    for row, precision, probability in zip(
        retained["policy"]["precision_sweep"],
        policy["policy_precisions"],
        policy["expected_preferred_policy_probabilities"],
        strict=True,
    ):
        match(row["policy_precision"], precision)
        match(row["probabilities"][0], probability)
        match(row["probabilities"][1], 1 - probability)

    return LessonFigures(
        prior_mean=gaussian["prior_mean"],
        observation=gaussian["observation"],
        gaussian=tuple(retained["gaussian"]),
        categorical=tuple(retained["categorical"]),
        policy=tuple(retained["policy"]["precision_sweep"]),
        policy_costs=tuple(policy["precision_exercise_costs"]),
        tolerance=tolerance,
    )


def draw_guide_figures(lessons: LessonFigures, target: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    def panel(title: str, subtitle: str):
        fig, ax = plt.subplots(figsize=(8.6, 3.3), facecolor=PAPER)
        fig.subplots_adjust(left=0.16, right=0.94, bottom=0.23, top=0.72)
        fig.text(0.055, 0.91, title, weight="bold", size=19, color=INK)
        fig.text(0.055, 0.81, subtitle, size=11, color=SLATE)
        ax.set_facecolor(PAPER)
        ax.spines[["bottom", "top", "left", "right"]].set_visible(False)
        ax.set_axisbelow(True)
        ax.tick_params(axis="both", color=SLATE, labelcolor=INK, length=0)
        return fig, ax

    def save(fig, name: str) -> None:
        target.mkdir(parents=True, exist_ok=True)
        fig.savefig(target / f"{name}.png", dpi=180, facecolor=PAPER)
        plt.close(fig)

    fig, ax = panel("Gaussian perception", "Posterior means and one-standard-deviation intervals")
    ax.axvline(lessons.observation, color=OCHRE, ls="--", lw=1.8)
    ax.axvline(lessons.prior_mean, color=SLATE, ls=":", lw=1.8)
    ax.set(xlim=(-2, 0), ylim=(-0.7, 1.7), xlabel="State value")
    ax.grid(axis="x", color="#D8DED9", lw=0.8)
    ax.text(lessons.observation, 1.49, " Observation", color=OCHRE, fontsize=10)
    ax.text(lessons.prior_mean, 1.49, "Prior mean ", ha="right", color=SLATE, fontsize=10)
    for row_index, row in enumerate(lessons.gaussian):
        ax.errorbar(
            row["mean"],
            1 - row_index,
            xerr=row["standard_deviation"],
            fmt="o",
            color=TEAL,
            capsize=6,
            linewidth=2.4,
            markersize=7,
        )
        ax.annotate(
            f"{row['mean']:.4g}",
            (row["mean"], 1 - row_index),
            xytext=(8, 8),
            textcoords="offset points",
            color=INK,
        )
    ax.set_yticks([1, 0], [f"Precision {row['precision']:g}" for row in lessons.gaussian])
    save(fig, "gaussian-precision")

    fig, ax = panel(
        "Categorical perception", "Posterior state probabilities after each observation"
    )
    for index, row in enumerate(lessons.categorical):
        left = 0.0
        for value, color in zip(row["posterior"], (TEAL, OCHRE), strict=True):
            ax.barh(1 - index, value, left=left, height=0.46, color=color)
            if value >= 0.1:
                ax.text(
                    left + value / 2,
                    1 - index,
                    f"{value:.1%}",
                    ha="center",
                    va="center",
                    color="white",
                    weight="bold",
                )
            left += value
    ax.set(xlim=(0, 1), xlabel="Posterior probability")
    ax.set_yticks([1, 0], [f"Observation {r['observation']}" for r in lessons.categorical])
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    fig.text(0.055, 0.07, "Each bar starts with State 0, then State 1.", color=SLATE, size=10.5)
    fig.subplots_adjust(bottom=0.26)
    save(fig, "categorical-observations")

    costs = " and ".join(f"{cost:g}" for cost in lessons.policy_costs)
    fig, ax = panel(
        "Policy precision", f"Expected costs stay fixed at {costs} across the three points"
    )
    levels = [row["policy_precision"] for row in lessons.policy]
    for index, color, marker in ((0, TEAL, "o"), (1, OCHRE, "s")):
        ax.plot(
            levels,
            [row["probabilities"][index] for row in lessons.policy],
            color=color,
            marker=marker,
            ms=7,
            lw=2,
        )
    ax.set(
        xscale="log",
        ylim=(-0.05, 1.05),
        xlim=(0.08, 15),
        xlabel="Policy precision (log scale)",
        ylabel="Probability",
    )
    ax.set_xticks(levels, [f"{level:g}" for level in levels])
    ax.set_yticks([0, 0.5, 1], ["0", "0.5", "1"])
    ax.grid(axis="y", color="#D8DED9", lw=0.8)
    ax.annotate(
        "Lower cost",
        (levels[-1], lessons.policy[-1]["probabilities"][0]),
        xytext=(-68, -13),
        textcoords="offset points",
        color=TEAL,
        weight="bold",
    )
    ax.annotate(
        "Higher cost",
        (levels[-1], lessons.policy[-1]["probabilities"][1]),
        xytext=(-72, 7),
        textcoords="offset points",
        color=OCHRE,
        weight="bold",
    )
    save(fig, "policy-precision")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=GUIDE_ASSETS)
    args = parser.parse_args()
    draw_guide_figures(load_lessons(FIXTURE.read_bytes(), OBSERVATIONS.read_bytes()), args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
