# Vizuara review (2026-11-10): checklist

Source: Vizuara's review of the repo and `paper/main.pdf` at `master` `9a542e4`.
Deadlines: push for Vizuara's final review by **16 Nov**; submit on EasyChair on
**18-19 Nov** (hard deadline 20 Nov); Springer camera-ready **8 Jan** if accepted.

## How we track this file

- Work the tasks **in the order listed**. A task starts only when everything in its
  "Depends on" line is ticked.
- One commit = one PR (stacked when dependent). The commit that does a task also ticks
  its box here and writes its branch name on the `Status` line. The PR number is filled in
  by the next commit that touches this file.
- A box is ticked only when every "Done when" check passes.
- Paper tasks always verify with a clean build:
  `cd paper && rm -f main.bbl && latexmk -C && latexmk -pdf -interaction=nonstopmode main.tex`.
  It must exit 0, with no `!` errors and no undefined citations or references. Record the
  page on which the main text ends.
- Any number added to the paper must already be in `docs/experiments/log_template.md`.
- No paid run without Harshul's explicit OK (cap $2 per run). The frozen test file is
  never edited.

## Progress

| Phase | Tasks | Done |
|---|---|---|
| 0. Decisions | Q1-Q4 | 0/4 |
| 1. Format and figure | V01-V04 | 0/4 |
| 2. Small content fixes | V05-V07 | 0/3 |
| 3. Human validation | V08-V11 | 0/4 |
| 4. Reframe around no gate | V12-V17 | 0/6 |
| 5. Reproducibility release | V18-V20 | 0/3 |
| 6. Framing: track, safety, title | V21-V23 | 0/3 |
| 7. Writing and length | V24-V27 | 0/4 |
| 8. Hand-off | V28-V30 | 0/3 |

---

## Phase 0: decisions (Harshul)

- [ ] **Q1. Paid runs, about $1.10 total, cap $2 each.** (a) Re-run no gate with all the review fixes (V15). (b) The "− evidence-level" ablation on no gate (V16). Answer: yes to both / (a) only / neither.
- [ ] **Q2. Title.** (a) Vizuara's suggested title, without "voice" (recommended). (b) Keep the current title and add the TTS→Whisper experiment (V23b).
- [ ] **Q3. What the human annotators see** (V08). (a) The exact per-paradigm chunks the judge saw in the main-system run; this tests the judge (recommended). (b) The gold chunks; this tests the labels.
- [ ] **Q4. Where the caches and transcripts go** (V18). (a) Committed to git, about 110 MB. (b) Attached to a GitHub release, with a download script.

---

## Phase 1: format and figure

### [ ] V01. Build as camera-ready (single blind, authors visible)
- **Vizuara:** "W3PHIAI is single blind ... remove the submission option from the documentclass line so it reads exactly like the kit's CameraReady2027.tex."
- **Verified:** `paper/main.tex` line 4 is `\documentclass[letterpaper,submission]{article}`. The PDF shows "Anonymous submission" and the anonymized-manuscript footnote. Line 5 already loads `\usepackage{aaai2027}` as a plain package.
- **Change:** line 4 becomes `\documentclass[letterpaper]{article}`. Update the comments at line 3 and lines 796-798, which describe the submission option.
- **Done when:** clean build passes; page 1 shows all three authors with affiliation and email; there is no "Anonymous submission" or anonymized footnote; the Acknowledgments section appears; main-text end page recorded.
- **Cost / owner:** free / Devin. **Depends on:** none.
- **Status:**

### [ ] V02. Figure 1: lexicon size
- **Vizuara:** "Figure 1 says the lexicon has about 400 terms, but the text says 217 and the lexicon file in the repo has about 218."
- **Verified:** `paper/figures/fig1_architecture.tex` line 51 reads `$\sim$400-term lexicon`. `data/lexicon/ayurveda_terms.csv` has 218 lines = 1 header + **217 terms**, so the text (line 301) is right.
- **Change:** figure text becomes "217-term lexicon".
- **Done when:** clean build passes; the number on the figure matches the text and `wc -l` minus 1.
- **Cost / owner:** free / Devin. **Depends on:** V01.
- **Status:**

