"""LocalVoice Studio 2.0 Main Window (PyQt6)."""

from __future__ import annotations

import datetime
import json
import tempfile
import threading
from pathlib import Path

import numpy as np
from PyQt6.QtCore import Qt, QThread, QTimer, pyqtSignal
from PyQt6.QtGui import QAction, QDragEnterEvent, QDropEvent, QFont, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSlider,
    QSpinBox,
    QSplitter,
    QStackedWidget,
    QSystemTrayIcon,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from localvoice import __app_name__, __version__
from localvoice.audio_player import PlaybackController
from localvoice.audiobook_exporter import export_audiobook
from localvoice.autostart import is_autostart_enabled, set_autostart
from localvoice.config import AppConfig, get_exports_dir
from localvoice.document_parser import (
    ParsedDocument,
    get_demo_document,
    parse_file,
    parse_plain_text,
)
from localvoice.hardware import get_hardware_info, list_output_devices
from localvoice.i18n import t
from localvoice.library_store import LibraryStore
from localvoice.text_processor import estimate_duration_seconds, format_duration
from localvoice.tts_engine import TTSEngine
from localvoice.ui.styles import build_studio_stylesheet
from localvoice.ui.widgets import SpectrumWidget, build_app_icon
from localvoice.updater import (
    UpdateCheckerThread,
    UpdateDownloadThread,
    UpdateInfo,
    apply_downloaded_update,
)
from localvoice.voice_catalog import VoiceProfile, download_voice_model, list_all_voices


class ExportWorker(QThread):
    progress = pyqtSignal(int, int, str)
    finished_ok = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(
        self,
        doc: ParsedDocument,
        engine: TTSEngine,
        config: AppConfig,
        out_path: Path,
        chapter_indices: list[int],
        fmt: str,
        bitrate: str,
    ) -> None:
        super().__init__()
        self.doc = doc
        self.engine = engine
        self.config = config
        self.out_path = out_path
        self.chapter_indices = chapter_indices
        self.fmt = fmt
        self.bitrate = bitrate
        self.cancel_event = threading.Event()

    def run(self) -> None:
        try:
            result = export_audiobook(
                self.doc,
                self.engine,
                self.config,
                self.out_path,
                chapter_indices=self.chapter_indices,
                export_format=self.fmt,
                bitrate=self.bitrate,
                progress_cb=lambda cur, tot, title: self.progress.emit(cur, tot, title),
                cancel_event=self.cancel_event,
            )
            self.finished_ok.emit(str(result))
        except Exception as exc:
            self.failed.emit(str(exc))


class DownloadVoiceWorker(QThread):
    progress = pyqtSignal(int)
    finished_ok = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, profile: VoiceProfile, air_gapped: bool) -> None:
        super().__init__()
        self.profile = profile
        self.air_gapped = air_gapped

    def run(self) -> None:
        try:
            download_voice_model(
                self.profile,
                air_gapped=self.air_gapped,
                progress_cb=lambda frac: self.progress.emit(int(frac * 100)),
            )
            self.finished_ok.emit(self.profile.name)
        except Exception as exc:
            self.failed.emit(str(exc))


