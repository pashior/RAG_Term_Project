from __future__ import annotations

from services import TextUtils


def test_tokenize_turkish_and_digits() -> None:
    text = "İstanbul'da 2025 yılında kayıt yenileme başladı."
    toks = TextUtils.tokenize(text)

    # Turkish casing should be normalized
    # Note: Python lower() for 'İ' produces 'i' + combining dot (U+0307).
    assert any(t.replace("\u0307", "") == "istanbul" for t in toks)
    assert "kayıt" in toks
    assert "yenileme" in toks

    # Digits are tokenized, but treated as noise
    assert "2025" in toks
    assert TextUtils.is_noise_token("2025") is True


def test_split_sentences_basic() -> None:
    text = "Merhaba! Nasılsın? İyiyim. Tamam"
    sents = TextUtils.split_sentences(text)
    assert sents == ["Merhaba!", "Nasılsın?", "İyiyim.", "Tamam"]


def test_unique_preserves_order() -> None:
    assert TextUtils.unique(["a", "b", "a", "c", "b"]) == ["a", "b", "c"]
