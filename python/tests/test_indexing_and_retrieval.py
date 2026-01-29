from __future__ import annotations

from model.Chunk import Chunk
from model.VectorIndex import VectorIndex
from services.JsonVectorIndexSerializer import JsonVectorIndexSerializer
from strategy.EmbeddingIndexBuilder import EmbeddingIndexBuilder
from strategy.EmbeddingRetriever import EmbeddingRetriever

from tests.test_doubles import CountingEmbeddingClient


def test_embedding_index_builder_batches_and_builds_chunk_store() -> None:
    emb = CountingEmbeddingClient(dim=4)
    b = EmbeddingIndexBuilder(emb, embedding_provider="stub", embedding_model="v1", batch_size=2)

    chunks = [
        Chunk("doc", 0, "t0", 0, 2, summary="s0", keywords=["k0", "k1"]),
        Chunk("doc", 1, "t1", 2, 4, summary="s1", keywords=[]),
        Chunk("doc", 2, "t2", 4, 6, summary="", keywords=["only"]),
    ]
    index = b.build_index(chunks)

    assert index.embedding_provider == "stub"
    assert index.embedding_model == "v1"
    assert index.dim == 4
    assert len(index.keys) == 3
    assert len(index.vectors) == 3
    assert len(index.chunk_store) == 3

    # Batch size 2 => two embedding calls (2 + 1)
    assert len(emb.calls) == 2
    assert len(emb.calls[0]["texts"]) == 2
    assert len(emb.calls[1]["texts"]) == 1

    # enrichedText should include keywords label when present
    rec0 = index.chunk_store["doc#0"]
    assert "Keywords:" in rec0["enrichedText"]


def test_vector_index_serializer_roundtrip() -> None:
    idx = VectorIndex(
        keys=["a"],
        vectors=[[1.0, 2.0]],
        chunk_store={"a": {"docId": "d", "chunkId": 1, "text": "x"}},
        embedding_provider="stub",
        embedding_model="m",
        dim=2,
    )
    ser = JsonVectorIndexSerializer()
    raw = ser.to_json(idx)
    back = ser.from_json(raw)

    assert back.keys == idx.keys
    assert back.vectors == idx.vectors
    assert back.chunk_store == idx.chunk_store
    assert back.embedding_provider == "stub"
    assert back.embedding_model == "m"
    assert back.dim == 2


def test_embedding_retriever_orders_by_cosine_similarity() -> None:
    # index vectors are fixed; embedding client only provides query embedding
    class QueryEmbedding(CountingEmbeddingClient):
        def embed(self, texts: list[str], **kwargs):  # type: ignore[override]
            assert len(texts) == 1
            return [[1.0, 0.0]]

    emb = QueryEmbedding(dim=2)
    r = EmbeddingRetriever(emb, top_k=1)

    idx = VectorIndex(
        keys=["d#0", "d#1"],
        vectors=[[1.0, 0.0], [0.0, 1.0]],
        chunk_store={
            "d#0": {"docId": "d", "chunkId": 0, "text": "match"},
            "d#1": {"docId": "d", "chunkId": 1, "text": "other"},
        },
    )

    hits = r.retrieve("whatever", idx)
    assert len(hits) == 1
    assert hits[0].chunk_id == 0
    assert hits[0].text == "match"
