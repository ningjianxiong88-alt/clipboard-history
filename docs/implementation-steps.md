# 历史粘贴板 — 执行步骤

## 阶段 1：基础设施
- [ ] 创建项目文件夹结构
- [ ] `docs/requirements.md` — 需求规格说明
- [ ] `docs/tech-spec.md` — 技术选型与架构
- [ ] `docs/design-spec.md` — UI 设计规范
- [ ] `docs/implementation-steps.md` — 本文件
- [ ] `CLAUDE.md` — AI 助手项目指引
- [ ] `devlog/` 第一份日志
- [ ] `requirements.txt` — 依赖清单
- [ ] `src/models.py` — 数据模型
- [ ] `src/ui/theme.py` — 主题样式
- [ ] `src/database.py` — 数据库层
- [ ] `src/storage.py` — 图片存储层
- [ ] `src/settings_manager.py` — 设置管理
- [ ] **检查点：** DB 和存储模块可独立运行

## 阶段 2：核心引擎
- [ ] `src/clipboard_monitor.py` — 剪贴板监听 + 去重
- [ ] `src/app.py` 骨架 — 连接 DB + Monitor
- [ ] **检查点：** 可捕获剪贴板内容并存入数据库

## 阶段 3：用户界面
- [ ] `src/ui/card_widget.py` — 文字/图片卡片
- [ ] `src/ui/search_bar.py` — 搜索栏 + 日期筛选
- [ ] `src/ui/text_tab.py` — 文字标签页（含批量删除）
- [ ] `src/ui/image_tab.py` — 图片标签页（含批量删除）
- [ ] `src/ui/main_window.py` — 主窗口
- [ ] **检查点：** UI 完整可交互

## 阶段 4：桌面集成
- [ ] `src/hotkey.py` — 全局快捷键
- [ ] 完善 `src/app.py` — 系统托盘 + 热键 + 开机启动
- [ ] `src/cleanup.py` — 自动清理定时器
- [ ] `src/main.py` — 入口 + 单实例检查
- [ ] **检查点：** 完整桌面集成验证

## 阶段 5：打磨与打包
- [ ] 边界情况处理
- [ ] `build.py` — 打包脚本
- [ ] 打包测试 → `ClipboardHistory.exe`
- [ ] **检查点：** 干净环境 .exe 验证
