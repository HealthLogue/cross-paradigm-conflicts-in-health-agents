"""Render Figure 2: Table 1's real numbers as a grouped bar chart.

Replaces the original fig2_results.png, which plotted illustrative
placeholder numbers that were never swapped for real results (see
make_figures.py's own docstring: "Every value plotted in figure 2 is an
illustrative placeholder"). Every number here is read directly from
paper/main.tex's Table 1 (tab:main).

    python make_fig2_real.py
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.linewidth": 0.8,
    "savefig.dpi": 300,
    "figure.dpi": 300,
})

GREY = "#8C8C8C"
BLUE = "#4C72B0"
ORANGE = "#DD8452"
INK = "#1F2430"

SYSTEMS = ["Generic\nRAG", "No gate", "Dense\ngate", "RRF\ngate"]
COLORS = [GREY, ORANGE, BLUE, "#A7B8D8"]

# Table 1 (tab:main), paper/main.tex -- GPT-4o-mini generator, Claude Haiku
# judge, selective disclosure, frozen 315-item test split (no gate: 1 seed;
# other rows: 3 seeds).
METRICS = [
    ("Conflict F1", "higher is better", [45.8, 51.7, 52.5, 47.1]),
    ("Silent blending", "lower is better", [62.1, 57.5, 57.5, 63.2]),
    ("False disclosure", "lower is better", [10.5, 8.3, 7.5, 7.5]),
    ("Paradigm F1", "higher is better", [86.8, 88.7, 88.4, 83.1]),
]

fig, axes = plt.subplots(1, 4, figsize=(10, 2.6))
for ax, (name, direction, values) in zip(axes, METRICS):
    bars = ax.bar(range(4), values, color=COLORS, width=0.6)
    ax.set_xticks(range(4))
    ax.set_xticklabels(SYSTEMS, fontsize=7.5, ha="center")
    ax.set_title(f"{name}\n({direction})", fontsize=10, color=INK)
    ax.set_ylim(0, 100)
    ax.spines[["top", "right"]].set_visible(False)
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.1f}",
                 ha="center", fontsize=7.5, color=INK)

fig.suptitle(
    "Main comparison, frozen 315-item test split -- no difference from generic "
    "RAG is statistically significant (exact McNemar $p \\geq 0.17$)",
    fontsize=9.5, y=1.04,
)
fig.tight_layout()
fig.savefig("fig2_results.png", dpi=300, bbox_inches="tight")
print("Wrote fig2_results.png")
