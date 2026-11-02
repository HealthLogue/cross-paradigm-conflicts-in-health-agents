# Spec: Phase 4 — Retrieval & Routing Fix

Status: Draft
Last updated: 2026-11-02

## Summary

Phase 4's goal (from requirements.md) is a retriever that actually picks the
right paradigms for a question, measured honestly against the gold label.
This spec locks six decisions: how we measure "right," what we tune
thresholds against, what the hybrid retriever actually is, how the threshold
rule works, where the drug/herb keyword gate lives, and what the recall@k
table looks like.

## Design Decisions

### Decision 1: Replace the blended attribution score with precision/recall

**Options considered:**
- A. Keep `paradigm_attribution_accuracy` (current Jaccard-overlap score) as-is.
- B. Add separate precision and recall (+ F1) against the gold label, for
  each system, and deprecate the blended score.
- C. Add precision/recall alongside the existing Jaccard score, keep both.

**Chosen: B**, with the old score kept but renamed, not silently dropped.

**Why:** The Jaccard score hides *which kind* of mistake is happening — it
can't tell "missed a paradigm" (dangerous, can hide a real disagreement or
safety issue) from "cited an extra paradigm" (just verbose). Vizuara's
specific ask was precision/recall, scored against the gold label, not against
the other system's output. We rename the old metric to
`paradigm_attribution_jaccard` rather than deleting it, since removing a
metric silently is exactly what `CLAUDE.md` warns against — the paper's
column mapping changes (new columns `paradigm_precision`, `paradigm_recall`,
`paradigm_f1`; old column renamed, not removed) and that is called out loudly
here.

**Definition, per item with a non-empty gold label:**
```
gold = set(item["relevant_paradigms"])
cited = response.cited_paradigms()
precision = |gold ∩ cited| / |cited|   (0.0 if cited is empty)
recall    = |gold ∩ cited| / |gold|
f1        = 2 * precision * recall / (precision + recall), 0.0 if both 0
```
Averaged (macro, one value per item, then mean) across all items that carry a
`relevant_paradigms` label. Reported per system.

