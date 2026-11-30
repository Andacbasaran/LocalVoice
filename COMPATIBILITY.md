# 💻 LocalVoice Platform & Hardware Compatibility Matrix

LocalVoice is engineered to run **100% on CPU (`0 MB VRAM`)** across Windows, macOS, and Linux with zero cloud dependencies.

## Operating Systems & Installers

| Platform | Architecture | Official Release Artifact | Native Fallback Voice | Neural ONNX Voices | Audiobook Export |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Windows 10 / 11** | `x64` | `LocalVoice-Setup-v1.0.0-Windows-x64.exe` (Inno Setup)<br>`LocalVoice-Portable-v1.0.0-Windows-x64.zip` | Windows SAPI (`System.Speech`) | Piper ONNX & Kokoro ONNX | `.wav` built-in · `.m4b`/`.mp3` via FFmpeg |
| **macOS 12+ (Monterey–Sequoia)** | `arm64` (M1–M4) | `LocalVoice-v1.0.0-macOS-arm64.dmg` | macOS `say` (Yelda, Samantha, Daniel, …) | Piper ONNX & Kokoro ONNX | `.wav` built-in · `.m4b`/`.mp3` via FFmpeg |
| **Linux (Ubuntu 22.04+, Fedora, Arch)** | `x86_64` | `LocalVoice-v1.0.0-Linux-x86_64.tar.gz` (+ AppDir) | `espeak-ng` / `espeak` | Piper ONNX & Kokoro ONNX | `.wav` built-in · `.m4b`/`.mp3` via FFmpeg |

## Supported Document Formats

| Format | Extensions | Chapter Detection | Notes |
| :--- | :--- | :--- | :--- |
| **PDF** | `.pdf` | Heading & page-break heuristics | Automatic PDF hyphenation repair (`ex-\nample` → `example`) |
| **EPUB** | `.epub` | Spine / HTML heading extraction | Full e-book chapter tree via `ebooklib` + `BeautifulSoup` |
| **Markdown** | `.md`, `.markdown` | `#` / `##` heading sections | Strips links, inline code markers, and formatting symbols |
| **HTML** | `.html`, `.htm` | Article & heading extraction | Removes `<script>`, `<style>`, and navigation chrome |
| **Plain Text / Clipboard** | `.txt` | `Chapter N` / `Bölüm N` / paragraph grouping | Instant `Ctrl+Shift+V` clipboard reading |

## Hardware Requirements

- **Minimum:** Dual-core 64-bit CPU, 4 GB RAM, **0 MB GPU/VRAM**
- **Recommended:** 4+ core CPU (Intel/AMD x64 or Apple Silicon M1–M4), 8 GB RAM
- **Disk Space:** ~180 MB for application bundle; optional 63–88 MB per downloaded ONNX voice model
