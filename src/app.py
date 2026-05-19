import os
import sys

from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QIcon, QAction
from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMenu

from src.database import Database
from src.storage import Storage
from src.settings_manager import SettingsManager
from src.clipboard_monitor import ClipboardMonitor
from src.cleanup import CleanupTimer
from src.hotkey import HotkeyManager


def get_data_dir() -> str:
    """Return the data directory in the user's Documents folder."""
    documents = os.path.join(os.path.expanduser("~"), "Documents")
    return os.path.join(documents, "ClipboardHistory")


class App(QObject):
    """Main application orchestrator. Wires together all modules."""

    def __init__(self):
        super().__init__()
        self._data_dir = get_data_dir()
        self._settings = SettingsManager()
        self._db = Database(self._data_dir)
        self._storage = Storage(self._data_dir)
        self._monitor = ClipboardMonitor(self._db, self._storage)
        self._cleanup = CleanupTimer(self._db, self._storage, self._settings)
        self._hotkey: HotkeyManager | None = None
        self._tray: QSystemTrayIcon | None = None
        self._window = None  # MainWindow, set later

        # Hook up monitor signal
        self._monitor.item_captured.connect(self._on_item_captured)

    def start(self):
        """Start all background services."""
        self._monitor.start()
        self._cleanup.start()

        # Setup global hotkey
        self._hotkey = HotkeyManager(self)
        self._hotkey.install()
        self._hotkey.hotkey_pressed.connect(self._toggle_window)

        # Setup system tray
        self._setup_tray()

        # Show window on first launch
        first_run = self._settings.value("first_run", True, type=bool)
        if first_run:
            self._settings.setValue("first_run", False)
            self._toggle_window()

        if not self._hotkey.is_registered():
            self._tray.showMessage(
                "热键注册失败",
                "所有快捷键组合均被占用，请通过托盘图标打开面板",
                QSystemTrayIcon.MessageIcon.Warning,
            )

    def set_window(self, window):
        """Register the main window for show/hide control."""
        self._window = window
        self._window.on_closed.connect(self._on_window_closed)

    def _setup_tray(self):
        icon_path = self._find_icon()
        self._tray = QSystemTrayIcon(self)
        if os.path.isfile(icon_path):
            self._tray.setIcon(QIcon(icon_path))
        hotkey = self._hotkey.hotkey_name if self._hotkey and self._hotkey.is_registered() else ""
        self._tray.setToolTip(f"历史粘贴板 — {hotkey}" if hotkey else "历史粘贴板")

        menu = QMenu()
        show_action = QAction("打开面板", menu)
        show_action.triggered.connect(self._toggle_window)

        retention_menu = QMenu("存储时长", menu)
        for days, label in [(1, "1天"), (3, "3天"), (5, "5天"), (30, "30天")]:
            action = QAction(label, retention_menu)
            action.setCheckable(True)
            action.setChecked(self._settings.get_retention_days() == days)
            action.triggered.connect(
                lambda checked, d=days: self._set_retention(d)
            )
            retention_menu.addAction(action)

        autostart_action = QAction("开机自启", menu)
        autostart_action.setCheckable(True)
        autostart_action.setChecked(self._settings.is_autostart_enabled())
        autostart_action.triggered.connect(self._toggle_autostart)

        quit_action = QAction("退出", menu)
        quit_action.triggered.connect(self._quit)

        menu.addMenu(retention_menu)
        menu.addAction(autostart_action)
        menu.addSeparator()
        menu.addAction(show_action)
        menu.addSeparator()
        menu.addAction(quit_action)

        self._tray.setContextMenu(menu)
        self._tray.activated.connect(self._on_tray_activated)
        self._tray.show()

    def _find_icon(self) -> str:
        """Find app.png or app.ico in various possible locations."""
        for name in ("app.png", "app.ico"):
            candidates = [
                os.path.join(os.path.dirname(sys.argv[0]), "resources", name),
                os.path.join(
                    os.path.dirname(os.path.abspath(__file__)),
                    "..", "resources", name,
                ),
            ]
            if getattr(sys, "frozen", False):
                candidates.insert(
                    0, os.path.join(sys._MEIPASS, "resources", name)
                )
            for path in candidates:
                if os.path.isfile(path):
                    return path
        return ""

    def _toggle_window(self):
        if self._window is None:
            return
        self._window.toggle_visible()

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._toggle_window()

    def _on_window_closed(self):
        """Called when window is hidden (not Quit). Save geometry."""
        if self._window:
            self._settings.save_window_geometry(self._window.saveGeometry())
            self._settings.save_window_pos(self._window.pos())

    def _on_item_captured(self, item):
        """Refresh the UI when a new clipboard item is captured."""
        if self._window and self._window.is_visible():
            self._window.refresh_current_tab()

    def _set_retention(self, days: int):
        self._settings.set_retention_days(days)
        self._cleanup.run_now()

    def _toggle_autostart(self, enabled: bool):
        self._settings.set_autostart(enabled)

    def _quit(self):
        self._monitor.stop()
        self._cleanup.stop()
        if self._hotkey:
            self._hotkey.shutdown()
        if self._window:
            self._window.save_settings()
        self._db.close()
        QApplication.quit()
