#!/usr/bin/env python3
import sys
from pathlib import Path
from PyQt5.QtWidgets import QApplication
from gui import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("py2deb")

    qss = Path(__file__).parent / "style.qss"
    if qss.exists():
        app.setStyleSheet(qss.read_text())

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
