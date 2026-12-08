# Task2 第一个 Deep Agent 与工具调用

Datawhale Deep Agents 实战学习笔记

## 实验目标

我想观察一次工具返回怎样进入下一轮模型输入，并区分模型填参、工具执行和回答生成。

## 过程与结果

在 Ubuntu 运行 task2_agent.py。第一次用 get_weather 查询武汉，返回“晴，23°C（模拟数据）”。组合实验先拿到 23，再调用 multiply，参数只传 left=23，right 由工具签名默认取 2，返回 46。原实验记录的 Trace 有 3 次模型调用和 2 次工具执行。

## 核心代码

~~~python
def multiply(left: int, right: int = 2) -> int:
    return left * right
~~~

## 我的理解

天气工具返回的是实验数据。我在 Trace 里关注工具调用的 args、工具结果和后续模型输入。46 由 Python 函数计算，模型负责选择工具并把结果带回回答。Framework 给我构建入口，Runtime 推进状态和执行节点，Harness 给 Agent 提供工具、上下文管理等工作机制。

## 参考资料

- [Datawhale 课程 · 第 1、2 章](https://datawhalechina.github.io/deepagents-in-action/)
