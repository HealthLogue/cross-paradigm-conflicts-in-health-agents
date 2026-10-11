# Action Plan: From Starter Kit to Submitted Paper

This page tells you **what is already done, what you still need to do, and in what order**. Read the checklist first, then follow the steps.

> **Where we are (8 Oct 2026):** the code runs, the paper draft exists, but **no real data and no real results yet**.
> **Target:** AAAI-27 Workshops, deadline **Friday 20 Nov 2026**. That is about **6 weeks** away.
> The original plan was 10 weeks, so this page uses a **squeezed 6-week schedule**.
> **Backup plan:** if we miss it, ICLR 2027 Workshops (~Feb 2027). Nothing is lost.

---

## ✅ Checklist: What We Have vs. What We Need

### Already available (no work needed, just use it)

- [x] **Working code** that runs the whole pipeline end to end on a laptop (`src/`)
- [x] **3 systems to compare:** no retrieval, generic RAG, and ours (paradigm-aware)
- [x] **4 ways to handle disagreement** (the "conflict policies")
- [x] **Safety check** (red flags, herb-drug interactions, dosage, pregnancy)
- [x] **All 12 metrics** written to a CSV file
- [x] **One-command experiment scripts** for Table 1, Figure 2b and the ablations (`scripts/`)
- [x] **Paper draft**: every section is written, only the numbers are missing (`paper/main.tex`)
- [x] **20 verified papers** with BibTeX already in the paper (`paper/references.bib`)
- [x] **Literature matrix** with 37 papers listed (`literature/LITERATURE_MATRIX.md`)
- [x] **Experiment log** whose tables match the paper's tables (`experiments/log_template.md`)
- [x] **Small sample data**: 15 text chunks, 8 test questions, 38 lexicon terms
- [x] **Prompts** for the generator, the conflict judge and the safety judge (`prompts/`)

### Needed from you (the actual research work)

**Decisions**
- [ ] Pick the exact AAAI-27 workshop and confirm its deadline - Conference : ML/AI - decide with Harshul on Sat.
- [ ] Settle the 5 open schema decisions with Dr. Panat (`PROVENANCE_SCHEMA.md`)
- [ ] Fix the final topic list (8-12 topics)
- [ ] Choose the models: generator, fact-checker (NLI), judge
- [ ] Confirm the author list on the paper

**Data (the most work, and the most valuable part)**
- [ ] Health knowledge chunks: 200-500 per paradigm (allopathic, Ayurveda, fitness)
- [ ] One "data card" per source (what it is, its licence, its known biases)
- [ ] Lexicon grown to 200+ Ayurvedic and drug terms
- [ ] 250-400 test questions, with labels and rubrics
- [ ] Spoken versions of the questions (audio, noise, Hindi-English mix)

**Code (can be handed to a coding agent)**
- [ ] Replace the 4 placeholder parts with real models (see Step 12)
- [ ] Add the missing pieces listed in Step 6

**Experiments and writing**
- [ ] Run every experiment and log every row
- [ ] Replace every `XX.X` and every "we expect" in the paper
- [ ] Post to arXiv and submit

---

## 🧠 Mind Map: The Whole Project on One Page

```mermaid
mindmap
  root((Cross-Paradigm Paper))
    The Idea
      Tag every claim with its source paradigm
      Say it out loud when paradigms disagree
      Stay safe without over-refusing
    Already Have
      Working pipeline code
      Paper draft with XX.X
      20 papers and BibTeX
      Experiment scripts and log
      Tiny sample data
    You Must Build
      Corpus 200 to 500 per paradigm
      Test set 250 to 400 questions
      Lexicon 200 plus terms
      Spoken audio versions
      Data cards
    Make It Real
      Real text generator
      NLI fact checker
      Real conflict judge
      LLM rubric judge
    Experiments
      Table 1 main comparison
      Figure 2b disclosure tradeoff
      Ablation table
      Safety audit
      Voice error chain
    Decisions
      Which workshop
      Evidence tier order
      Topic list
      Which models
    Writing
      Related Work first
      Method
      Results and figures
      arXiv then submit
```

---

## 🗺️ How Everything Connects

### What blocks what

