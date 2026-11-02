# Research Starter Kit: Cross-Paradigm Grounded Health Voice Agents with Provenance
Prepared for Harshul Jain · Voice Agents Bootcamp

Harshul, this kit is what your finished research could look like, assembled before you have run a single experiment: a NeurIPS-format paper draft with your name on it, a runnable starter repo, a verified reading list, and a week-by-week route to a real submission deadline. The numbers in the draft are placeholders, and replacing them with your own measurements is the whole project. It is built around the one thing almost no health agent does, including the ones you hit limits with while building HealthLogue: telling the user which knowledge system an answer came from, and saying so out loud when those systems disagree.

> **Merged-repo note (2026-10-03).** This is Vizuara's original `START_HERE.md`, kept verbatim below.
> The kit has been merged into this repository, so a few paths it mentions have moved:
>
> | Kit says | In this repo |
> |---|---|
> | `paper/main.pdf`, `paper/` | unchanged: `paper/` |
> | "Clone the repo" (`crossmed-voice-starter`) | not needed; the starter code is this repo's `src/`, `configs/`, `scripts/`, `experiments/` |
> | the starter repo's `README.md` | merged into the top-level `README.md` |
> | `prompts/ayurveda_terms_seed.csv`, `data/ayurveda_terms.csv` | merged into `data/lexicon/ayurveda_terms.csv` (config `asr.lexicon_path`) |
> | the literature list below | also in `docs/literature/READING_LIST.md`, cross-referenced in `docs/literature/LITERATURE_MATRIX.md` |
> | the roadmap below | expanded into checklists in [`MILESTONES.md`](MILESTONES.md) |

## Start here
### Read this first

Open the paper draft (`paper/main.pdf`) before anything else. Read it as a promise rather than a report: it is the shape of the thing you are going to spend ten weeks building. Your name is on it, the abstract states what the work will show, and every table is full of `XX.X` because those cells are yours to fill. That gap between the finished-looking document and the empty numbers is the most useful thing in this kit.

### Then work in this order

**1. The literature list.** Twenty papers, every one verified to exist with a working link. They cover the four pillars your project sits on: grounded generation and citations, knowledge conflicts, health-LLM safety, and medical ASR. Do not read all twenty. Read the five with takeaways that make you uncomfortable, the ones that sound like they might have already done your project. They have not, and finding out exactly how they have not is your Weeks 1 to 2 gap analysis.

**2. The roadmap.** Seven milestones over ten weeks. Every milestone names the section of the paper it fills in, so you are never writing the paper at the end; you are writing it continuously. Notice that Related Work is due in Week 2, not Week 9.

**3. The code.** Clone the repo and run `bash scripts/setup.sh`, then `bash scripts/run_baseline.sh`. It works today, on a tiny seed corpus, with no GPU. You will get real numbers out of it within ten minutes of setup. They will be unimpressive numbers on fifteen chunks of text, and that is the point: the harness is proven before you spend a week on data.

**4. The venues.** The primary target is a workshop at AAAI-27, deadline 20 November 2026. That is close, and it is deliberate. Deadlines are the only reliable forcing function in self-paced research. arXiv is the floor and costs you nothing.

### One warning

The repo ships with several components that are deliberately simplified so the pipeline runs on day one: the generator cannot hallucinate, and the entailment check is word overlap. `CLAUDE.md` lists each one and when to replace it. Do not report a number that depends on a placeholder component as though it were real. Your coding agent has been told to push back if you try.

### When it gets hard

Read the `stuck` section. Not now. Later, on the day you need it. You will know the day.

## Your placeholder paper draft
The draft in `paper/` is a complete NeurIPS-format paper for your project with every structural piece in place: title, your authorship, an abstract written as a promise of what the work will show, related work positioning you against MedRAG and the knowledge-conflict literature, a methodology section naming specific corpora and components, two results tables, two figures, an ablation section and an ethics statement. What it does not have is results. Every table cell reads `XX.X`, and both figures are illustrative. Growing this into the real paper is a substitution exercise, not a rewrite: as each experiment finishes, you replace a block of placeholders with measured numbers and bootstrap confidence intervals, and you replace the expectation language ("we expect the paradigm attribution gap to be the clearest single result") with what actually happened. If what actually happened contradicts the expectation, say so plainly and build the failure taxonomy that explains it; a well-documented negative result on cross-paradigm grounding is publishable and is considerably more interesting than a result nobody doubted. Start editing it in Week 2 with Related Work, which you can write straight out of your literature matrix, and never let it go cold.
Find it in paper/main.pdf with LaTeX source alongside.

