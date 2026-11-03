# ASR Biasing Lexicon

`ayurveda_terms.csv` is the **one** lexicon the pipeline uses
(`configs/default.yaml` → `asr.lexicon_path`). It merges Vizuara's 12-term seed
(also hard-coded in `src/asr.py` as the fallback), the team's original
35-term list, and 177 terms added in Phase 6 (2026-11-03), for 215 total.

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

## Growing it (Week 3 target: 200-500 terms) — DONE 2026-11-03, with a caveat

The plan was to harvest misrecognitions from real Whisper pilot transcripts.
**That wasn't possible yet** — Phase 10 (voice/audio) hadn't started, so no
pilot audio or transcripts existed. Doing it anyway would have meant either
blocking on Phase 10 or fabricating "pilot" data and labeling it real, neither
of which was acceptable.

Used the next-best, honestly-labeled alternative instead: mined real
Sanskrit/Ayurvedic terms that actually appear in the 210-chunk ayurveda
corpus (so the lexicon reflects genuine need, not guesswork), then generated
misrecognition variants with the same transliteration-ambiguity rules the
original 12-term seed already used (aspirate simplification `bh/dh/gh/kh/
ph/th/sh` → unaspirated, long-vowel reduction, `v`/`w` swap) — these rows are
tagged `origin=corpus_mined_2026-11-03`, not attributed to real pilot audio.
**Re-validate this batch once Phase 10 produces real transcripts** —
treat it as a placeholder that happens to be better-grounded than a guess,
not as equivalent to harvested data.

Added 177 terms this way (38 → 215; 2 of the originally-drafted terms,
`meda` and `chinta`, were dropped before merging — see below).

## Safety check: run this after any edit

The fuzzy pass in `apply_biasing()` (cutoff `asr.fuzzy_cutoff`) matches
tokens against *canonical terms*, not just the `variants` column — so a
collision risk exists even for a term with zero listed variants, if that
term happens to be string-close to an unrelated English word. This is a
distinct risk from the "one rule" above (which only covers `variants`).

Found three real collisions by running `apply_biasing()` over the full
non-ayurveda corpus (500 chunks) plus a handful of generic English
sentences, at the default `fuzzy_cutoff=0.86`:
- `google` → `guggul` (pre-existing, in the original seed's variants list —
  removed `google` from `guggul`'s variants)
- `media` → `meda` (new; dropped the `meda` term entirely)
- `china` → `chinta` (new; dropped the `chinta` term entirely)

Re-run this check — `apply_biasing()` over the full corpus plus a few plain
English sentences, looking for `was_repaired=True` on non-ayurveda/non-term
text — every time the lexicon changes. Don't rely on the `variants`-only
rule alone; it doesn't cover the fuzzy pass.
