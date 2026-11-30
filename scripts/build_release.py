"""Unified release dispatcher delegating to build_exe.py, build_macos.py, or build_linux.py."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent


def main() -> int:
    parser = argparse.ArgumentParser(description="Build LocalVoice release package for target platform.")
    parser.add_argument("--version", default="1.0.0")
    parser.add_argument("--platform", choices=["windows", "macos", "linux"], default=None)
    parser.add_argument("--arch", default="arm64")
    args = parser.parse_args()

    target = args.platform
    if target is None:
        if sys.platform == "win32":
            target = "windows"
        elif sys.platform == "darwin":
            target = "macos"
        else:
            target = "linux"

    if target == "windows":
        cmd = [sys.executable, str(SCRIPTS_DIR / "build_exe.py"), "--version", args.version]
    elif target == "macos":
        cmd = [sys.executable, str(SCRIPTS_DIR / "build_macos.py"), "--version", args.version, "--arch", args.arch]
    else:
        cmd = [sys.executable, str(SCRIPTS_DIR / "build_linux.py"), "--version", args.version, "--skip-appimage"]

    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
