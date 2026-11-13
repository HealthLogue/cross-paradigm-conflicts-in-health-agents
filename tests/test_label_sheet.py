"""V08: the blind labelling sheets are deterministic and hide the key."""
from __future__ import annotations

import csv
from itertools import combinations

from src.make_label_sheet import ANNOTATORS, PARADIGMS, SHEET_COLUMNS, build


def _build(out):
    build("data/questions_test.jsonl",
          "results/posthoc_test/nogate/transcripts_paradigm_aware__selective_disclosure__llm.jsonl",
          "data/corpus.jsonl", str(out))
    return {p.name: p.read_bytes() for p in sorted(out.iterdir())}


def _rows(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_rebuild_is_identical(tmp_path):
    assert _build(tmp_path / "a") == _build(tmp_path / "b")


def test_sheets_hide_the_key_and_differ_in_order(tmp_path):
    _build(tmp_path)
    key = _rows(tmp_path / "key.csv")
    hidden = {r["item_id"] for r in key} | {r["judge_reason"] for r in key}
    hidden |= {r[f"{p}_{f}"] for r in key for p in PARADIGMS for f in ("chunk_id", "evidence_level")}
    hidden.discard("")
    sheets = {}
    for name in ANNOTATORS:
        rows = _rows(tmp_path / f"sheet_{name}.csv")
        assert list(rows[0]) == SHEET_COLUMNS and len(rows) == len(key) == 50
        cells = [v for r in rows for v in r.values()]
        assert not any(h in c for h in hidden for c in cells)
        html = (tmp_path / f"sheet_{name}.html").read_text(encoding="utf-8")
        assert not any(h in html for h in hidden)
        sheets[name] = rows
    for a, b in combinations(ANNOTATORS, 2):
        assert [r["question"] for r in sheets[a]] != [r["question"] for r in sheets[b]]
        for r in key:  # every annotator's row of a key line shows the same item
            ra, rb = sheets[a][int(r[f"{a}_row"]) - 1], sheets[b][int(r[f"{b}_row"]) - 1]
            assert {k: ra[k] for k in ("question", *PARADIGMS)} == {k: rb[k] for k in ("question", *PARADIGMS)}
