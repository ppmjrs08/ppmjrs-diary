# 调研笔记

1. 声明式子 Agent 在自己的上下文工作。主 Agent 的 task 工具结果承接子 Agent 的最终输出。
   来源：https://docs.langchain.com/oss/python/deepagents/subagents
2. 通过同一个 FilesystemBackend，两个角色可以交接文件。文件路径和内容需要显式读取。
   来源：https://docs.langchain.com/oss/python/deepagents/backends

判断：用简短的 task 回执传状态，用 /notes.md 传有出处的材料。