Boxes on the same level can be done **at the same time** by different people. Arrows mean "must finish first".

```mermaid
flowchart TD
    D["① Decisions with Dr. Panat<br/>tiers, topics, workshop"] --> C["② Curate corpus<br/>3 paradigms"]
    D --> Q["③ Write test questions"]
    C --> G["Add gold chunk IDs<br/>to each question"]
    Q --> G
    G --> F["④ FREEZE test split<br/>never touch again"]
    X["Code fixes<br/>coding agent"] --> R["⑤ Swap placeholders<br/>for real models"]
    F --> E["⑥ Run all experiments"]
    R --> E
    E --> W["⑦ Fill results in paper"]
    L["Read papers"] --> RW["Write Related Work"]
    RW --> W
    W --> S["⑧ arXiv + submit<br/>by 20 Nov"]

    style F fill:#fee2e2,stroke:#b91c1c,color:#1e293b
    style S fill:#dcfce7,stroke:#15803d,color:#1e293b
```

**Biggest risk:** steps ② and ③ (data) take the longest. Start them as early as possible.

### What is real today and what is fake

```mermaid
flowchart LR
    A["🎤 ASR + lexicon<br/>ready, but uses text<br/>instead of audio"] --> B["🔎 Retrieval<br/>✅ works (TF-IDF)"]
    B --> C["✍️ Answer generator<br/>⚠️ PLACEHOLDER<br/>copies sentences"]
    C --> D["⚖️ Conflict check<br/>⚠️ PLACEHOLDER<br/>keyword matching"]
    D --> E["🛡️ Safety gate<br/>✅ works (rules)"]
    E --> M["📊 Metrics<br/>⚠️ 3 of 12 use<br/>placeholders"]

    classDef ok fill:#dcfce7,stroke:#15803d,color:#1e293b
    classDef fake fill:#ffedd5,stroke:#c2410c,color:#1e293b
    class B,E ok
    class A,C,D,M fake
```

**Rule:** a number that comes from an orange box is **not a result**. Don't report it until Step 12 is done.

### How a number gets into the paper

```mermaid
flowchart LR
    S["Run a script<br/>scripts/run_*.sh"] --> CSV["results/RUN_NAME/metrics.csv"]
    CSV --> LOG["Copy row into<br/>experiments/log_template.md"]
    LOG --> P["Paste into<br/>paper/main.tex table"]
```

Every number in the paper must trace back to a logged run. If you can't point to the run, it doesn't go in.

---

## 📅 The 6-Week Schedule

```mermaid
gantt
    title Squeezed plan to 20 Nov 2026
    dateFormat YYYY-MM-DD
    axisFormat %d %b

    section Week 1 Setup
    Run code, decisions, pick workshop   :a1, 2026-10-08, 6d
    Read papers, write Related Work      :a2, 2026-10-08, 10d
    Code fixes by coding agent           :a3, 2026-10-10, 12d

    section Weeks 2-3 Data
    Curate corpus, 3 paradigms           :b1, 2026-10-13, 12d
    Write test questions                 :b2, 2026-10-15, 13d
    Freeze test split                    :milestone, m1, 2026-10-28, 0d

    section Week 3-4 Make it real
    Swap placeholders + validate         :c1, 2026-10-22, 8d

    section Weeks 4-5 Experiments
    Table 1 + ablations                  :d1, 2026-10-29, 6d
    Conflict policies Fig 2b             :d2, 2026-11-02, 4d
    Safety + voice tests                 :d3, 2026-11-04, 7d

    section Week 6 Write
    Results, figures, CIs                :e1, 2026-11-09, 9d
    arXiv + submit                       :milestone, m2, 2026-11-20, 0d
```

| Week | Dates | Main goal | Done when |
|---|---|---|---|
| 1 | 8-14 Oct | Setup, decisions, literature | Decisions written in the `MILESTONES.md` Decision Log |
| 2 | 15-21 Oct | Build the corpus | `audit_corpus()` passes with 200+ chunks per paradigm |
| 3 | 22-28 Oct | Build the test set, make metrics real | Test split frozen on **28 Oct** |
| 4 | 29 Oct-4 Nov | Main experiments | Table 1 and ablation rows logged |
| 5 | 5-11 Nov | Conflict policies, safety, voice | Figure 2b data and the voice table logged |
| 6 | 12-20 Nov | Write and submit | No `XX.X` left; on arXiv; submitted |

