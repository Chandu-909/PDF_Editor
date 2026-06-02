"""PDF loading helpers."""

from __future__ import annotations

from pathlib import Path

import fitz

from core.validator import PDFInfo, PDFValidator


class PDFLoader:
    """Load and inspect PDF documents."""

    def inspect(self, path: Path) -> PDFInfo:
        """Return user-facing metadata for a PDF."""
        return PDFValidator.inspect(path)

    def open_pdf(self, path: Path) -> fitz.Document:
        """Open a PDF document for mutation."""
        PDFValidator.validate_input_path(path)
        doc = fitz.open(str(path))
        if doc.is_encrypted:
            doc.close()
            raise ValueError("Password-protected PDFs are not supported.")
        return doc
