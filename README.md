<p align="center">
  <img src="docs/assets/banner.svg" alt="Silent Blending in Cross-Paradigm Health Agents: allopathic, Ayurveda and fitness sources feed one agent that discloses their disagreement" width="100%">
</p>

<h1 align="center">Silent Blending in Cross-Paradigm Health Agents</h1>

<p align="center">
  <em>Paradigm-Aware Retrieval for Disclosing Disagreement Across Allopathic, Ayurvedic and Fitness Knowledge</em>
</p>

<p align="center">
  <a href="https://w3phiai2027.w3phi.com/"><img alt="Paper: W3PHIAI-27 at AAAI-27" src="https://img.shields.io/badge/paper-W3PHIAI--27%20%40%20AAAI--27-1f6feb"></a>
  <a href="#quick-start"><img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776ab?logo=python&logoColor=white"></a>
  <a href="#reproduce-the-tables-offline"><img alt="Tables reproduce offline" src="https://img.shields.io/badge/tables-reproduce%20offline-2ea44f"></a>
  <a href="#ground-rules"><img alt="Test split frozen: 315 items" src="https://img.shields.io/badge/test%20split-frozen%20%C2%B7%20315%20items-6e7781"></a>
  <a href="#known-limitations"><img alt="Status: research code" src="https://img.shields.io/badge/status-research%20code-orange"></a>
</p>

<p align="center">
  <img alt="allopathic" src="https://img.shields.io/badge/-allopathic-3b82c4">
  <img alt="ayurveda" src="https://img.shields.io/badge/-ayurveda-c7871f">
  <img alt="fitness" src="https://img.shields.io/badge/-fitness-d0583f">
  <img alt="RAG" src="https://img.shields.io/badge/-RAG-14524f">
  <img alt="LLM as judge" src="https://img.shields.io/badge/-LLM--as--judge-14524f">
  <img alt="provenance" src="https://img.shields.io/badge/-provenance-14524f">
  <img alt="health AI" src="https://img.shields.io/badge/-health%20AI-14524f">
</p>

<p align="center">
  <a href="#headline-result">Result</a> ·
  <a href="#reproduce-the-tables-offline">Reproduce</a> ·
  <a href="#known-limitations">Limitations</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#repo-map">Repo map</a> ·
  <a href="#paper">Paper</a>
</p>

> **When health paradigms disagree, the agent should say so — not silently pick a side.**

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
| **Paradigm-aware, no gate (main)** | 51.7 | **57.5** | 8.3 | **88.7** | 83.5 |
| Paradigm-aware, dense gate (post hoc) | **52.5** | **57.5** | **7.5** | 88.4 | 84.1 |
| Paradigm-aware, RRF gate | 47.1 | 63.2 | **7.5** | 83.1 | 79.0 |

*No gate* searches every paradigm's index, two slots each, six in total — the same budget as
generic RAG. 95% confidence intervals are in the paper's main results table.

**Read these honestly:**

- **None of these differences is statistically significant.** No gate vs generic RAG: 13 vs 9
  disclosed conflicts on the 87 discordant items, exact McNemar *p* = 0.52; every comparison has
  *p* ≥ 0.17 and the confidence intervals all overlap. Detecting a gap this size at conventional power
  would need roughly ten times as many discordant items.
- **The main system was chosen after the first test result.** The pre-registered RRF gate tied
  generic RAG on the test split; dropping the gate (no gate) and scoring by dense cosine (dense
  gate) were both decided *after* that, so neither is pre-registered. We report them as
  exploratory, not confirmed.
- **The gain is not better retrieval.** Generic RAG actually finds a gold chunk *more* often
  (89.5 vs 83.5 for no gate). Paradigm-aware retrieval wins on *coverage*: no gate and the dense
  gate both get every needed paradigm in front of the judge on all 87 discordant items, against
  73 for generic RAG. You cannot disclose a conflict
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

- **The conflict judge is not yet human-validated.** All conflict metrics depend on one LLM judge.
  A two-annotator check on 50 test items is in progress ([`data/labels/`](data/labels/)).
  On gold chunks it reaches F1 77.6, but 38 of its 83 positive calls break its own prompt's rules;
  enforcing those rules mechanically drops it to 60.6. Reproduce with
  `python -m src.validate_judge_rules` (reads committed data, no API calls).
- **Labels are AI-drafted.** Questions, gold chunks, agreement labels and the held-out safety set
  were written by LLM workflows and checked by an agent — not by clinicians or Ayurveda scholars.
- **No real speech.** The "spoken" variants are written text. We make no ASR claims.
- **Silent blending is measured at the policy level** — whether the system *decided* to disclose,
  not whether the generated wording actually kept the paradigms apart.
- **Dense retrieval is not tuned for Ayurvedic text.** The dense half of retrieval, and the dense
  gate, use `all-MiniLM-L6-v2` cosine similarity, which never saw transliterated Sanskrit-derived terminology in training.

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
  recompute_metrics.py  offline metrics from committed transcripts
  make_label_sheet.py   blind labelling sheets for the human check of the judge
  human_agreement.py    kappa and P/R/F1 for the human check
configs/default.yaml  everything tunable
scripts/              setup, experiment runners, recompute_tables.sh
data/labels/          labelling guide and sheets (do not open key.csv)
paper/                W3PHIAI-27 submission (see below)
results/<run>/        metrics.csv + transcripts_*.jsonl
docs/                 schema, milestones, data cards, literature, run logs
```

## Paper

`paper/` builds the submission to [W3PHIAI-27](https://w3phiai2027.w3phi.com/), the Health
Intelligence workshop at AAAI-27, in the AAAI 2027 format. Figure 1 is authored directly in TikZ
([`figures/fig1_architecture.tex`](paper/figures/fig1_architecture.tex)) so it stays vector and
uses the paper's own fonts; Figure 2 is generated from the measured numbers by
`figures/make_fig2_real.py`.

```bash
cd paper && pdflatex main && bibtex main && pdflatex main && pdflatex main
```

W3PHIAI review is **single blind**, so the build shows the authors: `\documentclass[letterpaper]`
has no `submission` option. `\nocopyright` drops the AAAI copyright footer, as AAAI asks for
workshop papers. Accepted papers move to Springer format for the camera-ready.

---

## Ground rules

- **The test split is frozen.** Systems and policies change; the data does not.
- **Never report escalation recall without over-refusal rate.** Refusing everything scores
  perfectly on safety and is a useless product.
- **Never report a number that depends on a placeholder** as if it were a real result.
- **A negative result is a result.** The RRF gate tying generic RAG is in the paper, with the
  diagnosis of why, because that is the useful part.
- No patient data, no human subjects. The agent is informational, not diagnostic.

See [`CLAUDE.md`](CLAUDE.md) for the rules coding agents follow in this repo, and
[`docs/VIZUARA_GUIDE.md`](docs/VIZUARA_GUIDE.md) for mentor guidance.

---

Built by [HealthLogue](https://github.com/HealthLogue), from a starter kit and mentorship by Vizuara AI Labs.
