# AlgoCoach · 算法学习辅导 Agent

Datawhale Deep Agents 实战 Task8 综合项目。学生在二分查找中遇到重复值，总把“找到一个相等元素”当成“找到第一个位置”。AlgoCoach 根据三项边界作答定位问题，由概念讲解员和练习教练接力调用受控教材工具，生成讲解与练习，再保存薄弱点，在新的 Python 进程中继续学习。

**提交入口：[学习笔记](Task08.md) · [打卡资料](SUBMISSION.md) · [3 分钟演示](docs/DEMO.md) · [验收记录](evidence/README.md)**

## Task8 要求对应

| 要求 | 项目实现 | 验收证据 |
| --- | --- | --- |
| 至少 3 项课程能力 | 本项目组合以下 4 项 | 工具轨迹及断言 |
| 任务规划 | 显式启用 `TodoListMiddleware`，四项 Todo 随执行更新 | `study/verification.json` 的 todos |
| 子 Agent | `concept-explainer`、`exercise-coach` 顺序委派 | `study/trace.jsonl` 的 task 与子图事件 |
| 文件系统 | `FilesystemBackend` 交接 `/lesson.md → /exercise.md`，主 Agent 回读 | 两个 Markdown 成果及 read_file 轨迹 |
| 长期记忆 | `CompositeBackend` 将 `/memories/` 路由到按学生隔离的 `StoreBackend` | JSON 快照、新进程 recall、另一个学生读不到 |
| 可运行项目和 README | Python 3.12、锁定依赖、离线和真实模型入口 | 本文件及源码 |
| 演示与反馈 | 可复现的演示步骤、真实日志、反馈记录表 | [DEMO.md](docs/DEMO.md) |

```mermaid
flowchart LR
    A[学生问题与主动选段] --> B[主 Agent 规划和诊断]
    B --> C[概念讲解员]
    C --> D[lesson.md]
    D --> E[练习教练]
    E --> F[exercise.md]
    F --> G[主 Agent 回读验收]
    G --> H[学生薄弱点 Store]
    H --> I[新进程的新对话继续学习]
```

## 快速运行：无需模型 Key

在本目录运行，推荐 Python 3.12：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
python run_demo.py --mode offline
python -m unittest discover -s tests -v
```

也可用 uv：`uv venv .venv`，然后 `uv pip install --python .venv/bin/python -r requirements.lock`。

默认输出到一个新的 `runs/offline-xxxxxxxx/` 目录；完整演示会自动启动第二个 Python 进程做记忆回读。终端出现 `PASS 不同 Python 进程间持久化恢复学习记忆`，且顶层 `verification.json` 的 `status` 为 `passed`，才算完整演示成功。

指定目录可使用：

```bash
python run_demo.py --mode offline --output runs/my-demo
```

请为每次完整演示使用新目录。脚本拒绝覆盖已有的 `study/` 或 `recall/`，保留原始证据。

**offline 的含义：模型决策是预编排的；Deep Agents 图、Todo、子 Agent、文件工具、诊断评分和 Store 都真实执行。** 离线结果证明工作流机制和输入边界，不代表真实模型的泛化教学能力。

**教材工具的含义：** `publish_lesson` 和 `publish_exercise` 使用自编、核对过的模板，通过实际 `FilesystemBackend` 写出文件；练习工具先检查讲解文件内容。两种模式的教材规则相同，模型负责选择工具和组织流程。验收要求落盘内容与模板完全一致，防止模型自行扩展错误的二分变式。薄弱点总结与新会话回复仍由模型生成，需要教师复核。

## DeepSeek 真实模型

```bash
cp .env.example .env
# 在本地 .env 中填写自己的 DEEPSEEK_API_KEY
TASK8_ENV_FILE=.env python run_demo.py --mode deepseek
```

也可通过环境变量提供 `DEEPSEEK_API_KEY`。`TASK8_MODEL` 默认 `deepseek-flash`，`TASK8_BASE_URL` 默认 `https://api.deepseek.com`，需要换兼容模型时显式设置这两项。真实模型产生实际 API 调用；不会自动从 offline 切到付费模型。

程序仅在自身进程中把已有代理变量的 `socks://` 拼写规范为 `socks5://`。若连接失败，请检查本地代理和 API 配置。失败进程不会写出顶层通过记录。

## 输入、成果与记忆

- [data/demo-context.json](data/demo-context.json)：自编题面、学生问题和主动附带片段。
- [data/demo-answers.json](data/demo-answers.json)：自编合成作答。空数组答 0、重复值答 2、越过末尾答 4；重复值的正确位置为 1，所以诊断为 2/3。
- `study/workspace/lesson.md`：循环不变式、手推例子和来源。
- `study/workspace/exercise.md`：三组分层练习、提示和自检量规。
- `study/feedback.json`：真实工具评分，保留输入、预期值和结果。
- `study/trace.jsonl`、`messages.json`：主图和子图工具证据。
- `memory-store.json`：按 `("algocoach", student_id)` 隔离的记忆快照。
- `recall/reply.md`：新进程回读记忆后给出的追问。
- `verification.json`：完整演示通过计数；子目录保留各项检查。

只继续记忆演示时，指定一个新的输出目录和已有 Store：

```bash
python run_demo.py --phase recall --mode offline \
  --output runs/next-conversation \
  --store runs/my-demo/memory-store.json \
  --student demo-student-01
```

`--context` 和 `--answers` 支持换成本地合成数据。当前教学主题限定为二分查找 lower_bound，评分输入必须包含 `empty`、`duplicate`、`past_end` 三项整数。

## 与原算法学习系统的关系

项目延续“学生针对一道题主动求助”的场景，提供 [本地 JSON 适配入口](docs/INTEGRATION.md)。只读取题面、本轮问题和明确附带的片段，不复制完整作答、附件、账号资料或历史模型消息。本次提交数据全部自编，没有连接原系统在线数据库。

## 实现与边界

| 文件 | 职责 |
| --- | --- |
| [run_demo.py](run_demo.py) | CLI、流式轨迹、验收、新进程记忆演示 |
| [algocoach/agent.py](algocoach/agent.py) | 主 Agent、两个子 Agent、双模式模型、后端路由 |
| [algocoach/domain.py](algocoach/domain.py) | 最小上下文适配、自编教材、边界作答评分 |
| [algocoach/storage.py](algocoach/storage.py) | 基于公开 Store 操作的 JSON 快照持久化 |
| [tests/test_core.py](tests/test_core.py) | 评分反例、输入隔离、存储重启/删除/分页检查 |

这是一个 CLI 教学项目。它不执行学生代码、不向原平台提交答案；当前评分只核对三组边界下标，不评价完整算法的正确性、复杂度或学生掌握程度。`student_id` 由本机操作者提供，并非线上身份认证。JSON Store 适用于单写入进程的小规模演示；线上部署需接可信身份和数据库 Store。

真实模型产物仍需教师核对。本次提交的最终讲解、练习和新会话回复已人工复核；自动验收本身检查来源链接、关键词、工具顺序和落盘状态，不能替代逐句事实核验，也没有收集真实学生的教学效果数据。

## 参考

- [Datawhale Deep Agents 实战课程](https://datawhalechina.github.io/deepagents-in-action/)
- [LangChain：子 Agent](https://docs.langchain.com/oss/python/deepagents/subagents)
- [LangChain：后端](https://docs.langchain.com/oss/python/deepagents/backends)
- [LangChain：长期记忆](https://docs.langchain.com/oss/python/deepagents/memory)
- [Python：bisect_left 的插入位置定义](https://docs.python.org/3/library/bisect.html#bisect.bisect_left)
