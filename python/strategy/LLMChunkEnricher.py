from __future__ import annotations

import json
from typing import List, Optional

from interfaces.ChunkEnricher import ChunkEnricher
from interfaces.LLMClient import LLMClient
from model.Chunk import Chunk
from strategy.HeuristicChunkEnricher import HeuristicChunkEnricher


def _safe_json_extract(s: str) -> Optional[dict]:
    if not s:
        return None
    s = s.strip()
    # Direct parse
    try:
        obj = json.loads(s)
        return obj if isinstance(obj, dict) else None
    except Exception:
        pass
    # Try to locate first JSON object
    start = s.find("{")
    end = s.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    try:
        obj = json.loads(s[start : end + 1])
        return obj if isinstance(obj, dict) else None
    except Exception:
        return None


class LLMChunkEnricher(ChunkEnricher):
    """LLM-based enrichment for summary + keywords.

    Behavior:
    - For each chunk, calls LLM to produce STRICT JSON:
        {"summary": "...", "keywords": ["k1", ...]}
    - If output cannot be parsed, falls back to HeuristicChunkEnricher.
    """

    def __init__(
        self,
        llm: LLMClient,
        heuristic_fallback: Optional[HeuristicChunkEnricher] = None,
        *,
        keyword_top_n: int = 8,
        summary_max_sentences: int = 2,
        temperature: float = 0.2,
        max_tokens: int = 256,
    ) -> None:
        self.llm = llm
        self.keyword_top_n = int(keyword_top_n)
        self.summary_max_sentences = int(summary_max_sentences)
        self.temperature = float(temperature)
        self.max_tokens = int(max_tokens)
        self.fallback = heuristic_fallback

    def enrich(self, chunks: List[Chunk]) -> List[Chunk]:
        if not chunks:
            return []

        out: List[Chunk] = []
        for c in chunks:
            if c is None or not c.text:
                out.append(c)
                continue

            prompt = (
    "SYSTEM:\n"
    "You are a precise information extraction system for Retrieval-Augmented Generation (RAG).\n"
    "Do not add facts not present in the TEXT. Do not guess.\n"
    "Prefer concrete details over generic wording.\n\n"
    "USER:\n"
    "Given the TEXT, return STRICT JSON with exactly two keys:\n"
    "- summary: a short, clear, retrieval-optimized summary in TURKISH\n"
    "- keywords: a list of {k} unique lowercase keywords/phrases (1-3 words each)\n\n"
    "Summary constraints:\n"
    "- {summary_sents} sentences maximum AND max 60 words total.\n"
    "- Use simple, unambiguous language.\n"
    "- Keep key entities, terms, numbers, dates, thresholds, steps, conditions, exceptions.\n"
    "- If the TEXT describes a procedure, summarize as: Amaç + Adımlar + Koşullar/İstisnalar.\n"
    "- Do NOT start with filler like: 'Bu metin...', 'Bu bölüm...', 'Metinde...'.\n\n"
    "Keyword constraints:\n"
    "- Must be unique, lowercase, and useful for retrieval.\n"
    "- Include domain terms and named entities (as written), plus critical actions (e.g., 'yenileme', 'başvuru').\n"
    "- Prefer specific phrases over broad words.\n\n"
    "Output rules:\n"
    "- Output must be valid JSON only. No markdown. No extra text.\n\n"
    "TEXT:\n"
    "{text}"
).format(
    summary_sents=self.summary_max_sentences,
    k=self.keyword_top_n,
    text=c.text[:6000]
)

            try:
                raw = self.llm.complete(
                    prompt,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                    json_mode=True,
                )
                obj = _safe_json_extract(raw)
                if obj and isinstance(obj.get("summary"), str) and isinstance(obj.get("keywords"), list):
                    c.summary = obj.get("summary", "").strip()
                    kws = [str(x).strip().lower() for x in obj.get("keywords", []) if str(x).strip()]
                    # enforce uniqueness + cap
                    seen = set()
                    uniq = []
                    for kw in kws:
                        if kw in seen:
                            continue
                        seen.add(kw)
                        uniq.append(kw)
                    c.keywords = uniq[: self.keyword_top_n]
                    # Assign uniform weights if LLM did not provide scores
                    c.keyword_scores = {kw: float(self.keyword_top_n - i) for i, kw in enumerate(c.keywords)}
                    out.append(c)
                    continue
            except Exception:
                pass

            # Fallback
            if self.fallback is not None:
                out.append(self.fallback.enrich([c])[0])
            else:
                out.append(c)

        return out
