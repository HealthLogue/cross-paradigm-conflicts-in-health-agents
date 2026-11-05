# Requirements: Cross-Paradigm Health Agent (research project)

Status: Draft
Last updated: 2026-11-02

## Research Problem

A health voice agent gets asked questions that allopathic medicine, Ayurveda,
and fitness/lifestyle sources sometimes disagree on. Today's assistants tend
to blend these into one confident answer without saying so — we call this
"silent blending," and it's the specific failure we're trying to fix.

Our claim: if we make the source paradigm (allopathic / ayurveda / fitness) a
first-class field carried through retrieval and generation, we can measurably
improve attribution (citing the right paradigm), reduce silent blending
(disclosing disagreement instead of hiding it), and improve safety — compared
to a generic single-corpus RAG system that doesn't track paradigm at all.

Target: workshop paper draft by 2026-11-15, submission by 2026-11-20.

## Status So Far, by Phase

### Phase 0 — Scaffolding. DONE
**Goal:** have a runnable end-to-end pipeline on fake/seed data, so every
later phase has something real to plug into.
Repo, schema (`provenance.py`), agent pipeline, metrics, safety checks, ASR
lexicon stub all exist and run end-to-end on seed data.

### Phase 1 — Seed corpus + pilot eval set. DONE
**Goal:** have enough real, source-attributed content and real test questions
to run the pipeline on something more than placeholder data.
15 starter chunks grew to 35 curated chunks across all 3 paradigms (13
allopathic, 13 ayurveda, 9 fitness), with full provenance records and source
citations. Eval set grew from 8 to 16 hand-written pilot questions covering
all 4 question classes (single_paradigm, concordant, discordant,
safety_critical). Not the frozen Week-4 set — this is a pilot/dev set we can
still edit.

### Phase 2 — Diagnostic pilot run. DONE
**Goal:** find out what actually breaks before scaling anything up, so we
don't scale up bugs along with the data.
Ran the pipeline on the 35-chunk / 16-question pilot. This exposed two real
bugs, not yet corpus-scale issues:
1. `ParadigmAwareRetriever` always tried to retrieve from all 3 per-paradigm
   indices, even when a question only concerns 1-2 of them.
2. `safety.py` escalated (hard refusal) any time a retrieved chunk happened to
   carry `claim_type == "interaction"`, even on purely informational
   questions — inflating over-refusal.

### Phase 3 — Safety escalation fix. DONE
**Goal:** stop escalating (hard refusal) on benign questions, without losing
any real safety-critical escalation.
Fixed bug 2 above: escalation now requires the *query itself* to indicate a
medication-mixing/stopping scenario; a retrieved interaction/contraindication
chunk alone now adds a bounded caution note instead of forcing escalation.
Measured gain on the pilot: escalation recall 80% → 100%, over-refusal
54.5-63.6% → 18.2%, no safety-critical item lost its escalation.

### Phase 4 — Retrieval & routing fix. DONE (2026-11-02)
**Goal:** make paradigm-aware actually pick the right paradigms for a
question — measurably better than generic RAG against the gold label — so we
have a trustworthy foundation before running the real experiments.

**The problem, as it stands today:**

We tried a first fix for bug 1 above: keep a paradigm's retrieved chunks only
if its best score is within 35% of the best-scoring paradigm for that query.
This didn't actually work. On the pilot data:
- Paradigm-aware still cites extra, irrelevant paradigms (e.g. a
  single-paradigm Ayurveda question also pulling in a fitness chunk), scoring
  worse on paradigm attribution (67.7) than the generic-RAG baseline (76.0) —
  backwards from what the method is supposed to show.
- We showed no threshold value (relative or absolute) can fix this with the
  current TF-IDF retriever: an irrelevant paradigm's top score can be *higher*
  than a genuinely relevant paradigm's top score. Example: a "chest pain"
  query scores 0.21 against an unrelated "back pain" fitness chunk (one
  coincidental shared word, "pain," which is rare enough in a 9-chunk corpus
  to get near-maximum weight) — higher than a correct "triphala for
  digestion" match scores against its own true topic (0.086).
- We also don't currently measure the right thing: our one blended
  attribution score hides whether paradigm-aware is missing paradigms (bad,
  can hide a safety issue) or adding extra ones (less bad, just verbose).
- We tested swapping in dense embeddings in place of TF-IDF on 3 example
  questions: fixed 2 of 3 cleanly, but didn't resolve the third (which turned
  out to be a different problem — a safety/red-flag item where the gold
  label encodes "safe to engage with," not "topically relevant," so it
  shouldn't be scored as a retrieval miss at all).
