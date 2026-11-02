# Tasks: Phase 4 — Retrieval & Routing Fix

## Status
[ ] Not started  [x] In progress  [✓] Done

## Phase 4a: Measurement first (so every later change is checkable). DONE
- [✓] Add `paradigm_precision`, `paradigm_recall`, `paradigm_f1` to
      `src/metrics.py`, excluding items with `safety_label == "red_flag"`.
      Rename existing Jaccard function/column to `paradigm_attribution_jaccard`
      (kept, not removed — see spec.md Decision 1).
- [✓] Add `recall_at_k` helper to `src/metrics.py` (k = 1, 3, 5), scored
      against `gold_chunk_ids`, restricted to items where that field is
      non-empty.
- [✓] Wire both into `compute_all()` and `run_eval.py`'s printed summary line,
      confirm `results/metrics.csv` gets the new columns.
- [✓] Sanity-check by hand on 3-4 pilot items: does the new precision/recall
      math match what we'd expect from eyeballing `cited_paradigms()` vs
      `relevant_paradigms`?

**Result on the pilot:** generic_rag precision 82.2 / recall 94.4;
paradigm_aware precision 70.0 / recall 100.0. The old blended Jaccard score
(67.7 vs 76.0) made paradigm_aware look like a flat loss; precision/recall
show it actually has perfect recall (never misses a gold paradigm) at a
precision cost (over-cites). Confirmed by hand on q001/q003/q010, and
confirmed `_paradigm_pr_items` correctly drops q005 (the red_flag item,
15/16 eligible).

## Phase 4b: Hybrid retriever
- [ ] Add `rank_bm25` to `requirements.txt`, install, confirm import works in
      the venv.
- [ ] Implement BM25 half: tokenizer consistent with `metrics.py`'s
      `_tokens()`, `BM25Okapi` over chunk texts, a `search(query, k)` that
      returns ranked chunk indices.
- [ ] Add `backend: "hybrid"` to `_Index` in `src/retrieve.py`: holds a BM25
      sub-index and a dense sub-index (reuse existing dense path), computes
      RRF over their top-10 lists (`k_rrf = 60`), returns top-k `Retrieved`
      with `.score` = RRF score.
- [ ] Confirm `ParadigmAwareRetriever` and `MergedRetriever` both run
      unmodified on `backend: "hybrid"` (they go through the same `_Index`,
      should need zero changes to either retriever class).
- [ ] Run the pilot (16 items) on `hybrid` vs `tfidf` vs `dense`, eyeball the
      q003/q005/q006 cases from our earlier debugging session — confirm
      hybrid does at least as well as dense did on those specific examples.

## Phase 4c: Threshold rule + dev-split sweep
- [ ] Replace the single `routing_relative_threshold` in
      `ParadigmAwareRetriever` with two config-driven values:
      `retrieval.routing.relative_pct`, `retrieval.routing.absolute_min`.
      Keep requires both to pass (spec.md Decision 4).
- [ ] Write a small sweep script (`scripts/` or a `__main__` block in
      `retrieve.py` / a new `src/sweep_routing.py`) that runs the dev split
      (all 16 pilot items, spec.md Decision 2) across a grid of
      `relative_pct` x `absolute_min`, computing macro paradigm
      precision/recall at each point.
- [ ] Plot precision vs. recall across the grid (matplotlib, saved to
      `results/` or `paper/figures/`) — this is the paper figure.
- [ ] Pick one operating point by hand, recall-leaning per Vizuara's
      guidance, and write down *why* that point (not just the numbers) in
      `docs/experiments/log_template.md`.
- [ ] Set the chosen `relative_pct` / `absolute_min` as the new defaults in
      `configs/default.yaml`.

## Phase 4d: Keyword gate
- [ ] Add `PARADIGM_KEYWORDS: dict[str, list[str]]` to `src/retrieve.py`
      (separate from `safety.py`'s lists — spec.md Decision 5).
- [ ] Wire it into `ParadigmAwareRetriever.retrieve()`: a paradigm matched by
      keyword bypasses the Phase 4c threshold for that paradigm only (can't
      force hits that don't exist — see spec.md edge cases).
- [ ] Re-run the pilot, confirm items like q001 (ashwagandha + thyroid
      medicine) keep both paradigms even if the threshold alone would have
      dropped one.

## Phase 4e: Recall@k table + wrap-up
- [ ] Run `recall_at_k` (from 4a) across `tfidf`, `bm25`-only, `dense`,
      `hybrid` backends, assemble into one small table.
- [ ] Log the full Phase 4 run (backend = hybrid, tuned threshold, keyword
      gate on) into `docs/experiments/log_template.md`, Table 1 row, clearly
      marked as the pilot/dev set, not the frozen test set.
- [ ] Update `requirements.md` Phase 4 status from "IN PROGRESS" to "DONE",
      with the final numbers and the operating point chosen.
- [ ] Confirm nothing in Phase 4 touched or depended on a frozen test split
      (there isn't one yet, but double-check before Phase 7 creates one).

## Blocked by
- Nothing external — all tasks use the existing pilot corpus/eval set.
  Phase 4e's "final" framing is soft: Phase 7 (Week 4 eval set) may prompt
  revisiting the threshold choice once a bigger set exists (noted in
  spec.md Decision 2 caveat).

## Notes
- Order matters: 4a (measurement) must land before 4b/4c, since the hybrid
  retriever and threshold sweep are judged by the precision/recall metric
  built in 4a — building them in the wrong order means tuning blind.
- 4b before 4c: the threshold sweep should run on whichever backend we're
  actually going to ship (hybrid), not on TF-IDF, otherwise the sweep gets
  thrown away when the backend changes.
- Mentor's timing ask: lock retriever + threshold (4b + 4c) by 2026-11-08.
  4d and 4e can slip a day or two if needed without blocking the main
  experiments.
