# 原算法学习场景与文件适配

原系统已有题目工作区、学生主动提问和明确附带的作答选段。本项目在独立 CLI 中实现教学 Agent，使用合成导出文件验证输入适配。没有改写原系统服务，也没有完成 Django/Celery/SSE 的在线联调。

## 本项目接收的最小结构

```json
{
  "schema_version": 2,
  "question": {
    "title": "有序数组中的左边界",
    "prompt_html": "<p>返回第一个大于等于 x 的下标。</p>"
  },
  "content": "重复值时为什么不能立即返回？",
  "help_context": {
    "excerpt": {"text": "学生明确附带的推理片段"}
  }
}
```

`content` 是本轮明确的问题，导出时需要单独提供；它不从 `provider_messages` 中推断。`load_context()` 只保留 title、statement、request、excerpt 四个字段。其他字段不进入 Agent 输入；HTML 做基础去标签，用于离线纯文本显示，不作为浏览器 HTML 清洗器使用。

## 复现

```bash
python run_demo.py --context data/demo-context.json --answers data/demo-answers.json
```

示例文件和三项作答都是合成数据，学生 ID `demo-student-01` 也不对应真人。

## 后续接入点

由原系统服务端先完成身份和题目访问权限校验，再构造最小上下文并调用 Agent；服务端注入可信学生 ID，替换本地 JSON Store。沿用原系统的消息持久化、失败重试和流式回复通道。当前包只验证文件契约，不能把这一步描述为已经上线。
