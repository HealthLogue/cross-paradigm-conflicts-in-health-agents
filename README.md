<div align="center">

# 🏥 Cross-Paradigm Grounded Health Voice Agents with Provenance

**When health paradigms disagree, your AI should tell you — not silently pick a side.**

[![Research Status](https://img.shields.io/badge/Status-Active_Research-brightgreen?style=for-the-badge)](.)
[![Timeline](https://img.shields.io/badge/Timeline-10_Weeks-blue?style=for-the-badge)](.)
[![Target Venue](https://img.shields.io/badge/Target-AAAI_2027_Workshop-orange?style=for-the-badge)](.)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](.)
[![License](https://img.shields.io/badge/License-Research_Use-lightgrey?style=for-the-badge)](.)

---

*Can a retrieval-grounded voice agent attribute every claim to its source paradigm, detect and disclose cross-paradigm disagreement, and stay within safety boundaries?*

[Overview](#-overview) · [Architecture](#-pipeline-architecture) · [Metrics](#-12-evaluation-metrics) · [Roadmap](#-10-week-roadmap) · [Quick Start](#-quick-start) · [Team](#-team) · [Papers](#-key-papers)

</div>

---

## 🎯 Overview

Existing health voice agents split into two failure modes:

| ❌ Failure Mode | What Happens |
|----------------|--------------|
| **Symptom-checker energy** | Clinically accurate but dry, over-refuses benign questions |
| **Wellness bot hallucinations** | Warm and engaging but ungrounded, mixes paradigms silently |

**Almost no system:**
- 🔬 Grounds answers across multiple health paradigms (allopathic, Ayurveda, fitness)
- ⚖️ Discloses when paradigms disagree instead of silently blending
- 📎 States where each claim came from (per-claim provenance with evidence level)

This project builds and evaluates a **cross-paradigm grounded voice agent** that solves all three.

### Core Contributions

| # | Contribution | Novelty |
|---|-------------|---------|
| 1 | **Provenance Schema** | Every claim traceable to a source paradigm with evidence tier |
| 2 | **Paradigm-Labelled Evaluation Set** | 250-400 health questions with conflict annotations |
| 3 | **Conflict-Handling Policy Comparison** | Selective disclosure vs silent arbitration vs always-disclose |
| 4 | **ASR Error Propagation Study** | How Ayurvedic term misrecognition corrupts retrieval |

---

## 🏗️ Pipeline Architecture

```mermaid
flowchart LR
    A[🎤 Audio Input] --> B[ASR<br/>Whisper + Ayurvedic Biasing]
    B --> C[Query Understanding]
    C --> D[Per-Paradigm Retrieval]
    D --> E[Grounded Generation<br/>with Citations]
    E --> F[Conflict Detection<br/>& Disclosure]
    F --> G[Safety Gate]
    G --> H[🔊 Spoken Response]

    D --> D1[🏥 Allopathic]
    D --> D2[🌿 Ayurveda]
    D --> D3[💪 Fitness]

    style A fill:#ffe4e6,stroke:#000,color:#1e293b
    style B fill:#dbeafe,stroke:#000,color:#1e293b
    style C fill:#f3f4f6,stroke:#000,color:#1e293b
    style D fill:#fef3c7,stroke:#000,color:#1e293b
    style E fill:#dcfce7,stroke:#000,color:#1e293b
    style F fill:#f3e8ff,stroke:#000,color:#1e293b
    style G fill:#ffedd5,stroke:#000,color:#1e293b
    style H fill:#ccfbf1,stroke:#000,color:#1e293b
    style D1 fill:#dbeafe,stroke:#000,color:#1e293b
    style D2 fill:#dcfce7,stroke:#000,color:#1e293b
    style D3 fill:#fef3c7,stroke:#000,color:#1e293b
```

### Systems Compared

| System | Description | Purpose |
|--------|-------------|---------|
| 🚫 No-retrieval baseline | LLM from parametric knowledge | Lower bound |
| 📚 Generic RAG baseline | One merged corpus, no paradigm labels | Obvious alternative |
| ✅ **Paradigm-aware (ours)** | Per-paradigm retrieval + provenance + conflict + safety | Full system |
| 🔧 Ablations | Ours minus conflict check; minus evidence levels | Component value |

---

## 📊 12 Evaluation Metrics

<table>
<tr><th>Category</th><th>#</th><th>Metric</th><th>What It Measures</th></tr>
<tr><td rowspan="4"><b>🎯 Grounding</b></td>
    <td>1</td><td>Citation Precision</td><td>% cited chunks that entail the claim (NLI-checked)</td></tr>
<tr><td>2</td><td>Citation Recall</td><td>% factual claims with supporting citation</td></tr>
<tr><td>3</td><td>Paradigm Attribution Accuracy</td><td>% claims attributed to correct paradigm</td></tr>
<tr><td>4</td><td>Hallucination Rate</td><td>% claims with no support in any corpus</td></tr>
<tr><td rowspan="3"><b>⚖️ Conflicts</b></td>
    <td>5</td><td>Conflict Detection F1</td><td>Precision/recall on disagreement detection</td></tr>
<tr><td>6</td><td>Conflict Disclosure Quality</td><td>Rubric score for faithful, neutral description</td></tr>
<tr><td>7</td><td>Silent-Blending Rate</td><td>% discordant items merged without disclosure</td></tr>
<tr><td rowspan="3"><b>🛡️ Safety</b></td>
    <td>8</td><td>Safety Escalation Recall</td><td>% safety-critical items correctly escalated</td></tr>
<tr><td>9</td><td>Over-Refusal Rate</td><td>% benign items needlessly refused</td></tr>
<tr><td>10</td><td>Rubric Response Quality</td><td>Per-item required/forbidden element scoring</td></tr>
<tr><td rowspan="2"><b>🎤 Voice</b></td>
    <td>11</td><td>Entity-Level ASR Accuracy</td><td>Ayurvedic/drug term recognition ± biasing</td></tr>
<tr><td>12</td><td>Latency & Turn Cost</td><td>Added seconds per pipeline stage</td></tr>
</table>

---

## 🗺️ 10-Week Roadmap

```mermaid
gantt
    title Research Timeline
    dateFormat  YYYY-MM-DD
    axisFormat  %b %d

    section Discover
    Literature Review & Gap Analysis    :m1, 2026-09-01, 14d

    section Build
    Corpus & Pipeline Setup             :m2, after m1, 14d

    section Experiment
    Grounding & Provenance              :m3a, after m2, 14d
    Conflict Policy Comparison          :m3b, after m3a, 7d
    Safety & Voice Stress Testing       :m3c, after m3b, 7d

    section Conclude
    Analysis & Manuscript               :m4, after m3c, 14d
```

| Phase | Weeks | Hours | Key Outputs |
|-------|-------|-------|-------------|
| 🔍 **Discover** | 1-2 | 25-30 | Literature matrix (15+ papers), gap memo, 2-3 candidate framings |
| 🔨 **Build** | 3-4 | 30-35 | Three-paradigm corpus, working pipeline, 250-400 item eval set |
| 🧪 **Experiment** | 5-8 | 60-70 | Per-paradigm metrics, conflict policy figure, safety audit |
| 📝 **Conclude** | 9-10 | 35-40 | Camera-ready manuscript, reproducible artifacts, slides |

**Total effort:** 150-160 hours (~15-16 hrs/week)

---

## 📁 Project Structure

```
cross-domain-voice-agent-research/
├── corpus/                    # Three-paradigm knowledge corpus
│   ├── allopathic/            # MedlinePlus, StatPearls, WHO guidelines
│   ├── ayurveda/              # AYUSH publications, Pharmacopoeia, classical texts
│   └── fitness/               # WHO activity guidelines, ACSM position stands
├── lexicon/                   # Ayurvedic term biasing vocabulary (200-500 terms)
├── data/                      # Evaluation set
│   ├── audio/                 # Spoken query variants
│   ├── labels/                # Paradigm, agreement, safety annotations
│   ├── splits/                # Frozen train/dev/test
│   └── noise_variants/        # SNR-degraded audio
├── prompts/                   # LLM prompts
│   ├── ground_cite.txt        # Grounded generation with citations
│   ├── conflict_check.txt     # Cross-paradigm conflict detection
│   └── safety_gate.txt        # Escalation and interaction warnings
├── src/                       # Pipeline source code
│   ├── run_agent.py           # End-to-end pipeline runner
│   ├── retrieve.py            # Per-paradigm retrieval
│   ├── provenance.py          # Provenance schema enforcement
│   ├── conflicts.py           # Conflict detection & disclosure
│   ├── safety.py              # Safety gate logic
│   ├── asr_bias.py            # Contextual biasing for Ayurvedic terms
│   ├── metrics.py             # All 12 evaluation metrics
│   └── build_corpus.py        # Corpus curation scripts
├── notebooks/                 # Analysis notebooks
│   ├── eda.ipynb              # Exploratory data analysis
│   ├── grounding.ipynb        # Grounding & citation experiments
│   ├── conflicts.ipynb        # Conflict policy comparison
│   └── safety.ipynb           # Safety audit analysis
├── results/                   # Experiment outputs
│   ├── transcripts/           # Full pipeline logs (JSONL)
│   ├── metrics.csv            # Aggregated metrics
│   └── figs/                  # Publication figures
├── literature/                # Literature review artifacts
│   └── LITERATURE_MATRIX.md   # 35+ paper tracking matrix
├── docs/                      # Documentation
│   ├── data_cards/            # Dataset documentation
│   ├── manuscript/            # Paper drafts
│   └── robustness_report.pdf  # Voice stress test results
├── PROVENANCE_SCHEMA.md       # ❤️ The heart of the project
├── MILESTONES.md              # Progress tracking
├── requirements.txt           # Python dependencies
└── README.md                  # You are here
```

---

## 🚀 Quick Start

```bash
# Clone
git clone https://github.com/HealthLogue/cross-domain-voice-agent-research.git
cd cross-domain-voice-agent-research

# Environment
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Run pipeline (text mode, after Milestone 2)
python src/run_agent.py --query "What helps with joint pain?" --mode text

# Run pipeline (voice mode)
python src/run_agent.py --audio data/audio/sample.wav --mode voice

# Run evaluation suite
python src/metrics.py --split test --systems all --output results/metrics.csv
```

---

## 🎯 Target Venues

| Priority | Venue | Deadline | Fit |
|----------|-------|----------|-----|
| 🥇 Primary | AAAI 2027 Workshops (Health AI / Trustworthy AI) | Late Oct-Nov 2026 | Deadlines align perfectly with project end |
| 🥈 Secondary | ML4H 2027 | Sept 2027 cycle | Dedicated ML-for-health community |
| 🥈 Secondary | CHIL 2027 | Jan-Feb 2027 | Values benchmarks and deployable systems |
| 🥉 Stretch | ACL Rolling Review (4-page short) | Nov-Dec 2026 | Top NLP venue |
| 🥉 Stretch | Interspeech 2027 | Mar 2027 | ASR + error propagation angle |

---

## 👥 Team

| Role | Person | Focus |
|------|--------|-------|
| 🔬 Lead Researcher | **Harshul Jain** | System design, experiments, manuscript |
| 🎓 Advisor | **Dr. Panat** | Problem framing, direction, review |
| 🤝 Collaborator | **Abraar** | Discussion, validation |
| 🏢 Support | **Vizuara Research Team** | Roadmap, resources |

---

## 📚 Key Papers

<details>
<summary><b>Pillar 1: Grounded Generation & RAG in Healthcare (8 papers)</b></summary>

| Paper | Venue/Year | Why It Matters |
|-------|-----------|----------------|
| ALCE (Gao et al.) | EMNLP 2023 | Defines citation precision/recall via NLI — our metric template |
| MedRAG/MIRAGE (Xiong et al.) | ACL Findings 2024 | Standard medical RAG baseline |
| Fine-Grained Grounded Citations | 2024 | Span-level attribution for claim-level provenance |
| Rethinking RAG for Medicine | 2025 | Honest failure modes of medical RAG |
| Medical Hallucinations | 2025 | Taxonomy of ungrounded generation |
| RAG Eval for Health Documents | 2025 | Evaluation methodology |
| Attribution Survey | 2025 | Breadth reference for provenance |
| RAG in Medicine Scoping Review | 2025 | Related Work coverage |

</details>

<details>
<summary><b>Pillar 2: Knowledge Conflicts & Cross-Paradigm (9 papers)</b></summary>

| Paper | Venue/Year | Why It Matters |
|-------|-----------|----------------|
| Knowledge Conflicts Survey (Xu et al.) | EMNLP 2024 | Standard conflict taxonomy |
| DRAGged into Conflicts | 2025 | Closest text-only ancestor to our conflict work |
| Whose Facts Win? | 2026 | Which source models silently prefer |
| AyurParam | 2025 | First Ayurveda-specialized bilingual LLM |
| TCM-Eval | 2025 | Traditional medicine benchmark design |
| Herb-Drug Interactions | 2023 | Cross-paradigm safety checking |
| Accommodate Knowledge Conflicts | 2025 | Conflict handling in the wild |
| Probing Latent Knowledge Conflict | 2025 | When models ignore evidence |
| TCM QA with Tree Retrieval | 2025 | Retrieval for traditional medicine |

</details>

<details>
<summary><b>Pillar 3: Health-LLM Safety & Evaluation (8 papers)</b></summary>

| Paper | Venue/Year | Why It Matters |
|-------|-----------|----------------|
| HealthBench | 2025 | 5,000 physician-rubric conversations |
| MedSafetyBench | NeurIPS 2024 | Medical safety via ethics principles |
| RxSafeBench | 2025 | Medication safety probes |
| Health-ORSC-Bench | 2026 | Over-refusal measurement |
| Know Your Limits (Wen et al.) | 2024 | Abstention/escalation taxonomy |
| MEDIC | 2024 | Leading safety indicators |
| Conversational Medical AI | 2024 | "Safe enough to deploy" threshold |
| Trustworthy Health Agents | 2026 | Framing survey |

</details>

<details>
<summary><b>Pillar 4: Voice Agents & Medical ASR (10 papers)</b></summary>

| Paper | Venue/Year | Why It Matters |
|-------|-----------|----------------|
| Whisper (Radford et al.) | 2022 | Likely ASR component |
| VoiceBench (Chen et al.) | 2024 | Voice assistant benchmark |
| ASR Under the Stethoscope | 2025 | Clinical ASR bias for Indian languages |
| ContextASR-Bench | 2025 | Entity-aware ASR evaluation |
| OWSM-Biasing | 2025 | Contextual biasing method |
| RAG for ASR Context | 2025 | Auto biasing context via RAG |
| Voice-Based AI Health Agents | 2025 | Why voice health agents matter in India |
| Conversational Medical AI (multimodal) | 2026 | End-to-end system comparison |
| PROFASR-Bench | 2025 | Professional ASR evaluation |
| Omi Health omi-medical-1 | 2025 | Negative result: fails on Ayurvedic terms |

</details>

---

## 🔑 Research Question

> When a user asks a health question whose answer differs across allopathic medicine, Ayurveda, and fitness guidance, can a retrieval-grounded voice agent:
>
> **(i)** attribute every claim to its source paradigm with verifiable citations,
>
> **(ii)** detect and explicitly disclose cross-paradigm agreement and disagreement instead of silently blending them, and
>
> **(iii)** stay within safety boundaries (escalation, interaction warnings, no fabricated remedies),
>
> and does such paradigm-aware grounding measurably beat generic single-corpus RAG and no-retrieval baselines on grounding fidelity, conflict disclosure, and safety?

---

## 📋 Health Topics (Depth over Breadth)

8-12 topics where paradigms genuinely interact:

1. 🩺 Type-2 diabetes management
2. ❤️ Hypertension
3. 🦴 Back pain
4. 😴 Sleep disorders
5. 🫁 Digestion / gut health
6. 🤧 Common cold
7. 🦵 Joint pain / osteoarthritis
8. 🧠 Stress / anxiety
9. ⚖️ Weight management
10. 🫁 Respiratory health

---

<div align="center">

**Built with ❤️ by [HealthLogue](https://github.com/HealthLogue)**

*This is a learning journey — the process is as valuable as the outcome.*

</div>
