"""Studio 2.0 Graphite + Warm Amber QSS theme for LocalVoice v1.0.0."""

from __future__ import annotations

from localvoice.hardware import get_ui_font_family


def build_studio_stylesheet(ui_font: str | None = None) -> str:
    font = ui_font or get_ui_font_family()
    return f"""
QMainWindow, QWidget#centralWidget, QScrollArea, QWidget#scrollContent {{
    background-color: #0A0A0C;
    color: #FAFAFA;
    font-family: '{font}', 'Segoe UI', 'Inter', -apple-system, sans-serif;
    font-size: 9.2pt;
}}

QLabel {{
    background-color: transparent;
    color: #E4E4E7;
    font-family: '{font}', 'Segoe UI', 'Inter', -apple-system, sans-serif;
}}

QLabel#SectionTitle {{
    font-size: 7.5pt;
    font-weight: 700;
    color: #71717A;
    letter-spacing: 0.7px;
}}

QLabel#PageTitle {{
    font-size: 13pt;
    font-weight: 700;
    color: #FAFAFA;
}}

QLabel#MutedLabel {{
    font-size: 8.4pt;
    color: #A1A1AA;
}}

QFrame#sidebarRail {{
    background-color: #111113;
    border: none;
    border-right: 1px solid #222227;
}}

QFrame#studioPanel {{
    background-color: #141417;
    border: 1px solid #24242A;
    border-radius: 10px;
}}

QFrame#transportBar {{
    background-color: #121216;
    border: 1px solid #26262E;
    border-radius: 12px;
}}

QFrame#sidebarStatusCard {{
    background-color: #151519;
    border: 1px solid #24242A;
    border-radius: 8px;
}}

QLabel#BadgeAmber {{
    background-color: #2B1708;
    border: 1px solid #F97316;
    border-radius: 5px;
    padding: 2px 8px;
    color: #FB923C;
    font-size: 7.4pt;
    font-weight: 700;
}}

QLabel#BadgeOk {{
    background-color: #0B251D;
    border: 1px solid #10B981;
    border-radius: 5px;
    padding: 2px 8px;
    color: #34D399;
    font-size: 7.4pt;
    font-weight: 700;
}}

QLabel#BadgeMuted {{
    background-color: #1A1A20;
    border: 1px solid #2A2A32;
    border-radius: 5px;
    padding: 2px 8px;
    color: #A1A1AA;
    font-size: 7.4pt;
    font-weight: 700;
}}

QPushButton {{
    background-color: #1B1B21;
    color: #E4E4E7;
    border: 1px solid #2B2B34;
    border-radius: 7px;
    padding: 6px 12px;
    font-size: 8.6pt;
    font-weight: 600;
}}

QPushButton:hover {{
    background-color: #24242D;
    border-color: #3F3F4A;
    color: #FFFFFF;
}}

QPushButton:disabled {{
    background-color: #121216;
    color: #52525B;
    border-color: #1E1E24;
}}

QPushButton#NavButton {{
    text-align: left;
    padding: 9px 12px;
    border-radius: 8px;
    background-color: transparent;
    border: 1px solid transparent;
    color: #A1A1AA;
    font-weight: 600;
}}

QPushButton#NavButton:hover {{
    background-color: #18181D;
    color: #FAFAFA;
}}

QPushButton#NavButton[active="true"] {{
    background-color: #26180D;
    border: 1px solid #7C2D12;
    color: #FB923C;
}}

QPushButton#PrimaryCTA {{
    background-color: #F97316;
    color: #09090B;
    border: 1px solid #FB923C;
    border-radius: 7px;
    padding: 7px 16px;
    font-size: 8.8pt;
    font-weight: 700;
}}

QPushButton#PrimaryCTA:hover {{
    background-color: #FB923C;
}}

QPushButton#PrimaryCTA[playing="true"] {{
    background-color: #E11D48;
    color: #FFFFFF;
    border: 1px solid #F43F5E;
}}

QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {{
    background-color: #0F0F12;
    color: #FAFAFA;
    border: 1px solid #27272F;
    border-radius: 7px;
    padding: 6px 9px;
    selection-background-color: #F97316;
    selection-color: #09090B;
}}

QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {{
    border-color: #F97316;
}}

QListWidget, QTableWidget {{
    background-color: #0E0E11;
    color: #E4E4E7;
    border: 1px solid #222229;
    border-radius: 8px;
    outline: none;
}}

QListWidget::item {{
    padding: 8px 10px;
    border-radius: 6px;
    margin: 2px 4px;
}}

QListWidget::item:selected {{
    background-color: #2A190B;
    border: 1px solid #F97316;
    color: #FFF7ED;
}}

QListWidget::item:hover {{
    background-color: #18181E;
}}

QHeaderView::section {{
    background-color: #141418;
    color: #A1A1AA;
    border: none;
    border-bottom: 1px solid #24242C;
    padding: 6px 8px;
    font-weight: 700;
    font-size: 8pt;
}}

QProgressBar {{
    background-color: #18181D;
    border: 1px solid #27272F;
    border-radius: 5px;
    height: 8px;
    text-align: center;
}}

QProgressBar::chunk {{
    background-color: #F97316;
    border-radius: 4px;
}}

QSlider::groove:horizontal {{
    height: 5px;
    background: #23232B;
    border-radius: 3px;
}}

QSlider::handle:horizontal {{
    background: #F97316;
    width: 14px;
    height: 14px;
    margin: -5px 0;
    border-radius: 7px;
}}

QCheckBox {{
    color: #E4E4E7;
    spacing: 8px;
}}
"""
