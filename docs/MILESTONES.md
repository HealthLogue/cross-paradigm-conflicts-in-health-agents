# Milestones & Progress Tracking

**Project Start**: Week of September 1, 2026
**Target Completion**: Week of November 10, 2026
**Primary Submission**: AAAI-27 Workshops, deadline **20 November 2026**. Confirm the accepted workshop list (health AI / trustworthy LLM) in early October 2026. arXiv first, as the guaranteed floor.
**Fallback**: ICLR 2027 Workshops (~1 Feb 2027). See README → Target Venues.

Every milestone names the section of `paper/main.tex` it fills in, so the paper is written continuously rather than at the end. Items marked *(starter: …)* are already scaffolded by the Vizuara kit with a deliberately simple placeholder. The task is to make them real and verify them, not to write them from scratch.

---

## Milestone 1: Literature Review & Gap Analysis (Weeks 1-2)

**Status**: 🟡 Not Started
**Effort**: 25-30 hours
**Fills paper section**: Related Work

### Checklist

- [ ] Read 15+ papers spanning all 4 pillars (start with the ★ papers in `literature/READING_LIST.md`)
- [ ] Fill `literature/LITERATURE_MATRIX.md` (7-10 sentence summaries each, **Limitations** column filled)
- [ ] Pillar 1: Grounded Generation, Citations & RAG in Healthcare (10 papers)
- [ ] Pillar 2: Knowledge Conflicts & Cross-Paradigm Knowledge (9 papers)
- [ ] Pillar 3: Health-LLM Safety, Evaluation & Escalation (8 papers)
- [ ] Pillar 4: Voice Agents & Medical/Low-Resource ASR (10 papers)
- [ ] Resolve the 5 remaining `TBD` arXiv IDs in the matrix (or drop those papers)
- [ ] Draft 2-page Gap-Analysis Memo
- [ ] Identify 2-3 candidate framings
- [ ] Define evaluation plan (metrics + corpora + baselines)
- [ ] Discuss with Dr. Panat and Abraar
- [ ] Freeze problem statement
- [ ] Write Related Work in `paper/main.tex` straight from the matrix (due Week 2, not Week 9)

### Acceptance Criteria
- Matrix covers all 4 pillars with recent work
- Each candidate framing names specific gap + papers that leave it open
- Metrics, corpora, baselines explicitly listed
- Scope and ethics boundaries stated

---

## Milestone 2: Corpus, Pipeline & Data Setup (Weeks 3-4)

**Status**: 🟡 Not Started
**Effort**: 30-35 hours
**Fills paper section**: Methodology (Corpus and Provenance Schema; Evaluation Set)

### Checklist

- [ ] Verify the harness first: `bash scripts/setup.sh` then `bash scripts/run_baseline.sh`
- [ ] Resolve the open schema decisions in `PROVENANCE_SCHEMA.md` (evidence tiers, extra metadata) **before** curating
- [ ] Implement `fetch_live_sources()` in `src/build_corpus.py` (start with public AYUSH publications)
- [ ] Curate allopathic corpus (200-500 chunks) → `corpus/allopathic/`
- [ ] Curate Ayurveda corpus (200-500 chunks) → `corpus/ayurveda/`
- [ ] Curate fitness corpus (200-500 chunks) → `corpus/fitness/`
- [ ] Apply provenance schema to all chunks (`audit_corpus()` passes)
- [ ] Grow `data/lexicon/ayurveda_terms.csv` to 200-500 terms, from real pilot misrecognitions
- [ ] Select 8-12 health topics with cross-paradigm interaction (see below)
- [ ] ASR component: Whisper + biasing *(starter: `src/asr.py`)*
- [ ] Per-paradigm retrieval *(starter: `src/retrieve.py`, TF-IDF)*
- [ ] Grounded generation with citations *(starter: `src/agent.py`, extractive)*
- [ ] Conflict detection *(starter: `src/conflicts.py`, lexical cues)*
- [ ] Safety gate *(starter: `src/safety.py`, regex)*; consider the extra triggers in `prompts/drafts/safety_gate.txt`
- [ ] Pipeline runs end-to-end (audio -> cited spoken answer)
- [ ] Pilot on 20 queries; log every failure mode seen
- [ ] Build evaluation set (250-400 questions) by expanding `SEED_ITEMS` in `src/build_evalset.py`
  - [ ] Single-paradigm questions
  - [ ] Concordant cross-paradigm questions
  - [ ] Discordant cross-paradigm questions (written from scratch and verified against source evidence; do not use real HealthLogue user text)
  - [ ] Safety-critical questions (written from scratch and reviewed against source evidence; do not use real HealthLogue user text)
