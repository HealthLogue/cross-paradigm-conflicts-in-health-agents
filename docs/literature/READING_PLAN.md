# Milestone 1 Reading Plan

**Mode:** Hybrid. Harshul reads the pre-emption-risk papers in depth; Claude summarises the breadth/background set.
**Source of truth:** `LITERATURE_MATRIX.md` (Markdown). Export to `.xlsx` at the end of Milestone 1 for the Vizuara deliverable.
**Target:** ≥15 papers with 7–10 sentence summaries. Full starter set is 35.

---

## Why this order

Reading in pillar order (1→4) is the wrong sequence. The papers that can *change your problem statement* are the ones that might already do what you plan to do. Read those first — if one of them pre-empts a contribution, you want to know in week 1, not week 6.

Six papers can pre-empt a contribution:

| Paper | Threatens | Question to answer while reading |
|---|---|---|
| DRAGged into Conflicts (2506.08500) | Contribution 3 (conflict policy comparison) | Do they already compare disclosure policies, or only *detect* conflicts? Is disclosure evaluated with a rubric or just accuracy? |
| Whose Facts Win? (2601.03746) | Contribution 3 + core motivation | Do they measure silent source preference in a way that already answers "which paradigm wins"? Is their source taxonomy adaptable to paradigms? |
| AyurParam (2511.02374) | Contributions 1–2 (Ayurveda side) | Does BhashaBench-Ayur already cover your Ayurveda eval questions? Is it QA-only, or does it have provenance/citations? Is it text-only? |
| Eyes, Ears and a Voice (2605.09272) | Contribution 4 + whole system framing | Is this a full voice medical agent with grounding? If DeepMind already built it, what's left is the *cross-paradigm* and *provenance* axes, not "voice health agent". |
| HealthBench (2505.08775) | Metric 10 (rubric quality) | Can you reuse their rubric format directly? What does a physician-written rubric item actually look like? |
| Health-ORSC-Bench (2601.17642) | Metric 9 (over-refusal) | Can you reuse their benign-query probes instead of writing your own? Does "safe completion" reframe your safety gate? |

**Read those six yourself, in that order.** Everything else is context you can absorb from a summary.

---

## Split

### 🔴 Deep read — Harshul (6 papers, ~12h)

Full paper, not just abstract. Use the template below. Write these into the matrix yourself.

- [ ] DRAGged into Conflicts — 2506.08500
- [ ] Whose Facts Win? — 2601.03746 (ACL 2026 Long)
- [ ] AyurParam — 2511.02374
- [ ] Towards Conversational Medical AI with Eyes, Ears and a Voice — 2605.09272
- [ ] HealthBench — 2505.08775
- [ ] Health-ORSC-Bench — 2601.17642 (ACL 2026)

### 🔵 Breadth summaries — Claude (29 papers)

Abstract + method + results section, condensed to the matrix format. Harshul reviews and corrects.

**Pillar 1 (8):** ALCE 2305.14627 · MedRAG/MIRAGE 2402.13178 · Attribution Survey 2508.15396 · Rethinking RAG for Medicine 2511.06738 · RAG in Medicine Scoping Review 2511.05901 · RAG Eval for Health Docs 2505.04680 · Medical Hallucinations 2503.05777 · Fine-Grained Grounded Citations 2408.04568

**Pillar 2 (6):** Knowledge Conflicts Survey 2403.08319 · Accommodate Knowledge Conflicts 2504.12982 · Probing Latent Knowledge Conflict 2510.12460 · TCM-Eval 2511.07148 · TCM Tree Retrieval 2502.09156 · Herb-Drug Interactions 2306.15365

**Pillar 3 (6):** MedSafetyBench 2403.03744 · RxSafeBench 2511.04328 · MEDIC 2409.07314 · Know Your Limits 2407.18418 · Conversational Medical AI 2411.12808 · CareConnect 2607.05055

**Pillar 4 (9):** Whisper 2212.04356 · VoiceBench 2410.17196 · ASR Under the Stethoscope 2512.10967 · ContextASR-Bench 2507.05727 · PROFASR-Bench 2512.23686 · OWSM-Biasing 2506.09448 · RAG for ASR Context 2509.19567 · Voice-Based AI Health Agents 2507.16229 · Omi Health omi-medical-1 (product)

---

## Per-paper reading template

Copy this per paper. The matrix row is the compressed version of this; keep the long form in `literature/notes/<arxiv-id>.md` if you want it.

```
### <Title> (<arXiv ID>, <venue year>)

**Task.** What problem does it solve, in one sentence?
**Data.** What corpus/benchmark? How big? Who annotated it?
**Method.** The mechanism, not the branding. What would you have to implement to reproduce it?
**Headline result.** The number the abstract leads with, plus what it's compared against.
**Limitation the authors admit.** Quote or paraphrase from their limitations section.
**Limitation they DON'T admit.** Your own read. This is where gaps come from.
**Does it pre-empt us?** No / Partially (which contribution) / Yes (and what we must change).
**Reusable artifact.** Code, dataset, prompt, metric definition we can lift directly.
**One-line verdict for the matrix.**
```

The two questions that actually produce the gap memo are **"Limitation they DON'T admit"** and **"Does it pre-empt us?"**. Do not skip them — a matrix full of neutral summaries yields no gaps.

---

## Definition of done for Milestone 1

- [ ] All 35 rows in `LITERATURE_MATRIX.md` have Task / Dataset / Method / Key Results / Limitations / How-it-informs filled
- [ ] ≥15 have a full 7–10 sentence summary (the 6 deep-reads plus the most load-bearing 9)
- [ ] Gap Analysis Memo drafted at `docs/GAP_ANALYSIS_MEMO.md` (2 pages, outline per Notion)
- [ ] 2–3 candidate framings, each naming a **specific gap** and the **specific papers that leave it open**
- [ ] Metrics / corpora / baselines listed explicitly (acceptance criterion from `../docs/MILESTONES.md`)
- [ ] Scope and ethics boundaries stated
- [ ] Matrix exported to `.xlsx`
- [ ] Reviewed with Dr. Panat and Abraar → problem statement frozen → logged in `../docs/MILESTONES.md` Decision Log
