"""Bottom log console drawer.

A real drawer: collapsible, drag-resizable, filterable, clearable. Log lines
are colour-coded by level and timestamped. Nothing here talks to a backend --
entries are appended through `append()` so a real source can be plugged in later.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from PyQt5.QtCore import QPoint, QRectF, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QPainter, QPen
from PyQt5.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from .hardware import GoldRule
from .theme import FONT_MONO, PALETTE, jp_font

LEVEL_COLORS = {
    "info": PALETTE.ink_mid,
    "ok": PALETTE.jade,
    "warn": PALETTE.gold_hi,
    "error": PALETTE.vermilion_hi,
    "debug": PALETTE.ink_ghost,
}


@dataclass(frozen=True)
class LogEntry:
    """One log line."""

    stamp: str
    level: str
    source: str
    message: str


class LogLine(QWidget):
    """A single log row: timestamp, level tag, source, message."""

    def __init__(self, entry: LogEntry, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._entry = entry
        self.setFixedHeight(22)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        entry = self._entry
        color = QColor(LEVEL_COLORS.get(entry.level, PALETTE.ink_mid))
        height = 22

        mono = QFont(FONT_MONO)
        mono.setPixelSize(10)
        painter.setFont(mono)

        painter.setPen(QColor(PALETTE.ink_ghost))
        painter.drawText(QRectF(0, 0, 66, height), Qt.AlignLeft | Qt.AlignVCenter, entry.stamp)

        painter.setPen(color)
        painter.drawText(QRectF(70, 0, 54, height), Qt.AlignLeft | Qt.AlignVCenter, entry.level.upper())

        painter.setPen(QColor(PALETTE.ink_faint))
        painter.drawText(QRectF(128, 0, 92, height), Qt.AlignLeft | Qt.AlignVCenter, entry.source)

        painter.setPen(color)
        painter.drawText(
            QRectF(224, 0, self.width() - 224, height),
            Qt.AlignLeft | Qt.AlignVCenter,
            entry.message,
        )


class ResizeHandle(QWidget):
    """Thin grab bar at the drawer's top edge; drag to resize."""

    drag_started = pyqtSignal()
    dragged = pyqtSignal(int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(6)
        self.setCursor(Qt.SizeVerCursor)
        self._origin: QPoint | None = None

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.LeftButton:
            self._origin = event.globalPos()
            self.drag_started.emit()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if self._origin is not None:
            delta = self._origin.y() - event.globalPos().y()
            self.dragged.emit(delta)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        self._origin = None

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(PALETTE.hairline), 1))
        center = self.width() / 2
        for offset in (-14, 0, 14):
            painter.drawLine(
                QRectF(center + offset, 2, 0, 0).topLeft(),
                QRectF(center + offset, 4, 0, 0).topLeft(),
            )


