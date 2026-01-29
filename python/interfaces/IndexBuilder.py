from __future__ import annotations

from abc import ABC, abstractmethod

from model.Chunk import Chunk
from model.VectorIndex import VectorIndex


class IndexBuilder(ABC):
    @abstractmethod
    def build_index(self, chunks: list[Chunk]) -> VectorIndex:
        raise NotImplementedError
