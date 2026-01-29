from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from model.Chunk import Chunk


class ChunkEnricher(ABC):
    """Enriches chunks with summary and keywords.

    Protected Variations: swap implementations (heuristic vs LLM) without changing callers.
    """

    @abstractmethod
    def enrich(self, chunks: List[Chunk]) -> List[Chunk]:
        pass
