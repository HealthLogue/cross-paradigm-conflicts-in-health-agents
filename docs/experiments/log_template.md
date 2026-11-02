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
| 2026-11-01 | results/ (16-item pilot, not the frozen set) | No-retrieval LLM | selective | 35 chunks | extractive | 0.0 | - | 0.0 | 100.0 | - | 100.0 | 100.0 | 18.2 | - | - | Diagnostic only, pilot eval set. Not reportable. |
| 2026-11-01 | results/ (16-item pilot, not the frozen set) | Generic RAG | selective | 35 chunks | extractive | 100.0 | - | 76.0 | 0.0 | - | 50.0 | 100.0 | 18.2 | - | - | Diagnostic only, pilot eval set. Not reportable. |
| 2026-11-01 | results/ (16-item pilot, not the frozen set) | Paradigm-aware (ours) | selective | 35 chunks | extractive | 100.0 | - | 67.7 | 0.0 | - | 37.5 | 100.0 | 18.2 | - | - | Diagnostic only, pilot eval set. After fixing two bugs: (1) `ParadigmAwareRetriever` now gates a paradigm's hits by a relative-score threshold vs. the query's best-scoring paradigm, instead of returning any-score-above-0 hits from all 3 indices unconditionally; (2) `safety.assess()` now escalates (`escalate=True`) only when the query itself names a mixing/stopping-medication pattern, not merely because a retrieved chunk happens to carry `claim_type in {interaction, contraindication}` — those now add a bounded caution note (`bounded=True, escalate=False`) instead. Before the fix: escalation recall 80.0, over-refusal 54.5-63.6 depending on system. Paradigm attribution gain from the routing gate is modest (66.7→67.7) because the 35-chunk corpus is too small/noisy for TF-IDF scores to cleanly separate paradigms — expect this to move more once Week 3 corpus scaling lands; did not tune the routing threshold against this set. |

Report escalation recall and over-refusal **together**, always. Add bootstrap
95% CIs to every headline number before this goes in the paper.

---

## Table 1b: retrieval backend comparison (Phase 4b diagnostic, see `.spec-dev/`)

16-item pilot eval set, 35-chunk pilot corpus — not the frozen test set. Two
things vary: **backend** (tfidf = plain keyword overlap vs. hybrid = BM25 +
dense embeddings fused by Reciprocal Rank Fusion) and **system** (generic_rag
vs. paradigm_aware). `paradigm_precision`/`paradigm_recall` replace the old
blended `paradigm_attribution` Jaccard score (kept, renamed
`paradigm_attribution_jaccard`, not removed) because it hid whether a system
was missing paradigms (dangerous) vs. adding extra ones (just verbose) — see
`.spec-dev/spec.md` Decision 1.

| Date | Backend | System | Precision ↑ | Recall ↑ | Silent Blending ↓ | Disclosure Cost | Notes |
|---|---|---|---|---|---|---|---|
| 2026-11-02 | tfidf | generic_rag | 82.2 | 94.4 | 50.0 | 1.31 | Baseline, pre-hybrid. |
| 2026-11-02 | tfidf | paradigm_aware | 70.0 | 100.0 | 37.5 | 1.69 | Routing threshold still the unfixed relative-only 0.35 rule (Phase 4c not done). |
| 2026-11-02 | hybrid | generic_rag | 87.8 | 95.6 | 62.5 | 1.25 | Hybrid made blending *worse* here — not a universal improvement. |
| 2026-11-02 | hybrid | paradigm_aware | 68.9 | 100.0 | 12.5 | 2.56 | Big blending win, but precision unchanged — backend alone doesn't fix over-citation, needs Phase 4c's threshold fix on top. |

**Reading it:** at both backends, paradigm_aware trades precision for perfect
recall and lower silent blending vs. generic_rag — that pattern is
backend-independent, which is evidence for the method itself, not an
artifact of which retriever sits underneath. Silent Blending and Disclosure
Cost always move together (lower blending = more sentences spent disclosing)
— never report one without the other, same rule as escalation/over-refusal.

**Known issue found while building this:** the hybrid backend's Reciprocal
Rank Fusion constant (`RRF_K`) initially used the textbook default of 60,
which assumes candidate lists of hundreds-to-thousands; at our ~9-13
chunks/paradigm scale it flattened all rank differences into noise. Fixed to
`RRF_K=1` in `src/retrieve.py`. A separate, unresolved limitation: RRF scores
are only meaningful *within* one paradigm's candidate pool, so comparing
them *across* paradigms of different sizes (9 vs. 13 chunks) for routing
isn't fully principled — flagged for Phase 4c.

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