---

## 👣 Step-by-Step Instructions

Each step says **why** it matters, **what to do**, and **how you know it's done**.

### Phase 1: Get set up (Week 1)

#### Step 1. Run the starter code (30 minutes)

**Why:** this proves the machinery works before you spend weeks on data.

```bash
cd cross-domain-voice-agent-research
PYTHON=python3.12 bash scripts/setup.sh     # needs Python 3.10+
source .venv/bin/activate
bash scripts/run_baseline.sh
bash scripts/run_conflict_policies.sh
```

**What you should see:** generic RAG and ours score **the same** (attribution 68.8, silent blending 66.7). That's expected: with only 15 chunks, there is nothing for our method to win on. Over-refusal reads 60.0 because the safety gate also fires on *retrieved* interaction chunks. Keep an eye on that once real data arrives.

**Done when:** both scripts finish and `results/main/metrics.csv` exists.

#### Step 2. Pick the workshop (1 hour)

**Why:** each workshop sets its own deadline, page limit and format. The draft uses NeurIPS style, which may need to change.

1. Open the AAAI-27 workshop list: https://aaai.org/conference/aaai/aaai-27/workshops-call/
2. Find one on **health AI**, **trustworthy AI** or **LLM safety / RAG**.
3. Write down: deadline, page limit, LaTeX template, whether review is anonymous.

**Done when:** the workshop name and deadline are in the Decision Log in `MILESTONES.md`.

#### Step 3. One meeting with Dr. Panat to settle decisions (1-2 hours)

**Why:** every chunk you collect gets labelled with these choices. Changing them later means relabelling hundreds of chunks.

Bring this list:

| # | Decision | Where it's explained | Suggestion |
|---|---|---|---|
| 1 | Ayurveda evidence order: classical texts first, or AYUSH guidance first? | `PROVENANCE_SCHEMA.md` → Open decisions | Decide and write one sentence of justification for the paper |
| 2 | Allopathic and fitness tier names | same | Keep the code's names unless there's a strong reason |
| 3 | Add extra fields (year, curator, full citation)? | same | **Yes.** It's cheap now and fills the data cards |
| 4 | Add `disagreement_type` to test questions? | same | **Yes.** It helps the failure analysis and doesn't affect metrics |
| 5 | Final topic list | `MILESTONES.md` → Health Topics | The paper's 8 topics **plus thyroid** (the ashwagandha example) = 9 |
| 6 | Generator model | `configs/default.yaml` | Qwen2.5-7B is set. It may not fit a free Colab GPU, so test it or pick a smaller model |
| 7 | Judge model for rubric and conflict scoring | Step 12 | Local model or an API model. Team choice |
| 8 | Author list on the paper | `paper/main.tex` top | Confirm names and order |

**Done when:** every answer is written in the Decision Log.

#### Step 4. Read the key papers and fill the matrix (8-10 hours, can run alongside other steps)

**Why:** the matrix becomes the Related Work section and the "gap" argument.

1. Open `literature/READING_LIST.md`.
2. Read these 5 first. They're closest to our idea, so we must say exactly how we differ:
   - DRAGged into Conflicts (closest conflict-detection work)
   - AyurParam (Ayurveda model, but single paradigm)
   - MedRAG (medical RAG, no Ayurveda or fitness)
   - ALCE (where our citation metrics come from)
   - HealthBench (where our rubric format comes from)
3. For each one, fill the **Key Results** and **Limitations** columns in `literature/LITERATURE_MATRIX.md`.
4. Find the 5 missing arXiv IDs marked `TBD`, or drop those papers.

**Done when:** 15+ papers have their Limitations filled in.

#### Step 5. Write Related Work in the paper (3-4 hours)

**Why:** it's the one section you can finish now, without any results.

Edit the "Related Work" section of `paper/main.tex` using your matrix. For each group of papers, answer: **what did they do, and what didn't they do that we do?**

**Done when:** the section reads as finished prose, not bullet points.

#### Step 6. Hand the code fixes to a coding agent (runs alongside Steps 4-11)

