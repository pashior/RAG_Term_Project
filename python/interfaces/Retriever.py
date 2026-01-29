from __future__ import annotations

from abc import ABC, abstractmethod

from model.Hit import Hit
from model.VectorIndex import VectorIndex


class Retriever(ABC):
    @abstractmethod
    def retrieve(self, query_text: str, index: VectorIndex) -> list[Hit]:
        """Retrieve candidate chunks for a query."""
        raise NotImplementedError
