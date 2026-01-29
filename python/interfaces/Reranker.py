from __future__ import annotations

from abc import ABC, abstractmethod

from model.Hit import Hit


class Reranker(ABC):
    @abstractmethod
    def rerank(self, query_text: str, hits: list[Hit]) -> list[Hit]:
        """Reorder retrieved hits."""
        raise NotImplementedError
