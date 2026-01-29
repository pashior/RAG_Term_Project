from __future__ import annotations

from dataclasses import dataclass, field

from model.Hit import Hit


@dataclass
class Context:
    original_question: str = ""
    hits: list[Hit] = field(default_factory=list)
    final_answer: str = ""
