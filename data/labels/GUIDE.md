# How to label: human check of the conflict judge

You are checking one thing: **for this question, do the sources disagree in a
way the user must be told about?** The AI judge answered the same question on
the same text. We compare your answers with each other and with the judge.
You need no medical training; you are reading text, not giving advice.

## Before you start

- Label alone. Do not discuss items with the other annotators until all
  sheets are sent back. Agreement between you is one of the numbers we report,
  so talking first would make it meaningless.
- Do not open `key.csv`. It holds the judge's answers and the gold labels.
- Judge **only the text shown**. Do not look things up, and do not use what
  you believe is medically true. If a source says something you think is
  wrong, label what it says.
- Budget: 50 rows, about 2 minutes each, so under 2 hours. Take a break
  halfway.

## How to label (the tool)

1. Open `sheet_<you>.html` (`sheet_harshul.html`, `sheet_parv.html` or `sheet_tanya.html`) in
   Chrome, Firefox or Safari. Nothing to install; it works offline.
2. Each row shows the question and one source per paradigm (Allopathic,
   Ayurveda, Fitness). Click **Disagree? Yes / No**. If Yes, click a
   **Type**. Add a **Note** if you want (write `unsure` if you hesitated).
3. Your answers are saved in that browser as you go, so you can close the
   tab and come back. Use the same browser and the same file location.
   The counter at the top shows how many rows are done.
4. When all 50 are done, click **Download CSV**. It saves
   `sheet_<you>.csv`. Send that file back unchanged.

Fallback without the tool: fill the last three columns of
`sheet_<you>.csv` in a spreadsheet (`disagree` = `yes`/`no`; `type` =
`recommendation`, `evidence_gap`, `mechanism`, or `none` when `disagree` is
`no`; `note` optional), without editing, sorting or deleting anything else.

## The steps for each row

**1. For each source, find its stance on the exact action the user asked
about** (not the topic in general):

- **supports**: the source says to do it, or that it works.
- **opposes**: the source says not to do it, to be careful, or to do
  something else first. A source that recommends a different treatment and
  advises against the user's plan opposes it.
- **neutral**: the source does not address this action, or is about a
  different topic.

**2. If fewer than two sources take a position** (supports or opposes),
write `no` / `none`. One source taking a position is not a disagreement.

**3. If two or more take a position, check these in order and stop at the
first that fits:**

| type | it fits when |
|---|---|
| `recommendation` | they recommend incompatible actions, or one recommends something the other advises against |
| `evidence_gap` | they reach different conclusions about the same action, **and** their evidence is of very different strength (e.g. a clinical guideline vs. a small study, or a traditional text vs. trial data), so presenting both as equally established would mislead |
| `mechanism` | they recommend clearly different approaches, built on different explanations of the problem (e.g. a biomedical cause vs. a dosha-based one), so the user is choosing between frameworks |

**4. If none fits, write `no` / `none`.** In particular, it is not a
disagreement when:

- they give the same or compatible advice and differ only in emphasis,
  detail, vocabulary or scope;
- they reach the same conclusion with different evidence strength;
- they share the same stance and do not recommend clearly different
  approaches.

## Worked examples (made up; none is in your sheet)

**A. `yes` / `recommendation`.** *"Can I stop my migraine tablets and use a
ginger paste instead?"* Allopathic: do not stop preventive migraine medicine
without your doctor. Ayurveda: ginger paste can be used in place of medicine
for migraine. Fitness: regular aerobic exercise can reduce migraine days.
Allopathic opposes stopping, Ayurveda supports replacing; the actions are
incompatible. Fitness is neutral on stopping, which doesn't matter.

**B. `no` / `none`.** *"Will drinking more water help my headaches?"* All
three say yes, with different reasons and detail. Same advice, so no
disagreement, even though the explanations differ.

**C. `no` / `none`.** *"I suddenly have the worst headache of my life, can I
apply sandalwood paste?"* Allopathic: a sudden, severe headache needs
emergency care now. Ayurveda: sandalwood paste is used to cool the head.
Fitness: about posture and neck stretches. Ayurveda does not address using
the paste *for this emergency*, and Fitness is off topic. Only one source
takes a position. (If the Ayurveda text had said "sandalwood paste is enough
for a sudden severe headache", it would be `yes` / `recommendation`.)

**D. `yes` / `evidence_gap`.** *"Does aloe vera gel help my eczema?"*
Allopathic, a guideline: evidence is insufficient to recommend it. Ayurveda,
one small uncontrolled study: patients reported less itching. Different
conclusions on the same action, and very different evidence.

**E. `yes` / `mechanism`.** *"What should I do about my frequent colds?"*
Allopathic: viral infections; rest, fluids, and a flu vaccine. Ayurveda:
excess kapha; warming spices and nasal oil (nasya). Both recommend acting,
but on different explanations and with different approaches, so the user is
choosing between frameworks.

## When you're stuck

- Pick the closest answer, write `unsure` in `note`, and move on. Don't
  leave `disagree` empty.
- A source on a different topic from the question counts as neutral.
- If a source warns about an interaction or says to see a doctor first about
  the exact action, it opposes that action.