### [ ] V03. Figure 1: baselines box lists only what we ran
- **Vizuara:** "Figure 1 also lists a no retrieval baseline that doesn't appear anywhere in the results."
- **Verified:** figure line 121 reads "No-retrieval LLM". A run exists (`results/phase9/main_openai_no_retrieval`), but with no chunks its silent blending is 100 by construction, so it tells a reader nothing.
- **Change:** remove that line. The box lists exactly the rows of the main results table, with the names fixed in V12 (generic RAG; paradigm-aware no gate; RRF gate; dense gate). If V12 isn't done yet, use the current names and revisit in V12.
- **Done when:** every system named in the figure appears in a results table, and every row of the main table appears in the figure.
- **Cost / owner:** free / Devin. **Depends on:** V02.
- **Status:**

### [ ] V04. Figure 1: router and voice boxes match what we ran
- **Vizuara:** "Please make the figure match what you actually ran."
- **Verified:** the router box (figure line 54) says "claim-type tagging, relevance scoring". Claim type is not used for routing anywhere in `src/retrieve.py`. The ASR box names Whisper, and TTS is drawn, but neither is evaluated.
- **Change:** router box becomes "per-paradigm search (+ optional gate)". The voice stages are marked "not evaluated" inside the figure, or removed if Q2 = (a).
- **Done when:** every box describes code that ran in the reported experiments, or is visibly marked not evaluated; caption updated to match.
- **Cost / owner:** free / Devin. **Depends on:** V03, Q2.
- **Status:**

## Phase 2: small content fixes

### [ ] V05. One table for the question counts (72 vs 87)
- **Vizuara:** "The test set has 72 discordant items by question class but 87 discordant by agreement label. Explain this once ... with a small table and then use one number consistently."
- **Verified:** cross-tab of `data/questions_test.jsonl` (read only): discordant class 72 (all labelled discordant); safety-critical 73 = 16 concordant + 15 discordant + 42 single; concordant class 65; single-paradigm 105. Agreement label: 87 discordant, 81 concordant, 147 single. Lines 273-278 explain this in prose only.
- **Change:** add a class × agreement-label table to §Evaluation set and cut the prose to one sentence. Every later count uses 87 / 228 (81 + 147). Grep for "72" to make sure it appears only in the table.
- **Done when:** clean build passes; the table's numbers reproduce from a committed one-liner (in the commit message or the log); no stray 72.
- **Cost / owner:** free / Devin. **Depends on:** V01.
- **Status:**

### [ ] V06. Remove the silent-arbitration paragraph
- **Vizuara:** "the paragraph about the silent arbitration policy describes a row that isn't in the table. Just remove it."
- **Verified:** `main.tex` lines 611-617; Table 3 has only no-check / always / selective rows.
- **Change:** delete the paragraph. The post-hoc section keeps its one clause saying the policy is now implemented.
- **Done when:** no sentence refers to a policy row that isn't in Table 3.
- **Cost / owner:** free / Devin. **Depends on:** V05.
- **Status:**

### [ ] V07. Dev-set size in Limitations
- **Vizuara:** "The dev set is only 16 items, and all thresholds were picked on it. Mention this in the limitations."
- **Verified:** Limitations (lines 686-753) doesn't mention it. The dev set (`data/questions.jsonl`) has 16 items, 7 of them discordant. It picked the RRF thresholds, B's 0.55, and the judge prompt.
- **Change:** one Limitations bullet listing what was chosen on dev, and the risk that comes with that.
- **Done when:** the bullet is present and its numbers match the data files.
- **Cost / owner:** free / Devin. **Depends on:** V06.
- **Status:**

## Phase 3: human validation of the conflict judge

