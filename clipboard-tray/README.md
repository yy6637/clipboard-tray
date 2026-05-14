# ClipTray - 轻量级剪贴板管理工具

使用 Python + tkinter 构建的跨平台剪贴板历史管理器。

## 功能特点

- 📋 实时监控剪贴板内容
- 🔍 快速搜索历史记录
- ⭐ 支持固定重要内容
- 🗑️ 删除单条或清空历史
- 🌙 深色主题 UI
- 💾 数据持久化存储

## 运行方式

```bash
cd clipboard-tray
python3 main.py
```

或使用启动脚本：

```bash
chmod +x start.sh
./start.sh
```

## 打包为可执行文件

```bash
# 安装 PyInstaller
pip install pyinstaller

# 运行打包脚本
python3 build.py
```

macOS 打包完成后应用位于：`dist/ClipTray.app`
Windows 打包完成后位于：`dist/ClipTray/ClipTray.exe`

## 使用说明

- **单击** 列表项：复制内容到剪贴板
- **右键** 列表项：显示操作菜单（复制/固定/删除）
- **搜索框**：输入关键词实时过滤
- **窗口关闭**：最小化到后台运行（保持监控）

## 项目结构

```
clipboard-tray/
├── main.py          # 主程序
├── build.py         # 打包脚本
├── requirements.txt # 依赖说明
├── start.sh         # 启动脚本
├── data/            # 数据存储目录
└── README.md        # 本文件
```

## 技术栈

- Python 3.x
- tkinter (内置库，无需额外安装)
- JSON 数据存储