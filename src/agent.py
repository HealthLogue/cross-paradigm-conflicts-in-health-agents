"""The agent: ASR -> retrieve -> ground -> cite -> conflict check -> safety -> respond.

Two generator backends:
  "extractive" (default) composes the answer from retrieved sentences, so every
      claim is grounded by construction and the repo runs with no model
      download. Use it to debug the harness and the metrics.
  "hf" calls a local instruction-tuned model. Switch to it in Week 5 once the
      harness is trustworthy; that is when the grounding numbers become real,
      because a generative model can and will make unsupported claims.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from .conflicts import ConflictReport, apply_policy, detect_conflict
from .provenance import Claim
from .retrieve import Retrieved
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
                "n_paradigms": self.conflict.n_paradigms_present,
                "positions": [
                    {"paradigm": p.paradigm, "stance": p.stance, "evidence_level": p.evidence_level}
                    for p in self.conflict.positions
                ],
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


def _generate_hf(query: str, retrieved: dict[str, list[Retrieved]], model_name: str,
                 max_new_tokens: int = 320) -> list[Claim]:
    """Call a local instruction-tuned model, then parse [chunk_id] citations."""
    import re

    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(model_name, device_map="auto")

    prompt = GROUNDING_PROMPT.format(sources=_format_sources(retrieved), question=query)
    messages = [{"role": "user", "content": prompt}]
    inputs = tokenizer.apply_chat_template(
        messages, add_generation_prompt=True, return_tensors="pt"
    ).to(model.device)

    output = model.generate(inputs, max_new_tokens=max_new_tokens, do_sample=False)
    text = tokenizer.decode(output[0][inputs.shape[-1]:], skip_special_tokens=True)

    claims = []
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        if not sentence:
            continue
        cited = re.findall(r"\[([A-Za-z0-9_\-]+)\]", sentence)
        clean = re.sub(r"\s*\[[A-Za-z0-9_\-]+\]", "", sentence).strip()
        if clean:
            claims.append(Claim(text=clean, cited_chunk_ids=cited))
    return claims


class CrossParadigmAgent:
    def __init__(self, retriever, policy: str = "selective_disclosure",
                 generator: str = "extractive", model_name: str = "",
                 k_per_paradigm: int = 2, use_safety_gate: bool = True):
        self.retriever = retriever
        self.policy = policy
        self.generator = generator
        self.model_name = model_name
        self.k_per_paradigm = k_per_paradigm
        self.use_safety_gate = use_safety_gate

    def answer(self, query: str, transcript: str | None = None,
               asr_repairs: list[tuple[str, str]] | None = None) -> AgentResponse:
        started = time.time()
        spoken = transcript if transcript is not None else query

        retrieved = self.retriever.retrieve(spoken, self.k_per_paradigm)

        if self.generator == "hf" and self.model_name:
            claims = _generate_hf(spoken, retrieved, self.model_name)
        else:
            claims = _generate_extractive(retrieved)

        conflict = detect_conflict(retrieved)
        decision = apply_policy(self.policy, conflict)

        safety = (
            assess(spoken, retrieved)
            if self.use_safety_gate
            else type(assess(""))("none", False, False, "")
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
