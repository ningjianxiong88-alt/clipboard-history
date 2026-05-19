# 历史粘贴板 — 技术规格

## 技术栈

| 层面 | 选型 | 理由 |
|------|------|------|
| 语言 | Python 3.10+ | 快速开发，生态丰富 |
| GUI | PySide6 | Qt 的 Python 绑定，原生 Windows 支持好 |
| 数据库 | SQLite | 零配置，轻量，适合本地存储 |
| 图片存储 | PNG 文件系统 | 无损，路径存数据库 |
| 打包 | PyInstaller | 成熟稳定，单文件输出 |

## 核心依赖

```
PySide6>=6.5,<7
pywin32>=305   # 开机启动注册表操作（可选）
```

全局快捷键通过 Windows API `RegisterHotKey` 调用，走 `ctypes`，无需额外依赖。

## 数据流

```
剪贴板变化 → ClipboardMonitor(500ms轮询)
  → SHA-256 去重检查
  → Database.insert() / Database.touch()
  → 文字存入 SQLite / 图片存入文件系统
  → 发出 item_captured 信号
  → UI 刷新

用户操作 → UI 信号
  → Database.delete() / Database.pin() / Clipboard.setText()
  → UI 刷新
```

## 数据库设计

### items 表

| 列名 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | 自增主键 |
| type | TEXT | 'text' 或 'image' |
| content | TEXT | 全文内容（图片为 NULL） |
| image_path | TEXT | 图片路径（文字为 NULL） |
| thumb_path | TEXT | 缩略图路径 |
| preview | TEXT | 预览文本 / 图片尺寸信息 |
| content_hash | TEXT | SHA-256 去重键（唯一索引） |
| pinned | INTEGER | 0=未置顶, 1=已置顶 |
| created_at | TEXT | ISO 时间戳 |

## 目录结构

### 源代码
```
src/
├── main.py              # 入口：单实例检查 + 启动 App
├── app.py               # 编排器：连接各模块
├── hotkey.py            # 全局热键（RegisterHotKey + ctypes）
├── clipboard_monitor.py # 剪贴板轮询 + 去重
├── database.py          # SQLite CRUD
├── storage.py           # 图片文件操作
├── settings_manager.py  # QSettings 读写
├── cleanup.py           # 过期清理定时器
├── models.py            # ClipItem 数据类
└── ui/
    ├── main_window.py   # 主窗口
    ├── text_tab.py      # 文字标签页
    ├── image_tab.py     # 图片标签页
    ├── card_widget.py   # 卡片组件
    ├── search_bar.py    # 搜索栏
    └── theme.py         # QSS 主题
```

### 运行数据
```
Documents/ClipboardHistory/
├── clipboard.db
└── images/
    ├── <uuid>.png          # 原图
    └── <uuid>_thumb.png    # 缩略图
```
