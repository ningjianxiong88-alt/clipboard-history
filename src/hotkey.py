import ctypes
from ctypes import wintypes
from PySide6.QtCore import QObject, Signal, QAbstractNativeEventFilter

MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_ALT = 0x0001
MOD_WIN = 0x0008
WM_HOTKEY = 0x0312

# Prefer Ctrl+Shift+B; fall back to alternatives if it's taken
HOTKEY_OPTIONS = [
    (MOD_CONTROL | MOD_SHIFT, 0x42, "Ctrl+Shift+B"),  # VK_B
    (MOD_CONTROL | MOD_SHIFT, 0x56, "Ctrl+Shift+V"),  # VK_V
    (MOD_CONTROL | MOD_ALT, 0x42, "Ctrl+Alt+B"),      # VK_B
]


class MSG(ctypes.Structure):
    _fields_ = [
        ("hwnd", wintypes.HWND),
        ("message", wintypes.UINT),
        ("wParam", wintypes.WPARAM),
        ("lParam", wintypes.LPARAM),
        ("time", wintypes.DWORD),
        ("pt_x", ctypes.c_long),
        ("pt_y", ctypes.c_long),
    ]


class HotkeyEventFilter(QAbstractNativeEventFilter):
    """Native event filter for WM_HOTKEY. Pure QAbstractNativeEventFilter (no QObject)."""

    def __init__(self, hotkey_id: int, callback):
        super().__init__()
        self._hotkey_id = hotkey_id
        self._callback = callback

    def nativeEventFilter(self, event_type, message):
        if event_type == b"windows_generic_MSG":
            # PySide6 passes message as shiboken6.Shiboken.VoidPtr; convert to int
            msg = ctypes.cast(int(message), ctypes.POINTER(MSG))
            if msg.contents.message == WM_HOTKEY and msg.contents.wParam == self._hotkey_id:
                self._callback()
                return True, 0
        return False, 0


class HotkeyManager(QObject):
    """Windows global hotkey using RegisterHotKey + QAbstractNativeEventFilter."""

    hotkey_pressed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._id = 1
        self._registered = False
        self._hotkey_name = ""
        self._filter: HotkeyEventFilter | None = None

        self._try_register()

    def _try_register(self):
        user32 = ctypes.windll.user32
        for modifiers, vk_code, name in HOTKEY_OPTIONS:
            result = user32.RegisterHotKey(None, self._id, modifiers, vk_code)
            if result != 0:
                self._registered = True
                self._hotkey_name = name
                self._filter = HotkeyEventFilter(self._id, self._on_hotkey)
                return
        # All options failed
        self._registered = False
        self._hotkey_name = ""

    def _on_hotkey(self):
        self.hotkey_pressed.emit()

    def is_registered(self) -> bool:
        return self._registered

    @property
    def hotkey_name(self) -> str:
        return self._hotkey_name

    def install(self):
        """Install the native event filter into QApplication."""
        if self._filter is not None:
            from PySide6.QtWidgets import QApplication
            QApplication.instance().installNativeEventFilter(self._filter)

    def shutdown(self):
        if self._registered:
            ctypes.windll.user32.UnregisterHotKey(None, self._id)
            self._registered = False
