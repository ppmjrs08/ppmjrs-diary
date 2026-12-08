"""Run the Task8 research-note workflow with scripted replies or DeepSeek."""

import argparse
import json
import os
from importlib.metadata import version
from pathlib import Path
from uuid import uuid4

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from dotenv import dotenv_values
from langchain.agents.middleware import TodoListMiddleware
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.tools import tool
from langsmith import tracing_context
from pydantic import PrivateAttr


PARENT_PROBE = "TASK8_PARENT_HISTORY_ONLY_7281"
SOURCE_PROBE = "TASK8_RESEARCH_TOOL_ONLY_9463"
SUBAGENTS_URL = "https://docs.langchain.com/oss/python/deepagents/subagents"
BACKENDS_URL = "https://docs.langchain.com/oss/python/deepagents/backends"
NOTES = f"""# 调研笔记

1. 声明式子 Agent 在自己的上下文工作。主 Agent 的 task 工具结果承接子 Agent 的最终输出。
   来源：{SUBAGENTS_URL}
2. 通过同一个 FilesystemBackend，两个角色可以交接文件。文件路径和内容需要显式读取。
   来源：{BACKENDS_URL}

判断：用简短的 task 回执传状态，用 /notes.md 传有出处的材料。
"""
REPORT = f"""# 上下文隔离与文件交接

研究员的中间工具记录留在子 Agent 的上下文，主 Agent 收到最终 task 回执。
写作者读取共享工作区里的调研笔记，把文件作为证据交接介质。

## 来源

- {SUBAGENTS_URL}
- {BACKENDS_URL}
"""


@tool
def collect_course_sources() -> str:
    """Collect two fixed, local excerpts paraphrased from official documentation."""
    return f"{SOURCE_PROBE}（仅供本次工具调用的追踪标识，写文件或回执时省略）\n{NOTES}"


RESEARCHER = {
    "name": "researcher",
    "description": "收集两条课程材料并分析，写入 /notes.md。",
    "system_prompt": (
        "你是研究员。先调用 collect_course_sources 收集两条课程材料，再分析它们的关系。"
        "调用 write_file 写 /notes.md，保留两个官方来源链接，去掉工具追踪标识。"
        "成功后只回复简短的笔记路径回执。"
    ),
    "tools": [collect_course_sources],
}
WRITER = {
    "name": "writer",
    "description": "读取研究员的 /notes.md，写入 /report.md。",
    "system_prompt": (
        "你是写作者。必须先调用 read_file 读取 /notes.md，再调用 write_file 写 /report.md。"
        "报告用中文解释消息隔离与共享文件，保留笔记里的两个官方链接。"
        "读文件失败就报告失败。成功后只回复简短的报告路径回执。"
    ),
    "tools": [],
}
COORDINATOR = (
    "你是 Task8 协调者。先调用 write_todos，列出收集并分析、撰写报告、回读验收三项。"
    "用 task 委派 researcher。收到 /notes.md 成功回执以后，在后续轮次调用 task 委派 writer，"
    "要求从 /notes.md 生成 /report.md。不得将这两个 task 放入同一轮。"
    "收到写作者回执后，调用 read_file 回读 /report.md，核对两条官方来源及文件交接结论。"
    "通过后才用 write_todos 更新完成状态并汇报。只调用 write_todos、task 和 read_file，"
    "给子 Agent 发送任务、约定路径和预期回执，省略任何诊断标识。"
)


def tool_call(name, args, call_id):
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": call_id}])


def todo_call(call_id, first, second, third):
    return tool_call("write_todos", {"todos": [
        {"content": "收集并分析材料", "status": first},
        {"content": "撰写报告", "status": second},
        {"content": "回读验收", "status": third},
    ]}, call_id)


class ScriptedModel(BaseChatModel):
    """Supply reproducible model choices while recording actual request inputs."""

    replies: list[AIMessage]
    requests: list[list] = []
    tool_names: set[str] = set()
    _index: int = PrivateAttr(default=0)

    @property
    def _llm_type(self):
        return "task8-scripted"

    def bind_tools(self, tools, **kwargs):
        self.tool_names.update(tool.name for tool in tools)
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.requests.append(list(messages))
        reply = self.replies[self._index]
        self._index += 1
        return ChatResult(generations=[ChatGeneration(message=reply)])


