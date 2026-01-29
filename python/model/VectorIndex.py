from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class VectorIndex:
    """JSON-serializable embedding index."""

    # keys[i] aligns with vectors[i]
    keys: List[str] = field(default_factory=list)
    vectors: List[List[float]] = field(default_factory=list)

    # key -> record containing: docId, chunkId, text, summary, keywords, enrichedText
    chunk_store: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    # metadata
    embedding_provider: str = ""
    embedding_model: str = ""
    dim: int = 0