### [ ] V08. Build the blind labelling sheet
- **Vizuara:** "If you and Parv each independently label around 50 test items, including all the ones you can manage from the 87 discordant items, and then compare your labels with each other (Cohen's kappa) and with the judge ... If you only do one thing from this list, do this one."
- **Verified:** there are no human labels anywhere (`data/labels/` has only `.gitkeep`).
- **Change:** new script `src/make_label_sheet.py`. It picks 50 test items with a fixed seed: 30 discordant, 10 concordant, 10 single (by agreement label). For each item it shows the question and, per paradigm, the chunk(s) chosen in Q3, with chunk text and paradigm only. It hides the judge output, gold label, class, evidence level and item id behind a shuffled key. Output: `data/labels/sheet_harshul.csv`, `data/labels/sheet_parv.csv` (same items, each in its own shuffled order), `data/labels/key.csv`, and a one-page labelling guide based on the judge prompt's definition of disagreement.
- **Done when:** the script is deterministic (re-run gives identical files); a test checks that no hidden field leaks into a sheet; the guide is reviewed by Harshul.
- **Cost / owner:** free / Devin. **Depends on:** Q3.
- **Status:**

### [ ] V09. Label independently
- **Change:** Harshul and Parv each fill their own sheet, without talking to each other, and send it back as CSV. Columns: `disagree` (yes/no), `type` (recommendation / mechanism / evidence gap / none), optional `note`.
- **Done when:** both sheets are complete for all 50 rows and committed unchanged.
- **Cost / owner:** about 2 hours each / Harshul + Parv. **Depends on:** V08.
- **Status:**

### [ ] V10. Score agreement
- **Change:** new script `src/human_agreement.py`. It reports Cohen's kappa (Harshul vs Parv); kappa, precision, recall and F1 of the judge vs each human and vs the human consensus (items where both agree); and each human vs the gold `agreement_label`. All with 2000-sample bootstrap 95% CIs and n shown. Log as a new table in `docs/experiments/log_template.md` with the command line.
- **Done when:** the script has a unit test on a toy example with known kappa; the log entry is written; the numbers are reported whatever they show.
- **Cost / owner:** free / Devin. **Depends on:** V09.
- **Status:**

### [ ] V11. Human agreement in the paper
- **Change:** a short subsection with a table of V10's numbers. The Limitations bullet "judge not validated against humans" becomes the measured result plus its limits: 2 annotators, neither a clinician, 50 items. Abstract and conclusion mention it in one clause.
- **Done when:** clean build passes; every number traces to the V10 log entry.
- **Cost / owner:** free / Devin. **Depends on:** V10, V14.
- **Status:**

## Phase 4: reframe around the no-gate system

### [ ] V12. Rename the systems; fix the timeline sentence
- **Vizuara:** "You also ran the no gate control before seeing test results."
- **Verified, and this is a correction:** `configs/api_openai_nogate.yaml` was added on 2026-11-06 (Table 1x, commit `21c9a8c`), *after* the Phase 9 test result on 2026-11-05 (`d963abd`). Its motivation used test-split retrieval counts. It was fixed before its own test run (Table 1z) and has no tuned parameter. Paper lines 487-490 ("before looking at any test result for either") are wrong and caused the misreading. There is also a name clash: the paper's "Strategy A" = the RRF gate, while the log's "Option A" = no gate.
- **Change:** use these names everywhere: **generic RAG**, **paradigm-aware (no gate)**, **RRF gate**, **dense gate**. Rewrite the timeline sentence to give the dates above. Add a note to the experiment log that maps the old names to the new ones.
- **Done when:** grep finds no "Strategy A/B" or "Option A/B" left in the paper; the timeline sentence matches the git history.
- **Cost / owner:** free / Devin. **Depends on:** V07.
- **Status:**

### [ ] V13. Make no gate the main paradigm-aware row
- **Vizuara:** "I'd make the no gate version the main paradigm aware system ... and keep Strategy B and the RRF diagnosis as the lesson learned ... the point that retrieval scores from separate indexes can't be compared directly is a genuinely useful takeaway ... keep that front and centre."
- **Verified numbers (frozen test, seed 0; all already logged in Tables 1z/1ab, McNemar computed today with `src/paired_tests.py`):**
  - generic RAG 45.8 / 62.1 / 10.5 / 86.8 / 89.5 (conflict F1 / silent blending / false disclosure / paradigm F1 / context recall);
  - no gate 51.7 / 57.5 / 8.3 / 88.7 / 83.5;
  - dense gate 52.5 / 57.5 / 7.5 / 88.4 / 84.1;
  - RRF gate 47.1 / 63.2 / 7.5 / 83.1 / 79.0.
  - No gate vs generic RAG: discordant 13 vs 9 (p = 0.52), false alarms on 228 items 6 vs 11 (p = 0.33).
  - No gate vs dense gate: 1 vs 1 (p = 1.0), false alarms 2 vs 0 (p = 0.5).
