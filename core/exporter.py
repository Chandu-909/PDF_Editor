"""PDF cleaning engine and export logic."""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import fitz

from core.annotation_remover import AnnotationRemover
from core.link_remover import LinkRemover
from core.page_remover import PageRemover
from core.pdf_loader import PDFLoader
from core.validator import PDFInfo, PDFValidator, ValidationError
from services.backup_service import BackupService

ProgressCallback = Callable[[int, str], None]


@dataclass(frozen=True)
class CleaningOptions:
    """Options selected by the user before processing."""

    input_path: Path
    output_path: Path
    pages_to_delete: list[int]
    remove_links: bool
    remove_annotations: bool
    create_backup: bool


@dataclass(frozen=True)
class CleaningResult:
    """Result details shown after successful export."""

    output_path: Path
    backup_path: Path | None
    pages_removed: int
    links_removed: int
    annotations_removed: int
    output_info: PDFInfo


class PDFCleaner:
    """Offline PDF cleaning engine."""

    def __init__(self, backup_service: BackupService) -> None:
        self.loader = PDFLoader()
        self.page_remover = PageRemover()
        self.link_remover = LinkRemover()
        self.annotation_remover = AnnotationRemover()
        self.backup_service = backup_service
        self.logger = logging.getLogger(__name__)
        self.doc: fitz.Document | None = None
        self.input_path: Path | None = None

    def open_pdf(self, input_path: Path) -> fitz.Document:
        """Open the input PDF for processing."""
        self.close()
        self.input_path = input_path
        self.doc = self.loader.open_pdf(input_path)
        self.logger.info("File opened: %s", input_path)
        return self.doc

    def create_backup(self) -> Path:
        """Create a timestamped backup of the input PDF."""
        if not self.input_path:
            raise RuntimeError("No PDF has been opened.")
        backup_path = self.backup_service.create_backup(self.input_path)
        self.logger.info("Backup created: %s", backup_path)
        return backup_path

    def delete_pages(self, pages_to_delete: list[int]) -> int:
        """Delete selected one-based pages."""
        doc = self._require_doc()
        removed = self.page_remover.delete_pages(doc, pages_to_delete)
        self.logger.info("Pages removed: %s", removed)
        return removed

    def remove_links(self, progress_callback: ProgressCallback | None = None) -> int:
        """Remove all links from the opened document."""
        removed = self.link_remover.remove_links(self._require_doc(), progress_callback, 35, 55)
        self.logger.info("Links removed: %s", removed)
        return removed

    def remove_annotations(self, progress_callback: ProgressCallback | None = None) -> int:
        """Remove all annotations from the opened document."""
        removed = self.annotation_remover.remove_annotations(self._require_doc(), progress_callback, 55, 75)
        self.logger.info("Annotations removed: %s", removed)
        return removed

    def export_pdf(self, output_path: Path) -> None:
        """Save the cleaned PDF with garbage collection and deflate optimization."""
        PDFValidator.validate_output_path(output_path)
        doc = self._require_doc()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            doc.save(str(output_path), garbage=4, deflate=True)
            self.logger.info("Export completed: %s", output_path)
        except PermissionError as exc:
            raise PermissionError("Permission denied while saving the cleaned PDF.") from exc
        except MemoryError:
            raise
        except Exception as exc:
            raise RuntimeError(f"Failed to export the cleaned PDF: {exc}") from exc

    def validate_pdf(self, output_path: Path) -> PDFInfo:
        """Validate the exported PDF by reopening it."""
        info = PDFValidator.validate_pdf(output_path)
        self.logger.info("Validated output PDF: %s", output_path)
        return info

    def process(
        self,
        options: CleaningOptions,
        progress_callback: ProgressCallback | None = None,
    ) -> CleaningResult:
        """Run the complete processing flow."""
        try:
            self._emit(progress_callback, 5, "Opening PDF")
            PDFValidator.inspect(options.input_path)
            self.open_pdf(options.input_path)

            backup_path: Path | None = None
            if options.create_backup:
                self._emit(progress_callback, 15, "Creating backup")
                backup_path = self.create_backup()

            self._emit(progress_callback, 25, "Deleting selected pages")
            pages_removed = self.delete_pages(options.pages_to_delete)

            links_removed = 0
            if options.remove_links:
                links_removed = self.remove_links(progress_callback)

            annotations_removed = 0
            if options.remove_annotations:
                annotations_removed = self.remove_annotations(progress_callback)

            self._emit(progress_callback, 82, "Exporting cleaned PDF")
            self.export_pdf(options.output_path)

            self._emit(progress_callback, 95, "Validating output PDF")
            output_info = self.validate_pdf(options.output_path)

            self._emit(progress_callback, 100, "Done")
            return CleaningResult(
                output_path=options.output_path,
                backup_path=backup_path,
                pages_removed=pages_removed,
                links_removed=links_removed,
                annotations_removed=annotations_removed,
                output_info=output_info,
            )
        except (ValidationError, PermissionError, MemoryError, RuntimeError):
            self.logger.exception("PDF processing failed")
            raise
        finally:
            self.close()

    def close(self) -> None:
        """Close the currently opened document."""
        if self.doc is not None:
            self.doc.close()
            self.doc = None

    def _require_doc(self) -> fitz.Document:
        if self.doc is None:
            raise RuntimeError("No PDF has been opened.")
        return self.doc

    @staticmethod
    def _emit(callback: ProgressCallback | None, value: int, message: str) -> None:
        if callback:
            callback(value, message)