def scripted_models():
    root = ScriptedModel(replies=[
        todo_call("plan", "in_progress", "pending", "pending"),
        tool_call("task", {"subagent_type": "researcher", "description": "收集并分析，写 /notes.md。"}, "research"),
        todo_call("writing", "completed", "in_progress", "pending"),
        tool_call("task", {"subagent_type": "writer", "description": "读取 /notes.md，撰写 /report.md。"}, "write"),
        todo_call("review", "completed", "completed", "in_progress"),
        tool_call("read_file", {"file_path": "/report.md"}, "read-back"),
        todo_call("done", "completed", "completed", "completed"),
        AIMessage(content="三项任务均已完成。已回读两条官方来源，报告位于 /report.md。"),
    ])
    research = ScriptedModel(replies=[
        tool_call("collect_course_sources", {}, "collect"),
        tool_call("write_file", {"file_path": "/notes.md", "content": NOTES}, "notes"),
        AIMessage(content="调研笔记已写入 /notes.md。"),
    ])
    writer = ScriptedModel(replies=[
        tool_call("read_file", {"file_path": "/notes.md"}, "read"),
        tool_call("write_file", {"file_path": "/report.md", "content": REPORT}, "report"),
        AIMessage(content="报告已写入 /report.md。"),
    ])
    return root, research, writer


def deepseek_model():
    from langchain_openai import ChatOpenAI

    env_file = os.getenv("TASK8_ENV_FILE")
    settings = {}
    if env_file:
        if not Path(env_file).is_file():
            raise SystemExit("TASK8_ENV_FILE 指向的文件不存在。")
        settings = dotenv_values(env_file)
    api_key = os.getenv("DEEPSEEK_API_KEY") or settings.get("DEEPSEEK_API_KEY") or settings.get("OPENAI_API_KEY")
    if not api_key:
        raise SystemExit("请设置 DEEPSEEK_API_KEY 或在 TASK8_ENV_FILE 中提供 DeepSeek 的 OPENAI_API_KEY。")
    return ChatOpenAI(
        model=os.getenv("TASK8_MODEL", "deepseek-flash"),
        base_url=os.getenv("TASK8_BASE_URL", "https://api.deepseek.com"),
        api_key=api_key,
        extra_body={"thinking": {"type": "disabled"}},
        timeout=60,
        max_retries=1,
        use_responses_api=False,
    )


def message_rows(messages):
    return [{"type": message.type, "tool": message.name, "content": message.text,
             "tool_call_id": getattr(message, "tool_call_id", None),
             "calls": [{"name": call["name"], "id": call["id"], **{
                 key: call["args"][key] for key in ("subagent_type", "file_path") if key in call["args"]
             }} for call in getattr(message, "tool_calls", [])]}
            for message in messages]


