from __future__ import annotations

import os
from typing import Optional, Dict, Any, List

from interfaces.LLMClient import LLMClient


class GroqChatCompletionsLLMClient(LLMClient):
    """Groq client wrapper using Groq's official Python SDK.

    Configuration:
      params:
        llmProvider: "groq"
        groqApiKey: ""                 # or env GROQ_API_KEY
        groqModel: "llama3-8b-8192"    # example

    Notes:
    - Uses Chat Completions API.
    - When json_mode=True, passes response_format={"type":"json_object"} and a
      system message telling the model to output JSON only.
    """

    def __init__(self, api_key: Optional[str] = None, model: str = "llama3-8b-8192") -> None:
        self.api_key = (api_key or os.environ.get("GROQ_API_KEY") or "").strip()
        self.model = model

        try:
            from groq import Groq  # type: ignore
        except Exception as e:
            raise RuntimeError(
                "groq package is not installed. Install it with `pip install groq`."
            ) from e

        if not self.api_key:
            raise RuntimeError("Missing Groq API key. Set params.groqApiKey or env GROQ_API_KEY.")

        self._client = Groq(api_key=self.api_key)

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

        messages: List[Dict[str, Any]]
        if json_mode:
            # JSON Object Mode requires explicit instruction.
            messages = [
                {"role": "system", "content": "Return valid JSON only. No extra text."},
                {"role": "user", "content": prompt},
            ]
            completion = self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"},
            )
        else:
            messages = [{"role": "user", "content": prompt}]
            completion = self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

        try:
            return completion.choices[0].message.content or ""
        except Exception:
            return str(completion)