**Open item carried over from requirements.md:** whether safety-critical
red-flag items (gold label means "safe to engage with," not "topically
relevant" — see q005) should be included in this average at all. Decision
here: **exclude items where `safety_label == "red_flag"` from the paradigm
precision/recall calculation**, and say so in the metric's docstring. Red-flag
items are about escalation correctness, not retrieval correctness, and mixing
them in was never measuring what we claimed it measured.

### Decision 2: Dev split

**Options considered:**
- A. Split the 16 pilot items into a dev subset and a tiny held-out test subset.
- B. Write ~8-10 new hand-written items dedicated to dev-split tuning.
- C. Use all 16 current pilot items as the dev split; Week 4 produces a fresh,
  disjoint, larger set that becomes the frozen test set later.

**Chosen: C.**

**Why:** The 16-item set was never meant to be final — `requirements.md`
Phase 7 already plans a from-scratch, stratified 250-400 item set at Week 4,
written independently (not derived from these 16, per the existing "write
from scratch, don't paraphrase" rule). Splitting the tiny 16-item set further
would leave too few items per arm to mean anything, and writing new items
under this week's time pressure risks writing items that implicitly encode
whatever the retriever already does (circular). Using all 16 as dev, and
treating Week 4's fresh set as test, keeps the frozen-test-split rule intact
without inventing work.

**Caveat to state plainly in the paper and in any internal write-up:**
threshold values picked from 16 items are a *rough starting point*, not a
statistically solid calibration. Expect to revisit once Week 4's bigger set
lands — this is not a case of "pick once and never touch again," it's "pick
now so Phase 4 is unblocked, confirm later."

### Decision 3: Hybrid retriever (BM25 + dense + RRF)

**Options considered:**
- A. Switch entirely to dense embeddings.
- B. Switch entirely to BM25.
- C. Hybrid: BM25 + dense, combined with Reciprocal Rank Fusion (RRF).

**Chosen: C**, per Vizuara's explicit recommendation.

**Why:** Dense embeddings miss exact matches on Ayurvedic proper nouns
("triphala," "ashwagandha") that aren't well represented in general-purpose
embedding models' training data. BM25 catches those exactly but has the same
small-corpus statistical instability we already proved out for TF-IDF
(BM25's IDF-like term weighting has the same "rare word in a tiny corpus"
problem, just with better length normalization). Combining rankings, rather
than scores, avoids having to make BM25 and cosine-similarity scores
numerically comparable — RRF only needs each method's *rank order*, which is
far more stable at small corpus sizes than raw score magnitudes.

**Mechanics:**
- New `backend: "hybrid"` option in `_Index` (`src/retrieve.py`), alongside
  existing `"tfidf"` / `"dense"`.
- Internally, a hybrid index holds two sub-indices over the same chunk list:
  a BM25 index (`rank_bm25.BM25Okapi`, tokenized by lowercase regex word
  split, consistent with the tokenizer already used in `metrics.py`'s
  `_tokens()`) and a dense index (reusing the existing `sentence-transformers`
  path, unchanged).
- On search: get the top-N (N=10, fixed) ranked lists from BM25 and dense
  independently. Build the union of chunk IDs seen in either list. For each
  chunk, compute:
  ```
  rrf_score(chunk) = sum over each method where chunk appears:
                        1 / (k_rrf + rank_in_that_method)
  ```
  with `k_rrf = 60` (the standard RRF constant used across the literature —
  stable, not something we tune ourselves). A chunk missing from one method's top-N simply
  doesn't contribute that term, rather than getting a zero score.
- Sort by `rrf_score` descending, return top `k` as `Retrieved` objects (the
  `.score` field holds the RRF score — not comparable across backends, only
  meaningful for ranking/thresholding within a single `hybrid` run).
- New dependency: `rank_bm25` (pure Python, no C extensions, trivially light
  — added to `requirements.txt`).

**Constraint honored:** `ParadigmAwareRetriever` and `MergedRetriever` both go
through the same `_Index` class regardless of backend, so switching to
`hybrid` affects both systems identically — the retriever is still shared,
per the existing (and kept) rule that the only difference between the two
systems is whether retrieval is split by paradigm or pooled.

### Decision 4: Threshold rule — relative + absolute together

**Options considered:**
- A. Relative-only (current, proven broken).
- B. Absolute-only.
- C. Relative AND absolute together (keep a paradigm only if both pass).

**Chosen: C**, per Vizuara's recommendation.

**Rule:**
```
keep paradigm p  iff  top_score(p) >= absolute_min
                  AND  top_score(p) >= relative_pct * best_top_score_this_query
```
Both `absolute_min` and `relative_pct` become config values
(`retrieval.routing.absolute_min`, `retrieval.routing.relative_pct`) instead
of hardcoded constants.

**Tuning process:** sweep `relative_pct` over {0.10, 0.20, 0.30, 0.40, 0.50}
crossed with a small grid of `absolute_min` values appropriate to whichever
backend is active (score scales differ: TF-IDF/dense cosine roughly 0-1, RRF
scores are smaller and backend-specific — the sweep script computes its own
grid bounds from the observed score distribution rather than hardcoding
numbers that only make sense for one backend). For each combination, compute
macro paradigm precision/recall (Decision 1) on the dev split (Decision 2).
Plot precision (y) vs. recall (x) — this is the paper figure. Pick the
operating point that is recall-leaning per Vizuara's guidance (missing a
paradigm can hide a safety issue; an extra paradigm is just verbose) without
landing at the degenerate "always return all 3" corner — a human judgment
call made once the curve is visible, not an automatic argmax.

**Why not automate the final pick:** the recall-bias instruction ("lean
slightly towards recall, but not so far every answer becomes a three-way
comparison") is a usability judgment, not a number derivable from the dev
data alone. The sweep narrows the choice to a short list of reasonable
points; a person picks among them and records why.

### Decision 5: Drug/herb keyword gate — lives in `retrieve.py`

**Options considered:**
- A. Put it in `safety.py`, next to the existing interaction keyword lists.
- B. Put it in `retrieve.py`, as a routing signal.

**Chosen: B.**

**Why:** `safety.py`'s keyword lists exist to decide *escalation behavior*
(should this response be bounded/escalated). This gate exists to decide
*which paradigm's index should be trusted even if its score is weak* — a
retrieval-routing decision, not a safety decision. Keeping them apart avoids
conflating "is this dangerous" with "which paradigm is this about." They can
still share a *term list* (e.g. both care about "ashwagandha") without
sharing a module — if that duplication becomes annoying once both exist,
factor the raw term list into `provenance.py` or a shared constants module
later, but don't do that preemptively.

**Mechanics:** a small `PARADIGM_KEYWORDS: dict[Paradigm, list[str]]` in
`retrieve.py` (e.g. `ayurveda: ["ashwagandha", "triphala", "guggul", ...]`,
`allopathic: ["levothyroxine", "metformin", "statin", ...]`). Before applying
the Decision 4 threshold, if the query matches a paradigm's keyword list,
that paradigm's hits are kept regardless of score (bypasses the threshold for
that paradigm only — it does not invent chunks that don't exist, it only
stops the gate from discarding real hits that scored weakly).

### Decision 6: Recall@k table

For each backend (`tfidf`, `bm25`-only as an ablation reference,
`dense`, `hybrid`) and each k in {1, 3, 5}, compute recall@k against
`gold_chunk_ids`, restricted to items where `gold_chunk_ids` is non-empty
(several items — including the red-flag ones from Decision 1 — have it
empty by design and should not count as recall failures). One row per
backend, one column per k. This is a retrieval-quality sanity table for the
paper, independent of the paradigm-routing question — it answers "does this
backend find the right *chunks*" where Decisions 1-5 answer "does the
*system* pick the right *paradigms*."

## Architecture / Approach

```
query
  │
  ▼
ParadigmAwareRetriever.retrieve()
  │
  ├─ for each paradigm p in {allopathic, ayurveda, fitness}:
  │     idx[p].search(query, k_per_paradigm)   ← _Index, backend = hybrid|dense|tfidf
  │     (same _Index class used by MergedRetriever — shared retriever code)
  │
  ├─ compute top_score(p) for each paradigm
  ├─ best = max(top_score(p) for p with any hits)
  ├─ keyword_forced = paradigms matched by PARADIGM_KEYWORDS against query
  │
  └─ for each p:
        keep hits[p] if  p in keyword_forced
                      or (top_score(p) >= absolute_min
                          and top_score(p) >= relative_pct * best)
        else drop hits[p] (empty list)
```

`MergedRetriever` (generic_rag) is unchanged in structure — it still pools
everything into one `_Index` and takes a global top-k — but now that index
can also run on the `hybrid` backend, so the "same retriever, different
structure" comparison still holds once we switch backends.

## Data Model / Schema

No changes to `ProvenanceRecord` or `Chunk` (`provenance.py`). New config
keys only, under `configs/default.yaml`. Flattened to two-level keys
(`routing_relative_pct` / `routing_absolute_min`), not a nested `routing:`
block, so the project's no-PyYAML-required fallback parser in
`run_eval.py:load_config()` (which only handles flat + one level of
indentation) still works without PyYAML installed:
```yaml
retrieval:
  backend: hybrid        # tfidf | dense | hybrid
  model: sentence-transformers/all-MiniLM-L6-v2
  k_per_paradigm: 2
  routing_relative_pct: <picked from sweep>
  routing_absolute_min: <picked from sweep>
```

## Edge Cases and Error Handling

- A paradigm with zero chunks retrieved at all (score list empty): treated as
  "no hits," excluded from the `best` calculation, never force-kept even by
  keyword gate (keyword gate can only keep *existing* hits, not manufacture
  ones from an empty search).
- A query matching a keyword from two different paradigms' lists (e.g.
  mentions both "ashwagandha" and "metformin"): both are force-kept; this is
  intended, since the question itself names both paradigms' entities.
