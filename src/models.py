from dataclasses import dataclass
from datetime import datetime


@dataclass
class ClipItem:
    id: int
    type: str            # 'text' | 'image'
    content: str | None  # full text, None for images
    image_path: str | None
    thumb_path: str | None
    preview: str         # first 200 chars of text, or "WxH size" for images
    content_hash: str    # SHA-256 hex
    pinned: bool
    created_at: str      # ISO timestamp

    def formatted_time(self) -> str:
        """Return a human-readable relative time string."""
        try:
            dt = datetime.fromisoformat(self.created_at)
        except (ValueError, TypeError):
            return self.created_at

        now = datetime.now()
        diff = now - dt
        seconds = diff.total_seconds()

        if seconds < 5:
            return "刚刚"
        elif seconds < 60:
            return f"{int(seconds)}秒前"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            return f"{minutes}分钟前"
        elif seconds < 86400:
            hours = int(seconds // 3600)
            return f"{hours}小时前"
        elif seconds < 2592000:
            days = int(seconds // 86400)
            return f"{days}天前"
        else:
            return dt.strftime("%Y-%m-%d %H:%M")
