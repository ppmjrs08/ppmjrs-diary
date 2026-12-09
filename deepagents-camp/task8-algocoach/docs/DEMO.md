# 三分钟演示步骤与讲稿

准备：Python 3.12，按 README 安装依赖。先用 offline 排练，无需 Key、网络或原平台服务。

## 0:00–0:30：场景与输入

打开 `data/demo-context.json` 和 `data/demo-answers.json`。

讲稿：“我做的是算法学习辅导 Agent。演示题是 lower_bound。这个合成学生在重复值数组里把下标 2 当成第一个位置，另外两项边界答对。目标是解释错误、安排练习，并在下一次对话记住薄弱点。”

## 0:30–1:20：运行完整流程

```bash
python run_demo.py --mode offline --output runs/demo-on-stage
```

重点展示终端：主 Agent 写 Todo、诊断 2/3、讲解子 Agent 写 lesson、练习子 Agent 读取 lesson、主 Agent 回读文件后完成清单。

讲稿：“离线模型只固定了决策，真正调用的是 Deep Agents 的 task、文件工具、Todo 和 Store。讲解和练习通过核对过的教材工具写出，真实模型负责调度，避免把临时编出的变式错误交给学生。”

若目录已经存在，更换为 `runs/demo-on-stage-2`。

## 1:20–2:00：展示学习成果

打开输出目录下的：

1. `study/feedback.json`：重复值答错的可核对依据。
2. `study/workspace/lesson.md`：半开区间不变式、手推例子、Python 官方来源。
3. `study/workspace/exercise.md`：逐级提示和练习，不直接贴可提交的函数。

讲稿：“这里的验收包括文件与工具证据；真实模型的教学表述仍需要教师审查。”

## 2:00–2:40：新进程记忆

打开 `study/verification.json` 和 `recall/verification.json`，展示不同的 `pid`。再打开 `recall/reply.md`。

讲稿：“第二个 Python 进程重新建立 Store 和 Agent，只收到新的问题。它调用 read_file 从磁盘记忆读出重复值左边界薄弱点，再给针对性追问。另一个学生 namespace 读不到这个文件。”

## 2:40–3:00：课程能力与反馈

打开顶层 `verification.json`，说明规划、子 Agent、文件系统、长期记忆四项组合。完整项目和运行证据见 README。

可选择补充展示 DeepSeek 实测目录；不要把 offline 的预编排回答描述成真实模型推理。

## 反馈记录表

以下是待实际演示后填写的记录，未虚构观众或学生反馈：

| 问题 | 观察/反馈 | 后续处理 |
| --- | --- | --- |
| 重复值提示是否帮助学生说清不变式？ | 待实际演示记录 | 对照学生解释调整提示 |
| 是否仍会跳过手推、直接索要答案？ | 待实际演示记录 | 增加分步提交检查点 |
| 长期保存什么内容最有用？ | 待实际演示记录 | 优先保留可解释的薄弱点，避免保存无关原文 |

## 当前技术验证反馈

已经发现并处理三项问题：当前版本后端 `read()` 返回 `ReadResult`，不能当字符串；本机代理可能使用 `socks://`，真实模型入口需要规范代理拼写；真实模型容易扩展到未验证的二分变式，因此改用受控教材工具，并逐项核对落盘内容。这是本次开发的技术观察，不是教学效果结论。
