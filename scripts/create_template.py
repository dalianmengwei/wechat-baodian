#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建"群聊"标签模板
运行此脚本，按提示截图并裁剪模板
"""

import cv2
import os
import subprocess
import time
import sys

TEMPLATE_PATH = "/tmp/wechat_screenshots/template_qunliao.png"


def main():
    print("=" * 60)
    print("创建微信'群聊'标签模板")
    print("=" * 60)
    print()
    print("步骤:")
    print("1. 确保微信已登录并可见")
    print("2. 在微信中搜索任意群聊名称")
    print("3. 看到搜索结果中的'群聊'标签")
    print("4. 按回车开始截图")
    print()
    
    input("准备好后按回车继续...")
    
    # 截图
    os.makedirs("/tmp/wechat_screenshots", exist_ok=True)
    screenshot_path = "/tmp/wechat_screenshots/temp_search_result.png"
    
    print("\n正在截图...")
    subprocess.run(["/usr/sbin/screencapture", "-x", screenshot_path], check=True)
    print(f"截图已保存: {screenshot_path}")
    
    # 读取截图
    img = cv2.imread(screenshot_path)
    if img is None:
        print("❌ 无法读取截图")
        return 1
    
    print(f"截图尺寸: {img.shape[1]}x{img.shape[0]}")
    print()
    print("请手动裁剪'群聊'标签区域:")
    print("- 使用图像编辑工具打开截图")
    print(f"- 裁剪'群聊'文字标签（建议 80x45px 左右）")
    print(f"- 保存到: {TEMPLATE_PATH}")
    print()
    
    # 尝试自动检测
    print("尝试自动检测...")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 简单的边缘检测来定位可能的标签区域
    # 这里只是示例，实际可能需要更复杂的处理
    print("提示: 手动裁剪更可靠")
    print()
    
    # 打开截图文件夹
    subprocess.run(["open", "/tmp/wechat_screenshots"], check=False)
    
    print(f"请手动创建模板并保存到: {TEMPLATE_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
