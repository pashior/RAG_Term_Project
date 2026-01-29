from __future__ import annotations

from pathlib import Path

import pytest

from app.RagApp import RagApp
from model.AppConfig import AppConfig
from model.Hit import Hit
from model.VectorIndex import VectorIndex
from services.IngestionService import IngestionService
from services.JsonVectorIndexSerializer import JsonVectorIndexSerializer
from strategy.EmbeddingIndexBuilder import EmbeddingIndexBuilder
from strategy.NoOpChunkEnricher import NoOpChunkEnricher

from model.Chunker import Chunker

from tests.test_doubles import CountingEmbeddingClient, StubAnswerAgent, StubReranker, StubRetriever


def test_ingestion_service_end_to_end_save_and_load(tmp_path: Path) -> None:
    # Create a single document large enough to pass min_chunk_chars (30)
    doc = tmp_path / "doc1.txt"
    doc.write_text("A" * 200 + "\n" + "B" * 200, encoding="utf-8")

    cfg = AppConfig(
        docPaths=[str(doc)],
        artifactDir=str(tmp_path / "artifacts"),
        chunkSize=120,
        chunkOverlap=20,
    )

    emb = CountingEmbeddingClient(dim=6)
    ingestion = IngestionService(
        chunker=Chunker(),
        enricher=NoOpChunkEnricher(),
        index_builder=EmbeddingIndexBuilder(emb, embedding_provider="stub", embedding_model="v", batch_size=64),
        index_serializer=JsonVectorIndexSerializer(),
    )

    res = ingestion.ingest(cfg)
    assert res.chunks
    assert res.index.keys
    assert res.index.vectors

    chunks_path, index_path = ingestion.save_artifacts(cfg, res)
    assert Path(chunks_path).exists()
    assert Path(index_path).exists()

    loaded = ingestion.load_index(cfg)
    assert loaded.keys == res.index.keys
    assert loaded.dim == res.index.dim


def test_ingestion_service_requires_docs(tmp_path: Path) -> None:
    cfg = AppConfig(docPaths=[], docPath="", artifactDir=str(tmp_path))
    ingestion = IngestionService(
        chunker=Chunker(),
        enricher=NoOpChunkEnricher(),
        index_builder=EmbeddingIndexBuilder(CountingEmbeddingClient(dim=3)),
        index_serializer=JsonVectorIndexSerializer(),
    )
    with pytest.raises(RuntimeError):
        ingestion.ingest(cfg)


def test_ragapp_ask_orchestrates_retrieve_rerank_answer(monkeypatch) -> None:
    idx = VectorIndex(
        keys=["d#0"],
        vectors=[[1.0]],
        chunk_store={"d#0": {"docId": "d", "chunkId": 0, "text": "ctx"}},
    )

    retriever = StubRetriever(hits=[Hit("d", 0, 1.0, "ctx")])
    reranker = StubReranker(fn=lambda _q, hits: list(reversed(hits)))
    answer_agent = StubAnswerAgent(answer_text="final")

    class FakeIngestion:
        def load_index(self, _cfg):
            return idx

    class FakeFactory:
        def __init__(self, _cfg):
            pass

        def create_ingestion_service(self):
            return FakeIngestion()

        def create_retriever(self):
            return retriever

        def create_reranker(self):
            return reranker

        def create_answer_agent(self):
            return answer_agent

    # Patch the symbol imported in app.RagApp (do not touch production code)
    monkeypatch.setattr("app.RagApp.ComponentFactory", FakeFactory)

    cfg = AppConfig()
    out = RagApp.ask(cfg, "soru")
    assert out == "final"
    assert answer_agent.last_context is not None
    assert answer_agent.last_context.original_question == "soru"
    assert answer_agent.last_context.hits  # set by RagApp before answering