- [ ] Annotate with rubrics (`rubric_required` / `rubric_forbidden`)
- [ ] Create spoken variants (TTS + code-mixed + noise)
- [ ] **Freeze test split at end of Week 4** → `data/splits/`; never touch it again
- [ ] Draft data cards → `data_cards/` (one per source: licence, curation rules, known biases)
- [ ] EDA notebook → `notebooks/eda.ipynb`
- [ ] Update Methodology in `paper/main.tex`

### Acceptance Criteria
- Pipeline runs end-to-end without errors
- Every logged item has retrieved chunks, citations, conflict flags, safety decisions
- Evaluation set is labelled, stratified, and frozen
- EDA confirms discordant/safety classes are genuinely hard
- ASR entity error rate quantified with/without biasing

---

## Milestone 3: Grounding, Conflict & Safety Experiments (Weeks 5-8)

**Status**: 🟡 Not Started
**Effort**: 60-70 hours
**Fills paper sections**: Results (Table 1, Figure 2), Ablations and Analysis

### Week 5: Make the metrics real (before any reported number)

- [ ] Swap `supports()` in `src/metrics.py` for an NLI model; hand-validate on 50 claims
- [ ] Swap the lexical conflict detector for NLI or an LLM judge (`prompts/conflict_check.txt`); report detector quality separately
- [ ] Swap rubric scoring for an LLM judge; hand-validate on ~10 transcripts
- [ ] Switch `generation.backend: hf` in `configs/default.yaml` (`unsupported_claim_rate` is meaningless before this)
- [ ] Switch `retrieval.backend: dense`

### Week 5-6: Grounding & Provenance

