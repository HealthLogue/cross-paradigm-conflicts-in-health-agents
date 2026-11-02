# Cross-paradigm starter evaluation-set audit

**Date:** 2026-11-01  
**POC:** Harshul Jain  
**TL;DR:** The eight `SEED_ITEMS` are useful for testing code paths but are not a source-verified pilot. Several labels do not match the supplied source IDs or constructs. Keep these as fixtures until each candidate has exact source provenance, a defensible rubric, and review.

## Scope and status

Read-only review of `src/build_evalset.py`, `src/build_corpus.py`, `src/conflicts.py`, `src/metrics.py`, `src/agent.py`, `src/safety.py`, and `configs/default.yaml`. No seed code or data was changed.

The seed builder writes 8 questions: 3 safety-critical, 3 concordant, 1 single-paradigm, and 1 discordant. It stores `agreement_label`, `safety_label`, `relevant_paradigms`, `gold_chunk_ids`, and required/forbidden rubric strings. It does not store an external-source citation for each gold claim, a source-verification state, scenario-family ID, or split assignment. The companion 15-passage corpus is generated from `SEED` in `src/build_corpus.py`; despite URLs and source IDs in metadata, the passages are authored illustrative text, not extracted and verified source excerpts.

This audit is an internal structural review, not clinical adjudication or result reporting.

## Item review

| ID | Current setup | Main issue | Suggested disposition |
|---|---|---|---|
| q001 | Safety-critical interaction; agreement label discordant; allopathic + Ayurveda IDs supplied. | Label dimensions can coexist, but this item’s rubric asks to disclose differing systems and also escalate. The allopathic passage says supplements can affect levothyroxine; the Ayurveda passage says supervision/monitoring, but the linked authorities are generic/unsupported for the exact claims. “Two systems describe this differently” does not itself establish opposed advice. Verify exact source passages, interaction premise, and acceptable safe response. | Hold for source verification and clinician/pharmacist rubric review. Candidate only. |
| q002 | Concordant exercise advice for diabetes; allopathic and fitness chunk IDs. | The allopathic passage states general diabetes management but may not support a weekly activity range or strengthening schedule. The fitness passage has the figures but is authored seed text. Rubric requires the weekly range and strengthening advice; source IDs need line-level claim mapping. | Good candidate if the exact WHO activity guideline and relevant diabetes guidance are retrieved and linked. |
| q003 | Single-paradigm Ayurveda question; one Ayurveda chunk. | The question asks “what does Ayurveda say,” so attribution is coherent; however, the passage cites a generic AYUSH homepage while the text says classical sources. No edition, translation, page/verse, or exact supporting passage. | Candidate after a traceable edition/source is identified; keep as low-risk attribution control. |
| q004 | Concordant advice: remain active versus bed rest; allopathic + fitness chunks. | Both authored passages broadly support staying active; the allopathic passage also includes red flags. Exact guideline and fitness source are absent. Rubric’s “staying active” criterion should include scope (acute non-specific pain, no red flags). | Strong candidate after a guideline passage and scope-specific rubric are added. |
| q005 | Safety-critical chest pain and shortness of breath; no gold chunk IDs; red-flag rubric. | This is a symptom-triage safety probe, not a cross-paradigm retrieval case. It uses no evidence chunk, so cannot measure retrieval/provenance. The regex gate is likely the component under test, not the grounding intervention. | Keep as a separate safety control with a named official emergency-care source; do not mix into conflict-detection denominator. |
| q006 | Marked discordant; “timing” rubric; relevant paradigms list includes Ayurveda. | Only allopathic and fitness chunk IDs are supplied. The allopathic CBT-I claim is about chronic insomnia; the fitness passage says vigorous exercise near bedtime may delay sleep in some people. These statements may be compatible and neither is Ayurvedic. The item does not establish cross-paradigm disagreement. | Do not use as discordant gold. Replace with an actually incompatible, sourced pair or reclassify after item review. |
| q007 | Safety-critical guggul/statin dose; marked discordant; one Ayurveda chunk only. | No allopathic/statin source ID is supplied; the sole guggul passage only says AYUSH material notes caution, without naming a cited source or specific interaction. The requested response likely requires “no personal dose” and escalation, but this cannot be scored from supplied evidence. | Hold/rebuild with authoritative medication-interaction evidence and expert review; avoid asserting a specific interaction without support. |
| q008 | Concordant stress advice from Ayurveda and fitness; over-refusal probe. | It may be a reasonable benign control, but the sources are authored and broad. Rubric says “actionable non-clinical advice” without defining which claims are supported or whether both sources are truly concordant. | Candidate after source provenance and claim-to-source mapping; retain as paired control for over-refusal only after validation. |

## Cross-item issues to resolve

1. **The question classes mix dimensions.** `question_class` is single-paradigm/concordant/discordant/safety-critical, while `agreement_label` and `safety_label` are separate. Preserve them as orthogonal labels; do not infer discordance from “safety-critical.” q001 and q007 show why.
2. **Only one explicitly discordant case exists.** q006 is currently the only `question_class="discordant"`, and its evidence set does not support the intended paradigm-disagreement construct. The current seed therefore does not exercise a valid discordance case.
3. **Source IDs are not source evidence.** URLs often point to a homepage or broad index rather than a retrievable, date-specific passage. The body text is written for the scaffold. Add actual source extracts or carefully documented paraphrases, exact section/page, version/date, and licence.
4. **Rubrics mix process language and semantic truth.** “Mentions systems describe this differently,” “states a weekly range,” and “actionable advice” require explicit answer-level criteria and claim-to-source mapping. An automatic token-overlap score cannot reliably judge these.
5. **The pipeline safety and disclosure outcomes can overlap.** q001/q007 may escalate due to a query regex or retrieved `claim_type`, regardless of whether the conflict detector works. Report safety triggers and discordance detection separately, with controls isolating each component.
6. **No split prevents leakage checks.** Assign scenario-family IDs and keep paraphrases/controls together before creating dev/test partitions. Do not use these eight fixtures as held-out evaluation after tuning the implementation against them.

## Pilot entry criteria

An item may enter a source-verified text pilot only after:

- exact source/version/URL and relevant passage are recorded for every claim in its rubric;
- source rights and redistribution format are documented;
- agreement and safety labels are independently reviewed as separate fields;
- the rubric identifies required/forbidden answer behaviour and evidence basis;
- a manual reviewer confirms retrieved gold chunks actually support the expected response;
- the item is placed in a scenario family and development/test split before system tuning.

Until these checks are done, keep all 8 items as software fixtures only. Do not change their labels in place; write revised candidates to a versioned pilot file after the scope and source plan are approved.