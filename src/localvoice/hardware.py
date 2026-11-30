"""Hardware telemetry, audio device discovery, and platform helpers."""

from __future__ import annotations

import os
import platform
import shutil
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class HardwareInfo:
    os_name: str
    arch: str
    cpu_count: int
    ffmpeg_path: str | None
    has_onnxruntime: bool
    has_kokoro: bool
    has_piper: bool


def get_ui_font_family() -> str:
    if sys.platform == "darwin":
        return "SF Pro Display"
    if sys.platform == "win32":
        return "Segoe UI"
    return "Inter"


def detect_ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def _module_available(name: str) -> bool:
    try:
        __import__(name)
        return True
    except Exception:
        return False


def get_hardware_info() -> HardwareInfo:
    return HardwareInfo(
        os_name=f"{platform.system()} {platform.release()}",
        arch=platform.machine(),
        cpu_count=os.cpu_count() or 4,
        ffmpeg_path=detect_ffmpeg(),
        has_onnxruntime=_module_available("onnxruntime"),
        has_kokoro=_module_available("kokoro_onnx"),
        has_piper=_module_available("piper"),
    )


def list_output_devices() -> list[tuple[int | None, str]]:
    """Return list of (device_index, display_name) for audio output devices."""
    devices: list[tuple[int | None, str]] = [(None, "System Default")]
    try:
        import sounddevice as sd

        for idx, dev in enumerate(sd.query_devices()):
            if int(dev.get("max_output_channels", 0)) > 0:
                name = str(dev.get("name", f"Device {idx}"))
                devices.append((idx, f"{name} (#{idx})"))
    except Exception:
        pass
    return devices
