# Changelog

All notable changes to LocalVoice will be documented in this file.

## [1.0.0] - 2026-11-30
### Added
- **Studio 2.0 PyQt6 UI** with Graphite + Warm Amber theme, 5-page sidebar navigation, live 32-band FFT spectrum visualizer, drag-and-drop document import, and system tray integration.
- **Document Parser** supporting PDF, EPUB, Markdown, HTML, plain text, and clipboard reading with automatic chapter detection and PDF hyphenation repair.
- **0 MB VRAM Offline TTS Pipeline** supporting Kokoro ONNX, Piper ONNX (Turkish & English catalog), and cross-platform native OS PCM fallback (`macOS say`, `Windows SAPI`, `Linux eSpeak-NG`) with look-ahead prefetching.
- **Audiobook Exporter** generating `.wav`, `.mp3`, and chapter-marked `.m4b` files with embedded `FFMETADATA1` chapter markers.
- **SQLite WAL + FTS5 Library** with automatic sentence bookmarking and Turkish diacritic-insensitive search.
- **Pronunciation Dictionary** and **Strict Air-Gapped Mode** (enabled by default).
- Full bilingual **TR / EN** interface and unit/integration test suite.
