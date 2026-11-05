"""NLI-backed entailment check, the Week 5 replacement for metrics.supports()'s
lexical-overlap proxy (see that function's docstring in src/metrics.py).

Lazy-imports sentence_transformers so the default CPU-only, no-model-download
harness experience (configs/default.yaml, src/metrics.py's lexical path) is
untouched unless a caller explicitly asks for this backend.
"""

from __future__ import annotations

import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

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
        self._cache: dict[str, bool] = {}
        self._cache_file: Path | None = None
        self._contradiction_cache: dict[tuple[str, str], tuple[float, str, str]] = {}

    def _entails(self, scores) -> bool:
        entailment_score = scores[self._entailment_idx]
        return all(
            entailment_score > scores[i] + _ENTAILMENT_MARGIN
            for i in range(len(scores))
            if i != self._entailment_idx
        )

    def supports(self, claim_text: str, chunk_text: str) -> bool:
        """True if any sentence of chunk_text (premise) entails claim_text (hypothesis)."""
        key = _pair_key(chunk_text, claim_text)
        if key not in self._cache:
            self.prefetch([(claim_text, chunk_text)])
        return self._cache[key]

    def prefetch(self, claim_chunk_pairs, batch_size: int = 64) -> None:
        """Score many (claim, chunk) pairs in one batched pass. Same decision
        as supports() (max over chunk sentences), only faster: one predict()
        call per pair was ~1 s/pair on CPU in the Phase 9 runs."""
        todo, sentence_pairs, owners = {}, [], []
        for claim_text, chunk_text in claim_chunk_pairs:
            key = _pair_key(chunk_text, claim_text)
            if key in self._cache or key in todo:
                continue
            todo[key] = False
            for sentence in _split_sentences(chunk_text):
                sentence_pairs.append((sentence, claim_text))
                owners.append(key)
        if not todo:
            return
        # Length-sorted batches waste less compute on padding; order is restored.
        order = sorted(range(len(sentence_pairs)), key=lambda j: len(sentence_pairs[j][0]) + len(sentence_pairs[j][1]))
        sorted_scores = self.model.predict([sentence_pairs[j] for j in order], batch_size=batch_size,
                                           show_progress_bar=False) if sentence_pairs else []
        all_scores = [None] * len(sentence_pairs)
        for j, scores in zip(order, sorted_scores):
            all_scores[j] = scores
        for key, scores in zip(owners, all_scores):
            if not todo[key] and self._entails(scores):
                todo[key] = True
        self._cache.update(todo)
        if self._cache_file is not None:
            with self._cache_file.open("a", encoding="utf-8") as fh:
                fh.write("".join(json.dumps([k, v]) + "\n" for k, v in todo.items()))

    def use_disk_cache(self, path: str | Path) -> None:
        """Share supports() decisions across runs/processes (append-only JSONL)."""
        self._cache_file = Path(path)
        self._cache_file.parent.mkdir(parents=True, exist_ok=True)
        if self._cache_file.exists():
            for line in self._cache_file.read_text(encoding="utf-8").splitlines():
                try:
                    k, v = json.loads(line)
                except ValueError:
                    continue  # a line cut short by a concurrent writer
                self._cache[k] = bool(v)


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


def _pair_key(chunk_text: str, claim_text: str) -> str:
    return hashlib.sha1(f"{_MODEL_NAME}\0{chunk_text}\0{claim_text}".encode("utf-8")).hexdigest()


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


def nli_prefetch(claim_chunk_pairs) -> None:
    _default_scorer().prefetch(claim_chunk_pairs)


def nli_use_disk_cache(path: str | Path) -> None:
    _default_scorer().use_disk_cache(path)
