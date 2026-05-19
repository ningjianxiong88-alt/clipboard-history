import os
import uuid
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage


class Storage:
    def __init__(self, data_dir: str):
        self._images_dir = os.path.join(data_dir, "images")
        os.makedirs(self._images_dir, exist_ok=True)

    @property
    def images_dir(self) -> str:
        return self._images_dir

    def save_image(self, qimage: QImage) -> tuple[str, str, str]:
        """
        Save original image + thumbnail as PNG.
        Returns (image_path, thumb_path, preview_string).
        preview_string format: "PNG WxH size"
        """
        # Ensure format
        if qimage.format() != QImage.Format_ARGB32:
            qimage = qimage.convertToFormat(QImage.Format_ARGB32)

        uid = uuid.uuid4().hex
        filename = f"{uid}.png"
        thumb_filename = f"{uid}_thumb.png"

        image_path = os.path.join(self._images_dir, filename)
        thumb_path = os.path.join(self._images_dir, thumb_filename)

        # Save original (lossless PNG)
        qimage.save(image_path, "PNG", 100)

        # Generate thumbnail
        thumb = qimage.scaled(
            200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        thumb.save(thumb_path, "PNG", 100)

        # Build preview string
        file_size = os.path.getsize(image_path)
        size_str = self._format_size(file_size)
        preview = f"图片 {qimage.width()}×{qimage.height()} {size_str}"

        return image_path, thumb_path, preview

    def delete_image(self, image_path: str):
        """Remove original and thumbnail files from disk. Silently skips if missing."""
        if image_path and os.path.isfile(image_path):
            os.remove(image_path)
        if image_path:
            thumb_path = self._thumb_path_for(image_path)
            if os.path.isfile(thumb_path):
                os.remove(thumb_path)

    def load_image(self, image_path: str) -> QImage | None:
        """Load an image from disk. Returns None if not found."""
        if image_path and os.path.isfile(image_path):
            img = QImage(image_path)
            if not img.isNull():
                return img
        return None

    def load_thumbnail(self, thumb_path: str) -> QImage | None:
        """Load a thumbnail from disk. Returns None if not found."""
        if thumb_path and os.path.isfile(thumb_path):
            img = QImage(thumb_path)
            if not img.isNull():
                return img
        return None

    @staticmethod
    def _thumb_path_for(image_path: str) -> str:
        base, ext = os.path.splitext(image_path)
        return f"{base}_thumb{ext}"

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        if size_bytes < 1024:
            return f"{size_bytes}B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f}KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f}MB"
