"""Lazy PDF page thumbnail preview widget."""

from __future__ import annotations

import logging
from collections import OrderedDict
from pathlib import Path

import fitz
from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QIcon, QImage, QPixmap
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QVBoxLayout, QWidget


class PreviewWidget(QWidget):
    """Scrollable, lazy-loaded thumbnail list for large PDFs."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.logger = logging.getLogger(__name__)
        self.pdf_path: Path | None = None
        self.page_count = 0
        self.thumbnail_size = QSize(130, 170)
        self.cache: OrderedDict[int, QIcon] = OrderedDict()
        self.max_cache_items = 80

        self.list_widget = QListWidget()
        self.list_widget.setViewMode(QListWidget.IconMode)
        self.list_widget.setResizeMode(QListWidget.Adjust)
        self.list_widget.setMovement(QListWidget.Static)
        self.list_widget.setIconSize(self.thumbnail_size)
        self.list_widget.setGridSize(QSize(160, 210))
        self.list_widget.verticalScrollBar().valueChanged.connect(self.schedule_visible_render)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.list_widget)

        self.render_timer = QTimer(self)
        self.render_timer.setSingleShot(True)
        self.render_timer.timeout.connect(self.render_visible_pages)

    def clear(self) -> None:
        """Clear the preview list and thumbnail cache."""
        self.pdf_path = None
        self.page_count = 0
        self.cache.clear()
        self.list_widget.clear()

    def load_pdf(self, pdf_path: Path, page_count: int) -> None:
        """Load placeholders and render the first visible thumbnails."""
        self.clear()
        self.pdf_path = pdf_path
        self.page_count = page_count
        placeholder = self._placeholder_icon()
        for index in range(page_count):
            item = QListWidgetItem(placeholder, f"Page {index + 1}")
            item.setTextAlignment(Qt.AlignCenter)
            item.setData(Qt.UserRole, index)
            self.list_widget.addItem(item)
        self.schedule_visible_render()

    def schedule_visible_render(self) -> None:
        """Debounce thumbnail rendering while the user scrolls."""
        self.render_timer.start(120)

    def render_visible_pages(self) -> None:
        """Render thumbnails for visible items and a small buffer around them."""
        if not self.pdf_path or self.page_count == 0:
            return

        visible_indexes = self._visible_indexes()
        if not visible_indexes:
            visible_indexes = list(range(min(self.page_count, 8)))

        buffered = sorted(
            {
                index
                for visible in visible_indexes
                for index in range(max(0, visible - 4), min(self.page_count, visible + 5))
            }
        )

        try:
            with fitz.open(str(self.pdf_path)) as doc:
                for index in buffered:
                    item = self.list_widget.item(index)
                    if item is None:
                        continue
                    item.setIcon(self._get_icon(doc, index))
        except Exception:
            self.logger.exception("Failed to render PDF thumbnails")

    def _visible_indexes(self) -> list[int]:
        viewport = self.list_widget.viewport()
        rect = viewport.rect()
        indexes: set[int] = set()
        step = max(20, self.thumbnail_size.height() // 3)
        for y in range(rect.top(), rect.bottom() + 1, step):
            for x in range(rect.left(), rect.right() + 1, max(20, self.thumbnail_size.width() // 2)):
                item = self.list_widget.itemAt(x, y)
                if item:
                    index = item.data(Qt.UserRole)
                    if isinstance(index, int):
                        indexes.add(index)
        return sorted(indexes)

    def _get_icon(self, doc: fitz.Document, page_index: int) -> QIcon:
        cached = self.cache.get(page_index)
        if cached:
            self.cache.move_to_end(page_index)
            return cached

        page = doc.load_page(page_index)
        zoom = 0.18
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        image = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format_RGB888).copy()
        pixmap = QPixmap.fromImage(image).scaled(
            self.thumbnail_size,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        icon = QIcon(pixmap)
        self.cache[page_index] = icon
        while len(self.cache) > self.max_cache_items:
            self.cache.popitem(last=False)
        return icon

    def _placeholder_icon(self) -> QIcon:
        pixmap = QPixmap(self.thumbnail_size)
        pixmap.fill(Qt.darkGray)
        return QIcon(pixmap)
