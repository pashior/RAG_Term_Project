from dataclasses import dataclass
from typing import Any


@dataclass
class TraceEvent:
    stage: str
    inputs: Any
    outputsSummary: Any
    timingMs: float
