"""Tests for TTS engine, Air-Gapped guard, and audiobook exporter."""

from pathlib import Path

import numpy as np
import pytest

from localvoice.audiobook_exporter import export_audiobook
from localvoice.config import AppConfig
from localvoice.document_parser import parse_markdown
from localvoice.tts_engine import TTSEngine
from localvoice.voice_catalog import NEURAL_VOICE_CATALOG, download_voice_model


class _MockTTSEngine(TTSEngine):
    """Deterministic fast engine for offline export tests."""

    def synthesize(self, text: str, voice_id: str = "auto", speed: float = 1.0, preferred_lang: str = "tr"):
        sr = 22050
        t = np.linspace(0, 0.15, int(sr * 0.15), dtype=np.float32)
        samples = (0.2 * np.sin(2 * np.pi * 440.0 * t)).astype(np.float32)
        return samples, sr


def test_air_gapped_blocks_voice_download(tmp_path: Path):
    with pytest.raises(PermissionError):
        download_voice_model(NEURAL_VOICE_CATALOG[0], air_gapped=True, models_dir=tmp_path)


def test_real_tts_engine_produces_pcm(tmp_path: Path):
    engine = TTSEngine(models_dir=tmp_path)
    samples, sr = engine.synthesize("Hello LocalVoice.", voice_id="auto", speed=1.0, preferred_lang="en")
    assert isinstance(samples, np.ndarray)
    assert samples.dtype == np.float32
    assert samples.size > 0
    assert sr >= 8000


def test_export_wav_and_m4b(tmp_path: Path):
    doc = parse_markdown("# Test Book\n\n## Chapter 1\n\nHello world.\n\n## Chapter 2\n\nGoodbye world.")
    cfg = AppConfig()
    engine = _MockTTSEngine(models_dir=tmp_path)

    wav_out = export_audiobook(doc, engine, cfg, tmp_path / "book.wav", export_format="wav")
    assert wav_out.exists()
    assert wav_out.stat().st_size > 1000

    m4b_out = export_audiobook(doc, engine, cfg, tmp_path / "book.m4b", export_format="m4b")
    assert m4b_out.exists()
    assert m4b_out.stat().st_size > 1000
