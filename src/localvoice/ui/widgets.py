"""Custom QPainter widgets (live 32-band audio spectrum + app icon) for LocalVoice."""

from __future__ import annotations

import numpy as np
from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPixmap
from PyQt6.QtWidgets import QWidget


class SpectrumWidget(QWidget):
    """Smooth 32-band warm amber audio spectrum analyzer."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(40)
        self.setMaximumHeight(46)
        self.setMinimumWidth(180)
        self._bands = np.zeros(32, dtype=np.float32)
        self._peaks = np.zeros(32, dtype=np.float32)

    def update_levels(self, rms: float, spectrum: np.ndarray) -> None:
        if spectrum.size == 32:
            target = np.clip(spectrum * (0.4 + rms * 1.4), 0.0, 1.0)
        else:
            target = np.zeros(32, dtype=np.float32)
        self._bands = self._bands * 0.55 + target * 0.45
        self._peaks = np.maximum(self._peaks * 0.92, self._bands)
        self.update()

    def reset(self) -> None:
        self._bands.fill(0.0)
        self._peaks.fill(0.0)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()

        # Subtle background pill
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#0C0C0F"))
        painter.drawRoundedRect(QRectF(rect).adjusted(0.5, 0.5, -0.5, -0.5), 7, 7)

        n = len(self._bands)
        pad_x = 8.0
        pad_y = 6.0
        usable_w = max(10.0, rect.width() - pad_x * 2)
        usable_h = max(6.0, rect.height() - pad_y * 2)
        gap = 2.0
        bar_w = max(2.0, (usable_w - gap * (n - 1)) / n)

        grad = QLinearGradient(0, rect.height() - pad_y, 0, pad_y)
        grad.setColorAt(0.0, QColor("#C2410C"))
        grad.setColorAt(0.55, QColor("#F97316"))
        grad.setColorAt(1.0, QColor("#FDBA74"))

        for i in range(n):
            val = float(self._bands[i])
            bar_h = max(2.5, val * usable_h)
            x = pad_x + i * (bar_w + gap)
            y = rect.height() - pad_y - bar_h
            painter.setBrush(grad)
            painter.drawRoundedRect(QRectF(x, y, bar_w, bar_h), 1.5, 1.5)

            peak_val = float(self._peaks[i])
            if peak_val > 0.05:
                py = rect.height() - pad_y - (peak_val * usable_h)
                painter.setBrush(QColor("#FED7AA"))
                painter.drawRect(QRectF(x, py - 1.5, bar_w, 1.5))


def build_app_icon(size: int = 64) -> QIcon:
    """Render a crisp vector-like Warm Amber waveform app icon in memory."""
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    bg = QLinearGradient(0, 0, size, size)
    bg.setColorAt(0.0, QColor("#1C1917"))
    bg.setColorAt(1.0, QColor("#0C0A09"))
    path = QPainterPath()
    path.addRoundedRect(QRectF(2, 2, size - 4, size - 4), size * 0.24, size * 0.24)
    p.fillPath(path, bg)

    # Border glow
    p.setPen(QColor("#F97316"))
    p.drawPath(path)

    # 5 stylized voice bars
    heights = [0.28, 0.56, 0.74, 0.48, 0.30]
    bar_w = size * 0.095
    gap = size * 0.055
    total_w = len(heights) * bar_w + (len(heights) - 1) * gap
    start_x = (size - total_w) / 2
    p.setPen(Qt.PenStyle.NoPen)
    bar_grad = QLinearGradient(0, size * 0.15, 0, size * 0.85)
    bar_grad.setColorAt(0.0, QColor("#FDBA74"))
    bar_grad.setColorAt(1.0, QColor("#EA580C"))
    p.setBrush(bar_grad)
    for i, h_frac in enumerate(heights):
        bh = size * h_frac
        bx = start_x + i * (bar_w + gap)
        by = (size - bh) / 2
        p.drawRoundedRect(QRectF(bx, by, bar_w, bh), bar_w / 2, bar_w / 2)

    p.end()
    return QIcon(pm)
