"""Configuration and cross-platform path management for LocalVoice."""

from __future__ import annotations

import json
import os
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


def get_app_data_dir() -> Path:
    """Return the platform-standard writable application data directory."""
    env_override = os.environ.get("LOCALVOICE_DATA_DIR")
    if env_override:
        base = Path(env_override)
    elif sys.platform == "win32":
        appdata = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        base = Path(appdata) / "LocalVoice"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support" / "LocalVoice"
    else:
        xdg = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
        base = Path(xdg) / "localvoice"
    base.mkdir(parents=True, exist_ok=True)
    return base


def get_models_dir() -> Path:
    path = get_app_data_dir() / "models"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_exports_dir() -> Path:
    path = get_app_data_dir() / "exports"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_library_db_path() -> Path:
    return get_app_data_dir() / "library.db"


def get_config_path() -> Path:
    return get_app_data_dir() / "config.json"


DEFAULT_PRONUNCIATION_RULES: dict[str, str] = {
    "ONNX": "oniks",
    "PyQt6": "Pay Kyu Ti altı",
    "SQLite": "Es Kü El Layt",
    "FFmpeg": "Ef Ef Em Peg",
}


@dataclass
class AppConfig:
    ui_language: str = "tr"
    engine: str = "auto"  # auto | kokoro | piper | system
    voice_id: str = "auto"
    speech_rate: float = 1.0
    sentence_pause_ms: int = 260
    paragraph_pause_ms: int = 620
    output_device: int | None = None
    air_gapped: bool = True
    export_format: str = "mp3"  # mp3 | m4b | wav
    export_bitrate: str = "128k"
    minimize_to_tray: bool = True
    launch_at_login: bool = False
    auto_scroll_reader: bool = True
    reader_font_size: int = 12
    sleep_timer_minutes: int = 0
    pronunciation_rules: dict[str, str] = field(
        default_factory=lambda: dict(DEFAULT_PRONUNCIATION_RULES)
    )

    def clamp(self) -> None:
        self.speech_rate = max(0.5, min(2.5, float(self.speech_rate)))
        self.sentence_pause_ms = max(0, min(2000, int(self.sentence_pause_ms)))
        self.paragraph_pause_ms = max(0, min(3000, int(self.paragraph_pause_ms)))
        self.reader_font_size = max(9, min(24, int(self.reader_font_size)))
        self.sleep_timer_minutes = max(0, min(180, int(self.sleep_timer_minutes)))
        if self.ui_language not in ("tr", "en"):
            self.ui_language = "tr"
        if self.engine not in ("auto", "kokoro", "piper", "system"):
            self.engine = "auto"
        if self.export_format not in ("mp3", "m4b", "wav"):
            self.export_format = "mp3"

    def save(self, path: Path | None = None) -> None:
        self.clamp()
        target = path or get_config_path()
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(".tmp")
        tmp.write_text(json.dumps(asdict(self), indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(target)

    @classmethod
    def load(cls, path: Path | None = None) -> "AppConfig":
        target = path or get_config_path()
        if not target.exists():
            cfg = cls()
            cfg.save(target)
            return cfg
        try:
            raw: dict[str, Any] = json.loads(target.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return cls()
        known = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in raw.items() if k in known}
        cfg = cls(**filtered)
        cfg.clamp()
        return cfg
