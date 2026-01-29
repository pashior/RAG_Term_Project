from __future__ import annotations

import os
from typing import Optional

from interfaces.LLMClient import LLMClient


class GeminiLLMClient(LLMClient):
    """Google Gemini (Generative AI) client wrapper.

    Configuration (recommended via env):
      export GEMINI_API_KEY=...

    params:
      llmProvider: "gemini"
      geminiModel: "gemini-1.5-flash"   # example
      geminiApiKey: "..."               # optional; prefer env

    Notes:
    - Uses the `google-generativeai` Python package.
    - If json_mode=True, it will strongly instruct JSON-only output and, when
      supported by the installed SDK version, request JSON MIME type.
    """

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-1.5-flash") -> None:
        self.api_key = (api_key or os.environ.get("GEMINI_API_KEY") or "").strip()
        self.model = str(model).strip() or "gemini-1.5-flash"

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
        self._model = genai.GenerativeModel(self.model)
    
    def complete(
        self,
        prompt: str,
        *,
        temperature: float = 0.2,
        max_tokens: int = 512,
        json_mode: bool = False,
    ) -> str:
        prompt = (prompt or "").strip()
        if not prompt:
            return ""

        # Gemini JSON mode support varies across SDK versions.
        # We do two things:
        # 1) Add an explicit instruction to output JSON only.
        # 2) If available, set response_mime_type="application/json".
        generation_config_kwargs = {
            "temperature": float(temperature),
            "max_output_tokens": int(max_tokens),
        }

        if json_mode:
            prompt = "Return valid JSON only. No markdown. No extra text.\n\n" + prompt
            # Best-effort: request JSON MIME type when supported.
            generation_config_kwargs["response_mime_type"] = "application/json"

        try:
            GenerationConfig = getattr(self._genai.types, "GenerationConfig", None)
            if GenerationConfig is not None:
                gen_cfg = GenerationConfig(**generation_config_kwargs)
                resp = self._model.generate_content(prompt, generation_config=gen_cfg)
            else:
                resp = self._model.generate_content(prompt, generation_config=generation_config_kwargs)
        except TypeError:
            # Older SDK versions may not accept response_mime_type
            generation_config_kwargs.pop("response_mime_type", None)
            resp = self._model.generate_content(prompt, generation_config=generation_config_kwargs)

        # The SDK usually exposes .text; keep fallback for robustness.
        """text = getattr(resp, "text", None)
        if isinstance(text, str):
            return text"""
        # Prefer joining all parts from first candidate (more robust than resp.text)
        try:
            cands = getattr(resp, "candidates", None)
            if cands:
                content = getattr(cands[0], "content", None)
                parts = getattr(content, "parts", None) if content else None
                if parts:
                    joined = "".join(
                        getattr(p, "text", "") for p in parts if getattr(p, "text", None) is not None
                    )
                    if joined.strip():
                        return joined
        except Exception:
            pass

        # Fallback to resp.text
        text = getattr(resp, "text", None)
        if isinstance(text, str) and text.strip():
            return text


        try:
            return str(resp)
        except Exception:
            return ""
