# 番茄时钟 - Pomodoro Timer

## 1. Project Overview

- **Project Name**: Pomodoro Timer (番茄时钟)
- **Project Type**: 轻量级桌面 Web 应用
- **Core Functionality**: 简洁高效的番茄工作法计时器，支持工作/休息轮替，含计时提醒和统计
- **Target Users**: 需要专注工作/学习的用户

## 2. UI/UX Specification

### Layout Structure

- **Single Window Model**: 单窗口设计，窗口尺寸 380x520px (可调整)
- **Layout Areas**:
  - 顶部：模式切换标签页 (工作/短休息/长休息)
  - 中部：主计时器显示区域
  - 底部：控制按钮区域
  - 侧边：统计面板 (可收起)

### Visual Design

**Color Palette**:
- Primary Background: `#1a1a2e` (深靛蓝)
- Secondary Background: `#16213e` (深海蓝)
- Card Background: `#0f3460` (深蓝)
- Accent (Work Mode): `#e94560` (珊瑚红)
- Accent (Short Break): `#0f9b6e` (薄荷绿)
- Accent (Long Break): `#5b6ee1` (天空蓝)
- Text Primary: `#eaeaea` (浅灰白)
- Text Secondary: `#8b8b9a` (灰色)
- Timer Text: `#ffffff` (纯白)

**Typography**:
- Font Family: "SF Pro Display", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif
- Timer Display: 72px, font-weight: 700
- Mode Labels: 14px, font-weight: 600
- Button Text: 16px, font-weight: 500

**Spacing System**:
- Container Padding: 24px
- Element Gap: 16px
- Button Padding: 12px 32px
- Border Radius: 12px (cards), 50% (circular buttons)

**Visual Effects**:
- Card Shadow: 0 8px 32px rgba(0, 0, 0, 0.3)
- Progress Ring: SVG circular progress with gradient stroke
- Button Hover: scale(1.05) with 0.2s ease transition
- Mode Switch: smooth color transition 0.3s
- Timer Pulse: subtle scale animation when running

### Components

**1. Mode Tabs (模式切换)**
- 三个选项：工作 (25min) | 短休息 (5min) | 长休息 (15min)
- States: default (opacity 0.6), active (opacity 1, underline indicator)
- 点击切换模式，显示对应时间和颜色主题

**2. Timer Display (计时器显示)**
- 大号数字显示 MM:SS 格式
- 圆形进度环svg动态显示剩余时间比例
- 中心显示当前模式名称
- 下方显示当前番茄数 (已完成: ●●●○)

**3. Control Buttons (控制按钮)**
- 主按钮: 开始/暂停 (Toggle)
- 次按钮: 重置 (Reset)
- 主按钮尺寸较大(56px圆形)，次按钮较小(44px圆形)
- States: default, hover (放大), active (按下态), disabled

**4. Stats Panel (统计面板)**
- 可展开/收起的侧边面板
- 显示: 今日番茄数、本周番茄数、总专注时间
- 饼图显示工作/休息时间比例

**5. Notification Toast (通知提示)**
- 计时结束时弹出系统通知
- 同时播放提示音 (可选)
- 显示"时间到！"和当前完成状态

## 3. Functionality Specification

### Core Features

1. **倒计时功能**
   - 工作模式: 25分钟
   - 短休息: 5分钟
   - 长休息: 15分钟
   - 精确到秒的倒计时
   - 页面显示时自动继续计时 (基于开始时间戳)

2. **模式切换**
   - 点击tab切换模式
   - 切换时重置当前计时器
   - 自动切换到下一模式 (可选)

3. **开始/暂停/重置**
   - 开始: 从设定时间开始倒计时
   - 暂停: 暂停当前计时，可继续
   - 重置: 回到当前模式的初始时间

4. **桌面通知**
   - 使用 Web Notifications API
   - 计时结束时发送系统通知
   - 通知包含: 模式名称、提示文本
   - 需要用户授权通知权限

5. **番茄计数**
   - 每完成一个工作周期，番茄数+1
   - 每4个番茄后提示长休息
   - 显示当前周期的番茄进度 (最多4个)

6. **数据持久化**
   - localStorage 保存:
     - 今日番茄数
     - 本周番茄数 (按日期分)
     - 总专注时间 (分钟)
     - 用户设置 (通知开关等)

### User Interactions

- 点击"开始"按钮 → 计时开始，按钮变为"暂停"
- 点击"暂停"按钮 → 计时暂停，按钮变为"继续"
- 点击"重置"按钮 → 计时归零，显示初始时间
- 点击模式tab → 切换模式，重置计时器
- 计时结束 → 播放提示音 + 发送通知 + 自动切换到下一模式

### Edge Cases

- 页面刷新/关闭: 保存当前状态，重新打开恢复
- 通知权限被拒绝: 仅播放提示音
- 后台运行: 使用 Web Worker 确保计时准确
- 跨天: 每日0点重置今日统计

## 4. Acceptance Criteria

### Visual Checkpoints

- [ ] 窗口以深色主题显示，色彩符合规格
- [ ] 计时器数字清晰可见，格式正确 (MM:SS)
- [ ] 圆形进度环随时间平滑减少
- [ ] 模式切换时有颜色过渡动画
- [ ] 按钮悬停有放大效果
- [ ] 番茄进度点正确显示

### Functional Checkpoints

- [ ] 点击开始后计时正常运行
- [ ] 暂停后可以继续计时
- [ ] 重置后时间回到初始值
- [ ] 模式切换正常工作
- [ ] 计时结束发送系统通知
- [ ] 番茄数正确累加
- [ ] 数据本地保存，刷新后保持
- [ ] 窗口可调整大小
- [ ] 关闭/重新打开应用状态恢复