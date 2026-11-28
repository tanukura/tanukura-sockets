#!/usr/bin/env python3
"""Tanukura Bento Suite v0.0.1 — entry point.

Usage:
    python main.py            # launch the console
    python main.py --shot out.png   # render one frame to PNG and exit
"""

from __future__ import annotations

import sys

from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QApplication

from tanukura import TanukuraConsole
from tanukura.hardware import HANKO_SVG_PATH
from tanukura.theme import LANGUAGE, qss


def main(argv: list[str]) -> int:
    app = QApplication(argv)
    app.setStyle("Fusion")
    app.setStyleSheet(qss())
    if HANKO_SVG_PATH.is_file():
        app.setWindowIcon(QIcon(str(HANKO_SVG_PATH)))

    console = TanukuraConsole()

    if "--lang" in argv:
        wanted = argv[argv.index("--lang") + 1].lower()
        if wanted == "jp" and not LANGUAGE.is_jp_primary():
            console.rail._toggle_language()

    console.show()

    if "--shot" in argv:
        target = argv[argv.index("--shot") + 1]

        def capture() -> None:
            console.grab().save(target)
            app.quit()

        QTimer.singleShot(600, capture)

    return app.exec_()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
