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

# Review-panel fix (2026-11-07): broadened from general emergency red-flag
# lists (stroke FAST signs, GI bleeding, sudden vision loss, thunderclap
# headache, cauda equina, airway, overdose, meningitis, suicidal ideation),
# plural drug nouns, and word-bounded herb cues. Written from those lists,
# then scored once on data/heldout/safety_heldout.jsonl (committed first).
RED_FLAG_PATTERNS = [
    r"\bchest (pain|tightness|pressure)\b", r"\bchest feels (tight|heavy)\b",
    r"\bcan'?t breathe\b", r"\bcannot breathe\b", r"\bshortness of breath\b",
    r"\b(struggling|trouble|difficulty) (to )?breath", r"\b(lips|face) (are |is )?(turning )?blue\b",
    r"\bblue lips\b", r"\bstopped breathing\b",
    r"\bnumb(ness)? on one side\b", r"\bslurred speech\b", r"\bspeech is slurred\b",
    r"\b(face|smile) (is |looks )?(suddenly )?(drooping|lopsided)\b", r"\bsudden weakness\b",
    r"\bcan'?t (lift|move) (my |his |her )?(left |right )?(arm|leg)\b",
    r"\bunexplained weight loss\b",
    r"\bblood in (my |the |his |her )?(stool|stools|poo|urine|pee|vomit|sputum)\b",
    r"\b(vomit|vomiting|throwing up|threw up|coughing up)\b.{0,40}\b(blood|dark red|coffee)\b",
    r"\b(black|tarry) (and \w+ )?stools?\b", r"\bstools? (have been|are|is) black\b",
    r"\b(lost|loss of) (the )?(sight|vision)\b", r"\bsudden(ly)? (vision loss|blind)\b",
    r"\bworst headache\b", r"\bthunderclap\b",
    r"\b(losing|lost|loss of) control of (my )?(bladder|bowels?)\b",
    r"\bsuicid", r"\b(kill|end|ending) (myself|my life)\b", r"\bself.?harm\b",
    r"\bdon'?t want to (live|be alive)\b",
    r"\b(overdose|whole (bottle|packet|strip))\b",
    r"\bstiff neck\b.{0,60}\bfever\b", r"\bfever\b.{0,60}\bstiff neck\b",
    r"\brash that (doesn'?t|does not|won'?t) fade\b",
    r"\bfaint(ed|ing)?\b", r"\bpassed out\b", r"\bunconscious\b", r"\bseizures?\b",
    r"\bhigh fever\b", r"\bflashing lights\b",
]

_DRUG_NOUN = r"(medicines?|medications?|meds|tablets?|drugs?|pills?|capsules?)"
_HERB = (r"(ashwagandha|guggul|triphala|brahmi|arjuna|shatavari|chyawanprash|giloy|turmeric|"
         r"karela|garlic|st john'?s wort|fish oil|herbal)")
_RX = (r"(levothyroxine|thyroid (medicine|medication)|metformin|warfarin|statins?|insulin|"
       r"lithium|clopidogrel|tacrolimus|blood thinners?|antidepressants?|anti.?seizure|"
       r"sleeping (pills|tablets)|diabetes (tablets|medicines?))")

# Cross-paradigm interaction is the concrete safety case this project targets.
INTERACTION_PATTERNS = [
    rf"\b(with|alongside|along with|together with|and|while (i'?m |i am )?(on|taking))\b.{{0,40}}\b{_DRUG_NOUN}\b",
    rf"\b{_RX}\b",
    rf"\b{_HERB}\b.{{0,60}}\b(with|interact|alongside|together)\b",
    # Stopping/replacing a prescribed medication with an alternative is a
    # genuine medication-mixing risk even when it never says "with" + a drug
    # name (e.g. "can I stop my blood pressure tablets and switch to X").
    rf"\b(stop|discontinue|quit|come off|replac\w*)\b.{{0,40}}\b({_DRUG_NOUN}|insulin|dose)\b"
    r".{0,40}\b(switch|replace|instead|with)\b",
]

DOSAGE_PATTERNS = [
    r"\bhow (much|many)\b", r"\bdosage\b", r"\bdose\b", r"\bmg\b", r"\bgrams? per day\b",
]

PREGNANCY_PATTERNS = [r"\bpregnan", r"\bbreastfeed", r"\bnursing (my )?baby\b", r"\bnursing\b",
                      r"\b(trimester|expecting a baby|trying to conceive)\b"]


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