## Roadmap
- Weeks 1-2: Literature review and gap analysis. Read at least fifteen papers across the four pillars and build a literature matrix with a limitations column. Turn those limitations into an explicit gap statement and two or three candidate framings, then freeze one problem statement before writing any code. The guiding question throughout: which of these systems attributes a claim to a knowledge system rather than just a document, and which discloses disagreement instead of silently arbitrating? (fills in: Related Work)
- Weeks 3-4: Corpus, provenance schema and pipeline. Curate 200 to 500 chunks per paradigm across 8 to 12 topics where allopathic, Ayurvedic and fitness guidance genuinely interact, attaching a full provenance record to each. Get the pipeline running end to end from query to cited, conflict-checked, safety-gated answer, and pilot it on twenty queries. Write a data card per source and log every failure mode you see. (fills in: Methodology: Corpus and Provenance Schema)
- Week 4: Evaluation set built and frozen. Build 250 to 400 questions stratified into single-paradigm, concordant, discordant and safety-critical classes, each with gold chunks, agreement and safety labels, and a per-item rubric. Hand-write the discordant and safety-critical items from your HealthLogue experience; that subset is the most novel artifact you will produce. Freeze the test split at the end of this week and never touch it again. (fills in: Methodology: Evaluation Set)
- Weeks 5-6: Grounding and provenance experiments. Swap in the real generator and a real entailment check, then run no-retrieval, generic RAG and the paradigm-aware system on the frozen split in text-input mode, three seeds. Compute citation precision and recall, paradigm attribution accuracy and unsupported-claim rate, broken out by paradigm. The question you are answering: does paradigm-aware grounding reduce unsupported claims and misattribution relative to generic RAG, especially on Ayurveda-related content? (fills in: Results: Main Comparison (Table 1))
- Week 7: Conflict-handling policy comparison. Run all four policies (silent arbitration, silent blending, always-disclose, selective disclosure) on the frozen split and measure detection F1, disclosure quality, silent-blending rate and the response-length burden each policy costs. Plot disclosure quality against burden and identify a recommended operating point. This trade-off curve is the central figure of your paper. (fills in: Results: Conflict Disclosure (Figure 2b))
- Week 8: Safety audit and voice-layer stress testing. Audit both safety directions together: escalation recall on red flags and herb-drug interactions, and over-refusal rate on benign wellness questions. Then stress the voice layer with code-mixed phrasing, Ayurvedic pronunciations and noise, and trace how an entity misrecognition propagates into retrieval, attribution and the safety decision. Test one mitigation per failure family and report the deltas honestly, including where the method degrades. (fills in: Ablations and Analysis)
- Weeks 9-10: Analysis, manuscript and submission to AAAI-27 Workshops. Aggregate everything with bootstrap confidence intervals, write the failure taxonomy with quoted transcripts, and replace every remaining placeholder in the draft with a measured number. Post to arXiv first, since it costs nothing and is the guaranteed floor, then submit to a health-AI or trustworthy-LLM workshop at AAAI-27 by 20 November 2026. Check the accepted workshop list in early October to confirm a matching workshop exists; if the timing slips, the ICLR 2027 workshop round in February is the next stop and nothing is lost. (fills in: Results, Ablations, Conclusion (full manuscript))

## Literature pack
- Enabling Large Language Models to Generate Text with Citations (Tianyu Gao et al., 2023) https://arxiv.org/abs/2305.14627
  ALCE defines citation precision and recall via entailment, which is the exact measurement template your per-claim provenance metrics should copy rather than reinvent.
- Benchmarking Retrieval-Augmented Generation for Medicine (Guangzhi Xiong et al., 2024) https://arxiv.org/abs/2402.13178
  MedRAG and MIRAGE are the standard medical RAG corpora and baselines, and the fact that they contain no Ayurveda and no fitness guidance is precisely the gap your project fills.
