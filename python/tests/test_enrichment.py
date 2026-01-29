from __future__ import annotations

import json

from model.AppConfig import AppConfig
from model.Chunk import Chunk
from strategy.HeuristicChunkEnricher import HeuristicChunkEnricher
from strategy.LLMChunkEnricher import LLMChunkEnricher

from tests.test_doubles import FakeLLMClient


def test_heuristic_enricher_produces_keywords_and_summary() -> None:
    cfg = AppConfig(params={"keywordTopN": 3, "summarySentences": 1}, stopwords=[])
    enr = HeuristicChunkEnricher(cfg)

    chunks = [
        Chunk(
            doc_id="d",
            chunk_id=0,
            text="Kayıt yenileme işlemi e-Devlet üzerinden yapılır. Son gün 1 Ocak 2026!",
            start_offset=0,
            end_offset=10,
        )
    ]
    out = enr.enrich(chunks)
    assert out[0].keywords
    assert len(out[0].keywords) <= 3
    assert out[0].summary
    # summary should be based on original text sentences
    assert out[0].summary in out[0].text


def test_heuristic_enricher_respects_stopwords() -> None:
    cfg = AppConfig(params={"keywordTopN": 5, "summarySentences": 1}, stopwords=["kayıt"])
    enr = HeuristicChunkEnricher(cfg)
    c = Chunk("d", 0, "Kayıt yenileme kayıt yenileme kayıt.", 0, 10)
    enr.enrich([c])
    assert "kayıt" not in (c.keywords or [])


def test_llm_enricher_parses_json_and_caps_keywords() -> None:
    llm = FakeLLMClient(
        response=json.dumps({"summary": "kısa özet", "keywords": ["A", "a", "yenileme", "başvuru"]})
    )
    fallback = HeuristicChunkEnricher(AppConfig(params={"keywordTopN": 2, "summarySentences": 1}))
    enr = LLMChunkEnricher(llm, heuristic_fallback=fallback, keyword_top_n=2, summary_max_sentences=2)
    c = Chunk("d", 1, "Metin...", 0, 10)
    out = enr.enrich([c])

    assert out[0].summary == "kısa özet"
    # lowercased, unique, capped to 2
    assert out[0].keywords == ["a", "yenileme"]
    assert set(out[0].keyword_scores.keys()) == set(out[0].keywords)


def test_llm_enricher_falls_back_on_invalid_json() -> None:
    llm = FakeLLMClient(response="not json")
    fallback = HeuristicChunkEnricher(AppConfig(params={"keywordTopN": 3, "summarySentences": 1}))
    enr = LLMChunkEnricher(llm, heuristic_fallback=fallback, keyword_top_n=3, summary_max_sentences=1)

    c = Chunk(
        "d",
        2,
        "Kayıt yenileme adımları: 1) Başvur 2) Onay al. Tarih: 1 Ocak 2026.",
        0,
        10,
    )
    out = enr.enrich([c])
    assert out[0].summary  # produced by fallback
    assert out[0].keywords


def test_llm_enricher_can_extract_json_from_wrapped_text() -> None:
    llm = FakeLLMClient(
        response="Here you go:\n```json\n{\"summary\":\"özet\",\"keywords\":[\"kayıt\",\"yenileme\"]}\n```"
    )
    enr = LLMChunkEnricher(llm, heuristic_fallback=None, keyword_top_n=5, summary_max_sentences=2)
    c = Chunk("d", 3, "Metin...", 0, 10)
    out = enr.enrich([c])
    assert out[0].summary == "özet"
    assert out[0].keywords == ["kayıt", "yenileme"]
