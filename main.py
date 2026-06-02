"""Application entry point for PDF Cleaner Pro."""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from services.logger_service import LoggerService
from services.settings_service import AppPaths
from ui.main_window import MainWindow
from ui.styles import DARK_STYLESHEET


def bootstrap_directories() -> AppPaths:
    """Create application directories used by the desktop app."""
    if getattr(sys, "frozen", False):
        root = Path(sys.executable).resolve().parent
    else:
        root = Path(__file__).resolve().parent
    paths = AppPaths.from_root(root)
    paths.ensure()
    return paths


def main() -> int:
    """Start the Qt application."""
    paths = bootstrap_directories()
    LoggerService.configure(paths.logs_dir / "app.log")

    app = QApplication(sys.argv)
    app.setApplicationName("PDF Cleaner Pro")
    app.setOrganizationName("PDF Cleaner Pro")
    app.setStyleSheet(DARK_STYLESHEET)

    window = MainWindow(paths)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
