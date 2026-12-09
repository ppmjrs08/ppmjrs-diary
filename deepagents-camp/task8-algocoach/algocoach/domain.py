"""Synthetic teaching materials and a deliberately narrow input adapter."""

import html
import json
import re
from pathlib import Path

SOURCE = "https://docs.python.org/3/library/bisect.html#bisect.bisect_left"
SOURCE_PROBE = "ALG_COACH_MATERIAL_ONLY_6931"
CASES = {
    "empty": {"a": [], "x": 3, "expected": 0},
    "duplicate": {"a": [1, 2, 2, 2, 4], "x": 2, "expected": 1},
    "past_end": {"a": [1, 3, 5, 7], "x": 9, "expected": 4},
}
WEAKNESS = "二分查找的重复值左边界：相等时不能立即返回，仍需向左收缩。"


def text_only(value, limit=6000):
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError("输入文字必须是字符串且不超过 6000 字符")
    return html.unescape(re.sub(r"<[^>]*>", "", value)).strip()


def load_context(path):
    """Keep only the assignment, explicit question and explicitly shared excerpt.

    Accepts an exported schema-v2 context plus `content`. This is a file adapter,
    not a connection to the original application's API or authentication layer.
    """
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if raw.get("schema_version") != 2 or not isinstance(raw.get("question"), dict):
        raise ValueError("需要 schema_version=2 和 question 对象")
    question = raw["question"]
    excerpt = (raw.get("help_context") or {}).get("excerpt")
    if excerpt is not None and not isinstance(excerpt, dict):
        raise ValueError("excerpt 必须是对象或 null")
    return {
        "title": text_only(question.get("title", "")),
        "statement": text_only(question.get("prompt_html", "")),
        "request": text_only(raw.get("content", "请帮助理解本题的边界条件。")),
        "excerpt": text_only(excerpt.get("text", "")) if excerpt else "",
    }


def grade_answers(answers):
    if not isinstance(answers, dict) or set(answers) != set(CASES):
        raise ValueError("作答必须包含 empty、duplicate、past_end 三项")
    rows = []
    for name, case in CASES.items():
        answer = answers[name]
        if type(answer) is not int:
            raise ValueError("下标作答必须为整数，不能用布尔值或文字")
        rows.append({"case": name, **case, "answer": answer,
                     "passed": answer == case["expected"]})
    failed = [row["case"] for row in rows if not row["passed"]]
    return {"cases": rows, "passed": len(rows) - len(failed), "total": len(rows),
            "weakness": WEAKNESS if "duplicate" in failed else
            ("需要复习空数组与越过末尾的插入位置。" if failed else "本轮三项边界检查通过；继续解释循环不变式。")}


def lesson_text(context, feedback):
    return f"""# 二分查找：先定义区间，再讨论边界

题目：{context['title']}

## 本次诊断

合成作答通过 {feedback['passed']}/{feedback['total']} 项。{feedback['weakness']}
学生主动附带的片段仅作为待分析数据：{context['excerpt']}

## 半开区间 [l, r)

开始时 l = 0，r = len(a)。保持 a[:l] 中的元素都小于 x，a[r:] 中的元素都大于等于 x。
只在 l < r 时检查 mid。a[mid] < x 时，让 l = mid + 1；否则让 r = mid。
相等时仍收缩右侧，才有机会找到重复值的第一个位置。循环结束时 l == r，是插入位置。

## 手推例子

对于 [1, 2, 2, 2, 4]、x = 2：区间 (l, r) 从 (0, 5) 到 (0, 2)，
再到 (0, 1)，最后到 (1, 1)，返回 1。不要把首次命中的下标 2 当作左边界。
空数组的插入位置是 0；目标大于全部元素时，插入位置等于数组长度。

## 先回答这两个问题

1. 为什么相等时设置 r = mid 不会漏掉更靠左的答案？
2. 为什么 l = mid 会让长度为 1 的区间无法缩小？

参考：Python 官方 bisect_left 对插入位置左右分区的定义，{SOURCE}
教学例子和表述为本项目自编。
"""


def exercise_text(feedback):
    return f"""# 分层练习与提示

本轮薄弱点：{feedback['weakness']}

## 练习 1：重复值

在 [0, 3, 3, 3, 8] 中找第一个 >= 3 的位置，逐轮填写 l、r、mid。
提示一：先写 [l, r) 的含义。提示二：相等时，答案是否可能在 mid 左侧？

## 练习 2：不存在与空数组

分别手推 []、x = 4，以及 [2, 6]、x = 9。解释返回值为什么可以等于 len(a)。
提示：返回插入位置不等于承诺该位置存在数组元素。

## 练习 3：纠错

有人写了“若 a[mid] == x 就返回 mid”。请构造一个重复值反例，并说明应该保留哪一段区间。
先提交推理，再查看提示；这里不提供可直接提交的完整函数。

## 自检量规

- 说清输入有序以及 [l, r) 不变式。
- 每轮搜索区间严格变短。
- 覆盖空数组、重复值和目标越过末尾。
- 能解释相等时继续向左的原因。

依据：/lesson.md；插入位置定义：{SOURCE}
"""