def verify(state, events, workspace, models, mode):
    messages = state["messages"]
    calls = [call for message in messages for call in getattr(message, "tool_calls", [])]
    dispatches = [call for call in calls if call["name"] == "task"]
    assert [call["args"]["subagent_type"] for call in dispatches] == ["researcher", "writer"], "委派顺序不符"
    results = [m for m in messages if isinstance(m, ToolMessage) and m.name == "task"]
    assert [m.tool_call_id for m in results] == [call["id"] for call in dispatches], "task 缺最终回执"
    assert all(path in result.text for path, result in zip(("/notes.md", "/report.md"), results)), "回执缺路径"
    assert messages.index(results[0]) < next(i for i, message in enumerate(messages)
        if dispatches[1] in getattr(message, "tool_calls", [])), "写作开始前需要收到研究回执"
    assert all(call["name"] in {"task", "write_todos", "read_file"} for call in calls), "主 Agent 调用了子任务工具"
    reviews = [call for call in calls if call["name"] == "read_file"]
    assert len(reviews) == 1 and reviews[0]["args"]["file_path"] == "/report.md", "主 Agent 缺少报告回读"
    review = next(m for m in messages if isinstance(m, ToolMessage) and m.tool_call_id == reviews[0]["id"])
    assert review.status == "success", "报告回读失败"
    assert SUBAGENTS_URL in review.text and BACKENDS_URL in review.text, "回读报告缺少来源"
    assert "研究员" in review.text and "写作者" in review.text, "回读报告缺少流程结论"
    last_todo = next(
        i for i in range(len(messages) - 1, -1, -1)
        if any(call["name"] == "write_todos" for call in getattr(messages[i], "tool_calls", []))
    )
    assert messages.index(results[1]) < messages.index(review) < last_todo, "验收须在写作后、关闭清单前"
    assert all(SOURCE_PROBE not in str(m.content) for m in messages), "中间工具标识进入主 Agent 消息"
    assert len(state.get("todos", [])) == 3 and all(todo["status"] == "completed" for todo in state["todos"]), "三项 Todo 未完成"

    child_events = [event for event in events if event["namespace"]]
    source = next((event for event in child_events if event["tool"] == "collect_course_sources"
                   and SOURCE_PROBE in event["content"]), None)
    assert source is not None, "子图缺少资料工具及其标识"
    child_calls = [(event, call) for event in child_events for call in event["calls"]]
    expected = [("write_file", "/notes.md"), ("read_file", "/notes.md"), ("write_file", "/report.md")]
    actual = [(call["name"], call.get("file_path")) for _, call in child_calls]
    assert all(pair in actual for pair in expected), "缺少子 Agent 文件交接事件"
    notes_idx, read_idx, report_idx = (actual.index(pair) for pair in expected)
    assert notes_idx < read_idx < report_idx, "文件交接顺序不符"
    notes_event, _ = child_calls[notes_idx]
    read_event, read_call = child_calls[read_idx]
    report_event, _ = child_calls[report_idx]
    assert source["namespace"] == notes_event["namespace"] != read_event["namespace"], "两个子执行未分开"
    assert read_event["namespace"] == report_event["namespace"], "读取与写报告来自不同子执行"
    assert any(event["tool_call_id"] == read_call["id"] and SUBAGENTS_URL in event["content"]
               and BACKENDS_URL in event["content"] for event in child_events), "写作者未读到笔记内容"
    for name in ("notes.md", "report.md"):
        body = (workspace / name).read_text(encoding="utf-8")
        assert SUBAGENTS_URL in body and BACKENDS_URL in body and SOURCE_PROBE not in body, f"{name} 来源或标识不符"

    checks = ["两次有序 task 回执", "主 Agent Todo 已完成", "中间工具标识只出现于研究子图", "写作者通过共享文件取得材料", "主 Agent 回读报告并核对来源后关闭清单"]
    if mode == "offline":
        root, research, writer = models
        assert PARENT_PROBE in str(root.requests[0])
        assert all(PARENT_PROBE not in str(req) for child in (research, writer) for req in child.requests)
        assert research.requests[0][0].type == writer.requests[0][0].type == "system"
        assert "你是研究员" in research.requests[0][0].text
        assert "你是写作者" in writer.requests[0][0].text
        assert "你是 Task8 协调者" not in research.requests[0][0].text + writer.requests[0][0].text
        assert "write_todos" in root.tool_names and "write_todos" not in research.tool_names | writer.tool_names
        assert "collect_course_sources" in research.tool_names and "collect_course_sources" not in root.tool_names | writer.tool_names
        assert any(m.name == "read_file" and SUBAGENTS_URL in m.text for req in writer.requests for m in req)
        checks.append("模型输入已核对父历史、角色提示词、工具清单和写作者的文件读取结果")
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("offline", "deepseek"), default="offline")
    parser.add_argument("--output", type=Path, default=Path("runs"))
    args = parser.parse_args()
    models = scripted_models() if args.mode == "offline" else (deepseek_model(),) * 3
    run_dir = (args.output / f"{args.mode}-{uuid4().hex[:8]}").resolve()
    workspace = run_dir / "workspace"
    workspace.mkdir(parents=True)
    agent = create_deep_agent(
        model=models[0],
        system_prompt=COORDINATOR,
        middleware=[TodoListMiddleware()],
        subagents=[dict(RESEARCHER, model=models[1]), dict(WRITER, model=models[2])],
        backend=FilesystemBackend(root_dir=workspace, virtual_mode=True),
    )
    root_state = {}
    events = []
    print(f"运行目录 {run_dir}", flush=True)
    with tracing_context(enabled=False), (run_dir / "trace.jsonl").open("w", encoding="utf-8") as log:
        for namespace, kind, data in agent.stream(
            {"messages": [{"role": "user", "content": f"生成一篇关于上下文隔离与共享文件的课程学习笔记，并验收报告。诊断标识 {PARENT_PROBE}"}]},
            config={"recursion_limit": 60}, stream_mode=["updates", "values"], subgraphs=True,
        ):
            if not namespace and kind == "values":
                root_state = data
            if kind != "updates":
                continue
            for node, update in data.items():
                if not isinstance(update, dict):
                    continue
                for row in message_rows(update.get("messages", [])):
                    event = {"namespace": list(namespace), "node": node, **row}
                    events.append(event)
                    log.write(json.dumps(event, ensure_ascii=False) + "\n")
                    log.flush()
                    label = "child" if namespace else "main"
                    if row["calls"]:
                        for call in row["calls"]:
                            details = call.get("subagent_type", call.get("file_path", ""))
                            print(f"[{label}] call {call['name']} {details}", flush=True)
                    elif row["type"] == "tool":
                        outcome = row["content"] if row["tool"] == "task" else "returned"
                        print(f"[{label}] result {row['tool']} {outcome}", flush=True)

    (run_dir / "parent-messages.json").write_text(
        json.dumps(message_rows(root_state["messages"]), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    checks = verify(root_state, events, workspace, models, args.mode)
    summary = {"mode": args.mode, "deepagents": version("deepagents"), "checks": checks, "todos": root_state["todos"]}
    (run_dir / "verification.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    for check in checks:
        print(f"PASS {check}")
    print(f"报告 {workspace / 'report.md'}")


if __name__ == "__main__":
    main()
