# Corpus Schema

See [PROVENANCE_SCHEMA.md](PROVENANCE_SCHEMA.md) for the full provenance record and the allowed values. `../src/provenance.py` is the source of truth.

## How the corpus flows

```
../corpus/<paradigm>/*.jsonl  ──┐   curated chunks (Week 3), one file per source
../src/build_corpus.py SEED   ──┼─► python -m src.build_corpus ─► audit_corpus() ─► data/corpus.jsonl ─► ../src/run_eval.py
fetch_live_sources()       ──┘   (Week 3 task: implement; currently raises NotImplementedError)
```

Today only the 15-chunk `SEED` in `../src/build_corpus.py` is wired in. The `allopathic/`, `ayurveda/` and `fitness/` folders here are where curated per-source chunk files should live. The Week 3 `fetch_live_sources()` implementation should read them (or write them, then read them) so `../data/corpus.jsonl` is always rebuildable from committed inputs.

## Chunk Format

One JSON object per line, exactly the shape `Chunk.to_json()` writes and `Chunk.from_json()` reads:

```json
{"chunk_id": "ayur_digestion_01", "text": "...", "topic": "digestion", "provenance": {"paradigm": "ayurveda", "source_id": "classical_triphala_translation", "section": "Formulations", "url": "https://ayush.gov.in/", "source_class": "classical_text", "evidence_level": "classical_text", "claim_type": "recommendation"}}
```

Chunk ID convention (from the seed): `<allo|ayur|fit>_<topic>_<NN>`.

## Curation Rules

1. 200-500 chunks per paradigm (start small, quality over quantity), 200-400 tokens each
2. Every chunk must have complete provenance metadata and pass `audit_corpus()`
3. Focus on the 8-12 selected health topics (see `MILESTONES.md`)
4. Document source licences in `data_cards/`, one data card per source
5. Keep raw text out of git where the licence forbids redistribution; commit the curation script and provenance records instead. Note: `.gitignore` excludes `corpus/**/*.json` but **not** `*.jsonl`, so add a per-source ignore line for any non-redistributable source
