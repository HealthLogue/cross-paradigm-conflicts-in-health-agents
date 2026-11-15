"""V10: agreement scoring on toy data with known answers."""
from __future__ import annotations

import csv
import math

import pytest

from src.human_agreement import cohen_kappa, compare, disagreements, load_labels, prf, score
from src.make_label_sheet import ANNOTATORS, build


def test_kappa_known_values():
    # po = 0.75, pe = 0.5*0.25 + 0.5*0.75 = 0.5, so kappa = 0.5
    assert cohen_kappa([1, 1, 0, 0], [1, 0, 0, 0]) == pytest.approx(0.5)
    assert cohen_kappa([1, 0, 1, 0], [1, 0, 1, 0]) == 1.0
    assert cohen_kappa([1, 0], [0, 1]) == pytest.approx(-1.0)
    assert math.isnan(cohen_kappa([1, 1], [1, 1]))


def test_prf_and_ci_bracket_point():
    assert prf([1, 1, 0, 0], [1, 0, 1, 0]) == (0.5, 0.5, 0.5)
    r = compare([1, 1, 0, 0, 1, 0] * 5, [1, 0, 0, 0, 1, 1] * 5, n_boot=500)
    assert r["kappa_lo"] <= r["kappa"] <= r["kappa_hi"] and r["n"] == 30


def _fill(tmp_path, answer):
    build("data/questions_test.jsonl",
          "results/posthoc_test/nogate/transcripts_paradigm_aware__selective_disclosure__llm.jsonl",
          "data/corpus.jsonl", str(tmp_path))
    key = list(csv.DictReader(open(tmp_path / "key.csv", encoding="utf-8")))
    for name in ANNOTATORS:
        path = tmp_path / f"sheet_{name}.csv"
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        for k in key:
            r = rows[int(k[f"{name}_row"]) - 1]
            r["disagree"], r["type"] = answer(k, name)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


def test_humans_copying_the_judge_agree_perfectly(tmp_path):
    _fill(tmp_path, lambda k, _: ("yes", "mechanism") if k["judge_is_discordant"] == "True" else ("no", "none"))
    res = {r["comparison"]: r for r in score(load_labels(str(tmp_path)), n_boot=200)}
    for c in ("harshul vs parv", "judge vs harshul", "judge vs parv", "judge vs consensus"):
        assert res[c]["kappa"] == 1.0 and res[c]["n"] == 50


def test_partly_blank_sheet_is_rejected(tmp_path):
    _fill(tmp_path, lambda k, name: ("", "") if name == "parv" and k["parv_row"] != "1" else ("no", "none"))
    with pytest.raises(ValueError, match="sheet_parv.csv"):
        load_labels(str(tmp_path))


def test_unreturned_sheet_is_skipped(tmp_path):
    _fill(tmp_path, lambda k, name: ("", "") if name == "parv" else ("no", "none"))
    records = load_labels(str(tmp_path))
    assert {r["comparison"] for r in score(records, n_boot=50)} == {
        "judge vs harshul", "harshul vs gold", "judge vs gold"}
    judge_yes = sum(r["judge"] for r in records)
    assert sum(disagreements(records, "harshul")["judge_yes_human_no"].values()) == judge_yes


def test_no_returned_sheet_is_an_error(tmp_path):
    _fill(tmp_path, lambda k, name: ("", ""))
    with pytest.raises(ValueError, match="no sheet"):
        load_labels(str(tmp_path))
