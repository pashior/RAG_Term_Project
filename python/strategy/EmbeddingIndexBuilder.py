from __future__ import annotations

from typing import List

from interfaces.EmbeddingClient import EmbeddingClient
from interfaces.IndexBuilder import IndexBuilder
from model.Chunk import Chunk
from model.VectorIndex import VectorIndex


class EmbeddingIndexBuilder(IndexBuilder):
    def __init__(
        self,
        embedding_client: EmbeddingClient,
        *,
        embedding_provider: str = "",
        embedding_model: str = "",
        batch_size: int = 64,
    ) -> None:
        self.embedding_client = embedding_client
        self.embedding_provider = embedding_provider
        self.embedding_model = embedding_model
        self.batch_size = max(1, int(batch_size))

    def build_index(self, chunks: List[Chunk]) -> VectorIndex:
        index = VectorIndex(
            embedding_provider=str(self.embedding_provider),
            embedding_model=str(self.embedding_model),
        )
        if not chunks:
            return index

        # Build enriched_texts and chunk_store
        keys: List[str] = []
        enriched_texts: List[str] = []
        for c in chunks:
            key = f"{c.doc_id}#{c.chunk_id}"
            summary = (c.summary or "").strip()
            kws = [k.strip() for k in (c.keywords or []) if k and str(k).strip()]

            enriched = summary
            if kws:
                enriched = (enriched + "\n\nKeywords: " if enriched else "Keywords: ") + ", ".join(kws)

            keys.append(key)
            enriched_texts.append(enriched or (c.text or "")[:2000])

            index.chunk_store[key] = {
                "docId": c.doc_id,
                "chunkId": c.chunk_id,
                "text": c.text,
                "summary": summary,
                "keywords": kws,
                "enrichedText": enriched,
                "startOffset": c.start_offset,
                "endOffset": c.end_offset,
            }

        # Embed in batches
        vectors: List[List[float]] = []
        for i in range(0, len(enriched_texts), self.batch_size):
            batch = enriched_texts[i : i + self.batch_size]
            batch_vecs = self.embedding_client.embed(batch)
            vectors.extend(batch_vecs)

        index.keys = keys
        index.vectors = vectors
        index.dim = len(vectors[0]) if vectors and vectors[0] else 0
        return index
