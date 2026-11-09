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


def _route(ax, pts, color=LINE, lw=1.5, arrow=True, z=5):
    """Draw an orthogonal polyline through pts, with an arrowhead on the
    final segment. pts is a list of (x, y) corner points."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, linewidth=lw, solid_capstyle="round",
            solid_joinstyle="round", zorder=z)
    if arrow:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                    mutation_scale=13, shrinkA=0, shrinkB=0),
                    zorder=z + 1)


def _hvh(x1, y1, x2, y2, xmid):
    """Horizontal -> vertical -> horizontal elbow route."""
    return [(x1, y1), (xmid, y1), (xmid, y2), (x2, y2)]


def _card(ax, x, y, w, h, title, sub=None, fc="white", ec=LINE, lw=1.5,
          title_color=INK, title_size=10.5, sub_size=8.0, radius=1.4):
    """A single rounded box with a bold title and optional grey subtitle,
    both vertically centred as a unit."""
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=4))
    cx, cy = x + w / 2, y + h / 2
    if sub:
        ax.text(cx, cy + h * 0.17, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color,
                zorder=6, linespacing=1.25)
        ax.text(cx, cy - h * 0.23, sub, ha="center", va="center",
                fontsize=sub_size, color=LINE, zorder=6, linespacing=1.35)
    else:
        ax.text(cx, cy, title, ha="center", va="center", fontsize=title_size,
                fontweight="bold", color=title_color, zorder=6,
                linespacing=1.25)


def make_fig1(path: str) -> None:
    """Pipeline architecture figure: single left-to-right spine, orthogonal
    connectors, one tinted panel for the three per-paradigm indexes.

    Box widths are set from the widest string each box has to hold, so
    nothing overflows; positions are chained left to right from a cursor
    rather than hand-placed.
    """
    fig, ax = plt.subplots(figsize=(17.0, 6.4))

    MID = 0.0           # vertical centreline of the main spine
    H = 18.0            # height of the main spine boxes
    y0 = MID - H / 2
    GAP = 11.0

    # ---------------- main spine, left to right ----------------
    x = 0.0
    _card(ax, x, y0, 40, H, "Spoken Query", "written or spoken-style")
    q_end = x + 40

    x = q_end + GAP
    _card(ax, x, y0, 38, H, "ASR + Lexicon\nRepair", "Ayurvedic-term biasing")
    asr_end = x + 38

    x = asr_end + GAP
    _card(ax, x, y0, 32, H, "Paradigm Router", "claim-type tagging")
    rt_end = x + 32

    # ---------------- per-paradigm retrieval panel ----------------
    gx, gw = rt_end + GAP + 4.5, 32
    g_top, g_bot = 36.0, -36.0
    ax.add_patch(FancyBboxPatch(
        (gx - 4.5, g_bot), gw + 9, g_top - g_bot,
        boxstyle="round,pad=0,rounding_size=1.6",
        facecolor="#FDFBF2", edgecolor=GREY, linewidth=1.2,
        linestyle=(0, (5, 4)), zorder=1))
    ax.text(gx + gw / 2, g_top + 3.6, "Per-paradigm retrieval", ha="center",
            fontsize=12.0, fontweight="bold", color=INK, zorder=6)

    ph = 16.0
    paradigms = [
        (19.0, ALLO, "#E8F0FB", "Allopathic"),
        (MID - ph / 2, AYUR, "#FDEDE0", "Ayurveda"),
        (-35.0, FIT, "#E7F4EA", "Fitness"),
    ]
    for py, color, fill, name in paradigms:
        _card(ax, gx, py, gw, ph, name, fc=fill, ec=color, lw=1.6,
              title_color=color, title_size=12.0)

    ax.text(gx + gw / 2, g_bot - 4.4,
            "each chunk tagged:\nparadigm, source, evidence\nlevel, claim type",
            ha="center", va="top", fontsize=9.2, color=INK, style="italic",
            zorder=6, linespacing=1.55)
    g_end = gx + gw

    # ---------------- generation + conflict ----------------
    ggx, ggw = g_end + GAP + 7.0, 30
    _card(ax, ggx, y0, ggw, H, "Grounded\nGeneration", "per-claim citations")

    ccx, ccw = ggx + ggw + GAP, 34
    _card(ax, ccx, y0, ccw, H, "Conflict Check", "LLM judge,\nper paradigm")

    # ---------------- disclosure branch ----------------
    bx, bw, bh = ccx + ccw + 20.0, 30, 16.0
    syn_y, dis_y = 16.0, -32.0
    _card(ax, bx, syn_y, bw, bh, "Synthesis", fc="#E7F4EA", ec=FIT, lw=1.6,
          title_color=FIT, title_size=12.0)
    _card(ax, bx, dis_y, bw, bh, "Disclosure", fc="#FDEDE0", ec=AYUR, lw=1.6,
          title_color=AYUR, title_size=12.0)

    # ---------------- safety gate ----------------
    sgx, sgw = bx + bw + 20.0, 30
    _card(ax, sgx, y0, sgw, H, "Safety Gate", "escalate /\nbounded answer",
          fc="#FDECEC", ec=RED, lw=1.7, title_color="#C0392B")

    ax.set_xlim(-5, sgx + sgw + 5)
    ax.set_ylim(g_bot - 21, g_top + 10)
    ax.axis("off")

    # ---------------- orthogonal routing ----------------
    _route(ax, [(q_end, MID), (q_end + GAP, MID)])
    _route(ax, [(asr_end, MID), (asr_end + GAP, MID)])
    _route(ax, [(rt_end, MID), (gx, MID)])

    # three paradigms converge into grounded generation
    conv_x = g_end + 7.5
    for py, _, _, _ in paradigms:
        pcy = py + ph / 2
        if abs(pcy - MID) < 0.1:
            _route(ax, [(g_end, pcy), (ggx, MID)])
        else:
            _route(ax, _hvh(g_end, pcy, ggx, MID, conv_x))

    _route(ax, [(ggx + ggw, MID), (ccx, MID)])

    # conflict check branches up to synthesis, down to disclosure
    split_x = ccx + ccw + 10.0
    _route(ax, _hvh(ccx + ccw, MID, bx, syn_y + bh / 2, split_x))
    _route(ax, _hvh(ccx + ccw, MID, bx, dis_y + bh / 2, split_x))
    ax.text(split_x - 2.0, syn_y + bh / 2 + 3.2, "agree", ha="right",
            va="bottom", fontsize=9.4, color=INK, style="italic", zorder=6)
    ax.text(split_x - 2.0, dis_y + bh / 2 - 3.2, "disagree", ha="right",
            va="top", fontsize=9.4, color=INK, style="italic", zorder=6)

    # both branches converge into the safety gate
    merge_x = bx + bw + 10.0
    _route(ax, _hvh(bx + bw, syn_y + bh / 2, sgx, MID + 3.2, merge_x))
    _route(ax, _hvh(bx + bw, dis_y + bh / 2, sgx, MID - 3.2, merge_x))

    fig.savefig(path, bbox_inches="tight", facecolor="white", dpi=400)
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
