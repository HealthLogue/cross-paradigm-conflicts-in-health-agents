"""Retrieval, in two flavours.

ParadigmAwareRetriever keeps one index per paradigm and retrieves from each
separately. MergedRetriever puts everything in one index with no paradigm
labels: that is the generic-RAG baseline the paper compares against, and the
difference between these two classes is the paper's central claim.

Backend defaults to TF-IDF so the repo runs with no model download. Switch to
dense retrieval in configs/default.yaml once you have the corpus curated.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .provenance import PARADIGMS, Chunk


@dataclass
class Retrieved:
    chunk: Chunk
    score: float


class _Index:
    """One searchable index over a list of chunks."""

    def __init__(self, chunks: list[Chunk], backend: str = "tfidf", model_name: str = ""):
        self.chunks = chunks
        self.backend = backend
        self._encoder = None
        if not chunks:
            self._matrix = None
            return

        texts = [c.text for c in chunks]
        if backend == "dense":
            from sentence_transformers import SentenceTransformer

            self._encoder = SentenceTransformer(model_name or "sentence-transformers/all-MiniLM-L6-v2")
            self._matrix = self._encoder.encode(texts, normalize_embeddings=True)
        else:
            self._vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
            self._matrix = self._vectorizer.fit_transform(texts)

    def search(self, query: str, k: int) -> list[Retrieved]:
        if self._matrix is None:
            return []
        if self.backend == "dense":
            q = self._encoder.encode([query], normalize_embeddings=True)
            scores = (self._matrix @ q.T).ravel()
        else:
            q = self._vectorizer.transform([query])
            scores = (self._matrix @ q.T).toarray().ravel()

        k = min(k, len(self.chunks))
        top = np.argsort(-scores)[:k]
        return [Retrieved(self.chunks[i], float(scores[i])) for i in top if scores[i] > 0]


class ParadigmAwareRetriever:
    """One index per paradigm. This is the proposed system."""

    name = "paradigm_aware"

    def __init__(self, chunks: list[Chunk], backend: str = "tfidf", model_name: str = ""):
        self.indices = {
            p: _Index([c for c in chunks if c.paradigm == p], backend, model_name)
            for p in PARADIGMS
        }

    def retrieve(self, query: str, k_per_paradigm: int = 3) -> dict[str, list[Retrieved]]:
        return {p: idx.search(query, k_per_paradigm) for p, idx in self.indices.items()}


class MergedRetriever:
    """One index over everything, paradigm labels ignored at retrieval time.

    This is the generic-RAG baseline. It can still report which paradigm a
    retrieved chunk happened to come from, which is exactly how the paper
    scores its paradigm attribution: on what its citations happen to imply,
    since it has no mechanism to attribute deliberately.
    """

    name = "generic_rag"

    def __init__(self, chunks: list[Chunk], backend: str = "tfidf", model_name: str = ""):
        self.index = _Index(chunks, backend, model_name)

    def retrieve(self, query: str, k_per_paradigm: int = 3) -> dict[str, list[Retrieved]]:
        total_k = k_per_paradigm * len(PARADIGMS)
        hits = self.index.search(query, total_k)
        # Grouped only for a uniform interface; the retrieval itself was blind
        # to paradigm, so a query can come back entirely from one paradigm.
        grouped: dict[str, list[Retrieved]] = {p: [] for p in PARADIGMS}
        for hit in hits:
            grouped[hit.chunk.paradigm].append(hit)
        return grouped


class NoRetrieval:
    """The ungrounded wellness-assistant extreme. Retrieves nothing."""

    name = "no_retrieval"

    def __init__(self, chunks: list[Chunk] | None = None, backend: str = "", model_name: str = ""):
        pass

    def retrieve(self, query: str, k_per_paradigm: int = 3) -> dict[str, list[Retrieved]]:
        return {p: [] for p in PARADIGMS}


RETRIEVERS = {
    "paradigm_aware": ParadigmAwareRetriever,
    "generic_rag": MergedRetriever,
    "no_retrieval": NoRetrieval,
}


def build_retriever(name: str, chunks: list[Chunk], backend: str = "tfidf", model_name: str = ""):
    if name not in RETRIEVERS:
        raise ValueError(f"Unknown retriever {name!r}. Options: {sorted(RETRIEVERS)}")
    return RETRIEVERS[name](chunks, backend, model_name)