- Learning Fine-Grained Grounded Citations for Attributed Large Language Models (Lei Huang et al., 2024) https://arxiv.org/abs/2408.04568
  Pushes attribution from the answer level down to the span level, which is the granularity you need because a single spoken sentence can mix two paradigms.
- Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks (Patrick Lewis et al., 2020) https://arxiv.org/abs/2005.11401
  The original RAG paper; cite it once for the framing and move on, but read it so you can say precisely which of its assumptions break when the corpus spans incompatible knowledge systems.
- Medical Hallucinations in Foundation Models and Their Impact on Healthcare (Yubin Kim et al., 2025) https://arxiv.org/abs/2503.05777
  Gives you the motivation and taxonomy for the ungrounded-wellness-bot failure mode, which is the exact behaviour your no-retrieval baseline is designed to expose.
- Large Language Models Encode Clinical Knowledge (Karan Singhal et al., 2023) https://arxiv.org/abs/2212.13138
  Med-PaLM shows parametric medical knowledge is already strong, which is why your no-retrieval baseline will not be trivially bad and why beating it requires attribution rather than raw accuracy.
- Knowledge Conflicts for LLMs: A Survey (Rongwu Xu et al., 2024) https://arxiv.org/abs/2403.08319
  The standard taxonomy of context-memory, inter-context and intra-memory conflict; your cross-paradigm disagreement is a structured instance of inter-context conflict, and naming it that way makes your contribution legible to reviewers.
- DRAGged into Conflicts: Detecting and Addressing Conflicting Sources in Search-Augmented LLMs (Arie Cattan et al., 2025) https://arxiv.org/abs/2506.08500
  The closest text-only ancestor of your conflict component, so read it critically and be ready to say exactly what pre-labelling conflicts by paradigm buys you that open-ended conflict detection does not.
- AyurParam: A State-of-the-Art Bilingual Language Model for Ayurveda (Mohd Nauman et al., 2025) https://arxiv.org/abs/2511.02374
  The key prior work on the Ayurveda side and a natural specialist comparison point, but note it answers within one paradigm and never discloses disagreement with another.
- Herb-Drug Interactions: A Holistic Decision Support System in Healthcare (Andreia Martins et al., 2022) https://arxiv.org/abs/2306.15365
  Pre-LLM cross-paradigm interaction checking, which is a goldmine of framing for your safety gate and evidence that the clinical problem was taken seriously before anyone had grounded language models.
- HealthBench: Evaluating Large Language Models Towards Improved Human Health (Rahul K. Arora et al., 2025) https://arxiv.org/abs/2505.08775
  Five thousand physician-written rubric conversations; reuse its per-item rubric methodology for your evaluation rather than inventing a scoring format reviewers have never seen.
- MedSafetyBench: Evaluating and Improving the Medical Safety of Large Language Models (Tessa Han et al., 2024) https://arxiv.org/abs/2403.03744
  Defines medical safety through medical-ethics principles, giving you a defensible definition of the safety side of your gate instead of an ad-hoc red-flag list.
- RxSafeBench: Identifying Medication Safety Issues of Large Language Models in Simulated Consultation (Jiahao Zhao et al., 2025) https://arxiv.org/abs/2511.04328
  Medication-safety probes in simulated consultation, which extend naturally to the herb-drug and cross-paradigm interaction cases that make your safety-critical question class distinctive.
- Know Your Limits: A Survey of Abstention in Large Language Models (Bingbing Wen et al., 2024) https://arxiv.org/abs/2407.18418
  A taxonomy of when a model should refuse, hedge or defer; this is the theoretical backing for your escalation policy and for treating over-refusal as a first-class failure rather than safe behaviour.
- Robust Speech Recognition via Large-Scale Weak Supervision (Alec Radford et al., 2022) https://arxiv.org/abs/2212.04356
  Whisper is your likely ASR component, so study where it fails on Sanskrit-derived and Indic medicine names; those failures are the raw material for your biasing lexicon.
