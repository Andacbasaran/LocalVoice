"""Cross-platform PyInstaller release builder for LocalVoice (Win / macOS / Linux)."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
ASSETS = ROOT / "assets"


def _run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.run(cmd, cwd=ROOT, check=True)


def build_windows(version: str) -> None:
    icon = ASSETS / "app_icon.ico"
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--name",
        "LocalVoice",
        "--paths",
        "src",
        "--collect-submodules",
        "localvoice",
    ]
    if icon.exists():
        cmd.extend(["--icon", str(icon)])
    cmd.append("main.py")
    _run(cmd)

    bundle_dir = DIST / "LocalVoice"
    zip_path = DIST / f"LocalVoice-Portable-v{version}-Windows-x64.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in bundle_dir.rglob("*"):
            if file_path.is_file():
                zf.write(file_path, arcname=file_path.relative_to(DIST))
    print(f"Created {zip_path}")


def build_macos(version: str, arch: str = "arm64") -> None:
    icon_png = ASSETS / "app_icon.png"
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--name",
        "LocalVoice",
        "--osx-bundle-identifier",
        "com.andacbasaran.localvoice",
        "--paths",
        "src",
        "--collect-submodules",
        "localvoice",
    ]
    if icon_png.exists():
        cmd.extend(["--icon", str(icon_png)])
    cmd.append("main.py")
    _run(cmd)

    app_bundle = DIST / "LocalVoice.app"
    dmg_path = DIST / f"LocalVoice-v{version}-macOS-{arch}.dmg"
    staging = DIST / "dmg_stage"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)
    shutil.copytree(app_bundle, staging / "LocalVoice.app", symlinks=True)
    (staging / "Applications").symlink_to("/Applications")

    if dmg_path.exists():
        dmg_path.unlink()
    _run(
        [
            "hdiutil",
            "create",
            "-volname",
            "LocalVoice",
            "-srcfolder",
            str(staging),
            "-ov",
            "-format",
            "UDZO",
            str(dmg_path),
        ]
    )
    shutil.rmtree(staging, ignore_errors=True)
    print(f"Created {dmg_path}")


def build_linux(version: str) -> None:
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--name",
        "LocalVoice",
        "--paths",
        "src",
        "--collect-submodules",
        "localvoice",
        "main.py",
    ]
    _run(cmd)

    bundle_dir = DIST / "LocalVoice"
    tar_path = DIST / f"LocalVoice-v{version}-Linux-x86_64.tar.gz"
    with tarfile.open(tar_path, "w:gz") as tf:
        tf.add(bundle_dir, arcname="LocalVoice")
    print(f"Created {tar_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build LocalVoice release package.")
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
        build_windows(args.version)
    elif target == "macos":
        build_macos(args.version, arch=args.arch)
    else:
        build_linux(args.version)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
