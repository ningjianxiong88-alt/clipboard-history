import sys
import os
import winreg
from PySide6.QtCore import QSettings, QByteArray


class SettingsManager:
    def __init__(self):
        self._settings = QSettings("ClipboardHistory", "ClipboardHistory")

    def value(self, key, default=None, type=None):
        return self._settings.value(key, default, type=type)

    def setValue(self, key, value):
        self._settings.setValue(key, value)

    # --- Retention ---

    def get_retention_days(self) -> int:
        return self._settings.value("retention_days", 3, type=int)

    def set_retention_days(self, days: int):
        self._settings.value("retention_days", days)

    # --- Window geometry ---

    def save_window_geometry(self, geometry: QByteArray):
        self._settings.value("window_geometry", geometry)

    def load_window_geometry(self) -> QByteArray | None:
        val = self._settings.value("window_geometry")
        return val if val else None

    def save_window_pos(self, pos):
        self._settings.value("window_pos", pos)

    def load_window_pos(self):
        return self._settings.value("window_pos")

    # --- Search state ---

    def save_search_state(self, text: str, date_from: str, date_to: str):
        self._settings.value("search_text", text)
        self._settings.value("date_from", date_from)
        self._settings.value("date_to", date_to)

    def load_search_text(self) -> str:
        return self._settings.value("search_text", "", type=str)

    def load_date_from(self) -> str:
        return self._settings.value("date_from", "", type=str)

    def load_date_to(self) -> str:
        return self._settings.value("date_to", "", type=str)

    # --- Auto-start ---

    def is_autostart_enabled(self) -> bool:
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_READ,
            )
            try:
                winreg.QueryValueEx(key, "ClipboardHistory")
                winreg.CloseKey(key)
                return True
            except FileNotFoundError:
                winreg.CloseKey(key)
                return False
        except OSError:
            return False

    def set_autostart(self, enabled: bool):
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_SET_VALUE,
        )
        if enabled:
            exe_path = self._get_exe_path()
            winreg.SetValueEx(
                key, "ClipboardHistory", 0, winreg.REG_SZ, f'"{exe_path}"'
            )
        else:
            try:
                winreg.DeleteValue(key, "ClipboardHistory")
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)

    @staticmethod
    def _get_exe_path() -> str:
        if getattr(sys, "frozen", False):
            return sys.executable
        return os.path.abspath(sys.argv[0])
