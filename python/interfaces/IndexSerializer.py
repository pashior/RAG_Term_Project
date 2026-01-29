from __future__ import annotations

from abc import ABC, abstractmethod

from model.VectorIndex import VectorIndex


class IndexSerializer(ABC):
    @abstractmethod
    def to_json(self, index: VectorIndex) -> str:
        raise NotImplementedError

    @abstractmethod
    def from_json(self, raw: str) -> VectorIndex:
        raise NotImplementedError
