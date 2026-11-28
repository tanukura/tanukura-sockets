"""Main console window: assembles rail, drawer, bento grid and status bar."""

from __future__ import annotations

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from .cards import EmptySlotCard, IdleSocketCard, PatchBayCard, SocketCard
from .chrome import DrawerSidebar, StatusBar, TopRail
from .hardware import BilingualLabel, GoldRule, SeigaihaBackplate, VerticalLabel
from .logdrawer import LogDrawer
from .theme import GUTTER, LANGUAGE, PALETTE


class WorkspaceHeader(QWidget):
    """Section title with kanji, live counts, filter and actions."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(14)

        row.addWidget(VerticalLabel("接続", PALETTE.vermilion_hi))

        titles = QVBoxLayout()
        titles.setSpacing(2)
        self._title = BilingualLabel(
            "SOCKETS",
            "接続",
            primary_size=20,
            secondary_size=9,
            primary_color=PALETTE.ink,
            secondary_color=PALETTE.ink_faint,
        )
        titles.addWidget(self._title)
        subtitle = QLabel("3 live / 1 idle / 2 empty")
        subtitle.setObjectName("DisplaySub")
        titles.addWidget(subtitle)
        row.addLayout(titles)
        row.addStretch(1)

        self.filter = QLineEdit()
        self.filter.setPlaceholderText("filter sockets...")
        self.filter.setFixedWidth(240)
        self.filter.setFixedHeight(30)
        row.addWidget(self.filter)

        new = QPushButton("+ NEW")
        new.setObjectName("Primary")
        new.setFixedHeight(30)
        new.setCursor(Qt.PointingHandCursor)
        row.addWidget(new)

        run_all = QPushButton("RUN ALL")
        run_all.setFixedHeight(30)
        run_all.setCursor(Qt.PointingHandCursor)
        row.addWidget(run_all)


class BentoGrid(QWidget):
    """Asymmetric bento: wide live socket, narrow idle, tall patch bay."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        grid = QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(GUTTER)
        grid.setVerticalSpacing(GUTTER)

        grid.addWidget(SocketCard("llama-3.3-70b", live=True), 0, 0)
        grid.addWidget(IdleSocketCard("qwen-2.5"), 0, 1)
        grid.addWidget(PatchBayCard(), 0, 2)
        grid.addWidget(EmptySlotCard(), 1, 0)
        grid.addWidget(EmptySlotCard(), 1, 1)

        grid.setColumnStretch(0, 2)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 1)
        grid.setRowStretch(0, 0)
        grid.setRowStretch(1, 0)
        grid.setRowStretch(2, 1)
        grid.setAlignment(Qt.AlignTop)


class TanukuraConsole(QMainWindow):
    """Tanukura Bento Suite v0.0.1 -- sumi-e console."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Tanukura Bento Suite v0.0.1")
        self.resize(1440, 900)
        self.setMinimumSize(1180, 760)

        backplate = SeigaihaBackplate()
        self.setCentralWidget(backplate)

        root = QVBoxLayout(backplate)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.rail = TopRail()
        self.rail.tube_selected.connect(self._on_tube_selected)
        self.rail.language_toggled.connect(self._on_language_toggled)
        root.addWidget(self.rail)
        root.addWidget(GoldRule())

        middle = QHBoxLayout()
        middle.setContentsMargins(0, 0, 0, 0)
        middle.setSpacing(0)

        self.drawer = DrawerSidebar()
        self.drawer.module_selected.connect(self._on_module_selected)
        self.drawer.close_requested.connect(self._toggle_drawer)
        middle.addWidget(self.drawer)

        middle.addWidget(self._build_workspace(), 1)
        root.addLayout(middle, 1)

        self.log_drawer = LogDrawer()
        root.addWidget(self.log_drawer)

        self.status = StatusBar()
        root.addWidget(self.status)

        self._pulse = 0.62
        self._pulse_dir = 1
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick_meter)
        self._timer.start(120)

    def _build_workspace(self) -> QWidget:
        panel = QWidget()
        column = QVBoxLayout(panel)
        column.setContentsMargins(32, 24, 32, 24)
        column.setSpacing(20)

        column.addWidget(WorkspaceHeader())
        column.addWidget(GoldRule())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(BentoGrid())
        column.addWidget(scroll, 1)
        return panel

    def _tick_meter(self) -> None:
        self._pulse += 0.035 * self._pulse_dir
        if self._pulse >= 0.92:
            self._pulse_dir = -1
        elif self._pulse <= 0.34:
            self._pulse_dir = 1
        self.rail.set_level(self._pulse)

    def _on_tube_selected(self, label: str) -> None:
        self.rail.set_active_tube(label)
        self.status.set_status(f"tube engaged / {label}")

    def _on_module_selected(self, name: str) -> None:
        self.drawer.select(name)
        self.status.set_status(f"module / {name.lower()}")
        self.log_drawer.append("info", "drawer", f"module {name.lower()} selected")

    def _on_language_toggled(self, mode: str) -> None:
        label = "kanji primary" if mode == LANGUAGE.JP_PRIMARY else "english primary"
        self.status.set_status(f"language / {label}")
        self.log_drawer.append("debug", "ui", f"label mode -> {label}")

    def _toggle_drawer(self) -> None:
        visible = self.drawer.isVisible()
        self.drawer.setVisible(not visible)
        self.status.set_status("drawer closed" if visible else "drawer open")
