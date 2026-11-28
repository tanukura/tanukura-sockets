"""Smoke test: prove the console wires up and its interactions actually fire."""

from __future__ import annotations

import sys

# The Windows console is cp1252; kanji labels would raise on print.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PyQt5.QtWidgets import QApplication

from tanukura import TanukuraConsole
from tanukura.theme import qss


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(qss())

    console = TanukuraConsole()
    console.show()
    app.processEvents()

    failures: list[str] = []

    # 1. tube switching moves the active state
    console._on_tube_selected("結線")
    states = {name: tube._state for name, tube in console.rail._tubes.items()}
    if states.get("結線") != "active":
        failures.append(f"tube 結線 not active: {states}")
    if states.get("接続") == "active":
        failures.append(f"tube 接続 still active: {states}")
    print("tube states:", states)

    # 2. module selection is exclusive
    console._on_module_selected("MODELS")
    checked = [name for name, button in console.drawer._items.items() if button.isChecked()]
    if checked != ["MODELS"]:
        failures.append(f"module selection not exclusive: {checked}")
    print("checked modules:", checked)

    # 3. drawer toggles both ways
    console._toggle_drawer()
    if console.drawer.isVisible():
        failures.append("drawer did not hide")
    console._toggle_drawer()
    if not console.drawer.isVisible():
        failures.append("drawer did not reappear")
    print("drawer toggle: ok")

    # 4. meter animates and stays in range
    before = console.rail._meter._level
    for _ in range(40):
        console._tick_meter()
    after = console.rail._meter._level
    if not 0.0 <= after <= 1.0:
        failures.append(f"meter out of range: {after}")
    if before == after:
        failures.append("meter did not animate")
    print(f"meter: {before:.3f} -> {after:.3f}")

    # 5. status bar reflects actions
    console._on_tube_selected("記録")
    if "記録" not in console.status._status.text():
        failures.append(f"status not updated: {console.status._status.text()}")
    print("status:", console.status._status.text())

    # 6. log drawer: seeded, appends, filters, clears, collapses
    drawer = console.log_drawer
    seeded = len(drawer._entries)
    if seeded == 0:
        failures.append("log drawer not seeded")
    drawer.append("error", "test", "smoke entry")
    if len(drawer._entries) != seeded + 1:
        failures.append("log append did not register")
    drawer._on_filter("smoke")
    shown = sum(1 for e in drawer._entries if drawer._matches(e))
    if shown != 1:
        failures.append(f"filter matched {shown}, expected 1")
    drawer._on_filter("")
    print(f"log drawer: {seeded} seeded, filter ok")

    drawer.toggle()
    if drawer._expanded:
        failures.append("drawer did not collapse")
    drawer.toggle()
    if not drawer._expanded:
        failures.append("drawer did not expand")
    print("log drawer collapse/expand: ok")

    drawer.clear()
    if drawer._entries:
        failures.append("log clear failed")
    print("log drawer clear: ok")

    # 7. language toggle flips the shared mode
    from tanukura.theme import LANGUAGE

    before_mode = LANGUAGE.mode
    console.rail._toggle_language()
    if LANGUAGE.mode == before_mode:
        failures.append("language toggle did not flip")
    print(f"language: {before_mode} -> {LANGUAGE.mode}")
    console.rail._toggle_language()
    if LANGUAGE.mode != before_mode:
        failures.append("language toggle did not flip back")
    print(f"language restored: {LANGUAGE.mode}")

    # 8. the toggle must reach every label surface, not just the header
    from tanukura.cards import BentoCard

    console.rail._toggle_language()
    app.processEvents()
    sidebar_text = console.drawer._items["SOCKETS"].text()
    if sidebar_text != "接続":
        failures.append(f"sidebar did not switch to kanji: {sidebar_text!r}")
    cards = console.findChildren(BentoCard)
    if not cards:
        failures.append("no bento cards found")
    print(f"sidebar in jp mode: {sidebar_text!r}, cards: {len(cards)}")

    console.rail._toggle_language()
    app.processEvents()
    sidebar_text = console.drawer._items["SOCKETS"].text()
    if sidebar_text != "SOCKETS":
        failures.append(f"sidebar did not switch back: {sidebar_text!r}")
    print(f"sidebar in en mode: {sidebar_text!r}")

    if failures:
        print("\nFAILURES:")
        for failure in failures:
            print(" -", failure)
        return 1

    print("\nAll smoke checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
