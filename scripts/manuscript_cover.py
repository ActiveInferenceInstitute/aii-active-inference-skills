"""Draw the authored cover diagram in the pinned Template plot environment."""

from __future__ import annotations

from pathlib import Path

from visual_theme import BLACK, GRAY, PALE, RED, RULE, WHITE

OUTPUT = Path(__file__).resolve().parents[1] / "docs/manuscript/assets/cover.png"


def draw_cover(output: Path) -> None:
    from matplotlib import pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    figure, axis = plt.subplots(figsize=(7.2, 5.55), facecolor=WHITE)
    figure.subplots_adjust(left=0, bottom=0, right=1, top=1)
    axis.set(xlim=(0, 100), ylim=(0, 100))
    axis.set_axis_off()

    def arrow(start, end, *, color=BLACK, branch=False):
        axis.add_patch(
            FancyArrowPatch(
                start,
                end,
                arrowstyle="-|>",
                mutation_scale=13,
                linewidth=1.25,
                linestyle="dashed" if branch else "solid",
                color=color,
            )
        )

    def node(x, y, label, detail):
        axis.add_patch(
            FancyBboxPatch(
                (x, y),
                33,
                13,
                boxstyle="round,pad=0.6,rounding_size=1.5",
                edgecolor=BLACK,
                facecolor=WHITE,
                linewidth=1.15,
            )
        )
        axis.text(x + 3, y + 9.8, label, va="top", fontsize=11, color=BLACK, weight="bold")
        axis.text(x + 3, y + 4.7, detail, va="top", fontsize=8.8, color=GRAY)

    axis.text(5, 94, "A perception–action loop", color=BLACK, fontsize=17, weight="bold")
    axis.text(5, 88, "Skills record the model, decisions, and evidence.", color=GRAY, fontsize=10)
    node(5, 64, "Environment", r"Transition $p(s_t\mid s_{t-1},a_{t-1})$")
    node(62, 64, "Observe", r"Sample a cue $o_t$ given state $s_t$")
    node(62, 38, "Update belief", r"Condition belief $q_t$ on the cue")
    node(5, 38, "Evaluate policies", "Predict and score outcomes")
    arrow((39, 70.5), (60.5, 70.5))
    axis.text(49.5, 73.3, "emits", ha="center", fontsize=8.5, color=GRAY)
    arrow((78.5, 62.4), (78.5, 52.5))
    arrow((60.5, 44.5), (39, 44.5))
    axis.text(49.5, 47.3, "posterior", ha="center", fontsize=8.5, color=GRAY)
    arrow((21.5, 52.5), (21.5, 62.4), color=RED)
    axis.text(24, 56, "selected action", color=RED, fontsize=8.5)

    axis.text(5, 28.2, "INSPECTABLE HANDOFFS", fontsize=9.5, weight="bold", color=RED)
    records = (
        (5, "Model specification"),
        (37, "Action and belief trace"),
        (69, "Claim and evidence"),
    )
    for x, text in records:
        axis.add_patch(
            FancyBboxPatch(
                (x, 10),
                26,
                10,
                boxstyle="round,pad=0.55,rounding_size=1.1",
                facecolor=PALE,
                edgecolor=RULE,
                linewidth=0.85,
            )
        )
        axis.text(x + 13, 15, text, ha="center", va="center", fontsize=8.7, color=BLACK)
    arrow((50, 42), (50, 21.5), color=GRAY, branch=True)
    arrow((32, 15), (35.5, 15), color=RED)
    arrow((64, 15), (67.5, 15), color=RED)
    axis.text(
        50,
        3.3,
        "A fixture and a criterion make each check interpretable.",
        ha="center",
        color=GRAY,
        fontsize=8.8,
    )
    figure.savefig(output, dpi=300, facecolor=WHITE)
    plt.close(figure)


if __name__ == "__main__":
    draw_cover(OUTPUT)
