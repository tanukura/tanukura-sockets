"""Console chrome: top rail, drawer sidebar, status bar."""

from __future__ import annotations

from PyQt5.QtCore import QRectF, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QPainter
from PyQt5.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .hardware import (
    BrandLockup,
    EnsoMark,
    GoldRule,
    HankoSeal,
    PowerKnob,
    StatusLed,
    VacuumTube,
    VuMeter,
)
from .theme import (
    FONT_DISPLAY,
    FONT_MONO,
    LANGUAGE,
    PALETTE,
    RAIL_HEIGHT,
    SIDEBAR_WIDTH,
    STATUS_HEIGHT,
    jp_font,
)


class TopRail(QWidget):
    """Nameplate, hanko, tube navigation, meter, LEDs, knob."""

    tube_selected = pyqtSignal(str)
    language_toggled = pyqtSignal(str)

    TUBES = (
        ("接続", "active"),
        ("弁当", "warm"),
        ("結線", "cold"),
        ("模型", "cold"),
        ("記録", "cold"),
    )

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(RAIL_HEIGHT)
        self.setStyleSheet(f"background: {PALETTE.rail};")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(22, 12, 22, 12)
        layout.setSpacing(10)

        layout.addWidget(BrandLockup())
        layout.addSpacing(6)
        layout.addWidget(HankoSeal(40))
        layout.addSpacing(14)

        self._tubes: dict[str, VacuumTube] = {}
        for label, state in self.TUBES:
            tube = VacuumTube(label, state)
            tube.mousePressEvent = self._make_handler(label)  # type: ignore[method-assign]
            self._tubes[label] = tube
            layout.addWidget(tube)

        layout.addSpacing(14)
        self._meter = VuMeter()
        layout.addWidget(self._meter)

        layout.addSpacing(8)
        layout.addWidget(StatusLed("LINK", PALETTE.jade))
        layout.addWidget(StatusLed("REC", PALETTE.vermilion_hi))

        layout.addStretch(1)

        self._lang_button = QPushButton("EN")
        self._lang_button.setFixedSize(44, 26)
        self._lang_button.setCursor(Qt.PointingHandCursor)
        self._lang_button.setToolTip("swap label language")
        self._lang_button.setStyleSheet(
            f"""
            QPushButton {{
                background: transparent;
                border: 1px solid {PALETTE.gold};
                border-radius: 1px;
                color: {PALETTE.gold_hi};
                font-family: '{FONT_MONO}';
                font-size: 10px;
                letter-spacing: 2px;
                padding: 0;
            }}
            QPushButton:hover {{
                background: {PALETTE.gold_lo};
                color: {PALETTE.ink};
            }}
            """
        )
        self._lang_button.clicked.connect(self._toggle_language)
        layout.addWidget(self._lang_button)

        layout.addSpacing(8)
        layout.addWidget(PowerKnob())

    def _toggle_language(self) -> None:
        mode = LANGUAGE.toggle()
        self._lang_button.setText("JP" if mode == LANGUAGE.JP_PRIMARY else "EN")
        self.language_toggled.emit(mode)

    def _make_handler(self, label: str):
        def handler(event) -> None:
            self.tube_selected.emit(label)

        return handler

    def set_active_tube(self, label: str) -> None:
        for name, tube in self._tubes.items():
            if name == label:
                tube.set_state("active")
            elif tube._state == "active":
                tube.set_state("warm")

    def set_level(self, level: float) -> None:
        self._meter.set_level(level)


