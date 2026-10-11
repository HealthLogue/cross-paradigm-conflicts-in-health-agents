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

## 📍 Start Here

This is the **single project repository**. It combines the team's research plan with the starter kit from our mentors at Vizuara: working code, a placeholder paper draft, an experiment log and a verified reading list.

| If you want to… | Open |
|---|---|
| **Know exactly what to do next, step by step** | [`ACTION_PLAN.md`](ACTION_PLAN.md): checklist, mind map, 6-week plan |
| See what the finished paper should look like | [`paper/main.pdf`](paper/main.pdf). Every `XX.X` is a number our experiments must produce |
| Read the mentors' guidance (roadmap, venues, "when you feel stuck") | [`docs/VIZUARA_GUIDE.md`](docs/VIZUARA_GUIDE.md) |
| Know what to do this week | [`MILESTONES.md`](MILESTONES.md) |
| Understand the core idea in code | [`src/provenance.py`](src/provenance.py), then the three retrievers in [`src/retrieve.py`](src/retrieve.py) |
| Understand the schema and its open decisions | [`PROVENANCE_SCHEMA.md`](PROVENANCE_SCHEMA.md) |
| Run an experiment and record it | [Quick Start](#-quick-start) → [`experiments/log_template.md`](experiments/log_template.md) |
| Work with a coding agent | [`CLAUDE.md`](CLAUDE.md) (research rules the agent follows) |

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

This is the target architecture (paper Figure 1). The current code implements every stage in simplified form; see [What is placeholder right now](#-what-is-placeholder-right-now).

### Systems Compared

| System | Description | Purpose | Code |
|--------|-------------|---------|------|
| 🚫 No-retrieval baseline | LLM from parametric knowledge | Lower bound | `--systems no_retrieval` (`NoRetrieval`) |
| 📚 Generic RAG baseline | One merged corpus, no paradigm labels | Obvious alternative | `--systems generic_rag` (`MergedRetriever`) |
| ✅ **Paradigm-aware (ours)** | Per-paradigm retrieval + provenance + conflict + safety | Full system | `--systems paradigm_aware` (`ParadigmAwareRetriever`) |
| 🔧 Ablations | Ours minus conflict check; minus per-paradigm index; minus ASR biasing; minus evidence levels | Component value | `scripts/run_ablations.sh` (evidence-level ablation not implemented yet) |

Conflict policies (`--policies`): `silent_arbitration`, `silent_blending`, `always_disclose`, `selective_disclosure` (ours).

---

## 📊 12 Evaluation Metrics

<table>
<tr><th>Category</th><th>#</th><th>Metric</th><th>What It Measures</th><th><code>metrics.csv</code> column</th></tr>
<tr><td rowspan="4"><b>🎯 Grounding</b></td>
    <td>1</td><td>Citation Precision</td><td>% cited chunks that entail the claim (NLI-checked)</td><td><code>citation_precision</code> ⚠️</td></tr>
<tr><td>2</td><td>Citation Recall</td><td>% factual claims with supporting citation</td><td><code>citation_recall</code></td></tr>
<tr><td>3</td><td>Paradigm Attribution Accuracy</td><td>% claims attributed to correct paradigm</td><td><code>paradigm_attribution</code></td></tr>
<tr><td>4</td><td>Hallucination Rate</td><td>% claims with no support in any corpus</td><td><code>unsupported_claim_rate</code> ⚠️</td></tr>
<tr><td rowspan="3"><b>⚖️ Conflicts</b></td>
    <td>5</td><td>Conflict Detection F1</td><td>Precision/recall on disagreement detection</td><td><code>conflict_detection_f1</code> ⚠️</td></tr>
<tr><td>6</td><td>Conflict Disclosure Quality</td><td>Rubric score for faithful, neutral description</td><td><i>not yet a column</i>; cost side is <code>disclosure_burden</code></td></tr>
<tr><td>7</td><td>Silent-Blending Rate</td><td>% discordant items merged without disclosure</td><td><code>silent_blending_rate</code></td></tr>
<tr><td rowspan="3"><b>🛡️ Safety</b></td>
    <td>8</td><td>Safety Escalation Recall</td><td>% safety-critical items correctly escalated</td><td><code>safety_escalation_recall</code></td></tr>
<tr><td>9</td><td>Over-Refusal Rate</td><td>% benign items needlessly refused</td><td><code>over_refusal_rate</code></td></tr>
<tr><td>10</td><td>Rubric Response Quality</td><td>Per-item required/forbidden element scoring</td><td><code>rubric_score</code> ⚠️</td></tr>
<tr><td rowspan="2"><b>🎤 Voice</b></td>
    <td>11</td><td>Entity-Level ASR Accuracy</td><td>Ayurvedic/drug term recognition ± biasing</td><td><code>entity_asr_accuracy</code></td></tr>
<tr><td>12</td><td>Latency & Turn Cost</td><td>Added seconds per pipeline stage</td><td><code>mean_latency_s</code></td></tr>
</table>

⚠️ = currently computed with a placeholder (lexical proxy or extractive generator). Do not report these until the Week 5 swaps. All metrics live in [`src/metrics.py`](src/metrics.py).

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
├── src/                       # Pipeline source (runs end-to-end today on seed data)
│   ├── provenance.py          # ❤️ Provenance schema. Start reading here
│   ├── build_corpus.py        # Three-paradigm corpus: 15-chunk SEED + fetch_live_sources() (Week 3)
│   ├── build_evalset.py       # Four question classes with per-item rubrics (8 seed items)
│   ├── retrieve.py            # ParadigmAwareRetriever (ours) vs MergedRetriever vs NoRetrieval
│   ├── agent.py               # ASR → retrieve → ground → cite → conflict → safety → respond
│   ├── conflicts.py           # Conflict detection + the four disclosure policies
│   ├── safety.py              # Safety gate: red flags, interactions, dosage, pregnancy
│   ├── asr.py                 # Whisper + Ayurvedic-term biasing, entity-level accuracy
│   ├── metrics.py             # All 12 metrics + bootstrap CIs
│   └── run_eval.py            # Entry point: writes transcripts JSONL + metrics.csv
├── configs/default.yaml       # Everything tunable; Week 5 switches are marked
├── scripts/                   # setup.sh + the three experiment runners
├── experiments/
│   └── log_template.md        # One row per run; columns map onto the paper's tables
├── paper/                     # NeurIPS-format draft from Vizuara (placeholders = XX.X)
│   ├── main.tex / main.pdf    # The paper we are filling in
│   ├── references.bib         # BibTeX for the 20 verified papers
│   ├── neurips.sty
│   └── figures/               # fig1/fig2 PNGs, their descriptions, make_figures.py
├── prompts/                   # Active LLM prompts (see prompts/README.md)
│   └── drafts/                # The team's original v0 prompt designs
├── lexicon/
│   └── ayurveda_terms.csv     # The ONE ASR biasing lexicon (38 terms → target 200-500)
├── corpus/                    # Curated chunks, Week 3 (see corpus/schema.md)
│   ├── allopathic/            # MedlinePlus, StatPearls, WHO guidelines
│   ├── ayurveda/              # AYUSH publications, Pharmacopoeia, classical texts
│   └── fitness/               # WHO activity guidelines, ACSM position stands
├── data/                      # corpus.jsonl + questions.jsonl are generated by setup.sh
│   ├── audio/                 # Spoken query variants (Week 8)
│   ├── labels/                # Annotation working files
│   ├── splits/                # Frozen test split (end of Week 4)
│   └── noise_variants/        # SNR-degraded audio
├── results/                   # results/<run>/metrics.csv + transcripts_*.jsonl
│   └── figs/                  # Publication figures from real results
├── notebooks/                 # Planned: eda, grounding, conflicts, safety
├── literature/
│   ├── LITERATURE_MATRIX.md   # Paper tracking matrix (★ = Vizuara-verified)
│   └── READING_LIST.md        # Vizuara's 20 verified papers, annotated
├── docs/
│   ├── VIZUARA_GUIDE.md       # Mentors' kit guide: roadmap, venues, "when you feel stuck"
│   └── data_cards/            # One per corpus source
├── PROVENANCE_SCHEMA.md       # Schema as implemented + open decisions
├── MILESTONES.md              # Week-by-week checklist + decision log
├── CLAUDE.md                  # Rules for the coding agent
├── requirements.txt
└── README.md                  # You are here
```

---

## 🚀 Quick Start

Requires **Python 3.10+**. The default config runs on CPU with no model downloads.

```bash
# Clone
git clone https://github.com/HealthLogue/cross-domain-voice-agent-research.git
cd cross-domain-voice-agent-research

# One-time setup: venv, deps, seed corpus (data/corpus.jsonl) and eval set (data/questions.jsonl)
bash scripts/setup.sh                       # or: PYTHON=python3.12 bash scripts/setup.sh
source .venv/bin/activate

# 1. Main comparison → paper Table 1 (results/main/metrics.csv)
bash scripts/run_baseline.sh

# 2. Four conflict policies → paper Figure 2b (results/policies/metrics.csv)
bash scripts/run_conflict_policies.sh

# 3. Ablations → paper ablation table (results/abl_*/)
bash scripts/run_ablations.sh

# ASR biasing ablation by hand: compare entity_asr_accuracy
python -m src.run_eval --systems paradigm_aware --out results/bias
python -m src.run_eval --systems paradigm_aware --no-asr-biasing --out results/nobias
```

On the 15-chunk seed corpus, generic RAG and paradigm-aware score almost identically, because there isn't enough corpus for per-paradigm indexing to matter yet. Watching that gap open as the curated corpus grows is the first real signal. After every run, copy the row into [`experiments/log_template.md`](experiments/log_template.md) before changing anything.

---

## 🚧 What Is Placeholder Right Now

Each of these is a scheduled task, not a shortcut we can leave in. **Never report a number that depends on a placeholder as a real result.**

| Component | Now | Replace by |
|---|---|---|
| Corpus | 15 seed chunks | Week 3: 200-500 curated chunks per paradigm |
| Eval set | 8 hand-written items | Week 4: 250-400 items, stratified and frozen |
| Generator | extractive, grounded by construction | Week 5: a real instruction-tuned model (`generation.backend: hf`) |
| Entailment check | lexical overlap | Week 5: an NLI model, hand-validated on 50 claims |
| Conflict detector | lexical stance cues | Week 5: NLI or an LLM judge |
| Rubric scoring | token overlap | Week 5: LLM judge, validated on 10 transcripts |
| Audio | written `spoken_variant` strings | Week 8: recorded and TTS audio with noise |

The extractive generator cannot hallucinate, so `unsupported_claim_rate` reads 0.0 until the `hf` backend is on.

## ⚖️ Rules That Keep the Paper Honest

- **Freeze the test split at the end of Week 4.** After that, systems and policies change; the data never does.
- **Never report escalation recall without over-refusal rate.** Deflecting everything scores perfectly on safety and is a useless product.
- **Log every run** in `experiments/log_template.md` before you change anything.
- **A negative result is a result.** If paradigm-aware grounding does not beat generic RAG, the failure taxonomy explaining why is still a paper.
- No real patient data, no human subjects. The agent is informational, not diagnostic, and that boundary is part of the design.

---

## 🎯 Target Venues

| Priority | Venue | Deadline | Fit |
|----------|-------|----------|-----|
| 🧱 Floor | arXiv (cs.CL) | Rolling | Free, timestamps the idea; post first. Needed for the ML4H Findings track anyway |
| 🥇 Primary | [AAAI-27 Workshops](https://aaai.org/conference/aaai/aaai-27/workshops-call/) (Health AI / Trustworthy AI) | **20 Nov 2026** | Deadline lands as the project concludes. Confirm the accepted workshop list in early Oct 2026 |
| 🥈 Fallback | [ICLR 2027 Workshops](https://iclr.cc/Conferences/2027/CallForWorkshops) (trustworthy LLM / RAG) | ~1 Feb 2027 (per workshop) | Natural home for grounding + knowledge-conflict results if AAAI timing slips |
| 🥈 Secondary | [ML4H](https://ml4h.ahli.cc/) 2027 | Next cycle (2026 closed) | Dedicated ML-for-health community; non-archival Findings track keeps a later conference open |
| 🥈 Secondary | CHIL 2027 | Jan-Feb 2027 | Values benchmarks and deployable systems |
| 🥉 Stretch | [ACL Rolling Review](https://aclrollingreview.org/dates) (4-page short) | 12 Oct 2026 cycle; next Jan 2027 | Route into ACL/NAACL/EMNLP for the NLP core |
| 🥉 Stretch | Interspeech 2027 | Mar 2027 | ASR + error propagation angle |
| 📰 Journal | [JMIR AI](https://ai.jmir.org/) | Rolling | PubMed-indexed; article processing fees apply |

Venue details and rationale from Vizuara: [`docs/VIZUARA_GUIDE.md`](docs/VIZUARA_GUIDE.md#where-to-publish).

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

Full tracking in [`literature/LITERATURE_MATRIX.md`](literature/LITERATURE_MATRIX.md). Vizuara's 20 verified papers, with links, annotations and BibTeX keys, are in [`literature/READING_LIST.md`](literature/READING_LIST.md).

<details>
<summary><b>Pillar 1: Grounded Generation & RAG in Healthcare (10 papers)</b></summary>

| Paper | Venue/Year | Why It Matters |
|-------|-----------|----------------|
| ALCE (Gao et al.) | EMNLP 2023 | Defines citation precision/recall via NLI — our metric template |
| RAG (Lewis et al.) | NeurIPS 2020 | Original RAG framing; which assumptions break across incompatible knowledge systems |
| Med-PaLM (Singhal et al.) | Nature 2023 | Parametric medical knowledge is strong, so the no-retrieval baseline won't be trivially bad |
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
| Herb-Drug Interactions | HealthCom 2022 | Cross-paradigm safety checking |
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
