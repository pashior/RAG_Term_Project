from __future__ import annotations

import re
from typing import List

from interfaces.Reranker import Reranker
from model.Hit import Hit


def _terms(query_text: str) -> List[str]:
    q = (query_text or "").lower()
    parts = re.findall(r"[\w\u00C0-\u024F\u1E00-\u1EFF]+", q)
    return [p for p in parts if len(p) >= 3]


class SimpleReranker(Reranker):
    """Lightweight reranker without model calls.

    - Starts from embedding similarity score
    - Adds a small proximity bonus if multiple query terms appear close together in chunk text
    """

    def rerank(self, query_text: str, hits: list[Hit]) -> list[Hit]:
        if not hits:
            return []

        terms = _terms(query_text)
        scored: list[tuple[Hit, float]] = []
        for h in hits:
            base = float(h.score)
            prox = float(self._proximity_bonus(h.text, terms))
            scored.append((h, base + prox))

        scored.sort(key=lambda x: (-x[1], x[0].doc_id, x[0].chunk_id))
        return [h for h, _ in scored]

    def _proximity_bonus(self, text: str, terms: List[str]) -> float:
        if not text or len(terms) < 2:
            return 0.0
        t = text.lower()
        # bonus if any pair appears within 25 chars
        for i in range(len(terms)):
            for j in range(i + 1, len(terms)):
                p1 = t.find(terms[i])
                p2 = t.find(terms[j])
                if p1 >= 0 and p2 >= 0 and abs(p1 - p2) <= 25:
                    return 0.05
        return 0.0
