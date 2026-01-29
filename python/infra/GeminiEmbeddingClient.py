from __future__ import annotations

import os
from typing import Optional, List

from interfaces.EmbeddingClient import EmbeddingClient


class GeminiEmbeddingClient(EmbeddingClient):
    """Google Gemini embeddings wrapper.

    Uses `google-generativeai` (genai.embed_content).

    Configuration (recommended via env):
      export GEMINI_API_KEY=...

    params:
      embeddingProvider: "gemini"
      embeddingModel: "text-embedding-004"   # example
      geminiApiKey: "..."                   # optional; prefer env

    Notes:
    - Some SDK versions expect embedding models as either "text-embedding-004"
      or "models/text-embedding-004". We accept either.
    """

    def __init__(self, api_key: Optional[str] = None, model: str = "text-embedding-004") -> None:
        self.api_key = (api_key or os.environ.get("GEMINI_API_KEY") or "").strip()
        self.model = str(model).strip() or "text-embedding-004"

        try:
            import google.generativeai as genai  # type: ignore
        except Exception as e:
            raise RuntimeError(
                "google-generativeai package is not installed. Install it with `pip install google-generativeai`."
            ) from e

        if not self.api_key:
            raise RuntimeError("Missing Gemini API key. Set params.geminiApiKey or env GEMINI_API_KEY.")

        genai.configure(api_key=self.api_key)
        self._genai = genai

    def embed(self, texts: list[str], task_type: str="RETRIEVAL_DOCUMENT", output_dimension: int=768) -> list[list[float]]:
        clean: List[str] = [(t if t is not None else "") for t in texts]
        out: List[List[float]] = []

        # genai.embed_content is typically single-input; keep it simple and robust.
        for t in clean:
            resp = self._genai.embed_content(
                model=self.model,
                content=t,
                task_type=task_type,
                output_dimensionality=output_dimension
            )
            emb = resp.get("embedding") if isinstance(resp, dict) else getattr(resp, "embedding", None)
            if not isinstance(emb, list):
                raise RuntimeError(f"Unexpected embedding response from Gemini: {type(resp)}")
            out.append([float(x) for x in emb])
        return out
