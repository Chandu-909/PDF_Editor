"""Validation utilities for PDF files and page range input."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import fitz


class ValidationError(ValueError):
    """Raised when user input or a PDF file fails validation."""


@dataclass(frozen=True)
class PDFInfo:
    """Basic metadata shown in the UI."""

    path: Path
    filename: str
    page_count: int
    size_bytes: int
    encrypted: bool

    @property
    def size_label(self) -> str:
        """Return a compact human-readable file size."""
        size = float(self.size_bytes)
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024 or unit == "GB":
                return f"{size:.0f} {unit}" if unit == "B" else f"{size:.2f} {unit}"
            size /= 1024
        return f"{size:.2f} GB"


class PageRangeParser:
    """Parse and validate one-based PDF page range strings."""

    @staticmethod
    def parse(value: str, page_count: int) -> list[int]:
        """Convert input like ``5,7,10-15`` to a sorted list of page numbers.

        Page numbers returned by this parser are one-based. Empty input means no
        pages are selected for deletion.
        """
        if page_count < 1:
            raise ValidationError("The PDF does not contain any pages.")

        cleaned = value.strip()
        if not cleaned:
            return []

        pages: list[int] = []
        seen: set[int] = set()

        for raw_part in cleaned.split(","):
            part = raw_part.strip()
            if not part:
                raise ValidationError("Page range contains an empty item.")

            if "-" in part:
                start_text, end_text = PageRangeParser._split_range(part)
                start = PageRangeParser._parse_positive_int(start_text)
                end = PageRangeParser._parse_positive_int(end_text)
                if start > end:
                    raise ValidationError(f"Invalid page range '{part}': start is after end.")
                candidates = range(start, end + 1)
            else:
                candidates = (PageRangeParser._parse_positive_int(part),)

            for page in candidates:
                if page < 1 or page > page_count:
                    raise ValidationError(
                        f"Page {page} is outside the valid range 1-{page_count}."
                    )
                if page in seen:
                    raise ValidationError(f"Page {page} is listed more than once.")
                seen.add(page)
                pages.append(page)

        if len(pages) == page_count:
            raise ValidationError("At least one page must remain in the cleaned PDF.")

        return sorted(pages)

    @staticmethod
    def _split_range(part: str) -> tuple[str, str]:
        pieces = part.split("-")
        if len(pieces) != 2 or not pieces[0].strip() or not pieces[1].strip():
            raise ValidationError(f"Invalid page range '{part}'.")
        return pieces[0].strip(), pieces[1].strip()

    @staticmethod
    def _parse_positive_int(text: str) -> int:
        if not text.isdigit():
            raise ValidationError(f"'{text}' is not a valid page number.")
        value = int(text)
        if value < 1:
            raise ValidationError("Page numbers must be 1 or greater.")
        return value


class PDFValidator:
    """Validate files before and after processing."""

    @staticmethod
    def validate_input_path(path: Path) -> None:
        """Validate that the selected input path exists and is a PDF file."""
        if not path.exists():
            raise ValidationError("The selected PDF file does not exist.")
        if not path.is_file():
            raise ValidationError("The selected path is not a file.")
        if path.suffix.lower() != ".pdf":
            raise ValidationError("Please select a PDF file.")
        if path.stat().st_size <= 0:
            raise ValidationError("The selected PDF file is empty.")

    @staticmethod
    def inspect(path: Path) -> PDFInfo:
        """Open a PDF briefly and return metadata used by the UI."""
        PDFValidator.validate_input_path(path)
        try:
            with fitz.open(str(path)) as doc:
                encrypted = bool(doc.is_encrypted)
                if encrypted:
                    raise ValidationError("Password-protected PDFs are not supported.")
                page_count = doc.page_count
        except ValidationError:
            raise
        except RuntimeError as exc:
            raise ValidationError("The PDF appears to be corrupted or unreadable.") from exc
        except Exception as exc:
            raise ValidationError(f"Unable to open the PDF: {exc}") from exc

        if page_count < 1:
            raise ValidationError("The PDF does not contain any pages.")

        return PDFInfo(
            path=path,
            filename=path.name,
            page_count=page_count,
            size_bytes=path.stat().st_size,
            encrypted=False,
        )

    @staticmethod
    def validate_output_path(path: Path) -> None:
        """Validate that the destination can be written."""
        if path.suffix.lower() != ".pdf":
            raise ValidationError("The output filename must end with .pdf.")
        parent = path.parent
        if not parent.exists():
            raise ValidationError("The output folder does not exist.")
        if path.exists() and not path.is_file():
            raise ValidationError("The output path is not a file.")

    @staticmethod
    def validate_pdf(path: Path) -> PDFInfo:
        """Validate an exported PDF by reopening it."""
        return PDFValidator.inspect(path)
