"""Unit tests for LocalVoice SemVer auto-updater, URL allowlist, and SHA-256 verification."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from localvoice.updater import (
    is_newer_version,
    is_trusted_update_url,
    parse_semver,
    parse_sha256sums,
    select_platform_asset,
    validate_trusted_update_url,
    verify_file_sha256,
)


def test_semver_comparison():
    assert parse_semver("v1.2.3") == (1, 2, 3, 1)
    assert is_newer_version("1.1.0", "1.0.0")
    assert is_newer_version("1.0.0", "1.0.0-beta.1")
    assert not is_newer_version("1.0.0", "1.0.0")
    assert not is_newer_version("0.9.9", "1.0.0")


def test_trusted_url_validation():
    assert is_trusted_update_url("https://api.github.com/repos/Andacbasaran/LocalVoice/releases/latest")
    assert is_trusted_update_url("https://github.com/Andacbasaran/LocalVoice/releases/download/v1.0.0/LocalVoice.exe")
    assert not is_trusted_update_url("http://github.com/Andacbasaran/LocalVoice")
    assert not is_trusted_update_url("https://evil.example.com/LocalVoice.exe")
    with pytest.raises(ValueError):
        validate_trusted_update_url("https://evil.example.com/payload.exe")


def test_select_platform_asset():
    assets = [
        {"name": "LocalVoice-Setup-v1.1.0-Windows-x64.exe", "browser_download_url": "https://github.com/a/win.exe", "size": 100},
        {"name": "LocalVoice-Portable-v1.1.0-Windows-x64.zip", "browser_download_url": "https://github.com/a/win.zip", "size": 90},
        {"name": "LocalVoice-v1.1.0-macOS-arm64.dmg", "browser_download_url": "https://github.com/a/mac.dmg", "size": 120},
        {"name": "LocalVoice-v1.1.0-Linux-x86_64.tar.gz", "browser_download_url": "https://github.com/a/lin.tar.gz", "size": 110},
        {"name": "SHA256SUMS.txt", "browser_download_url": "https://github.com/a/SHA256SUMS.txt", "size": 1},
    ]
    w_name, _, _, w_sum = select_platform_asset(assets, platform_name="win32", machine="AMD64")
    assert w_name == "LocalVoice-Setup-v1.1.0-Windows-x64.exe"
    assert w_sum.endswith("SHA256SUMS.txt")

    m_name, _, _, _ = select_platform_asset(assets, platform_name="darwin", machine="arm64")
    assert m_name == "LocalVoice-v1.1.0-macOS-arm64.dmg"

    l_name, _, _, _ = select_platform_asset(assets, platform_name="linux", machine="x86_64")
    assert l_name == "LocalVoice-v1.1.0-Linux-x86_64.tar.gz"


def test_sha256_parse_and_verify(tmp_path: Path):
    f = tmp_path / "LocalVoice-Setup-v1.0.0-Windows-x64.exe"
    payload = b"localvoice-binary-test-payload"
    f.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()

    sums_txt = f"{digest}  LocalVoice-Setup-v1.0.0-Windows-x64.exe\n"
    parsed = parse_sha256sums(sums_txt, "LocalVoice-Setup-v1.0.0-Windows-x64.exe")
    assert parsed == digest
    assert verify_file_sha256(str(f), digest)
    assert not verify_file_sha256(str(f), "0" * 64)