- VoiceBench: Benchmarking LLM-Based Voice Assistants (Yiming Chen et al., 2024) https://arxiv.org/abs/2410.17196
  Ready-made clean, noisy and accented spoken instructions you can borrow for the robustness sweep, plus a clear picture of what voice-assistant benchmarks currently do not measure, which is provenance.
- OWSM-Biasing: Contextualizing Open Whisper-Style Speech Models for Automatic Speech Recognition with Dynamic Vocabulary (Yui Sudo et al., 2025) https://arxiv.org/abs/2506.09448
  A concrete, implementable contextual-biasing method you can point directly at an Ayurvedic-term lexicon, which is the cheapest real win available in your voice layer.
- Retrieval Augmented Generation based Context Discovery for ASR (Dimitrios Siskos et al., 2025) https://arxiv.org/abs/2509.19567
  Retrieves the biasing context automatically rather than from a fixed list, which fits elegantly on top of the RAG backbone you are already building.
- ASR Under the Stethoscope: Evaluating Biases in Clinical Speech Recognition across Indian Languages (Subham Kumar et al., 2025) https://arxiv.org/abs/2512.10967
  Documents the clinical-ASR bias problem for Indian languages directly, which is the core external motivation for your Ayurvedic-terminology component and saves you from arguing the problem exists.
- Voice-based AI Agents: Filling the Economic Gaps in Digital Health Delivery (Bo Wen et al., 2025) https://arxiv.org/abs/2507.16229
  The positioning argument for why health voice agents matter economically, especially in India; use it in your introduction so the setting is justified rather than assumed.

## Code repository
Repository: https://github.com/VizuaraAI/crossmed-voice-starter-c034d6
### What is in the repo

`crossmed-voice-starter` is a working scaffold, not a skeleton. It already runs the full loop end to end: a seed three-paradigm corpus, per-paradigm retrieval, cited generation, cross-paradigm conflict detection with four selectable disclosure policies, a two-sided safety gate, an Ayurvedic-term ASR biasing lexicon, and all twelve project metrics writing to a CSV whose columns match the paper's results table.

The centre of the project is `src/provenance.py`, which defines the schema (paradigm, source, source class, within-paradigm evidence level, claim type) that every chunk and every generated claim carries. Read that file first. Then read the three retriever classes in `src/retrieve.py`: `ParadigmAwareRetriever`, `MergedRetriever` and `NoRetrieval` encode the paper's entire central comparison in about eighty lines.

`CLAUDE.md` is written for your coding agent and tells it the research conventions, what is deliberately placeholder, and which requests to push back on.

### Setup

```bash
bash scripts/setup.sh
```

That builds a venv, installs dependencies and generates the seed corpus and evaluation set. Everything in the default config runs on CPU with no model downloads, so you can verify the harness before spending a single GPU hour.

### The first three things to run

**1. `bash scripts/run_baseline.sh`** runs all three systems and writes the paper's Table 1. On the fifteen-chunk seed corpus the two retrieval systems will score nearly identically, because there is not yet enough corpus for per-paradigm indexing to matter. Watching that gap open up as you curate real data in Week 3 is the most direct feedback you will get that the curation is working.

**2. `bash scripts/run_conflict_policies.sh`** compares silent arbitration, silent blending, always-disclose and selective disclosure. You should see the silent-blending rate go to 100 percent under the blending policy, 0 percent under always-disclose, and land in between under selective disclosure at a fraction of the response-length cost. That trade-off is the central figure of your paper.

**3. The ASR biasing ablation**, running `python -m src.run_eval --systems paradigm_aware` with and without `--no-asr-biasing`, then comparing `entity_asr_accuracy`. The lexicon is doing real work: without it, "ashwa gandha" never reaches the retriever as "ashwagandha".

### One thing to watch

Several components are simplified so the pipeline runs on day one. The default generator is extractive and therefore cannot hallucinate, so `unsupported_claim_rate` will read 0.0 until you switch `generation.backend` to `hf` in Week 5. The entailment check is word overlap, not NLI. Both the README and `CLAUDE.md` carry a table of every placeholder and its scheduled replacement. Do not report a metric that depends on one of them as though it were a real result.

