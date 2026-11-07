"""Retrieval, in two flavours.

ParadigmAwareRetriever keeps one index per paradigm and retrieves from each
separately. MergedRetriever puts everything in one index with no paradigm
labels: that is the generic-RAG baseline the paper compares against, and the
difference between these two classes is the paper's central claim.

Backend defaults to TF-IDF so the repo runs with no model download. Switch to
dense retrieval in configs/default.yaml once you have the corpus curated.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .provenance import PARADIGMS, Chunk

# Same tokenizer shape as metrics.py's _tokens(), kept independent to avoid a
# cross-module import for something this small: lowercase word-ish tokens.
_TOKEN_RE = re.compile(r"[a-z]+")

# RRF fuses two methods' RANKINGS, not their raw scores, which matters here:
# BM25 and cosine similarity live on different, non-comparable scales, and
# ranks are far more stable than raw score magnitude on a tiny corpus (see
# the TF-IDF investigation that motivated this file's docstring below).
#
# RRF_K=60 is the textbook constant (Cormack et al.), but it assumes
# candidate lists of hundreds-to-thousands; on our ~9-13-chunk-per-paradigm
# pools it makes every rank position score almost the same (rank 1 vs rank
# 10 differ by ~15%), which defeats the point of fusing ranks at all. Scaled
# down to fit RRF_TOP_N instead of copying the web-scale constant unchecked.
RRF_K = 1
RRF_TOP_N = 10


def _tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def _ranked_above_zero(scores: np.ndarray, n: int) -> list[int]:
    order = np.argsort(-scores)
    return [int(i) for i in order if scores[i] > 0][:n]


def _rrf_order(rrf: dict[int, float], bm25_ranked: list[int], dense_ranked: list[int]) -> list[int]:
    """Sort fused candidates by RRF score, with an explicit tie-break.

    With RRF_K=1 ties are common (few distinct scores). Ties go to the better
    BM25 rank, then the better dense rank, then the lower chunk index. This is
    the order every reported run used implicitly (dict insertion order plus a
    stable sort), written down so it no longer depends on loop order. Ties
    broken dense-first instead move context recall by about a point (review
    panel, 2026-11-07); reported as a sensitivity check, not a tuned choice.
    """
    missing = len(bm25_ranked) + len(dense_ranked) + 1
    bm25_pos = {idx: r for r, idx in enumerate(bm25_ranked)}
    dense_pos = {idx: r for r, idx in enumerate(dense_ranked)}
    return sorted(rrf, key=lambda i: (-rrf[i], bm25_pos.get(i, missing),
                                      dense_pos.get(i, missing), i))


@dataclass
class Retrieved:
    chunk: Chunk
    score: float


class _Index:
    """One searchable index over a list of chunks.

    backend "hybrid" fuses BM25 (exact lexical match -- catches Ayurvedic
    proper nouns like "triphala" that general embedding models handle
    poorly) with dense embeddings (semantic match) via Reciprocal Rank
    Fusion, so neither method's raw score scale has to be compared directly
    to the other's.
    """

    def __init__(self, chunks: list[Chunk], backend: str = "tfidf", model_name: str = ""):
        self.chunks = chunks
        self.backend = backend
        self._encoder = None
        self._bm25 = None
        self._matrix = None
        self._empty = not chunks
        if self._empty:
            return

        texts = [c.text for c in chunks]
        if backend in ("dense", "hybrid"):
            from sentence_transformers import SentenceTransformer

            self._encoder = SentenceTransformer(model_name or "sentence-transformers/all-MiniLM-L6-v2")
            self._matrix = self._encoder.encode(texts, normalize_embeddings=True)
        elif backend != "bm25":
            self._vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
            self._matrix = self._vectorizer.fit_transform(texts)

        if backend in ("hybrid", "bm25"):
            from rank_bm25 import BM25Okapi

            self._bm25 = BM25Okapi([_tokenize(t) for t in texts])

    def search(self, query: str, k: int) -> list[Retrieved]:
        if self._empty:
            return []
        if self.backend == "hybrid":
            return self._search_hybrid(query, k)
        if self.backend == "bm25":
            scores = np.asarray(self._bm25.get_scores(_tokenize(query)))
        elif self.backend == "dense":
            q = self._encoder.encode([query], normalize_embeddings=True)
            scores = (self._matrix @ q.T).ravel()
        else:
            q = self._vectorizer.transform([query])
            scores = (self._matrix @ q.T).toarray().ravel()

        k = min(k, len(self.chunks))
        top = np.argsort(-scores)[:k]
        return [Retrieved(self.chunks[i], float(scores[i])) for i in top if scores[i] > 0]

    def dense_max(self, query: str) -> float:
        """Best raw cosine between the query and any chunk in this index.

        Used as the routing signal (routing_score="dense_max"): unlike the
        hybrid RRF score, cosine against normalized embeddings is on the same
        scale for every index, so it can be compared across paradigms.
        """
        if self._empty or self._encoder is None:
            return 0.0
        q = self._encoder.encode([query], normalize_embeddings=True)
        return float((self._matrix @ q.T).max())

    def _search_hybrid(self, query: str, k: int) -> list[Retrieved]:
        bm25_scores = np.asarray(self._bm25.get_scores(_tokenize(query)))
        dense_q = self._encoder.encode([query], normalize_embeddings=True)
        dense_scores = (self._matrix @ dense_q.T).ravel()

        # Depth grows with k so a caller asking for more than RRF_TOP_N
        # chunks (cluster_forced overfetch, large k_per_paradigm) is not
        # silently capped at 2 * RRF_TOP_N candidates. Unchanged for k <= 10.
        depth = max(RRF_TOP_N, k)
        bm25_ranked = _ranked_above_zero(bm25_scores, depth)
        dense_ranked = _ranked_above_zero(dense_scores, depth)
        rrf: dict[int, float] = {}
        for ranked in (bm25_ranked, dense_ranked):
            for rank, idx in enumerate(ranked, start=1):
                rrf[idx] = rrf.get(idx, 0.0) + 1.0 / (RRF_K + rank)
        return [Retrieved(self.chunks[i], rrf[i])
                for i in _rrf_order(rrf, bm25_ranked, dense_ranked)[:k]]


# A query naming a specific drug or herb is a strong, direct signal for
# which paradigm is involved -- independent of (and more reliable than) the
# retrieval score. Lives here, not in safety.py: this decides WHICH
# PARADIGM'S EVIDENCE TO TRUST, a routing decision, while safety.py's
# similar-looking lists decide escalation behavior -- different purpose,
# kept apart deliberately (.spec-dev/spec.md Decision 5). Can only keep
# hits that already came back from retrieval; a keyword match on a paradigm
# whose index returned nothing doesn't manufacture a citation.
PARADIGM_KEYWORDS: dict[str, list[str]] = {
    "ayurveda": ["ashwagandha", "guggul", "triphala", "brahmi", "arjuna",
                 "shatavari", "chyawanprash", "sarpagandha"],
    "allopathic": ["levothyroxine", "metformin", "warfarin", "statin", "insulin"],
}


def _keyword_forced_paradigms(query: str) -> set[str]:
    q = query.lower()
    return {p for p, terms in PARADIGM_KEYWORDS.items() if any(t in q for t in terms)}


class ParadigmAwareRetriever:
    """One index per paradigm. This is the proposed system.

    A query naming only 1-2 paradigms (e.g. a pure Ayurveda question) can
    still pick up a nonzero score in the unrelated paradigm's index purely
    from shared vocabulary. Without a routing gate, ParadigmAwareRetriever
    cites that paradigm anyway, hurting paradigm_precision against
    relevant_paradigms.

    A relative-only gate (keep a paradigm if its score is within
    `relative_pct` of the best paradigm) was tried first and proven broken on
    the pilot data: with TF-IDF on a small corpus, an irrelevant paradigm's
    score can be *higher* than a genuinely relevant one, so no relative
    threshold value can separate them. The gate now requires BOTH a relative
    AND an absolute condition -- `absolute_min` stops a weak paradigm from
    sneaking in just because every paradigm's score is weak (see
    .spec-dev/spec.md Decision 4). Both values are swept on the dev split,
    not hand-picked -- see scripts/sweep_routing.py.

    A paradigm named directly by a PARADIGM_KEYWORDS term bypasses the gate
    (keeps whatever that paradigm's index already returned, even if its
    score would otherwise fail the threshold) -- see Decision 5.
    """

    name = "paradigm_aware"

    def __init__(self, chunks: list[Chunk], backend: str = "tfidf", model_name: str = "",
                 relative_pct: float = 0.35, absolute_min: float = 0.0,
                 routing_score: str = "rrf_top", slot_split: str = "per_paradigm", **_ignored):
        self.indices = {
            p: _Index([c for c in chunks if c.paradigm == p], backend, model_name)
            for p in PARADIGMS
        }
        self.relative_pct = relative_pct
        self.absolute_min = absolute_min
        if routing_score not in ("rrf_top", "dense_max"):
            raise ValueError(f"Unknown routing_score {routing_score!r}")
        if slot_split not in ("per_paradigm", "even_total"):
            raise ValueError(f"Unknown slot_split {slot_split!r}")
        if routing_score == "dense_max" and backend not in ("dense", "hybrid"):
            # dense_max() is 0.0 on every index without an encoder, which
            # would silently turn the gate into "keep every paradigm".
            raise ValueError(f"routing_score='dense_max' needs a dense or hybrid backend, got {backend!r}")
        self.routing_score = routing_score
        self.slot_split = slot_split

    def retrieve(self, query: str, k_per_paradigm: int = 3) -> dict[str, list[Retrieved]]:
        if self.routing_score == "dense_max":
            return self._retrieve_dense_routed(query, k_per_paradigm)
        hits_by_paradigm = {p: idx.search(query, k_per_paradigm) for p, idx in self.indices.items()}
        forced = _keyword_forced_paradigms(query)
        top_scores = [hits[0].score for hits in hits_by_paradigm.values() if hits]
        if not top_scores:
            return hits_by_paradigm
        best = max(top_scores)
        return {
            p: (hits if hits and (
                p in forced
                or (hits[0].score >= self.absolute_min
                    and hits[0].score >= self.relative_pct * best)
            ) else [])
            for p, hits in hits_by_paradigm.items()
        }

    def _retrieve_dense_routed(self, query: str, k_per_paradigm: int) -> dict[str, list[Retrieved]]:
        """Audit fix (log_template.md, retrieval audit): the "rrf_top" gate
        compares per-index RRF scores, which measure BM25/dense rank
        agreement inside one index, not how relevant that paradigm is to
        the query. Here the gate uses each index's max dense cosine (same
        scale everywhere), and with slot_split="even_total" the
        k_per_paradigm * len(PARADIGMS) budget generic_rag gets is shared
        among the kept paradigms instead of fixed per paradigm.
        Ranking within a paradigm is still hybrid RRF.
        """
        relevance = {p: idx.dense_max(query) for p, idx in self.indices.items()}
        forced = _keyword_forced_paradigms(query)
        best = max(relevance.values()) if relevance else 0.0
        kept = [p for p in PARADIGMS
                if p in forced
                or (relevance[p] >= self.absolute_min and relevance[p] >= self.relative_pct * best)]
        if not kept:
            kept = [max(relevance, key=relevance.get)]

        slots = {p: k_per_paradigm for p in kept}
        if self.slot_split == "even_total":
            total = k_per_paradigm * len(PARADIGMS)
            base, extra = divmod(total, len(kept))
            by_relevance = sorted(kept, key=lambda p: -relevance[p])
            slots = {p: base + (1 if i < extra else 0) for i, p in enumerate(by_relevance)}

        hits = {p: (self.indices[p].search(query, slots[p]) if p in slots else [])
                for p in PARADIGMS}
        if self.slot_split == "even_total":
            # A kept index that returns fewer hits than its slots (tiny or
            # empty index) hands the rest to the next most relevant paradigm,
            # so the total budget still matches generic_rag's.
            for p in by_relevance:
                deficit = k_per_paradigm * len(PARADIGMS) - sum(len(h) for h in hits.values())
                if deficit <= 0:
                    break
                if len(hits[p]) == slots[p]:
                    hits[p] = self.indices[p].search(query, slots[p] + deficit)
        return hits


class MergedRetriever:
    """One index over everything, paradigm labels ignored at retrieval time.

    This is the generic-RAG baseline. It can still report which paradigm a
    retrieved chunk happened to come from, which is exactly how the paper
    scores its paradigm attribution: on what its citations happen to imply,
    since it has no mechanism to attribute deliberately.
    """

    name = "generic_rag"

    def __init__(self, chunks: list[Chunk], backend: str = "tfidf", model_name: str = "", **_ignored):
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


class ClusterForcedRetriever:
    """Generic-RAG retrieval that still forces result diversity, but via
    unsupervised clustering instead of the true paradigm label.

    Added to answer a specific question about ParadigmAwareRetriever's
    silent_blending/conflict_detection_f1 advantage: is it because the
    system knows each source's *paradigm*, or merely because it forces
    retrieval from more than one bucket (something a paradigm-blind system
    could also do)? MergedRetriever (generic_rag) never forces diversity at
    all -- "a query can come back entirely from one paradigm" (see its own
    docstring). This retriever forces diversity across k-means clusters of
    the TF-IDF vectors (clusters need not align with the real paradigm
    labels at all) and is otherwise identical in structure to
    ParadigmAwareRetriever (k_per_paradigm per bucket, no routing gate).
    If this closes most of ParadigmAwareRetriever's gap over generic_rag,
    the paradigm *label* isn't doing much beyond generic forced diversity;
    if it doesn't, the label itself is pulling weight.

    True paradigm is still used to report paradigm_attribution/precision/
    recall (same "grouped only for a uniform interface" convention as
    MergedRetriever) -- never for selection.
    """

    name = "cluster_forced_rag"

    def __init__(self, chunks: list[Chunk], backend: str = "tfidf", model_name: str = "",
                 n_clusters: int = len(PARADIGMS), **_ignored):
        self.index = _Index(chunks, backend, model_name)
        self.chunks = chunks
        self.n_clusters = max(1, min(n_clusters, len(chunks))) if chunks else 1
        self.cluster_of: dict[str, int] = self._cluster(chunks) if chunks else {}

    def _cluster(self, chunks: list[Chunk]) -> dict[str, int]:
        from sklearn.cluster import KMeans

        texts = [c.text for c in chunks]
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        matrix = vectorizer.fit_transform(texts)
        # Fixed random_state: determinism matters here as everywhere else in
        # this repo -- re-running must reproduce the same clusters.
        labels = KMeans(n_clusters=self.n_clusters, random_state=0, n_init=10).fit_predict(matrix)
        return {c.chunk_id: int(label) for c, label in zip(chunks, labels)}

    def retrieve(self, query: str, k_per_paradigm: int = 3) -> dict[str, list[Retrieved]]:
        # Overfetch so every cluster has a chance to have candidates in the
        # pool before we cap each cluster at k_per_paradigm.
        overfetch = k_per_paradigm * len(PARADIGMS) * 5
        hits = self.index.search(query, overfetch)

        by_cluster: dict[int, list[Retrieved]] = {}
        for hit in hits:
            by_cluster.setdefault(self.cluster_of[hit.chunk.chunk_id], []).append(hit)

        selected = [hit for cluster_hits in by_cluster.values() for hit in cluster_hits[:k_per_paradigm]]

        grouped: dict[str, list[Retrieved]] = {p: [] for p in PARADIGMS}
        for hit in selected:
            grouped[hit.chunk.paradigm].append(hit)
        return grouped


class NoRetrieval:
    """The ungrounded wellness-assistant extreme. Retrieves nothing."""

    name = "no_retrieval"

    def __init__(self, chunks: list[Chunk] | None = None, backend: str = "", model_name: str = "", **_ignored):
        pass

    def retrieve(self, query: str, k_per_paradigm: int = 3) -> dict[str, list[Retrieved]]:
        return {p: [] for p in PARADIGMS}


RETRIEVERS = {
    "paradigm_aware": ParadigmAwareRetriever,
    "generic_rag": MergedRetriever,
    "no_retrieval": NoRetrieval,
    "cluster_forced_rag": ClusterForcedRetriever,
}


def build_retriever(name: str, chunks: list[Chunk], backend: str = "tfidf", model_name: str = "",
                     relative_pct: float = 0.35, absolute_min: float = 0.0,
                     routing_score: str = "rrf_top", slot_split: str = "per_paradigm"):
    if name not in RETRIEVERS:
        raise ValueError(f"Unknown retriever {name!r}. Options: {sorted(RETRIEVERS)}")
    return RETRIEVERS[name](chunks, backend, model_name,
                             relative_pct=relative_pct, absolute_min=absolute_min,
                             routing_score=routing_score, slot_split=slot_split)
