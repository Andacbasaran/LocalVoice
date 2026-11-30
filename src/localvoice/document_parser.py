"""Document parsers for PDF, EPUB, Markdown, HTML, and plain text."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from bs4 import BeautifulSoup

from localvoice.text_processor import count_words, normalize_text, split_into_sentences


@dataclass
class SentenceItem:
    global_index: int
    chapter_index: int
    text: str
    paragraph_end: bool = False


@dataclass
class Chapter:
    index: int
    title: str
    sentences: list[SentenceItem] = field(default_factory=list)

    @property
    def word_count(self) -> int:
        return sum(count_words(s.text) for s in self.sentences)


@dataclass
class ParsedDocument:
    title: str
    author: str
    source_type: str  # pdf | epub | md | html | txt | paste
    source_path: str
    chapters: list[Chapter] = field(default_factory=list)

    @property
    def all_sentences(self) -> list[SentenceItem]:
        out: list[SentenceItem] = []
        for ch in self.chapters:
            out.extend(ch.sentences)
        return out

    @property
    def sentence_count(self) -> int:
        return sum(len(ch.sentences) for ch in self.chapters)

    @property
    def word_count(self) -> int:
        return sum(ch.word_count for ch in self.chapters)

    @property
    def full_text(self) -> str:
        return "\n\n".join(s.text for s in self.all_sentences)


def _build_document(
    title: str,
    author: str,
    source_type: str,
    source_path: str,
    raw_chapters: list[tuple[str, str]],
    strip_markdown: bool = False,
) -> ParsedDocument:
    chapters: list[Chapter] = []
    global_idx = 0
    for ch_title, ch_body in raw_chapters:
        norm = normalize_text(ch_body, strip_markdown=strip_markdown)
        sent_pairs = split_into_sentences(norm)
        if not sent_pairs:
            continue
        ch_idx = len(chapters)
        items: list[SentenceItem] = []
        for text, para_end in sent_pairs:
            items.append(
                SentenceItem(
                    global_index=global_idx,
                    chapter_index=ch_idx,
                    text=text,
                    paragraph_end=para_end,
                )
            )
            global_idx += 1
        chapters.append(Chapter(index=ch_idx, title=ch_title.strip() or f"Bölüm {ch_idx + 1}", sentences=items))

    return ParsedDocument(
        title=title.strip() or "Untitled",
        author=author.strip(),
        source_type=source_type,
        source_path=source_path,
        chapters=chapters,
    )


def parse_plain_text(
    text: str,
    title: str = "Pano / Metin",
    source_type: str = "paste",
    source_path: str = "",
) -> ParsedDocument:
    """Parse raw text, auto-detecting Chapter/Bölüm headings if present."""
    heading_re = re.compile(
        r"^(?:chapter|bölüm|bolum|part|kısım|section)\s+[0-9ivxlcdm]+.*$",
        re.IGNORECASE | re.MULTILINE,
    )
    matches = list(heading_re.finditer(text))
    if len(matches) >= 2:
        raw_chapters: list[tuple[str, str]] = []
        if matches[0].start() > 40:
            raw_chapters.append(("Giriş", text[: matches[0].start()]))
        for i, m in enumerate(matches):
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            raw_chapters.append((m.group(0).strip(), text[start:end]))
    else:
        raw_chapters = [(title, text)]
    return _build_document(title, "", source_type, source_path, raw_chapters)


def parse_markdown(text: str, title: str = "Markdown", source_path: str = "") -> ParsedDocument:
    """Parse Markdown into chapters split by level 1-2 headings."""
    heading_re = re.compile(r"^(#{1,2})\s+(.+)$", re.MULTILINE)
    matches = list(heading_re.finditer(text))
    doc_title = title
    raw_chapters: list[tuple[str, str]] = []

    if not matches:
        raw_chapters = [(title, text)]
    else:
        if matches[0].group(1) == "#":
            doc_title = matches[0].group(2).strip()
        if matches[0].start() > 20:
            raw_chapters.append(("Giriş", text[: matches[0].start()]))
        for i, m in enumerate(matches):
            ch_title = m.group(2).strip()
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            body = text[start:end].strip()
            if body:
                raw_chapters.append((ch_title, body))

    return _build_document(doc_title, "", "md", source_path, raw_chapters, strip_markdown=True)


def parse_html(html: str, title: str = "HTML Document", source_path: str = "") -> ParsedDocument:
    """Extract clean article text from an HTML document."""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript", "nav", "footer", "header", "aside"]):
        tag.decompose()
    if soup.title and soup.title.string:
        title = soup.title.string.strip()
    body = soup.find("article") or soup.find("main") or soup.body or soup
    blocks: list[str] = []
    for elem in body.find_all(["h1", "h2", "h3", "p", "li", "blockquote"]):
        txt = elem.get_text(" ", strip=True)
        if txt:
            blocks.append(txt)
    text = "\n\n".join(blocks) if blocks else body.get_text("\n", strip=True)
    return _build_document(title, "", "html", source_path, [(title, text)])


def parse_pdf(path: Path) -> ParsedDocument:
    """Parse a PDF file using pypdf, grouping pages into clean chapters."""
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    meta = reader.metadata or {}
    title = str(meta.get("/Title") or "").strip() or path.stem
    author = str(meta.get("/Author") or "").strip()

    page_texts: list[str] = []
    for page in reader.pages:
        try:
            extracted = page.extract_text() or ""
        except Exception:
            extracted = ""
        page_texts.append(extracted)

    # Group every 5 pages as a section if no outline is available
    raw_chapters: list[tuple[str, str]] = []
    total_pages = len(page_texts)
    if total_pages <= 5:
        raw_chapters.append((title, "\n\n".join(page_texts)))
    else:
        step = 5
        for start in range(0, total_pages, step):
            end = min(total_pages, start + step)
            chunk = "\n\n".join(page_texts[start:end]).strip()
            if chunk:
                raw_chapters.append((f"Sayfa {start + 1}–{end}", chunk))

    return _build_document(title, author, "pdf", str(path), raw_chapters)


def parse_epub(path: Path) -> ParsedDocument:
    """Parse an EPUB book into chapters using ebooklib + BeautifulSoup."""
    import ebooklib
    from ebooklib import epub

    book = epub.read_epub(str(path), options={"ignore_ncx": True})
    titles = book.get_metadata("DC", "title")
    authors = book.get_metadata("DC", "creator")
    title = titles[0][0] if titles else path.stem
    author = authors[0][0] if authors else ""

    raw_chapters: list[tuple[str, str]] = []
    for idx, item in enumerate(book.get_items_of_type(ebooklib.ITEM_DOCUMENT)):
        soup = BeautifulSoup(item.get_content(), "lxml")
        for tag in soup(["script", "style", "nav"]):
            tag.decompose()
        heading = soup.find(["h1", "h2", "h3"])
        ch_title = heading.get_text(" ", strip=True) if heading else f"Chapter {idx + 1}"
        paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all(["h1", "h2", "h3", "p", "li"])]
        body = "\n\n".join(p for p in paragraphs if p)
        if len(body.strip()) > 10:
            raw_chapters.append((ch_title, body))

    return _build_document(title, author, "epub", str(path), raw_chapters)


def parse_file(path: str | Path) -> ParsedDocument:
    """Dispatch file parsing by extension."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {p}")
    ext = p.suffix.lower()
    if ext == ".pdf":
        return parse_pdf(p)
    if ext == ".epub":
        return parse_epub(p)
    if ext in (".md", ".markdown"):
        return parse_markdown(p.read_text(encoding="utf-8", errors="replace"), title=p.stem, source_path=str(p))
    if ext in (".html", ".htm"):
        return parse_html(p.read_text(encoding="utf-8", errors="replace"), title=p.stem, source_path=str(p))
    return parse_plain_text(
        p.read_text(encoding="utf-8", errors="replace"),
        title=p.stem,
        source_type="txt",
        source_path=str(p),
    )


