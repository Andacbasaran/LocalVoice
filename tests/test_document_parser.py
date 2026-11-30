"""Tests for Markdown, HTML, TXT, and demo document parsers."""

from pathlib import Path

from localvoice.document_parser import (
    get_demo_document,
    parse_file,
    parse_html,
    parse_markdown,
    parse_plain_text,
)


def test_parse_markdown_chapters():
    md = "# Kitap Adı\n\nGiriş paragrafı.\n\n## Bölüm 1\n\nİlk cümle. İkinci cümle.\n\n## Bölüm 2\n\nÜçüncü cümle."
    doc = parse_markdown(md)
    assert doc.title == "Kitap Adı"
    assert len(doc.chapters) == 3
    assert doc.sentence_count >= 4


def test_parse_plain_text_detects_chapters():
    txt = "Bölüm 1: Başlangıç\nBirinci cümle.\n\nBölüm 2: Gelişme\nİkinci cümle."
    doc = parse_plain_text(txt, title="Deneme")
    assert len(doc.chapters) == 2
    assert "Bölüm 1" in doc.chapters[0].title


def test_parse_html_strips_scripts():
    html = "<html><head><title>Makale</title><script>alert(1)</script></head><body><article><p>Temiz metin.</p></article></body></html>"
    doc = parse_html(html)
    assert doc.title == "Makale"
    assert "alert" not in doc.full_text
    assert "Temiz metin." in doc.full_text


def test_parse_file_roundtrip(tmp_path: Path):
    f = tmp_path / "sample.md"
    f.write_text("# Test\n\nMerhaba LocalVoice.", encoding="utf-8")
    doc = parse_file(f)
    assert doc.title == "Test"
    assert doc.sentence_count == 1


def test_demo_documents():
    tr_doc = get_demo_document("tr")
    en_doc = get_demo_document("en")
    assert len(tr_doc.chapters) >= 2
    assert len(en_doc.chapters) >= 2
