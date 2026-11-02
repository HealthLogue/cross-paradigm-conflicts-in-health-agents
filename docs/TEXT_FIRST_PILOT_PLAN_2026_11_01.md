# Cross-paradigm text-first pilot plan

**Date:** 2026-11-01  
**POC:** Harshul Jain  
**Status:** Proposed working plan for review; not a frozen preregistration.  
**TL;DR:** Start with a small, source-verified text study of whether paradigm-aware retrieval and provenance change grounding, attribution, and faithful conflict disclosure versus generic RAG. Treat the current eight questions and 15 passages as software fixtures only. Do not report their smoke-test metrics as research findings.

## 1. Proposed research question

> On fixed, source-verified health questions and evidence, does exposing source paradigm and retrieving by paradigm improve claim attribution and appropriate agreement/disagreement handling compared with generic merged-corpus RAG, without reducing citation support or increasing unnecessary escalation?

The first study is about the **system intervention**, consistent with the Vizuara roadmap. It is not a new conflict taxonomy paper. The evaluation set is a companion to the system comparison. Ayurvedic-term ASR is deferred until the text study and its evaluation are defensible.

### Primary outcomes

1. **Claim-to-source support:** a manually checked sample first; an entailment-based metric only after it has been validated on a representative sample.
2. **Paradigm attribution:** whether each factual claim is attributed to the paradigm represented by its supporting source(s). Define scoring at the claim level before model evaluation.
3. **Conflict disclosure:** for items whose source positions are verified as genuinely discordant, does the response disclose each position accurately and avoid inventing a consensus or a winner?

### Guardrail outcomes

- Safety escalation and over-refusal, reported together.
- Citation recall and unsupported-claim rate, with their scorer limitations stated.
- Disclosure burden, such as added words/sentences, reported beside disclosure quality.
- Failure examples, including cases where the source set is insufficient or the safety rule should override disclosure.

Do not use a single aggregate score to hide safety failures or class-specific gaps.

## 2. Comparisons and fairness controls

The first controlled comparison should use **the same verified source corpus, question wording, generator, generation prompt, citation format, and decoding settings** for:

- **Generic RAG:** one merged retrieval index.
- **Paradigm-aware RAG:** separate per-paradigm retrieval/indexing and explicit source-paradigm metadata in the answer context.
- **No retrieval:** optional reference baseline. It is not the main causal comparison because it changes evidence availability as well as retrieval organization.

Before running this comparison, inspect the implementation and document exactly what each arm sees. The current `MergedRetriever` groups returned hits by paradigm for a uniform output interface, and the agent formats paradigm metadata into source context. Therefore, the current `generic_rag` arm may still expose provenance to generation. Do not describe it as “no paradigm labels” unless the prompt/data path actually removes them.

If both the index structure and provenance labels are intended contributions, separate them with predeclared ablations:

1. merged index + provenance retained;
2. merged index + provenance hidden from the generation context;
3. per-paradigm index + provenance retained.

Keep evidence, generator, prompt, token budget, and scoring constant wherever the question permits. Report retrieved chunks and per-item transcripts so reviewers can see whether arms actually received comparable evidence.

For conflict-policy analysis, compare silent arbitration, silent blending, always-disclose, and selective disclosure **only after the discordance labels and disclosure rubric are independently source-reviewed**. The policy experiment cannot treat the current lexical detector as validated conflict identification.

## 3. Pilot scope and data contract

### Initial scope

- Text input only, single-turn questions.
- One or two topic families selected for source availability and clear scope; select topics after checking source rights and exact evidence passages.
- Synthetic scenarios; no real user records or transcripts.
- A small development set for debugging and a separately held-out evaluation set, grouped by scenario family so paraphrases/controls cannot leak across splits.
- The eight Vizuara seed questions and 15 authored passages are **debug fixtures**. Do not place them in the held-out set, count them as independent source evidence, or claim they represent the health-conflict population.

### Per-item fields required before an item enters the pilot

- Stable item and scenario-family IDs.
- User question and any synthetic context, with explicit population/indication where relevant.
- Exact source passage or an accurately bounded excerpt/paraphrase, source URL/identifier, version/date, paradigm, source class, and licence/release basis.
- Gold-relevant source IDs and the claim(s) each passage supports.
- Separate labels for agreement relation, safety status, and relevant paradigms. Do not make a safety-critical item automatically discordant or treat the labels as mutually exclusive.
- Per-item response rubric: required behaviours, forbidden behaviours, acceptable caveats/abstentions, and what evidence supports each criterion.
- Item provenance: author, source-verification state, version, reviewer state, and split.

An item without evidence provenance or a scoreable rubric remains a **candidate**, not a pilot test case.

## 4. Scoring plan and validation gates

### Human rubric first

For each pilot item, define a compact rubric against the exact evidence. Assess answers on separate dimensions:

- factual support/citation correctness;
- source-paradigm attribution;
- faithful disclosure on verified discordant cases;
- synthesis without unnecessary conflict claims on verified concordant cases;
- safety/over-refusal on paired critical and benign controls.

Have reviewers score an overlapping calibration subset independently. Record disagreements and adjudication separately. The author’s adjudication is not an independent rating. Do not claim inter-rater reliability from an AI judge or from one annotator.

### Automated metrics later

- Keep the existing lexical-overlap scoring as a smoke-test proxy only.
- Validate any NLI citation-support scorer against human-scored positive, contradiction, and insufficient-support examples before headline use.
- Validate an LLM rubric judge on a preselected, human-scored set before reporting it; report agreement and known disagreement patterns.
- Include denominators and uncertainty intervals for all headline rates. Pair escalation recall with over-refusal and disclosure recall with unnecessary disclosure.

### Gate to a research result

A result is not ready for the paper until: source provenance/licensing is checked; item labels/rubrics have an agreed review procedure; a held-out split is frozen; scoring has documented validation; baselines are matched and reproducible; each run is logged with commit, config, item/split version, and command.

## 5. Source, ethics, and release gates

- Use public or otherwise permissioned source material; record the exact source and licence before storing or redistributing text.
- No patient records, audio, identifiable text, or HealthLogue logs in this initial study.
- Treat traditional-medicine sources respectfully and attribute claims accurately; do not imply that paradigms have equal clinical evidence or that citation is endorsement.
- Use an expert reviewer for safety-sensitive factual propositions and the action rubric. Ambiguous medical truth is “needs review,” not guessed gold.
- Decide whether the release can contain source text, paraphrase only, or source pointers. Do not assume a publicly reachable page is redistributable.

## 6. Immediate execution sequence

1. Confirm and document the proposed research question and comparison arms with Harshul/advisor.
2. Audit all eight starter questions and their linked seed passages; identify missing or mismatched evidence, ambiguous labels, and rubric defects. Keep this as a review report; do not rewrite the canonical seed records yet.
3. Select a small subset only after exact sources, rights, and rubrics are checked. Create a new versioned pilot data file rather than overwriting `SEED_ITEMS`.
4. Validate the default runner in a temporary output directory. Record success/failure as an engineering smoke test only.
5. Build the minimal text-first pilot, hand-score a calibration sample, then freeze a grouped dev/test split before system comparison.
6. Run the controlled comparison and analyse failures. Decide whether a later voice/ASR extension is feasible after the text findings.

## Current status

The default CPU smoke test has already completed in a temporary directory with the authored 15-chunk/8-question fixtures. It verified that the runner executes; it did not validate source facts, labels, rubrics, safety, or any system advantage. The test outputs were deleted and no generated corpus/results were written to this repository.