"""Timestamped PDF backup service."""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path


class BackupService:
    """Create non-overwriting backups before PDF mutation."""

    def __init__(self, backups_dir: Path) -> None:
        self.backups_dir = backups_dir
        self.backups_dir.mkdir(parents=True, exist_ok=True)

    def create_backup(self, source_path: Path) -> Path:
        """Copy ``source_path`` to the backups folder with a timestamp."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = source_path.stem
        candidate = self.backups_dir / f"{base_name}_backup_{timestamp}.pdf"
        counter = 1
        while candidate.exists():
            candidate = self.backups_dir / f"{base_name}_backup_{timestamp}_{counter}.pdf"
            counter += 1
        shutil.copy2(source_path, candidate)
        return candidate

