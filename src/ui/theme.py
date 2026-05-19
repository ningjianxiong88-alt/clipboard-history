# 历史粘贴板 — 淡蓝色简洁主题

THEME_QSS = """
/* === 全局 === */
QWidget {
    background-color: #F0F4F8;
    color: #1A1A2E;
    font-family: "Segoe UI", "Microsoft YaHei";
    font-size: 9pt;
}

/* === 滚动条 === */
QScrollBar:vertical {
    background: #F0F4F8;
    width: 6px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #B0BEC5;
    border-radius: 3px;
    min-height: 20px;
}
QScrollBar::handle:vertical:hover {
    background: #90A4AE;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background: #F0F4F8;
    height: 6px;
    margin: 0;
}
QScrollBar::handle:horizontal {
    background: #B0BEC5;
    border-radius: 3px;
    min-width: 20px;
}
QScrollBar::handle:horizontal:hover {
    background: #90A4AE;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}

/* === 标签页 === */
QTabWidget::pane {
    border: none;
    background: #F0F4F8;
    top: -1px;
}
QTabBar::tab {
    background: #E0E8F0;
    color: #94A3B8;
    padding: 6px 20px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-weight: bold;
}
QTabBar::tab:selected {
    background: #4A90D9;
    color: #FFFFFF;
}

/* === 输入框 === */
QLineEdit {
    background: #FFFFFF;
    border: 1px solid #D1D5DB;
    border-radius: 4px;
    padding: 5px 8px;
    color: #1A1A2E;
}
QLineEdit:focus {
    border-color: #4A90D9;
}

/* === 日期选择 === */
QDateEdit {
    background: #FFFFFF;
    border: 1px solid #D1D5DB;
    border-radius: 4px;
    padding: 5px 8px;
    color: #1A1A2E;
}
QDateEdit:focus {
    border-color: #4A90D9;
}
QDateEdit::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 20px;
    border-left: 1px solid #D1D5DB;
    border-top-right-radius: 4px;
    border-bottom-right-radius: 4px;
}

/* === 按钮 === */
QPushButton {
    background: #4A90D9;
    color: #FFFFFF;
    border: none;
    border-radius: 4px;
    padding: 5px 14px;
    font-weight: bold;
}
QPushButton:hover {
    background: #3A7BC8;
}
QPushButton:pressed {
    background: #2E6AB5;
}

/* === 卡片 === */
QFrame#card {
    background: #FFFFFF;
    border: 1px solid #D1D5DB;
    border-radius: 6px;
}
QFrame#card:hover {
    background: #E8F0FE;
    border-color: #4A90D9;
}

/* === 复选框 === */
QCheckBox {
    spacing: 6px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 3px;
    border: 1px solid #D1D5DB;
    background: #FFFFFF;
}
QCheckBox::indicator:checked {
    background: #4A90D9;
    border-color: #4A90D9;
}

/* === 对话框 === */
QMessageBox {
    background: #FFFFFF;
}
QMessageBox QPushButton {
    min-width: 80px;
}
"""
