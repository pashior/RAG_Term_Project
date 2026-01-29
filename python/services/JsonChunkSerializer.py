from __future__ import annotations

import json
from typing import List

from model.Chunk import Chunk


def chunks_to_jsonl(chunks: List[Chunk]) -> str:
    lines = []
    for c in chunks or []:
        lines.append(json.dumps(c.to_dict(), ensure_ascii=False))
    return "\n".join(lines) + ("\n" if lines else "")
