from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Dict


@dataclass
class Chunk:
    """A contiguous window of a source document.

    SOLID/GRASP note:
    - This is a pure domain entity (Information Expert) holding chunk-level data.
    - Enrichment/serialization is handled elsewhere to keep SRP intact.
    """

    doc_id: str
    chunk_id: int
    text: str
    start_offset: int
    end_offset: int

    # Enrichment fields (optional)
    summary: str = ""
    keywords: List[str] = field(default_factory=list)
    keyword_scores: Dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "docId": self.doc_id,
            "chunkId": self.chunk_id,
            "startOffset": self.start_offset,
            "endOffset": self.end_offset,
            "text": self.text,
            "summary": self.summary,
            "keywords": self.keywords,
            "keywordScores": self.keyword_scores,
        }
