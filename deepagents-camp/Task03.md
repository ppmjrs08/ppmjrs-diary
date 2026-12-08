# Task3 虚拟文件系统与存储后端

Datawhale Deep Agents 实战学习笔记

## 实验目标

用 task3_lab.py 对照同一文件在同线程、不同线程中的读写结果，并理解工具大输出为何会被卸载。

## 后端对照

StateBackend 中，task3-a 能回读 /task3-note.md 和标记 BACKEND_TEST=e6f4a959。换到 task3-b，返回文件找不到。FilesystemBackend 指向相同工作目录时，task3-a 和 task3-b 均能读到标记。对照改变了线程，保留了共享目录设置。

## 上下文卸载

我用大工具返回实验理解“引用 + 预览”的过程。触发卸载时，完整返回写入后端，消息保留路径和首尾预览，需要细节时再分段读取。Task1 中“约 3M 与 input <9k”的历史观察帮助我理解这个机制。两个数字对应不同口径，不能直接相除来计算 token 节省比例。

## 我的理解

虚拟路径把 Agent 的文件工具与数据的实际位置解耦。是否能跨线程读取由后端及其隔离方式决定。比较后端时我会固定路径和内容，分别改变 thread_id 与存储位置。

## 参考资料

- [Datawhale 第 3 章 · 虚拟文件系统](https://datawhalechina.github.io/deepagents-in-action/chapters/ch03-virtual-filesystem/)
