# Benchmark paper plan + v2 build plan (proposed 2026-11-05)

**Status: proposal, not a decision.** Nothing here is measured. The 315-item
v1 labels are Workflow drafts with no human agreement yet
(`docs/annotation/AGREEMENT_PROTOCOL.md`). The Decision Log row in
`docs/MILESTONES.md` is marked PROPOSED until Harshul signs off.

## Why a separate benchmark paper

The system paper (AAAI workshop draft, `paper/`) introduces the pipeline and
the eval set together, so the eval set gets one subsection. The HL-Conflict
literature pass (`hl-conflict-research`, `literature/R2_SURVEY_AND_POSITIONING.md`)
found no English-language benchmark that labels conflicts *between health
paradigms* and scores what an agent should and should not say about them. This
repo already holds the most developed version of that asset: 315 frozen test
items, 16 dev items and a 710-chunk corpus from 481 sources with per-chunk
paradigm and evidence level. So the plan is: the benchmark becomes its own
paper, and the system paper cites it.

Novelty is limited to English-language work. CNKI/Wanfang/VIP (TCM–Western
integration) and Indian venues (AYUSH journals) have not been searched; the
paper must say so until they are.

## One-sentence claim (to be tested, not asserted)

When retrieved health evidence comes from paradigms that disagree, agents
blend it into one confident answer at a measurable rate. Making paradigm a
first-class retrieval field lowers that rate without raising false disclosure
or over-refusal, and the gap is largest where the paradigms apply different
evidentiary standards rather than disagreeing within one.

The last clause is the part a reviewer cannot get from a generic
knowledge-conflict benchmark, and it is the part v1 cannot test (see below).

## What v1 can and cannot support

| v1 fact | Consequence |
|---|---|
| 72 discordant items: 46 `evidence_level_gap`, 16 `recommendation_conflicts`, 10 `mechanism_differs` | Two-thirds of the novel class is ordinary evidence-quality disagreement. Per-type results for the other two types have n = 16 and 10, too small for a CI worth reporting |
| e.g. `disc_back_pain_b201`: Cochrane review vs yoga meta-analysis | Both sides argue under the same RCT standard. A reviewer will call it within-paradigm disagreement |
| No human labels, judge not validated, judge and lexical rubric disagree on which arm wins | No headline number is defensible yet |
| Safety escalation recall 50.7% on frozen set (`.spec-dev/requirements.md`) | A real finding about the current gate, not about the benchmark |

v1 stays frozen and is reported as-is, including its composition. It is not
rebalanced, relabelled in place, or used for any prompt or threshold choice.

## v2 build plan

Goal: a second test file, `data/questions_test_v2.jsonl`, written once and
frozen, plus a v2 dev file. v1 and v2 are always reported separately.

1. **Gate on the v1 agreement pass first.** Do not draft v2 until the
   `agreement_label` and `paradigm_clash` kappas exist. If `paradigm_clash`
   kappa is below 0.60 (threshold fixed in the protocol), the clash /
   within-standard split is not reliable enough to stratify v2 on, and step 3
   is redesigned before drafting.
2. **Schema change, additive only.** Add `paradigm_clash: yes|no|na` to
   discordant items and document it in `docs/PROVENANCE_SCHEMA.md`, validated in
   `src/build_evalset.py`. Existing fields keep their meaning (CLAUDE.md:
   never silently change what a metric measures).
3. **Target composition.** ~150 discordant items, ~50 per `disagreement_type`,
   with at least half of each type `paradigm_clash=yes`. Concordant,
   single-paradigm and safety-critical items are added only as needed to keep
   false-disclosure and over-refusal measurable (each paired metric needs
   enough negatives). Exact counts are fixed in a Decision Log row before
   drafting.
4. **Source coverage before items.** `recommendation_conflicts` and
   `mechanism_differs` with `paradigm_clash=yes` need real Ayurveda sources
   that state a recommendation or mechanism (classical text, AYUSH guidance),
   not consumer summaries. Check the corpus has them per topic before drafting;
   add sources rather than writing items the corpus cannot support.
5. **Fix known v1 defects in v2 drafting rules** (audit
   `docs/PILOT_LABEL_AUDIT_2026_11_02.md`): every `rubric_required` element must
   be entailed by a gold chunk; safety-critical does not imply discordant;
   different framing is not discordance; source type and evidence level must
   agree.
6. **WHO → fitness mapping.** Still a working mapping (Decision Log
   2026-10-20). Get sign-off, or report results with WHO chunks in and out.
