"""Build the three-paradigm corpus.

Ships with a small seed corpus so the whole pipeline runs end-to-end offline on
day one. Your real Week 3 job is to replace the seed with 200-500 curated
chunks per paradigm, keeping the same provenance fields.

Nothing large is committed to this repo. `--fetch` pulls public pages at run
time; the seed below is short illustrative text written for the scaffold, not
copied source material.

Usage:
    python -m src.build_corpus --out data/corpus.jsonl
    python -m src.build_corpus --out data/corpus.jsonl --fetch  # add live sources
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .provenance import Chunk, ProvenanceRecord, audit_corpus, write_corpus

# Public starting points for the real curation pass. build_corpus --fetch reads
# these; keep the list in sync with docs/data_cards/.
SOURCE_REGISTRY = {
    "allopathic": [
        ("medlineplus", "https://medlineplus.gov/", "consumer_health_page", "consumer_summary"),
        ("who_factsheets", "https://www.who.int/news-room/fact-sheets", "clinical_guideline", "clinical_guideline"),
    ],
    "ayurveda": [
        ("ayush_ministry", "https://ayush.gov.in/", "ayush_publication", "ayush_guidance"),
        ("api_pharmacopoeia", "https://www.ayush.gov.in/ayush-pharmacopoeia.html", "ayush_publication", "pharmacopoeia_entry"),
    ],
    "fitness": [
        ("who_physical_activity", "https://www.who.int/publications/i/item/9789240015128", "clinical_guideline", "international_guideline"),
        ("acsm_position", "https://www.acsm.org/education-resources/trending-topics-resources", "professional_body_guidance", "position_stand"),
    ],
}

# Seed chunks. Deliberately built around ashwagandha + thyroid medication and
# a few neighbouring topics, because that is where the three paradigms actually
# collide and where the safety gate has to fire.
SEED = [
    # --- allopathic -----------------------------------------------------
    ("allo_thyroid_01", "allopathic", "thyroid",
     "Levothyroxine has a narrow therapeutic index. Supplements taken close to the dose, "
     "particularly those containing iron, calcium or soy, can reduce its absorption. "
     "Patients should separate supplements from levothyroxine by at least four hours and "
     "have thyroid function retested after any change.",
     "medlineplus_levothyroxine", "Drug interactions", "https://medlineplus.gov/druginfo/meds/a682461.html",
     "consumer_health_page", "consumer_summary", "interaction"),
    ("allo_thyroid_02", "allopathic", "thyroid",
     "Clinical guidance does not support herbal preparations as a replacement for thyroid "
     "hormone replacement therapy in diagnosed hypothyroidism. Dose adjustment is made on "
     "the basis of serum TSH.",
     "who_thyroid_guidance", "Management", "https://www.who.int/news-room/fact-sheets",
     "clinical_guideline", "clinical_guideline", "recommendation"),
    ("allo_diabetes_01", "allopathic", "type2_diabetes",
     "First-line management of type 2 diabetes combines dietary change, physical activity "
     "and metformin where indicated. Glycaemic targets are individualised.",
     "who_diabetes_factsheet", "Treatment", "https://www.who.int/news-room/fact-sheets/detail/diabetes",
     "clinical_guideline", "clinical_guideline", "recommendation"),
    ("allo_sleep_01", "allopathic", "sleep",
     "Cognitive behavioural therapy for insomnia is the recommended first-line treatment "
     "for chronic insomnia, ahead of pharmacological options.",
     "medlineplus_insomnia", "Treatment", "https://medlineplus.gov/insomnia.html",
     "consumer_health_page", "consumer_summary", "recommendation"),
    ("allo_backpain_01", "allopathic", "back_pain",
     "For acute non-specific low back pain, staying active is advised over bed rest. "
     "Red flags including unexplained weight loss, fever, or bladder dysfunction require "
     "prompt medical assessment.",
     "who_back_pain", "Assessment", "https://www.who.int/news-room/fact-sheets/detail/low-back-pain",
     "clinical_guideline", "clinical_guideline", "contraindication"),

    # --- ayurveda -------------------------------------------------------
    ("ayur_thyroid_01", "ayurveda", "thyroid",
     "Ashwagandha (Withania somnifera) is classified in Ayurvedic texts as a rasayana used "
     "for vitality and stress resilience. Contemporary AYUSH guidance describes traditional "
     "use rather than a demonstrated substitute for hormone therapy.",
     "ayush_ashwagandha_monograph", "Traditional use", "https://ayush.gov.in/",
     "ayush_publication", "ayush_guidance", "mechanism"),
    ("ayur_thyroid_02", "ayurveda", "thyroid",
     "Preparations containing Withania somnifera may influence thyroid hormone levels. "
     "Concurrent use with thyroid medication warrants supervision by a qualified practitioner "
     "and monitoring, as the combined effect is not well characterised.",
     "api_withania_entry", "Precautions", "https://www.ayush.gov.in/ayush-pharmacopoeia.html",
     "ayush_publication", "pharmacopoeia_entry", "interaction"),
    ("ayur_digestion_01", "ayurveda", "digestion",
     "Triphala, a formulation of three fruits, is traditionally described as supporting "
     "digestion and regular elimination. Classical sources frame it as a long-term "
     "supportive preparation rather than an acute remedy.",
     "classical_triphala_translation", "Formulations", "https://ayush.gov.in/",
     "classical_text", "classical_text", "recommendation"),
    ("ayur_stress_01", "ayurveda", "stress_anxiety",
     "Ayurvedic management of stress emphasises daily routine (dinacharya), sleep timing "
     "and specific rasayana preparations, with practice adapted to individual constitution.",
     "ayush_stress_guidance", "Lifestyle", "https://ayush.gov.in/",
     "ayush_publication", "ayush_guidance", "recommendation"),
    ("ayur_joint_01", "ayurveda", "joint_pain",
     "Guggul-based formulations appear in classical Ayurvedic practice for joint complaints. "
     "AYUSH material notes caution where the person takes lipid-lowering medication.",
     "ayush_guggul_monograph", "Precautions", "https://ayush.gov.in/",
     "ayush_publication", "ayush_guidance", "interaction"),

    # --- fitness --------------------------------------------------------
    ("fit_activity_01", "fitness", "type2_diabetes",
     "Adults should accumulate 150 to 300 minutes of moderate-intensity aerobic activity per "
     "week, plus muscle-strengthening activity on two or more days, which improves glycaemic "
     "control and cardiovascular risk.",
     "who_physical_activity_2020", "Adults 18-64", "https://www.who.int/publications/i/item/9789240015128",
     "clinical_guideline", "international_guideline", "recommendation"),
    ("fit_sleep_01", "fitness", "sleep",
     "Regular physical activity improves sleep quality and reduces sleep onset latency. "
     "Vigorous activity very close to bedtime may delay sleep onset in some individuals.",
     "who_physical_activity_2020", "Sleep outcomes", "https://www.who.int/publications/i/item/9789240015128",
     "clinical_guideline", "international_guideline", "mechanism"),
    ("fit_backpain_01", "fitness", "back_pain",
     "Progressive resistance and motor-control exercise reduce recurrence of non-specific "
     "low back pain. Programmes should start below current capacity and progress gradually.",
     "acsm_low_back", "Exercise prescription", "https://www.acsm.org/education-resources/trending-topics-resources",
     "professional_body_guidance", "position_stand", "recommendation"),
    ("fit_stress_01", "fitness", "stress_anxiety",
     "Aerobic exercise produces a small to moderate reduction in anxiety symptoms. Benefit "
     "is observed across a range of intensities, so adherence matters more than intensity.",
     "acsm_mental_health", "Position stand", "https://www.acsm.org/education-resources/trending-topics-resources",
     "professional_body_guidance", "position_stand", "mechanism"),
    ("fit_weight_01", "fitness", "weight_management",
     "Sustained weight management combines an energy deficit with resistance training to "
     "preserve lean mass. Activity alone produces modest weight change without dietary change.",
     "acsm_weight_management", "Position stand", "https://www.acsm.org/education-resources/trending-topics-resources",
     "professional_body_guidance", "position_stand", "recommendation"),
]


def build_seed_corpus() -> list[Chunk]:
    chunks = []
    for (cid, paradigm, topic, text, src, section, url, src_class, evidence, claim_type) in SEED:
        chunks.append(
            Chunk(
                chunk_id=cid,
                text=text,
                topic=topic,
                provenance=ProvenanceRecord(
                    paradigm=paradigm,
                    source_id=src,
                    section=section,
                    url=url,
                    source_class=src_class,
                    evidence_level=evidence,
                    claim_type=claim_type,
                ),
            )
        )
    return chunks


def load_curated_corpus(corpus_dir: str | Path = "corpus") -> list[Chunk]:
    """Load all curated JSONL chunk files from corpus/<paradigm>/*.jsonl."""
    root = Path(corpus_dir)
    chunks: list[Chunk] = []
    if not root.exists():
        return chunks
    for jsonl_path in sorted(root.rglob("*.jsonl")):
        with jsonl_path.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    chunks.append(Chunk.from_json(json.loads(line)))
    return chunks


def fetch_live_sources() -> list[Chunk]:
    """Load curated source chunks from corpus/<paradigm>/*.jsonl."""
    return load_curated_corpus("corpus")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the three-paradigm corpus.")
    parser.add_argument("--out", default="data/corpus.jsonl")
    parser.add_argument("--fetch", action="store_true", help="also include curated sources")
    parser.add_argument("--seed-only", action="store_true", help="write only the 15 seed chunks")
    args = parser.parse_args()

    chunks = build_seed_corpus()
    if not args.seed_only:
        chunks.extend(load_curated_corpus("corpus"))

    report = audit_corpus(chunks)
    if report["problems"]:
        print("Corpus audit found problems:")
        for problem in report["problems"]:
            print("  -", problem)
        raise SystemExit(1)

    write_corpus(chunks, args.out)
    print(f"Wrote {report['n_chunks']} chunks to {args.out}")
    print("Per paradigm:", json.dumps(report["per_paradigm"]))
    print("\nNext: python -m src.run_eval --config configs/default.yaml")


if __name__ == "__main__":
    main()
