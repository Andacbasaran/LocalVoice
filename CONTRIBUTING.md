# 🤝 Contributing to LocalVoice

Thank you for considering contributing to **LocalVoice**!

## Development Setup

```bash
git clone https://github.com/Andacbasaran/LocalVoice.git
cd LocalVoice
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e ".[dev]"
```

## Running Tests & Linting

```bash
ruff check .
QT_QPA_PLATFORM=offscreen pytest -v
```

## Building Native Packages Locally

- **Windows (`.exe` + Portable `.zip`):**
  ```powershell
  python scripts/build_exe.py --version 1.0.0
  iscc /DMyAppVersion=1.0.0 packaging/inno/installer.iss
  ```
- **macOS (`.app` + `.dmg`):**
  ```bash
  python scripts/build_macos.py --version 1.0.0 --arch arm64
  ```
- **Linux (`.tar.gz` + `AppDir`):**
  ```bash
  python scripts/build_linux.py --version 1.0.0 --arch x86_64
  ```

## Pull Request Guidelines
1. Keep changes focused and well-tested.
2. Never introduce telemetry, analytics, or unguarded external network calls (respect `config.air_gapped`).
3. Ensure both `ruff check .` and `pytest -v` pass before opening a PR.

## Versioning & Release Notes Policy

This project follows [Semantic Versioning 2.0.0](https://semver.org/) (`MAJOR.MINOR.PATCH`) and [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) with a **patch-first release discipline**:

- **PATCH (`x.y.Z`, e.g. `1.0.0` → `1.0.1` → `1.0.2`):** Default increment for bug fixes, stability/hardening passes, security patches, UI polish, i18n/localization updates, README/screenshot refreshes, and CI/packaging adjustments.
- **MINOR (`x.Y.0`, e.g. `1.0.x` → `1.1.0`):** Reserved exclusively for substantial, backwards-compatible new user-facing features or architectural capabilities.
- **MAJOR (`X.0.0`):** Reserved for breaking changes or generational rewrites.

### Changelog Workflow
1. Record every notable change under `## [Unreleased]` in `CHANGELOG.md` using standard sections (`Added`, `Changed`, `Fixed`, `Security`, `Documentation`).
2. Batch routine fixes into clean patch releases instead of bumping minor versions for small updates.
3. On release day, promote `## [Unreleased]` to `## [X.Y.Z] — YYYY-MM-DD`, update the comparison links at the bottom of `CHANGELOG.md`, and tag `vX.Y.Z`.