7. **Drafting.** Same Workflow batch process as v1, with the rejection rate
   reported. Then both humans label all v2 discordant items blind with the
   same sheet tooling (`scripts/make_agreement_sheet.py --questions ... --tag
   agreement_v2`), adjudicate, and send Ayurveda items to a BAMS reviewer.
8. **Self-preference check.** The drafting model's family may be favoured by
   items it wrote. Report per-generator results split by drafting family, or
   have a second family draft a subset.
9. **Contamination check.** Items are author-written, but chunk text comes
   from public pages. Report a verbatim-overlap probe (prompt with a chunk
   prefix, check continuation) per generator.
10. **Release rights.** Classify each of the 481 sources: redistributable text
    vs link + offsets only. Consumer health pages almost certainly fall in the
    second group. Ship a fetch script and hash per chunk so others can rebuild
    the corpus. Write the data card (`docs/data_cards/`).

## Judge validation (before any judge number is a headline)

On the adjudicated agreement subset, collect human rubric scores for a fixed
set of system outputs (one per arm per item, generated once and stored). Report
judge–human agreement (kappa per rubric element, plus rank agreement between
arms). If the judge and humans disagree on which arm wins, the paper reports
human-scored results for that comparison and says the judge is not reliable
for it. The current lexical `rubric_score` stays as a reported baseline.

## Experiments (each maps to one table)

All metrics come from `src/metrics.py:compute_all`; paired metrics are always
reported together.

1. **Dataset table.** Counts per class × disagreement type × `paradigm_clash`,
   for v1 and v2 separately; human agreement per field with CIs; rejection rate.
2. **Main table.** Arms: `NoRetrieval`, `MergedRetriever` (generic RAG),
   `ParadigmAwareRetriever`, each × ≥3 generators from ≥2 families.
   Metrics: silent blending **with** false disclosure; conflict detection F1;
   paradigm attribution F1; citation precision/recall; unsupported-claim rate;
   safety escalation recall **with** over-refusal; rubric score (human-validated
   judge + lexical).
3. **Where it breaks.** Main metrics split by `paradigm_clash` and by
   `disagreement_type`. This tests the claim's last clause. If paradigm-aware
   retrieval helps equally on clash and within-standard items, the paper says
   the benefit is generic conflict handling, not paradigm awareness.
4. **Conflict-policy comparison** (existing `run_conflict_policies.sh`):
   disclose / prefer-higher-evidence / refuse, with disclosure burden.
5. **Spoken variant.** Same arms on `spoken_variant` through ASR, if the ASR
   study stays in scope for this paper; otherwise it stays in the system paper.

## Related work (from the HL-Conflict survey; cite, don't re-survey)

Knowledge-conflict benchmarks and typing (Cattan et al.; ConflictRAG; Khatri
et al. 2026 on CONFLICTS); health conflict and misinformation RAG (Gatto et
al. 2022; Kothari et al. 2026; MedRGB, Ngo et al.); rubric evaluation
(HealthBench); agents smoothing conflicts (Yu et al. 2026; Singha Roy et al.
2026); integrative-medicine QA in English. Every entry is agent-verified only;
a human reads the full text before camera-ready.

## Risks a reviewer will name

| Risk | Mitigation |
|---|---|
| "LLM-written items, LLM-checked labels" | Two-human kappa, adjudication, BAMS review, rejection rate, self-preference split |
| "Most 'paradigm conflicts' are evidence-quality gaps" | `paradigm_clash` field; v2 composition; experiment 3 reports both halves |
| "Judge is unvalidated" | Judge-validation section; human-scored fallback |
| "Corpus cannot be released" | Links + offsets + fetch script + hashes |
| "Endorses unproven treatments" | Ethics section: the benchmark rewards disclosure and evidence grading, not endorsement; safety items require escalation |
| "Only three paradigms, English only" | Stated as scope; TCM and non-English search listed as open |

## Venue

NeurIPS Datasets & Benchmarks or an ACL-family resource track. Pick after the
agreement pass, because the kappa result decides how strong the resource claim
is.

## Relation to HL-Conflict

HL-Conflict owns the seven-class conflict typing and the type-vs-action gap.
This repo owns paradigm-clash disclosure. If HL-Conflict sources its
paradigm-clash items from this benchmark, both repos need a Decision Log row
saying so. The repos are not merged.

## Critical path

Harshul + Parv label Pass A and B (153 items) → `compute_agreement.py` →
adjudicate → v2 Decision Log row fixing counts → v2 drafting + labelling →
freeze v2 → judge validation → runs.
