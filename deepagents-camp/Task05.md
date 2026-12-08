# Task5 子 Agent 与上下文隔离

Datawhale Deep Agents 实战学习笔记

## 实验设计

我在 Deep Agents 0.7.8 中配置 researcher 与 writer。主 Agent 先通过 task 委派研究员收集资料，待 /notes.md 回执到达才派写作者。写作者显式读取 /notes.md，再写 /report.md。角色提示词和专用工具各自配置。

## 实际运行

Windows 上的离线实验通过 5 项检查。两次 task 回执按顺序到达，主 Agent 两项 Todo 完成，资料工具的中间标记只出现在研究子图，写作者由共享文件获得材料，同时检查了父消息、角色提示、工具清单和读取结果。证据保留在 evidence/offline 下的 verification.json、trace.jsonl 和 parent-messages.json。

## 我的理解

我用两条证据区分上下文与文件。主 Agent 的消息只接到任务结果，写作者则通过 FilesystemBackend 获得资料。上下文隔离负责控制消息和工具返回的传播，共享文件负责明确交接。由于写作依赖 /notes.md，两个委派在这个场景中应当顺序执行。

## 实验模式

脚本模型提供固定的调度选择，Deep Agents 实际执行工具、子图和文件读写。这次记录验证流程机制。

## 参考资料

- [Datawhale 课程 · 第 5 章](https://datawhalechina.github.io/deepagents-in-action/)
- [LangChain · Subagents](https://docs.langchain.com/oss/python/deepagents/subagents)
- [LangChain · Backends](https://docs.langchain.com/oss/python/deepagents/backends)
