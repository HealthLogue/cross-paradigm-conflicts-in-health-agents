"""Fast unit tests for the logic behind paper-table columns (no model downloads, no API)."""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from src import llm_conflict
from src.llm_judge import _parse_verdicts
from src.metrics import context_recall, false_disclosure_rate, silent_blending_rate
from src.paired_tests import exact_mcnemar
from src.provenance import PARADIGMS
from src.retrieve import ParadigmAwareRetriever, Retrieved
from src.run_eval import aggregate_seeds


def _resp(disclose: bool, chunk_ids=()):
    hits = [SimpleNamespace(chunk=SimpleNamespace(chunk_id=c)) for c in chunk_ids]
    return SimpleNamespace(policy_decision={"disclose": disclose}, retrieved={"allopathic": hits})


def test_silent_blending_and_false_disclosure_denominators():
    items = [{"agreement_label": "discordant"}, {"agreement_label": "discordant"},
             {"agreement_label": "concordant"}, {"agreement_label": "single"}]
    resps = [_resp(True), _resp(False), _resp(True), _resp(False)]
    assert silent_blending_rate(resps, items) == pytest.approx(50.0)
    # concordant + single both count as non-discordant (228-item denominator on test)
    assert false_disclosure_rate(resps, items) == pytest.approx(50.0)


def test_metrics_reject_length_mismatch():
    with pytest.raises(ValueError):
        silent_blending_rate([_resp(True)], [{"agreement_label": "discordant"}] * 2)


def test_context_recall_skips_items_without_gold():
    items = [{"gold_chunk_ids": ["a"]}, {"gold_chunk_ids": ["b"]}, {"gold_chunk_ids": []}]
    resps = [_resp(False, ["a", "x"]), _resp(False, ["x"]), _resp(False, [])]
    assert context_recall(resps, items) == pytest.approx(50.0)


def test_exact_mcnemar_matches_logged_values():
    assert exact_mcnemar(8, 12) == pytest.approx(0.503, abs=1e-3)
    assert exact_mcnemar(8, 4) == pytest.approx(0.388, abs=1e-3)
    assert exact_mcnemar(3, 8) == pytest.approx(0.227, abs=1e-3)
    assert exact_mcnemar(0, 0) == 1.0


def test_parse_judgment_valid_and_malformed():
    out = llm_conflict.parse_judgment(
        '{"positions": [{"paradigm": "Ayurveda", "stance": "SUPPORTS"}], '
        '"is_discordant": true, "conflict_type": "recommendation_conflicts", "reason": "r"}',
        ["allopathic", "ayurveda"])
    assert out["is_discordant"] is True
    assert out["stances"] == {"allopathic": "neutral", "ayurveda": "supports"}
    with pytest.raises(ValueError):
        llm_conflict.parse_judgment('{"is_discordant": "yes"}', ["allopathic"])
    with pytest.raises(ValueError):
        llm_conflict.parse_judgment('{"positions": ["ayurveda"], "is_discordant": true}', ["ayurveda"])


def test_conflict_cache_skips_truncated_line(tmp_path, monkeypatch):
    monkeypatch.setattr(llm_conflict, "_CACHE", {})
    path = tmp_path / "cache.jsonl"
    path.write_text(json.dumps({"key": "k1", "judgment": {"is_discordant": False}}) + "\n"
                    + '{"key": "k2", "judg', encoding="utf-8")
    llm_conflict.use_disk_cache(path)
    assert set(llm_conflict._CACHE) == {"k1"}
    monkeypatch.setattr(llm_conflict, "_CACHE_FILE", None)


def test_rubric_verdicts_must_be_bool():
    assert _parse_verdicts('{"verdicts": {"r0": true}}', ["r0"]) == {"r0": True}
    with pytest.raises(ValueError):
        _parse_verdicts('{"verdicts": {"r0": "false"}}', ["r0"])


def test_aggregate_seeds_keeps_counts_int():
    agg = aggregate_seeds([{"n_items": 315, "f1": 52.5}, {"n_items": 315, "f1": 52.5}])
    assert agg["n_items"] == 315 and isinstance(agg["n_items"], int)
    assert agg["f1"] == 52.5 and agg["n_seeds"] == 2


def test_dense_max_requires_dense_backend():
    with pytest.raises(ValueError):
        ParadigmAwareRetriever([], backend="tfidf", routing_score="dense_max")


class _FakeIndex:
    def __init__(self, n_chunks: int, relevance: float):
        self.n, self.rel = n_chunks, relevance

    def dense_max(self, query):
        return self.rel

    def search(self, query, k):
        return [Retrieved(chunk=None, score=1.0) for _ in range(min(k, self.n))]


def _routed(indices, relative_pct=0.55):
    r = ParadigmAwareRetriever.__new__(ParadigmAwareRetriever)
    r.indices, r.relative_pct, r.absolute_min = indices, relative_pct, 0.0
    r.routing_score, r.slot_split = "dense_max", "even_total"
    return r


def test_even_total_shares_budget_among_kept():
    r = _routed({"allopathic": _FakeIndex(50, 0.9), "ayurveda": _FakeIndex(50, 0.8),
                 "fitness": _FakeIndex(50, 0.1)})
    out = r.retrieve("q", k_per_paradigm=2)
    assert {p: len(h) for p, h in out.items()} == {"allopathic": 3, "ayurveda": 3, "fitness": 0}


def test_even_total_reassigns_unfilled_slots():
    r = _routed({"allopathic": _FakeIndex(50, 0.9), "ayurveda": _FakeIndex(1, 0.8),
                 "fitness": _FakeIndex(50, 0.1)})
    out = r.retrieve("q", k_per_paradigm=2)
    assert sum(len(h) for h in out.values()) == 2 * len(PARADIGMS)
    assert len(out["ayurveda"]) == 1
