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

## Phase 4b: Hybrid retriever. DONE
- [✓] Add `rank_bm25` to `requirements.txt`, install, confirm import works in
      the venv.
- [✓] Implement BM25 half: tokenizer consistent with `metrics.py`'s
      `_tokens()`, `BM25Okapi` over chunk texts, a `search(query, k)` that
      returns ranked chunk indices.
- [✓] Add `backend: "hybrid"` to `_Index` in `src/retrieve.py`: holds a BM25
      sub-index and a dense sub-index (reuse existing dense path), computes
      RRF over their top-10 lists. **Deviation from plan:** `k_rrf=60`
      (the textbook default) turned out to flatten all rank differences into
      noise at our ~9-13-chunk-per-paradigm scale — fixed to `k_rrf=1`.
      Caught and fixed before trusting any result; see
      `docs/experiments/log_template.md` Table 1b.
- [✓] Confirm `ParadigmAwareRetriever` and `MergedRetriever` both run
      unmodified on `backend: "hybrid"` — true, zero changes needed to
      either retriever class, both go through the same `_Index`.
- [✓] Run the pilot (16 items) on `hybrid` vs `tfidf` vs `dense`. Net result:
      silent blending improved a lot for paradigm_aware (37.5→12.5 at the
      time, pre-Phase-4c-threshold-fix), precision/recall roughly flat on
      their own — backend alone fixes disclosure, not over-citation. See
      Table 1b.

## Phase 4c: Threshold rule + dev-split sweep. DONE (operating point chosen, open issue flagged)
- [✓] Replace the single `routing_relative_threshold` in
      `ParadigmAwareRetriever` with two config-driven values:
      `retrieval.routing_relative_pct`, `retrieval.routing_absolute_min`
      (flattened to 2-level keys, not nested `routing:`, to stay compatible
      with `run_eval.py`'s no-PyYAML-required fallback parser). Keep
      requires both to pass (spec.md Decision 4).
- [✓] Write the sweep script (`src/sweep_routing.py`) that runs the dev split
      (all 16 pilot items) across a grid, computing paradigm precision/
      recall at each point. **Deviation from plan:** the original
      `relative_pct` grid (0.10-0.50, carried over from the mentor
      conversation) turned out to have *zero effect anywhere* — caught this
      before trusting the sweep, traced it to RRF scores (post `k_rrf=1`
      fix) clustering near the top of their range, re-derived the grid
      empirically (0.10-0.99, with signal only above ~0.70) before rerunning.
- [✓] Plot precision vs. recall across the grid (`results/routing_sweep.png`).
- [✓] Pick one operating point by hand: `relative_pct=0.70`,
      `absolute_min=0.8333` — best F1/precision in the sweep, recall 82.2,
      25% of answers cite all 3 paradigms (down from ~100% under the old
      rule). Written up with reasoning in
      `docs/experiments/log_template.md` Table 1c.
- [✓] Set the chosen values as the new defaults in `configs/default.yaml`,
      also switched `retrieval.backend` to `hybrid` (was still `tfidf`).

**Open issue raised by this fix, not yet resolved:** tightening the
threshold to fix precision pushed `silent_blending_rate` back up (hybrid +
old rule: 12.5% → hybrid + new rule: 37.5%). The old, over-inclusive rule
accidentally helped disclosure because citing all 3 paradigms nearly always
meant a genuine disagreement had both sides retrieved together to disclose;
a more selective retriever sometimes only pulls one side. This is a real
precision-vs-disclosure tension in the retrieval design, not a bug — needs a
team decision on whether to report it as a finding, pick a different
(higher-recall) operating point from the sweep table, or address it with a
retrieval change in a later phase (e.g. force a 2nd paradigm's retrieval
specifically when the query looks discordant-shaped). See
`docs/experiments/log_template.md` Table 1c for the full writeup —
this is flagged explicitly for rebuttal-period reference.

## Phase 4d: Keyword gate. DONE
- [✓] Add `PARADIGM_KEYWORDS: dict[str, list[str]]` to `src/retrieve.py`
      (separate from `safety.py`'s lists — spec.md Decision 5).
- [✓] Wire it into `ParadigmAwareRetriever.retrieve()`: a paradigm matched by
      keyword bypasses the Phase 4c threshold for that paradigm only (can't
      force hits that don't exist — see spec.md edge cases).
- [✓] Re-run the pilot, confirm items like q001 (ashwagandha + thyroid
      medicine) keep both paradigms even if the threshold alone would have
      dropped one. **Caught a test mistake before trusting the result:**
      checked the keyword match against raw `spoken_variant` text first and
      got zero hits on q001 ("ashwa gandha", split by ASR) — the real
      pipeline runs ASR lexicon repair before retrieval, so re-tested
      against the post-repair transcript and got the expected match.
      Triggered on 8/16 pilot items.

**Result on the pilot (hybrid backend, Phase 4c threshold + keyword gate):**
precision 80.0→82.2, recall 82.2→88.9, silent_blending_rate 50.0→37.5,
conflict_detection_f1 53.3→62.5 — all four moved the right direction
together. Partially claws back the silent-blending regression flagged as
open in Phase 4c (still above the 12.5 the degenerate old rule hit, but via
a principled drug/herb-name signal, not a loose score threshold). Full
writeup: `docs/experiments/log_template.md` Table 1d.

## Phase 4e: Recall@k table + wrap-up. DONE
- [✓] Run `recall_at_k` (from 4a) across `tfidf`, `bm25`-only, `dense`,
      `hybrid` backends, assemble into one small table. Added a standalone
      `backend="bm25"` option to `_Index` in `src/retrieve.py` for this (it
      previously only existed fused inside `hybrid`).
      Result: hybrid ties dense's ceiling (100% recall@3/@5) while keeping
      BM25's exact-match edge at k=1 (73.3 vs tfidf's 60.0) — matches the
      reasoning that motivated choosing hybrid in the first place (Decision
      3). See `docs/experiments/log_template.md` Table 1e.
- [✓] Log the full Phase 4 run (backend = hybrid, tuned threshold, keyword
      gate on) into `docs/experiments/log_template.md`, clearly marked as
      the pilot/dev set, not the frozen test set.
- [✓] Update `requirements.md` Phase 4 status from "IN PROGRESS" to "DONE",
      with the final numbers and the operating point chosen.
- [✓] Confirm nothing in Phase 4 touched or depended on a frozen test split
      — confirmed, there isn't one yet; Phase 7 creates it later and should
      re-check the routing threshold once it does (noted as a caveat
      throughout, not forgotten).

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