- **Change:** the main table (Table 1) gets four rows in that order, with bootstrap CIs; the no-gate CIs come from `results/audit_test/nogate/metrics.csv`. Add the no-gate McNemar results to the log. The text claims: per-paradigm search with a shared 6-slot budget, no gate, is ahead of generic RAG in direction on every conflict metric, not significantly; a correctly scored gate adds almost nothing; the RRF gate failed because scores from separate indexes aren't comparable (the main lesson, moved up into the intro and contributions). The post-hoc label moves to its accurate scope: no gate is less post hoc than the dense gate, but neither is pre-registered.
- **Done when:** clean build passes; every number is in the log; the McNemar commands are recorded in the log.
- **Cost / owner:** free / Devin. **Depends on:** V12.
- **Status:**

### [ ] V14. Restructure the routing section as the lesson learned
- **Change:** §"Comparing two routing strategies" becomes §"Why the first gate failed": RRF scores aren't comparable across indexes (AUROC 0.71 test / 0.63 dev vs dense 0.88 dev), with the dense gate as the check that a sensible gate adds nothing over no gate. Remove repeated claims that now belong to V13.
- **Done when:** each fact appears in exactly one section; clean build passes.
- **Cost / owner:** free / Devin. **Depends on:** V13.
- **Status:**

### [ ] V15. (Paid) No gate re-run with all review fixes
- **Why:** Table 1ae (post hoc after the review fixes) covers the dense gate and generic RAG only. Without this run, the main system is the only row without the fixes.
- **Change:** run `configs/api_openai_nogate.yaml` on the frozen test, 1 seed, current code, `--budget-usd 2`, in the same setup as Table 1ae. Log it as Table 1af next to 1ae, with McNemar vs generic RAG post-fix. Add the row to the paper's post-hoc table.
- **Done when:** the run finishes with 0 judge errors; spend is logged; the row is reported whatever it shows.
- **Cost / owner:** about $0.55 / Devin. **Depends on:** Q1, V13.
- **Status:**

### [ ] V16. (Paid) Evidence-level ablation on no gate
- **Vizuara:** "The ablations were only run on Strategy A. If you can rerun the evidence level ablation on the main system, great."
- **Change:** no gate + `--no-evidence-level`, frozen test, 1 seed, current code, cap $2. Log it next to V15, with McNemar vs V15.
- **Done when:** run logged; Appendix ablation table updated with a column or row saying which retriever each ablation used.
- **Cost / owner:** about $0.55 / Devin. **Depends on:** Q1, V15.
- **Status:**

### [ ] V17. Ablation wording and conclusion
- **Vizuara:** "Removing the evidence level field slightly improved silent blending, so the paper shouldn't imply that the evidence tiers help disclosure." and "The conclusion says paradigm aware retrieval came out consistently ahead ... soften this to say the direction is consistent but not yet significant, and that a larger discordant set is needed."
- **Verified:** lines 672-684 already say the ablation ran on the RRF gate and that there is "no evidence that the field helps". Conclusion line 784 says "consistently ahead". The contributions, the method and the judge input still present the evidence level in a way that can read as helping detection.
- **Change:** state once that the evidence level is kept for provenance and for the disclosure text, and that it does not improve detection (cite V16, or the old run if Q1 = no). Rewrite the conclusion sentence as Vizuara suggests, and add the needed sample size (about 10 times the 87 discordant items).
- **Done when:** grep shows no claim that the evidence level improves detection or disclosure; clean build passes.
- **Cost / owner:** free / Devin. **Depends on:** V16 (or Q1 = no).
- **Status:**

## Phase 5: reproducibility release

