"""Offline audiobook exporter (.wav, .mp3, and chapter-marked .m4b)."""

from __future__ import annotations

import subprocess
import tempfile
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

from localvoice.config import AppConfig
from localvoice.document_parser import ParsedDocument
from localvoice.hardware import detect_ffmpeg
from localvoice.text_processor import apply_pronunciation_rules
from localvoice.tts_engine import TTSEngine


@dataclass
class ChapterMarker:
    title: str
    start_ms: int
    end_ms: int


def _resample_if_needed(samples: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr or samples.size == 0:
        return samples
    return resample_poly(samples, dst_sr, src_sr).astype(np.float32)


def _escape_ffmetadata(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace("=", "\\=")
        .replace(";", "\\;")
        .replace("#", "\\#")
        .replace("\n", " ")
    )


def _write_ffmetadata(
    path: Path,
    title: str,
    author: str,
    chapters: list[ChapterMarker],
) -> None:
    lines = [
        ";FFMETADATA1",
        f"title={_escape_ffmetadata(title)}",
        f"artist={_escape_ffmetadata(author or 'LocalVoice')}",
        f"album={_escape_ffmetadata(title)}",
        "genre=Audiobook",
        "",
    ]
    for ch in chapters:
        lines.extend(
            [
                "[CHAPTER]",
                "TIMEBASE=1/1000",
                f"START={ch.start_ms}",
                f"END={max(ch.start_ms + 1, ch.end_ms)}",
                f"title={_escape_ffmetadata(ch.title)}",
                "",
            ]
        )
    path.write_text("\n".join(lines), encoding="utf-8")


def export_audiobook(
    doc: ParsedDocument,
    engine: TTSEngine,
    config: AppConfig,
    output_path: Path,
    chapter_indices: list[int] | None = None,
    export_format: str | None = None,
    bitrate: str | None = None,
    progress_cb: Callable[[int, int, str], None] | None = None,
    cancel_event: threading.Event | None = None,
) -> Path:
    """Synthesize selected chapters into a single .wav, .mp3, or chapter-marked .m4b."""
    fmt = (export_format or config.export_format or "mp3").lower()
    br = bitrate or config.export_bitrate or "128k"
    target_sr = 22050

    selected = [
        ch for ch in doc.chapters if chapter_indices is None or ch.index in chapter_indices
    ]
    if not selected:
        raise ValueError("No chapters selected for export.")

    total_sentences = sum(len(ch.sentences) for ch in selected)
    done_sentences = 0

    audio_chunks: list[np.ndarray] = []
    markers: list[ChapterMarker] = []
    cursor_samples = 0

    sent_silence = np.zeros(int(target_sr * (config.sentence_pause_ms / 1000.0)), dtype=np.float32)
    para_silence = np.zeros(int(target_sr * (config.paragraph_pause_ms / 1000.0)), dtype=np.float32)
    chap_silence = np.zeros(int(target_sr * 1.1), dtype=np.float32)

    for ch in selected:
        ch_start_ms = int((cursor_samples / target_sr) * 1000)
        for item in ch.sentences:
            if cancel_event and cancel_event.is_set():
                raise InterruptedError("Export cancelled by user.")
            spoken = apply_pronunciation_rules(item.text, config.pronunciation_rules)
            samples, sr = engine.synthesize(
                spoken,
                voice_id=config.voice_id,
                speed=config.speech_rate,
                preferred_lang=config.ui_language,
            )
            samples = _resample_if_needed(samples, sr, target_sr)
            audio_chunks.append(samples)
            cursor_samples += len(samples)

            pause = para_silence if item.paragraph_end else sent_silence
            if pause.size > 0:
                audio_chunks.append(pause)
                cursor_samples += len(pause)

            done_sentences += 1
            if progress_cb:
                progress_cb(done_sentences, total_sentences, ch.title)

        audio_chunks.append(chap_silence)
        cursor_samples += len(chap_silence)
        ch_end_ms = int((cursor_samples / target_sr) * 1000)
        markers.append(ChapterMarker(title=ch.title, start_ms=ch_start_ms, end_ms=ch_end_ms))

    merged = np.concatenate(audio_chunks) if audio_chunks else np.zeros(target_sr, dtype=np.float32)
    pcm16 = (np.clip(merged, -1.0, 1.0) * 32767.0).astype(np.int16)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "wav":
        wavfile.write(str(output_path), target_sr, pcm16)
        return output_path

    ffmpeg = detect_ffmpeg()
    if not ffmpeg:
        # Graceful fallback to WAV if ffmpeg is missing
        wav_fallback = output_path.with_suffix(".wav")
        wavfile.write(str(wav_fallback), target_sr, pcm16)
        return wav_fallback

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_wav = Path(tmpdir) / "master.wav"
        tmp_meta = Path(tmpdir) / "chapters.txt"
        wavfile.write(str(tmp_wav), target_sr, pcm16)
        _write_ffmetadata(tmp_meta, doc.title, doc.author, markers)

        if fmt == "m4b":
            cmd = [
                ffmpeg,
                "-y",
                "-i",
                str(tmp_wav),
                "-i",
                str(tmp_meta),
                "-map_metadata",
                "1",
                "-c:a",
                "aac",
                "-b:a",
                br,
                "-movflags",
                "+faststart",
                "-f",
                "ipod",
                str(output_path),
            ]
        else:
            cmd = [
                ffmpeg,
                "-y",
                "-i",
                str(tmp_wav),
                "-i",
                str(tmp_meta),
                "-map_metadata",
                "1",
                "-c:a",
                "libmp3lame",
                "-b:a",
                br,
                str(output_path),
            ]
        subprocess.run(cmd, check=True, capture_output=True, timeout=600)

    return output_path
