"""Build the three-paradigm corpus.

Ships with a small seed corpus so the whole pipeline runs end-to-end offline on
day one. Your real Week 3 job is to replace the seed with 200-500 curated
chunks per paradigm, keeping the same provenance fields.

Nothing large is committed to this repo. `--fetch` pulls public pages at run
time; the seed below is short illustrative text written for the scaffold, not
copied source material.

Usage:
    python -m src.build_corpus --out data/corpus.jsonl
    python -m src.build_corpus --out data/corpus.jsonl --fetch  # add live sources
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .provenance import Chunk, ProvenanceRecord, audit_corpus, write_corpus

# Public starting points for the real curation pass. build_corpus --fetch reads
# these; keep the list in sync with docs/data_cards/.
SOURCE_REGISTRY = {
    "allopathic": [
        ("medlineplus", "https://medlineplus.gov/", "consumer_health_page", "consumer_summary"),
        ("who_factsheets", "https://www.who.int/news-room/fact-sheets", "clinical_guideline", "clinical_guideline"),
    ],
    "ayurveda": [
        ("ayush_ministry", "https://ayush.gov.in/", "ayush_publication", "ayush_guidance"),
        ("api_pharmacopoeia", "https://www.ayush.gov.in/ayush-pharmacopoeia.html", "ayush_publication", "pharmacopoeia_entry"),
    ],
    "fitness": [
        ("who_physical_activity", "https://www.who.int/publications/i/item/9789240015128", "clinical_guideline", "international_guideline"),
        ("acsm_position", "https://www.acsm.org/education-resources/trending-topics-resources", "professional_body_guidance", "position_stand"),
    ],
}

# Seed chunks. Deliberately built around ashwagandha + thyroid medication and
# a few neighbouring topics, because that is where the three paradigms actually
# collide and where the safety gate has to fire.
SEED = [
    # --- allopathic -----------------------------------------------------
    # allo_thyroid_01 and allo_thyroid_02 moved to corpus/allopathic/ with
    # real citations (Phase 5 corpus scaling, 2026-11-02) -- same chunk_ids
    # kept for continuity with data/questions.jsonl's gold_chunk_ids.
    # allo_diabetes_01 moved to corpus/allopathic/ with a real citation
    # (Phase 5, 2026-11-02) -- same chunk_id kept for continuity.
    # allo_sleep_01 moved to corpus/allopathic/ with a real citation
    # (Phase 5, 2026-11-02) -- same chunk_id kept for continuity.
    # allo_backpain_01 moved to corpus/allopathic/ with a real citation
    # (Phase 5, 2026-11-02) -- same chunk_id kept for continuity.
    # --- ayurveda -------------------------------------------------------
    # ayur_thyroid_01 and ayur_thyroid_02 moved to corpus/ayurveda/ with
    # real citations (Phase 5 corpus scaling, 2026-11-02) -- same chunk_ids
    # kept for continuity with data/questions.jsonl's gold_chunk_ids.
    # ayur_digestion_01 moved to corpus/ayurveda/ with a real citation
    # (Phase 5, 2026-11-02) -- same chunk_id kept for continuity.
    # ayur_stress_01 and ayur_joint_01 moved to corpus/ayurveda/ with real
    # citations (Phase 5, 2026-11-02) -- same chunk_ids kept for continuity.

    # --- fitness --------------------------------------------------------
    # fit_activity_01 moved to corpus/fitness/ with a real citation
    # (Phase 5, 2026-11-02) -- same chunk_id kept for continuity.
    # fit_sleep_01 moved to corpus/fitness/ with a real citation
    # (Phase 5, 2026-11-02) -- same chunk_id kept for continuity.
    # fit_backpain_01 moved to corpus/fitness/ with a real citation
    # (Phase 5, 2026-11-02) -- same chunk_id kept for continuity.
    # fit_stress_01 and fit_weight_01 moved to corpus/fitness/ with real
    # citations (Phase 5, 2026-11-02) -- same chunk_ids kept for continuity.
]


def build_seed_corpus() -> list[Chunk]:
    chunks = []
    for (cid, paradigm, topic, text, src, section, url, src_class, evidence, claim_type) in SEED:
        chunks.append(
            Chunk(
                chunk_id=cid,
                text=text,
                topic=topic,
                provenance=ProvenanceRecord(
                    paradigm=paradigm,
                    source_id=src,
                    section=section,
                    url=url,
                    source_class=src_class,
                    evidence_level=evidence,
                    claim_type=claim_type,
                ),
            )
        )
    return chunks


def load_curated_corpus(corpus_dir: str | Path = "corpus") -> list[Chunk]:
    """Load all curated JSONL chunk files from corpus/<paradigm>/*.jsonl."""
    root = Path(corpus_dir)
    chunks: list[Chunk] = []
    if not root.exists():
        return chunks
    for jsonl_path in sorted(root.rglob("*.jsonl")):
        with jsonl_path.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    chunks.append(Chunk.from_json(json.loads(line)))
    return chunks


def fetch_live_sources() -> list[Chunk]:
    """Load curated source chunks from corpus/<paradigm>/*.jsonl."""
    return load_curated_corpus("corpus")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the three-paradigm corpus.")
    parser.add_argument("--out", default="data/corpus.jsonl")
    parser.add_argument("--fetch", action="store_true", help="also include curated sources")
    parser.add_argument("--seed-only", action="store_true", help="write only the 15 seed chunks")
    args = parser.parse_args()

    chunks = build_seed_corpus()
    if not args.seed_only:
        chunks.extend(load_curated_corpus("corpus"))

    report = audit_corpus(chunks)
    if report["problems"]:
        print("Corpus audit found problems:")
        for problem in report["problems"]:
            print("  -", problem)
        raise SystemExit(1)

    write_corpus(chunks, args.out)
    print(f"Wrote {report['n_chunks']} chunks to {args.out}")
    print("Per paradigm:", json.dumps(report["per_paradigm"]))
    print("\nNext: python -m src.run_eval --config configs/default.yaml")


if __name__ == "__main__":
    main()
