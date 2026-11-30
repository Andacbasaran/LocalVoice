"""SQLite WAL + FTS5 document library with reading progress and Turkish-aware search."""

from __future__ import annotations

import json
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

from localvoice.config import get_library_db_path
from localvoice.document_parser import Chapter, ParsedDocument, SentenceItem
from localvoice.text_processor import fold_turkish


@dataclass
class LibraryEntry:
    doc_id: int
    title: str
    author: str
    source_type: str
    source_path: str
    word_count: int
    sentence_count: int
    current_sentence: int
    updated_at: float

    @property
    def progress_pct(self) -> int:
        if self.sentence_count <= 0:
            return 0
        return min(100, int(round(((self.current_sentence + 1) / self.sentence_count) * 100)))


class LibraryStore:
    """Local SQLite WAL + FTS5 persistence for documents and bookmarks."""

    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or get_library_db_path()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL DEFAULT '',
                    source_type TEXT NOT NULL,
                    source_path TEXT NOT NULL DEFAULT '',
                    word_count INTEGER NOT NULL DEFAULT 0,
                    sentence_count INTEGER NOT NULL DEFAULT 0,
                    current_sentence INTEGER NOT NULL DEFAULT 0,
                    chapters_json TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL
                );

                CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts USING fts5(
                    doc_id UNINDEXED,
                    title_folded,
                    body_folded,
                    tokenize='unicode61'
                );
                """
            )

    def save_document(self, doc: ParsedDocument, current_sentence: int = 0) -> int:
        now = time.time()
        payload = [
            {
                "index": ch.index,
                "title": ch.title,
                "sentences": [
                    {
                        "global_index": s.global_index,
                        "chapter_index": s.chapter_index,
                        "text": s.text,
                        "paragraph_end": s.paragraph_end,
                    }
                    for s in ch.sentences
                ],
            }
            for ch in doc.chapters
        ]
        chapters_json = json.dumps(payload, ensure_ascii=False)
        title_folded = fold_turkish(doc.title)
        body_folded = fold_turkish(doc.full_text[:200_000])

        with self._connect() as conn:
            existing_id = None
            if doc.source_path:
                row = conn.execute(
                    "SELECT id FROM documents WHERE source_path = ? AND source_path != ''",
                    (doc.source_path,),
                ).fetchone()
                if row:
                    existing_id = int(row["id"])

            if existing_id is not None:
                conn.execute(
                    """
                    UPDATE documents
                    SET title=?, author=?, source_type=?, word_count=?, sentence_count=?,
                        current_sentence=?, chapters_json=?, updated_at=?
                    WHERE id=?
                    """,
                    (
                        doc.title,
                        doc.author,
                        doc.source_type,
                        doc.word_count,
                        doc.sentence_count,
                        current_sentence,
                        chapters_json,
                        now,
                        existing_id,
                    ),
                )
                conn.execute("DELETE FROM documents_fts WHERE doc_id = ?", (existing_id,))
                conn.execute(
                    "INSERT INTO documents_fts (doc_id, title_folded, body_folded) VALUES (?, ?, ?)",
                    (existing_id, title_folded, body_folded),
                )
                return existing_id

            cur = conn.execute(
                """
                INSERT INTO documents (
                    title, author, source_type, source_path, word_count,
                    sentence_count, current_sentence, chapters_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    doc.title,
                    doc.author,
                    doc.source_type,
                    doc.source_path,
                    doc.word_count,
                    doc.sentence_count,
                    current_sentence,
                    chapters_json,
                    now,
                    now,
                ),
            )
            doc_id = int(cur.lastrowid or 0)
            conn.execute(
                "INSERT INTO documents_fts (doc_id, title_folded, body_folded) VALUES (?, ?, ?)",
                (doc_id, title_folded, body_folded),
            )
            return doc_id

    def update_progress(self, doc_id: int, current_sentence: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE documents SET current_sentence = ?, updated_at = ? WHERE id = ?",
                (max(0, int(current_sentence)), time.time(), doc_id),
            )

    def load_document(self, doc_id: int) -> tuple[ParsedDocument, int] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
            if not row:
                return None
            raw_chapters = json.loads(row["chapters_json"])
            chapters: list[Chapter] = []
            for ch in raw_chapters:
                items = [
                    SentenceItem(
                        global_index=int(s["global_index"]),
                        chapter_index=int(s["chapter_index"]),
                        text=str(s["text"]),
                        paragraph_end=bool(s.get("paragraph_end", False)),
                    )
                    for s in ch["sentences"]
                ]
                chapters.append(Chapter(index=int(ch["index"]), title=str(ch["title"]), sentences=items))
            doc = ParsedDocument(
                title=str(row["title"]),
                author=str(row["author"]),
                source_type=str(row["source_type"]),
                source_path=str(row["source_path"]),
                chapters=chapters,
            )
            return doc, int(row["current_sentence"])

    def list_entries(self, query: str = "", limit: int = 100) -> list[LibraryEntry]:
        q = fold_turkish(query.strip())
        with self._connect() as conn:
            if not q:
                rows = conn.execute(
                    """
                    SELECT id, title, author, source_type, source_path, word_count,
                           sentence_count, current_sentence, updated_at
                    FROM documents
                    ORDER BY updated_at DESC
                    LIMIT ?
                    """,
                    (limit,),
                ).fetchall()
            else:
                tokens = [tok for tok in q.split() if tok]
                fts_query = " AND ".join(f'"{tok.replace(chr(34), "")}"*' for tok in tokens)
                rows = conn.execute(
                    """
                    SELECT d.id, d.title, d.author, d.source_type, d.source_path,
                           d.word_count, d.sentence_count, d.current_sentence, d.updated_at
                    FROM documents_fts f
                    JOIN documents d ON d.id = CAST(f.doc_id AS INTEGER)
                    WHERE documents_fts MATCH ?
                    ORDER BY bm25(documents_fts), d.updated_at DESC
                    LIMIT ?
                    """,
                    (fts_query, limit),
                ).fetchall()

        return [
            LibraryEntry(
                doc_id=int(r["id"]),
                title=str(r["title"]),
                author=str(r["author"]),
                source_type=str(r["source_type"]),
                source_path=str(r["source_path"]),
                word_count=int(r["word_count"]),
                sentence_count=int(r["sentence_count"]),
                current_sentence=int(r["current_sentence"]),
                updated_at=float(r["updated_at"]),
            )
            for r in rows
        ]

    def delete_document(self, doc_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
            conn.execute("DELETE FROM documents_fts WHERE doc_id = ?", (doc_id,))
