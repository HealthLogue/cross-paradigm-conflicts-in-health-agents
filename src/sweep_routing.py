"""Sweep ParadigmAwareRetriever's routing threshold on the dev split.

Phase 4c (.spec-dev/spec.md Decision 4): the routing gate needs two numbers,
`relative_pct` and `absolute_min`, and neither should be hand-picked. This
script runs the dev split (all 16 pilot items -- see
.spec-dev/spec.md Decision 2, there is no frozen test split yet) across a
grid of both, scores each point by paradigm precision/recall, and plots the
precision/recall curve so a person can pick an operating point and record
why -- the recall-bias instruction from our mentor is a usability judgment,
not a number this script can derive on its own.

Usage:
    python -m src.sweep_routing --config configs/default.yaml
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from .agent import CrossParadigmAgent
from .build_evalset import load_evalset
from .metrics import paradigm_precision, paradigm_recall, paradigm_f1
from .provenance import load_corpus
from .retrieve import ParadigmAwareRetriever

# NOT the 10-50% range from the original mentor conversation / spec.md --
# that assumed TF-IDF/cosine-style score spread. RRF scores (with RRF_K
# corrected to fit this corpus size in Phase 4b) cluster tightly near the top
# of their range, since "best of 2 picks from a 9-13-chunk pool" is easy to
# achieve regardless of true relevance. Verified empirically that
# relative_pct only starts mattering above ~0.7 on this backend -- see
# docs/experiments/log_template.md Phase 4c entry.
RELATIVE_GRID = [0.10, 0.30, 0.50, 0.70, 0.80, 0.85, 0.90, 0.95, 0.99]


def _observed_top_scores(chunks, items, backend: str, model_name: str, k_per_paradigm: int) -> list[float]:
    """Run retrieval with no gate at all, collect every paradigm's top score
    across every item. The absolute_min grid is built from this distribution
    instead of a hardcoded number, since score scale depends on the backend
    (RRF scores and cosine scores don't live on the same scale).
    """
    probe = ParadigmAwareRetriever(chunks, backend=backend, model_name=model_name,
                                    relative_pct=0.0, absolute_min=0.0)
    scores = []
    for item in items:
        q = item.get("spoken_variant", item["query"])
        hits_by_paradigm = probe.retrieve(q, k_per_paradigm)
        for hits in hits_by_paradigm.values():
            if hits:
                scores.append(hits[0].score)
    return scores


def _run_point(chunks, items, backend: str, model_name: str, k_per_paradigm: int,
                relative_pct: float, absolute_min: float) -> dict:
    retriever = ParadigmAwareRetriever(chunks, backend=backend, model_name=model_name,
                                        relative_pct=relative_pct, absolute_min=absolute_min)
    agent = CrossParadigmAgent(retriever, policy="selective_disclosure",
                                generator="extractive", k_per_paradigm=k_per_paradigm,
                                use_safety_gate=False)
    responses = [agent.answer(item["query"], item.get("spoken_variant", item["query"])) for item in items]

    # "Every answer becomes a three-way comparison" -- the degenerate corner
    # Vizuara warned against -- shows up as every item citing all 3 paradigms.
    all_three_rate = sum(1 for r in responses if len(r.cited_paradigms()) == 3) / len(responses)

    return {
        "relative_pct": relative_pct,
        "absolute_min": round(absolute_min, 4),
        "precision": round(paradigm_precision(responses, items), 1),
        "recall": round(paradigm_recall(responses, items), 1),
        "f1": round(paradigm_f1(responses, items), 1),
        "all_three_rate": round(100 * all_three_rate, 1),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Sweep the paradigm-routing threshold on the dev split.")
    parser.add_argument("--corpus", default="data/corpus.jsonl")
    parser.add_argument("--questions", default="data/questions.jsonl")
    parser.add_argument("--backend", default="hybrid",
                         help="Sweep on the backend we're shipping, not tfidf -- "
                              "see .spec-dev/tasks.md Phase 4c note on ordering.")
    parser.add_argument("--model", default="sentence-transformers/all-MiniLM-L6-v2")
    parser.add_argument("--k-per-paradigm", type=int, default=2)
    parser.add_argument("--out", default="results/routing_sweep.csv")
    parser.add_argument("--plot", default="results/routing_sweep.png")
    args = parser.parse_args()

    chunks = load_corpus(args.corpus)
    items = load_evalset(args.questions)
    print(f"Dev split: {len(items)} items (not the frozen test split -- see spec.md Decision 2).")

    observed = _observed_top_scores(chunks, items, args.backend, args.model, args.k_per_paradigm)
    if not observed:
        raise RuntimeError("No retrieval hits at all on the dev split -- check corpus/backend.")
    # Low-end percentiles of the observed score distribution: we're hunting
    # for a cutoff that trims noise from the bottom, not a median split.
    percentiles = [0, 10, 20, 30, 40, 50]
    absolute_grid = sorted(set([0.0] + [round(float(np.percentile(observed, p)), 4) for p in percentiles]))
    print(f"Observed top-score range on {args.backend}: "
          f"{min(observed):.4f} - {max(observed):.4f}. "
          f"absolute_min grid: {absolute_grid}")

    rows = []
    for relative_pct in RELATIVE_GRID:
        for absolute_min in absolute_grid:
            rows.append(_run_point(chunks, items, args.backend, args.model,
                                    args.k_per_paradigm, relative_pct, absolute_min))

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {out_path}")

    try:
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(6, 5))
        for relative_pct in RELATIVE_GRID:
            subset = [r for r in rows if r["relative_pct"] == relative_pct]
            ax.plot([r["recall"] for r in subset], [r["precision"] for r in subset],
                    marker="o", label=f"relative_pct={relative_pct}")
        ax.set_xlabel("Paradigm recall (%)")
        ax.set_ylabel("Paradigm precision (%)")
        ax.set_title(f"Routing threshold sweep -- dev split, backend={args.backend}")
        ax.legend(fontsize=8)
        ax.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig(args.plot, dpi=150)
        print(f"Wrote {args.plot}")
    except ImportError:
        print("matplotlib not available, skipped the plot -- CSV still has every point.")

    print("\nTop 10 by recall (ties broken by higher precision), excluding the "
          "degenerate all-three-paradigms corner (all_three_rate > 60%):")
    candidates = [r for r in rows if r["all_three_rate"] <= 60.0]
    candidates.sort(key=lambda r: (-r["recall"], -r["precision"]))
    for r in candidates[:10]:
        print(f"  relative_pct={r['relative_pct']:.2f}  absolute_min={r['absolute_min']:.4f}  "
              f"precision={r['precision']:5.1f}  recall={r['recall']:5.1f}  f1={r['f1']:5.1f}  "
              f"all_three_rate={r['all_three_rate']:5.1f}")
    print("\nPick one by hand and record why in docs/experiments/log_template.md "
          "and .spec-dev/tasks.md -- see spec.md Decision 4 on why this script "
          "doesn't auto-pick the final point.")


if __name__ == "__main__":
    main()
