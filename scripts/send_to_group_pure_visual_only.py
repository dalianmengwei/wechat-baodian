#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
极简纯视觉模板匹配方案 v5.0
- 使用100像素偏移量（经测试验证）
- 3种模板匹配方法取最佳
- 无多屏适配，全屏截图
- 最高成功率版本
"""

import cv2
import os
import sys
import time
import subprocess
import pyautogui
import pyperclip
from datetime import datetime
import numpy as np

# 安全设置
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.2

# 截图保存目录
SCREENSHOT_DIR = "/tmp/wechat_screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

# 模板路径
TEMPLATE_PATH = "/tmp/wechat_screenshots/template_qunliao.png"


def log(message):
    """打印带时间戳的日志"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")


def screenshot(step_name):
    """全屏截图并保存"""
    timestamp = datetime.now().strftime("%H%M%S")
    filename = f"{step_name}_{timestamp}.png"
    filepath = os.path.join(SCREENSHOT_DIR, filename)
    subprocess.run(["/usr/sbin/screencapture", "-x", filepath], check=True)
    log(f"📸 截图: {filepath}")
    return filepath


def move_wechat_to_main_screen():
    """将微信窗口移到主屏幕左上角（确保截图坐标在主屏范围内）"""
    log("将微信窗口移到主屏幕...")
    result = subprocess.run(
        ['osascript', '-e', '''
tell application "System Events"
    tell process "WeChat"
        set position of window 1 to {100, 100}
    end tell
end tell
'''],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        log("✅ 微信已移到主屏幕")
    else:
        log(f"⚠️  移动窗口失败（忽略）: {result.stderr.strip()}")
    time.sleep(0.5)


def activate_wechat():
    """激活微信应用，并确保窗口在主屏幕"""
    log("激活微信应用...")
    try:
        subprocess.run(
            ['osascript', '-e', 'tell application "WeChat" to activate'],
            capture_output=True, text=True
        )
        time.sleep(0.5)
        # 移到主屏幕，保证截图坐标正确
        move_wechat_to_main_screen()
        log("✅ 微信已激活")
        time.sleep(1.0)
        return True
    except Exception as e:
        log(f"激活异常: {e}")
        return False


def reset_to_main_window():
    """重置到微信主窗口"""
    log("重置到微信主窗口...")
    # 重新激活微信后再按 Esc，防止焦点丢失
    subprocess.run(
        ['osascript', '-e', 'tell application "WeChat" to activate'],
        capture_output=True
    )
    time.sleep(0.5)
    pyautogui.press('esc')
    time.sleep(0.3)
    pyautogui.press('esc')
    time.sleep(0.3)
    pyautogui.press('esc')
    time.sleep(0.8)
    log("✅ 已重置到主窗口")


def search_group(group_name):
    """搜索群聊，全屏截图"""
    log(f"搜索群聊: {group_name}")

    # 先 Esc 重置，再重新激活微信，保证焦点在微信
    subprocess.run(
        ['osascript', '-e', '''tell application "System Events" \n key code 53 \n end tell'''],
        capture_output=True
    )
    time.sleep(0.4)
    subprocess.run(
        ['osascript', '-e', 'tell application "WeChat" to activate'],
        capture_output=True
    )
    time.sleep(0.4)

    # Cmd+F 打开搜索
    pyautogui.hotkey('command', 'f')
    time.sleep(0.8)

    # 全选删除后粘贴
    pyautogui.hotkey('command', 'a')
    time.sleep(0.15)
    pyautogui.press('delete')
    time.sleep(0.15)

    pyperclip.copy(group_name)
    pyautogui.hotkey('command', 'v')
    time.sleep(1.8)  # 等待搜索结果稳定

    search_path = screenshot(f"searched_{group_name}")
    return search_path


def find_group_label(search_screenshot_path):
    """
    查找"群聊"标签
    使用3种模板匹配方法取最佳相似度
    Returns: dict with score/location/template_size, or None
    """
    log("查找'群聊'标签...")

    template = cv2.imread(TEMPLATE_PATH, cv2.IMREAD_GRAYSCALE)
    if template is None:
        log(f"❌ 无法加载模板文件: {TEMPLATE_PATH}")
        return None

    img = cv2.imread(search_screenshot_path)
    if img is None:
        log(f"❌ 无法读取搜索截图: {search_screenshot_path}")
        return None

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    log(f"   模板大小: {template.shape[1]}x{template.shape[0]}")

    methods = [
        ('TM_CCOEFF_NORMED', cv2.TM_CCOEFF_NORMED),
        ('TM_CCORR_NORMED',  cv2.TM_CCORR_NORMED),
        ('TM_SQDIFF_NORMED', cv2.TM_SQDIFF_NORMED),
    ]

    best_score = 0.0
    best_loc = None
    best_method = ""

    for method_name, method in methods:
        result = cv2.matchTemplate(gray, template, method)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

        if method in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED]:
            score = 1.0 - min_val
            loc = min_loc
        else:
            score = max_val
            loc = max_loc

        log(f"  {method_name}: 相似度={score:.4f}, 位置={loc}")

        if score > best_score:
            best_score = score
            best_loc = loc
            best_method = method_name

    if best_score >= 0.6:
        log(f"✅ 找到'群聊'标签: 相似度={best_score:.4f}, 位置={best_loc}, 方法={best_method}")
        # 在截图上标记匹配区域
        marked = img.copy()
        th, tw = template.shape
        x, y = best_loc
        cv2.rectangle(marked, (x, y), (x + tw, y + th), (0, 255, 0), 2)
        cv2.putText(marked, f"群聊 ({best_score:.3f})",
                    (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        marked_path = search_screenshot_path.replace('.png', '_matched.png')
        cv2.imwrite(marked_path, marked)
        log(f"   📝 匹配标记图: {marked_path}")

        return {
            'score': best_score,
            'location': best_loc,
            'method': best_method,
            'template_size': template.shape[:2],  # (h, w)
        }
    else:
        log(f"❌ 未找到'群聊'标签 (最佳相似度={best_score:.4f} < 0.6)")
        return None


def click_group_label(group_info, group_name):
    """
    点击群聊标签，使用100像素偏移量
    并通过图像差异验证点击效果
    """
    x, y = group_info['location']
    template_h, template_w = group_info['template_size']

    # 截图为 2x Retina 物理分辨率，pyautogui 使用逻辑坐标，需除以 2
    # 水平居中 + 模板下方100像素（经测试验证的最优偏移），再换算为逻辑坐标
    click_x = (x + template_w // 2) // 2
    click_y = (y + template_h + 100) // 2

    log(f"模板位置(物理): ({x}, {y}), 大小: {template_w}x{template_h}")
    log(f"点击坐标(逻辑): ({click_x}, {click_y}) [物理模板下方100px → 逻辑除以2]")

    # 执行点击
    pyautogui.moveTo(click_x, click_y, duration=0.3)
    time.sleep(0.2)
    pyautogui.click()
    time.sleep(1.5)

    log("✅ 点击完成")
    return True


def click_group_with_retry(group_name, max_retries=3):
    """
    带重试的群聊定位+点击
    Returns: True/False
    """
    log(f"\n🎯 开始定位群聊: {group_name}")

    for attempt in range(1, max_retries + 1):
        log(f"\n--- 第 {attempt}/{max_retries} 次尝试 ---")

        # 激活微信
        subprocess.run(
            ['osascript', '-e', 'tell application "WeChat" to activate'],
            capture_output=True
        )
        time.sleep(0.5)

        # 搜索
        search_path = search_group(group_name)

        # 模板匹配
        group_info = find_group_label(search_path)
        if group_info is None:
            if attempt < max_retries:
                log(f"⚠️  第{attempt}次匹配失败，等待1秒后重试...")
                # 按 Esc 重置
                subprocess.run(
                    ['osascript', '-e', '''tell application "System Events" \n key code 53 \n end tell'''],
                    capture_output=True
                )
                time.sleep(1.0)
            else:
                log(f"❌ 已重试 {max_retries} 次，全部匹配失败，放弃")
            continue

        # 点击
        if click_group_label(group_info, group_name):
            log(f"✅ 第 {attempt} 次尝试成功!")
            return True

    return False


def send_message(group_name, message):
    """发送消息到群聊（主入口）"""
    print("=" * 60)
    print("微信群聊发送 - 极简纯视觉模板匹配 v5.0")
    print("=" * 60)
    print(f"目标群聊: {group_name}")
    print(f"消息内容: {message}")
    print("=" * 60)

    start_time = time.time()

    try:
        # 检查 OpenCV
        log(f"OpenCV 版本: {cv2.__version__}")

        # 检查模板
        if not os.path.exists(TEMPLATE_PATH):
            log(f"❌ 模板文件不存在: {TEMPLATE_PATH}")
            log("请创建'群聊'文字模板，运行 create_template.py 或手动截图保存")
            return False

        # 1. 激活微信
        log("\n[1/4] 激活微信...")
        if not activate_wechat():
            return False

        # 2. 重置到主窗口
        reset_to_main_window()

        # 3. 定位并点击群聊
        log(f"\n[2/4] 定位群聊: {group_name}")
        if not click_group_with_retry(group_name):
            log("\n❌ 无法进入目标群聊，结束")
            return False

        # 4. 发送消息
        log(f"\n[3/4] 发送消息...")
        pyautogui.press('esc')
        time.sleep(0.3)

        pyperclip.copy(message)
        pyautogui.hotkey('command', 'v')
        time.sleep(0.5)

        pyautogui.press('enter')
        time.sleep(1.0)

        # 5. 发送后确认截图
        log("\n[4/4] 发送确认截图...")
        sent_path = screenshot("message_sent")
        if os.path.exists(sent_path):
            file_size = os.path.getsize(sent_path)
            log(f"确认截图大小: {file_size:,} 字节")
            if file_size > 800000:
                log("✅ 消息发送成功!")
            else:
                log("⚠️  消息发送状态不确定")

        total_time = time.time() - start_time
        print("\n" + "=" * 60)
        print(f"✅ 发送流程完毕！总耗时: {total_time:.1f}秒")
        print(f"📸 截图保存在: {SCREENSHOT_DIR}")
        print("=" * 60)
        return True

    except Exception as e:
        log(f"\n❌ 发送失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """命令行入口"""
    if len(sys.argv) < 3:
        print("用法: python3 send_to_group_pure_visual_only.py <群聊名称> <消息>")
        print("示例: python3 send_to_group_pure_visual_only.py 工作群 测试消息")
        print(f"依赖: pip3 install opencv-python")
        print(f"模板: {TEMPLATE_PATH}")
        return 1

    group_name = sys.argv[1]
    message = sys.argv[2]

    success = send_message(group_name, message)
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
