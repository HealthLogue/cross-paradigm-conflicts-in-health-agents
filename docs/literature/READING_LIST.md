# Vizuara Verified Reading List (20 papers)

From the Vizuara starter kit (`docs/VIZUARA_GUIDE.md`). Every paper was verified by Vizuara to exist with a working link, and every one already has a BibTeX entry in `paper/references.bib` (key shown). These are marked ★ in [`LITERATURE_MATRIX.md`](LITERATURE_MATRIX.md), which is where reading notes go.

> **Advice from the kit:** do not read all twenty. Read the five whose takeaways make you uncomfortable, the ones that sound like they might have already done this project. They have not, and working out exactly how they have not is the Weeks 1-2 gap analysis. The guiding question: *which of these systems attributes a claim to a knowledge system rather than just a document, and which discloses disagreement instead of silently arbitrating?*

Annotations below are Vizuara's, verbatim.

## Pillar 1: Grounded generation, citations and medical RAG

| Paper | Bib key | Why it matters |
|---|---|---|
| [Enabling Large Language Models to Generate Text with Citations](https://arxiv.org/abs/2305.14627) (Gao et al., 2023) | `gao2023alce` | ALCE defines citation precision and recall via entailment, which is the exact measurement template your per-claim provenance metrics should copy rather than reinvent. |
| [Benchmarking Retrieval-Augmented Generation for Medicine](https://arxiv.org/abs/2402.13178) (Xiong et al., 2024) | `xiong2024medrag` | MedRAG and MIRAGE are the standard medical RAG corpora and baselines, and the fact that they contain no Ayurveda and no fitness guidance is precisely the gap your project fills. |
| [Learning Fine-Grained Grounded Citations for Attributed Large Language Models](https://arxiv.org/abs/2408.04568) (Huang et al., 2024) | `huang2024finegrained` | Pushes attribution from the answer level down to the span level, which is the granularity you need because a single spoken sentence can mix two paradigms. |
| [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401) (Lewis et al., 2020) | `lewis2020rag` | The original RAG paper; cite it once for the framing and move on, but read it so you can say precisely which of its assumptions break when the corpus spans incompatible knowledge systems. |
| [Medical Hallucinations in Foundation Models and Their Impact on Healthcare](https://arxiv.org/abs/2503.05777) (Kim et al., 2025) | `kim2025medhallu` | Gives you the motivation and taxonomy for the ungrounded-wellness-bot failure mode, which is the exact behaviour your no-retrieval baseline is designed to expose. |
| [Large Language Models Encode Clinical Knowledge](https://arxiv.org/abs/2212.13138) (Singhal et al., 2023) | `singhal2023clinical` | Med-PaLM shows parametric medical knowledge is already strong, which is why your no-retrieval baseline will not be trivially bad and why beating it requires attribution rather than raw accuracy. |

## Pillar 2: Knowledge conflicts and cross-paradigm knowledge

| Paper | Bib key | Why it matters |
|---|---|---|
| [Knowledge Conflicts for LLMs: A Survey](https://arxiv.org/abs/2403.08319) (Xu et al., 2024) | `xu2024conflicts` | The standard taxonomy of context-memory, inter-context and intra-memory conflict; your cross-paradigm disagreement is a structured instance of inter-context conflict, and naming it that way makes your contribution legible to reviewers. |
| [DRAGged into Conflicts: Detecting and Addressing Conflicting Sources in Search-Augmented LLMs](https://arxiv.org/abs/2506.08500) (Cattan et al., 2025) | `cattan2025dragged` | The closest text-only ancestor of your conflict component, so read it critically and be ready to say exactly what pre-labelling conflicts by paradigm buys you that open-ended conflict detection does not. |
| [AyurParam: A State-of-the-Art Bilingual Language Model for Ayurveda](https://arxiv.org/abs/2511.02374) (Nauman et al., 2025) | `nauman2025ayurparam` | The key prior work on the Ayurveda side and a natural specialist comparison point, but note it answers within one paradigm and never discloses disagreement with another. |
| [Herb-Drug Interactions: A Holistic Decision Support System in Healthcare](https://arxiv.org/abs/2306.15365) (Martins et al., 2022) | `martins2022herbdrug` | Pre-LLM cross-paradigm interaction checking, which is a goldmine of framing for your safety gate and evidence that the clinical problem was taken seriously before anyone had grounded language models. |

## Pillar 3: Health-LLM safety, evaluation and abstention

| Paper | Bib key | Why it matters |
|---|---|---|
| [HealthBench: Evaluating Large Language Models Towards Improved Human Health](https://arxiv.org/abs/2505.08775) (Arora et al., 2025) | `arora2025healthbench` | Five thousand physician-written rubric conversations; reuse its per-item rubric methodology for your evaluation rather than inventing a scoring format reviewers have never seen. |
| [MedSafetyBench: Evaluating and Improving the Medical Safety of Large Language Models](https://arxiv.org/abs/2403.03744) (Han et al., 2024) | `han2024medsafetybench` | Defines medical safety through medical-ethics principles, giving you a defensible definition of the safety side of your gate instead of an ad-hoc red-flag list. |
| [RxSafeBench: Identifying Medication Safety Issues of Large Language Models in Simulated Consultation](https://arxiv.org/abs/2511.04328) (Zhao et al., 2025) | `zhao2025rxsafebench` | Medication-safety probes in simulated consultation, which extend naturally to the herb-drug and cross-paradigm interaction cases that make your safety-critical question class distinctive. |
| [Know Your Limits: A Survey of Abstention in Large Language Models](https://arxiv.org/abs/2407.18418) (Wen et al., 2024) | `wen2024abstention` | A taxonomy of when a model should refuse, hedge or defer; this is the theoretical backing for your escalation policy and for treating over-refusal as a first-class failure rather than safe behaviour. |

## Pillar 4: Voice agents and medical ASR

| Paper | Bib key | Why it matters |
|---|---|---|
| [Robust Speech Recognition via Large-Scale Weak Supervision](https://arxiv.org/abs/2212.04356) (Radford et al., 2022) | `radford2023whisper` | Whisper is your likely ASR component, so study where it fails on Sanskrit-derived and Indic medicine names; those failures are the raw material for your biasing lexicon. |
| [VoiceBench: Benchmarking LLM-Based Voice Assistants](https://arxiv.org/abs/2410.17196) (Chen et al., 2024) | `chen2024voicebench` | Ready-made clean, noisy and accented spoken instructions you can borrow for the robustness sweep, plus a clear picture of what voice-assistant benchmarks currently do not measure, which is provenance. |
| [OWSM-Biasing: Contextualizing Open Whisper-Style Speech Models for Automatic Speech Recognition with Dynamic Vocabulary](https://arxiv.org/abs/2506.09448) (Sudo et al., 2025) | `sudo2025owsmbiasing` | A concrete, implementable contextual-biasing method you can point directly at an Ayurvedic-term lexicon, which is the cheapest real win available in your voice layer. |
| [Retrieval Augmented Generation based Context Discovery for ASR](https://arxiv.org/abs/2509.19567) (Siskos et al., 2025) | `siskos2025ragasr` | Retrieves the biasing context automatically rather than from a fixed list, which fits elegantly on top of the RAG backbone you are already building. |
| [ASR Under the Stethoscope: Evaluating Biases in Clinical Speech Recognition across Indian Languages](https://arxiv.org/abs/2512.10967) (Kumar et al., 2025) | `kumar2025stethoscope` | Documents the clinical-ASR bias problem for Indian languages directly, which is the core external motivation for your Ayurvedic-terminology component and saves you from arguing the problem exists. |
| [Voice-based AI Agents: Filling the Economic Gaps in Digital Health Delivery](https://arxiv.org/abs/2507.16229) (Wen et al., 2025) | `wen2025voiceagents` | The positioning argument for why health voice agents matter economically, especially in India; use it in your introduction so the setting is justified rather than assumed. |
