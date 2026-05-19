import sqlite3
import os
from datetime import datetime, timedelta
from src.models import ClipItem


class Database:
    def __init__(self, db_dir: str):
        os.makedirs(db_dir, exist_ok=True)
        self._db_path = os.path.join(db_dir, "clipboard.db")
        self._conn = sqlite3.connect(
            self._db_path,
            check_same_thread=False,
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._create_schema()

    def _create_schema(self):
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                type          TEXT NOT NULL CHECK(type IN ('text', 'image')),
                content       TEXT,
                image_path    TEXT,
                thumb_path    TEXT,
                preview       TEXT NOT NULL,
                content_hash  TEXT NOT NULL,
                pinned        INTEGER NOT NULL DEFAULT 0,
                created_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            )
            """
        )
        self._conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_items_hash ON items(content_hash)"
        )
        self._conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_items_type_created ON items(type, created_at DESC)"
        )
        self._conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_items_pinned ON items(pinned, created_at DESC)"
        )
        self._conn.commit()

    # --- Write operations ---

    def insert_item(self, item: ClipItem) -> int:
        cursor = self._conn.execute(
            """
            INSERT INTO items (type, content, image_path, thumb_path, preview,
                               content_hash, pinned, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item.type,
                item.content,
                item.image_path,
                item.thumb_path,
                item.preview,
                item.content_hash,
                1 if item.pinned else 0,
                item.created_at,
            ),
        )
        self._conn.commit()
        return cursor.lastrowid

    def touch_item(self, content_hash: str) -> bool:
        """Update created_at to NOW for an existing item (bump to top)."""
        cursor = self._conn.execute(
            "UPDATE items SET created_at = datetime('now', 'localtime') WHERE content_hash = ?",
            (content_hash,),
        )
        self._conn.commit()
        return cursor.rowcount > 0

    def exists(self, content_hash: str) -> bool:
        row = self._conn.execute(
            "SELECT 1 FROM items WHERE content_hash = ?", (content_hash,)
        ).fetchone()
        return row is not None

    def delete_item(self, item_id: int) -> ClipItem | None:
        """Delete an item and return it (so caller can clean up image files)."""
        row = self._conn.execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()
        if row is None:
            return None
        self._conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        self._conn.commit()
        return self._row_to_item(row)

    def delete_items(self, item_ids: list[int]) -> list[ClipItem]:
        """Batch delete. Returns list of deleted items for file cleanup."""
        items = []
        for item_id in item_ids:
            row = self._conn.execute(
                "SELECT * FROM items WHERE id = ?", (item_id,)
            ).fetchone()
            if row:
                items.append(self._row_to_item(row))
                self._conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        self._conn.commit()
        return items

    def set_pinned(self, item_id: int, pinned: bool):
        self._conn.execute(
            "UPDATE items SET pinned = ? WHERE id = ?",
            (1 if pinned else 0, item_id),
        )
        self._conn.commit()

    def cleanup_old_items(self, retention_days: int) -> list[ClipItem]:
        """Delete items older than retention_days. Returns deleted items for file cleanup."""
        cutoff = (datetime.now() - timedelta(days=retention_days)).isoformat(
            sep=" ", timespec="seconds"
        )
        rows = self._conn.execute(
            "SELECT * FROM items WHERE created_at < ? AND pinned = 0", (cutoff,)
        ).fetchall()
        items = [self._row_to_item(r) for r in rows]
        if items:
            ids = [i.id for i in items]
            placeholders = ",".join("?" for _ in ids)
            self._conn.execute(
                f"DELETE FROM items WHERE id IN ({placeholders})", ids
            )
            self._conn.commit()
        return items

    # --- Read operations ---

    def get_items(
        self,
        item_type: str,
        search_text: str = "",
        date_from: str | None = None,
        date_to: str | None = None,
        limit: int = 200,
        offset: int = 0,
    ) -> list[ClipItem]:
        query = "SELECT * FROM items WHERE type = ?"
        params: list = [item_type]

        if search_text:
            query += " AND content LIKE ?"
            params.append(f"%{search_text}%")

        if date_from:
            query += " AND created_at >= ?"
            params.append(date_from)

        if date_to:
            query += " AND created_at <= ?"
            params.append(date_to + " 23:59:59")

        query += " ORDER BY pinned DESC, created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        rows = self._conn.execute(query, params).fetchall()
        return [self._row_to_item(r) for r in rows]

    def get_item_count(
        self,
        item_type: str,
        search_text: str = "",
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> int:
        query = "SELECT COUNT(*) FROM items WHERE type = ?"
        params: list = [item_type]

        if search_text:
            query += " AND content LIKE ?"
            params.append(f"%{search_text}%")

        if date_from:
            query += " AND created_at >= ?"
            params.append(date_from)

        if date_to:
            query += " AND created_at <= ?"
            params.append(date_to + " 23:59:59")

        row = self._conn.execute(query, params).fetchone()
        return row[0] if row else 0

    def get_image_paths(self) -> list[tuple[str, str]]:
        """Return all (image_path, thumb_path) pairs for file management."""
        rows = self._conn.execute(
            "SELECT image_path, thumb_path FROM items WHERE type = 'image'"
        ).fetchall()
        return [(r["image_path"], r["thumb_path"]) for r in rows]

    # --- Helpers ---

    @staticmethod
    def _row_to_item(row: sqlite3.Row) -> ClipItem:
        return ClipItem(
            id=row["id"],
            type=row["type"],
            content=row["content"],
            image_path=row["image_path"],
            thumb_path=row["thumb_path"],
            preview=row["preview"],
            content_hash=row["content_hash"],
            pinned=bool(row["pinned"]),
            created_at=row["created_at"],
        )

    def close(self):
        self._conn.close()
