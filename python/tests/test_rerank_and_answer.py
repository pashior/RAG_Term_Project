from __future__ import annotations

import json

from model.Context import Context
from model.Hit import Hit
from strategy.LLMAnswerAgent import LLMAnswerAgent
from strategy.LLMReranker import LLMReranker
from strategy.SimpleReranker import SimpleReranker

from tests.test_doubles import FakeLLMClient


def test_simple_reranker_applies_proximity_bonus() -> None:
    rr = SimpleReranker()
    hits = [
        Hit(doc_id="d", chunk_id=0, score=0.5, text="alpha ... some ... beta"),
        Hit(doc_id="d", chunk_id=1, score=0.5, text="alpha" + (" " * 200) + "beta"),
    ]
    out = rr.rerank("alpha beta", hits)
    assert out[0].chunk_id == 0


def test_llm_reranker_reorders_top_candidates() -> None:
    llm = FakeLLMClient(response=json.dumps({"order": [2, 1], "best": 2}))
    rr = LLMReranker(llm, max_candidates=2)
    hits = [
        Hit(doc_id="d", chunk_id=0, score=0.9, text="first"),
        Hit(doc_id="d", chunk_id=1, score=0.8, text="second"),
        Hit(doc_id="d", chunk_id=2, score=0.7, text="third"),
    ]
    out = rr.rerank("q", hits)
    assert [h.chunk_id for h in out[:3]] == [1, 0, 2]


def test_llm_reranker_invalid_json_returns_original() -> None:
    llm = FakeLLMClient(response="nope")
    rr = LLMReranker(llm, max_candidates=2)
    hits = [Hit("d", 0, 0.9, "a"), Hit("d", 1, 0.8, "b")]
    out = rr.rerank("q", hits)
    assert out == hits


def test_llm_answer_agent_uses_top_k_and_includes_citations_in_prompt() -> None:
    llm = FakeLLMClient(response="cevap")
    agent = LLMAnswerAgent(llm, top_k_ctx=1)

    ctx = Context(
        original_question="soru",
        hits=[Hit("doc", 7, 0.9, "metin")],
    )
    out = agent.answer(ctx)
    assert out == "cevap"
    assert llm.calls
    prompt = llm.calls[-1]["prompt"]
    assert "[source: doc#chunk7]" in prompt


def test_llm_answer_agent_empty_cases() -> None:
    llm = FakeLLMClient(response="x")
    agent = LLMAnswerAgent(llm, top_k_ctx=2)
    assert agent.answer(Context(original_question="")) == ""
    assert agent.answer(Context(original_question="q", hits=[])) == "No answer could be generated for this question."
