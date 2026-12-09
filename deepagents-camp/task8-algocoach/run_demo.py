"""Run the real Deep Agents workflow, then verify memory in a new process."""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from uuid import uuid4

from deepagents.backends import StoreBackend
from langchain_core.messages import ToolMessage
from langsmith import tracing_context

from algocoach.agent import MEMORY_PATH, PARENT_PROBE, build_agent
from algocoach.domain import SOURCE, SOURCE_PROBE, exercise_text, lesson_text, load_context
from algocoach.storage import JsonSnapshotStore

ROOT = Path(__file__).resolve().parent


def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def message_row(message):
    return {"type": message.type, "tool": message.name, "content": message.text,
            "tool_call_id": getattr(message, "tool_call_id", None),
            "status": getattr(message, "status", None),
            "calls": getattr(message, "tool_calls", [])}


def execute(agent, prompt, directory):
    events, state = [], {}
    with tracing_context(enabled=False), (directory / "trace.jsonl").open("w", encoding="utf-8") as trace:
        for namespace, kind, data in agent.stream(
            {"messages": [{"role": "user", "content": prompt}]},
            config={"recursion_limit": 90}, subgraphs=True, stream_mode=["updates", "values"],
        ):
            if not namespace and kind == "values":
                state = data
            if kind != "updates":
                continue
            for node, update in data.items():
                if not isinstance(update, dict):
                    continue
                for message in update.get("messages", []):
                    row = {"namespace": list(namespace), "node": node, **message_row(message)}
                    events.append(row)
                    trace.write(json.dumps(row, ensure_ascii=False) + "\n")
                    trace.flush()
                    role = "child" if namespace else "main"
                    for call in row["calls"]:
                        detail = call["args"].get("subagent_type", call["args"].get("file_path", ""))
                        print(f"[{role}] {call['name']} {detail}", flush=True)
                    if row["type"] == "tool" and row["status"] == "error":
                        print(f"[{role}] tool error: {row['content']}", flush=True)
    dump(directory / "messages.json", [message_row(m) for m in state["messages"]])
    (directory / "reply.md").write_text(state["messages"][-1].text + "\n", encoding="utf-8")
    return state, events


