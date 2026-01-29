from __future__ import annotations

import json
from typing import List, Optional

from interfaces.LLMClient import LLMClient
from interfaces.Reranker import Reranker
from model.Hit import Hit


def _safe_json_extract(s: str) -> Optional[dict]:
    if not s:
        return None
    s = s.strip()
    try:
        o = json.loads(s)
        return o if isinstance(o, dict) else None
    except Exception:
        pass
    start = s.find("{")
    end = s.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    try:
        o = json.loads(s[start : end + 1])
        return o if isinstance(o, dict) else None
    except Exception:
        return None


class LLMReranker(Reranker):
    """LLM-based reranker.

    Input: top-N candidate chunks.
    Output: reordered hits based on relevance to query.
    """

    def __init__(self, llm: LLMClient, *, max_candidates: int = 5) -> None:
        self.llm = llm
        self.max_candidates = max(1, int(max_candidates))

    def rerank(self, query_text: str, hits: list[Hit]) -> list[Hit]:
        if not hits:
            return []

        cand = hits[: self.max_candidates]
        q = (query_text or "").strip()
        if not q:
            return hits

        blocks: List[str] = []
        for i, h in enumerate(cand, start=1):
            snippet = (h.text or "").strip()
            if len(snippet) > 1200:
                snippet = snippet[:1200] + "..."
            blocks.append(f"[{i}] {snippet}")

        prompt = (
            "You are a reranking system.\n"
            "Given a QUESTION and CANDIDATE PASSAGES, return STRICT JSON:\n"
            "{\"order\": [<indices from 1..N in best-to-worst order>], \"best\": <best index>}\n"
            "Rules:\n"
            "- JSON only. No markdown, no extra text.\n"
            "- Use passage relevance to answer the question.\n\n"
            f"QUESTION:\n{q}\n\n"
            "CANDIDATES:\n"
            + "\n\n".join(blocks)
        )

        try:
            raw = self.llm.complete(prompt, temperature=0.0, max_tokens=128, json_mode=True)
            obj = _safe_json_extract(raw)
            order = obj.get("order") if obj else None
            if isinstance(order, list) and order:
                # Validate indices
                idxs = []
                for x in order:
                    try:
                        v = int(x)
                    except Exception:
                        continue
                    if 1 <= v <= len(cand):
                        idxs.append(v)
                # Deduplicate in given order
                seen = set()
                uniq = []
                for v in idxs:
                    if v in seen:
                        continue
                    seen.add(v)
                    uniq.append(v)
                if uniq:
                    reranked = [cand[i - 1] for i in uniq]
                    # Append any missing candidates preserving original order
                    for h in cand:
                        if h not in reranked:
                            reranked.append(h)
                    return reranked + hits[self.max_candidates :]
        except Exception:
            pass

        return hits
