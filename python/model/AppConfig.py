from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List


@dataclass
class AppConfig:
    # One-time ingestion inputs
    docPaths: List[str] = field(default_factory=list)
    # Backward compatibility (single doc)
    docPath: str = ""

    # Persisted artifacts
    artifactDir: str = "artifacts"
    vectorIndexFile: str = "vector_index.json"
    chunksFile: str = "chunks.jsonl"

    # Chunking
    chunkSize: int = 900
    chunkOverlap: int = 150

    # Strategies
    enrichmentStrategy: str = "llm"   # llm | heuristic | noop
    rerankingStrategy: str = "llm"    # llm | simple | noop
    answerStrategy: str = "llm"       # llm | template (optional)

    # Optional stopwords (kept for future hybrid)
    stopwords: List[str] = field(default_factory=list)

    # Free-form params for providers/strategies
    params: dict[str, Any] = field(default_factory=dict)

    def resolved_doc_paths(self) -> List[str]:
        if self.docPaths:
            return list(self.docPaths)
        return [self.docPath] if self.docPath else []
