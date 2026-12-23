---
id: "mcp-tool-timeout-001"
title: "MCP 等待 ClientRequest 超时，怎么查卡在哪一步？"
title_en: "MCP timed out waiting for ClientRequest during initialization or a tool call"
framework: "mcp"
framework_version: "MCP 2025-11-25 / Python SDK 1.30.0"
language: "python"
tags: [mcp, timeout, tool-calling, initialize, clientrequest]
severity: "high"
complexity: "moderate"
quality_status: "reviewed"
disease_category: "agent-and-tooling"
case_origin: "upstream-documentation"
environment:
  python_version: ">=3.10"
  os: "any"
created_at: "2026-03-10"
updated_at: "2026-12-23"
reviewed_at: "2026-12-23"
reviewed_by: "OpenAI Codex (public documentation review)"
match_signatures:
  - "McpError ClientRequest. Waited seconds."
  - "McpError ClientRequest Waited seconds"
  - "McpError Timed out ClientRequest."
  - "McpError MCP servers Timed out response."
contributors:
  - github: "CyberHuaTuo"
source_url: "https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle#timeouts"
evidence_urls:
  - "https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/cancellation"
  - "https://github.com/modelcontextprotocol/python-sdk/blob/v1.30.0/src/mcp/client/session.py"
  - "https://github.com/modelcontextprotocol/python-sdk/blob/v1.30.0/src/mcp/shared/session.py"
  - "https://github.com/MoonshotAI/kimi-cli/issues/2343"
  - "https://github.com/oracle/wayflow/issues/196"
  - "https://github.com/agentscope-ai/QwenPaw/issues/4033"
  - "https://github.com/OpenHands/OpenHands/issues/9776"
related_cases: ["mcp-cancel-scope-task-002"]
---

## 症状描述 / Symptoms

客户端一直等不到 MCP 响应，或日志已经报错，界面仍停在调用中。先从同一个请求的日志里找最后完成的一步。若已收到结果，随后出现跨任务退出异常，查[会话清理](../agent-behavior/cancel-scope-task-002.md)。

## 错误信息 / Error

```text
McpError: Timed out while waiting for response to ClientRequest. Waited 30.0 seconds.
```

## 根因分析 / Root cause

这里的 30 秒是一次等待的时长。仅凭 `ClientRequest` 无法区分初始化与工具调用，也无法确定远端工作是否完成。连接、HTTP 读写、MCP 请求、工具依赖和外层 Agent 都可能有各自的时限。[MCP 规范](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle#timeouts)允许接收进度后重置等待时间，但仍建议设置总上限。

## 药方 / Exact fix

1. **工具列表还没出现**。查第一个异常。若还没连上，检查本地服务是否启动、传输方式和地址是否匹配。若传输已建立，分别确认 `initialize` 是否收到响应、`tools/list` 是否完成。核对配置经过框架导入后是否仍生效。客户端不得取消 `initialize` 请求。
2. **只有慢工具失败**。用同一会话的只读快工具作对照。按请求 ID 核对 `tools/call` 何时到达、下游何时返回、客户端何时停止等待。让下游有时间先返回明确错误，给 MCP 回传和 Agent 收尾留出余量。
3. **确认是单次调用的等待时间太短**。在 Python SDK 1.30.0 中，`ClientSession.call_tool` 的 `read_timeout_seconds` 接受 `datetime.timedelta`，优先于会话级设置。只调整受影响的调用，并检查传输层和外层时限。其他版本先查签名。
4. **日志已报错，界面仍在转**。检查宿主是否把失败传回 Agent 并结束等待状态。对普通在途请求按规范处理取消，任务型请求用 `tasks/cancel`。取消不保证撤销已经发生的操作。

## 验证 / Verification

用无副作用的工具检查三条路径。正常请求能返回，受控超时能显示原始错误并结束等待，随后一次只读调用能成功。分别核对实际等待时间与配置、远端最终状态和是否重复执行。

## 风险与回退 / Safety and rollback

写入、发信、扣费等操作超时后，先查业务记录和幂等键。结果不明时暂停重试。若改动扩大了阻塞范围，恢复原来的时限，保留原始异常，按阶段逐项排查。

## 公开线索 / References

- [Kimi CLI #2343](https://github.com/MoonshotAI/kimi-cli/issues/2343) 记录了一个 MCP 连接失败影响整个交互会话的现象。
- [Wayflow #196](https://github.com/oracle/wayflow/issues/196) 报告了初始化等待和导入配置丢失的情况。
- [QwenPaw #4033](https://github.com/agentscope-ai/QwenPaw/issues/4033) 描述了快工具能返回，慢工具在 30 秒处超时的现象。
- [OpenHands #9776](https://github.com/OpenHands/OpenHands/issues/9776) 记录了后台已经超时，前端仍然等待的情形。项目已合并[修复 #9779](https://github.com/OpenHands/OpenHands/pull/9779)，为工具调用补上错误处理。
- [SDK 调用参数](https://github.com/modelcontextprotocol/python-sdk/blob/v1.30.0/src/mcp/client/session.py) · [请求等待逻辑](https://github.com/modelcontextprotocol/python-sdk/blob/v1.30.0/src/mcp/shared/session.py) · [MCP 取消约定](https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/cancellation)

本药方按公开文档与问题报告整理。请先核对你的版本与调用路径。
