"""Main window and worker-thread orchestration."""

from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtCore import QObject, Qt, QThread, Signal, Slot
from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.exporter import CleaningOptions, CleaningResult, PDFCleaner
from core.pdf_loader import PDFLoader
from core.validator import PDFInfo, PDFValidator, PageRangeParser, ValidationError
from services.backup_service import BackupService
from services.settings_service import AppPaths, SettingsService
from ui.dialogs import Dialogs
from ui.preview_widget import PreviewWidget


class DropZone(QFrame):
    """Drag-and-drop target for PDF files."""

    file_dropped = Signal(object)

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("dropZone")
        self.setAcceptDrops(True)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        label = QLabel("Drop PDF Here")
        label.setObjectName("muted")
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label)

    def dragEnterEvent(self, event) -> None:  # type: ignore[override]
        """Accept PDF file drops."""
        urls = event.mimeData().urls()
        if urls and urls[0].toLocalFile().lower().endswith(".pdf"):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event) -> None:  # type: ignore[override]
        """Emit the dropped PDF path."""
        urls = event.mimeData().urls()
        if urls:
            self.file_dropped.emit(Path(urls[0].toLocalFile()))


class PDFWorker(QObject):
    """Process PDFs away from the UI thread."""

    progress = Signal(int, str)
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, options: CleaningOptions, paths: AppPaths) -> None:
        super().__init__()
        self.options = options
        self.paths = paths

    @Slot()
    def run(self) -> None:
        """Execute PDF cleaning."""
        cleaner = PDFCleaner(BackupService(self.paths.backups_dir))
        try:
            result = cleaner.process(self.options, self._emit_progress)
            self.finished.emit(result)
        except MemoryError:
            self.failed.emit("The PDF is too large for available memory. Close other apps and try again.")
        except Exception as exc:
            self.failed.emit(str(exc))

    def _emit_progress(self, value: int, message: str) -> None:
        self.progress.emit(value, message)


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self, paths: AppPaths) -> None:
        super().__init__()
        self.paths = paths
        self.settings = SettingsService(paths.settings_file)
        self.logger = logging.getLogger(__name__)
        self.loader = PDFLoader()
        self.current_info: PDFInfo | None = None
        self.worker_thread: QThread | None = None
        self.worker: PDFWorker | None = None

        self.setWindowTitle("PDF Cleaner Pro")
        self.resize(1180, 760)
        self.setMinimumSize(980, 640)

        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(18, 18, 18, 18)
        root_layout.setSpacing(16)

        left_panel = self._build_control_panel()
        self.preview = PreviewWidget()
        self.preview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        root_layout.addWidget(left_panel, 0)
        root_layout.addWidget(self.preview, 1)

    def _build_control_panel(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName("panel")
        panel.setFixedWidth(390)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel("PDF Cleaner Pro")
        title.setObjectName("title")
        layout.addWidget(title)

        self.drop_zone = DropZone()
        self.drop_zone.file_dropped.connect(self.load_pdf)
        layout.addWidget(self.drop_zone)

        browse_row = QHBoxLayout()
        self.browse_button = QPushButton("Browse")
        self.browse_button.setObjectName("secondary")
        self.browse_button.clicked.connect(self.browse_pdf)
        self.preview_button = QPushButton("Preview")
        self.preview_button.setObjectName("secondary")
        self.preview_button.clicked.connect(self.refresh_preview)
        self.preview_button.setEnabled(False)
        browse_row.addWidget(self.browse_button)
        browse_row.addWidget(self.preview_button)
        layout.addLayout(browse_row)

        info_grid = QGridLayout()
        info_grid.setHorizontalSpacing(10)
        info_grid.setVerticalSpacing(8)
        self.file_label = QLabel("No PDF selected")
        self.file_label.setWordWrap(True)
        self.pages_label = QLabel("-")
        self.size_label = QLabel("-")
        info_grid.addWidget(QLabel("Selected File:"), 0, 0)
        info_grid.addWidget(self.file_label, 0, 1)
        info_grid.addWidget(QLabel("Pages:"), 1, 0)
        info_grid.addWidget(self.pages_label, 1, 1)
        info_grid.addWidget(QLabel("Size:"), 2, 0)
        info_grid.addWidget(self.size_label, 2, 1)
        layout.addLayout(info_grid)

        layout.addWidget(QLabel("Pages To Delete:"))
        self.pages_input = QLineEdit()
        self.pages_input.setPlaceholderText("5,7,10-15")
        layout.addWidget(self.pages_input)

        self.remove_links_check = QCheckBox("Remove Hyperlinks")
        self.remove_links_check.setChecked(True)
        self.remove_annotations_check = QCheckBox("Remove Annotations")
        self.remove_annotations_check.setChecked(True)
        self.create_backup_check = QCheckBox("Create Backup")
        self.create_backup_check.setChecked(True)
        layout.addWidget(self.remove_links_check)
        layout.addWidget(self.remove_annotations_check)
        layout.addWidget(self.create_backup_check)

        layout.addWidget(QLabel("Output File:"))
        output_row = QHBoxLayout()
        self.output_input = QLineEdit()
        self.output_button = QPushButton("Save As")
        self.output_button.setObjectName("secondary")
        self.output_button.clicked.connect(self.choose_output)
        output_row.addWidget(self.output_input)
        output_row.addWidget(self.output_button)
        layout.addLayout(output_row)

        self.process_button = QPushButton("Process PDF")
        self.process_button.setEnabled(False)
        self.process_button.clicked.connect(self.process_pdf)
        layout.addWidget(self.process_button)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        layout.addWidget(QLabel("Processing Logs"))
        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMinimumHeight(150)
        layout.addWidget(self.log_view, 1)
        return panel

    @Slot()
    def browse_pdf(self) -> None:
        """Open a file dialog for selecting a PDF."""
        start_dir = str(self.paths.root)
        file_path, _ = QFileDialog.getOpenFileName(self, "Open PDF", start_dir, "PDF Files (*.pdf)")
        if file_path:
            self.load_pdf(Path(file_path))

    @Slot(object)
    def load_pdf(self, path: Path) -> None:
        """Validate and load a selected PDF."""
        path = Path(path)
        try:
            info = self.loader.inspect(path)
        except ValidationError as exc:
            self.append_log(f"Error: {exc}")
            Dialogs.error(self, "Cannot Open PDF", str(exc))
            return

        self.current_info = info
        self.file_label.setText(info.filename)
        self.pages_label.setText(str(info.page_count))
        self.size_label.setText(info.size_label)
        self.output_input.setText(str(self.paths.output_dir / f"{path.stem}_cleaned.pdf"))
        self.process_button.setEnabled(True)
        self.preview_button.setEnabled(True)
        self.progress.setValue(0)
        self.append_log(f"File opened: {info.filename}")
        self.refresh_preview()

    @Slot()
    def choose_output(self) -> None:
        """Open a Save As dialog for the cleaned PDF."""
        suggested = self.output_input.text().strip() or str(self.paths.output_dir / "cleaned_document.pdf")
        file_path, _ = QFileDialog.getSaveFileName(self, "Save Cleaned PDF", suggested, "PDF Files (*.pdf)")
        if file_path:
            output = Path(file_path)
            if output.suffix.lower() != ".pdf":
                output = output.with_suffix(".pdf")
            self.output_input.setText(str(output))

    @Slot()
    def refresh_preview(self) -> None:
        """Refresh page thumbnails for the selected PDF."""
        if self.current_info is None:
            return
        self.preview.load_pdf(self.current_info.path, self.current_info.page_count)
        self.append_log("Preview loaded with lazy thumbnails")

    @Slot()
    def process_pdf(self) -> None:
        """Validate UI input and start worker-thread processing."""
        if self.current_info is None:
            Dialogs.warning(self, "No PDF Selected", "Open a PDF before processing.")
            return

        try:
            pages = PageRangeParser.parse(self.pages_input.text(), self.current_info.page_count)
            output_path = Path(self.output_input.text().strip())
            PDFValidator.validate_output_path(output_path)
            if output_path.resolve() == self.current_info.path.resolve():
                raise ValidationError("Choose an output file different from the input PDF.")
        except ValidationError as exc:
            self.append_log(f"Error: {exc}")
            Dialogs.error(self, "Invalid Input", str(exc))
            return

        options = CleaningOptions(
            input_path=self.current_info.path,
            output_path=output_path,
            pages_to_delete=pages,
            remove_links=self.remove_links_check.isChecked(),
            remove_annotations=self.remove_annotations_check.isChecked(),
            create_backup=self.create_backup_check.isChecked(),
        )

        self._set_processing(True)
        self.progress.setValue(0)
        self.append_log("Processing started")

        self.worker_thread = QThread(self)
        self.worker = PDFWorker(options, self.paths)
        self.worker.moveToThread(self.worker_thread)
        self.worker_thread.started.connect(self.worker.run)
        self.worker.progress.connect(self.on_worker_progress)
        self.worker.finished.connect(self.on_worker_finished)
        self.worker.failed.connect(self.on_worker_failed)
        self.worker.finished.connect(self.worker_thread.quit)
        self.worker.failed.connect(self.worker_thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.worker.failed.connect(self.worker.deleteLater)
        self.worker_thread.finished.connect(self.worker_thread.deleteLater)
        self.worker_thread.start()

    @Slot(int, str)
    def on_worker_progress(self, value: int, message: str) -> None:
        """Update progress UI from the worker."""
        self.progress.setValue(value)
        self.append_log(message)

    @Slot(object)
    def on_worker_finished(self, result: CleaningResult) -> None:
        """Handle successful processing."""
        self._set_processing(False)
        self.worker = None
        self.worker_thread = None
        backup_text = f"\nBackup: {result.backup_path}" if result.backup_path else ""
        message = (
            f"Cleaned PDF saved to:\n{result.output_path}\n\n"
            f"Pages removed: {result.pages_removed}\n"
            f"Links removed: {result.links_removed}\n"
            f"Annotations removed: {result.annotations_removed}"
            f"{backup_text}"
        )
        self.append_log("Export completed successfully")
        Dialogs.success(self, "PDF Cleaned", message)

    @Slot(str)
    def on_worker_failed(self, message: str) -> None:
        """Handle worker failure."""
        self._set_processing(False)
        self.worker = None
        self.worker_thread = None
        self.append_log(f"Error: {message}")
        Dialogs.error(self, "Processing Failed", message)

    def append_log(self, message: str) -> None:
        """Append a processing log line."""
        self.log_view.append(message)

    def _set_processing(self, processing: bool) -> None:
        self.process_button.setEnabled(not processing and self.current_info is not None)
        self.browse_button.setEnabled(not processing)
        self.preview_button.setEnabled(not processing and self.current_info is not None)
        self.output_button.setEnabled(not processing)
        self.pages_input.setEnabled(not processing)
        self.remove_links_check.setEnabled(not processing)
        self.remove_annotations_check.setEnabled(not processing)
        self.create_backup_check.setEnabled(not processing)
