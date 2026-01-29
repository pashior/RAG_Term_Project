from __future__ import annotations

import json
from typing import Any, Dict

from interfaces.IndexSerializer import IndexSerializer
from model.VectorIndex import VectorIndex


class JsonVectorIndexSerializer(IndexSerializer):
    """Serialize/deserialize VectorIndex as JSON."""

    def to_json(self, index: VectorIndex) -> str:
        if index is None:
            return json.dumps({}, ensure_ascii=False, indent=2)

        out: Dict[str, Any] = {
            "meta": {
                "embeddingProvider": index.embedding_provider,
                "embeddingModel": index.embedding_model,
                "dim": int(index.dim or 0),
            },
            "keys": index.keys or [],
            "vectors": index.vectors or [],
            "chunks": index.chunk_store or {},
        }
        return json.dumps(out, ensure_ascii=False, indent=2)

    def from_json(self, raw: str) -> VectorIndex:
        if not raw:
            return VectorIndex()
        obj = json.loads(raw)
        if not isinstance(obj, dict):
            return VectorIndex()

        meta = obj.get("meta") or {}
        keys = obj.get("keys") or []
        vectors = obj.get("vectors") or []
        chunks = obj.get("chunks") or {}

        index = VectorIndex(
            keys=list(keys),
            vectors=list(vectors),
            chunk_store=dict(chunks),
            embedding_provider=str(meta.get("embeddingProvider", "")),
            embedding_model=str(meta.get("embeddingModel", "")),
            dim=int(meta.get("dim") or 0),
        )
        return index
