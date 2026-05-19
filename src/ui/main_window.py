import ctypes
from ctypes import wintypes
from PySide6.QtCore import Qt, Signal, QPoint, QByteArray, QAbstractNativeEventFilter
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QTabWidget,
    QSizeGrip,
    QApplication,
)
from PySide6.QtGui import QMouseEvent, QKeyEvent

from src.database import Database
from src.storage import Storage
from src.settings_manager import SettingsManager
from src.ui.text_tab import TextTab
from src.ui.image_tab import ImageTab

GRIP_SIZE = 6
WM_NCHITTEST = 0x0084

HTLEFT = 10
HTRIGHT = 11
HTTOP = 12
HTTOPLEFT = 13
HTTOPRIGHT = 14
HTBOTTOM = 15
HTBOTTOMLEFT = 16
HTBOTTOMRIGHT = 17
HTCLIENT = 1
HTNOWHERE = 0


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


class ResizeFilter(QAbstractNativeEventFilter):
    """Interceptor for WM_NCHITTEST — lets Windows handle edge resizing natively."""

    def __init__(self, window):
        super().__init__()
        self._window = window

    def nativeEventFilter(self, event_type, message):
        if event_type != b"windows_generic_MSG":
            return False, 0
        msg = ctypes.cast(int(message), ctypes.POINTER(MSG))
        if msg.contents.message != WM_NCHITTEST:
            return False, 0
        # Only intercept for our window
        if msg.contents.hwnd != int(self._window.winId()):
            return False, 0
        x = ctypes.c_short(msg.contents.lParam & 0xFFFF).value
        y = ctypes.c_short((msg.contents.lParam >> 16) & 0xFFFF).value

        g = self._window.frameGeometry()
        left_edge = x < g.x() + GRIP_SIZE
        right_edge = x > g.x() + g.width() - GRIP_SIZE
        top_edge = y < g.y() + GRIP_SIZE
        bottom_edge = y > g.y() + g.height() - GRIP_SIZE

        if top_edge and left_edge:     return True, HTTOPLEFT
        if top_edge and right_edge:    return True, HTTOPRIGHT
        if bottom_edge and left_edge:  return True, HTBOTTOMLEFT
        if bottom_edge and right_edge: return True, HTBOTTOMRIGHT
        if top_edge:                   return True, HTTOP
        if bottom_edge:                return True, HTBOTTOM
        if left_edge:                  return True, HTLEFT
        if right_edge:                 return True, HTRIGHT

        return False, 0


class MainWindow(QWidget):
    on_closed = Signal()

    def __init__(self, db: Database, storage: Storage, settings: SettingsManager):
        super().__init__()
        self._db = db
        self._storage = storage
        self._settings = settings
        self._visible = False
        self._drag_pos: QPoint | None = None
        self._resize_filter: ResizeFilter | None = None

        self._setup_ui()
        self._setup_window()
        self._restore_geometry()

    def _setup_ui(self):
        self.setWindowTitle("历史粘贴板")
        self.setObjectName("mainWindow")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(0)

        self._tabs = QTabWidget()
        self._text_tab = TextTab(self._db, self._storage)
        self._image_tab = ImageTab(self._db, self._storage)
        self._tabs.addTab(self._text_tab, "文字历史")
        self._tabs.addTab(self._image_tab, "图片历史")
        self._tabs.currentChanged.connect(self._on_tab_changed)
        layout.addWidget(self._tabs, 1)

        bottom = QWidget()
        bottom.setFixedHeight(16)
        bottom_layout = QVBoxLayout(bottom)
        bottom_layout.setContentsMargins(0, 0, 0, 0)
        bottom_layout.setAlignment(Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight)
        size_grip = QSizeGrip(bottom)
        bottom_layout.addWidget(size_grip)
        layout.addWidget(bottom)

    def _setup_window(self):
        flags = (
            Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Window
        )
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setMinimumSize(240, 180)
        self.resize(380, 500)

        self._resize_filter = ResizeFilter(self)
        QApplication.instance().installNativeEventFilter(self._resize_filter)

        from src.ui.theme import THEME_QSS
        self.setStyleSheet(THEME_QSS)

    def _restore_geometry(self):
        geom = self._settings.load_window_geometry()
        if geom:
            self.restoreGeometry(geom)
        else:
            self._position_bottom_right()

    def _position_bottom_right(self):
        screen = QApplication.primaryScreen()
        if screen:
            screen_geom = screen.availableGeometry()
            x = screen_geom.right() - self.width() - 40
            y = screen_geom.bottom() - self.height() - 40
            self.move(max(0, x), max(0, y))

    def toggle_visible(self):
        if self._visible and self.isActiveWindow():
            self._hide()
        else:
            self._show()

    def _show(self):
        self._visible = True
        self.refresh_current_tab()
        self.show()
        self.raise_()
        self.activateWindow()

    def _hide(self):
        self._visible = False
        self.on_closed.emit()
        self.hide()

    def is_visible(self) -> bool:
        return self._visible

    def refresh_current_tab(self):
        current = self._tabs.currentIndex()
        if current == 0:
            self._text_tab.refresh()
        else:
            self._image_tab.refresh()

    def save_settings(self):
        self._settings.save_window_geometry(self.saveGeometry())
        self._settings.save_window_pos(self.pos())

    def _on_tab_changed(self, index: int):
        if index == 0:
            self._text_tab.refresh()
        else:
            self._image_tab.refresh()

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key.Key_Escape:
            self._hide()
        else:
            super().keyPressEvent(event)

    def closeEvent(self, event):
        self._hide()
        event.ignore()

    # --- Drag window from top bar ---

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton and event.position().y() < 45:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        self._drag_pos = None
        super().mouseReleaseEvent(event)
