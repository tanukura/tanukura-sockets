"""Design tokens for the Tanukura Bento Suite console.

Sumi ink on lacquer, washi paper, vermilion seal, one gold accent.
Restraint is the point: four colours, not twelve.

Every widget pulls from here so the palette retunes in one place.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Palette:
    """Sumi-e console palette: ink, paper, vermilion, gold."""

    # surfaces -- lacquer black, layered like urushi coats
    backplate: str = "#0A0908"
    rail: str = "#0D0C0A"
    sidebar: str = "#0C0B09"
    card: str = "#121110"
    card_deep: str = "#0E0D0B"
    well: str = "#070706"
    inset: str = "#0B0A08"

    # lines -- ink hairlines, warm not blue
    hairline: str = "#26231E"
    hairline_soft: str = "#1E1B17"
    hairline_hot: str = "#2E2A24"

    # gold -- single metallic accent, used sparingly
    gold_hi: str = "#D9B978"
    gold: str = "#A8874E"
    gold_lo: str = "#6B5430"
    gold_dim: str = "#8A7048"

    # ink -- washi paper tones for text
    ink: str = "#F2EBDD"
    ink_mid: str = "#B5AC9C"
    ink_dim: str = "#8A8274"
    ink_faint: str = "#6B6458"
    ink_ghost: str = "#4A453C"
    ink_dead: str = "#332F29"

    # vermilion -- hanko red, the only saturated colour
    vermilion: str = "#B33A28"
    vermilion_hi: str = "#D9533C"

    # muted status tones (desaturated, never neon)
    jade: str = "#6E8F7A"
    indigo: str = "#5A6E8A"


PALETTE = Palette()

# Type stacks. Japanese families are resolved at runtime against what is
# actually installed -- a missing CJK family makes Qt's fallback fault natively.
FONT_DISPLAY = "Bahnschrift"
FONT_MONO = "Consolas"

# Preference order for Japanese glyphs. Yu Mincho is the ideal (a true Mincho),
# but it ships only with some Windows editions; Yu Gothic / MS Gothic are the
# reliable fallbacks.
JP_FONT_CANDIDATES = ("Yu Mincho", "Yu Gothic", "MS Gothic", "Meiryo")


_JP_FONT_CACHE: str | None = None


def resolve_jp_font() -> str:
    """Return the first installed Japanese family, or a safe default.

    Lazy on purpose: QFontDatabase needs a live QApplication, so this must not
    run at import time. Cached after the first successful lookup.
    """
    global _JP_FONT_CACHE
    if _JP_FONT_CACHE is not None:
        return _JP_FONT_CACHE

    from PyQt5.QtGui import QFontDatabase

    installed = set(QFontDatabase().families())
    for candidate in JP_FONT_CANDIDATES:
        if candidate in installed:
            _JP_FONT_CACHE = candidate
            return candidate
    _JP_FONT_CACHE = FONT_DISPLAY
    return _JP_FONT_CACHE


def jp_font() -> str:
    """Alias kept for readability at call sites."""
    return resolve_jp_font()


class LanguageMode:
    """Bilingual label state, shared by every widget that shows a label.

    Two modes:
      EN_PRIMARY -- English is the main label, kanji is the small accent.
      JP_PRIMARY -- kanji is the main label, English is the small accent.

    Widgets register a callback; flipping the mode re-renders them in place.
    """

    EN_PRIMARY = "en"
    JP_PRIMARY = "jp"

    def __init__(self) -> None:
        self._mode = self.EN_PRIMARY
        self._listeners: list = []

    @property
    def mode(self) -> str:
        return self._mode

    def is_jp_primary(self) -> bool:
        return self._mode == self.JP_PRIMARY

    def subscribe(self, callback) -> None:
        self._listeners.append(callback)

    def toggle(self) -> str:
        self._mode = self.JP_PRIMARY if self._mode == self.EN_PRIMARY else self.EN_PRIMARY
        for callback in self._listeners:
            callback(self._mode)
        return self._mode

    def primary(self, english: str, kanji: str) -> str:
        """Return the label that should be rendered large."""
        return kanji if self.is_jp_primary() else english

    def secondary(self, english: str, kanji: str) -> str:
        """Return the label that should be rendered small."""
        return english if self.is_jp_primary() else kanji


LANGUAGE = LanguageMode()

# Metrics
RAIL_HEIGHT = 108
SIDEBAR_WIDTH = 232
STATUS_HEIGHT = 32
CARD_RADIUS = 2
GUTTER = 20


def qss() -> str:
    """Global stylesheet. Widgets opt in via objectName / property selectors."""
    p = PALETTE
    return f"""
    QWidget {{
        background: transparent;
        color: {p.ink_mid};
        font-family: "{FONT_DISPLAY}";
        font-size: 12px;
    }}
    QMainWindow, #Backplate {{
        background: {p.backplate};
    }}
    QLabel#DisplayTitle {{
        color: {p.ink};
        font-family: "{jp_font()}";
        font-size: 20px;
        font-weight: 600;
        letter-spacing: 5px;
    }}
    QLabel#DisplayTitleJp {{
        color: {p.ink};
        font-family: "{jp_font()}";
        font-size: 24px;
        font-weight: 600;
        letter-spacing: 8px;
    }}
    QLabel#DisplaySub {{
        color: {p.ink_faint};
        font-family: "{FONT_MONO}";
        font-size: 9px;
        letter-spacing: 2px;
    }}
    QLabel#SectionLabel {{
        color: {p.ink_ghost};
        font-family: "{FONT_MONO}";
        font-size: 8px;
        letter-spacing: 3px;
    }}
    QLabel#CardTitle {{
        color: {p.ink};
        font-family: "{jp_font()}";
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 2px;
    }}
    QLabel#CardTitleDim {{
        color: {p.ink_mid};
        font-family: "{jp_font()}";
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 2px;
    }}
    QLabel#Mono {{
        color: {p.ink_faint};
        font-family: "{FONT_MONO}";
        font-size: 9px;
        letter-spacing: 1px;
    }}
    QLabel#MonoBright {{
        color: {p.ink_mid};
        font-family: "{FONT_MONO}";
        font-size: 10px;
    }}
    QLabel#MonoGhost {{
        color: {p.ink_ghost};
        font-family: "{FONT_MONO}";
        font-size: 8px;
        letter-spacing: 1px;
    }}
    QLabel#BadgeLive {{
        color: {p.vermilion_hi};
        font-family: "{FONT_MONO}";
        font-size: 8px;
        letter-spacing: 2px;
    }}
    QLabel#BadgeIdle {{
        color: {p.ink_faint};
        font-family: "{FONT_MONO}";
        font-size: 8px;
        letter-spacing: 2px;
    }}
    QPushButton {{
        background: transparent;
        border: 1px solid {p.hairline};
        border-radius: 1px;
        color: {p.ink_dim};
        font-family: "{FONT_DISPLAY}";
        font-size: 9px;
        font-weight: 600;
        letter-spacing: 2px;
        padding: 7px 14px;
    }}
    QPushButton:hover {{
        border-color: {p.gold};
        color: {p.gold_hi};
    }}
    QPushButton:pressed {{
        background: {p.well};
    }}
    QPushButton#Primary {{
        background: transparent;
        border: 1px solid {p.gold};
        color: {p.gold_hi};
    }}
    QPushButton#Primary:hover {{
        background: {p.gold_lo};
        border-color: {p.gold_hi};
        color: {p.ink};
    }}
    QPushButton#Hot {{
        background: transparent;
        border: 1px solid {p.vermilion};
        color: {p.vermilion_hi};
    }}
    QPushButton#Hot:hover {{
        background: {p.vermilion};
        color: {p.ink};
    }}
    QLineEdit {{
        background: transparent;
        border: none;
        border-bottom: 1px solid {p.hairline};
        border-radius: 0;
        color: {p.ink_mid};
        font-family: "{FONT_MONO}";
        font-size: 9px;
        letter-spacing: 1px;
        padding: 6px 2px;
        selection-background-color: {p.vermilion};
    }}
    QLineEdit:focus {{
        border-bottom-color: {p.gold};
    }}
    QScrollArea {{
        border: none;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 6px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background: {p.hairline};
        border-radius: 0;
        min-height: 30px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {p.gold_lo};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    """