class DrawerSidebar(QWidget):
    """Left drawer: enso header, module menu, empty slots, resource footer."""

    module_selected = pyqtSignal(str)
    close_requested = pyqtSignal()

    MODULES = (
        ("SOCKETS", "接続"),
        ("BENTO", "弁当"),
        ("PATCH BAY", "結線"),
        ("MODELS", "模型"),
        ("LOGS", "記録"),
    )

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedWidth(SIDEBAR_WIDTH)
        self.setStyleSheet(f"background: {PALETTE.sidebar};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 18, 16, 14)
        layout.setSpacing(6)

        layout.addWidget(self._build_header())
        layout.addSpacing(10)

        self._items: dict[str, QPushButton] = {}
        self._kanji: dict[str, str] = {}
        for name, kanji in self.MODULES:
            button = self._build_menu_item(name, kanji)
            self._items[name] = button
            self._kanji[name] = kanji
            layout.addWidget(button)

        LANGUAGE.subscribe(self._on_language_change)

        layout.addSpacing(16)
        layout.addWidget(self._section_label("EMPTY SLOTS"))
        layout.addWidget(self._build_empty_slot())
        layout.addWidget(self._build_empty_slot())

        layout.addStretch(1)
        layout.addWidget(self._build_footer())

        self.select("SOCKETS")

    def _build_header(self) -> QWidget:
        header = QFrame()
        header.setStyleSheet(
            f"""
            QFrame {{
                background: transparent;
                border: none;
                border-bottom: 1px solid {PALETTE.hairline};
            }}
            """
        )
        row = QHBoxLayout(header)
        row.setContentsMargins(0, 0, 0, 10)
        row.setSpacing(10)

        row.addWidget(EnsoMark(30))

        text = QVBoxLayout()
        text.setSpacing(1)
        title = QLabel("DRAWER")
        title.setStyleSheet(
            f"color: {PALETTE.gold_hi}; font-family: '{jp_font()}';"
            "font-size: 11px; letter-spacing: 3px;"
        )
        subtitle = QLabel("tanukura-sockets")
        subtitle.setObjectName("MonoGhost")
        text.addWidget(title)
        text.addWidget(subtitle)
        row.addLayout(text)
        row.addStretch(1)

        close = QPushButton("\u2715")
        close.setFixedSize(24, 24)
        close.setCursor(Qt.PointingHandCursor)
        close.setStyleSheet(
            f"""
            QPushButton {{
                background: transparent;
                border: 1px solid {PALETTE.ink_dead};
                border-radius: 1px;
                color: {PALETTE.ink_dim};
                font-size: 10px;
                padding: 0;
            }}
            QPushButton:hover {{
                border-color: {PALETTE.vermilion};
                color: {PALETTE.ink};
            }}
            """
        )
        close.clicked.connect(self.close_requested.emit)
        row.addWidget(close)
        return header

    def _build_menu_item(self, name: str, kanji: str) -> QPushButton:
        button = QPushButton(f"{name}")
        button.setCheckable(True)
        button.setCursor(Qt.PointingHandCursor)
        button.setFixedHeight(38)
        button.setStyleSheet(
            f"""
            QPushButton {{
                background: transparent;
                border: none;
                border-left: 2px solid {PALETTE.ink_dead};
                border-radius: 0;
                color: {PALETTE.ink_dim};
                font-family: '{FONT_DISPLAY}';
                font-size: 11px;
                letter-spacing: 2px;
                text-align: left;
                padding-left: 14px;
            }}
            QPushButton:hover {{
                border-left-color: {PALETTE.gold};
                color: {PALETTE.ink};
            }}
            QPushButton:checked {{
                background: {PALETTE.card_deep};
                border-left: 2px solid {PALETTE.vermilion};
                color: {PALETTE.ink};
            }}
            """
        )
        button.setToolTip(f"{kanji} -- {name.lower()}")
        button.clicked.connect(lambda _checked=False, n=name: self.module_selected.emit(n))
        return button

    def _section_label(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("SectionLabel")
        return label

    def _build_empty_slot(self) -> QLabel:
        slot = QLabel("+ drop module")
        slot.setAlignment(Qt.AlignCenter)
        slot.setFixedHeight(32)
        slot.setStyleSheet(
            f"""
            QLabel {{
                background: transparent;
                border: 1px dashed {PALETTE.hairline};
                border-radius: 1px;
                color: {PALETTE.ink_dead};
                font-family: '{FONT_MONO}';
                font-size: 9px;
                letter-spacing: 1px;
            }}
            """
        )
        return slot

    def _build_footer(self) -> QWidget:
        footer = QWidget()
        column = QVBoxLayout(footer)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(6)

        column.addWidget(GoldRule())

        row = QHBoxLayout()
        cpu = QLabel("CPU 12%")
        cpu.setObjectName("MonoGhost")
        gpu = QLabel("GPU 41%")
        gpu.setObjectName("MonoGhost")
        gpu.setAlignment(Qt.AlignRight)
        row.addWidget(cpu)
        row.addWidget(gpu)
        column.addLayout(row)

        column.addWidget(ResourceBar(0.41))
        return footer

    def select(self, name: str) -> None:
        for key, button in self._items.items():
            button.setChecked(key == name)

    def _on_language_change(self, _mode: str) -> None:
        for name, button in self._items.items():
            kanji = self._kanji[name]
            button.setText(LANGUAGE.primary(name, kanji))


class ResourceBar(QWidget):
    """Thin vermilion utilisation bar for the drawer footer."""

    def __init__(self, fraction: float, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._fraction = max(0.0, min(1.0, fraction))
        self.setFixedHeight(2)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(PALETTE.hairline_soft))
        painter.drawRect(QRectF(0, 0, self.width(), 2))
        painter.setBrush(QColor(PALETTE.vermilion))
        painter.drawRect(QRectF(0, 0, self.width() * self._fraction, 2))


class StatusBar(QWidget):
    """Bottom strip: connection state left, identity right."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(STATUS_HEIGHT)
        self.setStyleSheet(
            f"""
            QWidget {{
                background: {PALETTE.well};
                border-top: 1px solid {PALETTE.hairline};
            }}
            """
        )
        row = QHBoxLayout(self)
        row.setContentsMargins(20, 0, 20, 0)
        row.setSpacing(8)

        dot = QLabel("●")
        dot.setStyleSheet(f"color: {PALETTE.jade}; font-size: 8px;")
        row.addWidget(dot)

        self._status = QLabel("connected / 3 sockets / 1 route")
        self._status.setObjectName("MonoGhost")
        row.addWidget(self._status)
        row.addStretch(1)

        identity = QLabel("tanukura-sockets / v0.0.1")
        identity.setObjectName("MonoGhost")
        row.addWidget(identity)

    def set_status(self, text: str) -> None:
        self._status.setText(text)
