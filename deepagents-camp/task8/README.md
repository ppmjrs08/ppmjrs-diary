# Agent 学习笔记生成器

Datawhale Deep Agents 实战 Task8。由 Task5 的双子 Agent 实验扩展而来。它把两条课程资料转为带来源的学习笔记，再回读交付文件。

## 工作流

1. 主 Agent 用 `write_todos` 记录收集并分析、撰写报告、回读验收三项工作。
2. `researcher` 调用资料工具取得两条本地课程材料，写入 `/notes.md`。
3. `writer` 从共享的 `FilesystemBackend` 读取 `/notes.md`，写出 `/report.md`。
4. 主 Agent 收到写作回执后回读 `/report.md` 并关闭清单。脚本核对回读结果、两条官方来源、文件交接顺序和上下文隔离。

## 本地运行

使用 Python 3.12 或 3.13。在解压后的本目录运行。

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Ubuntu/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python run_demo.py --mode offline --output runs
```

离线模式使用两条本地材料与脚本模型，首次安装依赖后无须联网或配置 API 密钥。模型回复预设，Deep Agents 负责 Todo、子图委派、文件读写和状态流。当前示例以“上下文隔离与文件交接”为固定主题。

如要观察 DeepSeek 自主调度，在终端配置 `DEEPSEEK_API_KEY`，执行 `python run_demo.py --mode deepseek --output runs`。可以用 `TASK8_MODEL` 设置模型名。这份交付的运行证据来自离线模式。

## Demo 与验收

1. 执行离线命令，观察终端依次显示 researcher、writer 和主 Agent 回读。
2. 打开本次运行的 `workspace/notes.md` 和 `workspace/report.md`，核对来源。
3. 打开 `verification.json`，确认三项 Todo 完成和六项检查通过。逐步追溯时可查看 `trace.jsonl` 和 `parent-messages.json`。
4. 用 `evidence/` 下的运行样例和自己的输出对照。

演示反馈问题：当资料规模扩大时，怎样把“检查两条来源存在”扩展成逐条论点与来源核对？
