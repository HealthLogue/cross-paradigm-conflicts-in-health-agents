"""NLI-backed entailment check, the Week 5 replacement for metrics.supports()'s
lexical-overlap proxy (see that function's docstring in src/metrics.py).

Lazy-imports sentence_transformers so the default CPU-only, no-model-download
harness experience (configs/default.yaml, src/metrics.py's lexical path) is
untouched unless a caller explicitly asks for this backend.
"""

from __future__ import annotations

import re
from functools import lru_cache

_MODEL_NAME = "cross-encoder/nli-deberta-v3-base"
_ENTAILMENT_LABEL = "entailment"
_CONTRADICTION_LABEL = "contradiction"
_ENTAILMENT_MARGIN = 0.0  # entailment logit must exceed both others by at least this much
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


def _split_sentences(text: str) -> list[str]:
    sentences = [s.strip() for s in _SENTENCE_SPLIT_RE.split(text) if s.strip()]
    return sentences or [text]


class NLIScorer:
    """Wraps a CrossEncoder NLI model. One instance per run_eval.py process.

    This model (like most off-the-shelf NLI models) is trained on short,
    single-sentence premise/hypothesis pairs. Feeding it a whole multi-
    sentence chunk as the premise against a one-sentence claim causes it to
    get "distracted" and predict neutral even when the premise literally
    contains the hypothesis verbatim as its first sentence -- confirmed
    empirically (see docs/experiments/log_template.md Table 1k) before
    this fix landed: a 1101-char, 174-token chunk whose exact first
    sentence was the claim scored entailment=-2.7 (neutral wins at 3.8);
    the identical sentence pair alone scores entailment=+4.4. So: split the
    chunk into sentences and max-pool -- entailed if ANY single sentence of
    the chunk entails the claim. Standard approach for applying sentence-
    level NLI models to paragraph-level grounding checks (cf. FactCC/
    SummaC-style faithfulness checking).
    """

    def __init__(self, model_name: str = _MODEL_NAME):
        from sentence_transformers import CrossEncoder

        self.model = CrossEncoder(model_name)
        id2label = self.model.config.id2label
        self._entailment_idx = next(i for i, label in id2label.items() if label == _ENTAILMENT_LABEL)
        self._contradiction_idx = next(
            i for i, label in id2label.items() if label == _CONTRADICTION_LABEL
        )
        self._cache: dict[tuple[str, str], bool] = {}
        self._contradiction_cache: dict[tuple[str, str], tuple[float, str, str]] = {}

    def supports(self, claim_text: str, chunk_text: str) -> bool:
        """True if any sentence of chunk_text (premise) entails claim_text (hypothesis)."""
        key = (chunk_text, claim_text)
        if key in self._cache:
            return self._cache[key]
        pairs = [(sentence, claim_text) for sentence in _split_sentences(chunk_text)]
        all_scores = self.model.predict(pairs)
        is_entailed = False
        for scores in all_scores:
            entailment_score = scores[self._entailment_idx]
            if all(
                entailment_score > scores[i] + _ENTAILMENT_MARGIN
                for i in range(len(scores))
                if i != self._entailment_idx
            ):
                is_entailed = True
                break
        self._cache[key] = is_entailed
        return is_entailed


    def max_contradiction(self, text_a: str, text_b: str) -> tuple[float, str, str]:
        """Strongest sentence-level contradiction between two passages.

        Same sentence-split + max-pool reasoning as supports(), applied to
        every cross pair in both directions (NLI is not symmetric). Returns
        (margin, premise, hypothesis) where margin is the contradiction logit
        minus the larger of the other two -- positive means contradiction is
        the argmax for that pair. The sentence pair is returned so a person
        can read what the detector actually fired on.
        """
        key = (text_a, text_b)
        if key in self._contradiction_cache:
            return self._contradiction_cache[key]
        sents_a, sents_b = _split_sentences(text_a), _split_sentences(text_b)
        pairs = [(a, b) for a in sents_a for b in sents_b]
        pairs += [(b, a) for a, b in pairs]
        all_scores = self.model.predict(pairs)
        best = (float("-inf"), "", "")
        for (premise, hypothesis), scores in zip(pairs, all_scores):
            others = max(scores[i] for i in range(len(scores)) if i != self._contradiction_idx)
            margin = float(scores[self._contradiction_idx] - others)
            if margin > best[0]:
                best = (margin, premise, hypothesis)
        self._contradiction_cache[key] = best
        self._contradiction_cache[(text_b, text_a)] = best
        return best


@lru_cache(maxsize=1)
def _default_scorer() -> NLIScorer:
    return NLIScorer()


def nli_supports(claim_text: str, chunk_text: str) -> bool:
    """Drop-in replacement for metrics.supports() with the same signature
    (claim_text, chunk_text) -> bool. Loads the model on first call.
    """
    return _default_scorer().supports(claim_text, chunk_text)


def nli_max_contradiction(text_a: str, text_b: str) -> tuple[float, str, str]:
    """Shares the cached model with nli_supports(). See NLIScorer.max_contradiction."""
    return _default_scorer().max_contradiction(text_a, text_b)
