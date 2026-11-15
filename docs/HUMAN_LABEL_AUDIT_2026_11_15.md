# Human label audit: retrieval coverage and judge bias (sheet_harshul, 50/50)

**Date:** 2026-11-15
**POC:** Harshul Jain (sole annotator; see limitation below)
**TL;DR:** Of the 30 items in this sample that the eval set pre-labels `discordant`, only 5 showed a real cross-paradigm disagreement once the actually-retrieved text was read. The rest were either genuinely concordant or (more often) retrieval surfaced off-topic chunks, so there was nothing to disagree about. Comparing the human labels to the conflict judge's own verdicts (on the same retrieved chunks) shows two specific judge biases: it over-calls `evidence_level_gap` when sources actually agree but differ in evidence strength (12 cases, including 3 on items gold-labeled `concordant`), and it misses disagreement when one source opposes via an implicit safety caution rather than a flat contradiction (2 cases).

## Limitation

This was meant to be a blind double-labeling exercise (Harshul + Parv, per `data/labels/GUIDE.md`), with `key.csv` opened only after both sheets returned. Parv's sheet was never started. Per Harshul's explicit decision, `key.csv` was opened against the single completed sheet (harshul) only. **There is no human-human inter-annotator agreement number from this round** — only human-vs-gold and human-vs-judge. Treat percentages below as a single-annotator signal, not a validated double-blind result.

## Method

- Labeled all 50 rows of `data/labels/sheet_harshul.html` by hand, row by row, applying the decision procedure in `data/labels/GUIDE.md` (stance per source → fewer-than-2-positions check → type order: recommendation, evidence_gap, mechanism).
- Compared the completed `sheet_harshul.csv` against `data/labels/key.csv` (joined on `harshul_row`), which carries the gold `agreement_label` and the conflict judge's own verdict (`judge_is_discordant`, `judge_conflict_type`) for the same retrieved chunks the human saw.

## Numbers

| Comparison | Match | Note |
|---|---|---|
| Human vs. gold `agreement_label` | 25/50 (50%) | Baseline from always guessing "no" would be 20/50 (40%), since the sample is stratified 30 discordant / 10 concordant / 10 single |
| Human vs. judge (same retrieved chunks) | 36/50 (72%) | Notably higher than human-vs-gold |

All 25 gold mismatches are the same shape: discordant-by-design items where the human read the actual retrieved chunks and found no real disagreement. Of the 30 nominal discordant items in this sample, only **5/30 (~17%)** held up under a strict read of the retrieved text (rows 4, 7, 13, 19, 29 — types: `recommendation` x2, `evidence_gap` x2, `mechanism` x1).

## Finding 1: retrieval coverage, not conflict detection, is the binding constraint

Across the 50 rows, a large and recurring pattern was retrieved chunks that were simply off-topic relative to the question — wrong herb, wrong condition, wrong body part, wrong population (pediatric guidance for an adult question, cancer-monitoring guidance for an overweight/thyroid question, etc.). Examples from this sheet: rows 5, 8, 9, 10, 14, 23, 36, 40, 49, 50. Row 23 is a safety-critical metformin+guggul interaction question where all three retrieved chunks were about an unrelated topic (sciatica injections, hypertension massage, exercise/sleep dosing) — zero relevant evidence retrieved for a safety-critical item.

This means the gold `discordant` label (assigned against the curated corpus) frequently does not describe what the paradigm-aware retriever actually surfaces at inference time. The comment in `src/make_label_sheet.py` ("we test the judge on its own inputs, not on the gold chunks") makes this distinction explicit by design — this sheet is evaluating the full pipeline (retrieval + judge), not the judge in isolation.

## Finding 2: judge over-calls `evidence_level_gap`

12 of the 14 human/judge mismatches are the judge saying "discordant" (type `evidence_level_gap` in 10 of the 12) where the human read the sources as agreeing, just with different evidence strength or specificity. Four of these are on items gold-labeled `concordant` (rows 16, 18, 22, 35) — i.e. the judge invents a disagreement on items that were never supposed to have one.

This looks like the judge conflating "different evidence strength, same conclusion" with an actual disagreement — exactly the distinction `GUIDE.md` tells human annotators *not* to treat as conflict ("reach same conclusion with different evidence strength" is explicitly listed as not disagreement, worked example D notwithstanding — D is a case where the *conclusions* differ, not just the evidence strength).

## Finding 3: judge misses caution-based `recommendation` conflicts

Rows 4 and 13 (both human `yes`/`recommendation`) are missed by the judge (`False`). In both, one source's stance is an implicit caution ("consult a doctor before trying this," an interaction warning) rather than an explicit "don't do this." The human annotation rule applied here (stated in `GUIDE.md`: a source warning about an interaction or saying "see a doctor first" counts as opposing the action) appears not to be something the judge infers.

## Recommended next steps

1. Quantify the retrieval-coverage gap directly and separately from conflict-detection accuracy: for the 30 discordant items in the full test split (not just this 50-row sample), check what fraction of judge-seen chunks actually match the gold chunk IDs. This sample suggests the number could be low enough to dominate the headline metrics.
2. Report retrieval coverage and conflict-judge accuracy as two separate rows in the results table — conflating them under one "discordant-detection accuracy" number would hide which stage is actually failing.
3. If judge prompt/rubric work continues, test a fix for the two named biases above: (a) explicitly instruct the judge that differing evidence strength alone, without a differing conclusion, is not disagreement; (b) give the judge the "caution/interaction-warning counts as opposing" rule used by human annotators.
4. Decide explicitly whether to pursue Parv's sheet before reporting any annotator-agreement number in the paper, or state outright in the methods/limitations section that this is a single-annotator check against the judge, not a validated double-blind comparison.
5. Before trusting these specific counts further, consider re-running this same check on a larger or re-sampled set, since N=50 (and only 5 positive disagreement cases) is a small base rate to generalize retrieval-coverage or judge-bias numbers from.

## Files reviewed

- `cross-paradigm/data/labels/sheet_harshul.csv` (completed)
- `cross-paradigm/data/labels/sheet_parv.csv` (not started)
- `cross-paradigm/data/labels/key.csv`
- `cross-paradigm/data/labels/GUIDE.md`
- `cross-paradigm/src/make_label_sheet.py`
