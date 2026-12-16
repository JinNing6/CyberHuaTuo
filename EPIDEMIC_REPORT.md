# 🦠 Agent 生态疫情通报
# Agent Ecosystem Epidemic Report

> **报告日期**: 2026-12-16
> **生成时间**: 2026-12-16T10:29:46.476367+00:00
> **监控框架**: 10 个主流 Agent 框架

---

## 📊 全局概览 / Global Overview

| 指标 Metric | 数值 Value |
|:---|:---|
| 📈 监控框架数 Frameworks | **10** |
| 🔓 总开放 Issues Total Open | **5,543** |
| 📥 本周新增 New (7d) | **1,110** |
| ✅ 本周关闭 Closed (7d) | **827** |
| 💚 平均健康分 Avg Score | **49.2/100** |

### 🏆 健康度排行 / Health Ranking

🥇 **autogen**
🥈 **crewai**
🥉 **haystack**

### ⚠️ 需要关注 / Needs Attention

- 🔴 **langchain**
- 🔴 **llamaindex**
- 🔴 **openai-sdk**
- 🔴 **dspy**
- 🔴 **langgraph**

### 🚨 异常告警 / Anomaly Alerts

- [langchain] ⚠️ 关闭率偏低：本周新增 45，仅关闭 13
- [langchain] 🔴 存在 5 个高影响 Bug Issues
- [langchain] 🐛 Bug 类 Issue 占比达 69%
- [crewai] ⚠️ 本周新增 117 个 Issues，高于常规水平
- [crewai] 🔴 存在 5 个高影响 Bug Issues
- [llamaindex] ⚠️ 关闭率偏低：本周新增 22，仅关闭 1
- [llamaindex] 🔴 存在 5 个高影响 Bug Issues
- [openai-sdk] 🔴 存在 5 个高影响 Bug Issues
- [dspy] 🔴 存在 5 个高影响 Bug Issues
- [haystack] ⚠️ 关闭率偏低：本周新增 33，仅关闭 9
- [mcp] 🔴 存在 5 个高影响 Bug Issues
- [mcp] 🐛 Bug 类 Issue 占比达 57%
- [pydantic-ai] ⚠️ 本周新增 814 个 Issues，高于常规水平
- [pydantic-ai] 🔴 存在 5 个高影响 Bug Issues
- [langgraph] ⚠️ 本周新增 51 个 Issues，高于常规水平
- [langgraph] 🔴 存在 5 个高影响 Bug Issues

---

## 📋 各框架详情 / Framework Details

### 🟡 microsoft/autogen
**框架**: `autogen` | **健康分数 Health Score**: **67.0/100** | **趋势 Trend**: ↑ improving

| 指标 | 数值 |
|:---|:---|
| 开放 Issues Open | 564 |
| 本周新增 New (7d) | 0 |
| 本月新增 New (30d) | 1 |
| 本周关闭 Closed (7d) | 0 |
| 本月关闭 Closed (30d) | 0 |
| Bug 类 Issues | 0 |

