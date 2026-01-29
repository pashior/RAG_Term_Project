from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Hit:
    doc_id: str
    chunk_id: int
    score: float
    text: str
