"""Application path and settings helpers."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class AppPaths:
    """Centralized application directories."""

    root: Path
    output_dir: Path
    backups_dir: Path
    logs_dir: Path
    settings_file: Path

    @classmethod
    def from_root(cls, root: Path) -> "AppPaths":
        """Create path configuration from an application root."""
        return cls(
            root=root,
            output_dir=root / "output",
            backups_dir=root / "backups",
            logs_dir=root / "logs",
            settings_file=root / "settings.json",
        )

    def ensure(self) -> None:
        """Create directories required by the app."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.backups_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)


class SettingsService:
    """Persist lightweight user settings as JSON."""

    def __init__(self, settings_file: Path) -> None:
        self.settings_file = settings_file

    def load(self) -> dict[str, Any]:
        """Load settings, returning defaults when no file exists."""
        if not self.settings_file.exists():
            return {}
        try:
            return json.loads(self.settings_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}

    def save(self, settings: dict[str, Any]) -> None:
        """Save settings to disk."""
        self.settings_file.write_text(
            json.dumps(settings, indent=2),
            encoding="utf-8",
        )

