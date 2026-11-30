"""Text normalization, sentence segmentation, and pronunciation preprocessing."""

from __future__ import annotations

import re

# Common Turkish and English abbreviations that should not trigger sentence splits
ABBREVIATIONS = {
    "dr",
    "prof",
    "doç",
    "yrd",
    "av",
    "mr",
    "mrs",
    "ms",
    "sr",
    "jr",
    "st",
    "vs",
    "vb",
    "bkz",
    "örn",
    "yy",
    "no",
    "inc",
    "ltd",
    "corp",
    "etc",
    "fig",
    "vol",
    "ed",
    "al",
    "e.g",
    "i.e",
    "u.s",
    "u.k",
}

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?…])\s+(?=[\"'“‘(\[]?[A-ZÇĞİÖŞÜ0-9])")
_HYPHEN_BREAK_RE = re.compile(r"([A-Za-zÇĞİÖŞÜçğıöşü])-\s*\n\s*([A-Za-zÇĞİÖŞÜçğıöşü])")
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_MD_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\([^)]+\)")
_MD_CODE_BLOCK_RE = re.compile(r"```[\s\S]*?```")
_MD_INLINE_CODE_RE = re.compile(r"`([^`]+)`")
_MD_STYLE_RE = re.compile(r"[*_~]+")
_URL_RE = re.compile(r"https?://\S+")


def clean_markdown_for_speech(text: str) -> str:
    """Strip Markdown syntax while keeping readable prose intact."""
    text = _MD_CODE_BLOCK_RE.sub(" ", text)
    text = _MD_IMAGE_RE.sub(r"\1", text)
    text = _MD_LINK_RE.sub(r"\1", text)
    text = _MD_INLINE_CODE_RE.sub(r"\1", text)
    text = re.sub(r"^\s{0,3}#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[-*+]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*>\s?", "", text, flags=re.MULTILINE)
    text = _MD_STYLE_RE.sub("", text)
    return text


def normalize_text(text: str, strip_markdown: bool = False) -> str:
    """Fix PDF hyphenation, normalize line breaks, and clean noisy whitespace."""
    if not text:
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _HYPHEN_BREAK_RE.sub(r"\1\2", text)
    if strip_markdown:
        text = clean_markdown_for_speech(text)
    text = _URL_RE.sub(" ", text)
    # Collapse single line breaks inside paragraphs while preserving paragraph breaks
    paragraphs = re.split(r"\n\s*\n+", text)
    cleaned_paragraphs: list[str] = []
    for para in paragraphs:
        joined = re.sub(r"\s+", " ", para).strip()
        if joined:
            cleaned_paragraphs.append(joined)
    return "\n\n".join(cleaned_paragraphs)


def _ends_with_abbreviation(chunk: str) -> bool:
    stripped = chunk.rstrip(" \"'”’)]")
    if not stripped.endswith("."):
        return False
    token = stripped[:-1].split()[-1].lower() if stripped[:-1].split() else ""
    return token in ABBREVIATIONS or (len(token) == 1 and token.isalpha())


def split_into_sentences(text: str, max_chars: int = 380) -> list[tuple[str, bool]]:
    """Split normalized text into (sentence, is_paragraph_end) tuples."""
    if not text or not text.strip():
        return []

    results: list[tuple[str, bool]] = []
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n+", text) if p.strip()]

    for para in paragraphs:
        raw_parts = _SENTENCE_SPLIT_RE.split(para)
        merged: list[str] = []
        for part in raw_parts:
            part = part.strip()
            if not part:
                continue
            if merged and _ends_with_abbreviation(merged[-1]):
                merged[-1] = f"{merged[-1]} {part}"
            else:
                merged.append(part)

        # Sub-split very long sentences on commas/semicolons so TTS latency stays low
        final_para_sentences: list[str] = []
        for sent in merged:
            if len(sent) <= max_chars:
                final_para_sentences.append(sent)
            else:
                final_para_sentences.extend(_split_long_sentence(sent, max_chars))

        for idx, sent in enumerate(final_para_sentences):
            is_end = idx == len(final_para_sentences) - 1
            results.append((sent, is_end))

    return results


def _split_long_sentence(sentence: str, max_chars: int) -> list[str]:
    clauses = re.split(r"(?<=[,;:])\s+", sentence)
    chunks: list[str] = []
    current = ""
    for clause in clauses:
        if not current:
            current = clause
        elif len(current) + 1 + len(clause) <= max_chars:
            current = f"{current} {clause}"
        else:
            chunks.append(current)
            current = clause
    if current:
        chunks.append(current)

    # Hard fallback if a single clause still exceeds max_chars
    bounded: list[str] = []
    for chunk in chunks:
        if len(chunk) <= max_chars:
            bounded.append(chunk)
        else:
            words = chunk.split()
            buf: list[str] = []
            length = 0
            for w in words:
                if buf and length + 1 + len(w) > max_chars:
                    bounded.append(" ".join(buf))
                    buf = [w]
                    length = len(w)
                else:
                    buf.append(w)
                    length += (1 if length else 0) + len(w)
            if buf:
                bounded.append(" ".join(buf))
    return bounded


def apply_pronunciation_rules(text: str, rules: dict[str, str]) -> str:
    """Apply user pronunciation dictionary replacements using word boundaries."""
    if not text or not rules:
        return text
    result = text
    # Sort longest-first so multi-word rules match before single words
    for src, dst in sorted(rules.items(), key=lambda kv: len(kv[0]), reverse=True):
        src_clean = src.strip()
        dst_clean = dst.strip()
        if not src_clean or not dst_clean:
            continue
        pattern = re.compile(rf"(?<!\w){re.escape(src_clean)}(?!\w)", re.IGNORECASE)
        result = pattern.sub(dst_clean, result)
    return result


def count_words(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text))


def estimate_duration_seconds(word_count: int, speech_rate: float = 1.0) -> float:
    """Estimate reading duration assuming ~155 WPM at 1.0x speed."""
    if word_count <= 0:
        return 0.0
    rate = max(0.5, min(2.5, speech_rate))
    wpm = 155.0 * rate
    return (word_count / wpm) * 60.0


def format_duration(seconds: float) -> str:
    total = max(0, int(round(seconds)))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours > 0:
        return f"{hours:d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def fold_turkish(text: str) -> str:
    """Fold Turkish diacritics to ASCII for forgiving search."""
    mapping = str.maketrans(
        {
            "ç": "c",
            "Ç": "c",
            "ğ": "g",
            "Ğ": "g",
            "ı": "i",
            "İ": "i",
            "ö": "o",
            "Ö": "o",
            "ş": "s",
            "Ş": "s",
            "ü": "u",
            "Ü": "u",
        }
    )
    return text.translate(mapping).lower()
