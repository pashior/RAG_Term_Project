from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Dict, Any


class LLMClient(ABC):
    """Minimal LLM interface.

    Keep it tiny (ISP) so you can swap providers (OpenAI, local, etc.)
    without dragging unnecessary methods around.
    """

    @abstractmethod
    def complete(
        self,
        prompt: str,
        *,
        temperature: float = 0.2,
        max_tokens: int = 512,
        json_mode: bool = False,
    ) -> str:
        pass
