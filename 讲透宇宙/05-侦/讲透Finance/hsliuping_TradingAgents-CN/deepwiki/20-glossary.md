<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 20 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/analysis.py](app/routers/analysis.py)
- [app/routers/financial_data.py](app/routers/financial_data.py)
- [app/routers/internal_messages.py](app/routers/internal_messages.py)
- [app/routers/multi_market_stocks.py](app/routers/multi_market_stocks.py)
- [app/routers/multi_period_sync.py](app/routers/multi_period_sync.py)
- [app/routers/news_data.py](app/routers/news_data.py)
- [app/routers/scheduler.py](app/routers/scheduler.py)
- [app/routers/stock_data.py](app/routers/stock_data.py)
- [app/routers/workflows.py](app/routers/workflows.py)
- [app/services/analysis_service.py](app/services/analysis_service.py)
- [app/services/intelligent_assistant_service.py](app/services/intelligent_assistant_service.py)
- [app/services/internal_message_service.py](app/services/internal_message_service.py)
- [app/services/news_data_service.py](app/services/news_data_service.py)
- [app/services/progress/tracker.py](app/services/progress/tracker.py)
- [app/services/scheduler_service.py](app/services/scheduler_service.py)
- [app/services/simple_analysis_service.py](app/services/simple_analysis_service.py)
- [app/services/task_analysis_service.py](app/services/task_analysis_service.py)
- [app/services/unified_analysis_engine.py](app/services/unified_analysis_engine.py)
- [app/services/unified_analysis_service.py](app/services/unified_analysis_service.py)
- [app/services/workflow_growth_service.py](app/services/workflow_growth_service.py)
- [app/utils/report_formatter.py](app/utils/report_formatter.py)
- [app/utils/report_saver.py](app/utils/report_saver.py)
- [app/worker/news_data_sync_service.py](app/worker/news_data_sync_service.py)
- [core/agents/adapters/bear_researcher_v2.py](core/agents/adapters/bear_researcher_v2.py)
- [core/agents/adapters/chip_distribution_analyst_v2.py](core/agents/adapters/chip_distribution_analyst_v2.py)
- [core/agents/adapters/fundamentals_analyst_v2.py](core/agents/adapters/fundamentals_analyst_v2.py)
- [core/agents/adapters/review/review_manager.py](core/agents/adapters/review/review_manager.py)
- [core/agents/adapters/review/review_manager_v2.py](core/agents/adapters/review/review_manager_v2.py)
- [core/agents/config.py](core/agents/config.py)
- [core/agents/post_processors/data_preparer_v2.py](core/agents/post_processors/data_preparer_v2.py)
- [core/agents/post_processors/report_generator_v2.py](core/agents/post_processors/report_generator_v2.py)
- [core/api/workflow_api.py](core/api/workflow_api.py)
- [core/knowledge/knowledge_data.py](core/knowledge/knowledge_data.py)
- [core/tools/config.py](core/tools/config.py)
- [core/tools/implementations/assistant_ops/data_sync_status.py](core/tools/implementations/assistant_ops/data_sync_status.py)
- [core/tools/implementations/fundamentals/financial_tools.py](core/tools/implementations/fundamentals/financial_tools.py)
- [core/tools/implementations/legacy_bridge.py](core/tools/implementations/legacy_bridge.py)
- [core/tools/implementations/market/sector_market_tools.py](core/tools/implementations/market/sector_market_tools.py)
- [core/tools/implementations/market/technical_indicators.py](core/tools/implementations/market/technical_indicators.py)
- [core/tools/implementations/trade_review/market_snapshot.py](core/tools/implementations/trade_review/market_snapshot.py)
- [core/tools/sector_tools.py](core/tools/sector_tools.py)
- [tradingagents/dataflows/data_source_manager.py](tradingagents/dataflows/data_source_manager.py)
- [tradingagents/dataflows/providers/china/akshare.py](tradingagents/dataflows/providers/china/akshare.py)
- [tradingagents/dataflows/providers/china/baostock.py](tradingagents/dataflows/providers/china/baostock.py)
- [tradingagents/dataflows/providers/china/tushare.py](tradingagents/dataflows/providers/china/tushare.py)
- [tradingagents/dataflows/providers/us/yfinance.py](tradingagents/dataflows/providers/us/yfinance.py)

</details>



## Purpose and Scope
This wiki page provides comprehensive definitions for 20-30 core codebase-specific terms, architectural patterns, data structures, and compliance rules within the `TradingAgents-CN` platform. Each term is cross-referenced with exact file path citations and code pointers to facilitate navigation across the FastAPI backend (`app/`), the agent/workflow platform (`core/`), and the dataflow/legacy engines (`tradingagents/`).

---

## 1. UnifiedAnalysisTask
`UnifiedAnalysisTask` is the primary persistent Pydantic model representing an asynchronous analysis job executed by the platform. It tracks the full lifecycle of an analysis request—including status (`PENDING`, `RUNNING`, `SUCCESS`, `FAILED`), numerical progress (0-100), step descriptions, and structured output payloads.
* **Code Pointer**: `[app/models/analysis.py]()` (managed via `[app/services/task_analysis_service.py:94-143]()`)

