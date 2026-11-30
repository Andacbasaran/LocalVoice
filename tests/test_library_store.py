"""Tests for SQLite WAL + FTS5 library store and Turkish-aware search."""

from pathlib import Path

from localvoice.document_parser import parse_markdown
from localvoice.library_store import LibraryStore


def test_library_save_load_progress_and_turkish_fts(tmp_path: Path):
    store = LibraryStore(db_path=tmp_path / "lib.db")
    doc = parse_markdown(
        "# Türkçe Şifre Rehberi\n\nBu belge çevrimdışı çalışıyor ve çok hızlı arama yapıyor.",
        source_path="file:///test.md",
    )
    doc_id = store.save_document(doc, current_sentence=0)
    assert doc_id > 0

    store.update_progress(doc_id, 0)
    loaded = store.load_document(doc_id)
    assert loaded is not None
    loaded_doc, pos = loaded
    assert loaded_doc.title == "Türkçe Şifre Rehberi"
    assert pos == 0

    # Turkish diacritic-insensitive FTS5 search
    hits = store.list_entries(query="calisiyor")
    assert len(hits) == 1
    assert hits[0].doc_id == doc_id

    hits_title = store.list_entries(query="sifre")
    assert len(hits_title) == 1

    store.delete_document(doc_id)
    assert store.list_entries() == []