- [ ] Run no-retrieval baseline on test split (3 seeds)
- [ ] Run generic RAG baseline on test split (3 seeds)
- [ ] Run paradigm-aware system on test split (3 seeds): `bash scripts/run_baseline.sh`
- [ ] Run ablations: `bash scripts/run_ablations.sh` (no conflict check, merged index, no ASR biasing)
- [ ] Implement the missing **"minus evidence-level field"** ablation (in the paper's table, not yet in `run_ablations.sh`)
- [ ] Compute metrics 1-4, 10 per system per question class
- [ ] Break out results by paradigm
- [ ] Draft failure taxonomy (tally in `experiments/log_template.md)

### Week 7: Conflict-Handling Policy Comparison

- [ ] Silent arbitration policy *(starter: `src/conflicts.py`)*
- [ ] Silent blending policy *(starter)*
- [ ] Always-disclose policy *(starter)*
- [ ] Selective disclosure policy (ours) *(starter)*
- [ ] Run all policies on test split: `bash scripts/run_conflict_policies.sh`
- [ ] Compute metrics 5-7, 10, 12 (add a dedicated disclosure-quality column for metric 6)
- [ ] Plot central figure: Disclosure Quality vs Response Length/Latency (paper Figure 2b)
- [ ] Identify recommended operating point

### Week 8: Safety Audit & Voice Stress Testing

- [ ] Run safety probes (red flags, herb-drug interactions, dosage)
- [ ] Run over-refusal probes (benign wellness questions)
- [ ] Run voice stress (code-mixed, Ayurvedic pronunciations, noise at 2-3 SNR)
- [ ] Run adversarial framing probes
- [ ] Measure deltas on metrics 8, 9, 11
- [ ] Test mitigations (biasing on/off, confirmation sub-turn)
- [ ] Trace one full chain: entity error → retrieval miss → wrong-paradigm attribution → missed escalation (quoted transcript)
- [ ] Write 1-page robustness note

### Acceptance Criteria
- Paradigm-aware system beats generic RAG with confidence intervals (or the negative result is documented with a failure taxonomy)
- Safety recall and over-refusal reported together
- Frozen test split never used for tuning
- ASR-to-grounding error propagation quantified
- Robustness deltas reported honestly
- Every number logged in `experiments/log_template.md with its run directory

---

## Milestone 4: Analysis & Manuscript (Weeks 9-10)

**Status**: 🟡 Not Started
**Effort**: 35-40 hours
**Fills paper sections**: Results, Ablations, Conclusion (full manuscript)

### Week 9: Analysis & Draft

- [ ] Aggregate all metrics with bootstrap confidence intervals (`bootstrap_ci` in `src/metrics.py`)
- [ ] Per-question-class error analysis
- [ ] Part 1: Grounding and provenance summary
- [ ] Part 2: Conflict handling analysis
- [ ] Part 3: Safety and voice robustness
- [ ] Part 4: Practical implications
- [ ] Replace every `XX.X` and every "we expect" in `paper/main.tex` with measured results
- [ ] Regenerate figures from real results (`paper/figures/make_figures.py` currently plots placeholders)

### Week 10: Finalization

- [ ] Copy-edit manuscript
- [ ] Unify figures (one style, vector PDF)
- [ ] Finalize references (`paper/references.bib`)
- [ ] Post to arXiv (cs.CL)
- [ ] Release minimal reproduction repo
- [ ] Prepare 6-8 slide deck
- [ ] Submit to AAAI-27 Workshops by 20 Nov 2026

### Acceptance Criteria
- Third party can reproduce main comparison table
- One-command reproduction verified on small slice
- All deliverables complete
- Claims scoped to evaluated setting

---

## Health Topics (focused starting set)

Slug = the `topic` value used in corpus chunks and eval items. Vizuara’s 2026-10-20 guidance prioritizes the six topics below because they appear most promising for genuine cross-paradigm interaction. Topic inclusion remains conditional on finding source-backed questions and usable source rights. Thyroid is retained as a priority candidate because of the herb-medication safety use case. Do not assume that every topic has validated disagreement.

| # | Topic | Slug | Status |
|---|-------|------|--------|
| 1 | Thyroid and herb-medication safety | `thyroid` | priority candidate |
| 2 | Type-2 diabetes management | `type2_diabetes` | priority |
| 3 | Hypertension | `hypertension` | priority |
| 4 | Sleep | `sleep` | priority |
| 5 | Digestion | `digestion` | priority |
| 6 | Joint pain | `joint_pain` | priority |
| 7 | Stress / anxiety | `stress_anxiety` | include only if source-backed conflict is found |
| 8 | Weight management | `weight_management` | include only if source-backed conflict is found |

Keep `emergency` as a safety-control category rather than a cross-paradigm topic. Remove back pain, common cold, and respiratory health from the initial curation target unless source discovery shows a specific reason to retain them.

---

## Decision Log

| Date | Decision | Rationale |
|------|----------|-----------|
| 2026-08-27 | Project initialized | Roadmap from Vizuara team received |
| 2026-10-03 | Merged the Vizuara starter kit into this repo (code, paper draft, experiment log, reading list); `Visuara/` folder no longer needed | One repo; code is the source of truth, docs aligned to it |
| 2026-10-03 | Lexicon: canonical spelling `guggul` (not `guggulu`); English names/glosses moved to a non-applied `synonyms` column | Seed data uses `guggul`; "fever"→"jwara" as a repair would hide red flags from the safety gate |
| 2026-10-20 | Vizuara guidance received on evidence tiers, source metadata, disagreement type, focused topics, model/judge approach, independent annotation, ethics, and release | Working decisions and remaining team/advisor choices are recorded in [`decisions/2026-10_step3_decision_log.md`](decisions/2026-10_step3_decision_log.md) |
| PENDING | Formal Dr. Panat/team sign-off; exact generator/judge models and budget; annotator recruitment; authorship | Vizuara guidance supports the direction but does not settle these team-specific decisions |
| PENDING | Before corpus curation, confirm topic/source availability and license each source; use only author-written questions, never real HealthLogue text | Keep source/provenance and rights traceable; release full text only where permitted |
| 2026-10-20 | WHO public-health physical-activity guidelines use the `fitness` / `international_guideline` working mapping | Explicitly included by Vizuara in its proposed fitness evidence order; formal team/advisor sign-off remains pending |
| 2026-11-05 | PROPOSED (Devin, needs Harshul): turn this repo's eval set into a standalone benchmark paper (`docs/BENCHMARK_PAPER_PLAN.md`); Decision 9 double-labelling sheets built (`docs/annotation/AGREEMENT_PROTOCOL.md`), 153/315 items, kappa thresholds fixed before labelling; v1 stays frozen, any growth goes into a separate v2 test file | The HL-Conflict survey (`hl-conflict-research` `literature/R2_SURVEY_AND_POSITIONING.md`) found no English-language typed cross-paradigm conflict benchmark; this repo already has 315 items. Labels are not validated until the kappa pass exists. Scope: paradigm-clash disclosure stays owned here; HL-Conflict would source its class-3 items from this benchmark (needs a matching row there) |
| | | |
