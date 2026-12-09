"""Optional evidence visualization. Requires Pillow; not part of the Agent runtime."""

import json
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def main():
    offline = json.loads((ROOT / "evidence/offline-verified/verification.json").read_text())
    live = json.loads((ROOT / "evidence/deepseek-verified/verification.json").read_text())
    tests = (ROOT / "evidence/tests.log").read_text()
    if not tests.rstrip().endswith("OK"):
        raise ValueError("Unit tests did not pass")
    test_count = int(re.search(r"Ran (\d+) tests", tests).group(1))
    image = Image.new("RGB", (1600, 1120), "#f3f5f8")
    draw = ImageDraw.Draw(image)

    def text(x, y, value, size=28, color="#223044", bold=False):
        draw.text((x, y), value, fill=color, font=ImageFont.truetype(BOLD if bold else FONT, size))

    draw.rectangle((0, 0, 1600, 210), fill="#112238")
    text(64, 35, "AlgoCoach", 58, "#ffffff", True)
    text(65, 119, "Task8  /  算法学习辅导 Agent  /  真实运行验收摘要", 31, "#c7d8e9")
    text(65, 170, "2026-12-09 · Python 3.12.3 · Deep Agents 0.7.8 · 合成教学数据", 22, "#94acc3")

    for x, title, count, detail in [
        (64, "离线完整流程", offline["total_passed"], "预编排模型决策 · 真实图与工具"),
        (558, "DeepSeek 真实模型", live["total_passed"], "实时工具调用 · 新进程记忆恢复"),
        (1052, "单元测试", test_count, "边界评分 · 输入隔离 · 持久化"),
    ]:
        draw.rounded_rectangle((x, 250, x + 460, 465), 20, fill="#ffffff")
        text(x + 28, 270, title, 29, bold=True)
        text(x + 28, 314, f"{count}", 67, "#087f72", True)
        text(x + 142, 349, "PASS", 29, "#087f72", True)
        text(x + 28, 416, detail, 21, "#617184")

    text(64, 508, "四项课程能力，连成一条可验收的学习流程", 33, bold=True)
    items = [(64, "01  任务规划", "四项 Todo 与实际进度"),
             (440, "02  子 Agent", "概念讲解 → 练习教练"),
             (816, "03  文件系统", "讲解与练习交接、回读"),
             (1192, "04  长期记忆", "学生隔离、进程重启恢复")]
    for x, title, detail in items:
        draw.rounded_rectangle((x, 574, x + 340, 714), 16, fill="#e2eaf3")
        text(x + 20, 591, title, 27, bold=True)
        text(x + 20, 648, detail, 22)
        if x < 1192:
            text(x + 347, 614, "→", 26, "#7088a4")

    draw.rounded_rectangle((64, 756, 1536, 972), 18, fill="#ffffff")
    text(90, 779, "可复核的学习案例", 28, bold=True)
    text(90, 831, "[1, 2, 2, 2, 4]，x = 2：合成作答 2，正确左边界 1。", 28)
    text(90, 883, "评分工具定位错误 → 带来源的讲解 → 分层提示 → 新会话继续追问。", 27, "#087f72")
    text(64, 1001, "数据来源：evidence/*-verified/verification.json、study/feedback.json、tests.log", 22, "#617184")
    text(64, 1048, "本图由真实运行数据绘制，非平台截图；尚未进行真实学生教学效果测评。", 22, "#617184")
    target = ROOT / "evidence/verification-summary.png"
    image.save(target)
    print(target)


if __name__ == "__main__":
    main()
