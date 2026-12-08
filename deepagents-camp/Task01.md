# Task1 环境搭建与首次研究 Agent

Datawhale Deep Agents 实战学习笔记

## 实验目标

在 Ubuntu 跑通 AgentSeek 的 research_deepagent 模板，分别验证服务、模型、工具和 LangSmith，最后用一个有来源的问题检查完整链路。

## 过程与结果

课程检查首次受到 socks:// 代理配置影响。针对当前命令临时清除冲突代理后，agentseek task course-check 两次报告 6 passed。本地 /health 返回 HTTP 200。模型以 OpenAI 兼容接口调用 deepseek-flash，LangSmith 切回默认 US 区域后，deepagents-course 项目首页记录到两次成功调用。

我在 Web 界面询问 Python 的 list 和 tuple 有哪两个主要差别。Agent 写下调研请求、创建 Todo、委派资料检索，并生成 /final_report.md。报告引用 Python 官方教程，给出可变性和典型使用方式两点。tuple 不能替换自身元素，但其中引用的可变对象可以变化。

## 我的理解

/health 只能确认服务响应，Trace 还能看到模型与工具是否工作。我现在会把连接报错拆为浏览器到后端、后端到模型、工具到外部服务三段。原 LangSmith 首页图佐证模型冒烟测试，完整研究链路另由 UI 记录和报告佐证。

## 参考资料

- [Datawhale 课程与 AgentSeek 环境准备](https://datawhalechina.github.io/deepagents-in-action/)
- [Python 官方教程 · Tuples and Sequences](https://docs.python.org/3/tutorial/datastructures.html#tuples-and-sequences)
