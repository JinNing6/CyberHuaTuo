---
id: "general-ai-claude-tool-results-006"
title: "Claude Messages 工具结果放错了位置"
title_en: "Claude Messages expects tool_result blocks immediately after tool_use"
framework: "general-ai"
framework_version: "Anthropic Messages API / client-side tool_use"
language: "python"
tags: [claude, anthropic, tool_use, tool_result, tool_use_id]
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
  - "tool_use ids found without tool_result blocks immediately after"
required_phrases:
  - "without tool_result blocks immediately after"
contributors:
  - github: "CyberHuaTuo"
source_url: "https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls"
evidence_urls:
  - "https://github.com/anthropics/anthropic-sdk-python/blob/main/src/anthropic/types/tool_result_block_param.py"
  - "https://github.com/langchain-ai/langchain/issues/41802"
  - "https://github.com/langchain-ai/langgraph/issues/9556"
related_cases: ["openai-sdk-chat-tool-results-004", "openai-sdk-responses-call-output-005"]
---

## 症状描述 / Symptoms

客户端回传工具结果时收到 400，尤其是在并行执行、消息合并或恢复对话之后。

## 错误信息 / Error

```text
tool_use ids were found without tool_result blocks immediately after
```

## 根因分析 / Root cause

在 Messages API 的普通客户端工具调用中，assistant 消息内的 tool_use 块需要在紧接着的 user 消息中获得对应 tool_result。ID 对上了，若结果前插入说明文字或额外消息，顺序依旧可能不符合要求。

## 药方 / Exact fix

1. 保留完整的 assistant 内容块。逐项记录类型为 tool_use 的块的 id，核对结果块的 tool_use_id。服务端工具由服务端处理，不要套用此处的客户端回传规则。
2. 把本轮所有客户端工具的 tool_result 放到紧随其后的同一条 user 消息中，让结果块出现在文字之前。不要在两条消息之间插入确认语。
3. 只回传真实结果。普通工具执行失败时可以在对应结果块中使用 is_error 为 true 并描述实际错误。仍在等待审批时，保留状态并等待决定。

[在浏览器本地核对本轮 ID](https://jinning6.github.io/CyberHuaTuo/clinic/tool-results/?from=plugin#claude)。只使用脱敏后的标识，按同一规则替换两边的值。字段对应关系为 `tool_use.id → tool_result.tool_use_id`。

## 验证 / Verification

用两个只读工具构造一次并行调用。核对下一条 user 消息最前面的两个 tool_result 是否各自指回原 tool_use.id。再检查 SDK 转换后的顺序，确保文字在两条结果之后。

## 风险与回退 / Safety and rollback

结果缺失时，远端操作可能已经执行。涉及写入、扣费或发信时，先核对业务记录和幂等键，结果未知就暂停重试。保留原会话的副本，可在独立会话用只读工具复测。不要伪造成功结果或直接改写生产历史。

## 公开资料 / References

[接口说明](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls) · [Python 类型定义](https://github.com/anthropics/anthropic-sdk-python/blob/main/src/anthropic/types/tool_result_block_param.py) · [LangChain #41802](https://github.com/langchain-ai/langchain/issues/41802) 记录了混合消息把文字放在了工具结果之前的情形。适用性需要结合调用方式和 SDK 版本复查。
