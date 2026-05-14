# 剪贴板工具 - ClipTray

## 1. Project Overview

- **Project Name**: ClipTray (轻量级剪贴板管理工具)
- **Project Type**: 桌面端小工具
- **Core Functionality**: 监控并保存剪贴板历史，支持快速搜索和一键粘贴，提升工作效率
- **Target Users**: 需要频繁复制粘贴的办公用户、开发者

## 2. UI/UX Specification

### Layout Structure

- **Window Model**: 单窗口 + 系统托盘
  - 主窗口: 320x480px，可调整大小，最小 280x400px
  - 托盘图标: 常驻后台，右键菜单快捷操作
- **Layout Areas**:
  - 顶部: 搜索框 + 设置按钮
  - 中部: 剪贴板历史列表 (可滚动)
  - 底部: 状态栏 (记录数量、内存占用)

### Visual Design

**Color Palette**:
- Background Primary: `#0d1117` (深墨色)
- Background Secondary: `#161b22` (卡片背景)
- Background Tertiary: `#21262d` (悬停态)
- Accent Primary: `#58a6ff` (蓝色高亮)
- Accent Success: `#3fb950` (绿色 - 固定项)
- Text Primary: `#e6edf3` (主文字)
- Text Secondary: `#8b949e` (次要文字)
- Border: `#30363d` (边框)
- Danger: `#f85149` (删除按钮)

**Typography**:
- Font Family: "SF Pro Text", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif
- Search Input: 14px, font-weight: 400
- List Item Title: 13px, font-weight: 500
- List Item Preview: 12px, font-weight: 400
- Timestamp: 11px, font-weight: 400

**Spacing System**:
- Container Padding: 12px
- Item Padding: 10px 12px
- Item Gap: 6px
- Border Radius: 8px (cards), 6px (inputs)

**Visual Effects**:
- Card Hover: background 变化到 tertiary，0.15s ease
- Fixed Item: 左侧 3px 绿色边框
- New Item: 淡入动画 0.2s
- Scroll: 自定义滚动条样式
- Clear Button: 显示确认二次确认

### Components

**1. Search Bar (搜索框)**
- 图标 + 输入框 + 清空按钮
- Placeholder: "搜索剪贴板记录..."
- 实时过滤，区分中英文
- States: default, focused (蓝色边框)

**2. History List (历史列表)**
- 每条记录显示:
  - 内容预览 (最多2行，超出省略)
  - 内容类型图标 (文本/图片/文件)
  - 时间戳 (相对时间: 刚刚/3分钟前/昨天)
  - 操作按钮 (复制/固定/删除)
- States: default, hover (显示操作按钮), fixed (固定项置顶)
- 支持点击复制，双击直接粘贴
- 最多保存 500 条记录

**3. Settings Panel (设置面板)**
- 弹出式浮层
- 选项:
  - 开启/关闭自动启动
  - 记录数量上限 (100/300/500)
  - 清除历史按钮
  - 关于/版本信息

**4. Status Bar (状态栏)**
- 显示: "共 X 条记录"
- 悬停显示内存占用

**5. System Tray (系统托盘)**
- 图标: 剪贴板图标
- 左键: 显示/隐藏主窗口
- 右键菜单:
  - 显示窗口
  - 清除历史
  - 退出

## 3. Functionality Specification

### Core Features

1. **剪贴板监控**
   - 实时监听系统剪贴板变化
   - 支持文本内容检测
   - 去重: 连续相同内容不重复记录
   - 自动排除空白内容

2. **历史管理**
   - 本地存储 (SQLite 或 JSON 文件)
   - 限制最大记录数 (默认300)
   - 超出自动删除最旧记录
   - 固定项不受自动删除影响

3. **快速操作**
   - 单击复制到剪贴板
   - 双击直接粘贴到上一个活动窗口 (模拟 Ctrl+V)
   - 快捷键支持 (可选)

4. **搜索功能**
   - 实时模糊搜索
   - 区分大小写可选

5. **数据持久化**
   - 存储位置: 用户数据目录
   - 格式: JSON 文件 (轻量级)
   - 内容: 内容、时间戳、是否固定

6. **系统集成**
   - 系统托盘常驻
   - 开机自启动 (可选)
   - 最小化到托盘
   - 窗口关闭不退出 (后台运行)

### User Interactions

- 搜索框输入 → 实时过滤列表
- 点击记录 → 复制内容到剪贴板
- 双击记录 → 复制并模拟粘贴
- 点击固定图标 → 切换固定状态
- 点击删除 → 删除记录 (带确认)
- 托盘左键 → 显示/隐藏窗口
- 托盘右键 → 弹出菜单
- 窗口关闭按钮 → 最小化到托盘

### Edge Cases

- 大量文本: 预览限制显示，超长完整存储
- 敏感内容: 不自动过滤 (用户手动管理)
- 离线状态: 完全正常 (本地应用)
- 首次运行: 显示引导提示
- 崩溃恢复: 从磁盘恢复历史

## 4. Acceptance Criteria

### Visual Checkpoints

- [ ] 深色主题正确显示，色彩符合规格
- [ ] 搜索框获得焦点时有蓝色边框
- [ ] 列表项悬停有背景变化
- [ ] 固定项有绿色左边框标记
- [ ] 新条目有淡入动画
- [ ] 托盘图标正确显示

### Functional Checkpoints

- [ ] 复制内容后自动记录到历史
- [ ] 记录按时间倒序排列
- [ ] 搜索可以过滤内容
- [ ] 点击记录可复制到剪贴板
- [ ] 固定项不会被自动删除
- [ ] 窗口关闭最小化到托盘
- [ ] 托盘菜单功能正常
- [ ] 数据重启后持久保存

### Technical Checkpoints

- [ ] 使用 Python + tkinter 构建
- [ ] 打包为可执行文件 (.exe)
- [ ] 应用体积轻量 (<15MB)
- [ ] 内存占用低 (<80MB)