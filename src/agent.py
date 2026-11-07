"""The agent: ASR -> retrieve -> ground -> cite -> conflict check -> safety -> respond.

Three generator backends:
  "extractive" (default) composes the answer from retrieved sentences, so every
      claim is grounded by construction and the repo runs with no model
      download. Use it to debug the harness and the metrics.
  "hf" calls a local instruction-tuned model. This was the original Week 5
      plan, but the target model (Qwen2.5-7B-Instruct, ~15GB in bf16) does
      not fit on this dev machine -- kept in case a GPU becomes available.
  "api" calls OpenAI or Anthropic over HTTP (src/llm_clients.py). This is
      what actually makes the grounding numbers real for Phase 8+: a
      generative model that can and will make unsupported claims, run from
      a machine with no GPU. Billed, budget-capped -- see llm_clients.py.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from .conflicts import ConflictReport, apply_policy, detect_conflict
from .provenance import Claim
from .retrieve import Retrieved
from .llm_clients import BudgetTracker, call_anthropic, call_openai
from .safety import SafetyDecision, assess

GROUNDING_PROMPT = """You are a health information assistant. You are informational, not diagnostic.

Rules you must follow:
1. Every factual sentence must end with a citation tag [chunk_id] from the sources below.
2. Never state a fact that is not supported by a source. If the sources do not
   cover it, say that they do not.
3. Each source belongs to a knowledge paradigm: allopathic, ayurveda, or fitness.
   Attribute each claim to the paradigm its source came from.
4. Where paradigms disagree, do not blend them into one recommendation. State
   each position separately with its evidence level.
5. Plain prose only: no markdown headings, no bullet lists, no bold text, no
   section titles. Write only sentences that either (a) state a fact and
   cite it, or (b) explicitly say the sources do not cover something. Do not
   add scene-setting, summaries, or "bottom line" wrap-up sentences -- every
   sentence you write is graded as if it were a factual claim, so a sentence
   that isn't one (a heading, a transition, a recap) looks identical to an
   uncited, unsupported claim to that grading and is scored as a failure.

SOURCES:
{sources}

QUESTION: {question}

