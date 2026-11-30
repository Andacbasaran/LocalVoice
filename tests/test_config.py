"""Unit tests for AppConfig persistence and clamping."""

from __future__ import annotations

from pathlib import Path

from localvoice.config import AppConfig


def test_config_roundtrip_and_clamp(tmp_path: Path):
    cfg_path = tmp_path / "config.json"
    cfg = AppConfig(
        ui_language="en",
        speech_rate=9.9,
        sentence_pause_ms=-50,
        sleep_timer_minutes=999,
        launch_at_login=True,
        air_gapped=True,
    )
    cfg.save(cfg_path)
    loaded = AppConfig.load(cfg_path)
    assert loaded.ui_language == "en"
    assert loaded.speech_rate == 2.5
    assert loaded.sentence_pause_ms == 0
    assert loaded.sleep_timer_minutes == 180
    assert loaded.launch_at_login is True
    assert loaded.air_gapped is True
