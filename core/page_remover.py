"""Page deletion logic."""

from __future__ import annotations

import fitz


class PageRemover:
    """Delete selected pages from a PDF document."""

    def delete_pages(self, doc: fitz.Document, pages_one_based: list[int]) -> int:
        """Delete one-based page numbers from ``doc`` and return the count."""
        if not pages_one_based:
            return 0

        for page_number in sorted(pages_one_based, reverse=True):
            doc.delete_page(page_number - 1)
        return len(pages_one_based)

