"""Application entry point for ASTHA."""

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from config.settings import SETTINGS
from gui.main_window import AsthaMainWindow


def main() -> int:
    """Launch the ASTHA desktop application."""
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName(SETTINGS.app_name)
    app.setApplicationVersion(SETTINGS.version)

    window = AsthaMainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
