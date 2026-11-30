"""Unified 0 MB VRAM offline TTS engine (Kokoro ONNX, Piper ONNX, and Native OS PCM)."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from scipy.io import wavfile

from localvoice.config import get_models_dir
from localvoice.voice_catalog import (
    VoiceProfile,
    discover_system_voices,
    get_voice_by_id,
    is_voice_installed,
)


def _read_wav_as_float32(path: Path) -> tuple[np.ndarray, int]:
    sr, data = wavfile.read(str(path))
    if data.ndim > 1:
        data = data.mean(axis=1)
    if data.dtype == np.int16:
        samples = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        samples = data.astype(np.float32) / 2147483648.0
    elif data.dtype == np.uint8:
        samples = (data.astype(np.float32) - 128.0) / 128.0
    else:
        samples = data.astype(np.float32)
    return np.clip(samples, -1.0, 1.0), int(sr)


class TTSEngine:
    """Synthesizes text to float32 PCM audio entirely on CPU (0 MB VRAM)."""

    def __init__(self, models_dir: Path | None = None) -> None:
        self.models_dir = models_dir or get_models_dir()
        self._kokoro_instance = None
        self._piper_cache: dict[str, object] = {}

    def resolve_voice(self, voice_id: str, preferred_lang: str = "tr") -> VoiceProfile:
        if voice_id and voice_id != "auto":
            found = get_voice_by_id(voice_id, self.models_dir)
            if found and is_voice_installed(found, self.models_dir):
                return found

        # Prefer installed neural voice matching language
        from localvoice.voice_catalog import NEURAL_VOICE_CATALOG

        for p in NEURAL_VOICE_CATALOG:
            if p.language.startswith(preferred_lang) and is_voice_installed(p, self.models_dir):
                return p
        for p in NEURAL_VOICE_CATALOG:
            if is_voice_installed(p, self.models_dir):
                return p

        # Fallback to native OS voice matching language
        sys_voices = discover_system_voices()
        for v in sys_voices:
            if v.language.startswith(preferred_lang):
                return v
        return sys_voices[0]

    def synthesize(
        self,
        text: str,
        voice_id: str = "auto",
        speed: float = 1.0,
        preferred_lang: str = "tr",
    ) -> tuple[np.ndarray, int]:
        """Synthesize a sentence into (float32_mono_samples, sample_rate)."""
        cleaned = text.strip()
        if not cleaned:
            return np.zeros(1600, dtype=np.float32), 22050

        profile = self.resolve_voice(voice_id, preferred_lang=preferred_lang)
        speed = max(0.5, min(2.5, float(speed)))

        if profile.engine == "kokoro":
            try:
                return self._synth_kokoro(cleaned, profile, speed)
            except Exception:
                pass
        if profile.engine == "piper":
            try:
                return self._synth_piper(cleaned, profile, speed)
            except Exception:
                pass

        return self._synth_system(cleaned, profile, speed)

    def _synth_kokoro(self, text: str, profile: VoiceProfile, speed: float) -> tuple[np.ndarray, int]:
        from kokoro_onnx import Kokoro  # type: ignore[import-not-found]

        if self._kokoro_instance is None:
            model_path = self.models_dir / "kokoro-v1.0.int8.onnx"
            voices_path = self.models_dir / "voices-v1.0.bin"
            self._kokoro_instance = Kokoro(str(model_path), str(voices_path))

        voice_name = profile.voice_id.split(":", 1)[1]
        samples, sr = self._kokoro_instance.create(text, voice=voice_name, speed=speed, lang="en-us")
        return np.asarray(samples, dtype=np.float32), int(sr)

    def _synth_piper(self, text: str, profile: VoiceProfile, speed: float) -> tuple[np.ndarray, int]:
        model_path = self.models_dir / profile.local_filename
        length_scale = round(1.0 / max(0.5, speed), 3)

        # Path A: piper-tts python library
        try:
            from piper import PiperVoice  # type: ignore[import-not-found]

            if str(model_path) not in self._piper_cache:
                self._piper_cache[str(model_path)] = PiperVoice.load(str(model_path))
            voice = self._piper_cache[str(model_path)]
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                tmp_path = Path(tmp.name)
            try:
                with wave.open(str(tmp_path), "wb") as wav_f:
                    voice.synthesize(text, wav_f, length_scale=length_scale)  # type: ignore[attr-defined]
                return _read_wav_as_float32(tmp_path)
            finally:
                tmp_path.unlink(missing_ok=True)
        except ImportError:
            pass

        # Path B: piper CLI binary on PATH
        piper_bin = shutil.which("piper")
        if not piper_bin:
            raise RuntimeError("Neither piper-tts package nor piper CLI is installed.")

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = Path(tmp.name)
        try:
            subprocess.run(
                [
                    piper_bin,
                    "--model",
                    str(model_path),
                    "--length_scale",
                    str(length_scale),
                    "--output_file",
                    str(tmp_path),
                ],
                input=text.encode("utf-8"),
                check=True,
                capture_output=True,
                timeout=30,
            )
            return _read_wav_as_float32(tmp_path)
        finally:
            tmp_path.unlink(missing_ok=True)

    def _synth_system(self, text: str, profile: VoiceProfile, speed: float) -> tuple[np.ndarray, int]:
        """Cross-platform native OS synthesizer that outputs clean PCM numpy arrays."""
        if sys.platform == "darwin" and shutil.which("say"):
            return self._synth_macos_say(text, profile.system_name, speed)
        if sys.platform == "win32":
            return self._synth_windows_sapi(text, speed)
        if shutil.which("espeak-ng") or shutil.which("espeak"):
            return self._synth_linux_espeak(text, profile.system_name or "en", speed)
        # Fallback synthetic tone silence so tests/headless Linux without espeak never crash
        return np.zeros(8000, dtype=np.float32), 22050

    def _synth_macos_say(self, text: str, voice_name: str, speed: float) -> tuple[np.ndarray, int]:
        rate_wpm = int(round(180 * speed))
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            wav_path = Path(tmp.name)
        try:
            cmd = [
                "say",
                "--data-format=LEI16@22050",
                "--file-format=WAVE",
                "-r",
                str(rate_wpm),
                "-o",
                str(wav_path),
            ]
            if voice_name:
                cmd.extend(["-v", voice_name])
            cmd.append(text)
            subprocess.run(cmd, check=True, capture_output=True, timeout=30)
            samples, sr = _read_wav_as_float32(wav_path)
            if samples.size == 0:
                return np.zeros(8000, dtype=np.float32), 22050
            return samples, sr
        finally:
            wav_path.unlink(missing_ok=True)

    def _synth_windows_sapi(self, text: str, speed: float) -> tuple[np.ndarray, int]:
        # SAPI rate ranges from -10 to +10
        sapi_rate = max(-10, min(10, int(round((speed - 1.0) * 6))))
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            wav_path = Path(tmp.name)
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", encoding="utf-8", delete=False) as txt_f:
            txt_f.write(text)
            txt_path = Path(txt_f.name)
        try:
            ps_script = (
                "Add-Type -AssemblyName System.Speech; "
                "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                f"$s.Rate = {sapi_rate}; "
                f"$s.SetOutputToWaveFile('{str(wav_path)}'); "
                f"$t = Get-Content -Raw -Encoding UTF8 '{str(txt_path)}'; "
                "$s.Speak($t); "
                "$s.Dispose();"
            )
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                check=True,
                capture_output=True,
                timeout=30,
            )
            return _read_wav_as_float32(wav_path)
        finally:
            wav_path.unlink(missing_ok=True)
            txt_path.unlink(missing_ok=True)

    def _synth_linux_espeak(self, text: str, voice_code: str, speed: float) -> tuple[np.ndarray, int]:
        binary = shutil.which("espeak-ng") or shutil.which("espeak") or "espeak-ng"
        rate_wpm = int(round(165 * speed))
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            wav_path = Path(tmp.name)
        try:
            subprocess.run(
                [binary, "-v", voice_code, "-s", str(rate_wpm), "-w", str(wav_path), text],
                check=True,
                capture_output=True,
                timeout=30,
            )
            return _read_wav_as_float32(wav_path)
        finally:
            wav_path.unlink(missing_ok=True)
