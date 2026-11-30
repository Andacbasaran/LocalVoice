<div align="center">

<img src="assets/app_icon.png" alt="LocalVoice Logo" width="96" height="96" />

# 🎙️ LocalVoice — 100% Offline, 0 MB VRAM AI Text-to-Speech & Audiobook Studio

**🇬🇧 English (Active)** · **🇹🇷 [Türkçe README](README.tr.md)** · **[📜 Changelog](CHANGELOG.md)**

**Turn PDFs, EPUBs, Markdown, HTML articles, and clipboard text into natural offline speech or chapter-marked `.m4b` / `.mp3` / `.wav` audiobooks — 100% CPU (`0 MB VRAM`), zero subscriptions, strict Air-Gapped privacy mode, SQLite FTS5 library, and Studio 2.0 PyQt6 UI for Windows, macOS Apple Silicon, and Linux.**

[![CI](https://github.com/Andacbasaran/LocalVoice/actions/workflows/ci.yml/badge.svg)](https://github.com/Andacbasaran/LocalVoice/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Andacbasaran/LocalVoice?style=flat-square&color=F97316)](https://github.com/Andacbasaran/LocalVoice/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/UI-Studio_2.0_(PyQt6)-41CD52?style=flat-square&logo=qt&logoColor=white)](https://pypi.org/project/PyQt6/)
[![VRAM](https://img.shields.io/badge/GPU_/_VRAM-0_MB_(100%25_CPU)-10B981?style=flat-square)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-F97316?style=flat-square)](LICENSE)

</div>

---

## 🖥️ Studio 2.0 Interface

<div align="center">
  <img src="assets/ui_preview.png" alt="LocalVoice Studio 2.0 — Reader Stage" width="880" />
</div>

<details>
<summary><b>📸 Audiobook Export Studio Preview</b></summary>
<br/>
<div align="center">
  <img src="assets/ui_preview_audiobook.png" alt="LocalVoice Studio 2.0 — Audiobook Exporter" width="860" />
</div>
</details>

---

## ✨ Why LocalVoice? (v1.0.0 Studio 2.0)

**LocalVoice** is a privacy-first, open-source desktop alternative to **Speechify**, **ElevenReader**, and **NaturalReader**.

- **📄 Multi-Format Document Engine:** Open `.pdf`, `.epub`, `.md`, `.html`, and `.txt` files (or drag-and-drop / read clipboard) with automatic chapter detection, PDF hyphenation repair, and abbreviation-aware sentence splitting.
- **🗣️ Unified 0 MB VRAM TTS Pipeline:** Supports **Piper ONNX** (including native Turkish & English voices), **Kokoro ONNX** (82M neural English), and zero-download **Native OS PCM** fallback (`macOS say`, `Windows SAPI`, `Linux eSpeak-NG`) with look-ahead sentence prefetching and a live 32-band FFT spectrum visualizer.
- **🎧 One-Click Audiobook Studio (`.m4b` / `.mp3` / `.wav`):** Convert selected chapters into chapter-marked `.m4b` audiobooks (embedded `FFMETADATA1` chapter timestamps for Apple Books & VLC), `.mp3` podcasts, or lossless `.wav`.
- **📚 Sub-Millisecond SQLite WAL + FTS5 Library:** Automatically bookmarks your exact sentence progress and supports Turkish diacritic-insensitive search (`calisiyor` matches `çalışıyor`).
- **🔤 Custom Pronunciation Dictionary:** Define spoken overrides for acronyms and technical terms (`ONNX`, `SQLite`, `PyQt6`, `FFmpeg`).
- **🛡️ Strict Air-Gapped Lock:** Enabled by default — guarantees **0 external HTTP requests** unless you explicitly unlock it to download a neural voice model.

---

## 🚀 Quick Start

```bash
git clone https://github.com/Andacbasaran/LocalVoice.git
cd LocalVoice
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Launch Studio 2.0 (with built-in demo document)
python main.py --demo
```

### Optional Neural ONNX Engines
```bash
pip install kokoro-onnx piper-tts
```

### Running Tests & Lint
```bash
pytest -v
ruff check .
```

---

## ⌨️ Keyboard Shortcuts
| Shortcut | Action |
| :--- | :--- |
| `Space` | Play / Pause |
| `Alt + Right` / `Alt + Left` | Next / Previous sentence |
| `Ctrl + O` | Open document (`PDF / EPUB / MD / HTML / TXT`) |
| `Ctrl + Shift + V` | Read clipboard immediately |
