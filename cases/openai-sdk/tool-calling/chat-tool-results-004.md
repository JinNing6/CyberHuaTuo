---
id: "openai-sdk-chat-tool-results-004"
title: "Chat Completions 并行调用后漏了工具结果"
title_en: "Chat Completions rejects a missing tool message"
framework: "openai-sdk"
framework_version: "OpenAI Chat Completions / client-side function tools"
language: "python"
tags: [openai, tool_calls, tool_call_id, chat-completions, langchain]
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
  - "tool_calls must followed tool messages responding each tool_call_id"
  - "assistant tool_calls followed responding tool_call_id"
required_phrases:
  - "must be followed by tool messages responding to each"
contributors:
  - github: "CyberHuaTuo"
source_url: "https://docs.langchain.com/oss/python/langchain/errors/INVALID_TOOL_RESULTS"
evidence_urls:
  - "https://github.com/openai/openai-python/blob/main/src/openai/types/chat/chat_completion_tool_message_param.py"
  - "https://github.com/langchain-ai/langgraph/issues/9556"
  - "https://github.com/langroid/langroid/issues/1305"
related_cases: ["openai-sdk-responses-call-output-005", "general-ai-claude-tool-results-006"]
---

## 症状描述 / Symptoms

并行调用后再次请求模型时出现 400。中断恢复、历史裁剪和适配器转换都可能造成这个现象。

## 错误信息 / Error

```text
An assistant message with 'tool_calls' must be followed by tool messages responding to each 'tool_call_id'.
```

## 根因分析 / Root cause

一轮 assistant 消息声明了工具调用，后续的 tool 消息没有逐一对应。缺失、重复、ID 不符，或者结果之间插入其他角色消息，都可能破坏这一轮的结构。

## 药方 / Exact fix

1. 检查最终发送的 messages。列出最后一条 assistant 消息内每个 tool_calls 项的 id，和紧随其后的所有 tool 消息的 tool_call_id 比较。
2. 每个调用各回一条 role 为 tool 的消息。使用原调用 ID 和真实结果。工具失败时按客户端约定报告实际错误，待审批或仍在执行时暂停这一轮。
3. 多个工具并行运行时按调用 ID 收齐结果再继续。保留发起调用的 assistant 消息，工具结果之间不要插入 user 或新的 assistant 消息。历史裁剪时把这组消息一并保留或整组移除。

[在浏览器本地核对本轮 ID](https://jinning6.github.io/CyberHuaTuo/clinic/tool-results/?from=plugin#chat)。只使用脱敏后的标识，按同一规则替换两边的值。字段对应关系为 `tool_calls[].id → tool_call_id`。

## 验证 / Verification

用两个只读工具模拟并行调用。把第一个结果重复一次、遗漏第二个，检查本地校验能否拦住。恢复两条真实结果后，即使两个调用完成先后不同，也应能按各自 ID 找回。确认后再向模型发送下一轮。

## 风险与回退 / Safety and rollback

结果缺失时，远端操作可能已经执行。涉及写入、扣费或发信时，先核对业务记录和幂等键，结果未知就暂停重试。保留原会话的副本，可在独立会话用只读工具复测。不要伪造成功结果或直接改写生产历史。

## 公开资料 / References

[接口说明](https://docs.langchain.com/oss/python/langchain/errors/INVALID_TOOL_RESULTS) · [Python 类型定义](https://github.com/openai/openai-python/blob/main/src/openai/types/chat/chat_completion_tool_message_param.py) · [LangGraph #9556](https://github.com/langchain-ai/langgraph/issues/9556) 记录了并行工具结果之间插入了其他消息的情形。适用性需要结合调用方式和 SDK 版本复查。