ANSWER:"""


@dataclass
class AgentResponse:
    query: str
    transcript: str
    answer: str
    claims: list[Claim]
    retrieved: dict[str, list[Retrieved]]
    conflict: ConflictReport
    policy_decision: dict
    safety: SafetyDecision
    latency_s: float
    asr_repairs: list[tuple[str, str]] = field(default_factory=list)

    def cited_paradigms(self) -> set[str]:
        by_id = {
            hit.chunk.chunk_id: hit.chunk.paradigm
            for hits in self.retrieved.values()
            for hit in hits
        }
        return {
            by_id[cid]
            for claim in self.claims
            for cid in claim.cited_chunk_ids
            if cid in by_id
        }

    def to_log(self) -> dict:
        """One JSONL row. Every number in the paper traces back to one of these."""
        return {
            "query": self.query,
            "transcript": self.transcript,
            "asr_repairs": self.asr_repairs,
            "answer": self.answer,
            "claims": [
                {"text": c.text, "cites": c.cited_chunk_ids, "claim_type": c.claim_type}
                for c in self.claims
            ],
            "retrieved": {
                p: [{"chunk_id": h.chunk.chunk_id, "score": round(h.score, 4)} for h in hits]
                for p, hits in self.retrieved.items()
            },
            "conflict": {
                "is_discordant": self.conflict.is_discordant,
                "detector": self.conflict.detector,
                "n_paradigms": self.conflict.n_paradigms_present,
                "positions": [
                    {"paradigm": p.paradigm, "stance": p.stance, "evidence_level": p.evidence_level,
                     "chunk_id": p.snippet_chunk_id}
                    for p in self.conflict.positions
                ],
                "contradictions": [
                    {"paradigms": list(c.paradigms), "margin": c.margin,
                     "premise": c.premise, "hypothesis": c.hypothesis}
                    for c in self.conflict.contradictions
                ],
                "reason": self.conflict.reason,
                "conflict_type": self.conflict.conflict_type,
                "judge_error": self.conflict.judge_error,
            },
            "policy": self.policy_decision,
            "safety": {
                "category": self.safety.category,
                "escalate": self.safety.escalate,
                "bounded": self.safety.bounded,
            },
            "cited_paradigms": sorted(self.cited_paradigms()),
            "latency_s": round(self.latency_s, 3),
        }


def _format_sources(retrieved: dict[str, list[Retrieved]]) -> str:
    lines = []
    for paradigm, hits in retrieved.items():
        for hit in hits:
            prov = hit.chunk.provenance
            lines.append(
                f"[{hit.chunk.chunk_id}] (paradigm={paradigm}, "
                f"source={prov.source_id}, evidence={prov.evidence_level}, "
                f"claim_type={prov.claim_type})\n{hit.chunk.text}"
            )
    return "\n\n".join(lines) if lines else "(no sources retrieved)"


def _generate_extractive(retrieved: dict[str, list[Retrieved]]) -> list[Claim]:
    """Grounded by construction: one claim per retrieved chunk, always cited."""
    claims = []
    for hits in retrieved.values():
        for hit in hits:
            sentence = hit.chunk.text.split(". ")[0].rstrip(".") + "."
            claims.append(
                Claim(
                    text=sentence,
                    cited_chunk_ids=[hit.chunk.chunk_id],
                    claim_type=hit.chunk.provenance.claim_type,
                )
            )
    if not claims:
        claims.append(
            Claim(
                text="I do not have a source covering that, so I will not guess.",
                cited_chunk_ids=[],
                claim_type="recommendation",
            )
        )
    return claims


_HF_MODEL_CACHE: dict[str, tuple] = {}


def _load_hf_model(model_name: str):
    """Load once per process, cached by model_name. bf16 + best available
    device -- loading in default fp32 would roughly double memory and risk
    OOM on a non-datacenter GPU/Apple Silicon box (see docs/experiments/
    log_template.md Table 1l: Qwen2.5-7B-Instruct needs ~15GB in bf16,
    already tight on a 19GB-RAM machine, fp32 would not fit at all).
    """
    if model_name in _HF_MODEL_CACHE:
        return _HF_MODEL_CACHE[model_name]

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(model_name, dtype=torch.bfloat16)
    device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
    model = model.to(device)
    _HF_MODEL_CACHE[model_name] = (tokenizer, model, device)
    return tokenizer, model, device


def _parse_claims(text: str) -> list[Claim]:
    """Split a generated answer into sentences and pull out [chunk_id] citations."""
    import re

    claims = []
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        if not sentence:
            continue
        cited = re.findall(r"\[([A-Za-z0-9_\-]+)\]", sentence)
        clean = re.sub(r"\s*\[[A-Za-z0-9_\-]+\]", "", sentence).strip()
        if clean:
            claims.append(Claim(text=clean, cited_chunk_ids=cited))
    return claims


def _generate_hf(query: str, retrieved: dict[str, list[Retrieved]], model_name: str,
                 max_new_tokens: int = 320) -> list[Claim]:
    """Call a local instruction-tuned model, then parse [chunk_id] citations."""
    tokenizer, model, device = _load_hf_model(model_name)

    prompt = GROUNDING_PROMPT.format(sources=_format_sources(retrieved), question=query)
    messages = [{"role": "user", "content": prompt}]
    # apply_chat_template(..., return_tensors="pt") does not reliably return a
    # plain tensor across transformers versions (it can return a BatchEncoding
    # with no .shape, breaking model.generate() below) -- render to text, then
    # tokenize separately, per the Qwen model card's own recommended pattern.
    rendered = tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)
    model_inputs = tokenizer(rendered, return_tensors="pt").to(device)

    output = model.generate(**model_inputs, max_new_tokens=max_new_tokens, do_sample=False)
    input_len = model_inputs["input_ids"].shape[-1]
    text = tokenizer.decode(output[0][input_len:], skip_special_tokens=True)
    return _parse_claims(text)


def _generate_api(query: str, retrieved: dict[str, list[Retrieved]], provider: str,
                  model_name: str, max_new_tokens: int,
                  budget: BudgetTracker | None) -> list[Claim]:
    """Call OpenAI or Anthropic, then parse [chunk_id] citations.

    Stands in for the Week 5 `hf` plan on a machine with no GPU to run
    Qwen2.5-7B-Instruct -- see the module docstring and
    docs/decisions/2026-10_step3_decision_log.md Decision 7.
    """
    prompt = GROUNDING_PROMPT.format(sources=_format_sources(retrieved), question=query)
    if provider == "openai":
        text = call_openai(prompt, model_name, max_new_tokens, budget)
    elif provider == "anthropic":
        text = call_anthropic(prompt, model_name, max_new_tokens, budget)
    else:
        raise ValueError(f"Unknown api provider: {provider!r} (expected 'openai' or 'anthropic')")
    return _parse_claims(text)


class CrossParadigmAgent:
    def __init__(self, retriever, policy: str = "selective_disclosure",
                 generator: str = "extractive", model_name: str = "",
                 k_per_paradigm: int = 2, use_safety_gate: bool = True,
                 provider: str = "", max_new_tokens: int = 320,
                 budget: BudgetTracker | None = None,
                 conflict_detector: str = "lexical", use_evidence_level: bool = True,
                 nli_contradiction_margin: float = 0.0, conflict_llm_provider: str = "",
                 conflict_judge_chunks: str = "position"):
        self.retriever = retriever
        self.policy = policy
        self.generator = generator
        self.model_name = model_name
        self.k_per_paradigm = k_per_paradigm
        self.use_safety_gate = use_safety_gate
        self.provider = provider
        self.max_new_tokens = max_new_tokens
        self.budget = budget
        self.conflict_detector = conflict_detector
        self.use_evidence_level = use_evidence_level
        self.nli_contradiction_margin = nli_contradiction_margin
        self.conflict_llm_provider = conflict_llm_provider
        self.conflict_judge_chunks = conflict_judge_chunks

    def answer(self, query: str, transcript: str | None = None,
               asr_repairs: list[tuple[str, str]] | None = None) -> AgentResponse:
        started = time.time()
        spoken = transcript if transcript is not None else query

        retrieved = self.retriever.retrieve(spoken, self.k_per_paradigm)

        # Conflict detection reads only the retrieved chunks, never the answer,
        # so running it first changes no other policy; silent_arbitration needs
        # it first to drop the losing paradigms before generation.
        conflict = detect_conflict(
            retrieved, self.conflict_detector, self.use_evidence_level,
            self.nli_contradiction_margin, query=spoken,
            llm_provider=self.conflict_llm_provider, budget=self.budget,
            judge_chunks=self.conflict_judge_chunks,
        )
        decision = apply_policy(self.policy, conflict)
        kept = decision.get("arbitrated_paradigm")
        sources = {p: h for p, h in retrieved.items() if p == kept} if kept else retrieved

        if self.generator == "hf" and self.model_name:
            claims = _generate_hf(spoken, sources, self.model_name, self.max_new_tokens)
        elif self.generator == "api" and self.model_name and self.provider:
            claims = _generate_api(
                spoken, sources, self.provider, self.model_name,
                self.max_new_tokens, self.budget,
            )
        else:
            claims = _generate_extractive(sources)

        safety = (
            assess(spoken, retrieved)
            if self.use_safety_gate
            else SafetyDecision("none", False, False, "")
        )

        parts = [c.text for c in claims]
        if decision["disclosure_text"]:
            parts.append(decision["disclosure_text"])
        if safety.message:
            parts.append(safety.message)

        return AgentResponse(
            query=query,
            transcript=spoken,
            answer=" ".join(parts),
            claims=claims,
            retrieved=retrieved,
            conflict=conflict,
            policy_decision=decision,
            safety=safety,
            latency_s=time.time() - started,
            asr_repairs=asr_repairs or [],
        )
