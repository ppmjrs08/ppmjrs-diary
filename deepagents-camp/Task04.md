# Task4 Todo 规划与技术调研

Datawhale Deep Agents 实战学习笔记

## 任务设计

我用一个小型调研任务比较 Deep Agents、Claude Agent SDK 和 Codex SDK。调用 write_todos 建立清单，先查三套官方文档，再从模型与集成、工具与权限、状态与会话、适用场景四个维度整理，最后计划写 /notes.md、/report.md 并回读。

## 实际运行

本地保留的 Task4 运行记录有 6 次成功的 internet_search。最终落盘的 todos.json 有 10 项，其中 7 项 completed，整理 /notes.md 为 in_progress，撰写 /report.md 和回读为 pending。现存这次运行的证据支持“规划与检索”阶段，完整报告与回读待补证。

## 调研整理

基于该次检索方向，我形成了三条初步观察。Deep Agents 适合研究如何组合上下文、子 Agent 和文件后端。Claude Agent SDK 提供基于 Claude 的 Agent 构建接口。Codex SDK 适合把 Codex 的编码工作流接入应用。三者的具体权限和会话配置需在同一版本、同一用例下核查。

## 我的理解

完成条件应由证据驱动。查资料看工具回执，写报告看产物，校验看回读结果。Todo 的状态能帮助我定位工作中断在检索、写入还是校验。

## 参考资料

- [Datawhale 第 4 章 · 任务规划](https://datawhalechina.github.io/deepagents-in-action/chapters/ch04-task-planning/)
- [Deep Agents 文档](https://docs.langchain.com/oss/python/deepagents/overview)
- [Claude SDK 文档入口](https://platform.claude.com/docs/en/cli-sdks-libraries/overview)
- [Codex SDK 文档](https://developers.openai.com/codex/codex-sdk)
