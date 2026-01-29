from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import List, Dict, Set

from interfaces.ChunkEnricher import ChunkEnricher
from model.AppConfig import AppConfig
from model.Chunk import Chunk
from services.TextUtils import tokenize, split_sentences, is_noise_token


class HeuristicChunkEnricher(ChunkEnricher):
    """Dependency-free enrichment: TF-IDF keywords + extractive summary.

    - Keywords: top-N TF-IDF terms per chunk (stopwords filtered)
    - Summary: top-M sentences scored by keyword coverage

    This gives you a strong baseline; you can later replace with an LLM-backed enricher
    without changing any pipeline code (DIP + Protected Variations).
    """

    def __init__(self, config: AppConfig):
        self.config = config
        params = config.params or {}

        self.keyword_top_n = self._parse_int(params.get("keywordTopN"), 8)
        self.summary_sentences = self._parse_int(params.get("summarySentences"), 2)

        # Stopwords
        self.stop_words: Set[str] = set()
        for s in (config.stopwords or []):
            if s and s.strip():
                self.stop_words.add(s.lower().strip())

    def enrich(self, chunks: List[Chunk]) -> List[Chunk]:
        if not chunks:
            return chunks

        # 1) Document frequency across chunks (for IDF)
        df: Dict[str, int] = defaultdict(int)
        per_chunk_terms: List[List[str]] = []

        for c in chunks:
            terms = [t for t in tokenize(c.text) if not is_noise_token(t) and t not in self.stop_words]
            per_chunk_terms.append(terms)
            for t in set(terms):
                df[t] += 1

        n = len(chunks)

        # 2) Enrich each chunk
        for c, terms in zip(chunks, per_chunk_terms):
            if not terms:
                c.keywords = []
                c.keyword_scores = {}
                c.summary = ""
                continue

            tf = Counter(terms)
            total = sum(tf.values()) or 1

            # TF-IDF score
            scores: Dict[str, float] = {}
            for term, freq in tf.items():
                tf_norm = freq / total
                idf = math.log((n + 1) / (df[term] + 1)) + 1.0
                scores[term] = tf_norm * idf

            # Select top keywords
            top = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[: self.keyword_top_n]
            c.keywords = [k for k, _ in top]
            c.keyword_scores = {k: float(v) for k, v in top}

            # Summary (extractive)
            c.summary = self._summarize(c.text, c.keyword_scores, self.summary_sentences)

        return chunks

    def _summarize(self, text: str, keyword_scores: Dict[str, float], k: int) -> str:
        sentences = split_sentences(text)
        if not sentences:
            return ""

        # Score sentences by sum of keyword scores present (simple but effective)
        scored = []
        keys = set(keyword_scores.keys())
        for s in sentences:
            toks = set(tokenize(s))
            present = toks.intersection(keys)
            score = sum(keyword_scores[t] for t in present)
            scored.append((score, s))

        # If all scores are 0 (e.g., no punctuation), fallback to first sentences
        if max((sc[0] for sc in scored), default=0.0) <= 0.0:
            return " ".join(sentences[: max(1, k)])

        top_sents = sorted(scored, key=lambda x: (-x[0], len(x[1])))[: max(1, k)]
        # Keep original order for readability
        chosen = set(s for _, s in top_sents)
        ordered = [s for s in sentences if s in chosen]
        return " ".join(ordered)

    def _parse_int(self, obj, default_val: int) -> int:
        if isinstance(obj, int):
            return obj
        if isinstance(obj, str):
            try:
                return int(obj)
            except ValueError:
                return default_val
        return default_val
