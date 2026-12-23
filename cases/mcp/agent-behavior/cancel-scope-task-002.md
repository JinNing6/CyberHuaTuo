---
id: "mcp-cancel-scope-task-002"
title: "MCP 退出时出现跨任务 cancel scope 异常"
title_en: "MCP shutdown raises Attempted to exit cancel scope in a different task"
framework: "mcp"
framework_version: "Python SDK with AnyIO task groups"
language: "python"
tags: [mcp, anyio, asyncio, shutdown]
severity: "high"
complexity: "moderate"
quality_status: "reviewed"
disease_category: "agent-and-tooling"
case_origin: "upstream-documentation"
environment:
  python_version: ">=3.10"
  os: "any"
created_at: "2026-03-11"
updated_at: "2026-12-23"
reviewed_at: "2026-12-23"
reviewed_by: "OpenAI Codex (public documentation review)"
match_signatures:
  - "Attempted to exit cancel scope in a different task than it was entered in"
contributors:
  - github: "CyberHuaTuo"
source_url: "https://anyio.readthedocs.io/en/stable/cancellation.html#avoiding-cancel-scope-stack-corruption"
evidence_urls:
  - "https://github.com/bytedance/deer-flow/issues/3379"
  - "https://github.com/Kiln-AI/Kiln/issues/2108"
  - "https://github.com/modelcontextprotocol/python-sdk/issues/4175"
related_cases: []
---

## 症状描述 / Symptoms

MCP 工具已返回结果，关闭、回收或重连会话时出现异常。若工具还没开始工作，先查连接或握手阶段的第一条错误。

## 错误信息 / Error

```text
RuntimeError: Attempted to exit cancel scope in a different task than it was entered in
```

## 根因分析 / Root cause

[AnyIO 文档](https://anyio.readthedocs.io/en/stable/cancellation.html#avoiding-cancel-scope-stack-corruption)要求取消作用域在同一个任务中按后进先出的顺序退出。MCP 的会话和传输上下文可能持有任务组。
若一个任务打开会话、另一个任务负责清理，工具调用即使成功，退出仍会失败。

## 药方 / Exact fix

1. 在进入和退出会话处比较 `asyncio.current_task()` 的对象身份。两个任务可能同名。
2. 如果任务不同，把建立、使用和关闭会话放进同一个任务中的嵌套 `async with`，先退出会话，再退出传输。
3. 若使用长连接池，让持有会话的常驻任务接收关闭信号并完成清理。其他任务等待它退出。
4. 如果任务相同，继续检查 `AsyncExitStack` 的归属与嵌套顺序，并保留更早的原始异常。

## 验证 / Verification

在你的项目中分别检查正常完成、工具失败和主动取消。核对原始返回值或异常是否保留，关闭时有无新异常，连接和子进程是否按预期释放。

## 风险与回退 / Safety and rollback

根据实际框架版本核对生命周期约定。若提前释放仍在使用的连接，撤回此次关闭流程改动，检查在途请求。避免吞掉异常或一律关闭并发。

## 公开线索 / References

- [DeerFlow #3379](https://github.com/bytedance/deer-flow/issues/3379) 提到会话池清理和工具发现两个入口。
- [Kiln #2108](https://github.com/Kiln-AI/Kiln/issues/2108) 描述了子任务打开、父任务清理的情形。
- [MCP Python SDK #4175](https://github.com/modelcontextprotocol/python-sdk/issues/4175) 讨论了调用方传入外部退出栈的情况。

本页按公开文档与社区问题整理，使用前请核对你的触发路径。