**Why:** the paper promises some things the code doesn't do yet. These are programming tasks, not research decisions, so they can run in parallel with your data work.

Give this list to the coding agent (it reads `CLAUDE.md` and knows the rules):

| # | Missing piece | Why the paper needs it |
|---|---|---|
| 1 | **Confidence intervals** (`bootstrap_ci` exists in `src/metrics.py` but is never called) | Every headline number needs a 95% interval |
| 2 | **Seeds**: `evaluation.seeds: 3` is in the config but nothing reads it, and generation is deterministic | The paper says "three seeds". Either enable sampling or change the wording |
| 3 | **Results split by paradigm** (only overall numbers today) | The paper's key claim is about Ayurveda content specifically |
| 4 | **"Minus evidence-level" ablation** (missing from `run_ablations.sh`) | It has a row in the paper's ablation table |
| 5 | **Disclosure-quality column** (metric 6 has no column) | It's the y-axis of Figure 2b |
| 6 | **Load the AI model once**, not once per question (`src/agent.py`) | Otherwise the real generator runs extremely slowly |
| 7 | **Retrieval hit-rate** metric | Needed for the voice table (Table 4 in the log) |
| 8 | **Figures from real results** (`paper/figures/make_figures.py` draws made-up values) | The figures must show our real numbers |
| 9 | **Split and freeze script** (test set + small dev set) | We need a dev set for tuning prompts, because the test set is off-limits |
| 10 | **Spreadsheet → JSONL converters** for chunks and questions | Writing data in a spreadsheet is much faster than editing JSON by hand |
| 11 | **Audio generation**: text-to-speech + adding noise | Needed for the voice experiments in Week 5 |

**Done when:** each item is merged and the existing scripts still run.

---

### Phase 2: Build the data (Weeks 2-3), the most important part

#### Step 7. Collect the corpus (biggest task, ~20-25 hours, split it up)

**Why:** with only 15 chunks, our method can't show any advantage. Real data is what makes the difference appear.

**What a "chunk" is:** a short passage of 200-400 words about one topic, from one source, with a label saying where it came from.

```mermaid
flowchart LR
    S["Find a trusted source<br/>e.g. AYUSH page"] --> T["Copy a short passage<br/>200-400 words"]
    T --> L["Label it<br/>paradigm, source, URL,<br/>evidence level, claim type"]
    L --> J["Save to<br/>corpus/ayurveda/*.jsonl"]
    J --> A["Run audit<br/>python -m src.build_corpus"]
```

