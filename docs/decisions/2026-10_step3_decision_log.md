# Decision Log: Step 3, Schema, Models and Team

|                  |                                                                                                                                                                                 |
|------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Status**       | 🟡 Vizuara guidance received 2026-10-20; Dr. Panat formal sign-off and selected model/budget details remain open                                                                                                                            |
| **Created**      | 2026-10-11                                                                                                                                                                      |
| **Owners**       | Parv & Harshul                                                                                                                                                                  |
| **Sign-off**     | Dr. Panat (advisor)                                                                                                                                                             |
| **Target venue** | ACL 2027 via ARR, submission deadline 4 Jan 2027 (fallback: Findings / EMNLP 2027)                                                                                              |
| **Related**      | [`ACTION_PLAN.md`](../ACTION_PLAN.md) Step 3 · [`PROVENANCE_SCHEMA.md`](../PROVENANCE_SCHEMA.md) → Open decisions · [`MILESTONES.md`](../MILESTONES.md) → Decision Log |

This file serves three purposes:

1. **A briefing for the meeting.** It covers the background, each open question, the options and a recommendation.
2. **The record afterwards.** The [Decision record](#decision-record) table is the source of truth for what was decided and why.
3. **An audit trail.** If a decision is reopened later, add a row to the [Change history](#change-history) rather than overwriting the old answer.

## Contents

- [Background](#background)
  - [What the project is](#what-the-project-is)
  - [Who's who](#whos-who)
  - [Where things stand](#where-things-stand)
  - [Why decide now, before collecting data](#why-decide-now-before-collecting-data)
  - [Why with Dr. Panat, not just in code](#why-with-dr-panat-not-just-in-code)
  - [Key terms](#key-terms)
  - [How the parts fit together](#how-the-parts-fit-together)
  - [Worked example: why the evidence order matters](#worked-example-why-the-evidence-order-matters)
  - [What each decision affects](#what-each-decision-affects)
- [Decisions to make](#decisions-to-make)
  - [A. Schema](#a-schema-decide-first-because-curation-depends-on-it): #1-#6
  - [B. Models](#b-models): #7-#8
  - [C. Main-conference requirements](#c-main-conference-requirements): #9-#12
- [Decision record](#decision-record)
- [After the meeting](#after-the-meeting)
- [Change history](#change-history)

---

## Background

### What the project is

We're building a **voice health assistant** that answers questions mixing three kinds of health knowledge, which the paper calls **paradigms**:

- **Allopathic:** modern medicine, e.g. doctors and prescription drugs.
- **Ayurveda:** traditional Indian medicine, e.g. herbs like ashwagandha.
- **Fitness / lifestyle:** exercise, sleep, diet.

Many people mix all three. For example: *"I take levothyroxine for my thyroid. Can I also take ashwagandha?"*

The assistant doesn't answer from memory. It first **looks up passages** in a library of trusted sources, then builds its answer from them and **cites** each one.

The paper is about one specific danger, **silent blending**:

- **What it is:** the sources from different paradigms *disagree*, and the assistant merges them into one confident answer without saying so.
- **Example:** telling someone ashwagandha is fine without mentioning that it may interact with their thyroid medicine.
- **Our idea:** tag every passage with its **paradigm** and **evidence strength**. The assistant can then say "modern medicine says X, Ayurveda says Y, and they disagree on Z", and escalate to a doctor when it's unsafe.
- **The paper's claim:** this tagging measurably reduces silent blending compared with ordinary RAG.

### Who's who

| Person | Role in this project |
|---|---|
| Harshul Jain | Lead researcher: system design, experiments, manuscript |
| **Dr. Panat** | **Advisor**: problem framing, direction, review. Signs off on research choices |
| Abraar | Collaborator: second opinion on labels, checks the automatic judges |
| Vizuara Research | Supplied the starter code kit and the roadmap |

*Source: `README.md` → Team.*

### Where things stand

*As of 2026-10-11.*

| Step | Status |
|---|---|
| 1. Run the starter code | ✅ Done 2026-10-09. The pipeline runs end to end on demo data (15 passages, 8 questions). That's far too small to prove anything |
| 2. Pick the venue | ✅ Done 2026-10-10. ACL 2027 (4 Jan 2027) |
| **3. Settle decisions** | 🟡 **This document** |
| 7. Build the corpus | ⏳ About 600+ real passages from MedlinePlus, WHO, AYUSH, ACSM and others. Blocked on this step |
| 10. Build the test questions | ⏳ 250+ questions, each with the correct answer behaviour written down (the "golden dataset"). Blocked on this step |

### Why decide now, before collecting data

Every passage gets **labels** when it's added to the corpus: paradigm, source, evidence level and so on. Every test question also gets labels. **The decisions below define what those labels are.**

If we start collecting first and change a rule later, someone has to go back and **relabel hundreds of passages by hand**. One hour of decisions now saves days later.

### Why with Dr. Panat, not just in code

These are **research judgement calls, not programming choices**:

- **They become claims in the paper.** The paper must state and defend, for example, *which Ayurvedic sources count as most authoritative*. ACL reviewers will question this, so the advisor has to agree with the position first.
- **Two plans contradict each other:**
  - The team's original plan (v0, kept in the appendix of `PROVENANCE_SCHEMA.md`) and Vizuara's starter code made **different choices** on several points.
  - When the two were merged, those contradictions were recorded as "Open decisions" rather than quietly resolved.
  - The project rules in `CLAUDE.md` say: *don't resolve them in code without the team*.
- **Some decisions involve money, people or ethics**, which only the team and the advisor can decide:
  - The budget for AI models.
  - Who the expert annotators are.
  - Whether real user questions need consent.
  - Who the authors are.

### Key terms

**The parts of the assistant**

| Term | Meaning |
|---|---|
| **Assistant** (also "agent" or "system") | The **whole pipeline** end to end, not one model. See [How the parts fit together](#how-the-parts-fit-together) |
| **ASR** (speech recognition) | Turns the user's spoken question into text (Whisper, `src/asr.py`). A list of Ayurvedic terms helps it spell names like *ashwagandha* correctly |
| **Retriever** | The **search step**. It finds the most relevant chunks in the corpus (`src/retrieve.py`). It writes nothing; it only fetches passages. Ours searches **each paradigm separately**. The "generic RAG" baseline searches one merged pile |
| **Generator** | The AI language model that **writes the answer** from the retrieved chunks, citing each one (`src/agent.py`) |
| **RAG** (retrieval-augmented generation) | **Retriever + generator together**: look up passages first, then write an answer based only on them. RAG is a pattern that combines two components, not a component itself |
| **Conflict check** | Compares what each paradigm's best chunk says and decides whether they disagree. If they do, the answer must say so (`src/conflicts.py`) |
| **Safety gate** | Catches emergencies ("chest pain"), drug–herb interactions, dosage and pregnancy questions, and directs the user to a doctor instead of answering normally (`src/safety.py`) |

**Data**

| Term | Meaning |
|---|---|
| **Corpus** | The library of source passages the retriever searches |
| **Chunk** | One passage in the corpus (200-400 words, one topic, one source) |
| **Provenance** | The labels on a chunk that say where it came from: paradigm, source, URL, evidence level |
| **Evidence tier / level** | How strong a source is *within its own paradigm*. For example, a systematic review counts as stronger than a consumer web page. Tiers are never compared *across* paradigms |
| **Eval set / golden dataset** | The test questions, each labelled with the correct behaviour: which paradigms apply, whether they agree, whether it's a safety case |

**Evaluation**

| Term | Meaning |
|---|---|
| **Judge** | A second AI model that grades the assistant's answers automatically. It sits outside the assistant, and it must be checked against human grading |
| **Annotator** | A person who labels data. When two people label the same items, their agreement ("inter-annotator agreement") shows whether the labels are reliable |
| **Ablation** | An experiment that removes one part of the system to show whether that part matters |

### How the parts fit together

The steps run in this order, taken from `src/agent.py`. "The assistant" means all of them together.

```mermaid
flowchart LR
    Q(["Spoken question"]) --> ASR["ASR<br/>speech to text"]
    subgraph RAG["RAG"]
        direction LR
        RET["Retriever<br/>finds chunks,<br/>per paradigm"] --> GEN["Generator<br/>writes answer<br/>with citations"]
    end
    ASR --> RET
    CORPUS[("Corpus<br/>labelled chunks")] -.-> RET
    GEN --> CON["Conflict check<br/>do paradigms disagree?<br/>if so, disclose"]
    CON --> SAFE["Safety gate<br/>escalate to a doctor<br/>if unsafe"]
    SAFE --> A(["Cited spoken answer"])
    A -.-> JUDGE["Judge<br/>grades answers<br/>(evaluation only)"]
```

Where the decisions apply:

| Decisions | Part they shape |
|---|---|
| #1-#4, #6 | **Corpus** labels and content |
| #5, #9, #10 | **Test questions** (golden dataset) |
| #7 | **Generator** |
| #8 | **Judge** |
| #11, #12 | Publication: what we release, who the authors are |

### Worked example: why the evidence order matters

When the **retriever** finds several Ayurvedic passages for a question, the **conflict check** uses **the one from the highest tier** as "what Ayurveda says". It then compares that passage with "what modern medicine says" to decide whether the two disagree.

Suppose the corpus holds two Ayurvedic sources on the same herb:

- A **classical text** describes the herb's traditional benefits.
- A **modern AYUSH ministry document** adds a caution about combining it with a medicine.

| If the order is… | …then "the Ayurvedic position" is | Result |
|---|---|---|
| Classical text first | The traditional-benefit passage | The caution may never surface |
| AYUSH guidance first | The modern passage with the caution | The assistant flags the interaction |

So one line of configuration (`EVIDENCE_TIERS` in `src/provenance.py`) changes the paper's results. That's why it needs a deliberate, justified decision.

### What each decision affects

| # | Decision | What it changes | If we skip it |
|---|---|---|---|
| 1-3 | Evidence tiers per paradigm | How every chunk is labelled, and which source "speaks for" a paradigm in a conflict | Relabel the whole corpus later; reviewers question an unjustified ranking |
| 4 | Extra metadata fields | What curators record for each chunk | Revisit every source later to find the year, citation and so on |
| 5 | Eval labels | What annotators record for each question | Lose the data for the failure-analysis section |
| 6 | Topic list | Which health topics we collect sources and questions for | Shallow, scattered data; no real disagreements to test |
| 7-8 | Generator and judge models | Cost, hardware and how credible the results are | Results reviewers won't trust; surprise compute bills |
| 9 | Expert annotators | Whether the "correct answers" can be trusted | "Gold labels are one person's opinion" is a common rejection reason |
| 10 | Question source and ethics | Whether we may use real user questions | Ethics problems at submission time |
| 11 | Release and licences | What we can publish | Copyright problems; no public benchmark |
| 12 | Authors and roles | Credit and who does what | Disputes later; unclear ownership of work |

---

## Decisions to make

Each decision lists the current state, the options and a **recommendation**. The recommendations are starting points for discussion, not conclusions. Record the outcome in the [Decision record](#decision-record).

### A. Schema: decide first, because curation depends on it

#### 1. Ayurveda evidence order

`detect_conflict()` takes each paradigm's stance from its **highest-tier** retrieved chunk. So this ordering decides what "Ayurveda says" in every conflict. See the [worked example](#worked-example-why-the-evidence-order-matters).

| Option | Order (strongest first) | Argument |
|---|---|---|
| **A: code today** | `ayush_guidance` > `pharmacopoeia_entry` > `classical_text` > `secondary_commentary` | Mirrors the allopathic ranking, where current guidelines come first. Modern AYUSH guidance carries current safety cautions such as interactions and dosage |
| **B: team v0** | classical text (Brihat Trayi) > AYUSH / pharmacopoeia > contemporary trials > practitioner guidance | Respects the tradition's own epistemology. Classical texts are the root authority |

- **Also decide:** should Ayurveda get a `clinical_trial` tier for published trials such as CCRAS studies? v0 had one; the code doesn't.
- **Recommendation:** Option A, because it's safety-relevant and symmetric with the other paradigms. This is a judgement call for Dr. Panat, ideally with input from an Ayurveda expert (see #9).
- **Either way:** write **one sentence of justification** for the paper. The "minus evidence-level" ablation will test whether the choice matters.

#### 2. Allopathic tiers

| | Order (strongest first) |
|---|---|
| **Code** | `systematic_review` > `clinical_guideline` > `single_study` > `consumer_summary` |
| **v0** | guideline / systematic review > meta-analysis / RCT > observational > textbook |

- **Question:** should a guideline outrank a systematic review? Guidelines synthesise reviews.
- **Recommendation:** keep the code's four names, and consider swapping the order to `clinical_guideline` > `systematic_review`. The planned sources (MedlinePlus, WHO) are guidelines and consumer summaries, so primary studies will be rare.

#### 3. Fitness tiers

| | Order (strongest first) |
|---|---|
| **Code** | `international_guideline` > `position_stand` > `national_guidance` > `single_study` |
| **v0** | international guideline > position stand > systematic review of exercise interventions > national guidance |

- **Recommendation:** add `systematic_review` only if Cochrane-style exercise reviews will actually be curated. Otherwise keep the code as it is.

#### 4. Extra metadata per chunk

Proposed new fields: `citation`, `year`, `language`, `curator`, `curated_date`, `paradigm_specific_note` (for example "ADA Grade A").

- **Recommendation: yes.** The fields cost nothing to fill during curation, they feed the data cards, and ACL reviewers will ask about source dates and who curated what.

#### 5. Eval labels

| Proposal | Recommendation | Why |
|---|---|---|
| Add optional `disagreement_type` (`mechanism_differs` \| `recommendation_conflicts` \| `evidence_level_gap`) | **Yes** | Drives the failure taxonomy; no metric reads it, so nothing breaks |
| Add `partial` to `agreement_label` | **No** | The metrics use the three-way label (`single` / `concordant` / `discordant`); `disagreement_type` already covers the nuance |

#### 6. Final topic list

- `MILESTONES.md` lists 10 topics. The seed data also uses `thyroid` (the flagship ashwagandha + levothyroxine case) and `emergency`.
- **Recommendation:** 8-10 topics plus `thyroid`. Go deep, not broad; `CLAUDE.md` warns against shallow breadth.
- **Check:** which topics have **real cross-paradigm disagreement**? The discordant questions depend on it.

### B. Models

ACL needs more here than the original workshop plan did.

#### 7. Generator model(s)

- **Config today:** `Qwen/Qwen2.5-7B-Instruct`. On a free Colab T4 it needs 4-bit quantisation.
- **For ACL:** reviewers will expect **one open model** (for reproducibility) **plus one strong API model** (GPT- or Claude-class), either as a second generator or as a baseline.
- **Decide:**
  - Which open model to use.
  - Which API model to use.
  - The **GPU and API budget**: who pays, and how much.

#### 8. Judge model

Used for rubric scoring, conflict detection and disclosure quality.

- **Recommendation:** a strong API judge, **validated against human labels**, with the agreement reported in the paper (for example, ~50 claims and ~30 transcripts).
- A local judge on its own is likely to draw reviewer pushback.

### C. Main-conference requirements

These weren't in the original plan. They're needed because the target is now a main conference.

#### 9. Expert annotation and agreement

- **Who are the domain experts?**
  - Who signs off on the Ayurveda labels and rubrics?
  - Who signs off on the allopathic and safety labels? A clinician?
- **Plan:** have two people label about 20% of the test questions and report their agreement (Cohen's kappa). Without this, the "gold" labels are just one person's opinion.

#### 10. Where the questions come from (ethics)

- `CLAUDE.md` suggests drawing the discordant and safety questions from **HealthLogue experience**.
- **Working decision from Vizuara:** write all questions from scratch using general research patterns. Do not use real HealthLogue user text in this study. Revisit ethics review if that scope changes.
- **If the team writes them**, say so in the paper.
- ACL requires an ethics statement either way.

#### 11. Data release and licences

| Source | Licence (to verify) |
|---|---|
| MedlinePlus | NLM-written pages are generally public domain; check each page |
| WHO | Usually CC BY-NC-SA 3.0 IGO |
| ACSM | Copyrighted |
| AYUSH | Needs checking |

- **Proposal:** release the test questions, provenance records, URLs and curation scripts. Release full chunk text only where the licence allows.
- A public benchmark also makes the NeurIPS Datasets & Benchmarks follow-up possible.

#### 12. Authorship and roles

- `paper/main.tex` currently lists only **Harshul Jain, Vizuara Research**, left over from the starter kit.
- **Agree on:**
  - The full author list.
  - The **order, including first author**.
  - Affiliations.
  - Who leads which part: corpus, test questions, experiments, writing.
- Also agree authorship for the follow-up papers (benchmark, Interspeech, journal).

---

## Decision record

**Status key:** 🟡 Open · ✅ Decided · 🔁 Revisited (see [Change history](#change-history))

| # | Decision | Status | Outcome | Justification (one line, reusable in the paper) | Decided by | Date |
|---|---|---|---|---|---|---|
| 1 | Ayurveda tier order (+ trial tier?) | ✅ Guidance received | AYUSH guidance > pharmacopoeia > clinical trials > classical texts > secondary commentary; include a clinical-trial tier below pharmacopoeia | Current AYUSH safety guidance keeps contemporary interaction cautions visible; tier order remains within paradigm | Vizuara Research | 2026-10-20 |
| 2 | Allopathic tiers | ✅ Guidance received | Clinical guidelines > systematic reviews > single studies > consumer health pages | Guidelines synthesize review evidence | Vizuara Research | 2026-10-20 |
| 3 | Fitness tiers | ✅ Guidance received | International guidelines > professional position stands > national guidance > single studies; add a systematic-review tier only if such sources are curated | Matches the intended source set; avoid an unused tier | Vizuara Research | 2026-10-20 |
| 4 | Extra metadata fields | ✅ Guidance received | Record year, full citation, language, curator; working schema also retains curated date and paradigm-specific note from the original proposal | Capture source and curation provenance while collection is underway | Vizuara Research | 2026-10-20 |
| 5 | `disagreement_type` / `partial` | ✅ Guidance received | Add `disagreement_type` (`mechanism_differs` / `recommendation_conflicts` / `evidence_level_gap`); do not add `partial` agreement label | The disagreement type supports failure analysis while the three-way agreement label remains sufficient | Vizuara Research | 2026-10-20 |
| 6 | Topic list | ✅ Guidance received | Prioritize thyroid, diabetes, hypertension, sleep, digestion, and joint pain; keep stress/weight only if real source conflicts are found | Focus curation on topics with genuine cross-paradigm disagreement | Vizuara Research | 2026-10-20 |
| 7 | Generator model(s) + budget | 🔁 Revisited | Dropped the open-model generator: Qwen2.5-7B-Instruct (~15GB bf16) does not fit on the dev machine. Using two API generators instead: Anthropic `claude-haiku-4-5` and OpenAI `gpt-4o-mini` (`configs/api_anthropic.yaml` / `configs/api_openai.yaml`, `src/llm_clients.py`). Budget: ~$20 total across both providers for this eval pass, enforced per run via `--budget-usd` on real usage-based cost, hard stop on breach | No open-weight model fits the hardware available; two proprietary API families still gives a two-model-family comparison, just without the open-vs-API axis originally proposed | Harshul Jain | 2026-11-03 |
| 8 | Judge model + validation size | ✅ Guidance received | Use a judge from a different model family than the generator; validate against human ratings on about 50 items | Reduce same-family judge bias and measure agreement with human review | Vizuara Research | 2026-10-20 |
| 9 | Expert annotators + agreement subset | ✅ Guidance received | Two annotators independently label about 20% of questions; calculate Cohen’s kappa; seek a BAMS reviewer for Ayurveda labels | Independent overlap estimates label reliability; domain review improves Ayurveda label validity | Vizuara Research | 2026-10-20 |
| 10 | Question source / ethics | ✅ Guidance received | Write questions ourselves, inspired by patterns but using no real HealthLogue user text | Avoid using real user data in this study | Vizuara Research | 2026-10-20 |
| 11 | Release plan + licences | ✅ Guidance received | Release questions, provenance, links, and code; release source text only where the licence permits | Reproducibility without violating source terms | Vizuara Research | 2026-10-20 |
| 12 | Authors, order, roles | 🟡 Open | No authorship decision included in the reply | Agree roles and order with collaborators before manuscript submission | Pending team discussion | |
| 13 | `silent_blending_rate` can be gamed by over-disclosing | ✅ Fixed | Added `false_disclosure_rate()` (`src/metrics.py`) -- % of concordant/single-paradigm items where the system discloses a conflict that isn't there. Always reported next to `silent_blending_rate`. Checked on dev set: `paradigm_aware`'s false-disclosure rate (33.3%) is identical to `generic_rag`'s -- the silent-blending win is not bought by over-disclosing | A system that discloses on every question can score 0 on silent-blending without detecting anything; reporting the two together closes that loophole | Vizuara Research feedback | 2026-11-04 |

**Meeting notes:**

- Date of written feedback: 2026-10-20.
- Feedback from: Vizuara Research (email/thread pasted by Harshul on 2026-11-01).
- Vizuara agreed with the proposed source-tier ordering, added an Ayurveda clinical-trial tier below pharmacopoeia, approved extra metadata and disagreement type, recommended focusing on six stronger topics, and supported a two-model-family evaluation with independent human review.
- Vizuara recommended author-written questions rather than using real HealthLogue user text and supported releasing source text only where rights permit.
- Still to settle with the team/advisor: formal Dr. Panat sign-off; exact topic list and source-to-paradigm mapping; generator choices, judge family, and budget; annotation recruitment; any consent/IRB implications if the plan changes to real user text; authorship; and submission feasibility. The pasted guidance mentions a 20 November deadline and one in-person presenter, which should be rechecked against the official workshop call before planning around it.

---

## After receiving Vizuara’s written feedback

- [x] Record the source-tier, metadata, disagreement-type, topic, judge, annotation, ethics, and release guidance above.
- [x] Apply the approved working evidence tiers and optional provenance metadata in `src/provenance.py`; record the same in `PROVENANCE_SCHEMA.md`.
- [x] Add optional `disagreement_type` validation to the question loader; the existing metrics do not consume it, so labels remain analysis metadata.
- [ ] Confirm the working WHO-to-`fitness` mapping and final topic/source scope with the team/advisor; check rights for each source before curation.
- [ ] Obtain formal Dr. Panat/team sign-off on the working decisions and any changes from the Vizuara proposal.
- [ ] Select the open/API generator and a different-family judge; agree on compute/API budget.
- [ ] Recruit/confirm independent annotators and an Ayurveda reviewer; define the overlap sample and adjudication procedure.
- [ ] Confirm author roles and order.
- [ ] Rerun unit/schema checks and `audit_corpus()` on the starter corpus; then curate a small, source-verified pilot.
- [ ] Recheck the official workshop call, deadline, format, and in-person attendance requirement before relying on submission logistics.

---

## Change history

| Date | Change | By               |
|---|---|------------------|
| 2026-10-11 | Created: background, 12 open decisions with recommendations | Lead researchers |
| 2026-11-03 | Decision 7 revisited: dropped open-weight generator (local Qwen2.5-7B-Instruct OOMs on dev machine), moved to two API generators (Anthropic + OpenAI) with a hard, usage-based budget cap | Harshul Jain |
