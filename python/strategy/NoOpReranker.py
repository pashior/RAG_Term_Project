from __future__ import annotations

from interfaces.Reranker import Reranker
from model.Hit import Hit


class NoOpReranker(Reranker):
    def rerank(self, query_text: str, hits: list[Hit]) -> list[Hit]:
        return hits
