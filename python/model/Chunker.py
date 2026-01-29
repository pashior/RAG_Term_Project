from __future__ import annotations

import os
import re
from typing import List

from model.Chunk import Chunk


class Chunker:
    """Sliding-window chunker for plain-text documents."""

    def load_document(self, file_path: str) -> str:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Dosya bulunamadı: {file_path}")
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    def normalize(self, text: str) -> str:
        """Minimal normalization.

        - Keeps original casing and punctuation (important for LLM summarization)
        - Collapses repeated whitespace
        """
        if not text:
            return ""
        t = text.replace("\r\n", "\n").replace("\r", "\n")
        t = re.sub(r"[\t\f\v]+", " ", t)
        t = re.sub(r"[ ]{2,}", " ", t)
        t = re.sub(r"\n{3,}", "\n\n", t)
        return t.strip()

    def create_chunks_from_text(
        self,
        text: str,
        doc_id: str,
        chunk_size: int,
        overlap: int,
        min_chunk_chars: int = 30,
    ) -> List[Chunk]:
        t = self.normalize(text)
        chunks: List[Chunk] = []
        if not t:
            return chunks

        if chunk_size <= 0:
            raise ValueError("chunkSize must be > 0")
        if overlap < 0:
            raise ValueError("chunkOverlap must be >= 0")

        step = chunk_size - overlap
        if step <= 0:
            raise ValueError("chunkSize must be > chunkOverlap")

        text_len = len(t)
        chunk_id = 0
        i = 0
        while i < text_len:
            end = min(i + chunk_size, text_len)
            window = t[i:end]
            if len(window) < min_chunk_chars:
                break
            chunks.append(Chunk(doc_id, chunk_id, window, i, end))
            chunk_id += 1
            if end == text_len:
                break
            i += step
        return chunks

    def create_chunks(
        self,
        file_path: str,
        doc_id: str,
        chunk_size: int,
        overlap: int,
        min_chunk_chars: int = 30,
    ) -> List[Chunk]:
        return self.create_chunks_from_text(
            self.load_document(file_path),
            doc_id,
            chunk_size,
            overlap,
            min_chunk_chars=min_chunk_chars,
        )
