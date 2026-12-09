# 本次运行证据

运行日期：2026-12-09（北京时间），Ubuntu，Python 3.12.3。所有题目、片段、作答和学生 ID 均为合成数据。

| 模式 | 主流程 | 新进程记忆 | 不同进程检查 | 合计 | 结果 |
| --- | --- | --- | --- | --- | --- |
| offline | 14 | 3 | 1 | 18 | 通过 |
| deepseek-flash | 11 | 2 | 1 | 14 | 通过 |
| 单元测试 | 7 个用例 | — | — | 7 | 通过 |

离线模式多出的检查直接读取脚本模型的输入和工具绑定范围；真实模型无法读取其内部请求记录，因此没有计入相同断言。两种模式共享其余工作流验收。

## 离线

- [完整终端日志](offline-terminal.txt)
- [汇总验收](offline-verified/verification.json)
- [主流程详细验收与四项 Todo](offline-verified/study/verification.json)
- [工具轨迹](offline-verified/study/trace.jsonl)
- [实际评分](offline-verified/study/feedback.json)
- [讲解](offline-verified/study/workspace/lesson.md) · [练习](offline-verified/study/workspace/exercise.md)
- [新进程验收](offline-verified/recall/verification.json) · [新会话回复](offline-verified/recall/reply.md)

## DeepSeek 真实模型

- [完整终端日志](deepseek-terminal.txt)
- [汇总验收](deepseek-verified/verification.json)
- [主流程详细验收与四项 Todo](deepseek-verified/study/verification.json)
- [工具轨迹](deepseek-verified/study/trace.jsonl)
- [实际评分](deepseek-verified/study/feedback.json)
- [讲解](deepseek-verified/study/workspace/lesson.md) · [练习](deepseek-verified/study/workspace/exercise.md)
- [新进程验收](deepseek-verified/recall/verification.json) · [新会话回复](deepseek-verified/recall/reply.md)

## 测试与演示摘要图

- [7 项单元测试原始输出](tests.log)
- [由实际 JSON 验收结果生成的摘要图](verification-summary.png)

摘要图是结构化运行结果的可视化，不是 LangSmith 或原平台截图。可重现的操作步骤和讲稿见 [演示说明](../docs/DEMO.md)。未进行真人学生教学效果测评，反馈表待实际演示填写。
