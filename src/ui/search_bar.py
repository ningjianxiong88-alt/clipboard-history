from datetime import datetime, timedelta

from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QLineEdit,
    QDateEdit,
    QLabel,
)


class SearchBar(QWidget):
    """Search and date-range filter bar."""

    filters_changed = Signal(str, str, str)  # search_text, date_from, date_to

    def __init__(self, show_text_search: bool = True):
        super().__init__()
        self._show_text_search = show_text_search

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        if self._show_text_search:
            self._search_input = QLineEdit()
            self._search_input.setPlaceholderText("搜索文字内容...")
            self._search_input.setClearButtonEnabled(True)
            self._search_input.textChanged.connect(self._on_filters_changed)
            self._search_input.setMinimumWidth(120)
            layout.addWidget(self._search_input, 1)

        layout.addWidget(QLabel("从:"))

        self._date_from = QDateEdit()
        self._date_from.setCalendarPopup(True)
        self._date_from.setDate(QDate.currentDate().addDays(-7))
        self._date_from.setDisplayFormat("yyyy-MM-dd")
        self._date_from.dateChanged.connect(self._on_filters_changed)
        layout.addWidget(self._date_from)

        layout.addWidget(QLabel("到:"))

        self._date_to = QDateEdit()
        self._date_to.setCalendarPopup(True)
        self._date_to.setDate(QDate.currentDate())
        self._date_to.setDisplayFormat("yyyy-MM-dd")
        self._date_to.dateChanged.connect(self._on_filters_changed)
        layout.addWidget(self._date_to)

    def _on_filters_changed(self):
        text = ""
        if self._show_text_search:
            text = self._search_input.text()
        date_from = self._date_from.date().toString("yyyy-MM-dd")
        date_to = self._date_to.date().toString("yyyy-MM-dd")
        self.filters_changed.emit(text, date_from, date_to)

    def set_date_range(self, days_back: int):
        """Set the date range to the last N days."""
        today = QDate.currentDate()
        self._date_from.setDate(today.addDays(-days_back))
        self._date_to.setDate(today)

    def get_search_text(self) -> str:
        if self._show_text_search:
            return self._search_input.text()
        return ""

    def get_date_from(self) -> str:
        return self._date_from.date().toString("yyyy-MM-dd")

    def get_date_to(self) -> str:
        return self._date_to.date().toString("yyyy-MM-dd")

    def restore_state(self, text: str, date_from: str, date_to: str):
        if text and self._show_text_search:
            self._search_input.setText(text)
        if date_from:
            self._date_from.setDate(QDate.fromString(date_from, "yyyy-MM-dd"))
        if date_to:
            self._date_to.setDate(QDate.fromString(date_to, "yyyy-MM-dd"))
