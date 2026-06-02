"""Annotation removal logic."""

from __future__ import annotations

from collections.abc import Callable

import fitz

ProgressCallback = Callable[[int, str], None]


class AnnotationRemover:
    """Remove comments, highlights, markups, stamps, notes, and popups."""

    def remove_annotations(
        self,
        doc: fitz.Document,
        progress_callback: ProgressCallback | None = None,
        start_progress: int = 0,
        end_progress: int = 100,
    ) -> int:
        """Remove annotations using PyMuPDF ``page.delete_annot``."""
        total_pages = max(doc.page_count, 1)
        removed = 0

        for index, page in enumerate(doc):
            annot = page.first_annot
            while annot:
                annot = page.delete_annot(annot)
                removed += 1

            if progress_callback:
                progress = start_progress + int(((index + 1) / total_pages) * (end_progress - start_progress))
                progress_callback(progress, f"Removed annotations from page {index + 1}/{doc.page_count}")

        return removed

