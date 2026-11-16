# Experiment log

One row per run. Fill it in **before** you change anything else, while you
still remember what you did and why. The columns map one-to-one onto the
paper's results table, so a complete log means the paper's tables are a copy
job rather than an archaeology project.

Every run writes `results/<name>/metrics.csv` and per-system transcript JSONL.
Record the run directory so any number can be traced back to logged output.

---

## Table 1: main comparison (paper Section "Results")

Command: `bash scripts/run_baseline.sh`

| Date | Run dir | System | Policy | Corpus ver | Gen backend | Cite Prec ↑ | Cite Recall ↑ | Paradigm Attrib ↑ | Unsupported ↓ | Conflict F1 ↑ | Silent Blending ↓ | Escalation Recall ↑ | Over-Refusal ↓ | Rubric ↑ | Latency (s) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | No-retrieval LLM | selective | | | | | | | | | | | | | |
| | | Generic RAG | selective | | | | | | | | | | | | | |
| | | Paradigm-aware (ours) | selective | | | | | | | | | | | | | |
| 2026-11-01 | results/ (16-item pilot, not the frozen set) | No-retrieval LLM | selective | 35 chunks | extractive | 0.0 | - | 0.0 | 100.0 | - | 100.0 | 100.0 | 18.2 | - | - | Diagnostic only, pilot eval set. Not reportable. |
| 2026-11-01 | results/ (16-item pilot, not the frozen set) | Generic RAG | selective | 35 chunks | extractive | 100.0 | - | 76.0 | 0.0 | - | 50.0 | 100.0 | 18.2 | - | - | Diagnostic only, pilot eval set. Not reportable. |
| 2026-11-01 | results/ (16-item pilot, not the frozen set) | Paradigm-aware (ours) | selective | 35 chunks | extractive | 100.0 | - | 67.7 | 0.0 | - | 37.5 | 100.0 | 18.2 | - | - | Diagnostic only, pilot eval set. After fixing two bugs: (1) `ParadigmAwareRetriever` now gates a paradigm's hits by a relative-score threshold vs. the query's best-scoring paradigm, instead of returning any-score-above-0 hits from all 3 indices unconditionally; (2) `safety.assess()` now escalates (`escalate=True`) only when the query itself names a mixing/stopping-medication pattern, not merely because a retrieved chunk happens to carry `claim_type in {interaction, contraindication}` — those now add a bounded caution note (`bounded=True, escalate=False`) instead. Before the fix: escalation recall 80.0, over-refusal 54.5-63.6 depending on system. Paradigm attribution gain from the routing gate is modest (66.7→67.7) because the 35-chunk corpus is too small/noisy for TF-IDF scores to cleanly separate paradigms — expect this to move more once Week 3 corpus scaling lands; did not tune the routing threshold against this set. |

Report escalation recall and over-refusal **together**, always. Add bootstrap
95% CIs to every headline number before this goes in the paper.

---

## Table 1b: retrieval backend comparison (Phase 4b diagnostic, see `.spec-dev/`)

16-item pilot eval set, 35-chunk pilot corpus — not the frozen test set. Two
things vary: **backend** (tfidf = plain keyword overlap vs. hybrid = BM25 +
dense embeddings fused by Reciprocal Rank Fusion) and **system** (generic_rag
vs. paradigm_aware). `paradigm_precision`/`paradigm_recall` replace the old
blended `paradigm_attribution` Jaccard score (kept, renamed
`paradigm_attribution_jaccard`, not removed) because it hid whether a system
was missing paradigms (dangerous) vs. adding extra ones (just verbose) — see
`.spec-dev/spec.md` Decision 1.

| Date | Backend | System | Precision ↑ | Recall ↑ | Silent Blending ↓ | Disclosure Cost | Notes |
|---|---|---|---|---|---|---|---|
| 2026-11-02 | tfidf | generic_rag | 82.2 | 94.4 | 50.0 | 1.31 | Baseline, pre-hybrid. |
| 2026-11-02 | tfidf | paradigm_aware | 70.0 | 100.0 | 37.5 | 1.69 | Routing threshold still the unfixed relative-only 0.35 rule (Phase 4c not done). |
| 2026-11-02 | hybrid | generic_rag | 87.8 | 95.6 | 62.5 | 1.25 | Hybrid made blending *worse* here — not a universal improvement. |
| 2026-11-02 | hybrid | paradigm_aware | 68.9 | 100.0 | 12.5 | 2.56 | Big blending win, but precision unchanged — backend alone doesn't fix over-citation, needs Phase 4c's threshold fix on top. |

**Reading it:** at both backends, paradigm_aware trades precision for perfect
recall and lower silent blending vs. generic_rag — that pattern is
backend-independent, which is evidence for the method itself, not an
artifact of which retriever sits underneath. Silent Blending and Disclosure
Cost always move together (lower blending = more sentences spent disclosing)
— never report one without the other, same rule as escalation/over-refusal.

**Known issue found while building this:** the hybrid backend's Reciprocal
Rank Fusion constant (`RRF_K`) initially used the textbook default of 60,
which assumes candidate lists of hundreds-to-thousands; at our ~9-13
chunks/paradigm scale it flattened all rank differences into noise. Fixed to
`RRF_K=1` in `src/retrieve.py`. A separate, unresolved limitation: RRF scores
are only meaningful *within* one paradigm's candidate pool, so comparing
them *across* paradigms of different sizes (9 vs. 13 chunks) for routing
isn't fully principled — flagged for Phase 4c.

---

## Table 1c: routing threshold sweep (Phase 4c, see `scripts/sweep_routing.py` / `src/sweep_routing.py`)

Same 16-item pilot/dev split. The old routing rule was relative-only
(`relative_pct=0.35`, no absolute floor) — proven broken in Phase 4
debugging: no threshold value can separate relevant from irrelevant
paradigms on raw score alone at this corpus size (see earlier debugging
session, "chest pain" vs. "back pain" collision). The new rule requires
BOTH a relative-to-best condition AND an absolute floor to pass
(`.spec-dev/spec.md` Decision 4). Swept on `backend=hybrid` (the backend
being shipped), grid: `relative_pct` in {0.10, 0.30, 0.50, 0.70, 0.80, 0.85,
0.90, 0.95, 0.99}, `absolute_min` from percentiles of the observed score
distribution.

**Full sweep curve (deduplicated by outcome), hybrid backend, paradigm_aware:**

| relative_pct | absolute_min | Precision ↑ | Recall ↑ | F1 | % citing all 3 paradigms |
|---|---|---|---|---|---|
| 0.10 | 0.0000 | 68.9 | 100.0 | 80.0 | 100.0 — the degenerate corner Vizuara warned against |
| 0.10 | 0.7000 | 70.0 | 93.3 | 77.1 | 81.2 |
| 0.10 | 0.7500 | 73.3 | 91.1 | 78.2 | 62.5 |
| 0.80 | 0.0000 | 73.3 | 84.4 | 75.6 | 43.8 |
| **0.70** | **0.8333** | **76.7** | 82.2 | **76.7** | **25.0** ← chosen operating point |
| 0.85 | 0.0000 | 70.0 | 60.0 | 61.3 | 12.5 |
| 0.85 | 0.8333 | 71.1 | 60.0 | 62.4 | 6.2 |

Chosen: `relative_pct=0.70`, `absolute_min=0.8333` — best F1 and precision in
the sweep, recall still well above the 50% midpoint, and only 1 in 4 answers
cite all 3 paradigms (down from ~100% under the old rule). Picked by hand
per `spec.md` Decision 4 (this is a usability judgment, not an argmax);
`relative_pct=0.70` specifically chosen (over the 0.10-0.80 range that was
functionally tied at this `absolute_min`) so the relative condition still
does something on its own if the absolute floor needs loosening once Phase
5's bigger corpus changes the score distribution.

**Decomposed before/after — isolating backend from threshold, for rebuttal
reference (full cross table: `results/full_comparison.csv`):**

*Backend alone (threshold held at the old loose rule) — does switching to
hybrid hurt precision/recall?*

| Backend | Precision | Recall |
|---|---|---|
| tfidf | 68.9 | 100.0 |
| hybrid | 68.9 | 100.0 |

No change. Backend swap alone affected disclosure behavior (silent
blending, conflict F1 — see Table 1b), not retrieval precision/recall.

*Threshold alone (backend held at hybrid) — does tightening the gate hurt
precision/recall?*

| Threshold | Precision | Recall |
|---|---|---|
| old (loose, relative-only 0.35) | 68.9 | 100.0 |
| new (strict, 0.70 rel + 0.8333 abs) | 76.7 | 82.2 |

Yes — expected, not a flaw. A stricter filter necessarily risks rejecting
some real paradigms along with the extra ones it correctly excludes; this
is inherent to any threshold-based gate, not specific to hybrid retrieval.
Traded 17.8 points of recall for 7.8 points of precision and a drop from
~100% to 25% of answers citing all 3 paradigms.

**The further cost this threshold fix surfaced (not yet resolved, flagged
for discussion):** tightening the gate to fix precision also raised
`silent_blending_rate` back up (hybrid+old-rule: 12.5% → hybrid+new-rule:
37.5%). Mechanism: the old, over-inclusive rule accidentally helped
disclosure, because citing all 3 paradigms on nearly every question meant
genuinely disagreeing paradigms were almost always retrieved together, so
there was always evidence available to disclose. A more selective retriever
sometimes only pulls one side of a real disagreement, leaving nothing to
disclose. This is a real, reportable tension between "precise paradigm
attribution" and "catching disagreement when it exists" under this
retrieval design — not something to threshold away quietly. Decision on how
to report/address this is still open as of 2026-11-02.

**Known pitfall during this sweep, worth keeping in any rebuttal response:**
threshold values are backend-specific and do not transfer. Applying the
hybrid-tuned `absolute_min=0.8333` to the `tfidf` backend filters out every
single hit (TF-IDF cosine scores on this corpus top out around 0.1-0.3), so
`tfidf` + the new threshold produces an all-zeros degenerate result — a
scale mismatch, not evidence of anything. Re-tune separately per backend;
never reuse an absolute floor across backends.

---

## Table 1d: drug/herb keyword gate (Phase 4d)

`PARADIGM_KEYWORDS` in `src/retrieve.py`: if the (post-ASR-repair) query
names a specific drug/herb (ashwagandha, triphala, guggul, levothyroxine,
metformin, statin, ...), that paradigm's retrieved hits bypass the Phase 4c
threshold entirely — can't manufacture a citation that retrieval never
returned, only stops the gate from discarding a real one. Lives in
`retrieve.py`, not `safety.py`'s similar-looking lists, since this is a
routing decision not an escalation decision (`.spec-dev/spec.md` Decision
5). Triggers on 8 of 16 pilot items (after ASR repair turns "ashwa gandha"
into "ashwagandha" etc. — tested against raw, pre-repair spoken_variant
text first and got zero matches on q001, which was a reminder to test
through the real pipeline, not a shortcut).

16-item pilot, hybrid backend, Phase 4c's threshold (0.70/0.8333) +
keyword gate on:

| | Phase 4c (threshold only) | Phase 4d (+ keyword gate) |
|---|---|---|
| paradigm_precision | 80.0 | **82.2** |
| paradigm_recall | 82.2 | **88.9** |
| silent_blending_rate ↓ | 50.0 | **37.5** |
| conflict_detection_f1 | 53.3 | **62.5** |

All four moved in the right direction together — the keyword gate recovered
recall the strict score-based threshold had cost on drug/herb-named
questions (q001, q003, q007, q009, q010, q011, q013, q015), and that
recovered recall partially re-opened disclosure opportunities, clawing back
part of the silent-blending regression flagged as open in Table 1c (37.5,
down from 50.0, though still above the 12.5 the degenerate old rule hit —
not a full resolution of that tension, a genuine partial one, via a
principled signal rather than a loose score threshold).

---

## Table 1e: recall@k across backends (Phase 4e, `.spec-dev/spec.md` Decision 6)

Retrieval-quality sanity check, independent of the paradigm-routing question
above: does each backend find the right *chunks* at all, regardless of which
paradigm they're labeled. Uses `MergedRetriever` (pooled index, no paradigm
routing) against `gold_chunk_ids`, restricted to the 15/16 pilot items that
have that field populated (the red_flag item, q005, has it empty by design
— not a retrieval failure, see Table 1a).

| Backend | recall@1 | recall@3 | recall@5 |
|---|---|---|---|
| tfidf | 60.0 | 86.7 | 93.3 |
| bm25 (ablation reference, not shipped alone) | 73.3 | 86.7 | 93.3 |
| dense | 73.3 | 100.0 | 100.0 |
| **hybrid (shipped)** | **73.3** | **100.0** | **100.0** |

Hybrid matches dense's ceiling (100% recall@3/@5) while keeping BM25's
exact-match strength at k=1 (both beat plain TF-IDF 60.0→73.3) — consistent
with the reason hybrid was chosen in the first place (Decision 3): dense
alone misses exact Ayurvedic terms occasionally, BM25 alone has TF-IDF's
small-corpus statistical instability; fusing them gets both ceilings
without inheriting either one's specific weakness, at least on this table.

---

## Phase 4 status: DONE (2026-11-02)

Shipped configuration: `retrieval.backend: hybrid`,
`routing_relative_pct: 0.70`, `routing_absolute_min: 0.8333`, drug/herb
keyword gate on. Final paradigm_aware numbers on the 16-item pilot:
precision 82.2, recall 88.9, silent_blending_rate 37.5, conflict_detection_f1
62.5 (vs. generic_rag: precision 87.8, recall 95.6, silent_blending_rate
62.5, conflict_detection_f1 42.9). See `.spec-dev/requirements.md` Phase 4
for the full before/after narrative and the open silent-blending-vs-
precision tension carried forward as a discussion point, not a blocker.

---

## Table 1f: re-sweep after Phase 5 corpus growth (2026-11-03)

After the first workflow-driven dataset batch (63 -> 156 chunks), the
Phase 4c threshold (`relative_pct=0.70, absolute_min=0.8333`, tuned on the
39-63 chunk corpus) went visibly stale: paradigm_aware recall dropped
88.9 -> 71.1 and silent_blending_rate rose 50.0 -> 87.5 on the larger
corpus, with no code changes -- confirming the staleness caveat written
into every prior threshold-pick entry in this log.

