# Task7 长期记忆与人工审批

Datawhale Deep Agents 实战学习笔记

## 环境

我先遇到 notebooks 路径不存在，重新克隆课程仓库后在 notebooks 执行 uv sync，并在 VS Code 用课程虚拟环境的内核运行 ch08、ch09。

## 长期记忆

此前的双线程实验中，StateBackend 的线程 A 能读 WUHAN-23、线程 B 找不到。改用共享 namespace 的 StoreBackend 后，两个线程都能读到。ch08 的实际截图还显示旧线程 alice-original 可恢复 /workspace/draft.txt。换 Bob 身份，读取 /memories/preferences.json 得到 Bob 自己的偏好，验证了示例中的用户命名空间隔离。

## 人工审批

ch09 中，send_email 待审批时列出 approve、edit、reject，工具执行记录为 0，检查点保存了待执行工具。选择 approve 后，模拟工具返回 success（mail-1），记录数为 1，snapshot.next 为空。截图覆盖暂停、检查点和批准恢复，edit 与 reject 的运行结果待补证。实验中的 send_email 是模拟工具。

## 我的理解

Checkpointer 用 thread_id 恢复一次对话的运行状态，Store 配合用户命名空间让稳定偏好跨线程读取。HITL 利用中断先保留拟执行动作与参数，再让人决定是否执行，审批点需要落在工具真正产生副作用之前。

## 参考资料

- [Datawhale 课程 · 第 8、9 章](https://datawhalechina.github.io/deepagents-in-action/)
