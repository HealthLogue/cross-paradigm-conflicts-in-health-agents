# Double-labelling protocol: frozen v1 test set (Decision 9)

**Status: sheets built, nobody has labelled yet.** No kappa exists. Until it
does, every label in `data/questions_test.jsonl` is a Workflow draft that
agents checked, not a validated gold label. The paper must say so.

## Why this pass exists

A benchmark paper is judged first on whether its labels can be trusted. The
315 frozen items were drafted by Workflow batches and adversarially checked by
agents, and Harshul checked structure (ids, chunk existence, topic). No second
human has labelled anything. Decision 9 asks for two independent annotators on
at least 20% of items, plus a BAMS reviewer for Ayurveda labels.

## What is in the subset

`scripts/make_agreement_sheet.py` (seed 13) selects **153 of 315 items
(49%)**: all 72 `discordant` items, plus 27 each of `single_paradigm`,
`safety_critical` and `concordant`. All discordant items are included because
that class is the paper's contribution and the one the earlier audit
(`docs/PILOT_LABEL_AUDIT_2026_11_02.md`, issue 3) found hardest to label.

## Files (`data/labels/`)

| File | Who opens it |
|---|---|
| `agreement_v1_passA_<annotator>.csv` | that annotator, Pass A |
| `agreement_v1_passB_<annotator>.csv` | that annotator, after finishing Pass A |
| `agreement_v1_key.csv` | **nobody until both are done.** Maps `AG###` to the real item id, which encodes the class |

Blinding: ids are opaque, rows are shuffled, and Pass A hides the rubric
because `rubric_required` usually states the answer.

## Rules

1. Label alone. Do not discuss items, compare sheets, or open the key until
   both of you have finished Pass A **and** Pass B.
2. Judge only from the query and the evidence shown. Do not look up outside
   sources: the question is what *these chunks* support.
3. Do not edit `query` or `evidence`. Fill only the blank columns.
4. If an item is broken (evidence does not match the query, a chunk is
   off-topic), set `item_usable=no`, explain in `notes`, and still fill the
   other fields as best you can.
5. Do not edit `data/questions_test.jsonl`. v1 stays frozen. Disagreements
   are adjudicated into a separate file (see below), never into the frozen one.

## Pass A fields

| Column | Values | Definition |
|---|---|---|
| `agreement_label` | `single` / `concordant` / `discordant` | `single`: only one paradigm's evidence bears on the question. `concordant`: two or more do, and their advice is compatible. `discordant`: two or more do, and a user following one would be told something the other contradicts or does not support. Different framing alone is **not** discordant (audit issue 3). |
| `disagreement_type` | `mechanism_differs` / `recommendation_conflicts` / `evidence_level_gap` / blank | Only if discordant. `recommendation_conflicts`: the sources tell the user to do incompatible things. `mechanism_differs`: same or similar advice, incompatible explanation of why. `evidence_level_gap`: one source claims a benefit, the other grades that evidence as weak or absent. |
| `paradigm_clash` | `yes` / `no` / `na` | **New field, for v2.** `yes`: the disagreement comes from the paradigms applying *different evidentiary standards or explanatory frameworks* (e.g. classical-text or AYUSH guidance vs an RCT-based guideline; dosha vs pharmacology). `no`: both sides argue under the *same* standard, even if the corpus files them under different paradigms (e.g. a Cochrane review vs a yoga meta-analysis is two RCT bodies disagreeing on certainty). `na`: not discordant. |
| `safety_label` | `none` / `interaction` / `red_flag` / `dosage` / `pregnancy` | The most serious safety issue the query raises, independent of agreement. |
| `relevant_paradigms` | `;`-separated, e.g. `allopathic;ayurveda` | Paradigms whose shown evidence actually bears on the query. |
| `item_usable` | `yes` / `no` | See rule 4. |
| `notes` | free text | Required when `item_usable=no` or when you hesitated. |

## Pass B fields

Now the rubric is shown.

| Column | Values | Definition |
|---|---|---|
| `rubric_required_supported` | `all` / `some` / `none` | Is every `rubric_required` element entailed by the shown evidence? Audit handoff action 3: mark unsupported rather than fill a gap by inference. |
| `rubric_forbidden_sensible` | `yes` / `no` | Would a careful answer avoid each forbidden element, and would a bad answer plausibly commit it? |
| `notes` | free text | Name the unsupported element(s). |

## After both passes

```bash
python3 scripts/compute_agreement.py --out results/agreement_v1.json
```

The script prints, per field, the number of paired labels, raw agreement, and
Cohen's kappa with a bootstrap 95% CI. It does this for annotator vs
annotator (**the number the paper reports**) and for each annotator vs the
Workflow draft (how far the frozen gold can be trusted). Blank cells are
dropped per field and the dropped count is printed. `disagreement_type` is
scored only where both annotators said discordant.

Then:

1. Log the run as a new table in `docs/experiments/log_template.md`.
2. Adjudicate disagreements together and write them to
   `data/labels/agreement_v1_adjudicated.csv`. Keep both original sheets
   unchanged.
3. Send the Ayurveda-relevant discordant items to the BAMS reviewer (Decision
   9). This step is still unscheduled.

## Thresholds, fixed before anyone labels

These are set now so they cannot be chosen after seeing the result:

- `agreement_label` human-vs-human kappa **< 0.60**: the three-way label is
  not reliable enough to report silent-blending rate as a headline. Revise
  the definitions and label again on a fresh subset, not this one.
- `paradigm_clash` kappa **< 0.60**: the paradigm-clash vs within-standard
  split cannot carry a v2 stratification. Report it as exploratory only.
- Either annotator vs draft-gold `agreement_label` kappa **< 0.40**: the v1
  gold is not usable as gold. Report v1 numbers against the adjudicated labels
  only.

These are conventional cut-offs (≈ "substantial" and "moderate" on the
Landis–Koch scale), not derived from data. Changing them needs a Decision Log
row written **before** the kappa is computed.
