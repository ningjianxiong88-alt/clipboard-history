from PySide6.QtCore import QObject, QTimer


class CleanupTimer(QObject):
    """Periodically cleans up expired clipboard items."""

    def __init__(self, db, storage, settings, parent=None):
        super().__init__(parent)
        self._db = db
        self._storage = storage
        self._settings = settings
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.run_now)
        self._timer.setInterval(60 * 60 * 1000)  # every 60 minutes

    def start(self):
        self.run_now()  # Clean on startup
        self._timer.start()

    def stop(self):
        self._timer.stop()

    def run_now(self):
        retention_days = self._settings.get_retention_days()
        deleted = self._db.cleanup_old_items(retention_days)
        for item in deleted:
            if item.image_path:
                self._storage.delete_image(item.image_path)
