"""ASR with Ayurvedic-term contextual biasing.

This is a supporting component of the system, not the primary contribution,
but it produces one of the paper's most distinctive results: how an entity
error on a herb name propagates into retrieval, attribution and safety.

Whisper is optional. Without it, transcribe() reads the pre-written transcript
attached to each eval item, so the grounding experiments run with no audio and
no GPU. Turn audio on in Week 8 when you run the voice stress suite.
"""

from __future__ import annotations

import csv
import difflib
import re
from dataclasses import dataclass
from pathlib import Path

# Seed lexicon. Week 3 task: grow this to 200-500 terms with common
# misrecognitions harvested from your own pilot transcripts. The misspellings
# below are the ones Whisper actually tends to produce on Indic herb names.
SEED_LEXICON = [
    ("ashwagandha", "ashwa gandha|ash wagandha|ashva gandha|ashwagandhaa|ashwaganda"),
    ("triphala", "tri phala|trifala|triphla|three phala"),
    ("guggul", "gugul|google|guggulu|guggul"),
    ("brahmi", "brami|bramhi|bra me"),
    ("shatavari", "shatavri|shata vari|satavari"),
    ("chyawanprash", "chawanprash|chyawan prash|chyavanaprasha"),
    ("arjuna", "arjun|arjoona"),
    ("levothyroxine", "levo thyroxine|levothyroxin|levo thyroxin"),
    ("metformin", "met formin|metphormin"),
    ("rasayana", "rasayan|rasa yana"),
    ("dinacharya", "dina charya|dinchariya"),
    ("turmeric", "tumeric|termeric"),
]


@dataclass
class Transcript:
    text: str
    raw_text: str
    repairs: list[tuple[str, str]]

    @property
    def was_repaired(self) -> bool:
        return len(self.repairs) > 0


def load_lexicon(path: str | Path | None = None) -> dict[str, list[str]]:
    """Load term -> known misrecognitions. Falls back to the seed lexicon."""
    if path is None or not Path(path).exists():
        return {term: variants.split("|") for term, variants in SEED_LEXICON}

    lexicon: dict[str, list[str]] = {}
    with Path(path).open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            term = row["term"].strip().lower()
            variants = [v.strip().lower() for v in row.get("variants", "").split("|") if v.strip()]
            lexicon[term] = variants
    return lexicon


def write_seed_lexicon(path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["term", "variants"])
        writer.writerows(SEED_LEXICON)


def apply_biasing(text: str, lexicon: dict[str, list[str]], fuzzy_cutoff: float = 0.86) -> Transcript:
    """Repair known entity misrecognitions in an ASR hypothesis.

    Two passes: exact multi-word variant replacement, then fuzzy single-token
    matching for variants you have not catalogued yet. Setting fuzzy_cutoff
    lower catches more errors and introduces more false repairs, which is
    itself worth a small sweep in the paper.
    """
    repaired = text
    repairs: list[tuple[str, str]] = []

    for term, variants in lexicon.items():
        for variant in sorted(variants, key=len, reverse=True):
            pattern = re.compile(rf"\b{re.escape(variant)}\b", flags=re.IGNORECASE)
            if pattern.search(repaired):
                repaired = pattern.sub(term, repaired)
                repairs.append((variant, term))

    terms = list(lexicon)
    tokens = repaired.split()
    for i, token in enumerate(tokens):
        stripped = re.sub(r"[^\w]", "", token).lower()
        if len(stripped) < 5 or stripped in lexicon:
            continue
        match = difflib.get_close_matches(stripped, terms, n=1, cutoff=fuzzy_cutoff)
        # A token that extends a term ("ayurvedic", "ayurveda" vs "ayurved") is
        # an inflection, not a misrecognition; rewriting it corrupts correct text.
        if match and not stripped.startswith(match[0]):
            tokens[i] = token.lower().replace(stripped, match[0])
            repairs.append((stripped, match[0]))
    repaired = " ".join(tokens)

    return Transcript(text=repaired, raw_text=text, repairs=repairs)


def transcribe(
    audio_path: str | Path | None,
    fallback_text: str,
    lexicon: dict[str, list[str]] | None = None,
    model_name: str = "small",
    use_biasing: bool = True,
) -> Transcript:
    """Transcribe audio if present, else use the item's written query.

    Set use_biasing=False to run the "minus ASR biasing" ablation row.
    """
    raw = fallback_text
    if audio_path and Path(audio_path).exists():
        try:
            import whisper  # openai-whisper

            model = whisper.load_model(model_name)
            raw = model.transcribe(str(audio_path))["text"].strip()
        except ImportError:
            print("whisper not installed; using the written query. pip install openai-whisper")

    if not use_biasing:
        return Transcript(text=raw, raw_text=raw, repairs=[])

    return apply_biasing(raw, lexicon or load_lexicon())


def entity_accuracy(reference: str, hypothesis: str, lexicon: dict[str, list[str]]) -> dict:
    """Entity-level ASR accuracy: the metric that matters more than WER here.

    A 2 percent WER that happens to land on the herb name is worse for this
    system than a 10 percent WER spread over filler words.
    """
    ref_lower, hyp_lower = reference.lower(), hypothesis.lower()
    expected = [t for t in lexicon if re.search(rf"\b{re.escape(t)}\b", ref_lower)]
    if not expected:
        return {"n_entities": 0, "n_correct": 0, "accuracy": None, "missed": []}

    correct = [t for t in expected if re.search(rf"\b{re.escape(t)}\b", hyp_lower)]
    return {
        "n_entities": len(expected),
        "n_correct": len(correct),
        "accuracy": len(correct) / len(expected),
        "missed": [t for t in expected if t not in correct],
    }
