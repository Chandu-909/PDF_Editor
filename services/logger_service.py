"""Logging setup for PDF Cleaner Pro."""

from __future__ import annotations

import logging
from pathlib import Path


class LoggerService:
    """Configure application logging."""

    @staticmethod
    def configure(log_path: Path) -> None:
        """Configure file logging for the application."""
        log_path.parent.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            handlers=[
                logging.FileHandler(log_path, encoding="utf-8"),
                logging.StreamHandler(),
            ],
        )

