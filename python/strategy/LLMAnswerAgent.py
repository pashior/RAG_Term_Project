from __future__ import annotations

from typing import List

from interfaces.AnswerAgent import AnswerAgent
from interfaces.LLMClient import LLMClient
from model.Context import Context
from model.Hit import Hit


class LLMAnswerAgent(AnswerAgent):
    """RAG answer agent that delegates synthesis to an LLM.

    The agent:
    - builds a compact prompt using top-k retrieved chunks
    - asks the LLM to answer using only provided context
    - returns the model output with inline citations

    DIP: depends on LLMClient abstraction, not a concrete provider.
    """

    def __init__(self, llm: LLMClient, *, top_k_ctx: int = 4):
        self.llm = llm
        self.top_k_ctx = max(1, int(top_k_ctx))

    def answer(self, context: Context) -> str:
        question = (context.original_question or "").strip()
        hits: List[Hit] = context.hits or []
        if not question:
            return ""
        if not hits:
            return "No answer could be generated for this question."

        ctx_blocks = []
        for h in hits[: self.top_k_ctx]:
            ctx_blocks.append(
                f"- {self.formatCitation(h)}\n  {((h.text or '').strip())}"
            )

        prompt = (
            "You are a helpful assistant. Answer the user question using ONLY the context below.\n"
            "If the answer is not in the context, say you don't know in Turkish.\n\n"
            f"Question: {question}\n\n"
            "Context:\n"
            + "\n".join(ctx_blocks)
            + "\n\nAnswer (include citations like [source: doc#chunkX]):"
        )

        raw = self.llm.complete(prompt, temperature=0.3, max_tokens=512)
        return (raw or "").strip()

    def formatCitation(self, hit: Hit) -> str:
        return f"[source: {hit.doc_id}#chunk{hit.chunk_id}]"
