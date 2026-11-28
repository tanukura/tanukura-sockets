"""Bento module cards.

`BentoCard` owns the shared chrome (frame, gold rule, header, hairline).
Subclasses only supply their body -- adding a module stays a small job.
"""

from __future__ import annotations

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PyQt5.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .hardware import BilingualLabel, EnsoMark, GoldRule, VerticalLabel
from .theme import CARD_RADIUS, FONT_MONO, LANGUAGE, PALETTE, jp_font


def _c(hex_str: str, alpha: int = 255) -> QColor:
    color = QColor(hex_str)
    color.setAlpha(alpha)
    return color


class BentoCard(QFrame):
    """Base card: gold rule, header row, hairline, body slot."""

    def __init__(
        self,
        title: str,
        kanji: str = "",
        accent: str = PALETTE.hairline_hot,
        badge: str = "",
        badge_style: str = "BadgeIdle",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._accent = accent
        self.setObjectName("BentoCard")
        self.setStyleSheet(
            f"""
            QFrame#BentoCard {{
                background: {PALETTE.card};
                border: 1px solid {PALETTE.hairline_hot};
                border-radius: {CARD_RADIUS}px;
            }}
            """
        )

        self._root = QVBoxLayout(self)
        self._root.setContentsMargins(18, 14, 18, 14)
        self._root.setSpacing(9)

        header = QHBoxLayout()
        header.setSpacing(9)

        # The vertical kanji is an accent for EN-primary mode only. In
        # JP-primary mode the kanji *is* the title, so showing it twice is
        # redundant -- hide the accent instead.
        self._mark: VerticalLabel | None = None
        if kanji:
            self._mark = VerticalLabel(kanji, accent)
            header.addWidget(self._mark, 0, Qt.AlignTop)
            LANGUAGE.subscribe(self._on_language_change)

        self._title = BilingualLabel(
            title,
            kanji or title,
            primary_size=12,
            secondary_size=8,
            primary_color=PALETTE.ink,
            secondary_color=PALETTE.ink_faint,
        )
        header.addWidget(self._title, 0, Qt.AlignTop)
        header.addStretch(1)

        self._badge = QLabel(badge)
        self._badge.setObjectName(badge_style)
        header.addWidget(self._badge)

        self._root.addLayout(header)
        self._root.addWidget(GoldRule())

        # apply the current mode immediately, not just on the next toggle
        self._on_language_change(LANGUAGE.mode)

        self._body = QVBoxLayout()
        self._body.setSpacing(5)
        self._root.addLayout(self._body, 1)

    def body(self) -> QVBoxLayout:
        return self._body

    def _on_language_change(self, _mode: str) -> None:
        if self._mark is not None:
            self._mark.setVisible(not LANGUAGE.is_jp_primary())

    def paintEvent(self, event) -> None:  # noqa: N802
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        stripe = QRectF(0, 0, self.width(), 2)
        grad = QLinearGradient(stripe.topLeft(), stripe.topRight())
        grad.setColorAt(0.0, _c(self._accent))
        grad.setColorAt(0.7, _c(self._accent, 30))
        grad.setColorAt(1.0, _c(self._accent, 0))
        painter.setPen(Qt.NoPen)
        painter.setBrush(grad)
        painter.drawRect(stripe)


class SocketCard(BentoCard):
    """Live socket: prompt/response transcript, metrics, action row."""

    def __init__(self, model: str, live: bool = True, parent: QWidget | None = None) -> None:
        accent = PALETTE.vermilion if live else PALETTE.ink_dead
        super().__init__(
            f"SOCKET · {model}",
            kanji="接",
            accent=accent,
            badge="LIVE" if live else "IDLE",
            badge_style="BadgeLive" if live else "BadgeIdle",
            parent=parent,
        )
        self._build()

    def _build(self) -> None:
        body = self.body()

        prompt_tag = QLabel("› prompt")
        prompt_tag.setObjectName("Mono")
        body.addWidget(prompt_tag)

        prompt = QLabel("summarise the bento manifest for module 04")
        prompt.setObjectName("MonoBright")
        prompt.setWordWrap(True)
        body.addWidget(prompt)

        body.addSpacing(4)

        response_tag = QLabel("‹ response")
        response_tag.setObjectName("Mono")
        body.addWidget(response_tag)

        response = QLabel(
            "Module 04 declares 3 sockets, 1 patch route,\n"
            "and a 70B model binding on port 8080."
        )
        response.setObjectName("MonoBright")
        response.setStyleSheet(f"color: {PALETTE.ink_dim};")
        body.addWidget(response)

        body.addSpacing(8)

        metrics = QHBoxLayout()
        metrics.setSpacing(28)
        for text in ("TOKENS 1,284", "LATENCY 412ms", "COST $0.004"):
            label = QLabel(text)
            label.setObjectName("MonoGhost")
            metrics.addWidget(label)
        metrics.addStretch(1)
        body.addLayout(metrics)

        self._meter = LoadMeter()
        body.addWidget(self._meter)

        body.addSpacing(10)

        actions = QHBoxLayout()
        actions.setSpacing(10)
        rerun = QPushButton("RE-RUN")
        rerun.setObjectName("Hot")
        rerun.setCursor(Qt.PointingHandCursor)
        pin = QPushButton("PIN")
        pin.setCursor(Qt.PointingHandCursor)
        actions.addWidget(rerun)
        actions.addWidget(pin)
        actions.addStretch(1)
        body.addLayout(actions)


class LoadMeter(QWidget):
    """Thin vermilion load bar."""

    def __init__(self, fraction: float = 0.63, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._fraction = fraction
        self.setFixedHeight(3)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setPen(Qt.NoPen)
        painter.setBrush(_c(PALETTE.hairline_soft))
        painter.drawRect(QRectF(0, 0, self.width(), 3))
        painter.setBrush(_c(PALETTE.vermilion))
        painter.drawRect(QRectF(0, 0, self.width() * self._fraction, 3))


class IdleSocketCard(BentoCard):
    """Idle socket: sparkline of recent traffic plus a wake action."""

    def __init__(self, model: str, parent: QWidget | None = None) -> None:
        super().__init__(
            f"SOCKET · {model}",
            kanji="休",
            accent=PALETTE.ink_dead,
            badge="IDLE",
            parent=parent,
        )
        body = self.body()

        note = QLabel("no traffic in 14m")
        note.setObjectName("Mono")
        body.addWidget(note)

        self._spark = Sparkline()
        self._spark.setFixedHeight(104)
        body.addWidget(self._spark)
        body.addStretch(1)

        meta = QLabel("CTX 8k · TEMP 0.7")
        meta.setObjectName("MonoGhost")
        body.addWidget(meta)

        wake = QPushButton("WAKE")
        wake.setCursor(Qt.PointingHandCursor)
        body.addWidget(wake)


class Sparkline(QWidget):
    """Ink-brush traffic trace inside a recessed well."""

    SAMPLES = (0.18, 0.42, 0.30, 0.72, 0.55, 0.88, 0.64, 0.80, 0.48, 0.66, 0.38, 0.52)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(90)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        well = QRectF(0, 0, self.width(), self.height())
        painter.setBrush(_c(PALETTE.inset))
        painter.setPen(QPen(_c(PALETTE.hairline_soft), 1))
        painter.drawRect(well)

        inner = well.adjusted(10, 10, -10, -10)
        step = inner.width() / (len(self.SAMPLES) - 1)
        path = QPainterPath()
        for index, sample in enumerate(self.SAMPLES):
            point = QPointF(inner.left() + index * step, inner.bottom() - sample * inner.height())
            if index == 0:
                path.moveTo(point)
            else:
                path.lineTo(point)

        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(_c(PALETTE.indigo, 200), 1.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.drawPath(path)


class PatchBayCard(BentoCard):
    """Patch bay: jack sockets, a live route, and route actions."""

    JACKS = (
        ("in · prompt", PALETTE.vermilion_hi, True),
        ("out · tokens", PALETTE.indigo, True),
        ("aux · tools", PALETTE.ink_dead, False),
    )

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__("PATCH BAY", kanji="結", accent=PALETTE.gold, parent=parent)
        body = self.body()

        for caption, color, connected in self.JACKS:
            body.addWidget(JackRow(caption, color, connected))

        body.addStretch(1)

        routes = QLabel("ROUTES 1 · DROPPED 0")
        routes.setObjectName("MonoGhost")
        body.addWidget(routes)

        add = QPushButton("+ PATCH")
        add.setCursor(Qt.PointingHandCursor)
        body.addWidget(add)

        trace = QPushButton("TRACE")
        trace.setCursor(Qt.PointingHandCursor)
        body.addWidget(trace)


class JackRow(QWidget):
    """A jack socket with its label, drawn as a physical connector."""

    def __init__(self, caption: str, color: str, connected: bool, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._caption = caption
        self._color = color
        self._connected = connected
        self.setFixedHeight(28)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        center = QPointF(14, self.height() / 2)

        painter.setBrush(_c(PALETTE.inset))
        painter.setPen(QPen(_c(PALETTE.gold if self._connected else PALETTE.ink_dead), 1.4))
        painter.drawEllipse(center, 6, 6)

        if self._connected:
            painter.setPen(Qt.NoPen)
            painter.setBrush(_c(self._color))
            painter.drawEllipse(center, 2.2, 2.2)

        font = QFont(FONT_MONO)
        font.setPixelSize(9)
        painter.setFont(font)
        painter.setPen(_c(PALETTE.ink_mid if self._connected else PALETTE.ink_faint))
        painter.drawText(
            QRectF(28, 0, self.width() - 28, self.height()),
            Qt.AlignLeft | Qt.AlignVCenter,
            self._caption,
        )


class EmptySlotCard(QFrame):
    """Dashed drop target marked with an ensō -- the empty circle."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(132)
        self.setStyleSheet(
            f"""
            QFrame {{
                background: transparent;
                border: 1px dashed {PALETTE.hairline};
                border-radius: {CARD_RADIUS}px;
            }}
            """
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(2)
        layout.addStretch(1)

        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(EnsoMark(38))
        row.addStretch(1)
        layout.addLayout(row)

        title = QLabel("空")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            f"color: {PALETTE.ink_ghost}; font-family: '{jp_font()}';"
            "font-size: 15px; letter-spacing: 2px;"
        )
        layout.addWidget(title)

        hint = QLabel("drop a module here")
        hint.setAlignment(Qt.AlignCenter)
        hint.setObjectName("MonoGhost")
        hint.setStyleSheet(f"color: {PALETTE.ink_dead};")
        layout.addWidget(hint)
        layout.addStretch(1)