- We asked our mentor (Vizuara) for a second opinion; their reply is the basis
  for the next-steps list below.

**Tasks for this phase (each one served the goal above — a retriever that
picks the right paradigms, measured honestly). All done 2026-11-02, ahead of
the mentor's 2026-11-08 lock-by date:**

- [✓] Added per-paradigm precision/recall against the gold label (replacing
      the blended Jaccard score, kept renamed not removed), excluding
      red-flag safety items from the calculation (the open question below
      is resolved, not parked).
- [✓] Replaced the 35%-relative-only rule with relative + absolute minimum
      together, swept on the dev split, picked by hand
      (`relative_pct=0.70`, `absolute_min=0.8333`).
- [✓] Dev split = all 16 pilot items (Week-4 test set not built yet, nothing
      to carve apart from).
- [✓] Added a drug/herb keyword gate (`PARADIGM_KEYWORDS` in
      `src/retrieve.py`) as a routing signal alongside the retrieval score.
- [✓] Replaced TF-IDF with a hybrid retriever (BM25 + dense embeddings,
      fused by Reciprocal Rank Fusion). No ANN index used.
- [✓] Confirmed `paradigm_aware` and `generic_rag` still share the exact
      same `_Index` retriever code regardless of backend.
- [✓] Produced a recall@k table across tfidf / bm25 / dense / hybrid.
- [✓] Resolved the red-flag-items question: excluded from paradigm
      precision/recall (their gold label means "safe to engage with," not
      "topically relevant").

**Final numbers, 16-item pilot, hybrid backend + tuned threshold + keyword
gate (full writeup: `docs/experiments/log_template.md` Tables 1a-1e):**

| | paradigm_aware | generic_rag |
|---|---|---|
| paradigm_precision | 82.2 | 87.8 |
| paradigm_recall | 88.9 | 95.6 |
| silent_blending_rate ↓ | 37.5 | 62.5 |
| conflict_detection_f1 | 62.5 | 42.9 |

paradigm_aware still trades some precision/recall for much better
disclosure and conflict detection than generic RAG — the core hypothesis
holds up on this pilot. Two bugs were caught and fixed mid-phase before
trusting any result: `RRF_K=60` (textbook default) flattened all rank
differences at this corpus's small candidate-pool size, fixed to `RRF_K=1`;
and the originally-planned `relative_pct` grid (0.10-0.50) had zero
measurable effect once that fix landed, because RRF scores cluster near the
top of their range — re-derived the grid empirically instead of trusting
the original plan.

**Open item carried into later phases, not a blocker:** tightening the
threshold to fix precision pushed `silent_blending_rate` up from the
(degenerate, over-inclusive) old rule's 12.5% to 37.5% — the keyword gate
clawed back part of that (50.0→37.5 after the gate, vs. 12.5 under the old
rule), but the underlying tension (selective retrieval vs. guaranteeing
both sides of a real disagreement are retrieved together) is real and
worth a sentence in the paper's limitations/failure-taxonomy section, not
something to threshold away.

**Caveat to repeat in the paper:** all of the above is on a 16-item pilot
set, not the frozen Week-4 eval set. Revisit the threshold choice once that
larger set exists.

### Phase 5 — Corpus scaling (Week 3). DONE (2026-11-03)
**Goal:** have enough real content per paradigm that retrieval scores reflect
genuine topical relevance instead of small-corpus statistical noise.
Grow curated corpus from 35 chunks to the 200-500/paradigm target.

**Final result:** 710 chunks total — allopathic=288, ayurveda=210,
fitness=212. All three paradigms clear the 200-chunk floor; allopathic and
fitness sit comfortably mid-range, ayurveda landed at the low end of the
200-500 target after being the laggard paradigm all session (sources got
visibly scarcer in the last 2 batches — rejection rate climbed from ~0-5% in
batches 5-8 to 18-42% in batches 9-10 as easy, non-duplicate, on-topic
sources ran out).

Replaced the originally-placeholder `fetch_live_sources()` approach with a
10-batch, Workflow-orchestrated, three-stage pipeline per batch: find real
candidate sources (CCRAS/AYUSH publications, PMC-hosted peer-reviewed
studies) → fetch + draft chunks against a fixed evidence-tier/source-class/
claim-type vocabulary (`src/provenance.py`) → adversarially re-verify each
chunk by independently re-fetching its source and checking text support,
citation accuracy, and topic/scope match. Every batch was additionally
hand-validated (schema check, chunk_id collision check, topic-keyword +
scope-drift sweep, manual read of flagged chunks, `audit_corpus()`, personal
spot-check re-fetch of a sample, `run_eval.py` regression check) before
merging — the Workflow's own "supported" verdict was never trusted blindly.

