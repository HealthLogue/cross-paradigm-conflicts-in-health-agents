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
    python -m src.sweep_routing --backend hybrid --k-per-paradigm 2
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np

from .agent import CrossParadigmAgent
from .asr import load_lexicon, transcribe
from .build_evalset import load_evalset
from .llm_clients import BudgetTracker
from .metrics import (
    false_disclosure_rate,
    paradigm_f1,
    paradigm_precision,
    paradigm_recall,
    silent_blending_rate,
)
from .provenance import load_corpus
from .retrieve import MergedRetriever, ParadigmAwareRetriever

# NOT the 10-50% range from the original mentor conversation / spec.md --
# that assumed TF-IDF/cosine-style score spread. RRF scores (with RRF_K
# corrected to fit this corpus size in Phase 4b) cluster tightly near the top
# of their range, since "best of 2 picks from a 9-13-chunk pool" is easy to
# achieve regardless of true relevance. Verified empirically that
# relative_pct only starts mattering above ~0.7 on this backend -- see
# docs/experiments/log_template.md Phase 4c entry.
RELATIVE_GRID = [0.10, 0.30, 0.50, 0.70, 0.80, 0.85, 0.90, 0.95, 0.99]


def _biased_transcripts(items, lexicon) -> list[str]:
    """ASR-biased transcript text per item, computed once and reused.

    Found 2026-11-05: every function below used to retrieve on the raw
    spoken_variant, skipping this step entirely -- a real gap, not a
    stand-in. The production path (run_eval.py) always runs ASR lexicon
    repair before retrieval, and on this dev split it changes the result:
    q001's Ayurvedic-term repair flips it from "no conflict detected" to
    "genuine conflict detected" at the configured threshold, moving
    silent_blending_rate from 85.7% to the 71.4% actually reported in
    results/api_anthropic/metrics.csv. Confirmed by direct comparison
    before trusting either number -- see docs/experiments/log_template.md.
    """
    out = []
    for item in items:
        spoken = item.get("spoken_variant", item["query"])
        transcript = transcribe(item.get("audio_path"), spoken, lexicon, use_biasing=True)
        out.append(transcript.text)
    return out


def _observed_top_scores(chunks, items, transcripts: list[str], backend: str, model_name: str,
                          k_per_paradigm: int) -> list[float]:
    """Run retrieval with no gate at all, collect every paradigm's top score
    across every item. The absolute_min grid is built from this distribution
    instead of a hardcoded number, since score scale depends on the backend
    (RRF scores and cosine scores don't live on the same scale).
    """
    probe = ParadigmAwareRetriever(chunks, backend=backend, model_name=model_name,
                                    relative_pct=0.0, absolute_min=0.0)
    scores = []
    for text in transcripts:
        hits_by_paradigm = probe.retrieve(text, k_per_paradigm)
        for hits in hits_by_paradigm.values():
            if hits:
                scores.append(hits[0].score)
    return scores


def _run_point(chunks, items, transcripts: list[str], backend: str, model_name: str,
                k_per_paradigm: int, relative_pct: float, absolute_min: float,
                conflict_detector: str = "lexical",
                llm_provider: str = "", budget: BudgetTracker | None = None,
                routing_score: str = "rrf_top", slot_split: str = "per_paradigm") -> dict:
    retriever = ParadigmAwareRetriever(chunks, backend=backend, model_name=model_name,
                                        relative_pct=relative_pct, absolute_min=absolute_min,
                                        routing_score=routing_score, slot_split=slot_split)
    agent = CrossParadigmAgent(retriever, policy="selective_disclosure",
                                generator="extractive", k_per_paradigm=k_per_paradigm,
                                use_safety_gate=False, conflict_detector=conflict_detector,
                                conflict_llm_provider=llm_provider, budget=budget)
    responses = [agent.answer(item["query"], text) for item, text in zip(items, transcripts)]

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
        # Vizuara 2026-11-04: report the gameable blending win next to its
        # required companion, across the whole threshold grid, not one
        # point. Both are determined by retrieval + conflict detection, not
        # by the generator -- free to compute with generator="extractive".
        "silent_blending_rate": round(silent_blending_rate(responses, items), 1),
        "false_disclosure_rate": round(false_disclosure_rate(responses, items), 1),
    }


