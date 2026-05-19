import hashlib
from datetime import datetime

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QByteArray, QBuffer, QIODevice


class ClipboardMonitor(QObject):
    item_captured = Signal(object)  # emits ClipItem

    def __init__(self, db, storage, interval_ms: int = 500):
        super().__init__()
        self._db = db
        self._storage = storage
        self._last_hash: str | None = None
        self._timer = QTimer()
        self._timer.timeout.connect(self._check_clipboard)
        self._timer.setInterval(interval_ms)

    def start(self):
        self._timer.start()

    def stop(self):
        self._timer.stop()

    def _check_clipboard(self):
        clipboard = QApplication.clipboard()
        mime = clipboard.mimeData()

        if mime is None:
            return

        formats = mime.formats()
        if not formats:
            return

        if mime.hasImage():
            self._handle_image(mime)
        elif mime.hasText():
            self._handle_text(mime)

    def _handle_text(self, mime):
        text = mime.text()
        if not text:
            return

        content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
        if content_hash == self._last_hash:
            return
        self._last_hash = content_hash

        # Dedup: bump existing
        if self._db.exists(content_hash):
            self._db.touch_item(content_hash)
            return

        # Preview: first 200 chars, single line
        preview = text[:200].replace("\n", " ").strip()

        from src.models import ClipItem

        item = ClipItem(
            id=0,  # assigned by DB
            type="text",
            content=text,
            image_path=None,
            thumb_path=None,
            preview=preview,
            content_hash=content_hash,
            pinned=False,
            created_at=datetime.now().isoformat(sep=" ", timespec="seconds"),
        )
        item_id = self._db.insert_item(item)
        item.id = item_id
        self.item_captured.emit(item)

    def _handle_image(self, mime):
        qimage = mime.imageData()
        if qimage is None or qimage.isNull():
            return

        # Hash from raw bytes
        ba = QByteArray()
        buf = QBuffer(ba)
        buf.open(QIODevice.OpenModeFlag.WriteOnly)
        qimage.save(buf, "PNG")
        buf.close()

        content_hash = hashlib.sha256(ba.data()).hexdigest()
        if content_hash == self._last_hash:
            return
        self._last_hash = content_hash

        if self._db.exists(content_hash):
            self._db.touch_item(content_hash)
            return

        image_path, thumb_path, preview = self._storage.save_image(qimage)

        from src.models import ClipItem

        item = ClipItem(
            id=0,
            type="image",
            content=None,
            image_path=image_path,
            thumb_path=thumb_path,
            preview=preview,
            content_hash=content_hash,
            pinned=False,
            created_at=datetime.now().isoformat(sep=" ", timespec="seconds"),
        )
        item_id = self._db.insert_item(item)
        item.id = item_id
        self.item_captured.emit(item)
