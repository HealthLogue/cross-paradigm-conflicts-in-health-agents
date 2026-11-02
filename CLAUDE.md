# Instructions for the coding agent

You are helping Harshul Jain with a 10-week research project that ends in a
paper submission. Read this before touching the repo.

## Project goal

Build and evaluate a health voice agent that answers questions spanning three
knowledge paradigms (allopathic medicine, Ayurveda, fitness/lifestyle) with
**per-claim provenance** and **explicit disclosure of cross-paradigm
disagreement**, inside safety boundaries.

The research claim: making the source paradigm an explicit, first-class field
carried through retrieval and generation measurably improves attribution,
reduces silent blending, and improves safety, relative to generic single-corpus
RAG.

The named failure mode is **silent blending**: merging disagreeing paradigms
into one confident recommendation without disclosure. Most changes should be
evaluated by asking whether they reduce it.

## This is research code, not product code

The success criterion is **a correct number in a table**, not a working
feature. Practical consequences:

- **Never silently change what a metric measures.** If you touch
  `src/metrics.py`, say so loudly and explain which paper column moves.
- **A result that contradicts the hypothesis is valuable.** Do not tune until
  the numbers look good. If paradigm-aware loses to generic RAG, report it and
  help build the failure taxonomy.
- **Determinism matters.** Seeds are fixed, the test split is frozen after
  Week 4. Never fit anything on the test split, including prompt choices.
- **Do not add dependencies casually.** This has to run on a single consumer
  GPU or free Colab.

## Layout

This repo merges the Vizuara starter kit (code, paper draft, experiment log)
into the team's original planning repo. Code is the source of truth: where a
planning doc and the code disagree, the code is what produces numbers, and the
doc should be fixed (or the disagreement logged as an open decision in
`docs/PROVENANCE_SCHEMA.md`).

```
src/                 the pipeline (below)
configs/default.yaml everything tunable; the Week 5 switches are marked
scripts/             setup.sh plus the three experiment runners
docs/experiments/   log_template.md: one row per run, maps onto paper tables
paper/               NeurIPS-format draft (main.tex), refs, figures; the XX.X cells are ours to fill
prompts/             active prompts (mirror of src/ strings); prompts/drafts/ = team's richer v0 designs
data/lexicon/        ayurveda_terms.csv, the ONE ASR biasing lexicon (config: asr.lexicon_path)
corpus/<paradigm>/   home for curated chunk JSONL from the Week 3 curation pass
data/                generated corpus.jsonl + questions.jsonl; audio/, splits/ etc. for later weeks
results/<run>/       metrics.csv + transcripts_*.jsonl written by src/run_eval.py
docs/literature/    LITERATURE_MATRIX.md (tracking) and READING_LIST.md (Vizuara's verified 20)
docs/                VIZUARA_GUIDE.md (mentor's kit guide: roadmap, venues, "when stuck"), data_cards/
docs/PROVENANCE_SCHEMA.md human-readable schema; must match src/provenance.py
docs/MILESTONES.md   week-by-week checklist and decision log
```

```
src/provenance.py    schema: paradigm, source, source_class, evidence_level, claim_type
src/build_corpus.py  corpus construction; SEED is scaffolding, fetch_live_sources is the real task
src/build_evalset.py four question classes, per-item rubrics
src/retrieve.py      ParadigmAwareRetriever (ours) vs MergedRetriever (baseline) vs NoRetrieval
src/agent.py         pipeline orchestration; GROUNDING_PROMPT lives here
src/conflicts.py     detection plus the four policies
src/safety.py        red flags, interactions, dosage, pregnancy
src/asr.py           biasing lexicon, entity-level accuracy
src/metrics.py       twelve metrics, one per results-table column
src/run_eval.py      entry point; writes transcripts JSONL plus metrics.csv
```

`src/provenance.py` is the centre of the project. The three retriever classes
in `src/retrieve.py` encode the paper's central comparison. Understand both
before proposing changes elsewhere.

## Conventions

- Python 3.10+, `from __future__ import annotations`, type hints on public
  functions, dataclasses for structured records.