Sources: `[app/models/analysis.py]()`, `[app/services/task_analysis_service.py:94-143]()`

---

## 2. WorkflowEngine
`WorkflowEngine` is the core graph-based execution driver located in `core/workflow/engine.py`. It interprets dynamic `WorkflowDefinition` configurations, instantiates nodes (analysts, researchers, risk managers), resolves state dependencies across graph edges, and streams intermediate results through the workflow execution lifecycle.
* **Code Pointer**: `[core/workflow/engine.py]()` (invoked via `[app/services/unified_analysis_service.py:38-40]()`)

Sources: `[core/workflow/engine.py]`, `[app/services/unified_analysis_service.py:38-40]()`

---

## 3. AgentMetadata
`AgentMetadata` is a declarative metadata schema subclassing Pydantic's `BaseModel` used for agent registration, capability discovery, input/output typing, tool binding, and governance policies (e.g., maturity level, maintenance status, call surfaces).
* **Code Pointer**: `[core/agents/config.py:147-205]()`

Sources: `[core/agents/config.py:147-205]()`

---

## 4. ToolTimeoutTier
`ToolTimeoutTier` categorizes tool execution deadlines into three distinct performance tiers (`light`: 15s for database lookups; `medium`: 45s for external APIs; `heavy`: 180s for multi-agent subgraphs/workflows) to prevent thread hanging during LLM function calling loops.
* **Code Pointer**: `[core/tools/config.py:27-38]()`

Sources: `[core/tools/config.py:27-38]()`

---

## 5. DataSourceManager
`DataSourceManager` is the central orchestration class responsible for discovering, prioritizing, and falling back between multiple financial data acquisition channels (MongoDB cache, local files, Tushare, AKShare, BaoStock) based on market classification and system configuration.
* **Code Pointer**: `[tradingagents/dataflows/data_source_manager.py:58-104]()`

Sources: `[tradingagents/dataflows/data_source_manager.py:58-104]()`

---

## 6. ChinaDataSource
`ChinaDataSource` is an enumeration defining the supported data providers and storage tiers for the Chinese domestic market (A-shares and ETFs), mapping directly to unified data source codes (`MONGODB`, `LOCAL`, `TUSHARE`, `AKSHARE`, `BAOSTOCK`).
* **Code Pointer**: `[tradingagents/dataflows/data_source_manager.py:28-40]()`

Sources: `[tradingagents/dataflows/data_source_manager.py:28-40]()`

---

## 7. JIT Sync (Just-In-Time Synchronization)
JIT Sync refers to the platform's automatic, on-demand data acquisition strategy. When an analysis task requests quotes or fundamentals missing from the local MongoDB cache, the system intercepts the call and triggers synchronous or asynchronous ingestion workers to fetch fresh data from external APIs prior to agent execution.
* **Code Pointer**: `[app/services/unified_analysis_service.py:135-207]()`

Sources: `[app/services/unified_analysis_service.py:135-207]()`

---

## 8. Research Depth Levels & Reasoning Effort
Research depth maps user-facing analysis granularity (Rapid, Basic, Standard, Deep, Comprehensive) directly to LLM reasoning budget allocations (`minimal`, `low`, `medium`, `high`, `xhigh`) for reasoning models like Volcano Ark or DeepSeek.
* **Code Pointer**: `[app/services/simple_analysis_service.py:40-46]()`, `[app/services/unified_analysis_service.py:119-126]()`

Sources: `[app/services/simple_analysis_service.py:40-46]()`, `[app/services/unified_analysis_service.py:119-126]()`

---

## 9. Investment Debate State (`investment_debate_state`)
The investment debate state tracks multi-round adversarial arguments between Bullish and Bearish researcher agents (`bull_researcher_v2`, `bear_researcher_v2`), holding round counters, debate transcripts, and synthesis metrics before passing control to the risk management layer.
* **Code Pointer**: `[core/agents/adapters/bear_researcher_v2.py]()` (and related graph state schemas)

Sources: `[core/agents/adapters/bear_researcher_v2.py]()`

---

## 10. ReviewManagerV2
`ReviewManagerV2` is the enhanced post-execution evaluation coordinator that conducts multi-dimensional performance reviews on completed trades or analysis reports across timing, emotional, position, and attribution angles.
* **Code Pointer**: `[core/agents/adapters/review/review_manager_v2.py]()`

Sources: `[core/agents/adapters/review/review_manager_v2.py]()`

---

## 11. Skill Runtime (`core/skill_runtime`)
The skill runtime provides a modular execution environment for user-generated or system-defined analytical skills (`core/skill_runtime`), combining a factor catalog, standard financial APIs, and project-level workspace access.
* **Code Pointer**: `[core/skill_runtime/]()`

Sources: `[core/skill_runtime/]()`

---

## 12. Factor Catalog
The factor catalog is a structured repository of quantitative financial factors (valuation, momentum, volatility, liquidity, growth) exposed to the screening service and agent tools for advanced stock screening and factor diagnostics.
* **Code Pointer**: `[core/tools/implementations/screening/]()` (and factor registry modules)

