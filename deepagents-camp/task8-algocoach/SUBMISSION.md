# Task8 提交资料

## 可以直接使用的链接

| 用途 | GitHub 链接 |
| --- | --- |
| 笔记链接，推荐填打卡表 | [Task8 学习笔记](https://github.com/ppmjrs08/ppmjrs-diary/blob/deepagents-camp-notes/deepagents-camp/Task08.md) |
| 项目源码与 README | [AlgoCoach 项目目录](https://github.com/ppmjrs08/ppmjrs-diary/tree/deepagents-camp-notes/deepagents-camp/task8-algocoach) |
| 演示步骤和讲稿 | [三分钟 Demo](https://github.com/ppmjrs08/ppmjrs-diary/blob/deepagents-camp-notes/deepagents-camp/task8-algocoach/docs/DEMO.md) |
| 运行记录和成果 | [验收证据目录](https://github.com/ppmjrs08/ppmjrs-diary/tree/deepagents-camp-notes/deepagents-camp/task8-algocoach/evidence) |
| 项目附件 | [完整提交 ZIP](https://github.com/ppmjrs08/ppmjrs-diary/blob/deepagents-camp-notes/deepagents-camp/Task8-AlgoCoach-Submission.zip) |

## 可复制的项目简介

AlgoCoach 是一个帮助学生理解二分查找边界的学习辅导 Agent。它组合任务规划、双子 Agent、共享文件系统和长期记忆四项课程能力：先用三组边界作答定位重复值左边界问题，再由概念讲解员与练习教练调用受控教材工具，生成带来源的讲解、分层练习和提示。主 Agent 回读成果后关闭 Todo，并把薄弱点保存在按学生隔离的 Store 中。新的 Python 进程能重新读取薄弱点并继续追问。

## 可复制的学习心得

Task8 让我把前面分开练习的能力串成了一个能验收的小项目。规划负责跟进过程，子 Agent 负责分工，文件负责交接，长期记忆负责下一次继续学习。我也发现，Todo 显示完成不等于成果正确，需要核对真实工具结果、落盘文件和回读顺序。本次使用自编合成数据，离线机制验收 18 项、DeepSeek 真实模型流程验收 14 项、单元测试 7 项全部通过。项目仍限定为二分查找教学演示，后续还需要实际学生反馈来验证提示是否有效。

## 附件内容清单

- Python 项目源码与最小上下文适配器。
- README、Task8 学习笔记、依赖锁定文件、空 Key 配置示例。
- 自编题面、合成作答和评分测试。
- 离线与 DeepSeek 两种模式的日志、工具轨迹和验收 JSON。
- 讲解、练习、学生薄弱点快照和新进程回复。
- 三分钟 Demo 步骤、讲稿、待填写反馈记录和验收摘要图。
- SHA256 文件清单，方便核对附件完整性。

课程公告在会话记录中写的截止时间为 12 月 8 日凌晨 03:00；本次资料准备时间为 2026 年 12 月 9 日。是否仍接收补交需以课程方当前规则为准。本项目仅准备打卡资料并上传 GitHub，没有代填或提交飞书表单，也未声称已完成 Demo 会展示。
