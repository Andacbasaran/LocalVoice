"""Offline voice catalog, system voice discovery, and Air-Gapped-safe model downloader."""

from __future__ import annotations

import shutil
import ssl
import subprocess
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import certifi

from localvoice.config import get_models_dir


@dataclass(frozen=True)
class VoiceProfile:
    voice_id: str
    name: str
    language: str
    engine: str  # piper | kokoro | system
    quality: str
    size_mb: float
    model_url: str = ""
    config_url: str = ""
    local_filename: str = ""
    system_name: str = ""


# Curated Piper ONNX & Kokoro ONNX neural voice catalog (all 0 MB VRAM CPU models)
NEURAL_VOICE_CATALOG: list[VoiceProfile] = [
    VoiceProfile(
        voice_id="piper:tr_TR-dfki-medium",
        name="DFKI (Türkçe · Doğal Erkek)",
        language="tr-TR",
        engine="piper",
        quality="Medium ONNX",
        size_mb=63.2,
        model_url="https://huggingface.co/rhasspy/piper-voices/resolve/main/tr/tr_TR/dfki/medium/tr_TR-dfki-medium.onnx",
        config_url="https://huggingface.co/rhasspy/piper-voices/resolve/main/tr/tr_TR/dfki/medium/tr_TR-dfki-medium.onnx.json",
        local_filename="tr_TR-dfki-medium.onnx",
    ),
    VoiceProfile(
        voice_id="piper:tr_TR-fahrettin-medium",
        name="Fahrettin (Türkçe · Anlatıcı)",
        language="tr-TR",
        engine="piper",
        quality="Medium ONNX",
        size_mb=63.2,
        model_url="https://huggingface.co/rhasspy/piper-voices/resolve/main/tr/tr_TR/fahrettin/medium/tr_TR-fahrettin-medium.onnx",
        config_url="https://huggingface.co/rhasspy/piper-voices/resolve/main/tr/tr_TR/fahrettin/medium/tr_TR-fahrettin-medium.onnx.json",
        local_filename="tr_TR-fahrettin-medium.onnx",
    ),
    VoiceProfile(
        voice_id="piper:en_US-lessac-medium",
        name="Lessac (English US · Studio)",
        language="en-US",
        engine="piper",
        quality="Medium ONNX",
        size_mb=63.2,
        model_url="https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx",
        config_url="https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json",
        local_filename="en_US-lessac-medium.onnx",
    ),
    VoiceProfile(
        voice_id="piper:en_GB-alan-medium",
        name="Alan (English UK · Audiobook)",
        language="en-GB",
        engine="piper",
        quality="Medium ONNX",
        size_mb=63.2,
        model_url="https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_GB/alan/medium/en_GB-alan-medium.onnx",
        config_url="https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_GB/alan/medium/en_GB-alan-medium.onnx.json",
        local_filename="en_GB-alan-medium.onnx",
    ),
    VoiceProfile(
        voice_id="kokoro:af_heart",
        name="Kokoro Heart (English · Neural 82M)",
        language="en-US",
        engine="kokoro",
        quality="Neural ONNX",
        size_mb=88.0,
        model_url="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx",
        config_url="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
        local_filename="kokoro-v1.0.int8.onnx",
    ),
    VoiceProfile(
        voice_id="kokoro:am_michael",
        name="Kokoro Michael (English · Deep)",
        language="en-US",
        engine="kokoro",
        quality="Neural ONNX",
        size_mb=88.0,
        model_url="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx",
        config_url="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
        local_filename="kokoro-v1.0.int8.onnx",
    ),
]


