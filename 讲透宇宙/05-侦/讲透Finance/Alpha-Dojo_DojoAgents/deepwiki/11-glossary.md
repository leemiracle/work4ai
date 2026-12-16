<!-- source: DeepWiki mcp.deepwiki.com · repo Alpha-Dojo/DojoAgents · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [VERSION](VERSION)
- [docs/imgs/structure.png](docs/imgs/structure.png)
- [docs/site/en/reference/plugin-manifest.md](docs/site/en/reference/plugin-manifest.md)
- [docs/site/zh/reference/plugin-manifest.md](docs/site/zh/reference/plugin-manifest.md)
- [dojoagents/agent/canvas_protocol.py](dojoagents/agent/canvas_protocol.py)
- [dojoagents/agent/dashboard_tool_protocol.py](dojoagents/agent/dashboard_tool_protocol.py)
- [dojoagents/agent/execute_code_guardrails.py](dojoagents/agent/execute_code_guardrails.py)
- [dojoagents/agent/harness.py](dojoagents/agent/harness.py)
- [dojoagents/agent/harnesses/portfolio.py](dojoagents/agent/harnesses/portfolio.py)
- [dojoagents/agent/harnesses/portfolio_task_intent.py](dojoagents/agent/harnesses/portfolio_task_intent.py)
- [dojoagents/agent/loop.py](dojoagents/agent/loop.py)
- [dojoagents/agent/tool_result_artifacts.py](dojoagents/agent/tool_result_artifacts.py)
- [dojoagents/agent/tool_schema_hints.py](dojoagents/agent/tool_schema_hints.py)
- [dojoagents/dashboard/routers/market.py](dojoagents/dashboard/routers/market.py)
- [dojoagents/dashboard/routers/portfolio.py](dojoagents/dashboard/routers/portfolio.py)
- [dojoagents/dashboard/schemas/chat_sessions.py](dojoagents/dashboard/schemas/chat_sessions.py)
- [dojoagents/dashboard/schemas/domain_api.py](dojoagents/dashboard/schemas/domain_api.py)
- [dojoagents/dashboard/schemas/portfolio.py](dojoagents/dashboard/schemas/portfolio.py)
- [dojoagents/dashboard/services/dojo_data_gateway.py](dojoagents/dashboard/services/dojo_data_gateway.py)
- [dojoagents/dashboard/services/domain_api.py](dojoagents/dashboard/services/domain_api.py)
- [dojoagents/dashboard/services/financial_registry.py](dojoagents/dashboard/services/financial_registry.py)
- [dojoagents/dashboard/services/kline_store.py](dojoagents/dashboard/services/kline_store.py)
- [dojoagents/dashboard/services/stock_quote_filter.py](dojoagents/dashboard/services/stock_quote_filter.py)
- [dojoagents/dashboard/store_manager.py](dojoagents/dashboard/store_manager.py)
- [dojoagents/dashboard/tools/domain_tools.py](dojoagents/dashboard/tools/domain_tools.py)
- [dojoagents/dashboard/web/src/assets/images/logo-dark.svg](dojoagents/dashboard/web/src/assets/images/logo-dark.svg)
- [dojoagents/dashboard/web/src/i18n/messages/en.ts](dojoagents/dashboard/web/src/i18n/messages/en.ts)
- [dojoagents/dashboard/web/src/i18n/messages/zh.ts](dojoagents/dashboard/web/src/i18n/messages/zh.ts)
- [dojoagents/dashboard/web/src/utils/agentFolioSync.ts](dojoagents/dashboard/web/src/utils/agentFolioSync.ts)
- [dojoagents/plugins/registry.py](dojoagents/plugins/registry.py)
- [dojoagents/tools/af_unix_asyncio_compat.py](dojoagents/tools/af_unix_asyncio_compat.py)
- [dojoagents/tools/code_execution_tool.py](dojoagents/tools/code_execution_tool.py)
- [dojoagents/tools/dojo_sdk_tool.py](dojoagents/tools/dojo_sdk_tool.py)
- [dojoagents/tools/dojo_tools_stub.py](dojoagents/tools/dojo_tools_stub.py)
- [dojoagents/tools/web_searcher.py](dojoagents/tools/web_searcher.py)
- [tests/dashboard/stores/test_kline_working_set.py](tests/dashboard/stores/test_kline_working_set.py)
- [tests/dashboard/stores/test_store_contracts.py](tests/dashboard/stores/test_store_contracts.py)
- [tests/dashboard/test_dojo_data_gateway.py](tests/dashboard/test_dojo_data_gateway.py)
- [tests/dashboard/test_stock_screen_filters.py](tests/dashboard/test_stock_screen_filters.py)
- [tests/test_code_execution_ptc.py](tests/test_code_execution_ptc.py)
- [tests/test_config_multi_agent_plan.py](tests/test_config_multi_agent_plan.py)
- [tests/test_execute_code_guardrails.py](tests/test_execute_code_guardrails.py)
- [tests/test_tool_schema_hints.py](tests/test_tool_schema_hints.py)
- [tests/test_web_searcher.py](tests/test_web_searcher.py)