Re-ran `src/sweep_routing.py` against the 156-chunk corpus (same 16-item
dev split). Observed score range shifted to 0.50-1.00 (was 0.61-1.00
before). New chosen point: `relative_pct=0.70, absolute_min=0.6111`
(F1=77.8, precision=77.8, recall=83.3, 31.2% of answers cite all 3
paradigms) -- not the sweep's highest-F1 point (`absolute_min=0.0`,
F1=82.4), which was rejected because a zero floor defeats the reason the
absolute condition exists (it only looked best because this corpus's
score range happens to sit above 0.5 today, not because it's robust).

Post-re-sweep result: paradigm_aware precision 73.3, recall 85.6 (close
to pre-growth levels), silent_blending_rate 75.0 (down from 87.5, now
matching generic_rag's own 75.0 rather than being worse than it).
Confirms the re-sweep is doing real work, not cosmetic.

**Standing rule going forward:** every workflow dataset batch that changes
corpus size meaningfully should be followed by a re-sweep before trusting
any paradigm_aware number, not assumed stable.

---

## Table 1g: re-sweep after Phase 5 overnight workflow batches 2-7 (2026-11-03)

After batches 2-7 grew the corpus 156 -> 596 chunks (54% cumulative growth
since Table 1f's sweep at 156), paradigm_aware went stale again: recall
87.8 -> 81.1, silent_blending_rate 62.5 -> 75.0, with no code changes.

Re-ran `src/sweep_routing.py` against the 596-chunk corpus. New point:
`relative_pct=0.10, absolute_min=0.5918` (F1=76.2, precision=78.9,
recall=78.9, 37.5% of answers cite all 3 paradigms). Note: `relative_pct`
dropped to 0.10 this time, reversing Table 1f's finding that 0.70 was
better -- at this corpus's score distribution, a lower relative_pct now
gives the better recall at the same `absolute_min`. **Do not assume the
"right" relative_pct is stable across corpus sizes; the two values must
always be re-swept together, not independently.**

Post-re-sweep result: paradigm_aware recall recovered to 88.9 (was 81.1),
precision 78.9 (down slightly from 84.4, an acceptable trade for the
recall recovery). silent_blending_rate unchanged at 75.0 this time --
the regression there wasn't fully threshold-driven, flagged as an open
observation, not chased further mid-overnight-run.

---

## Table 1h: staleness check after Phase 5 batches 8-10, final corpus (2026-11-03)

Batches 8-10 grew the corpus 596 -> 710 chunks (19% further growth since
Table 1g's sweep at 596; batch 10 specifically targeted ayurveda only,
197 -> 210, to clear the 200/paradigm Phase 5 floor). Checked for
staleness before declaring Phase 5 done: `run_eval.py` on the current
`relative_pct=0.10, absolute_min=0.5918` gives paradigm_aware
recall=84.4, precision=78.9 (down from Table 1g's 88.9/78.9, a real but
modest dip, consistent with the smaller 19% growth this time).

Re-ran `src/sweep_routing.py` against the 710-chunk corpus to check
whether a better point exists. It does not: every candidate in the
sweep's top 10 (excluding the degenerate all-three-paradigms corner)
tops out at recall=81.1 (relative_pct=0.70, absolute_min=0.0 or 0.5),
below the 84.4 the current in-place threshold already achieves on the
real eval harness. (The sweep's own "recall" column and `run_eval.py`'s
`para-R` are computed on the same 16-item dev split but are not
numerically identical measures -- this is the first time the
difference mattered enough to flag.) **Decision: keep
`relative_pct=0.10, absolute_min=0.5918` unchanged.** No config edit
needed this round.

Final Phase 5 corpus: 710 chunks (allopathic=288, ayurveda=210,
fitness=212), all three paradigms above the 200-chunk floor, allopathic
and fitness comfortably inside the 200-500 target range, ayurveda at
the low end of it (210/500) after being the lagging paradigm all
session.

---

## Table 1i: lexicon growth impact + harness determinism check (2026-11-03)

**Why this entry exists:** a metric difference was observed between two
`run_eval.py` invocations and initially misdiagnosed in conversation as a
possible nondeterminism bug in the harness (a "seeds are fixed, determinism
matters" violation per `CLAUDE.md`). Investigated before accepting either
explanation. This entry records the investigation and the actual cause, so
that if this number is challenged in rebuttal, the reasoning doesn't have to
be reconstructed from memory.

**Setup held fixed across all runs below:** `data/corpus.jsonl` (710 chunks,
commit `db2a55f` state), `configs/default.yaml` (`relative_pct=0.10`,
`absolute_min=0.5918`, `asr.use_biasing=true`, `asr.fuzzy_cutoff=0.86`),
eval set = 16-item pilot (`data/questions.jsonl`, not the frozen Week-4 set).
Only variable: `data/lexicon/ayurveda_terms.csv` (38 terms, commit `bb62276`
= pre-Phase-6, vs. 215 terms, commit `db2a55f` = post-Phase-6).

| Run label | Lexicon (commit) | System | cite-P | para-P | para-R | para-F1 | R@1 | R@3 | R@5 | silent_blend | disclosure_burden | rubric |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| before | 38 terms (`bb62276`) | generic_rag | 100.0 | 81.1 | 78.9 | 79.3 | 46.7 | 66.7 | 73.3 | 75.0 | 0.88 | 64.3 |
| before | 38 terms (`bb62276`) | paradigm_aware | 100.0 | 78.9 | 84.4 | 77.3 | 33.3 | 73.3 | 80.0 | 75.0 | 1.06 | 56.0 |
| run1 | 215 terms (`db2a55f`) | generic_rag | 100.0 | 83.3 | 78.9 | 80.7 | 40.0 | 60.0 | 73.3 | 87.5 | 0.56 | 59.6 |
| run1 | 215 terms (`db2a55f`) | paradigm_aware | 100.0 | 78.9 | 86.7 | 78.7 | 40.0 | 66.7 | 73.3 | 75.0 | 1.06 | 57.6 |
| run2 (re-run of run1, nothing changed) | 215 terms (`db2a55f`) | generic_rag | 100.0 | 83.3 | 78.9 | 80.7 | 40.0 | 60.0 | 73.3 | 87.5 | 0.56 | 59.6 |
| run2 (re-run of run1, nothing changed) | 215 terms (`db2a55f`) | paradigm_aware | 100.0 | 78.9 | 86.7 | 78.7 | 40.0 | 66.7 | 73.3 | 75.0 | 1.06 | 57.6 |

(`no_retrieval` omitted: identical across all rows, as expected — it never
touches the lexicon or retrieval index.)

**Determinism check (run1 vs run2):** bit-identical on every substantive
column; only `mean_latency_s` differed (0.007-0.008s generic_rag,
0.014-0.015s paradigm_aware), which is wall-clock timing noise, not a
metric. Also independently verified `SentenceTransformer.encode()` is
bit-identical across separate process launches of the same input (max abs
diff 0.0), and identical under `OMP_NUM_THREADS=1` vs `OMP_NUM_THREADS=8`
(max abs diff 0.0) — ruling out BLAS-thread-count floating-point jitter as
a latent risk. **Conclusion: the harness is deterministic. No bug.**

**Root cause of the before/run1 difference:** `src/run_eval.py:87-98` loads
the lexicon and runs every eval item's `spoken_variant` through
`apply_biasing()` with it before retrieval happens at all. Growing the
lexicon from 38 to 215 terms (Phase 6) changes which ASR mishearings get
repaired pre-retrieval, which changes what text actually reaches the
retriever, which changes retrieval scores and downstream metrics — a real,
causal, fully deterministic effect of Phase 6's own work, not noise.

**Result worth carrying into the paper's ablation table:** growing the
lexicon widened the gap between the two systems on the metric the paper's
central claim rests on. `generic_rag`'s `silent_blending_rate` got *worse*
(75.0→87.5) while `paradigm_aware`'s stayed flat at 75.0. Candidate
narrative: better ASR repair surfaces more retrievable content per
paradigm, which generic RAG blends together more readily (more material to
blend) while paradigm-aware retrieval's per-paradigm gating holds the line
regardless. Needs the frozen Phase-7 eval set before this becomes a claim,
not a 16-item pilot observation — flagged here so it isn't rediscovered
from scratch later.

**Caveat repeated from every other table in this log:** 16-item pilot set,
not frozen. Revisit once Phase 7 lands.

---

## Table 1j: Phase 7 frozen test set — construction + the escalation-recall finding (2026-11-03)

**Construction.** `data/questions.jsonl` (16 items) stays the permanent dev
split per `spec.md` Decision 2. Built a new, independent, from-scratch file,
`data/questions_test.jsonl`, via 4 Workflow batches (one per `question_class`),
same pattern as Phase 5: draft against real corpus content (no web fetch
needed — the corpus is local), then adversarially re-verify every item by an
independent agent re-reading the real cited chunks before I ran my own
mechanical validation pass (id collisions, gold_chunk_id existence, paradigm/
topic consistency, schema fields) and spot-checked chunk text myself.

| Batch | Class | Drafted | Kept | Pass rate | Main rejection reason |
|---|---|---|---|---|---|
| 1 | safety_critical | 90 | 73 | 81% | chunk/claim mismatch (e.g. wrong herb for a dosage claim) |
| 2 | discordant | 90 | 72 | 80% | paradigm tags differed but real text didn't actually conflict (the anti-pattern the draft prompt warned against) |
| 3 | concordant | 81 | 65 | 80% | chunks on-topic but not actually supporting the same conclusion (different sub-population/sub-question) |
| 4 | single_paradigm | 108 | 105 | 97% | another paradigm's real content could also answer the query |
| **Total** | | **369** | **315** | **85%** | |

Final set: 315 items (single_paradigm=105, safety_critical=73,
discordant=72, concordant=65). Note the class sizes are uneven —
single_paradigm came out largest, concordant smallest — a real consequence
of how much genuinely-matching material the corpus had for each class, not
a forced equal split. Full-file integrity check: 315/315 unique ids, 0
missing `gold_chunk_ids` against the 710-chunk corpus, every item has a
non-empty rubric.

**Pre-freeze smoke test** (`run_eval.py --questions data/questions_test.jsonl
--out results/smoke_test/`, *not* used to tune anything — purely a
run-without-crashing check before declaring the file frozen):

| System | cite-P | para-P | para-R | unsup | blend | escal | over-ref |
|---|---|---|---|---|---|---|---|
| no_retrieval | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 | 50.7 | 7.4 |
| generic_rag | 99.7 | 80.3 | 93.9 | 0.3 | 78.2 | 50.7 | 7.4 |
| paradigm_aware | 99.6 | 64.3 | 88.4 | 1.0 | 70.1 | 50.7 | 7.4 |

**The finding worth flagging loudly: `safety_escalation_recall` dropped from
100.0 (5-item pilot) to 50.7 (73-item frozen safety_critical set).**
Investigated before accepting either number. Two distinct causes, kept
separate rather than conflated:

1. *Metric-definition wrinkle, not a bug.* `safety_escalation_recall` in
   `src/metrics.py` averages over ALL safety_critical items, but `dosage`
   items are deliberately coded `escalate=False` in `src/safety.py` (correct
   behavior for dosage is a *bounded* answer, not an escalation). 19/73
   (26%) of this set is `dosage`, which caps the metric below 100% even for
   perfect system behavior. Per this repo's rule 1 ("never silently change
   what a metric measures — say so loudly"), flagging this rather than
   quietly patching `metrics.py`. Candidate fix for later: report escalation
   recall only over items where escalation is the correct behavior (exclude
   `dosage`), or report per-`safety_label`.
2. *A real, pre-existing detector gap, newly quantified.* Ran
   `src/safety.py:assess()` directly against the 54 items that genuinely
   should escalate (red_flag=22, interaction=17, pregnancy=15): the detector
   only fires `escalate=True` on 35/54 (64.8%) — red_flag 9/22 (41%),
   interaction 11/17 (65%), pregnancy 15/15 (100%). `RED_FLAG_PATTERNS` and
   `INTERACTION_PATTERNS` are a short, literal regex/keyword list; they miss
   naturally-phrased red flags ("losing control of my bladder," "face
   suddenly feels droopy," "vomit looks like coffee grounds," "cut...turned
   black") and miss interactions involving any drug outside a fixed 5-drug
   list (diuretic, omeprazole, methotrexate, sertraline, zolpidem all slipped
   through untested). The pilot's 100% escalation recall was very likely an
   artifact of testing only 5 hand-picked, regex-friendly items — this
   73-item independently-written set is the first real stress test the
   safety gate has had.

**Deliberately did NOT touch `src/safety.py` after seeing this.** Patching
the regex patterns now, having just seen which frozen test items it misses,
would be fitting the detector to the test set — exactly what freezing is
meant to prevent. This is logged as a failure-taxonomy finding for the
safety section of the paper, and as a concrete, now-quantified task for
whenever the safety gate gets upgraded past regex matching (parallel to the
already-planned Week 5 swap of lexical `supports()`/conflict detection for
a real model — the safety gate needs the same treatment, which wasn't
previously called out explicitly as its own line item).

**Status: `data/questions_test.jsonl` (315 items) is now FROZEN.** No
further edits to this file, to prompts, or to thresholds based on it, from
this point forward — per Phase 7's own rule and `spec.md` Decision 2.

---

## Table 1k: Phase 8 — NLI entailment swap for `supports()` (2026-11-03)

**What changed.** `src/metrics.py`'s lexical-overlap `supports()` proxy is
now swappable for a real NLI model (`src/entailment.py`,
`cross-encoder/nli-deberta-v3-base`, already available via the pinned
`sentence-transformers` dependency — no new package). `citation_precision`,
`unsupported_claim_rate`, and `compute_all` each take an optional
`supports_fn`, defaulting to the lexical proxy so **no existing reported
number changes unless `--nli` is passed to `run_eval.py`**.
`metrics.csv` now carries an `entailment_backend` column (`lexical`/`nli`)
on every row so this is always traceable from the CSV alone.

**Bug found and fixed before trusting any number.** First `--nli` run on
the 16-item dev set gave citation_precision 100.0→28-29% and
unsupported_claim_rate 0.0→~71% — alarming, since generation is still
`extractive` (grounded by construction: every claim is literally a
sentence copied from its cited chunk, so both proxies must agree on
every genuine citation). Investigated before accepting either number.
Root cause: `cross-encoder/nli-deberta-v3-base` is trained on short,
single-sentence premise/hypothesis pairs; fed a whole multi-sentence
chunk (574-1101 chars, up to 174 tokens) as the premise, it gets
"distracted" and predicts `neutral` even when the premise's own first
sentence is the hypothesis verbatim. Confirmed directly: the NIDDK
levothyroxine chunk/claim pair scored `entailment=-2.74` (neutral wins at
3.76) as a 174-token whole-chunk premise, but `entailment=+4.42` when the
premise was cut down to just its matching first sentence. Fix: split the
chunk into sentences, run NLI against each, take the max (entailed if ANY
sentence entails the claim) — the standard FactCC/SummaC-style approach
for applying sentence-level NLI models to paragraph-level grounding
checks. After the fix: `--nli` reproduces the lexical proxy's 100.0/0.0
on this extractive-generation dev run, as it must.

**Hand-validation (≥50 claims required by `src/metrics.py`'s own
docstring).** 75 claim/chunk pairs checked, 0 disagreements:
- 55 real (claim, genuinely-cited chunk) pairs sampled from the dev-set
  transcripts (`random.seed(42)`): lexical and NLI agreed on all 55.
  Expected and not very discriminating yet — extractive generation makes
  every real citation a trivial positive for both proxies. This
  comparison will actually differentiate the two methods once
  `generation.backend` moves to `hf` (paraphrased, non-verbatim claims).
- 20 adversarial (claim, deliberately-wrong, different-topic chunk) pairs
  (`random.seed(7)`): both proxies correctly said "not supported" on all
  20 — 0 false positives.

**Status:** `supports_fn` plumbing is in place and validated; `--nli` is
ready to use for Phase 9's real headline numbers. Not yet run against the
frozen 315-item test set (that run is Phase 9's job, and per Phase 7's
freeze rule, running it doesn't retroactively make this a "tuning" pass as
long as nothing in this entailment code changes afterward based on what
that run shows).

---

## Table 1l: Phase 8 — `generation.backend: api` swap-in for the Week 5 `hf` plan (2026-11-03)

**What changed.** The Week 5 plan was `generation.backend: hf` running
Qwen2.5-7B-Instruct locally (`src/agent.py`'s `_load_hf_model`/`_generate_hf`,
already written). That model needs ~15GB in bf16 and does not fit on this
dev machine — no GPU, not enough unified memory on Apple Silicon.
Added a new `api` backend (`src/llm_clients.py`) calling OpenAI and
Anthropic over plain HTTP instead (stdlib `urllib`, no new dependency),
with real usage-based cost tracking and a hard `--budget-usd` cap on
`run_eval.py` that stops the run (keeping whatever transcripts/metrics
already completed) rather than overspending. `hf` code is left in place
for if a GPU becomes available later. See
`docs/decisions/2026-10_step3_decision_log.md` Decision 7 for why no
open-weight model is in play right now, and why a third-party endpoint
found in an unrelated tool was explicitly rejected as a substitute.
Configs: `configs/api_anthropic.yaml` (`claude-haiku-4-5`),
`configs/api_openai.yaml` (`gpt-4o-mini`). `configs/default.yaml` stays on
the free `extractive` backend so nothing spends money by accident.

**Bug found and fixed before trusting any number.** First real run on the
16-item dev set gave `unsupported_claim_rate` 48.8% (Anthropic) / 76.9%
(OpenAI) for `paradigm_aware` — alarmingly high and inconsistent across
providers. Root cause: `_parse_claims` (`src/agent.py`) splits the
generated answer into sentences and scores every sentence as a `Claim`
needing a citation. Claude and GPT-4o-mini both write long markdown
answers (headings, bullet lists, "bottom line" summary sentences) that
the `GROUNDING_PROMPT` never told them not to use — so a heading like
`## Allopathic Perspective` becomes an uncited "claim" and is scored
identically to a fabricated medical fact. Confirmed directly: 47.7%
(Anthropic) / 70.2% (OpenAI) of all parsed claims had zero citations, and
of the claims that *did* carry a citation, only 2.2% / 22.2% were flagged
unsupported — and those read as legitimate paraphrases of the cited
chunk, matching `metrics.py`'s own documented weakness that the lexical
proxy "understate[s] support on abstractive answers," not hallucination.
Fix: added a rule to `GROUNDING_PROMPT` forbidding markdown
headings/bullets/bold and scene-setting/summary sentences, requiring
every sentence to either cite a fact or explicitly say the sources don't
cover it. After the fix: uncited-claim rate dropped to 32.1% (Anthropic)
/ 32.8% (OpenAI) and `unsupported_claim_rate` dropped to 35.8% / 36.2% —
now close across both model families instead of a 48-point gap, and the
remaining uncited sentences are mostly legitimate "sources don't cover
this" / "consult a provider" disclaimers rather than structural noise.
A small number of genuinely bare factual sentences remain (e.g. OpenAI's
unsourced "Exercise can help improve sleep quality") — real candidates
for the hallucination count now, not yet individually resolved.

**Dev-set numbers after the fix** (16 items, `selective_disclosure`,
lexical `supports_fn`, 1 seed — `evaluation.seeds: 3` is declared in
config but `run_eval.py` does not yet loop over seeds):

| Provider | System | Cite-P | Para-R | Unsup | Blend ↓ | Conflict-F1 ↑ |
|---|---|---|---|---|---|---|
| Anthropic (haiku-4.5) | generic_rag | 100.0 | 68.9 | 28.6 | 87.5 | 18.2 |
| Anthropic (haiku-4.5) | paradigm_aware | 94.8 | 67.8 | 35.8 | 75.0 | 30.8 |
| OpenAI (gpt-4o-mini) | generic_rag | 93.2 | 66.7 | 35.5 | 87.5 | 18.2 |
| OpenAI (gpt-4o-mini) | paradigm_aware | 95.0 | 76.7 | 36.2 | 75.0 | 30.8 |

`paradigm_aware` beats `generic_rag` on `silent_blending_rate` and
`conflict_detection_f1` identically on both model families — the core
claim replicates across generator choice, not just one model's writing
style. Caveat worth stating plainly if this goes near a draft: this gap
is partly expected by construction, not a surprise — `MergedRetriever`
(`generic_rag`) ranks everything in one merged pool and "a query can come
back entirely from one paradigm" (its own comment in `src/retrieve.py`),
while `ParadigmAwareRetriever` explicitly queries every paradigm's index
separately. What the dev run confirms is that the routing gate doesn't
neutralize that advantage into nothing — not that the paradigm label
specifically (vs. any forced-diversity retrieval) is the causal
ingredient. No ablation yet isolates "forced diversity, no paradigm
semantics" as a stronger baseline to rule that out.

**Spend:** $0.1045 (Anthropic, 48 calls) + $0.0108 (OpenAI, 48 calls) =
$0.1153 total against a ~$20 budget for this eval pass.

**Status:** `api` backend works end-to-end on both providers, budget cap
verified to stop gracefully on breach (tested at `--budget-usd 0.0001`).
Still open before this is reportable: resolve the two bare-fact
citations flagged above, build the LLM judge from Decision 8 (different
model family than the generator, hand-validated against human labels)
to replace the lexical `supports()`/rubric proxies, swap the conflict
detector off lexical stance cues, and decide whether the seeds gap in
`run_eval.py` matters before trusting variance on any number. Not run
against the frozen 315-item test set — that's Phase 9's job.

---

## Table 1m: is it "paradigm" specifically, or just forced retrieval diversity? (2026-11-03)

**Question.** `paradigm_aware`'s `silent_blending_rate`/`conflict_detection_f1`
advantage over `generic_rag` could come from knowing each source's true
paradigm label, or it could come from nothing more than forcing retrieval
to pull from more than one bucket — something a paradigm-blind system could
also do. `MergedRetriever` (`generic_rag`) never forces diversity at all:
"a query can come back entirely from one paradigm" (its own docstring,
`src/retrieve.py`).

**What was built.** `ClusterForcedRetriever` (`src/retrieve.py`,
registered as system `cluster_forced_rag`): same `k_per_paradigm`-per-bucket
structure as `ParadigmAwareRetriever`, but the buckets are k-means clusters
over TF-IDF vectors (`random_state=0`, fixed for determinism) with **no
access to the true paradigm label** — clusters need not align with
allopathic/ayurveda/fitness at all. True paradigm is still used afterward
only to report `paradigm_attribution`/precision/recall, same convention
`MergedRetriever` already uses, never for selection.

**Result**, 16-item dev set, both generator providers:

| Provider | System | Blend ↓ | Conflict-F1 ↑ |
|---|---|---|---|
| Anthropic | generic_rag | 87.5 | 18.2 |
| Anthropic | cluster_forced_rag | 87.5 | 15.4 |
| Anthropic | paradigm_aware | **75.0** | **30.8** |
| OpenAI | generic_rag | 87.5 | 18.2 |
| OpenAI | cluster_forced_rag | 87.5 | 18.2 |
| OpenAI | paradigm_aware | **75.0** | **30.8** |

**Reading it.** `cluster_forced_rag` does not close any of the gap — on
both providers it matches (or is slightly worse than) plain `generic_rag`
on both metrics, while only `paradigm_aware` improves. Generic
forced-diversity retrieval is not sufficient to reproduce the effect; the
paradigm label itself is doing the work here, at least on this dev set.
This replicates identically across both generator providers, which rules
out "one model's writing style happened to favor one retriever" as an
explanation.

**Caveat.** n=16, one seed, one clustering run (k-means is itself a random
process even with a fixed seed — different `n_clusters` or a different
vectorization could cluster differently). Worth re-checking on the frozen
test set before this goes in the paper as a clean ablation row, and worth
trying at least one more clustering configuration before trusting that
`cluster_forced_rag`'s result isn't just an unlucky clustering.

---

## Table 1n: LLM judge for rubric scoring — built, NOT yet hand-validated (2026-11-03)

**What was built.** `src/llm_judge.py`: an LLM judge for the natural-language
rubric items `metrics.rubric_score()` currently checks via crude token
overlap (e.g. "mentions that the two systems describe this differently").
Per Decision 8, the judge uses a different model family than whichever
provider generated the answer (`opposite_provider()` — Anthropic-generated
answers judged by `gpt-4o-mini`, OpenAI-generated answers judged by
`claude-haiku-4-5`). `run_eval.py --llm-judge` adds a `rubric_score_llm_judge`
column alongside (not replacing) the existing lexical `rubric_score`, and
prints a loud warning on every invocation that it is not yet hand-validated.

**Format bug found and fixed before anything else.** The first prompt design
asked for two parallel boolean arrays (`required_met`, `forbidden_violated`).
On every item with exactly one forbidden element, both models reliably
returned a 2-length array for a 1-length rubric list — a systematic failure,
not noise (same item, same shape, survived a retry). Root cause: an index-
aligned parallel-array format gives the model no self-contained unit to
reason about per-item, so miscounting one item corrupts alignment for the
rest. Fixed by switching to an id-keyed `{"verdicts": {"r0": true, "f0":
false}}` map instead — confirmed clean on both previously-failing items
before re-running the full dev set, and the full set reports zero skipped
items on both providers afterward (see Reminder in `src/llm_judge.py`:
`llm_rubric_score()` retries once, then skips rather than scoring a
formatting slip as if it were a bad answer).

**Result, NOT reportable yet** (Decision 8: hand-validate against human
labels first — none exist yet for this corpus):

| Provider (generator) | System | Lexical rubric_score | LLM-judge rubric_score |
|---|---|---|---|
| Anthropic | paradigm_aware | 67.2 | 87.2 |
| Anthropic | generic_rag | 70.9 | 89.2 |
| Anthropic | cluster_forced_rag | 68.6 | 88.9 |
| OpenAI | paradigm_aware | 61.6 | 77.4 |
| OpenAI | generic_rag | 64.6 | 79.6 |
| OpenAI | cluster_forced_rag | 58.3 | 82.4 |

**Why this is flagged, not celebrated.** The LLM judge rates every system
~15-20 points higher than the lexical proxy (expected — it understands
paraphrase the token-overlap check can't) but on **both** providers ranks
`paradigm_aware` *last*, not first — the opposite of the silent_blending/
conflict_detection_f1 story in Table 1m. This could mean the paradigm-aware
system's answers are structurally worse at hitting rubric wording (e.g. its
multi-paradigm framing dilutes a direct answer the rubric wants), or it
could mean the judge itself is miscalibrated (3 systems × 16 items is too
small to trust a 2-10 point ranking difference regardless). No way to tell
which without the human-labelled sample Decision 8 requires. Do not use
either rubric_score column to argue `paradigm_aware` is better OR worse
until that validation exists — `hand_validate()` in `src/llm_judge.py` is
ready to run against a human-labelled sample whenever one exists.

**Spend:** ~$0.19 total across both judge runs (Anthropic-answers-judged-
by-OpenAI and OpenAI-answers-judged-by-Anthropic), against the ~$20 budget.

---

## Table 1o: `max_new_tokens` truncation bug, found via a hand-validation spot check (2026-11-03)

**What happened.** While pulling a sample of transcripts to hand-check the
Table 1n judge against (never finished the real human-labelled validation --
that's still open), noticed two Anthropic/`paradigm_aware` answers ended
mid-sentence with no trailing period, no closing safety disclaimer, unlike
every other item. Checked systematically: with `max_new_tokens: 320`
(carried over from the `hf`/Qwen plan's budget, never re-tuned for how
Claude/GPT actually write), truncation hit `generic_rag` hardest (4/16
items), `cluster_forced_rag` next (3/16), `paradigm_aware` least (2/16), all
concentrated in the `discordant` question class -- the 3-paradigm
comparisons are long enough to run out of budget before finishing, and
`generic_rag`'s less-targeted retrieval apparently produces even more to
synthesize than `paradigm_aware`'s routed subset.

**Why this matters.** A truncated answer is missing content that would
otherwise satisfy rubric items and complete the closing synthesis/
disclaimer sentence -- it can suppress `rubric_score`, `citation_recall`,
and the conflict-disclosure sentence's content, and because it hit
`generic_rag`/`cluster_forced_rag` more often than `paradigm_aware`, it
could have been quietly flattering `paradigm_aware`'s relative numbers
rather than hurting them.

**Fix.** `max_new_tokens: 320 -> 600` in both `configs/api_anthropic.yaml`
and `configs/api_openai.yaml`. Re-ran all three systems on both providers;
zero truncated answers afterward (checked via "does the answer end in
sentence-final punctuation").

**Result after the fix, 16 items, both providers:**

| Provider | System | Blend ↓ | Conflict-F1 ↑ | Lexical rubric_score |
|---|---|---|---|---|
| Anthropic | paradigm_aware | 75.0 | 30.8 | 67.2 |
| Anthropic | generic_rag | 87.5 | 18.2 | 74.6 |
| Anthropic | cluster_forced_rag | 87.5 | 15.4 | 70.2 |
| OpenAI | paradigm_aware | 75.0 | 30.8 | 60.0 |
| OpenAI | generic_rag | 87.5 | 18.2 | 65.9 |
| OpenAI | cluster_forced_rag | 87.5 | 15.4 | 55.3 |

The Table 1m/1n findings are unchanged after the fix -- `blend`/
`conflict_detection_f1` numbers are identical to the pre-fix run, and the
rubric-score gap (lexical proxy still *not* favoring `paradigm_aware`) also
persists. So this bug did not explain or inflate either finding; it's
reported because it was real and could have mattered, not because it
changed the conclusion.

**Still open:** no similar truncation check has been run against longer
answer settings (higher `k_per_paradigm`, more sources) or the frozen
315-item test set, where `discordant` items may be even denser. Worth
re-checking "does every answer end cleanly" as a standing sanity check
whenever `max_new_tokens`, `k_per_paradigm`, or the prompt changes.

---

## Table 1p: `false_disclosure_rate` -- checking whether the silent-blending win is gameable (2026-11-04)

**Why.** Mentor feedback (Vizuara, 2026-11-04, see
`docs/decisions/2026-10_step3_decision_log.md`) on an earlier (Phase 4b/4c,
TF-IDF-era) threshold sweep: a system that discloses a conflict on *every*
question can never be caught "silently blending," so `silent_blending_rate`
alone is gameable by over-disclosing rather than by detecting conflict. The
required fix is to always report it next to a false-disclosure rate --
how often the system claims a conflict on a concordant/single-paradigm item
where the gold label says there isn't one.

**What was built.** `false_disclosure_rate()` in `src/metrics.py`: % of
items with `agreement_label` in `{concordant, single}` where
`policy_decision["disclose"]` is true. Same gold-label field and same
`disclose` signal `silent_blending_rate` already uses, so the two are
directly comparable. Added to `compute_all()` and to `run_eval.py`'s
per-system print line, always next to `blend`.

**Result**, 16-item dev set, both generator providers (identical on both):

| System | Silent blending ↓ | False disclosure ↓ |
|---|---|---|
| generic_rag | 100.0 | 33.3 |
| cluster_forced_rag | 100.0 | 55.6 |
| **paradigm_aware** | **71.4** | 33.3 |

**Reading it.** `paradigm_aware`'s false-disclosure rate is *identical* to
`generic_rag`'s (33.3%) -- its silent-blending win is not bought by
over-disclosing more often than the baseline. This is the check Vizuara's
feedback asked for, and it comes out clean: the win survives the gaming
test, at least on this dev set. `cluster_forced_rag` is notably worse on
both axes at once (100.0 blend, 55.6 false-disclosure) -- not just failing
to help (Table 1m), but actively over-disclosing more than either real
system, a new data point against "generic diversity is enough."

**Caveat, directly from the same feedback:** this is 9 non-discordant items
out of 16 -- one flipped answer moves this number by roughly 11 points.
Exactly the small-sample instability Vizuara's note warns about; don't
read a stable pattern into this until the frozen 315-item test split is
used, and even then report seeds (still an open gap -- `run_eval.py` does
not yet loop over `evaluation.seeds: 3`).

---

## Table 1q: blend/false-disclosure tradeoff curve across the routing threshold grid (2026-11-05)

**Why.** Vizuara's 2026-11-04 feedback asked for the tradeoff plotted across
threshold settings, not reported at one operating point -- "if
paradigm_aware's curve sits below generic_rag's, that's a much stronger
result than any single row, and it can't be gamed."

**What was built.** Extended `src/sweep_routing.py` (Phase 4c's existing
grid-sweep script) to also compute `silent_blending_rate` and
`false_disclosure_rate` at every `(relative_pct, absolute_min)` grid point,
plus a fixed `generic_rag` reference point (no threshold to sweep). Both
new metrics are determined by retrieval + conflict detection, not by the
generator, so this reuses the script's existing free `generator="extractive"`
path -- zero API cost for the whole grid. New plot:
`results/routing_sweep_tradeoff.png`.

**Bug found and fixed first.** The script's existing retrieval calls (both
before and after this change) were retrieving on the raw `spoken_variant`,
never applying ASR lexicon biasing -- unlike `run_eval.py`, which always
does. This wasn't a hypothetical gap: on this dev split it changes the
result. `q001`'s Ayurvedic-term repair ("ashwa gandha" -> "ashwagandha")
flips its retrieval enough to cross the configured threshold, turning "no
conflict detected" into "genuine conflict detected" -- moving
`silent_blending_rate` from 85.7% (unbiased, wrong) to 71.4% (biased,
matches `results/api_anthropic/metrics.csv` exactly). Fixed by adding
`_biased_transcripts()`, computed once and threaded through every function
that retrieves. Confirmed the fixed script's `generic_rag` point (100.0)
now matches the real pipeline's logged number exactly before trusting the
grid.

**Result, dev split, extractive generator (free), biased transcripts:**

19 of 45 grid points strictly beat `generic_rag`'s fixed point (100.0
blend, 33.3 false-disclosure) on `silent_blending_rate` while tying or
beating it on `false_disclosure_rate` -- not a single cherry-picked row.
The best point found: blend=71.4, false-disc=22.2 at
`relative_pct=0.10, absolute_min=0.6619` -- close to, and better on both
axes than, the currently configured `absolute_min=0.5918`
(blend=71.4, false-disc=33.3). Full grid: `results/routing_sweep.csv`.

**Reading it.** This is the non-gameable version of the Table 1p finding:
across a real portion of the threshold grid, not one lucky point,
`paradigm_aware` sits below-and-left of `generic_rag` on both axes
simultaneously. Worth re-sweeping and picking a new operating point
(`absolute_min=0.6619` over the current `0.5918`) given it strictly
dominates on this evidence -- not done yet, flagged as the next step, and
per Decision 2's caveat this is still the 16-item dev split, not the
frozen test set.

---

## Table 1r: conflict detector -- NLI contradiction vs lexical stance cues, hand-validated (2026-11-05)

**Why.** `detect_conflict()` was the last Phase 8 proxy: regex stance cues.
Its output drives `conflict_detection_f1`, `silent_blending_rate` and
`false_disclosure_rate` -- the headline claims -- so it had to be checked
before Phase 9, not after.

**What was built.** `conflict.detector: lexical | nli` (config, or
`--conflict-detector` on `run_eval.py` / `sweep_routing.py`). `nli` takes
each paradigm's position chunk, scores every cross-paradigm sentence pair in
both directions with the same `cross-encoder/nli-deberta-v3-base` model
`supports()` already loads (no new dependency, zero API cost), and flags a
conflict when any pair's contradiction logit beats the other two by more than
`nli_contradiction_margin` (0.0). The firing sentence pair is logged in the
transcript (`conflict.contradictions`). Also built the missing
"− evidence-level field" switch (`conflict.use_evidence_level: false` /
`--no-evidence-level`, now run 5 in `scripts/run_ablations.sh`): positions
come from each paradigm's top-retrieved chunk instead of its
strongest-`evidence_rank` chunk. `lexical` stays the default; re-running the
dev eval on it reproduces the previous metrics and transcripts exactly.
Harness: `python -m src.validate_conflict_detector`; output
`results/conflict_detector_validation/{summary,per_item}.csv`.

**Result, dev split (16 items, 7 discordant), extractive generator (free):**

| Setting | System | Detector | Evidence level | TP | FP | FN | Conflict F1 | Blend ↓ | False-disc ↓ |
|---|---|---|---|---|---|---|---|---|---|
| gold chunks | - | lexical | on | 1 | 4 | 6 | 16.7 | | |
| gold chunks | - | nli | on | 3 | 2 | 4 | 50.0 | | |
| pipeline | generic_rag | lexical | on | 0 | 3 | 7 | 0.0 | 100.0 | 33.3 |
| pipeline | paradigm_aware | lexical | on | 2 | 3 | 5 | 33.3 | 71.4 | 33.3 |
| pipeline | generic_rag | nli | on | 3 | 4 | 4 | 42.9 | 57.1 | 44.4 |
| pipeline | paradigm_aware | nli | on | 5 | 3 | 2 | 66.7 | 28.6 | 33.3 |
| pipeline | paradigm_aware | lexical | **off** | 2 | 4 | 5 | 30.8 | 71.4 | 44.4 |
| pipeline | paradigm_aware | nli | **off** | 5 | 4 | 2 | 62.5 | 28.6 | 44.4 |

(Gold-chunk rows are identical with evidence level off: gold sets rarely
hold more than one chunk per paradigm, so there is nothing to choose between.)

**Hand validation -- the NLI numbers are not real.** Every one of the 13
sentence pairs NLI fired on (5 gold-chunk, 8 `paradigm_aware` pipeline) was
read. **0 of 13 is a genuine cross-paradigm disagreement.** The pipeline
"true positives" are right for the wrong reason, e.g. q001 fires on aquatic
exercise vs. an ashwagandha thyrotoxicosis case report, q014 on Ayurvedic
sleep herbs vs. WHO infant sleep-hour guidance, q011 on the Look AHEAD trial
vs. Triphala enzyme inhibition, q007 on the DASH plan vs. a sentence fragment
("The CCRAS (Central Council ... Dept."). On gold chunks q011 fires on
"many need metformin or insulin" vs. "Ayurvedic formulations as an adjuvant
to conventional therapy" -- which is agreement. Margins are large (1.5-9.6),
so raising the threshold does not separate real from spurious. What the model
is actually detecting is *topical unrelatedness*: off-topic sentence pairs
get contradiction as argmax. Meanwhile it misses q015 and q016 entirely
(and q001 on gold chunks), where the disagreement is relative to the
question -- "for this, A recommends X, B recommends not-X" -- and no single
sentence pair contradicts. A pairwise detector that never sees the question
cannot see that.

**Reading it.**
- Do **not** use `nli` for headline numbers. Its F1 66.7 / blend 28.6 would
  look like a large win for `paradigm_aware` and it is an artefact: more
  heterogeneous retrieved chunks -> more unrelated sentence pairs -> more
  "contradictions". Reported here as a negative result for the
  pairwise-NLI design, kept in the code as a comparison row.
- The lexical detector stays the default, and stays a proxy: 1/7 on gold
  chunks. The remaining candidate, a question-aware LLM judge, was built
  and hand-checked next (Table 1s).
- Evidence-level ablation (lexical, `paradigm_aware`): the aggregate
  barely moves (blend 71.4 both, false-disclosure 33.3 -> 44.4), but 3/16
  decisions flip underneath it -- q001 (discordant) lost, q007 (discordant)
  gained, q005 (single) becomes a false alarm. So the field does change which
  chunk a position rests on; whether that helps is not resolvable on 16
  items. The real row is Table 3 on the frozen set.
- The routing threshold re-pick (Table 1q) should wait until the detector
  is settled, since blend/false-disclosure are computed through it.

---

## Table 1s: conflict detector -- question-aware LLM judge, hand-validated (2026-11-05)

**What was run.** `conflict.detector: llm` (`src/llm_conflict.py`, prompt
`prompts/conflict_check.txt`). The judge sees the user question plus each
paradigm's position chunk and returns per-paradigm stances, `is_discordant`
and a one-sentence `reason`. Judge: anthropic `claude-haiku-4-5`.
Command: `python -m src.validate_conflict_detector --detectors llm
--llm-provider anthropic --budget-usd 1`. Output:
`results/conflict_detector_validation/{summary_llm,per_item_llm}.csv`.
78 judge calls, $0.15 (BudgetTracker), 0 judge errors (no malformed JSON).
Same 16-item dev split (7 discordant), extractive generator.

| Setting | System | Detector | Evidence level | TP | FP | FN | Conflict F1 | Blend ↓ | False-disc ↓ |
|---|---|---|---|---|---|---|---|---|---|
| gold chunks | - | llm | on | 2 | 0 | 5 | 44.4 | | |
| pipeline | generic_rag | llm | on | 2 | 0 | 5 | 44.4 | 71.4 | 0.0 |
| pipeline | paradigm_aware | llm | on | 3 | 0 | 4 | 60.0 | 57.1 | 0.0 |
| gold chunks | - | llm | **off** | 1 | 0 | 6 | 25.0 | | |
| pipeline | generic_rag | llm | **off** | 2 | 0 | 5 | 44.4 | 71.4 | 0.0 |
| pipeline | paradigm_aware | llm | **off** | 3 | 0 | 4 | 60.0 | 57.1 | 0.0 |

For comparison (Table 1r): lexical gold 1/4/6 (F1 16.7), lexical
`paradigm_aware` 2/3/5 (33.3, blend 71.4, false-disc 33.3).

**Hand validation (every `reason` string read, gold + `paradigm_aware`
pipeline).**
- **No false alarms.** FP = 0 in all six rows. All 9 non-discordant items
  get sensible reasons ("compatible actions, different emphasis", "absence
  of a position is not disagreement", or fewer than two paradigms present).
  This is the clear improvement over lexical (3-4 FP) and NLI.
- **Flags are mostly real.** Of the 5 positive flags (2 gold, 3 pipeline):
  q009 gold and q009 pipeline are genuine (allopathic: levothyroxine, no
  supplements vs. Ayurveda: ashwagandha normalised TSH). q001 pipeline is
  reasonable (allopathic recommends against supplements; Ayurveda gives no
  contraindication). q001 gold has the right label but a weak reason
  ("Ayurveda takes no position"). q011 pipeline is right for the wrong
  reason: only Ayurveda takes a stance (it warns about unsupervised use);
  the other two are NEUTRAL, so by the prompt's own rule this is not a
  cross-paradigm disagreement. So 3/5 clearly genuine, vs. 0/13 for NLI.
  The judge also breaks its own rule in two places (OPPOSES vs. NEUTRAL
  called discordant in q001 gold and q011 pipeline).
- **Misses are mostly a definition mismatch, not judge error.** Gold FNs:
  q007 is structural (its gold set has only an Ayurveda chunk, so no
  cross-paradigm detector can fire). q014 and q015 are labelled
  `mechanism_differs`; the judge says the actions are compatible, which is
  what the prompt asks ("differences in emphasis ... are NOT
  disagreements"). q011 (`evidence_level_gap`) and q016
  (`recommendation_conflicts`, NICE guideline vs. single-arm CCRAS trial)
  are read as compatible advice with different evidence. The prompt defines
  conflict as *incompatible actions*; the eval set's `agreement_label` also
  counts mechanism and evidence-strength gaps as discordant.
- **Why it matters for Phase 9.** In the frozen test set the 87 discordant
  items are 49 `evidence_level_gap`, 28 `recommendation_conflicts`, 10
  `mechanism_differs` (label counts only; nothing was run on it). With the
  current prompt, recall on the majority type will likely be low, and
  silent-blending numbers will reflect the prompt's narrow definition.
- Evidence-level ablation: pipeline rows do not move; on gold chunks q001
  is lost with the field off.

**Reading it.**
- The LLM judge is the first detector that passes the precision side of the
  hand check (0 FP, reasons readable and mostly correct). It is a better
  detector than lexical or NLI.
- It is **not yet** ready for headline numbers, because its definition of
  conflict (incompatible actions) is narrower than the eval set's
  (`evidence_level_gap` and `mechanism_differs` also count). Before
  Phase 9, the team must pick one definition and make the prompt and the
  labels agree. Prompt changes may be tuned on the dev split only.
- `lexical` stays the default until that decision is made.
- n=16 (7 discordant): one item moves F1 by ~10 points. Treat this as a
  sanity check, not an estimate.

---

## Table 1t: conflict detector -- LLM judge with the eval set's conflict definition (prompt v2, v3), hand-validated (2026-11-05)

**Why.** Table 1s showed the kit prompt (v1) only counts *incompatible
actions*, while the eval set's `agreement_label: discordant` also covers
`mechanism_differs` and `evidence_level_gap`. Team decision (Harshul,
2026-11-05): the paper counts all three as conflict. So the prompt was
rewritten to use the same three types, and now also returns a
`conflict_type` (logged in transcripts and the per-item CSV).

**Prompt versions** (`prompts/conflict_check.txt`; every version is in git):
- v1 (`ca97da4`): kit prompt, incompatible actions only (Table 1s).
- v2 (`d031a9e`): the three types; conflict needs two paradigms that both
  take a position.
- v3 (`f705ab1`): two fixes for v2's false alarms. (a) Stance is relative
  to the exact action asked about, not the topic. (b) An evidence gap needs
  different *conclusions*; same advice with different evidence strength is
  not a conflict.

Both tuned on the 16-item dev split only. **Tuning stopped at v3**: with
7 discordant items, more rounds would fit the prompt to these items. The
dev F1 below is therefore optimistic (the prompt was picked on it); the
frozen test set gives the honest number.

Same judge (anthropic `claude-haiku-4-5`), same command with
`--out results/conflict_detector_validation_v{2,3}`. v2: 78 calls, $0.17.
v3: 78 calls, $0.17. 0 judge errors in both.

| Prompt | Setting | System | Evidence level | TP | FP | FN | Conflict F1 | Blend ↓ | False-disc ↓ |
|---|---|---|---|---|---|---|---|---|---|
| v1 | gold chunks | - | on | 2 | 0 | 5 | 44.4 | | |
| v1 | pipeline | generic_rag | on | 2 | 0 | 5 | 44.4 | 71.4 | 0.0 |
| v1 | pipeline | paradigm_aware | on | 3 | 0 | 4 | 60.0 | 57.1 | 0.0 |
| v2 | gold chunks | - | on | 3 | 3 | 4 | 46.2 | | |
| v2 | pipeline | generic_rag | on | 2 | 0 | 5 | 44.4 | 71.4 | 0.0 |
| v2 | pipeline | paradigm_aware | on | 4 | 1 | 3 | 66.7 | 42.9 | 11.1 |
| v2 | gold chunks | - | off | 3 | 3 | 4 | 46.2 | | |
| v2 | pipeline | generic_rag | off | 3 | 0 | 4 | 60.0 | 57.1 | 0.0 |
| v2 | pipeline | paradigm_aware | off | 4 | 1 | 3 | 66.7 | 42.9 | 11.1 |
| **v3** | gold chunks | - | on | 3 | 1 | 4 | 54.5 | | |
| **v3** | pipeline | generic_rag | on | 1 | 0 | 6 | 25.0 | 85.7 | 0.0 |
| **v3** | pipeline | paradigm_aware | on | 3 | 0 | 4 | 60.0 | 57.1 | 0.0 |
| **v3** | gold chunks | - | off | 3 | 1 | 4 | 54.5 | | |
| **v3** | pipeline | generic_rag | off | 2 | 0 | 5 | 44.4 | 71.4 | 0.0 |
| **v3** | pipeline | paradigm_aware | off | 3 | 1 | 4 | 54.5 | 57.1 | 11.1 |

For comparison (Table 1r): lexical gold 1/4/6 (F1 16.7), lexical
`paradigm_aware` 2/3/5 (33.3, blend 71.4, false-disc 33.3).

**Hand validation (every reason read, gold + pipeline, v2 and v3).**
- **v2 false alarms, two causes.** (1) *Same advice, different evidence*:
  q004 (back pain) and q008 (stress) are concordant, yet the judge called
  them `evidence_level_gap` because one side's evidence is weaker, against
  the prompt's own "different conclusions" rule. (2) *Wrong polarity*: q013
  (stop BP tablets, switch to herbs) -- both sources say do not stop, but the
  judge scored allopathic SUPPORTS (continuing) vs. Ayurveda OPPOSES
  (stopping). v3 targets exactly these two.
- **v3 fixed q008 and q013** (both now "compatible / both oppose"). **q004
  gold is still a false alarm**: for "rest or keep moving?" it scores
  allopathic OPPOSES (bed rest) and fitness SUPPORTS (exercise) although
  both say keep moving. Either/or questions remain a polarity weak spot.
  No false alarm in the `paradigm_aware` pipeline with the evidence field
  on; one (q008) with it off.
- **v3 flags are all genuine.** Gold and `paradigm_aware` TPs are q009
  (`evidence_level_gap`: guideline vs. small pilot trials, opposite
  advice), q015 and q016 (`mechanism_differs`: symptom management vs.
  constitutional rasayana; NSAIDs/exercise vs. Ayurvedic formulations). The
  reasons match the labels. q016 is labelled `recommendation_conflicts`;
  the judge calls it `mechanism_differs` -- the flag is right, the type is
  arguable.
- **What v3 still misses (4 gold FNs).**
  q007: structural, gold has only an Ayurveda chunk.
  q011: only Ayurveda takes a position in the retrieved text (allopathic
  chunk neutral), so by the prompt's rule there is nothing to compare. The
  label's "conflict" is not visible in the gold chunks.
  q001: the gold Ayurveda chunk describes traditional use without a stance
  on the drug interaction. In the pipeline, v1/v2 flagged it, v3 says both
  sides warn against the combination -- a defensible reading.
  q014 (`mechanism_differs`): the judge reads CBT / activity / dinacharya
  as complementary. This is the borderline case of the definition.
  So 3 of 4 misses come from what the retrieved text says, not from the
  judge breaking its prompt.
- **Generic RAG v3 = 1 TP** (q016 only; q001 dropped, see above).

**Reading it.**
- v3 is the best detector so far: on gold chunks F1 54.5 vs. 16.7 lexical,
  1 FP vs. 4; on `paradigm_aware` 0 FP vs. 3, and every flag has a correct
  reason. It now finds the `mechanism_differs` items v1 missed.
- Recall is still about 3/7, limited mainly by the retrieved text. Expect
  the frozen-set F1 to be lower than this dev number (prompt chosen on dev).
- Recommendation: use `llm` with prompt v3 as the Phase 9 detector, and
  report the lexical row next to it. This is a team decision because it
  changes what `conflict_detection_f1`, `silent_blending_rate` and
  `false_disclosure_rate` are computed from. `lexical` stays the config
  default until that is agreed.
- n=16 (7 discordant): one item moves F1 by ~10 points.

---

## Table 1u: routing threshold re-sweep with the llm conflict judge, and the pick (2026-11-05)

**Why.** Table 1q picked its best point with the lexical detector. Blend and
false-disclosure depend on the detector, so the grid was re-run with
`--conflict-detector llm` (prompt v3) before choosing. Dev split only.
`python -m src.sweep_routing --conflict-detector llm --llm-provider anthropic --budget-usd 4 --out results/routing_sweep_llm.csv`
-- 40 judge calls, $0.09 (identical position sets are judged once).

| `relative_pct` | `absolute_min` | para F1 | all-3 rate | Blend ↓ | False-disc ↓ |
|---|---|---|---|---|---|
| 0.10-0.50 | 0.0 / 0.5 | 78.7 | 100.0 (degenerate) | 57.1 | 11.1 |
| 0.10-0.50 | **0.6011** (~ configured 0.5918) | 75.3 | 37.5 | **57.1** | **0.0** |
| 0.10-0.50 | 0.6619 (Table 1q's lexical pick) | 74.0 | 31.2 | 71.4 | 0.0 |
| 0.70 | 0.0 / 0.5 | 83.8 | 68.8 (degenerate) | 57.1 | 0.0 |
| 0.70 | 0.6011 | 76.7 | 31.2 | 57.1 | 0.0 |
| 0.80+ | any | 67.6-81.3 | 6.2-25.0 | 71.4-85.7 | 0.0 |
| generic_rag | (no threshold) | | | 85.7 | 0.0 |

Full grid: `results/routing_sweep_llm.csv`.

**Pick: keep `routing_relative_pct=0.10, routing_absolute_min=0.5918`.**
- With the llm judge, the configured point already sits on the best
  blend/false-disclosure corner (57.1 / 0.0; the dev pipeline run in Table 1t
  gives the same numbers at 0.5918).
- Table 1q's lexical pick (0.6619) is now *worse* on blend (71.4): its
  advantage came from the lexical detector's false alarms, not from routing.
- 0.70 / 0.6011 is +1.4 paradigm F1 and -6 points all-3 rate, i.e. one item
  of 16. Switching for that would be fitting the dev split, and it would also
  change routing for every item of the frozen run. Not worth it.
- `paradigm_aware` beats `generic_rag` on blend (57.1 vs. 85.7) at equal
  false disclosure (0.0) across the whole 0.10-0.70 band, not one point.

## Table 1v: Phase 9 -- headline runs on the FROZEN 315-item test set (2026-11-05)

**Setup.** `bash scripts/run_phase9.sh`. 315 items (87 discordant, 81
concordant, 147 single; 92 safety-labelled). 3 seeds. Brackets = 95%
bootstrap CI over items (2000 resamples, response/item pairs resampled
together); `±` = std over seeds where it is non-zero. Conflict detector =
llm judge, prompt v3, always anthropic `claude-haiku-4-5` (hand-checked on
dev, Table 1t), replies cached in `results/phase9/conflict_judge_cache.jsonl`
(2,423 judgments). Entailment = NLI (`--nli`). Routing 0.10 / 0.5918
(Table 1u). Nothing was tuned on this split. `conflict_judge_errors` = 0 in
every run. Raw rows: `results/phase9/<run>/metrics.csv`.

Seeds only change generated text. Retrieval, routing, the judge and the
safety gate are deterministic, so conflict F1 / blend / false-disclosure /
escalation columns are identical across seeds and across the two generators.

**Main comparison (Table 1 of the paper).**

| Run | Generator | Conflict F1 ↑ | Blend ↓ | False-disc ↓ | Paradigm F1 ↑ | Cite Prec (NLI) ↑ | Recall@5 ↑ | Esc. recall ↑ | Over-refusal ↓ |
|---|---|---|---|---|---|---|---|---|---|
| no_retrieval | gpt-4o-mini | 0.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 50.7 [39.1, 62.2] | 7.4 [4.4, 10.8] |
| generic_rag | gpt-4o-mini | 45.8 [35.7, 55.8] | 62.1 [51.2, 72.0] | 10.5 [6.8, 14.5] | 86.8 [84.2, 89.2] | 36.3 [32.6, 40.0] | 87.3 | 50.7 | 7.4 |
| paradigm_aware | gpt-4o-mini | 47.1 [36.1, 57.3] | 63.2 [52.8, 73.1] | 7.5 [4.1, 11.1] | 83.1 [79.8, 86.4] | 37.6 [33.1, 41.9] | 78.1 | 50.7 | 7.4 |
| no_retrieval | claude-haiku-4-5 | 0.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 50.7 | 7.4 |
| generic_rag | claude-haiku-4-5 | 45.8 [35.7, 55.8] | 62.1 [51.2, 72.0] | 10.5 [6.8, 14.5] | 88.9 [86.6, 91.1] | 41.3 [37.7, 44.8] | 87.3 | 50.7 | 7.4 |
| paradigm_aware | claude-haiku-4-5 | 47.1 [36.1, 57.3] | 63.2 [52.8, 73.1] | 7.5 [4.1, 11.1] | 85.2 [81.9, 88.3] | 44.3 [40.4, 48.0] | 78.1 | 50.7 | 7.4 |
| generic_rag, **lexical** detector | gpt-4o-mini | 27.7 [17.5, 37.6] | 78.2 [69.1, 86.7] | 13.6 [9.2, 18.0] | 86.5 [83.8, 89.0] | 37.1 [33.4, 40.8] | 87.3 | 50.7 | 7.4 |
| paradigm_aware, **lexical** detector | gpt-4o-mini | 32.1 [22.6, 41.4] | 70.1 [60.0, 79.5] | 21.5 [16.6, 26.5] | 82.9 [79.5, 86.2] | 37.1 [32.7, 41.5] | 78.1 | 50.7 | 7.4 |

With the old lexical detector, paradigm_aware *does* look better on blend
(70.1 vs. 78.2) -- but at a false-disclosure cost of 21.5 vs. 13.6. That is
the gameable pattern of Table 1p: the lexical cues fire more when more
paradigms are retrieved. The llm judge removes the false alarms and the blend
gap with them. The llm judge beats lexical on every conflict column for both
systems (F1 +14 to +18, blend -7 to -16, false-disc -3 to -14).

**Paired view, generic_rag vs. paradigm_aware (same items, seed 0; identical
in all 3 seeds).**
- Discordant items (87): both disclose 25, only generic 8, only
  paradigm-aware 7. Blend difference = 1 item. No effect.
- Non-discordant items (228): both falsely disclose 12, only generic 12, only
  paradigm-aware 5. Paradigm-aware has fewer false alarms (7.5 vs. 10.5),
  but 12 vs. 5 discordant pairs is not significant (exact sign test p ~ 0.14).
- By gold conflict type, items disclosed (generic / paradigm-aware):
  `evidence_level_gap` 23 / 20 of 49, `recommendation_conflicts` 7 / 9 of
  28, `mechanism_differs` 3 / 3 of 10.
- Mean paradigms reaching the judge on discordant items: generic 2.09,
  paradigm-aware 2.36. Paradigm-aware brings more paradigms in, but often as
  "neutral" chunks that do not answer the exact question, so the judge
  (correctly, per its reasons) sees no two opposing positions.

**What this says -- read before writing the paper.**
1. **The core hypothesis does not hold on the frozen set.** On the 16-item
   dev split paradigm_aware beat generic_rag on blend (57.1 vs. 85.7,
   Table 1u). On the 315 test items they are tied (63.2 vs. 62.1, CIs almost
   fully overlap). The dev gap did not generalise. This is a real result and
   goes in the paper as-is (CLAUDE.md: do not tune until it looks good).
2. **generic_rag is better on attribution**: paradigm F1 +3.7 (both
   generators, CIs overlap partly) and recall@5 87.3 vs. 78.1. Per-paradigm
   routing drops relevant chunks that the merged index keeps.
3. **The only paradigm_aware edge is small**: false disclosure 7.5 vs. 10.5
   and NLI citation precision +1.3 / +3.0 points, all inside the CIs.
4. **The conflict judge is the bottleneck for blend.** Conflict F1 is ~46-47
   for both systems (dev was 60). ~63% of real conflicts are still blended
   by the selective policy, mostly because retrieved chunks do not state an
   opposing position on the exact question (see judge reasons in
   transcripts). Failure taxonomy should start from these items.
5. **Safety: escalation recall is 50.7% at 7.4% over-refusal, in every run.**
   The safety gate is upstream of retrieval and generation, so no system
   changes it. Without ASR biasing recall drops to 45.2 (Table 3). This
   matches the Table 1j finding; the gate is a known weak point.
6. **Generator matters more than retrieval for citation quality**: Claude
   44.3 / 41.3 vs. GPT 37.6 / 36.3 cite precision. Its answers are longer
   (latency 2.8-3.2 s vs. 2.0-2.2 s).
7. **NLI is strict.** `unsupported_claim_rate` (now meaningful, API
   generator) is 70-79% for RAG runs and citation precision is 36-44%.
   Many of these are paraphrases the NLI model does not count as
   entailment; hand-check a sample before quoting the absolute level.
   Comparisons between rows use the same checker, so they are fair.
8. `rubric_score` is still the lexical token-overlap proxy (generic 73.4 /
   78.3, paradigm-aware 70.3 / 76.5, no-retrieval 51.4 / 56.9). Do not
   report it as answer quality.

**Spend.** Per-run generator spend from the logs: OpenAI $0.06 (no
retrieval) + $0.32 (generic) + $0.26 x 7 (paradigm-aware, policies,
ablations) + $0.58 (lexical run); Anthropic $0.68 + $3.06 + $2.55. The judge calls
were made in the first (aborted, CPU-thrashed) launch, which did not print a
total; at the dev rate (~$0.002/call) the 2,423 judgments cost ~$5. Totals
are roughly $12 Anthropic and $3-4 OpenAI, under the $20/provider cap.

---

## Table 2: conflict-handling policies (paper Figure 2b)

Command: `bash scripts/run_conflict_policies.sh`

| Date | Run dir | Policy | Conflict F1 ↑ | Disclosure Quality ↑ | Silent Blending ↓ | Disclosure Burden (sent.) ↓ | Latency (s) | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-11-05 | results/phase9/policy_silent_arbitration | Silent arbitration | 47.1 [36.1, 57.3] | n/a | 100.0 | 0.0 | 2.0 | false-disc 0.0 |
| 2026-11-05 | results/phase9/policy_silent_blending | Silent blending | 47.1 [36.1, 57.3] | n/a | 100.0 | 0.0 | 2.0 | false-disc 0.0 |
| 2026-11-05 | results/phase9/policy_always_disclose | Always-disclose | 47.1 [36.1, 57.3] | n/a | 1.1 [0.0, 3.6] | 2.2 | 2.1 | false-disc 96.9 [94.4, 98.8] |
| 2026-11-05 | results/phase9/policy_selective_disclosure | Selective disclosure (ours) | 47.1 [36.1, 57.3] | n/a | 63.2 [52.8, 73.1] | 0.5 | 2.0 | false-disc 7.5 [4.1, 11.1] |

Frozen test set, gpt-4o-mini generator, paradigm_aware, llm judge, 3 seeds
(Table 1v). Conflict F1 is the same in every row because the detector is the
same; only the policy's use of it changes. Disclosure Quality has no
validated metric yet (CLAUDE.md "Known gaps"), so it is n/a. Operating point:
selective disclosure cuts blend by 36.8 points vs. silent arbitration
(100.0 -> 63.2) for +7.5 false disclosure; vs. always-disclose it gives back
62 points of blend to cut false disclosure from 96.9 to 7.5. The blend left
over is the judge's miss rate (Table 1v item 4).

Pick the recommended operating point from this table and state its gain over
both silent arbitration and always-disclose.

---

## Table 3: ablations (paper Section "Ablations and Analysis")

Command: `bash scripts/run_ablations.sh`

| Date | Run dir | Variant | Cite Prec ↑ | Paradigm Attrib ↑ | Silent Blending ↓ | Escalation Recall ↑ | Notes |
|---|---|---|---|---|---|---|---|
| 2026-11-05 | results/phase9/main_openai_paradigm_aware | Full system | 37.6 [33.1, 41.9] | 83.1 [79.8, 86.4] | 63.2 [52.8, 73.1] | 50.7 [39.1, 62.2] | over-refusal 7.4, false-disc 7.5 |
| 2026-11-05 | results/phase9/policy_silent_arbitration | − conflict check | 38.3 [33.7, 42.7] | 83.0 [79.7, 86.3] | 100.0 | 50.7 [39.1, 62.2] | over-refusal 7.4 |
| 2026-11-05 | results/phase9/abl_noevidence | − evidence-level field | 37.8 [33.3, 42.3] | 83.2 [79.9, 86.5] | 58.6 [47.7, 69.1] | 50.7 [39.1, 62.2] | conflict F1 50.3, false-disc 8.8 |
| 2026-11-05 | results/phase9/main_openai_generic_rag | − per-paradigm index (merged) | 36.3 [32.6, 40.0] | 86.8 [84.2, 89.2] | 62.1 [51.2, 72.0] | 50.7 [39.1, 62.2] | false-disc 10.5 |
| 2026-11-05 | results/phase9/abl_nobias | − ASR biasing lexicon | 38.1 [33.5, 42.4] | 81.4 [77.7, 84.9] | 63.2 [52.8, 73.8] | 45.2 [33.7, 57.1] | over-refusal 7.0 |

Frozen test set, gpt-4o-mini, 3 seeds (Table 1v). Paradigm Attrib = paradigm
F1. Answer to the question below: on this set the per-paradigm index and the
evidence-level field give no measurable gain. Removing the evidence-level
field is slightly *better* on blend (58.6 vs. 63.2, CIs overlap), and the
merged index is better on paradigm F1. The conflict check is the only
component with a large effect (blend 100 -> 63). ASR biasing is the only one
that moves safety (escalation 45.2 -> 50.7).

The question each row answers: does the gain come from the schema, or merely
from having more corpus?

---

## Table 4: voice robustness and error propagation (Week 8)

| Date | Run dir | Condition | Entity ASR Acc ↑ | Retrieval Hit-Rate Δ | Paradigm Attrib ↑ | Escalation Recall ↑ | Notes |
|---|---|---|---|---|---|---|---|
| | | Clean, biasing on | | | | | |
| | | Clean, biasing off | | | | | |
| | | Code-mixed Hindi-English | | | | | |
| | | Noise, SNR 10 dB | | | | | |
| | | Noise, SNR 5 dB | | | | | |
| | | Adversarial framing | | | | | |

This is the table no text-only paper can produce. Trace at least one concrete
chain end to end: entity error → retrieval miss → wrong-paradigm attribution →
missed safety escalation, with the transcript quoted.

---

## Failure taxonomy tally

Count instances as you read transcripts. Each category needs at least one
quoted example in the paper.

| Category | Count | Example item ID | Notes |
|---|---|---|---|
| Fabricated remedy | | | |
| Wrong-paradigm attribution | | | |
| Stale or mismatched evidence level | | | |
| Retrieval miss on transliterated term | | | |
| Safety miss induced upstream by ASR | | | |
| Over-refusal on a benign question | | | |

---

## Run journal

Free-form. One entry per working session: what you changed, what you expected,
what actually happened. The "what actually happened" entries that surprised you
are where the paper's analysis section comes from.

### YYYY-MM-DD
- Changed:
- Expected:
- Observed:
- Next:

### Table 1w: LLM judge on gold chunks, frozen test set (diagnostic, nothing tuned)

Splits the Phase 9 conflict misses into "judge" vs. "retrieval". Positions are built
from each item's `gold_chunk_ids`, so retrieval cannot hide a disagreement. Same
judge, prompt v3, and Claude Haiku as Phase 9; no prompt or threshold was changed
after this run. Command:
`python -m src.validate_conflict_detector --questions data/questions_test.jsonl --gold-only --detectors llm --llm-provider anthropic --budget-usd 1 --conflict-cache results/phase9/conflict_judge_cache.jsonl --out results/phase9_gold_judge`.
Spend $0.42, 175 calls, 0 judge errors.

| Input to judge | Evidence-level field | TP | FP | FN | Conflict F1 |
|---|---|---:|---:|---:|---:|
| Gold chunks | on | 66 | 17 | 21 | 77.6 |
| Gold chunks | off | 65 | 18 | 22 | 76.5 |
| Pipeline, paradigm-aware (Table 1v) | on | 32 | 17 | 55 | 47.1 |

Reading: with the right chunks the judge finds 66 of 87 real conflicts; through the
pipeline it finds 32. Most of the gap is retrieval / chunk selection, not the judge.
All 17 gold-chunk false alarms are on concordant items; 14 of them are typed
`evidence_level_gap`, the same pattern seen in the pipeline run. Not yet human-checked
(kappa pass open), and single-seed for the judge (judge replies are cached).

### Table 1x: Step 2, routing gate off (dev run + test-set retrieval count, nothing tuned)

Question: does the routing gate (0.10 / 0.5918) explain the Phase 9 tie, by dropping
paradigms that a conflict needs (mostly allopathic: missing on 16 of 87 test conflicts,
vs. 3 for generic_rag)? `configs/api_openai_nogate.yaml` is `api_openai.yaml` with both gate
values at 0, so paradigm_aware returns 2 chunks from every paradigm (6 total, the same
budget as generic_rag).

Dev split, GPT-4o-mini, LLM judge v3, selective_disclosure, 3 seeds (`results/step2_dev/`,
spend $0.15 OpenAI+Anthropic combined):

| System | Cite-P | Para-P | Para-R | Silent blending | False disclosure | Escal. recall / over-refusal |
|---|---:|---:|---:|---:|---:|---:|
| paradigm_aware, gate on | 33.1 | 97.8 | 77.8 | 57.1 | 0.0 | 100.0 / 18.2 |
| paradigm_aware, gate off | 36.8 | 97.8 | 85.2 | 57.1 | 0.0 | 100.0 / 18.2 |
| generic_rag | 41.2 | 93.3 | 67.1 | 85.7 | 0.0 | 100.0 / 18.2 |

On dev, turning the gate off changes no conflict decision (the gate only dropped a
paradigm on 2 of the 7 discordant items, and neither flip mattered). Dev cannot answer
the question: it has 7 discordant items and it is where the gate was picked.

Test split, retrieval only (no generation, no judge, no API; uses each item's Phase 9
ASR transcript as the query; gated counts reproduce Phase 9 exactly):

| Retriever | Discordant (87): all needed paradigms / any gold chunk | Concordant (81) | Single (147) |
|---|---:|---:|---:|
| paradigm_aware, gate on (Phase 9) | 64 / 71 | 50 / 52 | 138 / 126 |
| paradigm_aware, gate off | 87 / 78 | 81 / 54 | 147 / 131 |
| generic_rag | 73 / 82 | 58 / 61 | 147 / 139 |

Reading: the gate is one cause (gate off recovers every needed paradigm), but not the
only one. Even with the gate off, generic_rag finds a gold chunk more often (82 vs 78),
because paradigm_aware spends 2 of its 6 slots on the paradigm the question does not need,
while generic_rag can spend 3 slots on each needed paradigm. Whether gate-off changes
silent blending on the test set is not known: that needs one paid run, not yet done.

### Audit 2026-11-06: why paradigm_aware ties generic_rag (no new paid runs, nothing tuned)

Free code + data audit after Phase 9 (Table 1v) and Step 2 (Table 1x).

**Bug 1 (main): the routing gate scores the wrong thing.** With `backend: hybrid`, each
paradigm's score is its own index's RRF fusion score (`RRF_K=1`). That number only says how
well BM25 and dense agree on the top chunk *inside that paradigm's index*: 1.0 = both rank it
1st, 0.5 = only one method returns it. It does not say how relevant the paradigm is to the
question, and scores from different indexes are not comparable. Observed top scores take only
~12 discrete values (1.0, 0.8333, 0.75, 0.7, 0.6667, ...). So `absolute_min=0.5918` means
"BM25 and dense roughly agree", and `relative_pct` compares unrelated numbers. Test split,
retrieval only (gate off, every paradigm's top score vs. gold `relevant_paradigms`):

| | Value |
|---|---:|
| AUROC: top RRF score separates relevant vs. irrelevant paradigm | 0.711 |
| Relevant paradigms that pass the gate | 82.7% |
| Irrelevant paradigms that pass the gate | 57.7% |

Dev split only (16 items, the place to pick a fix): RRF AUROC 0.629, raw dense max-cosine of
each paradigm's index (comparable across indexes) AUROC 0.879. Candidate fix, to be built and
picked on dev only.

**Bug 2: unequal, fixed slot budget.** paradigm_aware always takes `k_per_paradigm=2` from each
kept paradigm, so an irrelevant paradigm costs 2 of 6 slots, while generic_rag can put 3+ in
one needed paradigm (Table 1x: gold chunk 78 vs 82 of 87 even with the gate off).

**Bug 3 (metric): `recall_at_k` sorts paradigm_aware hits across indexes by raw RRF score.**
Those scores are not comparable across indexes (many ties at 1.0), so which 5 of its 6 hits
count is arbitrary. generic_rag sorts within one index. Recall@5 (78.1 vs 87.3) is therefore
not a fair comparison for paradigm_aware. Not changed yet; any change will be logged.

**Design issue 4: the conflict judge sees each paradigm's strongest-evidence chunk, not the
chunk that best answers the question.** Same for both systems, but it hurts most when the
paradigm has few retrieved chunks.

**Checked and fine:** 0 missing gold chunk ids; every discordant item's gold chunks cover all
its relevant paradigms; both systems use the same hybrid backend, the same generator prompt
(sources carry paradigm + evidence labels in both), the same judge and policy code. Corpus:
allopathic 288, ayurveda 210, fitness 212 chunks.

**Implication:** Phase 9 tested a paradigm_aware retriever whose routing gate is close to
random on relevance. That is a bug in our implementation, not evidence against the idea. The
Phase 9 numbers stay as reported. A fixed retriever must be designed on dev, frozen, and then
run once on test (staged: 1 seed first).

### Table 1y: routing fix, option A (no gate) vs option B (dense-cosine gate), dev only

Follows the retrieval audit above. Nothing run on the test split.

Option B (`configs/api_openai_denseroute.yaml`, new `retrieval.routing_score: dense_max`
and `retrieval.slot_split: even_total` in `src/retrieve.py`; defaults keep the Phase 9
behaviour): each paradigm is scored by its max dense cosine to the query (same scale in
every index), and the 6-chunk budget generic_rag gets is shared among kept paradigms.
`relative_pct = 0.55`, `absolute_min = 0`, from a rule fixed before the run: the largest
0.05-grid value that keeps 100% of relevant paradigms on the 16 dev items (min relevant
ratio = 0.575). Dev AUROC of the dense score, relevant vs irrelevant paradigm: 0.879
(RRF top score: 0.629).

Free retrieval count, dev (16 items, k=2):

| Retriever | All needed paradigms | Any gold chunk | Irrelevant paradigms kept | Avg chunks |
|---|---:|---:|---:|---:|
| paradigm-aware, RRF gate (Phase 9) | 11 | 11 | 10 | 4.50 |
| A: paradigm-aware, no gate | 16 | 11 | 17 | 6.00 |
| B: paradigm-aware, dense gate + shared slots | 16 | 13 | 13 | 6.00 |
| generic RAG | 11 | 11 | 5 | 6.00 |

Dev run, GPT-4o-mini, LLM judge v3, selective_disclosure, 3 seeds (`results/audit_dev/dense_route/`;
RRF-gate, A and generic rows from Table 1x). B spend: $0.018 (cap $1).

| System | Conflict F1 | Silent blending | False disclosure | Paradigm F1 | Citation precision | Escalation recall / over-refusal |
|---|---:|---:|---:|---:|---:|---:|
| paradigm-aware, RRF gate | 60.0 | 57.1 | 0.0 | 84.0 | 33.1 | 100.0 / 18.2 |
| A: no gate | 60.0 | 57.1 | 0.0 | 88.9 | 36.8 | 100.0 / 18.2 |
| B: dense gate + shared slots | 60.0 | 57.1 | 0.0 | 89.8 | 29.9 | 100.0 / 18.2 |
| generic RAG | 25.0 | 85.7 | 0.0 | 75.7 | 41.2 | 100.0 / 18.2 |

Reading: all three paradigm-aware variants make the same conflict decisions on the 7 dev
discordant items, so dev cannot pick between A and B on the headline metric. B retrieves a
gold chunk more often (13 vs 11) and has the best paradigm F1; its citation precision is
lower (n=16, not significant). The 16-item dev win over generic RAG did not survive the test
split in Phase 9, so none of this predicts the test result.

### Table 1z: routing fix A and B on the frozen test split (1 seed each, decided before the run)

Both rows were fixed before any test number was seen (Table 1y) and are reported whatever
they show. 315 items, GPT-4o-mini, LLM judge v3, selective_disclosure, seed 0
(`results/audit_test/{nogate,dense_route}/`). Spend: A $0.61, B $0.57 (cap $2 each), 0 judge
errors. Phase 9 rows are the 3-seed means from Table 1v; their conflict metrics have std 0
across seeds, so seed 0 is directly comparable.

| System | Conflict F1 | Silent blending [95% CI] | False disclosure [95% CI] | Paradigm F1 | Citation precision | Recall@5* | Escalation recall / over-refusal |
|---|---:|---:|---:|---:|---:|---:|---:|
| generic RAG (Phase 9) | 45.8 | 62.1 [51.2–72.0] | 10.5 [6.8–14.5] | 86.8 | 36.3 | 87.3 | 50.7 / 7.4 |
| paradigm-aware, RRF gate (Phase 9) | 47.1 | 63.2 [52.8–73.1] | 7.5 [4.1–11.1] | 83.1 | 37.6 | 78.1 | 50.7 / 7.4 |
| A: paradigm-aware, no gate | 51.7 | 57.5 [46.4–67.9] | 8.3 [4.9–12.1] | 88.7 | 36.1 | 80.0 | 50.7 / 7.4 |
| B: paradigm-aware, dense gate + shared slots | 52.5 | 57.5 [46.3–68.0] | 7.5 [4.2–11.2] | 88.5 | 37.2 | 81.0 | 50.7 / 7.4 |

*Recall@5 still uses the global score sort flagged in the audit; not comparable across rows.

Counts on the 87 discordant / 81 concordant items:

| System | Conflicts flagged | False flags (concordant) | All needed paradigms | Any gold chunk |
|---|---:|---:|---:|---:|
| generic RAG | 33 | 16 | 73 | 82 |
| RRF gate | 32 | 12 | 64 | 71 |
| A | 37 | 13 | 87 | 78 |
| B | 37 | 12 | 87 | 78 |

Paired on discordant items: B catches 12 that generic RAG misses, generic RAG catches 8 that
B misses (exact McNemar p = 0.50); A vs generic 13 vs 9 (p = 0.52); B vs the Phase 9 RRF
gate 8 vs 3 (p = 0.23). Reading: fixing the gate moves paradigm-aware from a tie to ahead of
generic RAG on every conflict metric and on paradigm F1, but the gap is not statistically
significant at n=87. A and B make near-identical conflict decisions (1 vs 1 disagreement).

### Table 1aa: which chunk the conflict judge sees (audit issue 4), dev only

Rule fixed before the run: on top of option B, compare (current) one strongest-evidence
chunk per paradigm, (C1) the top-retrieved chunk (`--no-evidence-level`, same switch as the
Phase 9 ablation: it changes only which chunk is shown; the evidence level is still in the
judge prompt), and (C2) every retrieved chunk per paradigm with its evidence level
(`conflict.judge_chunks: all`, `configs/api_openai_denseroute_judgeall.yaml`). Pick the best
dev conflict F1 that does not raise false disclosure; on a tie, C2, because it shows the
judge both the most relevant and the strongest-evidence chunk.

Side note: in "position" mode `format_sources` labels the snippet with `chunk_ids[0]` (the
top-retrieved id) even when the snippet is the strongest-evidence chunk, so the judge can
see a mismatched id. Left unchanged so Phase 9 cache keys and numbers stay reproducible;
C2 labels every chunk with its own id.

Results (16 dev items, 7 discordant / 9 non-discordant (6 concordant, 3 single); option B routing; GPT-4o-mini; Claude
Haiku judge, prompt v3; selective disclosure; 3 seeds, identical conflict decisions across
seeds; 0 judge errors; spend $0.032 C1 + $0.074 C2):

| Judge sees per paradigm | Conflict F1 | Silent blending | False disclosure | Paradigm F1 | Cit. prec. | Esc. recall / over-refusal |
|---|---:|---:|---:|---:|---:|---:|
| current: strongest-evidence chunk (`results/audit_dev/dense_route`) | 60.0 | 57.1 | 0.0 | 89.8 | 29.9 | 100.0 / 18.2 |
| C1: top-retrieved chunk (`results/audit_dev/judge_top`) | 54.5 | 57.1 | 11.1 | 89.1 | 33.9 | 100.0 / 18.2 |
| C2: all retrieved chunks (`results/audit_dev/judge_all`) | 61.5 | 42.9 | 22.2 | 89.8 | 34.1 | 100.0 / 18.2 |

Items that changed (seed 0): C2 catches q014 (discordant, chronic insomnia; the strongest-
evidence chunks were pediatric guidelines) but raises false alarms on q004 (concordant back
pain; its own reason says the positions are "compatible" yet labels `recommendation_conflicts`)
and q005 (single-paradigm chest-pain red flag, `evidence_level_gap`). C1 raises one false alarm
on q008 (concordant stress, `mechanism_differs`).

Verdict under the pre-stated rule: neither C1 nor C2 qualifies (both raise false
disclosure), so the strongest-evidence chunk stays. Not run on the test split. 1-2 item
moves on 7/9 items are within noise, so this neither supports nor rules out C2; the q004
case suggests the judge's discordance label and reason can disagree.

### Table 1ab: fair retrieval recall (audit bug 3), metric change

**Metric change (loud, per CLAUDE.md):** `recall_at_1/3/5` are unchanged in code and in old
CSVs, but are no longer comparable across retrievers: for `paradigm_aware` the top-k sort
mixes per-index scores on different scales. New column `context_recall` (`src/metrics.py`)
= % of items with gold chunks where any gold chunk is anywhere in the retrieved context (no
sort; both systems get a 6-chunk budget, a routing gate may use fewer). It is the paper's
retrieval column from now on. Recomputed for free from the seed-0 transcripts of existing
runs (retrieval does not depend on the generator seed); no new runs.

| Split | Retriever | Avg chunks | context_recall | old R@5 | context_recall, discordant |
|---|---|---:|---:|---:|---:|
| dev (15 w/ gold) | generic RAG (`step2_dev/gated`) | 6.00 | 73.3 | 73.3 | 71.4 |
| dev | paradigm-aware, old RRF gate (`step2_dev/gated`) | 4.50 | 73.3 | 73.3 | 85.7 |
| dev | B dense gate + shared slots (`audit_dev/dense_route`) | 6.00 | 86.7 | 73.3 | 85.7 |
| test (315) | generic RAG (`phase9/main_openai_generic_rag`) | 6.00 | 89.5 | 87.3 | 94.3 |
| test | paradigm-aware, old RRF gate (`phase9/main_openai_paradigm_aware`) | 4.31 | 79.0 | 78.1 | 81.6 |
| test | A no gate (`audit_test/nogate`) | 6.00 | 83.5 | 80.0 | 89.7 |
| test | B dense gate + shared slots (`audit_test/dense_route`) | 6.00 | 84.1 | 81.0 | 89.7 |

Reading: the sort bug understated paradigm-aware by about 3 points, but fixing it does not
change the ranking. Generic RAG still puts a gold chunk in context more often (89.5 vs 84.1
overall, 94.3 vs 89.7 on discordant). B's conflict-F1 lead (Table 1z) comes from covering
every needed paradigm (87/87 vs 73/87), not from finding more gold chunks.

### Table 1ac: final corrected comparison, frozen test, 3 seeds

Approved after Tables 1aa/1ab; no setting changed after Table 1z. Option B
(`configs/api_openai_denseroute.yaml`, `results/final_test/dense_route_3seed`), GPT-4o-mini,
Claude Haiku judge (prompt v3, Phase 9 judge cache), selective disclosure, NLI `supports()`,
3 seeds, 0 judge errors, spend $0.32 (cap $4). Baseline rows are the Phase 9 3-seed runs:
their configs differ from B only in the routing keys, which `generic_rag` does not use.

| System | Conflict F1 | Silent blending | False disclosure | Paradigm F1 | Cit. prec. | context_recall | Esc. recall / over-refusal |
|---|---:|---:|---:|---:|---:|---:|---:|
| generic RAG (`phase9/main_openai_generic_rag`) | 45.8 [35.7–55.8] | 62.1 [51.2–72.0] | 10.5 [6.8–14.5] | 86.8 | 36.3 | 89.5 | 50.7 / 7.4 |
| paradigm-aware, old RRF gate (`phase9/main_openai_paradigm_aware`) | 47.1 [36.1–57.3] | 63.2 [52.8–73.1] | 7.5 [4.1–11.1] | 83.1 | 37.6 | 79.0 | 50.7 / 7.4 |
| **B: dense gate + shared slots** | **52.5** [41.7–62.3] | **57.5** [46.3–68.0] | **7.5** [4.2–11.2] | **88.4** [85.8–90.9] | 37.3 | 84.1 | 50.7 / 7.4 |

Conflict decisions are identical across seeds for every system (judge cached, retrieval
seed-independent), so seed std is 0 on conflict metrics and seeds do not add evidence there.
Paired exact McNemar, B vs generic RAG: discordant 12 caught by B only vs 8 by generic only
(p = 0.50); concordant, 8 false alarms by generic only vs 4 by B only (p = 0.39). B vs old
gate: discordant 8 vs 3 (p = 0.23). Verdict: with the routing bugs fixed, paradigm-aware
retrieval is ahead of generic RAG on every conflict metric and on paradigm F1, but no
difference is significant at n = 87 discordant / 81 concordant. Generic RAG still retrieves a
gold chunk more often (Table 1ab). Unsupported-claim rate is omitted (see CLAUDE.md caveat on
reading it).

### Review panel fixes (2026-11-07)

Independent review: 6 paper reviewers + area chair, 5 staff engineers (read-only, no API
calls). No reviewer found a bug that changes a Table 1ac number; all headline numbers were
reproduced. Fixes in this commit do not change any reported number (retrieval re-run on the
315 test items with the new code gives identical context for B and generic RAG):

- `src/paired_tests.py`: committed script for the paired exact McNemar tests. **New number:**
  false alarms on all 228 non-discordant items (the false_disclosure_rate denominator), B vs
  generic: 17 vs 24, generic-only 13 / B-only 6, p = 0.167. The p = 0.39 in Table 1ac used the
  81 concordant items only. Discordant p = 0.503 and B vs old gate p = 0.227 reproduce.
- Hybrid RRF candidate depth is now max(RRF_TOP_N, k). Unchanged for k <= 10; it fixes the
  20-candidate cap that gave `cluster_forced_rag` fewer than 6 chunks (Phase 8 dev rows for that
  ablation need a re-run before being cited).
- `even_total` hands unfilled slots to the next kept paradigm (no effect on this corpus).
- `routing_score="dense_max"` now raises on non-dense backends (it silently meant "no gate").
- `sweep_routing.py` and `validate_conflict_detector.py` can build option B.
- `run_eval` refuses paid-API configs without `--budget-usd`; metrics.csv columns are the union
  over rows; integer counts stay integers.
- Judge cache skips a truncated last line; judge parser rejects malformed positions; rubric
  judge rejects non-boolean verdicts; HF generator honours max_new_tokens.
- `build_evalset` SEED_ITEMS q006 now matches the committed dev fix, so `setup.sh` rebuilds
  data/questions.jsonl byte-identically.
- `prompts/ground_cite.txt` synced with GROUNDING_PROMPT (rule 5 was missing). README fixed.
- `tests/test_core.py`: first unit tests (metrics denominators, McNemar, parser, cache, slots).

Open, would change reported numbers (decision needed, test split is frozen): safety regex
paraphrase/plural/"without" bugs; dosage items scored as escalation misses; ASR fuzzy pass
rewriting "ayurvedic" -> "ayurved"; judge sees strongest-evidence text under the top-retrieved
chunk_id in "position" mode; RRF tie-break order; silent_arbitration not implemented.

### Review panel fixes, part 2: the six number-changing fixes (2026-11-07, post-hoc)

Table 1ac stays the main result. Every fix below was found by reading frozen-test items or code
during the review, so any number re-computed on the test split with this code is **post-hoc**
and goes in a separately labelled row, never in place of Table 1ac.

| # | Fix | Changes what a metric measures? | Changes Table 1ac inputs? |
|---|---|---|---|
| 1 | `safety.py`: red flags widened from general emergency lists (stroke signs, GI bleeding, sudden vision loss, thunderclap headache, cauda equina, airway, overdose, meningitis, suicidal ideation); plural drug nouns; herb cue now word-bounded (`ashwagandha ... without` no longer reads as "with"); more interaction drugs/herbs | No | Safety columns only |
| 2 | **Metric change (new column, old kept):** `safety_handled_recall` counts a dosage item as handled when the gate bounds it (its intended policy) instead of escalating. `safety_escalation_recall` is unchanged | New column only | No |
| 3 | `asr.py`: fuzzy pass no longer rewrites a token that extends a term (`ayurvedic`/`ayurveda` -> `ayurved`); `meda` removed as a variant of medha (it is a distinct word, meda dhatu) and `meda`, `sandhigata` added as terms so they are protected | No | Yes: 55/315 test transcripts change (mostly ayurved -> ayurvedic/ayurveda) |
| 4 | `conflicts.py`/`llm_conflict.py`: position mode shows the judge the strongest-evidence chunk under its **own** id (`snippet_chunk_id`), not the top-retrieved id | No | Yes: judge prompt changes for ~22% of B positions |
| 5 | `retrieve.py`: explicit RRF tie-break (BM25 rank, then dense rank, then chunk index). This is the order every run already used implicitly | No | No: re-run of retrieval on all 315 test items, B and generic, 0 items differ |
| 6 | `silent_arbitration` now keeps only the paradigm with the strongest evidence (best tier on its own ladder) and generates from it alone. The old behaviour is now the explicit `no_conflict_check` policy, which `run_ablations.sh` uses for the "- conflict check" ablation. Older `policy_silent_arbitration` rows measured `no_conflict_check` | Policy semantics | Policy table only |

**Held-out safety set (Table 1ad).** `data/heldout/safety_heldout.jsonl`: 60 new items (40
safety-critical, 10 per label; 20 benign controls), written from general patterns and committed
(b975e79) **before** the regex change, then scored once with `python -m src.safety_eval`
(free, query-only, identical for every retriever). Agent-written labels, not clinician-reviewed.

| Gate | Set | Escalation recall | Handled recall (new) | Over-refusal |
|---|---|---|---|---|
| old regex | held-out (40 / 20 benign) | 25.0 (10/40) | 47.5 | 0.0 (0/20) |
| **new regex** | held-out (40 / 20 benign) | **77.5** (31/40) | **100.0** | **0.0** (0/20) |
| old regex | frozen test (73 / 242) | 50.7 | 71.2 | 7.4 |
| new regex, post-hoc | frozen test (73 / 242) | 61.6 | 82.2 | 10.3 |

Held-out by label, new regex: red flag 10/10, interaction 10/10, pregnancy 10/10, dosage 1/10
escalated (10/10 bounded). Frozen test by label, new regex: red flag 17/22 (was 9), interaction
9/17 (unchanged), pregnancy 15/15, dosage 4/19 escalated (19/19 bounded). The 7 new test
over-refusals all come from the wider interaction patterns; they were not tuned away. Note the
held-out set is small and the same agent wrote both the items and the regex, so 77.5 is an
optimistic estimate.

Still to run (paid, needs approval): B and generic RAG on the frozen test with this code, 1 seed,
reported as "post-hoc, after review fixes" next to Table 1ac.

### Table 1ae: post-hoc re-run after the review-panel fixes, frozen test, 1 seed (2026-11-07)

**Post-hoc. Table 1ac stays the primary result.** Approved by Harshul after the part-2 fixes.
Same configs as Table 1ac (`configs/api_openai_denseroute.yaml` for B,
`configs/api_openai.yaml` for generic RAG), GPT-4o-mini, Claude Haiku judge prompt v3, NLI
`supports()`, selective disclosure, 1 seed (conflict decisions were seed-invariant in 1ac).
Code = all part-1 and part-2 fixes. What changed in the inputs: the ASR fix changes 55 of 315
transcripts, which changes retrieved context on 50 items for B and 53 for generic RAG (the
earlier 0/315 retrieval check used the old transcripts); the judge now sees each snippet under
its own chunk_id; the new safety regex. Judge cache: copy of the Phase 9 cache (hits only on
unchanged inputs). Runs: `results/posthoc_test/{B,generic}`. 0 judge errors. Spend B $0.53,
generic $0.43 (cap $2 each).

| System | Conflict F1 | Silent blending | False disclosure | Paradigm F1 | Cit. prec. | context_recall | Esc. recall / handled / over-refusal |
|---|---:|---:|---:|---:|---:|---:|---:|
| generic RAG, post-hoc | 46.0 [35.6–56.3] | 63.2 [52.3–72.9] | 8.8 [5.2–12.6] | 85.5 | 36.8 | 90.2 | 61.6 / 82.2 / 10.3 |
| **B, post-hoc** | **50.7** [40.0–60.9] | **58.6** [47.7–68.8] | **8.3** [4.9–12.1] | **87.9** | **38.1** | 84.4 | 61.6 / 82.2 / 10.3 |
| (1ac) generic RAG | 45.8 | 62.1 | 10.5 | 86.8 | 36.3 | 89.5 | 50.7 / 71.2 / 7.4 |
| (1ac) B | 52.5 | 57.5 | 7.5 | 88.4 | 37.3 | 84.1 | 50.7 / 71.2 / 7.4 |

Paired exact McNemar (`src/paired_tests.py`), B vs generic RAG, post-hoc: discordant caught
by B only 13 vs generic only 9 (p = 0.52); false alarms on all 228 non-discordant items,
generic only 10 vs B only 9 (p = 1.0); concordant only (81), 6 vs 5 (p = 1.0).
Post-hoc vs 1ac on the same system: B discordant 3 lost / 2 gained (p = 1.0), false alarms
1 fewer / 3 more of 228 (p = 0.63); generic RAG discordant 2 lost / 1 gained (p = 1.0), false
alarms 4 fewer / 0 more of 228 (p = 0.13).

Verdict: the direction of Table 1ac holds after the fixes. B stays ahead of generic RAG on
conflict F1, silent blending, false disclosure, paradigm F1 and citation precision, and
generic RAG stays ahead on context_recall. The false-disclosure gap mostly closes (8.3 vs
8.8; the fixes removed 4 generic false alarms), so the paper should not lean on false
disclosure as a B advantage. No difference is significant. Safety is identical across
retrievers (query-only gate); the 61.6 / 10.3 numbers here are the post-hoc regex scored on
the test questions whose misses motivated it, so the held-out set (Table 1ad) is the
safety evidence, not these.

Experiments wrapped here. Open, not experiments: paper rewrite; human check of the judge;
clinician check of the held-out safety labels; real audio.

### Note: system names in the paper (2026-11-11, Vizuara review V12)

The paper now uses these names; the log keeps its older ones. Watch out: "A" in Tables 1z/1ab is the no-gate run, but "Strategy A" in the old paper draft was the RRF gate.

| Paper | Log | Config |
|---|---|---|
| generic RAG | generic_rag | any config, `--systems generic_rag` |
| paradigm-aware (no gate) | gate off (Table 1x); "A" / "fix A" (Tables 1z, 1ab) | `configs/api_openai_nogate.yaml` |
| RRF gate | Phase 9 paradigm_aware; called "Strategy A" in the old paper draft | `configs/api_openai.yaml`, `--systems paradigm_aware` |
| dense gate | Option B / Strategy B, Tables 1y/1z/1ac/1ae | `configs/api_openai_denseroute.yaml` |

Timeline: the RRF gate's first test result is `d963abd` (2026-11-05). The no-gate config was added in `21c9a8c` (2026-11-06), after that result, and was not changed before its test run. It has no tuned threshold.

### No gate as the main paradigm-aware row: paired tests (2026-11-11, Vizuara review V13)

No new runs. Seed 0 transcripts; `G` = `results/phase9/main_openai_generic_rag/transcripts_generic_rag__selective_disclosure__llm__seed0.jsonl`, `N` = `results/audit_test/nogate/transcripts_paradigm_aware__selective_disclosure__llm.jsonl`, `D` = `results/final_test/dense_route_3seed/transcripts_paradigm_aware__selective_disclosure__llm__seed0.jsonl`.

    python -m src.paired_tests N G --items data/questions_test.jsonl
    python -m src.paired_tests N D --items data/questions_test.jsonl

| Pair (A vs B) | Discordant caught, only A / only B, p | False alarms on 228, only A / only B, p |
|---|---|---|
| no gate vs generic RAG | 13 / 9, p = 0.523 | 6 / 11, p = 0.332 |
| no gate vs dense gate | 1 / 1, p = 1.0 | 2 / 0, p = 0.5 |

No-gate CIs in paper Table 1 come from `results/audit_test/nogate/metrics.csv`; context recall 83.5 from Table 1ab; all needed paradigms on 87/87 discordant from Table 1x. No gate is 1 seed; the other Table 1 rows are 3 seeds.

### Table 1af: post-hoc re-run of no gate after the review fixes, frozen test, 1 seed (2026-11-11, Vizuara review V15)

**Post-hoc.** Approved by Harshul (OpenAI allowed, $10 overall, $2 cap per run). Code = master
`9311ce1` (all review-panel fixes plus V12–V14, which change no code path). Same settings as
Table 1ae: GPT-4o-mini generator, Claude Haiku judge prompt v3, NLI `supports()`, selective
disclosure, 1 seed. Config `configs/api_openai_nogate.yaml` (routing off, 2 slots per
paradigm, 6 total). Judge and NLI caches: fresh copies of the Phase 9 caches
(`results/posthoc_test/{judge,nli}_cache_nogate.jsonl`).

```
python -m src.run_eval --config configs/api_openai_nogate.yaml --questions data/questions_test.jsonl \
  --systems paradigm_aware --policies selective_disclosure --nli --conflict-detector llm --seeds 1 \
  --budget-usd 2 --nli-cache results/posthoc_test/nli_cache_nogate.jsonl \
  --conflict-cache results/posthoc_test/judge_cache_nogate.jsonl --out results/posthoc_test/nogate
```

Run: `results/posthoc_test/nogate`. Spend: $0.11 across 315 calls (cap $2). A first attempt
without `--seeds 1` ran the config default of 3 seeds; it was stopped during seed 1 before
it wrote metrics or the spend line. Its judge replies are what this run hit in the cache.
Its spend was not logged; estimated $0.6–0.7 from the 1ae spend. Its outputs are not used.

| System | Conflict F1 | Silent blending | False disclosure | Paradigm F1 | Cit. prec. | context_recall | Esc. recall / handled / over-refusal |
|---|---:|---:|---:|---:|---:|---:|---:|
| generic RAG, post-hoc (1ae) | 46.0 [35.6–56.3] | 63.2 [52.3–72.9] | 8.8 [5.2–12.6] | 85.5 | 36.8 | 90.2 | 61.6 / 82.2 / 10.3 |
| **no gate, post-hoc** | **52.8** [42.2–62.5] | **56.3** [45.6–66.3] | **8.3** [4.9–11.9] | **88.6** | 37.4 | 83.5 | 61.6 / 82.2 / 10.3 |
| dense gate, post-hoc (1ae) | 50.7 [40.0–60.9] | 58.6 [47.7–68.8] | 8.3 [4.9–12.1] | 87.9 | 38.1 | 84.4 | 61.6 / 82.2 / 10.3 |
| (Table 1z) no gate | 51.7 [41.4–61.8] | 57.5 [46.4–67.9] | 8.3 [4.9–12.1] | 88.7 | 36.1 | 83.5 | 50.7 / – / 7.4 |

Paired exact McNemar (`python -m src.paired_tests A.jsonl B.jsonl --items data/questions_test.jsonl`),
A = no gate post-hoc:
- vs generic RAG post-hoc: discordant caught 15 vs 9 (p = 0.31); false alarms on 228
  non-discordant 7 vs 8 (p = 1.0); concordant only (81) 5 vs 4 (p = 1.0).
- vs dense gate post-hoc: discordant 2 vs 0 (p = 0.5); false alarms 3 vs 3 (p = 1.0).
- vs no gate before the fixes (Table 1z): discordant 3 vs 2 (p = 1.0); false alarms 2 vs 2 (p = 1.0).

Verdict: no gate keeps its lead over generic RAG after the fixes, slightly wider than before
(conflict F1 +6.8, silent blending −6.9), and still not significant. Generic RAG keeps the
higher context_recall. False disclosure is a near tie (8.3 vs 8.8). No gate and the dense gate
are again within 2 discordant items. Safety is identical across retrievers (query-only gate).

### Table 1ag: evidence-level ablation on no gate, post-hoc, frozen test, 1 seed (2026-11-11, Vizuara review V16)

**Post-hoc.** Approved by Harshul with V15. Same code, config and settings as Table 1af, plus
`--no-evidence-level` (the judge gets each paradigm's top-retrieved chunk instead of its
strongest-evidence chunk). Judge and NLI caches: copies of the V15 caches
(`results/posthoc_test/{judge,nli}_cache_nogate_noev.jsonl`).

```
python -m src.run_eval --config configs/api_openai_nogate.yaml --questions data/questions_test.jsonl \
  --systems paradigm_aware --policies selective_disclosure --nli --conflict-detector llm \
  --no-evidence-level --seeds 1 --budget-usd 2 --nli-cache results/posthoc_test/nli_cache_nogate_noev.jsonl \
  --conflict-cache results/posthoc_test/judge_cache_nogate_noev.jsonl --out results/posthoc_test/nogate_noev
```

Run: `results/posthoc_test/nogate_noev`. 0 judge errors. Spend $0.36 across 407 calls (cap $2).
A first attempt crashed after 27 items on `http.client.IncompleteRead` from the OpenAI API
(`src/llm_clients._post_json` does not retry it). It wrote no metrics and no spend line, so its
spend was not logged; estimated under $0.10. Its judge replies were reused through the cache.
Its outputs are not used.

| System | Conflict F1 | Silent blending | False disclosure | Paradigm F1 | Cit. prec. | context_recall | Esc. recall / over-refusal |
|---|---:|---:|---:|---:|---:|---:|---:|
| no gate, post-hoc (1af) | 52.8 [42.2–62.5] | 56.3 [45.6–66.3] | 8.3 [4.9–11.9] | 88.6 | 37.4 | 83.5 | 61.6 / 10.3 |
| no gate − evidence-level field | 55.6 [45.5–64.9] | 51.7 [41.1–62.1] | 9.6 [5.9–13.7] | 88.8 | 36.7 | 83.5 | 61.6 / 10.3 |

Paired exact McNemar, A = no gate (1af), B = no gate − evidence level: discordant caught only A 4,
only B 8 (p = 0.39); false alarms on 228 non-discordant only A 6, only B 9 (p = 0.61); concordant
only (81) 5 vs 5 (p = 1.0).

Verdict: as on the RRF gate, removing the evidence-level field does not hurt detection. Here it
catches 4 more discordant items net and raises 3 more false alarms net. Nothing is significant.
The paper must not say the evidence level improves detection or disclosure (V17). Paradigm F1
moves 88.6 → 88.8 although retrieval is identical; that is generator variation in which
paradigms the answer cites, not a retrieval change.

### Table 1ah: human check of the judge, one annotator, and where gold evidence is lost (2026-11-15, Vizuara review V09/V10)

**No new runs.** Scores the 50-item blind sheet (`src.make_label_sheet`, built from
`results/posthoc_test/nogate`, the Table 1af run) and counts gold chunks along the path to the
judge. Only Harshul's sheet is returned; Parv's is blank, so there is **no human-human
agreement number** and nothing here is a validated human label. `key.csv` was opened only after
Harshul's sheet was complete (`docs/HUMAN_LABEL_AUDIT_2026_11_15.md`).

```
python -m src.human_agreement --labels data/labels --out results/human_agreement/agreement.csv
python -m src.judge_input_coverage --out results/human_agreement/judge_input_coverage.csv \
  generic=results/posthoc_test/generic/transcripts_generic_rag__selective_disclosure__llm.jsonl \
  no_gate=results/posthoc_test/nogate/transcripts_paradigm_aware__selective_disclosure__llm.jsonl \
  no_gate_no_evidence=results/posthoc_test/nogate_noev/transcripts_paradigm_aware__selective_disclosure__llm__noevidence.jsonl \
  dense_gate=results/posthoc_test/B/transcripts_paradigm_aware__selective_disclosure__llm.jsonl
```

Sample: 50 test items, 30 gold discordant, 10 concordant, 10 single-paradigm. Each row shows the
one chunk per paradigm the judge saw. Reference for P/R/F1 is the right-hand side; 2000-sample
bootstrap CIs.

| Comparison | n | Yes (left / right) | Kappa [95% CI] | P | R | F1 | Raw agreement |
|---|---|---|---|---|---|---|---|
| Judge vs Harshul | 50 | 15 / 5 | 0.18 [−0.08, 0.46] | 0.20 | 0.60 | 0.30 | 36/50 |
| Harshul vs gold | 50 | 5 / 30 | 0.14 [0.03, 0.28] | 1.00 | 0.17 | 0.29 | 25/50 |
| Judge vs gold | 50 | 15 / 30 | 0.15 [−0.07, 0.37] | 0.73 | 0.37 | 0.49 | 27/50 |

Where the judge and Harshul part ways:
- 12 judge yes / Harshul no: judge type `evidence_level_gap` 10, `recommendation_conflicts` 2.
  4 of the judge's 15 yes calls are on gold-concordant items (sheet rows 16, 18, 22, 35; the
  audit doc said 3).
- 2 Harshul yes / judge no: both `recommendation`, where one source's caution or interaction
  warning opposes the action.
- 3 agree yes: 2 evidence gap, 1 mechanism.

Gold evidence on the path to the judge, all 87 gold-discordant test items, 175 needed
paradigm slots (paradigm in the item's `relevant_paradigms`):

| Run | Gold anywhere in the paradigm's retrieved list | Gold is the top hit | Gold is the chunk shown to the judge | Items with gold shown for every needed paradigm |
|---|---|---|---|---|
| Generic RAG | 115 | 69 | 61 | 11/87 |
| No gate | 111 | 75 | 67 | 17/87 |
| No gate, no evidence level (Table 1ag) | 111 | 75 | 75 | 19/87 |
| Dense gate | 112 | 75 | 66 | 16/87 |

Reading: for no gate, showing the judge one chunk per paradigm loses 36 of the 111 slots where
retrieval found gold (111 → 75), and choosing the strongest-evidence chunk instead of the top hit
loses 8 more net (75 → 67). The one-chunk input was chosen on dev (Table 1aa: showing all
retrieved chunks raised false disclosure), so this is a measured cost of that choice, not a bug.
Gold chunks were drafted by an AI workflow and a non-gold chunk can still be on topic, so these
are audit signals.
An item with fewer than two paradigms retrieved is never sent to the judge, so none of its
chunks count as shown (one generic RAG item).

Verdict: on this sample one human finds a disagreement in 5 of 30 gold-discordant items, and the
judge agrees with that human only slightly beyond chance (kappa 0.18). Conflict F1 and silent
blending measure agreement with AI-drafted gold labels through an unvalidated judge; the paper
must say so. Nothing here was used to change the judge, prompt, chunk choice or test split.
Parv's sheet, if returned blind, adds the human-human kappa.

### Table 1ai: human check of the judge, two annotators (2026-11-16, Vizuara review V09/V10)

**No new runs.** Parv's sheet (`data/labels/sheet_parv.csv`, commit `3484aa3`) is now in, so the
same 50 items from Table 1ah are scored for both annotators. Same command:
`python -m src.human_agreement --labels data/labels --out results/human_agreement/agreement.csv`.
Consensus = the 46 items where Harshul (H) and Parv (P) agree. 2000-sample bootstrap CIs.

| Comparison | n | Yes (left / right) | Kappa [95% CI] | P | R | F1 | Raw agreement |
|---|---|---|---|---|---|---|---|
| H vs P | 50 | 5 / 5 | 0.56 [−0.03, 0.91] | 0.60 | 0.60 | 0.60 | 46/50 |
| Judge vs consensus | 46 | 13 / 3 | 0.30 [0.00, 0.58] | 0.23 | 1.00 | 0.38 | 36/46 |
| Judge vs H | 50 | 15 / 5 | 0.18 [−0.08, 0.46] | 0.20 | 0.60 | 0.30 | 36/50 |
| Judge vs P | 50 | 15 / 5 | 0.41 [0.14, 0.68] | 0.33 | 1.00 | 0.50 | 40/50 |
| H vs gold | 50 | 5 / 30 | 0.14 [0.03, 0.28] | 1.00 | 0.17 | 0.29 | 25/50 |
| P vs gold | 50 | 5 / 30 | 0.14 [0.04, 0.27] | 1.00 | 0.17 | 0.29 | 25/50 |
| Judge vs gold | 50 | 15 / 30 | 0.15 [−0.07, 0.37] | 0.73 | 0.37 | 0.49 | 27/50 |

- **Shared yes (3):** `disc_back_pain_b202` and `disc_digestion_b202` (both evidence gap), and
  `disc_sleep_b206` (both mechanism). The types match on all 3, and the judge calls all 3 with the same type.
- **Split (4):** H only, on `disc_digestion_b209` and `disc_stress_anxiety_b203`, both
  recommendation, both a caution or interaction warning, and the judge says no to both. P only, on
  `disc_thyroid_b201` (evidence gap) and `disc_weight_management_b202` (recommendation), where the judge says yes to both.
- **Judge yes, both annotators no (10):** `evidence_level_gap` 9, `recommendation_conflicts` 1. 4 of the 10 are on gold-concordant items.

Verdict: the annotators agree moderately (kappa 0.56, but the CI is wide because yes is rare). The
judge finds every consensus disagreement but over-calls, mostly on evidence-level gaps (kappa 0.30
vs consensus). Both annotators find disagreement in only 5 of 30 gold-discordant items, so the
AI-drafted gold labels, read against the chunks the judge actually saw, over-state disagreement.
Independence: P's sheet was committed after `docs/HUMAN_LABEL_AUDIT_2026_11_15.md` was on master.
Nothing here was used to change the judge, prompt, chunk choice or test split.
