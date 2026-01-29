from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List, Tuple

from interfaces.ChunkEnricher import ChunkEnricher
from interfaces.IndexBuilder import IndexBuilder
from interfaces.IndexSerializer import IndexSerializer
from model.AppConfig import AppConfig
from model.Chunk import Chunk
from model.Chunker import Chunker
from model.VectorIndex import VectorIndex
from services.JsonChunkSerializer import chunks_to_jsonl


@dataclass
class IngestionResult:
    chunks: List[Chunk]
    index: VectorIndex


class IngestionService:
    def __init__(
        self,
        *,
        chunker: Chunker,
        enricher: ChunkEnricher,
        index_builder: IndexBuilder,
        index_serializer: IndexSerializer,
    ) -> None:
        self.chunker = chunker
        self.enricher = enricher
        self.index_builder = index_builder
        self.index_serializer = index_serializer

    def ingest(self, config: AppConfig) -> IngestionResult:
        doc_paths = config.resolved_doc_paths()
        if not doc_paths:
            raise RuntimeError("No input documents provided (docPaths/docPath).")

        all_chunks: List[Chunk] = []
        for path in doc_paths:
            doc_id = self._doc_id_from_path(path)
            chunks = self.chunker.create_chunks(
                path,
                doc_id,
                chunk_size=int(config.chunkSize),
                overlap=int(config.chunkOverlap),
            )
            all_chunks.extend(chunks)

        # Enrich each chunk with (summary + keywords)
        enriched = self.enricher.enrich(all_chunks)

        # Build embedding index over enriched representation
        index = self.index_builder.build_index(enriched)

        return IngestionResult(chunks=enriched, index=index)

    def save_artifacts(self, config: AppConfig, result: IngestionResult) -> Tuple[str, str]:
        os.makedirs(config.artifactDir, exist_ok=True)
        chunks_path = os.path.join(config.artifactDir, config.chunksFile)
        index_path = os.path.join(config.artifactDir, config.vectorIndexFile)

        with open(chunks_path, "w", encoding="utf-8") as f:
            f.write(chunks_to_jsonl(result.chunks))

        with open(index_path, "w", encoding="utf-8") as f:
            f.write(self.index_serializer.to_json(result.index))

        return chunks_path, index_path

    def load_index(self, config: AppConfig) -> VectorIndex:
        index_path = os.path.join(config.artifactDir, config.vectorIndexFile)
        if not os.path.exists(index_path):
            raise RuntimeError(f"Vector index not found. Run ingest first. Missing: {index_path}")
        with open(index_path, "r", encoding="utf-8") as f:
            raw = f.read()
        return self.index_serializer.from_json(raw)

    @staticmethod
    def _doc_id_from_path(path: str) -> str:
        base = os.path.basename(path)
        name, _ = os.path.splitext(base)
        return name or base
