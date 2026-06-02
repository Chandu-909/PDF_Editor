"""Reusable dialogs and user-facing message helpers."""

from __future__ import annotations

from PySide6.QtWidgets import QMessageBox, QWidget


class Dialogs:
    """Small wrapper around QMessageBox for consistent copy."""

    @staticmethod
    def error(parent: QWidget, title: str, message: str) -> None:
        """Show an error dialog."""
        QMessageBox.critical(parent, title, message)

    @staticmethod
    def warning(parent: QWidget, title: str, message: str) -> None:
        """Show a warning dialog."""
        QMessageBox.warning(parent, title, message)

    @staticmethod
    def success(parent: QWidget, title: str, message: str) -> None:
        """Show a success dialog."""
        QMessageBox.information(parent, title, message)

