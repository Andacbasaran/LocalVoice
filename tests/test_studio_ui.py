"""Offscreen PyQt6 Studio 2.0 UI smoke and interaction tests."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication  # noqa: E402

from localvoice.config import AppConfig  # noqa: E402
from localvoice.library_store import LibraryStore  # noqa: E402
from localvoice.tts_engine import TTSEngine  # noqa: E402
from localvoice.ui.studio_window import StudioWindow  # noqa: E402


@pytest.fixture(scope="module")
def qt_app():
    app = QApplication.instance() or QApplication([])
    return app


def test_studio_window_offscreen_smoke(qt_app, tmp_path: Path, monkeypatch):
    monkeypatch.setenv("LOCALVOICE_DATA_DIR", str(tmp_path))
    cfg = AppConfig(ui_language="en", air_gapped=True)
    cfg.save(tmp_path / "config.json")
    store = LibraryStore(db_path=tmp_path / "library.db")
    engine = TTSEngine(models_dir=tmp_path / "models")

    win = StudioWindow(load_demo=True, config=cfg, engine=engine, library=store)
    try:
        assert win.active_doc is not None
        assert win.sentence_list.count() > 0

        # Switch across all 5 Studio pages cleanly
        for idx in range(5):
            win._switch_page(idx)
            assert win.pages.currentIndex() == idx

        # Sleep timer selection activates countdown
        win.cmb_sleep.setCurrentIndex(1)
        assert win._sleep_remaining_sec == 15 * 60
        win.cmb_sleep.setCurrentIndex(0)
        assert win._sleep_remaining_sec == 0
    finally:
        win.close()
