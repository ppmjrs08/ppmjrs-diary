# Task8 综合项目 · Agent 学习笔记生成器

Datawhale Deep Agents 实战学习笔记

## 项目动机

平时我会积累课件、实验日志和参考资料。这个项目选取“上下文隔离与共享文件”作为固定演示主题，练习把资料整理成有出处、可追溯的课程笔记。项目由 Task5 的双子 Agent 实验扩展，新增报告回读和验收。

## 能力与流程

主 Agent 用 write_todos 管理收集、写作、回读三项任务，再用 task 先后委派 researcher 与 writer。研究员将两条本地资料写入 /notes.md，写作者通过 FilesystemBackend 读取并写出 /report.md。主 Agent 回读报告后关闭 Todo。这里组合了任务规划、子 Agent 和文件系统三项课程能力。

## 运行结果

补交准备期间在 Windows 使用 Deep Agents 0.7.8 跑通了离线入口。3 项 Todo 全部完成，6 项断言通过，覆盖委派顺序、消息隔离、共享文件、回读和输入检查。离线使用固定模型回复验证真实工作流，项目也提供 DeepSeek 入口，现有证据来自离线运行。

## Demo 步骤

按 README 安装依赖，执行 python run_demo.py --mode offline --output runs。依次查看终端中的 researcher、writer、主 Agent 回读，再打开 workspace/report.md 和 verification.json。附带的项目包含源码、README 与一份运行证据。现场展示与反馈待安排。

## 我的理解

项目的价值是能从报告追溯到材料与交接过程。我想在后续把“报告里有两个来源”的断言改成逐条论点与依据核对，让验收能发现引用存在但结论不匹配的情况。

## 项目文件

- [运行说明](task8/README.md)
- [项目源码](task8/run_demo.py)
- [终端运行记录](task8/evidence/terminal.txt)
- [验收结果](task8/evidence/verification.json)
- [示例报告](task8/evidence/workspace/report.md)

## 参考资料

- [Datawhale Deep Agents 实战](https://datawhalechina.github.io/deepagents-in-action/)
