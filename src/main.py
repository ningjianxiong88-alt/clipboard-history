import sys
import os

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtCore import QSharedMemory
from PySide6.QtWidgets import QApplication

from src.app import App
from src.ui.main_window import MainWindow
from src.ui.theme import THEME_QSS


def main():
    # Single-instance check
    shared_mem = QSharedMemory("ClipboardHistory_SingleInstance")
    if shared_mem.attach():
        # Another instance is running; show its window and exit
        shared_mem.detach()
        # We can't directly signal the other instance from here,
        # but the shared memory itself signals the user action.
        # A simple approach: just exit; the user can press Ctrl+Shift+V in the running instance.
        sys.exit(0)

    if not shared_mem.create(1):
        sys.exit(0)

    app = QApplication(sys.argv)
    app.setApplicationName("ClipboardHistory")
    app.setOrganizationName("ClipboardHistory")
    app.setQuitOnLastWindowClosed(False)
    app.setStyleSheet(THEME_QSS)

    # Create orchestrator
    clipboard_app = App()

    # Create main window (hidden initially)
    window = MainWindow(
        clipboard_app._db,
        clipboard_app._storage,
        clipboard_app._settings,
    )
    clipboard_app.set_window(window)

    # Start services
    clipboard_app.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