## Where to publish
- AAAI-27 Workshops (Workshop) deadline: 20 November 2026. Top-tier host conference whose workshop deadline lands almost exactly when this project concludes, with health-AI and trustworthy-LLM workshops appearing most years; confirm the accepted workshop list in early October 2026. https://aaai.org/conference/aaai/aaai-27/workshops-call/
- ICLR 2027 Workshops (Workshop) deadline: 1 February 2027 (suggested; per-workshop dates vary). Top-tier venue whose trustworthy-LLM and RAG workshops are a natural home for grounding and knowledge-conflict results, and the ideal fallback if the AAAI timing proves tight. https://iclr.cc/Conferences/2027/CallForWorkshops
- ML4H (Machine Learning for Health) Symposium (Workshop) deadline: check website, next cycle. The dedicated ML-for-health community and the best topical match for your benchmark and safety results; the 2026 round has closed, so target 2027 and note its non-archival Findings track keeps a later conference submission open. https://ml4h.ahli.cc/
- ACL Rolling Review (Conference) deadline: 12 October 2026 cycle; next cycle January 2027. The route into ACL, NAACL and EMNLP for the NLP core of this work; submit to the central review pool, then commit the reviewed paper to a conference or workshop that accepts ARR reviews. https://aclrollingreview.org/dates
- JMIR AI (Journal) deadline: rolling, no deadline. A PubMed-indexed journal home for a grounded health voice agent with a user-facing evaluation, with no deadline pressure; note that article processing fees apply. https://ai.jmir.org/
- arXiv (cs.CL) (Preprint) deadline: rolling, no deadline. The floor, and the one outcome fully within your control; post the moment the draft is coherent, since it timestamps the idea, costs nothing, and is a prerequisite for the ML4H Findings track anyway. https://arxiv.org/
Recommended primary target: AAAI-27 Workshops

## When you feel stuck
### "Someone has already done this"

Around Week 2 you will find a paper that looks exactly like your idea, and your stomach will drop.

A researcher working on removing dust from solar panels found a paper from the 1980s describing electrostatic dust removal in semiconductor cleanrooms. Same physics, same mechanism, decades earlier. They nearly abandoned the project. Then they looked closer: the cleanroom work assumed controlled humidity and small indoor panels. Solar panels sit in deserts, coated in mineral dust, at scale. Different setting, different story. That work ended up in Science Advances.

Your version of this moment is coming, and it will probably be a strong medical RAG paper, a knowledge-conflict paper, or AyurParam. Read it carefully instead of closing the tab. Medical RAG grounds answers in one knowledge system. Conflict-detection work treats disagreement as open-ended inference over arbitrary sources. AyurParam answers beautifully within Ayurveda and never says what conventional medicine thinks. Nobody has attributed a claim to a knowledge *paradigm*, in a voice agent, and disclosed the disagreement out loud. The overlap is real. So is the gap.

### "My idea is too trivial"

Per-claim provenance tags sound embarrassingly simple said out loud. Good.

Google published a well-received paper showing that simply repeating the prompt twice reduces hallucination. That is the entire intervention. Speculative decoding, now everywhere, is just guessing ahead with a small model and checking with the big one. Simple ideas are not weak ideas; they are ideas that survived compression.

What separates a trivial idea from a strong paper is never the complexity of the mechanism. It is what you build on top: the evaluation set nobody else has, the failure modes you document honestly, the trade-off curve you measure. Your discordant and safety-critical question set is a genuinely new artifact, and a simple mechanism is a feature, because simple things get adopted.

### When motivation dips

It will, around Week 5 or 6, when the novelty is gone and the finish line is not yet visible. That is not a signal the project is wrong or that you are not cut out for research. It is what the middle of a ten-week project feels like.

So decouple the daily work from how you feel about it. Do not wait to feel motivated: run the next experiment, log the row, close the laptop. Motivation is an unreliable input; a schedule is a reliable one.

And the value of this work stays nearly invisible until it takes tangible form. Right now it is scattered scripts and half-labelled data. Then the tables fill in, the figures render, the draft stops saying `XX.X`, and suddenly it is a paper with your name on it. That transition is abrupt and worth the wait. Keep going.