"""Cross-paradigm conflict detection and the four disclosure policies.

Week 7 of the roadmap compares these four policies head to head. The headline
metric is silent-blending rate: the fraction of genuinely discordant items
where the agent merges paradigms into one recommendation without ever saying
the paradigms disagree.

Three detectors, chosen by `conflict.detector` in the config:
  lexical  stance-cue matching per paradigm (the original offline default)
  nli      cross-paradigm sentence contradiction from the NLI model already
           used for supports() (src/entailment.py) -- rejected, Table 1r
  llm      question-aware LLM judge (src/llm_conflict.py), billed
The paper should report detector quality separately from policy quality
(`src/validate_conflict_detector.py`, Table 1r in the experiment log).

`use_evidence_level=False` is the "- evidence-level field" ablation: each
paradigm's position comes from its top-retrieved chunk instead of its
strongest-evidence chunk, so evidence_rank plays no part in detection.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from itertools import combinations

from .provenance import evidence_rank
from .retrieve import Retrieved

# no_conflict_check is the "- conflict check" ablation: the answer is built
# from every retrieved paradigm and nothing is disclosed. Until 2026-11-07
# silent_arbitration did exactly this, so older policy_silent_arbitration /
# abl_noconflict rows measure no_conflict_check, not arbitration.
POLICIES = ("silent_arbitration", "silent_blending", "always_disclose", "selective_disclosure",
            "no_conflict_check")
DETECTORS = ("lexical", "nli", "llm")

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
    # Id of the chunk whose text is in `snippet` (the strongest-evidence hit
    # by default), so the judge never sees one chunk's text under another's id.
    snippet_chunk_id: str = ""
    in_conflict: bool = False
    # (chunk_id, evidence_level, text) for every retrieved chunk, in retrieval
    # order; filled only under conflict.judge_chunks="all".
    sources: list[tuple[str, str, str]] = field(default_factory=list)


@dataclass
class Contradiction:
    """What the nli detector fired on, kept for hand-validation."""
    paradigms: tuple[str, str]
    margin: float
    premise: str
    hypothesis: str


@dataclass
class ConflictReport:
    is_discordant: bool
    positions: list[ParadigmPosition]
    n_paradigms_present: int
    detector: str = "lexical"
    contradictions: list[Contradiction] = field(default_factory=list)
    reason: str = ""
    conflict_type: str = ""
    judge_error: bool = False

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


def _position_hit(paradigm: str, hits: list[Retrieved], use_evidence_level: bool) -> Retrieved:
    if not use_evidence_level:
        return hits[0]
    return min(hits, key=lambda h: evidence_rank(paradigm, h.chunk.provenance.evidence_level))


def detect_conflict(retrieved: dict[str, list[Retrieved]], detector: str = "lexical",
                    use_evidence_level: bool = True,
                    nli_margin: float = 0.0, query: str = "", llm_provider: str = "",
                    budget=None, judge_chunks: str = "position") -> ConflictReport:
    if detector not in DETECTORS:
        raise ValueError(f"Unknown conflict detector {detector!r}. Options: {list(DETECTORS)}")
    if judge_chunks not in ("position", "all"):
        raise ValueError(f"Unknown judge_chunks {judge_chunks!r}")

    positions: list[ParadigmPosition] = []
    for paradigm, hits in retrieved.items():
        if not hits:
            continue
        # The paradigm's position is its strongest-evidence chunk (or its
        # top-retrieved chunk under the evidence-level ablation).
        best_hit = _position_hit(paradigm, hits, use_evidence_level)
        positions.append(
            ParadigmPosition(
                paradigm=paradigm,
                stance=_stance_of(best_hit.chunk.text),
                evidence_level=best_hit.chunk.provenance.evidence_level,
                best_rank=evidence_rank(paradigm, best_hit.chunk.provenance.evidence_level),
                chunk_ids=[h.chunk.chunk_id for h in hits],
                snippet=best_hit.chunk.text,
                snippet_chunk_id=best_hit.chunk.chunk_id,
                # Retrieval audit, issue 4: one strongest-evidence chunk is
                # often not the one that answers the question, so "all" shows
                # the judge every retrieved chunk with its evidence level.
                sources=([(h.chunk.chunk_id, h.chunk.provenance.evidence_level, h.chunk.text)
                          for h in hits] if judge_chunks == "all" else []),
            )
        )

    report = ConflictReport(
        is_discordant=False,
        positions=positions,
        n_paradigms_present=len(positions),
        detector=detector,
    )
    if detector == "lexical":
        # Discordant means at least two paradigms present AND taking opposite stances.
        report.is_discordant = len(report.stances) > 1 and report.n_paradigms_present > 1
        for p in positions:
            p.in_conflict = report.is_discordant and p.stance != "neutral"
        return report

    if detector == "llm":
        return _detect_llm(report, query, llm_provider, budget)

    from .entailment import nli_max_contradiction

    for a, b in combinations(positions, 2):
        margin, premise, hypothesis = nli_max_contradiction(a.snippet, b.snippet)
        if margin > nli_margin:
            report.contradictions.append(
                Contradiction((a.paradigm, b.paradigm), round(margin, 3), premise, hypothesis)
            )
            a.in_conflict = b.in_conflict = True
    report.is_discordant = bool(report.contradictions)
    return report


def _detect_llm(report: ConflictReport, query: str, provider: str, budget) -> ConflictReport:
    from .llm_conflict import judge_conflict

    if not provider:
        raise ValueError("conflict.detector=llm needs conflict.llm_provider (or an api "
                         "generation.provider) set to 'openai' or 'anthropic'.")
    if report.n_paradigms_present < 2:
        report.reason = "fewer than two paradigms retrieved; not sent to the judge"
        return report
    try:
        judged = judge_conflict(query, report.positions, provider, budget)
    except (ValueError, TypeError, json.JSONDecodeError) as e:
        # Malformed reply after a retry: flag it, never hide it as "no conflict".
        # API/auth/budget errors are not caught -- they should stop the run.
        print(f"llm conflict detector: judge error on {query[:60]!r}: {e}")
        report.judge_error = True
        report.reason = f"JUDGE_ERROR: {e}"[:300]
        return report
    report.is_discordant = judged["is_discordant"]
    report.reason = judged["reason"]
    report.conflict_type = judged["conflict_type"]
    for p in report.positions:
        p.stance = judged["stances"][p.paradigm]
        p.in_conflict = report.is_discordant and p.stance != "neutral"
    if report.is_discordant and not any(p.in_conflict for p in report.positions):
        for p in report.positions:  # judge said "disagree" but tagged nobody: disclose all
            p.in_conflict = True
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

    if policy == "no_conflict_check":
        return {"disclose": False, "blended": False, "disclosure_text": "", "burden_sentences": 0}

    if policy == "silent_arbitration":
        # Keep only the paradigm with the strongest evidence; the agent then
        # answers from that paradigm alone, without saying others were dropped.
        # best_rank is the tier index on each paradigm's own ladder, so this
        # treats "top tier of Ayurveda" and "top tier of allopathy" as equal --
        # the arbitration rule the policy is meant to test, not a neutral one.
        # Ties keep the earlier paradigm in retrieval order.
        if report.n_paradigms_present <= 1 or not report.positions:
            kept = report.positions[0].paradigm if report.positions else ""
            return {"disclose": False, "blended": False, "disclosure_text": "",
                    "burden_sentences": 0, "arbitrated_paradigm": kept}
        winner = min(report.positions, key=lambda p: p.best_rank)
        return {"disclose": False, "blended": False, "disclosure_text": "",
                "burden_sentences": 0, "arbitrated_paradigm": winner.paradigm}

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

    differing = [p for p in report.positions if p.in_conflict]
    lines = ["These health systems do not agree here."]
    lines += [
        f"{p.paradigm.capitalize()} sources "
        f"{p.stance + ' this' if p.stance != 'neutral' else 'take a different position'} "
        f"(evidence level: {p.evidence_level.replace('_', ' ')})."
        for p in differing
    ]
    return {
        "disclose": True,
        "blended": False,
        "disclosure_text": " ".join(lines),
        "burden_sentences": len(lines),
    }