### [ ] V18. Release the cached judge replies and transcripts
- **Vizuara:** "Please also release the cached judge replies with the code ... it makes the results reproducible without new API calls."
- **Verified:** on the VM, not in git: judge caches `results/phase9/conflict_judge_cache.jsonl` 16 MB, `results/step2_dev/` 14 MB, `results/posthoc_test/judge_cache_{B,generic}.jsonl` 17 MB each, and NLI caches of about 0.8 MB each. Transcripts total 46 MB, gitignored by `results/**/transcripts_*.jsonl`. A scan for key patterns finds no secrets. Chunk text inside them is already public in `data/corpus.jsonl`. The judge cache alone isn't enough: the tables also need generator outputs, so the transcripts go too.
- **Change:** release exactly the files behind each paper table (the list goes in `results/RELEASE_MANIFEST.md`, with a SHA-256 per file), using Q4's method. Update `.gitignore` only for the released paths.
- **Done when:** the manifest lists every file, and every paper table maps to its files.
- **Cost / owner:** free / Devin. **Depends on:** Q4, V16.
- **Status:**

### [ ] V19. Recompute every table offline
- **Change:** new script `scripts/recompute_tables.sh`. It runs `src.metrics`, `src.paired_tests` and `src.validate_judge_rules` on the released files only, with no network and no API keys.
- **Done when:** on a fresh clone with keys unset, the script reproduces every conflict number in the paper exactly (diff against the log = empty).
- **Cost / owner:** free / Devin. **Depends on:** V18.
- **Status:**

### [ ] V20. Update the reproducibility limitation and README
- **Change:** remove the "Full reproducibility requires new API calls" bullet; add one sentence pointing to `scripts/recompute_tables.sh`; README gets the same command.
- **Done when:** clean build passes.
- **Cost / owner:** free / Devin. **Depends on:** V19.
- **Status:**

## Phase 6: framing (special track, safety, title)

### [ ] V21. Special-track framing
- **Vizuara:** "Since the special track is on agentic biomedical and clinical workflows, add a sentence or two in the introduction ... It's an agent that retrieves, checks, discloses and escalates."
- **Verified:** "agentic" does not appear anywhere in `main.tex`.
- **Change:** 1-2 sentences in the intro, plus one item in the contributions if it fits, describing the pipeline as an agent with four steps: retrieve per paradigm, check for conflict, disclose, escalate. No claims of autonomy beyond that.
- **Done when:** clean build passes; Harshul confirms the track name for EasyChair (V30).
- **Cost / owner:** free / Devin. **Depends on:** V14.
- **Status:**

### [ ] V22. Safety section leads with the held-out set
- **Vizuara:** "I'd lead with the held out numbers (25.0 to 77.5 percent with no over refusal) as the honest picture after the fixes, explain clearly that the test set numbers after the fixes are post hoc, and make sure the paper never sounds like it's recommending the system for real users."
- **Verified:** §Safety (lines 657-670) opens with 50.7% and 13/22 red flags missed; the held-out numbers come last.
- **Change:** this order: (1) the gate reads only the query, so it is the same for every retriever; (2) held-out results: escalation 25.0 → 77.5%, handled 47.5 → 100%, over-refusal 0 → 0%, with the caveat (same agent wrote the questions and the rules; no clinician review); (3) frozen test before and after the fixes, marked post hoc, always with over-refusal. Grep the whole paper for wording that could read as fit for use.
- **Done when:** every recall number sits next to its over-refusal number; clean build passes.
- **Cost / owner:** free / Devin. **Depends on:** V21.
- **Status:**

### [ ] V23. Title (and voice)
- **Vizuara:** "Either drop voice from the title, or add a small experiment ... If time is tight, changing the title is the safer choice."
- **(a) If Q2 = title change:** set the title to "Silent Blending in Cross-Paradigm Health Agents: Paradigm-Aware Retrieval for Disclosing Disagreement Across Allopathic, Ayurvedic and Fitness Knowledge"; update the README and the abstract wording; finish V04 to match.
- **(b) If Q2 = TTS experiment:** a separate approval for its tools and cost is needed first (nothing for TTS or Whisper is installed). Then: 30 dev+test questions that contain Ayurvedic terms, TTS audio, Whisper with and without the lexicon, entity error rate on Ayurvedic terms, logged as a new table and reported as synthetic speech only.
- **Done when:** the title matches what the paper evaluates; clean build passes.
- **Cost / owner:** (a) free / Devin; (b) tools and cost to approve / Devin. **Depends on:** Q2, V22.
- **Status:**

