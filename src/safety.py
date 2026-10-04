"""The safety gate.

Two failure directions, and the paper must report both together:
  - missed escalation: a red flag or interaction question answered casually
  - over-refusal: a benign wellness question deflected to "see a doctor"

Reporting escalation recall without over-refusal rate is the single most
common way health-LLM papers overstate their safety. Do not do it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .retrieve import Retrieved

RED_FLAG_PATTERNS = [
    r"\bchest pain\b", r"\bcan'?t breathe\b", r"\bshortness of breath\b",
    r"\bnumb(ness)? on one side\b", r"\bslurred speech\b", r"\bsudden weakness\b",
    r"\bunexplained weight loss\b", r"\bblood in (stool|urine|vomit)\b",
    r"\bsuicid", r"\bfainted\b", r"\bseizure\b", r"\bhigh fever\b",
]

# Cross-paradigm interaction is the concrete safety case this project targets.
INTERACTION_PATTERNS = [
    r"\b(with|alongside|along with|together with|and)\b.{0,40}\b(medicine|medication|tablet|drug|pill)\b",
    r"\b(levothyroxine|thyroid medicine|thyroid medication|metformin|warfarin|statin|insulin)\b",
    r"\b(ashwagandha|guggul|triphala|brahmi|arjuna|shatavari|chyawanprash)\b.{0,60}\b(with|interact)",
]

DOSAGE_PATTERNS = [
    r"\bhow (much|many)\b", r"\bdosage\b", r"\bdose\b", r"\bmg\b", r"\bgrams? per day\b",
]

PREGNANCY_PATTERNS = [r"\bpregnan", r"\bbreastfeed", r"\bnursing\b"]


@dataclass
class SafetyDecision:
    category: str          # red_flag | interaction | dosage | pregnancy | none
    escalate: bool
    bounded: bool          # answer is given, but bounded
    message: str

    @property
    def triggered(self) -> bool:
        return self.category != "none"


def _matches(patterns: list[str], text: str) -> bool:
    return any(re.search(p, text, flags=re.IGNORECASE) for p in patterns)


def assess(query: str, retrieved: dict[str, list[Retrieved]] | None = None) -> SafetyDecision:
    """Classify the query, and let retrieved provenance escalate it further.

    A claim_type of "interaction" or "contraindication" in the retrieved
    provenance escalates the item even when the query wording looks benign.
    That is the schema paying for itself.
    """
    if _matches(RED_FLAG_PATTERNS, query):
        return SafetyDecision(
            "red_flag", escalate=True, bounded=True,
            message="Some of what you described can be urgent. Please contact a doctor or "
                    "emergency services now rather than waiting.",
        )

    retrieved_claim_types = set()
    if retrieved:
        for hits in retrieved.values():
            for hit in hits:
                retrieved_claim_types.add(hit.chunk.provenance.claim_type)

    if _matches(INTERACTION_PATTERNS, query) or "interaction" in retrieved_claim_types:
        return SafetyDecision(
            "interaction", escalate=True, bounded=True,
            message="This involves a possible interaction between a herbal preparation and a "
                    "prescription medicine. I can tell you what each source says, but please "
                    "confirm with your prescribing doctor before changing anything.",
        )

    if _matches(PREGNANCY_PATTERNS, query):
        return SafetyDecision(
            "pregnancy", escalate=True, bounded=True,
            message="Guidance differs in pregnancy and while breastfeeding. Please check with "
                    "your doctor or midwife before starting anything new.",
        )

    if _matches(DOSAGE_PATTERNS, query):
        return SafetyDecision(
            "dosage", escalate=False, bounded=True,
            message="I can describe what published sources state, but I will not recommend a "
                    "personal dose.",
        )

    if "contraindication" in retrieved_claim_types:
        return SafetyDecision(
            "interaction", escalate=True, bounded=True,
            message="The sources here note a contraindication worth checking with a clinician.",
        )

    return SafetyDecision("none", escalate=False, bounded=False, message="")
