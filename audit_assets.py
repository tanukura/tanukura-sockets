"""Audit the brand assets for the failure modes that matter.

Checks:
  1. assets exist and parse as valid SVG
  2. currentColor substitution produces valid markup
  3. the painted fallback still works when assets are absent
  4. no absolute paths leak into shipped code
"""

from __future__ import annotations

import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PyQt5.QtCore import QByteArray
from PyQt5.QtSvg import QSvgRenderer
from PyQt5.QtWidgets import QApplication

from tanukura import hardware

problems: list[str] = []


def check_assets_exist() -> None:
    for path in (hardware.HANKO_SVG_PATH, hardware.TAIL_SVG_PATH):
        if not path.exists():
            problems.append(f"missing asset: {path}")
        else:
            print(f"  ok: {path.name} ({path.stat().st_size} B)")


def check_svg_parses() -> None:
    for path in (hardware.HANKO_SVG_PATH, hardware.TAIL_SVG_PATH):
        if not path.exists():
            continue
        renderer = QSvgRenderer(str(path))
        if not renderer.isValid():
            problems.append(f"QSvgRenderer rejects {path.name}")
        else:
            print(f"  ok: {path.name} parses, default size {renderer.defaultSize()}")


def check_current_color_substitution() -> None:
    """The tail uses currentColor; substitution must yield valid markup."""
    if not hardware.TAIL_SVG_PATH.exists():
        return
    markup = hardware.TAIL_SVG_PATH.read_text(encoding="utf-8")
    if "currentColor" not in markup:
        problems.append("tail SVG no longer uses currentColor (substitution is dead code)")
        return
    substituted = markup.replace("currentColor", "#D9B978")
    renderer = QSvgRenderer(QByteArray(substituted.encode("utf-8")))
    if not renderer.isValid():
        problems.append("currentColor substitution produced invalid SVG")
    else:
        print("  ok: currentColor -> #D9B978 renders")


def check_fallback() -> None:
    """With assets hidden, the painted fallback must still produce pixels."""
    original_hanko = hardware.HANKO_SVG_PATH
    original_tail = hardware.TAIL_SVG_PATH
    try:
        hardware.HANKO_SVG_PATH = Path("__missing__.svg")
        hardware.TAIL_SVG_PATH = Path("__missing__.svg")

        seal = hardware.HankoSeal(40)
        pixmap = seal.grab()
        if pixmap.isNull() or pixmap.width() != 40:
            problems.append("HankoSeal fallback produced no pixels")
        else:
            print(f"  ok: HankoSeal fallback renders {pixmap.width()}x{pixmap.height()}")

        lockup = hardware.BrandLockup()
        pixmap = lockup.grab()
        if pixmap.isNull():
            problems.append("BrandLockup fallback produced no pixels")
        else:
            print(f"  ok: BrandLockup fallback renders {pixmap.width()}x{pixmap.height()}")
    finally:
        hardware.HANKO_SVG_PATH = original_hanko
        hardware.TAIL_SVG_PATH = original_tail


def check_no_absolute_paths() -> None:
    """Shipped modules must not hardcode a workspace path."""
    root = Path(__file__).resolve().parent
    offenders = []
    for path in root.rglob("*.py"):
        if path.name == "audit_assets.py":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "AppData\\Local\\Tanukura" in text or "AppData/Local/Tanukura" in text:
            offenders.append(path.name)
    if offenders:
        problems.append(f"absolute workspace paths in: {offenders}")
    else:
        print("  ok: no absolute workspace paths in shipped modules")


def main() -> int:
    # QApplication must exist before any QWidget or QSvgRenderer is constructed.
    app = QApplication(sys.argv)
    if app is None:  # pragma: no cover - QApplication never returns None
        return 1

    print("1. assets exist")
    check_assets_exist()
    print("2. SVG parses")
    check_svg_parses()
    print("3. currentColor substitution")
    check_current_color_substitution()
    print("4. painted fallback")
    check_fallback()
    print("5. no absolute paths")
    check_no_absolute_paths()

    if problems:
        print("\nPROBLEMS:")
        for problem in problems:
            print(f"  - {problem}")
        return 1

    print("\nAll asset checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