def discover_system_voices() -> list[VoiceProfile]:
    """Discover zero-download native OS voices (macOS say, Windows SAPI, Linux espeak-ng)."""
    voices: list[VoiceProfile] = []
    if sys.platform == "darwin" and shutil.which("say"):
        try:
            res = subprocess.run(
                ["say", "-v", "?"],
                capture_output=True,
                text=True,
                timeout=4,
                check=False,
            )
            preferred_langs = ("tr_TR", "en_US", "en_GB", "de_DE", "fr_FR", "es_ES")
            seen: set[str] = set()
            for line in res.stdout.splitlines():
                parts = line.split()
                if len(parts) < 2:
                    continue
                # Format: "Yelda               tr_TR    # Merhaba..."
                lang_idx = -1
                for i, tok in enumerate(parts):
                    if "_" in tok and len(tok) == 5 and tok[:2].islower() and tok[3:].isupper():
                        lang_idx = i
                        break
                if lang_idx <= 0:
                    continue
                voice_name = " ".join(parts[:lang_idx])
                lang_code = parts[lang_idx]
                if lang_code not in preferred_langs:
                    continue
                if voice_name in seen:
                    continue
                seen.add(voice_name)
                voices.append(
                    VoiceProfile(
                        voice_id=f"system:{voice_name}",
                        name=f"{voice_name} (macOS · {lang_code.replace('_', '-')})",
                        language=lang_code.replace("_", "-"),
                        engine="system",
                        quality="Native OS",
                        size_mb=0.0,
                        system_name=voice_name,
                    )
                )
        except Exception:
            pass
    elif sys.platform == "win32":
        voices.append(
            VoiceProfile(
                voice_id="system:default",
                name="Windows SAPI (Default)",
                language="auto",
                engine="system",
                quality="Native OS",
                size_mb=0.0,
                system_name="",
            )
        )
    elif shutil.which("espeak-ng") or shutil.which("espeak"):
        for code, label in (("tr", "eSpeak-NG (Türkçe)"), ("en", "eSpeak-NG (English)")):
            voices.append(
                VoiceProfile(
                    voice_id=f"system:{code}",
                    name=label,
                    language=code,
                    engine="system",
                    quality="Native OS",
                    size_mb=0.0,
                    system_name=code,
                )
            )

    if not voices:
        voices.append(
            VoiceProfile(
                voice_id="system:default",
                name="System Default Voice",
                language="auto",
                engine="system",
                quality="Native OS",
                size_mb=0.0,
                system_name="",
            )
        )
    # Sort Turkish & English voices to top
    voices.sort(key=lambda v: (0 if v.language.startswith("tr") else 1 if v.language.startswith("en") else 2, v.name))
    return voices


def is_voice_installed(profile: VoiceProfile, models_dir: Path | None = None) -> bool:
    if profile.engine == "system":
        return True
    mdir = models_dir or get_models_dir()
    if profile.engine == "piper":
        model_file = mdir / profile.local_filename
        cfg_file = mdir / f"{profile.local_filename}.json"
        return model_file.exists() and cfg_file.exists()
    if profile.engine == "kokoro":
        return (mdir / "kokoro-v1.0.int8.onnx").exists() and (mdir / "voices-v1.0.bin").exists()
    return False


def list_all_voices(models_dir: Path | None = None) -> list[tuple[VoiceProfile, bool]]:
    """Return (VoiceProfile, is_installed) for neural catalog + native system voices."""
    mdir = models_dir or get_models_dir()
    result: list[tuple[VoiceProfile, bool]] = []
    for p in NEURAL_VOICE_CATALOG:
        result.append((p, is_voice_installed(p, mdir)))
    for p in discover_system_voices():
        result.append((p, True))
    return result


def get_voice_by_id(voice_id: str, models_dir: Path | None = None) -> VoiceProfile | None:
    for profile, _ in list_all_voices(models_dir):
        if profile.voice_id == voice_id:
            return profile
    return None


def download_voice_model(
    profile: VoiceProfile,
    air_gapped: bool = True,
    models_dir: Path | None = None,
    progress_cb: Callable[[float], None] | None = None,
) -> Path:
    """Download a neural voice model into the local models directory."""
    if air_gapped:
        raise PermissionError("Air-Gapped mode is active; external downloads are blocked.")
    if profile.engine == "system" or not profile.model_url:
        raise ValueError("System voice does not require download.")

    mdir = models_dir or get_models_dir()
    mdir.mkdir(parents=True, exist_ok=True)
    ctx = ssl.create_default_context(cafile=certifi.where())

    files_to_fetch: list[tuple[str, Path]] = []
    if profile.engine == "piper":
        files_to_fetch.append((profile.model_url, mdir / profile.local_filename))
        files_to_fetch.append((profile.config_url, mdir / f"{profile.local_filename}.json"))
    elif profile.engine == "kokoro":
        files_to_fetch.append((profile.model_url, mdir / "kokoro-v1.0.int8.onnx"))
        files_to_fetch.append((profile.config_url, mdir / "voices-v1.0.bin"))

    total_files = len(files_to_fetch)
    for file_idx, (url, dest) in enumerate(files_to_fetch):
        tmp = dest.with_suffix(dest.suffix + ".part")
        req = urllib.request.Request(url, headers={"User-Agent": "LocalVoice/1.0.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=60) as resp:
            total_bytes = int(resp.headers.get("Content-Length") or 0)
            downloaded = 0
            with tmp.open("wb") as fh:
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    fh.write(chunk)
                    downloaded += len(chunk)
                    if progress_cb and total_bytes > 0:
                        file_frac = downloaded / total_bytes
                        overall = (file_idx + file_frac) / total_files
                        progress_cb(min(1.0, overall))
        tmp.replace(dest)

    if progress_cb:
        progress_cb(1.0)
    return mdir / profile.local_filename
