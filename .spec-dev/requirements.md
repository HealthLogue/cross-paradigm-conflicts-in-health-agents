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

### Phase 4 — Retrieval & routing fix. IN PROGRESS (current phase)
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

**Tasks for this phase (each one serves the goal above — a retriever that
picks the right paradigms, measured honestly):**

- [ ] Add per-paradigm precision/recall against the gold label, for both
      systems, instead of one blended Jaccard score.
- [ ] Replace the 35%-relative-only rule with relative + absolute minimum
      score together, so a weak paradigm can't get in just because every
      paradigm's score is weak.
- [ ] Carve out a dev split from the pilot questions (separate from whatever
      becomes the frozen Week-4 test set) and tune the two threshold numbers
      there via a small sweep (roughly 10-50%), plotted as precision vs.
      recall — this becomes a paper figure.
- [ ] Bias the tuning slightly toward recall over precision (missing a real
      paradigm, e.g. missing Ayurveda on an interaction question, can hide a
      safety issue; an extra paradigm just makes the answer longer).
- [ ] Add a keyword gate: if the query names a specific drug or herb (e.g.
      "ashwagandha," "levothyroxine"), use that as a direct signal for which
      paradigm is involved, alongside the retrieval score.
- [ ] Replace TF-IDF with a hybrid retriever: BM25 (good at exact terms like
      "triphala") combined with a dense embedding model (good at matching
      meaning), merged with Reciprocal Rank Fusion. Not an ANN index (HNSW) —
      our mentor confirmed that's a speed optimization we don't need at this
      corpus size, not a quality fix.
- [ ] Keep the exact same retriever code path for `paradigm_aware` and
      `generic_rag` — already true today — so any measured gain comes from
      the paradigm-first idea, not from giving one system a better retriever.
- [ ] Produce a recall@k table across TF-IDF / BM25 / dense / hybrid for the
      paper.
- [ ] Resolve (or explicitly park) whether paradigm attribution should be
      scored at all on safety-critical red-flag items, where the gold label
      means something different (safe-to-engage-with, not topically
      relevant).

Mentor's timing ask: lock the retriever and threshold choice by end of this
week (2026-11-08), then move to full corpus + main experiments.

### Phase 5 — Corpus scaling (Week 3). NOT STARTED
**Goal:** have enough real content per paradigm that retrieval scores reflect
genuine topical relevance instead of small-corpus statistical noise.
Grow curated corpus from 35 chunks to the 200-500/paradigm target.
`fetch_live_sources()` in `build_corpus.py` is still a placeholder.

### Phase 6 — ASR lexicon growth (Week 3). NOT STARTED
**Goal:** stop losing or mis-hearing Ayurvedic terms in speech input, so
downstream retrieval and safety checks see the right words.
Grow `data/lexicon/ayurveda_terms.csv` from current seed size to 200-500
terms, harvested from real pilot-transcript misrecognitions.

### Phase 7 — Eval set expansion + freeze (Week 4). NOT STARTED
**Goal:** have a large enough, stratified, frozen question set that every
later number we report is trustworthy and not cherry-picked.
Grow eval set from 16 pilot items to 250-400, stratified across the 4 question
classes, then freeze — no further edits after that point, including to
prompts or thresholds.

### Phase 8 — Real metrics (Week 5). NOT STARTED
**Goal:** replace proxy metrics (lexical overlap) with real ones, so
hallucination/conflict/rubric numbers measure what they claim to measure.
Swap lexical `supports()` for an NLI model, swap the lexical conflict detector
for a real model/LLM judge, swap rubric token-overlap scoring for an LLM
judge, then switch `generation.backend` from `extractive` to `hf`.

### Phase 9 — Main experiments (Weeks 5-8). NOT STARTED
**Goal:** produce the actual headline numbers for the paper, with enough
repetition and statistical rigor to trust them.
Run `run_baseline.sh`, `run_conflict_policies.sh`, `run_ablations.sh`. Three
seeds each, bootstrap confidence intervals on every headline number.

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

- What precision/recall bar on the dev split counts as "good enough" to
  report paradigm-aware as a win over generic RAG? (Mentor said bias slightly
  toward recall, not a fixed target — decide after seeing the sweep.)
- Is 16 pilot questions enough to carve out a usable dev split, or do we need
  a handful more hand-written items just for threshold tuning before the real
  Week-4 expansion?
- Does the drug/herb keyword gate belong in `retrieve.py` (routing) or
  `safety.py` (next to the existing interaction keyword lists)? Similar shape,
  different purpose.