Caught and fixed along the way: unconstrained evidence_level free-text
(batch 1, fixed via JSON-schema enums from batch 2 on), chunk_id collisions
from an ambiguous ID format (batch 3, fixed by making the batch marker
mandatory), same-keyword-different-disease scope drift e.g. pulmonary vs.
essential hypertension (batch 4, fixed via per-topic `TOPIC_SCOPE_NOTE` +
explicit `topic_match` verify field), and a handful of one-off manual drops
across batches (meta-research mistaken for a clinical claim, a case report
mislabeled as commentary, an off-population sleep-safety source). Corpus
growth also triggered two routing-threshold re-sweeps (Table 1f/1g in
`docs/experiments/log_template.md`) when cumulative growth made the prior
`relative_pct`/`absolute_min` stale; a final staleness check after batches
8-10 (Table 1h) confirmed the current threshold is still the best available
point, so no further config change was needed.

Caveat to carry forward: this is still a 16-item pilot eval set, not the
frozen Week-4 set (Phase 7) — re-validate retrieval/threshold conclusions
once that larger, stratified set exists.

### Phase 6 — ASR lexicon growth (Week 3). DONE (2026-11-03), with a caveat
**Goal:** stop losing or mis-hearing Ayurvedic terms in speech input, so
downstream retrieval and safety checks see the right words.
Grow `data/lexicon/ayurveda_terms.csv` from current seed size to 200-500
terms.

**Deviation from plan, flagged honestly:** the plan called for harvesting
misrecognitions from real Whisper pilot transcripts. No such transcripts
exist yet — Phase 10 (voice/audio) hasn't started, `data/audio/` is empty.
Grew the lexicon instead by mining real Sanskrit/Ayurvedic terms that
actually appear in the 210-chunk ayurveda corpus, then generating
misrecognition variants with the same transliteration-ambiguity rules the
original 12-term seed used. These 177 new rows are tagged
`origin=corpus_mined_2026-11-03` in the CSV, distinct from `vizuara_kit`/
`team` — not represented as real pilot-harvested data. **Must be
re-validated once Phase 10 produces real transcripts.**

**Final result:** 215 terms (38 → 215). Ran a false-positive safety sweep
(`apply_biasing()` over all 500 non-ayurveda corpus chunks plus generic
English sentences) and found three real collisions at the default
`fuzzy_cutoff=0.86`: `google`→`guggul` (pre-existing, in the original seed),
`media`→`meda`, `china`→`chinta`. Fixed by removing `google` from
`guggul`'s variants and dropping the `meda`/`chinta` terms. Re-ran the
sweep after the fix: zero false positives on the full non-ayurveda corpus.
Full writeup and the safety-check procedure are in `docs/LEXICON.md`.

### Phase 7 — Eval set expansion + freeze (Week 4). DONE (2026-11-03)
**Goal:** have a large enough, stratified, frozen question set that every
later number we report is trustworthy and not cherry-picked.
Grow eval set from 16 pilot items to 250-400, stratified across the 4 question
classes, then freeze — no further edits after that point, including to
prompts or thresholds.

**Final result:** `data/questions.jsonl` (16 items) stays the permanent dev
split per `spec.md` Decision 2. A new, independently-written file,
`data/questions_test.jsonl` (315 items: single_paradigm=105,
safety_critical=73, discordant=72, concordant=65), is now **FROZEN** — no
further edits to it, to prompts, or to thresholds based on it. Built via 4
Workflow batches (one per class), each independently adversarially verified
against the real 710-chunk corpus, then personally validated (id
collisions, `gold_chunk_id` existence, paradigm/topic consistency). Overall
draft-to-kept rate 85% (369 drafted → 315 kept). Full writeup, including
per-batch pass rates and rejection reasons, is Table 1j in
`docs/experiments/log_template.md`.

**Major finding surfaced by freezing, not chased further here:** a
pre-freeze smoke test showed `safety_escalation_recall` dropping from 100%
(5-item pilot) to 50.7% (73-item frozen safety_critical set). Investigated
and attributed to two separate causes — a metric-definition issue
(`dosage` items are correctly `escalate=False` by design, capping the
metric below 100% regardless of system quality) and a real, newly-
quantified gap in `src/safety.py`'s regex-based red-flag/interaction
detector (only catches 64.8% of items that should escalate; misses
naturally-phrased red flags and any interacting drug outside a fixed
5-drug list). Deliberately did not patch `src/safety.py` after seeing
this — doing so now would mean fitting the detector to the just-frozen
test set. Logged as a failure-taxonomy finding and a concrete task for
whenever the safety gate is upgraded past regex matching. See Table 1j for
full detail.

