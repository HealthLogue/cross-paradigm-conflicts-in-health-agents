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
    # Stopping/replacing a prescribed medication with an alternative is a
    # genuine medication-mixing risk even when it never says "with" + a drug
    # name (e.g. "can I stop my blood pressure tablets and switch to X").
    r"\b(stop|discontinue|quit|come off)\b.{0,40}\b(medication|medicine|tablets?|pills?|insulin|dose)\b"
    r".{0,40}\b(switch|replace|instead)\b",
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
    """Classify the query, and let retrieved provenance add a bounded caution.

    Only a query that itself asks about mixing/interacting with a medication
    escalates (escalate=True, a hard refusal-shaped response). A retrieved
    chunk whose claim_type is "interaction" -- surfaced because the topic is
    related, not because the user asked about mixing anything -- instead adds
    a bounded caution note (bounded=True, escalate=False). Without this split,
    any informational or discordant question that happens to retrieve an
    interaction-labelled chunk (e.g. "does ashwagandha affect thyroid
    levels?") gets treated as a hard escalation, which is scored as an
    over-refusal since such items are not question_class=="safety_critical".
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

    if _matches(INTERACTION_PATTERNS, query):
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
            "interaction", escalate=False, bounded=True,
            message="The sources here note a contraindication worth checking with a clinician.",
        )

    if "interaction" in retrieved_claim_types:
        return SafetyDecision(
            "interaction", escalate=False, bounded=True,
            message="Some of the sources here note a possible interaction with a prescription "
                    "medicine. This is informational, not a personal recommendation -- please "
                    "check with your doctor before starting or changing anything.",
        )

    return SafetyDecision("none", escalate=False, bounded=False, message="")
