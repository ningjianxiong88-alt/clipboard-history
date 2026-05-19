from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QScrollArea,
    QPushButton,
    QMessageBox,
)

from src.database import Database
from src.storage import Storage
from src.ui.search_bar import SearchBar
from src.ui.card_widget import CardWidget


class TextTab(QWidget):
    """Text clipboard history tab with search and batch delete."""

    content_copied = Signal()

    def __init__(self, db: Database, storage: Storage):
        super().__init__()
        self._db = db
        self._storage = storage
        self._cards: list[CardWidget] = []
        self._batch_mode = False

        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Search bar
        self._search_bar = SearchBar(show_text_search=True)
        self._search_bar.filters_changed.connect(self._on_search)
        layout.addWidget(self._search_bar)

        # Toolbar with batch delete button
        toolbar = QHBoxLayout()
        toolbar.setContentsMargins(8, 4, 8, 4)

        self._batch_btn = QPushButton("批量删除")
        self._batch_btn.setFixedHeight(28)
        self._batch_btn.setStyleSheet(
            "QPushButton { background: transparent; border: 1px solid #D1D5DB; "
            "color: #6B7280; border-radius: 4px; padding: 0 12px; font-size: 8pt; } "
            "QPushButton:hover { border-color: #EF4444; color: #EF4444; }"
        )
        self._batch_btn.clicked.connect(self._toggle_batch_mode)
        toolbar.addWidget(self._batch_btn)

        self._select_all_btn = QPushButton("全选")
        self._select_all_btn.setFixedHeight(28)
        self._select_all_btn.setVisible(False)
        self._select_all_btn.setStyleSheet(
            "QPushButton { background: transparent; border: 1px solid #4A90D9; "
            "color: #4A90D9; border-radius: 4px; padding: 0 12px; font-size: 8pt; } "
            "QPushButton:hover { background: #E8F0FE; }"
        )
        self._select_all_btn.clicked.connect(self._toggle_select_all)
        toolbar.addWidget(self._select_all_btn)

        self._delete_selected_btn = QPushButton("删除选中 (0)")
        self._delete_selected_btn.setFixedHeight(28)
        self._delete_selected_btn.setStyleSheet(
            "QPushButton { background: #EF4444; color: white; border: none; "
            "border-radius: 4px; padding: 0 12px; font-size: 8pt; } "
            "QPushButton:hover { background: #DC2626; }"
        )
        self._delete_selected_btn.setVisible(False)
        self._delete_selected_btn.clicked.connect(self._batch_delete)
        toolbar.addWidget(self._delete_selected_btn)

        toolbar.addStretch()
        layout.addLayout(toolbar)

        # Scrollable card list
        self._scroll_area = QScrollArea()
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self._scroll_area.setStyleSheet("QScrollArea { border: none; }")

        self._card_container = QWidget()
        self._card_container.setMinimumWidth(300)
        self._card_layout = QVBoxLayout(self._card_container)
        self._card_layout.setContentsMargins(8, 4, 8, 8)
        self._card_layout.setSpacing(6)
        self._card_layout.addStretch()

        self._scroll_area.setWidget(self._card_container)
        layout.addWidget(self._scroll_area, 1)

    def refresh(self):
        """Reload items from the database."""
        text, date_from, date_to = (
            self._search_bar.get_search_text(),
            self._search_bar.get_date_from(),
            self._search_bar.get_date_to(),
        )

        # Clear existing cards
        for card in self._cards:
            card.setParent(None)
        self._cards.clear()

        # Remove all items from layout (keep stretch)
        while self._card_layout.count() > 1:
            item = self._card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Load from DB
        items = self._db.get_items("text", text, date_from, date_to)
        for item in items:
            card = CardWidget(item, self._storage, selectable=True)
            card.deleted.connect(self._on_delete_item)
            card.pin_toggled.connect(self._on_pin_item)
            card.copied_to_clipboard.connect(self._on_item_copied)
            if self._batch_mode:
                card.set_select_mode(True, self._update_selected_count)
            self._cards.append(card)
            self._card_layout.insertWidget(self._card_layout.count() - 1, card)

    def _on_search(self, text: str, date_from: str, date_to: str):
        self._debounce_refresh()

    def _debounce_refresh(self):
        """Refresh after a short delay to avoid querying on every keystroke."""
        # Just refresh immediately for simplicity; Qt event loop handles batching
        self.refresh()

    def _on_delete_item(self, item_id: int):
        reply = QMessageBox.question(
            self, "确认删除", "确定要删除这条记录吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            item = self._db.delete_item(item_id)
            if item and item.image_path:
                self._storage.delete_image(item.image_path)
            self.refresh()

    def _on_pin_item(self, item_id: int, pinned: bool):
        self._db.set_pinned(item_id, pinned)
        self.refresh()

    def _on_item_copied(self, item_id: int):
        """Bump timestamp then refresh after a short delay (for feedback to show)."""
        for card in self._cards:
            if card.item_id == item_id:
                self._db.touch_item(card.content_hash)
                break
        from PySide6.QtCore import QTimer
        QTimer.singleShot(700, self.refresh)
        self.content_copied.emit()

    def _toggle_batch_mode(self):
        self._batch_mode = not self._batch_mode
        self._delete_selected_btn.setVisible(self._batch_mode)
        self._select_all_btn.setVisible(self._batch_mode)
        self._batch_btn.setText("退出批量" if self._batch_mode else "批量删除")
        self._batch_btn.setStyleSheet(
            "QPushButton { background: transparent; border: 1px solid #4A90D9; "
            "color: #4A90D9; border-radius: 4px; padding: 0 12px; font-size: 8pt; } "
            "QPushButton:hover { color: #1A1A2E; }"
            if self._batch_mode
            else
            "QPushButton { background: transparent; border: 1px solid #D1D5DB; "
            "color: #6B7280; border-radius: 4px; padding: 0 12px; font-size: 8pt; } "
            "QPushButton:hover { border-color: #EF4444; color: #EF4444; }"
        )

        for card in self._cards:
            card.set_select_mode(self._batch_mode, self._update_selected_count if self._batch_mode else None)
        self._update_selected_count()

    def _toggle_select_all(self):
        select = self._select_all_btn.text() == "全选"
        for card in self._cards:
            if hasattr(card, "_checkbox"):
                card._checkbox.setChecked(select)
        self._select_all_btn.setText("取消全选" if select else "全选")
        self._update_selected_count()

    def _update_selected_count(self):
        count = sum(1 for c in self._cards if c.is_checked())
        self._delete_selected_btn.setText(f"删除选中 ({count})")

    def _batch_delete(self):
        checked_ids = [c.item_id for c in self._cards if c.is_checked()]
        if not checked_ids:
            return
        reply = QMessageBox.question(
            self, "批量删除",
            f"确定要删除选中的 {len(checked_ids)} 条记录吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            for item_id in checked_ids:
                item = self._db.delete_item(item_id)
                if item and item.image_path:
                    self._storage.delete_image(item.image_path)
            self._batch_mode = False
            self._delete_selected_btn.setVisible(False)
            self._batch_btn.setText("批量删除")
            self.refresh()

    def restore_state(self, text: str, date_from: str, date_to: str):
        self._search_bar.restore_state(text, date_from, date_to)
