"""Custom-painted hardware widgets.

Sumi-e vocabulary: seigaiha wave ground, enso brush circle, tategaki vertical
labels, hanko seal, gold rule. Everything draws with QPainter -- no images.
"""

from __future__ import annotations

import math
from pathlib import Path

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import (
    QBrush,
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)
from PyQt5.QtWidgets import QWidget

from .theme import FONT_DISPLAY, FONT_MONO, LANGUAGE, PALETTE, jp_font


def _c(hex_str: str, alpha: int = 255) -> QColor:
    color = QColor(hex_str)
    color.setAlpha(alpha)
    return color


class SeigaihaBackplate(QWidget):
    """Lacquer ground with a faint seigaiha (wave) pattern and ink vignette."""

    WAVE_RADIUS = 46

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Backplate")

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt API
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect())

        base = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        base.setColorAt(0.0, _c(PALETTE.rail))
        base.setColorAt(1.0, _c(PALETTE.backplate))
        painter.fillRect(rect, QBrush(base))

        self._paint_seigaiha(painter, rect)

        # ink vignette: darker at the edges, like a photographed scroll
        vignette = QRadialGradient(rect.center(), max(rect.width(), rect.height()) * 0.75)
        vignette.setColorAt(0.0, _c("#000000", 0))
        vignette.setColorAt(1.0, _c("#000000", 150))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(vignette))
        painter.drawRect(rect)

    def _paint_seigaiha(self, painter: QPainter, rect: QRectF) -> None:
        """Concentric arcs in a half-drop grid -- the classic wave motif."""
        radius = self.WAVE_RADIUS
        step_x = radius * 2
        step_y = radius
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(_c(PALETTE.gold, 13), 1))

        row = 0
        y = 0.0
        while y < rect.height() + radius:
            offset = radius if row % 2 else 0.0
            x = -step_x + offset
            while x < rect.width() + step_x:
                center = QPointF(x, y)
                for ring in (1.0, 0.72, 0.44):
                    painter.drawEllipse(center, radius * ring, radius * ring)
                x += step_x
            y += step_y
            row += 1


class EnsoMark(QWidget):
    """Hand-drawn ensō brush circle -- imperfect on purpose."""

    def __init__(self, size: int = 34, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._size = size
        self.setFixedSize(size, size)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        s = self._size
        center = QPointF(s / 2, s / 2)
        radius = s * 0.36

        # brush stroke: a tapering arc that overshoots and fades at the tail
        path = QPainterPath()
        start = math.radians(-100)
        sweep = math.radians(320)
        steps = 48
        for index in range(steps + 1):
            t = index / steps
            angle = start + sweep * t
            wobble = 1.0 + 0.035 * math.sin(t * math.pi * 3)
            point = QPointF(
                center.x() + math.cos(angle) * radius * wobble,
                center.y() + math.sin(angle) * radius * wobble,
            )
            if index == 0:
                path.moveTo(point)
            else:
                path.lineTo(point)

        pen = QPen(_c(PALETTE.ink, 225), max(2.6, s * 0.13))
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)

        # dry-brush tail: a short fading flick
        tail = QPainterPath()
        tail.moveTo(center.x() + radius * 0.98, center.y() + radius * 0.18)
        tail.lineTo(center.x() + radius * 1.22, center.y() + radius * 0.42)
        painter.setPen(QPen(_c(PALETTE.ink, 110), max(1.6, s * 0.07), Qt.SolidLine, Qt.RoundCap))
        painter.drawPath(tail)


# Brand assets, copied into this repo's assets/ so the app does not depend on a
# sibling workspace being checked out.
ASSETS_DIR = Path(__file__).resolve().parents[1] / "assets"
HANKO_SVG_PATH = ASSETS_DIR / "tanukura-hanko-only.svg"
TAIL_SVG_PATH = ASSETS_DIR / "tanukura-tail.svg"
WORDMARK_SVG_PATH = ASSETS_DIR / "tanukura-wordmark.svg"