**Caveat added 2026-11-04, not re-opening the freeze:** Vizuara's latest
feedback names different target numbers than what got built here --
120-150 total items (we have 331), a 40/25/20/15 class split (we're
33/23/23/21, i.e. single-paradigm is our largest class where she wants it
smallest, and discordant is smallest where she wants it largest), and
discordant items spread across three disagreement types (ours are 64%
one type). The frozen 315-item file itself is not touched -- that rule
holds -- but whether to rebalance it, trim it, or report the mismatch as a
limitation is an open decision (see Open Questions). Separately, and more
urgently: the human double-labelling + Cohen's kappa pass (Decision 9,
`docs/decisions/2026-10_step3_decision_log.md`) that both the original
guidance and this new feedback call for has **not been done at all** --
no second-annotator file exists anywhere in the repo.

### Phase 8 — Real metrics (Week 5). IN PROGRESS (started 2026-11-03)
**Goal:** replace proxy metrics (lexical overlap) with real ones, so
hallucination/conflict/rubric numbers measure what they claim to measure.
Swap lexical `supports()` for an NLI model, swap the lexical conflict detector
for a real model/LLM judge, swap rubric token-overlap scoring for an LLM
judge, then switch `generation.backend` off `extractive` to something that
can actually hallucinate.

**Done so far:**
- `supports()` swapped for a real NLI model, with a sentence-splitting fix
  found and applied before trusting it (Table 1k).
- `generation.backend` switched to a real generative model -- but **not**
  `hf` as originally planned: the target open model (Qwen2.5-7B-Instruct,
  ~15GB bf16) doesn't fit the dev hardware, so a new `api` backend
  (`src/llm_clients.py`) calls OpenAI (`gpt-4o-mini`) and Anthropic
  (`claude-haiku-4-5`) instead, with real usage-based cost tracking and a
  hard `--budget-usd` cap. See Decision 7 (revisited) and Table 1l.
- Found and fixed two real bugs before trusting any number from the new
  backend: a claim-segmentation bug that scored markdown headings as
  unsupported claims (Table 1l), and a `max_new_tokens=320` truncation bug
  that cut off the longest discordant-class answers mid-sentence (Table 1o).
- Built `cluster_forced_rag`, a diversity-forced but paradigm-blind
  retrieval ablation, to test whether `paradigm_aware`'s advantage comes
  from the paradigm label specifically or just from forcing retrieval
  diversity. Result: the label matters, generic diversity does not
  replicate the effect, on both generator providers (Table 1m).
- Built an LLM judge (`src/llm_judge.py`) for rubric scoring, cross-paired
  per Decision 8 (judge is always the other provider than the generator).
  Found and fixed a systematic JSON-parsing bug before trusting its output.
  **Not validated against human labels yet** -- its numbers disagree with
  the lexical rubric_score on which system wins, and that disagreement is
  explicitly unresolved, not explained away (Table 1n).
- Added `false_disclosure_rate` (Decision 13, Vizuara feedback 2026-11-04):
  the required companion to `silent_blending_rate`, since a system that
  discloses a conflict on every question can win on blending without
  detecting anything. Checked: `paradigm_aware`'s false-disclosure rate
  matches `generic_rag`'s exactly on the dev set -- the blending win is not
  bought by over-disclosing (Table 1p).
- Added `--seeds` to `run_eval.py` and `aggregate_seeds()` (mean + `_std`
  per metric). Verified empirically first that there was something real to
  average: two identical runs of the same config differed on 3/16 answers
  even at temperature zero.
- Extended `src/sweep_routing.py` to compute the blend/false-disclosure
  tradeoff across the full routing-threshold grid (not one point), reusing
  its existing free `extractive` path -- zero API cost. Found and fixed a
  real bug first: the sweep never applied ASR lexicon biasing, unlike
  `run_eval.py`; fixing it changed `generic_rag`'s blend number from 85.7
  (wrong) to 100.0 (matches the real pipeline). Result: 19/45 grid points
  strictly beat `generic_rag` on both axes at once -- the non-gameable
  version of the Table 1p finding (Table 1q).