class StudioWindow(QMainWindow):
    """5-Page Studio 2.0 Desktop Application for LocalVoice."""

    sig_sentence_changed = pyqtSignal(int)
    sig_state_changed = pyqtSignal(str)
    sig_level_update = pyqtSignal(float, object)
    sig_player_error = pyqtSignal(str)

    def __init__(
        self,
        load_demo: bool = False,
        config: AppConfig | None = None,
        engine: TTSEngine | None = None,
        library: LibraryStore | None = None,
    ) -> None:
        super().__init__()
        self.config = config or AppConfig.load()
        self.engine = engine or TTSEngine()
        self.library = library or LibraryStore()
        self.active_doc: ParsedDocument | None = None
        self.active_doc_id: int | None = None
        self.export_worker: ExportWorker | None = None
        self.download_worker: DownloadVoiceWorker | None = None
        self.update_checker: UpdateCheckerThread | None = None
        self.update_downloader: UpdateDownloadThread | None = None
        self._latest_update_info: UpdateInfo | None = None
        self._sleep_remaining_sec: int = 0
        self._sleep_timer = QTimer(self)
        self._sleep_timer.setInterval(1000)
        self._sleep_timer.timeout.connect(self._on_sleep_tick)
        self._export_dir = get_exports_dir()

        self.player = PlaybackController(
            engine=self.engine,
            config=self.config,
            on_sentence_changed=lambda idx: self.sig_sentence_changed.emit(idx),
            on_state_changed=lambda st: self.sig_state_changed.emit(st),
            on_level_update=lambda rms, spec: self.sig_level_update.emit(rms, spec),
            on_error=lambda err: self.sig_player_error.emit(err),
        )

        self.sig_sentence_changed.connect(self._on_sentence_changed)
        self.sig_state_changed.connect(self._on_state_changed)
        self.sig_level_update.connect(self._on_level_update)
        self.sig_player_error.connect(self._on_player_error)

        self.setWindowTitle(f"{__app_name__} v{__version__} — Studio 2.0")
        self.setWindowIcon(build_app_icon(64))
        self.resize(1160, 760)
        self.setMinimumSize(940, 620)
        self.setAcceptDrops(True)
        self.setStyleSheet(build_studio_stylesheet())

        self._build_ui()
        self._build_tray()
        self._bind_shortcuts()
        self._refresh_voices()
        self._refresh_library()
        self._refresh_pronunciation_table()
        self._refresh_hardware_info()

        if load_demo:
            self.load_document(get_demo_document(self.config.ui_language), save_to_library=True)

    def _tr(self, key: str, **kwargs: object) -> str:
        return t(key, self.config.ui_language, **kwargs)

    # ------------------------------------------------------------------ UI Build
    def _build_ui(self) -> None:
        central = QWidget(self)
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Left Sidebar Rail
        sidebar = QFrame()
        sidebar.setObjectName("sidebarRail")
        sidebar.setFixedWidth(220)
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(14, 18, 14, 16)
        sb_layout.setSpacing(8)

        brand = QLabel(f"🎙️ {__app_name__}")
        brand.setStyleSheet("font-size: 13pt; font-weight: 800; color: #FAFAFA;")
        sb_layout.addWidget(brand)

        self.lbl_subtitle = QLabel(self._tr("app_subtitle"))
        self.lbl_subtitle.setObjectName("MutedLabel")
        self.lbl_subtitle.setWordWrap(True)
        sb_layout.addWidget(self.lbl_subtitle)
        sb_layout.addSpacing(10)

        self.nav_buttons: list[QPushButton] = []
        nav_items = [
            ("📖  " + self._tr("nav_reader"), 0),
            ("🎧  " + self._tr("nav_audiobook"), 1),
            ("📚  " + self._tr("nav_library"), 2),
            ("🗣️  " + self._tr("nav_voices"), 3),
            ("⚙️  " + self._tr("nav_settings"), 4),
        ]
        for label, idx in nav_items:
            btn = QPushButton(label)
            btn.setObjectName("NavButton")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, i=idx: self._switch_page(i))
            sb_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        sb_layout.addStretch(1)

        # Status card in sidebar
        status_card = QFrame()
        status_card.setObjectName("sidebarStatusCard")
        sc_layout = QVBoxLayout(status_card)
        sc_layout.setContentsMargins(10, 10, 10, 10)
        sc_layout.setSpacing(6)

        self.badge_offline = QLabel(self._tr("badge_offline"))
        self.badge_offline.setObjectName("BadgeOk")
        self.badge_offline.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sc_layout.addWidget(self.badge_offline)

        self.badge_state = QLabel(self._tr("badge_ready"))
        self.badge_state.setObjectName("BadgeAmber")
        self.badge_state.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sc_layout.addWidget(self.badge_state)

        self.badge_airgap = QLabel(self._tr("badge_airgap"))
        self.badge_airgap.setObjectName("BadgeMuted")
        self.badge_airgap.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.badge_airgap.setVisible(self.config.air_gapped)
        sc_layout.addWidget(self.badge_airgap)

        sb_layout.addWidget(status_card)
        root.addWidget(sidebar)

        # Main Stacked Pages
        self.pages = QStackedWidget()
        self.pages.addWidget(self._build_reader_page())
        self.pages.addWidget(self._build_audiobook_page())
        self.pages.addWidget(self._build_library_page())
        self.pages.addWidget(self._build_voices_page())
        self.pages.addWidget(self._build_settings_page())
        root.addWidget(self.pages, 1)

        self._switch_page(0)

    def _switch_page(self, index: int) -> None:
        self.pages.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", i == index)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        if index == 2:
            self._refresh_library()
        elif index == 1:
            self._refresh_export_chapters()

    # ------------------------------------------------------------------ Page 1: Reader
    def _build_reader_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        # Top Action Bar
        top = QHBoxLayout()
        top.setSpacing(8)
        self.btn_open = QPushButton("📂  " + self._tr("btn_open_file"))
        self.btn_open.clicked.connect(self._open_file_dialog)
        top.addWidget(self.btn_open)

        self.btn_clip = QPushButton("📋  " + self._tr("btn_paste_clipboard"))
        self.btn_clip.clicked.connect(self.read_from_clipboard)
        top.addWidget(self.btn_clip)

        self.btn_demo = QPushButton("✨  " + self._tr("btn_demo"))
        self.btn_demo.clicked.connect(
            lambda: self.load_document(get_demo_document(self.config.ui_language), save_to_library=True)
        )
        top.addWidget(self.btn_demo)

        top.addStretch(1)
        self.lbl_doc_meta = QLabel(self._tr("lbl_no_doc"))
        self.lbl_doc_meta.setObjectName("MutedLabel")
        top.addWidget(self.lbl_doc_meta)
        layout.addLayout(top)

        # Center Split: Chapters + Sentence Stream
        splitter = QSplitter(Qt.Orientation.Horizontal)

        left_panel = QFrame()
        left_panel.setObjectName("studioPanel")
        lp = QVBoxLayout(left_panel)
        lp.setContentsMargins(10, 10, 10, 10)
        lp.setSpacing(6)
        lbl_ch = QLabel(self._tr("lbl_chapters").upper())
        lbl_ch.setObjectName("SectionTitle")
        lp.addWidget(lbl_ch)

        self.chapter_list = QListWidget()
        self.chapter_list.itemClicked.connect(self._on_chapter_clicked)
        lp.addWidget(self.chapter_list, 1)

        # Quick paste box
        self.quick_paste = QPlainTextEdit()
        self.quick_paste.setPlaceholderText(self._tr("lbl_paste_placeholder"))
        self.quick_paste.setMaximumHeight(95)
        lp.addWidget(self.quick_paste)

        btn_load_paste = QPushButton("▶  " + self._tr("btn_play"))
        btn_load_paste.clicked.connect(self._speak_quick_paste)
        lp.addWidget(btn_load_paste)

        splitter.addWidget(left_panel)

        right_panel = QFrame()
        right_panel.setObjectName("studioPanel")
        rp = QVBoxLayout(right_panel)
        rp.setContentsMargins(12, 10, 12, 10)
        rp.setSpacing(6)

        header_row = QHBoxLayout()
        self.lbl_active_title = QLabel(self._tr("nav_reader"))
        self.lbl_active_title.setObjectName("PageTitle")
        header_row.addWidget(self.lbl_active_title)
        header_row.addStretch(1)
        self.lbl_stats = QLabel("")
        self.lbl_stats.setObjectName("MutedLabel")
        header_row.addWidget(self.lbl_stats)
        rp.addLayout(header_row)

        self.sentence_list = QListWidget()
        self.sentence_list.setWordWrap(True)
        self.sentence_list.setSpacing(2)
        self.sentence_list.itemClicked.connect(self._on_sentence_clicked)
        self._apply_reader_font()
        rp.addWidget(self.sentence_list, 1)

        splitter.addWidget(right_panel)
        splitter.setSizes([270, 650])
        layout.addWidget(splitter, 1)

        # Bottom Transport Bar
        bar = QFrame()
        bar.setObjectName("transportBar")
        bl = QVBoxLayout(bar)
        bl.setContentsMargins(14, 10, 14, 10)
        bl.setSpacing(8)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        bl.addWidget(self.progress_bar)

        ctrl = QHBoxLayout()
        ctrl.setSpacing(8)

        self.btn_prev = QPushButton("⏮")
        self.btn_prev.setToolTip(self._tr("btn_prev"))
        self.btn_prev.setFixedWidth(40)
        self.btn_prev.clicked.connect(self.player.prev_sentence)
        ctrl.addWidget(self.btn_prev)

        self.btn_play = QPushButton("▶  " + self._tr("btn_play"))
        self.btn_play.setObjectName("PrimaryCTA")
        self.btn_play.setMinimumWidth(110)
        self.btn_play.clicked.connect(self.player.toggle_play_pause)
        ctrl.addWidget(self.btn_play)

        self.btn_stop = QPushButton("⏹")
        self.btn_stop.setToolTip(self._tr("btn_stop"))
        self.btn_stop.setFixedWidth(40)
        self.btn_stop.clicked.connect(self.player.stop)
        ctrl.addWidget(self.btn_stop)

        self.btn_next = QPushButton("⏭")
        self.btn_next.setToolTip(self._tr("btn_next"))
        self.btn_next.setFixedWidth(40)
        self.btn_next.clicked.connect(self.player.next_sentence)
        ctrl.addWidget(self.btn_next)

        self.spectrum = SpectrumWidget()
        ctrl.addWidget(self.spectrum, 1)

        self.voice_combo = QComboBox()
        self.voice_combo.setMinimumWidth(200)
        self.voice_combo.currentIndexChanged.connect(self._on_voice_changed)
        ctrl.addWidget(self.voice_combo)

        self.lbl_speed_val = QLabel(f"{self.config.speech_rate:.2f}×")
        self.lbl_speed_val.setFixedWidth(42)
        self.lbl_speed_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ctrl.addWidget(self.lbl_speed_val)

        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(50, 250)
        self.speed_slider.setValue(int(round(self.config.speech_rate * 100)))
        self.speed_slider.setFixedWidth(105)
        self.speed_slider.valueChanged.connect(self._on_speed_changed)
        ctrl.addWidget(self.speed_slider)

        self.cmb_sleep = QComboBox()
        self.cmb_sleep.setToolTip(self._tr("lbl_sleep_timer"))
        self.cmb_sleep.setFixedWidth(88)
        self.cmb_sleep.addItem("🌙 " + self._tr("sleep_off"), 0)
        for mins in (15, 30, 45, 60):
            self.cmb_sleep.addItem(f"🌙 {mins}m", mins)
        self.cmb_sleep.currentIndexChanged.connect(self._on_sleep_timer_changed)
        ctrl.addWidget(self.cmb_sleep)

        bl.addLayout(ctrl)
        layout.addWidget(bar)
        return page

    # ------------------------------------------------------------------ Page 2: Audiobook Export
    def _build_audiobook_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        title = QLabel("🎧  " + self._tr("nav_audiobook"))
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        hint = QLabel(self._tr("export_hint"))
        hint.setObjectName("MutedLabel")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        panel = QFrame()
        panel.setObjectName("studioPanel")
        pl = QVBoxLayout(panel)
        pl.setContentsMargins(14, 14, 14, 14)
        pl.setSpacing(10)

        self.export_chapter_list = QListWidget()
        pl.addWidget(self.export_chapter_list, 1)

        opts = QHBoxLayout()
        opts.setSpacing(10)
        opts.addWidget(QLabel(self._tr("lbl_format") + ":"))
        self.cmb_export_fmt = QComboBox()
        self.cmb_export_fmt.addItem("M4B (Chapter-Marked Audiobook)", "m4b")
        self.cmb_export_fmt.addItem("MP3 (Universal Podcast / Audio)", "mp3")
        self.cmb_export_fmt.addItem("WAV (Lossless PCM · No FFmpeg)", "wav")
        idx = self.cmb_export_fmt.findData(self.config.export_format)
        if idx >= 0:
            self.cmb_export_fmt.setCurrentIndex(idx)
        opts.addWidget(self.cmb_export_fmt)

        opts.addWidget(QLabel(self._tr("lbl_bitrate") + ":"))
        self.cmb_export_br = QComboBox()
        for br in ("64k", "128k", "192k"):
            self.cmb_export_br.addItem(br, br)
        self.cmb_export_br.setCurrentText(self.config.export_bitrate)
        opts.addWidget(self.cmb_export_br)

        opts.addStretch(1)
        self.btn_export_start = QPushButton("🚀  " + self._tr("btn_export"))
        self.btn_export_start.setObjectName("PrimaryCTA")
        self.btn_export_start.clicked.connect(self._start_export)
        opts.addWidget(self.btn_export_start)

        self.btn_export_cancel = QPushButton(self._tr("btn_cancel"))
        self.btn_export_cancel.setEnabled(False)
        self.btn_export_cancel.clicked.connect(self._cancel_export)
        opts.addWidget(self.btn_export_cancel)
        pl.addLayout(opts)

        self.export_progress = QProgressBar()
        self.export_progress.setRange(0, 100)
        self.export_progress.setValue(0)
        pl.addWidget(self.export_progress)

        self.lbl_export_status = QLabel(f"{self._tr('lbl_export_dir')}: {self._export_dir}")
        self.lbl_export_status.setObjectName("MutedLabel")
        pl.addWidget(self.lbl_export_status)

        layout.addWidget(panel, 1)
        return page

    # ------------------------------------------------------------------ Page 3: Library
    def _build_library_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        top = QHBoxLayout()
        title = QLabel("📚  " + self._tr("nav_library"))
        title.setObjectName("PageTitle")
        top.addWidget(title)
        top.addStretch(1)

        self.txt_library_search = QLineEdit()
        self.txt_library_search.setPlaceholderText(self._tr("lbl_search_library"))
        self.txt_library_search.setMinimumWidth(320)
        self.txt_library_search.textChanged.connect(lambda: self._refresh_library())
        top.addWidget(self.txt_library_search)

        btn_export_lib = QPushButton("📦  " + self._tr("btn_export_library"))
        btn_export_lib.clicked.connect(self._export_library_json)
        top.addWidget(btn_export_lib)

        btn_del = QPushButton("🗑️  " + self._tr("btn_delete"))
        btn_del.clicked.connect(self._delete_selected_library_entry)
        top.addWidget(btn_del)
        layout.addLayout(top)

        self.library_table = QTableWidget(0, 5)
        self.library_table.setHorizontalHeaderLabels(
            [
                self._tr("col_title"),
                self._tr("col_type"),
                self._tr("col_progress"),
                self._tr("col_words"),
                self._tr("col_updated"),
            ]
        )
        self.library_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.library_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.library_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.library_table.cellDoubleClicked.connect(self._open_library_row)
        layout.addWidget(self.library_table, 1)
        return page

    # ------------------------------------------------------------------ Page 4: Voices & Dict
    def _build_voices_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        # Voice catalog panel
        v_panel = QFrame()
        v_panel.setObjectName("studioPanel")
        vl = QVBoxLayout(v_panel)
        vl.setContentsMargins(14, 12, 14, 12)
        vl.setSpacing(8)

        vh = QHBoxLayout()
        lbl_v = QLabel("🗣️  " + self._tr("lbl_voice_catalog"))
        lbl_v.setObjectName("PageTitle")
        vh.addWidget(lbl_v)
        vh.addStretch(1)
        btn_ref = QPushButton(self._tr("btn_refresh"))
        btn_ref.clicked.connect(self._refresh_voices)
        vh.addWidget(btn_ref)
        vl.addLayout(vh)

        self.voice_table = QTableWidget(0, 5)
        self.voice_table.setHorizontalHeaderLabels(["Ses / Voice", "Dil", "Motor", "Boyut", "Durum"])
        self.voice_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.voice_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.voice_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        vl.addWidget(self.voice_table, 1)

        dl_row = QHBoxLayout()
        self.btn_dl_voice = QPushButton("⬇️  " + self._tr("btn_download_voice"))
        self.btn_dl_voice.setObjectName("PrimaryCTA")
        self.btn_dl_voice.clicked.connect(self._download_selected_voice)
        dl_row.addWidget(self.btn_dl_voice)

        self.dl_progress = QProgressBar()
        self.dl_progress.setRange(0, 100)
        self.dl_progress.setValue(0)
        dl_row.addWidget(self.dl_progress, 1)
        vl.addLayout(dl_row)
        layout.addWidget(v_panel, 3)

        # Pronunciation Dictionary panel
        p_panel = QFrame()
        p_panel.setObjectName("studioPanel")
        pl = QVBoxLayout(p_panel)
        pl.setContentsMargins(14, 12, 14, 12)
        pl.setSpacing(8)

        lbl_p = QLabel("🔤  " + self._tr("lbl_pronunciation_title"))
        lbl_p.setStyleSheet("font-size: 10.5pt; font-weight: 700;")
        pl.addWidget(lbl_p)

        add_row = QHBoxLayout()
        self.txt_pron_from = QLineEdit()
        self.txt_pron_from.setPlaceholderText(self._tr("lbl_pron_from"))
        add_row.addWidget(self.txt_pron_from)
        self.txt_pron_to = QLineEdit()
        self.txt_pron_to.setPlaceholderText(self._tr("lbl_pron_to"))
        add_row.addWidget(self.txt_pron_to)
        btn_add = QPushButton("+ " + self._tr("btn_add_rule"))
        btn_add.clicked.connect(self._add_pronunciation_rule)
        add_row.addWidget(btn_add)
        btn_rem = QPushButton(self._tr("btn_delete"))
        btn_rem.clicked.connect(self._remove_pronunciation_rule)
        add_row.addWidget(btn_rem)
        pl.addLayout(add_row)

        self.pron_table = QTableWidget(0, 2)
        self.pron_table.setHorizontalHeaderLabels(["Kaynak / Source", "Okunuş / Spoken"])
        self.pron_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.pron_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.pron_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        pl.addWidget(self.pron_table, 1)

        layout.addWidget(p_panel, 2)
        return page

    # ------------------------------------------------------------------ Page 5: Settings
    def _build_settings_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        title = QLabel("⚙️  " + self._tr("nav_settings"))
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        panel = QFrame()
        panel.setObjectName("studioPanel")
        pl = QVBoxLayout(panel)
        pl.setContentsMargins(16, 16, 16, 16)
        pl.setSpacing(12)

        # Language
        row_lang = QHBoxLayout()
        row_lang.addWidget(QLabel(self._tr("lbl_language")))
        row_lang.addStretch(1)
        self.cmb_lang = QComboBox()
        self.cmb_lang.addItem("Türkçe (TR)", "tr")
        self.cmb_lang.addItem("English (EN)", "en")
        self.cmb_lang.setCurrentIndex(0 if self.config.ui_language == "tr" else 1)
        row_lang.addWidget(self.cmb_lang)
        pl.addLayout(row_lang)

        # Audio output device
        row_dev = QHBoxLayout()
        row_dev.addWidget(QLabel(self._tr("lbl_output_device")))
        row_dev.addStretch(1)
        self.cmb_device = QComboBox()
        self.cmb_device.setMinimumWidth(280)
        for dev_idx, dev_name in list_output_devices():
            self.cmb_device.addItem(dev_name, dev_idx)
        cur_dev = self.cmb_device.findData(self.config.output_device)
        if cur_dev >= 0:
            self.cmb_device.setCurrentIndex(cur_dev)
        row_dev.addWidget(self.cmb_device)
        pl.addLayout(row_dev)

        # Pauses & font size
        row_p1 = QHBoxLayout()
        row_p1.addWidget(QLabel(self._tr("lbl_sentence_pause")))
        row_p1.addStretch(1)
        self.spn_sent_pause = QSpinBox()
        self.spn_sent_pause.setRange(0, 2000)
        self.spn_sent_pause.setSingleStep(50)
        self.spn_sent_pause.setValue(self.config.sentence_pause_ms)
        row_p1.addWidget(self.spn_sent_pause)
        pl.addLayout(row_p1)

        row_p2 = QHBoxLayout()
        row_p2.addWidget(QLabel(self._tr("lbl_paragraph_pause")))
        row_p2.addStretch(1)
        self.spn_para_pause = QSpinBox()
        self.spn_para_pause.setRange(0, 3000)
        self.spn_para_pause.setSingleStep(50)
        self.spn_para_pause.setValue(self.config.paragraph_pause_ms)
        row_p2.addWidget(self.spn_para_pause)
        pl.addLayout(row_p2)

        row_font = QHBoxLayout()
        row_font.addWidget(QLabel(self._tr("lbl_reader_font")))
        row_font.addStretch(1)
        self.spn_font = QSpinBox()
        self.spn_font.setRange(9, 24)
        self.spn_font.setValue(self.config.reader_font_size)
        row_font.addWidget(self.spn_font)
        pl.addLayout(row_font)

        self.chk_airgap = QCheckBox(self._tr("lbl_airgap_desc"))
        self.chk_airgap.setChecked(self.config.air_gapped)
        pl.addWidget(self.chk_airgap)

        self.chk_tray = QCheckBox(self._tr("lbl_tray_desc"))
        self.chk_tray.setChecked(self.config.minimize_to_tray)
        pl.addWidget(self.chk_tray)

        self.chk_autostart = QCheckBox(self._tr("lbl_autostart_desc"))
        self.chk_autostart.setChecked(self.config.launch_at_login or is_autostart_enabled())
        pl.addWidget(self.chk_autostart)

        self.chk_autoscroll = QCheckBox(self._tr("lbl_autoscroll_desc"))
        self.chk_autoscroll.setChecked(self.config.auto_scroll_reader)
        pl.addWidget(self.chk_autoscroll)

        btn_save = QPushButton("💾  " + self._tr("btn_save"))
        btn_save.setObjectName("PrimaryCTA")
        btn_save.setFixedWidth(160)
        btn_save.clicked.connect(self._save_settings)
        pl.addWidget(btn_save)

        layout.addWidget(panel)

        # Software Updates card (GitHub Releases + SHA-256)
        upd_panel = QFrame()
        upd_panel.setObjectName("studioPanel")
        ul = QVBoxLayout(upd_panel)
        ul.setContentsMargins(16, 14, 16, 14)
        ul.setSpacing(8)
        lbl_upd_title = QLabel("🔄  " + self._tr("lbl_updates_title"))
        lbl_upd_title.setStyleSheet("font-weight: 700;")
        ul.addWidget(lbl_upd_title)

        upd_row = QHBoxLayout()
        self.btn_check_updates = QPushButton("🔍  " + self._tr("btn_check_updates"))
        self.btn_check_updates.clicked.connect(self._check_for_updates)
        upd_row.addWidget(self.btn_check_updates)

        self.btn_install_update = QPushButton("⬇️  " + self._tr("btn_install_update"))
        self.btn_install_update.setObjectName("PrimaryCTA")
        self.btn_install_update.setVisible(False)
        self.btn_install_update.clicked.connect(self._download_and_install_update)
        upd_row.addWidget(self.btn_install_update)

        self.lbl_update_status = QLabel(f"v{__version__}")
        self.lbl_update_status.setObjectName("MutedLabel")
        upd_row.addWidget(self.lbl_update_status, 1)
        ul.addLayout(upd_row)

        self.update_progress = QProgressBar()
        self.update_progress.setRange(0, 100)
        self.update_progress.setValue(0)
        self.update_progress.setVisible(False)
        ul.addWidget(self.update_progress)
        layout.addWidget(upd_panel)

        # Hardware telemetry card
        hw_panel = QFrame()
        hw_panel.setObjectName("studioPanel")
        hl = QVBoxLayout(hw_panel)
        hl.setContentsMargins(16, 14, 16, 14)
        lbl_hw_title = QLabel("🖥️  " + self._tr("lbl_hardware"))
        lbl_hw_title.setStyleSheet("font-weight: 700;")
        hl.addWidget(lbl_hw_title)
        self.lbl_hw_info = QLabel("")
        self.lbl_hw_info.setObjectName("MutedLabel")
        self.lbl_hw_info.setWordWrap(True)
        hl.addWidget(self.lbl_hw_info)
        layout.addWidget(hw_panel)
        layout.addStretch(1)
        return page

    # ------------------------------------------------------------------ Tray & Shortcuts
    def _build_tray(self) -> None:
        if not QSystemTrayIcon.isSystemTrayAvailable():
            self.tray = None
            return
        self.tray = QSystemTrayIcon(build_app_icon(64), self)
        menu = QMenu()
        act_show = QAction(self._tr("tray_show"), self)
        act_show.triggered.connect(self._restore_window)
        menu.addAction(act_show)

        act_clip = QAction(self._tr("tray_read_clip"), self)
        act_clip.triggered.connect(self.read_from_clipboard)
        menu.addAction(act_clip)

        act_stop = QAction(self._tr("tray_stop"), self)
        act_stop.triggered.connect(self.player.stop)
        menu.addAction(act_stop)

        menu.addSeparator()
        act_quit = QAction(self._tr("tray_quit"), self)
        act_quit.triggered.connect(self._force_quit)
        menu.addAction(act_quit)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(
            lambda reason: self._restore_window()
            if reason == QSystemTrayIcon.ActivationReason.Trigger
            else None
        )
        self.tray.show()

    def _bind_shortcuts(self) -> None:
        QShortcut(QKeySequence("Space"), self).activated.connect(self.player.toggle_play_pause)
        QShortcut(QKeySequence("Ctrl+O"), self).activated.connect(self._open_file_dialog)
        QShortcut(QKeySequence("Ctrl+Shift+V"), self).activated.connect(self.read_from_clipboard)
        QShortcut(QKeySequence("Alt+Right"), self).activated.connect(self.player.next_sentence)
        QShortcut(QKeySequence("Alt+Left"), self).activated.connect(self.player.prev_sentence)

    def _restore_window(self) -> None:
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _force_quit(self) -> None:
        self.player.stop()
        if self.tray:
            self.tray.hide()
        QApplication.quit()

    def closeEvent(self, event) -> None:  # noqa: N802
        if self.config.minimize_to_tray and self.tray and self.tray.isVisible():
            self.hide()
            event.ignore()
            return
        self.player.stop()
        super().closeEvent(event)

    # ------------------------------------------------------------------ Drag & Drop
    def dragEnterEvent(self, event: QDragEnterEvent) -> None:  # noqa: N802
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent) -> None:  # noqa: N802
        urls = event.mimeData().urls()
        if urls:
            local_path = urls[0].toLocalFile()
            if local_path:
                self._open_path(Path(local_path))

    # ------------------------------------------------------------------ Actions
    def _open_file_dialog(self) -> None:
        path_str, _ = QFileDialog.getOpenFileName(
            self,
            self._tr("btn_open_file"),
            str(Path.home()),
            "Documents (*.pdf *.epub *.md *.markdown *.txt *.html *.htm);;All Files (*)",
        )
        if path_str:
            self._open_path(Path(path_str))

    def _open_path(self, path: Path) -> None:
        try:
            doc = parse_file(path)
            self.load_document(doc, save_to_library=True)
        except Exception as exc:
            QMessageBox.warning(self, __app_name__, str(exc))

    def read_from_clipboard(self) -> None:
        clip = QApplication.clipboard()
        text = clip.text().strip() if clip else ""
        if not text:
            QMessageBox.information(self, __app_name__, self._tr("msg_clipboard_empty"))
            return
        doc = parse_plain_text(text, title="Pano / Clipboard", source_type="paste")
        self.load_document(doc, save_to_library=True)
        self._switch_page(0)
        self.player.play(0)

    def _speak_quick_paste(self) -> None:
        text = self.quick_paste.toPlainText().strip()
        if not text:
            return
        doc = parse_plain_text(text, title="Hızlı Metin", source_type="paste")
        self.load_document(doc, save_to_library=True)
        self.player.play(0)

    def load_document(
        self,
        doc: ParsedDocument,
        start_sentence: int = 0,
        save_to_library: bool = False,
        doc_id: int | None = None,
    ) -> None:
        self.player.stop()
        self.active_doc = doc
        if save_to_library:
            self.active_doc_id = self.library.save_document(doc, current_sentence=start_sentence)
        else:
            self.active_doc_id = doc_id

        self.player.set_document(doc, start_index=start_sentence)
        self.lbl_active_title.setText(doc.title)
        est = format_duration(estimate_duration_seconds(doc.word_count, self.config.speech_rate))
        self.lbl_stats.setText(
            f"{len(doc.chapters)} {self._tr('lbl_chapters')} · "
            f"{doc.sentence_count} {self._tr('lbl_sentences')} · "
            f"{doc.word_count} {self._tr('lbl_words')} · ~{est}"
        )
        self.lbl_doc_meta.setText(
            self._tr("msg_loaded_doc", title=doc.title, chapters=len(doc.chapters), sentences=doc.sentence_count)
        )

        self.chapter_list.clear()
        for ch in doc.chapters:
            item = QListWidgetItem(f"{ch.index + 1}. {ch.title} ({len(ch.sentences)})")
            item.setData(Qt.ItemDataRole.UserRole, ch.sentences[0].global_index if ch.sentences else 0)
            self.chapter_list.addItem(item)

        self.sentence_list.clear()
        for sent in doc.all_sentences:
            s_item = QListWidgetItem(sent.text)
            s_item.setData(Qt.ItemDataRole.UserRole, sent.global_index)
            self.sentence_list.addItem(s_item)

        if 0 <= start_sentence < self.sentence_list.count():
            self.sentence_list.setCurrentRow(start_sentence)
            self._update_progress_bar(start_sentence)

        self._refresh_export_chapters()

    def _on_chapter_clicked(self, item: QListWidgetItem) -> None:
        idx = int(item.data(Qt.ItemDataRole.UserRole) or 0)
        self.player.jump_to(idx)

    def _on_sentence_clicked(self, item: QListWidgetItem) -> None:
        idx = int(item.data(Qt.ItemDataRole.UserRole) or 0)
        self.player.jump_to(idx)

    def _on_sentence_changed(self, idx: int) -> None:
        if 0 <= idx < self.sentence_list.count():
            self.sentence_list.setCurrentRow(idx)
            if self.config.auto_scroll_reader:
                self.sentence_list.scrollToItem(
                    self.sentence_list.item(idx),
                    QListWidget.ScrollHint.PositionAtCenter,
                )
        self._update_progress_bar(idx)
        if self.active_doc_id is not None:
            self.library.update_progress(self.active_doc_id, idx)

    def _update_progress_bar(self, idx: int) -> None:
        if not self.active_doc or self.active_doc.sentence_count == 0:
            self.progress_bar.setValue(0)
            return
        pct = int(round(((idx + 1) / self.active_doc.sentence_count) * 100))
        self.progress_bar.setValue(min(100, max(0, pct)))

    def _on_state_changed(self, state: str) -> None:
        is_playing = state == "playing"
        self.btn_play.setText(("⏸  " + self._tr("btn_pause")) if is_playing else ("▶  " + self._tr("btn_play")))
        self.btn_play.setProperty("playing", is_playing)
        self.btn_play.style().unpolish(self.btn_play)
        self.btn_play.style().polish(self.btn_play)

        if state == "playing":
            self.badge_state.setText(self._tr("badge_playing"))
        elif state == "paused":
            self.badge_state.setText(self._tr("badge_paused"))
        else:
            self.badge_state.setText(self._tr("badge_ready"))
            self.spectrum.reset()

    def _on_level_update(self, rms: float, spectrum: object) -> None:
        if isinstance(spectrum, np.ndarray):
            self.spectrum.update_levels(rms, spectrum)

    def _on_player_error(self, err: str) -> None:
        self.lbl_doc_meta.setText(f"⚠️ {err}")

    def _on_speed_changed(self, val: int) -> None:
        rate = round(val / 100.0, 2)
        self.config.speech_rate = rate
        self.lbl_speed_val.setText(f"{rate:.2f}×")
        self.config.save()

    def _on_voice_changed(self, idx: int) -> None:
        vid = self.voice_combo.itemData(idx)
        if vid:
            self.config.voice_id = str(vid)
            self.config.save()

    # ------------------------------------------------------------------ Export
    def _refresh_export_chapters(self) -> None:
        self.export_chapter_list.clear()
        if not self.active_doc:
            return
        for ch in self.active_doc.chapters:
            item = QListWidgetItem(f"{ch.index + 1}. {ch.title} ({ch.word_count} {self._tr('lbl_words')})")
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked)
            item.setData(Qt.ItemDataRole.UserRole, ch.index)
            self.export_chapter_list.addItem(item)

    def _start_export(self) -> None:
        if not self.active_doc:
            QMessageBox.information(self, __app_name__, self._tr("lbl_no_doc"))
            return
        selected: list[int] = []
        for i in range(self.export_chapter_list.count()):
            it = self.export_chapter_list.item(i)
            if it and it.checkState() == Qt.CheckState.Checked:
                selected.append(int(it.data(Qt.ItemDataRole.UserRole)))
        if not selected:
            return

        fmt = str(self.cmb_export_fmt.currentData())
        br = str(self.cmb_export_br.currentData())
        safe_name = "".join(c if c.isalnum() or c in " -_" else "_" for c in self.active_doc.title).strip() or "audiobook"
        default_path = self._export_dir / f"{safe_name}.{fmt}"

        out_str, _ = QFileDialog.getSaveFileName(
            self,
            self._tr("btn_export"),
            str(default_path),
            f"Audio (*.{fmt})",
        )
        if not out_str:
            return

        self.btn_export_start.setEnabled(False)
        self.btn_export_cancel.setEnabled(True)
        self.export_progress.setValue(0)

        self.export_worker = ExportWorker(
            self.active_doc,
            self.engine,
            self.config,
            Path(out_str),
            selected,
            fmt,
            br,
        )
        self.export_worker.progress.connect(self._on_export_progress)
        self.export_worker.finished_ok.connect(self._on_export_done)
        self.export_worker.failed.connect(self._on_export_err)
        self.export_worker.start()

    def _cancel_export(self) -> None:
        if self.export_worker:
            self.export_worker.cancel_event.set()

    def _on_export_progress(self, cur: int, tot: int, ch_title: str) -> None:
        pct = int(round((cur / max(1, tot)) * 100))
        self.export_progress.setValue(pct)
        self.lbl_export_status.setText(f"{ch_title} ({cur}/{tot})")

    def _on_export_done(self, path: str) -> None:
        self.btn_export_start.setEnabled(True)
        self.btn_export_cancel.setEnabled(False)
        self.export_progress.setValue(100)
        msg = self._tr("msg_export_done", path=path)
        self.lbl_export_status.setText(msg)
        QMessageBox.information(self, __app_name__, msg)

    def _on_export_err(self, err: str) -> None:
        self.btn_export_start.setEnabled(True)
        self.btn_export_cancel.setEnabled(False)
        msg = self._tr("msg_export_err", err=err)
        self.lbl_export_status.setText(msg)
        QMessageBox.warning(self, __app_name__, msg)

    # ------------------------------------------------------------------ Library
    def _refresh_library(self) -> None:
        query = self.txt_library_search.text() if hasattr(self, "txt_library_search") else ""
        entries = self.library.list_entries(query=query)
        self.library_table.setRowCount(len(entries))
        for row, entry in enumerate(entries):
            it_title = QTableWidgetItem(entry.title)
            it_title.setData(Qt.ItemDataRole.UserRole, entry.doc_id)
            self.library_table.setItem(row, 0, it_title)
            self.library_table.setItem(row, 1, QTableWidgetItem(entry.source_type.upper()))
            self.library_table.setItem(row, 2, QTableWidgetItem(f"{entry.progress_pct}%"))
            self.library_table.setItem(row, 3, QTableWidgetItem(str(entry.word_count)))
            dt = datetime.datetime.fromtimestamp(entry.updated_at).strftime("%Y-%m-%d %H:%M")
            self.library_table.setItem(row, 4, QTableWidgetItem(dt))

    def _open_library_row(self, row: int, _col: int) -> None:
        item = self.library_table.item(row, 0)
        if not item:
            return
        doc_id = int(item.data(Qt.ItemDataRole.UserRole))
        loaded = self.library.load_document(doc_id)
        if loaded:
            doc, pos = loaded
            self.load_document(doc, start_sentence=pos, save_to_library=False, doc_id=doc_id)
            self._switch_page(0)

    def _delete_selected_library_entry(self) -> None:
        row = self.library_table.currentRow()
        if row < 0:
            return
        item = self.library_table.item(row, 0)
        if not item:
            return
        doc_id = int(item.data(Qt.ItemDataRole.UserRole))
        self.library.delete_document(doc_id)
        self._refresh_library()

    # ------------------------------------------------------------------ Voices & Pronunciation
    def _refresh_voices(self) -> None:
        all_voices = list_all_voices()
        self.voice_combo.blockSignals(True)
        self.voice_combo.clear()
        self.voice_combo.addItem("Auto (Best Installed)", "auto")
        for profile, installed in all_voices:
            if installed:
                self.voice_combo.addItem(f"{profile.name}", profile.voice_id)
        idx = self.voice_combo.findData(self.config.voice_id)
        if idx >= 0:
            self.voice_combo.setCurrentIndex(idx)
        self.voice_combo.blockSignals(False)

        self.voice_table.setRowCount(len(all_voices))
        for row, (profile, installed) in enumerate(all_voices):
            it_name = QTableWidgetItem(profile.name)
            it_name.setData(Qt.ItemDataRole.UserRole, profile)
            self.voice_table.setItem(row, 0, it_name)
            self.voice_table.setItem(row, 1, QTableWidgetItem(profile.language))
            self.voice_table.setItem(row, 2, QTableWidgetItem(profile.engine.upper()))
            size_txt = "0 MB" if profile.size_mb == 0 else f"{profile.size_mb:.1f} MB"
            self.voice_table.setItem(row, 3, QTableWidgetItem(size_txt))
            status = (
                self._tr("status_builtin")
                if profile.engine == "system"
                else (self._tr("status_installed") if installed else self._tr("status_available"))
            )
            self.voice_table.setItem(row, 4, QTableWidgetItem(status))

    def _download_selected_voice(self) -> None:
        row = self.voice_table.currentRow()
        if row < 0:
            return
        item = self.voice_table.item(row, 0)
        if not item:
            return
        profile: VoiceProfile = item.data(Qt.ItemDataRole.UserRole)
        if profile.engine == "system":
            return
        if self.config.air_gapped:
            QMessageBox.information(self, __app_name__, self._tr("msg_airgap_blocked"))
            return
        self.btn_dl_voice.setEnabled(False)
        self.dl_progress.setValue(0)
        self.download_worker = DownloadVoiceWorker(profile, air_gapped=self.config.air_gapped)
        self.download_worker.progress.connect(self.dl_progress.setValue)
        self.download_worker.finished_ok.connect(self._on_voice_dl_ok)
        self.download_worker.failed.connect(self._on_voice_dl_err)
        self.download_worker.start()

    def _on_voice_dl_ok(self, name: str) -> None:
        self.btn_dl_voice.setEnabled(True)
        self.dl_progress.setValue(100)
        self._refresh_voices()
        QMessageBox.information(self, __app_name__, self._tr("msg_voice_downloaded", name=name))

    def _on_voice_dl_err(self, err: str) -> None:
        self.btn_dl_voice.setEnabled(True)
        QMessageBox.warning(self, __app_name__, self._tr("msg_voice_download_err", err=err))

    def _refresh_pronunciation_table(self) -> None:
        rules = list(self.config.pronunciation_rules.items())
        self.pron_table.setRowCount(len(rules))
        for row, (src, dst) in enumerate(rules):
            self.pron_table.setItem(row, 0, QTableWidgetItem(src))
            self.pron_table.setItem(row, 1, QTableWidgetItem(dst))

    def _add_pronunciation_rule(self) -> None:
        src = self.txt_pron_from.text().strip()
        dst = self.txt_pron_to.text().strip()
        if not src or not dst:
            return
        self.config.pronunciation_rules[src] = dst
        self.config.save()
        self.txt_pron_from.clear()
        self.txt_pron_to.clear()
        self._refresh_pronunciation_table()

    def _remove_pronunciation_rule(self) -> None:
        row = self.pron_table.currentRow()
        if row < 0:
            return
        it = self.pron_table.item(row, 0)
        if it and it.text() in self.config.pronunciation_rules:
            del self.config.pronunciation_rules[it.text()]
            self.config.save()
            self._refresh_pronunciation_table()

    # ------------------------------------------------------------------ Settings
    def _apply_reader_font(self) -> None:
        font = QFont()
        font.setPointSize(self.config.reader_font_size)
        self.sentence_list.setFont(font)

    def _save_settings(self) -> None:
        self.config.ui_language = str(self.cmb_lang.currentData())
        self.config.output_device = self.cmb_device.currentData()
        self.config.sentence_pause_ms = self.spn_sent_pause.value()
        self.config.paragraph_pause_ms = self.spn_para_pause.value()
        self.config.reader_font_size = self.spn_font.value()
        self.config.air_gapped = self.chk_airgap.isChecked()
        self.config.minimize_to_tray = self.chk_tray.isChecked()
        self.config.launch_at_login = self.chk_autostart.isChecked()
        self.config.auto_scroll_reader = self.chk_autoscroll.isChecked()
        self.config.save()
        set_autostart(self.config.launch_at_login)
        self._apply_reader_font()
        self.badge_airgap.setVisible(self.config.air_gapped)

    # ------------------------------------------------------------------ Sleep Timer
    def _on_sleep_timer_changed(self, _idx: int) -> None:
        mins = int(self.cmb_sleep.currentData() or 0)
        self.config.sleep_timer_minutes = mins
        if mins <= 0:
            self._sleep_timer.stop()
            self._sleep_remaining_sec = 0
            return
        self._sleep_remaining_sec = mins * 60
        self._sleep_timer.start()

    def _on_sleep_tick(self) -> None:
        if self._sleep_remaining_sec <= 0:
            self._sleep_timer.stop()
            return
        self._sleep_remaining_sec -= 1
        if self._sleep_remaining_sec <= 0:
            self._sleep_timer.stop()
            self.player.pause()
            self.cmb_sleep.setCurrentIndex(0)
            self.lbl_doc_meta.setText("🌙 " + self._tr("msg_sleep_paused"))

    # ------------------------------------------------------------------ Library Export
    def _export_library_json(self) -> None:
        entries = self.library.list_entries(limit=500)
        default_path = self._export_dir / "localvoice_library.json"
        out_str, _ = QFileDialog.getSaveFileName(
            self,
            self._tr("btn_export_library"),
            str(default_path),
            "JSON (*.json)",
        )
        if not out_str:
            return
        payload = [
            {
                "doc_id": e.doc_id,
                "title": e.title,
                "source_type": e.source_type,
                "source_path": e.source_path,
                "word_count": e.word_count,
                "sentence_count": e.sentence_count,
                "current_sentence": e.current_sentence,
                "progress_pct": e.progress_pct,
                "updated_at": e.updated_at,
            }
            for e in entries
        ]
        Path(out_str).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        QMessageBox.information(self, __app_name__, self._tr("msg_library_exported", path=out_str))

    # ------------------------------------------------------------------ Auto-Updater
    def _check_for_updates(self) -> None:
        if self.config.air_gapped:
            self.lbl_update_status.setText(self._tr("msg_update_airgap"))
            QMessageBox.information(self, __app_name__, self._tr("msg_update_airgap"))
            return
        if UpdateCheckerThread is None:
            return
        self.btn_check_updates.setEnabled(False)
        self.btn_install_update.setVisible(False)
        self.lbl_update_status.setText(self._tr("msg_update_checking"))
        self.update_checker = UpdateCheckerThread(current_version=__version__, parent=self)
        self.update_checker.update_checked.connect(self._on_update_checked)
        self.update_checker.start()

    def _on_update_checked(self, info: object) -> None:
        self.btn_check_updates.setEnabled(True)
        if not isinstance(info, UpdateInfo):
            return
        self._latest_update_info = info
        if info.error:
            self.lbl_update_status.setText(self._tr("msg_update_err", err=info.error))
            return
        if info.is_update_available:
            self.lbl_update_status.setText(
                self._tr("msg_update_avail", latest=info.latest_version, current=info.current_version)
            )
            self.btn_install_update.setVisible(info.has_direct_installer)
        else:
            self.lbl_update_status.setText(self._tr("msg_update_latest", version=info.current_version))

    def _download_and_install_update(self) -> None:
        if not self._latest_update_info or UpdateDownloadThread is None:
            return
        self.btn_install_update.setEnabled(False)
        self.btn_check_updates.setEnabled(False)
        self.update_progress.setVisible(True)
        self.update_progress.setValue(0)
        dest_dir = str(Path(tempfile.gettempdir()) / "localvoice_updates")
        self.update_downloader = UpdateDownloadThread(self._latest_update_info, dest_dir, parent=self)
        self.update_downloader.progress_changed.connect(self._on_update_dl_progress)
        self.update_downloader.status_changed.connect(self.lbl_update_status.setText)
        self.update_downloader.download_finished.connect(self._on_update_dl_finished)
        self.update_downloader.start()

    def _on_update_dl_progress(self, dl: int, total: int) -> None:
        if total > 0:
            self.update_progress.setValue(min(100, int(round((dl / total) * 100))))

    def _on_update_dl_finished(self, path: str, err: str) -> None:
        self.btn_install_update.setEnabled(True)
        self.btn_check_updates.setEnabled(True)
        if err or not path:
            self.lbl_update_status.setText(self._tr("msg_update_err", err=err or "Unknown"))
            return
        should_exit, msg = apply_downloaded_update(path)
        self.lbl_update_status.setText(msg)
        if should_exit:
            self._force_quit()

    def _refresh_hardware_info(self) -> None:
        hw = get_hardware_info()
        ff = hw.ffmpeg_path or "Not found (WAV export available)"
        self.lbl_hw_info.setText(
            f"OS: {hw.os_name} ({hw.arch}) · CPU Cores: {hw.cpu_count} · VRAM: 0 MB (100% CPU)\n"
            f"ONNX Runtime: {'OK' if hw.has_onnxruntime else 'Missing'} · "
            f"Kokoro ONNX: {'Installed' if hw.has_kokoro else 'Optional'} · "
            f"Piper ONNX: {'Installed' if hw.has_piper else 'Optional'}\n"
            f"FFmpeg: {ff}"
        )