**🔥 热门 Issues / Hot Issues**:
- [[Feature Request]: Golang/Rust implementation](https://github.com/microsoft/autogen/issues/1700) (👍 34 / 💬 4)
- [autogen-magentic-one ModuleNotFoundError: No module named 'autogen_core'](https://github.com/microsoft/autogen/issues/4079) (👍 6 / 💬 27)
- [MCP tool JSON serialization lacks ensure_ascii=False, degrades LLM performance f](https://github.com/microsoft/autogen/issues/6995) (👍 5 / 💬 0)

---

### 🟡 crewAIInc/crewAI
**框架**: `crewai` | **健康分数 Health Score**: **62.4/100** | **趋势 Trend**: → stable

| 指标 | 数值 |
|:---|:---|
| 开放 Issues Open | 401 |
| 本周新增 New (7d) | 117 |
| 本月新增 New (30d) | 400 |
| 本周关闭 Closed (7d) | 120 |
| 本月关闭 Closed (30d) | 490 |
| Bug 类 Issues | 64 |

**异常告警 Anomalies**:
- ⚠️ 本周新增 117 个 Issues，高于常规水平
- 🔴 存在 5 个高影响 Bug Issues

**🚨 高危 Issues / Critical Issues**:
- [[BUG] Async MCP tool_filter is never awaited, so every tool passes the filter](https://github.com/crewAIInc/crewAI/issues/8680) (👍 0)
- [[BUG] Agent.kickoff() history omits tool arguments applied by before_tool_call h](https://github.com/crewAIInc/crewAI/issues/9775) (👍 0)
- [[BUG] RecallFlow deep recall widens leaf scopes to "/" and does not validate LLM](https://github.com/crewAIInc/crewAI/issues/10669) (👍 0)

---

### 🟡 deepset-ai/haystack
**框架**: `haystack` | **健康分数 Health Score**: **62.1/100** | **趋势 Trend**: → stable

| 指标 | 数值 |
|:---|:---|
| 开放 Issues Open | 119 |
| 本周新增 New (7d) | 33 |
| 本月新增 New (30d) | 116 |
| 本周关闭 Closed (7d) | 9 |
| 本月关闭 Closed (30d) | 96 |
| Bug 类 Issues | 0 |

**异常告警 Anomalies**:
- ⚠️ 关闭率偏低：本周新增 33，仅关闭 9

**🔥 热门 Issues / Hot Issues**:
- [OpenAI's Batch API Support](https://github.com/deepset-ai/haystack/issues/8482) (👍 3 / 💬 0)

---

### 🟡 modelcontextprotocol/python-sdk
**框架**: `mcp` | **健康分数 Health Score**: **62.0/100** | **趋势 Trend**: → stable

| 指标 | 数值 |
|:---|:---|
| 开放 Issues Open | 126 |
| 本周新增 New (7d) | 12 |
| 本月新增 New (30d) | 68 |
| 本周关闭 Closed (7d) | 241 |
| 本月关闭 Closed (30d) | 247 |
| Bug 类 Issues | 72 |

**异常告警 Anomalies**:
- 🔴 存在 5 个高影响 Bug Issues
- 🐛 Bug 类 Issue 占比达 57%

**🔥 热门 Issues / Hot Issues**:
- [Option to not rewrite the logging configuration](https://github.com/modelcontextprotocol/python-sdk/issues/420) (👍 23 / 💬 12)
- [Improving how function docstring gets converted to tool's jsonschema for FastMCP](https://github.com/modelcontextprotocol/python-sdk/issues/226) (👍 16 / 💬 14)
- [Implement SEP-2663: Tasks Extension](https://github.com/modelcontextprotocol/python-sdk/issues/2806) (👍 11 / 💬 15)

**🚨 高危 Issues / Critical Issues**:
- [Exception in `ClientSessionGroup` if `streamable_http` MCP server is not availab](https://github.com/modelcontextprotocol/python-sdk/issues/915) (👍 8)
- [Server hangs when shutting down if a connection is still open](https://github.com/modelcontextprotocol/python-sdk/issues/1272) (👍 6)
- [`RuntimeError: Attempted to exit cancel scope in a different task` when cleaning](https://github.com/modelcontextprotocol/python-sdk/issues/577) (👍 6)

---

### 🟠 pydantic/pydantic-ai
**框架**: `pydantic-ai` | **健康分数 Health Score**: **50.5/100** | **趋势 Trend**: ↓ declining

| 指标 | 数值 |
|:---|:---|
| 开放 Issues Open | 2,292 |
| 本周新增 New (7d) | 814 |
| 本月新增 New (30d) | 2243 |
| 本周关闭 Closed (7d) | 406 |
| 本月关闭 Closed (30d) | 1336 |
| Bug 类 Issues | 643 |

**异常告警 Anomalies**:
- ⚠️ 本周新增 814 个 Issues，高于常规水平
- 🔴 存在 5 个高影响 Bug Issues

**🔥 热门 Issues / Hot Issues**:
- [Prompt management, versioning, and optimization](https://github.com/pydantic/pydantic-ai/issues/921) (👍 23 / 💬 9)
- [Support Anthropic and OpenAI Skills built-in tool](https://github.com/pydantic/pydantic-ai/issues/3365) (👍 19 / 💬 25)
- [Improve "Ergonomics" of Graph Streaming](https://github.com/pydantic/pydantic-ai/issues/1452) (👍 11 / 💬 6)

**🚨 高危 Issues / Critical Issues**:
- [Vercel AI adapter: emit `reset-step` when a retried durable model activity repub](https://github.com/pydantic/pydantic-ai/issues/12829) (👍 1)
- [DeepSeek thinking: text-only assistant turn isn't backfilled with reasoning_cont](https://github.com/pydantic/pydantic-ai/issues/11476) (👍 1)
- [MCP embedded resource metadata is not passed to model](https://github.com/pydantic/pydantic-ai/issues/2288) (👍 1)

---

### 🟠 langchain-ai/langgraph
**框架**: `langgraph` | **健康分数 Health Score**: **46.1/100** | **趋势 Trend**: ↓ declining

| 指标 | 数值 |
|:---|:---|
| 开放 Issues Open | 409 |
| 本周新增 New (7d) | 51 |
| 本月新增 New (30d) | 116 |
| 本周关闭 Closed (7d) | 34 |
| 本月关闭 Closed (30d) | 66 |
| Bug 类 Issues | 155 |

**异常告警 Anomalies**:
- ⚠️ 本周新增 51 个 Issues，高于常规水平
- 🔴 存在 5 个高影响 Bug Issues

**🔥 热门 Issues / Hot Issues**:
- [langgraph-checkpoint-postgres (psycopg.OperationalError: sending query and param](https://github.com/langchain-ai/langgraph/issues/3716) (👍 12 / 💬 53)
- [Run Cancellation Causes Loss of Streamed State Not Yet Persisted as a Checkpoint](https://github.com/langchain-ai/langgraph/issues/5672) (👍 9 / 💬 53)
- [Add support for Python 3.14](https://github.com/langchain-ai/langgraph/issues/5253) (👍 8 / 💬 17)

**🚨 高危 Issues / Critical Issues**:
- [langgraph-checkpoint-postgres (psycopg.OperationalError: sending query and param](https://github.com/langchain-ai/langgraph/issues/3716) (👍 12)
- [Run Cancellation Causes Loss of Streamed State Not Yet Persisted as a Checkpoint](https://github.com/langchain-ai/langgraph/issues/5672) (👍 9)
- [【Command】：Can't use update and List[Send] at the same time if graph==Command.PAR](https://github.com/langchain-ai/langgraph/issues/5062) (👍 2)

---

### 🔴 langchain-ai/langchain
**框架**: `langchain` | **健康分数 Health Score**: **39.3/100** | **趋势 Trend**: → stable

| 指标 | 数值 |
|:---|:---|
| 开放 Issues Open | 698 |
| 本周新增 New (7d) | 45 |
| 本月新增 New (30d) | 167 |
| 本周关闭 Closed (7d) | 13 |
| 本月关闭 Closed (30d) | 81 |
| Bug 类 Issues | 482 |

**异常告警 Anomalies**:
- ⚠️ 关闭率偏低：本周新增 45，仅关闭 13
- 🔴 存在 5 个高影响 Bug Issues
- 🐛 Bug 类 Issue 占比达 69%

**🔥 热门 Issues / Hot Issues**:
- [The batch method from ChatModels and all the Runnables does not really support t](https://github.com/langchain-ai/langchain/issues/28508) (👍 37 / 💬 17)
- [Prompts and Resources auto-discovery](https://github.com/langchain-ai/langchain/issues/40490) (👍 16 / 💬 7)
- [Support dynamic tool addition/removal after agent creation and in middleware](https://github.com/langchain-ai/langchain/issues/33808) (👍 16 / 💬 19)

**🚨 高危 Issues / Critical Issues**:
- [`trim_messages` and `ChatAnthropic` token counter with tools](https://github.com/langchain-ai/langchain/issues/29637) (👍 8)
- [Doesn't honour pydantic model field datatype and randomly throws `langchain_core](https://github.com/langchain-ai/langchain/issues/36603) (👍 10)
- [AzureChatOpenAI Reasoning Summary not extracted properly](https://github.com/langchain-ai/langchain/issues/36862) (👍 2)

---

### 🔴 stanfordnlp/dspy
**框架**: `dspy` | **健康分数 Health Score**: **38.3/100** | **趋势 Trend**: → stable

| 指标 | 数值 |
|:---|:---|
| 开放 Issues Open | 376 |
| 本周新增 New (7d) | 10 |
| 本月新增 New (30d) | 34 |
| 本周关闭 Closed (7d) | 2 |
| 本月关闭 Closed (30d) | 4 |
| Bug 类 Issues | 88 |

**异常告警 Anomalies**:
- 🔴 存在 5 个高影响 Bug Issues

**🔥 热门 Issues / Hot Issues**:
- [How do I optimise for F1 score?](https://github.com/stanfordnlp/dspy/issues/556) (👍 11 / 💬 6)
- [Better async support](https://github.com/stanfordnlp/dspy/issues/1975) (👍 13 / 💬 3)
- [[Notice] LiteLLM Supply Chain Attack](https://github.com/stanfordnlp/dspy/issues/9500) (👍 9 / 💬 1)

**🚨 高危 Issues / Critical Issues**:
- [[Bug] TypeError: SFTConfig.__init__() got an unexpected keyword argument 'max_se](https://github.com/stanfordnlp/dspy/issues/8762) (👍 5)
- [[Bug] Bus error on import when cache on network drive (occurs rarely on some mac](https://github.com/stanfordnlp/dspy/issues/8799) (👍 2)
- [[Bug] dspy.utils.exceptions.AdapterParseError: Adapter ChatAdapter failed to par](https://github.com/stanfordnlp/dspy/issues/8276) (👍 1)

---

### 🔴 run-llama/llama_index
**框架**: `llamaindex` | **健康分数 Health Score**: **33.7/100** | **趋势 Trend**: → stable

| 指标 | 数值 |
|:---|:---|
| 开放 Issues Open | 516 |
| 本周新增 New (7d) | 22 |
| 本月新增 New (30d) | 107 |
| 本周关闭 Closed (7d) | 1 |
| 本月关闭 Closed (30d) | 3 |
| Bug 类 Issues | 175 |

**异常告警 Anomalies**:
- ⚠️ 关闭率偏低：本周新增 22，仅关闭 1
- 🔴 存在 5 个高影响 Bug Issues

**🔥 热门 Issues / Hot Issues**:
- [[Bug]: Ollama: per-call think=False is silently dropped by the "or self.thinking](https://github.com/run-llama/llama_index/issues/22467) (👍 4 / 💬 5)
- [[Feature Request]: Support Multiple Embeddings per Node](https://github.com/run-llama/llama_index/issues/10486) (👍 4 / 💬 13)

**🚨 高危 Issues / Critical Issues**:
- [[Bug]: No Input/Output Token count for Gemini 2.5 models](https://github.com/run-llama/llama_index/issues/19293) (👍 2)
- [[Bug]: Unable to use ChromaDB for vector memory](https://github.com/run-llama/llama_index/issues/15681) (👍 1)
- [[Bug]: Nltk version v3.10.3 with important vul fixes cannot be used in llama-ind](https://github.com/run-llama/llama_index/issues/22839) (👍 1)

---

### 🔴 openai/openai-python
**框架**: `openai-sdk` | **健康分数 Health Score**: **30.8/100** | **趋势 Trend**: → stable

| 指标 | 数值 |
|:---|:---|
| 开放 Issues Open | 42 |
| 本周新增 New (7d) | 6 |
| 本月新增 New (30d) | 28 |
| 本周关闭 Closed (7d) | 1 |
| 本月关闭 Closed (30d) | 30 |
| Bug 类 Issues | 14 |

**异常告警 Anomalies**:
- 🔴 存在 5 个高影响 Bug Issues

**🔥 热门 Issues / Hot Issues**:
- [Error "Item ‘rs_ABCD’ of type ‘reasoning’ was provided without its required..." ](https://github.com/openai/openai-python/issues/2561) (👍 5 / 💬 7)
- [Output response types are not usable as parameters](https://github.com/openai/openai-python/issues/2323) (👍 5 / 💬 1)

**🚨 高危 Issues / Critical Issues**:
- [Error "Item ‘rs_ABCD’ of type ‘reasoning’ was provided without its required..." ](https://github.com/openai/openai-python/issues/2561) (👍 5)
- [Aborting a streaming Responses API request drops the function_call item, breakin](https://github.com/openai/openai-python/issues/3561) (👍 2)
- [Output response types are not usable as parameters](https://github.com/openai/openai-python/issues/2323) (👍 5)

---


---

*🩺 由 [CyberHuaTuo 赛博华佗](https://github.com/JinNing6/CyberHuaTuo) 自动生成*
*📡 数据来源: GitHub REST API | 更新频率: 每日*
*🦠 掌握 Agent 生态脉搏，定义框架健康标准*