Sources: `[core/tools/implementations/screening/]()`

---

## 13. QMT Integration (`miniQMT`)
QMT refers to the integration layer with Guojin QMT (miniQMT) for high-performance tick data, level-2 market quotes, and programmatic trading execution, providing an alternative to public web scrapers and API providers for A-share environments.
* **Code Pointer**: `[tradingagents/dataflows/providers/china/]()` (QMT-related client adapters)

Sources: `[tradingagents/dataflows/providers/china/]()`

---

## 14. Tushare / AKShare / BaoStock Providers
* **Tushare**: Professional financial data API provider requiring token authentication (`[tradingagents/dataflows/providers/china/tushare.py:44-181]()`).
* **AKShare**: Open-source financial data interface wrapper utilizing `curl_cffi` fingerprint spoofing and request throttling (`[tradingagents/dataflows/providers/china/akshare.py:20-154]()`).
* **BaoStock**: Lightweight historical A-share and index data source adapter.

Sources: `[tradingagents/dataflows/providers/china/tushare.py:44-181]`, `[tradingagents/dataflows/providers/china/akshare.py:20-154]`

---

## 15. `mem0` Memory System
`mem0` (integrated within `core/memory/`) acts as the long-term, vector-backed memory layer that stores project insights, user preferences, and agent growth reflections across analysis sessions, enabling continuous learning loops.
* **Code Pointer**: `[core/memory/]()`

Sources: `[core/memory/]`

---

## 16. MCP (Model Context Protocol)
MCP is an external tool integration framework (`core/mcp/`) that allows agents to discover and execute remote tools and resource servers securely through standardized JSON-RPC client-server gateways.
* **Code Pointer**: `[core/mcp/]()`

Sources: `[core/mcp/]`

---

## 17. Compliance Terminology (`ACTION_TRANSLATION`)
To align with regulatory financial requirements, the platform automatically sanitizes LLM recommendations through `ACTION_TRANSLATION` mappings, converting direct trading instructions ("Buy", "Sell", "Hold") into regulatory-compliant qualitative stances ("Optimistic" 乐观, "Prudent" 审慎, "Neutral" 中性).
* **Code Pointer**: `[app/routers/analysis.py:55-61]()`

Sources: `[app/routers/analysis.py:55-61]()`

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (Analysis & Task Subsystem)
This diagram maps high-level user analysis intent and task entities to their corresponding backend FastAPI routers, service managers, and execution engines.

```mermaid
graph TD
    UserIntent[""NaturalLanguageAnalysisIntent""] --> API[/"/api/analysis/* (app/routers/analysis.py)"/]
    API --> TaskSvc[""TaskAnalysisService (app/services/task_analysis_service.py)""]
    TaskSvc --> UnifiedSvc[""UnifiedAnalysisService (app/services/unified_analysis_service.py)""]
    UnifiedSvc --> Engine[""WorkflowEngine (core/workflow/engine.py)""]
    Engine --> Agents[""AgentMetadata & V2 Adapters (core/agents/config.py)""]
    
    subgraph "Execution Space"
        TaskSvc
        UnifiedSvc
        Engine
        Agents
    end

    subgraph "Storage & State"
        Engine -.-> DB[("MongoDB: unified_analysis_tasks")]
        TaskSvc -.-> Redis[("Redis State & Queue")]
    end
```
Sources: `[app/routers/analysis.py]`, `[app/services/task_analysis_service.py]`, `[app/services/unified_analysis_service.py]`, `[core/workflow/engine.py]`, `[core/agents/config.py]`

---

### Diagram 2: Data Source Resolution and Tool Timeout Architecture
This diagram illustrates how data requests flow through the `DataSourceManager`, coordinate across `ChinaDataSource` providers, and respect execution limits enforced by `ToolTimeoutTier`.

```mermaid
graph TD
    ToolCall[""LLMToolCallRequest""] --> TierCheck{"ToolTimeoutTier (core/tools/config.py)"}
    TierCheck -->|Light: 15s| LocalCache[("MongoDB / Local Cache")]
    TierCheck -->|Medium: 45s| DSM["DataSourceManager (tradingagents/dataflows/data_source_manager.py)"]
    TierCheck -->|Heavy: 180s| SubGraph["Sub-Workflow / Agent Execution"]

    DSM --> MarketDetect["StockUtils.identify_stock_market()"]
    MarketDetect -->|A-Share| Tushare["TushareProvider (tushare.py)"]
    MarketDetect -->|A-Share / Scraping| AKShare["AKShareProvider (akshare.py)"]
    MarketDetect -->|Historical| BaoStock["BaoStockProvider"]

    subgraph "Data Subsystem"
        DSM
        Tushare
        AKShare
        BaoStock
    end
```
Sources: `[core/tools/config.py]`, `[tradingagents/dataflows/data_source_manager.py]`, `[tradingagents/dataflows/providers/china/tushare.py]`, `[tradingagents/dataflows/providers/china/akshare.py]`