def _load_svg(path: Path, colour: str | None = None):
    """Return a QSvgRenderer for a local asset, or None if unavailable.

    QSvgRenderer does not inherit CSS `currentColor`, so when an asset uses it
    the colour is substituted into the markup before parsing.
    """
    if not path.exists():
        return None
    try:
        from PyQt5.QtCore import QByteArray
        from PyQt5.QtSvg import QSvgRenderer

        if colour is None:
            renderer = QSvgRenderer(str(path))
        else:
            markup = path.read_text(encoding="utf-8").replace("currentColor", colour)
            renderer = QSvgRenderer(QByteArray(markup.encode("utf-8")))
        return renderer if renderer.isValid() else None
    except ImportError:
        return None


class HankoSeal(QWidget):
    """The Tanukura hanko seal, rendered from the canonical SVG asset.

    Falls back to a painted approximation only if the asset is missing, so the
    app still runs on a machine without the workspace checked out.
    """

    def __init__(self, size: int = 40, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._size = size
        self.setFixedSize(size, size)
        self.setAccessibleName("Tanukura hanko seal")
        self.setAccessibleDescription("Vermilion hanko seal bearing the character 狸")
        self._renderer = _load_svg(HANKO_SVG_PATH)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        body = QRectF(0, 0, self._size, self._size)

        if self._renderer is not None:
            self._renderer.render(painter, body)
            return

        # Fallback: painted approximation, used only when the asset is absent.
        s = self._size
        grad = QLinearGradient(body.topLeft(), body.bottomLeft())
        grad.setColorAt(0.0, _c(PALETTE.vermilion_hi))
        grad.setColorAt(1.0, _c(PALETTE.vermilion))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(grad))
        painter.drawRoundedRect(body, s * 0.17, s * 0.17)

        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(_c(PALETTE.ink, 60), 1))
        painter.drawRoundedRect(body.adjusted(2.5, 2.5, -2.5, -2.5), s * 0.13, s * 0.13)

        font = QFont(jp_font())
        font.setPixelSize(int(s * 0.58))
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(_c(PALETTE.ink, 235))
        painter.drawText(body.adjusted(0, 1, 0, 0), Qt.AlignCenter, "狸")