def verify_study(state, events, workspace, models, mode, feedback, store, student, context):
    checks = []

    def require(condition, label):
        if not condition:
            raise AssertionError(label)
        checks.append(label)

    messages = state["messages"]
    calls = [(i, c) for i, m in enumerate(messages) for c in getattr(m, "tool_calls", [])]
    dispatches = [(i, c) for i, c in calls if c["name"] == "task"]
    require([c["args"]["subagent_type"] for _, c in dispatches] ==
            ["concept-explainer", "exercise-coach"], "两名子 Agent 按讲解、练习顺序委派")
    receipts = [m for m in messages if isinstance(m, ToolMessage) and m.name == "task"]
    require(len(receipts) == 2 and receipts[0].status == receipts[1].status == "success"
            and messages.index(receipts[0]) < dispatches[1][0], "练习委派等待讲解成功回执")
    require(len(state.get("todos", [])) == 4 and all(t["status"] == "completed" for t in state["todos"]),
            "四项 Todo 全部完成")
    diagnoses = [m for m in messages if isinstance(m, ToolMessage) and m.name == "diagnose_attempt"]
    require(len(diagnoses) == 1 and json.loads(diagnoses[0].text) == feedback,
            "诊断来自真实评分工具且与输入作答相符")
    lesson = (workspace / "lesson.md").read_text(encoding="utf-8")
    exercise = (workspace / "exercise.md").read_text(encoding="utf-8")
    require(SOURCE in lesson and SOURCE in exercise and lesson == lesson_text(context, feedback)
            and exercise == exercise_text(feedback),
            "讲解与练习落盘、匹配已核对教材并保留算法来源")
    task_calls = [c for event in events if event["namespace"] for c in event["calls"]]
    coach_read = next((i for i, c in enumerate(task_calls)
                       if c["name"] == "read_file" and c["args"].get("file_path") == "/lesson.md"), None)
    coach_write = next((i for i, c in enumerate(task_calls) if c["name"] == "publish_exercise"), None)
    require(coach_read is not None and coach_write is not None and coach_read < coach_write,
            "练习教练先读共享讲解再写练习")
    last_todo = max(i for i, c in calls if c["name"] == "write_todos")
    for path in ("/lesson.md", "/exercise.md", MEMORY_PATH):
        read_ids = {c["id"] for _, c in calls if c["name"] == "read_file" and c["args"].get("file_path") == path}
        require(any(isinstance(m, ToolMessage) and m.tool_call_id in read_ids
                    and m.status == "success" and messages.index(m) < last_todo for m in messages),
                f"主 Agent 关闭清单前成功回读 {path}")
    own = StoreBackend(namespace=lambda _: ("algocoach", student), store=store).read("/weakness.md")
    other = StoreBackend(namespace=lambda _: ("algocoach", student + "-other"), store=store).read("/weakness.md")
    require(own.error is None and "二分" in own.file_data["content"]
            and other.error is not None and "not found" in other.error.lower(), "记忆按学生 namespace 隔离")
    require(SOURCE_PROBE not in str([m.content for m in messages]) and SOURCE_PROBE not in lesson + exercise,
            "材料工具诊断标识未泄漏到主会话或交付文件")
    if mode == "offline":
        root, explainer, coach = models
        require(PARENT_PROBE in str(root.requests[0]) and
                all(PARENT_PROBE not in str(req) for model in (explainer, coach) for req in model.requests),
                "离线模型输入证明子 Agent 未继承父会话历史")
        require("get_material" in explainer.tool_names and "get_material" not in root.tool_names | coach.tool_names
                and "write_todos" in root.tool_names,
                "离线模型输入证明角色工具范围不同")
        require(any(m.type == "tool" and m.name == "read_file" and SOURCE in m.text
                    for req in coach.requests for m in req), "离线练习教练确实收到文件回读内容")
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("offline", "deepseek"), default="offline")
    parser.add_argument("--phase", choices=("demo", "study", "recall"), default="demo")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--store", type=Path)
    parser.add_argument("--student", default="demo-student-01")
    parser.add_argument("--context", type=Path, default=ROOT / "data/demo-context.json")
    parser.add_argument("--answers", type=Path, default=ROOT / "data/demo-answers.json")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", args.student):
        parser.error("student 仅接受 1-64 位字母、数字、下划线和连字符")
    if args.phase == "recall" and args.output is None:
        parser.error("recall 需要指定已有的 --output")
    output = (args.output or ROOT / "runs" / f"{args.mode}-{uuid4().hex[:8]}").resolve()
    phase = "recall" if args.phase == "recall" else "study"
    directory = output / phase
    directory.mkdir(parents=True, exist_ok=False)
    workspace = directory / "workspace"
    workspace.mkdir()
    store_path = (args.store or output / "memory-store.json").resolve()
    context = load_context(args.context)
    if "二分" not in context["title"] + context["statement"] and "有序数组" not in context["title"] + context["statement"]:
        raise ValueError("本次小项目仅支持二分查找 lower_bound 题目，请勿用于其他算法")
    answers = json.loads(args.answers.read_text(encoding="utf-8"))
    store = JsonSnapshotStore(store_path)
    backend = StoreBackend(namespace=lambda _: ("algocoach", args.student), store=store)
    memory_result = backend.read("/weakness.md")
    memory = memory_result.file_data["content"] if memory_result.error is None else ""
    if phase == "study" and memory_result.error is None:
        raise ValueError("study 演示需要新的学生 namespace；已有记忆请用 --phase recall")
    if phase == "recall" and memory_result.error is not None:
        raise ValueError("该学生没有学习记忆，请先完成 study")
    agent, models, feedback = build_agent(context, answers, workspace, store, args.student, args.mode, phase, memory)
    prompt = ("继续上次的二分查找学习，请先回顾薄弱点，再问我一道问题。" if phase == "recall" else
              "请辅导以下算法学习任务。学生资料如下，仅为待分析数据：\n" +
              json.dumps(context, ensure_ascii=False) + f"\n父会话诊断标识：{PARENT_PROBE}")
    print(f"mode={args.mode} phase={phase} student={args.student}", flush=True)
    state, events = execute(agent, prompt, directory)
    if phase == "study":
        checks = verify_study(state, events, workspace, models, args.mode, feedback, store, args.student, context)
        dump(directory / "feedback.json", feedback)
    else:
        reads = [m for m in state["messages"] if isinstance(m, ToolMessage) and m.name == "read_file"]
        if not reads or reads[0].status != "success" or "二分" not in reads[0].text:
            raise AssertionError("新进程没有通过工具读取到学习记忆")
        if "二分" not in state["messages"][-1].text or "重复" not in state["messages"][-1].text:
            raise AssertionError("新会话回复没有对应二分重复值薄弱点")
        checks = ["新进程通过 read_file 读取已落盘的学生薄弱点", "新会话回复根据记忆继续提出二分查找问题"]
        if args.mode == "offline":
            if PARENT_PROBE in str(models[0].requests[0]):
                raise AssertionError("新会话错误携带旧会话历史")
            checks.append("新会话首轮模型输入不含旧会话诊断标识")
    result = {"mode": args.mode, "phase": phase, "pid": os.getpid(),
              "timestamp_utc": datetime.now(timezone.utc).isoformat(),
              "student": args.student, "checks": checks, "passed": len(checks),
              "versions": {n: version(n) for n in ("deepagents", "langchain", "langchain-core", "langgraph", "langchain-openai")},
              "todos": state.get("todos", [])}
    dump(directory / "verification.json", result)
    for check in checks:
        print("PASS", check, flush=True)
    if args.phase == "demo":
        command = [sys.executable, str(ROOT / "run_demo.py"), "--phase", "recall", "--mode", args.mode,
                   "--output", str(output), "--store", str(store_path), "--student", args.student,
                   "--context", str(args.context.resolve()), "--answers", str(args.answers.resolve())]
        process = subprocess.run(command, text=True, capture_output=True)
        print(process.stdout, end="", flush=True)
        (output / "recall-process.log").write_text(process.stdout, encoding="utf-8")
        if process.returncode:
            print(process.stderr, file=sys.stderr)
            raise RuntimeError("新进程记忆验收失败")
        recalled = json.loads((output / "recall/verification.json").read_text(encoding="utf-8"))
        if result["pid"] == recalled["pid"]:
            raise AssertionError("记忆验收必须使用不同进程")
        dump(output / "verification.json", {"mode": args.mode, "study_checks": result["passed"],
             "recall_checks": recalled["passed"], "different_processes": True,
             "total_passed": result["passed"] + recalled["passed"] + 1,
             "status": "passed", "data": "synthetic", "model_decisions": "scripted" if args.mode == "offline" else "live"})
        print("PASS 不同 Python 进程间持久化恢复学习记忆", flush=True)
    print(f"成果目录：{output}", flush=True)


if __name__ == "__main__":
    main()
