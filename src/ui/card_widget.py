from PySide6.QtCore import Qt, Signal, QTimer, QByteArray, QBuffer, QIODevice, QMimeData, QUrl
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QCheckBox,
    QApplication,
)

from src.models import ClipItem
from src.storage import Storage

PIN_COLOR = "#4A90D9"
PIN_COLOR_INACTIVE = "#374151"  # dark enough to be visible on white
DEL_COLOR = "#6B7280"
DEL_COLOR_HOVER = "#EF4444"


class CardWidget(QFrame):
    copied_to_clipboard = Signal(int)
    deleted = Signal(int)
    pin_toggled = Signal(int, bool)

    def __init__(self, item: ClipItem, storage: Storage, selectable: bool = False):
        super().__init__()
        self._item = item
        self._storage = storage
        self._selectable = selectable
        self._feedback_label: QLabel | None = None

        self.setObjectName("card")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(72 if item.type == "text" else 160)
        self.setMaximumHeight(200)
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(8)

        if self._selectable:
            self._checkbox = QCheckBox()
            self._checkbox.setVisible(False)
            layout.addWidget(self._checkbox)

        preview_layout = QVBoxLayout()
        preview_layout.setSpacing(4)

        if self._item.type == "text":
            self._preview_label = QLabel(self._item.preview)
            self._preview_label.setWordWrap(True)
            self._preview_label.setMaximumHeight(40)
            self._preview_label.setStyleSheet("color: #1A1A2E; font-size: 9pt;")
            preview_layout.addWidget(self._preview_label)
        else:
            self._thumb_label = QLabel()
            self._thumb_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            thumb = self._storage.load_thumbnail(self._item.thumb_path or "")
            if thumb and not thumb.isNull():
                pix = QPixmap.fromImage(thumb).scaled(
                    120, 120, Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                self._thumb_label.setPixmap(pix)
            else:
                self._thumb_label.setText("[图片]")
                self._thumb_label.setStyleSheet("color: #94A3B8; font-size: 10pt;")
            self._thumb_label.setFixedSize(120, 120)
            preview_layout.addWidget(self._thumb_label)

        # Info row
        info_layout = QHBoxLayout()
        info_layout.setSpacing(6)

        type_badge = QLabel("T" if self._item.type == "text" else "图")
        type_badge.setStyleSheet(
            "background: #4A90D9; color: white; border-radius: 3px; "
            "padding: 1px 5px; font-size: 7pt; font-weight: bold;"
        )
        type_badge.setFixedWidth(20)
        type_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_layout.addWidget(type_badge)

        self._time_label = QLabel(self._item.formatted_time())
        self._time_label.setStyleSheet("color: #6B7280; font-size: 8pt;")
        info_layout.addWidget(self._time_label)

        if self._item.pinned:
            pin_mark = QLabel("已置顶")
            pin_mark.setStyleSheet("color: #4A90D9; font-size: 7pt; font-weight: bold;")
            info_layout.addWidget(pin_mark)

        info_layout.addStretch()
        preview_layout.addLayout(info_layout)

        if self._item.type == "text":
            layout.addLayout(preview_layout, 1)
        else:
            layout.addWidget(self._thumb_label)
            layout.addLayout(preview_layout, 1)

        # --- Action buttons ---
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(4)

        pin_text = "取消置顶" if self._item.pinned else "置顶"
        self._pin_btn = QPushButton(pin_text)
        self._pin_btn.setFixedSize(52, 24)
        self._apply_pin_style(self._item.pinned)
        self._pin_btn.clicked.connect(self._on_pin)
        btn_layout.addWidget(self._pin_btn)

        self._del_btn = QPushButton("删除")
        self._del_btn.setFixedSize(52, 24)
        self._del_btn.setStyleSheet(
            f"QPushButton {{ background: transparent; border: 1px solid {DEL_COLOR}; "
            f"color: {DEL_COLOR}; border-radius: 3px; font-size: 9pt; }} "
            f"QPushButton:hover {{ border-color: {DEL_COLOR_HOVER}; color: {DEL_COLOR_HOVER}; }}"
        )
        self._del_btn.clicked.connect(self._on_delete)
        btn_layout.addWidget(self._del_btn)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

    def _apply_pin_style(self, pinned: bool):
        if pinned:
            self._pin_btn.setStyleSheet(
                f"QPushButton {{ background: {PIN_COLOR}; border: none; "
                f"color: white; border-radius: 3px; font-size: 9pt; font-weight: bold; }} "
                f"QPushButton:hover {{ background: #3A7BC8; }}"
            )
        else:
            self._pin_btn.setStyleSheet(
                f"QPushButton {{ background: transparent; border: 1px solid {PIN_COLOR}; "
                f"color: {PIN_COLOR}; border-radius: 3px; font-size: 9pt; }} "
                f"QPushButton:hover {{ background: #E8F0FE; }}"
            )

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and event.position().x() < self.width() - 70:
            self._copy_to_clipboard()
            return
        super().mousePressEvent(event)

    def _copy_to_clipboard(self):
        clipboard = QApplication.clipboard()
        if self._item.type == "text" and self._item.content:
            clipboard.setText(self._item.content)
        elif self._item.type == "image" and self._item.image_path:
            img = self._storage.load_image(self._item.image_path)
            if img and not img.isNull():
                mime = QMimeData()
                mime.setImageData(img)
                # Raw PNG for apps
                ba = QByteArray()
                buf = QBuffer(ba)
                buf.open(QIODevice.OpenModeFlag.WriteOnly)
                img.save(buf, "PNG")
                buf.close()
                mime.setData("image/png", ba)
                # File URL so Windows desktop/Explorer can paste as a file
                mime.setUrls([QUrl.fromLocalFile(self._item.image_path)])
                clipboard.setMimeData(mime)

        # Green flash
        self.setStyleSheet(
            "QFrame#card { background: #F0FDF4; border: 2px solid #22C55E; border-radius: 6px; }"
        )
        QTimer.singleShot(600, self._reset_style)

        # Floating "已复制" badge
        self._show_copy_badge()

        self.copied_to_clipboard.emit(self._item.id)

    def _show_copy_badge(self):
        if self._feedback_label:
            self._feedback_label.deleteLater()
        badge = QLabel("✓ 已复制", self)
        badge.setStyleSheet(
            "background: #22C55E; color: white; border-radius: 6px; "
            "padding: 4px 10px; font-size: 10pt; font-weight: bold;"
        )
        badge.adjustSize()
        # Center the badge over the card
        x = (self.width() - badge.width()) // 2
        y = (self.height() - badge.height()) // 2
        badge.move(x, y)
        badge.show()
        self._feedback_label = badge
        QTimer.singleShot(600, badge.deleteLater)
        QTimer.singleShot(600, lambda: setattr(self, '_feedback_label', None))

    def _reset_style(self):
        self.setStyleSheet("")

    def _on_pin(self):
        new_pinned = not self._item.pinned
        self._item.pinned = new_pinned
        self._pin_btn.setText("取消置顶" if new_pinned else "置顶")
        self._apply_pin_style(new_pinned)
        self.pin_toggled.emit(self._item.id, new_pinned)

    def _on_delete(self):
        self.deleted.emit(self._item.id)

    def set_select_mode(self, enabled: bool, on_changed=None):
        if hasattr(self, "_checkbox"):
            self._checkbox.setVisible(enabled)
            self._checkbox.setChecked(False)
            if on_changed:
                self._checkbox.stateChanged.connect(on_changed)

    def is_checked(self) -> bool:
        if hasattr(self, "_checkbox"):
            return self._checkbox.isChecked()
        return False

    @property
    def item_id(self) -> int:
        return self._item.id

    @property
    def item_type(self) -> str:
        return self._item.type

    @property
    def content_hash(self) -> str:
        return self._item.content_hash
