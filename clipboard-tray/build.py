#!/usr/bin/env python3
"""
ClipTray Build Script
使用 PyInstaller 打包为可执行文件
"""

import os
import sys
import subprocess

# 确保在项目目录运行
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_pyinstaller():
    """检查 PyInstaller 是否已安装"""
    try:
        import PyInstaller
        return True
    except ImportError:
        return False

def install_pyinstaller():
    """安装 PyInstaller"""
    print("正在安装 PyInstaller...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

def build_mac():
    """macOS 打包"""
    print("正在为 macOS 打包...")
    subprocess.check_call([
        sys.executable, "-m", "PyInstaller",
        "--name=ClipTray",
        "--onedir",
        "--windowed",
        "--noconfirm",
        "--clean",
        "--add-data=data:data",
        "main.py"
    ])
    print("\n打包完成！")
    print("可执行文件位于: dist/ClipTray.app")

def build_windows():
    """Windows 打包"""
    print("正在为 Windows 打包...")
    subprocess.check_call([
        sys.executable, "-m", "PyInstaller",
        "--name=ClipTray",
        "--onedir",
        "--noconfirm",
        "--clean",
        "--icon=NONE",
        "--add-data=data;data",
        "main.py"
    ])
    print("\n打包完成！")
    print("可执行文件位于: dist/ClipTray/ClipTray.exe")

def build_linux():
    """Linux 打包"""
    print("正在为 Linux 打包...")
    subprocess.check_call([
        sys.executable, "-m", "PyInstaller",
        "--name=ClipTray",
        "--onedir",
        "--noconfirm",
        "--clean",
        "--add-data=data:data",
        "main.py"
    ])
    print("\n打包完成！")
    print("可执行文件位于: dist/ClipTray/ClipTray")

def main():
    if not check_pyinstaller():
        install_pyinstaller()

    platform = sys.platform

    if platform == "darwin":
        build_mac()
    elif platform == "win32":
        build_windows()
    else:
        build_linux()

if __name__ == "__main__":
    main()