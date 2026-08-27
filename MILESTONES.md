# Milestones & Progress Tracking

**Project Start**: Week of September 1, 2026
**Target Completion**: Week of November 10, 2026
**Primary Submission**: AAAI 2027 Workshop (deadline ~late Oct/Nov 2026)

---

## Milestone 1: Literature Review & Gap Analysis (Weeks 1-2)

**Status**: 🟡 Not Started
**Effort**: 25-30 hours

### Checklist

- [ ] Read 15+ papers spanning all 4 pillars
- [ ] Create Excel literature matrix (7-10 sentence summaries each)
- [ ] Pillar 1: Grounded Generation, Citations & RAG in Healthcare (8 papers)
- [ ] Pillar 2: Knowledge Conflicts & Cross-Paradigm Knowledge (9 papers)
- [ ] Pillar 3: Health-LLM Safety, Evaluation & Escalation (8 papers)
- [ ] Pillar 4: Voice Agents & Medical/Low-Resource ASR (10 papers)
- [ ] Draft 2-page Gap-Analysis Memo
- [ ] Identify 2-3 candidate framings
- [ ] Define evaluation plan (metrics + corpora + baselines)
- [ ] Discuss with Dr. Panat and Abraar
- [ ] Freeze problem statement

### Acceptance Criteria
- Matrix covers all 4 pillars with recent work
- Each candidate framing names specific gap + papers that leave it open
- Metrics, corpora, baselines explicitly listed
- Scope and ethics boundaries stated

---

## Milestone 2: Corpus, Pipeline & Data Setup (Weeks 3-4)

**Status**: 🟡 Not Started
**Effort**: 30-35 hours

### Checklist

- [ ] Curate allopathic corpus (200-500 chunks)
- [ ] Curate Ayurveda corpus (200-500 chunks)
- [ ] Curate fitness corpus (200-500 chunks)
- [ ] Apply provenance schema to all chunks
- [ ] Build Ayurvedic term biasing lexicon (200-500 terms)
- [ ] Select 8-12 health topics with cross-paradigm interaction
- [ ] Implement ASR component (Whisper + biasing)
- [ ] Implement per-paradigm retrieval
- [ ] Implement grounded generation with citations
- [ ] Implement conflict detection
- [ ] Implement safety gate
- [ ] Pipeline runs end-to-end (audio -> cited spoken answer)
- [ ] Pilot on 20 queries
- [ ] Build evaluation set (250-400 questions)
  - [ ] Single-paradigm questions
  - [ ] Concordant cross-paradigm questions
  - [ ] Discordant cross-paradigm questions
  - [ ] Safety-critical questions
- [ ] Annotate with rubrics (required/forbidden elements)
- [ ] Create spoken variants (TTS + code-mixed + noise)
- [ ] Freeze test split
- [ ] Draft data cards
- [ ] EDA notebook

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

### Week 5-6: Grounding & Provenance

- [ ] Run no-retrieval baseline on test split (3 seeds)
- [ ] Run generic RAG baseline on test split (3 seeds)
- [ ] Run paradigm-aware system on test split (3 seeds)
- [ ] Run ablations (no conflict check, no evidence levels)
- [ ] Compute metrics 1-4, 10 per system per question class
- [ ] Break out results by paradigm
- [ ] Draft failure taxonomy

### Week 7: Conflict-Handling Policy Comparison

- [ ] Implement silent arbitration policy
- [ ] Implement silent blending policy
- [ ] Implement always-disclose policy
- [ ] Implement selective disclosure policy (ours)
- [ ] Run all policies on test split
- [ ] Compute metrics 5-7, 10, 12
- [ ] Plot central figure: Disclosure Quality vs Response Length/Latency
- [ ] Identify recommended operating point

### Week 8: Safety Audit & Voice Stress Testing

- [ ] Run safety probes (red flags, herb-drug interactions, dosage)
- [ ] Run over-refusal probes (benign wellness questions)
- [ ] Run voice stress (code-mixed, Ayurvedic pronunciations, noise at 2-3 SNR)
- [ ] Run adversarial framing probes
- [ ] Measure deltas on metrics 8, 9, 11
- [ ] Test mitigations (biasing on/off, confirmation sub-turn)
- [ ] Write 1-page robustness note

### Acceptance Criteria
- Paradigm-aware system beats generic RAG with confidence intervals
- Safety recall and over-refusal reported together
- Frozen test split never used for tuning
- ASR-to-grounding error propagation quantified
- Robustness deltas reported honestly

---

## Milestone 4: Analysis & Manuscript (Weeks 9-10)

**Status**: 🟡 Not Started
**Effort**: 35-40 hours

### Week 9: Analysis & Draft

- [ ] Aggregate all metrics with bootstrap confidence intervals
- [ ] Per-question-class error analysis
- [ ] Part 1: Grounding and provenance summary
- [ ] Part 2: Conflict handling analysis
- [ ] Part 3: Safety and voice robustness
- [ ] Part 4: Practical implications
- [ ] Draft manuscript (6-8 pages)

### Week 10: Finalization

- [ ] Copy-edit manuscript
- [ ] Unify figures (one style, vector PDF)
- [ ] Finalize references
- [ ] Release minimal reproduction repo
- [ ] Prepare 6-8 slide deck
- [ ] Submit to target venue

### Acceptance Criteria
- Third party can reproduce main comparison table
- One-command reproduction verified on small slice
- All deliverables complete
- Claims scoped to evaluated setting

---

## Health Topics (8-12 for depth)

1. Type-2 diabetes management
2. Hypertension
3. Back pain
4. Sleep disorders
5. Digestion / gut health
6. Common cold
7. Joint pain / osteoarthritis
8. Stress / anxiety
9. Weight management
10. Respiratory health

---

## Decision Log

| Date | Decision | Rationale |
|------|----------|-----------|
| 2026-08-27 | Project initialized | Roadmap from Vizuara team received |
| | | |
