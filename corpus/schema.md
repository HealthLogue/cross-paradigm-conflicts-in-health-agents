# Corpus Schema

See [PROVENANCE_SCHEMA.md](../PROVENANCE_SCHEMA.md) for the full provenance record structure.

## Chunk Format

Each `.jsonl` file in corpus subdirectories follows:

```json
{"chunk_id": "...", "paradigm": "...", "source": {...}, "source_class": "...", "evidence_level": {...}, "claim_type": "...", "topic": "...", "text": "..."}
```

## Curation Rules

1. 200-500 chunks per paradigm (start small, quality over quantity)
2. Every chunk must have complete provenance metadata
3. Focus on the 8-12 selected health topics
4. Document source licenses in `docs/data_cards/`
