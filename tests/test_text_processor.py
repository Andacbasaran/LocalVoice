"""Tests for text normalization, sentence splitting, and pronunciation rules."""

from localvoice.text_processor import (
    apply_pronunciation_rules,
    count_words,
    estimate_duration_seconds,
    fold_turkish,
    format_duration,
    normalize_text,
    split_into_sentences,
)


def test_normalize_fixes_pdf_hyphenation_and_markdown():
    raw = "## Başlık\n\nBu bir bilgi-\nsayar **testi** ve [bağlantı](https://example.com) içerir."
    cleaned = normalize_text(raw, strip_markdown=True)
    assert "bilgisayar" in cleaned
    assert "**" not in cleaned
    assert "https://example.com" not in cleaned
    assert "bağlantı" in cleaned


def test_sentence_splitter_respects_abbreviations():
    text = "Prof. Dr. Ahmet Yılmaz geldi. Yeni model v1.0 sürümüyle çok hızlı çalışıyor! Harika değil mi?"
    parts = split_into_sentences(text)
    sentences = [s for s, _ in parts]
    assert len(sentences) == 3
    assert sentences[0].startswith("Prof. Dr. Ahmet")
    assert parts[-1][1] is True


def test_long_sentence_splits_cleanly():
    long_text = ", ".join(f"bu oldukça uzun bir cümle parçası numara {i}" for i in range(15)) + "."
    parts = split_into_sentences(long_text, max_chars=120)
    assert len(parts) >= 3
    assert all(len(s) <= 120 for s, _ in parts)


def test_pronunciation_rules_word_boundary():
    rules = {"SQLite": "Es Kü El Layt", "ONNX": "oniks"}
    out = apply_pronunciation_rules("SQLite ve ONNX motoru harika.", rules)
    assert "Es Kü El Layt" in out
    assert "oniks" in out


def test_turkish_folding_and_duration():
    assert fold_turkish("Çalışıyor ŞİFRE ĞÜÖİ") == "calisiyor sifre guoi"
    assert count_words("Merhaba dünya, bu bir test.") == 5
    secs = estimate_duration_seconds(155, speech_rate=1.0)
    assert 55 <= secs <= 65
    assert format_duration(125) == "02:05"
    assert format_duration(3665) == "1:01:05"