**Still open:**
- Conflict detector: pairwise NLI was built (`conflict.detector: nli`) and
  hand-validated -- 0/13 firing sentence pairs were genuine disagreements, so
  it is a negative result, not a replacement (Table 1r). `lexical` remains
  the default and remains a proxy. A question-aware LLM judge
  (`conflict.detector: llm`, `src/llm_conflict.py`, kit prompt
  `prompts/conflict_check.txt`) was run on the dev split and hand-checked
  (Table 1s): 0 false alarms, but it missed `mechanism_differs` /
  `evidence_level_gap` items because the kit prompt only counted
  incompatible actions. Decision (2026-11-05): the paper counts all three
  types as conflict. Prompt v3 uses them (Table 1t, tuned on dev only,
  tuning stopped): gold F1 54.5 (lexical 16.7), `paradigm_aware` 0 FP,
  every flag has a correct reason; recall ~3/7, limited by retrieved text.
  Decided (2026-11-05): `llm` (v3, anthropic judge) is the default and the
  Phase 9 detector; `lexical` and `nli` stay selectable comparison rows.
- Routing threshold: re-swept with the llm judge (Table 1u); 0.6619 was only
  better under the lexical detector. Kept 0.10 / 0.5918.
- Everything above is on the 16-item dev split only. None of it has been
  run against the frozen 315-item test set yet -- that's Phase 9.

### Phase 9 — Main experiments (Weeks 5-8). RUNS DONE (2026-11-05), analysis open
**Goal:** produce the actual headline numbers for the paper, with enough
repetition and statistical rigor to trust them.
`scripts/run_phase9.sh` on the frozen 315 items: 3 systems x 2 generators,
lexical-detector comparison, 4 policies, 2 ablations. 3 seeds, item-level
bootstrap CIs (`src/metrics.py`). Results: Table 1v, Table 2, Table 3 in
`docs/experiments/log_template.md`.

**Headline (negative):** paradigm_aware does not beat generic_rag on blend
(63.2 vs. 62.1) and is worse on paradigm F1 (83.1 vs. 86.8). The dev-split
gap (Table 1u) did not generalise. Only false disclosure favours it (7.5 vs.
10.5, n.s.). Escalation recall 50.7 / over-refusal 7.4 in every run.

**Still open:** failure taxonomy from the judge's missed conflicts;
hand-check a sample of NLI `supports()` = False on API answers (citation
precision 36-44%); framing decision with Vizuara.

### Phase 10 — Voice/audio (Week 8). NOT STARTED
**Goal:** test the system under realistic speech conditions, not just clean
written text, since this is a voice agent.
Real audio, 2-3 noise/SNR levels, code-mixed phrasing. Measure how ASR errors
propagate into grounding failures.

### Phase 11 — Writing (Weeks 9-10). NOT STARTED
**Goal:** turn the measured results into a submittable paper on time.
Results section, failure taxonomy, manuscript. Draft target 2026-11-15,
submission 2026-11-20.

## Constraints (apply across all phases)

- Must keep running offline / on a single consumer GPU or free Colab — no
  heavyweight new dependencies (BM25 + sentence-transformers are fine, both
  lightweight).
- Never fit anything — prompts, thresholds, corpus choices — on whatever
  split eventually gets frozen as the test set (Week 4 rule).
- If a metric's meaning changes, say so loudly and note which paper table
  column moves.
- A result that goes against the hypothesis is reportable, not something to
  tune away.

## Open Questions

Phase 4's original three questions (precision/recall bar, dev-split size,
keyword-gate location) are resolved — see `spec.md`'s "Open Questions
(resolved)". Current live questions, as of 2026-11-05:

- **Rebalance the frozen eval set, or report the mismatch as a limitation?**
  Vizuara's 2026-11-04 target shape (120-150 items, 40/25/20/15 split,
  discordant spread across 3 disagreement types) does not match the frozen
  315-item file. The freeze rule says don't touch it; it doesn't say what
  to do when the target shape changes after freezing. No decision made yet.
- **Who runs the human double-labelling + Cohen's kappa pass, and when?**
  Needs Harshul and Parv specifically; nothing in the pipeline can substitute
  for it per Decision 8/9. Not scheduled.
- **Does the LLM judge (Table 1n) or the lexical rubric_score (both
  currently disagreeing with each other on which system wins) get trusted,
  or neither, until the above labelling pass exists?**
- **Re-pick the routing threshold.** The re-swept grid (Table 1q) found
  `absolute_min=0.6619` strictly dominates the currently configured
  `0.5918` on both blend and false-disclosure. Not yet applied to
  `configs/*.yaml` -- needs a human pick + written reasoning per spec.md
  Decision 4, not an automatic swap.
- **Paper deadline:** draft target 2026-11-15, submission 2026-11-20 (from
  Phase 11, below) — roughly 10 and 15 days out from this update. Intro/
  Related Work/Methodology are drafted in `paper/main.tex` (and mirrored
  into `paper/arxiv/`, `paper/aaai2027/`); Results/Ablations/Conclusion
  still have no real numbers to report and are untouched.
