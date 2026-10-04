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
    fig, ax = plt.subplots(figsize=(15.0, 8.4))
    ax.set_xlim(-2, 174)
    ax.set_ylim(-32, 102)
    ax.axis("off")

    rowA = 70.0          # centre of the top pipeline row
    rowB = 18.0          # centre of the bottom pipeline row
    bh = 17.0
    ay, by_ = rowA - bh / 2, rowB - bh / 2

    # ============ ROW A: query -> ASR -> router ========================
    box(ax, 2, ay, 20, bh, "Spoken Health Query",
        ['"Can I take ashwagandha', 'with my thyroid medicine?"'], fc="#FBFCFD")

    box(ax, 27, ay, 25, bh, "ASR with Ayurvedic-\nTerm Biasing",
        ["Whisper encoder-decoder", "biasing lexicon (~400 terms)"], fc="#FBFCFD")

    box(ax, 57, ay, 25, bh, "Query Understanding\nand Paradigm Router",
        ["claim-type tagging", "per-paradigm relevance"], fc="#FBFCFD")

    arrow(ax, 22.4, rowA, 26.6, rowA)
    arrow(ax, 52.4, rowA, 56.6, rowA)

    # entity-repair callout beneath the ASR box
    ax.add_patch(FancyBboxPatch(
        (28, 44), 23, 12, boxstyle="round,pad=0.3,rounding_size=1.0",
        facecolor=PANEL, edgecolor=GREY, linewidth=0.7,
        linestyle=(0, (3, 2)), zorder=3))
    ax.text(39.5, 52.6, "Entity repair", ha="center", fontsize=6.4,
            fontweight="bold", color=INK, zorder=4)
    ax.text(33.6, 47.6, "ashwa gandha", ha="center", fontsize=5.9, color=GREY, zorder=4)
    ax.plot([29.6, 37.6], [47.9, 47.9], color=RED, lw=0.9, zorder=5)
    ax.annotate("", xy=(41.2, 47.6), xytext=(38.8, 47.6),
                arrowprops=dict(arrowstyle="-|>", color=LINE, lw=0.8), zorder=4)
    ax.text(45.4, 47.6, "ashwagandha", ha="center", fontsize=5.7,
            color=ALLO, fontweight="bold", zorder=4)
    arrow(ax, 39.5, ay, 39.5, 56.6, color=GREY, lw=0.7)

    # ============ three paradigm lanes =================================
    lx, lwid = 88, 38
    ax.add_patch(FancyBboxPatch(
        (lx - 1.5, 34), lwid + 3, 46, boxstyle="round,pad=0.4,rounding_size=1.4",
        facecolor="none", edgecolor=GREY, linewidth=0.9,
        linestyle=(0, (4, 3)), zorder=1))
    ax.text(lx + lwid / 2, 88.0, "Per-Paradigm Retrieval over a",
            ha="center", fontsize=7.6, fontweight="bold", color=INK)
    ax.text(lx + lwid / 2, 84.0, "Provenance-Indexed Corpus",
            ha="center", fontsize=7.6, fontweight="bold", color=INK)

    lanes = [
        (64.5, ALLO, "Allopathic", "guidelines, MedlinePlus,\nWHO fact sheets"),
        (50.0, AYUR, "Ayurveda", "AYUSH publications, Pharmacopoeia,\nclassical translations"),
        (35.5, FIT, "Fitness and Lifestyle", "WHO activity guidelines,\nACSM position stands"),
    ]
    for ly, color, name, sub in lanes:
        ax.add_patch(FancyBboxPatch(
            (lx, ly), lwid, 13.0, boxstyle="round,pad=0.3,rounding_size=1.0",
            facecolor=color, edgecolor=color, alpha=0.13, linewidth=0, zorder=2))
        ax.add_patch(Rectangle((lx, ly), 1.4, 13.0, facecolor=color,
                               edgecolor="none", zorder=3))
        ax.text(lx + 3.4, ly + 9.6, name, ha="left", fontsize=7.0,
                fontweight="bold", color=color, zorder=4)
        ax.text(lx + 3.4, ly + 4.6, sub, ha="left", fontsize=5.4,
                color=LINE, zorder=4, linespacing=1.4)
        ax.text(lx + lwid - 1.8, ly + 1.6, "top-k chunks", ha="right",
                fontsize=5.1, color=GREY, style="italic", zorder=4)
        arrow(ax, 82.4, rowA, lx - 0.8, ly + 6.5,
              rad=0.10 if ly + 6.5 > rowA else -0.10)

    # dashed entity-error propagation path into retrieval
    arrow(ax, 51.6, ay + 1.5, lx - 1.2, 40.0, color=RED, lw=0.9,
          ls=(0, (3, 2)), rad=-0.18)
    ax.text(68.5, 33.5, "entity error propagates", fontsize=5.6, color=RED,
            style="italic", ha="center")

    # ============ provenance schema card ===============================
    px, pw = 133, 36
    ax.add_patch(FancyBboxPatch(
        (px, 48), pw, 32, boxstyle="round,pad=0.35,rounding_size=1.2",
        facecolor=PANEL, edgecolor=LINE, linewidth=0.9, zorder=3))
    ax.text(px + pw / 2, 76.2, "Provenance Record", ha="center", fontsize=7.2,
            fontweight="bold", color=INK, zorder=4)
    ax.text(px + pw / 2, 72.6, "(on every chunk and every claim)", ha="center",
            fontsize=5.4, color=GREY, style="italic", zorder=4)
    for i, fieldname in enumerate(
            ["paradigm", "source id, section, URL", "source class",
             "evidence level (ordinal, within paradigm)", "claim type"]):
        ax.text(px + 2.4, 67.6 - i * 4.0, "\u2022 " + fieldname, ha="left",
                fontsize=5.6, color=LINE, zorder=4)
    ax.text(px + pw / 2, 42.8,
            "carried through generation, so every\nsentence inherits its origin",
            ha="center", fontsize=5.3, color=GREY, style="italic",
            zorder=4, linespacing=1.4)
    arrow(ax, lx + lwid + 1.6, 64.0, px - 0.8, 64.0, color=GREY, lw=0.8, ls=(0, (2, 2)))

    # ============ ROW B: generation -> conflict -> safety -> TTS =======
    gx, gw = 133, 36
    box(ax, gx, by_, gw, bh, "Grounded Generation,\nPer-Claim Citations", fc="#FBFCFD")
    for i, color in enumerate([ALLO, AYUR, FIT]):
        yy = by_ + 5.6 - i * 3.4
        ax.plot([gx + 4.0, gx + 24.0], [yy, yy], color=GREY, lw=1.7,
                solid_capstyle="butt", alpha=0.45, zorder=4)
        ax.add_patch(Rectangle((gx + 25.6, yy - 0.9), 3.4, 1.8,
                               facecolor=color, edgecolor="none", zorder=4))
    # lanes drop down into generation
    arrow(ax, lx + lwid / 2, 33.6, gx - 0.8, rowB + 3.5, rad=-0.22)

    cx, cw = 88, 38
    box(ax, cx, by_, cw, bh, "Cross-Paradigm\nConflict Check",
        ["compare claims across paradigms", "concordant  ->  grounded synthesis"],
        fc="#FBFCFD")
    arrow(ax, gx - 0.6, rowB, cx + cw + 0.6, rowB)

    sx, sw = 44, 38
    ax.add_patch(FancyBboxPatch(
        (sx, by_), sw, bh, boxstyle="round,pad=0.35,rounding_size=1.2",
        facecolor=RED, edgecolor=RED, alpha=0.13, linewidth=0, zorder=3))
    ax.text(sx + sw / 2, by_ + bh - 4.2, "Safety Gate", ha="center", fontsize=7.6,
            fontweight="bold", color="#9B3B3F", zorder=4)
    ax.text(sx + sw / 2, by_ + 6.2,
            "red flags  |  herb-drug interactions\ndosage bounds  |  escalate to clinician",
            ha="center", fontsize=5.7, color=LINE, zorder=4, linespacing=1.5)
    arrow(ax, cx - 0.6, rowB, sx + sw + 0.6, rowB)

    box(ax, 2, by_, 36, bh, "TTS Spoken Response",
        ["bounded answer or escalation", "provenance available on request"], fc="#FBFCFD")
    arrow(ax, sx - 0.6, rowB, 38.6, rowB)

    # ---- selective disclosure, beneath the conflict box ---------------
    ax.add_patch(FancyBboxPatch(
        (cx, -12), cw, 17, boxstyle="round,pad=0.3,rounding_size=1.0",
        facecolor=AYUR, edgecolor=AYUR, alpha=0.16, linewidth=0, zorder=2))
    ax.text(cx + cw / 2, 0.6, "Selective Disclosure", ha="center", fontsize=7.0,
            fontweight="bold", color="#A85A2A", zorder=4)
    ax.text(cx + cw / 2, -6.4,
            "state each paradigm's position and its\nevidence level, do not blend them",
            ha="center", fontsize=5.6, color=LINE, zorder=4, linespacing=1.5)
    arrow(ax, cx + cw / 2, by_ - 0.6, cx + cw / 2, 5.6, color=AYUR, lw=1.0)
    ax.text(cx + cw / 2 + 12.5, 7.8, "discordant", ha="center", fontsize=5.4,
            color=LINE, style="italic")

    # ---- silent blending, crossed out ---------------------------------
    ax.add_patch(FancyBboxPatch(
        (gx, -10), gw, 11, boxstyle="round,pad=0.25,rounding_size=0.8",
        facecolor="#EFEFEF", edgecolor=GREY, linewidth=0.7, zorder=2))
    ax.text(gx + gw / 2, -5.0, "silent blending", ha="center", fontsize=6.0,
            color=GREY, zorder=4)
    ax.plot([gx + 3, gx + gw - 3], [-0.8, -8.4], color=RED, lw=1.1, zorder=5)
    ax.plot([gx + 3, gx + gw - 3], [-8.4, -0.8], color=RED, lw=1.1, zorder=5)
    ax.text(gx + gw / 2, 3.4, "the failure mode this system targets", ha="center",
            fontsize=5.3, color=RED, style="italic")

    # ---- the two-sided safety balance ---------------------------------
    ax.text(sx + sw / 2, 1.8, "both sides measured", ha="center", fontsize=5.5,
            color=LINE, style="italic")
    ax.plot([sx + 6, sx + sw - 6], [-2.4, -2.4], color=GREY, lw=0.9)
    ax.plot([sx + sw / 2, sx + sw / 2], [-2.4, -0.4], color=GREY, lw=0.9)
    ax.text(sx + 6, -6.0, "harmful\nresponse", ha="center", fontsize=5.3,
            color=GREY, linespacing=1.4)
    ax.text(sx + sw - 6, -6.0, "over-\nrefusal", ha="center", fontsize=5.3,
            color=GREY, linespacing=1.4)

    # ============ logging strip ========================================
    ax.add_patch(FancyBboxPatch(
        (2, -26), 167, 9, boxstyle="round,pad=0.25,rounding_size=0.8",
        facecolor="#FAFAFB", edgecolor=GREY, linewidth=0.7, zorder=2))
    ax.text(85.5, -19.4, "Structured JSONL Logging at Every Stage", ha="center",
            fontsize=6.8, fontweight="bold", color=INK, zorder=4)
    ax.text(85.5, -23.8,
            "transcript  |  retrieved chunks per paradigm  |  cited claims  |  "
            "conflict flags  |  safety decisions  |  latency  |  tokens",
            ha="center", fontsize=5.4, color=LINE, zorder=4)

    # ============ baselines legend =====================================
    ax.add_patch(FancyBboxPatch(
        (2, 84), 44, 16, boxstyle="round,pad=0.3,rounding_size=1.0",
        facecolor="white", edgecolor=GREY, linewidth=0.7, zorder=3))
    ax.text(4.4, 97.2, "Baselines compared", ha="left", fontsize=6.8,
            fontweight="bold", color=INK, zorder=4)
    for i, (mark, label, color) in enumerate([
            ("\u25cb", "No-retrieval LLM", GREY),
            ("\u25cb", "Generic RAG (single merged corpus)", ALLO),
            ("\u25cf", "Paradigm-aware system (this work)", AYUR)]):
        ax.text(5.2, 92.6 - i * 3.8, mark, fontsize=6.2, color=color,
                va="center", zorder=4)
        ax.text(9.0, 92.6 - i * 3.8, label, fontsize=5.7, color=LINE,
                va="center", zorder=4)

    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {path}")


# ----------------------------------------------------------------------
# Figure 2: expected results  (ALL VALUES ARE ILLUSTRATIVE PLACEHOLDERS)
# ----------------------------------------------------------------------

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
    make_fig2(os.path.join(here, "fig2_results.png"))
