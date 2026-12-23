---
id: "openai-sdk-responses-call-output-005"
title: "Responses API 恢复对话时找不到函数结果"
title_en: "Responses API reports no tool output for a function call"
framework: "openai-sdk"
framework_version: "OpenAI Responses API / client-side function_call"
language: "python"
tags: [openai, responses, function_call_output, call_id]
severity: "high"
complexity: "moderate"
quality_status: "reviewed"
disease_category: "agent-and-tooling"
case_origin: "upstream-documentation"
environment:
  python_version: ">=3.10"
  os: "any"
created_at: "2026-12-23"
updated_at: "2026-12-23"
reviewed_at: "2026-12-23"
reviewed_by: "OpenAI Codex (public documentation review)"
match_signatures:
  - "No tool output found for function call after resuming interrupted conversations"
required_phrases:
  - "no tool output found for function call"
contributors:
  - github: "CyberHuaTuo"
source_url: "https://developers.openai.com/api/docs/guides/function-calling"
evidence_urls:
  - "https://github.com/openai/openai-python/blob/main/src/openai/types/responses/response_input_item_param.py"
  - "https://github.com/openai/openai-agents-python/issues/5642"
  - "https://github.com/pydantic/pydantic-ai/issues/15816"
related_cases: ["openai-sdk-chat-tool-results-004", "general-ai-claude-tool-results-006"]
---

## 症状描述 / Symptoms

工具执行后继续使用同一条会话、恢复被打断的流或压缩历史时，模型报告某个函数调用没有输出。

## 错误信息 / Error

```text
No tool output found for function call call_B.
```

## 根因分析 / Root cause

函数调用项有自己的 id，还可能有单独的 call_id。回传结果要使用原始 call_id。若只保存文字、恢复到不匹配的会话分支，或在工具执行完成前截断输出，下一次请求也可能遇到未完成的调用。

请先读清报错方向。若是 `No function call found for function call output`，应先找回与结果对应的原调用和会话上下文。不要再追加一条输出。

## 药方 / Exact fix

1. 检查上一个完整响应的 output。只取客户端负责执行的 function_call 项，读取各自的 call_id。不要把函数名、响应 ID 或调用项自身的 id 当作 call_id。
2. 为每个已完成调用提供一项 type 为 function_call_output 的输入，沿用原 call_id，并填入真实 output。并行调用逐项核对。不要混用 Chat Completions 的 role 为 tool 的消息格式。
3. 检查继续请求使用的上下文。使用 previous_response_id 时应指向对应响应。手动回放时保留原 response.output 中需要的项目，包括推理模型要求的 reasoning 项。流被中断时先核对持久化的调用和完成记录。

[在浏览器本地核对本轮 ID](https://jinning6.github.io/CyberHuaTuo/clinic/tool-results/?from=plugin#responses)。只使用脱敏后的标识，按同一规则替换两边的值。字段对应关系为 `function_call.call_id → function_call_output.call_id`。

## 验证 / Verification

用两次无副作用调用记录原 call_id、输出和后续请求。把其中一个 call_id 换成调用项自身的 id，确认能发现遗漏和多余项。换回原值后再检查继续会话时是否仍返回同一错误。

## 风险与回退 / Safety and rollback

结果缺失时，远端操作可能已经执行。涉及写入、扣费或发信时，先核对业务记录和幂等键，结果未知就暂停重试。保留原会话的副本，可在独立会话用只读工具复测。不要伪造成功结果或直接改写生产历史。

## 公开资料 / References

[接口说明](https://developers.openai.com/api/docs/guides/function-calling) · [Python 类型定义](https://github.com/openai/openai-python/blob/main/src/openai/types/responses/response_input_item_param.py) · [OpenAI Agents #5642](https://github.com/openai/openai-agents-python/issues/5642) 记录了达到轮次上限后留下未完成的调用的情形。适用性需要结合调用方式和 SDK 版本复查。
