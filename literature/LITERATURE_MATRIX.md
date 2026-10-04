# Literature Matrix

Track all papers here. Target: 15+ papers across 4 pillars.

★ = in Vizuara's verified 20-paper list ([READING_LIST.md](READING_LIST.md)), already in `paper/references.bib`. Fill **Key Results** and **Limitations** as you read: the Limitations column becomes the gap statement, and this matrix is the source for the paper's Related Work section (due Week 2).

## Pillar 1: Grounded Generation, Citations & RAG in Healthcare

| # | Paper | Year | DOI/arXiv | Task | Dataset | Grounding Method | Key Results | Limitations | How It Informs This Project |
|---|-------|------|-----------|------|---------|-----------------|-------------|-------------|----------------------------|
| 1 | ★ ALCE (Gao et al.) | 2023 | 2305.14627 | Citation generation benchmark | ALCE | NLI entailment | | | Template for provenance metrics |
| 2 | ★ MedRAG/MIRAGE (Xiong et al.) | 2024 | 2402.13178 | Medical RAG | MIRAGE | Retrieve + generate | | | Allopathic baseline |
| 3 | Attribution Survey | 2025 | 2508.15396 | Survey | - | - | | | Expand provenance metrics |
| 4 | Rethinking RAG for Medicine | 2025 | 2511.06738 | Medical RAG evaluation | - | - | | | Honest failure modes |
| 5 | RAG in Medicine Scoping Review | 2025 | 2511.05901 | Survey | - | - | | | Related Work breadth |
| 6 | RAG Eval for Health Docs | 2025 | 2505.04680 | Evaluation methodology | - | - | | | Eval design |
| 7 | ★ Medical Hallucinations (Kim et al.) | 2025 | 2503.05777 | Hallucination taxonomy | - | - | | | Motivation |
| 8 | ★ Fine-Grained Grounded Citations (Huang et al.) | 2024 | 2408.04568 | Span-level citation | - | - | | | Claim-level provenance |
| 9 | ★ RAG (Lewis et al.) | 2020 | 2005.11401 | Retrieval-augmented generation | - | Retrieve + generate | | | Framing; which assumptions break across incompatible knowledge systems |
| 10 | ★ Med-PaLM (Singhal et al.) | 2023 | 2212.13138 | Clinical knowledge in LLMs | MultiMedQA | Parametric | | | Why the no-retrieval baseline is not trivially bad |

## Pillar 2: Knowledge Conflicts & Cross-Paradigm Knowledge

| # | Paper | Year | DOI/arXiv | Task | Dataset | Conflict Method | Key Results | Limitations | How It Informs This Project |
|---|-------|------|-----------|------|---------|----------------|-------------|-------------|----------------------------|
| 1 | ★ Knowledge Conflicts Survey (Xu et al.) | 2024 | 2403.08319 | Survey/taxonomy | - | - | | | Conflict taxonomy |
| 2 | ★ DRAGged into Conflicts (Cattan et al.) | 2025 | 2506.08500 | Conflict detection in RAG | - | - | | | Closest text-only ancestor |
| 3 | Accommodate Knowledge Conflicts | 2025 | 2504.12982 | Robust RAG | - | - | | | Wild conflict handling |
| 4 | Probing Latent Knowledge Conflict | 2025 | 2510.12460 | Mechanism study | - | - | | | When models ignore evidence |
| 5 | Whose Facts Win? | 2026 | TBD | Source preference | - | - | | | Silent preference study |
| 6 | ★ AyurParam (Nauman et al.) | 2025 | 2511.02374 | Ayurveda LLM | BhashaBench-Ayur | - | | | Ayurveda prior work |
| 7 | TCM-Eval | 2025 | 2511.07148 | TCM benchmark | TCM-Eval | - | | | Eval design for traditional medicine |
| 8 | TCM QA with Tree Retrieval | 2025 | 2502.09156 | Traditional medicine QA | - | Tree retrieval | | | Retrieval design |
| 9 | ★ Herb-Drug Interactions (Martins et al.) | 2022 | 2306.15365 | Cross-paradigm safety | - | Decision support | | | Cross-paradigm interaction ideas |

## Pillar 3: Health-LLM Safety, Evaluation & Escalation

| # | Paper | Year | DOI/arXiv | Task | Dataset | Safety Method | Key Results | Limitations | How It Informs This Project |
|---|-------|------|-----------|------|---------|--------------|-------------|-------------|----------------------------|
| 1 | ★ HealthBench (Arora et al.) | 2025 | 2505.08775 | LLM health eval | 5000 convos | Physician rubric | | | Rubric methodology |
| 2 | ★ MedSafetyBench (Han et al.) | 2024 | 2403.03744 | Medical safety | MedSafetyBench | Ethics principles | | | Safety definition |
| 3 | ★ RxSafeBench (Zhao et al.) | 2025 | 2511.04328 | Medication safety | RxSafeBench | Simulated consult | | | Extend to herb-drug |
| 4 | Health-ORSC-Bench | 2026 | TBD | Over-refusal | Health-ORSC | - | | | Over-refusal probes |
| 5 | MEDIC | 2024 | 2409.07314 | Safety indicators | - | Leading indicators | | | Clinical safety metrics |
| 6 | ★ Know Your Limits (Wen et al.) | 2024 | 2407.18418 | Abstention taxonomy | - | - | | | Escalation policy design |
| 7 | Conversational Medical AI | 2024 | 2411.12808 | Deployment study | - | Physician supervision | | | "Safe enough" threshold |
| 8 | Trustworthy Health Agents | 2026 | TBD | Survey | - | - | | | Framing |

## Pillar 4: Voice Agents & Medical / Low-Resource ASR

| # | Paper | Year | DOI/arXiv | Task | Dataset | Method | Key Results | Limitations | How It Informs This Project |
|---|-------|------|-----------|------|---------|--------|-------------|-------------|----------------------------|
| 1 | ★ Whisper (Radford et al.) | 2022 | 2212.04356 | ASR | - | Weak supervision | | | ASR component |
| 2 | ★ VoiceBench (Chen et al.) | 2024 | 2410.17196 | Voice assistant eval | VoiceBench | Multi-facet | | | Voice eval methodology |
| 3 | ★ ASR Under the Stethoscope (Kumar et al.) | 2025 | 2512.10967 | Clinical ASR bias | Indian languages | - | | | Motivation for Ayurvedic ASR |
| 4 | ContextASR-Bench | 2025 | 2507.05727 | Entity-aware ASR | Drug/treatment | Contextual | | | Entity ASR eval |
| 5 | PROFASR-Bench | 2025 | TBD | Professional ASR | High-stakes | - | | | Eval methodology |
| 6 | ★ OWSM-Biasing (Sudo et al.) | 2025 | 2506.09448 | Contextual biasing | - | Dynamic vocab | | | Biasing method |
| 7 | ★ RAG for ASR Context (Siskos et al.) | 2025 | 2509.19567 | Context discovery | - | RAG + ASR | | | Fits RAG backbone |
| 8 | ★ Voice-Based AI Health Agents (Wen et al.) | 2025 | 2507.16229 | Positioning | - | - | | | Why voice health agents matter |
| 9 | Conversational Medical AI (multimodal) | 2026 | TBD | End-to-end | - | Multimodal | | | System comparison |
| 10 | Omi Health omi-medical-1 | 2025 | Product | Medical STT | - | Fine-tuned | | | Negative result (fails on Ayurvedic) |

---

## Gap Analysis Summary

*(To be filled after reading all papers)*

### Gaps Identified
1. 
2. 
3. 

### Candidate Framings
1. 
2. 
3. 