</details>



This page provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used throughout the DojoAgents framework.

## Core Concepts

### Agent Loop
The **Agent Loop** is the central reasoning engine of DojoAgents. Unlike a simple request-response LLM wrapper, the loop manages multi-turn tool execution, planning, and self-correction. It orchestrates the flow between the LLM provider, tool execution, and the state management of a session.

*   **Implementation:** The primary entry point is `AgentLoop.run()`, which iteratively calls the LLM and executes tools until a final answer is produced or a limit is reached [dojoagents/agent/loop.py:1-25]().
*   **Context Management:** It uses `DojoStrandsModelBridge` to adapt LLM providers to a unified interface [dojoagents/agent/loop.py:147-152]().

### Tool Result Artifacts
Artifacts are persistent records of tool outputs that are too large to fit directly into the LLM's context window. Instead of passing a 50,000-character JSON string, the system saves the data to disk and passes a small "pointer" or "summary" to the LLM.

*   **Threshold:** Controlled by `ARTIFACT_PERSIST_THRESHOLD_CHARS` (default 5000) [dojoagents/agent/tool_result_artifacts.py:16-16]().
*   **Storage:** Managed by `ToolResultArtifactStore` [dojoagents/agent/tool_result_artifacts.py:9-12]().
*   **Retrieval:** Tools like `execute_code` can use `load_tool_result(call_id)` to bring these artifacts back into a Python sandbox for analysis [dojoagents/tools/dojo_tools_stub.py:148-149]().

### VIZ_DATA
A specific protocol for embedding visualization instructions within tool outputs. If a tool output contains the marker `=== VIZ_DATA ===`, the dashboard parses the subsequent JSON to render charts (K-lines, bar charts, donut charts) in the UI.

*   **Extraction:** Handled by `extract_viz_payload_from_content` [dojoagents/agent/tool_result_artifacts.py:165-170]().
*   **Protocol:** Defined in `DASHBOARD_VIZ_PROTOCOL` and used to drive `AgentVizPanel` components [dojoagents/dashboard/web/src/i18n/messages/zh.ts:201-225]().

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol. A standard for connecting AI agents to external data/tools. | `dojoagents/tools/mcp_tool.py` |
| **K-Line** | Candlestick chart data (Open, High, Low, Close, Volume). | `dojoagents/dashboard/services/kline_store.py` |
| **SSE** | Server-Sent Events. Used for streaming agent thoughts and tool results to the UI. | `dojoagents/dashboard/routers/chat.py` |
| **PE Band** | Price-to-Earnings valuation bands used for equity analysis. | `dojoagents/dashboard/services/dojo_core_pe.py` |
| **DojoMesh** | The internal name for the global market overview and heatmap data structure. | `dojoagents/dashboard/web/src/i18n/messages/zh.ts:38-40]()` |
| **DojoSphere** | The sector taxonomy visualization (L1/L2/L3 hierarchy). | `dojoagents/dashboard/web/src/i18n/messages/zh.ts:19-20]()` |
| **DojoCore** | The detailed equity analysis view for individual tickers. | `dojoagents/dashboard/web/src/i18n/messages/zh.ts:20-21]()` |

## System Data Flow

### Code Execution & RPC Bridge
When the agent calls `execute_code`, it spawns a Python subprocess. To allow this subprocess to call other tools (like `get_ticker_price_trends`), an RPC bridge is established over a Unix Domain Socket.

