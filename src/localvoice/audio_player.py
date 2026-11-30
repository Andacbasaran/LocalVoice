"""Threaded real-time audio player with look-ahead prefetching and live FFT telemetry."""

from __future__ import annotations

import threading
import time
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Callable

import numpy as np

from localvoice.config import AppConfig
from localvoice.document_parser import ParsedDocument
from localvoice.text_processor import apply_pronunciation_rules
from localvoice.tts_engine import TTSEngine


class PlaybackController:
    """Streams synthesized sentences through sounddevice with zero-gap prefetch."""

    def __init__(
        self,
        engine: TTSEngine,
        config: AppConfig,
        on_sentence_changed: Callable[[int], None] | None = None,
        on_state_changed: Callable[[str], None] | None = None,
        on_level_update: Callable[[float, np.ndarray], None] | None = None,
        on_error: Callable[[str], None] | None = None,
    ) -> None:
        self.engine = engine
        self.config = config
        self.on_sentence_changed = on_sentence_changed
        self.on_state_changed = on_state_changed
        self.on_level_update = on_level_update
        self.on_error = on_error

        self._doc: ParsedDocument | None = None
        self._current_index: int = 0
        self._state: str = "stopped"  # stopped | playing | paused
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        self._pause_event.set()  # set = not paused
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()

    @property
    def state(self) -> str:
        return self._state

    @property
    def current_index(self) -> int:
        return self._current_index

    def set_document(self, doc: ParsedDocument, start_index: int = 0) -> None:
        self.stop()
        self._doc = doc
        total = doc.sentence_count
        self._current_index = max(0, min(start_index, max(0, total - 1)))

    def play(self, start_index: int | None = None) -> None:
        if self._doc is None or self._doc.sentence_count == 0:
            return
        if self._state == "paused" and start_index is None:
            self._pause_event.set()
            self._set_state("playing")
            return

        if start_index is not None:
            self.stop()
            self._current_index = max(0, min(start_index, self._doc.sentence_count - 1))
        elif self._state == "playing":
            return

        self._stop_event.clear()
        self._pause_event.set()
        self._set_state("playing")
        self._thread = threading.Thread(target=self._run_loop, name="LocalVoicePlayer", daemon=True)
        self._thread.start()

    def pause(self) -> None:
        if self._state == "playing":
            self._pause_event.clear()
            self._set_state("paused")

    def toggle_play_pause(self) -> None:
        if self._state == "playing":
            self.pause()
        else:
            self.play()

    def stop(self) -> None:
        self._stop_event.set()
        self._pause_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.5)
        self._thread = None
        self._set_state("stopped")
        self._emit_silence()

    def jump_to(self, index: int) -> None:
        if not self._doc or self._doc.sentence_count == 0:
            return
        clamped = max(0, min(index, self._doc.sentence_count - 1))
        was_playing = self._state == "playing"
        self.stop()
        self._current_index = clamped
        if self.on_sentence_changed:
            self.on_sentence_changed(clamped)
        if was_playing:
            self.play(clamped)

    def next_sentence(self) -> None:
        self.jump_to(self._current_index + 1)

    def prev_sentence(self) -> None:
        self.jump_to(self._current_index - 1)

    def _set_state(self, new_state: str) -> None:
        with self._lock:
            self._state = new_state
        if self.on_state_changed:
            self.on_state_changed(new_state)

    def _emit_silence(self) -> None:
        if self.on_level_update:
            self.on_level_update(0.0, np.zeros(32, dtype=np.float32))

    def _synth_for_index(self, idx: int) -> tuple[np.ndarray, int]:
        assert self._doc is not None
        item = self._doc.all_sentences[idx]
        spoken = apply_pronunciation_rules(item.text, self.config.pronunciation_rules)
        return self.engine.synthesize(
            spoken,
            voice_id=self.config.voice_id,
            speed=self.config.speech_rate,
            preferred_lang=self.config.ui_language,
        )

    def _run_loop(self) -> None:
        assert self._doc is not None
        sentences = self._doc.all_sentences
        total = len(sentences)
        if total == 0:
            self._set_state("stopped")
            return

        with ThreadPoolExecutor(max_workers=1) as pool:
            idx = self._current_index
            next_future: Future[tuple[np.ndarray, int]] | None = pool.submit(self._synth_for_index, idx)

            while idx < total and not self._stop_event.is_set():
                self._current_index = idx
                if self.on_sentence_changed:
                    self.on_sentence_changed(idx)

                try:
                    samples, sr = next_future.result() if next_future else self._synth_for_index(idx)
                except Exception as exc:
                    if self.on_error:
                        self.on_error(str(exc))
                    break

                # Prefetch next sentence while playing current
                if idx + 1 < total and not self._stop_event.is_set():
                    next_future = pool.submit(self._synth_for_index, idx + 1)
                else:
                    next_future = None

                self._play_pcm(samples, sr)
                if self._stop_event.is_set():
                    break

                pause_ms = (
                    self.config.paragraph_pause_ms
                    if sentences[idx].paragraph_end
                    else self.config.sentence_pause_ms
                )
                self._sleep_interruptible(pause_ms / 1000.0)
                idx += 1

        self._emit_silence()
        if not self._stop_event.is_set():
            self._set_state("stopped")

    def _sleep_interruptible(self, seconds: float) -> None:
        deadline = time.monotonic() + max(0.0, seconds)
        while time.monotonic() < deadline and not self._stop_event.is_set():
            self._pause_event.wait(timeout=0.05)
            time.sleep(0.02)

    def _play_pcm(self, samples: np.ndarray, sr: int) -> None:
        import sounddevice as sd

        if samples.size == 0:
            return
        block_size = max(512, int(sr * 0.04))  # ~40 ms chunks
        pos = 0
        total = len(samples)

        try:
            with sd.OutputStream(
                samplerate=sr,
                channels=1,
                dtype="float32",
                device=self.config.output_device,
                blocksize=block_size,
            ) as stream:
                while pos < total and not self._stop_event.is_set():
                    if not self._pause_event.is_set():
                        self._emit_silence()
                        self._pause_event.wait(timeout=0.05)
                        continue
                    end = min(total, pos + block_size)
                    chunk = samples[pos:end]
                    if len(chunk) < block_size:
                        padded = np.zeros(block_size, dtype=np.float32)
                        padded[: len(chunk)] = chunk
                        stream.write(padded)
                    else:
                        stream.write(chunk)
                    self._compute_and_emit_levels(chunk)
                    pos = end
        except Exception as exc:
            if self.on_error:
                self.on_error(f"Audio output error: {exc}")

    def _compute_and_emit_levels(self, chunk: np.ndarray) -> None:
        if not self.on_level_update or chunk.size == 0:
            return
        rms = float(np.sqrt(np.mean(chunk * chunk)))
        window = np.hanning(len(chunk))
        mag = np.abs(np.fft.rfft(chunk * window))
        if mag.size >= 32:
            bands = np.array_split(mag[: min(mag.size, 256)], 32)
            spectrum = np.array([float(np.mean(b)) for b in bands], dtype=np.float32)
            peak = float(np.max(spectrum))
            if peak > 1e-6:
                spectrum = np.clip(spectrum / (peak * 1.15), 0.0, 1.0)
        else:
            spectrum = np.zeros(32, dtype=np.float32)
        self.on_level_update(min(1.0, rms * 4.0), spectrum)
