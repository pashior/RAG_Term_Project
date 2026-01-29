from __future__ import annotations

import re
from typing import List, Iterable


_TR_WORD_RE = re.compile(r"[a-zğüşöçıİĞÜŞÖÇ0-9]+", re.IGNORECASE)


def tokenize(text: str) -> List[str]:
    if not text:
        return []
    return [m.group(0).lower() for m in _TR_WORD_RE.finditer(text)]


def split_sentences(text: str) -> List[str]:
    if not text:
        return []
    # Basic punctuation-based split. Keeps it deterministic and dependency-free.
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p and p.strip()]


def is_noise_token(tok: str) -> bool:
    if not tok:
        return True
    if tok.isdigit():
        return True
    # very short tokens add noise in keywording
    if len(tok) < 2:
        return True
    return False


def unique(seq: Iterable[str]) -> List[str]:
    seen = set()
    out = []
    for x in seq:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
