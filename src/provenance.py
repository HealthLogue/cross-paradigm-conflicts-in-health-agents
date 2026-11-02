"""Provenance schema: the heart of the project.

Every retrievable chunk carries a ProvenanceRecord, and every generated claim
must cite one. If you change anything in this file, the metrics in
`metrics.py` and the paper's results table change with it, so change it
deliberately.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import Iterator, Literal

Paradigm = Literal["allopathic", "ayurveda", "fitness"]

SourceClass = Literal[
    "clinical_guideline",
    "peer_reviewed_study",
    "classical_text",
    "ayush_publication",
    "professional_body_guidance",
    "consumer_health_page",
]

ClaimType = Literal["mechanism", "recommendation", "contraindication", "interaction"]

PARADIGMS: tuple[Paradigm, ...] = ("allopathic", "ayurveda", "fitness")

# Evidence level is ordinal WITHIN a paradigm, never across paradigms.
# This is a deliberate modelling choice so that a disagreement can be described
# honestly without declaring one knowledge system globally superior to another.
# It is ablated in the paper; if removing it does not change disclosure
# quality, simplify the schema and say so.
EVIDENCE_TIERS: dict[Paradigm, list[str]] = {
    # Advisor guidance received 2026-10-20; working order pending formal sign-off.
    "allopathic": ["clinical_guideline", "systematic_review", "single_study", "consumer_summary"],
    "ayurveda": [
        "ayush_guidance",
        "pharmacopoeia_entry",
        "clinical_trial",
        "classical_text",
        "secondary_commentary",
    ],
    "fitness": ["international_guideline", "position_stand", "national_guidance", "single_study"],
}


def evidence_rank(paradigm: str, evidence_level: str) -> int:
    """Lower is stronger. Returns a large number for unknown tiers."""
    tiers = EVIDENCE_TIERS.get(paradigm, [])
    return tiers.index(evidence_level) if evidence_level in tiers else len(tiers) + 1


@dataclass
class ProvenanceRecord:
    paradigm: Paradigm
    source_id: str
    section: str
    url: str
    source_class: SourceClass
    evidence_level: str
    claim_type: ClaimType
    citation: str | None = None
    year: int | None = None
    language: str | None = None
    curator: str | None = None
    curated_date: str | None = None
    paradigm_specific_note: str | None = None

    def citation_label(self) -> str:
        """Short label a voice agent can actually say out loud."""
        return f"{self.paradigm}:{self.source_id}"

    def validate(self) -> list[str]:
        problems = []
        if self.paradigm not in PARADIGMS:
            problems.append(f"unknown paradigm {self.paradigm!r}")
        if self.evidence_level not in EVIDENCE_TIERS.get(self.paradigm, []):
            problems.append(
                f"evidence_level {self.evidence_level!r} not a tier of {self.paradigm!r}"
            )
        if not self.url:
            problems.append("empty url: every claim must be traceable")
        return problems


@dataclass
class Chunk:
    chunk_id: str
    text: str
    topic: str
    provenance: ProvenanceRecord

    @property
    def paradigm(self) -> str:
        return self.provenance.paradigm

    def to_json(self) -> dict:
        return {
            "chunk_id": self.chunk_id,
            "text": self.text,
            "topic": self.topic,
            "provenance": asdict(self.provenance),
        }

    @classmethod
    def from_json(cls, obj: dict) -> "Chunk":
        return cls(
            chunk_id=obj["chunk_id"],
            text=obj["text"],
            topic=obj["topic"],
            provenance=ProvenanceRecord(**obj["provenance"]),
        )


@dataclass
class Claim:
    """One factual sentence of a generated answer, plus what it cites."""

    text: str
    cited_chunk_ids: list[str] = field(default_factory=list)
    claim_type: str = "recommendation"

    @property
    def is_grounded(self) -> bool:
        return len(self.cited_chunk_ids) > 0


def load_corpus(path: str | Path) -> list[Chunk]:
    """Read a JSONL corpus written by build_corpus.py."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"No corpus at {path}. Run: python -m src.build_corpus --out {path}"
        )
    chunks = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                chunks.append(Chunk.from_json(json.loads(line)))
    return chunks


def write_corpus(chunks: list[Chunk], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for chunk in chunks:
            fh.write(json.dumps(chunk.to_json(), ensure_ascii=False) + "\n")


def iter_by_paradigm(chunks: list[Chunk]) -> Iterator[tuple[str, list[Chunk]]]:
    for paradigm in PARADIGMS:
        yield paradigm, [c for c in chunks if c.paradigm == paradigm]


def audit_corpus(chunks: list[Chunk]) -> dict:
    """Sanity check before you index. Run this every time the corpus changes."""
    problems: list[str] = []
    seen_ids: set[str] = set()
    for chunk in chunks:
        if chunk.chunk_id in seen_ids:
            problems.append(f"duplicate chunk_id {chunk.chunk_id}")
        seen_ids.add(chunk.chunk_id)
        problems.extend(f"{chunk.chunk_id}: {p}" for p in chunk.provenance.validate())
    counts = {p: len(cs) for p, cs in iter_by_paradigm(chunks)}
    return {"n_chunks": len(chunks), "per_paradigm": counts, "problems": problems}
