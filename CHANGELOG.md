# Changelog

All notable changes to **LocalVoice** are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
Routine bug fixes, hardening, UI polish, and documentation updates are batched into **patch** releases (`x.y.Z`, e.g., `1.1.1`, `1.1.2`); minor (`x.Y.0`) bumps are reserved for substantial new features.

## [Unreleased]

> **Next planned release:** `1.1.1` (Patch — Maintenance & Release Discipline)

### Changed
- **Release & Versioning Discipline:** Standardized Keep a Changelog `[Unreleased]` tracking and patch-first SemVer release guidelines (`CONTRIBUTING.md`, `.github/release.yml`).

## [1.1.0] - 2026-11-30

### Added
- **Windows Inno Setup 6 Installer (`.exe`) & Package Managers:** Native `LocalVoice-Setup-v1.1.0-Windows-x64.exe` (EN/TR), Portable `.zip`, Winget, Scoop, Homebrew Cask, and Linux `AppDir`/`.tar.gz` builders.
- **SHA-256 Verified Auto-Updater & Launch-at-Login:** Air-Gapped-safe GitHub Releases SemVer updater (`src/localvoice/updater.py`) and cross-platform login autostart (`src/localvoice/autostart.py`).
- **Sleep Timer & Library JSON Export:** Built-in 15–60 min sleep timer in Reader transport bar and one-click JSON export in Library.
- **Benchmark Suite & Visual Assets:** Deterministic `scripts/benchmark.py`, `benchmark_results.json`, `assets/benchmark_chart.png`, `assets/app_icon.icns`, and 3 Studio 2.0 UI screenshots.

## [1.0.0] - 2026-11-30

### Added
- **Studio 2.0 PyQt6 Desktop Interface:** 5-page dark Studio Graphite + Sunset Amber desktop app (Reader, Audiobook Studio, SQLite FTS5 Library, Voices & Pronunciation Dictionary, Settings & Hardware Telemetry).
- **Multi-Format Document Engine:** Native support for `.pdf`, `.epub`, `.md`, `.html`, `.txt`, drag-and-drop, and instant clipboard reading (`Ctrl+Shift+V`) with automatic chapter detection and PDF hyphenation repair.
- **Unified 0 MB VRAM TTS Pipeline:** Supports Piper ONNX, Kokoro ONNX, and zero-download native OS PCM fallback (`macOS say`, `Windows SAPI`, `Linux eSpeak-NG`) with look-ahead sentence prefetching and a live 32-band FFT spectrum visualizer.
- **One-Click Audiobook Studio:** Export selected chapters to chapter-marked `.m4b` (`FFMETADATA1`), `.mp3`, or lossless `.wav`.
- **SQLite WAL + FTS5 Library & Sleep Timer:** Auto-bookmarking by sentence, Turkish diacritic-insensitive search, JSON library export, and built-in Sleep Timer (15–60 min).
- **Strict Air-Gapped Privacy Lock & SHA-256 Auto-Updater:** Zero external HTTP requests by default; fail-closed HTTPS trusted-host & SHA-256 verified GitHub Releases updater (`src/localvoice/updater.py`) and cross-platform Launch-at-Login (`src/localvoice/autostart.py`).
- **Native Cross-Platform Packaging & Installers:**
  - Windows x64 Inno Setup 6 Installer (`LocalVoice-Setup-v1.0.0-Windows-x64.exe`) + Portable ZIP + Winget & Scoop manifests.
  - macOS Apple Silicon signed `.app` + `.dmg` (`LocalVoice-v1.0.0-macOS-arm64.dmg`) + Homebrew Cask.
  - Linux x86_64 `.tar.gz` + AppDir / AppImage build pipeline.
- **Deterministic Benchmark Suite & Visual Assets:** `scripts/benchmark.py` generating `benchmark_results.json`, `assets/benchmark_chart.png`, `assets/app_icon.{png,ico,icns}`, and 3 Studio 2.0 UI screenshots.

[Unreleased]: https://github.com/Andacbasaran/LocalVoice/compare/v1.1.0...HEAD
