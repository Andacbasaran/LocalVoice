"""Unit tests for cross-platform login autostart helpers."""

from __future__ import annotations

from pathlib import Path

from localvoice.autostart import is_autostart_enabled, set_autostart


def test_macos_autostart_roundtrip(tmp_path: Path):
    assert not is_autostart_enabled(platform_name="darwin", base_dir=tmp_path)
    assert set_autostart(True, platform_name="darwin", base_dir=tmp_path)
    assert is_autostart_enabled(platform_name="darwin", base_dir=tmp_path)
    assert set_autostart(False, platform_name="darwin", base_dir=tmp_path)
    assert not is_autostart_enabled(platform_name="darwin", base_dir=tmp_path)


def test_linux_autostart_roundtrip(tmp_path: Path):
    assert not is_autostart_enabled(platform_name="linux", base_dir=tmp_path)
    assert set_autostart(True, platform_name="linux", base_dir=tmp_path)
    assert is_autostart_enabled(platform_name="linux", base_dir=tmp_path)
    desktop_file = tmp_path / "localvoice.desktop"
    assert "Name=LocalVoice" in desktop_file.read_text(encoding="utf-8")
    assert set_autostart(False, platform_name="linux", base_dir=tmp_path)
    assert not is_autostart_enabled(platform_name="linux", base_dir=tmp_path)
