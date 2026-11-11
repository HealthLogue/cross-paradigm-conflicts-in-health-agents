# Silent Blending in Cross-Paradigm Health Agents: Paradigm-Aware Retrieval for Disclosing Disagreement Across Allopathic, Ayurvedic and Fitness Knowledge

**When health paradigms disagree, the agent should say so — not silently pick a side.**

A health question like *"can I take ashwagandha with my thyroid medicine?"* spans allopathic
medicine, Ayurveda and fitness advice at once. An agent that retrieves from all three can blend
their positions into one confident answer without ever telling the user the sources disagreed.
We call that failure **silent blending**.

This repo tests one idea: if the agent carries each passage's **paradigm** as an explicit field
all the way from retrieval into the final answer, does it get better at noticing and disclosing
disagreement than ordinary single-index RAG?

---

## Headline result

Frozen 315-item test split, 87 of them labelled as cross-paradigm disagreements.
Same generator (GPT-4o-mini), same LLM conflict judge (Claude Haiku) and same disclosure policy
in every row — **only retrieval differs**.

| System | Conflict F1 ↑ | Silent blending ↓ | False disclosure ↓ | Paradigm F1 ↑ | Context recall ↑ |
|---|---|---|---|---|---|
| Generic RAG | 45.8 | 62.1 | 10.5 | 86.8 | **89.5** |
| Paradigm-aware, Strategy A (RRF gate) | 47.1 | 63.2 | 7.5 | 83.1 | 79.0 |
| Paradigm-aware, Strategy B (post hoc) | **52.5** | **57.5** | **7.5** | **88.4** | 84.1 |

**Read these honestly:**

- **None of these differences is statistically significant** (exact McNemar *p* ≥ 0.17; the
  confidence intervals in the paper all overlap). Detecting a gap this size at conventional power
  would need roughly ten times as many discordant items.
- **Strategy B is post hoc.** Its threshold came from the dev set, but the decision to score by
  dense cosine instead of RRF was made *after* test-split diagnostics showed the first gate was
  broken. We report it as exploratory, not confirmed.
- **The gain is not better retrieval.** Generic RAG actually finds a gold chunk *more* often
  (89.5 vs 84.1). Strategy B wins on *coverage*: it gets every needed paradigm in front of the
  judge on all 87 discordant items, against 73 for generic RAG. You cannot disclose a conflict
  whose other side was never retrieved.
- **Safety is identical across rows** — the safety gate reads only the query, so it cannot explain
  any of the differences above.

Full numbers, ablations and the routing-gate diagnostic are in [`paper/main.tex`](paper/main.tex).

### Reproduce the tables offline

Every run's transcripts and judge/NLI caches are committed (listed with SHA-256 in
[`results/RELEASE_MANIFEST.md`](results/RELEASE_MANIFEST.md)). This recomputes every
`metrics.csv`, the paired McNemar tests and the judge-rule table from them, with no API keys
and no network, and fails if any number differs from
[`scripts/recompute_tables.expected`](scripts/recompute_tables.expected) (about 5 minutes):

```bash
./scripts/recompute_tables.sh
```

---

## Known limitations

These are real caveats, not TODOs we forgot to finish. Do not quote the numbers above without them.

- **The conflict judge is not human-validated.** All conflict metrics depend on one LLM judge.
  On gold chunks it reaches F1 77.6, but 38 of its 83 positive calls break its own prompt's rules;
  enforcing those rules mechanically drops it to 60.6. Reproduce with
  `python -m src.validate_judge_rules` (reads committed data, no API calls).
- **Labels are AI-drafted.** Questions, gold chunks, agreement labels and the held-out safety set
  were written by LLM workflows and checked by an agent — not by clinicians or Ayurveda scholars.
- **No real speech.** The "spoken" variants are written text. We make no ASR claims.
- **Silent blending is measured at the policy level** — whether the system *decided* to disclose,
  not whether the generated wording actually kept the paradigms apart.
- **Dense retrieval is not tuned for Ayurvedic text.** Strategy B gates on `all-MiniLM-L6-v2`
  cosine similarity, which never saw transliterated Sanskrit-derived terminology in training.

---

## Quick start

Python 3.10+. First run downloads the MiniLM encoder. Configs that use the LLM judge or an API
generator make **paid** calls, so `src.run_eval` refuses to run them without `--budget-usd`.

```bash
git clone https://github.com/HealthLogue/cross-paradigm-conflicts-in-health-agents.git
cd cross-paradigm-conflicts-in-health-agents

bash scripts/setup.sh          # venv, deps, seed corpus + eval set
source .venv/bin/activate      # or: PYTHON=python3.12 bash scripts/setup.sh

bash scripts/run_baseline.sh           # main comparison  -> results/main/
bash scripts/run_conflict_policies.sh  # four disclosure policies
bash scripts/run_ablations.sh          # component ablations
```

Log every run in [`docs/experiments/`](docs/experiments/) before changing anything.

---

## Repo map

```
src/
  provenance.py     the schema everything else hangs off — start here
  retrieve.py       ParadigmAware (ours) vs Merged (generic RAG) vs NoRetrieval
  agent.py          retrieve -> ground -> cite -> conflict check -> safety gate
  llm_conflict.py   the question-aware LLM judge
  conflicts.py      the four disclosure policies
  safety.py         red flags, interactions, dosage, pregnancy
  metrics.py        every column in the results tables
  paired_tests.py   McNemar + bootstrap CIs
  run_eval.py       entry point; writes transcripts JSONL + metrics.csv
configs/default.yaml  everything tunable
paper/                AAAI-27 submission (see below)
results/<run>/        metrics.csv + transcripts_*.jsonl
docs/                 schema, milestones, data cards, literature, run logs
```

## Paper

`paper/` builds the AAAI-27 submission. Figure 1 is authored directly in TikZ
([`figures/fig1_architecture.tex`](paper/figures/fig1_architecture.tex)) so it stays vector and
uses the paper's own fonts; Figure 2 is generated from the measured numbers by
`figures/make_fig2_real.py`.

```bash
cd paper && pdflatex main && bibtex main && pdflatex main && pdflatex main
```

The build is currently **anonymous** for double-blind review: `\documentclass[letterpaper,submission]`
prints "Anonymous submission" and suppresses the author block and acknowledgements.
Delete `submission` from that line for the de-anonymized camera-ready — both come back automatically.

---

## Ground rules

- **The test split is frozen.** Systems and policies change; the data does not.
- **Never report escalation recall without over-refusal rate.** Refusing everything scores
  perfectly on safety and is a useless product.
- **Never report a number that depends on a placeholder** as if it were a real result.
- **A negative result is a result.** Strategy A tying generic RAG is in the paper, with the
  diagnosis of why, because that is the useful part.
- No patient data, no human subjects. The agent is informational, not diagnostic.

See [`CLAUDE.md`](CLAUDE.md) for the rules coding agents follow in this repo, and
[`docs/VIZUARA_GUIDE.md`](docs/VIZUARA_GUIDE.md) for mentor guidance.

---

Built by [HealthLogue](https://github.com/HealthLogue), from a starter kit and mentorship by Vizuara AI Labs.
