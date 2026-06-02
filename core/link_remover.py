"""Hyperlink removal logic."""

from __future__ import annotations

from collections.abc import Callable

import fitz

ProgressCallback = Callable[[int, str], None]


class LinkRemover:
    """Remove all supported link types from every page."""

    def remove_links(
        self,
        doc: fitz.Document,
        progress_callback: ProgressCallback | None = None,
        start_progress: int = 0,
        end_progress: int = 100,
    ) -> int:
        """Remove links using PyMuPDF ``page.get_links`` and ``page.delete_link``."""
        total_pages = max(doc.page_count, 1)
        removed = 0

        for index, page in enumerate(doc):
            links = page.get_links()
            for link in links:
                page.delete_link(link)
                removed += 1

            if progress_callback:
                progress = start_progress + int(((index + 1) / total_pages) * (end_progress - start_progress))
                progress_callback(progress, f"Removed links from page {index + 1}/{doc.page_count}")

        return removed

