# 番茄时钟 (Pomodoro Timer)

轻量级桌面番茄工作法计时器。

![Preview](screenshot.png)

## 功能特性

- 🍅 25分钟工作 / 5分钟短休息 / 15分钟长休息
- 🎯 圆形进度环可视化
- 📊 番茄计数与统计
- 🔔 桌面系统通知
- 💾 数据本地持久化
- 🌙 深色主题

## 使用方法

直接用浏览器打开 `pomodoro.html` 即可使用。

### 添加到桌面（macOS）

1. 在 Safari 中打开 `pomodoro.html`
2. 点击分享按钮 → "添加到主屏幕"
3. 之后可从 Launchpad 或桌面打开

### 快捷键

- **开始/暂停**: 点击中央按钮
- **重置**: 点击左侧按钮
- **跳过**: 点击右侧按钮

## 技术栈

- 纯 HTML + CSS + JavaScript
- 使用 Web Workers 确保后台计时准确
- localStorage 数据持久化
- Web Notifications API 桌面通知

## 授权

MIT License