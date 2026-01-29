from __future__ import annotations

from dataclasses import dataclass
from typing import Any, List, Optional

from interfaces.EmbeddingClient import EmbeddingClient
from interfaces.LLMClient import LLMClient


class FakeLLMClient(LLMClient):
    """Deterministic LLM stub for unit tests.

    You can either set a fixed response, or provide a callable for dynamic routing.
    """

    def __init__(self, response: str = "", router: Optional[callable] = None) -> None:
        self.response = response
        self.router = router
        self.calls: List[dict[str, Any]] = []

    def complete(
        self,
        prompt: str,
        *,
        temperature: float = 0.2,
        max_tokens: int = 512,
        json_mode: bool = False,
    ) -> str:
        self.calls.append(
            {
                "prompt": prompt,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "json_mode": json_mode,
            }
        )
        if self.router is not None:
            return str(self.router(prompt, temperature=temperature, max_tokens=max_tokens, json_mode=json_mode))
        return self.response


class CountingEmbeddingClient(EmbeddingClient):
    """Embedding stub that produces simple, deterministic vectors and records calls."""

    def __init__(self, dim: int = 4) -> None:
        self.dim = int(dim)
        self.calls: List[dict[str, Any]] = []

    def embed(self, texts: list[str], **kwargs: Any) -> list[list[float]]:  # type: ignore[override]
        self.calls.append({"texts": list(texts), "kwargs": dict(kwargs)})

        out: list[list[float]] = []
        for t in texts:
            t = t or ""
            # A tiny embedding: [length, vowels, digits, spaces] truncated/padded to dim
            vec = [
                float(len(t)),
                float(sum(ch in "aeıioöuüAEIİOÖUÜ" for ch in t)),
                float(sum(ch.isdigit() for ch in t)),
                float(sum(ch.isspace() for ch in t)),
            ]
            if self.dim <= len(vec):
                out.append(vec[: self.dim])
            else:
                out.append(vec + [0.0] * (self.dim - len(vec)))
        return out


@dataclass
class StubRetriever:
    hits: Any

    def retrieve(self, query_text: str, index: Any) -> Any:
        return self.hits


@dataclass
class StubReranker:
    fn: Any

    def rerank(self, query_text: str, hits: Any) -> Any:
        return self.fn(query_text, hits)


@dataclass
class StubAnswerAgent:
    answer_text: str
    last_context: Any = None

    def answer(self, context: Any) -> str:
        self.last_context = context
        return self.answer_text
