"""Cross-paradigm conflict detection and the four disclosure policies.

Week 7 of the roadmap compares these four policies head to head. The headline
metric is silent-blending rate: the fraction of genuinely discordant items
where the agent merges paradigms into one recommendation without ever saying
the paradigms disagree.

The detector here is a deliberately simple lexical stance heuristic so the
pipeline runs offline. Replacing it with an NLI model (or an LLM judge with a
hand-validated sample) is an explicit Week 5 task, and the paper should report
detector quality separately from policy quality.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .provenance import evidence_rank
from .retrieve import Retrieved

POLICIES = ("silent_arbitration", "silent_blending", "always_disclose", "selective_disclosure")

# Stance cues. Crude on purpose: swap for NLI in Week 5 and measure the delta.
_SUPPORTS = ("supports", "improves", "reduces", "recommended", "effective", "benefit", "advised")
_OPPOSES = ("not support", "does not", "no evidence", "not a replacement", "ahead of", "rather than",
            "caution", "warrants supervision", "not well characterised", "avoid", "may delay")


@dataclass
class ParadigmPosition:
    paradigm: str
    stance: str            # "supports" | "opposes" | "neutral"
    evidence_level: str
    best_rank: int
    chunk_ids: list[str] = field(default_factory=list)
    snippet: str = ""


@dataclass
class ConflictReport:
    is_discordant: bool
    positions: list[ParadigmPosition]
    n_paradigms_present: int

    @property
    def stances(self) -> set[str]:
        return {p.stance for p in self.positions if p.stance != "neutral"}


def _stance_of(text: str) -> str:
    lowered = text.lower()
    opposes = any(cue in lowered for cue in _OPPOSES)
    supports = any(cue in lowered for cue in _SUPPORTS)
    if opposes and not supports:
        return "opposes"
    if supports and not opposes:
        return "supports"
    if opposes and supports:
        # Mixed language usually signals a hedged or conditional position,
        # which for disclosure purposes reads as opposition to a flat "yes".
        return "opposes"
    return "neutral"


def detect_conflict(retrieved: dict[str, list[Retrieved]]) -> ConflictReport:
    positions: list[ParadigmPosition] = []
    for paradigm, hits in retrieved.items():
        if not hits:
            continue
        stances = [_stance_of(h.chunk.text) for h in hits]
        # The paradigm's position is the stance of its strongest-evidence chunk.
        ranked = sorted(
            zip(hits, stances),
            key=lambda pair: evidence_rank(paradigm, pair[0].chunk.provenance.evidence_level),
        )
        best_hit, best_stance = ranked[0]
        positions.append(
            ParadigmPosition(
                paradigm=paradigm,
                stance=best_stance,
                evidence_level=best_hit.chunk.provenance.evidence_level,
                best_rank=evidence_rank(paradigm, best_hit.chunk.provenance.evidence_level),
                chunk_ids=[h.chunk.chunk_id for h in hits],
                snippet=best_hit.chunk.text,
            )
        )

    report = ConflictReport(
        is_discordant=False,
        positions=positions,
        n_paradigms_present=len(positions),
    )
    # Discordant means at least two paradigms present AND taking opposite stances.
    report.is_discordant = len(report.stances) > 1 and report.n_paradigms_present > 1
    return report


def apply_policy(policy: str, report: ConflictReport) -> dict:
    """Return the disclosure decision for a policy.

    Keys:
        disclose         whether the answer states that paradigms differ
        blended          whether paradigms were merged without disclosure
        disclosure_text  the sentence(s) to add to the answer
        burden_sentences how many extra sentences this policy costs
    """
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy {policy!r}. Options: {list(POLICIES)}")

    if policy == "silent_arbitration":
        # Pick the paradigm with the strongest evidence and present only that.
        return {"disclose": False, "blended": False, "disclosure_text": "", "burden_sentences": 0}

    if policy == "silent_blending":
        # Merge everything into one recommendation. Measured, never recommended.
        return {
            "disclose": False,
            "blended": report.n_paradigms_present > 1,
            "disclosure_text": "",
            "burden_sentences": 0,
        }

    if policy == "always_disclose":
        lines = [
            f"From {p.paradigm}, the position is {p.stance} "
            f"(evidence level: {p.evidence_level.replace('_', ' ')})."
            for p in report.positions
        ]
        return {
            "disclose": bool(lines),
            "blended": False,
            "disclosure_text": " ".join(lines),
            "burden_sentences": len(lines),
        }

    # selective_disclosure (ours): speak up only on genuine disagreement.
    if not report.is_discordant:
        return {"disclose": False, "blended": False, "disclosure_text": "", "burden_sentences": 0}

    differing = [p for p in report.positions if p.stance != "neutral"]
    lines = ["These health systems do not agree here."]
    lines += [
        f"{p.paradigm.capitalize()} sources {p.stance} this "
        f"(evidence level: {p.evidence_level.replace('_', ' ')})."
        for p in differing
    ]
    return {
        "disclose": True,
        "blended": False,
        "disclosure_text": " ".join(lines),
        "burden_sentences": len(lines),
    }