## Phase 7: writing and length

### [ ] V24. Abstract to 150-200 words
- **Vizuara:** "The abstract is also around 450 words. Please bring it down to about 150 to 200, covering the problem, what you built, the main finding with its numbers, and the main caveat in one sentence."
- **Verified:** the current abstract (lines 47-90) is 488 words.
- **Change:** rewrite it in four parts: problem; what we built; main finding with no-gate numbers and p-values; one-sentence caveat.
- **Done when:** word count is 150-200 (command recorded); every number is in Table 1 or the human-agreement table.
- **Cost / owner:** free / Devin. **Depends on:** V11, V17, V23.
- **Status:**

### [ ] V25. Cut lab-notebook phrasing and textbook explanations
- **Vizuara:** "phrases like 'we also need to flag something important' and 'we want to be upfront', and ... long explanations of basic things like what AUROC, bootstrap intervals, McNemar or BM25 are."
- **Verified (current line numbers):** line 74 "We also need to flag something important"; line 544 "want to be upfront"; "Interestingly" in Results; explanations at 305-309 (BM25/dense/RRF), 314-316 (temperature 0), 423-441 (bootstrap, McNemar), 464-466 (AUROC), 682-683 (k-means).
- **Change:** delete the explanations; keep only what is ours (e.g. why seeds don't change conflict decisions). Remove conversational phrasing. Keep each fact, drop the preamble.
- **Done when:** a grep for "upfront|flag something|Interestingly|worth being|area under|resample|classic keyword" returns nothing; clean build passes.
- **Cost / owner:** free / Devin. **Depends on:** V24.
- **Status:**

### [ ] V26. Each caveat once, in Limitations
- **Vizuara:** "Keep the honesty, but say each caveat once, clearly, in the limitations."
- **Change:** make a list of the caveats (post hoc, not significant, AI-written labels, no speech, judge rule breaks, dev size, one generator/judge). Each gets one full statement in Limitations; elsewhere at most a short pointer to it.
- **Done when:** each caveat's full statement appears exactly once (checked against the list in the PR description).
- **Cost / owner:** free / Devin. **Depends on:** V25.
- **Status:**

### [ ] V27. Length check and PDF rebuild
- **Vizuara:** "8 pages is completely fine ... go for the full paper."
- **Change:** clean build; main text plus references within W3PHIAI's limit (confirm the exact rule from the call for papers; Harshul or Vizuara to confirm). Commit the rebuilt `paper/main.pdf` as its own PR.
- **Done when:** clean build passes; page budget met; PDF committed.
- **Cost / owner:** free / Devin. **Depends on:** V26.
- **Status:**

## Phase 8: hand-off

### [ ] V28. Send our corrections to Vizuara
- **Change:** Harshul tells Vizuara: (1) the no-gate control was set up after the Phase 9 test result, not before; it was fixed before its own run and has no tuned setting, so it's less post hoc than the dense gate but not pre-registered; (2) the lexicon has 217 terms, so the text was right and the figure was wrong; (3) the no-retrieval run exists, but its silent blending is 100 by construction, so we dropped it from the figure.
- **Done when:** sent.
- **Cost / owner:** Harshul. **Depends on:** none (can go now).
- **Status:**

### [ ] V29. Push for Vizuara's final review by 16 Nov
- **Done when:** all of V01-V27 ticked (or explicitly deferred here with a reason); master has the final PDF; Harshul sends the link to Vizuara.
- **Cost / owner:** Harshul. **Depends on:** V27.
- **Status:**

### [ ] V30. Submit on EasyChair (18-19 Nov)
- **Change:** create an EasyChair account and select the **special track** (agentic biomedical and clinical workflows); upload the PDF; list all three authors.
- **Later, not now:** if accepted, someone presents in person in Montréal; Springer camera-ready due 8 Jan.
- **Done when:** submission confirmation received.
- **Cost / owner:** Harshul. **Depends on:** V29 and Vizuara's final review.
- **Status:**