**Natural Language Space to Code Entity Space: Tool Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["'Analyze Tesla's price trends'"]
    end

    subgraph "Code Entity Space"
        Loop["AgentLoop.run() [dojoagents/agent/loop.py]"]
        Exec["ToolExecutor.execute_one() [dojoagents/tools/executor.py]"]
        CodeTool["execute_code_tool [dojoagents/tools/code_execution_tool.py]"]
        RPC["AsyncCodeExecutionRPC [dojoagents/tools/code_execution_tool.py]"]
        Stub["dojo_tools_stub [dojoagents/tools/dojo_tools_stub.py]"]
    end

    UserMsg --> Loop
    Loop --> Exec
    Exec --> CodeTool
    CodeTool --> RPC
    RPC -.->|"Unix Socket"| Stub
    Stub -->|"dojo_tools.get_ticker_price_trends()"| RPC
```
Sources: `[dojoagents/agent/loop.py:1-100]()`, `[dojoagents/tools/code_execution_tool.py:182-205]()`, `[dojoagents/tools/dojo_tools_stub.py:125-145]()`

### Financial Domain Layer
The system uses a multi-layered approach to resolve financial data, moving from high-level "Bilingual" schemas to low-level data providers.

**Natural Language Space to Code Entity Space: Financial Data**
```mermaid
graph LR
    subgraph "User Intent"
        Q["'Show me top gainers in US Tech'"]
    end

    subgraph "Dashboard Service Layer"
        DA["domain_api.py [dojoagents/dashboard/services/domain_api.py]"]
        SM["sector_movers_ranking.py [dojoagents/dashboard/services/sector_movers_ranking.py]"]
        MS["market_stats.py [dojoagents/dashboard/services/market_stats.py]"]
    end

    subgraph "Data Provider Layer"
        DG["DojoDataGateway [dojoagents/dashboard/services/dojo_data_gateway.py]"]
        KS["KlineStore [dojoagents/dashboard/services/kline_store.py]"]
    end

    Q --> DA
    DA --> SM
    DA --> MS
    SM --> DG
    MS --> KS
```
Sources: `[dojoagents/dashboard/services/domain_api.py:1-50]()`, `[dojoagents/dashboard/services/market_stats.py:1-20]()`, `[dojoagents/dashboard/services/sector_movers_ranking.py:1-30]()`

## Domain Concepts

### Sector Taxonomy (L1/L2/L3)
DojoAgents categorizes the market into a three-level hierarchy.
1.  **Level 1 (L1):** Broad sectors (e.g., Technology, Financials).
2.  **Level 2 (L2):** Industry groups (e.g., Software & Services).
3.  **Level 3 (L3):** Specific industries (e.g., Application Software).

*   **Usage:** Tools like `get_sector_movers` and `filter_sector_constituents` rely on these IDs to filter stocks [dojoagents/agent/dashboard_tool_protocol.py:68-73]().

### Portfolio Diagnosis
A specialized workflow where the agent evaluates a user's holdings (often via multimodal image recognition) to identify risks like over-concentration or style drift.

*   **Logic:** Defined in the `portfolio_eval` harness [dojoagents/agent/harnesses/portfolio_eval.py]().
*   **Output:** Generates a `PortfolioAnalysisResponseV1` containing KPI rows and risk radar data [dojoagents/dashboard/schemas/domain_api.py:21-23]().

### Context Compression
To handle long conversations, the `ContextCompressor` monitors token usage. When a session exceeds a percentage of the model's limit, it triggers a "compression" turn to summarize previous history.

*   **Hook:** `TokenCompressionHook` [dojoagents/agent/hooks/token_compression.py]().
*   **Policy:** `TokenCompressionPolicy` [dojoagents/agent/token_policy.py]().
*   **Thresholds:** Displayed in the UI via `statusCompressionAt` [dojoagents/dashboard/web/src/i18n/messages/en.ts:118-119]().

Sources: `[dojoagents/agent/loop.py:33-37]()`, `[dojoagents/agent/tool_result_artifacts.py:1-25]()`, `[dojoagents/dashboard/services/domain_api.py:150-170]()`