class VerticalLabel(QWidget):
    """Tategaki: characters stacked top-to-bottom, as Japanese UI does."""

    def __init__(self, text: str, color: str = PALETTE.ink_faint, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._chars = list(text)
        self._color = color
        self.setFixedWidth(18)
        self.setFixedHeight(18 * len(self._chars) + 6)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        font = QFont(jp_font())
        font.setPixelSize(13)
        painter.setFont(font)
        painter.setPen(_c(self._color))
        for index, char in enumerate(self._chars):
            painter.drawText(
                QRectF(0, index * 18, self.width(), 18),
                Qt.AlignCenter,
                char,
            )


class BilingualLabel(QWidget):
    """A label that swaps between English-primary and kanji-primary.

    Subscribes to the shared LanguageMode, so flipping the toggle re-renders
    every instance in place -- no rebuild of the widget tree.
    """

    def __init__(
        self,
        english: str,
        kanji: str,
        primary_size: int = 13,
        secondary_size: int = 8,
        primary_color: str = PALETTE.ink,
        secondary_color: str = PALETTE.ink_faint,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._english = english
        self._kanji = kanji
        self._primary_size = primary_size
        self._secondary_size = secondary_size
        self._primary_color = primary_color
        self._secondary_color = secondary_color
        self.setFixedHeight(primary_size + secondary_size + 6)
        LANGUAGE.subscribe(self._on_mode_change)

    def _on_mode_change(self, _mode: str) -> None:
        self.updateGeometry()
        self.update()

    def sizeHint(self):  # noqa: N802 - Qt API
        """Report the natural width so layouts don't truncate the label."""
        from PyQt5.QtCore import QSize
        from PyQt5.QtGui import QFontMetrics

        primary_text = LANGUAGE.primary(self._english, self._kanji)
        secondary_text = LANGUAGE.secondary(self._english, self._kanji)

        primary = QFont(jp_font() if LANGUAGE.is_jp_primary() else FONT_DISPLAY)
        primary.setPixelSize(self._primary_size)
        primary.setBold(True)
        primary.setLetterSpacing(QFont.AbsoluteSpacing, 2)

        secondary = QFont(FONT_MONO if LANGUAGE.is_jp_primary() else jp_font())
        secondary.setPixelSize(self._secondary_size)
        secondary.setLetterSpacing(QFont.AbsoluteSpacing, 1)

        width = max(
            QFontMetrics(primary).horizontalAdvance(primary_text),
            QFontMetrics(secondary).horizontalAdvance(secondary_text),
        )
        return QSize(width + 8, self._primary_size + self._secondary_size + 6)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        primary_text = LANGUAGE.primary(self._english, self._kanji)
        secondary_text = LANGUAGE.secondary(self._english, self._kanji)

        primary = QFont(jp_font() if LANGUAGE.is_jp_primary() else FONT_DISPLAY)
        primary.setPixelSize(self._primary_size)
        primary.setBold(True)
        primary.setLetterSpacing(QFont.AbsoluteSpacing, 2)
        painter.setFont(primary)
        painter.setPen(_c(self._primary_color))
        painter.drawText(
            QRectF(0, 0, self.width(), self._primary_size + 2),
            Qt.AlignLeft | Qt.AlignVCenter,
            primary_text,
        )

        secondary = QFont(FONT_MONO if LANGUAGE.is_jp_primary() else jp_font())
        secondary.setPixelSize(self._secondary_size)
        secondary.setLetterSpacing(QFont.AbsoluteSpacing, 1)
        painter.setFont(secondary)
        painter.setPen(_c(self._secondary_color))
        painter.drawText(
            QRectF(0, self._primary_size + 2, self.width(), self._secondary_size + 2),
            Qt.AlignLeft | Qt.AlignVCenter,
            secondary_text,
        )


class GoldRule(QWidget):
    """A hairline that fades from gold to nothing -- the sumi-e horizon."""

    def __init__(self, horizontal: bool = True, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        if horizontal:
            self.setFixedHeight(1)
        else:
            self.setFixedWidth(1)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        rect = QRectF(self.rect())
        if rect.width() > rect.height():
            grad = QLinearGradient(rect.topLeft(), rect.topRight())
        else:
            grad = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        grad.setColorAt(0.0, _c(PALETTE.gold, 200))
        grad.setColorAt(0.55, _c(PALETTE.gold, 70))
        grad.setColorAt(1.0, _c(PALETTE.gold, 0))
        painter.fillRect(rect, QBrush(grad))


class BrandLockup(QWidget):
    """The Tanukura lockup: tail mark above the wordmark, seal at the right.

    Mirrors the source lockup's hierarchy -- the tail (an eye that is also a git
    graph) sits above the wordmark, with the hanko seal closing the line.
    """

    # Complete Tanukura wordmark (tail crossbar + eye on top forming the T,
    # locked 1:1 over the T-loop and 'anukura' bowls with k ascender: 1008x232 = 4.345:1).
    LOCKUP_WIDTH = 228
    LOCKUP_HEIGHT = 53

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(self.LOCKUP_WIDTH, self.LOCKUP_HEIGHT + 15)
        self.setAccessibleName("Tanukura Bento Suite brand lockup")
        self.setAccessibleDescription("Tanuki git-branch tail forming the T crossbar above the Tanukura wordmark")
        # On the dark #0D0C0A rail, render the tail crossbar in warm cream (#FBF4E8)
        # above the luminous vermilion wordmark.
        self._wordmark = _load_svg(WORDMARK_SVG_PATH, "#FBF4E8")
        self._tail = _load_svg(TAIL_SVG_PATH, "#FBF4E8")

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        if self._wordmark is not None:
            self._wordmark.render(
                painter,
                QRectF(0, 0, self.LOCKUP_WIDTH, self.LOCKUP_HEIGHT),
            )
        else:
            if self._tail is not None:
                self._tail.render(painter, QRectF(0, 0, self.LOCKUP_WIDTH, 30))
            else:
                painter.setPen(QPen(_c(PALETTE.gold), 2))
                painter.drawLine(QPointF(0, 15), QPointF(self.LOCKUP_WIDTH, 15))
            title = QFont(jp_font())
            title.setPixelSize(17)
            title.setBold(True)
            title.setLetterSpacing(QFont.AbsoluteSpacing, 5)
            painter.setFont(title)
            painter.setPen(_c(PALETTE.ink))
            painter.drawText(
                QRectF(0, 32, 220, 22),
                Qt.AlignLeft | Qt.AlignVCenter,
                "TANUKURA",
            )

        sub = QFont(FONT_DISPLAY)
        sub.setPixelSize(7)
        sub.setBold(True)
        sub.setLetterSpacing(QFont.AbsoluteSpacing, 3)
        painter.setFont(sub)
        painter.setPen(_c(PALETTE.ink_mid))
        painter.drawText(
            QRectF(2, self.LOCKUP_HEIGHT + 3, 170, 10),
            Qt.AlignLeft | Qt.AlignVCenter,
            "BENTO SUITE",
        )

        ver = QFont(FONT_MONO)
        ver.setPixelSize(7)
        painter.setFont(ver)
        painter.setPen(_c(PALETTE.ink_faint))
        painter.drawText(
            QRectF(0, self.LOCKUP_HEIGHT + 3, self.LOCKUP_WIDTH, 10),
            Qt.AlignRight | Qt.AlignVCenter,
            "v0.0.1",
        )


class VacuumTube(QWidget):
    """A tube: glass envelope, filament glow, gold base, vertical label."""

    def __init__(self, label: str, state: str = "cold", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._label = label
        self._state = state
        self.setFixedSize(46, 84)
        self.setCursor(Qt.PointingHandCursor)
        LANGUAGE.subscribe(lambda _mode: self.update())

    def set_state(self, state: str) -> None:
        self._state = state
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        cx = self.width() / 2
        glass = QRectF(cx - 14, 4, 28, 46)

        glow_alpha, filament = {
            "active": (190, _c(PALETTE.vermilion_hi)),
            "warm": (80, _c(PALETTE.gold_hi, 120)),
            "cold": (0, _c(PALETTE.ink_dead, 150)),
        }[self._state]

        if glow_alpha:
            halo = QRadialGradient(QPointF(cx, 27), 28)
            halo.setColorAt(0.0, _c(PALETTE.vermilion_hi if self._state == "active" else PALETTE.gold_hi, glow_alpha))
            halo.setColorAt(0.5, _c(PALETTE.vermilion if self._state == "active" else PALETTE.gold, glow_alpha // 3))
            halo.setColorAt(1.0, _c("#000000", 0))
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(halo))
            painter.drawEllipse(QPointF(cx, 27), 28, 26)

        body = QLinearGradient(glass.topLeft(), glass.bottomLeft())
        body.setColorAt(0.0, _c("#1E1C18"))
        body.setColorAt(0.5, _c("#121110"))
        body.setColorAt(1.0, _c("#080807"))
        painter.setBrush(QBrush(body))
        painter.setPen(QPen(_c(PALETTE.hairline_hot if self._state != "cold" else PALETTE.hairline), 1))
        painter.drawRoundedRect(glass, 14, 14)

        sheen = QLinearGradient(glass.topLeft(), glass.topRight())
        sheen.setColorAt(0.0, _c("#FFFFFF", 30))
        sheen.setColorAt(0.4, _c("#FFFFFF", 6))
        sheen.setColorAt(1.0, _c("#FFFFFF", 18))
        painter.setBrush(QBrush(sheen))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(glass, 14, 14)

        pen = QPen(filament, 1.4)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        for offset, top, bottom in ((-6, 16, 38), (0, 12, 42), (6, 16, 38)):
            painter.drawLine(QPointF(cx + offset, top), QPointF(cx + offset, bottom))

        base = QRectF(cx - 14, 44, 28, 7)
        base_grad = QLinearGradient(base.topLeft(), base.bottomLeft())
        if self._state == "cold":
            base_grad.setColorAt(0.0, _c(PALETTE.gold_dim))
            base_grad.setColorAt(1.0, _c("#3A2E1C"))
        else:
            base_grad.setColorAt(0.0, _c(PALETTE.gold_hi))
            base_grad.setColorAt(1.0, _c(PALETTE.gold_lo))
        painter.setBrush(QBrush(base_grad))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(base, 1, 1)

        # tategaki label beneath the tube -- 11px is the legibility floor.
        # In EN-primary mode the kanji is the accent; in JP-primary it is the
        # label itself, so the glyphs get slightly more weight.
        font = QFont(jp_font())
        font.setPixelSize(11)
        painter.setFont(font)
        active = self._state == "active"
        painter.setPen(_c(PALETTE.gold_hi if active else PALETTE.ink_dim))
        for index, char in enumerate(self._label):
            painter.drawText(
                QRectF(0, 54 + index * 12, self.width(), 12),
                Qt.AlignCenter,
                char,
            )


class VuMeter(QWidget):
    """Analogue level meter with a needle that eases toward the target."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(132, 58)
        self._level = 0.62

    def set_level(self, level: float) -> None:
        self._level = max(0.0, min(1.0, level))
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        body = QRectF(0, 0, self.width(), self.height())

        painter.setBrush(_c(PALETTE.inset))
        painter.setPen(QPen(_c(PALETTE.hairline), 1))
        painter.drawRoundedRect(body, 2, 2)

        face = body.adjusted(4, 4, -4, -4)
        painter.setBrush(_c("#0E0C09"))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(face, 1, 1)

        pivot = QPointF(self.width() / 2, 46)
        radius = 36
        arc = QRectF(pivot.x() - radius, pivot.y() - radius, radius * 2, radius * 2)

        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(_c(PALETTE.hairline_hot), 1))
        painter.drawArc(arc, 0, 180 * 16)
        dashed = QPen(_c(PALETTE.gold, 70), 1)
        dashed.setStyle(Qt.DashLine)
        painter.setPen(dashed)
        painter.drawArc(arc, 0, 180 * 16)

        angle = math.radians(180 - self._level * 180)
        tip = QPointF(pivot.x() + math.cos(angle) * 27, pivot.y() - math.sin(angle) * 27)
        painter.setPen(QPen(_c(PALETTE.vermilion_hi), 2.0, Qt.SolidLine, Qt.RoundCap))
        painter.drawLine(pivot, tip)

        painter.setPen(Qt.NoPen)
        painter.setBrush(_c(PALETTE.gold_hi))
        painter.drawEllipse(pivot, 2.4, 2.4)

        font = QFont(FONT_MONO)
        font.setPixelSize(6)
        font.setLetterSpacing(QFont.AbsoluteSpacing, 2)
        painter.setFont(font)
        painter.setPen(_c(PALETTE.ink_faint))
        painter.drawText(QRectF(0, 48, self.width(), 9), Qt.AlignCenter, "LEVEL")


class StatusLed(QWidget):
    """Small indicator with a vertical caption."""

    def __init__(self, caption: str, color: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._caption = caption
        self._color = color
        self.setFixedSize(26, 58)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        cx = self.width() / 2
        cy = 22

        halo = QRadialGradient(QPointF(cx, cy), 11)
        halo.setColorAt(0.0, _c(self._color, 170))
        halo.setColorAt(0.5, _c(self._color, 45))
        halo.setColorAt(1.0, _c(self._color, 0))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(halo))
        painter.drawEllipse(QPointF(cx, cy), 11, 11)

        painter.setBrush(_c(self._color))
        painter.drawEllipse(QPointF(cx, cy), 3, 3)

        font = QFont(FONT_MONO)
        font.setPixelSize(6)
        font.setLetterSpacing(QFont.AbsoluteSpacing, 1)
        painter.setFont(font)
        painter.setPen(_c(self._color, 140))
        painter.drawText(QRectF(0, 38, self.width(), 10), Qt.AlignCenter, self._caption)


class PowerKnob(QWidget):
    """Gold rotary knob, decorative."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(38, 38)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        center = QPointF(self.width() / 2, self.height() / 2)

        ring = QLinearGradient(QPointF(0, 0), QPointF(0, self.height()))
        ring.setColorAt(0.0, _c(PALETTE.gold_dim))
        ring.setColorAt(1.0, _c("#3A2E1C"))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(ring))
        painter.drawEllipse(center, 19, 19)

        painter.setBrush(_c("#0E0C09"))
        painter.setPen(QPen(_c(PALETTE.hairline_hot), 1))
        painter.drawEllipse(center, 14, 14)

        painter.setPen(QPen(_c(PALETTE.gold_hi), 1.6, Qt.SolidLine, Qt.RoundCap))
        painter.drawLine(center, QPointF(center.x(), center.y() - 11))