class LogDrawer(QWidget):
    """Collapsible, resizable log console."""

    COLLAPSED_HEIGHT = 32
    MIN_HEIGHT = 110
    MAX_HEIGHT = 380
    DEFAULT_HEIGHT = 168

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._expanded = True
        self._height = self.DEFAULT_HEIGHT
        self._entries: list[LogEntry] = []
        self._filter = ""

        self.setStyleSheet(f"background: {PALETTE.well};")

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._handle = ResizeHandle()
        self._handle.drag_started.connect(self._on_drag_start)
        self._handle.dragged.connect(self._on_dragged)
        root.addWidget(self._handle)

        root.addWidget(self._build_header())
        root.addWidget(GoldRule())

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._scroll.setStyleSheet("border: none;")

        self._body = QWidget()
        self._body_layout = QVBoxLayout(self._body)
        self._body_layout.setContentsMargins(20, 6, 20, 6)
        self._body_layout.setSpacing(0)
        self._body_layout.addStretch(1)
        self._scroll.setWidget(self._body)
        root.addWidget(self._scroll, 1)

        self.setFixedHeight(self._height)
        self._seed()

    def _build_header(self) -> QWidget:
        header = QWidget()
        header.setFixedHeight(30)
        row = QHBoxLayout(header)
        row.setContentsMargins(20, 0, 20, 0)
        row.setSpacing(10)

        title = QLabel("記録  LOG")
        title.setStyleSheet(
            f"color: {PALETTE.gold_hi}; font-family: '{jp_font()}';"
            "font-size: 10px; letter-spacing: 3px;"
        )
        row.addWidget(title)

        self._count = QLabel("0")
        self._count.setObjectName("MonoGhost")
        row.addWidget(self._count)

        row.addStretch(1)

        self._filter_field = QLineEdit()
        self._filter_field.setPlaceholderText("filter...")
        self._filter_field.setFixedWidth(160)
        self._filter_field.setFixedHeight(20)
        self._filter_field.textChanged.connect(self._on_filter)
        row.addWidget(self._filter_field)

        clear = QPushButton("CLEAR")
        clear.setFixedHeight(20)
        clear.setCursor(Qt.PointingHandCursor)
        clear.clicked.connect(self.clear)
        row.addWidget(clear)

        self._toggle = QPushButton("COLLAPSE")
        self._toggle.setFixedHeight(20)
        self._toggle.setCursor(Qt.PointingHandCursor)
        self._toggle.clicked.connect(self.toggle)
        row.addWidget(self._toggle)

        return header

    def _seed(self) -> None:
        """Populate with representative entries so the drawer reads as live."""
        samples = (
            ("info", "socket", "llama-3.3-70b bound on port 8080"),
            ("ok", "patch", "route in.prompt -> out.tokens established"),
            ("debug", "bento", "module 04 manifest parsed (3 sockets)"),
            ("warn", "socket", "qwen-2.5 idle for 14m"),
            ("info", "models", "70B weights resident, 41% VRAM"),
            ("ok", "socket", "response 412ms, 1284 tokens"),
            ("error", "patch", "aux.tools jack unbound"),
            ("debug", "log", "drawer opened"),
        )
        for level, source, message in samples:
            self.append(level, source, message)

    def append(self, level: str, source: str, message: str) -> None:
        stamp = time.strftime("%H:%M:%S")
        entry = LogEntry(stamp, level, source, message)
        self._entries.append(entry)
        if self._matches(entry):
            self._add_line(entry)
        self._update_count()

    def _matches(self, entry: LogEntry) -> bool:
        if not self._filter:
            return True
        needle = self._filter.lower()
        return needle in entry.message.lower() or needle in entry.source.lower()

    def _add_line(self, entry: LogEntry) -> None:
        line = LogLine(entry)
        self._body_layout.insertWidget(self._body_layout.count() - 1, line)
        bar = self._scroll.verticalScrollBar()
        bar.setValue(bar.maximum())

    def _rebuild(self) -> None:
        while self._body_layout.count() > 1:
            item = self._body_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        for entry in self._entries:
            if self._matches(entry):
                self._add_line(entry)
        self._update_count()

    def _update_count(self) -> None:
        shown = sum(1 for entry in self._entries if self._matches(entry))
        self._count.setText(f"{shown}/{len(self._entries)}")

    def _on_filter(self, text: str) -> None:
        self._filter = text
        self._rebuild()

    def clear(self) -> None:
        self._entries.clear()
        self._rebuild()

    def toggle(self) -> None:
        self._expanded = not self._expanded
        if self._expanded:
            self.setFixedHeight(self._height)
            self._scroll.setVisible(True)
            self._handle.setVisible(True)
            self._toggle.setText("COLLAPSE")
        else:
            self.setFixedHeight(self.COLLAPSED_HEIGHT)
            self._scroll.setVisible(False)
            self._handle.setVisible(False)
            self._toggle.setText("EXPAND")

    def _on_drag_start(self) -> None:
        if not self._expanded:
            self.toggle()

    def _on_dragged(self, delta: int) -> None:
        target = self._height + delta
        target = max(self.MIN_HEIGHT, min(self.MAX_HEIGHT, target))
        if target != self._height:
            self._height = target
            self.setFixedHeight(target)
