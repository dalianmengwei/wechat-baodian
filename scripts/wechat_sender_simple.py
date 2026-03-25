#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信发送脚本 - 纯键盘操作版
基于已验证的稳定方案，不使用任何坐标点击
"""

import pyautogui
import time
import subprocess
import pyperclip
import sys
import os
from datetime import datetime

# 安全设置
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.3

# 截图保存目录
SCREENSHOT_DIR = "/tmp/wechat_screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)


def screenshot(step_name):
    """截图并保存"""
    timestamp = datetime.now().strftime("%H%M%S")
    filename = f"{step_name}_{timestamp}.png"
    filepath = os.path.join(SCREENSHOT_DIR, filename)
    subprocess.run(["/usr/sbin/screencapture", "-x", filepath], check=True)
    print(f"   📸 截图: {filepath}")
    return filepath


def send_wechat_message(contact_name, message):
    """
    发送微信消息 - 纯键盘操作版
    
    参数:
        contact_name: 联系人或群聊名称
        message: 消息内容
    
    返回:
        bool: 成功返回True，失败返回False
    """
    print("=" * 60)
    print("微信消息发送 - 纯键盘操作版")
    print("=" * 60)
    print(f"目标: {contact_name}")
    print(f"消息: {message}")
    print("=" * 60)

    try:
        # 步骤1: 激活微信
        print("\n[1/8] 激活微信...")
        subprocess.run(['osascript', '-e', 'tell application "WeChat" to activate'], check=True)
        time.sleep(2)
        screenshot("01_activated")

        # 步骤2: 清除状态
        print("\n[2/8] 清除状态...")
        # 确保微信窗口有焦点
        subprocess.run(['osascript', '-e', 'tell application "WeChat" to activate'], check=True)
        time.sleep(0.5)
        for _ in range(3):
            pyautogui.keyDown('esc')
            pyautogui.keyUp('esc')
            time.sleep(0.3)
        screenshot("02_cleared")

        # 步骤3: Cmd+F 打开搜索框
        print(f"\n[3/8] 搜索: {contact_name}...")
        # 再次确保微信窗口有焦点
        subprocess.run(['osascript', '-e', 'tell application "WeChat" to activate'], check=True)
        time.sleep(0.5)
        pyautogui.keyDown('command')
        pyautogui.keyDown('f')
        pyautogui.keyUp('f')
        pyautogui.keyUp('command')
        time.sleep(1.5)

        # 步骤4: 清空搜索框并输入联系人名称
        pyautogui.keyDown('command')
        pyautogui.keyDown('a')
        pyautogui.keyUp('a')
        pyautogui.keyUp('command')
        time.sleep(0.3)
        pyautogui.keyDown('delete')
        pyautogui.keyUp('delete')
        time.sleep(0.3)

        pyperclip.copy(contact_name)
        pyautogui.keyDown('command')
        pyautogui.keyDown('v')
        pyautogui.keyUp('v')
        pyautogui.keyUp('command')
        time.sleep(2)
        screenshot("03_searched")

        # 步骤5: 按回车选择联系人（个人直接选择，群聊需要额外处理）
        print("\n[5/8] 选择联系人...")
        pyautogui.keyDown('return')
        pyautogui.keyUp('return')
        time.sleep(2.5)
        screenshot("04_selected")

        # 步骤6: Esc 清除搜索状态
        print("\n[6/8] 清除搜索状态...")
        pyautogui.keyDown('esc')
        pyautogui.keyUp('esc')
        time.sleep(0.5)

        # 步骤7: 粘贴消息内容
        print("\n[7/8] 粘贴消息...")
        pyperclip.copy(message)
        pyautogui.keyDown('command')
        pyautogui.keyDown('v')
        pyautogui.keyUp('v')
        pyautogui.keyUp('command')
        time.sleep(1)
        screenshot("05_pasted")

        # 步骤8: 按回车发送
        print("\n[8/8] 发送消息...")
        pyautogui.keyDown('return')
        pyautogui.keyUp('return')
        time.sleep(1)
        screenshot("06_sent")

        # 最终验证
        print("\n[✓] 最终验证...")
        time.sleep(1)
        final_screenshot = screenshot("07_final")

        print("\n" + "=" * 60)
        print("✅ 发送流程执行完毕！")
        print(f"📸 所有截图保存在: {SCREENSHOT_DIR}")
        print("=" * 60)

        # 自动打开截图文件夹
        subprocess.run(['open', SCREENSHOT_DIR], check=False)
        return True

    except Exception as e:
        print(f"\n❌ 发送失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主入口"""
    if len(sys.argv) < 3:
        print("用法: python3 wechat_sender_simple.py <联系人> <消息>")
        print("示例: python3 wechat_sender_simple.py 张三 测试消息")
        return 1

    contact_name = sys.argv[1]
    message = sys.argv[2]

    success = send_wechat_message(contact_name, message)
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