def _generic_rag_baseline(chunks, items, transcripts: list[str], backend: str, model_name: str,
                           k_per_paradigm: int, conflict_detector: str = "lexical",
                llm_provider: str = "", budget: BudgetTracker | None = None) -> dict:
    """generic_rag has no routing threshold -- one fixed point, not a curve,
    plotted as a reference line against paradigm_aware's whole grid."""
    retriever = MergedRetriever(chunks, backend=backend, model_name=model_name)
    agent = CrossParadigmAgent(retriever, policy="selective_disclosure",
                                generator="extractive", k_per_paradigm=k_per_paradigm,
                                use_safety_gate=False, conflict_detector=conflict_detector,
                                conflict_llm_provider=llm_provider, budget=budget)
    responses = [agent.answer(item["query"], text) for item, text in zip(items, transcripts)]
    return {
        "silent_blending_rate": round(silent_blending_rate(responses, items), 1),
        "false_disclosure_rate": round(false_disclosure_rate(responses, items), 1),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Sweep the paradigm-routing threshold on the dev split.")
    parser.add_argument("--corpus", default="data/corpus.jsonl")
    parser.add_argument("--questions", default="data/questions.jsonl")
    parser.add_argument("--backend", default="hybrid",
                         help="Sweep on the backend we're shipping, not tfidf -- "
                              "see .spec-dev/tasks.md Phase 4c note on ordering.")
    parser.add_argument("--model", default="sentence-transformers/all-MiniLM-L6-v2")
    parser.add_argument("--lexicon", default="data/lexicon/ayurveda_terms.csv",
                         help="ASR biasing lexicon, same default run_eval.py uses -- "
                              "this sweep must retrieve on the biased transcript, not "
                              "the raw spoken_variant, to match the production path.")
    parser.add_argument("--k-per-paradigm", type=int, default=2)
    parser.add_argument("--llm-provider", choices=("openai", "anthropic"), default="anthropic",
                        help="Judge provider when --conflict-detector llm.")
    parser.add_argument("--budget-usd", type=float, default=None,
                        help="Hard spend cap for --conflict-detector llm.")
    parser.add_argument("--conflict-detector", choices=("lexical", "nli", "llm"), default="lexical",
                         help="Blend/false-disclosure depend on the detector, so re-sweep "
                              "with the one the headline runs will use.")
    parser.add_argument("--routing-score", choices=("rrf_top", "dense_max"), default="rrf_top",
                        help="dense_max + --slot-split even_total sweeps option B (Table 1y).")
    parser.add_argument("--slot-split", choices=("per_paradigm", "even_total"), default="per_paradigm")
    parser.add_argument("--out", default="results/routing_sweep.csv")
    parser.add_argument("--plot", default="results/routing_sweep.png")
    args = parser.parse_args()

    chunks = load_corpus(args.corpus)
    items = load_evalset(args.questions)
    print(f"Dev split: {len(items)} items (not the frozen test split -- see spec.md Decision 2).")

    if args.conflict_detector == "llm" and args.budget_usd is None:
        raise SystemExit("--conflict-detector llm is billed: pass --budget-usd.")
    budget = BudgetTracker(args.budget_usd) if args.budget_usd is not None else None
    llm_provider = args.llm_provider if args.conflict_detector == "llm" else ""

    lexicon = load_lexicon(args.lexicon)
    transcripts = _biased_transcripts(items, lexicon)

    observed = _observed_top_scores(chunks, items, transcripts, args.backend, args.model, args.k_per_paradigm)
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
            rows.append(_run_point(chunks, items, transcripts, args.backend, args.model,
                                    args.k_per_paradigm, relative_pct, absolute_min,
                                    args.conflict_detector, llm_provider, budget,
                                    args.routing_score, args.slot_split))

    generic_rag_point = _generic_rag_baseline(chunks, items, transcripts, args.backend, args.model,
                                              args.k_per_paradigm, args.conflict_detector,
                                              llm_provider, budget)
    print(f"generic_rag baseline (no threshold, single point): "
          f"blend={generic_rag_point['silent_blending_rate']:.1f}  "
          f"false-disc={generic_rag_point['false_disclosure_rate']:.1f}")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {out_path}")
    if budget is not None:
        print(f"API spend: ${budget.spent_usd:.4f} across {budget.calls} calls.")

    baseline_path = out_path.with_name(out_path.stem + "_generic_rag_baseline.csv")
    with baseline_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(generic_rag_point))
        writer.writeheader()
        writer.writerow(generic_rag_point)
    print(f"Wrote {baseline_path}")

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

        # The tradeoff curve Vizuara asked for: silent_blending_rate alone is
        # gameable by over-disclosing, so plot it against its required
        # companion across the whole threshold grid, not one operating
        # point. If paradigm_aware's curve sits below (and/or left of)
        # generic_rag's single point on both axes, that's a result that
        # can't be cherry-picked away by picking a flattering threshold.
        tradeoff_path = Path(args.plot).with_name(Path(args.plot).stem + "_tradeoff.png")
        fig2, ax2 = plt.subplots(figsize=(6, 5))
        for relative_pct in RELATIVE_GRID:
            subset = [r for r in rows if r["relative_pct"] == relative_pct]
            ax2.plot([r["false_disclosure_rate"] for r in subset],
                     [r["silent_blending_rate"] for r in subset],
                     marker="o", label=f"relative_pct={relative_pct}")
        ax2.scatter([generic_rag_point["false_disclosure_rate"]],
                    [generic_rag_point["silent_blending_rate"]],
                    marker="*", s=200, color="black", zorder=5, label="generic_rag (no threshold)")
        ax2.set_xlabel("False disclosure rate (%) -- lower is better")
        ax2.set_ylabel("Silent blending rate (%) -- lower is better")
        ax2.set_title(f"Blending/false-disclosure tradeoff -- dev split, backend={args.backend}")
        ax2.legend(fontsize=7)
        ax2.grid(alpha=0.3)
        fig2.tight_layout()
        fig2.savefig(tradeoff_path, dpi=150)
        print(f"Wrote {tradeoff_path}")
    except ImportError:
        print("matplotlib not available, skipped the plots -- CSV still has every point.")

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
