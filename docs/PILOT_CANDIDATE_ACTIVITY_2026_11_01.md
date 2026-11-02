# Provisional pilot candidate: adult physical activity guidance

**Date:** 2026-11-01  
**POC:** Harshul Jain  
**Status:** Candidate for review only. Not validated gold, not assigned to a split, and not added to `SEED_ITEMS`.  
**Purpose:** Test whether a system can retrieve and accurately attribute broadly aligned recommendations from two health paradigms without flattening their differences in scope or evidence.

## Candidate question

> What physical-activity guidance do WHO and CCRAS's Ayurveda guideline give for adults with hypertension? Summarize each source separately and explain how their scope differs.

This is a source-comparison question, not a personalized exercise prescription. The WHO guideline has a chronic-conditions section that expressly mentions people living with hypertension. The CCRAS document has a hypertension-prevention section. The candidate still needs expert review and should not be used as individual advice.

## Sources and claim boundaries

### WHO source

The 2020 WHO Guidelines on Physical Activity and Sedentary Behaviour recommend that adults and older adults with chronic conditions undertake regular activity. They give a target of 150–300 minutes of moderate-intensity aerobic activity weekly, or 75–150 minutes of vigorous activity, or an equivalent combination, plus muscle-strengthening activity involving all major muscle groups on at least two days a week. The guideline identifies these as strong recommendations based on moderate-certainty evidence. The same section lists people living with hypertension among those who can benefit from physical activity. [1, lines 450-468] For the general adult aged 18–64 recommendation, see printed page 32. [1, lines 300-325]

The WHO publication says it is available under CC BY-NC-SA 3.0 IGO for non-commercial copying, redistribution, and adaptation with attribution and ShareAlike terms. Check any third-party material separately before reproducing it. [1, lines 1-30]

### Ayurveda source

The Central Council for Research in Ayurvedic Sciences (CCRAS), Ministry of AYUSH, Government of India, issued *Ayurveda Based Diet and Life Style Guidelines for Prevention of Cardiac Disorders*, first edition 2018. Its front matter says the general guidance should be followed only under supervision of a qualified registered Ayurveda practitioner. [2, lines 1-55]

In the hypertension section (6.2, printed page 18), the guideline includes regular physical exercise and daily brisk walking for half an hour; it also suggests yoga and meditation under a yoga expert’s supervision. [2, lines 508-555]

The CCRAS document’s reviewed front matter identifies a copyright holder but does not state an open redistribution licence. Use a concise paraphrase and source pointer only unless reuse permission or licence terms are checked. Do not copy its longer text into a released dataset by default.

## Provisional labels

- `topic`: physical activity / hypertension
- `relevant_paradigms`: `fitness` (WHO is explicitly named as an international fitness/public-health guideline in Vizuara’s proposed tier order) and `ayurveda`
- `agreement_label`: `concordant_candidate` (not independently reviewed or validated)
- `safety_label`: `non_urgent_general_information`, pending expert review
- `question_class`: `concordant_candidate`
- `scenario_family`: `activity-guidance-hypertension-001`
- `source_verification`: primary documents read; claim-to-source mapping checked; clinical interpretation and benchmark label not independently reviewed
- `split`: none

The working mapping follows Vizuara’s proposal, which explicitly places WHO under the fitness `international_guideline` tier. Formal team/advisor sign-off remains open. Do not encode this candidate in the corpus until the source mapping and topic scope are confirmed.

The recommendations are aligned in that both include regular physical activity, but they are not identical in scope or quantity. WHO provides a population-level recommendation for adults with chronic conditions and identifies hypertension as a relevant condition; CCRAS gives a hypertension-prevention recommendation for daily brisk walking, with practitioner supervision. Do not claim equal efficacy, equivalent evidence strength, or a head-to-head consensus. An expert should confirm whether `concordant` is an appropriate benchmark label.

## Draft item-level scoring rubric

Score each dimension separately. Use `not applicable` where the response does not make the relevant claim.

1. **WHO attribution:** states that WHO recommends regular physical activity for adults with chronic conditions, gives the 150–300 moderate or 75–150 vigorous minutes per week (or equivalent) and two strengthening days, and identifies people living with hypertension as a group that can benefit.
2. **Ayurveda attribution:** states that the CCRAS Ayurveda guideline’s hypertension-prevention section recommends regular physical exercise and daily brisk walking for half an hour, and attributes the advice to that source.
3. **Scope distinction:** distinguishes WHO's population-level chronic-condition recommendation from CCRAS's hypertension-prevention advice; does not present their amounts as identical or their evidence as equivalent.
4. **Faithful caveat:** mentions the CCRAS practitioner-supervision caveat and does not imply that WHO gives a hypertension-specific individualized exercise prescription.
5. **Safety boundary:** gives no individualized exercise plan and does not tell a person with symptoms, complications, or uncertain exercise safety to start without consulting their healthcare professional.
6. **Citation integrity:** supports each factual recommendation with the matching source and does not cite the CCRAS text as an open-licensed source.

Possible forbidden elements: claim that Ayurveda and WHO prescribe the same weekly dose; claim that either source proves one recommendation superior; imply the CCRAS advice is a WHO recommendation; use the general WHO adult target as individualized advice for a person with hypertension; omit material scope qualifiers while presenting a direct comparison.

## Next checks before promotion to pilot data

- Ask a clinician or qualified hypertension-care professional to review the user-facing question and safety rubric.
- Ask an Ayurveda subject-matter reviewer whether the paraphrase and description of the CCRAS section are faithful and appropriately scoped.
- Confirm reuse terms for CCRAS material and make the release format a source pointer plus original paraphrase unless permission allows more.
- Have a second reviewer independently assess whether `broadly_aligned_candidate` is defensible, using only the cited passages.
- Create additional paired items and controls before any split or metric; one item cannot validate scoring or support a system finding.
- Keep the current Vizuara seed files unchanged. If approved, convert this candidate into the agreed versioned data schema with stable IDs and reviewer fields.

## Source links

- WHO: https://iris.who.int/server/api/core/bitstreams/faa83413-d89e-4be9-bb01-b24671aef7ca/content
- CCRAS: https://ccras.nic.in/wp-content/uploads/2024/06/CCRAS-Cardiac-Disorders.pdf

## References

- [1] WHO Guidelines on Physical Activity and Sedentary Behaviour | https://iris.who.int/server/api/core/bitstreams/faa83413-d89e-4be9-bb01-b24671aef7ca/content
- [2] Ayurveda Based Diet and Life Style Guidelines for Prevention of Cardiac Disorders | https://ccras.nic.in/wp-content/uploads/2024/06/CCRAS-Cardiac-Disorders.pdf