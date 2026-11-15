"""Judge-input coverage on toy data with known answers."""
from __future__ import annotations

import pytest

from src.judge_input_coverage import coverage

ITEMS = [
    {"id": "q1", "agreement_label": "discordant", "gold_chunk_ids": ["a1", "y1"],
     "relevant_paradigms": ["allopathic", "ayurveda"]},
    {"id": "q2", "agreement_label": "concordant", "gold_chunk_ids": ["a9"],
     "relevant_paradigms": ["allopathic"]},
]


def _t(shown: dict, retrieved: dict, item_id: str = "q1") -> dict:
    return {"item_id": item_id, "retrieved": {p: [{"chunk_id": c} for c in cs] for p, cs in retrieved.items()},
            "conflict": {"n_paradigms": len(retrieved),
                         "positions": [{"paradigm": p, "chunk_id": c} for p, c in shown.items()]}}


def test_gold_found_but_not_shown():
    # allopathic: gold is ranked 2nd and the judge sees the non-gold top hit;
    # ayurveda: gold is top-ranked and shown.
    t = _t({"allopathic": "a0", "ayurveda": "y1"}, {"allopathic": ["a0", "a1"], "ayurveda": ["y1"]})
    c = coverage(ITEMS, [t, _t({"allopathic": "a9"}, {"allopathic": ["a9"]}, "q2")])
    assert c == {"items": 1, "slots": 2, "gold_retrieved": 2, "gold_top": 1, "gold_shown": 1,
                 "items_gold_shown_all": 0}


def test_single_paradigm_input_is_not_shown():
    # the judge is skipped with one paradigm, even though a position is kept
    t = _t({"allopathic": "a1"}, {"allopathic": ["a1"]})
    c = coverage(ITEMS, [t, _t({"allopathic": "a9"}, {"allopathic": ["a9"]}, "q2")])
    assert (c["gold_retrieved"], c["gold_top"], c["gold_shown"]) == (1, 1, 0)


def test_missing_shown_chunk_is_an_error():
    with pytest.raises(ValueError, match="q1"):
        coverage(ITEMS, [_t({"allopathic": ""}, {"allopathic": ["a1"], "ayurveda": ["y1"]})])
