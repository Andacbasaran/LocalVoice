"""Application entry point for LocalVoice Studio 2.0."""

from __future__ import annotations

import argparse
import sys

from PyQt6.QtWidgets import QApplication

from localvoice import __app_name__, __version__
from localvoice.ui.studio_window import StudioWindow


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="localvoice", description="LocalVoice Offline AI TTS & Audiobook Studio")
    parser.add_argument("--demo", action="store_true", help="Load the built-in demo document on startup")
    parser.add_argument("--minimized", action="store_true", help="Start minimized to system tray")
    parser.add_argument("--version", action="version", version=f"{__app_name__} {__version__}")
    args = parser.parse_args(argv)

    app = QApplication(sys.argv)
    app.setApplicationName(__app_name__)
    app.setApplicationVersion(__version__)
    app.setQuitOnLastWindowClosed(False)

    window = StudioWindow(load_demo=args.demo)
    if not args.minimized:
        window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
