from __future__ import annotations

import pytest

from model.Chunker import Chunker


def test_normalize_collapses_whitespace() -> None:
    c = Chunker()
    raw = "a\t\t b\n\n\n c\r\n\r\n d"
    norm = c.normalize(raw)
    assert norm == "a b\n\n c\n\n d"


def test_create_chunks_from_text_respects_overlap() -> None:
    c = Chunker()
    text = "0123456789" * 10  # length 100
    chunks = c.create_chunks_from_text(text, doc_id="doc", chunk_size=20, overlap=5, min_chunk_chars=1)
    assert len(chunks) > 1
    # offsets should step by (chunk_size - overlap) = 15
    assert chunks[0].start_offset == 0
    assert chunks[0].end_offset == 20
    assert chunks[1].start_offset == 15
    assert chunks[1].end_offset == 35
    # each chunk_id increments
    assert [ch.chunk_id for ch in chunks] == list(range(len(chunks)))


@pytest.mark.parametrize(
    "chunk_size, overlap",
    [
        (0, 0),
        (-1, 0),
        (10, -1),
        (10, 10),
        (10, 11),
    ],
)
def test_create_chunks_invalid_params_raise(chunk_size: int, overlap: int) -> None:
    c = Chunker()
    with pytest.raises(ValueError):
        c.create_chunks_from_text("x" * 100, "doc", chunk_size=chunk_size, overlap=overlap, min_chunk_chars=1)
