# Task6 异步子 Agent 与 Skills

Datawhale Deep Agents 实战学习笔记

## 异步实验

我在 Ubuntu 的 task6-lab 启动了 LangGraph 开发服务，分别观察 async_demo 与 skill_demo。历史实验记录显示，START A 后主 Agent 已回复，CHECK A 仍返回 running。UPDATE A 保持 task_id 不变，旧 run 进入 interrupted，随后启动新 run。A、B 并行时取消 B，A 最终 success，并出现 TASK6_UPDATE。

## Skill 实验

我编写了 skills/task5-retrospective/SKILL.md。初始输入只有 Skill 的名称、描述、路径，正文标记未出现。无关请求没有 read_file，相关请求读取 SKILL.md 一次，后续模型输入和输出出现正文标记 TASK6_SKILL_BODY_7F3A。这组对照记录在历史实验中，原日志文件分别命名为 task6-async.log 和 task6-skill.log。

## 我的理解

同步委派会等结果再往下走，异步委派给我一个可检查、更新或取消的任务 ID。是否采用异步取决于主线能否在等结果时推进，有数据依赖的步骤仍要等待。Skill 的渐进披露让我可以根据任务加载规范，减少一开始对上下文的占用。

## 参考资料

- [Datawhale 课程 · 第 6、7 章](https://datawhalechina.github.io/deepagents-in-action/)
