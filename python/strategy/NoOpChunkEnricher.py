from __future__ import annotations

from typing import List

from interfaces.ChunkEnricher import ChunkEnricher
from model.Chunk import Chunk


class NoOpChunkEnricher(ChunkEnricher):
    def enrich(self, chunks: List[Chunk]) -> List[Chunk]:
        return chunks
