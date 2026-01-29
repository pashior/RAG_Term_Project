from __future__ import annotations

import math
from typing import List

from interfaces.EmbeddingClient import EmbeddingClient
from interfaces.Retriever import Retriever
from model.Hit import Hit
from model.VectorIndex import VectorIndex


def _cosine(a: List[float], b: List[float]) -> float:
    if not a or not b:
        return 0.0
    n = min(len(a), len(b))
    dot = 0.0
    na = 0.0
    nb = 0.0
    for i in range(n):
        av = float(a[i])
        bv = float(b[i])
        dot += av * bv
        na += av * av
        nb += bv * bv
    if na <= 0.0 or nb <= 0.0:
        return 0.0
    return dot / (math.sqrt(na) * math.sqrt(nb))


class EmbeddingRetriever(Retriever):
    def __init__(self, embedding_client: EmbeddingClient, *, top_k: int = 20) -> None:
        self.embedding_client = embedding_client
        self.top_k = max(1, int(top_k))

    def retrieve(self, query_text: str, index: VectorIndex) -> list[Hit]:
        question = (query_text or "").strip()
        if not question or index is None or not index.keys or not index.vectors:
            return []

        q_vec = self.embedding_client.embed([question], task_type="RETRIEVAL_QUERY")[0]

        scored: list[tuple[float, str]] = []
        for key, vec in zip(index.keys, index.vectors):
            s = _cosine(q_vec, vec)
            scored.append((s, key))

        scored.sort(key=lambda x: x[0], reverse=True)
        out: list[Hit] = []
        for score, key in scored[: self.top_k]:
            rec = index.chunk_store.get(key) or {}
            out.append(
                Hit(
                    doc_id=str(rec.get("docId", "")),
                    chunk_id=int(rec.get("chunkId", 0)),
                    score=float(score),
                    text=str(rec.get("text", "")),
                )
            )
        return out