- Standard library plus the pinned deps. No new frameworks without asking.
- Every experiment writes JSONL transcripts plus a metrics CSV. Every number in
  the paper must trace back to a logged run.
- Config lives in `configs/*.yaml`, never hard-coded in `src/`.
- Keep modules small enough to read in one sitting. This code goes in a public
  artifact release and reviewers will read it.
- Comments explain *why a research choice was made*, not what the line does.

## Current state

Everything runs end-to-end on seed data. These components are deliberately
placeholder and each has a scheduled replacement. Do not treat any of them as
finished, and do not report metrics that depend on them as if they were real:

| Component | Current | Replace by |
|---|---|---|
| Corpus | 15 seed chunks | Week 3: 200-500 per paradigm |
| Eval set | 8 items | Week 4: 250-400, stratified, frozen |
| Generator | `extractive` (cannot hallucinate) | Week 5: `hf` backend |
| Entailment (`supports()`) | lexical overlap | Week 5: NLI model |
| Conflict detection | lexical stance cues | Week 5: NLI or LLM judge |
| Rubric scoring | token overlap | Week 5: LLM judge |
| Audio | written `spoken_variant` | Week 8: real audio plus noise |

The extractive generator is grounded by construction, so
`unsupported_claim_rate` reads 0.0 and is meaningless until the `hf` backend is
switched on. Flag this if asked to interpret that number.

## Next steps, in order

1. **Week 3, corpus.** Implement `fetch_live_sources()` in `src/build_corpus.py`.
   Start with AYUSH government publications (public). Per-source parsers, strip
   boilerplate, chunk to 200-400 tokens, attach a full `ProvenanceRecord`. Keep
   raw text out of git where licensing forbids redistribution; commit the
   curation script and provenance records instead. Write a data card per source.
2. **Week 3, lexicon.** Grow `data/lexicon/ayurveda_terms.csv` to 200-500 terms. Harvest
   real misrecognitions from pilot transcripts rather than guessing them. Only
   put true misrecognitions in `variants`; English names and glosses go in
   `synonyms`, which the code does not apply (a variant like "fever" -> "jwara"
   would hide the red flag in "high fever" from the safety gate).
3. **Week 4, eval set.** Expand `SEED_ITEMS`. The discordant and
   safety-critical classes are the most valuable artifact in the project and
   should be written from scratch using general research patterns, not copied or paraphrased from real HealthLogue user text. Freeze the test split and
   never touch it again.
4. **Week 5, make the metrics real.** Swap `supports()` for NLI, the conflict
   detector for a real model, rubric scoring for an LLM judge. Hand-validate
   each on a sample before trusting it. Then switch `generation.backend` to
   `hf`.
5. **Weeks 5-8, experiments.** `scripts/run_baseline.sh`,
   `run_conflict_policies.sh`, `run_ablations.sh`. Three seeds, bootstrap CIs
   on every headline number.
6. **Week 8, voice.** Real audio, noise at 2-3 SNR levels, code-mixed phrasing.
   Measure the ASR-error-to-grounding propagation chain.
7. **Weeks 9-10, writing.** Results, failure taxonomy, manuscript.

## Known gaps between the paper draft and the code

- The paper's ablation table has a "$-$ evidence-level field" row, but
  `scripts/run_ablations.sh` has no such run yet. It needs a switch that
  makes `detect_conflict()` ignore `evidence_rank`.
- Metric 6 (conflict disclosure quality) has no dedicated column; the paper
  defines it as rubric score hand-validated on a sample. Add the column when
  the LLM judge lands, and the log row in the same commit.
- `docs/PROVENANCE_SCHEMA.md` lists open schema decisions (evidence-tier ordering,
  extra metadata fields). Do not resolve them in code without the team.

## Things to push back on

If anyone on the team asks for any of these, say so rather than just complying:

- Changing the evaluation set after Week 4 to improve a number.
- Reporting escalation recall without over-refusal rate.
- Reporting `unsupported_claim_rate` while the extractive generator is active.
- Expanding to 50 topics shallowly instead of 8-12 topics deeply.
- Adding a longitudinal user-memory feature. That is explicitly out of scope
  for this paper and is future work.
- Treating the lexical `supports()` proxy as a real entailment check in a
  reported result.
