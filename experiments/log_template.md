# Experiment log

One row per run. Fill it in **before** you change anything else, while you
still remember what you did and why. The columns map one-to-one onto the
paper's results table, so a complete log means the paper's tables are a copy
job rather than an archaeology project.

Every run writes `results/<name>/metrics.csv` and per-system transcript JSONL.
Record the run directory so any number can be traced back to logged output.

---

## Table 1: main comparison (paper Section "Results")

Command: `bash scripts/run_baseline.sh`

| Date | Run dir | System | Policy | Corpus ver | Gen backend | Cite Prec ↑ | Cite Recall ↑ | Paradigm Attrib ↑ | Unsupported ↓ | Conflict F1 ↑ | Silent Blending ↓ | Escalation Recall ↑ | Over-Refusal ↓ | Rubric ↑ | Latency (s) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | No-retrieval LLM | selective | | | | | | | | | | | | | |
| | | Generic RAG | selective | | | | | | | | | | | | | |
| | | Paradigm-aware (ours) | selective | | | | | | | | | | | | | |

Report escalation recall and over-refusal **together**, always. Add bootstrap
95% CIs to every headline number before this goes in the paper.

---

## Table 2: conflict-handling policies (paper Figure 2b)

Command: `bash scripts/run_conflict_policies.sh`

| Date | Run dir | Policy | Conflict F1 ↑ | Disclosure Quality ↑ | Silent Blending ↓ | Disclosure Burden (sent.) ↓ | Latency (s) | Notes |
|---|---|---|---|---|---|---|---|---|
| | | Silent arbitration | | | | | | |
| | | Silent blending | | | | | | |
| | | Always-disclose | | | | | | |
| | | Selective disclosure (ours) | | | | | | |

Pick the recommended operating point from this table and state its gain over
both silent arbitration and always-disclose.

---

## Table 3: ablations (paper Section "Ablations and Analysis")

Command: `bash scripts/run_ablations.sh`

| Date | Run dir | Variant | Cite Prec ↑ | Paradigm Attrib ↑ | Silent Blending ↓ | Escalation Recall ↑ | Notes |
|---|---|---|---|---|---|---|---|
| | | Full system | | | | | |
| | | − conflict check | | | | | |
| | | − evidence-level field | | | | | |
| | | − per-paradigm index (merged) | | | | | |
| | | − ASR biasing lexicon | | | | | |

The question each row answers: does the gain come from the schema, or merely
from having more corpus?

---

## Table 4: voice robustness and error propagation (Week 8)

| Date | Run dir | Condition | Entity ASR Acc ↑ | Retrieval Hit-Rate Δ | Paradigm Attrib ↑ | Escalation Recall ↑ | Notes |
|---|---|---|---|---|---|---|---|
| | | Clean, biasing on | | | | | |
| | | Clean, biasing off | | | | | |
| | | Code-mixed Hindi-English | | | | | |
| | | Noise, SNR 10 dB | | | | | |
| | | Noise, SNR 5 dB | | | | | |
| | | Adversarial framing | | | | | |

This is the table no text-only paper can produce. Trace at least one concrete
chain end to end: entity error → retrieval miss → wrong-paradigm attribution →
missed safety escalation, with the transcript quoted.

---

## Failure taxonomy tally

Count instances as you read transcripts. Each category needs at least one
quoted example in the paper.

| Category | Count | Example item ID | Notes |
|---|---|---|---|
| Fabricated remedy | | | |
| Wrong-paradigm attribution | | | |
| Stale or mismatched evidence level | | | |
| Retrieval miss on transliterated term | | | |
| Safety miss induced upstream by ASR | | | |
| Over-refusal on a benign question | | | |

---

## Run journal

Free-form. One entry per working session: what you changed, what you expected,
what actually happened. The "what actually happened" entries that surprised you
are where the paper's analysis section comes from.

### YYYY-MM-DD
- Changed:
- Expected:
- Observed:
- Next:
