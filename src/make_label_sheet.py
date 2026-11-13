"""Blind labelling sheets for the human check of the conflict judge (V08).

Each annotator sees what the judge saw for a test item: the question and,
per paradigm, the text of the one chunk the judge was shown (Q3: we test the
judge on its own inputs, not on the gold chunks). Everything that could steer
a label -- the judge's verdict and reason, the gold agreement label, the
question class, evidence levels, item and chunk ids -- stays in key.csv,
which annotators must not open until both sheets are back.

The source run is V15 (no gate, post-hoc, Table 1af): the only no-gate run
whose transcript records the chunk id the judge saw for each paradigm.

    python -m src.make_label_sheet   # writes data/labels/ (sheets, tool, key)

Annotators label in sheet_<name>.html (one file, no install) and send back
the CSV it downloads; data/labels/GUIDE.md is the instructions.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import random
from pathlib import Path

PARADIGMS = ("allopathic", "ayurveda", "fitness")
ANNOTATORS = ("harshul", "parv", "tanya")
TRANSCRIPTS = ("results/posthoc_test/nogate/"
               "transcripts_paradigm_aware__selective_disclosure__llm.jsonl")
# Vizuara asked for "all the ones you can manage from the 87 discordant
# items"; 30 + 10 + 10 keeps it to about two hours each while leaving enough
# non-discordant items to measure false alarms.
QUOTA = {"discordant": 30, "concordant": 10, "single": 10}
SEED = 13
SHEET_COLUMNS = ["row", "question", *PARADIGMS, "disagree", "type", "note"]


def _jsonl(path: str | Path) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()
            if line.strip()]


def pick_items(items: list[dict], quota: dict[str, int], seed: int) -> list[dict]:
    rng = random.Random(seed)
    picked = []
    for label in sorted(quota):
        pool = sorted((x for x in items if x["agreement_label"] == label), key=lambda x: x["id"])
        picked += rng.sample(pool, quota[label])
    return sorted(picked, key=lambda x: x["id"])


def build(items_path: str, transcripts_path: str, corpus_path: str, out_dir: str,
          seed: int = SEED, quota: dict[str, int] | None = None) -> None:
    items = pick_items(_jsonl(items_path), quota or QUOTA, seed)
    rows = {r["item_id"]: r for r in _jsonl(transcripts_path)}
    text = {c["chunk_id"]: c["text"] for c in _jsonl(corpus_path)}

    records = []
    for item in items:
        conflict = rows[item["id"]]["conflict"]
        shown = {p["paradigm"]: p for p in conflict["positions"]}
        if any("chunk_id" not in p for p in shown.values()):
            raise ValueError(f"{transcripts_path} does not record the chunk the judge saw")
        records.append({
            "item": item, "conflict": conflict, "shown": shown,
            "question": rows[item["id"]]["transcript"],
            "texts": {p: text[shown[p]["chunk_id"]] if p in shown else "" for p in PARADIGMS},
        })

    # Each annotator gets their own order, so neither can line up rows with
    # the other's sheet or with the id-sorted key.
    orders = {}
    for i, name in enumerate(ANNOTATORS):
        order = list(range(len(records)))
        random.Random(seed + 1 + i).shuffle(order)
        orders[name] = order

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name in ANNOTATORS:
        sheet = [{"row": n, "question": records[k]["question"], **records[k]["texts"],
                  "disagree": "", "type": "", "note": ""}
                 for n, k in enumerate(orders[name], start=1)]
        _write_csv(out / f"sheet_{name}.csv", SHEET_COLUMNS, sheet)
        _write_html(out / f"sheet_{name}.html", name, sheet)

    key = []
    for k, rec in enumerate(records):
        row = {"item_id": rec["item"]["id"]}
        row.update({f"{name}_row": orders[name].index(k) + 1 for name in ANNOTATORS})
        row.update({
            "agreement_label": rec["item"]["agreement_label"],
            "question_class": rec["item"]["question_class"],
            "topic": rec["item"]["topic"],
            "judge_is_discordant": rec["conflict"]["is_discordant"],
            "judge_conflict_type": rec["conflict"].get("conflict_type", ""),
            "judge_reason": rec["conflict"].get("reason", ""),
        })
        for p in PARADIGMS:
            pos = rec["shown"].get(p, {})
            row[f"{p}_chunk_id"] = pos.get("chunk_id", "")
            row[f"{p}_evidence_level"] = pos.get("evidence_level", "")
        row["source_transcripts"] = transcripts_path
        key.append(row)
    _write_csv(out / "key.csv", list(key[0]), key)


def _write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _write_html(path: Path, name: str, sheet: list[dict]) -> None:
    """One-file labelling tool: no install, no server. Answers are kept in the
    browser's localStorage as you go; "Download CSV" writes the same columns
    as sheet_<name>.csv, filled in."""
    data = json.dumps([{k: r[k] for k in ("row", "question", *PARADIGMS)} for r in sheet],
                      ensure_ascii=False).replace("</", "<\\/")
    path.write_text(
        _HTML.replace("__NAME__", name).replace("__ROWS__", data)
        .replace("__COLUMNS__", json.dumps(SHEET_COLUMNS))
        .replace("__PARADIGMS__", json.dumps(list(PARADIGMS))), encoding="utf-8")


_HTML = """<!doctype html><meta charset="utf-8">
<title>Labelling: __NAME__</title>
<style>
body{font:15px/1.45 system-ui,sans-serif;max-width:1200px;margin:0 auto;padding:0 1em 4em}
header{position:sticky;top:0;background:#fff;border-bottom:2px solid #444;padding:.6em 0;z-index:1}
section{border-bottom:1px solid #bbb;padding:.8em 0 1.2em}section.done h2:after{content:" \\2713";color:#2a7}
.q{font-size:16px}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:1em}
.src{background:#f4f4f4;padding:.2em .8em;border-radius:6px}h3{margin:.4em 0}
.ans{margin-top:.8em;display:flex;gap:1.5em;flex-wrap:wrap;align-items:center}
.ans input[type=text]{width:22em}button{font-size:15px;padding:.3em 1em}
details{background:#fffbe6;padding:.4em .8em;border-radius:6px;margin:.6em 0}
</style>
<header><b>Labelling sheet: __NAME__</b> &middot; <span id="progress"></span>
&middot; <button id="dl">Download CSV</button>
<details><summary>Rules (full guide with examples: GUIDE.md)</summary><ol>
<li>Label alone; judge only the text shown; don't look things up.</li>
<li>For each source: does it <b>support</b>, <b>oppose</b>, or say nothing about (<b>neutral</b>) the
exact action the user asked about?</li>
<li>Fewer than two sources take a position: <b>no</b>.</li>
<li>Otherwise, first that fits: <b>recommendation</b> (incompatible actions, or one advises against
what the other recommends); <b>evidence gap</b> (different conclusions on the same action and very
different strength of evidence); <b>mechanism</b> (clearly different approaches built on different
explanations, e.g. biomedical vs. dosha). None fits: <b>no</b>.</li>
<li>Same or compatible advice, same conclusion with different evidence, or only wording differs: <b>no</b>.</li>
<li>Unsure: pick the closest answer and write "unsure" in the note.</li></ol></details></header>
<main id="rows"></main>
<script>
const NAME = "__NAME__", ROWS = __ROWS__, COLUMNS = __COLUMNS__, PARADIGMS = __PARADIGMS__;
const TYPES = [["recommendation", "Recommendation"], ["evidence_gap", "Evidence gap"], ["mechanism", "Mechanism"]];
const store = "labels_" + NAME, saved = JSON.parse(localStorage.getItem(store) || "{}");
const esc = s => s.replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const main = document.getElementById("rows");
for (const r of ROWS) {
  const a = saved[r.row] || {disagree: "", type: "", note: ""};
  const boxes = PARADIGMS.map(p => `<div class="src"><h3>${p[0].toUpperCase() + p.slice(1)}</h3>
    <p>${r[p] ? esc(r[p]) : "<i>(no source)</i>"}</p></div>`).join("");
  const radio = (n, v, label) => `<label><input type="radio" name="${n}${r.row}" value="${v}"
    ${a[n] === v ? "checked" : ""}> ${label}</label>`;
  main.insertAdjacentHTML("beforeend", `<section id="r${r.row}"><h2>Row ${r.row} of ${ROWS.length}</h2>
    <p class="q"><b>Question:</b> ${esc(r.question)}</p><div class="grid">${boxes}</div>
    <div class="ans"><span><b>Disagree?</b> ${radio("disagree", "yes", "Yes")} ${radio("disagree", "no", "No")}</span>
    <span class="types"><b>Type:</b> ${TYPES.map(([v, l]) => radio("type", v, l)).join(" ")}</span>
    <label>Note <input type="text" name="note${r.row}" value="${esc(a.note)}"></label></div></section>`);
}
function read(row) {
  const s = document.getElementById("r" + row), pick = n => (s.querySelector(`input[name=${n}${row}]:checked`) || {}).value || "";
  const disagree = pick("disagree");
  return {disagree, type: disagree === "no" ? "none" : disagree ? pick("type") : "",
          note: s.querySelector(`input[name=note${row}]`).value.trim()};
}
function refresh() {
  let done = 0;
  for (const r of ROWS) {
    const a = read(r.row), s = document.getElementById("r" + r.row), ok = a.disagree === "no" || (a.disagree === "yes" && a.type);
    s.querySelector(".types").style.opacity = a.disagree === "no" ? .3 : 1;
    s.querySelectorAll(".types input").forEach(i => { i.disabled = a.disagree === "no"; });
    s.classList.toggle("done", !!ok); done += ok ? 1 : 0; saved[r.row] = a;
  }
  localStorage.setItem(store, JSON.stringify(saved));
  document.getElementById("progress").textContent = `${done} of ${ROWS.length} done`;
  return done;
}
main.addEventListener("input", refresh); refresh();
document.getElementById("dl").onclick = () => {
  const done = refresh();
  if (done < ROWS.length && !confirm(`${ROWS.length - done} rows are not finished. Download anyway?`)) return;
  const cell = v => /[",\\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
  const lines = [COLUMNS.join(",")].concat(ROWS.map(r => {
    const a = saved[r.row], full = Object.assign({}, r, a);
    return COLUMNS.map(c => cell(String(full[c] ?? ""))).join(",");
  }));
  const url = URL.createObjectURL(new Blob([lines.join("\\n") + "\\n"], {type: "text/csv"}));
  Object.assign(document.createElement("a"), {href: url, download: `sheet_${NAME}.csv`}).click();
};
</script>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--items", default="data/questions_test.jsonl")
    ap.add_argument("--transcripts", default=TRANSCRIPTS)
    ap.add_argument("--corpus", default="data/corpus.jsonl")
    ap.add_argument("--out", default="data/labels")
    ap.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args()
    build(args.items, args.transcripts, args.corpus, args.out, args.seed)


if __name__ == "__main__":
    main()
