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
