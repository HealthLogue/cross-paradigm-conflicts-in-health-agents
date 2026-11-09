"""Render the two paper figures.

Fallback renderer used because the PaperBanana service was unavailable. It
draws exactly the content described in fig1_description.txt and
fig2_description.txt. Every value plotted in figure 2 is an illustrative
placeholder to be replaced by measured results.

    python make_figures.py
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.linewidth": 0.8,
    "savefig.dpi": 300,
    "figure.dpi": 300,
})

ALLO = "#4C72B0"    # slate blue
AYUR = "#DD8452"    # warm amber
FIT = "#55A868"     # teal
GREY = "#8C8C8C"
RED = "#C44E52"
INK = "#1F2430"
LINE = "#5A6370"
PANEL = "#F4F5F7"


# ----------------------------------------------------------------------
# Figure 1: system architecture
# ----------------------------------------------------------------------

def box(ax, x, y, w, h, title, lines=(), fc="white", ec=LINE, title_size=7.6,
        body_size=5.9, lw=1.0, title_color=INK):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.35,rounding_size=1.2",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3))
    if lines:
        ax.text(x + w / 2, y + h - h * 0.22, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w / 2, y + h * 0.40, "\n".join(lines), ha="center", va="center",
                fontsize=body_size, color=LINE, zorder=4, linespacing=1.5)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)


def arrow(ax, x1, y1, x2, y2, style="-|>", color=LINE, lw=1.1, ls="-", rad=0.0, z=2):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle=style, mutation_scale=9,
        color=color, linewidth=lw, linestyle=ls, zorder=z,
        connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


def make_fig1(path: str) -> None:
    """Minimal, single-row pipeline diagram. Deliberately drops secondary
    annotations (baselines legend, logging strip, safety-tradeoff scale)
    from the figure itself -- they are better explained in the caption
    and body text than crammed into the image, and a sparser figure reads
    as more deliberate / less cluttered."""
    fig, ax = plt.subplots(figsize=(16.5, 5.4))
    TITLE = 10.0
    BODY = 7.6
    h = 15.0
    row = 12.0
    y0 = row - h / 2
    gap = 7.0

    cursor = 0.0

    def stage(title, sub, w):
        nonlocal cursor
        x = cursor
        box(ax, x, y0, w, h, title, [sub], fc="white",
            title_size=TITLE, body_size=BODY)
        cursor = x + w
        return x, w

    # ---- 1: query --------------------------------------------------
    x1, w1 = stage("Spoken\nQuery", "written or spoken-style", 18)
    cursor += gap

    # ---- 2: ASR + repair --------------------------------------------
    x2, w2 = stage("ASR +\nLexicon Repair", "Ayurvedic-term biasing", 24)
    cursor += gap

    # ---- 3: router ----------------------------------------------------
    x3, w3 = stage("Paradigm\nRouter", "claim-type tagging", 20)
    cursor += gap

    # ---- 4: three paradigm indexes (compact cluster) -------------------
    lx = cursor
    lwid = 26
    cluster_top, cluster_bot = 29.0, -5.0
    ax.add_patch(FancyBboxPatch(
        (lx - 2.2, cluster_bot - 2.2), lwid + 4.4, cluster_top - cluster_bot + 4.4,
        boxstyle="round,pad=0.4,rounding_size=1.6",
        facecolor="none", edgecolor=GREY, linewidth=0.9,
        linestyle=(0, (4, 3)), zorder=1))
    ax.text(lx + lwid / 2, cluster_top + 2.6, "Per-paradigm retrieval",
            ha="center", fontsize=8.8, fontweight="bold", color=INK, zorder=4)

    lane_h = 9.6
    lanes = [
        (cluster_top - lane_h, ALLO, "Allopathic"),
        (row - lane_h / 2, AYUR, "Ayurveda"),
        (cluster_bot, FIT, "Fitness"),
    ]
    for ly, color, name in lanes:
        ax.add_patch(FancyBboxPatch(
            (lx, ly), lwid, lane_h, boxstyle="round,pad=0.3,rounding_size=1.0",
            facecolor=color, alpha=0.14, linewidth=0, zorder=2))
        ax.add_patch(FancyBboxPatch(
            (lx, ly), lwid, lane_h, boxstyle="round,pad=0.3,rounding_size=1.0",
            facecolor="none", edgecolor=color, linewidth=1.4, zorder=3))
        ax.text(lx + lwid / 2, ly + lane_h / 2, name, ha="center", va="center",
                fontsize=9.2, fontweight="bold", color=color, zorder=4)

    ax.text(lx + lwid / 2, cluster_bot - 4.6,
            "each chunk tagged: paradigm, source,\nevidence level, claim type",
            ha="center", va="top", fontsize=7.0, color=GREY, style="italic",
            zorder=4, linespacing=1.5)
    cursor = lx + lwid + gap + 2.0

    # ---- 5: grounded generation -----------------------------------------
    gx, gw = stage("Grounded\nGeneration", "per-claim citations", 22)
    cursor += gap

    # ---- 6: conflict check ----------------------------------------------
    cx, cw = stage("Conflict\nCheck", "LLM judge, per paradigm", 20)
    cursor += gap

    # ---- 7: disclosure branch (two compact outcomes) ---------------------
    bx = cursor
    bw = 22
    bh = 9.6
    top_b = row + 1.2
    bot_b = row - 1.2 - bh
    ax.add_patch(FancyBboxPatch(
        (bx, top_b), bw, bh, boxstyle="round,pad=0.3,rounding_size=1.0",
        facecolor=FIT, alpha=0.14, linewidth=0, zorder=2))
    ax.add_patch(FancyBboxPatch(
        (bx, top_b), bw, bh, boxstyle="round,pad=0.3,rounding_size=1.0",
        facecolor="none", edgecolor=FIT, linewidth=1.3, zorder=3))
    ax.text(bx + bw / 2, top_b + bh / 2, "Synthesis", ha="center", va="center",
            fontsize=8.6, fontweight="bold", color=FIT, zorder=4)

    ax.add_patch(FancyBboxPatch(
        (bx, bot_b), bw, bh, boxstyle="round,pad=0.3,rounding_size=1.0",
        facecolor=AYUR, alpha=0.14, linewidth=0, zorder=2))
    ax.add_patch(FancyBboxPatch(
        (bx, bot_b), bw, bh, boxstyle="round,pad=0.3,rounding_size=1.0",
        facecolor="none", edgecolor=AYUR, linewidth=1.3, zorder=3))
    ax.text(bx + bw / 2, bot_b + bh / 2, "Disclosure", ha="center", va="center",
            fontsize=8.6, fontweight="bold", color=AYUR, zorder=4)
    cursor = bx + bw + gap

    # ---- 8: safety gate ---------------------------------------------------
    sx = cursor
    sw = 20
    box(ax, sx, y0, sw, h, "Safety Gate", ["escalate / bounded answer"],
        fc="#FCECEC", ec=RED, title_size=TITLE, body_size=BODY, lw=1.3,
        title_color="#9B3B3F")
    cursor = sx + sw

    ax.set_xlim(-2, cursor + 2)
    ax.set_ylim(-16, 36)
    ax.axis("off")

    # ============ arrows, main spine ======================================
    arrow(ax, x1 + w1 + 0.6, row, x2 - 0.6, row)
    arrow(ax, x2 + w2 + 0.6, row, x3 - 0.6, row)
    arrow(ax, x3 + w3 + 0.6, row, lx - 0.6, row)
    arrow(ax, lx + lwid + 0.6, lanes[0][0] + lane_h / 2, gx - 0.6, row + 3.0, rad=0.12)
    arrow(ax, lx + lwid + 0.6, row, gx - 0.6, row)
    arrow(ax, lx + lwid + 0.6, lanes[2][0] + lane_h / 2, gx - 0.6, row - 3.0, rad=-0.12)
    arrow(ax, gx + gw + 0.6, row, cx - 0.6, row)
    arrow(ax, cx + cw + 0.6, top_b + bh / 2, bx - 0.6, top_b + bh / 2, rad=-0.05)
    arrow(ax, cx + cw + 0.6, bot_b + bh / 2, bx - 0.6, bot_b + bh / 2, rad=0.05)
    ax.text(cx + cw + 1.0, top_b + bh + 1.8, "agree", fontsize=6.8, color=LINE,
            style="italic", ha="left")
    ax.text(cx + cw + 1.0, bot_b - 1.6, "disagree", fontsize=6.8, color=LINE,
            style="italic", ha="left")
    arrow(ax, bx + bw + 0.6, top_b + bh / 2, sx - 0.6, row + 2.6, rad=-0.10)
    arrow(ax, bx + bw + 0.6, bot_b + bh / 2, sx - 0.6, row - 2.6, rad=0.10)

    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {path}")


def make_fig2(path: str) -> None:
    fig = plt.figure(figsize=(11.0, 4.5))
    gs = fig.add_gridspec(2, 2, height_ratios=[3.4, 1.0], hspace=0.62, wspace=0.24,
                          left=0.06, right=0.985, top=0.92, bottom=0.04)

    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])

    # ---- panel (a): grouped bars -------------------------------------
    groups = ["Citation\nPrecision", "Citation\nRecall",
              "Paradigm\nAttribution", "Unsupported-\nClaim Rate"]
    # Illustrative placeholder heights only.
    series = [
        ("No-retrieval LLM", GREY, [21, 17, 24, 57], [4.0, 3.6, 4.4, 5.0]),
        ("Generic RAG", ALLO, [63, 69, 52, 29], [3.4, 3.2, 3.8, 3.6]),
        ("Paradigm-aware (ours)", AYUR, [79, 82, 80, 14], [3.0, 3.0, 3.2, 2.6]),
    ]
    width = 0.26
    positions = range(len(groups))
    for i, (label, color, values, errs) in enumerate(series):
        offs = [p + (i - 1) * width for p in positions]
        ax1.bar(offs, values, width * 0.92, label=label, color=color,
                edgecolor="white", linewidth=0.5, zorder=3)
        ax1.errorbar(offs, values, yerr=errs, fmt="none", ecolor="#333333",
                     elinewidth=0.8, capsize=2.2, capthick=0.8, zorder=4)

    ax1.set_ylim(0, 100)
    ax1.set_yticks([0, 20, 40, 60, 80, 100])
    ax1.set_ylabel("Score (%)", fontsize=8)
    ax1.set_xticks(list(positions))
    ax1.set_xticklabels(groups, fontsize=7)
    ax1.tick_params(axis="y", labelsize=7)
    ax1.grid(axis="y", color="#DDDDDD", linewidth=0.6, zorder=0)
    ax1.set_axisbelow(True)
    for side in ("top", "right"):
        ax1.spines[side].set_visible(False)
    ax1.legend(fontsize=6.3, loc="upper right", frameon=True, framealpha=0.95,
               edgecolor="#CCCCCC", borderpad=0.5)
    ax1.set_title("(a) Grounding and attribution quality by system",
                  fontsize=8.6, fontweight="bold", loc="left", pad=8)
    ax1.text(0.5, -0.235, "lower is better for Unsupported-Claim Rate",
             transform=ax1.transAxes, ha="center", fontsize=6.2,
             style="italic", color=LINE)

    # ---- panel (b): disclosure vs burden ------------------------------
    # Illustrative placeholder coordinates only.
    # label offsets are hand-placed per point to keep text off the frontier curve
    points = [
        ("Silent arbitration", 0.12, 0.22, GREY, "o", 0.05, 0.035, "left"),
        ("Silent blending", 0.20, 0.09, RED, "s", 0.05, 0.035, "left"),
        ("Always-disclose", 0.88, 0.82, FIT, "^", -0.04, 0.075, "right"),
        ("Selective disclosure (ours)", 0.40, 0.76, AYUR, "*", -0.05, 0.075, "right"),
    ]
    curve_x = [0.05, 0.20, 0.40, 0.60, 0.80, 0.95]
    curve_y = [0.14, 0.44, 0.72, 0.80, 0.84, 0.86]
    ax2.plot(curve_x, curve_y, color=GREY, linewidth=0.9,
             linestyle=(0, (4, 3)), alpha=0.75, zorder=2)

    for label, x, y, color, marker, dx, dy, ha in points:
        size = 260 if marker == "*" else 70
        ax2.scatter([x], [y], s=size, color=color, marker=marker,
                    edgecolor="white", linewidth=0.8, zorder=4)
        ax2.text(x + dx, y + dy, label, fontsize=6.4, color=INK, ha=ha, zorder=5)

    ax2.annotate("recommended\noperating point", xy=(0.385, 0.715), xytext=(0.30, 0.44),
                 fontsize=6.2, color=LINE, style="italic", ha="center",
                 linespacing=1.4,
                 arrowprops=dict(arrowstyle="-|>", color=LINE, lw=0.8,
                                 linestyle=(0, (2, 2)),
                                 connectionstyle="arc3,rad=0.25"), zorder=5)

    ax2.set_xlim(0, 1.0)
    ax2.set_ylim(0, 1.0)
    ax2.set_xlabel("Added response length and latency burden (normalized)", fontsize=7.4)
    ax2.set_ylabel("Conflict Disclosure Quality", fontsize=7.4)
    ax2.tick_params(labelsize=7)
    ax2.grid(color="#DDDDDD", linewidth=0.6, zorder=0)
    ax2.set_axisbelow(True)
    for side in ("top", "right"):
        ax2.spines[side].set_visible(False)
    ax2.set_title("(b) Conflict disclosure versus response burden",
                  fontsize=8.6, fontweight="bold", loc="left", pad=8)

    # ---- ablation strip -----------------------------------------------
    names = ["full system", "minus conflict check", "minus evidence level", "minus ASR biasing"]
    shades = [0.95, 0.68, 0.50, 0.34]   # illustrative placeholder intensities
    for i, (name, shade) in enumerate(zip(names, shades)):
        ax3.add_patch(Rectangle((i, 0), 0.94, 1, facecolor=AYUR, alpha=shade,
                                edgecolor="white", linewidth=1.2))
        ax3.text(i + 0.47, -0.30, name, ha="center", va="top", fontsize=6.4, color=LINE)
    ax3.set_xlim(-0.06, 4.6)
    ax3.set_ylim(0, 1)
    ax3.axis("off")
    ax3.set_title("Ablations", fontsize=8.0, fontweight="bold", loc="left", pad=4)

    for i in range(24):
        ax3.add_patch(Rectangle((4.15, i / 24), 0.10, 1 / 24, facecolor=AYUR,
                                alpha=0.25 + 0.72 * (i / 23), edgecolor="none"))
    ax3.add_patch(Rectangle((4.15, 0), 0.10, 1, facecolor="none",
                            edgecolor=GREY, linewidth=0.6))
    ax3.text(4.32, 0.5, "relative\nperformance", fontsize=5.8, color=LINE,
             va="center", linespacing=1.4)

    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {path}")


if __name__ == "__main__":
    import os

    here = os.path.dirname(os.path.abspath(__file__))
    make_fig1(os.path.join(here, "fig1_method.png"))
    # fig2_results.png is NOT generated here. make_fig2() above plots
    # illustrative placeholder numbers, not real results, and was
    # superseded by make_fig2_real.py, which plots Table 2's actual
    # measured numbers. Run that script directly to regenerate fig2.
