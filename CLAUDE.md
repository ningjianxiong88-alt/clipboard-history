# 历史粘贴板 — 项目指引

## 项目简介

为 Windows 平台开发的剪贴板历史管理软件。自动记录文字和图片复制历史，支持搜索、置顶、删除和再次粘贴。

## 关键文件路径

| 用途 | 路径 |
|------|------|
| 需求规格 | `docs/requirements.md` |
| 技术架构 | `docs/tech-spec.md` |
| UI 设计规范 | `docs/design-spec.md` |
| 执行步骤清单 | `docs/implementation-steps.md` |
| 开发日志 | `devlog/YYYY-MM-DD.md` |
| 源代码 | `src/` |
| 入口文件 | `src/main.py` |
| 打包脚本 | `build.py` |

## 工作约定

1. **分阶段推进**，每个阶段结束时验证功能正常后再进入下一阶段
2. **每完成一个步骤**，更新 `docs/implementation-steps.md` 中的勾选状态
3. **每天结束时**，在 `devlog/` 创建当日日志，记录已完成和待办事项
4. **不要一口气做太多**，保持每步可验证
5. **不做用户没要求的功能**，保持简洁

## 技术要点

- Python 3 + PySide6 + SQLite
- 全局快捷键用 Windows `RegisterHotKey` API（ctypes）
- 图片无损 PNG 保存，原文件存文件系统，路径存数据库
- 去重策略：SHA-256 哈希，相同内容更新时间戳
- 打包：PyInstaller → 单文件 .exe
