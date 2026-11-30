# Code Signing & Verification Policy (SignPath / Apple Developer ID)

## Open-Source Binary Integrity
Every official release of **LocalVoice** is built reproducibly via GitHub Actions (`.github/workflows/release.yml`) from tagged commits and ships with a unified `SHA256SUMS.txt` manifest.

- **Windows:** `LocalVoice-Setup-v<VER>-Windows-x64.exe` (Inno Setup 6) and `LocalVoice-Portable-v<VER>-Windows-x64.zip`
- **macOS:** `LocalVoice-v<VER>-macOS-arm64.dmg` (Ad-hoc signed by default; supports `MACOS_SIGN_IDENTITY` Developer ID + hardened runtime)
- **Linux:** `LocalVoice-v<VER>-Linux-x86_64.tar.gz`

## Free Code Signing via SignPath Foundation (Windows)
LocalVoice adheres to the SignPath Foundation open-source code signing policy:
- Builds are produced exclusively in public GitHub Actions workflows from reviewed `main` commits.
- No private signing keys are ever stored in the repository.
- Built-in auto-updater (`src/localvoice/updater.py`) enforces HTTPS-only trusted GitHub hosts and fail-closed SHA-256 verification before launching any installer.
