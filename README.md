<div align="center">

<img src="assets/app_icon.png" alt="LocalVoice Logo" width="96" height="96" />

# 🎙️ LocalVoice — 100% Offline, 0 MB VRAM AI Text-to-Speech & Audiobook Studio

**🇬🇧 English (Active)** · **🇹🇷 [Türkçe README](README.tr.md)** · **[💻 Compatibility Matrix](COMPATIBILITY.md)** · **[🤝 Contributing](CONTRIBUTING.md)** · **[🛡️ Security](SECURITY.md)** · **[📜 Changelog](CHANGELOG.md)**

**Turn PDFs, EPUBs, Markdown, HTML articles, and clipboard text into natural offline speech or chapter-marked `.m4b` / `.mp3` / `.wav` audiobooks — 100% CPU (`0 MB VRAM`), zero subscriptions, strict Air-Gapped privacy mode, SQLite WAL + FTS5 library, Sleep Timer, SHA-256 Auto-Updater, and Studio 2.0 PyQt6 UI for Windows x64, macOS Apple Silicon, and Linux.**

[![Official Website](https://img.shields.io/badge/🌐_Official_Website-localvoice.andacbasaran.com-F97316?style=for-the-badge)](https://localvoice.andacbasaran.com)
[![Windows Download](https://img.shields.io/badge/⬇️_Windows_x64-LocalVoice.exe_(v1.0.0)-2563EB?style=for-the-badge&logo=windows&logoColor=white)](https://localvoice.andacbasaran.com/downloads/LocalVoice.exe)
[![macOS Download](https://img.shields.io/badge/⬇️_macOS_Apple_Silicon-LocalVoice--macOS.dmg_(v1.0.0)-18181B?style=for-the-badge&logo=apple&logoColor=white)](https://localvoice.andacbasaran.com/downloads/LocalVoice-macOS.dmg)
[![Linux Download](https://img.shields.io/badge/⬇️_Linux_x86__64-LocalVoice--Linux.tar.gz_(v1.0.0)-E95420?style=for-the-badge&logo=linux&logoColor=white)](https://localvoice.andacbasaran.com/downloads/LocalVoice-Linux.tar.gz)
[![GitHub Releases](https://img.shields.io/badge/📦_All_Releases-Win_%2F_macOS_%2F_Linux-4F46E5?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Andacbasaran/LocalVoice/releases/latest)

[![CI](https://github.com/Andacbasaran/LocalVoice/actions/workflows/ci.yml/badge.svg)](https://github.com/Andacbasaran/LocalVoice/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Andacbasaran/LocalVoice?style=flat-square&color=F97316)](https://github.com/Andacbasaran/LocalVoice/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/UI-Studio_2.0_(PyQt6)-41CD52?style=flat-square&logo=qt&logoColor=white)](https://pypi.org/project/PyQt6/)
[![ONNX](https://img.shields.io/badge/TTS-Kokoro_%2B_Piper_ONNX-F97316?style=flat-square)](https://onnxruntime.ai/)
[![VRAM](https://img.shields.io/badge/GPU_/_VRAM-0_MB_(100%25_CPU)-10B981?style=flat-square)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-FB923C?style=flat-square)](LICENSE)

<br/>

[**✨ Why LocalVoice?**](#-why-localvoice-whats-new-in-v100) · [**🖥️ Interface**](#️-studio-20-interface) · [**🏗️ Architecture**](#️-offline-pipeline-architecture) · [**⚖️ Comparison**](#️-how-it-compares) · [**🚀 Download & Install**](#-download--installation) · [**⌨️ Shortcuts**](#️-keyboard-shortcuts) · [**📊 Benchmarks**](#-performance-benchmarks)

</div>

---

## ✨ Why LocalVoice? (What's New in v1.0.0)

**LocalVoice** is a privacy-first, open-source desktop alternative to **Speechify**, **ElevenReader**, and **NaturalReader** — built for readers, researchers, students, and engineers who want natural speech and chapter-marked audiobooks without cloud uploads or monthly subscriptions.

<table>
  <tr>
    <td width="50%">
      <b>📄 Multi-Format Document Engine</b><br/>
      Open <code>.pdf</code>, <code>.epub</code>, <code>.md</code>, <code>.html</code>, and <code>.txt</code> files (or drag-and-drop / read clipboard with <code>Ctrl+Shift+V</code>) with automatic chapter detection, PDF hyphenation repair, and abbreviation-aware sentence splitting.
    </td>
    <td width="50%">
      <b>🗣️ Unified 0 MB VRAM TTS Pipeline</b><br/>
      Supports <b>Piper ONNX</b> (including native Turkish &amp; English neural voices), <b>Kokoro ONNX</b> (82M neural English), and zero-download <b>Native OS PCM</b> fallback (<code>macOS say</code>, <code>Windows SAPI</code>, <code>Linux eSpeak-NG</code>) with look-ahead sentence prefetching and a live 32-band FFT spectrum.
    </td>
  </tr>
  <tr>
    <td width="50%">
      <b>🎧 One-Click Audiobook Studio (<code>.m4b</code> / <code>.mp3</code> / <code>.wav</code>)</b><br/>
      Convert all or selected chapters into chapter-marked <code>.m4b</code> audiobooks (embedded <code>FFMETADATA1</code> timestamps for Apple Books &amp; VLC), universal <code>.mp3</code> podcasts, or lossless <code>.wav</code>.
    </td>
    <td width="50%">
      <b>📚 SQLite WAL + FTS5 Library &amp; Sleep Timer</b><br/>
      Automatically bookmarks your exact sentence progress, supports Turkish diacritic-insensitive FTS5 search (<code>calisiyor</code> finds <code>çalışıyor</code>), exports your library to JSON, and includes a built-in <b>Sleep Timer</b> (15–60 min).
    </td>
  </tr>
  <tr>
    <td width="50%">
      <b>🔤 Custom Pronunciation Dictionary</b><br/>
      Define word-boundary spoken overrides for acronyms, brand names, and technical terms (<code>ONNX</code>, <code>SQLite</code>, <code>PyQt6</code>, <code>FFmpeg</code>) with ~9.4 µs expansion latency.
    </td>
    <td width="50%">
      <b>🛡️ Strict Air-Gapped Lock &amp; SHA-256 Updater</b><br/>
      Air-Gapped mode is enabled by default — guaranteeing <b>0 external HTTP requests</b> until you explicitly opt in to download a voice model or verify a signed/checksummed GitHub Release update.
    </td>
  </tr>
</table>

---

## 🖥️ Studio 2.0 Interface

<div align="center">
  <img src="assets/ui_preview.png" alt="LocalVoice Studio 2.0 — Reader Stage" width="880" />
</div>

<details>
<summary><b>📸 View More Screens (Audiobook Exporter · Settings, Auto-Updater &amp; Hardware Telemetry)</b></summary>
<br/>
<div align="center">
  <p><b>Tab 2 — Chapter-Marked Audiobook Exporter (.m4b / .mp3 / .wav)</b></p>
  <img src="assets/ui_preview_audiobook.png" alt="LocalVoice Studio 2.0 — Audiobook Exporter" width="860" />
  <br/><br/>
  <p><b>Tab 5 — Settings, Launch at Login, SHA-256 Auto-Updater &amp; Hardware Telemetry</b></p>
  <img src="assets/ui_preview_settings.png" alt="LocalVoice Studio 2.0 — Settings and Telemetry" width="860" />
</div>
</details>

---

## 🏗️ Offline Pipeline Architecture

```mermaid
flowchart LR
    DOC["📄 Document / Clipboard<br/>(PDF · EPUB · MD · HTML · TXT)"] --> PARSE["✂️ Chapter & Sentence Engine<br/>(PDF Hyphen Repair · Abbreviations)"]
    PARSE --> PRON["🔤 Pronunciation Rules<br/>(Word-Boundary Overrides · 9.4 µs)"]
    PARSE --> DB["🗄️ SQLite WAL + FTS5<br/>(Auto-Bookmark · Turkish Search)"]
    PRON --> TTS["🗣️ 0 MB VRAM TTS Pipeline<br/>(Piper ONNX · Kokoro ONNX · Native OS)"]
    TTS --> PRE["⚡ Look-Ahead Prefetch Queue<br/>(Zero Gap Between Sentences)"]
    PRE --> PLAY["🔊 Live Audio + 32-Band FFT<br/>(sounddevice · Sleep Timer)"]
    TTS --> EXP["🎧 Audiobook Studio<br/>(.m4b FFMETADATA1 · .mp3 · .wav)"]
```

---

## ⚖️ How It Compares

| Feature | 🎙️ LocalVoice v1.0.0 | Speechify | ElevenReader | NaturalReader |
| :--- | :---: | :---: | :---: | :---: |
| **100% Air-Gapped Offline** | **Yes** *(Air-Gapped Lock on by default)* | No *(Cloud)* | No *(Cloud)* | Partial *(Paid)* |
| **Pricing & License** | **100% Free & Open Source (MIT)** | `~$139 / year` | `$11–$22 / mo` | `$10–$19 / mo` |
| **Platforms** | **Windows x64 · macOS M1–M4 · Linux** | Web / iOS / Mac | iOS / Android | Web / Win / Mac |
| **GPU / VRAM Overhead** | **`0 MB VRAM`** *(100% CPU ONNX)* | Cloud | Cloud | Cloud / Local |
| **Chapter-Marked `.m4b` Audiobooks** | **Built-in (`FFMETADATA1`)** | No | No | Paid tier |
| **PDF / EPUB / MD / HTML + FTS5 Library** | **Built-in (SQLite WAL)** | Limited | Limited | Limited |
| **Custom Pronunciation Dictionary** | **Built-in (Unlimited)** | Paid | Limited | Paid |

---

## 🚀 Download & Installation

### Windows (x64 — Windows 10 / 11)
- **Installer (Recommended):** Download [**LocalVoice.exe**](https://localvoice.andacbasaran.com/downloads/LocalVoice.exe) (`LocalVoice-Setup-v1.0.0-Windows-x64.exe`) from the official website or [GitHub Releases](https://github.com/Andacbasaran/LocalVoice/releases/latest).
- **Portable ZIP:** Download `LocalVoice-Portable-v1.0.0-Windows-x64.zip` from [GitHub Releases](https://github.com/Andacbasaran/LocalVoice/releases/latest), extract, and run `LocalVoice.exe`.
- **Package Managers:** Ready-to-use manifests live in [`packaging/winget/`](packaging/winget/) and [`packaging/scoop/`](packaging/scoop/).

### macOS (Apple Silicon M1–M4)
- **Native DMG (Recommended):** Download [**LocalVoice-macOS.dmg**](https://localvoice.andacbasaran.com/downloads/LocalVoice-macOS.dmg) (`LocalVoice-v1.0.0-macOS-arm64.dmg`) from the official website or [GitHub Releases](https://github.com/Andacbasaran/LocalVoice/releases/latest) and drag **LocalVoice.app** into `Applications`.
- **Homebrew Cask:** Formula ready under [`packaging/homebrew/localvoice.rb`](packaging/homebrew/localvoice.rb).
- *First-launch tip:* If macOS Gatekeeper blocks an unsigned open-source build, run:
  ```bash
  xattr -cr "/Applications/LocalVoice.app"
  ```
- *Optional FFmpeg for `.m4b` / `.mp3` export:* `brew install ffmpeg`

### Linux (x86_64)
- **Portable Bundle:** Download [**LocalVoice-Linux.tar.gz**](https://localvoice.andacbasaran.com/downloads/LocalVoice-Linux.tar.gz) (`LocalVoice-v1.0.0-Linux-x86_64.tar.gz`) from the official website or [GitHub Releases](https://github.com/Andacbasaran/LocalVoice/releases/latest), extract, and run `./LocalVoice/LocalVoice`.
- **Recommended System Packages:**
  ```bash
  sudo apt install libportaudio2 ffmpeg espeak-ng
  ```

### Run From Source (Developers)
```bash
git clone https://github.com/Andacbasaran/LocalVoice.git
cd LocalVoice
./scripts/start.sh          # macOS / Linux (or scripts\baslat.bat on Windows)
# Optional neural ONNX engines:
pip install kokoro-onnx piper-tts
```

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Space` | Play / Pause |
| `Alt + Right` / `Alt + Left` | Next / Previous sentence |
| `Ctrl + O` | Open document (`PDF / EPUB / MD / HTML / TXT`) |
| `Ctrl + Shift + V` | Read clipboard immediately |

---

## 📊 Performance Benchmarks

Measured locally via `QT_QPA_PLATFORM=offscreen python scripts/benchmark.py` (see [`benchmark_results.json`](benchmark_results.json)):

<div align="center">
  <img src="assets/benchmark_chart.png" alt="LocalVoice Performance Benchmark Chart" width="880" />
</div>

| Pipeline Stage | Measured Latency | Notes |
| :--- | :---: | :--- |
| **Pronunciation Dictionary Expansion** | **9.4 µs** (`0.0094 ms`) | Word-boundary acronym & custom term overrides |
| **Multi-Chapter Document Parse & Split** | **0.46 ms** | PDF hyphenation repair + abbreviation-safe splitter |
| **SQLite WAL + FTS5 Search (1,200 docs)** | **1.65 ms** | Turkish diacritic-insensitive query (`calisiyor` → `çalışıyor`) |
| **Audiobook PCM Stitch & WAV Export** | **1.64 ms** | Multi-chapter 22.05 kHz lossless PCM output |
| **GPU / VRAM Usage** | **0 MB** | 100% CPU execution — safe alongside games & IDEs |

---

## 📜 License

Released under the [MIT License](LICENSE). Built by [Andaç Başaran](https://andacbasaran.com).
