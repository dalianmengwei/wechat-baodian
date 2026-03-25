#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信发送 Skill 使用示例
"""

import subprocess
import sys
import os

# 获取脚本目录
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def send_wechat(contact, message):
    """
    发送消息给个人联系人
    
    参数:
        contact: 联系人名称
        message: 消息内容
    
    返回:
        bool: 是否成功
    """
    script_path = os.path.join(SCRIPT_DIR, "scripts", "wechat_sender_simple.py")
    result = subprocess.run(
        ['python3', script_path, contact, message],
        capture_output=True, text=True, timeout=40
    )
    return result.returncode == 0


def send_wechat_group(group_name, message):
    """
    发送消息给群聊
    
    参数:
        group_name: 群聊名称
        message: 消息内容
    
    返回:
        bool: 是否成功
    """
    script_path = os.path.join(SCRIPT_DIR, "scripts", "send_to_group_pure_visual_only.py")
    result = subprocess.run(
        ['python3', script_path, group_name, message],
        capture_output=True, text=True, timeout=40
    )
    return result.returncode == 0


def main():
    """示例用法"""
    print("微信发送 Skill 示例")
    print("=" * 60)
    
    # 示例1: 发送给个人
    # success = send_wechat("联系人名称", "测试消息")
    # print(f"发送给个人: {'成功' if success else '失败'}")
    
    # 示例2: 发送给群聊
    # success = send_wechat_group("群聊名称", "测试消息")
    # print(f"发送给群聊: {'成功' if success else '失败'}")
    
    print("请取消注释上面的代码并修改参数后运行")
    print()
    print("命令行用法:")
    print("  python3 scripts/wechat_sender_simple.py '联系人' '消息'")
    print("  python3 scripts/send_to_group_pure_visual_only.py '群聊' '消息'")


if __name__ == "__main__":
    main()
