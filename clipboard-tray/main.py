#!/usr/bin/env python3
"""
ClipTray - 轻量级剪贴板管理工具
Lightweight Clipboard Manager for Desktop
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import json
import os
from datetime import datetime
from collections import OrderedDict
import sys

# 配置路径
APP_NAME = "ClipTray"

# 使用项目目录作为配置目录（便于打包）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_DIR = os.path.join(BASE_DIR, "data")
DATA_FILE = os.path.join(CONFIG_DIR, "history.json")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

# 确保配置目录存在
try:
    os.makedirs(CONFIG_DIR, exist_ok=True)
except PermissionError:
    # 如果无法创建目录，使用临时目录
    import tempfile
    CONFIG_DIR = os.path.join(tempfile.gettempdir(), "clipboard-tray")
    os.makedirs(CONFIG_DIR, exist_ok=True)
    DATA_FILE = os.path.join(CONFIG_DIR, "history.json")
    CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

# 颜色主题
COLORS = {
    "bg_primary": "#0d1117",
    "bg_secondary": "#161b22",
    "bg_tertiary": "#21262d",
    "accent": "#58a6ff",
    "accent_fixed": "#3fb950",
    "text_primary": "#e6edf3",
    "text_secondary": "#8b949e",
    "border": "#30363d",
    "danger": "#f85149",
}


class ClipboardHelper:
    """剪贴板工具类 - 使用 tkinter 内置功能"""

    @staticmethod
    def get():
        """获取剪贴板内容"""
        try:
            root = tk.Tk()
            root.withdraw()
            content = root.clipboard_get()
            root.destroy()
            return content
        except:
            return ""

    @staticmethod
    def set(text):
        """设置剪贴板内容"""
        try:
            root = tk.Tk()
            root.withdraw()
            root.clipboard_clear()
            root.clipboard_append(text)
            root.update()
            root.destroy()
            return True
        except Exception as e:
            print(f"设置剪贴板失败: {e}")
            return False


class ClipboardHistory:
    """剪贴板历史管理"""

    def __init__(self, max_items=300):
        self.max_items = max_items
        self.history = OrderedDict()
        self.fixed_items = set()
        self.load()

    def load(self):
        """从磁盘加载历史记录"""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.history = OrderedDict(data.get("history", {}))
                    self.fixed_items = set(data.get("fixed_items", []))
            except Exception as e:
                print(f"加载历史记录失败: {e}")

    def save(self):
        """保存历史记录到磁盘"""
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump({
                    "history": dict(self.history),
                    "fixed_items": list(self.fixed_items)
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存历史记录失败: {e}")

    def add(self, content):
        """添加新记录"""
        if not content or not content.strip():
            return None, False

        # 生成唯一ID
        content_hash = str(hash(content))
        timestamp = datetime.now().isoformat()

        # 更新记录
        self.history[content_hash] = {
            "content": content,
            "timestamp": timestamp,
            "preview": content[:100] + "..." if len(content) > 100 else content
        }

        # 移动到末尾(最新)
        self.history.move_to_end(content_hash)

        # 触发固定回调
        is_fixed = content_hash in self.fixed_items

        # 自动清理(保留固定项)
        self._cleanup()

        return content_hash, is_fixed

    def _cleanup(self):
        """清理旧记录"""
        # 统计非固定项数量
        non_fixed = [k for k in self.history.keys() if k not in self.fixed_items]

        # 超出限制时删除最旧的非固定项
        while len(self.history) > self.max_items and non_fixed:
            oldest = non_fixed[0]
            del self.history[oldest]
            non_fixed.remove(oldest)

    def delete(self, content_hash):
        """删除记录"""
        if content_hash in self.history:
            del self.history[content_hash]
            self.fixed_items.discard(content_hash)
            self.save()

    def toggle_fixed(self, content_hash):
        """切换固定状态"""
        if content_hash in self.fixed_items:
            self.fixed_items.discard(content_hash)
        else:
            self.fixed_items.add(content_hash)
        self.save()
        return content_hash in self.fixed_items

    def is_fixed(self, content_hash):
        """检查是否固定"""
        return content_hash in self.fixed_items

    def search(self, query):
        """搜索记录"""
        if not query:
            return list(self.history.items())
        query = query.lower()
        return [
            (k, v) for k, v in self.history.items()
            if query in v["content"].lower()
        ]

    def get_sorted_list(self):
        """获取排序后的列表(固定项在前)"""
        items = []
        for k, v in self.history.items():
            items.append((k, v, k in self.fixed_items))

        # 固定项在前，按时间排序
        fixed = sorted([i for i in items if i[2]], key=lambda x: x[1]["timestamp"], reverse=True)
        normal = sorted([i for i in items if not i[2]], key=lambda x: x[1]["timestamp"], reverse=True)
        return fixed + normal


class ClipTrayApp:
    """主应用类"""

    def __init__(self):
        self.history = ClipboardHistory()
        self.last_content = ""
        self.monitor_running = False
        self.monitor_thread = None
        self.clipboard_helper = ClipboardHelper()
        self._clipboard_root = None  # 专用于剪贴板监控的 Tk 实例

        # 创建主窗口
        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.geometry("320x480")
        self.root.minsize(280, 400)
        self.root.configure(bg=COLORS["bg_primary"])

        # 初始化UI
        self.setup_ui()
        self.setup_context_menu()

        # 绑定事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # 创建一个用于剪贴板的 Tk 实例
        self._clipboard_root = tk.Tk()
        self._clipboard_root.withdraw()

        # 启动剪贴板监控
        self.start_monitor()

    def setup_ui(self):
        """初始化UI"""
        # 顶部工具栏
        toolbar = tk.Frame(self.root, bg=COLORS["bg_primary"])
        toolbar.pack(fill=tk.X, padx=12, pady=(12, 8))

        # 搜索框
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.on_search)

        self.search_entry = tk.Entry(
            toolbar,
            textvariable=self.search_var,
            bg=COLORS["bg_secondary"],
            fg=COLORS["text_primary"],
            insertbackground=COLORS["text_primary"],
            relief=tk.FLAT,
            font=("SF Pro Text", 13),
            highlightthickness=1,
            highlightcolor=COLORS["accent"],
            highlightbackground=COLORS["border"]
        )
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.search_entry.insert(0, "搜索剪贴板记录...")
        self.search_entry.bind("<FocusIn>", lambda e: self._on_focus_in(self.search_entry, "搜索剪贴板记录..."))
        self.search_entry.bind("<FocusOut>", lambda e: self._on_focus_out(self.search_entry, "搜索剪贴板记录..."))

        # 清除按钮
        clear_btn = tk.Button(
            toolbar,
            text="清空",
            command=self.clear_all,
            bg=COLORS["bg_tertiary"],
            fg=COLORS["text_secondary"],
            relief=tk.FLAT,
            font=("SF Pro Text", 10),
            padx=8,
            pady=4,
            cursor="hand2"
        )
        clear_btn.pack(side=tk.RIGHT, padx=(8, 0))

        # 列表容器
        list_frame = tk.Frame(self.root, bg=COLORS["bg_primary"])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 8))

        # 滚动条
        scrollbar = tk.Scrollbar(list_frame, bg=COLORS["bg_secondary"])
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 列表框
        self.listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            bg=COLORS["bg_primary"],
            fg=COLORS["text_primary"],
            borderwidth=0,
            highlightthickness=0,
            font=("SF Pro Text", 12),
            selectbackground=COLORS["bg_tertiary"],
            selectforeground=COLORS["text_primary"]
        )
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)

        # 绑定事件
        self.listbox.bind("<Button-1>", self.on_item_click)
        self.listbox.bind("<Double-Button-1>", self.on_item_double_click)
        self.listbox.bind("<Button-3>", self.show_context_menu)  # Windows 右键
        self.listbox.bind("<Button-2>", self.show_context_menu)  # macOS 右键

        # 状态栏
        self.status_label = tk.Label(
            self.root,
            text=f"共 {len(self.history.history)} 条记录",
            bg=COLORS["bg_primary"],
            fg=COLORS["text_secondary"],
            font=("SF Pro Text", 10)
        )
        self.status_label.pack(side=tk.BOTTOM, pady=8)

        # 刷新列表
        self.refresh_list()

    def setup_context_menu(self):
        """设置右键菜单"""
        self.context_menu = tk.Menu(self.root, tearoff=0, bg=COLORS["bg_secondary"], fg=COLORS["text_primary"])
        self.context_menu.add_command(label="复制", command=self.copy_selected)
        self.context_menu.add_command(label="固定/取消固定", command=self.toggle_fixed_selected)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="删除", command=self.delete_selected, fg=COLORS["danger"])

    def _on_focus_in(self, widget, placeholder):
        if widget.get() == placeholder:
            widget.delete(0, tk.END)
            widget.config(fg=COLORS["text_primary"])

    def _on_focus_out(self, widget, placeholder):
        if not widget.get():
            widget.insert(0, placeholder)
            widget.config(fg=COLORS["text_secondary"])

    def refresh_list(self, items=None):
        """刷新列表显示"""
        self.listbox.delete(0, tk.END)

        if items is None:
            items = self.history.get_sorted_list()

        for content_hash, item, is_fixed in items:
            preview = item["preview"]
            preview = preview.replace("\n", " ")[:50]

            # 添加固定标记
            prefix = "★ " if is_fixed else "  "
            self.listbox.insert(tk.END, prefix + preview)

            # 存储哈希以便后续操作
            idx = self.listbox.size() - 1
            self.listbox.itemconfig(idx, fg=COLORS["accent_fixed"] if is_fixed else COLORS["text_primary"])

        # 更新状态
        self.status_label.config(text=f"共 {len(self.history.history)} 条记录")

    def on_search(self, *args):
        """搜索回调"""
        query = self.search_var.get()
        if query == "搜索剪贴板记录...":
            query = ""

        if query:
            results = self.history.search(query)
            results = [(k, v, k in self.history.fixed_items) for k, v in results]
            self.refresh_list(results)
        else:
            self.refresh_list()

    def on_item_click(self, event):
        """单击复制内容"""
        selection = self.listbox.curselection()
        if not selection:
            return

        idx = selection[0]
        content_hash, item, is_fixed = self._get_item_by_index(idx)

        if content_hash and item:
            self.clipboard_helper.set(item["content"])
            self._flash_item(idx)

    def on_item_double_click(self, event):
        """双击复制并粘贴（显示提示）"""
        selection = self.listbox.curselection()
        if not selection:
            return

        idx = selection[0]
        content_hash, item, is_fixed = self._get_item_by_index(idx)

        if content_hash and item:
            self.clipboard_helper.set(item["content"])
            self._flash_item(idx)

    def _get_item_by_index(self, idx):
        """根据索引获取记录"""
        query = self.search_var.get()
        if query and query != "搜索剪贴板记录...":
            # 搜索模式
            items = self.history.search(query)
            items = [(k, v, k in self.history.fixed_items) for k, v in items]
        else:
            items = self.history.get_sorted_list()

        if 0 <= idx < len(items):
            return items[idx]
        return None, None, False

    def _flash_item(self, idx):
        """闪烁效果"""
        self.listbox.itemconfig(idx, bg=COLORS["bg_tertiary"])
        self.root.after(150, lambda: self.listbox.itemconfig(idx, bg=COLORS["bg_primary"]))

    def show_context_menu(self, event):
        """显示右键菜单"""
        # 选中点击的项
        idx = self.listbox.nearest(event.y)
        if idx >= 0:
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(idx)
            self.listbox.activate(idx)

        # 显示菜单
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

    def copy_selected(self):
        """复制选中项"""
        selection = self.listbox.curselection()
        if not selection:
            return

        idx = selection[0]
        content_hash, item, is_fixed = self._get_item_by_index(idx)

        if content_hash and item:
            self.clipboard_helper.set(item["content"])
            self._flash_item(idx)

    def toggle_fixed_selected(self):
        """固定/取消固定选中项"""
        selection = self.listbox.curselection()
        if not selection:
            return

        idx = selection[0]
        content_hash, item, is_fixed = self._get_item_by_index(idx)

        if content_hash:
            self.history.toggle_fixed(content_hash)
            self.refresh_list()

    def delete_selected(self):
        """删除选中项"""
        selection = self.listbox.curselection()
        if not selection:
            return

        idx = selection[0]
        content_hash, item, is_fixed = self._get_item_by_index(idx)

        if content_hash and item:
            preview = item["preview"][:30] + "..." if len(item["preview"]) > 30 else item["preview"]
            if messagebox.askyesno("确认删除", f"确定要删除这条记录吗？\n\n{preview}"):
                self.history.delete(content_hash)
                self.refresh_list()

    def clear_all(self):
        """清空所有历史"""
        if messagebox.askyesno("确认清空", "确定要清空所有剪贴板历史吗？\n(固定项不会被删除)"):
            # 保留固定项
            fixed_history = {k: v for k, v in self.history.history.items() if k in self.history.fixed_items}
            self.history.history = fixed_history
            self.history.save()
            self.refresh_list()

    def start_monitor(self):
        """启动剪贴板监控"""
        if self.monitor_running:
            return

        self.monitor_running = True

        try:
            self.last_content = self._clipboard_root.clipboard_get() or ""
        except:
            self.last_content = ""

        self.monitor_thread = threading.Thread(target=self._monitor_clipboard, daemon=True)
        self.monitor_thread.start()

    def _monitor_clipboard(self):
        """监控剪贴板变化"""
        while self.monitor_running:
            try:
                current = ""
                try:
                    current = self._clipboard_root.clipboard_get() or ""
                except:
                    pass

                if current != self.last_content and current.strip():
                    self.last_content = current

                    # 添加到历史
                    content_hash, is_fixed = self.history.add(current)
                    if content_hash:
                        self.history.save()

                        # 在主线程中更新UI
                        self.root.after(0, self._on_new_item)

                time.sleep(0.5)
            except Exception as e:
                time.sleep(1)

    def _on_new_item(self):
        """新项目添加到UI"""
        self.refresh_list()
        # 滚动到顶部
        self.listbox.yview_moveto(0)

    def on_close(self):
        """窗口关闭事件 - 最小化到后台运行"""
        self.root.withdraw()

    def stop_monitor(self):
        """停止监控"""
        self.monitor_running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1)
        if self._clipboard_root:
            self._clipboard_root.destroy()

    def show_window(self):
        """显示窗口"""
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()


def main():
    """应用入口"""
    # 设置高DPI支持
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass

    app = ClipTrayApp()
    app.root.mainloop()


if __name__ == "__main__":
    main()