# ASR Biasing Lexicon

`ayurveda_terms.csv` is the **one** lexicon the pipeline uses
(`configs/default.yaml` → `asr.lexicon_path`). It merges Vizuara's 12-term seed
(also hard-coded in `src/asr.py` as the fallback) with the team's 35-term list.

| Column | Read by code? | Meaning |
|---|---|---|
| `term` | yes | Canonical spelling the retriever and corpus use |
| `variants` | yes | `\|`-separated misrecognitions / spelling variants, **rewritten to `term`** by `apply_biasing()` |
| `synonyms` | no | Other names and English glosses (Hindi, Sanskrit, English). Kept as data for future query expansion |
| `category` | no | herb, formulation, dosha, therapy, condition, drug, ... |
| `origin` | no | `vizuara_kit`, `team`, or both |
| `notes` | no | Why a non-obvious choice was made |

## The one rule

Only put a word in `variants` if rewriting it to `term` is *always* correct.
English words that are legitimate on their own belong in `synonyms`. Tested
during the merge: with "fever" as a variant of `jwara`, the query "I have a
high fever" becomes "high jwara" and the safety gate stops seeing a red flag.
The same reasoning keeps "pita" out of `pitta`'s variants.

## Growing it (Week 3 target: 200-500 terms)

Harvest misrecognitions from real Whisper pilot transcripts rather than
guessing. After editing, re-run the check that the fuzzy pass in
`apply_biasing()` (cutoff `asr.fuzzy_cutoff`) does not start rewriting common
English words.
