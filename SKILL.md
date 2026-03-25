# 微信宝典 - macOS 微信自动化发送

自动化 macOS 微信消息发送，支持个人联系人和群聊。

## 功能

- 发送消息给个人联系人
- 发送消息给群聊（视觉模板匹配）
- 纯键盘操作，稳定可靠
- 自动处理 Retina 屏幕坐标换算
- 支持多屏幕环境

## 使用场景

- 定时消息提醒
- 自动化通知发送
- 批量消息处理

## 使用方法

### 1. 发送给个人联系人

```python
import subprocess

def send_wechat(contact, message):
    result = subprocess.run(
        ['python3', '<SKILL_DIR>/scripts/wechat_sender_simple.py', contact, message],
        capture_output=True, text=True, timeout=40
    )
    return result.returncode == 0

# 示例
send_wechat("联系人名称", "消息内容")
```

### 2. 发送给群聊

```python
import subprocess

def send_wechat_group(group_name, message):
    result = subprocess.run(
        ['python3', '<SKILL_DIR>/scripts/send_to_group_pure_visual_only.py', group_name, message],
        capture_output=True, text=True, timeout=40
    )
    return result.returncode == 0

# 示例
send_wechat_group("群聊名称", "消息内容")
```

## 环境要求

1. **macOS 系统**
2. **微信已登录**并保持运行
3. **辅助功能权限**: 系统设置 > 安全性与隐私 > 辅助功能 > 微信
4. **Python 依赖**:
   ```bash
   pip3 install pyautogui pyperclip opencv-python
   ```

## 核心规范

### 焦点管理（关键）

所有键盘操作前必须确保微信窗口有焦点：

```python
# 关键步骤前重新激活微信
subprocess.run(['osascript', '-e', 'tell application "WeChat" to activate'], check=True)
time.sleep(0.5)  # 等待激活完成
```

必须在以下位置重新激活：
- 清除状态前（Esc键后）
- 打开搜索框前（Cmd+F）

### 群聊发送原理

1. 激活微信并移到主屏幕
2. Cmd+F 搜索群聊名称
3. 截图搜索结果区域
4. 模板匹配"群聊"标签（OpenCV）
5. 计算点击位置并点击
6. 粘贴消息并发送

### 相似度阈值

| 相似度 | 含义 | 处理 |
|--------|------|------|
| 0.99+ | 完美匹配 | 正常发送 |
| 0.90-0.98 | 低置信度 | 警告，建议确认 |
| < 0.90 | 匹配失败 | 群聊可能不存在 |

## 文件说明

- `wechat_sender_simple.py` - 个人联系人发送（纯键盘）
- `send_to_group_pure_visual_only.py` - 群聊发送（视觉模板匹配）
- `template_qunliao.png` - "群聊"标签模板（需自行创建）

## 创建群聊模板

1. 打开微信，搜索任意群聊
2. 截图搜索结果中的"群聊"标签
3. 裁剪为 80×45px 左右大小
4. 保存到 `/tmp/wechat_screenshots/template_qunliao.png`

## 注意事项

- 发送前确保微信窗口可见
- 避免在发送过程中操作鼠标键盘
- 首次使用建议先用测试消息验证
- 频繁发送可能被微信限制

## 技术细节

### Retina 屏幕处理

```python
# 截图是物理分辨率(2x)，pyautogui 使用逻辑坐标
click_x = (x + template_w // 2) // 2  # 物理→逻辑
click_y = (y + template_h + 100) // 2
```

### 多屏幕适配

脚本会自动将微信窗口移到主屏幕左上角，确保坐标正确。

## 故障排查

1. **搜索框未打开**: 检查焦点管理，确保 Esc 后重新激活微信
2. **点击位置错误**: 检查 Retina 坐标换算
3. **模板匹配失败**: 检查模板文件是否存在，重新创建模板
4. **发送失败**: 查看 `/tmp/wechat_screenshots/` 中的截图

## 版本历史

- v2.0 - 稳定版本，支持主屏+副屏，Retina坐标自动换算
- v1.0 - 初始版本，纯键盘操作方案