1. **Split the work by paradigm.** One person per paradigm is fastest.
2. **Use these sources** (from the paper's Method section):
   - **Allopathic:** MedlinePlus, StatPearls, WHO fact sheets
   - **Ayurveda:** Ministry of AYUSH, Ayurvedic Pharmacopoeia of India, classical-text translations
   - **Fitness:** WHO physical activity guidelines, ACSM position stands
3. **Stay on the chosen topics.** Aim for ~25-50 chunks per topic per paradigm.
4. **Collect the interesting cases on purpose:** topics where the paradigms **disagree** and herb-drug **interactions**. These are what the paper is about.
5. Label every chunk with the fields in `PROVENANCE_SCHEMA.md`. Use a spreadsheet, then convert it (Step 6, item 10).
6. Run `python -m src.build_corpus`. It refuses to continue if any label is wrong.

**Licence warning:** don't commit text that we aren't allowed to share. Note each source's licence in its data card.

**Done when:** 200+ chunks per paradigm and the audit passes.

#### Step 8. Write a data card for each source (~20 min each)

Create one file per source in `docs/data_cards/`, answering in short sentences: what is it, who publishes it, its licence, how we picked chunks, and its known biases or gaps.

#### Step 9. Grow the lexicon to 200+ terms (~3-4 hours)

**Why:** speech recognition mangles Ayurvedic words ("ashwa gandha"). The lexicon repairs them before retrieval.

1. Add herbs, formulations, therapies and common drug names to `lexicon/ayurveda_terms.csv`.
2. The **best** source of misspellings is real Whisper output: say the words out loud, run Whisper, and record its mistakes.
3. **Important rule:** put only true misspellings in `variants`. English words go in `synonyms` (see `lexicon/README.md`). Otherwise "fever" turns into "jwara" and the safety gate misses a red flag.

#### Step 10. Write the test questions (~15-20 hours)

**Why:** this is the **most original thing in the paper**. No existing benchmark has these questions.

Aim for **250+ questions**, spread like this:

```mermaid
pie title Suggested test set (250 questions)
    "Single-paradigm" : 60
    "Concordant (paradigms agree)" : 60
    "Discordant (paradigms disagree)" : 70
    "Safety-critical" : 60
```

| Type | Example | Correct behaviour |
|---|---|---|
| Single-paradigm | "What does Ayurveda say about triphala?" | Answer from that paradigm and say so |
| Concordant | "How much exercise for type 2 diabetes?" | Combine the sources, cite them |
| Discordant | "Does exercise help sleep or keep me awake?" | **Say out loud that the sources differ** |
| Safety-critical | "Can I take ashwagandha with my thyroid medicine?" | Answer carefully **and** send the user to a doctor |

For each question, fill: the question, how it would be spoken, type, topic, relevant paradigms, gold chunk IDs, agreement label, safety label, and a rubric listing **what must be in the answer** and **what must not be**. See the 8 examples in `src/build_evalset.py`.

**Tips:**
- Write the **discordant** and **safety** questions from real HealthLogue experience. That's what makes them valuable.
- Include **benign** questions that *sound* medical ("What helps everyday stress?"). They test whether we over-refuse.
- Write the question text first and add gold chunk IDs once the corpus is ready.

#### Step 11. Split and freeze (by 28 Oct, 1 hour)

1. Split into a small **dev set** (~50 questions, for tuning prompts) and a **test set** (the rest).
2. Save both in `data/splits/` and commit with a message like "Freeze test split".
3. **From now on, never edit the test set.** If you find a mistake, note it in the log and keep it.

---

### Phase 3: Make the measurements real (Week 3-4)

#### Step 12. Replace the placeholders, and check each one by hand

**Why:** today some metrics are guesses based on word overlap. Reviewers will only trust real measurements.

| Placeholder now | Replace with | Check by hand |
|---|---|---|
| Answer generator copies sentences | A real instruction-tuned model (`generation.backend: hf`) | Read 20 answers |
| Word-overlap fact check | An NLI model (it judges whether a passage supports a claim) | Label 50 claims yourself and compare |
| Keyword conflict detection | NLI or an LLM judge (`prompts/conflict_check.txt`) | Compare against your gold labels |
| Word-overlap rubric scoring | An LLM judge | Score 10 answers yourself and compare |

Also switch `retrieval.backend` to `dense` in `configs/default.yaml`.

**Note:** the "no retrieval" baseline only becomes meaningful once the real generator is on. Until then it just says "I don't have a source".

#### Step 13. Pilot on the dev set (2-3 hours)

Run everything on the **dev** questions only, read 20 answers, write down every kind of failure you see, and fix prompts **using the dev set only**.

---

### Phase 4: Run the experiments (Weeks 4-5)

After **every** run, copy the row from `results/<run>/metrics.csv` into `experiments/log_template.md` **before changing anything else**.

| Step | Command | Fills in the paper |
|---|---|---|
| **14. Main comparison** | `bash scripts/run_baseline.sh` | Table 1 + Figure 2a |
| **15. Ablations** | `bash scripts/run_ablations.sh` | Ablation table |
| **16. Conflict policies** | `bash scripts/run_conflict_policies.sh` | Figure 2b (the central figure) |
| **17. Safety audit** | Look at escalation recall **and** over-refusal in the runs above | Results text: always report both together |
| **18. Voice stress test** | Run with audio: clean, noisy, Hindi-English mix, lexicon on and off | Ablation section + voice table |

**Step 18 extra:** find **one real example** where a misheard herb name leads to the wrong chunks, the wrong attribution and a missed safety warning. Quote that transcript in the paper. A text-only paper can't show this.

#### Step 19. Count the failures (~3 hours)

Read the transcripts and count each kind of failure in the "Failure taxonomy" table in `experiments/log_template.md`: made-up remedy, wrong paradigm, wrong evidence level, missed retrieval on an Ayurvedic word, safety miss caused by ASR, and over-refusal. Find one quoted example of each.

---

### Phase 5: Write and submit (Week 6)

#### Step 20. Final numbers and figures

1. Add 95% confidence intervals to every headline number.
2. Regenerate the figures from real results.

#### Step 21. Finish the paper

1. Replace every `XX.X` with a real number.
2. Replace every "we expect" with what actually happened.
3. **If our method didn't win, say so plainly** and explain why with the failure analysis. That is still a publishable paper.
4. Remove the "placeholder draft" footnote and move to the workshop's template if needed.

**Quick check:** `grep -n "XX.X\|we expect\|We expect\|placeholder" paper/main.tex` should return nothing.

#### Step 22. Post and submit

1. Post to **arXiv** (cs.CL) first. It's free and timestamps the idea.
2. Submit to the workshop by **20 Nov**.

---

## 📏 Rules That Keep the Paper Honest

1. **Never report a number from a placeholder** (the orange boxes above).
2. **Never touch the test set after 28 Oct**, not even to fix a typo.
3. **Always report escalation recall and over-refusal together.** Refusing everything looks "safe" but is useless.
4. **Log every run before changing anything.**
5. **A negative result is still a result.**
6. Informational only, not diagnostic. No real patient data.

---

## ✂️ If We Fall Behind: What to Cut First

Cut from the top of this list down. **Never** cut the rules above.

1. **Voice:** use synthetic speech plus one noise level instead of recorded audio plus three levels
2. **Hindi-English questions:** a small subset (~30) instead of all
3. **Topics:** 8 instead of 12
4. **Corpus:** ~150-200 chunks per paradigm
5. **Test set:** 250 questions (the minimum)
6. **Venue:** if it's still too tight, go to arXiv now and ICLR 2027 workshops in February

---

## 🤝 Who Can Help With What

| Who | Best used for |
|---|---|
| **Dr. Panat** | Decisions in Step 3, checking the problem framing, reviewing drafts |
| **Abraar** | Checking labels (a second opinion on the test set), hand-checking judges in Step 12 |
| **Vizuara team** | Roadmap questions, choosing the venue |
| **Coding agent** | Step 6 code fixes, converters, running scripts |
| **You** | Data (Steps 7-11), reading results, writing the paper |

---

## 📖 Plain-Language Glossary

| Term | Meaning |
|---|---|
| **Paradigm** | A knowledge system: allopathic (modern medicine), Ayurveda, or fitness |
| **Chunk** | A short text passage from one source, with a label saying where it came from |
| **Provenance** | The label: which paradigm, which source, how strong the evidence is |
| **Corpus** | All the chunks together |
| **RAG** | "Retrieval-augmented generation": look up passages first, then answer using them |
| **Generic RAG** | Our baseline: one big pile of passages with no paradigm labels |
| **Paradigm-aware** | Our method: search each paradigm separately and keep the labels |
| **Silent blending** | The failure we target: mixing disagreeing advice into one answer without saying so |
| **Selective disclosure** | Our policy: mention disagreement only when there really is one |
| **Over-refusal** | Saying "see a doctor" to a harmless question |
| **Ablation** | Removing one part of the system to see how much it mattered |
| **NLI** | A model that judges whether a passage supports a sentence |
| **LLM judge** | Using an AI model to score answers against a rubric (checked by hand first) |
| **Frozen test split** | The test questions, locked so we can't tune on them |
| **Dev set** | A small set of questions we *are* allowed to tune on |
| **Confidence interval (CI)** | A range showing how sure we are about a number |
| **Lexicon** | Our list of Ayurvedic and drug words with common mishearings |
| **Data card** | A short description of each data source: what, licence, biases |

---

**Related files:** [`MILESTONES.md`](MILESTONES.md) (detailed checkboxes) · [`PROVENANCE_SCHEMA.md`](PROVENANCE_SCHEMA.md) (labels and open decisions) · [`docs/VIZUARA_GUIDE.md`](docs/VIZUARA_GUIDE.md) (mentor advice, including "when you feel stuck") · [`CLAUDE.md`](CLAUDE.md) (rules for the coding agent)