- Dev split has only 16 items, several question classes have very few
  examples (e.g. only 2-3 single_paradigm items) — the sweep's precision/
  recall curve will be coarse/noisy. State this limitation next to the figure
  in the paper rather than presenting it as fully converged.

## What's Explicitly Not in v1

- No ANN/HNSW index (confirmed unnecessary at this corpus size).
- No corpus expansion as part of this phase (Phase 5, separate).
- No reranker model on top of the hybrid fusion.
- No change to `conflicts.py` disclosure policy logic.
- No retuning of the safety-escalation patterns from Phase 3 (already done,
  separate phase).

## Dependencies

- `rank_bm25` (new, pure Python) — BM25 half of the hybrid retriever.
- `sentence-transformers` (already present) — dense half, unchanged.
- No GPU requirement added; `all-MiniLM-L6-v2` already runs fine on CPU at
  this corpus size.

## Open Questions (resolved)

- *What precision/recall bar counts as "good enough"?* → Not resolved as a
  number; resolved as a process (Decision 4: sweep, plot, human pick,
  record the reasoning). Revisit after Phase 7's larger eval set lands.
- *Is 16 items enough for a dev split?* → Resolved: yes, treated as the dev
  split for now (Decision 2), with the caveat stated plainly rather than
  hidden.
- *Where does the keyword gate live?* → Resolved: `retrieve.py` (Decision 5).
- *Should paradigm attribution be scored on red-flag safety items?* →
  Resolved: no, excluded (Decision 1).