DEMO_DOCUMENT_TR = """# LocalVoice'a Hoş Geldiniz

LocalVoice, bilgisayarınızdaki PDF, EPUB, Markdown ve makaleleri %100 çevrimdışı ve 0 MB VRAM ile doğal insan sesinde okuyan açık kaynaklı masaüstü sesli kitap stüdyosudur.

## Gizlilik ve Performans

Tüm ses sentezi doğrudan işlemcinizde çalışır. Hiçbir metin buluta gönderilmez, abonelik gerekmez ve karakter limiti yoktur. Air-Gapped kilidi sayesinde dış ağa sıfır istek garantisi verir.

## Sesli Kitap Stüdyosu

Uzun PDF dokümanlarını, ders notlarını veya e-kitapları tek tıkla bölüm işaretli M4B veya MP3 sesli kitaba dönüştürebilir, yürüyüşte ya da yolda dinleyebilirsiniz.
"""

DEMO_DOCUMENT_EN = """# Welcome to LocalVoice

LocalVoice is an open-source, 100% offline, 0 MB VRAM desktop AI reader and audiobook studio that turns your PDFs, EPUBs, Markdown files, and articles into natural speech.

## Privacy and Performance

All speech synthesis runs locally on your CPU. No text is ever sent to the cloud, with zero subscriptions and zero character limits. The strict Air-Gapped lock guarantees zero external network calls.

## Audiobook Studio

Convert long PDF papers, study notes, or e-books into chapter-marked M4B or MP3 audiobooks in one click so you can listen anywhere.
"""


def get_demo_document(lang: str = "tr") -> ParsedDocument:
    text = DEMO_DOCUMENT_TR if lang == "tr" else DEMO_DOCUMENT_EN
    title = "LocalVoice Demo Rehberi" if lang == "tr" else "LocalVoice Demo Guide"
    return parse_markdown(text, title=title, source_path="demo://welcome")
