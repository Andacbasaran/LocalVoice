"""Generate app icons (PNG/ICO) and live Studio 2.0 UI preview screenshots."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
ASSETS = ROOT / "assets"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
from PIL import Image
from PyQt6.QtWidgets import QApplication

from localvoice.ui.studio_window import StudioWindow
from localvoice.ui.widgets import build_app_icon


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    app = QApplication(sys.argv)

    # 1. Generate high-res PNG & ICO app icons
    icon = build_app_icon(512)
    pm = icon.pixmap(512, 512)
    png_path = ASSETS / "app_icon.png"
    pm.save(str(png_path), "PNG")

    ico_path = ASSETS / "app_icon.ico"
    img = Image.open(png_path)
    img.save(ico_path, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print(f"Generated {png_path} and {ico_path}")

    # 2. Capture Studio 2.0 Reader preview
    win = StudioWindow(load_demo=True)
    win.resize(1180, 740)
    win.show()
    app.processEvents()

    # Animate spectrum with a realistic voice curve for the preview
    x = np.linspace(0, np.pi, 32, dtype=np.float32)
    fake_spec = np.clip(np.sin(x) * 0.78 + np.cos(x * 3) * 0.18 + 0.12, 0.08, 1.0).astype(np.float32)
    win.spectrum.update_levels(0.55, fake_spec)
    win.progress_bar.setValue(40)
    win.sentence_list.setCurrentRow(1)
    app.processEvents()

    reader_shot = ASSETS / "ui_preview.png"
    win.grab().save(str(reader_shot), "PNG")
    print(f"Generated {reader_shot}")

    # 3. Capture Audiobook Export tab preview
    win._switch_page(1)
    win.export_progress.setValue(65)
    app.processEvents()
    ab_shot = ASSETS / "ui_preview_audiobook.png"
    win.grab().save(str(ab_shot), "PNG")
    print(f"Generated {ab_shot}")

    win.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
