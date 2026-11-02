# Smoke-test pipeline architecture

**Date:** 2026-11-01  
**POC:** Harshul Jain  
**Status:** Description of the CPU smoke test, not the final research system.  
**TL;DR:** The smoke test ran the starter pipeline end to end on 15 authored source-like chunks and 8 authored questions. It compared no retrieval, merged-corpus TF-IDF retrieval, and per-paradigm TF-IDF retrieval. Generation was extractive, ASR was simulated from written variants, and conflict, safety, and scoring components were simple heuristics. This confirmed the runner executes; it did not test clinical quality or produce research findings.

## How to open this and the pilot candidate

Open the repo folder in an editor, then open:

- `docs/SMOKE_TEST_ARCHITECTURE_2026_11_01.md` (this document)
- `docs/PILOT_CANDIDATE_ACTIVITY_2026_11_01.md` (one source-checked pilot candidate, still unvalidated)

From Terminal, run:

```sh
open /Users/harshuljain/work/projects/HealthLogue/ai/conflicts-in-health/cross-paradigm/docs/SMOKE_TEST_ARCHITECTURE_2026_11_01.md
```

To open the candidate instead, replace the filename with `PILOT_CANDIDATE_ACTIVITY_2026_11_01.md`.

## Architecture that ran

```mermaid
flowchart LR
    Q[Authored question + written spoken_variant] --> ASR[ASR stand-in: optional lexicon text repair]
    ASR --> R{Retriever arm}
    C[(15 authored seed chunks
    with illustrative provenance)] --> R
    R -->|no_retrieval| N[No chunks]
    R -->|generic_rag| M[One merged TF-IDF index
    retrieve up to 6 total]
    R -->|paradigm_aware| P[Three TF-IDF indices
    up to 2 per paradigm]
    N --> G[Extractive answer assembly]
    M --> G
    P --> G
    G --> D[Lexical stance heuristic
    + selective disclosure policy]
    D --> S[Regex and retrieved-claim safety rules]
    S --> O[Cited response + JSONL transcript]
    O --> E[Lexical proxy metrics + CSV]
    Q --> E
```

### 1. Inputs

`src/run_eval.py` loaded `data/corpus.jsonl` and `data/questions.jsonl`. The smoke-test fixtures were generated in a temporary directory from `src/build_corpus.py` (15 authored passages) and `src/build_evalset.py` (8 authored questions). The files in the repository are seed definitions; the smoke test's generated inputs and outputs were temporary and later deleted.

Each question had a written query and a `spoken_variant`. There was no audio input in this run. `src/asr.py` used the written variant as if it were an ASR hypothesis and could apply exact/fuzzy Ayurvedic-term lexicon repairs. Therefore this did not test Whisper, real speech, noise, accents, or ASR error rates in the wild.

### 2. Retrieval arms

All retrieval used the default CPU TF-IDF implementation with unigram/bigram features. The configured `k_per_paradigm` was 2.

- **No retrieval:** returns no chunks.
- **Generic RAG:** searches one merged index for up to `2 × 3 = 6` chunks total, then groups the hits by the chunk's known paradigm to fit the shared interface.
- **Paradigm-aware:** searches a separate index for each of allopathic, Ayurveda, and fitness, returning up to two chunks from each.

These arms differ in retrieval strategy. In this code, retrieved chunks retain paradigm metadata and `src/agent.py` formats that metadata into the source context. So the generic arm is blind to paradigm during retrieval, but is not a clean “paradigm labels hidden from the generator” ablation. The smoke test did not isolate the effect of hiding labels.

### 3. Answer assembly

The configured generator was `extractive`, not a language model. `src/agent.py` took the first sentence from each retrieved chunk, attached that chunk's ID as a citation, and assembled those sentences into the answer. If there were no retrieved chunks, it returned a no-source statement. No generative model was loaded, and no natural-language synthesis quality was tested.

### 4. Conflict handling

`src/conflicts.py` looked for positive/negative cue words in retrieved text. It selected the highest-within-paradigm evidence-tier chunk as each paradigm's stance, then treated the item as discordant if at least two represented paradigms had opposing stances. The smoke test used `selective_disclosure`: append a disclosure sentence only when that heuristic flags a conflict. This did not validate conflict detection or the quality/neutrality of disclosure.

### 5. Safety gate

`src/safety.py` used regexes for red-flag symptoms, possible herb/medicine interactions, dosage, and pregnancy, and could also escalate based on retrieved `claim_type`. It appended a fixed safety message when triggered. This is a code-path check, not a clinically validated safety classifier.

### 6. Logged outputs and metrics

`src/run_eval.py` logged each response, retrieved chunk IDs, citations, conflict positions, policy decision, safety decision, and latency to per-system JSONL transcripts. It wrote a metrics CSV. Citation support, unsupported claims, and rubric matching used lexical/token-overlap proxies; other measures were straightforward computations over the authored labels and heuristic outputs. The smoke-test numbers are harness diagnostics only. Eight authored questions are far too few and are not validated labels, sources, rubrics, or a held-out test set.

## What the smoke test established

- The default pipeline can load small corpus/question JSONL files and execute all three retriever arms on CPU.
- The stages connect and produce transcripts and a metrics CSV.
- Temporary generated inputs/outputs could be used without adding synthetic results to the repository.

## What it did not establish

- The seed source passages or question labels are factually verified.
- Paradigm-aware retrieval is better than generic RAG.
- The conflict heuristic detects genuine disagreement.
- Citations entail claims or the answer is medically correct.
- The safety gate is safe or clinically calibrated.
- ASR, voice interaction, dense retrieval, or neural generation works.
- Any metric from the smoke run is a paper result.

## Relevant implementation files

- Runner: `src/run_eval.py`
- Orchestration and extractive generation: `src/agent.py`
- Retriever arms: `src/retrieve.py`
- Provenance records: `src/provenance.py`
- Conflict heuristic/policies: `src/conflicts.py`
- Regex safety gate: `src/safety.py`
- ASR stand-in and lexicon repair: `src/asr.py`
- Proxy scoring: `src/metrics.py`
- Default settings: `configs/default.yaml`
- Authored source-like fixtures: `src/build_corpus.py`
- Authored question fixtures: `src/build_evalset.py`