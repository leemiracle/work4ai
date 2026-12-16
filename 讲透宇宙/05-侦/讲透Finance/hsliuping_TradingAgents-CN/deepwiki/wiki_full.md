# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)
- [docs/02-user-guide/user-manual-v3.0.md](docs/02-user-guide/user-manual-v3.0.md)

</details>



TradingAgents-CN is an AI-driven multi-agent financial analysis platform designed specifically for the Chinese A-share, Hong Kong, and US stock markets. The system orchestrates specialized artificial intelligence agents through structured collaborative workflows to execute multi-source data acquisition, fundamental analysis, technical assessment, investment debates, and risk management [README.md:1-10](), [docs/02-user-guide/user-manual-v3.0.md:1-6](). 

The repository layout is structured into clear functional domains:
- `app/`: FastAPI backend application routers, services, background workers, and middleware [app/main.py:1-68]()
- `core/`: Configurable agent workflow engine, tool registry, memory, and skill execution runtimes [app/core/config.py:1-45]()
- `tradingagents/`: Legacy analysis engine and trading graph implementations [README.md:160-166]()
- `frontend/`: Vue 3 Single Page Application providing the web interface and user views [README.md:32-35]()
- `cli/`: Command-line interface utilities and data initialization scripts [CONTRIBUTORS.md:38-43]()

For installation and setup instructions, see Getting Started. For detailed capability breakdowns, see [Key Features](#1.1). For comprehensive technical design, see [System Architecture](#1.2).

Sources: [README.md:1-35](), [app/main.py:1-68](), [app/core/config.py:1-45]()

## Key Features

TradingAgents-CN delivers an integrated suite of research and analysis capabilities centered around multi-agent collaboration, multi-source data integration, and extensible tooling. Key highlights include:
- **Multi-Agent Analysis**: Collaborative teams of analyst, research, trading, and risk management agents that critique and synthesize investment proposals [README.md:13-24](), [docs/02-user-guide/user-manual-v3.0.md:114-132]().
- **Multi-Source Data**: Unified fallback handling across Tushare, AKShare, BaoStock, YFinance, and Finnhub data providers [README.md:125-127]().
- **Multi-LLM Support**: Integration with DashScope (Qwen), DeepSeek, OpenAI, Anthropic, Google Gemini, OpenRouter, and local models [README.md:88-118]().
- **Screening & Paper Trading**: Natural language screening across thousands of equities combined with paper trading simulation and trade review loops [README.md:13-24]().
- **Skills and Intelligent Assistant**: Context-aware AI assistants, project-level memory, and an extensible skill/tool registry [README.md:13-24](), [docs/02-user-guide/user-manual-v3.0.md:104-111]().

For detailed exploration of these capabilities, see [Key Features](#1.1).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLQuery["Natural Language User Query<br/>'Analyze 600036 with deep research'"]
        AssistantUI["Vue Assistant Chat<br/>frontend/src/views/Assistant/index.vue"]
    end

    subgraph "CodeEntitySpace"
        FastAPIApp["FastAPI Endpoint<br/>app/main.py"]
        AnalysisService["TaskAnalysisService<br/>app/services/"]
        CoreEngine["UnifiedAnalysisEngine<br/>core/"]
        AgentRegistry["BUILTIN_AGENTS<br/>core/agents/"]
    end

    NLQuery --> AssistantUI
    AssistantUI --> FastAPIApp
    FastAPIApp --> AnalysisService
    AnalysisService --> CoreEngine
    CoreEngine --> AgentRegistry
```
**Natural Language to Code Entity Mapping: Translating user prompts into structured analysis execution**

Sources: [README.md:13-24](), [docs/02-user-guide/user-manual-v3.0.md:104-111](), [app/main.py:16-30]()

Sources: [README.md:13-24](), [docs/02-user-guide/user-manual-v3.0.md:104-111]()

## System Architecture

The platform follows a modern layered architecture separating user touchpoints from execution runtimes and persistent storage [README.md:32-35](). 
- **Frontend Layer**: A Vue 3 Single Page Application (`frontend/`) managing views, state, and real-time Server-Sent Events (SSE) streams.
- **Backend Layer**: A FastAPI server (`app/`) exposing REST endpoints, routers, and background task orchestration [app/main.py:16-68]().
- **Platform & Core Layer**: The agent workflow engine and skill runtimes (`core/`), alongside the legacy graph engine (`tradingagents/`) [README.md:160-166]().
- **Persistence Layer**: MongoDB for persistent analytical reports, configurations, and tasks; Redis for caching, state management, and queuing [app/core/config.py:38-79]().

For deeper architectural specifics, layer interactions, and sequence flows, see [System Architecture](#1.2).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        StockPrompt["User Analysis Request<br/>'Evaluate stock 000001'"]
        ChatInterface["Assistant & UI Views<br/>frontend/src/views/"]
    end

    subgraph "CodeEntitySpace"
        APIRouter["FastAPI Routers<br/>app/routers/"]
        EngineService["UnifiedAnalysisService<br/>app/services/"]
        WorkflowEngine["Workflow Engine<br/>core/workflow/"]
        DataMgr["DataSourceManager<br/>core/data/"]
        StorageEngine["MongoDB & Redis<br/>app/core/database.py"]
    end

    StockPrompt --> ChatInterface
    ChatInterface --> APIRouter
    APIRouter --> EngineService
    EngineService --> WorkflowEngine
    WorkflowEngine --> DataMgr
    WorkflowEngine --> StorageEngine
```
**System Architecture Mapping: Connecting user-facing intent to backend workflow and storage entities**

Sources: [README.md:32-35](), [app/main.py:16-68](), [app/core/config.py:38-79]()

Sources: [README.md:32-35](), [app/main.py:16-68](), [app/core/config.py:38-79]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/analysis.py](app/routers/analysis.py)
- [app/routers/scheduler.py](app/routers/scheduler.py)
- [app/routers/workflows.py](app/routers/workflows.py)
- [app/services/analysis_service.py](app/services/analysis_service.py)
- [app/services/intelligent_assistant_service.py](app/services/intelligent_assistant_service.py)
- [app/services/progress/tracker.py](app/services/progress/tracker.py)
- [app/services/scheduler_service.py](app/services/scheduler_service.py)
- [app/services/simple_analysis_service.py](app/services/simple_analysis_service.py)
- [app/services/task_analysis_service.py](app/services/task_analysis_service.py)
- [app/services/unified_analysis_engine.py](app/services/unified_analysis_engine.py)
- [app/services/unified_analysis_service.py](app/services/unified_analysis_service.py)
- [app/services/workflow_growth_service.py](app/services/workflow_growth_service.py)
- [app/utils/report_formatter.py](app/utils/report_formatter.py)
- [app/utils/report_saver.py](app/utils/report_saver.py)
- [core/api/workflow_api.py](core/api/workflow_api.py)
- [core/tools/implementations/assistant_ops/data_sync_status.py](core/tools/implementations/assistant_ops/data_sync_status.py)
- [docs/02-user-guide/user-manual-v3.0.md](docs/02-user-guide/user-manual-v3.0.md)

</details>



## Purpose and Scope

This document details the core architectural capabilities of the TradingAgents-CN platform. It covers the technical implementation, data flows, key classes, and execution strategies for multi-agent workflows, multi-source data acquisition, LLM abstraction, screening, portfolio paper trading, trade review, and the intelligent assistant/skill runtime subsystems.

---

## 1. Multi-Agent Analysis and Workflow Orchestration

TradingAgents-CN implements a configurable multi-agent platform where analysis tasks are executed via `UnifiedAnalysisEngine` and `WorkflowEngine`. Rather than relying solely on a hardcoded graph, the engine resolves workflows dynamically via `AnalysisWorkflowRegistry` and `DefaultWorkflowProvider`.

### Execution Flow: Natural Language Space to Code Entity Space

The following diagram maps high-level analysis concepts to the underlying code entities handling workflow routing and task execution:

```mermaid
graph TB
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserReq[""User Analysis Request: Ticker + Depth""]
        TaskType[""Task Type: Stock / ETF / Position / Review""]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        Route[""app/routers/analysis.py: router""]
        TaskService[""app/services/task_analysis_service.py: TaskAnalysisService""]
        Engine[""app/services/unified_analysis_engine.py: UnifiedAnalysisEngine""]
        Registry[""app/services/workflow_registry.py: AnalysisWorkflowRegistry""]
        WorkflowEng[""core/workflow/engine.py: WorkflowEngine""]
        WorkflowProvider[""core/workflow/default_workflow_provider.py: DefaultWorkflowProvider""]
    end

    UserReq --> Route
    Route --> TaskService
    TaskService --> Engine
    Engine --> Registry
    Registry --> WorkflowProvider
    WorkflowProvider --> WorkflowEng
```

Sources: [app/routers/analysis.py:1-32](), [app/services/task_analysis_service.py:65-104](), [app/services/unified_analysis_engine.py:22-131]()

### Workflow Engine Architecture

`UnifiedAnalysisEngine` inspects the task parameters and determines whether to dispatch to the workflow engine (`WorkflowEngine`), a legacy graph, or a direct LLM call [app/services/unified_analysis_engine.py:133-185](). 

- **Workflow Resolution Priority**: 
  1. Explicit `workflow_id` passed in the task or request parameters.
  2. User's customized workflow configuration (`AnalysisWorkflowRegistry`).
  3. Default workflow provider mappings for stock analysis, ETF analysis, position analysis, or trade reviews.

Sources: [app/services/unified_analysis_engine.py:66-131](), [core/api/workflow_api.py:97-120]()

---

## 2. Multi-LLM Provider Integration

The LLM abstraction layer handles multiple model providers (DashScope, OpenAI-compatible, Google, DeepSeek, Anthropic, OpenRouter) and supports dynamic configuration persistence.

```mermaid
graph TB
    subgraph Natural_Language_Space ["Natural Language Space"]
        LLMConfigReq[""Model Selection & Thinking Effort Config""]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ConfigSvc[""app/services/simple_analysis_service.py: ConfigService""]
        UnifiedCfg[""app/core/unified_config.py: UnifiedConfig""]
        LLMClient[""core/llm: UnifiedLLMClient""]
        LLMModels[""core/llm/models.py: LLMConfig, Message, ToolCall""]
    end

    LLMConfigReq --> ConfigSvc
    ConfigSvc --> UnifiedCfg
    UnifiedCfg --> LLMClient
    LLMClient --> LLMModels
```

Sources: [app/services/simple_analysis_service.py:67-152](), [app/services/unified_analysis_service.py:90-134]()

- **Model Selection Strategy**: Separates execution into `quick_think_llm` (optimized for fast tool calling and data extraction in analyst stages) and `deep_think_llm` (optimized for deep reasoning, debate rounds, and portfolio synthesis).
- **Thinking Budget Integration**: Supports reasoning effort configurations (`research_depth` mapping to reasoning effort tiers such as `minimal`, `low`, `medium`, `high`, `xhigh`) for reasoning models [app/services/simple_analysis_service.py:38-47]().

Sources: [app/services/simple_analysis_service.py:38-47](), [app/services/unified_analysis_service.py:117-126]()

---

## 3. Multi-Source Data Management

Data acquisition is managed by `DataSourceManager`, which coordinates multiple financial data providers with automatic failover and priority ordering.

- **Market Detection**: `StockUtils.identify_stock_market()` inspects ticker patterns (e.g., 6-digit A-shares, `.HK` suffix for Hong Kong stocks, and alphanumeric tickers for US stocks) to route queries correctly [app/services/task_analysis_service.py:36-58]().
- **Caching Layer**: Utilizes a multi-tier cache (`market_quotes`, `stock_daily_quotes`, `stock_basic_info`) backed by MongoDB and Redis to minimize external API rate-limiting issues [app/services/simple_analysis_service.py:76-114]().

Sources: [app/services/task_analysis_service.py:31-58](), [app/services/simple_analysis_service.py:48-63]()

---

## 4. Screening, Portfolio, and Paper Trading

TradingAgents-CN includes robust support for quantitative screening, portfolio health checks, and simulated paper trading.

- **Stock Screening Services**: Enhanced screening and database-driven factor registries evaluate multi-factor models, value metrics, and technical signals.
- **Portfolio and Paper Trading**: `TaskAnalysisService` and the underlying portfolio tools manage account positions, balance sheets, and position-sizing agents to track real or simulated portfolios.

Sources: [app/services/task_analysis_service.py:65-144](), [docs/02-user-guide/user-manual-v3.0.md:33-37]()

---

## 5. Trade Review and Attribution

The trade review framework analyzes completed trades or historical ledger entries to supply feedback loops to agents.

- **TradeReviewService & Review Agents**: Evaluates timing analysis, position sizing, emotional/psychological bias, and performance attribution.
- **Review Summary Storage**: Persists review outcomes to structure agent learning loops and reporting dashboards.

Sources: [app/services/workflow_growth_service.py:67-116](), [docs/02-user-guide/user-manual-v3.0.md:37-38]()

---

## 6. Intelligent Assistant and Skill Runtime

The intelligent assistant architecture operates on an event-driven ReAct loop, empowering autonomous tool utilization across 20+ operational tools and external integrations.

### Intelligent Assistant Execution Architecture

```mermaid
graph TB
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserChat[""User Conversational Prompt / Research Query""]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        AssistantSvc[""app/services/intelligent_assistant_service.py""]
        ReplyGate[""core/assistant/reply_gate.py: ReplyGate""]
        Defense[""core/assistant/defense.py: _has_fabricated_tool_refs""]
        ToolReg[""core.tools: get_tool_registry()""]
        LLMCore[""core.llm: UnifiedLLMClient""]
    end

    UserChat --> AssistantSvc
    AssistantSvc --> ToolReg
    AssistantSvc --> LLMCore
    LLMCore --> ReplyGate
    ReplyGate --> Defense
```

Sources: [app/services/intelligent_assistant_service.py:1-88](), [core/api/workflow_api.py:1-35]()

- **Quality Guardrails**: `ReplyGate` and defense layers inspect assistant responses for fabricated tool references, unsourced figures, and traceability requirements [app/services/intelligent_assistant_service.py:42-88]().
- **Skill Runtime**: Enables the dynamic execution and generation of specialized financial APIs, custom tools, and MCP (Model Context Protocol) integrations.

Sources: [app/services/intelligent_assistant_service.py:1-88](), [docs/02-user-guide/user-manual-v3.0.md:38-48]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)
- [cli/__init__.py](cli/__init__.py)
- [core/agents/analyst.py](core/agents/analyst.py)
- [core/agents/assertion_executor.py](core/agents/assertion_executor.py)
- [core/agents/manager.py](core/agents/manager.py)
- [core/agents/researcher.py](core/agents/researcher.py)
- [core/agents/trader.py](core/agents/trader.py)
- [core/agents/universal.py](core/agents/universal.py)
- [core/workflow/builder.py](core/workflow/builder.py)
- [tradingagents/agents/__init__.py](tradingagents/agents/__init__.py)
- [tradingagents/core/__init__.py](tradingagents/core/__init__.py)
- [tradingagents/core/engine/__init__.py](tradingagents/core/engine/__init__.py)
- [tradingagents/core/engine/stock_analysis_engine.py](tradingagents/core/engine/stock_analysis_engine.py)
- [tradingagents/graph/__init__.py](tradingagents/graph/__init__.py)
- [tradingagents/graph/propagation.py](tradingagents/graph/propagation.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the TradingAgents-CN multi-agent LLM financial analysis platform architecture. The system is engineered using a layered architecture that cleanly separates the **Vue 3 Frontend**, **FastAPI Backend (`app/`)**, **Core Agent and Workflow Platform (`core/`)**, **Legacy Engine (`tradingagents/`)**, and **MongoDB/Redis Storage**.

For detailed information about specific subsystems:
- For agent definitions and execution, see [Agent System](#5)
- For workflow and tool orchestration, see [Workflow and Tool Platform](#17)
- For data acquisition and management, see [Data Management](#6)
- For configuration management, see [Configuration System](#7)

Sources: [app/main.py:1-40](), [app/core/config.py:1-50]()

---

## Layered System Architecture Overview

The TradingAgents-CN codebase is structured into five distinct horizontal and vertical layers, ensuring modularity, extensibility, and separation of concerns between web presentation, asynchronous API routing, graph-based agent orchestration, legacy compatibility adapters, and high-performance persistence stores.

### Layered Architecture & Code Entity Mapping

```mermaid
graph TB
    subgraph "Presentation Layer (Code Entity Space)"
        VueApp["Vue 3 Single Page Application<br/>(frontend/src/App.vue)"]
        Views["View Modules<br/>(frontend/src/views/)"]
        PiniaStores["Pinia Stores<br/>(frontend/src/stores/)"]
    end

    subgraph "API & Backend Layer (app/)"
        FastAPIApp["FastAPI Entry Point<br/>(app/main.py)"]
        Routers["API Router Registry<br/>(app/router_registry.py)"]
        Services["Business Services<br/>(app/services/)"]
        Workers["Background Workers<br/>(app/worker/)"]
    end

    subgraph "Core Platform Layer (core/)"
        WorkflowBuilder["LangGraph Workflow Builder<br/>(core/workflow/builder.py)"]
        AgentBases["Agent Base Classes<br/>(core/agents/base.py, analyst.py, researcher.py, manager.py)"]
        AssertionExec["Assertion & Trace Engine<br/>(core/agents/assertion_executor.py)"]
    end

    subgraph "Legacy Engine Layer (tradingagents/)"
        StockEngine["Stock Analysis Engine<br/>(tradingagents/core/engine/stock_analysis_engine.py)"]
        LegacyGraph["Legacy Graph Pipeline<br/>(tradingagents/graph/)"]
    end

    subgraph "Storage & Persistence Layer"
        MongoDB[("MongoDB Database<br/>(app/core/database.py)<br/>collections: analysis_reports, system_configs")]
        RedisStore[("Redis Cache & Broker<br/>(app/core/config.py)<br/>sessions, queues, pubsub")]
    end

    VueApp --> Views
    Views --> PiniaStores
    PiniaStores --> FastAPIApp
    FastAPIApp --> Routers
    Routers --> Services
    Services --> WorkflowBuilder
    Services --> StockEngine
    WorkflowBuilder --> AgentBases
    AgentBases --> AssertionExec
    StockEngine --> LegacyGraph
    Services --> MongoDB
    Services --> RedisStore
    Workers --> MongoDB
```

Sources: [app/main.py:1-67](), [core/workflow/builder.py:1-50](), [tradingagents/core/engine/stock_analysis_engine.py:1-75](), [app/core/config.py:38-80]()

---

## 1. Presentation Layer: Vue 3 Frontend

The presentation layer is implemented as a modern single-page application (SPA) using **Vue 3**, Pinia for state management, and Vue Router under `frontend/`. It communicates exclusively with the FastAPI backend via RESTful APIs and Server-Sent Events (SSE).

- **Root & Router**: `frontend/src/App.vue` serves as the root application container, managing global layouts, authentication tokens, and theme providers.
- **Views & Components**: Specialized view modules handle stock details (`Stocks/Detail.vue`), workflow configuration, task monitoring, and the intelligent assistant chat interface (`Assistant/index.vue`).
- **State & API Clients**: Pinia stores handle client-side caching, user sessions, and reactive task progress updates streamed from backend worker queues.

Sources: [app/main.py:28-35]()

---

## 2. API and Service Backend (`app/`)

The backend is built on **FastAPI** (`app/main.py`), providing high-performance asynchronous request handling, middleware security, and background task management.

### FastAPI Application Lifecycle and Routers

```mermaid
graph LR
    subgraph "FastAPI Entry (app/main.py)"
        Lifespan["asynccontextmanager(lifespan)<br/>Initializes DB & APScheduler"]
        Middleware["Middleware Stack<br/>(CORSMiddleware, OperationLogMiddleware)"]
        Registry["register_routers(app)<br/>Mounts 58+ API Router Modules"]
    end

    subgraph "Core Backend Services (app/services/)"
        AnalysisSvc["Analysis Services<br/>Task Creation & Execution"]
        ConfigSvc["Config Service<br/>UnifiedConfigManager"]
        SyncSvc["Sync Services<br/>MultiSourceBasicsSyncService"]
    end

    subgraph "Scheduler & Workers (app/worker/)"
        APScheduler["AsyncIOScheduler<br/>(apscheduler)"]
        TushareWorker["tushare_sync_service.py"]
        AkshareWorker["akshare_sync_service.py"]
        BaoStockWorker["baostock_sync_service.py"]
    end

    Lifespan --> Middleware
    Middleware --> Registry
    Registry --> AnalysisSvc
    Registry --> ConfigSvc
    Registry --> SyncSvc
    Lifespan --> APScheduler
    APScheduler --> TushareWorker
    APScheduler --> AkshareWorker
    APScheduler --> BaoStockWorker
```

- **Application Bootstrap**: `app/main.py` defines the FastAPI app lifespan [app/main.py:25-35](), which initializes MongoDB connection pools, registers middleware (CORS, TrustedHost, `OperationLogMiddleware`), and launches background synchronization schedulers using `apscheduler` [app/main.py:16-66]().
- **Configuration Management**: Settings are managed via Pydantic `Settings` in `app/core/config.py`, enforcing environment variable validation and secure defaults for MongoDB, Redis, and JWT authentication [app/core/config.py:23-93]().

Sources: [app/main.py:16-67](), [app/core/config.py:23-93]()

---

## 3. Core Platform Layer (`core/`)

The `core/` package contains the modern LangGraph-based workflow engine, agent plugin registry, memory systems, and execution validators.

### Workflow and Agent Execution Architecture

```mermaid
graph TB
    subgraph "Workflow Platform (core/workflow/)"
        Builder["WorkflowBuilder<br/>(core/workflow/builder.py)<br/>Builds LangGraph StateGraph"]
        DebateReflect["_trigger_debate_reflection()<br/>Extracts history & writes to memory"]
    end

    subgraph "Agent Architecture (core/agents/)"
        Base["BaseAgent<br/>(core/agents/base.py)"]
        Analyst["AnalystAgent<br/>(core/agents/analyst.py)<br/>Tool-calling loop"]
        Researcher["ResearcherAgent<br/>(core/agents/researcher.py)<br/>Report synthesis"]
        Manager["ManagerAgent<br/>(core/agents/manager.py)<br/>Debate moderation"]
        Trader["TraderAgent<br/>(core/agents/trader.py)<br/>Trading plan aggregation"]
    end

    subgraph "Verification & Tracing"
        AssertionExec["AssertionExecutor<br/>(core/agents/assertion_executor.py)<br/>Validates constraints & rules"]
    end

    Builder --> Analyst
    Builder --> Researcher
    Builder --> Manager
    Builder --> Trader
    Analyst --> Base
    Researcher --> Base
    Manager --> Base
    Trader --> Base
    Manager --> AssertionExec
    Manager --> DebateReflect
```

- **Workflow Builder**: `core/workflow/builder.py` translates declarative `WorkflowDefinition` schemas into executable LangGraph state machines, handling conditional edges, tool nodes, and post-debate reflection triggers (`_trigger_debate_reflection`) [core/workflow/builder.py:40-60]().
- **Agent Hierarchy**: 
  - `AnalystAgent` (`core/agents/analyst.py`) executes tool-calling loops to fetch raw market data, financials, and news before generating structured analytical reports [core/agents/analyst.py:21-45]().
  - `ResearcherAgent` (`core/agents/researcher.py`) synthesizes multi-analyst findings into bull/bear viewpoints [core/agents/researcher.py:20-42]().
  - `ManagerAgent` (`core/agents/manager.py`) moderates investment and risk debates, enforcing constraint assertions via `AssertionExecutor` [core/agents/manager.py:32-55](), [core/agents/assertion_executor.py:67-80]().
  - `TraderAgent` (`core/agents/trader.py`) aggregates research conclusions into actionable trading observation plans [core/agents/trader.py:32-53]().

Sources: [core/workflow/builder.py:40-160](), [core/agents/analyst.py:21-45](), [core/agents/researcher.py:20-42](), [core/agents/manager.py:32-55](), [core/agents/trader.py:32-53](), [core/agents/assertion_executor.py:67-80]()

---

## 4. Legacy Engine Layer (`tradingagents/`)

The `tradingagents/` package provides backward-compatible support and foundational execution engines from earlier versions of the platform.

- **Stock Analysis Engine**: `tradingagents/core/engine/stock_analysis_engine.py` implements `StockAnalysisEngine`, coordinating sequential analysis phases (`AnalysisPhase`: data collection, analysts, research debate, trade decision, and risk assessment) [tradingagents/core/engine/stock_analysis_engine.py:29-68]().
- **Module Exports**: `tradingagents/core/engine/__init__.py` exposes data contracts (`DataLayer`, `AgentDataContract`), analysis contexts (`AnalysisContext`), and validators for legacy integration workflows [tradingagents/core/engine/__init__.py:13-39]().

Sources: [tradingagents/core/engine/stock_analysis_engine.py:29-68](), [tradingagents/core/engine/__init__.py:13-39]()

---

## 5. Storage and Persistence Layer

Persistence is handled by **MongoDB** and **Redis**, configured via environment settings.

- **MongoDB**: Used for durable storage of task metadata, analysis reports (`analysis_reports` collection), system configurations (`system_configs` collection), stock basics, and historical quotes. Connection parameters are governed by `MONGODB_HOST`, `MONGODB_PORT`, and `MONGODB_DATABASE` [app/core/config.py:38-64]().
- **Redis**: Used for high-speed caching, distributed locking, task queue brokerage, and real-time session tracking, configured via `REDIS_HOST`, `REDIS_PORT`, and `REDIS_DB` [app/core/config.py:65-80]().

Sources: [app/core/config.py:38-80](), [.env.example:14-34]()

---

## Sources
- [app/main.py:1-67]()
- [app/core/config.py:23-93]()
- [core/workflow/builder.py:40-160]()
- [core/agents/analyst.py:21-45]()
- [core/agents/researcher.py:20-42]()
- [core/agents/manager.py:32-55]()
- [core/agents/trader.py:32-53]()
- [core/agents/assertion_executor.py:67-80]()
- [tradingagents/core/engine/stock_analysis_engine.py:29-68]()
- [tradingagents/core/engine/__init__.py:13-39]()
- [.env.example:14-34]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)

</details>



This page provides a high-level overview of the setup and configuration pathways for the TradingAgents-CN platform. As a parent page, it summarizes the primary onboarding steps—installation, configuration, and quick start execution—while pointing to dedicated child pages for deep technical instructions.

For detailed installation procedures and dependency management, refer to [Installation](#2.1). For comprehensive environment variable and configuration reference, see [Configuration Guide](#2.2). For running your first analysis workflows via different interfaces, consult [Quick Start Examples](#2.3).

## Setup & Configuration Overview

TradingAgents-CN combines a FastAPI backend (`app/main.py`), a Vue 3 frontend interface, and a multi-agent orchestration engine. Getting started involves preparing your environment file, resolving dependencies, and launching the services either via Docker or manual local execution.

Setup and configuration flow relies on mapping environment properties from `.env.example` into the Pydantic `Settings` model defined in `app/core/config.py`, which then initializes the backend application in `app/main.py`.

```mermaid
flowchart TD
    A["Environment Template<br/>.env.example"] -->|Copy & Edit| B["Runtime Settings<br/>app/core/config.py"]
    B -->|Configuration Values| C["Application Initialization<br/>app/main.py"]
    C -->|Database Connection| D["MongoDB & Redis<br/>app/core/database.py"]
```
Sources: [.env.example:1-50](), [app/core/config.py:23-64](), [app/main.py:16-30]()

---

## 2.1 Installation

TradingAgents-CN supports both containerized Docker deployments and native local installations. Dependency definitions are managed via standard packaging specifications (`pyproject.toml` and `requirements.txt`), ensuring robust builds for both backend services and frontend applications.

For step-by-step instructions on Docker Compose setups, Python virtual environments, database initialization, and starting scripts, see [Installation](#2.1).

```mermaid
flowchart LR
    subgraph "Execution Environments"
        A1["Docker Compose"] -->|Build Containers| B["FastAPI Backend<br/>app/main.py"]
        A2["Local Python<br/>pyproject.toml"] -->|pip install -e .| B
    end
    B -->|API Routing| C["Vue Frontend<br/>frontend/"]
    B -->|Task Processing| D["Worker Services<br/>app/worker/"]
```
Sources: [app/main.py:1-68](), [.env.example:1-35]()

---

## 2.2 Configuration Guide

The platform uses a centralized configuration system defined in `app/core/config.py` which reads from environment files modeled after `.env.example`. Key configuration domains include:
- **Database Connections**: MongoDB (`MONGODB_HOST`, `MONGODB_PORT`, `MONGODB_DATABASE`) and Redis (`REDIS_HOST`, `REDIS_PORT`) configuration [app/core/config.py:38-80]().
- **Security Settings**: JWT secret tokens (`JWT_SECRET`), CSRF protection (`CSRF_SECRET`), and admin credentials [app/core/config.py:81-86](), [app/core/config.py:132-136]().
- **API Keys**: LLM provider tokens (DeepSeek, DashScope, OpenAI) and Chinese stock data source keys (Tushare, AKShare) [.env.example:78-117]().

For detailed instructions on configuring multi-tier settings, proxy routing, and data source priorities, see [Configuration Guide](#2.2).

Sources: [.env.example:1-218](), [app/core/config.py:23-183]()

---

## 2.3 Quick Start Examples

Once installed and configured, you can execute your first stock analysis task using multiple interfaces:
- **Command Line Interface**: Running inspection or analysis commands via `cli/main.py`.
- **Web User Interface**: Interacting with the Vue 3 frontend for real-time progress monitoring and stock detail views.
- **REST API**: Submitting analysis tasks directly to FastAPI endpoints exposed under `app/main.py`.

For concrete walkthroughs of running your first analysis and validating your setup, see [Quick Start Examples](#2.3).

Sources: [app/main.py:16-32]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)
- [skills/ifind-repilot-finance-data-search/scripts/fetch_data.py](skills/ifind-repilot-finance-data-search/scripts/fetch_data.py)
- [skills/ifind-repilot-news-search/scripts/fetch_data.py](skills/ifind-repilot-news-search/scripts/fetch_data.py)
- [start_dev.py](start_dev.py)
- [tests/demo_fallback_system.py](tests/demo_fallback_system.py)
- [tests/test_all_analysts_hk_fix.py](tests/test_all_analysts_hk_fix.py)
- [tests/test_vscode_config.py](tests/test_vscode_config.py)

</details>



This page provides comprehensive technical documentation for installing and setting up TradingAgents-CN. It covers Docker container deployment, local source installation, dependency management (`requirements.txt`, `pyproject.toml`), frontend build workflows, and startup orchestration (`start_dev.py`, `app/main.py`). For configuration details after installation, see [Configuration Guide](#2.2). For running your first analysis, see [Quick Start Examples](#2.3).

Sources: `start_dev.py:1-25`, `app/main.py:1-35`, `.env.example:1-45`

---

## Deployment Approaches and Architecture Mapping

TradingAgents-CN supports both containerized Docker Compose setups and local python virtual environment executions. The following diagram illustrates the relationship between operational deployment options and their corresponding codebase entities.

Title: "Deployment Architecture to Code Entity Mapping"
```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        Docker["Docker Container Deployment"]
        LocalDev["Local Developer Startup"]
    end

    subgraph CodeSpace["Code Entity Space"]
        Compose["docker-compose.yml"]
        StartScript["start_dev.py"]
        BackendApp["app/main.py"]
        SettingsMod["app/core/config.py"]
    end

    Docker --> Compose
    LocalDev --> StartScript
    StartScript --> BackendApp
    BackendApp --> SettingsMod

    style NaturalLanguage fill:#ffffff,stroke:#000000,stroke-width:1px
    style CodeSpace fill:#ffffff,stroke:#000000,stroke-width:1px
    style Docker fill:#ffffff,stroke:#000000,stroke-width:1px
    style LocalDev fill:#ffffff,stroke:#000000,stroke-width:1px
    style Compose fill:#ffffff,stroke:#000000,stroke-width:1px
    style StartScript fill:#ffffff,stroke:#000000,stroke-width:1px
    style BackendApp fill:#ffffff,stroke:#000000,stroke-width:1px
    style SettingsMod fill:#ffffff,stroke:#000000,stroke-width:1px
```

Sources: `start_dev.py:1-55`, `app/main.py:16-35`, `app/core/config.py:23-50`

---

## Python Dependencies (`requirements.txt` and `pyproject.toml`)

The Python dependency management relies on `pyproject.toml` for packaging definitions and locked dependency files for reproducible builds.

| Dependency File | Scope / Purpose | Code Reference |
|-----------------|-----------------|----------------|
| `pyproject.toml` | Core package metadata, build system requirements, and entry points | `pyproject.toml` |
| `requirements.txt` / `requirements-lock.txt` | Pinned Python packages for robust environment replication | `requirements-lock.txt` |

### Virtual Environment and Package Installation
```bash
# Create python virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install package in editable mode with standard dependencies
pip install -e .

# Alternatively, install pinned dependencies
pip install -r requirements-lock.txt
```

Sources: `tests/test_vscode_config.py:14-39`, `tests/test_vscode_config.py:117-146`

---

## Frontend Build and Integration

The user interface is built as a Vue 3 single-page application located in the `frontend/` directory. It communicates with the FastAPI backend initialized in `app/main.py`.

Title: "Frontend Compilation and FastAPI Integration"
```mermaid
graph LR
    subgraph FrontendSpace["Frontend Workspace"]
        VueViews["frontend/src/views"]
        BuildCommand["npm run build"]
    end

    subgraph BackendSpace["FastAPI Application"]
        FastAPIEntry["app/main.py"]
        RouterRegistry["app/router_registry.py"]
    end

    VueViews -->|"Static Bundles"| BuildCommand
    BuildCommand -->|"Served by"| FastAPIEntry
    FastAPIEntry --> RouterRegistry

    style FrontendSpace fill:#ffffff,stroke:#000000,stroke-width:1px
    style BackendSpace fill:#ffffff,stroke:#000000,stroke-width:1px
    style VueViews fill:#ffffff,stroke:#000000,stroke-width:1px
    style BuildCommand fill:#ffffff,stroke:#000000,stroke-width:1px
    style FastAPIEntry fill:#ffffff,stroke:#000000,stroke-width:1px
    style RouterRegistry fill:#ffffff,stroke:#000000,stroke-width:1px
```

### Frontend Build Instructions
```bash
cd frontend
npm install
npm run build
```

Sources: `app/main.py:16-32`, `app/core/config.py:28-35`

---

## Start Scripts and Backend Execution

Local development and orchestration are managed via `start_dev.py`, which resolves the appropriate Python runtime executable, sets UTF-8 environment variables, and concurrently launches the FastAPI backend and background workers.

```python
# Launching backend and worker via start_dev.py
python start_dev.py --port 8000
```

The script locates the backend entry point at `app/main.py` and worker entry point at `app/worker/__main__.py` [start_dev.py:71-73]().

Sources: `start_dev.py:27-120`, `app/main.py:16-56`

---

# Page: Configuration Guide

# Configuration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)
- [config/agent_base_classes_example.yaml](config/agent_base_classes_example.yaml)
- [config/post_processors_example.yaml](config/post_processors_example.yaml)
- [config/workflow_with_post_processing_example.yaml](config/workflow_with_post_processing_example.yaml)
- [core/agents/post_processors/report_saver.py](core/agents/post_processors/report_saver.py)
- [tests/quick_test.py](tests/quick_test.py)
- [tests/simple_env_test.py](tests/simple_env_test.py)
- [tests/test_data_sources_comprehensive.py](tests/test_data_sources_comprehensive.py)
- [tests/test_data_sources_simple.py](tests/test_data_sources_simple.py)
- [tests/test_env_config.py](tests/test_env_config.py)
- [tests/test_final_config.py](tests/test_final_config.py)
- [tests/test_mongodb_utils.py](tests/test_mongodb_utils.py)
- [tests/test_smart_system.py](tests/test_smart_system.py)
- [tests/verify_config.py](tests/verify_config.py)
- [tradingagents/config/database_config.py](tradingagents/config/database_config.py)
- [tradingagents/config/mongodb_utils.py](tradingagents/config/mongodb_utils.py)

</details>



This page explains how to configure TradingAgents-CN through environment variables, configuration files, and the Web UI. Configuration controls LLM providers, data sources, databases, and system behavior.

**Scope**: This guide covers initial setup, environment variables, API keys, and runtime configuration management. For deployment-specific configuration, see [Deployment](#12). For advanced configuration topics like hot-reloading and configuration architecture, see [Runtime Configuration Updates](#7.4).

---

## Configuration Architecture Overview

TradingAgents-CN uses a **three-tier configuration system** with priority-based merging:

```mermaid
graph TB
    subgraph "Configuration Sources (Priority Order)"
        A["MongoDB<br/>system_configs collection<br/>Priority: 3 (Highest)"]
        B["Environment Variables<br/>.env / .env.docker<br/>Priority: 2"]
        C["Code Defaults<br/>app/core/config.py<br/>Priority: 1 (Lowest)"]
    end
    
    subgraph "Configuration Manager"
        D["UnifiedConfigManager<br/>app/core/unified_config.py"]
        E["ConfigService<br/>app/services/config_service.py"]
        F["Settings (Pydantic)<br/>app/core/config.py"]
    end
    
    subgraph "Configuration Bridge"
        G["config_bridge.py<br/>Syncs DB → ENV for tradingagents"]
    end
    
    subgraph "Consumer Applications"
        H["FastAPI Backend<br/>app/main.py"]
        I["TradingAgentsGraph<br/>Core Analysis Engine"]
        J["CLI Application<br/>cli/main.py"]
        K["Streamlit App<br/>web/app.py"]
    end
    
    A -->|"Read/Write"| E
    B -->|"Load on startup"| F
    C -->|"Fallback defaults"| F
    
    E -->|"Merge with priority"| D
    F -->|"Base settings"| D
    D -->|"Unified config"| G
    
    G -->|"Bridge to ENV"| I
    D --> H
    D --> J
    D --> K
    F --> H
```

**Sources**: [app/core/unified_config.py:1-20](), [app/core/config.py:22-183](), [app/services/config_service.py:1-100]()

---

## Configuration Priority Rules

| Priority | Source | Use Case | Modifiable at Runtime |
|----------|--------|----------|----------------------|
| **3 (Highest)** | MongoDB `system_configs` | Runtime operational settings, LLM/data source configs | ✅ Yes (via Web UI) |
| **2** | Environment Variables (`.env`) | Infrastructure settings, API keys, sensitive data | ❌ No (requires restart) |
| **1 (Lowest)** | Code Defaults | Development fallbacks | ❌ No (hardcoded) |

**Key Design Principle**: 
- **Sensitive credentials** (API keys, passwords) → Environment variables only (never stored in MongoDB)
- **Operational parameters** (priorities, timeouts, feature flags) → MongoDB (hot-reloadable)
- **Infrastructure settings** (database hosts, ports) → Environment variables

**Sources**: [app/services/config_service.py:1-100](), [app/core/config.py:149-150]()

---

## Environment Variables Configuration

### Creating the .env File

1. **Copy the example file**:
   ```bash
   cp .env.example .env
   ```

2. **Edit with your settings**:
   ```bash
   nano .env  # or your preferred editor
   ```

3. **Never commit `.env` to Git** (already in `.gitignore`)

### Required Configuration Sections

```mermaid
graph LR
    A[".env File"] --> B["Database Configuration<br/>(MongoDB, Redis)"]
    A --> C["Security Configuration<br/>(JWT, CSRF)"]
    A --> D["LLM API Keys<br/>(Required)"]
    A --> E["Data Source API Keys<br/>(Optional)"]
    A --> F["System Settings<br/>(Logging, Timeouts)"]
    A --> G["Proxy Configuration<br/>(Optional)"]
```

**Sources**: [.env.example:1-218]()

---

## Database Configuration (Required)

Configure MongoDB and Redis connections:

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `MONGODB_HOST` | MongoDB server hostname | `localhost` | ✅ |
| `MONGODB_PORT` | MongoDB port | `27017` | ✅ |
| `MONGODB_USERNAME` | MongoDB username | `admin` | ✅ |
| `MONGODB_PASSWORD` | MongoDB password | - | ✅ |
| `MONGODB_DATABASE` | Database name | `tradingagents` | ✅ |
| `MONGODB_AUTH_SOURCE` | Authentication database | `admin` | ✅ |
| `REDIS_HOST` | Redis server hostname | `localhost` | ✅ |
| `REDIS_PORT` | Redis port | `6379` | ✅ |
| `REDIS_PASSWORD` | Redis password | - | ✅ |
| `REDIS_DB` | Redis database number | `0` | ✅ |

**Example Configuration**:
```ini
# MongoDB Configuration
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_USERNAME=admin
MONGODB_PASSWORD=tradingagents123
MONGODB_DATABASE=tradingagents
MONGODB_AUTH_SOURCE=admin

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=tradingagents123
REDIS_DB=0
```

**Docker Environment**: For Docker deployments, use service names instead of `localhost`:
```ini
MONGODB_HOST=mongodb
REDIS_HOST=redis
```

**Sources**: [.env.example:14-34](), [app/core/config.py:38-72]()

---

## Security Configuration (Required)

Configure JWT authentication and CSRF protection:

| Variable | Description | Default | Security Impact |
|----------|-------------|---------|-----------------|
| `JWT_SECRET` | Secret key for JWT token signing | `change-me-in-production` | 🔴 **Critical** |
| `JWT_ALGORITHM` | JWT signing algorithm | `HS256` | Medium |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime | `60` | Low |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token lifetime | `30` | Medium |
| `CSRF_SECRET` | CSRF protection secret | `change-me-csrf-secret` | High |

**⚠️ Production Security Requirements**:
1. **Generate strong random secrets**:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **Never use default secrets in production**

3. **Rotate secrets periodically** (every 90 days recommended)

**Example**:
```ini
JWT_SECRET=8xKwYz9TnP_QRvWqJc2MfLg7HuZsAb1dEkNpOtXyVm4i
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=30
CSRF_SECRET=3mGhKp6LqYwZx8RtNvCjFb2DsSaUe9Xo
```

**Sources**: [.env.example:35-57](), [app/core/config.py:81-86]()

---

## LLM Provider API Keys (Required)

At least **one LLM provider** must be configured for the system to perform AI analysis.

### Recommended Providers

```mermaid
graph TB
    A["LLM Provider Selection"] --> B{"Budget Priority"}
    B -->|"Cost-Effective"| C["DeepSeek V3<br/>High performance"]
    B -->|"Domestic Stable"| D["DashScope (Qwen)<br/>Alibaba Cloud<br/>Chinese optimized"]
    B -->|"International"| E["OpenAI GPT-4<br/>Best quality"]
    
    C --> F["DEEPSEEK_API_KEY"]
    D --> G["DASHSCOPE_API_KEY"]
    E --> H["OPENAI_API_KEY"]
```

### Configuration Table

| Provider | Variable | Get API Key | Cost | Features |
|----------|----------|-------------|------|----------|
| **DeepSeek** 🌟 | `DEEPSEEK_API_KEY` | [platform.deepseek.com](https://platform.deepseek.com/) | Competitive | Tool calling, fast response |
| **DashScope (Qwen)** 🇨🇳 | `DASHSCOPE_API_KEY` | [dashscope.aliyun.com](https://dashscope.aliyun.com/) | Variable | Chinese optimized, Alibaba Cloud |
| **OpenAI** | `OPENAI_API_KEY` | [platform.openai.com](https://platform.openai.com/) | Variable | GPT-4, GPT-3.5 |
| **Google AI** | `GOOGLE_API_KEY` | [ai.google.dev](https://ai.google.dev/) | Free tier | Gemini Pro, large context |
| **Anthropic** | `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com/) | Variable | Claude models |

### Aggregator Platforms (Recommended)

Access multiple models with a single API key:

| Platform | Variable | Benefits |
|----------|----------|----------|
| **302.AI** 🇨🇳 | `AI302_API_KEY` | Domestic access, supports OpenAI/Claude/Gemini |
| **OpenRouter** | `OPENROUTER_API_KEY` | 50+ models, some free |
| **One API / New API** | `ONEAPI_API_KEY`, `ONEAPI_BASE_URL` | Self-hosted aggregation |

**Example Configuration**:
```ini
# Recommended: DeepSeek (high performance, low cost)
DEEPSEEK_API_KEY=sk-1234567890abcdef1234567890abcdef
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_ENABLED=true

# Alternative: DashScope (Chinese optimized)
DASHSCOPE_API_KEY=sk-0123456789abcdef0123456789abcdef

# Aggregator: 302.AI (access multiple models)
AI302_API_KEY=sk-302ai-1234567890abcdef1234567890
```

**Sources**: [.env.example:78-193]()

---

## Data Source API Keys (Optional but Recommended)

### A-Share Data Sources

| Provider | Variable | Get API Key | Cost | Coverage |
|----------|----------|-------------|------|----------|
| **AKShare** 🌟 | *None required* | Free | Free | A-share, real-time quotes |
| **Tushare** | `TUSHARE_TOKEN` | [tushare.pro](https://tushare.pro/weborder/#/login?reg=tacn) | Free tier / Paid | A-share, comprehensive data |
| **BaoStock** | *None required* | Free | Free | A-share, historical data |

### International Data Sources

| Provider | Variable | Get API Key | Cost | Coverage |
|----------|----------|-------------|------|----------|
| **Yahoo Finance** | *None required* | Free | Free | US, HK, global markets |
| **Finnhub** | `FINNHUB_API_KEY` | [finnhub.io](https://finnhub.io/) | Free tier available | US stocks, comprehensive |

**Example Configuration**:
```ini
# Recommended for A-share: Tushare (professional data)
TUSHARE_TOKEN=your_tushare_token_here
TUSHARE_ENABLED=false

# Default free source (no key needed)
DEFAULT_CHINA_DATA_SOURCE=akshare

# US stocks: Finnhub
FINNHUB_API_KEY=your_finnhub_api_key_here
```

**Sources**: [.env.example:93-117](), [app/core/config.py:138-140]()

---

## System Settings Configuration

### Application Settings

| Variable | Description | Default | Impact |
|----------|-------------|---------|--------|
| `HOST` | FastAPI bind address | `0.0.0.0` | Network access |
| `PORT` | FastAPI port | `8000` | Service endpoint |
| `DEBUG` | Debug mode | `true` | Logging verbosity, API docs |
| `LOG_LEVEL` | Logging level | `INFO` | Log output detail |

### Performance Settings

| Variable | Description | Default | Tuning |
|----------|-------------|---------|--------|
| `CACHE_TTL` | Cache expiration (seconds) | `3600` | Higher = less API calls |
| `QUEUE_MAX_SIZE` | Max analysis queue size | `10000` | Higher = more memory |
| `GLOBAL_CONCURRENT_LIMIT` | Max concurrent analyses | `50` | Higher = more CPU/memory |
| `DEFAULT_USER_CONCURRENT_LIMIT` | Per-user concurrent limit | `3` | Rate limiting |

**Example Configuration**:
```ini
# Application
HOST=0.0.0.0
PORT=8000
DEBUG=false
LOG_LEVEL=INFO

# Performance
CACHE_TTL=3600
GLOBAL_CONCURRENT_LIMIT=50
DEFAULT_USER_CONCURRENT_LIMIT=3
```

**Sources**: [app/core/config.py:23-111]()

---

## Proxy Configuration (Optional)

Configure HTTP/HTTPS proxy for accessing international services while bypassing domestic sources:

```ini
# Proxy for international services (Google AI, OpenAI)
#HTTP_PROXY=http://127.0.0.1:7890
#HTTPS_PROXY=http://127.0.0.1:7890

# Bypass proxy for domestic data sources
NO_PROXY=localhost,127.0.0.1,eastmoney.com,push2.eastmoney.com,82.push2.eastmoney.com,82.push2delay.eastmoney.com,gtimg.cn,sinaimg.cn,api.tushare.pro,baostock.com
```

**⚠️ Windows Limitations**: Windows does not support wildcard patterns in `NO_PROXY`. Use complete domain names.

**Sources**: [.env.example:58-66](), [app/core/config.py:112-122]()

---

## Configuration Validation

### Automatic Validation on Startup

The system evaluates connection properties and logs configuration summaries via `app/main.py` (`_print_config_summary`) [app/main.py:94-174]().

### Manual Validation via CLI

```bash
# Check configuration and run tests via test scripts
python tests/test_env_config.py
python tests/test_data_sources_simple.py
```

**Sources**: [app/main.py:94-174](), [tests/test_env_config.py:1-40]()

---

## Configuration Hot-Reload & Architecture

Runtime settings and database-backed configurations are managed through `app/core/unified_config.py` and `app/core/config.py`. 

### Configuration Files Reference

| File | Purpose | Format | Editable at Runtime |
|------|---------|--------|---------------------|
| `.env` | Environment variables | INI-style | ❌ No (restart required) |
| `.env.example` | Template for environment variables | INI-style | ❌ No |
| `config/agent_base_classes_example.yaml` | Agent base classes configuration template | YAML | ⚠️ Yes |
| `config/workflow_with_post_processing_example.yaml` | Workflow post-processing example | YAML | ⚠️ Yes |

**Sources**: [app/core/config.py:1-183](), [core/agents/post_processors/report_saver.py:1-50]()

---

## Troubleshooting Configuration Issues

### Issue: "No LLM configured" Error

**Symptom**: System starts but shows warning about missing LLM configuration

**Solution**:
1. Add at least one LLM API key to `.env`:
   ```ini
   DEEPSEEK_API_KEY=sk-your-actual-key
   DEEPSEEK_ENABLED=true
   ```
2. Restart the application

### Issue: Database Connection Failed

**Symptom**: Application fails to start with MongoDB/Redis connection errors

**Solution**:
1. Verify database services are running via Docker or locally.
2. Check connection settings in `.env`:
   ```ini
   MONGODB_HOST=localhost
   REDIS_HOST=localhost
   ```

### Issue: Configuration Changes Not Applied

**Symptom**: Changes to `.env` not taking effect

**Solution**:
1. Restart the application (environment variables require restart).
2. Ensure variable names match `app/core/config.py` definitions.

**Sources**: [app/core/config.py:23-111](), [tests/test_env_config.py:1-70]()

---

## Security Best Practices

### 1. Never Commit Secrets

Ensure `.env` is in `.gitignore` and never check in tokens or passwords.

### 2. Use Strong Secrets

Generate cryptographically secure secrets:
```bash
# Generate JWT secret
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 3. Restrict File Permissions

Protect your `.env` file locally using file system access permissions (`chmod 600 .env`).

**Sources**: [.env.example:1-11](), [app/core/config.py:81-86]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/ModelConfig.vue](frontend/src/components/ModelConfig.vue)
- [frontend/src/views/Analysis/SingleAnalysis.vue](frontend/src/views/Analysis/SingleAnalysis.vue)
- [frontend/src/views/Favorites/index.vue](frontend/src/views/Favorites/index.vue)
- [frontend/src/views/Reports/ReportDetail.vue](frontend/src/views/Reports/ReportDetail.vue)
- [frontend/src/views/Stocks/Detail.vue](frontend/src/views/Stocks/Detail.vue)
- [tests/test_api_analysis.py](tests/test_api_analysis.py)
- [tests/test_api_format.py](tests/test_api_format.py)
- [tests/test_decision_data.py](tests/test_decision_data.py)
- [tests/test_existing_results.py](tests/test_existing_results.py)
- [tests/test_fixed_analysis.py](tests/test_fixed_analysis.py)
- [tests/test_mongodb_save.py](tests/test_mongodb_save.py)
- [tests/test_progress_steps.py](tests/test_progress_steps.py)
- [tests/test_reports_fix.py](tests/test_reports_fix.py)

</details>



## Purpose and Scope

This page provides practical, runnable examples to perform your first stock analysis using TradingAgents-CN. It covers three primary entry points: the Command Line Interface (CLI), the Vue 3 Web UI, and the FastAPI REST API. Each example demonstrates a complete analysis workflow from task initialization to viewing generated reports and tracking execution progress.

**Related pages**: For installation, see [2.1](); for configuration, see [2.2](); for CLI implementation, see [3.1](); for frontend structure, see [3.2](); for REST API endpoints, see [14.1]().

---

## Overview: Three Entry Points

TradingAgents-CN exposes three distinct user interfaces and integration surfaces to trigger and monitor multi-agent stock analyses.

```mermaid
graph TB
    User[""User / Client""]
    
    subgraph "Entry Surfaces"
        CLI[""Command Line Interface<br/>cli/main.py""]
        WebUI[""Vue 3 Web App<br/>frontend/src/views/Analysis/SingleAnalysis.vue""]
        API[""FastAPI Endpoints<br/>app/routers/analysis.py""]
    end
    
    subgraph "Execution Layer"
        TaskSvc[""Task & Analysis Service<br/>tests/test_api_analysis.py""]
        Worker[""Background Task Runner<br/>tests/test_fixed_analysis.py""]
    end
    
    subgraph "Core Agent Engine"
        Graph[""TradingAgentsGraph<br/>tradingagents/graph/trading_graph.py""]
    end
    
    User --> CLI
    User --> WebUI
    User --> API
    
    CLI --> Graph
    WebUI --> API
    API --> TaskSvc
    TaskSvc --> Worker
    Worker --> Graph
```
Sources: `cli/main.py:1-50](), [frontend/src/views/Analysis/SingleAnalysis.vue:1-60](), [app/routers/analysis.py:1-45]()

---

## Quick Start 1: CLI Interface

### Running Your First CLI Analysis

The command-line interface provides an interactive prompt to configure and execute analysis tasks locally without needing a running web server.

**Step 1: Launch the CLI tool**
```bash
python -m cli.main
```

**Step 2: Interactive Configuration Prompts**
The CLI prompts for market type, stock ticker, analysis date, selected analysts, research depth, and LLM model selections [cli/main.py:92-141]().

| Prompt | Example Input | Description |
|--------|---------------|-------------|
| Market Type | `2` (A股) | Choose between US Stock or A-Share |
| Ticker Symbol | `000001` | 6-digit A-share code (e.g., `000001`, `600036`) |
| Analysis Date | `2025-08-20` | Target evaluation date (`YYYY-MM-DD`) |
| Analysts Selection | `1,2` | Market, fundamentals, news, etc. |
| Research Depth | `2` | 快速 (Fast), 标准 (Standard), 深度 (Deep) |

**Step 3: Execution and Results**
Once configured, `cli/main.py` instantiates `TradingAgentsGraph` from `tradingagents/graph/trading_graph.py` and streams progress updates directly to standard output before saving markdown reports locally.

Sources: `cli/main.py:92-141](), [cli/main.py:520-599]()

---

## Quick Start 2: Vue Web UI

The Vue 3 frontend application (`frontend/src/views/Analysis/SingleAnalysis.vue`) provides a form-driven interface for single stock and ETF analysis.

```mermaid
sequenceDiagram
    participant User as "User (Browser)"
    participant View as "SingleAnalysis.vue"
    participant ModelCfg as "ModelConfig.vue"
    participant Router as "FastAPI /api/analysis/single"
    participant Detail as "Stocks/Detail.vue"
    
    User->>View: Enter stock code (e.g. 000001) & select depth
    View->>ModelCfg: Configure quick/deep analysis models
    User->>View: Click "开始分析" (Submit)
    View->>Router: POST /api/analysis/single {stock_code, parameters}
    Router-->>View: Returns task_id
    Note over View: Polls /api/analysis/tasks/{task_id}/status
    View-->>User: Display real-time progress & completion
    User->>Detail: Navigate to stock detail & reports
```
Sources: `frontend/src/views/Analysis/SingleAnalysis.vue:34-123](), [frontend/src/components/ModelConfig.vue:1-90](), [frontend/src/views/Stocks/Detail.vue:50-86]()

### Using the Vue Single Analysis View

1. Navigate to the **Single Analysis** page (`/analysis/single`) in the browser interface [frontend/src/views/Analysis/SingleAnalysis.vue:1-10]()
2. Enter the stock code (e.g., `000001`) and select the market type (`A股` or `ETF`) [frontend/src/views/Analysis/SingleAnalysis.vue:53-96]()
3. Select the research depth level and desired analysts team via the grid selector [frontend/src/views/Analysis/SingleAnalysis.vue:125-167]()
4. Adjust AI model parameters using `ModelConfig.vue` component widgets [frontend/src/components/ModelConfig.vue:1-46]()
5. Click submit to initiate the background task and track step-by-step execution progress

Sources: `frontend/src/views/Analysis/SingleAnalysis.vue:34-167](), [frontend/src/components/ModelConfig.vue:1-46]()

---

## Quick Start 3: REST API

For programmatic integrations, automated pipelines, or custom clients, you can interact directly with the FastAPI endpoints (`app/routers/analysis.py`).

### Step 1: Obtain an Authentication Token

Send a `POST` request to `/api/auth/login` to authenticate and retrieve a JWT bearer token [tests/test_api_format.py:21-34]().

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

### Step 2: Submit an Analysis Task

Submit a single analysis task via `/api/analysis/single` [tests/test_api_format.py:41-65]().

```bash
curl -X POST "http://localhost:8000/api/analysis/single" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "stock_code": "000008",
    "parameters": {
      "market_type": "A股",
      "analysis_date": "2025-08-20",
      "research_depth": "快速",
      "selected_analysts": ["market"],
      "quick_analysis_model": "qwen-turbo",
      "deep_analysis_model": "qwen-max"
    }
  }'
```

### Step 3: Monitor Task Status and Retrieve Results

Poll the task status endpoint (`/api/analysis/tasks/{task_id}/status`) until `status` becomes `completed`, then fetch the generated reports via `/api/analysis/tasks/{task_id}/result` [tests/test_api_format.py:79-113]().

```python
import requests

# Example polling script snippet
response = requests.get(
    "http://localhost:8000/api/analysis/tasks/TASK_ID/status",
    headers={"Authorization": "Bearer YOUR_ACCESS_TOKEN"}
)
print(response.json())
```

Sources: `tests/test_api_format.py:10-149](), [tests/test_api_analysis.py:20-108]()

---

## Verification and Persistence

Once an analysis completes, results are persisted into MongoDB (`analysis_reports` collection) and synchronized with local markdown file outputs [tests/test_reports_fix.py:135-170](), [tests/test_fixed_analysis.py:111-146](). You can inspect completed results using the Report Detail view (`frontend/src/views/Reports/ReportDetail.vue`) or test scripts like `tests/test_existing_results.py` [frontend/src/views/Reports/ReportDetail.vue:1-43](), `tests/test_existing_results.py:12-63]().

Sources: `frontend/src/views/Reports/ReportDetail.vue:1-43](), [tests/test_reports_fix.py:135-170](), [tests/test_existing_results.py:12-63]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/Layout/SidebarMenu.vue](frontend/src/components/Layout/SidebarMenu.vue)
- [frontend/src/views/Settings/index.vue](frontend/src/views/Settings/index.vue)

</details>



## Purpose and Scope
This document provides a high-level overview of the user interface surfaces in TradingAgents-CN, covering the Command Line Interface (CLI), the Vue 3 production single-page application (SPA), the FastAPI backend communication layer, real-time progress tracking, and the intelligent assistant interface.

As a parent page, this document summarizes the interaction layers and links to dedicated child pages for detailed technical specifications.

Sources: [frontend/src/components/Layout/SidebarMenu.vue:1-175](), [frontend/src/views/Settings/index.vue:1-188]()

---

## System Architecture Overview
The user interface architecture bridges end-users and administrators to the core multi-agent workflow and data services. It consists of the terminal CLI (`cli/main.py`), data initialization scripts, and a modern Vue 3 frontend communicating with a FastAPI backend.

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI and Data Inits"]
        VueApp["Vue 3 Frontend SPA"]
    end
    
    subgraph "Backend Services"
        FastAPI["FastAPI Backend"]
        Tracker["Progress Tracker"]
    end
    
    subgraph "Core Engine and State"
        Redis["Redis State and Queue"]
        Engine["Core Workflow Engine"]
    end
    
    CLI --> Engine
    VueApp --> FastAPI
    FastAPI --> Engine
    Engine --> Tracker
    Tracker --> Redis
```
Sources: [frontend/src/components/Layout/SidebarMenu.vue:1-50](), [frontend/src/views/Settings/index.vue:1-105]()

---

## 3.1. Command Line Interface
The Command Line Interface provides terminal-driven automation, interactive analysis prompts, and data initialization utilities (`tushare_init`, `akshare_init`, `baostock_init`). It uses the Rich library for formatted output and logging control.

For details, see [Command Line Interface](#3.1).

Sources: [frontend/src/components/Layout/SidebarMenu.vue:1-175]()

---

## 3.2. Frontend Application Structure
The Vue 3 frontend application layout is organized around a router, Pinia stores, API clients, and reusable Element Plus components (such as `SidebarMenu.vue`). View modules under `frontend/src/views/` (including dashboard, analysis, screening, paper trading, and `Settings/index.vue`) provide a comprehensive dashboard experience, replacing legacy prototyping interfaces.

For details, see [Frontend Application Structure](#3.2).

Sources: [frontend/src/components/Layout/SidebarMenu.vue:1-175](), [frontend/src/views/Settings/index.vue:1-188]()

---

## 3.3. Vue Frontend with FastAPI Backend
Communication between the Vue frontend and the FastAPI backend (`app/main.py`) relies on REST endpoints, CORS configurations, auth cookies, and Server-Sent Events (SSE) streaming. Development proxies facilitate seamless local development.

For details, see [Vue Frontend with FastAPI Backend](#3.3).

Sources: [frontend/src/components/Layout/SidebarMenu.vue:1-50]()

---

## 3.4. Progress Tracking and Monitoring
Real-time progress tracking is managed via `app/services/progress/tracker.py`, backed by Redis state and reflected in task center and queue management views in the frontend.

For details, see [Progress Tracking and Monitoring](#3.4).

Sources: [frontend/src/components/Layout/SidebarMenu.vue:78-82]()

---

## 3.5. Intelligent Assistant Interface
The intelligent assistant interface (`Assistant/index.vue`, `AssistantChat.vue`, `ResearchFlow.vue`) provides chat-based interaction, thread management, stock scope context injection, and real-time responses via SSE streaming.

For details, see [Intelligent Assistant Interface](#3.5).

Sources: [frontend/src/components/Layout/SidebarMenu.vue:43-46]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/akshare_init.py](app/routers/akshare_init.py)
- [app/routers/baostock_init.py](app/routers/baostock_init.py)
- [app/routers/tushare_init.py](app/routers/tushare_init.py)
- [app/worker/akshare_sync_service.py](app/worker/akshare_sync_service.py)
- [app/worker/analysis_worker.py](app/worker/analysis_worker.py)
- [app/worker/baostock_init_service.py](app/worker/baostock_init_service.py)
- [app/worker/baostock_sync_service.py](app/worker/baostock_sync_service.py)
- [app/worker/example_sdk_sync_service.py](app/worker/example_sdk_sync_service.py)
- [app/worker/tushare_sync_service.py](app/worker/tushare_sync_service.py)
- [cli/akshare_init.py](cli/akshare_init.py)
- [cli/baostock_init.py](cli/baostock_init.py)
- [cli/tushare_init.py](cli/tushare_init.py)
- [tests/0.1.14/test_google_tool_handler_fix.py](tests/0.1.14/test_google_tool_handler_fix.py)
- [tests/integration/test_dashscope_integration.py](tests/integration/test_dashscope_integration.py)
- [tests/skills/test_create_cashflow_skill.py](tests/skills/test_create_cashflow_skill.py)
- [tests/test_akshare_code_format.py](tests/test_akshare_code_format.py)
- [tests/test_cli_fix.py](tests/test_cli_fix.py)
- [tests/test_cli_version.py](tests/test_cli_version.py)
- [tests/test_code_normalization.py](tests/test_code_normalization.py)
- [tests/test_hk_error_handling.py](tests/test_hk_error_handling.py)
- [tests/test_model_config.py](tests/test_model_config.py)
- [tests/test_pypandoc_functionality.py](tests/test_pypandoc_functionality.py)
- [tests/test_quotes_ingestion.py](tests/test_quotes_ingestion.py)
- [tests/test_quotes_sync_status.py](tests/test_quotes_sync_status.py)
- [tests/test_tool_removal.py](tests/test_tool_removal.py)
- [tests/test_trade_review_integration_simple.py](tests/test_trade_review_integration_simple.py)
- [tests/test_trading_time_logic.py](tests/test_trading_time_logic.py)

</details>



## Purpose and Scope

This document describes the command-line interface (CLI) suite provided in the `cli/` directory, which encompasses both the interactive multi-agent stock analysis CLI (`cli/main.py`) and the data initialization CLI tools (`cli/tushare_init.py`, `cli/akshare_init.py`, and `cli/baostock_init.py`). These tools enable operators and developers to perform programmatic stock analysis, bootstrap database collections, and synchronize multi-source financial data directly from the terminal without relying on the web dashboard.

**Related pages:**
- For web-based interfaces, see [Frontend Application Structure](#3.2) and [Vue Frontend with FastAPI Backend](#3.3)
- For the underlying analysis engine, see [Unified Analysis Engine](#4.1)
- For data synchronization services, see [Data Synchronization Workers](#6.6)

---

## Architecture Overview

The CLI module is organized around two core execution paths: interactive user-driven analysis and administrative batch data initialization. 

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        InteractiveAnalysis["Interactive Analysis Prompt"]
        DataBootstrap["Data Initialization & Sync"]
    end

    subgraph "CodeEntitySpace"
        CLIApp["cli/main.py<br/>app = typer.Typer()"]
        TushareInit["cli/tushare_init.py<br/>run_full_initialization()"]
        AKShareInit["cli/akshare_init.py<br/>AKShareSyncService"]
        BaoStockInit["cli/baostock_init.py<br/>BaoStockInitService"]
        
        Engine["TradingAgentsGraph<br/>from tradingagents.graph"]
        SyncSvc["TushareSyncService / AKShareSyncService<br/>BaoStockSyncService"]
        DB[("MongoDB Collections<br/>stock_basic_info / market_quotes")]
    end

    InteractiveAnalysis --> CLIApp
    DataBootstrap --> TushareInit
    DataBootstrap --> AKShareInit
    DataBootstrap --> BaoStockInit

    CLIApp --> Engine
    TushareInit --> SyncSvc
    AKShareInit --> SyncSvc
    BaoStockInit --> SyncSvc
    SyncSvc --> DB

    style CLIApp fill:#e1f5ff
    style TushareInit fill:#e1f5ff
    style Engine fill:#d4edda
    style DB fill:#fff3cd
```

Sources: `[cli/main.py:142-148]()`, `[cli/tushare_init.py:1-20]()`, `[app/worker/tushare_sync_service.py:44-67]()`

---

## Interactive Analysis CLI (`cli/main.py`)

### Application Setup and Logging

The interactive analysis CLI is built using Typer and Rich to provide a formatted terminal experience. 

[cli/main.py:142-148]()

```python
app = typer.Typer(
    name="TradingAgents",
    help="TradingAgents CLI: 多智能体大语言模型金融交易框架",
    add_completion=True,
    rich_markup_mode="rich",
    no_args_is_help=False,
)
```

The CLI isolates logging to prevent console pollution while persisting diagnostic records:

**Key Function:** `setup_cli_logging()`
- Removes default `StreamHandler` instances from root loggers `[cli/main.py:57-87]()`.
- Preserves file-based logging for troubleshooting.

### Interactive Questionnaire System

The CLI leads the user through a 7-step interactive questionnaire `[cli/main.py:520-641]()`:

```mermaid
graph LR
    Start["Start CLI"] --> S1["1. Market<br/>select_market()"]
    S1 --> S2["2. Ticker<br/>get_ticker()"]
    S2 --> S3["3. Date<br/>get_analysis_date()"]
    S3 --> S4["4. Analysts<br/>select_analysts()"]
    S4 --> S5["5. Depth<br/>select_research_depth()"]
    S5 --> S6["6. LLM Provider<br/>select_llm_provider()"]
    S6 --> S7["7. Models<br/>select_thinking_agent()"]
    S7 --> Execute["Execute Analysis"]

    style Start fill:#e1f5ff
    style Execute fill:#d4edda
```

- **Market Selection (`select_market`)**: Validates input against US (`^[A-Z]{1,5}$`), A-Share (`^\d{6}$`), and Hong Kong (`^\d{4,5}\.HK$`) patterns `[cli/main.py:643-691]()`.
- **Ticker Validation (`get_ticker`)**: Trims, uppercases (for non-A-share markets), and enforces regex matching `[cli/main.py:694-735]()`.

### Real-Time Progress Tracking

Progress is managed via the `MessageBuffer` class `[cli/main.py:152-282]()`, maintaining bounded deques for tool calls and messages:

```python
self.messages = deque(maxlen=DEFAULT_MESSAGE_BUFFER_SIZE)
self.tool_calls = deque(maxlen=DEFAULT_MESSAGE_BUFFER_SIZE)
self.agent_status = { "Market Analyst": "pending", ... }
```

The `update_display()` function renders status tables and recent tool executions inside a Rich `Live` context block `[cli/main.py:329-396]()`.

Sources: `[cli/main.py:57-87]()`, `[cli/main.py:152-282]`, `[cli/main.py:643-735]()`

---

## Data Initialization CLI Tools

In addition to interactive analysis, the platform provides dedicated CLI scripts under `cli/` to bootstrap MongoDB databases with foundational stock lists, historical quotes, financial statements, and news from multiple data providers.

### Tushare Data Initialization (`cli/tushare_init.py`)

The Tushare initialization script provides administrative subcommands for bootstrapping production instances with historical data.

[cli/tushare_init.py:29-80]()

```python
# Supported options summary:
# --full              Run full initialization (recommended for first-time setup)
# --basic-only        Initialize basic stock info only
# --historical-days   Historical data window (default 365 days)
# --multi-period      Sync daily, weekly, and monthly bars
# --sync-items        Comma-separated items: basic_info, historical, weekly, monthly, financial, quotes, news
# --force             Overwrite existing collections
```

#### Execution Flow for Tushare Init

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLICommand["python cli/tushare_init.py --full"]
    end

    subgraph "CodeEntitySpace"
        Script["cli/tushare_init.py<br/>run_full_initialization()"]
        InitSvc["app.worker.tushare_init_service.get_tushare_init_service()"]
        SyncSvc["app.worker.tushare_sync_service.TushareSyncService"]
        DB[("MongoDB<br/>stock_basic_info / market_quotes")]
    end

    CLICommand --> Script
    Script --> InitSvc
    InitSvc --> SyncSvc
    SyncSvc --> DB

    style CLICommand fill:#e1f5ff
    style Script fill:#e1f5ff
    style SyncSvc fill:#d4edda
    style DB fill:#fff3cd
```

Sources: `[cli/tushare_init.py:29-80]`, `[cli/tushare_init.py:158-176]()`

### AKShare and BaoStock Initialization Scripts

Similarly, open-source fallback providers are supported via dedicated CLI commands:
- **`cli/akshare_init.py`**: Invokes `AKShareSyncService` to populate basic info and market quotes using AKShare endpoints `[app/worker/akshare_sync_service.py:29-84]()`.
- **`cli/baostock_init.py`**: Invokes `BaoStockInitService` and `BaoStockSyncService` to perform full or incremental bootstrapping of BaoStock financial indicators and historical series `[app/worker/baostock_init_service.py:48-131]()`, mirroring the REST endpoints exposed in `[app/routers/baostock_init.py:83-132]()`.

Sources: `[app/worker/akshare_sync_service.py:29-84]`, `[app/worker/baostock_init_service.py:48-131]`, `[app/routers/baostock_init.py:83-132]()`

---

## Error Handling and Configuration

### Input Validation & Safety
- **Key Mismatch Prevention**: Unit tests such as `[tests/test_cli_fix.py:20-84]()` ensure selections dictionaries consistently pass keys such as `ticker` instead of legacy names like `stock_symbol`.
- **Environment Integration**: CLI tools load configuration via `load_dotenv()` on startup `[tests/test_cli_version.py:9-16]()`, merging environment overrides with defaults specified in configuration managers.

Sources: `[tests/test_cli_fix.py:20-84]`, `[tests/test_cli_version.py:9-16]()`

---

# Page: Frontend Application Structure

# Frontend Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/analysis.py](app/models/analysis.py)
- [frontend/src/api/analysis.ts](frontend/src/api/analysis.ts)
- [frontend/src/api/analysisProfiles.ts](frontend/src/api/analysisProfiles.ts)
- [frontend/src/api/multiMarket.ts](frontend/src/api/multiMarket.ts)
- [frontend/src/api/stockSync.ts](frontend/src/api/stockSync.ts)
- [frontend/src/api/stocks.ts](frontend/src/api/stocks.ts)
- [frontend/src/components/Layout/SidebarMenu.vue](frontend/src/components/Layout/SidebarMenu.vue)
- [frontend/src/types/analysis.ts](frontend/src/types/analysis.ts)
- [frontend/src/views/Assistant/index.vue](frontend/src/views/Assistant/index.vue)
- [frontend/src/views/Screening/index.vue](frontend/src/views/Screening/index.vue)
- [frontend/src/views/Settings/AnalysisProfiles.vue](frontend/src/views/Settings/AnalysisProfiles.vue)
- [frontend/src/views/Settings/index.vue](frontend/src/views/Settings/index.vue)

</details>



The frontend application under `frontend/` is a modern Single Page Application (SPA) built using **Vue 3**, **Vite**, **TypeScript**, and **Element Plus**. It replaces the legacy Streamlit UI to provide a responsive, enterprise-grade web interface for multi-agent financial analysis, stock screening, paper trading, and configuration management.

---

## 1. Application Layout and Navigation Architecture

The visual layout of the Vue application relies on a persistent shell containing a collapsible sidebar navigation component (`SidebarMenu.vue`), a header bar, and a dynamic view router container. 

The sidebar organizes core functional modules into top-level navigation items and collapsible sub-menus, mapping directly to underlying views and route parameters.

```mermaid
graph TD
    Root["VueAppShell"] --> Sidebar["SidebarMenu.vue"]
    Root --> RouterView["RouterView Container"]
    
    Sidebar --> Dashboard["/dashboard"]
    Sidebar --> SingleAnalysis["/analysis/single"]
    Sidebar --> Assistant["/assistant"]
    Sidebar --> Screening["/screening"]
    Sidebar --> Settings["/settings"]
    
    RouterView --> ViewDashboard["DashboardView"]
    RouterView --> ViewSingle["SingleAnalysisView"]
    RouterView --> ViewAssistant["AssistantView"]
    RouterView --> ViewScreening["ScreeningView"]
    RouterView --> ViewSettings["SettingsView"]

    sub-graph NaturalLanguageSpace
        NL1["User clicks '智能助手' (Smart Assistant)"] --> Code1["SidebarMenu.vue:43"]
        Code1 --> Code2["Vue Router path: /assistant"]
        Code2 --> Code3["frontend/src/views/Assistant/index.vue"]
    end
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for Sidebar navigation.*

Sources: `[frontend/src/components/Layout/SidebarMenu.vue:1-175]()`

---

## 2. API Client Layer

The frontend communicates with the FastAPI backend via a structured API client layer located in `frontend/src/api/`. These modules encapsulate HTTP methods using a centralized Axios instance (`ApiClient` or `request`) defined in `frontend/src/api/request.ts`.

| API Module File | Core Object / Export | Key Methods & Roles |
| :--- | :--- | :--- |
| `frontend/src/api/analysis.ts` | `analysisApi` | `startSingleAnalysis()`, `getProgress()`, `getResult()`, `getHistory()` |
| `frontend/src/api/stocks.ts` | `stocksApi` | `getQuote()`, `getFundamentals()`, `validateData()` |
| `frontend/src/api/analysisProfiles.ts` | `analysisProfilesApi` | `listIndustries()`, `generateIndustry()`, `getStock()` |
| `frontend/src/api/stockSync.ts` | `stockSyncApi` | `syncSingle()`, `syncBatch()`, `getTaskStatus()` |
| `frontend/src/api/multiMarket.ts` | `searchStocks()`, `getSupportedMarkets()` | Multi-market search and daily K-line queries |

```mermaid
graph TD
    Client["Vue Component"] --> APIModule["frontend/src/api/analysis.ts"]
    APIModule --> RequestClient["frontend/src/api/request.ts"]
    RequestClient --> FastAPIServer["FastAPI Backend /api/analysis"]
    
    sub-graph CodeEntities
        APIModule --> Func1["analysisApi.startSingleAnalysis()"]
        APIModule --> Func2["analysisApi.getResult()"]
    end
```
*Diagram 2: API Request Routing and Client Architecture.*

Sources: `[frontend/src/api/analysis.ts:1-241]()`, `[frontend/src/api/stocks.ts:1-244]()`, `[frontend/src/api/analysisProfiles.ts:1-143]()`, `[frontend/src/api/stockSync.ts:1-140]()`, `[frontend/src/api/multiMarket.ts:1-120]()`

---

## 3. TypeScript Type Definitions

Data contracts between the frontend views and backend models are codified in TypeScript interfaces under `frontend/src/types/`. For instance, analysis tasks, parameters, and results align directly with FastAPI Pydantic models.

- **`AnalysisParameters`**: Defines research depth (`'快速' | '基础' | '标准' | '深度' | '全面'`), selected analysts, and market types [frontend/src/types/analysis.ts:21-29]().
- **`AnalysisTask` & `AnalysisResult`**: Represents lifecycle states (`pending`, `processing`, `completed`, `failed`) and metrics like `tokens_used` and `confidence_score` [frontend/src/types/analysis.ts:31-73]().
- **`StockInfo`**: Unified stock identification fields including `symbol` (6-digit code), `market`, `pe`, `pb`, `roe`, and `factor_diagnostics` [frontend/src/types/analysis.ts:104-159]().

Sources: `[frontend/src/types/analysis.ts:1-289]()`

---

## 4. Core View Modules (`frontend/src/views/`)

The application views handle complex user workflows, including intelligent assistants, interactive screening, and parameter configurations.

### Intelligent Assistant Interface (`Assistant/index.vue`)
Provides a chat-based research assistant supporting multi-threaded topic splitting (e.g., industry $\rightarrow$ company $\rightarrow$ sub-question), markdown rendering, tool usage tags, and Server-Sent Events (SSE) streaming [frontend/src/views/Assistant/index.vue:1-156]().

Sources: `[frontend/src/views/Assistant/index.vue:1-2036]()`

### Intelligent Stock Screening (`Screening/index.vue`)
Implements an interactive stock screening interface with conversation history management, step-by-step progress timelines, confirmation action triggers, and structured stock result cards with financial metric breakdowns [frontend/src/views/Screening/index.vue:1-116]().

Sources: `[frontend/src/views/Screening/index.vue:1-2882]()`

### Settings and Analysis Profiles (`Settings/index.vue`, `Settings/AnalysisProfiles.vue`)
- **`Settings/index.vue`**: Manages personal preferences (appearance, analysis defaults, notifications) and system administrative tabs (database management, system logs, cache) [frontend/src/views/Settings/index.vue:1-188]().
- **`Settings/AnalysisProfiles.vue`**: Provides a collaborative chat interface to generate and refine industry-specific analysis dimensions, evaluate data coverage against built-in data sources and MCP/Skill plugins, and save configurations [frontend/src/views/Settings/AnalysisProfiles.vue:1-153]().

Sources: `[frontend/src/views/Settings/index.vue:1-1303](), [frontend/src/views/Settings/AnalysisProfiles.vue:1-1323]()`

---

# Page: Vue Frontend with FastAPI Backend

# Vue Frontend with FastAPI Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)
- [app/models/analysis.py](app/models/analysis.py)
- [frontend/src/api/analysis.ts](frontend/src/api/analysis.ts)
- [frontend/src/api/analysisProfiles.ts](frontend/src/api/analysisProfiles.ts)
- [frontend/src/api/multiMarket.ts](frontend/src/api/multiMarket.ts)
- [frontend/src/api/stockSync.ts](frontend/src/api/stockSync.ts)
- [frontend/src/api/stocks.ts](frontend/src/api/stocks.ts)
- [frontend/src/types/analysis.ts](frontend/src/types/analysis.ts)

</details>



## Purpose and Scope

This page documents the integration layer between the Vue 3 frontend application (`frontend/`) and the FastAPI backend (`app/`) in TradingAgents-CN. It covers the application entry point configuration, router registration, CORS middleware, session and cookie management, API client architecture, and real-time Server-Sent Events (SSE) / task polling data flows that replace the legacy Streamlit UI.

---

## 1. FastAPI Backend Entry Point and Router Integration

The FastAPI backend is initialized in `app/main.py`, which sets up the core application, middleware stack, and router registration through `register_routers()` [app/main.py:16-32](). 

The backend application mounts middleware in a specific order to handle security, sessions, and request auditing before dispatching incoming HTTP traffic to individual API routers.

```mermaid
graph TB
    subgraph "Frontend Client"
        VueSPA["Vue 3 Frontend (frontend/src/)"]
    end
    
    subgraph "FastAPI Application (app/main.py)"
        CORS["CORSMiddleware"]
        TrustedHost["TrustedHostMiddleware"]
        SessionMW["SessionMiddleware"]
        OpLog["OperationLogMiddleware"]
        RouterRegistry["register_routers()"]
        FastAPIInstance["FastAPI() Instance"]
    end
    
    VueSPA -->|HTTP / HTTPS| CORS
    CORS --> TrustedHost
    TrustedHost --> SessionMW
    SessionMW --> OpLog
    OpLog --> RouterRegistry
    RouterRegistry --> FastAPIInstance
```
Sources: `[app/main.py:16-67](), [app/main.py:32]()`

---

## 2. CORS and Dev Proxy Configuration

Cross-Origin Resource Sharing (CORS) and host validation policies are defined via Pydantic settings in `app/core/config.py`. The `Settings` class exposes `ALLOWED_ORIGINS` (defaulting to local development ports `5173` and `3000` for Vite) and `ALLOWED_HOSTS` [app/core/config.py:23-37]().

During local development, the Vue Vite development server uses a proxy configuration to forward API requests prefixed with `/api` to the FastAPI backend running on port `8000`, bypassing browser CORS restrictions. In production, these origins are strictly constrained by environment variables.

Sources: `[app/core/config.py:23-37]()`

---

## 3. Session and Cookie Management

The application leverages `SessionMiddleware` from Starlette (`starlette.middleware.sessions.SessionMiddleware`) mounted directly in `app/main.py` [app/main.py:20]() to manage user sessions and signed cookies. 

Security parameters such as `JWT_SECRET`, `ACCESS_TOKEN_EXPIRE_MINUTES`, and `CSRF_SECRET` are enforced via `Settings` in `app/core/config.py` [app/core/config.py:81-85](), ensuring that authentication cookies and bearer tokens are securely generated, validated, and expired according to configured policies.

Sources: `[app/main.py:16-20](), [app/core/config.py:81-85]()`

---

## 4. Frontend API Client Architecture

The Vue 3 frontend communicates with the FastAPI backend through structured TypeScript API modules located in `frontend/src/api/`. These modules use a shared request wrapper (`request.ts` or `ApiClient`) to standardize payloads, headers, and error handling.

Key API integration modules include:
- `analysisApi`: Handles single analysis execution (`startSingleAnalysis`), history queries, and task status polling (`getTaskStatus`, `getProgress`) [frontend/src/api/analysis.ts:131-150]().
- `stocksApi`: Manages stock quotes, fundamental data retrieval, and validation [frontend/src/api/stocks.ts:198-230]().
- `stockSyncApi`: Submits single and batch synchronization tasks (`syncSingle`, `syncBatch`) and queries background sync states [frontend/src/api/stockSync.ts:111-138]().

```mermaid
sequenceDiagram
    participant VueComponent as "Vue Component (Views)"
    participant AnalysisAPI as "analysisApi / stocksApi (frontend/src/api/)"
    participant ApiClient as "request.ts / ApiClient"
    participant FastAPIApp as "FastAPI App (app/main.py)"
    participant RouterReg as "register_routers()"

    VueComponent->>AnalysisAPI: "startSingleAnalysis(analysisRequest)"
    AnalysisAPI->>ApiClient: "request.post('/api/analysis/single', payload)"
    ApiClient->>FastAPIApp: "HTTP POST /api/analysis/single"
    FastAPIApp->>RouterReg: "Dispatch to analysis router endpoint"
    RouterReg-->>ApiClient: "JSON Response (AnalysisTaskResponse)"
    ApiClient-->>AnalysisAPI: "ApiResponse payload"
    AnalysisAPI-->>VueComponent: "Resolved Promise data"
```
Sources: `[frontend/src/api/analysis.ts:131-134](), [frontend/src/api/stockSync.ts:111-115](), [app/main.py:32]()`

---

## 5. Real-Time Server-Sent Events (SSE) and Task Polling

Long-running operations such as multi-agent stock analyses and background data synchronizations utilize asynchronous task queues managed by Redis and FastAPI background workers. 

The backend defines SSE polling and heartbeat intervals in `app/core/config.py`:
- `SSE_POLL_TIMEOUT_SECONDS`: Poll interval for task status checks [app/core/config.py:160]()
- `SSE_HEARTBEAT_INTERVAL_SECONDS`: Keep-alive frequency [app/core/config.py:161]()
- `SSE_TASK_MAX_IDLE_SECONDS`: Maximum idle duration before timeout [app/core/config.py:162]()

The frontend consumes these progress updates by periodically invoking status endpoints like `getTaskStatus` or streaming progress increments via methods defined in `frontend/src/api/analysis.ts` [frontend/src/api/analysis.ts:143-150]().

Sources: `[app/core/config.py:159-165](), [frontend/src/api/analysis.ts:143-150]()`

---

# Page: Progress Tracking and Monitoring

# Progress Tracking and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/analysis.py](app/routers/analysis.py)
- [app/routers/scheduler.py](app/routers/scheduler.py)
- [app/routers/workflows.py](app/routers/workflows.py)
- [app/services/analysis_service.py](app/services/analysis_service.py)
- [app/services/intelligent_assistant_service.py](app/services/intelligent_assistant_service.py)
- [app/services/progress/tracker.py](app/services/progress/tracker.py)
- [app/services/scheduler_service.py](app/services/scheduler_service.py)
- [app/services/simple_analysis_service.py](app/services/simple_analysis_service.py)
- [app/services/task_analysis_service.py](app/services/task_analysis_service.py)
- [app/services/unified_analysis_engine.py](app/services/unified_analysis_engine.py)
- [app/services/unified_analysis_service.py](app/services/unified_analysis_service.py)
- [app/services/workflow_growth_service.py](app/services/workflow_growth_service.py)
- [app/utils/report_formatter.py](app/utils/report_formatter.py)
- [app/utils/report_saver.py](app/utils/report_saver.py)
- [core/api/workflow_api.py](core/api/workflow_api.py)
- [core/tools/implementations/assistant_ops/data_sync_status.py](core/tools/implementations/assistant_ops/data_sync_status.py)
- [frontend/src/views/Queue/index.vue](frontend/src/views/Queue/index.vue)
- [frontend/src/views/Tasks/TaskCenter.vue](frontend/src/views/Tasks/TaskCenter.vue)
- [frontend/src/views/Tasks/UnifiedTaskCenter.vue](frontend/src/views/Tasks/UnifiedTaskCenter.vue)

</details>



## Purpose and Scope

This page details the real-time progress tracking and monitoring architecture in TradingAgents-CN. It covers backend progress collection via tracking services, Redis-backed state synchronization, asynchronous task execution (`TaskAnalysisService` and `UnifiedAnalysisEngine`), and frontend monitoring interfaces including the Task Center and Queue views.

---

## 1. Architecture Overview

The progress tracking and monitoring subsystem bridges asynchronous backend task execution with frontend real-time visualization. It relies on Redis state stores, FastAPI background workers, WebSocket streaming, and Vue 3 reactive components.

```mermaid
graph TB
    subgraph "Execution Layer"
        Engine["UnifiedAnalysisEngine"]
        TaskSvc["TaskAnalysisService"]
        SimpleSvc["SimpleAnalysisService"]
    end
    
    subgraph "State & Storage Layer"
        RedisStore["Redis State / Progress Tracker"]
        MongoStore["MongoDB unified_analysis_tasks"]
    end
    
    subgraph "API & Transport Layer"
        AnalysisRouter["app/routers/analysis.py"]
        WSManager["WebSocket Manager"]
        SchedulerRouter["app/routers/scheduler.py"]
    end
    
    subgraph "Frontend Views"
        QueueView["frontend/src/views/Queue/index.vue"]
        TaskCenter["frontend/src/views/Tasks/TaskCenter.vue"]
    end
    
    Engine --> TaskSvc
    TaskSvc --> RedisStore
    TaskSvc --> MongoStore
    RedisStore --> AnalysisRouter
    MongoStore --> AnalysisRouter
    AnalysisRouter --> WSManager
    WSManager --> QueueView
    AnalysisRouter --> TaskCenter
    SchedulerRouter --> RedisStore
```

Sources: [app/routers/analysis.py:1-32](), [app/services/task_analysis_service.py:65-92](), [app/services/unified_analysis_engine.py:22-35]()

---

## 2. Backend Progress Tracking and Redis State

Backend progress tracking manages state progression, percentage calculation, and persistence across analysis runs. Task execution states are recorded in Redis and synchronized with MongoDB.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User Initiates Stock Analysis"]
        ProgressMsg["Analysis Step Message Update"]
    end
    
    subgraph "Code Entity Space"
        TaskService["TaskAnalysisService.execute_task()"]
        WrappedCallback["wrapped_progress_callback()"]
        RedisTracker["RedisProgressTracker"]
        MongoUpdate["_update_task()"]
    end
    
    UserAction --> TaskService
    TaskService --> WrappedCallback
    WrappedCallback --> ProgressMsg
    ProgressMsg --> RedisTracker
    WrappedCallback --> MongoUpdate
```

Sources: [app/services/task_analysis_service.py:145-212](), [app/services/simple_analysis_service.py:30-40]()

The progress tracker records current execution steps, progress percentages (0–100), and status flags (`pending`, `running`, `completed`, `failed`).

Sources: [app/services/task_analysis_service.py:184-212](), [frontend/src/views/Queue/index.vue:44-60]()

---

## 3. Task Queue and Execution Lifecycle

Tasks progress through distinct states governed by `UnifiedAnalysisTask` models and the `UnifiedAnalysisEngine`.

```mermaid
graph TD
    subgraph "Code Entity Space: Task Lifecycle"
        Pending["UnifiedAnalysisTask (PENDING)"]
        CreateTask["TaskAnalysisService.create_task()"]
        ExecuteTask["TaskAnalysisService.execute_task()"]
        EngineExec["UnifiedAnalysisEngine.execute_task()"]
        Completed["AnalysisStatus.COMPLETED"]
        Failed["AnalysisStatus.FAILED"]
    end
    
    CreateTask --> Pending
    Pending --> ExecuteTask
    ExecuteTask --> EngineExec
    EngineExec -->|Success| Completed
    EngineExec -->|Exception| Failed
```

Sources: [app/services/task_analysis_service.py:94-143](), [app/services/task_analysis_service.py:145-166](), [app/services/unified_analysis_engine.py:133-185]()

Task parameter validation and execution engine selection occur prior to background dispatch, ensuring safe fallback handling across workflow and legacy engines.

Sources: [app/services/unified_analysis_engine.py:166-177]()

---

## 4. Frontend Task Center and Queue Views

The frontend provides dedicated views for monitoring task status, active queues, and historical runs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMonitoring["User Monitors Queue & Tasks"]
    end
    
    subgraph "Code Entity Space"
        QueueIndex["frontend/src/views/Queue/index.vue"]
        TaskCenterView["frontend/src/views/Tasks/TaskCenter.vue"]
        AnalysisAPI["api/analysis.ts"]
        FastAPIEndpoint["app/routers/analysis.py"]
    end
    
    UserMonitoring --> QueueIndex
    UserMonitoring --> TaskCenterView
    QueueIndex --> AnalysisAPI
    TaskCenterView --> AnalysisAPI
    AnalysisAPI --> FastAPIEndpoint
```

Sources: [frontend/src/views/Queue/index.vue:1-38](), [frontend/src/views/Tasks/TaskCenter.vue:1-48]()

### Task Queue Management Table

| View Component | Source File | Key Features |
|----------------|-------------|--------------|
| Queue View | `frontend/src/views/Queue/index.vue` | Active task progress bars, manual cancel/retry, result inspection dialogs |
| Task Center | `frontend/src/views/Tasks/TaskCenter.vue` | Tabbed views (running, completed, failed, all), filtering by market/date, batch export |

Sources: [frontend/src/views/Queue/index.vue:32-108](), [frontend/src/views/Tasks/TaskCenter.vue:12-48]()

---

## 5. Real-Time Updates and Scheduling Integration

Periodic execution and scheduled background jobs integrate with the progress cache to display updates without polling bottlenecks.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ScheduledJob["Scheduled Cron Job Execution"]
        CacheSync["Redis Progress Cache Update"]
    end
    
    subgraph "Code Entity Space"
        SchedulerRouter["app/routers/scheduler.py"]
        SchedulerService["SchedulerService"]
        UpdateCache["_update_scheduler_progress_cache()"]
        RedisSync["get_redis_sync_client()"]
    end
    
    ScheduledJob --> SchedulerRouter
    SchedulerRouter --> SchedulerService
    SchedulerService --> UpdateCache
    UpdateCache --> RedisSync
    RedisSync --> CacheSync
```

Sources: [app/routers/scheduler.py:4-15](), [app/routers/scheduler.py:76-134]()

Sources: [app/routers/scheduler.py:76-134]()

---

# Page: Intelligent Assistant Interface

# Intelligent Assistant Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/analysis.py](app/routers/analysis.py)
- [app/routers/embedded_nanobot.py](app/routers/embedded_nanobot.py)
- [app/routers/intelligent_assistant.py](app/routers/intelligent_assistant.py)
- [app/routers/scheduler.py](app/routers/scheduler.py)
- [app/routers/workflows.py](app/routers/workflows.py)
- [app/schemas/intelligent_assistant.py](app/schemas/intelligent_assistant.py)
- [app/services/analysis_service.py](app/services/analysis_service.py)
- [app/services/intelligent_assistant_service.py](app/services/intelligent_assistant_service.py)
- [app/services/planned_analysis_service.py](app/services/planned_analysis_service.py)
- [app/services/progress/tracker.py](app/services/progress/tracker.py)
- [app/services/scheduler_service.py](app/services/scheduler_service.py)
- [app/services/simple_analysis_service.py](app/services/simple_analysis_service.py)
- [app/services/task_analysis_service.py](app/services/task_analysis_service.py)
- [app/services/unified_analysis_engine.py](app/services/unified_analysis_engine.py)
- [app/services/unified_analysis_service.py](app/services/unified_analysis_service.py)
- [app/services/workflow_growth_service.py](app/services/workflow_growth_service.py)
- [app/utils/report_formatter.py](app/utils/report_formatter.py)
- [app/utils/report_saver.py](app/utils/report_saver.py)
- [core/api/workflow_api.py](core/api/workflow_api.py)
- [core/tools/implementations/assistant_ops/data_sync_status.py](core/tools/implementations/assistant_ops/data_sync_status.py)
- [frontend/public/prototypes/stock-detail-redesign.html](frontend/public/prototypes/stock-detail-redesign.html)
- [frontend/src/api/assistant.ts](frontend/src/api/assistant.ts)
- [frontend/src/views/Stocks/components/AssistantChat.vue](frontend/src/views/Stocks/components/AssistantChat.vue)
- [frontend/src/views/Stocks/components/ResearchFlow.vue](frontend/src/views/Stocks/components/ResearchFlow.vue)
- [tests/test_cookie_auth.html](tests/test_cookie_auth.html)

</details>



The Intelligent Assistant Interface subsystem provides a ReAct-based (Reasoning and Acting) conversational and event-driven analysis agent within TradingAgents-CN. It bridges the Vue 3 frontend components (`AssistantChat.vue`, `ResearchFlow.vue`) with backend FastAPI routers (`app/routers/intelligent_assistant.py`) and autonomous backend workflows (`app/services/intelligent_assistant_service.py`), supporting thread management, dynamic tool invocation, stock scope context resolution, and robust Server-Sent Events (SSE) streaming.

Sources: [app/routers/intelligent_assistant.py:1-53](), [app/services/intelligent_assistant_service.py:1-40]()

---

## 1. Frontend Chat Architecture & UI Components

The assistant frontend surface is structured around modular Vue components embedded within the stock detail and workspace views. Key interface components include:

- **`AssistantChat.vue`**: Manages user input, message rendering, tool-call visual blocks, and streaming response integration using client-side fetch logic.
- **`ResearchFlow.vue`**: Visualizes the multi-step research progression, displaying active node graphs, execution steps, and intermediate reasoning stages.
- **`Assistant/index.vue`**: Acts as the root container orchestrating thread selection, sidebar panels, and context scoping.

### Interaction Workflow
Users initiate queries within specific stock scopes. The frontend captures context (e.g., active K-line symbol, user risk profile) and dispatches requests to the assistant API.

```mermaid
graph TD
    A["UserActionInFrontend"] -->| "Dispatch Chat Request" | B["AssistantChat.vue"]
    B -->| "HTTP POST /api/assistant/chat" | C["app/routers/intelligent_assistant.py"]
    C -->| "Invoke Service" | D["app/services/intelligent_assistant_service.py"]
    D -->| "Stream Chunks" | E["sse_stream_with_heartbeat"]
    E -->| "SSE Stream" | B
```
Sources: [app/routers/intelligent_assistant.py:60-116](), [frontend/public/prototypes/stock-detail-redesign.html:132-212]()

---

## 2. FastAPI Routing and SSE Streaming

Real-time streaming responses and thread interactions are exposed via `app/routers/intelligent_assistant.py`. To prevent timeouts during heavy tool executions (such as assembling valuation Excel sheets or running multi-round LLM queries), the backend implements a resilient SSE generator wrapper: `sse_stream_with_heartbeat`.

### SSE Stream Architecture
Long-running tool execution or deep reasoning models can cause silent connection drops if the HTTP channel remains idle. The `sse_stream_with_heartbeat` function decouples generator consumption from output transmission using an `asyncio.Queue` and a background pump task (`_pump`).

```mermaid
graph TD
    subgraph "Natural Language Space: Streaming Engine"
    A["ClientConnection"] -->| "HTTP GET/POST Stream" | B["sse_stream_with_heartbeat"]
    end
    subgraph "Code Entity Space: Concurrency Control"
    B -->| "Spawns Background Task" | C["_pump"]
    C -->| "Consumes Generator" | D["agen.__anext__"]
    B -->| "Waits with Timeout" | E["asyncio.wait_for"]
    E -->| "Timeout (15s)" | F["Yield ': keepalive\n\n'"]
    E -->| "Queue Item" | G["Yield SSE Data Chunk"]
    end
```
Sources: [app/routers/intelligent_assistant.py:60-116]()

### Core Router Endpoints
- `GET /api/assistant/conversation`: Retrieves conversation history for the current user and thread [app/routers/intelligent_assistant.py:179-190]().
- `DELETE /api/assistant/conversation`: Clears active thread history [app/routers/intelligent_assistant.py:192-195]().
- `POST /user-manual-index/rebuild`: Manually triggers re-indexing of user manuals for semantic retrieval [app/routers/intelligent_assistant.py:118-154]().

Sources: [app/routers/intelligent_assistant.py:60-195]()

---

## 3. Assistant Service and ReAct Tool Execution

The core logic resides in `app/services/intelligent_assistant_service.py`. It governs the assistant's runtime behavior, enforcing strict timeouts, guardrails, and conversation limits.

### Configuration & Timeout Constants
- `ASSISTANT_TIMEOUT_SECONDS`: Default 900 seconds, acting as an upper-bound safety net against deadlocks [app/services/intelligent_assistant_service.py:26]().
- `ASSISTANT_HEAVY_TOOL_EXTRA_SECONDS`: Additional 120 seconds appended when heavy tooling is invoked [app/services/intelligent_assistant_service.py:28]().
- `ASSISTANT_CONVERSATION_LIMIT`: Capped at 100 messages per user thread [app/services/intelligent_assistant_service.py:31]().

### Fact Extraction and Memory Safeguards
When analyzing tool outputs, the assistant extracts pertinent financial facts via helper functions such as `_build_fallback_memory_facts` and `_extract_memory_subject` [app/services/intelligent_assistant_service.py:101-149](). These routines filter out boilerplate text, isolate key metrics (营收, 净利润, 毛利率), and store structured knowledge points.

Sources: [app/services/intelligent_assistant_service.py:1-149]()

---

## 4. Stock Scope Context and Lexicon Resolution

When users query financial metrics or stocks, the assistant resolves symbols and checks data synchronization states to provide grounded responses.

### Resolution Pipeline
1. **Symbol Extraction**: `_extract_stock_code` uses regex rules from `core.assistant.lexicon` to isolate 6-digit A-share symbols [app/services/intelligent_assistant_service.py:163-165]().
2. **Name-to-Code Mapping**: `_resolve_stock_name_to_code` queries the `stock_directory` instance using MongoDB's `stock_basic_info` collection with TTL caching [app/services/intelligent_assistant_service.py:168-185]().
3. **Data Sync Status**: `_check_stock_data_sync` validates whether historical quotes (`stock_daily_quotes`), financial reports (`stock_financial_data`), and basic metadata are present [app/services/intelligent_assistant_service.py:187-208]().

```mermaid
graph TD
    subgraph "Natural Language Space: Stock Query"
    A["UserQueryWithCompanyName"] -->| "Input String" | B["_resolve_stock_name_to_code"]
    end
    subgraph "Code Entity Space: Database Verification"
    B -->| "Call Lookup" | C["stock_directory.resolve_symbol"]
    C -->| "Query DB Collection" | D["stock_basic_info"]
    D -->| "Return Symbol" | E["_check_stock_data_sync"]
    E -->| "Check Quotes/Financials" | F["stock_daily_quotes & stock_financial_data"]
    end
```
Sources: [app/services/intelligent_assistant_service.py:163-208]()

---

## 5. Thread Management and Report Inbox

Conversations are segmented into distinct threads, allowing users to switch contexts, attach analysis reports, and summarize discussion threads.

- **Thread Schema**: Managed through MongoDB collections (`assistant_threads`, `assistant_messages`), linking each conversation to a `thread_id` and `user_id`.
- **Report Attachment**: Functions such as `attach_existing_report_to_thread` and `search_assistant_attachable_reports` enable users to bind generated research reports directly into active chat threads [app/routers/intelligent_assistant.py:41-43]().
- **Quality Gates**: Responses pass through `ReplyGate` and defense mechanisms (`core.assistant.defense`) to prevent fabricated tool JSON or unsourced numerical claims [app/services/intelligent_assistant_service.py:42-87]().

Sources: [app/routers/intelligent_assistant.py:31-47](), [app/services/intelligent_assistant_service.py:42-87]()

---

# Page: Core Analysis Engine

# Core Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/analysis.py](app/routers/analysis.py)
- [app/routers/scheduler.py](app/routers/scheduler.py)
- [app/routers/workflows.py](app/routers/workflows.py)
- [app/services/analysis_service.py](app/services/analysis_service.py)
- [app/services/intelligent_assistant_service.py](app/services/intelligent_assistant_service.py)
- [app/services/progress/tracker.py](app/services/progress/tracker.py)
- [app/services/scheduler_service.py](app/services/scheduler_service.py)
- [app/services/simple_analysis_service.py](app/services/simple_analysis_service.py)
- [app/services/task_analysis_service.py](app/services/task_analysis_service.py)
- [app/services/unified_analysis_engine.py](app/services/unified_analysis_engine.py)
- [app/services/unified_analysis_service.py](app/services/unified_analysis_service.py)
- [app/services/workflow_growth_service.py](app/services/workflow_growth_service.py)
- [app/utils/report_formatter.py](app/utils/report_formatter.py)
- [app/utils/report_saver.py](app/utils/report_saver.py)
- [core/api/workflow_api.py](core/api/workflow_api.py)
- [core/tools/implementations/assistant_ops/data_sync_status.py](core/tools/implementations/assistant_ops/data_sync_status.py)

</details>



The Core Analysis Engine subsystem acts as the execution backbone of TradingAgents-CN, handling the complete lifecycle of financial analysis requests. It bridges user intent with multi-agent orchestration, routing tasks through configurable workflow engines [app/services/unified_analysis_engine.py:22-30](), managing task states [app/services/task_analysis_service.py:65-85](), scaling execution via Redis queues, and persisting structured intelligence into MongoDB.

---

## 4.1. Unified Analysis Engine

The Unified Analysis Engine (`UnifiedAnalysisEngine`) and its companion service (`UnifiedAnalysisService`) provide a centralized execution router for single stock analyses, ETF valuations, portfolio assessments, and trade reviews [app/services/unified_analysis_engine.py:22-64](), [app/services/unified_analysis_service.py:51-72](). Rather than binding directly to rigid execution pipelines, the engine dynamically resolves workflow definitions (`WorkflowDefinition`) based on task types, user configuration preferences, and system defaults [app/services/unified_analysis_engine.py:66-130](). 

While legacy deployments relied on `TradingAgentsGraph` [tradingagents/graph/trading_graph.py:40-50](), current versions route execution primarily through the modular `WorkflowEngine` and `WorkflowBuilder` infrastructure, allowing dynamic analyst selection and flexible node mapping [app/services/unified_analysis_service.py:4-10]().

Unified Analysis Routing Architecture
```mermaid
graph TB
    subgraph "API_Layer"
    API_REQ["SingleAnalysisRequest /api/analysis"]
    WORKFLOW_REQ["WorkflowExecuteRequest /api/workflows"]
    end
    
    subgraph "Service_Layer"
    UNIFIED_SERV["UnifiedAnalysisService.analyze()"]
    TASK_SERV["TaskAnalysisService.execute_task()"]
    end
    
    subgraph "Engine_Layer"
    UNIFIED_ENG["UnifiedAnalysisEngine.execute_task()"]
    RESOLVE_WF["_resolve_workflow_id()"]
    WORKFLOW_ENG["WorkflowEngine.run()"]
    LEGACY_GRAPH["TradingAgentsGraph (Deprecated)"]
    end
    
    API_REQ --> UNIFIED_SERV
    WORKFLOW_REQ --> TASK_SERV
    UNIFIED_SERV --> UNIFIED_ENG
    TASK_SERV --> UNIFIED_ENG
    UNIFIED_ENG --> RESOLVE_WF
    RESOLVE_WF -->|"Workflow Mode"| WORKFLOW_ENG
    RESOLVE_WF -->|"Legacy Mode"| LEGACY_GRAPH
```

For detailed execution strategies, workflow vs. LLM routing, and legacy graph depreciation notes, see [Unified Analysis Engine](#4.1).

Sources: [app/services/unified_analysis_engine.py:22-130](), [app/services/unified_analysis_service.py:51-134]()

---

## 4.2. Analysis Service and Task Management

Task creation, status progression, cancellation handling, and result persistence are coordinated through `TaskAnalysisService` and the `UnifiedAnalysisTask` data model [app/services/task_analysis_service.py:65-143](). When a user initiates a request, a `PENDING` task record is minted in MongoDB with a unique `task_id` [app/services/task_analysis_service.py:94-143](). 

During execution, worker threads and callback handlers continuously update progress percentages, active steps, and real-time execution states in both MongoDB collections and Redis state trackers [app/services/task_analysis_service.py:183-212](). Completed payloads are sanitized and structured before final storage.

Task Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> PENDING: create_task()
    PENDING --> PROCESSING: execute_task()
    PROCESSING --> RUNNING: step_progress_update
    RUNNING --> COMPLETED: success
    RUNNING --> FAILED: exception
    RUNNING --> CANCELLED: user_cancel
    COMPLETED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

For details on the task lifecycle, background workers, and result persistence, see [Analysis Service and Task Management](#4.2).

Sources: [app/services/task_analysis_service.py:65-212](), [app/models/analysis.py:15-30]()

---

## 4.3. Research Depth Levels

To balance LLM token consumption, response latency, and analytical thoroughness, the platform provides a 5-level research depth system: **快速 (Quick)**, **基础 (Basic)**, **标准 (Standard)**, **深度 (Deep)**, and **全面 (Comprehensive)** [app/services/simple_analysis_service.py:40-46](). 

Each depth tier dictates parameters such as lookback windows, debate rounds between bull and bear researchers, selected tool groups, and LLM thinking budgets (`reasoning_effort` settings for reasoning models) [app/services/unified_analysis_service.py:122-125](), [app/routers/workflows.py:101-114]().

| Research Depth | Target Use Case | Default Debate Rounds | Reasoning Effort / Model Tier |
|---|---|---|---|
| 快速 (Quick) | Rapid screening & quick checks | 1 round | `minimal` / Quick Think LLM |
| 基础 (Basic) | Standard metric review | 2 rounds | `low` |
| 标准 (Standard) | Balanced multi-agent analysis | 3 rounds | `medium` / Deep Think LLM |
| 深度 (Deep) | Comprehensive fundamental drill-down | 5 rounds | `high` |
| 全面 (Comprehensive) | Exhaustive multi-model synthesis | 8+ rounds | `xhigh` / Max Budget |

For details on model selection matrices, debate round configurations, and runtime expectations, see [Research Depth Levels](#4.3).

Sources: [app/services/simple_analysis_service.py:40-46](), [app/services/unified_analysis_service.py:117-125]()

---

## 4.4. State Management

State coordination across multi-agent workflows is managed via state definitions under `core/state` and tracked via the `MemoryStateManager` [app/services/task_analysis_service.py:169-212](). Workflow states carry shared context including target ticker symbols, historical quotes, intermediate analyst reports (market, fundamentals, news), and debate ledgers [app/services/unified_analysis_service.py:135-207]().

State persistence relies on a dual-layer strategy: Redis maintains fast-access operational progress, step messages, and live heartbeats, while MongoDB stores historical task logs, reflection metrics, and vector-backed memory items [app/services/workflow_growth_service.py:70-116]().

For details on state models, binding managers, and persistence flows, see [State Management](#4.4).

Sources: [app/services/task_analysis_service.py:169-212](), [app/services/workflow_growth_service.py:70-116]()

---

## 4.5. Task Queue and Workers

Asynchronous and scheduled execution is powered by a Redis-backed queue service combined with background workers (`app/worker/analysis_worker.py`) and APScheduler jobs (`app/services/scheduler_service.py`) [app/routers/scheduler.py:14-18](), [app/services/analysis_service.py:33-38](). 

The queue service enforces concurrency limits per user and globally, ensuring that heavy multi-agent workloads do not exhaust provider rate limits or system memory [app/services/analysis_service.py:38](). Scheduler routes expose maintenance endpoints to trigger, pause, resume, or inspect automated periodic scans.

Background Execution and Queue Pipeline
```mermaid
graph LR
    subgraph "Trigger_Sources"
    REST_API["/api/analysis Endpoints"]
    SCHEDULER["APScheduler Jobs"]
    end
    
    subgraph "Queue_Layer"
    REDIS_QUEUE["Redis QueueService"]
    CONCURRENCY["User & Global Limits"]
    end
    
    subgraph "Worker_Execution"
    WORKER["analysis_worker.py"]
    ENGINE_RUN["UnifiedAnalysisEngine"]
    DB_PERSIST["MongoDB Storage"]
    end
    
    REST_API --> REDIS_QUEUE
    SCHEDULER --> REDIS_QUEUE
    REDIS_QUEUE --> CONCURRENCY
    CONCURRENCY --> WORKER
    WORKER --> ENGINE_RUN
    ENGINE_RUN --> DB_PERSIST
```

For details on worker topologies, queue scheduling, and endpoint routing, see [Task Queue and Workers](#4.5).

Sources: [app/services/scheduler_service.py:95-116](), [app/routers/scheduler.py:14-20]()

---

# Page: Unified Analysis Engine

# Unified Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/analysis.py](app/routers/analysis.py)
- [app/routers/scheduler.py](app/routers/scheduler.py)
- [app/routers/workflows.py](app/routers/workflows.py)
- [app/services/analysis_service.py](app/services/analysis_service.py)
- [app/services/intelligent_assistant_service.py](app/services/intelligent_assistant_service.py)
- [app/services/progress/tracker.py](app/services/progress/tracker.py)
- [app/services/scheduler_service.py](app/services/scheduler_service.py)
- [app/services/simple_analysis_service.py](app/services/simple_analysis_service.py)
- [app/services/task_analysis_service.py](app/services/task_analysis_service.py)
- [app/services/unified_analysis_engine.py](app/services/unified_analysis_engine.py)
- [app/services/unified_analysis_service.py](app/services/unified_analysis_service.py)
- [app/services/workflow_growth_service.py](app/services/workflow_growth_service.py)
- [app/utils/report_formatter.py](app/utils/report_formatter.py)
- [app/utils/report_saver.py](app/utils/report_saver.py)
- [cli/__init__.py](cli/__init__.py)
- [core/api/workflow_api.py](core/api/workflow_api.py)
- [core/tools/implementations/assistant_ops/data_sync_status.py](core/tools/implementations/assistant_ops/data_sync_status.py)
- [tradingagents/agents/__init__.py](tradingagents/agents/__init__.py)
- [tradingagents/core/__init__.py](tradingagents/core/__init__.py)
- [tradingagents/core/engine/__init__.py](tradingagents/core/engine/__init__.py)
- [tradingagents/core/engine/stock_analysis_engine.py](tradingagents/core/engine/stock_analysis_engine.py)
- [tradingagents/graph/__init__.py](tradingagents/graph/__init__.py)
- [tradingagents/graph/propagation.py](tradingagents/graph/propagation.py)

</details>



The Unified Analysis Engine serves as the central orchestration and execution hub for all analysis tasks within TradingAgents-CN. It unifies multiple execution strategies—ranging from the modern workflow engine (`WorkflowEngine`) to legacy graph implementations (`TradingAgentsGraph`) and direct LLM calls—providing dynamic routing, fallback mechanisms, and structured execution tracking.

## Purpose and Scope

The Unified Analysis Engine abstracts the complexities of running multi-agent financial analysis. It is implemented primarily via `UnifiedAnalysisEngine` and `UnifiedAnalysisService`, bridging API routers, task queues, and concrete execution backends.

Scope covered in this document:
- Execution strategies and engine selection (`workflow`, `legacy`, `llm`, `auto`).
- Workflow resolution and routing logic (workflow IDs, active user flows, fallbacks).
- Legacy engines (`TradingAgentsGraph` and `StockAnalysisEngine`) and their deprecation lifecycle.
- Integration between FastAPI routers and core execution services.

Sources: [app/services/unified_analysis_engine.py:1-35](), [app/services/unified_analysis_service.py:51-72](), [tradingagents/core/engine/stock_analysis_engine.py:61-77]()

---

## Core Architecture and Services

The engine architecture bridges user requests to the underlying execution strategies. The primary entry points are `UnifiedAnalysisService` (high-level API wrapper) and `UnifiedAnalysisEngine` (low-level orchestrator).

```mermaid
graph TB
    subgraph "API & Task Layer"
        API["app/routers/analysis.py<br/>API Endpoints"]
        TASK_SVC["app/services/task_analysis_service.py<br/>TaskAnalysisService"]
    end
    
    subgraph "Engine & Service Layer"
        UNIFIED_SVC["app/services/unified_analysis_service.py<br/>UnifiedAnalysisService"]
        UNIFIED_ENG["app/services/unified_analysis_engine.py<br/>UnifiedAnalysisEngine"]
    end
    
    subgraph "Execution Backends"
        WORKFLOW_ENG["core/workflow/engine.py<br/>WorkflowEngine"]
        STOCK_ENG["tradingagents/core/engine/stock_analysis_engine.py<br/>StockAnalysisEngine"]
        LEGACY_GRAPH["tradingagents/graph/trading_graph.py<br/>TradingAgentsGraph (Deprecated)"]
    end
    
    API --> TASK_SVC
    API --> UNIFIED_SVC
    TASK_SVC --> UNIFIED_ENG
    UNIFIED_SVC --> WORKFLOW_ENG
    UNIFIED_ENG --> WORKFLOW_ENG
    UNIFIED_ENG --> STOCK_ENG
    UNIFIED_ENG --> LEGACY_GRAPH
```

Sources: [app/routers/analysis.py:16-19](), [app/services/unified_analysis_service.py:51-75](), [app/services/unified_analysis_engine.py:22-30]()

---

## Execution Strategies and Engine Routing

`UnifiedAnalysisEngine` supports multiple engine types configured via `engine_type` parameters: `workflow`, `legacy`, `llm`, and `auto`.

| Engine Type | Code Entity / Implementation | Description |
|---|---|---|
| `workflow` | `WorkflowEngine` (`core/workflow/engine.py`) | Modern state-machine and node-based execution engine driven by workflow definitions. (Recommended) |
| `legacy` | `TradingAgentsGraph` (`tradingagents/graph/trading_graph.py`) | Older LangGraph hardcoded multi-agent pipeline. Maintained for backwards compatibility / stub runs. |
| `llm` | Direct LLM prompt dispatch | Lightweight direct generation without full multi-agent orchestration. |
| `auto` | `UnifiedAnalysisEngine._select_engine()` | Automatically evaluates task parameters and system config to pick the optimal engine. |

```mermaid
flowchart TD
    REQ["Execute Task Request<br/>UnifiedAnalysisTask"] --> RESOLVE["UnifiedAnalysisEngine.execute_task()"]
    RESOLVE --> SELECT_ENG{"Engine Type Selection<br/>_select_engine()"}
    
    SELECT_ENG -->|workflow| WORKFLOW_PATH["WorkflowEngine.run()<br/>core/workflow/engine.py"]
    SELECT_ENG -->|legacy| LEGACY_PATH["TradingAgentsGraph.propagate()<br/>tradingagents/graph/trading_graph.py"]
    SELECT_ENG -->|llm| LLM_PATH["Direct LLM Call Service"]
    SELECT_ENG -->|auto| AUTO_ROUTER{"Check Workflow Registry<br/>& System Config"}
    
    AUTO_ROUTER -->|Valid Workflow ID| WORKFLOW_PATH
    AUTO_ROUTER -->|Fallback / Legacy Flag| LEGACY_PATH
```

Sources: [app/services/unified_analysis_engine.py:133-185](), [app/services/unified_analysis_engine.py:22-35]()

---

## Workflow Resolution and Routing Logic

When executing workflow-based tasks, `UnifiedAnalysisEngine` resolves the target workflow ID through a strict priority cascade.

```mermaid
flowchart LR
    START["Resolve Workflow ID<br/>_resolve_workflow_id()"] --> P1{"1. Task explicit workflow_id?"}
    P1 -->|Yes & Exists| USE_P1["Use explicit workflow_id"]
    P1 -->|No or Invalid| P2{"2. User active workflow for type?"}
    
    P2 -->|Yes & Exists| USE_P2["Use active workflow config"]
    P2 -->|No or Invalid| P3{"3. Registry default config?"}
    
    P3 -->|Exists| USE_P3["Use registry default workflow_id"]
    P3 -->|Missing| USE_P4["Fallback to system hardcoded default"]
```

Sources: [app/services/unified_analysis_engine.py:66-130]()

---

## Legacy Engines: TradingAgentsGraph & StockAnalysisEngine

The codebase retains legacy execution structures for comparison and fallback purposes, though modern deployments exclusively utilize the `WorkflowEngine`.

### `TradingAgentsGraph`
Located in `tradingagents/graph/trading_graph.py`, this class coordinated early versions of the multi-agent trading analysis graph. As of recent versions, invocation throws a deprecation notice pointing toward the workflow system [app/services/analysis_service.py:109-122]().

### `StockAnalysisEngine`
Located in `tradingagents/core/engine/stock_analysis_engine.py`, `StockAnalysisEngine` provides phase-based execution (`AnalysisPhase.DATA_COLLECTION`, `AnalysisPhase.ANALYSTS`, `AnalysisPhase.RESEARCH_DEBATE`, `AnalysisPhase.TRADE_DECISION`, `AnalysisPhase.RISK_ASSESSMENT`) using data contracts and context managers.

```mermaid
graph TB
    subgraph "Legacy StockAnalysisEngine"
        SAE["StockAnalysisEngine<br/>tradingagents/core/engine/stock_analysis_engine.py"]
        PHASE_COLL["AnalysisPhase.DATA_COLLECTION"]
        PHASE_ANAL["AnalysisPhase.ANALYSTS"]
        PHASE_DEBATE["AnalysisPhase.RESEARCH_DEBATE"]
        PHASE_DEC["AnalysisPhase.TRADE_DECISION"]
        PHASE_RISK["AnalysisPhase.RISK_ASSESSMENT"]
        
        SAE --> PHASE_COLL
        SAE --> PHASE_ANAL
        SAE --> PHASE_DEBATE
        SAE --> PHASE_DEC
        SAE --> PHASE_RISK
    end
```

Sources: [tradingagents/core/engine/stock_analysis_engine.py:61-204](), [app/services/analysis_service.py:109-122]()

---

# Page: Analysis Service and Task Management

# Analysis Service and Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/analysis.py](app/routers/analysis.py)
- [app/routers/scheduler.py](app/routers/scheduler.py)
- [app/routers/workflows.py](app/routers/workflows.py)
- [app/services/analysis_service.py](app/services/analysis_service.py)
- [app/services/intelligent_assistant_service.py](app/services/intelligent_assistant_service.py)
- [app/services/progress/tracker.py](app/services/progress/tracker.py)
- [app/services/scheduler_service.py](app/services/scheduler_service.py)
- [app/services/simple_analysis_service.py](app/services/simple_analysis_service.py)
- [app/services/task_analysis_service.py](app/services/task_analysis_service.py)
- [app/services/unified_analysis_engine.py](app/services/unified_analysis_engine.py)
- [app/services/unified_analysis_service.py](app/services/unified_analysis_service.py)
- [app/services/workflow_growth_service.py](app/services/workflow_growth_service.py)
- [app/utils/report_formatter.py](app/utils/report_formatter.py)
- [app/utils/report_saver.py](app/utils/report_saver.py)
- [core/api/workflow_api.py](core/api/workflow_api.py)
- [core/tools/implementations/assistant_ops/data_sync_status.py](core/tools/implementations/assistant_ops/data_sync_status.py)
- [tests/acceptance/test_04_analysis.py](tests/acceptance/test_04_analysis.py)
- [tests/test_async_analysis.py](tests/test_async_analysis.py)
- [tests/test_frontend_backend_integration.py](tests/test_frontend_backend_integration.py)
- [tests/test_frontend_display.py](tests/test_frontend_display.py)
- [tests/test_non_blocking.py](tests/test_non_blocking.py)
- [tests/test_quick_async.py](tests/test_quick_async.py)
- [tests/test_quick_fix.py](tests/test_quick_fix.py)

</details>



## Purpose and Scope

This document covers the analysis service layer responsible for creating, managing, and executing stock and financial analysis tasks in TradingAgents-CN. The service acts as the orchestration bridge between the FastAPI backend routers and the underlying workflow execution engines (`WorkflowEngine` and `UnifiedAnalysisEngine`), providing asynchronous task scheduling, multi-layer progress tracking, task cancellation, and structured result persistence.

For information about the underlying workflow engine and agent orchestration, see [Unified Analysis Engine](#4.1) and [Workflow Engine and Builder](#17.1). For state management details, see [State Management](#4.4). For task queue and worker architecture, see [Task Queue and Workers](#4.5).

Sources: `[app/services/task_analysis_service.py:1-64]()`, `[app/services/unified_analysis_service.py:1-55]()`

## Core Service Components

The analysis service layer centers around `TaskAnalysisService` and `UnifiedAnalysisEngine`, managing tasks represented by the `UnifiedAnalysisTask` data model.

### TaskAnalysisService

The `TaskAnalysisService` class (`[app/services/task_analysis_service.py:65-143]()`) provides the primary service facade for creating, querying, and executing analysis tasks bound to user sessions.

- **Task Creation**: Instantiates `UnifiedAnalysisTask` records with unique `task_id` strings, user bindings, parameter payloads, and execution strategies.
- **Engine Delegation**: Routes execution requests through `UnifiedAnalysisEngine` (`[app/services/unified_analysis_engine.py:22-35]()`).
- **Progress Propagation**: Updates task states synchronously across MongoDB collections and the in-memory `MemoryStateManager`.

```python
class TaskAnalysisService:
    def __init__(self):
        self.engine = UnifiedAnalysisEngine()
        self.db = get_mongo_db()
        self.collection = self.db.unified_analysis_tasks
        self.logger = logger
```

### UnifiedAnalysisEngine

The `UnifiedAnalysisEngine` class (`[app/services/unified_analysis_engine.py:22-35]()`) resolves appropriate workflow definitions and dispatches task payloads. It evaluates workflow existence across built-in presets, database collections, and user preferences before execution.

```mermaid
graph TB
    subgraph "API & Routers"
        AnalysisRouter["Analysis Router<br/>app/routers/analysis.py"]
        WorkflowRouter["Workflow Router<br/>app/routers/workflows.py"]
    end
    
    subgraph "Service Layer"
        TaskService["TaskAnalysisService<br/>app/services/task_analysis_service.py"]
        UniEngine["UnifiedAnalysisEngine<br/>app/services/unified_analysis_engine.py"]
    end
    
    subgraph "Execution & State"
        WorkflowEngine["WorkflowEngine<br/>core/workflow/engine.py"]
        MemoryMgr["MemoryStateManager<br/>app/services/memory_state_manager.py"]
    end
    
    subgraph "Persistence"
    subgraph "Persistence"
        MongoDB[("MongoDB<br/>unified_analysis_tasks<br/>analysis_reports")]
    end
    
    AnalysisRouter --> TaskService
    WorkflowRouter --> TaskService
    TaskService --> UniEngine
    UniEngine --> WorkflowEngine
    TaskService --> MemoryMgr
    TaskService --> MongoDB
    WorkflowEngine --> MongoDB
```

Sources: `[app/services/task_analysis_service.py:65-143]()`, `[app/services/unified_analysis_engine.py:22-65]()`

## Unified Analysis Task Lifecycle

Analysis tasks move through a deterministic lifecycle managed by status enums (`AnalysisStatus`: `PENDING`, `PROCESSING`, `COMPLETED`, `FAILED`, `CANCELLED`).

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> PENDING : create_task()
    PENDING --> PROCESSING : execute_task()
    PROCESSING --> COMPLETED : Execution Success
    PROCESSING --> FAILED : Execution Error
    PROCESSING --> CANCELLED : User Cancellation
    COMPLETED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

1. **PENDING**: The task document is generated with `uuid.uuid4()`, validated against parameters, and saved to the `unified_analysis_tasks` collection (`[app/services/task_analysis_service.py:120-143]()`).
2. **PROCESSING**: Background execution acquires the task, updates `started_at`, and increments progress via wrapped callbacks (`[app/services/task_analysis_service.py:184-212]()`).
3. **COMPLETED / FAILED / CANCELLED**: Final states write structured outputs to `analysis_reports` and clean up execution handles.

Sources: `[app/services/task_analysis_service.py:120-212]()`, `[app/models/analysis.py:15-30]()`

## Background Execution and Concurrency

Execution can be triggered via FastAPI background tasks or background worker loops.

### Execution Sequence

```mermaid
sequenceDiagram
    participant Client as API Client
    participant Router as /api/analysis
    participant Service as TaskAnalysisService
    participant Engine as UnifiedAnalysisEngine
    participant Memory as MemoryStateManager
    participant DB as MongoDB

    Client->>Router: POST /api/analysis/unified
    Router->>Service: create_task(user_id, task_type, params)
    Service->>DB: Insert UnifiedAnalysisTask (PENDING)
    Service-->>Router: Task Object
    Router-->>Client: {task_id, status: "pending"}
    
    Note over Router: Background Task Triggered
    Router->>Service: execute_task(task_id, progress_callback)
    Service->>Memory: Get/Create Task Memory State
    Service->>Engine: execute_task(task, progress_callback)
    
    loop Progress Updates
        Engine->>Service: wrapped_progress_callback(pct, msg)
        Service->>DB: Update task progress & step
        Service->>Memory: Update memory state
    end
    
    Engine-->>Service: Execution Results
    Service->>DB: Save analysis_reports & update task (COMPLETED)
```

### Cancellation Handling

During execution, `wrapped_progress_callback` inspects task cancellation flags (`[app/services/task_analysis_service.py:186-190]()`):

```python
if await self._is_task_cancelled(task.task_id):
    self.logger.warning(f"⚠️ 任务已被取消: {task.task_id}")
    raise TaskCancelledException(f"任务 {task.task_id} 已被用户取消")
```

If triggered, a `TaskCancelledException` halts the workflow loop safely.

Sources: `[app/services/task_analysis_service.py:145-212]()`, `[app/routers/analysis.py:1-50]()`

## Result Persistence and Memory Growth

Completed tasks generate comprehensive analysis output documents that are saved to MongoDB and integrated with the agent growth memory service.

### Result Document Structure

Results are stored in the `analysis_reports` collection:

```javascript
{
  "analysis_id": "uuid",
  "task_id": "uuid",
  "user_id": "ObjectId",
  "stock_symbol": "000858",
  "status": "completed",
  "summary": "markdown text",
  "recommendation": "乐观 / 中性 / 审慎",
  "confidence_score": 88.5,
  "reports": {
    "market_report": "...",
    "fundamentals_report": "...",
    "investment_debate_state": "..."
  },
  "created_at": "ISODate"
}
```

### Workflow Growth Pipeline

Once a task completes successfully, `WorkflowGrowthService` (`[app/services/workflow_growth_service.py:67-116]()`) parses the execution result and extracts candidate memories and agent growth suggestions for review:

```python
async def process_completed_task(
    task: UnifiedAnalysisTask,
    raw_result: Dict[str, Any],
    formatted_result: Dict[str, Any],
    analysis_id: Optional[str] = None,
) -> TaskGrowthContext:
    existing = await self._get_task_growth_context(str(task.user_id), task.task_id)
    if existing and (existing.memory_items_count > 0 or existing.suggestions_count > 0):
        return existing
    ...
```

Sources: `[app/services/workflow_growth_service.py:67-116]()`, `[app/routers/analysis.py:40-132]()`

## Error Handling and Task Cancellation

The service implements robust error boundaries:
- **Parameter Validation**: Invalid task parameters raise `ValueError` prior to state creation (`[app/services/unified_analysis_engine.py:166-173]()`).
- **Graceful Failure Recording**: Uncaught exceptions during execution update task records to `FAILED`, storing the stack trace message in MongoDB (`[app/services/task_analysis_service.py:210-2393]()`).
- **Cancellation Endpoints**: Users can issue cancellation requests which update the Redis cache and MongoDB status (`[app/routers/scheduler.py:76-134]()`, `[app/services/scheduler_service.py:90-197]()`).

Sources: `[app/services/unified_analysis_engine.py:166-173]()`, `[app/services/task_analysis_service.py:210-2393]()`, `[app/routers/scheduler.py:76-134]()`

---

# Page: Research Depth Levels

# Research Depth Levels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/ModelConfig.vue](frontend/src/components/ModelConfig.vue)
- [frontend/src/views/Analysis/SingleAnalysis.vue](frontend/src/views/Analysis/SingleAnalysis.vue)
- [frontend/src/views/Favorites/index.vue](frontend/src/views/Favorites/index.vue)
- [frontend/src/views/Reports/ReportDetail.vue](frontend/src/views/Reports/ReportDetail.vue)
- [frontend/src/views/Stocks/Detail.vue](frontend/src/views/Stocks/Detail.vue)
- [tests/integration/test_debate_workflow.py](tests/integration/test_debate_workflow.py)
- [tests/test_conditional_logic_config.py](tests/test_conditional_logic_config.py)
- [tests/test_debate_flow_simulation.py](tests/test_debate_flow_simulation.py)
- [tests/test_node_mapping_fix.py](tests/test_node_mapping_fix.py)
- [tests/test_paper_trading_name_field.py](tests/test_paper_trading_name_field.py)
- [tests/test_progress_time_calculation.py](tests/test_progress_time_calculation.py)
- [tests/test_progress_time_fix.py](tests/test_progress_time_fix.py)
- [tests/test_research_depth_5_levels.py](tests/test_research_depth_5_levels.py)
- [tests/test_research_depth_mapping.py](tests/test_research_depth_mapping.py)
- [tests/test_status_api_time_fix.py](tests/test_status_api_time_fix.py)
- [tests/test_step_name_message_separation.py](tests/test_step_name_message_separation.py)

</details>



## Purpose and Scope

This document details the **research depth level system** in TradingAgents-CN, which controls the thoroughness, debate rounds, and execution runtimes of multi-agent financial analysis tasks. Research depth directly influences configuration parameters such as `max_debate_rounds` in `ConditionalLogic`, memory toggles, and expected execution timeouts tracked by `RedisProgressTracker`.

For details on workflow execution, see [Unified Analysis Engine](#4.1). For task background processing, see [Analysis Service and Task Management](#4.2).

Sources: [app/services/simple_analysis_service.py:372-589](), [tradingagents/graph/conditional_logic.py:1-125]()

## Overview of the 5-Level System

The platform standardizes analysis thoroughness into **5 distinct depth levels** (Chinese: 快速, 基础, 标准, 深度, 全面). These levels are exposed in the frontend component [frontend/src/views/Analysis/SingleAnalysis.vue:128-144]() and handled backend-side via configuration generators.

| Level | Chinese Name | English Equivalent | Target Runtime | Primary Use Case |
|-------|-------------|-------------------|----------------|------------------|
| 1 | 快速 | Quick | 2–4 minutes | Rapid intraday market scans |
| 2 | 基础 | Basic | 4–6 minutes | Initial due diligence |
| 3 | 标准 | Standard | 6–10 minutes | Balanced general analysis (Default) |
| 4 | 深度 | Deep | 10–15 minutes | In-depth valuation & multi-round debate |
| 5 | 全面 | Comprehensive | 15–25 minutes | Institutional-grade thoroughness |

Sources: [app/models/analysis.py:33-42](), [frontend/src/views/Analysis/SingleAnalysis.vue:128-144]()

## Depth Level to Configuration Mapping

### Configuration Parameters Matrix

The mapping from user-facing depth options to underlying execution logic is performed by `create_analysis_config()` [app/services/simple_analysis_service.py:372-589](). This function normalizes numeric (`1-5`) or string-based inputs into standard Chinese descriptors and populates graph parameters.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserChoice["User Depth Selection<br/>(1-5 or '快速'/'标准'/'全面')"]
    end
    
    subgraph "Code Entity Space"
        Normalize["simple_analysis_service.py<br/>create_analysis_config()"]
        CondLogic["ConditionalLogic<br/>tradingagents/graph/conditional_logic.py"]
        Graph["TradingAgentsGraph<br/>tradingagents/graph/trading_graph.py"]
    end
    
    subgraph "Parameters Output"
        Debate["max_debate_rounds"]
        Risk["max_risk_discuss_rounds"]
        Mem["memory_enabled"]
    end

    UserChoice --> Normalize
    Normalize -->|Map Level 1-5| CondLogic
    CondLogic --> Debate
    CondLogic --> Risk
    Normalize --> Mem
    CondLogic --> Graph
```

**Level Configuration Rules:**

| Depth Level | `max_debate_rounds` | `max_risk_discuss_rounds` | `memory_enabled` |
|-------------|---------------------|---------------------------|------------------|
| 1 (快速) | 1 | 1 | `False` |
| 2 (基础) | 1 | 1 | `True` |
| 3 (标准) | 1 | 2 | `True` |
| 4 (深度) | 2 | 2 | `True` |
| 5 (全面) | 3 | 3 | `True` |

Sources: [app/services/simple_analysis_service.py:398-492](), [tests/test_conditional_logic_config.py:89-119]()

### Conditional Logic and Debate Iterations

The debate loops between `Bull Researcher`, `Bear Researcher`, and risk analysts (`Risky Analyst`, `Safe Analyst`, `Neutral Analyst`) are governed by `ConditionalLogic` in `tradingagents/graph/conditional_logic.py`. 

```mermaid
sequenceDiagram
    participant Engine as WorkflowEngine / Graph
    participant Logic as ConditionalLogic
    participant State as AgentState / InvestDebateState
    
    Engine->>Logic: should_continue_debate(state)
    Logic->>State: Read debate count & current speaker
    
    alt count < (max_debate_rounds * 2)
        Logic-->>Engine: Return next debater (Bull/Bear)
    else count >= threshold
        Logic-->>Engine: Transition to Research Manager
    end
```

For instance, in Level 4 (`max_debate_rounds = 2`), the investment debate executes 4 turns (`Bull -> Bear -> Bull -> Bear`) before concluding to the `Research Manager` [tests/test_debate_flow_simulation.py:13-46]().

Sources: [tradingagents/graph/conditional_logic.py:1-125](), [tests/test_debate_flow_simulation.py:13-75]()

## Runtime Estimation and Progress Tracking

Task execution duration scales with research depth. The service [app/services/progress/tracker.py:RedisProgressTracker]() utilizes `_get_base_total_time()` to compute expected durations for progress bars and time remaining estimates.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Tracker["RedisProgressTracker<br/>app/services/progress/tracker.py"]
        BaseTime["_get_base_total_time()<br/>Calculates baseline seconds"]
        Calc["Elapsed + Remaining = Estimated Total"]
    end
    
    subgraph "Test Verification"
        TestTime["tests/test_progress_time_fix.py"]
        TestCalc["tests/test_progress_time_calculation.py"]
    end

    Tracker --> BaseTime
    BaseTime --> Calc
    TestTime --> Tracker
    TestCalc --> Tracker
```

Expected baseline total times calculated by `RedisProgressTracker`:
- **Level 1 (快速):** ~100–300 seconds
- **Level 3 (标准):** ~300–500 seconds
- **Level 5 (全面):** ~600–900+ seconds (depending on LLM provider responsiveness and token generation caps).

Sources: [app/services/progress/tracker.py](), [tests/test_progress_time_fix.py:103-118]()

## Model Selection Strategy across Depth Levels

Users can assign distinct models for quick thinking versus deep reasoning via `ModelConfig.vue` [frontend/src/components/ModelConfig.vue:9-88](). 

- **Quick Analysis Model:** Used for parallel analyst tasks (Market, Fundamentals, News, Social) where response speed is critical.
- **Deep Decision Model:** Used for synthesis stages, research manager aggregation, investment debates, and risk judging where higher capability levels (Levels 4-5 flagships) are required.

Sources: [frontend/src/components/ModelConfig.vue:9-89]()

Sources: [app/services/simple_analysis_service.py:372-589](), [tradingagents/graph/conditional_logic.py:1-125](), [app/services/progress/tracker.py](), [frontend/src/components/ModelConfig.vue:1-119]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/config/binding_manager.py](core/config/binding_manager.py)
- [core/state/__init__.py](core/state/__init__.py)
- [core/state/builder.py](core/state/builder.py)
- [core/state/models.py](core/state/models.py)
- [core/state/registry.py](core/state/registry.py)
- [tradingagents/core/contracts/__init__.py](tradingagents/core/contracts/__init__.py)
- [tradingagents/core/contracts/analysts.py](tradingagents/core/contracts/analysts.py)
- [tradingagents/core/contracts/traders.py](tradingagents/core/contracts/traders.py)
- [tradingagents/core/engine/analysis_context.py](tradingagents/core/engine/analysis_context.py)
- [tradingagents/core/engine/data_access_manager.py](tradingagents/core/engine/data_access_manager.py)
- [tradingagents/core/engine/data_contract.py](tradingagents/core/engine/data_contract.py)

</details>



This page details the state management architecture in `TradingAgents-CN`, covering the dynamic workflow state schema builder (`core/state`), data contracts and access control (`tradingagents/core/engine`), hierarchical analysis contexts (`AnalysisContext`), tool-agent binding management (`core/config/binding_manager.py`), and multi-layer persistence across Redis and MongoDB.

Sources: [core/state/builder.py:1-113](), [core/state/models.py:1-189](), [core/state/registry.py:1-142](), [core/config/binding_manager.py:1-214](), [tradingagents/core/engine/analysis_context.py:1-190](), [tradingagents/core/engine/data_contract.py:1-153](), [tradingagents/core/engine/data_access_manager.py:1-243]()

---

## 1. Dynamic State Models and Schema Builder (`core/state`)

The `core/state` package handles dynamic generation of state schemas for LangGraph workflows based on selected agent metadata and input/output definitions.

### Key Classes and Data Structures

- `FieldType` (`[core/state/models.py:12-20]()`): Enum specifying supported field types (`string`, `number`, `boolean`, `object`, `array`, `list[BaseMessage]`).
- `StateFieldDefinition` (`[core/state/models.py:22-38]()`): Pydantic model describing individual state fields, their types, required flags, defaults, and source agent IDs.
- `AgentIODefinition` (`[core/state/models.py:40-89]()`): Declares inputs, outputs, and fields read by specific agents. Provides `validate_state(state)` to check missing required inputs.
- `WorkflowStateSchema` (`[core/state/models.py:91-189]()`): Represents the comprehensive state structure of a workflow, maintaining input/output field separation, agent dependency tracking, and Kahn algorithm-based topological execution sorting (`get_execution_order()`).
- `StateSchemaBuilder` (`[core/state/builder.py:21-195]()`): Dynamically aggregates agent I/O definitions to construct `WorkflowStateSchema` instances.
- `StateRegistry` (`[core/state/registry.py:17-130]()`): Singleton registry caching `WorkflowStateSchema` and generated `TypedDict` state classes per workflow ID.

```mermaid
graph TD
    subgraph "Code Entity Space: core/state"
        SR["StateRegistry<br/>get_or_build()"] --> SSB["StateSchemaBuilder<br/>build_from_agents()"]
        SSB --> WSS["WorkflowStateSchema<br/>fields, input_fields, output_fields"]
        SSB --> AID["AgentIODefinition<br/>inputs, outputs, reads_from"]
        WSS --> SFD["StateFieldDefinition<br/>name, type, source_agent"]
    end
    
    subgraph "Consumer"
        Graph["LangGraph Workflow<br/>TypedDict State Class"]
    end

    SR -->|"get_state_class()"| Graph

    style SR fill:none
    style SSB fill:none
    style WSS fill:none
    style AID fill:none
    style SFD fill:none
    style Graph fill:none
```

Sources: [core/state/models.py:1-189](), [core/state/builder.py:1-195](), [core/state/registry.py:1-130]()

---

## 2. Declarative Data Contracts and Access Management (`tradingagents/core/engine`)

To enforce strict boundary controls and auditability across multi-agent pipelines, `TradingAgents-CN` uses declarative data contracts and an access manager.

### Data Layers and Contracts

- `DataLayer` (`[tradingagents/core/engine/data_contract.py:16-32]()`): Enum defining five distinct state tiers:
  - `CONTEXT`: Base parameters (ticker, trade date, market type).
  - `RAW_DATA`: Unprocessed market feeds (price, news, financials).
  - `ANALYSIS_DATA`: Structured indicators and metrics (technical, valuation).
  - `REPORTS`: Textual analysis reports generated by analysts.
  - `DECISIONS`: Trading signals, risk assessments, and debate history.
- `DataAccess` (`[tradingagents/core/engine/data_contract.py:35-66]()`): Specifies layer access requirements, field subsets, and necessity (`required`).
- `AgentDataContract` (`[tradingagents/core/engine/data_contract.py:68-153]()`): Declares inputs, outputs, and agent dependencies (`depends_on`). Aggregated dictionaries like `ANALYST_CONTRACTS` and `TRADER_CONTRACTS` are defined under `[tradingagents/core/contracts/__init__.py:36-40]()`.
- `DataAccessManager` (`[tradingagents/core/engine/data_access_manager.py:32-243]()`): Enforces permissions during read/write operations on `AnalysisContext`, validating access against `AgentDataContract` and logging access entries.

```mermaid
sequenceDiagram
    participant Agent as Agent Node
    participant DAM as DataAccessManager
    participant AC as AnalysisContext
    participant Contract as AgentDataContract

    Agent->>DAM: get_data(agent_id, contract)
    DAM->>Contract: validate inputs & fields
    DAM->>AC: get_layer(access.layer)
    AC-->>DAM: layer_data subset
    DAM->>DAM: _log_access(agent_id, layer, fields, "read")
    DAM-->>Agent: aggregated input dict

    Agent->>DAM: set_data(agent_id, contract, outputs)
    DAM->>Contract: validate outputs & fields
    DAM->>AC: set(layer, field_name, value, source=agent_id)
    AC->>AC: update lineage (layer.field -> agent_id)
    DAM->>DAM: _log_access(agent_id, layer, [field], "write")
```

Sources: [tradingagents/core/engine/data_contract.py:1-153](), [tradingagents/core/engine/data_access_manager.py:1-243](), [tradingagents/core/contracts/__init__.py:1-65]()

---

## 3. Analysis Context and Legacy Compatibility (`AnalysisContext`)

`AnalysisContext` (`[tradingagents/core/engine/analysis_context.py:18-190]()`) serves as the core container for the 5-layer state architecture while supporting backwards compatibility with legacy `AgentState` dictionaries.

### Key Methods

- `get(layer, field_name, default)` (`[tradingagents/core/engine/analysis_context.py:63-76]()`): Retrieves field values from the specified `DataLayer`.
- `set(layer, field_name, value, source)` (`[tradingagents/core/engine/analysis_context.py:78-96]()`): Updates layer data and registers data lineage tracking (`data_lineage[layer.field] = source`).
- `to_legacy_state()` / `from_legacy_state()` (`[tradingagents/core/engine/analysis_context.py:121-182]()`): Serializes/deserializes current context attributes into legacy flat dictionary states (`company_of_interest`, `market_report`, `investment_debate_state`, etc.).

Sources: [tradingagents/core/engine/analysis_context.py:1-190]()

---

## 4. Binding Manager & Tool-Agent State Bindings (`BindingManager`)

`BindingManager` (`[core/config/binding_manager.py:26-214]()`) manages tool-to-agent and agent-to-workflow bindings with database prioritization over static code configurations.

### Resolution Flow

- `get_tools_for_agent(agent_id)` (`[core/config/binding_manager.py:80-130]()`):
  1. Checks local cache (`self._cache["tool_agent"]`) respecting 5-minute TTL (`_is_cache_valid()`).
  2. Queries MongoDB collection `tool_agent_bindings` if database connection is available.
  3. Falls back to code-defined `BUILTIN_AGENTS` (`[core/config/binding_manager.py:199-206]()`).
  4. Normalizes and validates tool IDs through `_normalize_tool_ids()` (`[core/config/binding_manager.py:132-197]()`), applying legacy rewrite rules (`LEGACY_AGENT_TOOL_REWRITES`) and checking `ToolRegistry`.

```mermaid
graph TB
    subgraph "Code Entity Space: core/config/binding_manager.py"
        BM["BindingManager<br/>get_tools_for_agent()"] --> CheckCache{"Cache Valid?"}
        CheckCache -->|"Yes"| ReturnCached["Return Cached Tool IDs"]
        CheckCache -->|"No"| QueryDB["Query MongoDB<br/>tool_agent_bindings collection"]
        QueryDB -->|"Results Found"| Norm["_normalize_tool_ids()"]
        QueryDB -->|"Empty / No DB"| CodeConfig["_get_default_tools_for_agent()<br/>BUILTIN_AGENTS"]
        CodeConfig --> Norm
        Norm --> Validate["ToolRegistry.has_tool()"]
        Validate --> ApplyRewrites["Apply LEGACY_AGENT_TOOL_REWRITES"]
        ApplyRewrites --> CacheResult["Update Cache & TTL"]
        CacheResult --> ReturnFinal["Return Tool ID List"]
    end

    style BM fill:none
    style CheckCache fill:none
    style QueryDB fill:none
    style Norm fill:none
    style Validate fill:none
    style ApplyRewrites fill:none
```

Sources: [core/config/binding_manager.py:1-214]()

---

## 5. State Persistence and Flow Summary

State persistence spans memory, Redis, and MongoDB across analysis task lifecycles:

| Storage Tier | Target Entity | Access Latency | Durability & Scope |
| :--- | :--- | :--- | :--- |
| **Memory (`MemoryStateManager`)** | `TaskState` / active states | Microseconds | Single process lifetime |
| **Redis (`RedisProgressTracker`)** | Progress percentage & metrics | Milliseconds | Distributed, 24h TTL |
| **MongoDB** | `analysis_tasks`, `analysis_reports` | Tens of ms | Permanent storage & audit history |

Sources: [core/state/models.py:1-189](), [tradingagents/core/engine/analysis_context.py:1-190](), [core/config/binding_manager.py:1-214]()

---

# Page: Task Queue and Workers

# Task Queue and Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/redis_client.py](app/core/redis_client.py)
- [app/routers/unified_tasks.py](app/routers/unified_tasks.py)
- [app/routers/workflow_api.py](app/routers/workflow_api.py)
- [app/services/queue/__init__.py](app/services/queue/__init__.py)
- [app/services/queue/helpers.py](app/services/queue/helpers.py)
- [app/services/queue/keys.py](app/services/queue/keys.py)
- [app/services/queue_service.py](app/services/queue_service.py)
- [app/worker/analysis_worker.py](app/worker/analysis_worker.py)
- [cli/akshare_init.py](cli/akshare_init.py)
- [cli/tushare_init.py](cli/tushare_init.py)
- [frontend/src/api/unifiedTasks.ts](frontend/src/api/unifiedTasks.ts)
- [frontend/src/views/Queue/index.vue](frontend/src/views/Queue/index.vue)
- [frontend/src/views/Tasks/TaskCenter.vue](frontend/src/views/Tasks/TaskCenter.vue)
- [frontend/src/views/Tasks/UnifiedTaskCenter.vue](frontend/src/views/Tasks/UnifiedTaskCenter.vue)
- [tests/skills/test_create_cashflow_skill.py](tests/skills/test_create_cashflow_skill.py)
- [tests/test_akshare_code_format.py](tests/test_akshare_code_format.py)
- [tests/test_code_normalization.py](tests/test_code_normalization.py)
- [tests/test_model_config.py](tests/test_model_config.py)
- [tests/test_quotes_ingestion.py](tests/test_quotes_ingestion.py)

</details>



This page details the implementation of the asynchronous task queue, worker processes, scheduler jobs, and unified task management endpoints in TradingAgents-CN. The system leverages Redis for distributed task coordination, FIFO queuing, concurrency management, and Just-In-Time (JIT) data synchronization before executing multi-agent financial workflows.

---

## 1. Redis Queue Service and Architecture

The queue subsystem (`app/services/queue_service.py` and `app/services/queue/`) handles task serialization, state transitions, priority handling, and concurrency limits across users and the global system [app/services/queue_service.py:1-45]().

### Core Components
- **`QueueService`**: The primary Redis-backed queue manager defined in `app/services/queue_service.py` [app/services/queue_service.py:45-53](). It communicates with Redis asynchronously using `redis.asyncio.Redis` [app/services/queue_service.py:14-14]().
- **Parameter Sanitization**: The `_clean_params_for_json()` method converts un-serializable objects (such as Pydantic models, datetimes, and arbitrary Python objects) into JSON-compliant structures prior to Redis hash persistence [app/services/queue_service.py:54-129]().
- **Task Enqueue / Dequeue**: Tasks are pushed to the ready list (`READY_LIST`) via `enqueue_task()` and fetched sequentially via `dequeue_task()` [app/services/queue_service.py:130-194]().

```mermaid
graph TD
  A["Client Request"] --> B["QueueService.enqueue_task"]
  B --> C["Redis Hash: task:{task_id}"]
  B --> D["Redis List: READY_LIST"]
  D --> E["AnalysisWorker.dequeue_task"]
  E --> F["Worker Execution Thread"]

  sub5["Sources: app/services/queue_service.py:130-195"]
  style sub5 fill:none,stroke:none
```
Sources: `app/services/queue_service.py:45-195`

---

## 2. Analysis Worker and JIT Data Synchronization

The background worker process (`app/worker/analysis_worker.py`) consumes tasks from the Redis queue and triggers the multi-agent financial analysis pipeline [app/worker/analysis_worker.py:1-30]().

### Just-In-Time (JIT) Stock Data Synchronization
Before executing the workflow, `jit_sync_stock_data()` ensures that fresh historical and market quotes are fetched from external providers (Tushare, AKShare, BaoStock) and committed to MongoDB [app/worker/analysis_worker.py:33-111]().

- **Security Type Filtering**: ETF and FUND securities bypass standard equity JIT validation [app/worker/analysis_worker.py:69-84]().
- **Freshness Verification**: The worker checks the latest trade date against cached trading calendar data to confirm whether historical data is up to date [app/worker/analysis_worker.py:131-169]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    AW["AnalysisWorker"] --> JIT["jit_sync_stock_data()"]
    JIT --> STU["StockUtils.identify_security_type()"]
    JIT --> DSP["get_enabled_data_sources_async()"]
    JIT --> HDS["HistoricalDataService"]
  end
  subgraph "Natural Language Space"
    AW -->|"Consumes Queue"| JIT
    JIT -->|"Validates & Fetches"| DSP
  end
```
Sources: `app/worker/analysis_worker.py:33-126`

---

## 3. Unified Task Management and Endpoints

TradingAgents-CN exposes a unified REST interface (`app/routers/unified_tasks.py`) and frontend dashboard (`frontend/src/views/Tasks/UnifiedTaskCenter.vue`) to monitor and manage all task types (stock analysis, ETF analysis, position review, trade reviews) [app/routers/unified_tasks.py:1-20](), [frontend/src/views/Tasks/UnifiedTaskCenter.vue:1-10]().

### Key API Endpoints (`/api/v2/tasks`)
- `GET /api/v2/tasks/list`: Retrieves paginated or complete user task lists filtered by `task_type`, `status`, and stock symbol [app/routers/unified_tasks.py:54-90]().
- `GET /api/v2/tasks/statistics`: Computes aggregate counts of pending, processing, completed, failed, and cancelled tasks [app/routers/unified_tasks.py:130-152]().
- `DELETE /api/v2/tasks/{task_id}`: Cancels or terminates an active or queued task [app/routers/unified_tasks.py:189-220]().

Sources: `app/routers/unified_tasks.py:54-220`, `frontend/src/views/Tasks/UnifiedTaskCenter.vue:1-120`

---

## 4. Workflow API and Execution Modes

The workflow router (`app/routers/workflow_api.py`) handles synchronous and asynchronous workflow execution triggers [app/routers/workflow_api.py:1-15]().

```mermaid
sequenceDiagram
    participant Client
    participant Router as workflow_api.py
    participant Service as TaskAnalysisService
    participant Worker as AnalysisWorker

    Client->>Router: POST /api/v1/workflow/execute
    Router->>Service: Create task & assign task_type
    alt Async Mode (default)
        Router-->>Client: Return task_id & status (200 OK)
        Service->>Worker: Enqueue task in Redis
    else Sync Mode
        Service->>Worker: Execute inline with timeout
        Worker-->>Router: Return execution results
        Router-->>Client: Return full analysis payload
    end
```
Sources: `app/routers/workflow_api.py:134-187`, `app/services/task_analysis_service.py`

Sources: `app/routers/workflow_api.py:134-187`

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agents/adapters/bear_researcher_v2.py](core/agents/adapters/bear_researcher_v2.py)
- [core/agents/adapters/chip_distribution_analyst_v2.py](core/agents/adapters/chip_distribution_analyst_v2.py)
- [core/agents/adapters/fundamentals_analyst_v2.py](core/agents/adapters/fundamentals_analyst_v2.py)
- [core/agents/adapters/review/review_manager.py](core/agents/adapters/review/review_manager.py)
- [core/agents/adapters/review/review_manager_v2.py](core/agents/adapters/review/review_manager_v2.py)
- [core/agents/analyst.py](core/agents/analyst.py)
- [core/agents/assertion_executor.py](core/agents/assertion_executor.py)
- [core/agents/config.py](core/agents/config.py)
- [core/agents/manager.py](core/agents/manager.py)
- [core/agents/post_processors/data_preparer_v2.py](core/agents/post_processors/data_preparer_v2.py)
- [core/agents/post_processors/report_generator_v2.py](core/agents/post_processors/report_generator_v2.py)
- [core/agents/researcher.py](core/agents/researcher.py)
- [core/agents/trader.py](core/agents/trader.py)
- [core/agents/universal.py](core/agents/universal.py)
- [core/workflow/builder.py](core/workflow/builder.py)

</details>



The Agent System serves as the multi-agent execution and plugin platform for TradingAgents-CN. It coordinates specialized LLM agents across analysis, research, trading, risk management, and post-processing stages. This page provides a high-level overview of the agent plugin platform, metadata registry, base classes, v2 adapters, and legacy agents.

For deep technical details, refer to the child pages:
- [Analyst Agents](#5.1) — Market, fundamentals, news, social, sector and index analysts (v2 adapters plus legacy functional analysts) and their tool usage
- [Research Team and Investment Debate](#5.2) — Bull/Bear researchers, debate state, ResearchManagerV2 schema validation and synthesis
- [Trading and Risk Teams](#5.3) — Trader agent, risky/neutral/safe risk analysts, risk manager and final decision
- [Conditional Logic and Flow Control](#5.4) — should_continue logic, tool-call loop prevention, forced report generation, node mapping
- [Agent Base Classes and Registry](#5.5) — AgentMetadata/AgentConfig, BUILTIN_AGENTS, AnalystAgent/ResearcherAgent/ManagerAgent bases, analyst_registry and frontend agent labels
- [Post Processors and Report Generators](#5.6) — DataPreparerV2, ReportGeneratorV2, report_saver and stage aggregation

## Agent Platform Architecture

The diagram below illustrates how agent metadata, foundational base classes, and v2 plugin adapters interrelate within the core system.

Title: Agent Platform Architecture
```mermaid
graph TB
    subgraph Registry["Agent Registry and Metadata"]
        AM["AgentMetadata<br/>core/agents/config.py"]
        AC["AgentConfig<br/>core/agents/config.py"]
    end
    
    subgraph Bases["Base Classes"]
        BA["BaseAgent<br/>core/agents/base.py"]
        AA["AnalystAgent<br/>core/agents/analyst.py"]
        RA["ResearcherAgent<br/>core/agents/researcher.py"]
        MA["ManagerAgent<br/>core/agents/manager.py"]
    end
    
    subgraph V2Adapters["v2 Plugin Adapters"]
        FA["FundamentalsAnalystAgentV2<br/>fundamentals_analyst_v2.py"]
        BR["BearResearcherV2<br/>bear_researcher_v2.py"]
        RM["ReviewManagerV2<br/>review_manager_v2.py"]
        RG["ReportGeneratorV2<br/>report_generator_v2.py"]
    end
    
    AM -.-> BA
    AC -.-> BA
    BA --> AA
    BA --> RA
    BA --> MA
    AA --> FA
    RA --> BR
    MA --> RM
    AA --> RG
```

Sources: [core/agents/config.py:1-206](), [core/agents/base.py]()

---

## 5.1. Analyst Agents

Analyst agents (such as market, fundamentals, news, social, sector, and index analysts) form the initial parallel execution stage. They leverage specialized tool wrappers to fetch online financial, fundamental, and sentiment data, and use LangChain LLMs to compile structured text reports. Both v2 adapters (e.g., `FundamentalsAnalystAgentV2`) and legacy functional analysts are supported.

For full implementation details, tool usage patterns, and prompt structures, see [Analyst Agents](#5.1).

Sources: [core/agents/adapters/fundamentals_analyst_v2.py:1-80](), [core/agents/analyst.py:1-70]()

---

## 5.2. Research Team and Investment Debate

The research team comprises optimistic (bull) and pessimistic (bear) researchers, coordinated by a research manager (`ResearchManagerV2`). They engage in structured adversarial debates over multiple rounds to weigh conflicting evidence, validate schemas, and synthesize a cohesive investment plan.

For detailed discussion on debate states, schema validation, and synthesis rules, see [Research Team and Investment Debate](#5.2).

Sources: [core/agents/researcher.py:1-60](), [core/agents/adapters/bear_researcher_v2.py:1-70]()

---

## 5.3. Trading and Risk Teams

The trading and risk teams handle execution strategy and risk profiling. They include the trader agent, risk analysts with varying risk appetites (risky, neutral, safe), and the risk manager, which combine to produce final risk-adjusted decisions and trading boundaries.

For specifics on trader strategy formulation and risk debate mechanics, see [Trading and Risk Teams](#5.3).

Sources: [core/agents/trader.py:1-55](), [core/agents/manager.py:1-60]()

---

## 5.4. Conditional Logic and Flow Control

Workflow execution relies on conditional edge logic (`should_continue`) to manage tool-call loop prevention, enforce maximum iteration thresholds, trigger forced report generation when LLMs fail to invoke nodes, and map execution graphs correctly within LangGraph workflows.

For complete logic flows and node mapping architectures, see [Conditional Logic and Flow Control](#5.4).

Sources: [core/workflow/builder.py:1-50]()

---

## 5.5. Agent Base Classes and Registry

The agent framework is built on robust base classes (`BaseAgent`, `AnalystAgent`, `ResearcherAgent`, `ManagerAgent`, `TraderAgent`) and a centralized registry (`BUILTIN_AGENTS`, `analyst_registry`). `AgentMetadata` and `AgentConfig` define plugin capabilities, licensing tiers, input/output schemas, and frontend display labels.

For registry mechanisms, base class contracts, and metadata specifications, see [Agent Base Classes and Registry](#5.5).

Sources: [core/agents/config.py:10-188](), [core/agents/base.py]()

---

## 5.6. Post Processors and Report Generators

Post-processors handle data preparation (`DataPreparerV2`), final report generation (`ReportGeneratorV2`), report saving (`report_saver`), and multi-stage aggregation. They synthesize outputs from all preceding stages into standardized markdown or structured formats.

For details on report formatting, aggregation, and savers, see [Post Processors and Report Generators](#5.6).

Sources: [core/agents/post_processors/report_generator_v2.py:1-75]()

---

# Page: Analyst Agents

# Analyst Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/services/system_prompt_seed_service.py](app/services/system_prompt_seed_service.py)
- [core/agents/adapters/bull_researcher_v2.py](core/agents/adapters/bull_researcher_v2.py)
- [core/agents/adapters/fundamentals_analyst.py](core/agents/adapters/fundamentals_analyst.py)
- [core/agents/adapters/index_analyst.py](core/agents/adapters/index_analyst.py)
- [core/agents/adapters/index_analyst_v2.py](core/agents/adapters/index_analyst_v2.py)
- [core/agents/adapters/market_analyst.py](core/agents/adapters/market_analyst.py)
- [core/agents/adapters/market_analyst_v2.py](core/agents/adapters/market_analyst_v2.py)
- [core/agents/adapters/news_analyst.py](core/agents/adapters/news_analyst.py)
- [core/agents/adapters/news_analyst_v2.py](core/agents/adapters/news_analyst_v2.py)
- [core/agents/adapters/position/fundamental_analyst.py](core/agents/adapters/position/fundamental_analyst.py)
- [core/agents/adapters/research_manager_v2.py](core/agents/adapters/research_manager_v2.py)
- [core/agents/adapters/sector_analyst.py](core/agents/adapters/sector_analyst.py)
- [core/agents/adapters/sector_analyst_v2.py](core/agents/adapters/sector_analyst_v2.py)
- [core/agents/adapters/social_analyst.py](core/agents/adapters/social_analyst.py)
- [core/agents/adapters/social_analyst_v2.py](core/agents/adapters/social_analyst_v2.py)
- [core/agents/adapters/trader_v2.py](core/agents/adapters/trader_v2.py)
- [tests/fundamentals_analyst_clean.py](tests/fundamentals_analyst_clean.py)
- [tradingagents/agents/analysts/china_market_analyst.py](tradingagents/agents/analysts/china_market_analyst.py)
- [tradingagents/agents/analysts/fundamentals_analyst.py](tradingagents/agents/analysts/fundamentals_analyst.py)
- [tradingagents/agents/analysts/index_analyst.py](tradingagents/agents/analysts/index_analyst.py)
- [tradingagents/agents/analysts/market_analyst.py](tradingagents/agents/analysts/market_analyst.py)
- [tradingagents/agents/analysts/news_analyst.py](tradingagents/agents/analysts/news_analyst.py)
- [tradingagents/agents/analysts/sector_analyst.py](tradingagents/agents/analysts/sector_analyst.py)
- [tradingagents/agents/analysts/social_media_analyst.py](tradingagents/agents/analysts/social_media_analyst.py)

</details>



The Analyst Agents subsystem forms the foundation of the TradingAgents-CN multi-agent financial analysis platform. This page details the implementation of specialized domain analysts—including market, fundamentals, news, social media, sector, and index analysts—covering both the modern configuration-driven **v2 adapters** (`core/agents/adapters/`) and the legacy functional analysts (`tradingagents/agents/analysts/`).

---

## 1. Overview and Architecture

Analyst agents operate independently to gather and interpret multi-source financial data, evaluate domain-specific indicators, and produce structured analysis reports stored in workflow state variables (e.g., `market_report`, `fundamentals_report`, `news_report`, `sentiment_report`, `sector_report`, `index_report`). 

TradingAgents-CN transitions these agents from legacy functional graph nodes to the unified `AnalystAgent` plugin architecture, supporting dynamic tool binding, market-aware data modes (such as QMT vs. Tushare), robust caching layers, and strict prompt compliance guardrails.

### Analyst Agent Architecture

```mermaid
graph TB
    subgraph "State Input Layer"
        StateTicker["ticker / company_of_interest"]
        StateDate["analysis_date / trade_date"]
        StateMode["market_type / data_source_mode"]
    end

    subgraph "v2 Analyst Adapters"
        MarketV2["MarketAnalystV2<br/>core/agents/adapters/market_analyst_v2.py"]
        FundV2["FundamentalsAnalystV2<br/>core/agents/adapters/fundamentals_analyst.py"]
        NewsV2["NewsAnalystV2<br/>core/agents/adapters/news_analyst_v2.py"]
        SocialV2["SocialMediaAnalystV2<br/>core/agents/adapters/social_analyst_v2.py"]
        SectorV2["SectorAnalystV2<br/>core/agents/adapters/sector_analyst_v2.py"]
        IndexV2["IndexAnalystV2<br/>core/agents/adapters/index_analyst_v2.py"]
    end

    subgraph "Unified Tool Layer"
        MarketTool["get_stock_market_data_unified"]
        FundTool["get_stock_fundamentals_unified"]
        NewsTools["get_stock_news_headlines_unified<br/>get_stock_news_details_unified"]
        SentimentTool["get_stock_sentiment_unified"]
        SectorTool["get_sector_analysis"]
        IndexTools["get_index_data / get_market_analysis"]
    end

    subgraph "Report Outputs in State"
        R1["market_report"]
        R2["fundamentals_report"]
        R3["news_report"]
        R4["sentiment_report"]
        R5["sector_report"]
        R6["index_report"]
    end

    StateTicker --> MarketV2 & FundV2 & NewsV2 & SocialV2 & SectorV2 & IndexV2
    StateDate --> MarketV2 & FundV2 & NewsV2 & SocialV2 & SectorV2 & IndexV2
    StateMode --> MarketV2 & SectorV2 & IndexV2

    MarketV2 --> MarketTool --> R1
    FundV2 --> FundTool --> R2
    NewsV2 --> NewsTools --> R3
    SocialV2 --> SentimentTool --> R4
    SectorV2 --> SectorTool --> R5
    IndexV2 --> IndexTools --> R6
```

Sources: `[core/agents/adapters/market_analyst_v2.py:78-135]`, `[core/agents/adapters/social_analyst_v2.py:29-83]`, `[core/agents/adapters/news_analyst_v2.py:29-76]`, `[core/agents/adapters/sector_analyst_v2.py:166-224]`, `[core/agents/adapters/index_analyst_v2.py:114-186]`

---

## 2. Base Analyst Class and Metadata Registry

All v2 analyst adapters inherit from `AnalystAgent` (defined in `core/agents/analyst.py`), which builds upon the core `AgentMetadata` and registry framework (`core/agents/registry.py`). 

### Key Characteristics of v2 Analysts
- **Metadata-Driven**: Each agent declares its ID, name, version, category (`AgentCategory.ANALYST`), license tier, input/output contracts, and default tools using `AgentMetadata`.
- **Dynamic Tool Loading**: Tools are bound dynamically based on configuration or runtime market data mode (e.g., standard vs. QMT snapshot mode).
- **Template System Integration**: Prompts are retrieved via the template client (`_get_prompt_from_template`), supporting user-level preferences and system fallbacks.

Sources: `[core/agents/adapters/index_analyst_v2.py:141-166]`, `[core/agents/adapters/market_analyst_v2.py:106-128]`, `[core/agents/adapters/social_analyst_v2.py:56-76]`

---

## 3. Specialized Analyst Implementations

### 3.1 Market Analyst (`MarketAnalystV2` & Legacy)
The Market Analyst evaluates price trends, technical indicators (such as MACD and moving averages), and volume behavior.
- **v2 Adapter Class**: `MarketAnalystV2` (`[core/agents/adapters/market_analyst_v2.py:78]`)
- **Default Tool**: `get_stock_market_data_unified` (`[core/agents/adapters/market_analyst_v2.py:114-116]`)
- **Output Field**: `market_report` (`[core/agents/adapters/market_analyst_v2.py:125]`)
- **Sanitization Rules**: Implements strict terminology normalization rules (`_MARKET_REPORT_SANITIZE_RULES`) to avoid overly absolute trading language (e.g., mapping "支撑位" to "支撑关系", "有效突破" to "明确上破") (`[core/agents/adapters/market_analyst_v2.py:21-65]`).

Sources: `[core/agents/adapters/market_analyst_v2.py:21-135]`, `[tradingagents/agents/analysts/market_analyst.py:99-141]`

### 3.2 Fundamentals Analyst
The Fundamentals Analyst examines company financial statements, valuation multiples (PE, PB), and return metrics (ROE).
- **Legacy / Unified Function**: `create_fundamentals_analyst(llm, toolkit)` (`[tradingagents/agents/analysts/fundamentals_analyst.py:102]`)
- **Default Tool**: `get_stock_fundamentals_unified` (`[tradingagents/agents/analysts/fundamentals_analyst.py:168]`)
- **Output Field**: `fundamentals_report`
- **Data Range**: Automatically calculates a robust 10-day historical window (`start_date` to `current_date`) to absorb weekend/holiday/reporting delays while focusing analysis on the most recent period (`[tradingagents/agents/analysts/fundamentals_analyst.py:125-139]`).

Sources: `[tradingagents/agents/analysts/fundamentals_analyst.py:102-168]`

### 3.3 News Analyst (`NewsAnalystV2` & Legacy)
The News Analyst aggregates announcements and news articles, filtering for catalysts, risk factors, and verification items.
- **v2 Adapter Class**: `NewsAnalystV2` (`[core/agents/adapters/news_analyst_v2.py:29]`)
- **Required Tools**: Enforces a strict two-stage tool workflow using `get_stock_news_headlines_unified` followed by `get_stock_news_details_unified` (`[core/agents/adapters/news_analyst_v2.py:64, 84-110]`).
- **Output Field**: `news_report` (`[core/agents/adapters/news_analyst_v2.py:73]`)

Sources: `[core/agents/adapters/news_analyst_v2.py:29-110]`, `[tradingagents/agents/analysts/news_analyst.py:19-347]`

### 3.4 Social Media Analyst (`SocialMediaAnalystV2`)
The Social Media Analyst monitors investor sentiment, discussion heat, and divergence across financial communities and social platforms.
- **v2 Adapter Class**: `SocialMediaAnalystV2` (`[core/agents/adapters/social_analyst_v2.py:29]`)
- **Default Tool**: `get_stock_sentiment_unified` (`[core/agents/adapters/social_analyst_v2.py:64]`)
- **Output Field**: `sentiment_report` (`[core/agents/adapters/social_analyst_v2.py:73]`)
- **Data Constraints**: Includes explicit system prompt instructions to handle data missingness (prohibiting hallucination of KOL opinions when sentiment records are absent) (`[core/agents/adapters/social_analyst_v2.py:178-191]`).

Sources: `[core/agents/adapters/social_analyst_v2.py:29-83]`

### 3.5 Sector Analyst (`SectorAnalystV2` & Legacy)
The Sector Analyst assesses industry trends, sector rotation, and peer comparisons.
- **v2 Adapter Class**: `SectorAnalystV2` (`[core/agents/adapters/sector_analyst_v2.py:166]`)
- **Default Tool**: `get_sector_analysis` (`[core/agents/adapters/sector_analyst_v2.py:201]`)
- **Output Field**: `sector_report` (`[core/agents/adapters/sector_analyst_v2.py:210]`)
- **Caching Policy**: **Disabled.** Sector reports incorporate specific stock names and peer contexts; caching them causes cross-contamination across different stocks in the same industry (`[core/agents/adapters/sector_analyst_v2.py:18-21]`, `[tradingagents/agents/analysts/sector_analyst.py:6-9]`).

Sources: `[core/agents/adapters/sector_analyst_v2.py:166-224]`, `[tradingagents/agents/analysts/sector_analyst.py:1-216]`

### 3.6 Index Analyst (`IndexAnalystV2` & Legacy)
The Index Analyst evaluates major indices, macroeconomic market breadth, and systemic risk.
- **v2 Adapter Class**: `IndexAnalystV2` (`[core/agents/adapters/index_analyst_v2.py:114]`)
- **Default Tool**: `get_market_analysis` / index data suites (`[core/agents/adapters/index_analyst_v2.py:149, 175-186]`)
- **Output Field**: `index_report` (`[core/agents/adapters/index_analyst_v2.py:158]`)
- **Caching Policy**: **Enabled (1-hour TTL).** Index analysis does not depend on a specific stock symbol (keyed under `"market_v2"`), permitting safe caching within the same trading session (`[core/agents/adapters/index_analyst_v2.py:21-67]`).
- **QMT Market Mode Support**: Dynamically adapts tool bindings and prompt suffixes when executing under QMT data source modes (`[core/agents/adapters/index_analyst_v2.py:188-211]`).

Sources: `[core/agents/adapters/index_analyst_v2.py:1-234]`, `[tradingagents/agents/analysts/index_analyst.py:1-237]`

---

## 4. Tool Usage & Execution Flow

The following sequence diagram illustrates how an analyst agent (e.g., `MarketAnalystV2`) extracts state parameters, prepares analysis modes, resolves tools, invokes the LLM, and populates the workflow state.

```mermaid
sequenceDiagram
    participant State as Workflow State
    participant Agent as MarketAnalystV2
    participant Tool as Unified Toolkit
    participant LLM as LLM Engine

    State->>Agent: execute(state)
    Agent->>Agent: _extract_common_params(state)
    Note over Agent: Resolve ticker, analysis_date, market_type
    
    Agent->>Agent: _build_system_prompt(...) & _build_user_prompt(...)
    
    alt Has LangChain Tools
        Agent->>Tool: invoke_with_tools(messages)
        Tool-->>Agent: Raw Tool Output / Context
        Agent->>LLM: Invoke LLM with Data & Prompts
    else No Tools Required
        Agent->>LLM: Invoke LLM directly
    end

    LLM-->>Agent: Generated Report Content
    Agent->>State: Return { output_field: report, tool_call_summaries }
```

Sources: `[core/agents/adapters/market_analyst_v2.py:136-196]`, `[core/agents/adapters/social_analyst_v2.py:84-123]`

---

## 5. Summary Matrix of Analyst Agents

| Agent Identifier | v2 Class | Default Output Field | Primary Tools | Caching Policy |
|------------------|----------|----------------------|----------------|----------------|
| **Market Analyst** | `MarketAnalystV2` | `market_report` | `get_stock_market_data_unified` | None (Per stock) |
| **Fundamentals Analyst** | `FundamentalsAnalyst` (Legacy/Unified) | `fundamentals_report` | `get_stock_fundamentals_unified` | None |
| **News Analyst** | `NewsAnalystV2` | `news_report` | Headlines & Details Unified tools | None |
| **Social Media Analyst** | `SocialMediaAnalystV2` | `sentiment_report` | `get_stock_sentiment_unified` | None |
| **Sector Analyst** | `SectorAnalystV2` | `sector_report` | `get_sector_analysis` | **Disabled** (Prevents cross-stock pollution) |
| **Index Analyst** | `IndexAnalystV2` | `index_report` | `get_market_analysis`, Index tools | **Enabled** (1-hour TTL, symbol=`market_v2`) |

Sources: `[core/agents/adapters/market_analyst_v2.py:107-128]`, `[core/agents/adapters/news_analyst_v2.py:57-76]`, `[core/agents/adapters/social_analyst_v2.py:56-76]`, `[core/agents/adapters/sector_analyst_v2.py:18-21, 194-218]`, `[core/agents/adapters/index_analyst_v2.py:21-67, 142-166]`

---

# Page: Research Team and Investment Debate

# Research Team and Investment Debate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agents/adapters/bear_researcher_v2.py](core/agents/adapters/bear_researcher_v2.py)
- [core/agents/adapters/bull_researcher_v2.py](core/agents/adapters/bull_researcher_v2.py)
- [core/agents/adapters/chip_distribution_analyst_v2.py](core/agents/adapters/chip_distribution_analyst_v2.py)
- [core/agents/adapters/fundamentals_analyst_v2.py](core/agents/adapters/fundamentals_analyst_v2.py)
- [core/agents/adapters/index_analyst_v2.py](core/agents/adapters/index_analyst_v2.py)
- [core/agents/adapters/market_analyst_v2.py](core/agents/adapters/market_analyst_v2.py)
- [core/agents/adapters/news_analyst_v2.py](core/agents/adapters/news_analyst_v2.py)
- [core/agents/adapters/research_manager_v2.py](core/agents/adapters/research_manager_v2.py)
- [core/agents/adapters/review/review_manager.py](core/agents/adapters/review/review_manager.py)
- [core/agents/adapters/review/review_manager_v2.py](core/agents/adapters/review/review_manager_v2.py)
- [core/agents/adapters/sector_analyst_v2.py](core/agents/adapters/sector_analyst_v2.py)
- [core/agents/adapters/social_analyst_v2.py](core/agents/adapters/social_analyst_v2.py)
- [core/agents/config.py](core/agents/config.py)
- [core/agents/post_processors/data_preparer_v2.py](core/agents/post_processors/data_preparer_v2.py)
- [core/agents/post_processors/report_generator_v2.py](core/agents/post_processors/report_generator_v2.py)
- [tradingagents/agents/analysts/index_analyst.py](tradingagents/agents/analysts/index_analyst.py)
- [tradingagents/agents/analysts/sector_analyst.py](tradingagents/agents/analysts/sector_analyst.py)
- [tradingagents/agents/managers/research_manager.py](tradingagents/agents/managers/research_manager.py)
- [tradingagents/agents/researchers/bear_researcher.py](tradingagents/agents/researchers/bear_researcher.py)
- [tradingagents/agents/researchers/bull_researcher.py](tradingagents/agents/researchers/bull_researcher.py)
- [tradingagents/agents/trader/trader.py](tradingagents/agents/trader/trader.py)

</details>



## Purpose and Scope
This page documents the implementation of the Research Team and Investment Debate subsystem within `TradingAgents-CN`. It covers the adversarial multi-perspective research workflow featuring bull and bear researchers (`BullResearcherV2` and `BearResearcherV2`), the structured debate state tracking (`investment_debate_state`), and the synthesis and schema validation performed by `ResearchManagerV2`.

Sources: [core/agents/adapters/bear_researcher_v2.py:1-96](), [core/agents/adapters/research_manager_v2.py:1-161]()

---

## 1. Bull and Bear Researchers (`v2.0` Adapters & Legacy)

The research phase leverages specialized agents that ingest downstream analyst reports (`market_report`, `fundamentals_report`, `news_report`, `sentiment_report`) and construct opposing analytical viewpoints.

### Code Entity Structure & Implementation
- **Base Class**: Both researchers inherit from `ResearcherAgent` (`core/agents/researcher.py`) which coordinates stance-based prompt injection and upstream state field mapping.
- **Metadata Configuration**: `BearResearcherV2` and its bull counterpart declare `workflow_stage="research"` and input dependencies on core analysis outputs [core/agents/adapters/bear_researcher_v2.py:64-95]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        BaseRes["ResearcherAgent<br/>core/agents/researcher.py"]
        BearV2["BearResearcherV2<br/>core/agents/adapters/bear_researcher_v2.py"]
        BullV2["BullResearcherV2<br/>core/agents/adapters/bull_researcher_v2.py"]
        MgrV2["ResearchManagerV2<br/>core/agents/adapters/research_manager_v2.py"]
    end
    
    subgraph "Natural Language Space"
        MarketRep["市场分析报告<br/>market_report"]
        FundRep["基本面报告<br/>fundamentals_report"]
        BearRep["审慎情景报告<br/>bear_report"]
        BullRep["乐观情景报告<br/>bull_report"]
    end

    MarketRep --> BearV2
    FundRep --> BearV2
    MarketRep --> BullV2
    FundRep --> BullV2
    
    BaseRes --> BearV2
    BaseRes --> BullV2
    
    BearV2 --> BearRep
    BullV2 --> BullRep
    
    BearRep --> MgrV2
    BullRep --> MgrV2
```
Sources: [core/agents/adapters/bear_researcher_v2.py:33-95](), [core/agents/adapters/research_manager_v2.py:130-161]()

---

## 2. Investment Debate State Management

The debate loop coordinates arguments across multiple iterations using a shared state dictionary.

### Debate State Schema
Managed under `investment_debate_state`, the debate structure contains:
- `history`: Cumulative transcript of the adversarial dialogue.
- `bull_history` / `bear_history`: Stance-specific historical arguments [core/agents/adapters/bear_researcher_v2.py:106-110]().
- `current_response`: The latest argument generated by a debater.

```mermaid
graph TD
    subgraph "Debate State Architecture (core/agents/adapters/)"
        DebateState["investment_debate_state<br/>Dict[str, Any]"]
        Hist["history<br/>Cumulative Transcript"]
        BullHist["bull_history<br/>Bull Arguments"]
        BearHist["bear_history<br/>Bear Arguments"]
        CurrResp["current_response<br/>Latest Argument"]
    end

    DebateState --> Hist
    DebateState --> BullHist
    DebateState --> BearHist
    DebateState --> CurrResp
```
Sources: [tradingagents/agents/researchers/bear_researcher.py:34-40](), [core/agents/adapters/bear_researcher_v2.py:106-110]()

---

## 3. ResearchManagerV2 Schema Validation and Synthesis

`ResearchManagerV2` acts as the synthesis engine that reviews bull and bear arguments, enforces compliance guards, and outputs a structured Pydantic model (`ResearchManagerOutput`).

### Schema Contract
To eliminate formatting drift, `ResearchManagerV2` binds the LLM response to a strict JSON schema contract defined in `ResearchManagerOutput`:

```python
class ResearchManagerOutput(BaseModel):
    analysis_view: Literal["乐观", "审慎", "中性"]
    confidence: float = Field(ge=0, le=1)
    risk_score: float = Field(ge=0, le=1)
    summary: str
    reasoning: str
    core_evidence: List[str] = Field(default_factory=list)
    uncertainties: List[str] = Field(default_factory=list)
    invalidation_conditions: List[str] = Field(default_factory=list)
    watch_items: List[str] = Field(default_factory=list)
    risk_warning: str = ""
```
Sources: [core/agents/adapters/research_manager_v2.py:27-40]()

### Compliance and Prompt Constraints
`RESEARCH_MANAGER_SCHEMA_PROMPT` enforces strict compliance rules:
1. `analysis_view` is strictly restricted to `"乐观"` / `"审慎"` / `"中性"`.
2. Absolute prohibition of trading execution terminology (`"买入"`, `"卖出"`, `"加仓"`, `"减仓"`, `"看涨"`, `"看跌"`).
3. Numerical fields like `confidence` and `risk_score` must be bounded floats between `0.0` and `1.0`.

```mermaid
flowchart TD
    subgraph "Synthesis and Validation Flow"
        BullR["bull_report"] --> Mgr[ResearchManagerV2]
        BearR["bear_report"] --> Mgr
        Mgr --> Prompt["RESEARCH_MANAGER_SCHEMA_PROMPT"]
        Prompt --> LLM["LLM Invocation"]
        LLM --> PydanticVal["ResearchManagerOutput Schema Validation"]
        PydanticVal --> ValidJSON["Structured Investment Advice"]
    end
```
Sources: [core/agents/adapters/research_manager_v2.py:45-80](), [core/agents/adapters/research_manager_v2.py:130-161]()

---

# Page: Trading and Risk Teams

# Trading and Risk Teams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agents/adapters/neutral_analyst_v2.py](core/agents/adapters/neutral_analyst_v2.py)
- [core/agents/adapters/position/action_advisor.py](core/agents/adapters/position/action_advisor.py)
- [core/agents/adapters/position/action_advisor_v2.py](core/agents/adapters/position/action_advisor_v2.py)
- [core/agents/adapters/position/fundamental_analyst_v2.py](core/agents/adapters/position/fundamental_analyst_v2.py)
- [core/agents/adapters/position/risk_assessor.py](core/agents/adapters/position/risk_assessor.py)
- [core/agents/adapters/position/risk_assessor_v2.py](core/agents/adapters/position/risk_assessor_v2.py)
- [core/agents/adapters/position/technical_analyst_v2.py](core/agents/adapters/position/technical_analyst_v2.py)
- [core/agents/adapters/risk_manager_v2.py](core/agents/adapters/risk_manager_v2.py)
- [core/agents/adapters/risky_analyst_v2.py](core/agents/adapters/risky_analyst_v2.py)
- [core/agents/adapters/safe_analyst_v2.py](core/agents/adapters/safe_analyst_v2.py)
- [tradingagents/agents/risk_mgmt/aggresive_debator.py](tradingagents/agents/risk_mgmt/aggresive_debator.py)
- [tradingagents/agents/risk_mgmt/conservative_debator.py](tradingagents/agents/risk_mgmt/conservative_debator.py)
- [tradingagents/agents/risk_mgmt/neutral_debator.py](tradingagents/agents/risk_mgmt/neutral_debator.py)

</details>



The Trading and Risk Teams represent the core evaluation and risk-control stages in TradingAgents-CN, responsible for turning upstream research insights (`investment_plan`, analyst reports) into validated, compliance-checked investment decisions and risk profiles. This page covers both the legacy risk management modules under `tradingagents/agents/risk_mgmt/` and the modern v2 adapter architecture under `core/agents/adapters/`.

For broader context on upstream analysts, see [Analyst Agents](#5.1) and [Research Team and Investment Debate](#5.2). For graph execution and workflow bindings, see [Unified Analysis Engine](#4.1).

---

## 1. Architecture Overview

The risk and trading governance subsystem is organized into multi-perspective debate loops and schema-driven manager synthesis. The architecture bridges natural language research outputs with structured Pydantic compliance contracts.

### System Architecture to Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NLPlan[""Investment Plan & Research Reports""]
        NLDebate[""Multi-Perspective Risk Debate""]
        NLSynthesis[""Final Risk-Adjusted Decision""]
    end

    subgraph "CodeEntitySpace"
        V2Risky[""RiskyAnalystV2<br/>core/agents/adapters/risky_analyst_v2.py""]
        V2Safe[""SafeAnalystV2<br/>core/agents/adapters/safe_analyst_v2.py""]
        V2Neutral[""NeutralAnalystV2<br/>core/agents/adapters/neutral_analyst_v2.py""]
        V2Manager[""RiskManagerV2<br/>core/agents/adapters/risk_manager_v2.py""]
        LegacyRisky[""create_risky_debator<br/>tradingagents/agents/risk_mgmt/aggresive_debator.py""]
        LegacySafe[""create_safe_debator<br/>tradingagents/agents/risk_mgmt/conservative_debator.py""]
        LegacyNeutral[""create_neutral_debator<br/>tradingagents/agents/risk_mgmt/neutral_debator.py""]
        PydanticSchema[""RiskAssessmentOutput / FinalTradeDecision<br/>core/agents/adapters/risk_manager_v2.py""]
    end

    NLPlan --> V2Risky
    NLPlan --> V2Safe
    NLPlan --> V2Neutral
    NLDebate --> V2Manager
    NLSynthesis --> PydanticSchema

    V2Risky -.-> LegacyRisky
    V2Safe -.-> LegacySafe
    V2Neutral -.-> LegacyNeutral
```

**Sources:** `[core/agents/adapters/risky_analyst_v2.py:1-402]()`, `[core/agents/adapters/risk_manager_v2.py:1-120]()`, `[tradingagents/agents/risk_mgmt/aggresive_debator.py:1-146]()`

---

## 2. Risk Analyst Trio (V2 and Legacy)

The risk evaluation phase engages three distinct perspectives—aggressive/risky, conservative/safe, and neutral—to challenge investment assumptions and identify vulnerabilities.

### 2.1 Modern V2 Risk Analysts
The v2 implementation subclasses `ResearcherAgent` (`[core/agents/adapters/risky_analyst_v2.py:30-30]()`, `[core/agents/adapters/safe_analyst_v2.py:30-30]()`, `[core/agents/adapters/neutral_analyst_v2.py:30-30]()`). Each analyst extracts input parameters from state (`ticker`, `analysis_date`, `investment_plan`, `risk_debate_state`), builds system prompts via the template client (`_get_prompt_from_template`), and updates distinct history fields (`risky_history`, `safe_history`, `neutral_history`).

| Analyst Class | File Path | Stance | Output Field | Core Objective |
|--------------|-----------|--------|--------------|----------------|
| `RiskyAnalystV2` | `[core/agents/adapters/risky_analyst_v2.py:30-123]()` | `risky` | `risky_opinion` | Identifies upside catalysts, conclusion upgrade conditions, and high-reward thresholds. |
| `SafeAnalystV2` | `[core/agents/adapters/safe_analyst_v2.py:30-123]()` | `safe` | `safe_opinion` | Focuses on fragility, failure conditions, downside risks, and information gaps. |
| `NeutralAnalystV2` | `[core/agents/adapters/neutral_analyst_v2.py:30-124]()` | `neutral` | `neutral_opinion` | Evaluates evidence quality, establishes the baseline scenario, and balances opposing arguments. |

### 2.2 Legacy Risk Debators
The legacy pipeline utilizes functional nodes defined in `tradingagents/agents/risk_mgmt/`:
- `create_risky_debator` (`[tradingagents/agents/risk_mgmt/aggresive_debator.py:13-146]()`)
- `create_safe_debator` (`[tradingagents/agents/risk_mgmt/conservative_debator.py:14-148]()`)
- `create_neutral_debator` (`[tradingagents/agents/risk_mgmt/neutral_debator.py:13-150]()`)

These functions consume `risk_debate_state`, calculate prompt token lengths, query template clients with fallback guardrails (`apply_compliance_guardrails`), and update conversation history arrays.

**Sources:** `[core/agents/adapters/risky_analyst_v2.py:30-183]()`, `[core/agents/adapters/safe_analyst_v2.py:30-184]()`, `[core/agents/adapters/neutral_analyst_v2.py:30-149]()`, `[tradingagents/agents/risk_mgmt/aggresive_debator.py:13-146]()`

---

## 3. Risk Manager Synthesis and Pydantic Schemas

The Risk Manager (`RiskManagerV2`) acts as the committee chair, synthesizing multi-perspective debate into structured JSON responses governed by strict Pydantic schemas (`[core/agents/adapters/risk_manager_v2.py:26-50]()`).

### 3.1 Pydantic Contract Structure

```mermaid
graph TB
    subgraph "Schema Contracts"
        RiskAssessment["RiskAssessmentOutput<br/>core/agents/adapters/risk_manager_v2.py"]
        FinalDecision["FinalTradeDecision<br/>core/agents/adapters/risk_manager_v2.py"]
    end

    subgraph "Fields and Constraints"
        RiskLevel["risk_level: Literal['低', '중', '高']"]
        RiskScore["risk_score: float (0.0 - 1.0)"]
        InvestmentAdj["investment_adjustment: Literal['乐观', '审慎', '中性']"]
        Action["action: Literal['乐观', '审慎', '中性']"]
        Confidence["confidence: float (0.0 - 1.0)"]
    end

    RiskAssessment --> RiskLevel
    RiskAssessment --> RiskScore
    RiskAssessment --> InvestmentAdj
    RiskAssessment --> FinalDecision
    FinalDecision --> Action
    FinalDecision --> Confidence
```

### 3.2 Compliance Guardrails
To prevent regulatory and terminology violations, `RiskManagerV2` and associated schema prompts (`RISK_ASSESSMENT_SCHEMA_PROMPT`) enforce:
1. Actions and adjustments are restricted to `"乐观"`, `"审慎"`, or `"中性"` (`[core/agents/adapters/risk_manager_v2.py:76-78]()`).
2. Absolute prohibition of trading execution terms such as `"买入"`, `"卖出"`, `"看涨"`, `"看跌"`, `"加仓"`, or `"减仓"` (`[core/agents/adapters/risk_manager_v2.py:76-78]()`).
3. Price representations must use analytical ranges (`price_analysis_range`) rather than strict stop-loss guarantees (`[core/agents/adapters/risk_manager_v2.py:64-72]()`).

**Sources:** `[core/agents/adapters/risk_manager_v2.py:26-95]()`, `[core/agents/adapters/risk_manager_v2.py:114-189]()`

---

## 4. Position Risk and Action Advisory Teams

For portfolio management and ongoing position monitoring, specialized v2 adapters evaluate held assets (`core/agents/adapters/position/`).

### 4.1 Key Position Analysis Agents
- **`RiskAssessorV2`** (`[core/agents/adapters/position/risk_assessor_v2.py:37-88]()`): Evaluates portfolio exposure, volatility, and risk scenarios using position and capital information.
- **`ActionAdvisorV2`** (`[core/agents/adapters/position/action_advisor_v2.py:62-115]()`): Subclasses `ManagerAgent` to synthesize technical, fundamental, and risk assessments into non-execution research observations (`action_advice`).
- **Legacy `RiskAssessorAgent`** (`[core/agents/adapters/position/risk_assessor.py:18-70]()`): Provides baseline position risk calculations and price boundary references.

### Position Workflow Data Flow

```mermaid
graph TB
    subgraph "Position Inputs"
        PosInfo["position_info"]
        CapInfo["capital_info"]
        MktData["market_data"]
    end

    subgraph "Analysis Pipeline"
        Tech["TechnicalAnalystV2<br/>core/agents/adapters/position/technical_analyst_v2.py"]
        Fund["FundamentalAnalystV2<br/>core/agents/adapters/position/fundamental_analyst_v2.py"]
        Risk["RiskAssessorV2<br/>core/agents/adapters/position/risk_assessor_v2.py"]
    end

    subgraph "Synthesis"
        Advisor["ActionAdvisorV2<br/>core/agents/adapters/position/action_advisor_v2.py"]
        Advice["action_advice (JSON Observation)"]
    end

    PosInfo --> Tech
    PosInfo --> Fund
    PosInfo --> Risk
    CapInfo --> Risk
    MktData --> Tech
    
    Tech --> Advisor
    Fund --> Advisor
    Risk --> Advisor
    Advisor --> Advice
```

**Sources:** `[core/agents/adapters/position/risk_assessor_v2.py:37-88]()`, `[core/agents/adapters/position/action_advisor_v2.py:62-115]()`, `[core/agents/adapters/position/risk_assessor.py:18-70]()`

---

# Page: Conditional Logic and Flow Control

# Conditional Logic and Flow Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/0.1.14/test_tool_selection_logic.py](tests/0.1.14/test_tool_selection_logic.py)
- [tests/0.1.14/test_us_stock_independence.py](tests/0.1.14/test_us_stock_independence.py)
- [tests/integration/test_debate_workflow.py](tests/integration/test_debate_workflow.py)
- [tests/test_chinese_output.py](tests/test_chinese_output.py)
- [tests/test_conditional_logic_config.py](tests/test_conditional_logic_config.py)
- [tests/test_debate_flow_simulation.py](tests/test_debate_flow_simulation.py)
- [tests/test_fix.py](tests/test_fix.py)
- [tests/test_level3_deadlock_debug.py](tests/test_level3_deadlock_debug.py)
- [tests/test_level3_fix.py](tests/test_level3_fix.py)
- [tests/test_node_mapping_fix.py](tests/test_node_mapping_fix.py)
- [tests/test_paper_trading_name_field.py](tests/test_paper_trading_name_field.py)
- [tests/test_progress_time_calculation.py](tests/test_progress_time_calculation.py)
- [tests/test_progress_time_fix.py](tests/test_progress_time_fix.py)
- [tests/test_research_depth_5_levels.py](tests/test_research_depth_5_levels.py)
- [tests/test_research_depth_mapping.py](tests/test_research_depth_mapping.py)
- [tests/test_signal_processing_logging.py](tests/test_signal_processing_logging.py)
- [tests/test_signal_processor_debug.py](tests/test_signal_processor_debug.py)
- [tests/test_status_api_time_fix.py](tests/test_status_api_time_fix.py)
- [tests/test_step_name_message_separation.py](tests/test_step_name_message_separation.py)
- [tests/test_us_stock_analysis.py](tests/test_us_stock_analysis.py)

</details>



## Purpose and Scope

This page documents the conditional logic and flow control mechanisms that govern the TradingAgents-CN multi-agent pipeline execution. These mechanisms prevent infinite loops, manage iterative debates, and ensure graceful completion of analysis stages even when LLM behavior is unpredictable.

**Key responsibilities covered:**
- Graph routing decisions via `should_continue_*` functions
- Tool call counting to prevent infinite loops
- Forced report generation when limits are reached
- Debate round management for investment and risk discussions

**Related pages:**
- For agent implementation details, see [Analyst Agents](#5.1)
- For debate team architecture, see [Research Team and Investment Debate](#5.2)
- For risk team architecture, see [Trading and Risk Teams](#5.3)
- For state management, see [State Management](#4.4)

Sources: [tradingagents/graph/conditional_logic.py:10-243](), [tests/test_conditional_logic_config.py:1-85]()

---

## Architectural Overview

The conditional logic system is implemented through the `ConditionalLogic` class (`tradingagents/graph/conditional_logic.py`), which receives parameters such as `max_debate_rounds` and `max_risk_discuss_rounds` from `TradingAgentsGraph` [tests/test_conditional_logic_config.py:28-45](). It provides routing decisions at multiple stages of the analysis pipeline.

### ConditionalLogic Class Structure and Code Entities

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        CL["ConditionalLogic"]
        TAG["TradingAgentsGraph"]
        AS["AgentState"]
        SCM["should_continue_market"]
        SCF["should_continue_fundamentals"]
        SCD["should_continue_debate"]
        SCR["should_continue_risk_analysis"]
    end
    
    subgraph "NaturalLanguageSpace"
        NL1["Market Analyst Routing"]
        NL2["Fundamentals Analyst Routing"]
        NL3["Investment Debate Rounds"]
        NL4["Risk Discussion Rounds"]
    end
    
    TAG -->|initializes with config| CL
    CL --> SCM
    CL --> SCF
    CL --> SCD
    CL --> SCR
    
    SCM -.-> NL1
    SCF -.-> NL2
    SCD -.-> NL3
    SCR -.-> NL4
    
    AS -->|tracks tool counts| SCM
    AS -->|tracks debate count| SCD
```

Sources: [tradingagents/graph/conditional_logic.py:10-243](), [tests/test_conditional_logic_config.py:28-70]()

---

## Tool Call Counting Mechanism

The system uses tool call counters stored in `AgentState` to prevent infinite loops caused by LLMs repeatedly calling tools without generating final reports. This is a critical safeguard against unpredictable LLM behavior.

### Counter Definitions

The following counters are tracked in the state dictionary:

| Counter Field | Purpose | Max Calls | Analyst Type |
|--------------|---------|-----------|--------------|
| `market_tool_call_count` | Track market analyst tool invocations | 3 | Market Analyst |
| `fundamentals_tool_call_count` | Track fundamentals analyst tool invocations | 1 | Fundamentals Analyst |
| `news_tool_call_count` | Track news analyst tool invocations | 3 | News Analyst |
| `sentiment_tool_call_count` | Track social media analyst tool invocations | 3 | Social Media Analyst |

Sources: [tradingagents/agents/utils/agent_states.py:69-72]()

### Counter Update Pattern

Analysts increment their counters when returning results:

```python
# Pattern used in all analyst nodes
return {
    "messages": [result],
    "market_report": report,
    "market_tool_call_count": tool_call_count + 1  # Increment counter
}
```

Sources: [tradingagents/agents/analysts/market_analyst.py:479-484](), [tradingagents/agents/analysts/fundamentals_analyst.py:674-677]()

### Counter Checking in Conditionals

Each `should_continue_*` function checks the counter before allowing further tool execution:

```mermaid
flowchart TD
    Start["ConditionalFunctionInvoked"]
    GetCount["Read tool_call_count from state"]
    CheckMax{"counter >= max_calls?"}
    CheckReport{"report length > 100?"}
    CheckTools{"last_message has tool_calls?"}
    
    ForceEnd["Return Msg Clear XXX<br/>(Force termination)"]
    AllowTools["Return tools_xxx<br/>(Execute tools)"]
    NormalEnd["Return Msg Clear XXX<br/>(Normal completion)"]
    
    Start --> GetCount
    GetCount --> CheckMax
    CheckMax -->|Yes| ForceEnd
    CheckMax -->|No| CheckReport
    CheckReport -->|Yes| NormalEnd
    CheckReport -->|No| CheckTools
    CheckTools -->|Yes| AllowTools
    CheckTools -->|No| NormalEnd
```

Sources: [tradingagents/graph/conditional_logic.py:18-199]()

---

## Analyst Stage Flow Control

Each analyst stage has a dedicated conditional function that determines whether to continue executing tools or proceed to the next stage. The logic follows a three-tier decision hierarchy.

### Decision Hierarchy

All analyst conditionals follow this priority order:
1. **Tool Call Limit Check** (Highest Priority): Force termination if `tool_call_count >= max_tool_calls`
2. **Report Completion Check**: If report exists and length > 100 characters, consider analysis complete
3. **Tool Call Detection**: If last message has `tool_calls`, route to tool execution node
4. **Default**: Proceed to next stage (no tools, no report growth needed)

Sources: [tradingagents/graph/conditional_logic.py:18-61]()

### Market Analyst Flow Control

**Function:** `should_continue_market(state: AgentState) -> str`

**Decision Table:**

| Condition | Priority | Return Value | Meaning |
|-----------|----------|--------------|---------|
| `tool_call_count >= 3` | 1 | `"Msg Clear Market"` | Force stop (max attempts) |
| `market_report` length > 100 | 2 | `"Msg Clear Market"` | Analysis complete |
| `last_message.tool_calls` exists | 3 | `"tools_market"` | Execute tools |
| Default | 4 | `"Msg Clear Market"` | Proceed to next stage |

Sources: [tradingagents/graph/conditional_logic.py:18-61]()

### Fundamentals Analyst Flow Control

**Function:** `should_continue_fundamentals(state: AgentState) -> str`

**Key Differences:**
- `max_tool_calls = 1` (only one tool call needed since `get_stock_fundamentals_unified` fetches all data)
- More aggressive termination to prevent redundant API calls

Sources: [tradingagents/graph/conditional_logic.py:139-199]()

---

## Debate and Risk Analysis Flow Control

The investment debate and risk analysis stages use conditional logic based on round counting rather than tool calls, managed by `ConditionalLogic` initialized with parameters from configuration [tests/test_conditional_logic_config.py:14-30]().

### Investment Debate Flow Control

**Function:** `should_continue_debate(state: AgentState) -> str`

```mermaid
flowchart TD
    Start["should_continue_debate"]
    GetState["Read investment_debate_state"]
    GetCount["count = state['count']"]
    CalcMax["max_count = 2 * max_debate_rounds"]
    CheckMax{"count >= max_count?"}
    
    Terminate["Return Research Manager"]
    NextSpeaker["Alternate Bull / Bear Researcher"]
    
    Start --> GetState
    GetState --> GetCount
    GetCount --> CalcMax
    CalcMax --> CheckMax
    CheckMax -->|Yes| Terminate
    CheckMax -->|No| NextSpeaker
```

**Configuration:**
- `max_debate_rounds`: Set during `ConditionalLogic` initialization (default: 1, 2 for level 4, 3 for level 5) [tests/test_conditional_logic_config.py:89-95]()
- `max_count = 2 * max_debate_rounds`: Each round includes one Bull and one Bear response [tests/test_debate_flow_simulation.py:15-46]()

Sources: [tradingagents/graph/conditional_logic.py:201-217](), [tests/test_debate_flow_simulation.py:1-75]()

### Risk Analysis Flow Control

**Function:** `should_continue_risk_analysis(state: AgentState) -> str`

**Configuration:**
- `max_risk_discuss_rounds`: Set during initialization (default: 1, 2 for level 3-4, 3 for level 5) [tests/test_conditional_logic_config.py:89-95]()
- `max_count = 3 * max_risk_discuss_rounds`: Each round includes Risky, Safe, and Neutral responses [tests/test_debate_flow_simulation.py:80-123]()

Sources: [tradingagents/graph/conditional_logic.py:219-242](), [tests/test_debate_flow_simulation.py:77-154]()

---

## Loop Prevention Strategy

The system employs a multi-layered approach to prevent infinite loops caused by unpredictable LLM behavior.

### Three-Tier Prevention Mechanism

```mermaid
graph TB
    subgraph "Tier1:CounterLimit"
        T1["tool_call_count >= max_calls?"]
        T1A["Force Termination: Return Msg Clear XXX"]
        T1 --> T1A
    end
    
    subgraph "Tier2:ReportCheck"
        T2["report length > 100?"]
        T2A["Normal Completion: Return Msg Clear XXX"]
        T2 --> T2A
    end
    
    subgraph "Tier3:ForcedGeneration"
        T3["Has ToolMessage + New tool_calls"]
        T3A["Unbind Tools & Invoke fresh_llm"]
        T3 --> T3A
    end
    
    T1 -.->|No| T2
    T2 -.->|No| T3
```

Sources: [tradingagents/graph/conditional_logic.py:18-199](), [tradingagents/agents/analysts/fundamentals_analyst.py:444-483]()

---

## Conditional Return Values

Each conditional function returns a string determining the next node in the graph topology.

### Analyst Stage Return Values

| Conditional Function | Return Value | Next Node | Meaning |
|---------------------|--------------|-----------|---------|
| `should_continue_market` | `"tools_market"` | `ToolNode` | Execute market tools |
| | `"Msg Clear Market"` | Message clearing node | Complete market analysis |
| `should_continue_fundamentals` | `"tools_fundamentals"` | `ToolNode` | Execute fundamentals tools |
| | `"Msg Clear Fundamentals"` | Message clearing node | Complete fundamentals analysis |

Sources: [tradingagents/graph/conditional_logic.py:18-199]()

### Debate and Risk Return Values

| Conditional Function | Return Value | Next Node | Meaning |
|---------------------|--------------|-----------|---------|
| `should_continue_debate` | `"Bull Researcher"` / `"Bear Researcher"` | Researcher nodes | Continue debate turn |
| | `"Research Manager"` | Research manager node | Synthesize final plan |
| `should_continue_risk_analysis` | `"Risky Analyst"` / `"Safe Analyst"` / `"Neutral Analyst"` | Risk analysts | Continue risk rotation |
| | `"Risk Judge"` | Risk judge node | Final risk decision |

Sources: [tradingagents/graph/conditional_logic.py:201-242]()

---

## Integration with TradingAgentsGraph

The `ConditionalLogic` instance is instantiated inside `TradingAgentsGraph.__init__` using the configuration parameters [tests/test_conditional_logic_config.py:35-38]() and bound to conditional edges.

```python
# In TradingAgentsGraph.__init__
self.conditional_logic = ConditionalLogic(
    max_debate_rounds=max_debate_rounds,
    max_risk_discuss_rounds=max_risk_rounds
)
```

Sources: [tests/test_conditional_logic_config.py:28-63]()

---

## Logging and Debugging

All conditional functions emit structured logs using prefixes like `🔀 [条件判断]` for decisions and `🔧 [死循环修复]` for loop mitigation actions, assisting operators in tracing execution paths [tradingagents/graph/conditional_logic.py:33-241]().

Sources: [tradingagents/graph/conditional_logic.py:33-241]()

---

## Summary

The conditional logic and flow control architecture provides defense-in-depth protection against infinite loops, flexible debate scheduling based on research depth levels, and robust error-handling defaults across multi-agent workflows.

Sources: [tradingagents/graph/conditional_logic.py:10-243](), [tests/test_conditional_logic_config.py:1-85]()

---

# Page: Agent Base Classes and Registry

# Agent Base Classes and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agents/adapters/__init__.py](core/agents/adapters/__init__.py)
- [core/agents/adapters/bear_researcher_v2.py](core/agents/adapters/bear_researcher_v2.py)
- [core/agents/adapters/chip_distribution_analyst_v2.py](core/agents/adapters/chip_distribution_analyst_v2.py)
- [core/agents/adapters/fundamentals_analyst_v2.py](core/agents/adapters/fundamentals_analyst_v2.py)
- [core/agents/adapters/position/__init__.py](core/agents/adapters/position/__init__.py)
- [core/agents/adapters/review/__init__.py](core/agents/adapters/review/__init__.py)
- [core/agents/adapters/review/review_manager.py](core/agents/adapters/review/review_manager.py)
- [core/agents/adapters/review/review_manager_v2.py](core/agents/adapters/review/review_manager_v2.py)
- [core/agents/analyst.py](core/agents/analyst.py)
- [core/agents/analyst_registry.py](core/agents/analyst_registry.py)
- [core/agents/assertion_executor.py](core/agents/assertion_executor.py)
- [core/agents/config.py](core/agents/config.py)
- [core/agents/manager.py](core/agents/manager.py)
- [core/agents/post_processors/data_preparer_v2.py](core/agents/post_processors/data_preparer_v2.py)
- [core/agents/post_processors/report_generator_v2.py](core/agents/post_processors/report_generator_v2.py)
- [core/agents/researcher.py](core/agents/researcher.py)
- [core/agents/trader.py](core/agents/trader.py)
- [core/agents/universal.py](core/agents/universal.py)
- [core/workflow/builder.py](core/workflow/builder.py)
- [docs/07-courses/v3.0/phase-01-discover/lesson-01-stock-screening.md](docs/07-courses/v3.0/phase-01-discover/lesson-01-stock-screening.md)
- [docs/07-courses/v3.0/phase-01-discover/lesson-03-single-analysis-basic.md](docs/07-courses/v3.0/phase-01-discover/lesson-03-single-analysis-basic.md)
- [docs/07-courses/v3.0/real-frontend-display-names.md](docs/07-courses/v3.0/real-frontend-display-names.md)
- [frontend/src/constants/agentLabels.ts](frontend/src/constants/agentLabels.ts)
- [tests/test_agent_base_classes.py](tests/test_agent_base_classes.py)
- [tests/test_post_processors.py](tests/test_post_processors.py)
- [tests/unit/agents/test_index_analyst.py](tests/unit/agents/test_index_analyst.py)
- [tests/unit/agents/test_sector_analyst.py](tests/unit/agents/test_sector_analyst.py)

</details>



## Purpose and Scope
This document covers the architectural foundation of the agent plugin platform in `TradingAgents-CN`. It details the metadata declarations (`AgentMetadata` and `AgentConfig`), the primary abstract base classes (`AnalystAgent`, `ResearcherAgent`, and `ManagerAgent`), the dual registration mechanisms (`AgentRegistry` and `analyst_registry`), and how backend agent identifiers map to frontend UI labels.

---

## 1. Agent Metadata and Configuration Schemas (`AgentMetadata` and `AgentConfig`)

Every agent in the system is defined by a rigid Pydantic metadata schema that governs its discovery, inputs, outputs, tool binding, and workflow integration. The metadata definition resides in `core/agents/config.py` [core/agents/config.py:1-228]().

### Metadata Structure (`AgentMetadata`)
The `AgentMetadata` model captures operational boundaries and lifecycle attributes:
- **Identification & Categorization**: `id`, `name`, `description`, and `category` (using `AgentCategory` such as `ANALYST`, `RESEARCHER`, `TRADER`, `RISK`, `MANAGER`, `POST_PROCESSOR`) [core/agents/config.py:10-18](), [core/agents/config.py:147-154]().
- **IO Definitions**: `inputs` (`List[AgentInput]`) and `outputs` (`List[AgentOutput]`) declaring exact expected parameters and state write targets [core/agents/config.py:157-160]().
- **Tool Integration**: `tools`, `default_tools`, and `max_tool_calls` governing tool usage limits [core/agents/config.py:161-164]().
- **Workflow & Reporting Hooks**: `output_field`, `report_label`, `workflow_stage`, and `execution_order` linking execution states to LangGraph node execution [core/agents/config.py:180-188]().
- **Governance**: `maturity_level`, `input_mode`, `debug_replay_mode`, and `maintenance_status` [core/agents/config.py:196-201]().

### Runtime Configuration (`AgentConfig`)
The `AgentConfig` model configures execution properties like `temperature`, `online_tools`, `available_tools`, and prompt templates [core/agents/config.py:207-228](). Legacy LLM provider and model fields are deprecated in favor of flow-level model routing [core/agents/config.py:211-217]().

```mermaid
graph TD
    subgraph "Metadata Space"
        AM[AgentMetadata] --> AC[AgentCategory]
        AM --> AI[AgentInput]
        AM --> AO[AgentOutput]
    end
    subgraph "Runtime Space"
        ACFG[AgentConfig] --> TMP[temperature: 0.2]
        ACFG --> TLS[online_tools: bool]
    end
    AM -.-> ACFG
```
*Diagram 1: Relationship between AgentMetadata and AgentConfig structures.*

Sources: `core/agents/config.py` [core/agents/config.py:1-228]()

---

## 2. Core Agent Base Classes (`AnalystAgent`, `ResearcherAgent`, `ManagerAgent`)

The platform implements three primary behavioral base classes that inherit from `BaseAgent`:

### Analyst Agent (`AnalystAgent`)
Defined in `core/agents/analyst.py` [core/agents/analyst.py:21-44](), `AnalystAgent` represents agents that invoke tools to fetch external financial data, process raw responses via LLMs, and output standardized analysis reports (`{type}_report`).
- **Execution Flow**: Extracts common parameters (`ticker`, `analysis_date`, `market_type`), queries tool registries using `invoke_with_tools`, and structures the final output for state persistence [core/agents/analyst.py:91-194]().
- **Guardrails**: Incorporates post-tool analysis prompt instructions to prevent hallucinations and enforce factual alignment with tool payloads [core/agents/analyst.py:73-89]().

### Researcher Agent (`ResearcherAgent`)
Defined in `core/agents/researcher.py` [core/agents/researcher.py:20-43](), `ResearcherAgent` processes upstream analyst reports (such as `market_report`, `news_report`, `fundamentals_report`) without invoking tools.
- **Stance & Debate**: Supports distinct analytical stances (`stance`: `bull`, `bear`, `risky`, `safe`, `neutral`) and integrates with debate history contexts and vector cache memory (`mem0`) [core/agents/researcher.py:44-57](), [core/agents/researcher.py:138-159]().
- **Quality Gates**: Automatically checks quality flags from state and injects warnings into prompts for low-confidence upstream reports [core/agents/researcher.py:160-172]().

### Manager Agent (`ManagerAgent`)
Defined in `core/agents/manager.py` [core/agents/manager.py:32-56](), `ManagerAgent` oversees multi-agent deliberation, manages debate rounds, and synthesizes conflicting viewpoints into an authoritative investment plan or risk assessment (`investment_plan`, `risk_assessment`) [core/agents/manager.py:44-50]().
- **Delegation**: Provides `delegate_to_agent()` semantics allowing managers to invoke specialized sub-agents dynamically [core/agents/manager.py:93-112]().

```mermaid
graph TD
    BA[BaseAgent] --> AA[AnalystAgent]
    BA --> RA[ResearcherAgent]
    BA --> MA[ManagerAgent]
    AA -->|Tool Binding| MA1[MarketAnalystV2]
    RA -->|Multi-Report Synthesis| RA1[BullResearcherV2 / BearResearcherV2]
    MA -->|Debate & Synthesis| MA2[ResearchManagerV2 / RiskManagerV2]
```
*Diagram 2: Agent inheritance hierarchy mapping base classes to concrete v2 implementations.*

Sources: `core/agents/analyst.py` [core/agents/analyst.py:1-194](), `core/agents/researcher.py` [core/agents/researcher.py:1-198](), `core/agents/manager.py` [core/agents/manager.py:1-202]()

---

## 3. Registration Systems (`AgentRegistry` and `analyst_registry`)

The platform maintains two synchronized registration registries to support both LangGraph workflow compilation and functional analyst lookups:

1. **`AgentRegistry` (`core/agents/registry.py`)**: Stores class definitions decorated with `@register_agent`, making them discoverable by the `WorkflowEngine` and `AgentFactory`.
2. **`analyst_registry` (`core/agents/analyst_registry.py`)**: A specialized registry mapping analyst identifiers to their runtime wrappers.
3. **Auto-Registration Adapter**: The initialization module `core/agents/adapters/__init__.py` automatically binds all built-in v2 agents (including review and position analysis variants) into both registries upon module load [core/agents/adapters/__init__.py:132-214]().

```mermaid
graph LR
    CC[core/agents/adapters/__init__.py] -->|_register_new_analysts| AR[AgentRegistry]
    CC -->|_register_new_analysts| ANR[analyst_registry]
    AR --> WF[WorkflowEngine LangGraph]
    ANR --> SVC[UnifiedAnalysisService]
```
*Diagram 3: Dual-registry synchronization flow during system bootstrap.*

Sources: `core/agents/adapters/__init__.py` [core/agents/adapters/__init__.py:1-215]()

---

## 4. Frontend Agent Labels and Display Mappings

To bridge backend identifiers with user-facing elements in the Vue 3 frontend (`frontend/src/views/Reports/ReportDetail.vue` and `frontend/src/constants/agentLabels.ts`), backend report keys and agent IDs are mapped to localized display names and icon assets.

| Backend Key / Agent ID | Frontend Display Label | Icon / Tab Style |
| :--- | :--- | :--- |
| `market_analyst_v2` / `market` | 市场分析师 | 📈 市场分析师 |
| `fundamentals_analyst_v2` / `fundamentals` | 基本面分析师 | 💰 基本面分析师 |
| `news_analyst_v2` / `news` | 新闻分析师 | 📰 新闻分析师 |
| `social_analyst_v2` / `social` | 社交媒体分析师 | 💬 社交媒体分析师 |
| `bull_researcher_v2` | 乐观情景研究员 | 🐂 乐观情景研究员 |
| `bear_researcher_v2` | 审慎情景研究员 | 🐻 审慎情景研究员 |
| `research_manager_v2` | 研究整合员 | 🔬 研究整合员 |
| `risk_manager_v2` | 风险评估师 | 👔 风险评估师 |

```mermaid
graph TD
    subgraph "Code Entity Space"
        ID1["market_analyst_v2"]
        ID2["bull_researcher_v2"]
        ID3["research_manager_v2"]
    end
    subgraph "Natural Language Space"
        UI1["市场分析师"]
        UI2["乐观情景研究员"]
        UI3["研究整合员"]
    end
    ID1 -->|ReportDetail.vue mapping| UI1
    ID2 -->|ReportDetail.vue mapping| UI2
    ID3 -->|ReportDetail.vue mapping| UI3
```
*Diagram 4: Mapping backend technical agent identifiers to frontend UI presentation names.*

Sources: `docs/07-courses/v3.0/real-frontend-display-names.md` [docs/07-courses/v3.0/real-frontend-display-names.md:67-88]()

---

# Page: Post Processors and Report Generators

# Post Processors and Report Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/agent_base_classes_example.yaml](config/agent_base_classes_example.yaml)
- [config/post_processors_example.yaml](config/post_processors_example.yaml)
- [config/workflow_with_post_processing_example.yaml](config/workflow_with_post_processing_example.yaml)
- [core/agents/adapters/bear_researcher_v2.py](core/agents/adapters/bear_researcher_v2.py)
- [core/agents/adapters/chip_distribution_analyst_v2.py](core/agents/adapters/chip_distribution_analyst_v2.py)
- [core/agents/adapters/fundamentals_analyst_v2.py](core/agents/adapters/fundamentals_analyst_v2.py)
- [core/agents/adapters/review/review_manager.py](core/agents/adapters/review/review_manager.py)
- [core/agents/adapters/review/review_manager_v2.py](core/agents/adapters/review/review_manager_v2.py)
- [core/agents/config.py](core/agents/config.py)
- [core/agents/post_processors/data_preparer_v2.py](core/agents/post_processors/data_preparer_v2.py)
- [core/agents/post_processors/report_generator_v2.py](core/agents/post_processors/report_generator_v2.py)
- [core/agents/post_processors/report_saver.py](core/agents/post_processors/report_saver.py)

</details>



This wiki page covers the post-processing and report generation subsystems within the `TradingAgents-CN` agent platform (`core/agents/post_processors/`) [core/agents/post_processors/data_preparer_v2.py:1](). It details how data is prepared upfront by `DataPreparerV2`, how raw outputs from multi-agent analysis are synthesized via `ReportGeneratorV2`, how persistence is managed through `ReportSaverAgent` (`report_saver`), and how stages are aggregated within complete workflows.

---

## 1. Data Preparation Phase (`DataPreparerV2`)

The `DataPreparerV2` class serves as the initial pre-processing agent in the execution pipeline [core/agents/post_processors/data_preparer_v2.py:20](). Operating under `AgentCategory.ANALYST` [core/agents/post_processors/data_preparer_v2.py:58](), its execution order is explicitly prioritized to run first (`execution_order = 0`) [core/agents/post_processors/data_preparer_v2.py:82]() before standard analytical agents.

### Key Responsibilities
- **Intent Interpretation**: Uses an LLM to parse data requirements (`data_requirements`) provided in the state or request [core/agents/post_processors/data_preparer_v2.py:25]().
- **Toolkit Binding**: Automatically binds comprehensive toolkits (`market`, `fundamentals`, `news`, `social`) [core/agents/post_processors/data_preparer_v2.py:65]().
- **Context Population**: Fetches and formats raw tool payloads into a structured Markdown block stored inside the state's `context` field [core/agents/post_processors/data_preparer_v2.py:28]().

```python
# Core execution pattern in DataPreparerV2
result = agent.execute({
    "ticker": "000001",
    "analysis_date": "2026-02-19",
    "data_requirements": "需要准备：1. 股票基本信息 2. 最近30天行情 3. 最新财务数据"
})
```
*[core/agents/post_processors/data_preparer_v2.py:46-50]()*

```mermaid
graph TD
    sub56_dataprep["DataPreparerV2 Pipeline"]
    sub56_dataprep --> sub56_parse["ParseStateInputs"]
    sub56_parse --> sub56_llm["LLMToolSelection"]
    sub56_llm --> sub56_toolkit["UnifiedToolkitExecution"]
    sub56_toolkit --> sub56_markdown["FormatMarkdownContext"]
    sub56_markdown --> sub56_state["UpdateStateContextField"]
```
*Sources: [core/agents/post_processors/data_preparer_v2.py:1-219]()*

---

## 2. Report Generation Phase (`ReportGeneratorV2`)

`ReportGeneratorV2` aggregates outputs from multiple analytical nodes [core/agents/post_processors/report_generator_v2.py:21](). It synthesizes market reports, fundamental analyses, researcher bull/bear arguments, and trade plans into uniform, styled final deliverables.

### Extracted Report Fields
The generator tracks specific keys from the workflow state via its `REPORT_FIELDS` specification:
- Macro & Sector: `index_report`, `sector_report` [core/agents/post_processors/report_generator_v2.py:94-95]()
- Individual Equities: `market_report`, `sentiment_report`, `news_report`, `fundamentals_report` [core/agents/post_processors/report_generator_v2.py:97-100]()
- Research & Decisions: `bull_report`, `bear_report`, `investment_plan`, `final_trade_decision` [core/agents/post_processors/report_generator_v2.py:102-107]()
- Risk: `risk_assessment` [core/agents/post_processors/report_generator_v2.py:109]()

### Report Styles
Supported reporting styles passed via `state["report_style"]`:
1. **简洁版 (Concise)**: Focuses strictly on core conclusions and essential data points [core/agents/post_processors/report_generator_v2.py:178]().
2. **详细版 (Detailed)**: Preserves full analytical reasoning and granular metrics [core/agents/post_processors/report_generator_v2.py:179]().
3. **投资者版 (Investor)**: Tailored for professional stakeholders, emphasizing research aggregation and explicit risk prompts [core/agents/post_processors/report_generator_v2.py:180]().

Sources: [core/agents/post_processors/report_generator_v2.py:1-261]()

---

## 3. Persistence and Output Processing (`report_saver`)

The `ReportSaverAgent` (registered as `report_saver`) inherits from `PostProcessorAgent` and manages multi-target persistence once analysis completes [core/agents/post_processors/report_saver.py:21]().

### Operation Types
- **MongoDB Persistence**: Saves selected document fields to the `analysis_reports` collection [core/agents/post_processors/report_saver.py:103]() with automatic `created_at` and `updated_at` timestamps [core/agents/post_processors/report_saver.py:127-128]().
- **File System Persistence**: Renders output files using path templates (e.g., `data/reports/{ticker}_{date}.json`) supporting JSON and YAML formats [core/agents/post_processors/report_saver.py:152]().

```yaml
report_saver:
  enabled: true
  agent_id: report_saver
  operations:
    - type: save_to_mongodb
      collection: analysis_reports
      fields: [analysis_id, ticker, analysis_date, market_report, investment_plan]
    - type: save_to_file
      path: "data/reports/{ticker}_{date}.json"
      format: json
  conditions:
    - field: success
      operator: equals
      value: true
```
*[config/post_processors_example.yaml:4-41]()*

Sources: [core/agents/post_processors/report_saver.py:1-278](), [config/post_processors_example.yaml:1-163]()

---

## 4. Stage Aggregation and Workflow Integration

Post processors and report generators integrate into larger execution DAGs as terminal or initialization nodes [config/workflow_with_post_processing_example.yaml:1](). Workflows can declare parallel post-processing blocks where optional failures do not disrupt the core analytical transaction [config/workflow_with_post_processing_example.yaml:170]().

```mermaid
graph TD
    sub56_bridge1["WorkflowEngineExecutor"] --> sub56_bridge2["DataPreparerV2"]
    sub56_bridge2 --> sub56_bridge3["AnalystTeamNodes"]
    sub56_bridge3 --> sub56_bridge4["ResearchManagerV2"]
    sub56_bridge4 --> sub56_bridge5["TraderAgentV2"]
    sub56_bridge5 --> sub56_bridge6["ReportGeneratorV2"]
    sub56_bridge6 --> sub56_bridge7["ReportSaverAgent"]
```
*Sources: [config/workflow_with_post_processing_example.yaml:1-178](), [core/agents/post_processors/data_preparer_v2.py:1-219]()*

```mermaid
graph TD
    sub56_code1["DataPreparerV2"] -->|DataPrep| sub56_code2["ContextState"]
    sub56_code2 -->|Agents| sub56_code3["ReportGeneratorV2"]
    sub56_code3 -->|Synthesis| sub56_code4["ReportSaverAgent"]
    sub56_code4 -->|Persist| sub56_code5["MongoDBStorage"]
```
*Sources: [core/agents/post_processors/data_preparer_v2.py:1-84](), [core/agents/post_processors/report_generator_v2.py:63-111](), [core/agents/post_processors/report_saver.py:21-42]()*

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/financial_data.py](app/routers/financial_data.py)
- [app/routers/internal_messages.py](app/routers/internal_messages.py)
- [app/routers/multi_market_stocks.py](app/routers/multi_market_stocks.py)
- [app/routers/multi_period_sync.py](app/routers/multi_period_sync.py)
- [app/routers/news_data.py](app/routers/news_data.py)
- [app/routers/stock_data.py](app/routers/stock_data.py)
- [app/services/internal_message_service.py](app/services/internal_message_service.py)
- [app/services/news_data_service.py](app/services/news_data_service.py)
- [app/worker/news_data_sync_service.py](app/worker/news_data_sync_service.py)
- [tradingagents/dataflows/data_source_manager.py](tradingagents/dataflows/data_source_manager.py)
- [tradingagents/dataflows/providers/china/akshare.py](tradingagents/dataflows/providers/china/akshare.py)
- [tradingagents/dataflows/providers/china/baostock.py](tradingagents/dataflows/providers/china/baostock.py)
- [tradingagents/dataflows/providers/china/tushare.py](tradingagents/dataflows/providers/china/tushare.py)

</details>



The Data Management layer provides comprehensive data acquisition, caching, synchronization, and multi-source routing capabilities for the TradingAgents-CN platform. It abstracts underlying provider complexities—such as rate limits, network retries, and token management—to ensure analysis agents receive reliable, standardized financial data across Chinese A-shares, Hong Kong, and US markets.

For detailed technical implementations and low-level code references, explore the child sections below.

---

## 6.1. DataSourceManager

The `DataSourceManager` acts as the central coordinator for managing and switching between multiple stock data sources (including Tushare, AKShare, and BaoStock) [tradingagents/dataflows/data_source_manager.py:4-103](). It evaluates active system configurations, detects market categories (A-shares, HK, US), and determines priority ordering for automatic failover and fallback execution chains [tradingagents/dataflows/data_source_manager.py:110-191]().

```mermaid
graph TB
    subgraph "DataSourceManager"
        DSM["DataSourceManager<br/>tradingagents/dataflows/data_source_manager.py:58"]
        Priority["_get_data_source_priority_order()<br/>data_source_manager.py:110"]
        Normalize["_normalize_stock_data_result()<br/>data_source_manager.py:62"]
    end

    subgraph "Enumerations"
        ChinaDS["ChinaDataSource<br/>data_source_manager.py:28"]
        USDS["USDataSource<br/>data_source_manager.py:44"]
    end

    DSM --> Priority
    Priority --> ChinaDS
    DSM --> Normalize
```

For details, see [DataSourceManager](#6.1).

**Sources:** [tradingagents/dataflows/data_source_manager.py:1-191]()

---

## 6.2. Data Providers

The platform integrates several third-party data providers and custom SDK adapters to ingest financial metrics, quotes, and news. Providers like `TushareProvider`, `AKShareProvider`, and `BaoStockProvider` implement standard base interfaces (`BaseStockDataProvider`) to handle connection lifecycles, proxy configurations, token validation, and error recovery [tradingagents/dataflows/providers/china/tushare.py:44-181](), [tradingagents/dataflows/providers/china/akshare.py:20-154](), [tradingagents/dataflows/providers/china/baostock.py:17-64]().

```mermaid
graph TB
    subgraph "Provider Interface"
        Base["BaseStockDataProvider"]
    end

    subgraph "Providers"
        Tushare["TushareProvider<br/>tushare.py:44"]
        AKShare["AKShareProvider<br/>akshare.py:20"]
        BaoStock["BaoStockProvider<br/>baostock.py:17"]
    end

    Base --> Tushare
    Base --> AKShare
    Base --> BaoStock
```

For details, see [Data Providers](#6.2).

**Sources:** [tradingagents/dataflows/providers/china/tushare.py:44-181](), [tradingagents/dataflows/providers/china/akshare.py:20-154](), [tradingagents/dataflows/providers/china/baostock.py:17-64]()

---

## 6.3. Caching Architecture

Caching is implemented across multiple tiers—including MongoDB collections, Redis sessions, and local file systems—to reduce external API overhead and accelerate agent data retrieval. Adaptive caching mechanisms inspect storage availability during runtime and apply structured TTLs to stock quotes, lists, and financial statements.

For details, see [Caching Architecture](#6.3).

**Sources:** [tradingagents/dataflows/data_source_manager.py:81-103]()

---

## 6.4. Unified Toolkit System

The Unified Toolkit System wraps provider methods and internal routers into standardized tool functions (`get_stock_*_unified`), allowing agent workflows to query financial data seamlessly regardless of the active underlying data provider or cache state.

For details, see [Unified Toolkit System](#6.4).

**Sources:** [app/routers/multi_market_stocks.py:23-75]()

---

## 6.5. Market Detection and Routing

Stock code normalization and market classification are handled dynamically to route queries to the correct regional provider. Utilities inspect symbols to distinguish between A-shares (Shanghai/Shenzhen), Hong Kong stocks, US equities, and exchange-traded funds (ETFs).

```mermaid
graph LR
    Input["Raw Stock Symbol"] --> Detect["Market Detection & Normalization"]
    Detect -->|CN| AShareRouter["A-Share Routing"]
    Detect -->|HK| HKRouter["HK Routing"]
    Detect -->|US| USRouter["US Routing"]
```

For details, see [Market Detection and Routing](#6.5).

**Sources:** [app/routers/multi_market_stocks.py:111-133]()

---

## 6.6. Data Synchronization Workers

Background synchronization workers (`NewsDataSyncService`, financial data sync, and multi-period sync services) periodically ingest historical, daily, weekly, monthly, and real-time news data from providers [app/services/news_data_service.py:78-144](), [app/worker/news_data_sync_service.py:45-107](), [app/routers/financial_data.py:20-96](), [app/routers/multi_period_sync.py:16-65](). These services manage deduplication, bulk writes (`ReplaceOne`), and trading-time awareness.

```mermaid
graph TB
    subgraph "Workers & Services"
        NewsSync["NewsDataSyncService<br/>news_data_sync_service.py:45"]
        NewsService["NewsDataService<br/>news_data_service.py:78"]
        FinSync["Financial Sync Service<br/>financial_data.py:14"]
        MultiPeriod["Multi-Period Sync<br/>multi_period_sync.py:12"]
    end

    NewsSync --> NewsService
```

For details, see [Data Synchronization Workers](#6.6).

**Sources:** [app/services/news_data_service.py:78-144](), [app/worker/news_data_sync_service.py:45-107](), [app/routers/financial_data.py:14-96](), [app/routers/multi_period_sync.py:12-65]()

---

# Page: DataSourceManager

# DataSourceManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/data_source_priority.py](app/core/data_source_priority.py)
- [app/routers/financial_data.py](app/routers/financial_data.py)
- [app/routers/internal_messages.py](app/routers/internal_messages.py)
- [app/routers/multi_market_stocks.py](app/routers/multi_market_stocks.py)
- [app/routers/multi_period_sync.py](app/routers/multi_period_sync.py)
- [app/routers/news_data.py](app/routers/news_data.py)
- [app/routers/stock_data.py](app/routers/stock_data.py)
- [app/services/foreign_stock_service.py](app/services/foreign_stock_service.py)
- [app/services/internal_message_service.py](app/services/internal_message_service.py)
- [app/services/news_data_service.py](app/services/news_data_service.py)
- [app/services/stock_data_service.py](app/services/stock_data_service.py)
- [app/services/unified_stock_service.py](app/services/unified_stock_service.py)
- [app/worker/news_data_sync_service.py](app/worker/news_data_sync_service.py)
- [tests/test_stock_data_service.py](tests/test_stock_data_service.py)
- [tradingagents/dataflows/cache/mongodb_cache_adapter.py](tradingagents/dataflows/cache/mongodb_cache_adapter.py)
- [tradingagents/dataflows/data_source_manager.py](tradingagents/dataflows/data_source_manager.py)
- [tradingagents/dataflows/providers/china/akshare.py](tradingagents/dataflows/providers/china/akshare.py)
- [tradingagents/dataflows/providers/china/baostock.py](tradingagents/dataflows/providers/china/baostock.py)
- [tradingagents/dataflows/providers/china/tushare.py](tradingagents/dataflows/providers/china/tushare.py)
- [tradingagents/dataflows/stock_data_service.py](tradingagents/dataflows/stock_data_service.py)

</details>



The `DataSourceManager` class ([tradingagents/dataflows/data_source_manager.py]()) serves as the central orchestrator for all stock data acquisition in the TradingAgents-CN system. It implements priority-based provider selection, automatic failover, market-aware routing, and intelligent caching to ensure reliable data access across multiple markets (A-shares, Hong Kong stocks, US stocks).

## Overview

The `DataSourceManager` acts as a unified interface that abstracts the complexity of multiple data providers. Key responsibilities include:

- **Market Detection**: Automatically identifies stock market type (A-share, Hong Kong, US) from ticker symbols
- **Priority Ordering**: Reads data source priority configuration from MongoDB database via [app/core/data_source_priority.py]()
- **Provider Management**: Checks availability of data providers (`TushareProvider`, `AKShareProvider`, `BaoStockProvider`, etc.)
- **Cascading Fallback**: Automatically tries alternative providers when the primary source fails
- **Cache Integration**: Works seamlessly with MongoDB/Redis/File caching layers

Sources: [tradingagents/dataflows/data_source_manager.py:58-104](), [app/core/data_source_priority.py:1-13]()

## Class Structure and Initialization

The `DataSourceManager` initializes through a multi-step configuration check, setting up enums and loading cache managers.

Title: "DataSourceManager Initialization Flow"
```mermaid
graph TB
subgraph "CodeEntitySpace"
    DSM["DataSourceManager.__init__()<br/>tradingagents/dataflows/data_source_manager.py:79-104"]
    MDB["_check_mongodb_enabled()<br/>tradingagents/dataflows/data_source_manager.py:105-108"]
    DEF["_get_default_source()<br/>tradingagents/dataflows/data_source_manager.py"]
    AV["_check_available_sources()<br/>tradingagents/dataflows/data_source_manager.py"]
    CDS["ChinaDataSource<br/>tradingagents/dataflows/data_source_manager.py:28-40"]
    UDS["USDataSource<br/>tradingagents/dataflows/data_source_manager.py:42-53"]
end
DSM --> MDB
DSM --> DEF
DSM --> AV
CDS --> DSM
UDS --> DSM
```

**Initialization Sequence**:
1. **Check MongoDB Cache**: Calls `_check_mongodb_enabled()` to check runtime settings `[tradingagents/dataflows/data_source_manager.py:105-108]()`.
2. **Determine Default Source**: Resolves the default provider from environment configurations `[tradingagents/dataflows/data_source_manager.py:84]()`.
3. **Check Availability**: Evaluates installed libraries and API tokens for connected data sources `[tradingagents/dataflows/data_source_manager.py:85]()`.
4. **Initialize Cache Manager**: Binds to the unified cache instance `[tradingagents/dataflows/data_source_manager.py:88-98]()`.

Sources: [tradingagents/dataflows/data_source_manager.py:28-108]()

## Market Detection and Routing

The system routes requests across multiple markets (`CN`, `HK`, `US`) using `MultiMarketStocks` routers and `ForeignStockService`.

Title: "Multi-Market Routing Architecture"
```mermaid
graph TD
subgraph "CodeEntitySpace"
    MR["router (multi_market_stocks.py)<br/>app/routers/multi_market_stocks.py:23"]
    USS["UnifiedStockService<br/>app/services/unified_stock_service.py:19"]
    FSS["ForeignStockService<br/>app/services/foreign_stock_service.py:26"]
    HKP["HKStockProvider<br/>tradingagents/dataflows/providers/hk/hk_stock.py"]
end
MR --> USS
USS --> FSS
FSS --> HKP
```

**Market Categories**:
- `a_shares`: Standardized 6-digit Chinese A-share codes (e.g., `600036`).
- `hk_stocks`: Hong Kong stock tickers with `.HK` or numeric formats (e.g., `0700.HK`).
- `us_stocks`: Uppercase ticker symbols (e.g., `AAPL`, `TSLA`).

Sources: [app/routers/multi_market_stocks.py:23-116](), [app/services/foreign_stock_service.py:26-52]()

## Priority-Based Source Selection

Data sources are prioritized dynamically based on database configuration collections (`system_configs` and `datasource_groupings`).

Title: "Priority Resolution Architecture"
```mermaid
graph TD
subgraph "PriorityResolutionSpace"
    GP["_get_data_source_priority_order()<br/>tradingagents/dataflows/data_source_manager.py:110-121"]
    MG["_merge_grouped_enabled_sources()<br/>app/core/data_source_priority.py:43-97"]
    AE["get_enabled_data_sources_async()<br/>app/core/data_source_priority.py:133-161"]
end
GP --> MG
AE --> MG
```

The function `_get_data_source_priority_order()` queries MongoDB for active system configurations, filtering out disabled adapters and ordering them by the `priority` integer field [tradingagents/dataflows/data_source_manager.py:110-172]().

Sources: [tradingagents/dataflows/data_source_manager.py:110-191](), [app/core/data_source_priority.py:43-97]()

## Provider Availability Checking and Specific Adapters

### Tushare Integration
The `TushareProvider` manages dynamic token resolution (checking MongoDB first, then falling back to environment variables) and initializes `ts.pro_api(token)` without writing to restricted paths `[tradingagents/dataflows/providers/china/tushare.py:50-181]()`.

### AKShare Integration
The `AKShareProvider` injects request headers, sleep delays for rate-limiting, and optional `curl_cffi` TLS fingerprint impersonation to bypass scraping defenses on EastMoney APIs `[tradingagents/dataflows/providers/china/akshare.py:20-154]()`.

### BaoStock Integration
The `BaoStockProvider` manages login/logout sessions around query executions via `asyncio.to_thread` wrappers `[tradingagents/dataflows/providers/china/baostock.py:17-108]()`.

### Foreign Stock Service
`ForeignStockService` wraps HK and US data retrieval, incorporating concurrency control locks (`_request_locks`) and short-lived in-memory caching to avoid duplicate outbound calls `[app/services/foreign_stock_service.py:26-60]()`.

Sources: [tradingagents/dataflows/providers/china/tushare.py:50-181](), [tradingagents/dataflows/providers/china/akshare.py:20-154](), [tradingagents/dataflows/providers/china/baostock.py:17-108](), [app/services/foreign_stock_service.py:26-60]()

## Data Quality and Fallback System

When returning query payloads, `DataSourceManager` normalizes results using `_normalize_stock_data_result()` to ensure downstream agents receive uniform string or dataframe data types without tuple unpack errors [tradingagents/dataflows/data_source_manager.py:62-78]().

Sources: [tradingagents/dataflows/data_source_manager.py:62-78]()

---

# Page: Data Providers

# Data Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/financial_data.py](app/routers/financial_data.py)
- [app/routers/internal_messages.py](app/routers/internal_messages.py)
- [app/routers/multi_market_stocks.py](app/routers/multi_market_stocks.py)
- [app/routers/multi_period_sync.py](app/routers/multi_period_sync.py)
- [app/routers/news_data.py](app/routers/news_data.py)
- [app/routers/stock_data.py](app/routers/stock_data.py)
- [app/services/internal_message_service.py](app/services/internal_message_service.py)
- [app/services/news_data_service.py](app/services/news_data_service.py)
- [app/worker/news_data_sync_service.py](app/worker/news_data_sync_service.py)
- [core/knowledge/knowledge_data.py](core/knowledge/knowledge_data.py)
- [core/tools/config.py](core/tools/config.py)
- [core/tools/implementations/fundamentals/financial_tools.py](core/tools/implementations/fundamentals/financial_tools.py)
- [core/tools/implementations/legacy_bridge.py](core/tools/implementations/legacy_bridge.py)
- [core/tools/implementations/market/sector_market_tools.py](core/tools/implementations/market/sector_market_tools.py)
- [core/tools/implementations/market/technical_indicators.py](core/tools/implementations/market/technical_indicators.py)
- [core/tools/implementations/trade_review/market_snapshot.py](core/tools/implementations/trade_review/market_snapshot.py)
- [core/tools/sector_tools.py](core/tools/sector_tools.py)
- [tests/test_akshare_alternative.py](tests/test_akshare_alternative.py)
- [tests/test_akshare_api.py](tests/test_akshare_api.py)
- [tests/test_akshare_debug.py](tests/test_akshare_debug.py)
- [tests/test_akshare_direct.py](tests/test_akshare_direct.py)
- [tests/test_akshare_priority.py](tests/test_akshare_priority.py)
- [tests/test_batch_analysis_planA.py](tests/test_batch_analysis_planA.py)
- [tests/test_financial_metrics_fix.py](tests/test_financial_metrics_fix.py)
- [tests/test_target_price.py](tests/test_target_price.py)
- [tradingagents/dataflows/data_source_manager.py](tradingagents/dataflows/data_source_manager.py)
- [tradingagents/dataflows/providers/china/akshare.py](tradingagents/dataflows/providers/china/akshare.py)
- [tradingagents/dataflows/providers/china/baostock.py](tradingagents/dataflows/providers/china/baostock.py)
- [tradingagents/dataflows/providers/china/tushare.py](tradingagents/dataflows/providers/china/tushare.py)
- [tradingagents/dataflows/providers/us/yfinance.py](tradingagents/dataflows/providers/us/yfinance.py)
- [utils/check_version_consistency.py](utils/check_version_consistency.py)
- [utils/cleanup_unnecessary_dirs.py](utils/cleanup_unnecessary_dirs.py)

</details>



## Purpose and Scope

This document details the data provider implementations within the `TradingAgents-CN` platform. Data providers encapsulate external financial APIs and scraping libraries to fetch real-time quotes, historical OHLCV data, financial fundamentals, and news across A-share, Hong Kong, and US markets. 

For information on how these providers are orchestrated and prioritized, see [DataSourceManager](#6.1). For market detection rules, see [Market Detection and Routing](#6.5). For caching layers, see [Caching Architecture](#6.3).

---

## Supported Data Providers Overview

The platform integrates six primary data providers categorized by market support and licensing requirements:

| Provider Class | Markets | Primary Role | Auth / API Key | Rate Limits / Constraints |
|---|---|---|---|---|
| `TushareProvider` | A-share | Professional financial data & daily basics | Yes (MongoDB/ENV) | Free tier: 2 calls/hour for `rt_k`<br/>Paid tier: High frequency |
| `AKShareProvider` | A-share, HK | Real-time quotes, news, scraping backup | No | None (anti-crawler rate limits applied) |
| `BaoStockProvider` | A-share | Historical OHLCV & industry fallback | No | None |
| `YFinanceUtils` | US, HK, Global | Global equity and index quotes | No | Moderate upstream throttling |
| Finnhub Integration | US | SEC filings, insider sentiment, news | Yes | Varies by plan |
| Alpha Vantage | US | Fallback fundamental data | Yes | 5 calls/minute (free tier) |

Sources: [tradingagents/dataflows/data_source_manager.py:28-54](), [tradingagents/dataflows/providers/china/tushare.py:44-58](), [tradingagents/dataflows/providers/china/akshare.py:20-30]()

---

## A-Share Data Providers

### Tushare Provider (`TushareProvider`)

`TushareProvider` implements professional A-share data integration, wrapping the `tushare` SDK with built-in sandbox workarounds and database-backed token resolution [tradingagents/dataflows/providers/china/tushare.py:44-56].

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserRequest[""GetA-ShareProfessionalData""]
        TokenConfig[""UpdateTokenInWebUI""]
    end

    subgraph "CodeEntitySpace"
        TushareProv["TushareProvider<br/>tradingagents/dataflows/providers/china/tushare.py"]
        GetToken["_get_token_from_database()<br/>Reads system_configs"]
        EnsureClient["_ensure_api_client()<br/>Initializes ts.pro_api()"]
        EnvCache["TS_CACHE_DIR Override<br/>Prevents tk.csv PermissionError"]
        
        TokenConfig --> GetToken
        UserRequest --> EnsureClient
        EnsureClient --> GetToken
        GetToken --> EnvCache
        EnvCache --> TushareProv
    end
```
Sources: [tradingagents/dataflows/providers/china/tushare.py:6-115]()

#### Sandbox Protection & Token Resolution
To prevent `PermissionError` when writing `tk.csv` in restricted container environments, the provider overrides cache directories and monkey-patches `tushare.upass` [tradingagents/dataflows/providers/china/tushare.py:6-36]:
```python
os.environ['TS_CACHE_DIR'] = os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'data', 'tushare_cache')
```
Token resolution follows a strict priority order: **MongoDB Database (`system_configs`) > Environment Variables (`TUSHARE_TOKEN`)** [tradingagents/dataflows/providers/china/tushare.py:69-138].

Sources: [tradingagents/dataflows/providers/china/tushare.py:6-145]()

---

### AKShare Provider (`AKShareProvider`)

`AKShareProvider` provides open-source scraping-based access to Eastmoney and Sina Finance endpoints without requiring API keys [tradingagents/dataflows/providers/china/akshare.py:20-30].

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        FetchScrapedData[""FetchRealtimeQuotesWithoutAPIKey""]
        BypassAntiBot[""BypassCloudflareAndEastmoneyAntiCrawler""]
    end

    subgraph "CodeEntitySpace"
        AKProv["AKShareProvider<br/>tradingagents/dataflows/providers/china/akshare.py"]
        InitAK["_initialize_akshare()<br/>Patches requests.get"]
        CurlCffi["curl_cffi (chrome120)<br/>TLS Fingerprinting"]
        SpotEm["ak.stock_zh_a_spot_em()"]

        BypassAntiBot --> InitAK
        InitAK --> CurlCffi
        CurlCffi --> SpotEm
        FetchScrapedData --> AKProv
    end
```
Sources: [tradingagents/dataflows/providers/china/akshare.py:41-110]()

#### TLS Fingerprint Patching
The provider patches `requests.get` to inject browser headers and uses `curl_cffi` (mimicking `chrome120` TLS fingerprints) to bypass anti-crawler firewalls on Eastmoney APIs [tradingagents/dataflows/providers/china/akshare.py:48-100].

Sources: [tradingagents/dataflows/providers/china/akshare.py:41-152]()

---

### BaoStock Provider (`BaoStockProvider`)

`BaoStockProvider` connects to the BaoStock backend via `baostock.login()` to retrieve historical data, corporate basics, and industry lists [tradingagents/dataflows/providers/china/baostock.py:17-40]. It acts as a fallback tier when Tushare and AKShare fail.

Sources: [tradingagents/dataflows/providers/china/baostock.py:17-64]()

---

## US and Global Data Providers

### Yahoo Finance Utils (`YFinanceUtils`)

`YFinanceUtils` uses `yfinance` to fetch OHLCV history, corporate fundamentals, options, and dividends for US, HK, and global equities [tradingagents/dataflows/providers/us/yfinance.py:37-142].

```python
@decorate_all_methods(init_ticker)
class YFinanceUtils:
    def get_stock_data(symbol: str, start_date: str, end_date: str) -> DataFrame:
        ...
```
Sources: [tradingagents/dataflows/providers/us/yfinance.py:37-68]()

---

## Provider Architecture and Abstraction

### Base Class Hierarchy

All data providers inherit from `BaseStockDataProvider` to ensure interface consistency [tradingagents/dataflows/providers/china/tushare.py:44]():

```mermaid
graph TB
    subgraph "Provider Interface Hierarchy"
        Base["BaseStockDataProvider<br/>base_provider.py"]
        Tushare["TushareProvider<br/>tushare.py"]
        AKShare["AKShareProvider<br/>akshare.py"]
        BaoStock["BaoStockProvider<br/>baostock.py"]
        
        Base --> Tushare
        Base --> AKShare
        Base --> BaoStock
    end
```
Sources: [tradingagents/dataflows/providers/china/tushare.py:44](), [tradingagents/dataflows/providers/china/akshare.py:20](), [tradingagents/dataflows/providers/china/baostock.py:17]()

---

## Data Standardization and Unit Conversions

Different providers utilize mismatched internal units. The data provider layer normalizes these into standard platform units:

| Metric | Source Provider | Raw Unit | Standardized Platform Unit | Conversion Logic |
|---|---|---|---|---|
| `amount` | Tushare | 千元 (Thousand CNY) | 元 (CNY) | `val * 1000` |
| `volume` | Tushare | 手 (100 Shares) | 股 (Shares) | `val * 100` |
| `total_mv` | Tushare / AKShare | 万元 (10k CNY) | 亿元 (100M CNY) | `val / 10000` |

Sources: [tradingagents/dataflows/providers/china/tushare.py:397-400](), [app/services/data_sources/akshare_adapter.py:155-163]()

---

## Provider Availability Checking and Routing

`DataSourceManager` inspects active configurations and installed libraries at runtime to assemble the priority queue for each market category [tradingagents/dataflows/data_source_manager.py:58-174].

Sources: [tradingagents/dataflows/data_source_manager.py:58-191]()

---

# Page: Caching Architecture

# Caching Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/data_source_priority.py](app/core/data_source_priority.py)
- [app/services/foreign_stock_service.py](app/services/foreign_stock_service.py)
- [app/services/stock_data_service.py](app/services/stock_data_service.py)
- [app/services/unified_stock_service.py](app/services/unified_stock_service.py)
- [tests/test_stock_data_service.py](tests/test_stock_data_service.py)
- [tradingagents/dataflows/cache/adaptive.py](tradingagents/dataflows/cache/adaptive.py)
- [tradingagents/dataflows/cache/db_cache.py](tradingagents/dataflows/cache/db_cache.py)
- [tradingagents/dataflows/cache/file_cache.py](tradingagents/dataflows/cache/file_cache.py)
- [tradingagents/dataflows/cache/integrated.py](tradingagents/dataflows/cache/integrated.py)
- [tradingagents/dataflows/cache/mongodb_cache_adapter.py](tradingagents/dataflows/cache/mongodb_cache_adapter.py)
- [tradingagents/dataflows/stock_data_service.py](tradingagents/dataflows/stock_data_service.py)

</details>



## Purpose and Scope

This document describes the multi-tier caching architecture used by TradingAgents-CN to optimize data retrieval performance and reduce external API calls. The system implements an adaptive and integrated cache hierarchy spanning MongoDB (`DatabaseCacheManager`), Redis, and File-based (`StockDataCache`) storage layers.

For information about data source configuration and fallback mechanisms, see [Data Source Configuration](#7.3). For details on the unified data retrieval interface that leverages this caching system, see [Unified Toolkit System](#6.4).

Sources: `[tradingagents/dataflows/cache/integrated.py:31-58]()`, `[tradingagents/dataflows/cache/adaptive.py:19-43]()`

---

## Cache Hierarchy Overview

TradingAgents-CN implements a sophisticated multi-tier caching strategy coordinated via `IntegratedCacheManager` and `AdaptiveCacheSystem` where each layer serves a specific purpose with different TTL (Time To Live) characteristics and access patterns.

```mermaid
graph TB
    subgraph "Code Space: Request Routing"
        Request["IntegratedCacheManager.load_stock_data()"]
    end
    
    subgraph "Cache Layer 1: MongoDB"
        MongoCache["DatabaseCacheManager._save_to_mongodb()"]
        MongoCheck{"Cache Hit?"}
    end
    
    subgraph "Cache Layer 2: Redis"
        RedisCache["AdaptiveCacheSystem._save_to_redis()"]
        RedisCheck{"Cache Hit?"}
    end
    
    subgraph "Cache Layer 3: File System"
        FileCache["StockDataCache._save_to_file()"]
        FileCheck{"Cache Hit?"}
    end
    
    subgraph "External Data Sources"
        DataSources["Data Providers<br/>(Tushare, AKShare, BaoStock)"]
    end
    
    Request --> MongoCheck
    MongoCheck -->|Hit| ReturnMongo["Return from MongoDB"]
    MongoCheck -->|Miss| RedisCheck
    
    RedisCheck -->|Hit| ReturnRedis["Return from Redis<br/>+ Update MongoDB"]
    RedisCheck -->|Miss| FileCheck
    
    FileCheck -->|Hit| ReturnFile["Return from File<br/>+ Update Redis + MongoDB"]
    FileCheck -->|Miss| DataSources
    
    DataSources --> SaveAll["Save to all caches<br/>File → Redis → MongoDB"]
    SaveAll --> ReturnData["Return Data"]
```

**Cache Priority**: MongoDB → Redis → File → External API

Sources: `[tradingagents/dataflows/cache/integrated.py:74-125]()`, `[tradingagents/dataflows/cache/adaptive.py:78-199]()`

---

## MongoDB Cache Layer (Persistent)

### Overview

MongoDB serves as the **persistent cache layer** with the highest priority in the cache hierarchy via `DatabaseCacheManager` and `MongoDBCacheAdapter`. It stores synchronized market data and provides fast access to frequently requested data.

```mermaid
graph LR
    subgraph "Code Entity Space"
        MongoAdapter["MongoDBCacheAdapter"]
        DBCacheMgr["DatabaseCacheManager"]
        GetData["get_historical_data()"]
        GetFinancial["get_financial_data()"]
        GetQuote["get_market_quote()"]
    end
    
    subgraph "MongoDB Collections"
        MarketQuotes["market_quotes"]
        StockDaily["stock_daily_quotes"]
        StockBasic["stock_basic_info"]
        Financial["financial_data"]
    end
    
    MongoAdapter --> GetData
    DBCacheMgr --> GetFinancial
    DBCacheMgr --> GetQuote
    
    GetData --> StockDaily
    GetFinancial --> Financial
    GetQuote --> MarketQuotes
    GetData --> StockBasic
```

### MongoDBCacheAdapter Implementation

The `MongoDBCacheAdapter` class provides the interface between the data retrieval system and MongoDB cache.

**Key Methods**:

| Method | Purpose | Collection Used | TTL Strategy |
|--------|---------|----------------|--------------|
| `get_historical_data()` | Retrieve K-line data | `stock_daily_quotes` | Query by date range |
| `get_financial_data()` | Retrieve financial metrics | `financial_data` | Latest report period |
| `get_market_quote()` | Retrieve real-time quote | `market_quotes` | Latest record |
| `get_stock_basic_info()` | Retrieve company info | `stock_basic_info` | Daily updates |

**Initialization Logic** [tradingagents/dataflows/cache/mongodb_cache_adapter.py:18-45]():

```python
class MongoDBCacheAdapter:
    def __init__(self):
        self.use_app_cache = use_app_cache_enabled(False)
        self.mongodb_client = None
        self.db = None
        
        if self.use_app_cache:
            self._init_mongodb_connection()
```

Sources: `[tradingagents/dataflows/cache/mongodb_cache_adapter.py:18-79]()`, `[tradingagents/dataflows/cache/db_cache.py:41-94]()`

---

## Redis Cache Layer (Session)

### Overview

Redis provides a **fast session cache layer** managed via `DatabaseCacheManager` and `AdaptiveCacheSystem`, with shorter TTL, primarily used for real-time quotes and temporary data during analysis sessions.

```mermaid
graph TB
    subgraph "Redis Operations in Code"
        Set["AdaptiveCacheSystem._save_to_redis()"]
        Get["AdaptiveCacheSystem._load_from_redis()"]
    end
    
    subgraph "Key Patterns"
        QuoteKey["stock:{code}:quote<br/>TTL: 300s (5 min)"]
        ProgressKey["analysis:{task_id}:progress<br/>TTL: 1440s (24h)"]
    end
    
    Set --> QuoteKey
    Set --> ProgressKey
    Get --> QuoteKey
    Get --> ProgressKey
```

### Configuration and TTL Strategy

Redis cache uses configurable TTL values based on data type:
- **Real-time Quotes**: 5 minutes (300s)
- **Analysis Progress**: 24 hours (86400s)
- **Screening Results**: 30 minutes (1800s)

Sources: `[tradingagents/dataflows/cache/adaptive.py:116-162]()`, `[tradingagents/dataflows/cache/db_cache.py:128-149]()`

---

## File-Based Cache Layer

### Overview

The file-based cache (`StockDataCache`) serves as the **lowest priority cache layer** and provides compatibility with legacy code and offline operation.

```mermaid
graph TB
    subgraph "File Cache Classes"
        CacheMgr["StockDataCache"]
        SaveFile["_save_to_file()"]
        LoadFile["_load_from_file()"]
    end
    
    subgraph "Directory Structure"
        CacheRoot["data_cache/"]
        USStock["us_stocks/"]
        ChinaStock["china_stocks/"]
        Metadata["metadata/"]
    end
    
    CacheMgr --> SaveFile
    CacheMgr --> LoadFile
    CacheRoot --> USStock
    CacheRoot --> ChinaStock
    CacheRoot --> Metadata
```

### Cache Key Generation and Validation

File cache uses deterministic key generation via `_generate_cache_key()` [tradingagents/dataflows/cache/file_cache.py:176-185]():
- **Key Format**: `{symbol}_{data_type}_{cache_key}`
- **Validation**: Checks file existence, TTL expiration, and metadata consistency.

Sources: `[tradingagents/dataflows/cache/file_cache.py:21-95]`, `[tradingagents/dataflows/cache/file_cache.py:138-185]()`

---

## Cache Integration with IntegratedCacheManager

### Unified Cache Strategy

The `IntegratedCacheManager` implements a unified caching strategy that coordinates traditional file cache and `AdaptiveCacheSystem`.

```python
class IntegratedCacheManager:
    def __init__(self, cache_dir: str = None):
        self.legacy_cache = StockDataCache(cache_dir)
        self.adaptive_cache = None
        self.use_adaptive = False
        if ADAPTIVE_CACHE_AVAILABLE:
            self.adaptive_cache = AdaptiveCacheSystem(cache_dir)
            self.use_adaptive = True
```

Sources: `[tradingagents/dataflows/cache/integrated.py:31-58]()`, `[tradingagents/dataflows/cache/integrated.py:74-125]()`

---

## TTL Configuration and Invalidation

### TTL Hierarchy

Different data types have distinct TTL values configured in `AdaptiveCacheSystem`:
- **Real-time Quotes**: 600 seconds (10 minutes)
- **Historical K-line**: 7200 seconds (2 hours)
- **Basic Info**: 86400 seconds (1 day)

Sources: `[app/services/foreign_stock_service.py:30-41]()`, `[tradingagents/dataflows/cache/adaptive.py:51-68]()`

---

## Performance Optimization & Best Practices

1. **Enable App Cache**: Utilize `TA_USE_APP_CACHE` to prioritize MongoDB persistent storage.
2. **Request Deduplication**: `ForeignStockService` implements concurrent request locks (`_request_locks`) to avoid duplicate external API calls during cache misses.
3. **Hit Rate Monitoring**: Track response latencies and layer hit ratios via administrative endpoints.

Sources: `[app/services/foreign_stock_service.py:53-58]`, `[tradingagents/dataflows/cache/mongodb_cache_adapter.py:18-31]()`

---

## Configuration Reference

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `TA_USE_APP_CACHE` | `true` | Enable MongoDB/Integrated cache |
| `MONGODB_PORT` | `27018` | MongoDB port |
| `REDIS_PORT` | `6380` | Redis port |
| `TRADINGAGENTS_CACHE_DIR` | `data_cache` | File cache directory |

Sources: `[tradingagents/dataflows/cache/db_cache.py:59-62]()`, `[tradingagents/dataflows/cache/adaptive.py:29-33]()`

---

# Page: Unified Toolkit System

# Unified Toolkit System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/tools/implementations/fundamentals/stock_fundamentals.py](core/tools/implementations/fundamentals/stock_fundamentals.py)
- [core/tools/implementations/market/stock_market_data.py](core/tools/implementations/market/stock_market_data.py)
- [core/tools/implementations/news/stock_news.py](core/tools/implementations/news/stock_news.py)
- [core/tools/implementations/social/stock_sentiment.py](core/tools/implementations/social/stock_sentiment.py)
- [tests/test_akshare_priority_fix.py](tests/test_akshare_priority_fix.py)
- [tests/test_documentation_consistency.py](tests/test_documentation_consistency.py)
- [tests/test_duplicate_progress_fix.py](tests/test_duplicate_progress_fix.py)
- [tests/test_env_compatibility.py](tests/test_env_compatibility.py)
- [tests/test_unified_fundamentals.py](tests/test_unified_fundamentals.py)
- [tests/test_volume_mapping_issue.py](tests/test_volume_mapping_issue.py)
- [tradingagents/agents/utils/agent_utils.py](tradingagents/agents/utils/agent_utils.py)
- [tradingagents/dataflows/interface.py](tradingagents/dataflows/interface.py)
- [tradingagents/dataflows/news/realtime_news.py](tradingagents/dataflows/news/realtime_news.py)
- [tradingagents/dataflows/providers/us/alpha_vantage_news.py](tradingagents/dataflows/providers/us/alpha_vantage_news.py)
- [tradingagents/utils/enhanced_news_filter.py](tradingagents/utils/enhanced_news_filter.py)
- [tradingagents/utils/news_filter.py](tradingagents/utils/news_filter.py)
- [tradingagents/utils/news_filter_integration.py](tradingagents/utils/news_filter_integration.py)

</details>



## Purpose and Scope

The Unified Toolkit System provides a market-agnostic interface for data acquisition across multiple financial markets (A-share, Hong Kong, US) and data sources. It abstracts stock market detection, data source routing, and provider fallback logic behind simple unified tool functions. Agents call a single tool (e.g., `get_stock_fundamentals_unified` defined in `core/tools/implementations/fundamentals/stock_fundamentals.py`) that automatically:

1. Detects the stock market type (A-share, HK, US) using regex pattern matching and `StockUtils` [`[tradingagents/utils/stock_utils.py]()`]
2. Routes to appropriate data sources based on database-configured priorities read via MongoDB system configs [`[tradingagents/dataflows/interface.py:55-173]()`]
3. Implements cascading fallback across multiple providers if primary sources fail [`[core/tools/implementations/fundamentals/stock_fundamentals.py:110-164]()`]
4. Normalizes data formats and currency units for consistent agent consumption

This design isolates agents from data source complexity and enables resilient data acquisition without requiring market-specific tool selection logic in agent code.

Related pages: [DataSourceManager](#6.1) for provider orchestration, [Market Detection and Routing](#6.5) for market identification logic, [Data Providers](#6.2) for individual provider implementations, [Caching Architecture](#6.3) for caching mechanisms.

Sources: [core/tools/implementations/fundamentals/stock_fundamentals.py:1-164](), [tradingagents/dataflows/interface.py:55-173]()

## Architecture Overview

### Three-Layer Architecture

The Unified Toolkit System implements a clean separation of concerns across three layers:

**Title**: Unified Toolkit Three-Layer Architecture

```mermaid
graph TB
    subgraph "Layer_1_Agent_Tool_Interface"
        TOOLKIT["Toolkit class<br/>(tradingagents/agents/utils/agent_utils.py)"]
        UFT["get_stock_fundamentals_unified<br/>(stock_fundamentals.py)"]
        UMT["get_stock_market_data_unified<br/>(stock_market_data.py)"]
        UNT["get_stock_news_unified<br/>(stock_news.py)"]
        UST["get_stock_sentiment_unified<br/>(stock_sentiment.py)"]
    end
    
    subgraph "Layer_2_Unified_Interface_Functions"
        INTERFACE["interface.py<br/>(tradingagents/dataflows/interface.py)"]
        GFU["_load_recent_financial_data()"]
        GMU["get_china_stock_data_unified()"]
        GNU["_get_enabled_hk_data_sources()"]
        GSU["get_chinese_social_sentiment()"]
        DETECT["StockUtils.get_market_info()"]
    end
    
    subgraph "Layer_3_DataSourceManager_Providers"
        DSM["DataSourceManager<br/>(data_source_manager.py)"]
        PRIORITY["_get_a_share_enabled_sources()"]
        FALLBACK["_try_fallback_sources()"]
        
        PROVIDERS["Data Providers"]
        TUSHARE["TushareProvider"]
        AKSHARE["AKShareProvider"]
        BAOSTOCK["BaoStockProvider"]
        YFINANCE["YahooFinanceProvider"]
        FINNHUB["FinnhubProvider"]
    end
    
    TOOLKIT --> UFT
    TOOLKIT --> UMT
    TOOLKIT --> UNT
    TOOLKIT --> UST
    
    UFT --> GFU
    UMT --> GMU
    UNT --> GNU
    UST --> GSU
    
    GFU --> DETECT
    GMU --> DETECT
    DETECT --> DSM
    
    DSM --> PRIORITY
    PRIORITY --> FALLBACK
    
    FALLBACK --> PROVIDERS
    PROVIDERS --> TUSHARE
    PROVIDERS --> AKSHARE
    PROVIDERS --> BAOSTOCK
    PROVIDERS --> YFINANCE
    PROVIDERS --> FINNHUB
```

**Layer 1** exposes `@tool` decorated methods to agents via the `Toolkit` wrapper class `[tradingagents/agents/utils/agent_utils.py:42-153]()`. 

**Layer 2** provides market-agnostic interface functions in `interface.py` `[tradingagents/dataflows/interface.py:1-113]()` that detect stock market type and dispatch requests.

**Layer 3** manages data source priority ordering (from MongoDB configuration via `_get_enabled_hk_data_sources()` and `_get_enabled_us_data_sources()`), implements cascading fallback logic, and coordinates individual data providers `[tradingagents/dataflows/interface.py:55-173]()`.

Sources: [tradingagents/agents/utils/agent_utils.py:42-153](), [tradingagents/dataflows/interface.py:55-173]()

### Unified Tool Call Flow

**Title**: Unified Tool Execution Flow with Market Detection

```mermaid
sequenceDiagram
    participant Agent
    participant Tool as get_stock_fundamentals_unified<br/>(stock_fundamentals.py)
    participant Interface as interface.py
    participant Utils as StockUtils
    participant DSM as DataSourceManager
    participant Cache as MongoDB Cache
    participant Provider1 as TushareProvider
    participant Provider2 as AKShareProvider
    
    Agent->>Tool: invoke({"ticker": "600036"})
    Tool->>Interface: _load_recent_financial_data("600036")
    Interface->>Utils: get_market_info("600036")
    Utils-->>Interface: market_name: CHINA_A
    
    Interface->>DSM: get_financial_data("600036")
    DSM->>DSM: Read priority from MongoDB system_configs
    Note over DSM: Priority order: Tushare > AKShare > BaoStock
    
    DSM->>Cache: Check optimized_cache / collection
    Cache-->>DSM: Cache miss
    
    DSM->>Provider1: TushareProvider.get_financial_data()
    Provider1-->>DSM: ❌ Rate limit exceeded
    
    DSM->>Provider2: AKShareProvider.get_financial_data()
    Provider2-->>DSM: ✅ Data returned
    
    DSM->>Cache: Save raw payload to cache
    DSM->>DSM: _normalize_financial_payload()
    DSM-->>Interface: Normalized records
    Interface-->>Tool: Formatted markdown string
    Tool-->>Agent: "股票代码: 600036 基本面数据..."
```

This flow demonstrates:
1. **Automatic Market Detection**: Stock code "600036" matches A-share pattern via `StockUtils` `[core/tools/implementations/fundamentals/stock_fundamentals.py:112-115]()`.
2. **Priority-Based Routing**: DataSourceManager tries providers in configured priority order `[core/tools/implementations/fundamentals/stock_fundamentals.py:130-155]()`.
3. **Cascading Fallback**: When Tushare fails, automatically falls back to AKShare `[core/tools/implementations/fundamentals/stock_fundamentals.py:130-155]()`.
4. **Transparent Caching**: Cache layer is checked first via `_load_recent_financial_data()` `[core/tools/implementations/fundamentals/stock_fundamentals.py:120-126]()`.
5. **Format Normalization**: Data is standardized before returning to agent via `_normalize_financial_payload()` `[core/tools/implementations/fundamentals/stock_fundamentals.py:61-84]()`.

Sources: [core/tools/implementations/fundamentals/stock_fundamentals.py:61-164]()

### Tool Decorator Pattern

Each tool method is decorated with `@tool` from LangChain and registered via `@register_tool` (e.g. in `stock_sentiment.py` `[core/tools/implementations/social/stock_sentiment.py:18-35]()`), providing automatic type annotation parsing and metadata for ReAct agents.

```mermaid
graph LR
    subgraph "Tool_Declaration"
        DECORATOR["@tool and @register_tool"]
        STATIC["Python Function"]
        METHOD["get_stock_sentiment_unified()"]
        ANNOTATIONS["Annotated parameters"]
        DOCSTRING["Docstring with metadata"]
    end
    
    subgraph "Agent_Integration"
        AGENT["ReAct Agent"]
        SELECTION["Tool Selection"]
        EXECUTION["Tool Execution"]
        RESULT["Formatted Markdown Result"]
    end
    
    DECORATOR --> STATIC
    STATIC --> METHOD
    METHOD --> ANNOTATIONS
    ANNOTATIONS --> DOCSTRING
    
    DOCSTRING --> AGENT
    AGENT --> SELECTION
    SELECTION --> EXECUTION
    EXECUTION --> RESULT
```

Sources: [core/tools/implementations/social/stock_sentiment.py:18-50]()

## Unified Tool Functions

### Core Unified Tools

The system provides four primary unified tools that abstract all market detection and data source routing:

| Unified Tool | Purpose | Markets Supported | Key Features |
|--------------|---------|-------------------|--------------|
| `get_stock_fundamentals_unified` | Financial metrics (income statement, balance sheet, cash flow) | A-share, HK, US | Auto-detects market, normalizes financial payload via `_normalize_financial_payload()` |
| `get_stock_market_data_unified` | Price data + technical indicators | A-share, HK, US | Includes history and technical indicators per market |
| `get_stock_news_unified` | Company-specific news aggregation | A-share, HK, US | Routes to local, tushare, akshare, or google/finnhub |
| `get_stock_sentiment_unified` | Social media sentiment analysis | A-share, HK, US | Prioritizes user-uploaded messages in `social_media_messages` MongoDB collection `[core/tools/implementations/social/stock_sentiment.py:70-107]()` |

**Key Design Principle**: Agents call a single tool without knowing the underlying market or data sources. The tool introspects the stock code pattern, routes to appropriate providers, and normalizes output format.

Sources: [core/tools/implementations/fundamentals/stock_fundamentals.py:1-164](), [core/tools/implementations/social/stock_sentiment.py:36-65]()

### Unified Tool Signatures

Each unified tool follows a consistent signature pattern with `Annotated` types:

```python
@tool
@register_tool(
    tool_id="get_stock_sentiment_unified",
    name="统一股票情绪分析",
    category="social",
    is_online=True,
    ...
)
def get_stock_sentiment_unified(
    ticker: Annotated[str, "股票代码（支持A股、港股、美股）"],
    curr_date: Annotated[str, "当前日期，格式：YYYY-MM-DD"]
) -> str:
    ...
```

**Parameter Standardization**: All unified tools use standardized parameter names (`ticker`, `curr_date`, `start_date`, `end_date`) regardless of underlying provider API requirements.

Sources: [core/tools/implementations/social/stock_sentiment.py:36-50]()

### Market Detection Logic

**Title**: Market Detection Pattern Matching Flow

```mermaid
graph TD
    INPUT["Stock Code Input<br/>(e.g. '000001', '0700.HK', 'AAPL')"]
    UTILS["StockUtils.get_market_info()"]
    
    CHECK_CHINA["is_china = True / False"]
    CHECK_HK["is_hk = True / False"]
    CHECK_US["is_us = True / False"]
    
    RESULT_ASHARE["market_name: 中国A股<br/>currency: 人民币 (¥)"]
    RESULT_HK["market_name: 港股<br/>currency: 港币 (HK$)"]
    RESULT_US["market_name: 美股<br/>currency: 美元 ($)"]
    
    ROUTE_CHINESE["Query social_media_messages / Tushare / AKShare"]
    ROUTE_US["Query YFinance / Finnhub"]
    
    INPUT --> UTILS
    UTILS --> CHECK_CHINA
    UTILS --> CHECK_HK
    UTILS --> CHECK_US
    
    CHECK_CHINA -->|Match A-share| RESULT_ASHARE
    CHECK_HK -->|Match .HK| RESULT_HK
    CHECK_US -->|Match Alpha| RESULT_US
    
    RESULT_ASHARE --> ROUTE_CHINESE
    RESULT_HK --> ROUTE_CHINESE
    RESULT_US --> ROUTE_US
```

**Market Categories**: The system evaluates market classification dynamically using `StockUtils.get_market_info()` [`[core/tools/implementations/social/stock_sentiment.py:54-62]()`], categorizing tickers into A-shares, Hong Kong stocks, and US stocks to determine specific database collections or provider API endpoints.

Sources: [core/tools/implementations/social/stock_sentiment.py:54-62]()

## Data Source Fallback Strategy

### Priority-Based Fallback Chain

**Title**: Cascading Fallback Across Multiple Providers

```mermaid
graph TD
    UNIFIED["Tool Invocation<br/>(e.g., _load_recent_financial_data)"]
    CACHE["OptimizedChinaDataProvider Cache"]
    
    CHECK_CACHE{"Cache Hit?"}
    
    P1["TushareProvider.get_financial_data()"]
    CHECK_P1{"Success?"}
    
    P2["AKShareProvider.get_financial_data()"]
    CHECK_P2{"Success?"}
    
    NORMALIZE["_normalize_financial_payload()"]
    FALLBACK["Return empty/fallback payload"]
    
    UNIFIED --> CACHE
    CACHE --> CHECK_CACHE
    CHECK_CACHE -->|Yes| NORMALIZE
    CHECK_CACHE -->|No| P1
    
    P1 --> CHECK_P1
    CHECK_P1 -->|Yes| NORMALIZE
    CHECK_P1 -->|No| P2
    
    P2 --> CHECK_P2
    CHECK_P2 -->|Yes| NORMALIZE
    CHECK_P2 -->|No| FALLBACK
    
    NORMALIZE --> SUCCESS["Return Standard Records"]
```

**Priority Order Configuration**: Data source configuration routines such as `_get_enabled_hk_data_sources()` and `_get_enabled_us_data_sources()` inspect the MongoDB collection `system_configs` for active data source configurations and sort by priority order `[tradingagents/dataflows/interface.py:55-173]`.

Sources: [tradingagents/dataflows/interface.py:55-173](), [core/tools/implementations/fundamentals/stock_fundamentals.py:110-164]()

### Data Normalization Layer

**Title**: Data Format Normalization Process

```mermaid
graph LR
    RAW["Raw Provider Payload<br/>(Tushare/AKShare dict)"]
    NORMALIZE["_normalize_financial_payload()"]
    
    subgraph "Normalization Steps"
        INCOME["income_statement coercion"]
        BALANCE["balance_sheet coercion"]
        CASH["cash_flow coercion"]
        INDICATORS["financial_indicators coercion"]
    end
    
    OUTPUT["Normalized Dict Schema"]
    
    RAW --> NORMALIZE
    NORMALIZE --> INCOME
    NORMALIZE --> BALANCE
    NORMALIZE --> CASH
    NORMALIZE --> INDICATORS
    INCOME --> OUTPUT
    BALANCE --> OUTPUT
    CASH --> OUTPUT
    INDICATORS --> OUTPUT
```

**Key Normalizations**:
1. **Record Coercion**: `_coerce_records()` ensures pandas DataFrames or raw dict lists are safely converted to dictionaries `[core/tools/implementations/fundamentals/stock_fundamentals.py:48-59]`.
2. **Field Mapping**: `_normalize_financial_payload()` maps alternative keys (`raw_data`, `financial_data`, `main_indicators`) to standard fields (`income_statement`, `balance_sheet`, `cash_flow`, `financial_indicators`) `[core/tools/implementations/fundamentals/stock_fundamentals.py:61-84]`.

Sources: [core/tools/implementations/fundamentals/stock_fundamentals.py:48-84]()

## Error Handling and Resilience

### Multi-Level Error Handling

The system implements error handling across layers:
1. **Async-in-Sync Runner**: `_run_async_in_sync()` handles coroutine execution safely inside synchronous tool call boundaries using `asyncio.run()` or dedicated thread pool executors `[core/tools/implementations/fundamentals/stock_fundamentals.py:28-46]`.
2. **Provider Exception Catching**: Individual provider exceptions are caught with `try...except` blocks, logging warnings and triggering subsequent fallbacks in sequence `[core/tools/implementations/fundamentals/stock_fundamentals.py:119-155]`.

Sources: [core/tools/implementations/fundamentals/stock_fundamentals.py:28-46,119-155]()

## Configuration and Customization

### Configuration Management

The `Toolkit` class supports class-level configuration updates through `DEFAULT_CONFIG` integration [`[tradingagents/agents/utils/agent_utils.py:42-58]()`]:

```python
class Toolkit:
    _config = DEFAULT_CONFIG.copy()

    @classmethod
    def update_config(cls, config):
        """Update the class-level configuration."""
        cls._config.update(config)
```

Sources: [tradingagents/agents/utils/agent_utils.py:42-58]()

---

# Page: Market Detection and Routing

# Market Detection and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/paper.py](app/routers/paper.py)
- [app/routers/stocks.py](app/routers/stocks.py)
- [app/services/data_sources/akshare_adapter.py](app/services/data_sources/akshare_adapter.py)
- [app/services/data_sources/baostock_adapter.py](app/services/data_sources/baostock_adapter.py)
- [app/services/quotes_service.py](app/services/quotes_service.py)
- [app/services/trading_calendar_service.py](app/services/trading_calendar_service.py)
- [app/worker/hk_data_service.py](app/worker/hk_data_service.py)
- [app/worker/hk_sync_service.py](app/worker/hk_sync_service.py)
- [app/worker/us_data_service.py](app/worker/us_data_service.py)
- [app/worker/us_sync_service.py](app/worker/us_sync_service.py)
- [frontend/src/utils/market.ts](frontend/src/utils/market.ts)
- [tests/quick_test_hk.py](tests/quick_test_hk.py)
- [tests/test_cli_hk.py](tests/test_cli_hk.py)
- [tests/test_finnhub_connection.py](tests/test_finnhub_connection.py)
- [tests/test_finnhub_hk.py](tests/test_finnhub_hk.py)
- [tests/test_hk_improved.py](tests/test_hk_improved.py)
- [tests/test_hk_simple.py](tests/test_hk_simple.py)
- [tests/test_hk_stock_functionality.py](tests/test_hk_stock_functionality.py)
- [tests/test_tushare_integration.py](tests/test_tushare_integration.py)
- [tests/test_web_hk.py](tests/test_web_hk.py)
- [tradingagents/core/engine/phase_executors/data_collection.py](tradingagents/core/engine/phase_executors/data_collection.py)

</details>



## Purpose and Scope

This document details the automatic market detection, code normalization, and per-market routing mechanisms in `TradingAgents-CN`. The system handles multi-market analysis across Chinese A-shares, ETFs, Hong Kong stocks (HK), and US stocks by identifying ticker patterns and dynamically routing data queries through `StockUtils`, `DataSourceManager`, and specialized worker/router modules.

**Related Pages:**
- For data providers, see [Data Providers](#6.2)
- For priority ordering and fallback configuration, see [DataSourceManager](#6.1)
- For caching layers, see [Caching Architecture](#6.3)

---

## Market Type Identification and Code Normalization

### Supported Markets and Patterns

The system distinguishes between four primary market categories based on ticker syntax and prefix rules:

| Market | Identifier | Code Pattern / Syntax | Examples | Primary Providers / Handlers |
|--------|------------|-----------------------|----------|------------------------------|
| **A-Share (CN)** | `CN` / `a_shares` | 6-digit numeric: `^\d{6}$` | `600036`, `000001` | Tushare, AKShare, BaoStock |
| **ETF (CN)** | `CN` (ETF subset) | 6-digit numeric starting with `50, 51, 52, 56, 58, 15, 16, 18` | `510300`, `159915` | Tushare, AKShare |
| **Hong Kong (HK)** | `HK` / `hk_stocks` | 4-5 digits or `.HK` suffix: `^\d{4,5}(\.HK)?$` | `0700.HK`, `9988.HK`, `00700` | AKShare (`ImprovedHKStockProvider`), YFinance (`HKStockProvider`) |
| **US Stocks (US)** | `US` / `us_stocks` | Pure alphabetic: `^[A-Z]+$` | `AAPL`, `TSLA`, `MSFT` | YFinance (`YFinanceUtils`), Finnhub |

Sources: [app/routers/paper.py:16-93](), [tests/test_hk_improved.py:19-24](), [app/worker/hk_data_service.py:44-47]()

### Detection and Normalization Implementation

Market detection is implemented across multiple modules, notably in `app/routers/paper.py` via `_detect_market_and_code` and `_resolve_market_and_code`, and in `tradingagents/utils/stock_utils.py` via `StockUtils.get_market_info`.

```mermaid
graph TB
    sub-graph-natural["Natural Language / Input Space"]
    Input["User Input Symbol<br/>(e.g., '0700', '0700.HK', 'AAPL', '510300')"]

    sub-graph-code["Code Entity Space"]
    NormalizeFunc["_detect_market_and_code(code)<br/>app/routers/paper.py:38"]
    ResolveFunc["_resolve_market_and_code(code, market)<br/>app/routers/paper.py:75"]
    StockUtilsMethod["StockUtils.get_market_info(ticker)<br/>tradingagents/utils/stock_utils.py"]

    DecisionHK["HK Match:<br/>endswith('.HK') or 4-5 digits<br/>Normalized: zfill(5) + '.HK'"]
    DecisionUS["US Match:<br/>^[A-Z]+$<br/>Normalized: uppercase"]
    DecisionETF["ETF Match:<br/>CN + ETF prefixes<br/>(50,51,52,56,58,15,16,18)"]
    DecisionCN["A-Share Match:<br/>6 digits zfill(6)"]

    Input --> NormalizeFunc
    NormalizeFunc --> DecisionHK
    NormalizeFunc --> DecisionUS
    NormalizeFunc --> DecisionCN
    
    DecisionHK --> ResolveFunc
    DecisionUS --> ResolveFunc
    DecisionCN --> ResolveFunc
    ResolveFunc --> DecisionETF
    ResolveFunc --> StockUtilsMethod
```

**Diagram: Bridging Natural Language Input to Code Routing Entities**  
*Sources:* [app/routers/paper.py:38-93](), [tests/test_hk_improved.py:27-32]()

---

## Configuration-Driven Routing Architecture

### Database Configuration and Priority Resolution

Market routing relies on active configuration records stored in MongoDB (e.g., `system_configs` and `data_source_configs`), which associate data providers with specific market categories (`a_shares`, `hk_stocks`, `us_stocks`).

```mermaid
graph TB
    sub-graph-routing["Routing Execution Space"]
    APIEndpoint["FastAPI Router<br/>app/routers/stocks.py"]
    PaperRouter["Paper Trading Router<br/>app/routers/paper.py"]
    DSM["DataSourceManager<br/>tradingagents/dataflows/data_source_manager.py"]

    sub-graph-storage["Persistence & Config Space"]
    MongoColl["MongoDBCollection:<br/>system_configs / data_source_configs"]
    HKService["HKDataService<br/>app/worker/hk_sync_service.py"]
    USService["USSyncService<br/>app/worker/us_sync_service.py"]

    APIEndpoint --> DSM
    PaperRouter --> DSM
    DSM --> MongoColl
    MongoColl --> HKService
    MongoColl --> USService
```

**Diagram: Routing Infrastructure Code Mapping**  
*Sources:* [app/routers/stocks.py:66-212](), [app/routers/paper.py:152-191](), [app/worker/hk_data_service.py:36-52]()

---

## Per-Market Routing and Service Integration

### Hong Kong Data Service Routing (`HKDataService`)

For Hong Kong equities, the system uses an on-demand fetching and caching pattern via `HKDataService` (`app/worker/hk_data_service.py`), routing between `yfinance` and `akshare` (`ImprovedHKStockProvider`) based on configuration settings.

```python
# app/worker/hk_data_service.py:57-87
async def get_stock_info(
    self, 
    stock_code: str, 
    source: Optional[str] = None,
    force_refresh: bool = False
) -> Optional[Dict[str, Any]]:
    if source is None:
        source = self.default_source
    normalized_code = stock_code.lstrip('0').zfill(5)
    # Checks MongoDB cache or delegates to self.providers[source]
```

Sources: [app/worker/hk_data_service.py:36-116](), [app/worker/hk_sync_service.py:38-109]()

### US Data Service Routing (`USSyncService`)

US stocks are synchronized and queried via `USSyncService` (`app/worker/us_sync_service.py`), utilizing `YFinanceUtils` for quotes and fundamentals, with optional symbol list discovery via `Finnhub`.

Sources: [app/worker/us_sync_service.py:36-131]()

### Paper Trading Multi-Currency and Market Rules

The paper trading execution engine (`app/routers/paper.py`) handles multi-market order placement, commission calculation, and currency accounting (`CNY`, `HKD`, `USD`) using `_resolve_market_and_code` to ensure proper routing of orders.

```python
# app/routers/paper.py:20-24
INITIAL_CASH_BY_MARKET = {
    "CNY": 1_000_000.0,   # A-shares
    "HKD": 1_000_000.0,   # HK stocks
    "USD": 100_000.0      # US stocks
}
```

Sources: [app/routers/paper.py:19-93](), [app/routers/paper.py:152-191]()

---

## Frontend Market Detection Utilities

The Vue frontend implements mirror logic in TypeScript (`frontend/src/utils/market.ts`) to normalize symbols and determine display currencies (e.g., `¥` for A-shares, `HK$` for HK stocks, `$` for US stocks).

Sources: [frontend/src/utils/market.ts:1-51](), [tests/test_web_hk.py:113-151]()

---

# Page: Data Synchronization Workers

# Data Synchronization Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/akshare_init.py](app/routers/akshare_init.py)
- [app/routers/baostock_init.py](app/routers/baostock_init.py)
- [app/routers/multi_source_sync.py](app/routers/multi_source_sync.py)
- [app/routers/tushare_init.py](app/routers/tushare_init.py)
- [app/services/basics_sync_service.py](app/services/basics_sync_service.py)
- [app/services/financial_data_service.py](app/services/financial_data_service.py)
- [app/services/historical_data_service.py](app/services/historical_data_service.py)
- [app/services/multi_source_basics_sync_service.py](app/services/multi_source_basics_sync_service.py)
- [app/utils/thread_safe_db.py](app/utils/thread_safe_db.py)
- [app/worker/akshare_sync_service.py](app/worker/akshare_sync_service.py)
- [app/worker/baostock_init_service.py](app/worker/baostock_init_service.py)
- [app/worker/baostock_sync_service.py](app/worker/baostock_sync_service.py)
- [app/worker/example_sdk_sync_service.py](app/worker/example_sdk_sync_service.py)
- [app/worker/financial_data_sync_service.py](app/worker/financial_data_sync_service.py)
- [app/worker/tushare_sync_service.py](app/worker/tushare_sync_service.py)
- [cli/baostock_init.py](cli/baostock_init.py)
- [frontend/src/api/sync.ts](frontend/src/api/sync.ts)
- [tests/analyze_akshare_data.py](tests/analyze_akshare_data.py)
- [tests/check_key_metrics.py](tests/check_key_metrics.py)
- [tests/test_akshare_financial_data_service.py](tests/test_akshare_financial_data_service.py)
- [tests/test_quotes_sync_status.py](tests/test_quotes_sync_status.py)
- [tests/test_trading_time_logic.py](tests/test_trading_time_logic.py)

</details>



## Purpose and Scope

This page details the data synchronization and initialization architecture within `TradingAgents-CN`. It covers background worker services for fetching, standardizing, and persisting multi-market financial data across providers (Tushare, AKShare, and BaoStock). This includes fundamental stock data, financial statements, historical quotes, and real-time data ingestion, along with RESTful initialization endpoints and trading-time freshness validation rules.

---

## 1. Multi-Source Synchronization Architecture & Priority

The multi-source synchronization subsystem manages stock basic information across three primary providers with an explicit fallback priority: Tushare (`DataSourcePriority.TUSHARE = 1`), AKShare (`DataSourcePriority.AKSHARE = 2`), and BaoStock (`DataSourcePriority.BAOSTOCK = 3`) [app/services/multi_source_basics_sync_service.py:35-40, app/services/multi_source_basics_sync_service.py:4-4].

The orchestrator service `MultiSourceBasicsSyncService` provides asynchronous background synchronization tasks that update the MongoDB collection `stock_basic_info` and persist operation status in `sync_status` [app/services/multi_source_basics_sync_service.py:29-31, app/services/multi_source_basics_sync_service.py:60-70].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        MS["MultiSourceBasicsSyncService"] --> DS["DataSourcePriority"]
        MS --> MDB["get_mongo_db()"]
        MDB --> COLL1["stock_basic_info Collection"]
        MDB --> COLL2["sync_status Collection"]
    end
    subnatural ["Natural Language Space"]
        NL1["Background Sync Request"] --> MS
        NL2["Priority Fallback Tushare > AKShare > BaoStock"] --> MS
    end
    style MS fill:none,stroke:#000,stroke-width:2px
    style MDB fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Multi-Source Synchronization Bridge Architecture.*

Sources: `[app/services/multi_source_basics_sync_service.py:35-91]()`

---

## 2. Provider-Specific Sync Workers

Each data provider is backed by dedicated worker classes designed to handle provider quirks, rate limiting, and batch write strategies:

*   **AKShareSyncService**: Implemented in `app/worker/akshare_sync_service.py`, this service handles stock lists, real-time quotes, and history via `AKShareProvider` [app/worker/akshare_sync_service.py:29-48]. It includes helper utility `_is_etf_code()` to route ETF symbols away from stock-specific pipelines [app/worker/akshare_sync_service.py:22-26].
*   **TushareSyncService**: Implemented in `app/worker/tushare_sync_service.py`, it leverages `TushareProvider` and token rate limiters (`get_tushare_rate_limiter`) to synchronize basic info, handling batch operations with strict progress updates (`_update_progress`) [app/worker/tushare_sync_service.py:44-66].
*   **BaoStockSyncService**: Implemented in `app/worker/baostock_sync_service.py`, this service handles BaoStock batch updates, integrating valuation metrics (PE, PB, PS, PCF) and market capitalizations [app/worker/baostock_sync_service.py:34-48, app/worker/baostock_sync_service.py:160-181].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        AK["AKShareSyncService"] --> AKP["get_akshare_provider()"]
        TU["TushareSyncService"] --> TUP["TushareProvider"]
        BS["BaoStockSyncService"] --> BSP["BaoStockProvider"]
        AK --> DB["MongoDB stock_basic_info"]
        TU --> DB
        BS --> DB
    end
    style AK fill:none,stroke:#000,stroke-width:2px
    style TU fill:none,stroke:#000,stroke-width:2px
    style BS fill:none,stroke:#000,stroke-width:2px
    style DB fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Provider Worker Class Architecture and Database Persistence.*

Sources: `[app/worker/akshare_sync_service.py:29-78](), [app/worker/tushare_sync_service.py:44-80](), [app/worker/baostock_sync_service.py:34-70]()`

---

## 3. Financial and Historical Data Workers

Financial and historical record synchronization is decoupled into specialized database services that manage vectorised dataframe transformations and bulk upsert operations with retry logic:

*   **FinancialDataSyncService**: Manages parallel execution across multiple data sources using thread-pool wrappers (`sync_financial_data`) to fetch quarterly and annual reports [app/worker/financial_data_sync_service.py:51-112].
*   **FinancialDataService**: Standardizes and persists financial records into `stock_financial_data` and period-expanded collections (`stock_financial_periods`) using `ReplaceOne` bulk operations [app/services/financial_data_service.py:18-24, app/services/financial_data_service.py:160-193].
*   **HistoricalDataService**: Manages daily, weekly, and monthly quotes in `stock_daily_quotes`, performing unit conversions (e.g., converting Tushare amounts from thousands to actual monetary values) prior to bulk writes [app/services/historical_data_service.py:18-36, app/services/historical_data_service.py:126-138].

Sources: `[app/worker/financial_data_sync_service.py:51-112](), [app/services/financial_data_service.py:18-35](), [app/services/historical_data_service.py:18-40]()`

---

## 4. Initialization Routers and Background Services

Initialization services provide RESTful endpoints for bootstrapping databases from scratch.

*   **BaoStock Initialization Service**: `BaoStockInitService` coordinates multi-step initialization (checking database status, fetching basic info, daily/weekly/monthly history, and financial statements) [app/worker/baostock_init_service.py:48-135].
*   **FastAPI Initialization Routers**: Routers such as `app/routers/baostock_init.py` and `app/routers/multi_source_sync.py` expose endpoints (e.g., `/api/baostock-init/start-full`, `/api/sync/multi-source/stock_basics/run`) that accept execution flags (`force`, `historical_days`) and dispatch tasks to `BackgroundTasks` [app/routers/baostock_init.py:83-117, app/routers/multi_source_sync.py:163-192].

Sources: `[app/worker/baostock_init_service.py:48-135](), [app/routers/baostock_init.py:83-127](), [app/routers/multi_source_sync.py:163-192]()`

---

## 5. Trading-Time Logic and Freshness Mechanics

Real-time quotes synchronization services use strict time-window filters to determine whether the market is open. For instance, `QuotesIngestionService._is_trading_time()` evaluates whether the current timestamp falls within A-share trading windows (`09:30-11:30` and `13:00-15:00`), inclusive of a 30-minute post-market buffer period (`15:00-15:30`) to capture final settlement quotes [tests/test_quotes_sync_status.py:30-47].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        QIS["QuotesIngestionService"] --> ITT["_is_trading_time()"]
        ITT --> TZ["ZoneInfo(settings.TIMEZONE)"]
        ITT --> WIN1["Morning Session: 09:30 - 11:30"]
        ITT --> WIN2["Afternoon Session: 13:00 - 15:00"]
        ITT --> BUF["Buffer Period: 15:00 - 15:30"]
    end
    style QIS fill:none,stroke:#000,stroke-width:2px
    style ITT fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Trading Time Verification Flow within Quotes Ingestion.*

Sources: `[tests/test_quotes_sync_status.py:24-67]()`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/config.py](app/models/config.py)
- [app/routers/config.py](app/routers/config.py)
- [core/llm/models.py](core/llm/models.py)
- [core/llm/tool_normalizer.py](core/llm/tool_normalizer.py)
- [frontend/src/api/config.ts](frontend/src/api/config.ts)

</details>



## Purpose and Scope

The Configuration System provides centralized, runtime-updatable configuration management for the TradingAgents-CN platform. It implements a three-tier priority hierarchy (MongoDB > Environment Variables > Code Defaults) that enables dynamic configuration changes without service restarts, supports multiple LLM providers and data sources, and maintains security through API key sanitization and environment-based secrets management.

This page serves as a high-level overview of the configuration management architecture. For deeper technical details on specific subsystems, refer to the child pages:
- [UnifiedConfigManager](#7.1)
- [LLM Provider Configuration](#7.2)
- [Data Source Configuration](#7.3)
- [Runtime Configuration Updates](#7.4)

Sources: [app/routers/config.py:1-57](), [app/models/config.py:1-50]()

---

## System Architecture Overview

The configuration system operates as a layered architecture integrating database storage (`system_configs`, `llm_providers`), environment variables (`.env`), and runtime bridging (`config_bridge`).

```mermaid
graph TB
    subgraph "Configuration Tiers"
        MongoDB[(MongoDB<br/>system_configs)]
        ENV[Environment Variables<br/>.env]
        CodeDefaults[Code Defaults]
    end
    
    subgraph "Management & Bridge Layer"
        UnifiedConfigManager[UnifiedConfigManager<br/>app/core/unified_config.py]
        ConfigService[ConfigService<br/>app/services/config_service.py]
        ConfigBridge[config_bridge.py<br/>reload_bridged_config]
    end
    
    subgraph "API & UI"
        ConfigRouter[FastAPI Router<br/>app/routers/config.py]
        VueFrontend[Vue Frontend<br/>frontend/src/api/config.ts]
    end
    
    MongoDB --> UnifiedConfigManager
    ENV --> UnifiedConfigManager
    CodeDefaults --> UnifiedConfigManager
    
    UnifiedConfigManager --> ConfigService
    ConfigService --> ConfigRouter
    ConfigRouter --> VueFrontend
    
    UnifiedConfigManager --> ConfigBridge
```

Sources: [app/routers/config.py:37-46](), [app/models/config.py:144-157]()

---

## 7.1 UnifiedConfigManager

The `UnifiedConfigManager` core component coordinates configuration resolution across file-based stores, environment variables, and MongoDB collections. It enforces the priority hierarchy where MongoDB configurations override environment variables, which in turn override code defaults. It also provides caching mechanisms and synchronization logic via `config_bridge` to ensure legacy trading components consume updated runtime values [app/routers/config.py:37-46]().

For implementation details, caching strategies, and configuration bridging, see [UnifiedConfigManager](#7.1).

Sources: [app/routers/config.py:37-46](), [app/models/config.py:144-157]()

---

## 7.2 LLM Provider Configuration

The platform supports a diverse ecosystem of LLM providers and model catalogs, managing manufacturer definitions, API keys, endpoints, pricing parameters, and capability levels (`capability_level`, `suitable_roles`) [frontend/src/api/config.ts:38-71](). Providers can be configured via environment variables or managed dynamically through MongoDB collections [app/models/config.py:43-70] with automatic API key inheritance and secure sanitization.

For provider catalogs, capability levels, and API key management, see [LLM Provider Configuration](#7.2).

Sources: [frontend/src/api/config.ts:10-71](), [app/models/config.py:43-101]()

---

## 7.3 Data Source Configuration

Data source management organizes acquisition channels (such as Tushare, AKShare, BaoStock, Finnhub, and Yahoo Finance) into market categories (`market_categories`) and priority groupings (`datasource_groupings`) [frontend/src/api/config.ts:87-128](). This enables intelligent fallbacks and market-specific routing for A-shares, Hong Kong equities, US stocks, and quantitative interfaces like QMT [app/models/config.py:153-177]().

For priority storage rules, market categorization, and datasource group updates, see [Data Source Configuration](#7.3).

Sources: [frontend/src/api/config.ts:87-128](), [app/models/config.py:153-177]()

---

## 7.4 Runtime Configuration Updates

To support zero-downtime operations, the configuration system includes hot-reloading endpoints (`_reload_runtime_bridge`) that refresh environment bindings, clear internal caches, and propagate updates to running worker nodes without requiring a full application restart [app/routers/config.py:37-46]().

For hot-reloading mechanisms, reload endpoints, and cache invalidation workflows, see [Runtime Configuration Updates](#7.4).

Sources: [app/routers/config.py:37-46]()

---

# Page: UnifiedConfigManager

# UnifiedConfigManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/constants/model_capabilities.py](app/constants/model_capabilities.py)
- [app/core/unified_config.py](app/core/unified_config.py)
- [app/services/config_service.py](app/services/config_service.py)
- [app/services/model_capability_service.py](app/services/model_capability_service.py)
- [app/utils/timezone.py](app/utils/timezone.py)
- [core/assistant/__init__.py](core/assistant/__init__.py)
- [core/assistant/models.py](core/assistant/models.py)
- [core/assistant/reply_gate.py](core/assistant/reply_gate.py)
- [core/llm/providers/anthropic.py](core/llm/providers/anthropic.py)
- [core/llm/providers/google.py](core/llm/providers/google.py)
- [core/llm/providers/openai_compat.py](core/llm/providers/openai_compat.py)
- [core/skill_runtime/__init__.py](core/skill_runtime/__init__.py)
- [core/skill_runtime/factor_catalog.py](core/skill_runtime/factor_catalog.py)
- [core/skill_runtime/factor_schema.py](core/skill_runtime/factor_schema.py)
- [tests/test_timezone_fix.py](tests/test_timezone_fix.py)
- [tradingagents/config/runtime_settings.py](tradingagents/config/runtime_settings.py)
- [tradingagents/dataflows/cache/__init__.py](tradingagents/dataflows/cache/__init__.py)
- [tradingagents/llm_adapters/dashscope_openai_adapter.py](tradingagents/llm_adapters/dashscope_openai_adapter.py)
- [tradingagents/llm_adapters/google_openai_adapter.py](tradingagents/llm_adapters/google_openai_adapter.py)
- [tradingagents/llm_adapters/openai_compatible_base.py](tradingagents/llm_adapters/openai_compatible_base.py)

</details>



## Purpose and Scope

The `UnifiedConfigManager` (`app/core/unified_config.py`) is the central configuration management system that unifies configuration sources across the TradingAgents-CN platform. It implements a strict 3-tier priority hierarchy (MongoDB database collections > Environment variables > Code/JSON defaults) and provides caching, legacy format synchronization (`config_bridge`), and dynamic runtime settings adapters (`tradingagents/config/runtime_settings.py`).

This document covers the configuration retrieval, caching, priority resolution, and runtime environment integration mechanisms. For database persistence and CRUD operations, refer to `ConfigService` [app/services/config_service.py:26-42](). For runtime updates without service restart, see [Runtime Configuration Updates](#7.4).

Sources: [app/core/unified_config.py:1-74](), [tradingagents/config/runtime_settings.py:1-18]()

---

## Configuration Priority System

The configuration subsystem resolves parameters using a multi-tiered priority order where dynamic database records take precedence over static environment configurations and hardcoded defaults:

1. **Tier 1 (Highest)**: MongoDB database collections (`system_configs` and dynamic `system_settings`) [app/core/unified_config.py:34-45](), [tradingagents/config/runtime_settings.py:100-112]().
2. **Tier 2 (Middle)**: Environment variables (`.env`, `.env.docker`) and overrides like `_ENV_OVERRIDE_MAP` [app/core/unified_config.py:21-32](), [tradingagents/config/runtime_settings.py:113-116]().
3. **Tier 3 (Lowest)**: Code defaults, hardcoded fallbacks, and static JSON configuration files (`config/*.json`) [app/core/unified_config.py:53-64](), [tradingagents/config/runtime_settings.py:117-120]().

### Configuration Priority Flow Diagram

```mermaid
flowchart TB
    Req["ConfigLookupRequest"]
    UCM["UnifiedConfigManager<br/>app/core/unified_config.py"]
    Cache["InMemoryCache<br/>_cache dict<br/>TTL: file mtime"]
    Mongo[("MongoDBCollection<br/>system_configs<br/>is_active=True")]
    Env[(".env / .env.docker<br/>Environment Variables")]
    Defaults["Code Defaults<br/>ConfigPaths<br/>models.json"]

    Req --> UCM
    UCM --> Cache
    Cache -->|CacheMiss| Mongo
    Mongo -->|Available| UCM
    Mongo -->|Unavailable| Env
    Env -->|Available| UCM
    Env -->|Unavailable| Defaults
    Defaults --> UCM

    style UCM fill:none,stroke:#333,stroke-width:2px
    style Mongo fill:none,stroke:#333,stroke-width:2px
    style Cache fill:none,stroke:#333,stroke-width:2px
```

Sources: [app/core/unified_config.py:34-95](), [tradingagents/config/runtime_settings.py:100-120]()

---

## Runtime Settings and Environment Overrides

The module `tradingagents/config/runtime_settings.py` provides independent runtime configuration adapters for components in the `tradingagents/` package without introducing hard dependencies on the FastAPI backend `app/`. It implements helper functions such as `get_number()`, `get_float()`, `get_int()`, `get_bool()`, `use_app_cache_enabled()`, and `get_timezone_name()` [tradingagents/config/runtime_settings.py:100-207]().

Similarly, `app/core/unified_config.py` defines `_ENV_OVERRIDE_MAP` to apply `.env` switches (e.g., `ENABLE_BAOSTOCK`, `ENABLE_TUSHARE`) directly over cached database configurations [app/core/unified_config.py:21-50]().

### Runtime Settings Resolution Sequence

```mermaid
sequenceDiagram
    participant Caller
    participant RS as RuntimeSettings<br/>tradingagents/config/runtime_settings.py
    participant DB as SystemSettingsDB<br/>config_provider
    participant Env as Environment<br/>os.getenv()

    Caller->>RS: get_bool("TA_USE_APP_CACHE", "ta_use_app_cache", default)
    RS->>DB: _get_system_settings_sync()
    alt DB setting present
        DB-->>RS: return eff["ta_use_app_cache"]
        RS-->>Caller: Resolved DB Value
    else DB setting absent/disabled
        RS->>Env: os.getenv("TA_USE_APP_CACHE")
        alt Env variable set
            Env-->>RS: return env_val
            RS-->>Caller: Resolved ENV Value
        else Env variable empty
            RS-->>Caller: Return default
        end
    end
```

Sources: [app/core/unified_config.py:21-50](), [tradingagents/config/runtime_settings.py:100-176]()

---

## Caching Architecture

`UnifiedConfigManager` implements an in-memory caching layer backed by file modification time checks (`st_mtime`) to avoid redundant disk reads for JSON files stored under `ConfigPaths` [app/core/unified_config.py:52-115](). Additionally, class-level data source caches (`_ds_config_cache`) enforce a 5-minute TTL (`_DS_CONFIG_CACHE_TTL = 300.0`) to optimize frequent database queries [app/core/unified_config.py:66-73]().

### File Cache Validation Flow

```mermaid
flowchart TB
    Load["_load_json_file(file_path, cache_key)"]
    CheckKey{"cache_key in self._cache?"}
    GetMTime["_get_file_mtime(file_path)"]
    Compare{"current_mtime <= cached_mtime?"}
    ReadJSON["open(file_path).read() + json.load()"]
    UpdateCache["self._cache[cache_key] = data<br/>self._last_modified[cache_key] = mtime"]
    ReturnData["Return data Dict"]

    Load --> CheckKey
    CheckKey -->|Yes| GetMTime
    CheckKey -->|No| ReadJSON
    GetMTime --> Compare
    Compare -->|True| ReturnData
    Compare -->|False| ReadJSON
    ReadJSON --> UpdateCache
    UpdateCache --> ReturnData

    style Load fill:none,stroke:#333,stroke-width:2px
    style ReadJSON fill:none,stroke:#333,stroke-width:2px
```

Sources: [app/core/unified_config.py:66-115]()

---

## Legacy Synchronization and Config Bridge

To maintain backward compatibility between older file-based setups and the newer MongoDB persistence model, `UnifiedConfigManager` supports model and setting conversions [app/core/unified_config.py:130-197](). 

`ConfigService` works in coordination with these synchronization routines to ensure API keys are sanitized (cleared to empty strings when writing to static files) and legacy field names (e.g., mapping `quick_analysis_model` to `quick_think_llm`) are preserved [app/services/config_service.py:44-177]().

Sources: [app/core/unified_config.py:130-197](), [app/services/config_service.py:44-177]()

---

# Page: LLM Provider Configuration

# LLM Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/constants/model_capabilities.py](app/constants/model_capabilities.py)
- [app/core/unified_config.py](app/core/unified_config.py)
- [app/models/config.py](app/models/config.py)
- [app/routers/config.py](app/routers/config.py)
- [app/services/model_capability_service.py](app/services/model_capability_service.py)
- [core/llm/models.py](core/llm/models.py)
- [core/llm/providers/anthropic.py](core/llm/providers/anthropic.py)
- [core/llm/providers/google.py](core/llm/providers/google.py)
- [core/llm/providers/openai_compat.py](core/llm/providers/openai_compat.py)
- [core/llm/tool_normalizer.py](core/llm/tool_normalizer.py)
- [frontend/src/api/config.ts](frontend/src/api/config.ts)
- [tradingagents/llm_adapters/dashscope_openai_adapter.py](tradingagents/llm_adapters/dashscope_openai_adapter.py)
- [tradingagents/llm_adapters/google_openai_adapter.py](tradingagents/llm_adapters/google_openai_adapter.py)
- [tradingagents/llm_adapters/openai_compatible_base.py](tradingagents/llm_adapters/openai_compatible_base.py)

</details>



This document describes the LLM (Large Language Model) provider configuration system in TradingAgents-CN. This system manages multiple LLM vendors, model catalogs, API credentials, and runtime model instantiation. It supports both direct vendor APIs (OpenAI, Google, DashScope, DeepSeek, etc.) and aggregator platforms (302.AI, OpenRouter).

**Scope**: This page covers LLM provider management, model configuration, API key resolution, and capability-based model selection. For unified configuration management across all system components, see [UnifiedConfigManager](#7.1). For runtime configuration updates, see [Runtime Configuration Updates](#7.4).

---

## System Architecture

The LLM provider configuration system is built on a three-tier architecture that separates provider metadata, model catalogs, and individual model configurations:

```mermaid
graph TB
    subgraph "MongoDB Collections"
        ProvidersDB["llm_providers<br/>Provider metadata"]
        CatalogDB["model_catalog<br/>Model listings"]
        ConfigsDB["system_configs<br/>LLM configurations"]
    end
    
    subgraph "Backend Services"
        ConfigService["ConfigService<br/>app/services/config_service.py"]
        UnifiedConfig["UnifiedConfigManager<br/>app/core/unified_config.py"]
    end
    
    subgraph "Data Models"
        LLMProvider["LLMProvider<br/>name, display_name<br/>api_key, default_base_url<br/>is_aggregator"]
        ModelCatalog["ModelCatalog<br/>provider, models[]<br/>ModelInfo entries"]
        LLMConfig["LLMConfig<br/>provider, model_name<br/>max_tokens, temperature<br/>capability_level"]
    end
    
    subgraph "API Layer"
        ProviderAPI["/api/config/llm/providers<br/>CRUD operations"]
        CatalogAPI["/api/config/model-catalog<br/>Model listings"]
        ConfigAPI["/api/config/llm<br/>Model configuration"]
    end
    
    subgraph "Runtime LLM Creation"
        TradingGraph["TradingAgentsGraph<br/>tradingagents/graph/trading_graph.py"]
        CreateLLM["create_llm_by_provider()<br/>Provider-specific instantiation"]
        LLMInstances["ChatOpenAI<br/>ChatGoogleOpenAI<br/>ChatDashScopeOpenAI<br/>ChatDeepSeek"]
    end
    
    ProviderAPI --> ConfigService
    CatalogAPI --> ConfigService
    ConfigAPI --> ConfigService
    
    ConfigService --> ProvidersDB
    ConfigService --> CatalogDB
    ConfigService --> ConfigsDB
    
    ProvidersDB --> LLMProvider
    CatalogDB --> ModelCatalog
    ConfigsDB --> LLMConfig
    
    UnifiedConfig --> ConfigsDB
    
    TradingGraph --> CreateLLM
    CreateLLM --> LLMProvider
    CreateLLM --> LLMConfig
    CreateLLM --> LLMInstances
```

Sources: [app/services/config_service.py:24-849](), [app/models/config.py:14-350](), [app/routers/config.py:31-1034](), [tradingagents/graph/trading_graph.py:41-191]()

---

## LLM Provider Entity

### Provider Data Model

The `LLMProvider` model represents an LLM vendor and is stored in the `llm_providers` MongoDB collection:

```mermaid
classDiagram
    class LLMProvider {
        +ObjectId _id
        +str name
        +str display_name
        +str description
        +str website
        +str api_doc_url
        +str logo_url
        +bool is_active
        +List[str] supported_features
        +str default_base_url
        +str api_key
        +str api_secret
        +Dict extra_config
        +bool is_aggregator
        +str aggregator_type
        +str model_name_format
        +datetime created_at
        +datetime updated_at
    }
    
    class ModelProvider {
        <<enumeration>>
        OPENAI
        GOOGLE
        DASHSCOPE
        DEEPSEEK
        ANTHROPIC
        ZHIPU
        AI302
        OPENROUTER
    }
    
    LLMProvider ..> ModelProvider : uses
```

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Unique provider identifier (e.g., "openai", "google", "dashscope") [app/models/config.py:46-46]() |
| `display_name` | `str` | Human-readable name shown in UI (e.g., "OpenAI", "Google AI") [app/models/config.py:47-47]() |
| `default_base_url` | `str` | Default API endpoint URL for this provider [app/models/config.py:54-54]() |
| `api_key` | `str` | Provider-level API key (optional, can be overridden per model) [app/models/config.py:55-55]() |
| `is_aggregator` | `bool` | Whether this is an aggregator platform (302.AI, OpenRouter) [app/models/config.py:62-62]() |
| `supported_features` | `List[str]` | Features like "chat", "function_calling", "streaming", "vision" [app/models/config.py:53-53]() |

Sources: [app/models/config.py:42-67](), [app/models/config.py:14-40]()

### Provider Management Operations

The `ConfigService` class provides CRUD operations for LLM providers:

```mermaid
graph LR
    subgraph "ConfigService Methods"
        GetProviders["get_llm_providers()<br/>Returns List[LLMProvider]"]
        AddProvider["add_llm_provider()<br/>Creates new provider"]
        UpdateProvider["update_llm_provider()<br/>Modifies provider"]
        DeleteProvider["delete_llm_provider()<br/>Removes provider"]
        ToggleProvider["toggle_llm_provider()<br/>Enable/disable"]
        TestProvider["test_provider_api()<br/>Validates API key"]
    end
    
    GetProviders --> MongoDB["llm_providers"]
    AddProvider --> MongoDB
    UpdateProvider --> MongoDB
    DeleteProvider --> MongoDB
    ToggleProvider --> MongoDB
    TestProvider --> ExternalAPI["Provider API Endpoint"]
```

Key methods in `ConfigService`:

- **`get_llm_providers()`**: Retrieves all providers with API key status (truncated for security) [app/services/config_service.py:1066-1130]()
- **`add_llm_provider(provider)`**: Inserts new provider record, returns ObjectId [app/services/config_service.py:1132-1178]()
- **`update_llm_provider(provider_id, updates)`**: Updates provider fields [app/services/config_service.py:1180-1223]()
- **`toggle_llm_provider(provider_id, is_active)`**: Changes provider active state
- **`test_provider_api(provider_id)`**: Validates API key by making test request

Sources: [app/services/config_service.py:1066-1130](), [app/services/config_service.py:1132-1178](), [app/services/config_service.py:1180-1223]()

### Aggregator Provider Support

The system supports aggregator platforms that provide unified access to multiple LLM vendors:

| Field | Purpose | Example |
|-------|---------|---------|
| `is_aggregator` | Identifies aggregator platforms | `true` for 302.AI, OpenRouter [app/models/config.py:62-62]() |
| `aggregator_type` | Type of aggregation | `"openai_compatible"`, `"custom"` [app/models/config.py:63-63]() |
| `model_name_format` | Model naming pattern | `"{provider}/{model}"` for OpenRouter [app/models/config.py:64-64]() |

Sources: [app/models/config.py:58-62](), [app/models/config.py:34-39]()

---

## Model Catalog System

### Model Catalog Structure

The `ModelCatalog` entity stores comprehensive model information for each provider:

```mermaid
graph TB
    subgraph "ModelCatalog Document"
        Catalog["ModelCatalog<br/>provider: str<br/>provider_name: str"]
        Models["models: List~ModelInfo~"]
    end
    
    subgraph "ModelInfo Attributes"
        BasicInfo["name: str<br/>display_name: str<br/>description: str"]
        Technical["context_length: int<br/>max_tokens: int<br/>capabilities: List[str]"]
        Pricing["input_price_per_1k: float<br/>output_price_per_1k: float<br/>currency: str"]
        Metadata["is_deprecated: bool<br/>release_date: str<br/>original_provider: str"]
    end
    
    Catalog --> Models
    Models --> BasicInfo
    Models --> Technical
    Models --> Pricing
    Models --> Metadata
```

Sources: [app/models/config.py:69-97]()

### Model Catalog Management API

API endpoints for model catalog operations:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/config/model-catalog` | GET | Retrieve all provider catalogs [frontend/src/api/config.ts:217-292]() |
| `/api/config/model-catalog/{provider}` | GET | Get catalog for specific provider [app/routers/config.py:463-482]() |
| `/api/config/model-catalog` | POST | Save/update catalog [app/routers/config.py:463-482]() |
| `/api/config/model-catalog/init` | POST | Initialize default catalogs [app/routers/config.py:463-482]() |
| `/api/config/llm/providers/{id}/fetch-models` | POST | Fetch models from provider API [frontend/src/api/config.ts:217-292]() |

Sources: [frontend/src/api/config.ts:217-292](), [app/routers/config.py:463-482]()

---

## LLM Configuration

### Model-Specific Configuration

Each model configuration combines provider information with model-specific parameters:

```mermaid
classDiagram
    class LLMConfig {
        +str provider
        +str model_name
        +str model_display_name
        +str api_key
        +str api_base
        +int max_tokens
        +float temperature
        +int timeout
        +int retry_times
        +bool enabled
        +float input_price_per_1k
        +float output_price_per_1k
        +str currency
        +int capability_level
        +List~str~ suitable_roles
        +List~str~ features
        +List~str~ recommended_depths
        +Dict performance_metrics
    }
    
    class CapabilityLevel {
        <<enumeration>>
        1 = Basic
        2 = Standard
        3 = Advanced
        4 = Professional
        5 = Flagship
    }
    
    class SuitableRole {
        <<enumeration>>
        quick_analysis
        deep_analysis
        both
    }
    
    LLMConfig --> CapabilityLevel
    LLMConfig --> SuitableRole
```

Sources: [app/models/config.py:186-235](), [frontend/src/api/config.ts:34-65]()

### Model Capability Levels

The capability level system categorizes models for intelligent selection:

```mermaid
graph TB
    Level5["Level 5: Flagship<br/>GPT-4o, Claude Opus<br/>Gemini 2.0 Pro<br/>Most advanced reasoning"]
    Level4["Level 4: Professional<br/>GPT-4 Turbo, Claude Sonnet<br/>Qwen-Max<br/>Strong reasoning + tools"]
    Level3["Level 3: Advanced<br/>GPT-3.5 Turbo<br/>Gemini Pro<br/>General purpose"]
    Level2["Level 2: Standard<br/>Qwen-Plus<br/>Balanced quality"]
    Level1["Level 1: Basic<br/>Qwen-Turbo<br/>Fast, economic"]
    
    Level5 -.->|"Suitable for"| DeepAnalysis["Deep Analysis<br/>深度/全面"]
    Level4 -.->|"Suitable for"| DeepAnalysis
    Level3 -.->|"Suitable for"| Both["Both Roles<br/>标准"]
    Level2 -.->|"Suitable for"| QuickAnalysis["Quick Analysis<br/>快速/基础"]
    Level1 -.->|"Suitable for"| QuickAnalysis
```

Sources: [app/constants/model_capabilities.py:17-50]()

---

## API Key Resolution Hierarchy

### Priority Order

The system resolves API keys using a three-tier priority system:

```mermaid
graph TD
    Request["Analysis Request<br/>Requires LLM Access"]
    
    Check1{"1. Model Config<br/>api_key present?"}
    Check2{"2. Provider Config<br/>api_key present?"}
    Check3{"3. Environment Variable<br/>e.g. OPENAI_API_KEY"}
    
    UseModelKey["Use Model API Key<br/>Highest Priority"]
    UseProviderKey["Use Provider API Key<br/>Middle Priority"]
    UseEnvKey["Use Environment Key<br/>Lowest Priority"]
    Error["Raise ValueError<br/>No valid API key found"]
    
    Request --> Check1
    Check1 -->|"Yes & Valid"| UseModelKey
    Check1 -->|"No"| Check2
    Check2 -->|"Yes & Valid"| UseProviderKey
    Check2 -->|"No"| Check3
    Check3 -->|"Yes & Valid"| UseEnvKey
    Check3 -->|"No"| Error
    
    UseModelKey --> CreateLLM["Create LLM Instance"]
    UseProviderKey --> CreateLLM
    UseEnvKey --> CreateLLM
```

Sources: [tradingagents/llm_adapters/openai_compatible_base.py:75-119](), [core/llm/providers/openai_compat.py:54-80]()

### Security Considerations

The system implements several security measures for API key handling:

| Measure | Implementation | Location |
|---------|---------------|----------|
| **Response Sanitization** | Keys truncated to safe formats or excluded | [app/routers/config.py:99-139]() |
| **No Plaintext Storage** | REST API ignores unneeded plaintext keys | [app/routers/config.py:283-312]() |
| **Validation** | `is_valid_api_key()` filters placeholders like `your_key_here` | [tradingagents/llm_adapters/openai_compatible_base.py:79-90]() |

Sources: [app/routers/config.py:80-161](), [tradingagents/llm_adapters/openai_compatible_base.py:79-90]()

---

## Provider-Specific Handling

### LLM Instance Creation

Provider instantiation is handled via specialized subclasses and compatibility wrappers:

```mermaid
graph TB
    CreateFunc["create_llm_by_provider()<br/>provider, model, backend_url<br/>temperature, max_tokens, timeout, api_key"]
    
    CheckProvider{"Provider Type?"}
    
    Google["ChatGoogleOpenAI<br/>(tradingagents/llm_adapters/google_openai_adapter.py)<br/>Uses google_api_key param"]
    DashScope["ChatDashScopeOpenAI<br/>(tradingagents/llm_adapters/dashscope_openai_adapter.py)<br/>Uses compatible-mode/v1 endpoint"]
    DeepSeek["ChatDeepSeek<br/>Custom adapter<br/>api.deepseek.com"]
    OpenAI["ChatOpenAI / OpenAICompatAdapter<br/>(core/llm/providers/openai_compat.py)<br/>Standard OpenAI client"]
    Anthropic["AnthropicAdapter<br/>(core/llm/providers/anthropic.py)<br/>api.anthropic.com"]
    
    CreateFunc --> CheckProvider
    
    CheckProvider -->|"google"| Google
    CheckProvider -->|"dashscope"| DashScope
    CheckProvider -->|"deepseek"| DeepSeek
    CheckProvider -->|"openai, siliconflow, openrouter, ollama"| OpenAI
    CheckProvider -->|"anthropic"| Anthropic
```

Sources: [tradingagents/llm_adapters/google_openai_adapter.py:21-147](), [tradingagents/llm_adapters/dashscope_openai_adapter.py:23-166](), [core/llm/providers/openai_compat.py:33-96](), [core/llm/providers/anthropic.py:21-42]()

---

## Summary

The LLM provider configuration system provides:

1. **Database-Driven Management**: All provider and model metadata stored in MongoDB for runtime updates [app/services/config_service.py:24-849]()
2. **Hierarchical API Key Resolution**: Model > Provider > Environment variable priority [tradingagents/llm_adapters/openai_compatible_base.py:75-119]()
3. **Capability-Based Selection**: 5-level system for intelligent model selection [app/constants/model_capabilities.py:17-24]()
4. **Multi-Provider Support**: Native support for major vendors plus aggregators [app/models/config.py:14-41]()
5. **Security by Design**: API keys protected against logging exposure and checked via `is_valid_api_key()` [tradingagents/llm_adapters/openai_compatible_base.py:79-90]()

Sources: [app/services/config_service.py:1-1655](), [app/models/config.py:1-421](), [app/routers/config.py:1-1034]()

---

# Page: Data Source Configuration

# Data Source Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/data_source_priority.py](app/core/data_source_priority.py)
- [app/services/foreign_stock_service.py](app/services/foreign_stock_service.py)
- [app/services/stock_data_service.py](app/services/stock_data_service.py)
- [app/services/unified_stock_service.py](app/services/unified_stock_service.py)
- [tests/quick_test.py](tests/quick_test.py)
- [tests/simple_env_test.py](tests/simple_env_test.py)
- [tests/test_data_sources_comprehensive.py](tests/test_data_sources_comprehensive.py)
- [tests/test_data_sources_simple.py](tests/test_data_sources_simple.py)
- [tests/test_env_config.py](tests/test_env_config.py)
- [tests/test_final_config.py](tests/test_final_config.py)
- [tests/test_mongodb_utils.py](tests/test_mongodb_utils.py)
- [tests/test_smart_system.py](tests/test_smart_system.py)
- [tests/test_stock_data_service.py](tests/test_stock_data_service.py)
- [tests/verify_config.py](tests/verify_config.py)
- [tradingagents/config/database_config.py](tradingagents/config/database_config.py)
- [tradingagents/config/mongodb_utils.py](tradingagents/config/mongodb_utils.py)
- [tradingagents/dataflows/cache/mongodb_cache_adapter.py](tradingagents/dataflows/cache/mongodb_cache_adapter.py)
- [tradingagents/dataflows/stock_data_service.py](tradingagents/dataflows/stock_data_service.py)

</details>



This document describes the data source configuration system, which manages priority-based routing, market categorization, and runtime configuration of external data providers (Tushare, AKShare, BaoStock, Yahoo Finance, Finnhub, etc.).

For LLM provider configuration, see [LLM Provider Configuration](#7.2). For runtime configuration updates, see [Runtime Configuration Updates](#7.4). For unified configuration architecture, see [UnifiedConfigManager](#7.1).

---

## 1. Overview and Purpose

The data source configuration subsystem is responsible for determining which data providers to query, in what order, and under what conditions. It handles multi-market routing (A-shares, HK stocks, US stocks, and ETFs), database-backed priority resolution via `app/core/data_source_priority.py` and `app/services/unified_stock_service.py`, request deduplication in `app/services/foreign_stock_service.py`, and runtime configuration merging.

Sources: [app/core/data_source_priority.py:1-15](), [app/services/unified_stock_service.py:1-16](), [app/services/foreign_stock_service.py:1-6]()

---

## 2. Configuration Architecture Overview

The data source configuration system implements a **3-tier priority hierarchy** for resolving configuration values and provider orders:

Title: "Data Source Configuration Architecture and Resolution Flow"
```mermaid
graph TB
    subgraph "Priority Tier 1: MongoDB (Highest)"
        MongoDB[("MongoDB<br/>system_configs<br/>datasource_groupings<br/>market_categories")]
    end
    
    subgraph "Priority Tier 2: Environment Variables"
        ENV["Environment Variables<br/>.env / .env.docker<br/>TUSHARE_TOKEN<br/>DEFAULT_CHINA_DATA_SOURCE"]
    end
    
    subgraph "Priority Tier 3: Code Defaults (Lowest)"
        CodeDefaults["DEFAULT_ENABLED_SOURCES<br/>Hardcoded fallbacks"]
    end
    
    subgraph "Runtime Resolution [Code Entity Space]"
        DSM["DataSourceManager<br/>_get_data_source_priority_order()"]
        PriorityMod["app/core/data_source_priority.py<br/>get_enabled_data_sources_async()<br/>_merge_grouped_enabled_sources()"]
        UnifiedStock["UnifiedStockService<br/>_get_source_priority()"]
    end
    
    MongoDB -->|"First check"| PriorityMod
    ENV -->|"Fallback if DB empty"| DSM
    CodeDefaults -->|"Final fallback"| PriorityMod
    
    PriorityMod -->|"Returns priority list"| UnifiedStock
    UnifiedStock -->|"Query collection map"| Tools["Unified Tools<br/>get_china_stock_data_unified()"]
    
    style MongoDB fill:#f9f,stroke:#333,stroke-width:2px
    style ENV fill:#ff9,stroke:#333,stroke-width:2px
    style CodeDefaults fill:#9ff,stroke:#333,stroke-width:2px
```

**Configuration Resolution Logic:**
1. **MongoDB (Highest Priority)**: Runtime-editable configurations stored in `system_configs.data_source_configs` and `datasource_groupings`.
2. **Environment Variables (Middle Priority)**: Infrastructure-level settings from `.env` files (e.g., `TUSHARE_TOKEN`, `MONGODB_ENABLED`).
3. **Code Defaults (Lowest Priority)**: Fallback constants such as `DEFAULT_ENABLED_SOURCES = ['local', 'tushare', 'akshare', 'baostock']` defined in `app/core/data_source_priority.py`.

Sources: [app/core/data_source_priority.py:1-161](), [app/services/unified_stock_service.py:109-153](), [tradingagents/dataflows/data_source_manager.py:91-171]()

---

## 3. Market Categories and Grouping System

The system organizes data sources by market categories (`a_shares`, `hk_stocks`, `us_stocks`), ensuring that specific providers are queried for their respective markets.

Title: "Market Category and DataSourceGrouping Entity Relationship"
```mermaid
classDiagram
    class UnifiedStockService {
        +AsyncIOMotorDatabase db
        +Dict collection_map
        +get_stock_info(market, code, source)
        +_get_source_priority(market)
        +search_stocks(market, query, limit)
    }
    
    class DataSourcePriority {
        +_normalize_source_name(value)
        +_build_global_source_index(data_source_configs)
        +_merge_grouped_enabled_sources(data_source_configs, groupings)
        +get_enabled_data_sources_async(market_category)
        +get_available_data_sources_async(market_category)
    }
    
    class MongoDBCacheAdapter {
        +use_app_cache
        +get_stock_basic_info(symbol)
        +_get_data_source_priority(symbol)
        +get_historical_data(symbol, start_date, end_date, period)
    }
    
    UnifiedStockService --> DataSourcePriority : "Queries priority"
    MongoDBCacheAdapter --> DataSourcePriority : "Reads config collection"
```

**Default Market Category Mappings (`UnifiedStockService`):**
- **CN** (`a_shares`): Maps to collections `stock_basic_info`, `market_quotes`, `stock_daily_quotes`, etc. Priority order defaults to `['tushare', 'akshare', 'baostock']` [app/services/unified_stock_service.py:33-38, 145-148]().
- **HK** (`hk_stocks`): Maps to `stock_basic_info_hk`, `market_quotes_hk`, etc. Priority order defaults to `['yfinance_hk', 'akshare_hk']` [app/services/unified_stock_service.py:40-45, 145-148]().
- **US** (`us_stocks`): Maps to `stock_basic_info_us`, `market_quotes_us`, etc. Priority order defaults to `['yfinance_us']` [app/services/unified_stock_service.py:47-52, 145-148]().
- **ETF** (`ETF`): Maps to `etf_basic_info` with default source `['akshare']` [app/services/unified_stock_service.py:54-60, 119-120]().

Sources: [app/services/unified_stock_service.py:25-153](), [app/core/data_source_priority.py:43-97]()

---

## 4. Priority-Based Data Source Selection and Merging

The merging of global data source configurations and market-specific groupings is handled deterministically via `_merge_grouped_enabled_sources()` in `app/core/data_source_priority.py`.

**Merging Rules:**
1. Global `enabled=False` data sources are never returned [app/core/data_source_priority.py:43-54]().
2. Current `market_category` groupings where `enabled=False` disable the source strictly for that category [app/core/data_source_priority.py:48-50]().
3. Grouped entries are sorted by their `priority` field descending [app/core/data_source_priority.py:60-64]().
4. Ungrouped sources append according to global priority to prevent data loss [app/core/data_source_priority.py:51-52, 91-95]().

Sources: [app/core/data_source_priority.py:43-97](), [tradingagents/dataflows/cache/mongodb_cache_adapter.py:81-158]()

---

## 5. Caching and Request Deduplication

To optimize performance and prevent rate-limiting when querying multiple data providers, the system implements adaptive caching (`MongoDBCacheAdapter`) and request locking (`ForeignStockService`).

- **MongoDBCacheAdapter**: Inspects data freshness (`trade_date`) across providers to select the most recently updated source, avoiding stale data override from higher-priority sources [tradingagents/dataflows/cache/mongodb_cache_adapter.py:160-181]().
- **ForeignStockService Request Deduplication**: Uses `asyncio.Lock` per `(market, code, data_type)` tuple to prevent concurrent redundant API calls [app/services/foreign_stock_service.py:53-57, 169-201]().

Sources: [app/services/foreign_stock_service.py:26-60](), [tradingagents/dataflows/cache/mongodb_cache_adapter.py:1-188]()

---

## 6. Configuration Storage and Runtime Updates

Data source configurations reside in MongoDB (`system_configs`, `datasource_groupings`, and `market_categories`). 

- **UnifiedConfigManager** and config bridges load these settings at runtime [app/core/data_source_priority.py:141-144]().
- Hot-reloading updates environment variables or clears internal caches so subsequent data fetch operations instantly reflect modified priorities without restarting the FastAPI service.

Sources: [app/core/data_source_priority.py:133-161](), [tradingagents/dataflows/cache/mongodb_cache_adapter.py:104-152]()

---

## 7. Summary

The data source configuration architecture provides:
1. **Database-Driven Priority**: Managed via `datasource_groupings` and merged via `app/core/data_source_priority.py`.
2. **Multi-Market Routing**: Seamless distinction between A-shares (`CN`), Hong Kong (`HK`), US (`US`), and ETFs.
3. **Robust Fallback & Caching**: Adaptive freshness checks in `MongoDBCacheAdapter` and concurrency locks in `ForeignStockService`.

Sources: [app/core/data_source_priority.py:1-161](), [app/services/unified_stock_service.py:25-153](), [app/services/foreign_stock_service.py:26-60]()

---

# Page: Runtime Configuration Updates

# Runtime Configuration Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/services/config_service.py](app/services/config_service.py)
- [tests/test_final_unified_architecture.py](tests/test_final_unified_architecture.py)
- [tests/test_optimized_prompts.py](tests/test_optimized_prompts.py)
- [tests/test_unified_architecture.py](tests/test_unified_architecture.py)
- [tests/test_unified_config.py](tests/test_unified_config.py)

</details>



This page documents the **hot-reload** mechanism that allows configuration changes to take effect without restarting the FastAPI backend or TradingAgents analysis engine. This capability enables dynamic updates to LLM providers, data source priorities, system settings, and other operational parameters through the Web UI.

**Scope**: This page covers runtime configuration updates via reload endpoints and configuration synchronization mechanisms. For the overall configuration architecture, see [UnifiedConfigManager](#7.1). For specific configuration types, see [LLM Provider Configuration](#7.2) and [Data Source Configuration](#7.3).

---

## Configuration Hot-Reload Architecture

The system implements a bridge pattern that synchronizes MongoDB configuration changes to environment variables and Python runtime state without requiring process restarts. This enables operational flexibility while maintaining the single-source-of-truth hierarchy.

### Configuration Update Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as "Vue Frontend<br/>ConfigManagement.vue"
    participant API as "FastAPI Endpoint<br/>/api/config/reload"
    participant Bridge as "ConfigBridge<br/>config_bridge.py"
    participant Provider as "ConfigProvider<br/>config_provider.py"
    participant DB as "MongoDB<br/>system_configs"
    participant Env as "os.environ"
    participant TA as "TradingAgents Core<br/>tradingagents/"

    User->>UI: Click "Reload Config" Button
    UI->>API: POST /api/config/reload
    
    API->>Bridge: reload_bridged_config()
    Bridge->>DB: Fetch Latest SystemConfig
    DB-->>Bridge: Return Config
    
    Bridge->>Bridge: Clear Internal Cache
    Bridge->>Provider: Clear Effective Settings Cache
    
    Bridge->>Env: Update Environment Variables
    Bridge->>TA: Sync to tradingagents/ config files
    
    API->>API: Log Operation
    API-->>UI: Return Success
    
    UI->>User: Show Success Message
```

**Sources:** `app/services/config_service.py:26-42`

---

## The Configuration Bridge Mechanism

The configuration bridge module acts as a synchronization layer between MongoDB configuration and the Python runtime environment. It updates `os.environ` dynamically so that both the FastAPI backend and the core library read consistent configuration.

### Bridge Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        MongoDB["MongoDB system_configs"]
        EnvFile[".env File"]
    end
    
    subgraph "ConfigBridge Layer"
        BridgeFunc["bridge_config_to_env()"]
        ReloadFunc["reload_bridged_config()"]
        Cache["Internal Cache"]
    end
    
    subgraph "Runtime Environment"
        OsEnviron["os.environ"]
        UnifiedConfig["UnifiedConfigManager"]
        ConfigProvider["ConfigProvider"]
    end
    
    subgraph "Configuration Consumers"
        FastAPI["FastAPI Backend"]
        ConfigService["ConfigService"]
    end
    
    MongoDB-->BridgeFunc
    EnvFile-->OsEnviron
    
    BridgeFunc-->Cache
    BridgeFunc-->OsEnviron
    BridgeFunc-->UnifiedConfig
    
    ReloadFunc-->MongoDB
    ReloadFunc-->Cache
    ReloadFunc-->OsEnviron
    
    OsEnviron-->ConfigProvider
    UnifiedConfig-->ConfigProvider
    
    ConfigProvider-->FastAPI
    ConfigProvider-->ConfigService
```

### Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `_get_db()` | `[app/services/config_service.py:33-42]()` | Retrieves MongoDB database handle for configuration persistence |
| `_select_llm_config()` | `[app/services/config_service.py:87-123]()` | Selects matching LLM configuration based on config ID or model name |
| `_normalize_default_model_settings()` | `[app/services/config_service.py:124-177]()` | Normalizes default model settings against active LLM configs |

**Sources:** `[app/services/config_service.py:26-177]()`

---

## Version Tracking and Change Detection

The system uses version counters on configuration entities to detect changes and determine when reloading is required.

### Version Management

```mermaid
graph LR
    A["User Edits Config"] --> B["ConfigService Save"]
    B --> C["Increment Version"]
    C --> D["Write to MongoDB"]
    D --> E["Reload Trigger"]
    E --> F["Bridge Detects Change"]
    F --> G["Update Runtime State"]
```

**Sources:** `[app/services/config_service.py:26-55]()`

---

## Reload vs Restart Requirements

| Configuration Type | Hot-Reload Support | Restart Required | Notes |
|-------------------|-------------------|------------------|-------|
| **LLM Provider API Keys** | ✅ Yes | No | Updated via `os.environ` |
| **LLM Model Parameters** | ✅ Yes | No | Take effect on next request |
| **Data Source Priorities**| ✅ Yes | No | Re-read on each request |
| **MongoDB Connection** | ❌ No | **Yes** | Connection pool established at startup |
| **Redis Connection** | ❌ No | **Yes** | Connection pool established at startup |

**Sources:** `[app/services/config_service.py:26-42]()`

---

## Configuration Provider and Caching

The configuration service manages effective configuration retrieval with caching to balance performance and freshness, supporting fallback layers from database to environment variables and code defaults.

### Cache Invalidation Strategies

1. **Time-based**: Cache expires after configured TTL intervals.
2. **Version-based**: Cache cleared when version numbers increment.
3. **Explicit**: Manual reload endpoints clear in-memory caches.

**Sources:** `[app/services/config_service.py:26-42]()`

---

## Troubleshooting Configuration Reload

| Issue | Symptom | Solution |
|-------|---------|----------|
| Analysis uses old config | New API key not working | Wait for active tasks to complete or start a new task |
| Reload returns error | Database write failure | Check MongoDB connection and logs |
| Environment variable unupdated | Old value in `os.environ` | Verify configuration persistence in MongoDB |

**Sources:** `[app/services/config_service.py:26-42]()`

---

## Related Pages

- [UnifiedConfigManager](#7.1)
- [LLM Provider Configuration](#7.2)
- [Data Source Configuration](#7.3)

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/constants/model_capabilities.py](app/constants/model_capabilities.py)
- [app/core/unified_config.py](app/core/unified_config.py)
- [app/services/model_capability_service.py](app/services/model_capability_service.py)
- [core/llm/providers/anthropic.py](core/llm/providers/anthropic.py)
- [core/llm/providers/google.py](core/llm/providers/google.py)
- [core/llm/providers/openai_compat.py](core/llm/providers/openai_compat.py)
- [tradingagents/llm_adapters/dashscope_openai_adapter.py](tradingagents/llm_adapters/dashscope_openai_adapter.py)
- [tradingagents/llm_adapters/google_openai_adapter.py](tradingagents/llm_adapters/google_openai_adapter.py)
- [tradingagents/llm_adapters/openai_compatible_base.py](tradingagents/llm_adapters/openai_compatible_base.py)

</details>



This page provides an overview of the Large Language Model (LLM) integration architecture in TradingAgents-CN. The system provides a unified abstraction layer, multi-provider adapters, capability-based model selection, secure API key management, tool-call normalization, and token/cost tracking. All LLM operations span across `core/llm/` and `tradingagents/llm_adapters/`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace ["Natural Language Space"]"
        UserReq["User Analysis Request"]
        AgentTask["Multi-Agent Workflow"]
    end

    subgraph "CodeEntitySpace ["Code Entity Space"]"
        ModelCapSvc["ModelCapabilityService<br/>app/services/model_capability_service.py"]
        UnifiedConfig["UnifiedConfigManager<br/>app/core/unified_config.py"]
        OpenAICompat["OpenAICompatAdapter<br/>core/llm/providers/openai_compat.py"]
        DashScopeAdapter["ChatDashScopeOpenAI<br/>tradingagents/llm_adapters/dashscope_openai_adapter.py"]
        GoogleAdapter["ChatGoogleOpenAI<br/>tradingagents/llm_adapters/google_openai_adapter.py"]
    end

    UserReq --> UnifiedConfig
    AgentTask --> ModelCapSvc
    ModelCapSvc --> OpenAICompat
    UnifiedConfig --> OpenAICompat
    OpenAICompat --> DashScopeAdapter
    OpenAICompat --> GoogleAdapter

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [app/services/model_capability_service.py:1-432](), [core/llm/providers/openai_compat.py:1-327](), [tradingagents/llm_adapters/dashscope_openai_adapter.py:1-403]()

---

## 8.1 Supported Providers

The platform integrates multiple commercial and open-source LLM providers through dedicated adapter classes. Standardized OpenAI-compatible providers share a common base implementation in `tradingagents/llm_adapters/openai_compatible_base.py` and `core/llm/providers/openai_compat.py`. Specialized providers like Google Gemini and Anthropic Claude implement custom message and tool-call translations in `core/llm/providers/google.py` and `core/llm/providers/anthropic.py`.

For details, see [Supported Providers](#8.1).

```mermaid
graph TD
    subgraph "ProviderAbstractions ["Provider Abstractions"]"
        Base["BaseAdapter<br/>core/llm/providers/base.py"]
        OpenAICompatBase["OpenAICompatibleBase<br/>tradingagents/llm_adapters/openai_compatible_base.py"]
    end

    subgraph "ProviderImplementations ["Provider Implementations"]"
        OpenAIAdapter["OpenAICompatAdapter<br/>core/llm/providers/openai_compat.py"]
        DashScope["ChatDashScopeOpenAI<br/>tradingagents/llm_adapters/dashscope_openai_adapter.py"]
        Google["ChatGoogleOpenAI<br/>tradingagents/llm_adapters/google_openai_adapter.py"]
        Anthropic["AnthropicAdapter<br/>core/llm/providers/anthropic.py"]
    end

    Base --> OpenAIAdapter
    Base --> Google
    Base --> Anthropic
    OpenAICompatBase --> DashScope

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [core/llm/providers/base.py:1-143](), [tradingagents/llm_adapters/openai_compatible_base.py:1-193](), [core/llm/providers/openai_compat.py:1-45](), [core/llm/providers/google.py:30-45](), [core/llm/providers/anthropic.py:21-25]()

---

## 8.2 Model Selection Strategy

Model selection is managed via `ModelCapabilityService` and metadata defined in `app/constants/model_capabilities.py`. Models are categorized by capability levels (1 to 5), suitable roles (`quick_analysis` vs `deep_analysis`), and supported features such as `tool_calling` or `reasoning`. Analysis tasks automatically match required depths (`快速`, `基础`, `标准`, `深度`, `全面`) with the appropriate model tier.

For details, see [Model Selection Strategy](#8.2).

Sources: [app/services/model_capability_service.py:1-112](), [app/constants/model_capabilities.py:1-90]()

---

## 8.3 API Key Management and Testing

API keys are resolved using a strict priority sequence: database-stored configuration overrides environment variables, which in turn override local defaults. The system validates keys using helper utilities and exposes endpoints in `app/routers/config.py` to test provider connectivity and retrieve available model catalogs.

For details, see [API Key Management and Testing](#8.3).

Sources: [app/core/unified_config.py:1-197](), [app/services/config_service.py:878-1008]()

---

## 8.4 Tool Calling and Provider Quirks

Different LLM providers handle function calling and argument serialization differently. The codebase implements normalization logic (`_normalize_tool_call_arguments` in `ChatDashScopeOpenAI`, `GoogleToolCallHandler`, and custom payload adapters) to prevent tool-call loops, repair malformed JSON arguments, and handle model-specific pre-fetch workarounds.

For details, see [Tool Calling and Provider Quirks](#8.4).

Sources: [tradingagents/llm_adapters/dashscope_openai_adapter.py:30-87](), [tradingagents/llm_adapters/google_openai_adapter.py:21-160]()

---

## 8.5 Token Usage and Cost Tracking

Token consumption and financial costs are tracked globally through `TokenTracker` instances integrated into model generation loops. Usage statistics are recorded per request, combined with pricing configurations (`input_price_per_1k` and `output_price_per_1k`), and exposed via usage statistics services and API endpoints.

For details, see [Token Usage and Cost Tracking](#8.5).

Sources: [tradingagents/llm_adapters/openai_compatible_base.py:184-193](), [app/core/unified_config.py:60-65]()

---

# Page: Supported Providers

# Supported Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/constants/model_capabilities.py](app/constants/model_capabilities.py)
- [app/core/unified_config.py](app/core/unified_config.py)
- [app/services/model_capability_service.py](app/services/model_capability_service.py)
- [core/llm/providers/anthropic.py](core/llm/providers/anthropic.py)
- [core/llm/providers/google.py](core/llm/providers/google.py)
- [core/llm/providers/openai_compat.py](core/llm/providers/openai_compat.py)
- [tests/test_correct_apis.py](tests/test_correct_apis.py)
- [tests/test_dashscope_openai_fix.py](tests/test_dashscope_openai_fix.py)
- [tests/test_dashscope_simple_fix.py](tests/test_dashscope_simple_fix.py)
- [tests/test_hk_data_source_fix.py](tests/test_hk_data_source_fix.py)
- [tests/test_llm_technical_analysis_debug.py](tests/test_llm_technical_analysis_debug.py)
- [tradingagents/llm_adapters/dashscope_openai_adapter.py](tradingagents/llm_adapters/dashscope_openai_adapter.py)
- [tradingagents/llm_adapters/google_openai_adapter.py](tradingagents/llm_adapters/google_openai_adapter.py)
- [tradingagents/llm_adapters/openai_compatible_base.py](tradingagents/llm_adapters/openai_compatible_base.py)

</details>



This page details the LLM abstraction and provider integration layer in TradingAgents-CN, covering adapters located under `core/llm/providers/` and legacy/compatibility adapters under `tradingagents/llm_adapters/`. The system provides unified interfaces for synchronous/asynchronous chat, tool-calling (function-calling), token tracking, and streaming across major commercial and open-source model providers including DashScope (Tongyi Qianwen), OpenAI-compatible gateways, Google Gemini, DeepSeek, Anthropic Claude, and OpenRouter.

Sources: [core/llm/providers/openai_compat.py:1-45](), [core/llm/providers/google.py:1-34](), [core/llm/providers/anthropic.py:1-25](), [tradingagents/llm_adapters/openai_compatible_base.py:1-45]()

## Provider Abstraction Architecture

The LLM integration uses a multi-tier structure bridging core engine workflows to concrete vendor APIs. The base adapter contract is defined in `core/llm/providers/base.py`, while OpenAI-compatible endpoints leverage a robust shared base class (`OpenAICompatibleBase`) handling environment resolution, token tracking, and message translation.

```mermaid
graph TB
    subgraph "Code Entity Space"
        BaseAdapter["BaseAdapter<br/>core/llm/providers/base.py"]
        OpenAICompat["OpenAICompatAdapter<br/>core/llm/providers/openai_compat.py"]
        GoogleAdapter["GoogleAdapter<br/>core/llm/providers/google.py"]
        AnthropicAdapter["AnthropicAdapter<br/>core/llm/providers/anthropic.py"]
        ChatOpenAICompat["OpenAICompatibleBase<br/>tradingagents/llm_adapters/openai_compatible_base.py"]
        ChatGoogleOpenAI["ChatGoogleOpenAI<br/>tradingagents/llm_adapters/google_openai_adapter.py"]
    end

    subgraph "Natural Language Space"
        AI_Gateway["Multi-Vendor LLM Gateway"]
        OpenAI_API["OpenAI & Compatible Endpoints"]
        Google_Gemini["Google Generative AI"]
        Anthropic_Claude["Anthropic Claude API"]
    end

    AI_Gateway --> BaseAdapter
    OpenAICompat --> OpenAI_API
    GoogleAdapter --> Google_Gemini
    AnthropicAdapter --> Anthropic_Claude
    ChatOpenAICompat --> OpenAICompat
    ChatGoogleOpenAI --> GoogleAdapter
```

Sources: [core/llm/providers/openai_compat.py:33-46](), [core/llm/providers/google.py:30-34](), [core/llm/providers/anthropic.py:21-25](), [tradingagents/llm_adapters/openai_compatible_base.py:34-45]()

## Concrete Provider Adapters

### OpenAI-Compatible Providers (DashScope, DeepSeek, OpenAI, OpenRouter)
The `OpenAICompatAdapter` (`core/llm/providers/openai_compat.py`) handles any provider following the OpenAI chat completion schema. It implements automatic client initialization, message format conversion (`_convert_messages`), tool serialization (`convert_tools_to_provider_format`), and dual-client support (`OpenAI` and `AsyncOpenAI`).

Similarly, `OpenAICompatibleBase` (`tradingagents/llm_adapters/openai_compatible_base.py`) extends LangChain's `ChatOpenAI` to inject token tracking (`_track_token_usage`), robust API key validation, and custom base URL routing for Alibaba DashScope, DeepSeek, and other aggregators.

```mermaid
graph TD
    subgraph "Execution Flow"
        Init[API Call Request] --> CheckKey["Initialize Client & Validate API Key"]
         CheckKey --> BuildReq["_build_request_kwargs()"]
         BuildReq --> ConvMsg["_convert_messages()"]
         ConvMsg --> Execute["chat() / achat() / astream()"]
         Execute --> Track["Token Tracking & Response Parsing"]
    end
    
    subgraph "Code Entities"
        CheckKey -.-> OpenAICompat_init["OpenAICompatAdapter.initialize()<br/>core/llm/providers/openai_compat.py"]
        BuildReq -.-> OpenAICompat_build["OpenAICompatAdapter._build_request_kwargs()<br/>core/llm/providers/openai_compat.py"]
        ConvMsg -.-> OpenAICompat_conv["OpenAICompatAdapter._convert_messages()<br/>core/llm/providers/openai_compat.py"]
        Execute -.-> OpenAICompat_chat["OpenAICompatAdapter.chat()<br/>core/llm/providers/openai_compat.py"]
    end
```

Sources: [core/llm/providers/openai_compat.py:52-182](), [tradingagents/llm_adapters/openai_compatible_base.py:40-146]()

### Google Generative AI Adapter
The `GoogleAdapter` (`core/llm/providers/google.py`) and `ChatGoogleOpenAI` (`tradingagents/llm_adapters/google_openai_adapter.py`) integrate Google's Gemini models. They manage content structure translation between standard role-based messages and Google's `parts`, `function_call`, and `function_response` schemas, handling custom endpoints via `client_options.api_endpoint`.

Sources: [core/llm/providers/google.py:30-104](), [tradingagents/llm_adapters/google_openai_adapter.py:21-137]()

### Anthropic Claude Adapter
The `AnthropicAdapter` (`core/llm/providers/anthropic.py`) interfaces with Anthropic's Messages API. It separates `system` instructions from message arrays, translates LangChain/core tool definitions into `input_schema` dicts, and parses `tool_use` blocks into unified `ToolCall` structures.

Sources: [core/llm/providers/anthropic.py:21-108]()

## Tool Calling and Provider Quirks

Different LLM providers handle tool schemas and response structures differently. The adapters implement normalization to prevent tool-call loops and format mismatches:

- **Reasoning Content Preservation**: `OpenAICompatAdapter._convert_messages` retains `reasoning_content` for thinking models (like Qwen-thinking or DeepSeek reasoning) during multi-turn tool calling rounds [core/llm/providers/openai_compat.py:103-107]().
- **Client Retries & Timeouts**: `OpenAICompatAdapter` explicitly sets `max_retries=0` on the underlying OpenAI client, delegating retry logic to the application-level wrapper to prevent redundant exponential backoffs and unpredictable timeout compounding [core/llm/providers/openai_compat.py:82-89]().
- **Google Endpoint Translation**: `ChatGoogleOpenAI` parses custom `base_url` strings, automatically trimming `/v1beta` or `/v1` suffixes when official Google domains are detected, ensuring compatibility with proxy and transit gateways [tradingagents/llm_adapters/google_openai_adapter.py:100-134]().

Sources: [core/llm/providers/openai_compat.py:82-129](), [tradingagents/llm_adapters/openai_compatible_base.py:170-193](), [tradingagents/llm_adapters/google_openai_adapter.py:100-134]()

## Model Capability & Selection Mapping

The `ModelCapabilityService` (`app/services/model_capability_service.py`) evaluates and maps model names (including aggregator formats like `openai/gpt-4` or `anthropic/claude-3-sonnet`) to capability tiers, suitable roles (`ModelRole`), and supported features (`ModelFeature`).

```mermaid
graph TD
    Query["Model Name Query<br/>'openai/gpt-4' or 'qwen-plus'"] --> Resolve["ModelCapabilityService._parse_aggregator_model_name()"]
    Resolve --> Lookup["Check DEFAULT_MODEL_CAPABILITIES or MongoDB llm_configs"]
    Lookup --> ReturnLevel["Return Capability Level (1-5) & Feature List"]
    
    subgraph "Code Entities"
        Resolve -.-> ServiceParse["ModelCapabilityService._parse_aggregator_model_name()<br/>app/services/model_capability_service.py"]
        Lookup -.-> ServiceGet["ModelCapabilityService.get_model_config()<br/>app/services/model_capability_service.py"]
    end
```

Sources: [app/services/model_capability_service.py:22-122]()

---

# Page: Model Selection Strategy

# Model Selection Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/config.py](app/models/config.py)
- [app/routers/config.py](app/routers/config.py)
- [core/llm/models.py](core/llm/models.py)
- [core/llm/tool_normalizer.py](core/llm/tool_normalizer.py)
- [frontend/src/api/config.ts](frontend/src/api/config.ts)
- [frontend/src/components/ModelConfig.vue](frontend/src/components/ModelConfig.vue)
- [frontend/src/views/Analysis/SingleAnalysis.vue](frontend/src/views/Analysis/SingleAnalysis.vue)
- [frontend/src/views/Favorites/index.vue](frontend/src/views/Favorites/index.vue)
- [frontend/src/views/Reports/ReportDetail.vue](frontend/src/views/Reports/ReportDetail.vue)
- [frontend/src/views/Stocks/Detail.vue](frontend/src/views/Stocks/Detail.vue)

</details>



## Purpose and Scope

This document describes the LLM model selection and configuration strategy used throughout the `TradingAgents-CN` financial analysis platform. It details the dual-model architecture distinguishing quick-thinking models (`quick_think_llm`) from deep-thinking models (`deep_think_llm`), the capability-level classification system, and how models are dynamically resolved and matched based on user requirements and analysis depth settings.

For related configuration topics, see [LLM Provider Configuration](#7.2) and [Research Depth Levels](#4.3).

---

## Dual-Model Architecture

The platform implements a two-tier model separation strategy to balance execution speed, operational cost, and reasoning quality:

- **Quick Thinking LLM (`quick_think_llm`)**: Configured for high-throughput, low-latency tasks such as raw data extraction, news summarization, and initial assessments by specialist agents (Market, Fundamentals, News, Social analysts).
- **Deep Thinking LLM (`deep_think_llm`)**: Configured for high-reasoning tasks requiring rigorous synthesis, including investment debate rounds, bull/bear researcher syntheses, and final risk management decisions.

```mermaid
graph TB
    Req["AnalysisRequest<br/>research_depth: 标准"]
    
    subgraph "Model Configuration Space"
        SysCfg["system_configs<br/>app/models/config.py"]
        Mgr["UnifiedConfigManager<br/>app/core/unified_config.py"]
    end
    
    subgraph "Quick Thinking Tier"
        QuickModel["quick_think_llm<br/>qwen-turbo / gpt-4o-mini"]
        AgentStage1["Data Gathering Phase<br/>Market/Fundamentals Analysts"]
    end
    
    subgraph "Deep Thinking Tier"
        DeepModel["deep_think_llm<br/>qwen-max / gpt-4"]
        AgentStage2["Debate & Risk Phase<br/>ResearchManagerV2 / Trader"]
    end
    
    Req --> Mgr
    Mgr --> SysCfg
    SysCfg --> QuickModel
    SysCfg --> DeepModel
    QuickModel --> AgentStage1
    AgentStage1 --> DeepModel
    DeepModel --> AgentStage2
```

**Sources:** [app/models/config.py:14-41](), [frontend/src/components/ModelConfig.vue:9-89]()

---

## Capability Level System

Models are categorized across a 5-tier capability scale (`capability_level`) defined in the system configurations. This metadata governs UI recommendations and automated role assignment:

| Level | Classification | Characteristics | Typical Role Suitability |
|-------|---------------|-----------------|--------------------------|
| 1 | Basic | Low cost, high speed, limited reasoning | `quick_analysis` |
| 2 | Standard | Balanced cost and general capability | `quick_analysis`, `both` |
| 3 | Advanced | Enhanced reasoning and tool fidelity | `both` |
| 4 | Professional | Strong multi-step reasoning, moderate latency | `deep_analysis`, `both` |
| 5 | Flagship | Maximum accuracy and complex synthesis | `deep_analysis` |

```mermaid
graph LR
    subgraph "Code Entity Space"
        ConfigModel["LLMConfig<br/>app/models/config.py:38-71"]
        Level["capability_level: int<br/>1-5 Scale"]
        Roles["suitable_roles: List[str]<br/>quick_analysis, deep_analysis, both"]
        Features["features: List[str]<br/>tool_calling, reasoning, vision"]
    end
    
    ConfigModel --> Level
    ConfigModel --> Roles
    ConfigModel --> Features
```

**Configuration Schema:**

```python
# From app/models/config.py:38-71
class LLMConfig(BaseModel):
    capability_level: int = Field(default=2, ge=1, le=5)
    suitable_roles: List[str] = Field(default_factory=lambda: ["both"])
    features: List[str] = Field(default_factory=list)
    recommended_depths: List[str] = Field(default_factory=list)
```

**Sources:** [app/models/config.py:38-71](), [frontend/src/api/config.ts:38-71]()

---

## Model Selection Logic and Flow

Model resolution is handled via the configuration services and API endpoints. When an analysis task is initiated, the system resolves model identifiers against active MongoDB documents and merges provider-specific base URLs and API keys.

```mermaid
sequenceDiagram
    participant UI as "ModelConfig.vue<br/>frontend/src/components/ModelConfig.vue"
    participant API as "Config Router<br/>app/routers/config.py"
    participant Service as "ConfigService<br/>app/services/config_service.py"
    participant DB as "MongoDB Collection<br/>system_configs"

    UI->>API: GET /api/config/system
    API->>Service: get_system_config()
    Service->>DB: find_one({"is_active": True})
    DB-->>Service: SystemConfig document
    Service-->>API: LLM configs & capability mappings
    API-->>UI: Model list with capability metadata
```

**Sources:** [app/routers/config.py:1-46](), [frontend/src/api/config.ts:212-255]()

---

## Model Parameters and Provider Integration

Each model configuration object carries runtime parameters (`temperature`, `max_tokens`, `timeout`, `retry_times`) that determine agent execution boundaries.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Factory["create_llm_by_provider<br/>tradingagents/graph/trading_graph.py"]
        Normalizer["ToolCallNormalizer<br/>core/llm/tool_normalizer.py"]
        ModelObj["LLMConfig<br/>core/llm/models.py:78-98"]
    end
    
    subgraph "Natural Language Space"
        DynamicInit["Provider Initialization<br/>DashScope / OpenAI / Google / DeepSeek"]
    end
    
    ModelObj --> Factory
    Factory --> DynamicInit
    DynamicInit --> Normalizer
```

**Sources:** [core/llm/models.py:78-98](), [core/llm/tool_normalizer.py:38-117]()

---

## Key Takeaways

1. **Dual-Tier Specialization**: Distinct models are assigned to quick-thinking extraction vs. deep-thinking analysis.
2. **Capability Metadata**: Explicit level tagging (1-5) and role mapping (`quick_analysis` / `deep_analysis`) guide the UI and workflow orchestration.
3. **Database-Backed Resolution**: Runtime configurations load dynamically from MongoDB collections with fallback support.
4. **Provider Neutrality**: Unified abstractions support multiple commercial and open-source model adapters.

**Sources:** [app/models/config.py:14-71](), [frontend/src/api/config.ts:38-71]()

---

# Page: API Key Management and Testing

# API Key Management and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/config.py](app/models/config.py)
- [app/routers/config.py](app/routers/config.py)
- [core/llm/models.py](core/llm/models.py)
- [core/llm/tool_normalizer.py](core/llm/tool_normalizer.py)
- [frontend/src/api/config.ts](frontend/src/api/config.ts)
- [tests/quick_test.py](tests/quick_test.py)
- [tests/simple_env_test.py](tests/simple_env_test.py)
- [tests/test_data_sources_comprehensive.py](tests/test_data_sources_comprehensive.py)
- [tests/test_data_sources_simple.py](tests/test_data_sources_simple.py)
- [tests/test_env_config.py](tests/test_env_config.py)
- [tests/test_final_config.py](tests/test_final_config.py)
- [tests/test_mongodb_utils.py](tests/test_mongodb_utils.py)
- [tests/test_smart_system.py](tests/test_smart_system.py)
- [tests/verify_config.py](tests/verify_config.py)
- [tradingagents/config/database_config.py](tradingagents/config/database_config.py)
- [tradingagents/config/mongodb_utils.py](tradingagents/config/mongodb_utils.py)

</details>



## Purpose and Scope

This document covers the API key management and validation system in TradingAgents-CN, which handles authentication credentials for LLM providers (e.g., OpenAI, Google, DashScope) and data sources (e.g., Tushare, FinnHub). The system implements a three-tier priority resolution mechanism, secure storage practices, and comprehensive testing endpoints.

For information about general LLM configuration, see [LLM Provider Configuration](#7.2). For data source configuration details, see [Data Source Configuration](#7.3).

Sources: [app/routers/config.py:1-33](), [app/models/config.py:43-71]()

---

## API Key Resolution Priority

The system resolves API keys using a three-tier priority mechanism, ensuring flexibility and security across different deployment scenarios.

### Priority Hierarchy

```mermaid
graph TB
    Request["APIRequest<br/>(LLM/DataSource)"]
    
    Request --> Check1["Priority1:<br/>Model/DataSource<br/>Config (DB)"]
    Check1 --> HasKey1{"HasValid<br/>API Key?"}
    
    HasKey1 -->|Yes| Use1["✅ UseModel/DataSource<br/>SpecificKey"]
    HasKey1 -->|No| Check2["Priority2:<br/>Provider/Vendor<br/>Config (DB)"]
    
    Check2 --> HasKey2{"HasValid<br/>API Key?"}
    HasKey2 -->|Yes| Use2["✅ UseProvider/Vendor<br/>DefaultKey"]
    HasKey2 -->|No| Check3["Priority3:<br/>Environment<br/>Variables"]
    
    Check3 --> HasKey3{"HasValid<br/>Env Key?"}
    HasKey3 -->|Yes| Use3["✅ UseEnvironment<br/>VariableKey"]
    HasKey3 -->|No| Error["❌ ReturnError:<br/>NoValidAPIKey"]
    
    Use1 --> Return["ReturnAPIKey<br/>toCaller"]
    Use2 --> Return
    Use3 --> Return
```

Sources: [app/routers/config.py:1-40](), [app/models/config.py:43-70]()

### Implementation Details

The priority resolution is handled across backend configuration and service layers:

| Priority | Source | Example | Use Case |
|----------|--------|---------|----------|
| **1 (Highest)** | Model Config (`llm_configs.api_key`) | Model-specific override | Testing different keys for same provider |
| **2** | Provider Config (`llm_providers.api_key`) | Provider-level default | Shared key across all models from provider |
| **3 (Lowest)** | Environment Variable | `.env` file (`OPENAI_API_KEY`) | Infrastructure-level configuration |

Sources: [app/routers/config.py:20-50](), [frontend/src/api/config.ts:38-71]()

### Environment Variable Naming Convention

Environment variable keys follow a standardized naming pattern:

```
{PROVIDER_NAME}_API_KEY
```

Examples from configuration definitions:
- `DASHSCOPE_API_KEY` → DashScope (Alibaba)
- `DEEPSEEK_API_KEY` → DeepSeek V3
- `OPENAI_API_KEY` → OpenAI
- `GOOGLE_API_KEY` → Google Gemini
- `ANTHROPIC_API_KEY` → Anthropic Claude
- `TUSHARE_TOKEN` → Tushare (data source)
- `FINNHUB_API_KEY` → FinnHub (data source)

Sources: [app/models/config.py:14-41](), [frontend/src/api/config.ts:10-36]()

---

## API Key Storage and Security

### Storage Locations

API keys are stored in three distinct locations with different security characteristics:

```mermaid
graph LR
    subgraph "StorageLocations"
        ENV["EnvironmentVariables<br/>.env / .env.docker<br/>🔒 NotInGit"]
        ProviderDB["MongoDBCollection<br/>llm_providers<br/>🔒 EncryptedTransport"]
        ModelDB["MongoDBCollection<br/>system_configs.llm_configs<br/>🔒 EncryptedTransport"]
    end
    
    subgraph "AccessControl"
        ENV --> Read1["FileSystem<br/>Permissions"]
        ProviderDB --> Read2["MongoDBAuth<br/>+ NetworkACL"]
        ModelDB --> Read2
    end
    
    subgraph "SecurityMeasures"
        Read1 --> Mask1["NeverInLogs"]
        Read2 --> Mask2["TruncatedInAPI<br/>Responses"]
        Mask1 --> Display["FrontendDisplay:<br/>sk-9905...g4HO"]
        Mask2 --> Display
    end
```

Sources: [app/routers/config.py:86-120](), [frontend/src/api/config.ts:25-30]()

### Sanitization and Truncation

All API responses sanitize sensitive fields before transmission through the router endpoints (`app/routers/config.py`) and frontend clients (`frontend/src/api/config.ts`).

**Truncation Format:**
- First 6 characters + "..." + Last 6 characters
- Example: `sk-990540ad74a5489fa3a1c07716b5g4HO` → `sk-9905...5g4HO`

Sources: [app/routers/config.py:86-118](), [frontend/src/api/config.ts:1-72]()

### Validation Rules

API keys are validated before storage and use to ensure they are not empty strings or placeholders (`your_openai_api_key_here`).

Sources: [app/routers/config.py:167-175](), [app/models/config.py:43-70]()

---

## Testing API Keys

### Test Endpoints

The system provides REST endpoints for validating API keys against actual provider APIs under `/config` and related configuration routes.

Sources: [app/routers/config.py:60-85](), [frontend/src/api/config.ts:212-255]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant UI as FrontendUI<br/>ConfigManagement.vue
    participant API as FastAPIBackend<br/>app/routers/config.py
    participant Config as ConfigService<br/>app/services/config_service.py
    participant Provider as ExternalProviderAPI<br/>LLMProvider
    participant DB as MongoDB<br/>system_configs
    
    UI->>API: POST /api/config/llm/providers/{id}/test
    API->>Config: test_provider_api(provider_id)
    
    Config->>DB: Find provider by ID
    DB-->>Config: LLMProvider data
    
    Config->>Config: Determine API base URL
    Note over Config: 1. Check provider.default_base_url<br/>2. Fallback to provider default
    
    Config->>Config: Resolve and Validate API Key
    
    alt Invalid API Key
        Config-->>API: {"success": false, "message": "未配置有效的API密钥"}
        API-->>UI: 400 Error
    else Valid API Key
        Config->>Provider: POST {base_url}/v1/chat/completions
        Provider-->>Config: HTTP Response
        
        alt Success (200 OK)
            Config-->>API: {"success": true, "message": "API密钥验证成功"}
            API-->>UI: 200 OK
            UI->>UI: Show Success Message
        else Failure (4xx/5xx)
            Config-->>API: {"success": false, "message": "API密钥验证失败"}
            API-->>UI: 200 OK (soft error)
            UI->>UI: Show Error Alert
        end
    end
```

Sources: [app/routers/config.py:220-255](), [frontend/src/api/config.ts:212-255]()

### Provider-Specific Test Methods

Different providers require different authentication and request formats, mapped via `LLMProvider` models (`app/models/config.py`) and config requests (`frontend/src/api/config.ts`).

Sources: [app/models/config.py:14-70](), [frontend/src/api/config.ts:10-36]()

---

## Frontend Integration

### Configuration Management UI

The frontend provides a comprehensive interface for managing and testing API keys through `ConfigManagement.vue` and `configApi`.

```mermaid
graph TB
    subgraph "SettingsPage<br/>ConfigManagement.vue"
        Menu["LeftNavigationMenu"]
        Menu --> Providers["厂家管理<br/>getLLMProviders()"]
        Menu --> Models["大模型配置<br/>getSystemConfig()"]
        Menu --> DataSources["数据源配置<br/>DataSourceConfig"]
        Menu --> APIKeys["API密钥状态<br/>extra_config.has_api_key"]
    end
    
    subgraph "ProviderManagementView"
        ProviderTable["ProviderTable"]
        ProviderTable --> ShowStatus["DisplayKeyStatus<br/>✅/❌"]
        ProviderTable --> ShowSource["DisplayKeySource<br/>ENV/DB"]
        ProviderTable --> TestBtn["TestButton<br/>testProviderAPI()"]
        ProviderTable --> EditBtn["EditButton<br/>ProviderDialog"]
    end
    
    subgraph "TestFlow"
        TestBtn --> CallAPI["POST /api/config/llm/providers/{id}/test"]
        CallAPI --> ShowResult{"TestResult"}
        ShowResult -->|Success| SuccessMsg["✅ ElMessage.success()"]
        ShowResult -->|Failure| ErrorMsg["❌ ElMessage.error()"]
    end
```

Sources: [frontend/src/api/config.ts:212-255](), [app/routers/config.py:220-248]()

Sources for this section: [frontend/src/api/config.ts:212-255](), [app/routers/config.py:220-248]()

---

## Security Best Practices

### Production Deployment Guidelines

```mermaid
graph TB
    subgraph "DevelopmentEnvironment"
        DevEnv[".env File"]
        DevEnv --> DevKeys["APIKeysInPlaintext<br/>LocalTesting"]
    end
    
    subgraph "ProductionEnvironment"
        ProdEnv["EnvironmentVariables"]
        ProdEnv --> SecretMgr["SecretManagement"]
        SecretMgr --> K8sSecrets["KubernetesSecrets"]
        SecretMgr --> VaultSecrets["HashiCorpVault"]
    end
    
    subgraph "SecurityMeasures"
        NoGit["❌ .env in .gitignore"]
        NoLogs["❌ NeverLogAPIKeys"]
        Truncate["✅ TruncateInUI/API"]
        Rotate["✅ RegularKeyRotation"]
    end
    
    DevEnv -.->|NeverCommit| NoGit
    ProdEnv --> NoLogs
    ProdEnv --> Truncate
    ProdEnv --> Rotate
```

Sources: [app/routers/config.py:48-56](), [tests/test_env_config.py:15-38]()

---

## Environment Variable Reference

### Complete LLM Provider Keys

| Provider | Environment Variable | Registration URL | Notes |
|----------|---------------------|------------------|-------|
| **DashScope (Alibaba)** | `DASHSCOPE_API_KEY` | https://dashscope.aliyun.com/ | Chinese LLM, Qwen models |
| **DeepSeek** | `DEEPSEEK_API_KEY` | https://platform.deepseek.com/ | Cost-effective reasoning model |
| **OpenAI** | `OPENAI_API_KEY` | https://platform.openai.com/ | GPT-3.5/4 models |
| **Google AI** | `GOOGLE_API_KEY` | https://ai.google.dev/ | Gemini models |
| **Anthropic** | `ANTHROPIC_API_KEY` | https://console.anthropic.com/ | Claude models |
| **OpenRouter** | `OPENROUTER_API_KEY` | https://openrouter.ai/ | Aggregator platform |
| **SiliconFlow** | `SILICONFLOW_API_KEY` | https://www.siliconflow.cn/ | Chinese aggregator |

Sources: [app/models/config.py:14-41](), [frontend/src/api/config.ts:10-36]()

---

## Troubleshooting

### Common Issues and Solutions

1. **"No Valid API Key" Error**: Check environment variables or database configurations via `app/routers/config.py`.
2. **401 Unauthorized from Provider**: Regenerate key in provider console or check copy-paste errors.
3. **Rate Limit Exceeded**: Check current usage or configure rate limits.
4. **Connection Timeout**: Check network connectivity and proxy settings.

Sources: [app/routers/config.py:48-56](), [tests/test_data_sources_simple.py:122-146]()

---

## Related Configuration Files

### Key File Locations

| File | Purpose | Security Level |
|------|---------|----------------|
| `.env` | Development environment variables | 🔴 High (contains secrets) |
| `.env.example` | Template with documentation | ✅ Safe (no real secrets) |
| `app/models/config.py` | Configuration models and schemas | ✅ Safe (code definition) |
| `app/routers/config.py` | Configuration management API | ✅ Safe (router logic) |

Sources: [app/models/config.py:1-50](), [app/routers/config.py:1-40](), [frontend/src/api/config.ts:1-50]()

---

# Page: Tool Calling and Provider Quirks

# Tool Calling and Provider Quirks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/config.py](app/models/config.py)
- [app/routers/config.py](app/routers/config.py)
- [core/llm/models.py](core/llm/models.py)
- [core/llm/tool_normalizer.py](core/llm/tool_normalizer.py)
- [frontend/src/api/config.ts](frontend/src/api/config.ts)
- [tests/quick_redis_test.py](tests/quick_redis_test.py)
- [tests/test_all_apis.py](tests/test_all_apis.py)
- [tests/test_analysis_with_apis.py](tests/test_analysis_with_apis.py)
- [tests/test_cache_optimization.py](tests/test_cache_optimization.py)
- [tests/test_complete_tool_workflow.py](tests/test_complete_tool_workflow.py)
- [tests/test_conversion.py](tests/test_conversion.py)
- [tests/test_dashscope_adapter_fix.py](tests/test_dashscope_adapter_fix.py)
- [tests/test_dashscope_tool_call_fix.py](tests/test_dashscope_tool_call_fix.py)
- [tests/test_dashscope_tool_calling_fix.py](tests/test_dashscope_tool_calling_fix.py)
- [tests/test_finnhub_fundamentals.py](tests/test_finnhub_fundamentals.py)
- [tests/test_full_analysis_debug.py](tests/test_full_analysis_debug.py)
- [tests/test_gemini_simple.py](tests/test_gemini_simple.py)
- [tests/test_llm_tool_call.py](tests/test_llm_tool_call.py)
- [tests/test_llm_tool_calling_comparison.py](tests/test_llm_tool_calling_comparison.py)
- [tests/test_redis_performance.py](tests/test_redis_performance.py)
- [tests/test_toolkit_tools.py](tests/test_toolkit_tools.py)

</details>



## Purpose and Scope

This page details the provider-specific handling mechanisms and tool-calling optimizations implemented in TradingAgents-CN. Because different Large Language Model (LLM) providers (such as Google, DashScope, DeepSeek, and Zhipu) exhibit unique behaviors, syntax requirements, tool-caching quirks, and failure modes, the system employs specialized adapters, the `GoogleToolCallHandler`, `tool_normalizer`, pre-fetch workarounds, and loop-prevention logic to ensure robust financial data extraction and analysis workflow execution.

For general LLM integration and adapter architectures, see [Supported Providers](#8.1). For API key configuration and testing, see [API Key Management and Testing](#8.3).

---

## 1. Overview of Provider-Specific Challenges and Normalization

Different LLM providers present distinct compatibility challenges when handling function and tool calling. The core LLM module provides normalization layers and specialized routing to harmonize these behaviors.

| Provider | Primary Challenge | Solution Approach |
|----------|------------------|-------------------|
| **Google AI** | Non-standard tool call format | `GoogleToolCallHandler` [tradingagents/agents/analysts/fundamentals_analyst.py:406-427]() |
| **DashScope** | Tool caching issues, unreliable tool invocation | Pre-fetch + fresh instance creation (`ChatDashScopeOpenAI`) [tests/test_dashscope_adapter_fix.py:18-77]() |
| **DeepSeek** | Inconsistent tool calling in multi-turn graphs | Pre-fetch strategy / direct prompt embedding [tests/test_llm_tool_calling_comparison.py:19-103]() |
| **Zhipu** | Tool calling instability | Pre-fetch strategy [tradingagents/agents/analysts/news_analyst.py:204-207]() |
| **All Providers** | Schema drift and format mismatches | `core/llm/tool_normalizer.py` |

```mermaid
graph TD
    A["LLM Request / Tool Binding"] --> B{"Check Provider Type"}
    B -->|Google| C["GoogleToolCallHandler"]
    B -->|DashScope| D["ChatDashScopeOpenAI & Fresh Instance"]
    B -->|DeepSeek/Zhipu| E["Pre-fetch Strategy & Direct Prompting"]
    B -->|Standard/OpenAI| F["Standard Tool Binding Flow"]
    C --> G["core/llm/tool_normalizer.py"]
    D --> G
    E --> G
    F --> G
    G --> H["Normalized Tool Execution"]

    style C fill:#none
    style D fill:#none
    style E fill:#none
    style G fill:#none
```

*Diagram 1: Provider-Specific Routing and Tool Normalization Architecture*

Sources: [tradingagents/agents/analysts/fundamentals_analyst.py:406-427](), [tests/test_dashscope_adapter_fix.py:18-77](), [core/llm/tool_normalizer.py:1-50]()

---

## 2. Google AI Models (`GoogleToolCallHandler`)

Google AI models utilize a distinct response format for tool calling that differs from the OpenAI tool-use schema. The system standardizes this via `GoogleToolCallHandler`.

### Detection and Integration Points

The system checks for Google models using `GoogleToolCallHandler.is_google_model(llm)`:

```python
if GoogleToolCallHandler.is_google_model(llm):
    # Apply Google-specific handling
```
[tradingagents/agents/analysts/market_analyst.py:258-283]()

Integration points span multiple analyst agents:
1. **Market Analyst**: [tradingagents/agents/analysts/market_analyst.py:258-283]()
2. **Fundamentals Analyst**: [tradingagents/agents/analysts/fundamentals_analyst.py:406-427]()
3. **News Analyst**: [tradingagents/agents/analysts/news_analyst.py:306-325]()
4. **Social Media Analyst**: [tradingagents/agents/analysts/social_media_analyst.py:196-215]()
5. **China Market Analyst**: [tradingagents/agents/analysts/china_market_analyst.py:258-283]()

```mermaid
graph TD
    A["AnalystNodeExecution"] --> B{"GoogleToolCallHandler.is_google_model(llm)"}
    B -->|Yes| C["GoogleToolCallHandler.handle_google_tool_calls()"]
    B -->|No| D["StandardLangChainFlow"]
    C --> E["ExecuteToolCalls"]
    E --> F["BuildToolResultMessages"]
    F --> G["ReInvokeLLM"]
    G --> H["ExtractStructuredReport"]

    style B fill:#none
    style C fill:#none
```

*Diagram 2: Google Tool Call Handling Flow*

Sources: [tradingagents/agents/analysts/fundamentals_analyst.py:406-427](), [tradingagents/agents/analysts/market_analyst.py:258-283]()

---

## 3. DashScope, DeepSeek, and Zhipu Pre-Fetch Workarounds

Models from Alibaba DashScope, DeepSeek, and Zhipu occasionally fail to autonomously invoke tools or get stuck in repetitive reasoning loops without fetching data. 

### Pre-Fetch Implementation Strategy

Instead of relying on multi-turn tool calling, these providers use a pre-fetch strategy where data is retrieved *before* LLM invocation and injected directly into the prompt context.

```python
if ('DashScope' in llm.__class__.__name__ 
    or 'DeepSeek' in llm.__class__.__name__
    or 'Zhipu' in llm.__class__.__name__):
    logger.warning(f"[预处理] 检测到模型，启动强制数据预取...")
    pre_fetched_data = unified_tool(stock_code=ticker, ...)
```
[tradingagents/agents/analysts/news_analyst.py:204-215]()

```mermaid
sequenceDiagram
    participant AN as "AnalystNode"
    participant DET as "Provider Detection"
    participant TOOL as "UnifiedTool / Toolkit"
    participant LLM as "LLM (DashScope/DeepSeek)"

    AN->>DET: Check LLM Class Name
    DET->>TOOL: Force Data Acquisition (Pre-fetch)
    TOOL-->>DET: Return Raw Data Payload
    DET->>LLM: Invoke LLM with Data Embedded in Prompt (No Tool Binding)
    LLM-->>AN: Return Completed Analysis Report
```

*Diagram 3: Pre-fetch Execution Sequence*

Sources: [tradingagents/agents/analysts/news_analyst.py:203-234](), [tests/test_dashscope_tool_calling_fix.py:86-163]()

---

## 4. DashScope Tool Caching Mitigation

DashScope models can cache tool bindings across graph states, leading to stale or failing tool definitions in sequential analyst runs.

### Fresh Instance Strategy

To prevent state bleeding, the system creates a clean adapter instance (`ChatDashScopeOpenAI`) for each major analysis step, copying necessary API credentials while wiping cached bindings:

```python
if hasattr(llm, '__class__') and 'DashScope' in llm.__class__.__name__:
    from tradingagents.llm_adapters import ChatDashScopeOpenAI
    fresh_llm = ChatDashScopeOpenAI(
        model=llm.model_name,
        api_key=getattr(llm, 'openai_api_key', None),
        base_url=getattr(llm, 'openai_api_base', None),
        temperature=llm.temperature
    )
```
[tradingagents/agents/analysts/fundamentals_analyst.py:257-277]()

Sources: [tradingagents/agents/analysts/fundamentals_analyst.py:256-277](), [tests/test_dashscope_adapter_fix.py:18-77]()

---

## 5. Tool-Call Loop Fixes and Fallback Mechanisms

To prevent endless loops where an LLM repeatedly calls the same tool or fails to generate a final markdown report, the framework implements a strict call-count limit and forced fallback recovery.

### Loop Prevention Constants and Checks

```python
tool_call_count = state.get("fundamentals_tool_call_count", 0)
max_tool_calls = 1  # Maximum allowed tool calls per node
```
[tradingagents/agents/analysts/fundamentals_analyst.py:108-109]()

If the call count exceeds the limit, conditional routing intercepts execution:

```python
if tool_call_count >= max_tool_calls:
    logger.warning("🔧 [死循环修复] 达到最大工具调用次数，强制结束")
    return "Msg Clear Fundamentals"
```
[tradingagents/graph/conditional_logic.py:147-149]()

```mermaid
graph TD
    A["LLMResponseReceived"] --> B{"Tool Calls Present?"}
    B -->|Yes| C{"Exceeds max_tool_calls?"}
    C -->|Yes| D["Force Terminate & Proceed to Next Node"]
    C -->|No| E["Execute Tool & Increment Counter"]
    B -->|No| F{"Content Length > 500?"}
    F -->|Yes| G["Accept Report"]
    F -->|No| H["Force Direct Tool Invocation"]

    style C fill:#none
    style D fill:#none
```

*Diagram 4: Tool-Call Loop Prevention and Fallback Flow*

Sources: [tradingagents/agents/analysts/fundamentals_analyst.py:108-109](), [tradingagents/graph/conditional_logic.py:147-149]()

---

## 6. System Architecture: Natural Language to Code Entity Space

The following diagram maps natural-service requirements to concrete code entities involved in provider quirks and tool calling.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Google Tool Format Incompatibility"]
        B["DashScope Tool Caching"]
        C["DeepSeek Tool-Call Loops"]
        D["Tool Schema Normalization"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["GoogleToolCallHandler (tradingagents/agents/analysts/)"]
        F["ChatDashScopeOpenAI Fresh Instance (tradingagents/llm_adapters/)"]
        G["Pre-fetch Logic & max_tool_calls (news_analyst.py / fundamentals_analyst.py)"]
        H["tool_normalizer.py (core/llm/)"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    style NaturalLanguageSpace fill:#none
    style CodeEntitySpace fill:#none
```

*Diagram 5: Bridging Natural Language Requirements to Code Entities*

Sources: [core/llm/tool_normalizer.py:1-50](), [tradingagents/agents/analysts/fundamentals_analyst.py:257-427](), [tradingagents/graph/conditional_logic.py:147-149]()

---

# Page: Token Usage and Cost Tracking

# Token Usage and Cost Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/usage_statistics.py](app/routers/usage_statistics.py)
- [app/services/database/cleanup.py](app/services/database/cleanup.py)
- [app/services/usage_statistics_service.py](app/services/usage_statistics_service.py)
- [core/tools/implementations/assistant_ops/token_usage.py](core/tools/implementations/assistant_ops/token_usage.py)
- [frontend/src/api/usage.ts](frontend/src/api/usage.ts)
- [tests/0.1.14/test_real_scenario_fix.py](tests/0.1.14/test_real_scenario_fix.py)
- [tests/debug_deepseek_cost_issue.py](tests/debug_deepseek_cost_issue.py)
- [tests/test_cli_logging_fix.py](tests/test_cli_logging_fix.py)
- [tests/test_cli_progress_display.py](tests/test_cli_progress_display.py)
- [tests/test_deepseek_cost_calculation.py](tests/test_deepseek_cost_calculation.py)
- [tests/test_deepseek_cost_debug.py](tests/test_deepseek_cost_debug.py)
- [tests/test_deepseek_cost_fix.py](tests/test_deepseek_cost_fix.py)
- [tests/test_deepseek_integration.py](tests/test_deepseek_integration.py)
- [tests/test_deepseek_react_fix.py](tests/test_deepseek_react_fix.py)
- [tests/test_deepseek_token_tracking.py](tests/test_deepseek_token_tracking.py)
- [tests/test_fundamentals_debug.py](tests/test_fundamentals_debug.py)
- [tests/test_hk_fundamentals_fix.py](tests/test_hk_fundamentals_fix.py)
- [tests/test_market_analyst_fix.py](tests/test_market_analyst_fix.py)
- [tests/test_real_deepseek_cost.py](tests/test_real_deepseek_cost.py)
- [tests/test_time_estimation_display.py](tests/test_time_estimation_display.py)
- [tradingagents/config/config_manager.py](tradingagents/config/config_manager.py)
- [tradingagents/config/mongodb_storage.py](tradingagents/config/mongodb_storage.py)
- [tradingagents/config/usage_models.py](tradingagents/config/usage_models.py)
- [utils/data_config.py](utils/data_config.py)

</details>



## Purpose and Scope
This document details the token usage tracking, pricing configuration, cost calculation, and usage statistics service within `TradingAgents-CN`. The token usage and cost tracking subsystem monitors LLM consumption across multi-provider environments (such as DeepSeek, DashScope, OpenAI, and Anthropic), calculates precise operational expenditures based on provider pricing catalogs, persists usage events, and exposes KPI-friendly analytics via FastAPI endpoints and Assistant tools.

---

## 1. Core Architecture and Components

The token tracking system is built around several decoupled components responsible for tracking token consumption, resolving pricing rules, persisting records, and rendering analytics:

* **`ConfigManager` & `TokenTracker`**: Managed via `tradingagents/config/config_manager.py` [tests/test_deepseek_cost_calculation.py:24-117](), these components handle pricing file loading, token consumption logging, and cost computation per request.
* **`UsageStatisticsService`**: Located in `app/services/usage_statistics_service.py`, it aggregates records by provider, model, and date, offering high-level statistical summaries.
* **FastAPI Endpoints**: Defined in `app/routers/usage_statistics.py`, providing HTTP interfaces for querying quotas, detailed usage records, and cost breakdowns.
* **Assistant Token Tools**: Located in `core/tools/implementations/assistant_ops/token_usage.py`, enabling conversational agents to query current usage metrics dynamically.

### Token Tracking and Cost Calculation Data Flow

```mermaid
graph TD
    A["LLMInvocation"] --> B["LLMAdapter"]
    B --> C["TokenTracker.track_usage"]
    C --> D["ConfigManager.calculate_cost"]
    D --> E["PricingCatalog"]
    C --> F[StorageBackend]
    F --> G["UsageStatisticsService"]
    G --> H["FastAPI /api/usage/*"]
    H --> I["FrontendDashboard"]

    subgraph "Natural Language Space"
        A
        I
    end

    subgraph "Code Entity Space"
        C
        D
        G
        H
    end
```
*Sources: `tradingagents/config/config_manager.py:24-117](), `app/services/usage_statistics_service.py:1-50](), `app/routers/usage_statistics.py:38-86`()*

---

## 2. Pricing Configuration and Cost Calculation

Token pricing is maintained dynamically to support varying provider models (e.g., DeepSeek-Chat, DashScope Qwen, etc.). The pricing structure defines input price per 1K tokens, output price per 1K tokens, and associated currency codes.

### Cost Computation Logic
When an LLM call completes, the adapter extracts prompt and completion token counts and passes them to `ConfigManager.calculate_cost()`:

$$\text{Cost} = \left(\frac{\text{Input Tokens}}{1000} \times \text{Input Price per 1K}\right) + \left(\frac{\text{Output Tokens}}{1000} \times \text{Output Price per 1K}\right)$$

As validated in cost-calculation tests (`tests/test_deepseek_cost_calculation.py`), small or fractional token counts maintain high floating-point precision (calculated to 6 decimal places) to avoid zero-cost rounding errors on minor requests [tests/test_deepseek_cost_calculation.py:54-93]().

```mermaid
graph TD
    Input["InputTokens & OutputTokens"] --> Calc["ConfigManager.calculate_cost"]
    Pricing["load_pricing()"] --> Calc
    Calc --> Result["TotalCost (CNY/USD)"]

    subgraph "Code Entity Space"
        Calc
        Pricing
    end
```
*Sources: `tests/test_deepseek_cost_calculation.py:54-93](), `tradingagents/config/config_manager.py:30-45`()*

---

## 3. Usage Statistics Service and Persistence

The `UsageStatisticsService` aggregates raw usage records (`UsageRecord`) into structured statistics (`UsageStatistics`) spanning customizable timeframes (from 1 to 365 days) [app/routers/usage_statistics.py:88-148]().

### Key Data Models
* **`UsageRecord`**: Captures provider name, model name, input token count, output token count, calculated cost, session identifier, and analysis type [tests/test_deepseek_cost_calculation.py:120-137]().
* **`UsageStatistics`**: Summarizes total input/output tokens, total request volume, currency breakdown, and aggregated groupings by provider and model.

```mermaid
graph TD
    DB["MongoDB/Storage"] --> Service["UsageStatisticsService"]
    Service --> Rec["get_usage_records()"]
    Service --> Stats["get_usage_statistics()"]
    Service --> CostProv["get_cost_by_provider()"]
    Service --> CostMod["get_cost_by_model()"]

    subgraph "Code Entity Space"
        Service
        Rec
        Stats
        CostProv
        CostMod
    end
```
*Sources: `app/routers/usage_statistics.py:88-200](), `app/services/usage_statistics_service.py:1-80`()*

---

## 4. API Endpoints and Assistant Integration

### FastAPI Routing Surface
The usage statistics router (`app/routers/usage_statistics.py`) exposes several endpoints under the `/api/usage` prefix, secured via authentication dependencies (`get_current_user`) [app/routers/usage_statistics.py:11-41]():

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/usage/stats` | `GET` | KPI-friendly summary returning used tokens, quota limits, percentage, and currency breakdown [app/routers/usage_statistics.py:38-82]() |
| `/api/usage/records` | `GET` | Paginated and filtered list of individual token usage records [app/routers/usage_statistics.py:88-119]() |
| `/api/usage/statistics` | `GET` | Multi-dimensional usage analytics by provider and model [app/routers/usage_statistics.py:125-144]() |
| `/api/usage/cost/by-provider` | `GET` | Aggregated cost breakdown grouped by LLM providers [app/routers/usage_statistics.py:150-163]() |
| `/api/usage/cost/by-model` | `GET` | Aggregated cost breakdown grouped by specific model versions [app/routers/usage_statistics.py:169-182]() |
| `/api/usage/cost/daily` | `GET` | Time-series daily cost aggregation [app/routers/usage_statistics.py:188-200]() |

### Token Quota Resolution
The `/stats` endpoint evaluates user quotas through `_resolve_token_quota()`. It supports cloud-native configurations (such as JingDong Cloud mode via `JDYUN_MODE` and `JDYUN_TOKEN_QUOTA`) alongside standard license-based tier quotas [app/routers/usage_statistics.py:29-35](). If `quota_tokens` equals `0`, unmetered mode is assumed, hiding progress indicators on the frontend dashboard [app/routers/usage_statistics.py:51-56]().

### Assistant Operations Tools
Conversational assistants integrate with token tracking through specialized tools located in `core/tools/implementations/assistant_ops/token_usage.py`, allowing users to query consumption stats directly inside chat threads.

```mermaid
graph TD
    Client["Frontend/VueClient"] --> API["FastAPI /api/usage/stats"]
    API --> Service["usage_statistics_service"]
    Service --> Quota["_resolve_token_quota()"]
    Service --> DB[(MongoDB Storage)]

    subgraph "Natural Language Space"
        Client
    end

    subgraph "Code Entity Space"
        API
        Service
        Quota
    end
```
*Sources: `app/routers/usage_statistics.py:29-86](), `app/services/usage_statistics_service.py:1-90`()*

---

## 5. Frontend Integration and UI Views

The frontend interacts with the usage subsystem via API client bindings (`frontend/src/api/usage.ts`) to render administration dashboards, KPI usage cards, and token consumption charts. The frontend consumes the payload structures returned by `/api/usage/stats` to dynamically render consumption meters when quotas are enforced [app/routers/usage_statistics.py:61-81]().

```mermaid
graph TD
    UI["Frontend API Client (frontend/src/api/usage.ts)"] --> Route["FastAPI /api/usage/*"]
    Route --> Svc["UsageStatisticsService"]
    Svc --> Tracker["TokenTracker"]

    subgraph "Natural Language Space"
        UI
    end

    subgraph "Code Entity Space"
        Route
        Svc
        Tracker
    end
```
*Sources: `app/routers/usage_statistics.py:1-200](), `frontend/src/api/usage.ts:1-50`()*

---

# Page: Stock Data and Web Interface

# Stock Data and Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/ModelConfig.vue](frontend/src/components/ModelConfig.vue)
- [frontend/src/views/Analysis/SingleAnalysis.vue](frontend/src/views/Analysis/SingleAnalysis.vue)
- [frontend/src/views/Favorites/index.vue](frontend/src/views/Favorites/index.vue)
- [frontend/src/views/Reports/ReportDetail.vue](frontend/src/views/Reports/ReportDetail.vue)
- [frontend/src/views/Stocks/Detail.vue](frontend/src/views/Stocks/Detail.vue)

</details>



This page provides a high-level overview of the stock data acquisition, synchronization, and web interface experience in TradingAgents-CN. The system is architected to deliver real-time quotes, multi-period K-line historical charts, fundamental factors, and aggregated news across A-share, Hong Kong, and US markets.

For comprehensive technical implementation details, see the child pages:
- [Stock Detail View](#9.1)
- [Real-time Quotes and Synchronization](#9.2)
- [Historical and Financial Data Management](#9.3)
- [News and Sentiment Analysis](#9.4)

---

## 9.1 Stock Detail View

The stock detail interface is anchored by the Vue 3 component `frontend/src/views/Stocks/Detail.vue` [frontend/src/views/Stocks/Detail.vue:1-355](). It serves as the primary user-facing command center for individual securities, integrating real-time price tickers, interactive ECharts K-line charts, financial health diagnostics, factor risk warnings, and news sections.

The view automatically infers market types (A-shares, ETFs, HK, or US stocks) from ticker code patterns and queries corresponding backend API routes under `app/routers/stocks.py` [app/routers/stocks.py:1-643](). Users can inspect detailed analysis reports, launch single-stock AI agent workflows, and manage watchlist favorites directly from this interface.

For details, see [Stock Detail View](#9.1).

Sources: `frontend/src/views/Stocks/Detail.vue:1-355](), [app/routers/stocks.py:1-643]()

---

## 9.2 Real-time Quotes and Synchronization

Real-time market tracking is managed by background ingestion services such as `QuotesIngestionService` in `app/services/quotes_ingestion_service.py` [app/services/quotes_ingestion_service.py:1-582](). This service coordinates periodic polling, rotating across providers like Tushare and AKShare to respect strict rate limits and free-tier quotas.

The ingestion layer handles scheduled snapshots, off-hours fallback close-price backfilling, and automated cache refreshing into MongoDB collections (`market_quotes`) [app/services/quotes_ingestion_service.py:191-298](). Synchronization endpoints in `app/routers/stock_sync.py` [app/routers/stock_sync.py:1-267]() empower users to perform manual single-stock or batch updates on demand.

For details, see [Real-time Quotes and Synchronization](#9.2).

Sources: `app/services/quotes_ingestion_service.py:1-582](), [app/routers/stock_sync.py:1-267]()

---

## 9.3 Historical and Financial Data Management

Historical K-line series and fundamental financial statements are organized through dedicated service layers and data source managers. The system bridges multi-period historical queries (daily, weekly, monthly, and intraday minute intervals) with real-time intraday tick merging to ensure charts remain up-to-date during active trading hours [app/routers/stocks.py:421-621]().

Financial data ingestion handles multi-quarter derivations, balance sheets, income statements, and cash flows. Completeness checks and cache adapters (`mongodb_cache_adapter.py`) ensure robust fallbacks when primary data providers experience network disruptions or latency spikes.

For details, see [Historical and Financial Data Management](#9.3).

Sources: `app/routers/stocks.py:421-621](), [tradingagents/dataflows/cache/mongodb_cache_adapter.py]()

---

## 9.4 News and Sentiment Analysis

Market intelligence, company announcements, and financial news are captured via `NewsDataService` (`app/services/news_data_service.py`) [app/services/news_data_service.py:1-590]() and aggregated across providers using `UnifiedNewsAnalyzer` (`tradingagents/tools/unified_news_tool.py`) [tradingagents/tools/unified_news_tool.py:1-582]().

The news subsystem provides relevance filtering, date-range filtering, and sentiment classification (positive, neutral, negative). Scheduled sync tasks populate the `stock_news` collection, allowing downstream AI analyst agents and the frontend news panel to access contextual sentiment markers for investment research.

For details, see [News and Sentiment Analysis](#9.4).

Sources: `app/services/news_data_service.py:1-590](), [tradingagents/tools/unified_news_tool.py:1-582]()

---

# Page: Stock Detail View

# Stock Detail View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/public/prototypes/stock-detail-redesign.html](frontend/public/prototypes/stock-detail-redesign.html)
- [frontend/src/components/ModelConfig.vue](frontend/src/components/ModelConfig.vue)
- [frontend/src/views/Analysis/SingleAnalysis.vue](frontend/src/views/Analysis/SingleAnalysis.vue)
- [frontend/src/views/Favorites/index.vue](frontend/src/views/Favorites/index.vue)
- [frontend/src/views/Reports/ReportDetail.vue](frontend/src/views/Reports/ReportDetail.vue)
- [frontend/src/views/Stocks/Detail.vue](frontend/src/views/Stocks/Detail.vue)
- [frontend/src/views/Stocks/components/AssistantChat.vue](frontend/src/views/Stocks/components/AssistantChat.vue)
- [frontend/src/views/Stocks/components/ResearchFlow.vue](frontend/src/views/Stocks/components/ResearchFlow.vue)
- [tests/test_cookie_auth.html](tests/test_cookie_auth.html)

</details>



This page documents the frontend stock detail view component (`frontend/src/views/Stocks/Detail.vue`) and its associated modular components under `frontend/src/views/Stocks/components/`. It provides a comprehensive single-page interface for viewing stock information, real-time quotes, interactive K-line charts, fundamental financial snapshots, news, research flows, and an embedded intelligent assistant.

For the backend execution engine, see [Analysis Service and Task Management](#4.2). For data synchronization services, see [Real-time Quotes and Synchronization](#9.2).

---

## Overview

The Stock Detail View acts as the primary web dashboard for analyzing individual stocks or ETFs across A-share, Hong Kong, and US markets. It aggregates data from multiple backend routers and provides direct entry points into paper trading, trade reviews, and task management.

**Key Structural Components**:
- `StockOverview`: Top-level summary card rendering stock codes, names, current pricing, change percentages, and action buttons.
- `AssistantHero`: Prominent prompt entry and guidance banner for AI-driven multi-model dialogue.
- `ResearchFlow`: Sticky navigation component tracking analysis and review milestones (`frontend/src/views/Stocks/components/ResearchFlow.vue`).
- `KlineChart` & `CoreMetrics`: Candlestick ECharts integration paired with fundamental snapshots.
- `AnalysisResultCard`: Renders historical or running task states, confidence scores, and one-sentence conclusions.
- `PositionReviewTabs`: Aggregates position metrics and trade review histories.
- `AssistantChat`: Scoped conversational interface (`frontend/src/views/Stocks/components/AssistantChat.vue`) bound strictly to the active security context.
- `BottomSection`: Detailed financials and filtered news feeds.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAction["UserStockDetailInteraction"]
        MarketView["StockDashboardView"]
    end

    subgraph "Code Entity Space"
        DetailVue["frontend/src/views/Stocks/Detail.vue"]
        OverviewComp["StockOverview.vue"]
        ResearchFlow["frontend/src/views/Stocks/components/ResearchFlow.vue"]
        AssistantChat["frontend/src/views/Stocks/components/AssistantChat.vue"]
        StocksRouter["app/routers/stocks.py"]
    end

    UserAction --> MarketView
    MarketView --> DetailVue
    DetailVue --> OverviewComp
    DetailVue --> ResearchFlow
    DetailVue --> AssistantChat
    DetailVue --> StocksRouter

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [frontend/src/views/Stocks/Detail.vue:1-135](), [frontend/src/views/Stocks/components/ResearchFlow.vue:1-30]()

---

## Component Architecture and Data Flow

The `Detail.vue` component coordinates reactive state fetching on mount via parallel asynchronous calls to `stocksApi`, `analysisApi`, and `stockSyncApi`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        MountHook["onMounted Lifecycle<br/>frontend/src/views/Stocks/Detail.vue"]
        FetchQuote["fetchQuote()<br/>app/routers/stocks.py"]
        FetchFund["fetchFundamentals()<br/>app/routers/stocks.py"]
        FetchKline["fetchKline()<br/>app/routers/stocks.py"]
        FetchNews["fetchNews()<br/>app/routers/stocks.py"]
        FetchAnalysis["fetchLatestAnalysis()<br/>app/routers/analysis.py"]
    end

    MountHook --> FetchQuote
    MountHook --> FetchFund
    MountHook --> FetchKline
    MountHook --> FetchNews
    MountHook --> FetchAnalysis

    FetchQuote --> QuoteState["quote (reactive)"]
    FetchFund --> FundState["basics (reactive)"]
    FetchKline --> KlineState["klineValues (reactive)"]
    FetchNews --> NewsState["newsItems (ref)"]
    FetchAnalysis --> AnalysisState["lastAnalysis (ref)"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

**Lifecycle Management**:
- `onMounted`: Executes parallel fetch procedures for quotes, fundamentals, K-line data, news items, favorites status, and latest execution tasks [frontend/src/views/Stocks/Detail.vue:726-740](). Sets up a 30-second polling interval for real-time quote synchronization.
- `onUnmounted`: Clears active background timers [frontend/src/views/Stocks/Detail.vue:726-740]().

Sources: [frontend/src/views/Stocks/Detail.vue:726-740](), [frontend/src/api/stocks.ts:1-122]()

---

## Market Detection and Code Normalization

Backend and frontend layers normalize incoming parameters based on string patterns to select appropriate database collections or external SDK routes.

| Market Type | Code Pattern | Target Backend Handler / Service | Normalization Rule |
|-------------|--------------|----------------------------------|--------------------|
| A-Share | `^\d{6}$` | `app/routers/stocks.py` / `market_quotes` | Zero-padded to 6 digits |
| Hong Kong | `^\d{4,5}$` or `.HK$` | `ForeignStockService` / External APIs | Zero-padded to 5 digits, suffix stripped |
| US Stock | `^[A-Z]+$` | `ForeignStockService` / Yahoo Finance | Converted to uppercase |

Sources: [app/routers/stocks.py:31-64](), [frontend/src/utils/market.ts:46-59]()

---

## Real-Time Quotes and Synchronization

The quote card renders pricing data fetched from `/api/stocks/{code}/quote` [app/routers/stocks.py:66-212](). 

- **Auto-Refresh**: Polls the quote endpoint every 30,000 ms using `setInterval`.
- **Date Validation**: Compares `trade_date` with current system time using `isToday()` to determine if stale data warnings should appear.
- **Data Source Fallback**: Automatically redirects single-stock real-time requests from Tushare to AKShare if rate limits or connection failures occur [app/routers/stock_sync.py:122-524]().

Sources: [frontend/src/views/Stocks/Detail.vue:462-673](), [app/routers/stocks.py:66-212]()

---

## K-Line Chart and Research Flow Integration

### Interactive Candlestick Integration
The K-line sub-component renders historical OHLC parameters grouped across day, week, and month frequencies. Data is cached in MongoDB collection `stock_daily_quotes` and updated with real-time ticks during trading hours [app/routers/stocks.py:421-621]().

### Research Flow Component (`ResearchFlow.vue`)
The sticky research flow navigation bar (`frontend/src/views/Stocks/components/ResearchFlow.vue`) tracks multi-step analysis progression [frontend/src/views/Stocks/components/ResearchFlow.vue:87-104]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        FlowComp["ResearchFlow.vue<br/>frontend/src/views/Stocks/components/ResearchFlow.vue"]
        ScrollHandler["handleScroll()<br/>window.addEventListener"]
        StepEmitter["$emit('stepClick', step.key)"]
    end

    ScrollHandler --> FlowComp
    FlowComp --> IsStuck["isStuck (ref boolean)"]
    FlowComp --> StepEmitter

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [frontend/src/views/Stocks/Detail.vue:763-810](), [frontend/src/views/Stocks/components/ResearchFlow.vue:1-84]()

---

## Intelligent Assistant Interface (`AssistantChat.vue`)

The conversational section (`frontend/src/views/Stocks/components/AssistantChat.vue`) restricts context strictly to the active security symbol [frontend/src/views/Stocks/components/AssistantChat.vue:1-61]().

- **Context Locking**: Displays a pinned topic bar (`.header-topic-bar`) showing the current stock code and loaded module status [frontend/src/views/Stocks/components/AssistantChat.vue:11-16]().
- **Prompt Injection**: Handles external quick prompts passed down from `AssistantHero` via `fillPrompt()` [frontend/src/views/Stocks/components/AssistantChat.vue:113-128]().
- **Markdown Rendering**: Formats assistant responses using the project-wide `renderMarkdown()` utility [frontend/src/views/Stocks/components/AssistantChat.vue:34-65]().

Sources: [frontend/src/views/Stocks/components/AssistantChat.vue:1-130]()

---

## Fundamentals, News, and Analysis Results

- **Fundamentals**: Aggregated from `stock_basic_info` and `stock_financial_data`, featuring dynamic P/E and P/B calculations with real-time market-cap scaling [app/routers/stocks.py:215-418]().
- **News Aggregator**: Queries the `stock_news` MongoDB collection with an AKShare fallback sync mechanism if records are missing [app/routers/stocks.py:624-749]().
- **Reports Dialog**: Renders detailed markdown sections across 13+ sub-analyst categories inside an Element Plus modal window [frontend/src/views/Stocks/Detail.vue:143-169]().

Sources: [frontend/src/views/Stocks/Detail.vue:203-268](), [app/routers/stocks.py:215-749]()

---

# Page: Real-time Quotes and Synchronization

# Real-time Quotes and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/akshare_init.py](app/routers/akshare_init.py)
- [app/routers/baostock_init.py](app/routers/baostock_init.py)
- [app/routers/paper.py](app/routers/paper.py)
- [app/routers/stocks.py](app/routers/stocks.py)
- [app/routers/tushare_init.py](app/routers/tushare_init.py)
- [app/services/data_sources/akshare_adapter.py](app/services/data_sources/akshare_adapter.py)
- [app/services/data_sources/baostock_adapter.py](app/services/data_sources/baostock_adapter.py)
- [app/services/quotes_service.py](app/services/quotes_service.py)
- [app/services/trading_calendar_service.py](app/services/trading_calendar_service.py)
- [app/worker/akshare_sync_service.py](app/worker/akshare_sync_service.py)
- [app/worker/baostock_init_service.py](app/worker/baostock_init_service.py)
- [app/worker/baostock_sync_service.py](app/worker/baostock_sync_service.py)
- [app/worker/example_sdk_sync_service.py](app/worker/example_sdk_sync_service.py)
- [app/worker/tushare_sync_service.py](app/worker/tushare_sync_service.py)
- [cli/baostock_init.py](cli/baostock_init.py)
- [frontend/src/utils/market.ts](frontend/src/utils/market.ts)
- [tests/services/test_quotes_backfill.py](tests/services/test_quotes_backfill.py)
- [tests/services/test_quotes_ingestion_and_enrichment.py](tests/services/test_quotes_ingestion_and_enrichment.py)
- [tests/services/test_scheduler_quotes_job.py](tests/services/test_scheduler_quotes_job.py)
- [tests/services/test_screening_roe_field.py](tests/services/test_screening_roe_field.py)
- [tests/services/test_stop_gain_alert_service.py](tests/services/test_stop_gain_alert_service.py)
- [tests/test_enhanced_screening.py](tests/test_enhanced_screening.py)
- [tests/test_field_config_api.py](tests/test_field_config_api.py)
- [tests/test_industries_api.py](tests/test_industries_api.py)
- [tests/test_industry_screening_fix.py](tests/test_industry_screening_fix.py)
- [tests/test_quotes_sync_status.py](tests/test_quotes_sync_status.py)
- [tests/test_real_estate_api.py](tests/test_real_estate_api.py)
- [tests/test_screening_fields.py](tests/test_screening_fields.py)
- [tests/test_screening_fix.py](tests/test_screening_fix.py)
- [tests/test_trading_time_logic.py](tests/test_trading_time_logic.py)
- [tradingagents/core/engine/phase_executors/data_collection.py](tradingagents/core/engine/phase_executors/data_collection.py)

</details>



## Purpose and Scope

This document covers the real-time quote ingestion system that continuously fetches market data from external providers and stores it in MongoDB for display in the web interface. It details the `QuotesIngestionService` architecture, data source rotation strategies, rate limiting mechanisms, trading calendar integration, and manual synchronization features.

For historical data storage and batch operations, see [Historical and Financial Data Management](#9.3). For the frontend stock detail view that displays this data, see [Stock Detail View](#9.1).

---

## System Architecture

The real-time quotes system follows a scheduled ingestion pattern with intelligent data source rotation and fallback mechanisms to ensure high availability despite API rate limits.

### Quote Synchronization Flow

```mermaid
flowchart TB
    Scheduler["APScheduler<br/>Interval: 360s (6min)"]
    Service["QuotesIngestionService<br/>app/services/quotes_ingestion_service.py"]
    Calendar["TradingCalendarService<br/>app/services/trading_calendar_service.py"]
    TradingCheck{"_is_trading_time()<br/>9:30-15:30 weekdays"}
    RotationLogic["Data Source Rotation<br/>_get_next_source()"]
    
    subgraph "Data Sources (Priority Order)"
        Tushare["Tushare rt_k<br/>tradingagents/dataflows/providers/china/tushare.py"]
        AKEast["AKShare Eastmoney<br/>stock_zh_a_spot_em()"]
        AKSina["AKShare Sina<br/>stock_zh_a_spot()"]
    end
    
    RateLimitCheck{"Tushare Rate Limit<br/>Free: 2/hour<br/>Premium: No limit"}
    MongoDB[("MongoDB<br/>market_quotes collection")]
    StatusColl[("quotes_ingestion_status<br/>Sync metadata")]
    Frontend["Frontend Detail.vue<br/>Auto-refresh every 30s"]
    
    Scheduler --> Service
    Service --> Calendar
    Calendar --> TradingCheck
    Service --> TradingCheck
    TradingCheck -->|"Trading hours"| RotationLogic
    TradingCheck -->|"After hours"| SkipTask["Skip (keep last data)"]
    
    RotationLogic --> RateLimitCheck
    RateLimitCheck -->|"Can call"| Tushare
    RateLimitCheck -->|"Rate limited"| AKEast
    
    Tushare -->|"Success"| MongoDB
    Tushare -->|"Fail"| AKEast
    AKEast -->|"Success"| MongoDB
    AKEast -->|"Fail"| AKSina
    AKSina -->|"Success"| MongoDB
    
    Service --> StatusColl
    MongoDB --> Frontend
    StatusColl --> Frontend
```

Sources: [app/services/quotes_ingestion_service.py:1-703](), [app/services/trading_calendar_service.py:33-146](), [frontend/src/views/Stocks/Detail.vue:1-2500]()

---

## QuotesIngestionService and Trading Calendar

The core service responsible for scheduled quote ingestion with rotation and rate limiting relies on real-time trading day checks managed by `TradingCalendarService`.

### Initialization and Configuration

```mermaid
classDiagram
    class QuotesIngestionService {
        +str collection_name
        +str status_collection_name
        +ZoneInfo tz
        -bool _tushare_permission_checked
        -bool _tushare_has_premium
        -datetime _tushare_last_call_time
        -int _tushare_hourly_limit
        -deque _tushare_call_times
        -list _rotation_sources
        -int _rotation_index
        +ensure_indexes()
        +ingest_quotes_once()
        -_check_tushare_permission()
        -_can_call_tushare()
        -_get_next_source()
        -_is_trading_time()
    }
    
    class TradingCalendarService {
        +_fetch_last_trade_date()
        +_fetch_from_tushare()
        +_fetch_from_akshare()
        +_read_cache()
        +_write_cache()
    }
    
    class DataSourceManager {
        +List~DataSourceAdapter~ adapters
        +get_realtime_quotes()
    }
    
    class TushareProvider {
        +api pro_api
        +get_realtime_quotes_batch()
        +get_stock_quotes()
    }
    
    QuotesIngestionService --> TradingCalendarService
    QuotesIngestionService --> DataSourceManager
    DataSourceManager --> TushareProvider
```

**Key Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `QUOTES_INGEST_INTERVAL_SECONDS` | 360 (6 min) | Ingestion frequency |
| `QUOTES_ROTATION_ENABLED` | True | Enable source rotation |
| `_tushare_hourly_limit` | 2 | Free user rate limit |
| `_rotation_sources` | `["tushare", "akshare_eastmoney", "akshare_sina"]` | Rotation order |

Sources: [app/services/quotes_ingestion_service.py:16-85](), [app/services/trading_calendar_service.py:33-65]()

### Trading Time Detection and Calendar Integration

The service queries `TradingCalendarService` (`[app/services/trading_calendar_service.py:33-146]()`) to cache and verify active trading days in Redis under `trading_calendar:last_trade_date` with a 25-hour TTL. It only fetches quotes during trading hours plus a 30-minute buffer to capture closing prices:

```python
def _is_trading_time(self, now: Optional[datetime] = None) -> bool:
    """
    Trading hours:
    - Morning: 9:30-11:30
    - Afternoon: 13:00-15:00
    - Buffer: 15:00-15:30 (capture closing prices)
    - Weekdays only (Mon-Fri)
    """
```

Sources: [app/services/quotes_ingestion_service.py:315-342](), [app/services/trading_calendar_service.py:29-31]()

---

## Data Source Rotation Strategy

### Rotation Logic

The system rotates between three data sources to avoid rate limits and ensure high availability:

```mermaid
stateDiagram-v2
    [*] --> CheckRotationEnabled
    CheckRotationEnabled --> Tushare: Enabled
    CheckRotationEnabled --> DefaultTushare: Disabled
    
    Tushare --> CheckRateLimit: Index 0
    CheckRateLimit --> CallTushare: Can call
    CheckRateLimit --> AKEastmoney: Rate limited
    
    CallTushare --> RecordCall: Success
    CallTushare --> AKEastmoney: Fail
    
    AKEastmoney --> AKSina: Index 1, Fail
    AKEastmoney --> [*]: Success
    
    AKSina --> [*]: Index 2, Success/Fail
    
    RecordCall --> IncrementIndex
    IncrementIndex --> [*]
```

**Source Selection Algorithm:**

```python
def _get_next_source(self) -> Tuple[str, Optional[str]]:
    """
    Returns: (source_type, akshare_api)
    - Rotation index 0: ("tushare", None)
    - Rotation index 1: ("akshare", "eastmoney")
    - Rotation index 2: ("akshare", "sina")
    """
    current_source = self._rotation_sources[self._rotation_index]
    self._rotation_index = (self._rotation_index + 1) % len(self._rotation_sources)
```

Sources: [app/services/quotes_ingestion_service.py:289-314]()

### Tushare Rate Limiting

#### Permission Detection

The service automatically detects whether the user has Tushare premium access:

| User Type | Detection Method | Rate Limit | Behavior |
|-----------|------------------|------------|----------|
| **Premium** | `rt_k` API test returns data | None | High-frequency calls (5s interval possible) |
| **Free** | `rt_k` API permission error | 2 calls/hour | Rate-limited with queue tracking |

```python
def _check_tushare_permission(self) -> bool:
    """
    Test rt_k interface to detect premium status
    - Premium: Returns data
    - Free: Permission error or empty data
    """
```

Sources: [app/services/quotes_ingestion_service.py:207-253]()

#### Rate Limit Enforcement

For free users, the service maintains a sliding window of call timestamps:

```mermaid
sequenceDiagram
    participant Service as QuotesIngestionService
    participant Queue as _tushare_call_times<br/>(deque)
    participant Tushare as Tushare rt_k API
    
    Service->>Service: _can_call_tushare()
    Service->>Queue: Clean old timestamps (>1h)
    Service->>Queue: Check queue length
    
    alt Queue length < 2
        Service->>Tushare: Call rt_k API
        Tushare-->>Service: Quote data
        Service->>Queue: Append current timestamp
    else Queue length >= 2
        Service->>Service: Skip Tushare
        Service->>AKShareAdapter: Use fallback
    end
```

Sources: [app/services/quotes_ingestion_service.py:255-288]()

---

## Data Storage and Schema

### MongoDB Collection Structure

Quotes are stored in the `market_quotes` collection with the following schema:

```mermaid
erDiagram
    market_quotes {
        string code PK "6-digit stock code"
        string symbol "Same as code"
        float close "Current/closing price"
        float pct_chg "Change percent"
        float amount "Turnover amount (元)"
        float volume "Volume (股)"
        float open "Opening price"
        float high "Highest price"
        float low "Lowest price"
        float pre_close "Previous close"
        float turnover_rate "Turnover rate"
        float amplitude "Amplitude"
        string trade_date "YYYYMMDD or YYYY-MM-DD"
        datetime updated_at "Last update timestamp"
    }
    
    quotes_ingestion_status {
        string job PK "quotes_ingestion"
        datetime last_sync_time "Last sync timestamp"
        string last_sync_time_iso "ISO format"
        int interval_seconds "Sync interval"
        string data_source "Source used"
        bool success "Sync success"
        int records_count "Records updated"
        string error_message "Error if any"
    }
```

Sources: [app/services/quotes_ingestion_service.py:367-450]()

### Field Mappings and Unit Conversions

Different data sources use different units and field names. The system normalizes them:

| Field | Tushare | AKShare | Target Unit |
|-------|---------|---------|-------------|
| **Volume** | `vol` (手, 100股) | `成交量` (股 or 手) | 股 (shares) |
| **Amount** | `amount` (千元) | `成交额` (元 or 万元) | 元 (yuan) |
| **Price** | `close` | `最新价` | 元 (yuan) |
| **Percent** | `pct_chg` | `涨跌幅` | % |

Sources: [app/services/quotes_ingestion_service.py:367-450](), [tradingagents/dataflows/providers/china/tushare.py:352-510]()

### Code Normalization

Stock codes are normalized to 6-digit format:

```python
def _normalize_stock_code(code: str) -> str:
    """
    Normalize to 6-digit code:
    - sz000001 -> 000001
    - sh600036 -> 600036
    - 1 -> 000001
    """
    code_str = ''.join(filter(str.isdigit, code))
    return code_str.lstrip('0').zfill(6) if code_str else ""
```

Sources: [app/services/quotes_ingestion_service.py:48-85]()

---

## Frontend Integration

### Real-time Quote Display

The frontend automatically refreshes quotes from the `market_quotes` collection:

```mermaid
sequenceDiagram
    participant User
    participant DetailVue as Detail.vue
    participant API as /api/stocks/{code}/quote
    participant MongoDB as market_quotes
    participant Status as quotes_ingestion_status
    
    User->>DetailVue: Open stock detail page
    DetailVue->>API: fetchQuote()
    API->>MongoDB: Find quote by code
    API->>Status: Get sync status
    API-->>DetailVue: Quote data + sync metadata
    DetailVue->>DetailVue: Display price, change%
    
    loop Every 30 seconds
        DetailVue->>API: Auto-refresh
        API->>MongoDB: Find latest quote
        API-->>DetailVue: Updated quote
        DetailVue->>DetailVue: Update display
    end
```

Sources: [frontend/src/views/Stocks/Detail.vue:32-108](), [frontend/src/views/Stocks/Detail.vue:639-674]()

---

## Manual Synchronization

### Single Stock Synchronization

Users can manually trigger data synchronization for A-shares via the UI:

```mermaid
sequenceDiagram
    participant User
    participant SyncDialog as Sync Dialog
    participant API as /api/stock-sync/single
    participant TushareService as TushareSync or AKShareSync
    participant MongoDB as market_quotes + stock_daily_quotes
    
    User->>SyncDialog: Click "同步数据"
    SyncDialog->>User: Show sync options dialog
    User->>SyncDialog: Select sync types:<br/>✓ realtime<br/>✓ historical<br/>✓ financial
    User->>SyncDialog: Select data source<br/>(tushare/akshare)
    User->>SyncDialog: Set days (1-3650)
    
    SyncDialog->>API: POST sync request
    
    alt Sync Realtime
        API->>API: Auto-switch to AKShare<br/>(avoid Tushare single-stock limit)
        API->>TushareService: sync_realtime_quotes([symbol])
        TushareService->>MongoDB: Update market_quotes
    end
    
    alt Sync Historical
        API->>TushareService: sync_historical_data()
        TushareService->>MongoDB: Insert into stock_daily_quotes
        API->>API: _sync_latest_to_market_quotes()
        API->>MongoDB: Copy latest to market_quotes
    end
    
    API-->>SyncDialog: Success response
    SyncDialog->>SyncDialog: Refresh page data
```

Sources: [app/routers/stock_sync.py:122-296](), [frontend/src/api/stockSync.ts:1-100]()

### Data Source Auto-Switching

For single-stock real-time sync, the system automatically switches from Tushare to AKShare to avoid API restrictions:

```python
# Single stock realtime sync: auto-switch to AKShare
actual_data_source = request.data_source
if request.data_source == "tushare":
    logger.info("💡 单个股票实时行情同步，自动切换到 AKShare 数据源")
    actual_data_source = "akshare"
```

Sources: [app/routers/stock_sync.py:152-163]()

### Latest Data Promotion

After historical data sync, the latest record is automatically promoted to `market_quotes`:

```python
async def _sync_latest_to_market_quotes(symbol: str) -> None:
    """
    Copy latest record from stock_daily_quotes to market_quotes
    """
    latest_doc = await db.stock_daily_quotes.find_one(
        {"symbol": symbol6},
        sort=[("trade_date", -1)]
    )
    
    existing_quote = await db.market_quotes.find_one({"code": symbol6})
    
    if existing_quote and existing_quote.get("trade_date") >= latest_doc.get("trade_date"):
        return
    
    await db.market_quotes.update_one(
        {"code": symbol6},
        {"$set": quote_data},
        upsert=True
    )
```

Sources: [app/routers/stock_sync.py:25-99]()

---

## Sync Status Monitoring

### Status Collection Schema

The `quotes_ingestion_status` collection tracks sync metadata:

```javascript
{
  "job": "quotes_ingestion",
  "last_sync_time": ISODate("2025-01-14T07:06:00.000Z"),
  "last_sync_time_iso": "2025-01-14T15:06:00+08:00",
  "success": true,
  "data_source": "tushare",
  "records_count": 5440,
  "interval_seconds": 360,
  "error_message": null,
  "updated_at": ISODate("2025-01-14T07:06:05.000Z")
}
```

Sources: [app/services/quotes_ingestion_service.py:139-205]()

---

## Error Handling and Resilience

### Fallback Chain

```mermaid
graph LR
    Start["ingest_quotes_once()"]
    Try1["Try Tushare rt_k"]
    Try2["Try AKShare Eastmoney"]
    Try3["Try AKShare Sina"]
    RecordError["Record error in status"]
    KeepLast["Keep last successful data"]
    
    Start --> Try1
    Try1 -->|Success| End1["Store + Record status"]
    Try1 -->|Fail/Rate Limited| Try2
    Try2 -->|Success| End2["Store + Record status"]
    Try2 -->|Fail| Try3
    Try3 -->|Success| End3["Store + Record status"]
    Try3 -->|Fail| RecordError
    RecordError --> KeepLast
```

Sources: [app/services/quotes_ingestion_service.py:452-703]()

---

## Performance Considerations

### Bulk Upsert Optimization

The service uses MongoDB's `bulk_write` with upsert operations for efficiency:

```python
async def _bulk_upsert(self, quotes_map: Dict[str, Dict], trade_date: str):
    ops = []
    for code, q in quotes_map.items():
        ops.append(UpdateOne(
            {"code": code6},
            {"$set": {
                "code": code6,
                "close": q.get("close"),
                "updated_at": datetime.now(self.tz)
            }},
            upsert=True
        ))
    result = await collection.bulk_write(ops, ordered=False)
```

Sources: [app/services/quotes_ingestion_service.py:367-450]()

---

# Page: Historical and Financial Data Management

# Historical and Financial Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/services/basics_sync/utils.py](app/services/basics_sync/utils.py)
- [app/services/data_sources/tushare_adapter.py](app/services/data_sources/tushare_adapter.py)
- [app/services/financial_data_service.py](app/services/financial_data_service.py)
- [app/services/historical_data_service.py](app/services/historical_data_service.py)
- [app/utils/thread_safe_db.py](app/utils/thread_safe_db.py)
- [app/worker/financial_data_sync_service.py](app/worker/financial_data_sync_service.py)
- [core/tools/implementations/market/china_market_overview.py](core/tools/implementations/market/china_market_overview.py)
- [core/tools/implementations/market/index_market_tools.py](core/tools/implementations/market/index_market_tools.py)
- [core/tools/index_tools.py](core/tools/index_tools.py)
- [tests/analyze_akshare_data.py](tests/analyze_akshare_data.py)
- [tests/check_key_metrics.py](tests/check_key_metrics.py)
- [tests/test_akshare_financial_data_service.py](tests/test_akshare_financial_data_service.py)
- [tradingagents/dataflows/data_completeness_checker.py](tradingagents/dataflows/data_completeness_checker.py)

</details>



## Purpose and Scope

This document details the architecture and implementation of the historical and financial data management subsystems in `TradingAgents-CN`. These subsystems provide robust multi-source data acquisition, standardization, multi-period synchronization, persistence, and completeness verification for equities (A-shares, Hong Kong, and US markets).

Specifically, this page covers:
- **`HistoricalDataService`**: Central service for daily, weekly, and monthly OHLCV quotes persistence, unit conversion, and indexing.
- **`FinancialDataService`**: Unified storage and querying of financial statements, balance sheets, income statements, and derived valuation metrics.
- **`FinancialDataSyncService`**: Multi-source background synchronization worker coordinating Tushare, AKShare, and BaoStock.
- **`DataCompletenessChecker`**: Automated integrity verification ensuring date coverage and latest trading day freshness.

For real-time quote streaming and synchronization, see [Real-time Quotes and Synchronization](#9.2). For configuration options, see [Data Source Configuration](#7.3).

**Sources:** [app/services/historical_data_service.py:1-45](), [app/services/financial_data_service.py:1-40](), [app/worker/financial_data_sync_service.py:51-88](), [tradingagents/dataflows/data_completeness_checker.py:15-58]()

---

## Historical Data Management (`HistoricalDataService`)

### Architecture and Data Flow

The `HistoricalDataService` manages OHLCV historical time-series data across various data adapters and stores them in MongoDB.

```mermaid
graph TB
    subgraph "Providers"
        Tushare["TushareProvider<br/>tradingagents/dataflows/providers/china/tushare.py"]
        AKShare["AKShareAdapter<br/>app/services/data_sources/akshare_adapter.py"]
        BaoStock["BaoStockAdapter<br/>app/services/data_sources/baostock_adapter.py"]
    end
    
    subgraph "Core Service"
        HDS["HistoricalDataService<br/>app/services/historical_data_service.py"]
    end
    
    subgraph "Storage"
        Mongo["MongoDB<br/>Collection: stock_daily_quotes"]
    end
    
    Tushare --> HDS
    AKShare --> HDS
    BaoStock --> HDS
    HDS --> Mongo
```

**Sources:** [app/services/historical_data_service.py:18-45]()

### Save Operation and Unit Standardization

When saving historical data, `HistoricalDataService` standardizes units and handles market-specific attributes (such as `pre_close` for HK/US markets) using vectorized DataFrame operations before bulk upserting into MongoDB.

```mermaid
sequenceDiagram
    participant Caller
    participant HDS as HistoricalDataService
    participant DB as MongoDB

    Caller->>HDS: save_historical_data(symbol, data, data_source, market)
    HDS->>HDS: Vectorized Unit Conversion (Tushare: amount * 1000, volume * 100)
    HDS->>HDS: Generate pre_close via shift(1) for HK/US markets
    loop Batch processing (200 records per batch)
        HDS->>HDS: _standardize_record()
        HDS->>DB: bulk_write(ReplaceOne with upsert=True)
        DB-->>HDS: BulkWriteResult
    end
    HDS-->>Caller: Saved count
```

**Sources:** [app/services/historical_data_service.py:81-192]()

---

## Financial Data Management (`FinancialDataService`)

### Core Service and Collections

The `FinancialDataService` class (`[app/services/financial_data_service.py:18-40]()`) manages two primary MongoDB collections:
1. **`stock_financial_data`**: Stores full financial statement snapshots keyed by `symbol`, `report_period`, and `data_source`.
2. **`stock_financial_periods`**: Stores period-expanded normalized financial indicators for fast downstream skill runtime querying (`[app/services/financial_data_service.py:21-25]()`).

### Indexing Strategy

To guarantee fast `upsert` and multi-source resolution, `FinancialDataService` creates compound unique indexes upon initialization:

```mermaid
graph LR
    subgraph "stock_financial_data Indexes"
        Idx1["symbol + report_period + data_source<br/>(Unique)"]
        Idx2["symbol + report_period DESC"]
    end
    
    subgraph "stock_financial_periods Indexes"
        Idx3["symbol + source + report_period DESC + ann_date DESC"]
        Idx4["code + source + report_period DESC"]
    end
    
    Idx1 --> P1["Upsert Deduplication"]
    Idx3 --> P2["Period-based Factor Queries"]
```

**Sources:** [app/services/financial_data_service.py:42-99]()

---

## Multi-Period Synchronization (`FinancialDataSyncService`)

### Worker Architecture

The `FinancialDataSyncService` (`[app/worker/financial_data_sync_service.py:51-76]()`) orchestrates parallel synchronization across multiple providers (Tushare, AKShare, BaoStock) using a unified thread pool service (`[app/worker/financial_data_sync_service.py:127-170]()`).

```mermaid
graph TB
    subgraph "Scheduler / API Trigger"
        Scheduler["FinancialDataSyncService<br/>app/worker/financial_data_sync_service.py"]
    end
    
    subgraph "ThreadPool Orchestrator"
        TP["UnifiedThreadPoolSyncService<br/>app/worker/unified_thread_pool_sync_service.py"]
    end
    
    subgraph "Providers"
        TS["Tushare Provider"]
        AK["AKShare Provider"]
        BS["BaoStock Provider"]
    end
    
    subgraph "Persistence"
        FDS["FinancialDataService<br/>app/services/financial_data_service.py"]
        Mongo["MongoDB Collections"]
    end
    
    Scheduler --> TP
    TP --> TS
    TP --> AK
    TP --> BS
    TS --> FDS
    AK --> FDS
    BS --> FDS
    FDS --> Mongo
```

**Sources:** [app/worker/financial_data_sync_service.py:51-185]()

---

## Data Completeness and Quality Checks (`DataCompletenessChecker`)

### Verification Workflow

The `DataCompletenessChecker` (`[tradingagents/dataflows/data_completeness_checker.py:15-58]()`) ensures historical datasets contain required ranges, include the latest trading day, and lack critical gaps.

```mermaid
graph TD
    Input["Input: Symbol, Data String, Date Range"] --> CheckEmpty["1. Validate Non-Empty & Error Flags"]
    CheckEmpty --> ParseDF["2. Parse to Pandas DataFrame"]
    ParseDF --> FindDateCol["3. Detect Date / trade_date Column"]
    FindDateCol --> CalcMetrics["4. Compute Completeness Ratio & Missing Days"]
    CalcMetrics --> CheckLatest["5. Verify Latest Trading Date against Market Calendar"]
    CheckLatest --> Decision{Is Complete?}
    Decision -- Yes --> Success["Return True, Success Message, Details"]
    Decision -- No --> Failure["Return False, Warning with Missing Gaps"]
```

**Sources:** [tradingagents/dataflows/data_completeness_checker.py:21-152]()

---

## Summary of Storage Collections and Models

| Collection Name | Primary Key / Unique Index | Purpose |
|-----------------|---------------------------|---------|
| `stock_daily_quotes` | `symbol` + `trade_date` + `data_source` + `period` | OHLCV historical time-series storage (`[app/services/historical_data_service.py:56-62]()`) |
| `stock_financial_data` | `symbol` + `report_period` + `data_source` | Raw & standardized financial statements (`[app/services/financial_data_service.py:50-54]()`) |
| `stock_financial_periods` | `symbol` + `source` + `report_period` + `ann_date` | Period-expanded financial metrics (`[app/services/financial_data_service.py:76-80]()`) |

**Sources:** [app/services/historical_data_service.py:56-62](), [app/services/financial_data_service.py:50-80]()

---

# Page: News and Sentiment Analysis

# News and Sentiment Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/financial_data.py](app/routers/financial_data.py)
- [app/routers/internal_messages.py](app/routers/internal_messages.py)
- [app/routers/multi_market_stocks.py](app/routers/multi_market_stocks.py)
- [app/routers/multi_period_sync.py](app/routers/multi_period_sync.py)
- [app/routers/news_data.py](app/routers/news_data.py)
- [app/routers/stock_data.py](app/routers/stock_data.py)
- [app/services/internal_message_service.py](app/services/internal_message_service.py)
- [app/services/news_data_service.py](app/services/news_data_service.py)
- [app/worker/news_data_sync_service.py](app/worker/news_data_sync_service.py)
- [core/tools/implementations/fundamentals/stock_fundamentals.py](core/tools/implementations/fundamentals/stock_fundamentals.py)
- [core/tools/implementations/market/stock_market_data.py](core/tools/implementations/market/stock_market_data.py)
- [core/tools/implementations/news/stock_news.py](core/tools/implementations/news/stock_news.py)
- [core/tools/implementations/social/stock_sentiment.py](core/tools/implementations/social/stock_sentiment.py)
- [tests/e2e/test_e2e_pledge.py](tests/e2e/test_e2e_pledge.py)
- [tests/test_akshare_hk.py](tests/test_akshare_hk.py)
- [tests/test_amplitude_api.py](tests/test_amplitude_api.py)
- [tests/test_market_analyst_lookback.py](tests/test_market_analyst_lookback.py)
- [tests/test_news_filtering.py](tests/test_news_filtering.py)
- [tradingagents/agents/utils/agent_utils.py](tradingagents/agents/utils/agent_utils.py)
- [tradingagents/dataflows/data_source_manager.py](tradingagents/dataflows/data_source_manager.py)
- [tradingagents/dataflows/interface.py](tradingagents/dataflows/interface.py)
- [tradingagents/dataflows/news/realtime_news.py](tradingagents/dataflows/news/realtime_news.py)
- [tradingagents/dataflows/providers/china/akshare.py](tradingagents/dataflows/providers/china/akshare.py)
- [tradingagents/dataflows/providers/china/baostock.py](tradingagents/dataflows/providers/china/baostock.py)
- [tradingagents/dataflows/providers/china/tushare.py](tradingagents/dataflows/providers/china/tushare.py)
- [tradingagents/dataflows/providers/us/alpha_vantage_news.py](tradingagents/dataflows/providers/us/alpha_vantage_news.py)
- [tradingagents/utils/enhanced_news_filter.py](tradingagents/utils/enhanced_news_filter.py)
- [tradingagents/utils/news_filter.py](tradingagents/utils/news_filter.py)
- [tradingagents/utils/news_filter_integration.py](tradingagents/utils/news_filter_integration.py)
- [utils/update_data_source_references.py](utils/update_data_source_references.py)

</details>



This page details the news data service, synchronization workers, realtime news aggregators, relevance filtering pipelines, internal messaging, and sentiment analysis tools within TradingAgents-CN. The platform unifies multi-source financial news (A-share, HK, US) and social media discussions to feed downstream agent workflows and trading decisions.

---

## 1. News Data Service and Storage

The news persistence layer is managed by `NewsDataService` in `app/services/news_data_service.py`, which interacts with the MongoDB `stock_news` collection. It ensures data deduplication, indexing, and flexible querying.

### Storage Architecture and Indexes

`NewsDataService` implements an automatic index creation routine `_ensure_indexes()` to optimize time-series queries and symbol-based lookups [app/services/news_data_service.py:87-138]():
- **Unique Constraint (`url_title_time_unique`)**: Compound index on `url`, `title`, and `publish_time` to prevent duplicate record insertion [app/services/news_data_service.py:96-101]().
- **Symbol Indexes (`symbol_index`, `symbols_index`)**: Enables rapid retrieval of news affecting specific tickers [app/services/news_data_service.py:104-107]().
- **Time and Metadata Indexes**: Descending indexes on `publish_time`, `data_source`, `category`, `sentiment`, and `importance` [app/services/news_data_service.py:109-131]().

```mermaid
graph TB
    subgraph "News Data Persistence"
        NewsSvc["NewsDataService<br/>app/services/news_data_service.py"]
        Collection["MongoDB Collection<br/>stock_news"]
        IndexCheck["_ensure_indexes()<br/>app/services/news_data_service.py:87"]
    end
    
    subgraph "Query Parameters"
        QueryParams["NewsQueryParams<br/>app/services/news_data_service.py:41"]
        NewsStats["NewsStats<br/>app/services/news_data_service.py:58"]
    end

    NewsSvc --> IndexCheck
    IndexCheck --> Collection
    NewsSvc --> QueryParams
    NewsSvc --> NewsStats
```
Sources: [app/services/news_data_service.py:41-145]()

---

## 2. Realtime News Aggregator and Unified News Tool

Stock news retrieval is handled by unified tools that automatically recognize asset classes (A-shares, Hong Kong stocks, US stocks) and query appropriate upstream sources according to priority configurations [core/tools/implementations/news/stock_news.py:1-15]().

### News Aggregation Pipeline

```mermaid
graph TB
    subgraph "Tool Entrypoint"
        StockNewsTool["Unified Stock News Tool<br/>core/tools/implementations/news/stock_news.py"]
    end
    
    subgraph "Market Routing"
        Normalize["_normalize_a_share_symbol()<br/>core/tools/implementations/news/stock_news.py:200"]
        WindowBuilder["_build_a_share_news_window()<br/>core/tools/implementations/news/stock_news.py:188"]
    end
    
    subgraph "Upstream Providers"
        TushareLive["Tushare Live Sources<br/>sina, eastmoney, 10jqka, cls"]
        AKShareLive["AKShare Provider<br/>tradingagents/dataflows/providers/china/akshare.py"]
        FinnhubNews["Finnhub & Google News<br/>tradingagents/dataflows/interface.py"]
    end

    StockNewsTool --> Normalize
    Normalize --> WindowBuilder
    WindowBuilder --> TushareLive
    WindowBuilder --> AKShareLive
    WindowBuilder --> FinnhubNews
```

- **Time Windows**: Default lookback windows for A-share news span 7 natural days prior to the analysis date (`A_SHARE_NEWS_LOOKBACK_DAYS = 7`) [core/tools/implementations/news/stock_news.py:25-197]().
- **Source Fallbacks**: Combines high-tier professional sources (`tushare`) with free community scrapers (`akshare`, `google`, `finnhub`) [core/tools/implementations/news/stock_news.py:34-41]().

Sources: [core/tools/implementations/news/stock_news.py:1-198], [tradingagents/dataflows/interface.py:1-25]()

---

## 3. Relevance Filtering and Quality Assessment

Raw news streams undergo filtering via heuristic rules and NLP models to eliminate noise and score relevance to specific equities [tests/test_news_filtering.py:14-75]().

### Filtering Stages

```mermaid
graph LR
    subgraph "Raw News Stream"
        RawInput["Raw DataFrame<br/>News & Content"]
    end
    
    subgraph "Basic Filter"
        NewsFilter["NewsFilter<br/>tradingagents/utils/news_filter.py"]
        RuleScoring["Keyword Matching & Timeliness"]
    end
    
    subgraph "Enhanced Filter"
        EnhancedFilter["EnhancedNewsFilter<br/>tradingagents/utils/enhanced_news_filter.py"]
        Semantic["Semantic & Sentiment Scoring"]
    end
    
    subgraph "Output"
        ScoredNews["Filtered & Scored DataFrame<br/>relevance_score >= threshold"]
    end

    RawInput --> NewsFilter
    NewsFilter --> RuleScoring
    RuleScoring --> EnhancedFilter
    EnhancedFilter --> Semantic
    Semantic --> ScoredNews
```

- **Basic Filter**: Evaluates direct event keywords (e.g., earnings, restructuring, dividends) and broad market context terms [core/tools/implementations/news/stock_news.py:68-120]().
- **Enhanced Filter**: Combines rule-based scores with semantic similarity, classification scores, and sentiment polarity [tests/test_news_filtering.py:78-135]().

Sources: [tests/test_news_filtering.py:14-135](), [tradingagents/utils/news_filter.py:1-50]()

---

## 4. Sentiment Analysis Tools and Social Media Integration

Market sentiment and public opinion are parsed through dedicated tools that integrate social platform messaging and specialized sentiment classifiers [core/tools/implementations/social/stock_sentiment.py:18-50]().

### Sentiment Processing Workflow

```mermaid
graph TB
    subgraph "Tool Invocation"
        SentimentTool["get_stock_sentiment_unified()<br/>core/tools/implementations/social/stock_sentiment.py:36"]
    end
    
    subgraph "Data Store"
        SocialCollection["MongoDB Collection<br/>social_media_messages"]
    end
    
    subgraph "Metrics Calculation"
        SentimentCounts["Sentiment Counts<br/>positive / negative / neutral"]
        PlatformStats["Platform Breakdown<br/>xueqiu, eastmoney, etc."]
        Engagement["Engagement Rates & Influence Scores"]
    end

    SentimentTool --> SocialCollection
    SocialCollection --> SentimentCounts
    SocialCollection --> PlatformStats
    SocialCollection --> Engagement
```

- **Social Media Collection**: Queries `social_media_messages` for user-uploaded or synchronized posts over a rolling 7-day window [core/tools/implementations/social/stock_sentiment.py:82-95]().
- **Engagement Analytics**: Aggregates view counts, likes, shares, comments, and author influence scores (`influence_score > 50`) to construct a comprehensive social sentiment profile [core/tools/implementations/social/stock_sentiment.py:114-149]().

Sources: [core/tools/implementations/social/stock_sentiment.py:18-163]()

---

## 5. Integration with Agent Workflow

Filtered news and sentiment data are bound to LLM tools and consumed by the `NewsAnalyst` agent within the core analysis engine [tradingagents/agents/utils/agent_utils.py:60-152]().

```mermaid
graph TB
    subgraph "Data & Filtering Layer"
        NewsSvc["NewsDataService"]
        Filter["EnhancedNewsFilter"]
    end
    
    subgraph "Toolkit Layer"
        ToolkitNews["Toolkit.get_finnhub_news()<br/>tradingagents/agents/utils/agent_utils.py:78"]
        ToolkitSentiment["Toolkit.get_chinese_social_sentiment()<br/>tradingagents/agents/utils/agent_utils.py:132"]
    end
    
    subgraph "Agent Layer"
        NewsAnalyst["NewsAnalyst Agent<br/>v2 Adapters"]
        TradingGraph["TradingAgentsGraph"]
    end

    NewsSvc --> Filter
    Filter --> ToolkitNews
    ToolkitNews --> NewsAnalyst
    ToolkitSentiment --> NewsAnalyst
    NewsAnalyst --> TradingGraph
```

Sources: [tradingagents/agents/utils/agent_utils.py:60-152](), [core/tools/implementations/social/stock_sentiment.py:18-35]()

---

# Page: Chinese Market Features

# Chinese Market Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/financial_data.py](app/routers/financial_data.py)
- [app/routers/internal_messages.py](app/routers/internal_messages.py)
- [app/routers/multi_market_stocks.py](app/routers/multi_market_stocks.py)
- [app/routers/multi_period_sync.py](app/routers/multi_period_sync.py)
- [app/routers/news_data.py](app/routers/news_data.py)
- [app/routers/stock_data.py](app/routers/stock_data.py)
- [app/services/internal_message_service.py](app/services/internal_message_service.py)
- [app/services/news_data_service.py](app/services/news_data_service.py)
- [app/worker/news_data_sync_service.py](app/worker/news_data_sync_service.py)
- [tradingagents/dataflows/data_source_manager.py](tradingagents/dataflows/data_source_manager.py)
- [tradingagents/dataflows/providers/china/akshare.py](tradingagents/dataflows/providers/china/akshare.py)
- [tradingagents/dataflows/providers/china/baostock.py](tradingagents/dataflows/providers/china/baostock.py)
- [tradingagents/dataflows/providers/china/tushare.py](tradingagents/dataflows/providers/china/tushare.py)

</details>



## Purpose and Scope

TradingAgents-CN provides robust, specialized integrations designed for Chinese domestic financial markets (A-shares and Hong Kong stocks), alongside general multi-market capabilities. This parent page outlines the architecture for market-specific data adapters, institutional synchronization channels (such as Tushare, AKShare, BaoStock, and miniQMT), multi-currency routing, and localization/compliance safeguards. 

For comprehensive technical details, implementation specifics, and advanced configurations, refer to the following child pages:
- For A-share conventions and provider specifics, see [A-Share Market Support](#10.1)
- For HK/US sync services and fallback mechanics, see [Hong Kong and US Stock Support](#10.2)
- For miniQMT adapter modes and local execution, see [QMT Integration](#10.3)
- For localization, sanitization, and term mapping, see [Localization and Compliance Terminology](#10.4)

---

## 1. Overview of Chinese Market Specialization

The platform handles mainland Chinese A-shares, Hong Kong equities, and cross-border assets by normalizing stock symbols, managing distinct exchange trading hours, and routing requests through a prioritized multi-source manager (`DataSourceManager`) [tradingagents/dataflows/data_source_manager.py:58-104](). 

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    A1["UserQuery: Analyze 600036 China Merchants Bank"]
    A2["UserQuery: Analyze 00700 Tencent Holdings"]
    end

    subgraph "CodeEntitySpace"
    B1["UnifiedStockService<br/>app/services/unified_stock_service.py"]
    B2["DataSourceManager<br/>tradingagents/dataflows/data_source_manager.py"]
    B3["TushareProvider<br/>tradingagents/dataflows/providers/china/tushare.py"]
    B4["AKShareProvider<br/>tradingagents/dataflows/providers/china/akshare.py"]
    B5["BaoStockProvider<br/>tradingagents/dataflows/providers/china/baostock.py"]
    end

    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> B3
    B2 --> B4
    B2 --> B5
```

**Sources:** [tradingagents/dataflows/data_source_manager.py:58-104](), [app/routers/multi_market_stocks.py:1-76]()

---

## 2. A-Share Market Support

A-share processing involves 6-digit code patterns, single-quarter financial derivation, sector/index tooling, and specialized connectors (`TushareProvider`, `AKShareProvider`, and `BaoStockProvider`). The system handles specific unit transformations (e.g., lots to shares, thousands to units) during data ingestion.

For detailed breakdowns of A-share conventions, historical/financial data sync, and rate-limiting strategies, see [A-Share Market Support](#10.1).

**Sources:** [tradingagents/dataflows/providers/china/tushare.py:44-181](), [tradingagents/dataflows/providers/china/baostock.py:17-40]()

---

## 3. Hong Kong and US Stock Support

Cross-border equities (such as Hong Kong stocks carrying `.HK` suffixes and US tickers) utilize dedicated multi-market API routing and fallback providers. The system resolves codes, maintains currency contexts (HKD, USD, CNY), and automatically computes missing reference fields like previous close prices.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    N1["MultiMarketQuery: HK or US Asset"]
    end

    subgraph "CodeEntitySpace"
    M1["multi_market_stocks.py router<br/>app/routers/multi_market_stocks.py"]
    M2["UnifiedStockService<br/>app/services/unified_stock_service.py"]
    M3["AKShareProvider<br/>tradingagents/dataflows/providers/china/akshare.py"]
    end

    N1 --> M1
    M1 --> M2
    M2 --> M3
```

For complete coverage of HK/US synchronization, name resolution, and fallback ordering, see [Hong Kong and US Stock Support](#10.2).

**Sources:** [app/routers/multi_market_stocks.py:1-76](), [tradingagents/dataflows/providers/china/akshare.py:20-40]()

---

## 4. QMT Integration

TradingAgents-CN integrates with miniQMT adapters to provide institutional-grade, low-latency market data and financial feeds directly from local quantitative trading terminals. Users can toggle between standard public APIs (like Tushare) and QMT modes depending on their operational setup.

For setup guides, execution workflows, and testing harnesses, see [QMT Integration](#10.3).

**Sources:** [tradingagents/dataflows/data_source_manager.py:58-185]()

---

## 5. Localization and Compliance Terminology

To comply with regional financial regulations and user interface conventions, the platform incorporates strict text sanitization rules, multi-currency handling (CNY, HKD, USD), and standardized recommendation terminology mapping (e.g., mapping raw LLM outputs to compliant phrasing for reports and internal messages).

For localization rules, sanitization patterns, and term mappings, see [Localization and Compliance Terminology](#10.4).

**Sources:** [app/services/internal_message_service.py:40-76](), [app/services/news_data_service.py:40-76]()

---

# Page: A-Share Market Support

# A-Share Market Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/knowledge/knowledge_data.py](core/knowledge/knowledge_data.py)
- [core/skill_runtime/data_access.py](core/skill_runtime/data_access.py)
- [core/tools/config.py](core/tools/config.py)
- [core/tools/external/local_data.py](core/tools/external/local_data.py)
- [core/tools/implementations/fundamentals/financial_tools.py](core/tools/implementations/fundamentals/financial_tools.py)
- [core/tools/implementations/legacy_bridge.py](core/tools/implementations/legacy_bridge.py)
- [core/tools/implementations/market/sector_market_tools.py](core/tools/implementations/market/sector_market_tools.py)
- [core/tools/implementations/market/technical_indicators.py](core/tools/implementations/market/technical_indicators.py)
- [core/tools/implementations/trade_review/market_snapshot.py](core/tools/implementations/trade_review/market_snapshot.py)
- [core/tools/sector_tools.py](core/tools/sector_tools.py)
- [tests/debug_baostock_fields.py](tests/debug_baostock_fields.py)
- [tests/debug_baostock_stock_list.py](tests/debug_baostock_stock_list.py)
- [tests/debug_test_execution.py](tests/debug_test_execution.py)
- [tests/debug_tool_binding_issue.py](tests/debug_tool_binding_issue.py)
- [tests/test_baostock_fixed.py](tests/test_baostock_fixed.py)
- [tests/test_baostock_quick.py](tests/test_baostock_quick.py)
- [tests/test_baostock_stock_filter.py](tests/test_baostock_stock_filter.py)
- [tests/test_baostock_valuation.py](tests/test_baostock_valuation.py)
- [tests/test_dashscope_quick_fix.py](tests/test_dashscope_quick_fix.py)
- [tests/test_data_config_cli.py](tests/test_data_config_cli.py)
- [tests/test_symbol_field_fix.py](tests/test_symbol_field_fix.py)
- [tests/test_tool_call_issue.py](tests/test_tool_call_issue.py)
- [tradingagents/dataflows/providers/us/yfinance.py](tradingagents/dataflows/providers/us/yfinance.py)

</details>



This document covers specialized support for Chinese A-share market (A股) data and analysis. The system provides automatic market detection, priority-based data source management with fallback, multi-level caching, single-quarter financial derivation, sector/index tooling, and specialized Tushare, AKShare, and BaoStock integration routines for over 5,000 A-share stocks.

For Hong Kong stock support, see [10.2](). For DashScope (Qwen) LLM integration, see [10.3](). For Chinese localization features, see [10.4]().

## Market Detection and Code Recognition

### Automatic Market Type Detection

The system automatically identifies A-share stocks by code patterns using `_detect_market_and_code()`:

**A-Share Market Detection**

Automatic A-share market type detection via stock code patterns

| Code Pattern | Market | Board Type | Example | Detection Logic |
|-------------|--------|------------|---------|-----------------|
| `^\d{6}$` | CN (A-share) | Main/SME/ChiNext | `000001`, `600036` | 6-digit numeric |
| `^60\d{4}$` | Shanghai | Main Board | `600036` (CMB) | Starts with 60 |
| `^68\d{4}$` | Shanghai | STAR Market | `688981` | Starts with 68 |
| `^00[0-1]\d{3}$` | Shenzhen | Main Board | `000001` (Ping An) | Starts with 000/001 |
| `^002\d{3}$` | Shenzhen | SME Board | `002475` | Starts with 002 |
| `^30\d{4}$` | Shenzhen | ChiNext | `300750` | Starts with 30 |

The detection logic in `_detect_market_and_code()` distinguishes A-shares from HK stocks (4-5 digits or `.HK` suffix) and US stocks (letter codes).

Sources: [app/routers/stocks.py:31-64](), [frontend/src/utils/market.ts:50-59]()

### Stock Code Normalization

**Code Standardization Pipeline**

Stock code normalization removes exchange prefixes and zero-pads to 6 digits

```mermaid
graph LR
    RawCode["Raw Input<br/>sz000001, 1, 600036.SH"] --> StripPrefix["Strip Exchange Prefix<br/>sz, sh, .SH, .SZ"]
    StripPrefix --> ExtractDigits["Extract Digits<br/>000001, 1, 600036"]
    ExtractDigits --> ZeroPad["Zero Pad to 6 Digits<br/>zfill(6)"]
    ZeroPad --> NormalizedCode["Normalized Code<br/>000001, 000001, 600036"]
```

Normalization is performed by:
- `_normalize_stock_code()` in `QuotesIngestionService` for real-time quotes
- `_zfill_code()` in stock API endpoints for REST requests
- Frontend utilities in `market.ts` for UI display

Sources: [app/services/quotes_ingestion_service.py:48-85](), [app/routers/stocks.py:21-28]()

## Data Source Management

### Priority-Based Provider System

**Data Source Priority and Fallback Chain**

Three-tier data source architecture with automatic failover

```mermaid
graph TB
    Request["Data Request<br/>symbol=000001"] --> PriorityCheck{"Check Source Priority"}
    
    PriorityCheck --> Tushare["TushareProvider<br/>Priority: 3 (Highest)<br/>Professional Data"]
    PriorityCheck --> AKShare["AKShareAdapter<br/>Priority: 2 (Medium)<br/>Free Alternative"]
    PriorityCheck --> BaoStock["BaoStockAdapter<br/>Priority: 1 (Lowest)<br/>Historical Backup"]
    
    Tushare --> TushareSuccess{"API Success?"}
    TushareSuccess -->|Yes| ReturnData["Return Standardized Data"]
    TushareSuccess -->|No - Rate Limit| AKShare
    TushareSuccess -->|No - API Error| AKShare
    
    AKShare --> AKShareSuccess{"API Success?"}
    AKShareSuccess -->|Yes| ReturnData
    AKShareSuccess -->|No| BaoStock
    
    BaoStock --> BaoStockSuccess{"API Success?"}
    BaoStockSuccess -->|Yes| ReturnData
    BaoStockSuccess -->|No| ErrorResponse["Return Error<br/>All Sources Failed"]
```

The `DataSourceManager` orchestrates the priority system and maintains connection state for each provider. Priority values are configurable via database configuration (see [7.3]()).

Sources: [app/services/data_sources/manager.py:26-36](), [tradingagents/dataflows/providers/china/tushare.py:25-35]()

### Tushare Provider Integration

**Tushare Connection and Token Management**

Two-tier token resolution with database priority over environment variables

The `TushareProvider` implements comprehensive Tushare Pro API integration with:

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| **Token Source** | Database → Environment → None | `_get_token_from_database()` |
| **Connection Management** | Sync and async methods | `connect_sync()`, `connect()` |
| **Rate Limiting** | Per-request throttling | Configured per API endpoint |
| **Data Standardization** | `standardize_*()` methods | Unified format conversion |

**Token Resolution Priority:**
1. MongoDB `system_configs` collection (highest - allows runtime updates)
2. `.env` file `TUSHARE_TOKEN` variable
3. Fallback to free/limited access (if API supports)

The provider logs the token source for transparency and supports automatic fallback if the primary token fails.

Sources: [tradingagents/dataflows/providers/china/tushare.py:40-173](), [app/services/data_source_adapters.py:22-57]()

**Tushare Data Type Coverage:**

| Data Type | Tushare Method | Caching TTL | Use Case |
|-----------|---------------|-------------|----------|
| Stock List | `stock_basic()` | 24 hours | Market scan, symbol validation |
| Daily Quotes | `daily()` | 1 hour | Historical price data |
| Real-time | `rt_k()` (Premium) | 5 minutes | Live market monitoring |
| Daily Basic | `daily_basic()` | 1 hour | PE, PB, market cap |
| Financials | `income()`, `balancesheet()`, `cashflow()` | 7 days | Fundamental analysis |
| News | `news()` (Premium) | 30 minutes | Sentiment analysis |

Sources: [tradingagents/dataflows/providers/china/tushare.py:265-283](), [tradingagents/dataflows/providers/china/tushare.py:352-413]()

### AKShare Provider Integration

**AKShare Data Source Strategy**

Dual-endpoint approach with Eastmoney and Sina fallback

The `AKShareAdapter` provides free, registration-free access to A-share data:

**Key Features:**
- **No API Key Required**: Open access without authentication
- **Dual Data Sources**: Eastmoney (primary) and Sina (backup)
- **Real-time Quotes**: `stock_zh_a_spot_em()` and `stock_zh_a_spot()`
- **Historical Data**: `stock_zh_a_hist()` with adjustments (qfq/hfq)

**Data Source Rotation Logic:**

The `get_realtime_quotes()` method accepts a `source` parameter:
- `"eastmoney"` (default): Uses `stock_zh_a_spot_em()` - Eastmoney real-time quotes
- `"sina"`: Uses `stock_zh_a_spot()` - Sina Finance quotes
- Automatic column name detection handles different response formats

**Unit Conversion Handling:**

AKShare returns financial data in different units than Tushare:
- Total market value: **万元 (10,000 yuan)** → Converted to **亿元 (100M yuan)** for consistency
- Volume: Varies by endpoint (手/股) → Standardized to 股 (shares)

Sources: [app/services/data_sources/akshare_adapter.py:35-113](), [app/services/data_sources/akshare_adapter.py:195-293]()

### BaoStock Provider Integration and Specifics

The `BaoStockAdapter` and underlying `baostock` library serve as robust historical backups and valuation checks for A-shares:

**Characteristics & Query Mechanics:**
- **Session Management**: Requires explicit `bs.login()` and `bs.logout()` wrapper cycles.
- **Stock List & Filters**: `bs.query_all_stock()` retrieves all symbols, where code rows are filtered by A-share exchange prefixes (`sh.60xxxx`, `sz.00xxxx`, etc.) and type codes (`1` for stock).
- **Valuation Data**: `bs.query_history_k_data_plus()` retrieves custom fields including `date,code,close,peTTM,pbMRQ,psTTM,pcfNcfTTM` using adjustflag `3`.

Sources: [tests/test_baostock_fixed.py:18-80](), [tests/test_baostock_valuation.py:18-87](), [tests/test_baostock_stock_filter.py:18-100]()

---

## Single-Quarter Derivation and Financial Periods

The system handles cumulative financial statement data typical in A-share disclosures (where quarterly reports aggregate from the beginning of the fiscal year) by normalizing and expanding financial snapshots into individual periodic records.

**Single-Quarter Expansion Flow (Code Entity Mapping)**

```mermaid
graph TD
    SnapshotDoc["Financial Snapshot Document<br/>core.skill_runtime.data_access.expand_financial_document_to_periods()"] --> ExtractStatements["Extract Sections<br/>income_statement, balance_sheet, cashflow_statement, financial_indicators"]
    ExtractStatements --> DetermineType["Determine Report Type<br/>core.skill_runtime.data_access._determine_report_type()<br/>(Annual vs Quarterly)"]
    DetermineType --> FlattenRecord["Flatten Financial Record<br/>core.skill_runtime.data_access._flatten_financial_period_record()"]
    FlattenRecord --> NormalizeFields["Extract and Map Fields<br/>revenue, net_income, roe, debt_to_assets"]
    NormalizeFields --> ReturnPeriods["Return List of Period Records<br/>stock_financial_periods"]
```

- **`expand_financial_document_to_periods()`**: Unpacks raw multi-statement dictionaries into distinct chronological quarters.
- **`_determine_report_type()`**: Inspects date strings (e.g. ending in `1231` as annual, others as quarterly).
- **`_flatten_financial_period_record()`**: Standardizes fields across various upstream provider schemas into unified keys (`revenue`, `net_profit`, `total_assets`, `roe`, etc.).

Sources: [core/skill_runtime/data_access.py:58-152](), [core/skill_runtime/data_access.py:155-163]()

---

## Sector and Index Tooling

A-share market analysis heavily relies on sector groupings and industry classifications, provided primarily through Tushare's THS ( 同花顺 ) index and sector member APIs.

**Sector & Index Tooling Cache Architecture (Code Entity Mapping)**

```mermaid
graph TB
    SectorRequest["Sector/Index Tool Call<br/>core.tools.sector_tools.get_stock_sector_info()"] --> ReadCache["Read MongoDB Sector Cache<br/>core.tools.sector_tools._read_sector_cache()<br/>Collection: ths_sector_cache"]
    ReadCache --> CacheHit{"Cache Valid?<br/>expires_at > now"}
    
    CacheHit -->|Yes| ReturnCached["Return DataFrame<br/>Cached Sector/Member Data"]
    CacheHit -->|No| FetchProvider["Call Tushare Provider<br/>_get_tushare_provider()<br/>get_ths_index_list() / get_ths_member()"]
    
    FetchProvider --> WriteCache["Write MongoDB Cache<br/>core.tools.sector_tools._write_sector_cache()<br/>TTL = 30 Days"]
    WriteCache --> ReturnCached
```

- **`ths_sector_cache`**: Persistent MongoDB collection caching sector lists, member components, and reverse stock-to-sector mappings with a 30-day TTL.
- **`get_stock_sector_info()`**: Queries industry classification and THS concept memberships for any A-share ticker.
- **Knowledge Integration**: `core/knowledge/knowledge_data.py` contains structural definitions for A-share sector systems (Industry type `N`, Concept type `S`, Regional type `R`), supporting LLM agents in targeting correct sector scopes.

Sources: [core/tools/sector_tools.py:20-126](), [core/tools/sector_tools.py:190-227](), [core/knowledge/knowledge_data.py:17-48]()

---

## Real-Time Quotes Ingestion

### Quotes Ingestion Service Architecture

**Automated Real-Time Quote Collection Pipeline**

Scheduled service with source rotation and rate limiting for 5,000+ A-share stocks

```mermaid
graph TB
    Scheduler["APScheduler<br/>Interval: 360s (6min)"] --> TradingTimeCheck{"is_trading_time()<br/>09:30-11:30<br/>13:00-15:30"}
    
    TradingTimeCheck -->|"Trading Hours"| SourceRotation["Source Rotation<br/>_get_next_source()"]
    TradingTimeCheck -->|"After Hours"| SkipTask["Skip Task<br/>Keep Last Close"]
    
    SourceRotation --> TushareCheck{"Tushare Limit Check<br/>_can_call_tushare()"}
    TushareCheck -->|"Allowed (Premium or < 2/hr)"| TushareRTK["TushareAdapter<br/>rt_k() - Batch API<br/>3*.SZ,6*.SH,0*.SZ,9*.BJ"]
    TushareCheck -->|"Rate Limited"| AKShareEM["AKShareAdapter<br/>stock_zh_a_spot_em()<br/>Eastmoney Endpoint"]
    
    SourceRotation --> AKShareEM
    SourceRotation --> AKShareSina["AKShareAdapter<br/>stock_zh_a_spot()<br/>Sina Finance Endpoint"]
    
    TushareRTK --> NormalizeCode["Normalize Stock Codes<br/>_normalize_stock_code()<br/>sz000001 -> 000001"]
    AKShareEM --> NormalizeCode
    AKShareSina --> NormalizeCode
    
    NormalizeCode --> BulkUpsert["Bulk Upsert to MongoDB<br/>market_quotes collection<br/>UpdateOne operations"]
    BulkUpsert --> RecordStatus["Record Sync Status<br/>quotes_ingestion_status<br/>Timestamp + Source"]
```

The `QuotesIngestionService` is the core component for real-time market data collection, running as a background task during trading hours.

Sources: [app/services/quotes_ingestion_service.py:16-26](), [app/services/quotes_ingestion_service.py:288-341]()

### Tushare Rate Limiting Strategy

**Tushare API Call Management**

Free vs Premium user detection with per-hour call tracking

The service implements intelligent Tushare rate limiting:

**Permission Detection:**
- `_check_tushare_permission()`: Tests `rt_k()` API access on startup
- Detects premium users (unlimited calls) vs free users (2 calls/hour)
- Caches detection result to avoid repeated permission checks

**Rate Limiting Logic:**
```
Free Users:
  - Track call timestamps in deque: _tushare_call_times
  - Maximum 2 calls per rolling 60-minute window
  - Auto-fallback to AKShare when limit reached

Premium Users:
  - No call limits
  - Uses 5-second interval (premium tier)
```

When Tushare is rate-limited, the system automatically switches to AKShare without data loss.

Sources: [app/services/quotes_ingestion_service.py:207-253](), [app/services/quotes_ingestion_service.py:255-288]()

### Source Rotation and Redundancy

**Three-Source Rotation Strategy**

Prevents single-point-of-failure by distributing load across providers

The service rotates between data sources to avoid over-reliance on any single provider:

**Rotation Sources (when `QUOTES_ROTATION_ENABLED=true`):**
1. `tushare` - Professional data, batch API
2. `akshare_eastmoney` - Eastmoney endpoint
3. `akshare_sina` - Sina Finance endpoint

**Rotation Logic:**
- `_rotation_index` increments after each call
- Loops through sources: `0 → 1 → 2 → 0`
- Each source gets 1/3 of total calls over time
- Reduces API rate limit risks
- Provides data source diversity for reliability

The rotation strategy is especially useful during high-volatility periods when API providers may experience load.

Sources: [app/services/quotes_ingestion_service.py:43-46](), [app/services/quotes_ingestion_service.py:289-313]()

### Data Collection and Storage

**Quote Data Pipeline to MongoDB**

Batch upsert operations with source tracking and timestamp management

The service collects and stores comprehensive quote data:

**Data Fields Stored in `market_quotes` Collection:**

| Field | Type | Source | Description |
|-------|------|--------|-------------|
| `code` | String (6-digit) | Normalized | Primary key |
| `symbol` | String | Same as code | Duplicate for compatibility |
| `close` | Float | API | Current/close price |
| `pct_chg` | Float | API | Change percentage |
| `amount` | Float | API | Trading volume (元) |
| `volume` | Float | API | Trading volume (股) |
| `open` | Float | API | Open price |
| `high` | Float | API | Day high |
| `low` | Float | API | Day low |
| `pre_close` | Float | Calculated | Previous close |
| `trade_date` | String | Current date | YYYYMMDD format |
| `updated_at` | DateTime | System | Last update timestamp |

**Batch Update Strategy:**
- Collects all quotes in memory first
- Uses `UpdateOne` operations with `upsert=True`
- Executes bulk write in single MongoDB operation
- Updates sync status in `quotes_ingestion_status` collection

Sources: [app/services/quotes_ingestion_service.py:367-406](), [app/services/quotes_ingestion_service.py:96-137]()

## Historical Data Synchronization

### Historical Data Service

**Multi-Source Historical Data Management**

Unified service for syncing and storing historical OHLCV data from all providers

The `HistoricalDataService` provides a unified interface for historical data management:

**Service Architecture:**

```mermaid
graph TB
    SyncRequest["Sync Request<br/>symbol, start_date, end_date"] --> SourceSelect{"Select Data Source"}
    
    SourceSelect --> TushareHist["TushareProvider<br/>daily()/pro_bar()<br/>Forward Adjustment (qfq)"]
    SourceSelect --> AKShareHist["AKShareAdapter<br/>stock_zh_a_hist()<br/>Adjustable (qfq/hfq)"]
    SourceSelect --> BaoStockHist["BaoStockAdapter<br/>query_history_k_data()<br/>Historical Only"]
    
    TushareHist --> UnitConvert["Unit Conversion<br/>Tushare: 千元 -> 元<br/>Tushare: 手 -> 股"]
    AKShareHist --> UnitConvert
    BaoStockHist --> UnitConvert
    
    UnitConvert --> AddPreClose["Add pre_close Field<br/>shift(1) for HK/US"]
    AddPreClose --> StandardizeDoc["Standardize Document<br/>_standardize_record()"]
    
    StandardizeDoc --> BulkWrite["Bulk Write with Retry<br/>200 records/batch<br/>5 retries, 3^n backoff"]
    BulkWrite --> UpdateCollection["stock_daily_quotes<br/>MongoDB Collection<br/>Unique: symbol+date+source+period"]
    
    UpdateCollection --> SyncToMarket["Sync Latest to market_quotes<br/>_sync_latest_to_market_quotes()"]
```

**Key Features:**
- Batch processing with 200 records per bulk write
- Retry mechanism with exponential backoff (3, 9, 27, 81 seconds)
- Automatic unit conversion (Tushare: 千元→元, 手→股)
- Pre-close calculation for HK/US stocks using `shift(1)`
- Unique constraint on `(symbol, trade_date, data_source, period)`

Sources: [app/services/historical_data_service.py:18-68](), [app/services/historical_data_service.py:70-191]()

### Data Synchronization Workflow

**Stock Sync API Flow**

Single and batch stock data synchronization with progress tracking

The `stock_sync` API endpoints provide manual and scheduled data synchronization:

**Single Stock Sync (`/api/stock-sync/single`):**

Synchronization options:
1. **Realtime Quotes** (`sync_realtime`): Updates current market prices
2. **Historical Data** (`sync_historical`): Downloads daily OHLCV data (configurable days)
3. **Financial Data** (`sync_financial`): Fetches balance sheet, income statement, cash flow
4. **Basic Info** (`sync_basic`): Updates stock name, industry, exchange info

**Data Source Auto-Selection:**
- Single stock realtime: Automatically switches from Tushare to AKShare (avoids rt_k batch API limitation)
- Historical/financial: Uses configured source (tushare/akshare/baostock)

**Sync Result Structure:**
```json
{
  "symbol": "000001",
  "realtime_sync": {"success": true, "data_source_used": "akshare"},
  "historical_sync": {"success": true, "records": 365},
  "financial_sync": {"success": true},
  "basic_sync": {"success": true}
}
```

Sources: [app/routers/stock_sync.py:122-207](), [app/routers/stock_sync.py:25-99]()

### Market Quotes Synchronization Logic

**Latest Historical to Real-Time Sync**

Prevents historical data from overwriting fresher real-time quotes

The `_sync_latest_to_market_quotes()` function intelligently updates `market_quotes` from `stock_daily_quotes`:

**Smart Update Logic:**
1. Fetch latest record from `stock_daily_quotes` (sorted by `trade_date` desc)
2. Check existing `market_quotes` record's `trade_date`
3. **Only update if historical date is newer** (prevents stale data overwrite)
4. If dates are equal, prefer existing real-time data

**Prevents Overwrite Scenarios:**
- Real-time ingestion runs at 14:57 (收盘价)
- Historical sync runs at 16:00 with same day data
- System detects equal dates and skips update
- Preserves more accurate close price from real-time source

This logic ensures the `market_quotes` collection always has the freshest available data, whether from real-time APIs or historical backfill.

Sources: [app/routers/stock_sync.py:25-99](), [app/services/historical_data_service.py:70-191]()

## Caching and Performance

### Multi-Tier Caching Architecture

**Three-Level Cache Hierarchy**

MongoDB (persistent) → Redis (session) → Memory (runtime) for optimal performance

The system implements a sophisticated caching strategy to minimize API calls and reduce latency:

| Cache Layer | Storage | TTL | Use Case | Implementation |
|-------------|---------|-----|----------|----------------|
| **Memory** | In-process | Process lifetime | Active data objects | Python dict, instance variables |
| **Redis** | In-memory DB | 5-30 minutes | Session data, progress | Redis with key expiry |
| **MongoDB** | Persistent DB | 1-24 hours | Historical data, quotes | Collections with indexes |
| **File System** | Disk | Variable | Results, logs | JSON/CSV files |

**Cache Hit Flow:**
1. Check memory cache first (nanoseconds)
2. If miss, check Redis (milliseconds)
3. If miss, check MongoDB (tens of milliseconds)
4. If miss, call external API (seconds)
5. Store result in all cache layers

Sources: [app/services/quotes_ingestion_service.py:1-26](), [app/services/historical_data_service.py:40-68]()

### MongoDB Caching Collections

**A-Share Data Collections**

Structured MongoDB collections optimized for A-share data queries

The system uses multiple MongoDB collections for A-share data caching:

| Collection Name | Purpose | Unique Index | TTL |
|----------------|---------|--------------|-----|
| `market_quotes` | Real-time/latest quotes | `code` | Updated every 6min during trading |
| `stock_daily_quotes` | Historical OHLCV | `(symbol, trade_date, data_source, period)` | Permanent |
| `stock_basic_info` | Stock metadata | `(code, source)` | 24 hours |
| `stock_financial_data` | Financial statements | `(symbol, report_period, data_source)` | 7 days |
| `stock_news` | News articles | `(url, title, publish_time)` | 30 days |
| `quotes_ingestion_status` | Sync status tracking | `job` | Updated per sync |

**Index Strategy:**
- Compound indexes on frequently queried fields (symbol+date)
- Descending index on trade_date for latest record queries
- Background index creation to avoid blocking writes

Sources: [app/services/historical_data_service.py:40-68](), [app/services/quotes_ingestion_service.py:87-94]()

### Cache Invalidation and Refresh

**Intelligent Cache Management**

Force refresh options and automatic expiry based on data staleness

The system provides multiple cache refresh strategies:

**Force Refresh Mechanisms:**
1. **API Parameter**: `force_refresh=true` query parameter in REST endpoints
2. **Sync Button**: Frontend "同步数据" button triggers immediate refresh
3. **Scheduled Sync**: Background jobs refresh stale data automatically

**Automatic Expiry Logic:**
- Real-time quotes: Expire after 5 minutes during trading hours
- Historical data: Never expires (immutable past data)
- Fundamentals: Expire after 24 hours (updates quarterly)
- News: Expire after 1 hour (frequent updates)

**Clear Cache Endpoint:**
The `/api/cache/clear` endpoint (referenced in frontend) clears all cache layers simultaneously, forcing fresh data retrieval on next request.

Sources: [frontend/src/views/Stocks/Detail.vue:603-637](), [app/routers/stocks.py:66-89]()

## Frontend Integration

### Stock Detail View (A-Share Features)

**A-Share Specific UI Components**

Feature differentiation between A-share, HK, and US stocks in frontend

The `Detail.vue` component provides A-share specific features that are **conditionally displayed**:

**A-Share Only Features (Hidden for HK/US):**
1. **"同步数据" (Sync Data) Button**: Manual data synchronization
   - Location: [frontend/src/views/Stocks/Detail.vue:14-22]()
   - Condition: `v-if="market !== 'HK' && market !== 'US'"`
   - Opens sync dialog with options for realtime/historical/financial/basic data

2. **Data Source Selection**: Tushare vs AKShare choice
   - Location: [frontend/src/views/Stocks/Detail.vue:334-339]()
   - Only shown for A-shares in sync dialog

3. **Amplitude Display**: Replaces volume ratio for A-shares
   - Calculation: `(high - low) / prev_close * 100%`
   - Location: [frontend/src/views/Stocks/Detail.vue:76-83]()

**Quote Data Display:**

The quote card shows real-time or cached data with staleness indicators:
- Date tags for non-today data (e.g., "10-28" in orange)
- Tooltips showing exact data dates
- Sync status footer with data source and update time

Sources: [frontend/src/views/Stocks/Detail.vue:1-107](), [frontend/src/views/Stocks/Detail.vue:313-354]()

### Favorites Management (A-Share Batch Operations)

**Batch Sync for A-Share Watchlists**

Multi-stock synchronization limited to A-share symbols

The favorites page provides A-share specific batch operations:

**A-Share Detection Logic:**
```typescript
selectedStocksAreAllAShares = computed(() => {
  return selectedStocks.value.every(stock => stock.market === 'A股')
})
```

**Conditional Batch Features:**
1. **"同步实时行情" Button**: Only shown if any A-shares exist
   - Syncs all A-share favorites' real-time quotes
   - Hidden entirely for watchlists with only HK/US stocks

2. **"批量同步数据" Button**: Only enabled when all selected are A-shares
   - Allows configurable days (1-3650)
   - Data source selection (Tushare/AKShare)
   - Progress tracking with success/error counts

**Individual Stock Actions:**
- "同步" button only displayed for A-share rows (`v-if="row.market === 'A股'"`)
- HK and US stocks show only "分析" and "移除" buttons

Sources: [frontend/src/views/Favorites/index.vue:73-91](), [frontend/src/views/Favorites/index.vue:187-195]()

### Market Type Utilities

**Frontend Market Detection**

TypeScript utilities for consistent market type handling

The `market.ts` utility provides client-side market detection:

**`getMarketByStockCode()` Logic:**
- 6 digits (`^\d{6}$`) → A股
- 1-5 digits OR `.HK` suffix → 港股
- Pure letters (`^[A-Z]+$`) → 美股

**`normalizeMarketForAnalysis()` Mapping:**
- Maps various board names to standard types
- Examples: "主板"/"创业板"/"科创板" → "A股"
- "沪市"/"深市"/"上交所"/"深交所" → "A股"

This ensures consistent market type representation across the frontend, aligning with backend detection logic.

Sources: [frontend/src/utils/market.ts:1-59](), [frontend/src/utils/__tests__/market.test.ts:1-20]()

## News and Sentiment Analysis

### Unified News Tool for A-Shares

**Multi-Source News Aggregation**

Automatic news source selection with database caching and AKShare fallback

The `UnifiedNewsAnalyzer` provides A-share news through:

**News Retrieval Flow for A-Shares:**

```mermaid
graph TB
    Request["get_stock_news_unified(stock_code)"] --> IdentifyType["_identify_stock_type()<br/>Regex: ^\d{6}$ → A股"]
    IdentifyType --> GetAShare["_get_a_share_news()"]
    
    GetAShare --> CheckDB["_get_news_from_database()<br/>Query: stock_news collection<br/>Symbol match + 30 days"]
    
    CheckDB --> DBHit{"News Found?"}
    DBHit -->|"Yes (Cached)"| FormatDB["Format Database News<br/>Title, Content, Sentiment"]
    DBHit -->|"No (Miss)"| SyncAKShare["_sync_news_from_akshare()<br/>stock_news_em() API"]
    
    SyncAKShare --> SaveDB["Save to MongoDB<br/>stock_news collection"]
    SaveDB --> FormatAPI["Format Fresh News"]
    
    FormatDB --> Return["Return Markdown Report<br/>Sentiment Icons (📈📉➖)<br/>Source + Timestamp"]
    FormatAPI --> Return
```

**A-Share News Sources (Priority Order):**
1. **MongoDB Cache**: 30-day rolling window, instant retrieval
2. **AKShare Sync**: `stock_news_em()` for latest news
3. **AKShare Announcements**: `stock_announcement_em()` for official notices

**Sentiment Classification:**
- Positive (📈): Growth, profits, expansion news
- Negative (📉): Losses, investigations, risks
- Neutral (➖): Routine announcements

Sources: [tradingagents/tools/unified_news_tool.py:26-65](), [tradingagents/tools/unified_news_tool.py:93-185]()

### News Data Service

**Centralized News Management**

MongoDB-based news storage with deduplication and sentiment tagging

The `NewsDataService` manages news lifecycle:

**Storage Schema (`stock_news` Collection):**

| Field | Type | Purpose |
|-------|------|---------|
| `symbol` | String | Primary stock code (6-digit) |
| `symbols` | Array | Related stocks for cross-stock news |
| `title` | String | News headline |
| `content` | String | Full article text |
| `url` | String | Source URL |
| `publish_time` | DateTime | Publication timestamp |
| `sentiment` | String | positive/negative/neutral |
| `category` | String | News type classification |
| `data_source` | String | akshare/tushare/manual |
| `updated_at` | DateTime | Last update time |

**Unique Constraint**: `(url, title, publish_time)` prevents duplicate news entries.

**Query Features:**
- Symbol-based filtering
- Time range queries
- Sentiment filtering
- Pagination support
- Full-text search on title/content

Sources: [app/services/news_data_service.py:78-137](), [app/services/news_data_service.py:140-189]()

## Error Handling and Resilience

### Fallback Mechanisms

The system implements multiple layers of fallback to ensure reliable data delivery:

1. **Cache Fallback**: Uses expired cache data when API fails
2. **Data Source Fallback**: Switches between Tushare, AKShare, and other sources
3. **Estimation Fallback**: Provides industry-average estimates when real data unavailable
4. **Mock Data Fallback**: Generates reasonable placeholder data for testing

### Rate Limiting and API Management

The `_wait_for_rate_limit()` method enforces API call intervals:
- Tushare: 0.5 seconds between calls
- AKShare: No explicit limit but respects server capacity
- Error retry logic with exponential backoff

### Data Validation

All incoming data passes through validation layers:
- Column existence verification
- Data type validation  
- Range checks for financial metrics
- Timestamp consistency checks

Sources: [tradingagents/dataflows/optimized_china_data.py:89-124](), [tradingagents/dataflows/tushare_adapter.py:149-189]()

## Configuration and Usage

### Environment Variables

| Variable | Purpose | Default | Required |
|----------|---------|---------|----------|
| `TUSHARE_TOKEN` | Tushare Pro API access | None | For Tushare data |
| `DEFAULT_CHINA_DATA_SOURCE` | Primary data source | `akshare` | No |
| `CHINA_DATA_CACHE_HOURS` | Cache expiry time | 24 | No |

### Basic Usage Example

```python
from tradingagents.dataflows.optimized_china_data import OptimizedChinaDataProvider

# Initialize provider
provider = OptimizedChinaDataProvider()

# Get stock data with caching
stock_data = provider.get_stock_data(
    symbol="000001", 
    start_date="2024-01-01", 
    end_date="2024-12-31"
)

# Get fundamentals with real financial metrics
fundamentals = provider.get_fundamentals_data(
    symbol="000001",
    force_refresh=False
)
```

### Integration with Analysis Workflow

The A-Share support integrates seamlessly with the multi-agent analysis system through the data toolkit interface, providing reliable Chinese market data to all analysis agents.

Sources: [tradingagents/dataflows/optimized_china_data.py:1-30](), [tests/test_real_volume_issue.py:24-93]()

---

# Page: Hong Kong and US Stock Support

# Hong Kong and US Stock Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/worker/hk_data_service.py](app/worker/hk_data_service.py)
- [app/worker/hk_sync_service.py](app/worker/hk_sync_service.py)
- [app/worker/us_data_service.py](app/worker/us_data_service.py)
- [app/worker/us_sync_service.py](app/worker/us_sync_service.py)
- [tests/quick_test_hk.py](tests/quick_test_hk.py)
- [tests/test_cli_hk.py](tests/test_cli_hk.py)
- [tests/test_enhanced_analysis_history.py](tests/test_enhanced_analysis_history.py)
- [tests/test_finnhub_connection.py](tests/test_finnhub_connection.py)
- [tests/test_finnhub_hk.py](tests/test_finnhub_hk.py)
- [tests/test_hk_improved.py](tests/test_hk_improved.py)
- [tests/test_hk_simple.py](tests/test_hk_simple.py)
- [tests/test_hk_simple_improved.py](tests/test_hk_simple_improved.py)
- [tests/test_hk_stock_functionality.py](tests/test_hk_stock_functionality.py)
- [tests/test_improved_hk_utils.py](tests/test_improved_hk_utils.py)
- [tests/test_openai_config_fix.py](tests/test_openai_config_fix.py)
- [tests/test_real_volume_issue.py](tests/test_real_volume_issue.py)
- [tests/test_tushare_integration.py](tests/test_tushare_integration.py)
- [tests/test_web_hk.py](tests/test_web_hk.py)

</details>



## Purpose and Scope

This page details the technical implementation of Hong Kong Stock Exchange (HKEX) and US stock market support within TradingAgents-CN. It covers multi-source data acquisition, code normalization, caching in MongoDB, provider routing hierarchies (AKShare, Yahoo Finance, Finnhub), synchronization workers (`HKDataService`, `USDataService`), and frontend integrations.

Sources: [app/worker/hk_data_service.py:1-193](), [app/worker/hk_sync_service.py:1-219]()

---

## Market Detection and Code Normalization

The system parses ticker symbols to identify whether a security belongs to the Hong Kong market, US market, Chinese A-share market, or others. Normalization ensures consistent internal representations (e.g., zero-padded 5-digit strings for HK stocks).

### Detection Logic & Patterns

- **Hong Kong Tickers**: Recognizes `.HK` suffixes, 4-digit codes, and 5-digit numeric strings (e.g., `0700.HK`, `0700`, `00700`).
- **US Tickers**: Recognizes alphabetic ticker symbols (e.g., `AAPL`, `MSFT`).

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserInput["User Input String<br/>'0700.HK' or 'AAPL'"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        StockUtils["StockUtils.get_market_info()<br/>tradingagents/utils/stock_utils.py"]
        DetectFunc["_detect_market_and_code()<br/>app/routers/stocks.py"]
        NormalizeHK["Normalize HK Ticker<br/>code.lstrip('0').zfill(5)"]
        NormalizeUS["Normalize US Ticker<br/>code.upper()"]
    end

    UserInput --> StockUtils
    UserInput --> DetectFunc
    StockUtils -->|Match .HK or digits| NormalizeHK
    StockUtils -->|Match alphabetic| NormalizeUS
    DetectFunc --> NormalizeHK
    DetectFunc --> NormalizeUS
```

Sources: [tests/test_hk_improved.py:12-47](), [tests/test_hk_stock_functionality.py:15-54]()

---

## Data Services and Caching Architecture

Foreign stocks (HK and US) use an on-demand retrieval strategy combined with MongoDB caching to prevent API rate limit exhaustion and reduce latency.

### `HKDataService` Implementation

The `HKDataService` class manages HK stock metadata and quotes by querying configured providers and caching results in MongoDB collections (`stock_basic_info_hk`).

```mermaid
sequenceDiagram
    participant Caller as "API Router / Agent"
    participant Service as "HKDataService<br/>app/worker/hk_data_service.py"
    participant Cache as "MongoDB Collection<br/>stock_basic_info_hk"
    participant Provider as "ImprovedHKStockProvider / HKStockProvider"

    Caller->>Service: get_stock_info(stock_code, source, force_refresh)
    Service->>Cache: Check valid cache (TTL default 24h)
    
    alt Cache Hit & Not Forced
        Cache-->>Service: Return cached document
        Service-->>Caller: Return normalized stock info
    else Cache Miss or force_refresh=True
        Service->>Provider: get_stock_info(stock_code)
        Provider-->>Service: Raw stock dict/metadata
        Service->>Service: _normalize_stock_info()
        Service->>Cache: update_one(upsert=True)
        Service-->>Caller: Return normalized stock info
    end
```

Sources: [app/worker/hk_data_service.py:36-179](), [app/worker/us_data_service.py:1-100]()

---

## Data Providers and Cascading Fallback

The system maintains distinct providers for Hong Kong and US equities, executing cascading fallbacks when a primary source fails or times out.

### Provider Matrix

| Market | Primary Provider | Fallback Provider | Key Methods |
|--------|------------------|-------------------|-------------|
| **Hong Kong** | `ImprovedHKStockProvider` (AKShare / Sina / Eastmoney) | `HKStockProvider` (Yahoo Finance) | `get_company_name()`, `get_stock_info()` |
| **US** | Yahoo Finance (`yfinance`) | Finnhub API | `get_stock_data_cached()`, `get_fundamentals()` |

### Provider Execution Flow

```mermaid
graph TB
    subgraph CodeEntitySpace ["Code Entity Space"]
        UnifiedInterface["get_hk_stock_data_unified()<br/>tradingagents/dataflows/interface.py"]
        GetSources["_get_enabled_hk_data_sources()"]
        ProviderAK["ImprovedHKStockProvider<br/>providers/hk/improved_hk.py"]
        ProviderYF["HKStockProvider<br/>providers/hk/hk_stock.py"]
        MongoCache["MongoDB Cache Layer"]
    end

    UnifiedInterface --> GetSources
    GetSources -->|"Priority 1: akshare"| ProviderAK
    ProviderAK -->|"Failure / Rate Limit"| ProviderYF
    ProviderAK -->|Success| MongoCache
    ProviderYF -->|Success| MongoCache
    MongoCache --> UnifiedInterface
```

Sources: [tests/test_hk_simple_improved.py:14-63](), [tests/test_improved_hk_utils.py:13-57]()

---

## Synchronization Workers

Background synchronization workers handle batch or selective refreshing of HK and US market information.

### `HKDataService` & `HKDataService` (Workers)

- **`HKDataService` (`app/worker/hk_data_service.py`)**: Implements `get_stock_info()` with automatic fallback across `yfinance` and `akshare` providers.
- **`HKSyncService` (`app/worker/hk_sync_service.py`)**: Manages batch synchronization of HK stock basic information using bulk upsert operations with compound keys `(code, source)`.

Sources: [app/worker/hk_data_service.py:36-192](), [app/worker/hk_sync_service.py:38-219]()

---

## API Endpoints and Frontend Integration

### FastAPI Endpoints

Foreign stock routes are served through `app/routers/stocks.py`, which delegates execution to `ForeignStockService`.

- `GET /api/stocks/{code}/quote`: Retrieves real-time or latest quotes for HK/US assets.
- `GET /api/stocks/{code}/fundamentals`: Fetches valuation metrics, PE/PB ratios, and descriptive metadata.
- `GET /api/stocks/{code}/kline`: Returns historical candlestick series partitioned by period (day, week, month, intraday).

Sources: [tests/test_web_hk.py:12-31]()

### Frontend Adaptations

The Vue 3 frontend (`frontend/src/views/Stocks/Detail.vue`) dynamically adjusts controls based on market type:
- Disables or hides bulk synchronization triggers for HK and US stocks where scheduled background sync is used instead of manual A-share synchronization workflows.
- Formats currency symbols correctly (`HK$` for Hong Kong, `$` for US, `¥` for A-shares).

Sources: [tests/test_web_hk.py:32-112]()

---

## Code Reference Map

| Component | File Path | Key Functions / Classes |
|-----------|-----------|-------------------------|
| HK Data Service (Worker) | `app/worker/hk_data_service.py` | `HKDataService`, `get_hk_data_service()` |
| HK Sync Service (Worker) | `app/worker/hk_sync_service.py` | `HKDataService._get_hk_stock_list_from_akshare()`, `sync_basic_info_from_source()` |
| Improved HK Provider | `tradingagents/dataflows/providers/hk/improved_hk.py` | `ImprovedHKStockProvider`, `get_company_name()` |
| HK Stock Interface | `tradingagents/dataflows/interface.py` | `get_hk_stock_data_unified()`, `_get_enabled_hk_data_sources()` |
| Stock Utils | `tradingagents/utils/stock_utils.py` | `StockUtils.get_market_info()` |
| Frontend Market Utils | `frontend/src/utils/market.ts` | `getMarketByStockCode()`, `normalizeMarketForAnalysis()` |

Sources: [app/worker/hk_data_service.py:1-193](), [app/worker/hk_sync_service.py:1-219](), [tests/test_hk_improved.py:1-47]()

---

# Page: QMT Integration

# QMT Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agents/adapters/bull_researcher_v2.py](core/agents/adapters/bull_researcher_v2.py)
- [core/agents/adapters/index_analyst_v2.py](core/agents/adapters/index_analyst_v2.py)
- [core/agents/adapters/market_analyst_v2.py](core/agents/adapters/market_analyst_v2.py)
- [core/agents/adapters/news_analyst_v2.py](core/agents/adapters/news_analyst_v2.py)
- [core/agents/adapters/research_manager_v2.py](core/agents/adapters/research_manager_v2.py)
- [core/agents/adapters/sector_analyst_v2.py](core/agents/adapters/sector_analyst_v2.py)
- [core/agents/adapters/social_analyst_v2.py](core/agents/adapters/social_analyst_v2.py)
- [tests/qmt/test_qmt_adapter_financial.py](tests/qmt/test_qmt_adapter_financial.py)
- [tests/qmt/test_qmt_download.py](tests/qmt/test_qmt_download.py)
- [tests/qmt/test_qmt_download_financial.py](tests/qmt/test_qmt_download_financial.py)
- [tests/qmt/test_qmt_financial.py](tests/qmt/test_qmt_financial.py)
- [tests/qmt/test_qmt_financial_simple.py](tests/qmt/test_qmt_financial_simple.py)
- [tests/qmt/test_qmt_kline_debug.py](tests/qmt/test_qmt_kline_debug.py)
- [tests/qmt/test_qmt_kline_ex.py](tests/qmt/test_qmt_kline_ex.py)
- [tests/qmt/test_qmt_simple.py](tests/qmt/test_qmt_simple.py)
- [tests/qmt/test_qmt_stock_list.py](tests/qmt/test_qmt_stock_list.py)
- [tests/test_qmt_integration.py](tests/test_qmt_integration.py)
- [tradingagents/agents/analysts/index_analyst.py](tradingagents/agents/analysts/index_analyst.py)
- [tradingagents/agents/analysts/sector_analyst.py](tradingagents/agents/analysts/sector_analyst.py)

</details>



## Purpose and Scope
This document details the QMT (miniQMT) integration within TradingAgents-CN. It covers the adapter architecture bridging local miniQMT terminal instances (`xtquant`), the dynamic data source mode arbitration system (`tushare` vs `qmt`), and the test suites used to validate market data and financial extraction.

---

## 1. QMT Adapter Architecture and SDK Integration
The QMT integration relies on the proprietary `xtquant` library (`xtquant.xtdata`), which communicates with a running MiniQMT desktop client or broker terminal [tests/test_qmt_integration.py:43-57](). The `QMTAdapter` class acts as the gateway for low-latency A-share market data, history downloading, and real-time tick ingestion.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"] -->|"UserRequestsQMTData"| sub6["CodeEntitySpace"]
    sub6 --> nodeA["QMTAdapter"]
    nodeA --> nodeB["xtquant.xtdata"]
    nodeB --> nodeC["MiniQMTClient"]
    nodeC --> nodeD["LocalDataDirectory"]

    sub6:::noColor
    classDef noColor fill:none,stroke:none,color:black;
```
*Figure 1: Natural Language to Code Entity Mapping for QMT Integration*

Sources: [tests/test_qmt_integration.py:43-57](), [tests/qmt/test_qmt_download.py:115-129]()

---

## 2. Tushare vs. QMT Data Source Mode Arbitration
TradingAgents-CN supports multi-source switching via runtime state evaluation. The function `resolve_market_data_mode` inspects execution states to determine whether to fetch data from cloud APIs (Tushare/AKShare) or local QMT terminals [core/agents/adapters/index_analyst_v2.py:16-16](), [core/agents/adapters/sector_analyst_v2.py:14-14]().

```mermaid
graph TD
    workflowState["WorkflowState"] --> resolveMode["resolve_market_data_mode"]
    resolveMode --> checkMode{"Mode?}
    checkMode -->|"qmt"| qmtBranch["QMTMarketStructure"]
    checkMode -->|"tushare"| tushareBranch["TushareMarketFull"]
    qmtBranch --> applySuffix["_apply_mode_prompt_suffix"]
```
*Figure 2: Data Source Mode Selection and Prompt Adaptation Flow*

When operating in `qmt` mode, analyst agents such as `IndexAnalystV2` inject specific constraints into their prompt generation lifecycle to enforce local QMT pricing structures over official statistical summaries [core/agents/adapters/index_analyst_v2.py:198-212]().

Sources: [core/agents/adapters/index_analyst_v2.py:16-196](), [core/agents/adapters/sector_analyst_v2.py:14-230]()

---

## 3. Market Data and Financials Acquisition Flow
The QMT subsystem provides distinct methods for retrieving stock rosters, real-time quotes, and historical K-lines. Historical data synchronization involves requesting downloads through `xt.download_history_data` followed by in-memory extraction via `xt.get_market_data` [tests/qmt/test_qmt_download.py:33-47]().

```mermaid
graph TD
    startCall["APIRequest"] --> checkAvail["QMTAdapter.is_available"]
    checkAvail -->|"True"| fetchType{"FetchType"}
    fetchType -->|"KLine"| downloadHistory["xt.download_history_data"]
    downloadHistory --> getMarket["xt.get_market_data"]
    fetchType -->|"Realtime"| getQuotes["xt.get_full_tick"]
    fetchType -->|"StockList"| getList["xt.get_stock_list_in_sector"]
```
*Figure 3: QMT Data Retrieval Execution Paths*

Sources: [tests/test_qmt_integration.py:36-163](), [tests/qmt/test_qmt_download.py:33-91]()

---

## 4. Integration and Debugging Test Suites
Comprehensive validation scripts are maintained under `tests/qmt/` and `tests/test_qmt_integration.py`. These verify library imports, connection states, and data return structures.

| Test File | Target Functionality | Primary Code References |
| :--- | :--- | :--- |
| `tests/test_qmt_integration.py` | End-to-end adapter checks, stock lists, quotes, K-lines | [tests/test_qmt_integration.py:36-163]() |
| `tests/qmt/test_qmt_download.py` | Historical data download validation & path checks | [tests/qmt/test_qmt_download.py:33-129]() |
| `tests/qmt/test_qmt_kline_debug.py` | K-line parameter variation and fallback analysis | [tests/qmt/test_qmt_kline_debug.py:40-128]() |

Sources: [tests/test_qmt_integration.py:1-192](), [tests/qmt/test_qmt_download.py:1-136](), [tests/qmt/test_qmt_kline_debug.py:1-140]()

---

# Page: Localization and Compliance Terminology

# Localization and Compliance Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/analysis.py](app/routers/analysis.py)
- [app/routers/scheduler.py](app/routers/scheduler.py)
- [app/routers/workflows.py](app/routers/workflows.py)
- [app/services/analysis_service.py](app/services/analysis_service.py)
- [app/services/intelligent_assistant_service.py](app/services/intelligent_assistant_service.py)
- [app/services/progress/tracker.py](app/services/progress/tracker.py)
- [app/services/scheduler_service.py](app/services/scheduler_service.py)
- [app/services/simple_analysis_service.py](app/services/simple_analysis_service.py)
- [app/services/task_analysis_service.py](app/services/task_analysis_service.py)
- [app/services/unified_analysis_engine.py](app/services/unified_analysis_engine.py)
- [app/services/unified_analysis_service.py](app/services/unified_analysis_service.py)
- [app/services/workflow_growth_service.py](app/services/workflow_growth_service.py)
- [app/utils/report_formatter.py](app/utils/report_formatter.py)
- [app/utils/report_saver.py](app/utils/report_saver.py)
- [core/agents/adapters/bull_researcher_v2.py](core/agents/adapters/bull_researcher_v2.py)
- [core/agents/adapters/index_analyst_v2.py](core/agents/adapters/index_analyst_v2.py)
- [core/agents/adapters/market_analyst_v2.py](core/agents/adapters/market_analyst_v2.py)
- [core/agents/adapters/news_analyst_v2.py](core/agents/adapters/news_analyst_v2.py)
- [core/agents/adapters/research_manager_v2.py](core/agents/adapters/research_manager_v2.py)
- [core/agents/adapters/sector_analyst_v2.py](core/agents/adapters/sector_analyst_v2.py)
- [core/agents/adapters/social_analyst_v2.py](core/agents/adapters/social_analyst_v2.py)
- [core/api/workflow_api.py](core/api/workflow_api.py)
- [core/tools/implementations/assistant_ops/data_sync_status.py](core/tools/implementations/assistant_ops/data_sync_status.py)
- [tradingagents/agents/analysts/index_analyst.py](tradingagents/agents/analysts/index_analyst.py)
- [tradingagents/agents/analysts/sector_analyst.py](tradingagents/agents/analysts/sector_analyst.py)

</details>



This page documents the technical implementation of Chinese localization, compliance sanitization rules, multi-currency handling, and recommendation term mapping within TradingAgents-CN. These mechanisms ensure that all analytical outputs, agent responses, and API payloads adhere to regulatory compliance standards while providing a localized experience for Chinese financial markets.

## Purpose and Scope

TradingAgents-CN operates across multiple markets (A-shares, Hong Kong, US, and ETFs). To maintain strict regulatory compliance—especially for Chinese domestic deployments—raw analytical terms (such as explicit buy/sell recommendations, target prices, and trading signals like "support/resistance levels") are intercepted, sanitized, and mapped into compliant descriptive terminology (`乐观`, `审慎`, `中性`, `波动范围`, `支撑关系`). 

This document details the code entities, normalization functions, and regex rule sets responsible for localization and compliance enforcement.

Sources: `[app/routers/analysis.py:40-132]()`, `[core/agents/adapters/market_analyst_v2.py:21-65]()`

---

## Localization Architecture and Currency Handling

Localization in TradingAgents-CN spans market detection, currency symbol assignment, and template variable injection during workflow execution.

```mermaid
graph TB
    subgraph "Execution Space"
        Engine["UnifiedAnalysisEngine<br/>[app/services/unified_analysis_service.py:51-207]"]
        StockUtils["StockUtils<br/>[tradingagents/utils/stock_utils.py]"]
    end
    
    subgraph "Variable Resolution Space"
        SysVars["_prepare_system_variables()<br/>[app/services/unified_analysis_service.py:135-207]"]
        MarketInfo["Market Detection<br/>(A-Share/HK/US/ETF)"]
        CurrencyMapping["Currency Context<br/>(CNY/HKD/USD)"]
    end
    
    subgraph "Agent Prompt Generation"
        MarketAnalyst["MarketAnalystV2<br/>[core/agents/adapters/market_analyst_v2.py:78-196]"]
        PromptBuilder["_get_prompt_from_template()<br/>[core/agents/adapters/market_analyst_v2.py:185-193]"]
    end
    
    Engine --> SysVars
    SysVars --> StockUtils
    StockUtils --> MarketInfo
    MarketInfo --> CurrencyMapping
    CurrencyMapping --> PromptBuilder
    PromptBuilder --> MarketAnalyst
```

Sources: `[app/services/unified_analysis_service.py:51-207]()`, `[core/agents/adapters/market_analyst_v2.py:78-196]()`

When an analysis task is initialized, `UnifiedAnalysisService._prepare_system_variables()` resolves market characteristics via `StockUtils` (`[app/services/unified_analysis_service.py:135-207]()`). Variables such as `currency_name` (defaulting to `人民币`) and `currency_symbol` (defaulting to `¥`) are injected into prompt templates (`[core/agents/adapters/market_analyst_v2.py:181-182]()`).

---

## Compliance Sanitization Rules

To comply with financial advisory regulations, LLM-generated reports from analyst agents undergo strict sanitization. In `MarketAnalystV2`, `_MARKET_REPORT_SANITIZE_RULES` defines regex replacement tuples that strip out definitive investment advice and technical charting jargon (`[core/agents/adapters/market_analyst_v2.py:21-65]()`).

```mermaid
graph LR
    subgraph "Raw LLM Output"
        Raw["Raw Agent Report<br/>(Contains '支撑位', '阻力位', '价格区间')"]
    end
    
    subgraph "Sanitization Engine"
        Rules["_MARKET_REPORT_SANITIZE_RULES<br/>[core/agents/adapters/market_analyst_v2.py:21-65]"]
    end
    
    subgraph "Compliant Output"
        Clean["Sanitized Report<br/>(Replaced with '支撑关系', '压力关系', '波动范围')"]
    end
    
    Raw --> Rules
    Rules --> Clean
```

Sources: `[core/agents/adapters/market_analyst_v2.py:21-65]()`

### Key Sanitization Mappings

| Original Term (Raw) | Sanitized Term (Compliant) | Code Citation |
|---|---|---|
| `价格区间` | `波动范围` | `[core/agents/adapters/market_analyst_v2.py:22-22]()` |
| `支撑位` | `支撑关系` | `[core/agents/adapters/market_analyst_v2.py:23-23]()` |
| `阻力位` | `压力关系` | `[core/agents/adapters/market_analyst_v2.py:24-24]()` |
| `关键价位` | `关键价格关系` | `[core/agents/adapters/market_analyst_v2.py:25-25]()` |
| `风险控制位` | `风险观察位置` | `[core/agents/adapters/market_analyst_v2.py:26-26]()` |
| `价格分析区间` | `历史波动区间` | `[core/agents/adapters/market_analyst_v2.py:27-27]()` |

Sources: `[core/agents/adapters/market_analyst_v2.py:21-65]()`

---

## Recommendation Term Mapping and Normalization

API responses containing analysis results pass through `normalize_result_data()` in `[app/routers/analysis.py:41-132]()`. This function translates raw decision markers and investment recommendations into standardized, compliant terminology before returning data to the frontend.

```mermaid
sequenceDiagram
    participant Client as Frontend Client
    participant Router as /api/analysis Router<br/>[app/routers/analysis.py]
    participant Norm as normalize_result_data()<br/>[app/routers/analysis.py:41-132]
    participant DB as MongoDB Storage

    Client->>Router: GET /api/analysis/tasks/{id}
    Router->>DB: Fetch analysis task result
    DB-->>Router: Raw result_data (with 'BUY' / 'SELL')
    Router->>Norm: normalize_result_data(result_data)
    Note over Norm: 1. Map ACTION_TRANSLATION<br/>2. Format price_analysis_range<br/>3. Sanitize recommendation
    Norm-->>Router: Sanitized result_data (with '乐观' / '审慎' / '中性')
    Router-->>Client: JSON Response
```

Sources: `[app/routers/analysis.py:41-132]()`

### Action Translation Dictionary

The mapping logic inside `normalize_result_data()` standardizes varying raw agent signals into compliance terms:

```python
ACTION_TRANSLATION = {
    'BUY': '乐观', 'SELL': '审慎', 'HOLD': '中性',
    'buy': '乐观', 'sell': '审慎', 'hold': '中性',
    '买入': '乐观', '卖出': '审慎', '持有': '中性',  
    '看涨': '乐观', '看跌': '审慎', '中性': '中性',  
    '乐观': '乐观', '审慎': '审慎', '中性': '中性',  
}
```

Sources: `[app/routers/analysis.py:55-61]()`

Furthermore, target price fields (`target_price`) are suppressed in favor of range-based pricing (`price_analysis_range`), ensuring compliance with regulatory guidelines regarding deterministic price predictions (`[app/routers/analysis.py:78-85]()`).

Sources: `[app/routers/analysis.py:41-132]()`

---

# Page: Report Management

# Report Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/database.py](app/core/database.py)
- [tests/0.1.14/create_sample_reports.py](tests/0.1.14/create_sample_reports.py)
- [tests/0.1.14/test_analysis_save.py](tests/0.1.14/test_analysis_save.py)
- [tests/0.1.14/test_data_structure.py](tests/0.1.14/test_data_structure.py)
- [tests/test_analysis_result.py](tests/test_analysis_result.py)
- [tests/test_mongodb_check.py](tests/test_mongodb_check.py)
- [tests/test_reports_api.py](tests/test_reports_api.py)
- [tests/verify_mongodb_data.py](tests/verify_mongodb_data.py)
- [tradingagents/config/database_manager.py](tradingagents/config/database_manager.py)

</details>



The Report Management module handles the generation, persistent storage, export formatting, and retrieval of multi-agent stock analysis outcomes within TradingAgents-CN. It bridges raw agent execution states with structured deliverables, supporting multiple database backends and file system hierarchies.

As a parent page, this document provides a high-level overview of the report lifecycle. For deeper technical details, consult the child pages:
- **[Report Generation and Storage](#11.1)** — Report manifest/module structure, `report_formatter`/`report_saver`, MongoDB `analysis_reports` collection.
- **[Export Formats and Deliverables](#11.2)** — Markdown, DOCX, and PDF export workflows, `pypandoc` requirements, valuation Excel deliverables.
- **[Report Manager and History](#11.3)** — Report listing/filtering APIs, `ReportDetail.vue` frontend rendering, and analysis history management.

---

## Big Picture Architecture

The reporting subsystem takes state objects generated by the core analysis graph or tasks, formats them into distinct modular sections (such as market analysis, fundamentals, and debate states), and stores them in MongoDB (`analysis_reports` collection) or structured file directories (`results/{stock}/{date}/reports/`).

```mermaid
graph TB
    subgraph "Engine & Storage"
        AnalysisTask["UnifiedAnalysisTask"] --> ReportSaver["report_saver / MongoDB"]
        MongoCollection[("analysis_reports Collection<br/>app/core/database.py")]
    end
    
    subgraph "Export Subsystem"
        Exporter["Report Exporter<br/>Markdown/DOCX/PDF"]
        ExcelGen["Valuation Excel Deliverables"]
    end
    
    subgraph "Frontend & API Layer"
        ReportsAPI["FastAPI /api/reports<br/>tests/test_reports_api.py"]
        VueFrontend["Vue Frontend<br/>ReportDetail.vue"]
    end

    AnalysisTask --> ReportSaver
    ReportSaver --> MongoCollection
    MongoCollection --> ReportsAPI
    ReportsAPI --> VueFrontend
    MongoCollection --> Exporter
```

**Sources:** `app/core/database.py:57-933]`, `tests/test_reports_api.py:37-167]()`

---

## 11.1 Report Generation and Storage

Once an analysis task completes, raw outputs from various analyst and researcher agents are gathered into a unified report manifest structure. The storage layer ensures both file-system modularity (saving individual `.md` files per section) and centralized database indexing via `DatabaseManager` and MongoDB collections.

For full implementation details, schema definitions, and saving mechanisms, see [Report Generation and Storage](#11.1).

**Sources:** `tests/test_mongodb_check.py:35-83]`, `tests/0.1.14/test_analysis_save.py:68-152]()`

---

## 11.2 Export Formats and Deliverables

TradingAgents-CN supports rendering analysis results into several distribution formats. While Markdown generation is natively supported, rich document formats such as Word (DOCX) and PDF rely on external dependencies like `pypandoc` and container-compatible rendering engines. Additionally, specialized valuation models produce structured Excel deliverables for quantitative validation.

For conversion pipelines, engine fallbacks, and deliverable specs, see [Export Formats and Deliverables](#11.2).

**Sources:** `tests/test_reports_api.py:122-142]()`

---

## 11.3 Report Manager and History

Access to historical analyses is provided through dedicated REST API endpoints (tested in `tests/test_reports_api.py`) and a Vue 3 frontend interface centered around `ReportDetail.vue`. Users can filter by stock symbols, dates, and analyst tags, as well as review complete debate transcripts and final trade decisions.

For API route specifications and frontend component mappings, see [Report Manager and History](#11.3).

**Sources:** `tests/test_reports_api.py:37-167]`, `tests/test_analysis_result.py:9-172]()`

---

# Page: Report Generation and Storage

# Report Generation and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/database.py](app/core/database.py)
- [app/routers/analysis.py](app/routers/analysis.py)
- [app/routers/scheduler.py](app/routers/scheduler.py)
- [app/routers/workflows.py](app/routers/workflows.py)
- [app/services/analysis_service.py](app/services/analysis_service.py)
- [app/services/intelligent_assistant_service.py](app/services/intelligent_assistant_service.py)
- [app/services/progress/tracker.py](app/services/progress/tracker.py)
- [app/services/scheduler_service.py](app/services/scheduler_service.py)
- [app/services/simple_analysis_service.py](app/services/simple_analysis_service.py)
- [app/services/task_analysis_service.py](app/services/task_analysis_service.py)
- [app/services/unified_analysis_engine.py](app/services/unified_analysis_engine.py)
- [app/services/unified_analysis_service.py](app/services/unified_analysis_service.py)
- [app/services/workflow_growth_service.py](app/services/workflow_growth_service.py)
- [app/utils/report_formatter.py](app/utils/report_formatter.py)
- [app/utils/report_saver.py](app/utils/report_saver.py)
- [core/api/workflow_api.py](core/api/workflow_api.py)
- [core/tools/implementations/assistant_ops/data_sync_status.py](core/tools/implementations/assistant_ops/data_sync_status.py)
- [tests/0.1.14/create_sample_reports.py](tests/0.1.14/create_sample_reports.py)
- [tests/0.1.14/test_analysis_save.py](tests/0.1.14/test_analysis_save.py)
- [tests/0.1.14/test_data_structure.py](tests/0.1.14/test_data_structure.py)
- [tests/test_analysis_result.py](tests/test_analysis_result.py)
- [tests/test_mongodb_check.py](tests/test_mongodb_check.py)
- [tests/test_reports_api.py](tests/test_reports_api.py)
- [tests/verify_mongodb_data.py](tests/verify_mongodb_data.py)
- [tradingagents/config/database_manager.py](tradingagents/config/database_manager.py)

</details>



This page covers the technical implementation of report generation, formatting, saving, and persistence in TradingAgents-CN. The platform aggregates multi-agent outputs into structured reports, normalizes terminology via `app/routers/analysis.py` [app/routers/analysis.py:40-132](), formats them using `app/utils/report_formatter.py`, persists them through `app/utils/report_saver.py`, and stores them in the MongoDB `analysis_reports` collection as well as the file system.

## Overview and Manifest Structure

Analysis execution through `UnifiedAnalysisService` [app/services/unified_analysis_service.py:51-185]() or `TaskAnalysisService` [app/services/task_analysis_service.py:65-143]() yields an agent state containing multiple analytical modules. These modules represent outputs from distinct agent teams (Market, Fundamentals, News, Social, Bull/Bear Researchers, Trader, and Risk Analysts).

The manifest structure aggregates these disparate markdown texts, metadata, and numerical scores into a cohesive report manifest.

**Diagram: Report Manifest Generation Flow**

```mermaid
graph TB
    subgraph ExecutionSpace ["Execution Space"]
        UnifiedAnalysisEngine["UnifiedAnalysisEngine.execute_task()
        app/services/unified_analysis_service.py"]
        AgentState["AgentState / WorkflowDefinition
        core/workflow/models.py"]
    end

    subgraph FormattingSpace ["Formatting & Saving Space"]
        ReportFormatter["report_formatter.py
        app/utils/report_formatter.py"]
        ReportSaver["report_saver.py
        app/utils/report_saver.py"]
    end

    subgraph StorageSpace ["Storage Space"]
        MongoDBCollection[("analysis_reports
        MongoDB Collection")]
        FileSystemDir["results/{stock}/{date}/reports/
        File System"]
    end

    UnifiedAnalysisEngine --> AgentState
    AgentState --> ReportFormatter
    ReportFormatter --> ReportSaver
    ReportSaver --> MongoDBCollection
    ReportSaver --> FileSystemDir
```

Sources: [app/services/unified_analysis_service.py:51-185](), [app/utils/report_formatter.py:1-50](), [app/utils/report_saver.py:1-50]()

## Report Formatter and Saver

### Report Formatter (`report_formatter.py`)

The `report_formatter` module (`app/utils/report_formatter.py`) is responsible for processing raw markdown or dictionary segments produced by individual agents, cleaning up formatting artifacts, ensuring compliance terminology (e.g., mapping buy/sell/hold to optimistic/neutral/cautious where applicable), and preparing standardized structures for export and UI rendering.

Key responsibilities:
- Section-by-section markdown sanitization.
- Metadata injection (stock symbol, company name, analysis date, model information).
- Structural validation to ensure all required 13+ sections are present.

Sources: [app/utils/report_formatter.py:1-80](), [app/routers/analysis.py:40-132]()

### Report Saver (`report_saver.py`)

The `report_saver` module (`app/utils/report_saver.py`) coordinates the dual-persistence strategy: writing structured documents to MongoDB and saving individual markdown files to the local file system.

**Diagram: Report Saver Architecture**

```mermaid
graph TB
    subgraph Callers ["Caller Layer"]
        TaskService["TaskAnalysisService
        app/services/task_analysis_service.py"]
        SimpleService["SimpleAnalysisService
        app/services/simple_analysis_service.py"]
    end

    subgraph SaverCore ["Saver Core"]
        ReportSaver["report_saver.py
        save_analysis_report()"]
    end

    subgraph PersistenceTargets ["Persistence Targets"]
        Mongo["MongoDBClient
        database: tradingagents
        collection: analysis_reports"]
        Disk["File Storage
        path: results/{symbol}/{date}/reports/"]
    end

    TaskService --> ReportSaver
    SimpleService --> ReportSaver
    ReportSaver --> Mongo
    ReportSaver --> Disk
```

Sources: [app/utils/report_saver.py:1-100](), [app/services/task_analysis_service.py:65-143]()

## MongoDB `analysis_reports` Collection

Primary storage for all generated analysis runs resides in the MongoDB `analysis_reports` collection. 

### Document Schema

Each document stored in `analysis_reports` conforms to the following schema structure:

| Field Name | Data Type | Description |
| :--- | :--- | :--- |
| `analysis_id` | String | Unique compound identifier (`{stock}_{date}_{timestamp}`) |
| `task_id` | String | Associated unified analysis task UUID |
| `stock_symbol` | String | 6-digit stock code or international ticker |
| `stock_name` | String | Resolved human-readable company/fund name |
| `market_type` | String | Detected market classification (`A股`, `港股`, `美股`) |
| `model_info` | String / Dict | LLM models utilized during execution |
| `analysis_date` | String | Target analysis date (`YYYY-MM-DD`) |
| `research_depth` | Integer / String | Depth level (1-5 or descriptive tier) |
| `analysts` | List[String] | List of active analyst modules executed |
| `reports` | Dict[String, String] | Key-value mapping of section names to markdown contents |
| `summary` | String | High-level summary of findings |
| `decision` | Dict | Structured investment view, risk score, and confidence |
| `created_at` | DateTime | Creation timestamp in UTC / local timezone |

### Indexes and Queries

To support high-performance listing and filtering APIs (such as `/api/reports/list` [tests/test_reports_api.py:69-80]() and report history retrieval), the collection relies on indexes over:
- `(stock_symbol, analysis_date, timestamp)`
- `analysis_id`
- `task_id`

Sources: [tests/test_reports_api.py:37-167](), [app/routers/analysis.py:40-132]()

## API Endpoints and Retrieval

Reports are exposed via FastAPI routers under `/api/reports` [tests/test_reports_api.py:37-167](). Key routes include:
- `GET /api/reports/list`: Supports pagination, keyword search, market filters, and date range queries [tests/test_reports_api.py:69-80]().
- `GET /api/reports/{report_id}/detail`: Returns full report metadata and markdown sections [tests/test_reports_api.py:99-112]().
- `GET /api/reports/{report_id}/download`: Exports report content in specified formats (e.g., Markdown) [tests/test_reports_api.py:124-138]().
- `GET /api/reports/{report_id}/content/{module_name}`: Retrieves a specific section's content [tests/test_reports_api.py:149-160]().

Sources: [tests/test_reports_api.py:37-160]()

---

# Page: Export Formats and Deliverables

# Export Formats and Deliverables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/deliverables/valuation_excel.py](core/deliverables/valuation_excel.py)
- [core/deliverables/valuation_spec_generator.py](core/deliverables/valuation_spec_generator.py)
- [core/tools/implementations/fundamentals/valuation_excel_tool.py](core/tools/implementations/fundamentals/valuation_excel_tool.py)
- [tests/0.1.14/test_google_tool_handler_fix.py](tests/0.1.14/test_google_tool_handler_fix.py)
- [tests/integration/test_dashscope_integration.py](tests/integration/test_dashscope_integration.py)
- [tests/test_cli_fix.py](tests/test_cli_fix.py)
- [tests/test_cli_version.py](tests/test_cli_version.py)
- [tests/test_hk_error_handling.py](tests/test_hk_error_handling.py)
- [tests/test_pypandoc_functionality.py](tests/test_pypandoc_functionality.py)
- [tests/test_tool_removal.py](tests/test_tool_removal.py)
- [tests/test_trade_review_integration_simple.py](tests/test_trade_review_integration_simple.py)
- [tests/unit/test_valuation_excel.py](tests/unit/test_valuation_excel.py)
- [tests/unit/test_valuation_spec_generator.py](tests/unit/test_valuation_spec_generator.py)

</details>



This page documents the export formats supported by TradingAgents-CN for analysis reports (Markdown, Microsoft Word/DOCX, and PDF via `ReportExporter` [web/utils/report_exporter.py:86-596]()), as well as the deterministic **Valuation Excel Deliverables** system (`core/deliverables/valuation_excel.py` [core/deliverables/valuation_excel.py:1-431]() and `core/deliverables/valuation_spec_generator.py` [core/deliverables/valuation_spec_generator.py:1-240]()).

Related documentation: Report Generation and Storage (page 11.1), Report Manager and History (page 11.3), Docker Compose Deployment (page 12.1).

---

## Supported Report Export Formats

The system exports analysis reports in three standard document formats via the `ReportExporter` class:

| Format | Extension | Generator Method | Dependencies |
|--------|-----------|------------------|--------------|
| Markdown | `.md` | `generate_markdown_report()` | None (built-in) |
| Microsoft Word | `.docx` | `generate_docx_report()` | `pypandoc`, `pandoc` |
| PDF | `.pdf` | `generate_pdf_report()` | `pypandoc`, `pandoc`, PDF engine |

Sources: [web/utils/report_exporter.py:86-596]()

---

## Export Architecture

```mermaid
graph TB
    render_export_buttons["render_export_buttons()"]
    export_report["export_report()"]
    generate_markdown_report["generate_markdown_report()"]
    generate_docx_report["generate_docx_report()"]
    generate_pdf_report["generate_pdf_report()"]
    _clean_markdown_for_pandoc["_clean_markdown_for_pandoc()"]
    _clean_text_for_markdown["_clean_text_for_markdown()"]
    pypandoc_convert_text["pypandoc.convert_text()"]
    save_report_to_results_dir["save_report_to_results_dir()"]
    save_modular_reports["save_modular_reports_to_results_dir()"]
    mongodb_save["mongodb_report_manager.save_analysis_report()"]

    render_export_buttons --> export_report
    export_report --> generate_markdown_report
    export_report --> generate_docx_report
    export_report --> generate_pdf_report
    generate_markdown_report --> _clean_text_for_markdown
    generate_docx_report --> _clean_markdown_for_pandoc
    generate_pdf_report --> _clean_markdown_for_pandoc
    generate_docx_report --> pypandoc_convert_text
    generate_pdf_report --> pypandoc_convert_text
    export_report --> save_report_to_results_dir
    export_report --> save_modular_reports
    save_modular_reports --> mongodb_save
```

**Key Classes and Functions:**
- `ReportExporter.__init__()` [web/utils/report_exporter.py:89-106](): Initializes with dependency checking.
- `export_report(results, format_type)` [web/utils/report_exporter.py:544-596](): Main entry point routing to format generators.
- `save_modular_reports_to_results_dir()` [web/utils/report_exporter.py:641-851](): Saves individual module reports and triggers MongoDB storage.

Sources: [web/utils/report_exporter.py:86-596](), [web/utils/report_exporter.py:641-851](), [web/utils/mongodb_report_manager.py:109-205]()

---

## Markdown Export

Markdown export requires no external dependencies and serves as the base for DOCX and PDF conversion.

```mermaid
graph TB
    results["results: Dict[str, Any]"]
    _clean_text_for_markdown["_clean_text_for_markdown()"]
    header_section["Header Section"]
    decision_table["Investment Decision Table"]
    analysis_modules["Analysis Modules Loop"]
    _add_team_decision_reports["_add_team_decision_reports()"]
    team_decisions["Team Decision Reports"]
    risk_warnings["Risk Warnings"]
    markdown_content["Return: str (Markdown)"]

    results --> _clean_text_for_markdown
    _clean_text_for_markdown --> header_section
    header_section --> decision_table
    decision_table --> analysis_modules
    analysis_modules --> _add_team_decision_reports
    _add_team_decision_reports --> team_decisions
    team_decisions --> risk_warnings
    risk_warnings --> markdown_content
```

Sources: [web/utils/report_exporter.py:166-265](), [web/utils/report_exporter.py:267-331]()

---

## Microsoft Word Export

DOCX generation converts cleaned Markdown through `pypandoc`.

```mermaid
graph TB
    generate_docx_report["generate_docx_report()"]
    generate_markdown_report["generate_markdown_report()"]
    _clean_markdown_for_pandoc["_clean_markdown_for_pandoc()"]
    protect_tables["Protect table separators"]
    remove_yaml_conflicts["Remove YAML conflicts"]
    restore_tables["Restore table separators"]
    clean_quotes["Clean smart quotes"]
    tempfile_create["tempfile.NamedTemporaryFile(.docx)"]
    pypandoc_convert["pypandoc.convert_text()"]
    read_docx["Read binary .docx"]
    cleanup["os.unlink(temp_file)"]
    return_bytes["Return: bytes"]

    generate_docx_report --> generate_markdown_report
    generate_markdown_report --> _clean_markdown_for_pandoc
    _clean_markdown_for_pandoc --> protect_tables
    protect_tables --> remove_yaml_conflicts
    remove_yaml_conflicts --> restore_tables
    restore_tables --> clean_quotes
    clean_quotes --> tempfile_create
    tempfile_create --> pypandoc_convert
    pypandoc_convert --> read_docx
    read_docx --> cleanup
    cleanup --> return_bytes
```

Sources: [web/utils/report_exporter.py:371-442](), [web/utils/report_exporter.py:128-164]()

---

## PDF Export

PDF generation uses `pypandoc` with fallback engine selection (`wkhtmltopdf`, `weasyprint`, or default pandoc engine).

```mermaid
graph TB
    generate_pdf_report["generate_pdf_report()"]
    generate_markdown_report["generate_markdown_report()"]
    _clean_markdown_for_pandoc["_clean_markdown_for_pandoc()"]
    engine_loop["Loop through PDF engines"]
    wkhtmltopdf["Try: wkhtmltopdf"]
    weasyprint["Try: weasyprint"]
    default_engine["Try: default pandoc"]
    tempfile_create["tempfile.NamedTemporaryFile(.pdf)"]
    pypandoc_convert["pypandoc.convert_text()"]
    check_file["Check file exists & size > 0"]
    read_pdf["Read binary .pdf"]
    cleanup["os.unlink(temp_file)"]
    return_bytes["Return: bytes"]

    generate_pdf_report --> generate_markdown_report
    generate_markdown_report --> _clean_markdown_for_pandoc
    _clean_markdown_for_pandoc --> engine_loop
    engine_loop --> wkhtmltopdf
    wkhtmltopdf -->|"Fail"| weasyprint
    weasyprint -->|"Fail"| default_engine
    wkhtmltopdf --> tempfile_create
    weasyprint --> tempfile_create
    default_engine --> tempfile_create
    tempfile_create --> pypandoc_convert
    pypandoc_convert --> check_file
    check_file -->|"Valid"| read_pdf
    read_pdf --> cleanup
    cleanup --> return_bytes
```

Sources: [web/utils/report_exporter.py:445-542](), [web/utils/report_exporter.py:40-50]()

---

## Valuation Excel Deliverables (A10-D1)

TradingAgents-CN includes a specialized, deterministic valuation spreadsheet generation pipeline (`core/deliverables/valuation_excel.py` and `core/deliverables/valuation_spec_generator.py`) designed to bridge LLM reasoning and professional financial modeling.

### Architecture and Data Flow

The valuation deliverable operates as a declarative optional deliverable scheduled by the assistant layer or invoked directly via API/skills. It splits responsibilities into two distinct layers:
1. **Spec Generation Layer (`valuation_spec_generator.py`)**: An LLM extracts judgment-based parameters (future revenue growth, net margin assumptions, and valuation scenarios) from research bundles. Factual data points (historical financial statements, current share price, and total share count) are strictly injected by the system to suppress hallucination.
2. **Deterministic Rendering & Verification Layer (`valuation_excel.py`)**: Uses `openpyxl` to build an Excel workbook containing two tabs: **盈利推演 (Earnings Forecast)** and **估值情景 (Valuation Scenarios)** with live formulas (e.g., `=B5*(1+C6)`), input styling, and automated self-consistency verification.

```mermaid
graph TB
    bundle["Research Bundle<br/>(History, Price, Shares, Reports)"]
    gen_spec["generate_valuation_spec()<br/>core/deliverables/valuation_spec_generator.py:150"]
    validate_spec["validate_spec()<br/>core/deliverables/valuation_excel.py:58"]
    render_excel["render_valuation_excel()<br/>core/deliverables/valuation_excel.py"]
    validate_excel["validate_valuation_excel()<br/>core/deliverables/valuation_excel.py"]
    output_xlsx["Deliverable .xlsx File"]

    bundle --> gen_spec
    gen_spec -->|"Spec JSON"| validate_spec
    validate_spec -->|"Errors found"| gen_spec
    validate_spec -->|"Passed"| render_excel
    render_excel --> output_xlsx
    output_xlsx --> validate_excel
```

### Key Modules and Functions

- `generate_valuation_spec(bundle, llm, max_attempts)` [core/deliverables/valuation_spec_generator.py:150-200](): Coordinates LLM generation with automatic validation feedback loops (up to `max_attempts`).
- `validate_spec(spec)` [core/deliverables/valuation_excel.py:58-162](): Enforces output contract rules, non-trivial assumptions (e.g., non-zero growth and net margin), and method applicability rules (e.g., PE requires positive earnings).
- `render_valuation_excel(spec, path)` [core/deliverables/valuation_excel.py](): Generates the `.xlsx` file embedding real formulas for projections and valuation metrics.
- `validate_valuation_excel(spec, path)` [core/deliverables/valuation_excel.py](): Re-opens the generated workbook, checks formula presence, input consistency, and detects dead-value tampering.

Sources: [core/deliverables/valuation_excel.py:1-431](), [core/deliverables/valuation_spec_generator.py:1-240](), [tests/unit/test_valuation_excel.py:1-183]()

---

# Page: Report Manager and History

# Report Manager and History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/database.py](app/core/database.py)
- [frontend/src/components/ModelConfig.vue](frontend/src/components/ModelConfig.vue)
- [frontend/src/views/Analysis/SingleAnalysis.vue](frontend/src/views/Analysis/SingleAnalysis.vue)
- [frontend/src/views/Favorites/index.vue](frontend/src/views/Favorites/index.vue)
- [frontend/src/views/Reports/ReportDetail.vue](frontend/src/views/Reports/ReportDetail.vue)
- [frontend/src/views/Stocks/Detail.vue](frontend/src/views/Stocks/Detail.vue)
- [tests/0.1.14/create_sample_reports.py](tests/0.1.14/create_sample_reports.py)
- [tests/0.1.14/test_analysis_save.py](tests/0.1.14/test_analysis_save.py)
- [tests/0.1.14/test_data_structure.py](tests/0.1.14/test_data_structure.py)
- [tests/test_analysis_result.py](tests/test_analysis_result.py)
- [tests/test_mongodb_check.py](tests/test_mongodb_check.py)
- [tests/test_reports_api.py](tests/test_reports_api.py)
- [tests/verify_mongodb_data.py](tests/verify_mongodb_data.py)
- [tradingagents/config/database_manager.py](tradingagents/config/database_manager.py)

</details>



This document describes the report management and history system in TradingAgents-CN, detailing the FastAPI report listing/filtering APIs, backend MongoDB persistence structures, and the Vue 3 frontend rendering via `ReportDetail.vue` and related views.

For information about report generation and export formats, see [Report Generation and Storage](#11.1) and [Export Formats and Deliverables](#11.2). For core analysis execution, see [Analysis Service and Task Management](#4.2).

---

## Architecture Overview

The report management system connects the FastAPI backend endpoints with the Vue 3 frontend application, persisting analysis records in MongoDB and enabling structured retrieval, markdown rendering, and multi-format exports.

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI["ReportDetail.vue"]
        SingleAnalysis["SingleAnalysis.vue"]
    end
    
    subgraph "FastAPI Backend Routers"
        ReportList["/api/reports/list"]
        ReportDetail["/api/reports/{id}/detail"]
        ReportDownload["/api/reports/{id}/download"]
        ReportContent["/api/reports/{id}/content/{module_name}"]
    end
    
    subgraph "Storage and Manager Layer"
        MongoDBReportManager["mongodb_report_manager.py"]
        MongoDB[("MongoDB<br/>analysis_reports collection")]
    end
    
    UI --> ReportDetail
    UI --> ReportDownload
    UI --> ReportContent
    SingleAnalysis --> ReportList
    
    ReportList --> MongoDBReportManager
    ReportDetail --> MongoDBReportManager
    ReportDownload --> MongoDBReportManager
    ReportContent --> MongoDBReportManager
    
    MongoDBReportManager --> MongoDB
```

**Sources**: [frontend/src/views/Reports/ReportDetail.vue:1-176](), [tests/test_reports_api.py:67-152]()

---

## Backend API Endpoints and Persistence

The backend exposes a dedicated router suite for report management, tested via integration scripts such as `tests/test_reports_api.py`.

### API Endpoints Summary

| Endpoint | Method | Purpose | Key Parameters / Query |
|---|---|---|---|
| `/api/reports/list` | GET | Retrieve paginated report list with filters | `page`, `page_size`, `stock_symbol` [tests/test_reports_api.py:69-72]() |
| `/api/reports/{id}/detail` | GET | Retrieve full analysis report structure | `id` (path parameter) [tests/test_reports_api.py:99-102]() |
| `/api/reports/{id}/download` | GET | Export report in specific format | `format=markdown|docx|pdf|json` [tests/test_reports_api.py:124-127]() |
| `/api/reports/{id}/content/{module_name}` | GET | Retrieve content for a specific analysis module | `id`, `module_name` [tests/test_reports_api.py:149-152]() |

### Document Schema and Storage

Reports are persisted in MongoDB collections (e.g., `analysis_reports`) through data managers [tests/test_mongodb_check.py:35-80](). A typical analysis report document includes:
- **Metadata**: `analysis_id`, `stock_symbol`, `stock_name`, `analysis_date`, `status`, `analysts`, `research_depth`, `created_at` [tests/test_mongodb_check.py:51-58](), [tests/0.1.14/test_analysis_save.py:14-66]()
- **Content Blocks**: Stored under `state` or `reports` dictionaries containing markdown strings for modules like `market_report`, `fundamentals_report`, `news_report`, and `final_trade_decision` [tests/test_analysis_result.py:106-116]().

**Sources**: [tests/test_reports_api.py:67-160](), [tests/test_mongodb_check.py:35-80](), [tests/test_analysis_result.py:106-116]()

---

## Frontend Report Rendering (`ReportDetail.vue`)

The Vue 3 component `frontend/src/views/Reports/ReportDetail.vue` provides the user interface for inspecting individual analysis reports.

```mermaid
graph TB
    ReportDetail["ReportDetail.vue"]
    
    ReportDetail --> LoadingState["Loading State<br/>el-skeleton"]
    ReportDetail --> ReportContent["Report Content"]
    ReportDetail --> ErrorState["Error State<br/>el-result"]
    
    ReportContent --> HeaderCard["Report Header Card"]
    ReportContent --> RiskDisclaimer["Risk Disclaimer Banner"]
    ReportContent --> ResearchSummary["Research Summary Markdown"]
    ReportContent --> TaskGrowth["TaskGrowthPanel.vue"]
    ReportContent --> DetailedTabs["Detailed Research Report Tabs<br/>el-tabs / el-tab-pane"]
    
    HeaderCard --> DownloadDropdown["Download Dropdown<br/>Markdown / Word / PDF / JSON"]
    DetailedTabs --> ModuleContent["Markdown / JSON Renderer"]
```

### Key UI Features

- **Header and Metadata**: Displays stock symbol, resolved stock name, status tags, creation timestamps, participating analysts, model info, and research depth [frontend/src/views/Reports/ReportDetail.vue:13-43]().
- **Download Actions**: Provides a dropdown menu to export reports in `markdown`, `docx`, `pdf`, or raw `json` formats [frontend/src/views/Reports/ReportDetail.vue:46-68]().
- **Risk Disclaimer**: Prominently displays platform disclaimers and educational notices [frontend/src/views/Reports/ReportDetail.vue:78-102]().
- **Tabbed Modules**: Dynamically iterates over `detailedModuleNames` to render individual analytical modules (`market_report`, `fundamentals_report`, `final_trade_decision`, etc.) using markdown rendering or JSON code blocks [frontend/src/views/Reports/ReportDetail.vue:130-146]().

**Sources**: [frontend/src/views/Reports/ReportDetail.vue:1-176]()

---

## Analysis History and Task Management

Analysis history is tracked across runs and integrated into stock detail views (`frontend/src/views/Stocks/Detail.vue`) and favorites lists (`frontend/src/views/Favorites/index.vue`).

```mermaid
sequenceDiagram
    participant User as Frontend User
    participant DetailView as Stocks/Detail.vue
    participant API as FastAPI /api/reports
    participant DB as MongoDB analysis_reports
    
    User->>DetailView: Open stock detail & analysis history
    DetailView->>API: GET /api/reports/list?stock_symbol=...
    API->>DB: Query collection by stock_symbol & timestamp
    DB-->>API: Return matching report documents
    API-->>DetailView: JSON response with report summary list
    DetailView->>User: Render analysis history count, status, & results dialog
```

### Data Validation and Structure Testing

The integrity of analysis history and saved reports is verified using automated test suites (`tests/test_analysis_result.py`). These tests validate top-level keys (`decision`, `state`, `reports`, `recommendation`) and ensure that downstream components can correctly map report keys to UI tabs [tests/test_analysis_result.py:86-116]().

**Sources**: [frontend/src/views/Stocks/Detail.vue:72-85](), [tests/test_analysis_result.py:80-162]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)

</details>



This page provides a high-level overview of deployment topologies, environment configuration, database management, and operational maintenance for the `TradingAgents-CN` multi-agent LLM financial analysis platform. The system is designed for containerized production and local development using a multi-service architecture encompassing a FastAPI backend (`[app/main.py:16-32]()`), a Vue 3 frontend application, background worker services, MongoDB storage, and Redis caching.

For detailed operational guides, see the child pages:
- [Docker Compose Deployment](#12.1)
- [Environment Configuration](#12.2)
- [Database Setup and Migrations](#12.3)
- [System Monitoring and Maintenance](#12.4)

---

## 12.1 Docker Compose Deployment

The primary production deployment strategy relies on containerized microservices managed via Docker Compose. The environment isolates the backend API, frontend static server (Nginx), database, and caching instances within a dedicated bridge network. Configuration parameters, API keys, and connection strings are injected into the containers at runtime from environment files.

For full instructions on multi-service orchestration, port mappings, scaling workers, and container health configurations, see [Docker Compose Deployment](#12.1).

**Deployment Topology and Code Entity Mapping**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Browser[""User Web Browser""]
        APIClient[""External API Client""]
    end

    subgraph "CodeEntitySpace"
        Frontend[""Vue 3 Frontend<br/>(frontend/src)""]
        FastAPIApp[""FastAPI Application<br/>app/main.py""]
        SettingsMod[""Pydantic Settings<br/>app/core/config.py""]
        MongoConn[""Database Engine<br/>app/core/database.py""]
        RedisCache[""Redis Cache Service""]
    end

    Browser -->|"HTTP"| Frontend
    APIClient -->|"REST/SSE"| FastAPIApp
    Frontend -->|"API Calls"| FastAPIApp
    FastAPIApp -->|"Loads Config"| SettingsMod
    FastAPIApp -->|"Connects DB"| MongoConn
    FastAPIApp -->|"Caches State"| RedisCache
```

Sources: `[app/main.py:16-67]`, `[app/core/config.py:23-80]`

---

## 12.2 Environment Configuration

System configuration is managed through a multi-tier structure prioritizing environment variables, `.env` files, and fallback defaults defined in `[app/core/config.py:23-183]()`. The `Settings` class handles loading database URIs, security tokens, API keys for LLM providers (such as DeepSeek and DashScope), and proxy options (`[app/core/config.py:117-123]()`).

Essential parameters include `MONGODB_CONNECTION_STRING` `[.env.example:19]`, `REDIS_HOST` `[.env.example:30]`, `JWT_SECRET` `[.env.example:41]`, and various model integration keys.

For a comprehensive variable catalog and validation rules, see [Environment Configuration](#12.2).

**Configuration Resolution Flow**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        EnvFile[""Environment File (.env)""]
        SysEnv[""OS Environment Variables""]
    end

    subgraph "CodeEntitySpace"
        ConfigModel[""Settings Class<br/>app/core/config.py""]
        AppMain[""App Startup<br/>app/main.py""]
    end

    EnvFile -->|"Parsed by"| ConfigModel
    SysEnv -->|"Overrides"| ConfigModel
    ConfigModel -->|"Injected into"| AppMain
```

Sources: `[.env.example:1-76]`, `[app/core/config.py:23-58]`

---

## 12.3 Database Setup and Migrations

Persistence relies on MongoDB for structured storage (including user accounts, analysis reports, stock fundamentals, and operational logs) and Redis for fast state caching, queues, and session management (`[app/core/config.py:38-80]()`). Database initialization and collection indexing are triggered automatically upon backend startup via `[app/main.py:30]()`.

Versioned migration scripts and runner utilities under the migration packages manage schema evolution across updates.

For collection schemas, index strategies, and migration execution steps, see [Database Setup and Migrations](#12.3).

**Database & Cache Integration**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DataStore[""Persistent Data Store""]
    end

    subgraph "CodeEntitySpace"
        InitDb[""init_db()<br/>app/core/database.py""]
        ConfigSettings[""Settings<br/>app/core/config.py""]
        MainApp[""Main Application Entry<br/>app/main.py""]
    end

    MainApp -->|"Calls"| InitDb
    InitDb -->|"Reads Connection URIs"| ConfigSettings
    ConfigSettings -->|"Supplies MONGO_URI & REDIS_URL"| DataStore
```

Sources: `[app/main.py:29-30]`, `[app/core/config.py:38-80]`

---

## 12.4 System Monitoring and Maintenance

Production reliability is maintained through built-in health check endpoints, structured logging managers (`[app/core/logging_config.py]()`), scheduled background workers managed by APScheduler (`[app/main.py:63-66]()`), and operation audit middlewares (`[app/middleware/operation_log_middleware.py:62]()`). Periodic cleanup jobs clear expired cache entries and stale task states.

For log rotation configurations, health check probes, and administrative maintenance procedures, see [System Monitoring and Maintenance](#12.4).

Sources: `[app/main.py:21-67]`, `[app/core/config.py:107-111]`

---

# Page: Docker Compose Deployment

# Docker Compose Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/core/logging_config.py](app/core/logging_config.py)
- [app/main.py](app/main.py)
- [config/logging.toml](config/logging.toml)
- [config/logging_docker.toml](config/logging_docker.toml)
- [core/tools/execution_logger.py](core/tools/execution_logger.py)
- [tradingagents/utils/logging_manager.py](tradingagents/utils/logging_manager.py)
- [tradingagents/utils/tool_logging.py](tradingagents/utils/tool_logging.py)

</details>



This document details the multi-service Docker Compose deployment architecture for TradingAgents-CN, covering container orchestration, service configuration, logging subsystems, and operational management. The platform uses a containerized microservices topology containing a FastAPI backend (`app/main.py`), background worker tasks, a Vue 3 frontend, and persistent MongoDB and Redis data stores.

**Related Documentation:**
- For local development setup, see page 2.1 (Installation)
- For environment configuration details, see page 12.2 (Environment Configuration)
- For database setup information, see page 12.3 (Database Setup)

---

## 1. Container Services Topology

The TradingAgents-CN multi-service architecture orchestrates backend, frontend, worker queues, and caching services within an isolated Docker bridge network (`tradingagents-network`).

**Diagram: Docker Compose Service Topology**

```mermaid
graph TB
    subgraph "External Access"
        USER["Users"]
        ADMIN["Administrators"]
    end
    
    subgraph "tradingagents-network"
        FRONTEND["frontend<br/>Container: tradingagents-frontend<br/>Port: 3000:80<br/>Nginx + Vue 3"]
        BACKEND["backend<br/>app/main.py<br/>Container: tradingagents-backend<br/>Port: 8000:8000<br/>FastAPI + Uvicorn"]
        
        MONGO["mongodb<br/>Container: tradingagents-mongodb<br/>Port: 27017:27017"]
        REDIS["redis<br/>Container: tradingagents-redis<br/>Port: 6379:6379"]
        
        subgraph "Management Profile"
            REDIS_CMD["redis-commander<br/>Port: 8081:8081"]
            MONGO_EXP["mongo-express<br/>Port: 8082:8081"]
        end
    end
    
    subgraph "Persistent Storage"
        MONGO_VOL["tradingagents_mongodb_data"]
        REDIS_VOL["tradingagents_redis_data"]
        LOG_VOL["./logs:/app/logs"]
        CONFIG_VOL["./config:/app/config"]
    end
    
    USER --> FRONTEND
    FRONTEND --> BACKEND
    ADMIN --> REDIS_CMD
    ADMIN --> MONGO_EXP
    
    BACKEND --> MONGO
    BACKEND --> REDIS
    REDIS_CMD --> REDIS
    MONGO_EXP --> MONGO
    
    MONGO --> MONGO_VOL
    REDIS --> REDIS_VOL
    BACKEND --> LOG_VOL
    BACKEND --> CONFIG_VOL
```

Sources: [app/main.py:16-67](), [app/core/config.py:23-51]()

---

## 2. Backend Container Architecture and Code Mapping

The backend container executes `app/main.py`, initializing FastAPI, scheduling periodic background sync tasks, registering middleware, and establishing database connectivity managed by `app/core/config.py`.

**Diagram: Backend Service Code Entity Map**

```mermaid
graph TD
    subgraph "Code Entity Space"
        MAIN["app/main.py<br/>FastAPI Entrypoint"]
        CONFIG["app/core/config.py<br/>Settings (BaseSettings)"]
        LOGGING["app/core/logging_config.py<br/>setup_logging()"]
        DB["app/core/database.py<br/>init_db() / close_db()"]
        SYNC_SVC["app/services/<br/>basics_sync_service.py"]
        WORKER["app/worker/<br/>tushare_sync_service.py"]
    end
    
    subgraph "Infrastructure"
        ENV[".env.example<br/>Environment File"]
        MONGO_CLIENT["MongoDB Database"]
        REDIS_CLIENT["Redis Cache"]
    end
    
    MAIN -->|Loads Config| CONFIG
    MAIN -->|Initializes Logging| LOGGING
    MAIN -->|Connects DB| DB
    MAIN -->|Registers Schedulers| SYNC_SVC
    MAIN -->|Invokes Workers| WORKER
    CONFIG -->|Reads| ENV
    DB -->|Client Connection| MONGO_CLIENT
    DB -->|Client Connection| REDIS_CLIENT
```

Sources: [app/main.py:29-67](), [app/core/config.py:23-92](), [app/core/logging_config.py:93-110]()

---

## 3. Configuration and Environment Integration

Environment variables manage service discovery, database connection strings, security secrets, and runtime parameters. The configuration loader (`app/core/config.py`) parses environment definitions mapped from `.env.example`.

### Core Settings Structure

- **MongoDB Parameters**: Configured via `MONGODB_HOST`, `MONGODB_PORT`, `MONGODB_USERNAME`, `MONGODB_PASSWORD`, and `MONGODB_DATABASE`, compiled into `MONGO_URI` [app/core/config.py:38-64]().
- **Redis Parameters**: Configured via `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD`, and `REDIS_DB`, compiled into `REDIS_URL` [app/core/config.py:65-80]().
- **JWT & Security**: Mandates `JWT_SECRET` and `CSRF_SECRET` validation outside debug modes [app/core/config.py:81-86]().

Sources: [app/core/config.py:23-136](), [.env.example:14-57]()

---

## 4. Logging Subsystem Architecture

Logging within the containerized deployment is managed jointly by `app/core/logging_config.py` and `tradingagents/utils/logging_manager.py`. It supports environment profile resolution (e.g., `config/logging_docker.toml` vs `config/logging.toml`) and multi-process concurrent log rotation via `concurrent-log-handler`.

**Diagram: Logging Configuration & Routing**

```mermaid
graph LR
    subgraph "Initialization"
        ENV_PROF["LOGGING_PROFILE=docker"]
        RESOLVE["resolve_logging_cfg_path()"]
    end
    
    subgraph "Profiles"
        TOML_DOCKER["config/logging_docker.toml"]
        TOML_DEFAULT["config/logging.toml"]
    end
    
    subgraph "Handlers"
        SETUP["setup_logging()"]
        CONCURRENT["ConcurrentRotatingFileHandler"]
        STDOUT["Stdout / Console"]
    end
    
    ENV_PROF --> RESOLVE
    RESOLVE -->|Docker Env| TOML_DOCKER
    RESOLVE -->|Default| TOML_DEFAULT
    TOML_DOCKER --> SETUP
    TOML_DEFAULT --> SETUP
    SETUP --> CONCURRENT
    SETUP --> STDOUT
```

Sources: [app/core/logging_config.py:34-42](), [app/core/logging_config.py:93-113](), [config/logging_docker.toml:22-52]()

---

## 5. Startup Sequence and Operational Management

### Container Startup Order

1. **MongoDB & Redis**: Initialize underlying storage containers with volume mounts and ping healthchecks.
2. **Backend**: Starts after database health status returns `healthy`. `app/main.py` validates settings, registers routers, and sets up APScheduler background tasks.
3. **Frontend**: Serves the Vue 3 distribution via Nginx once the backend health endpoint (`/api/health`) responds successfully.

### Log and Audit Maintenance

Tool executions and data queries are audited via `core/tools/execution_logger.py` [core/tools/execution_logger.py:15-63]() and decorated logging functions (`log_tool_call` and `log_data_source_call`) in `tradingagents/utils/tool_logging.py` [tradingagents/utils/tool_logging.py:25-144]().

Sources: [app/main.py:29-67](), [core/tools/execution_logger.py:15-77](), [tradingagents/utils/tool_logging.py:25-66]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)
- [tests/quick_test.py](tests/quick_test.py)
- [tests/simple_env_test.py](tests/simple_env_test.py)
- [tests/test_data_sources_comprehensive.py](tests/test_data_sources_comprehensive.py)
- [tests/test_data_sources_simple.py](tests/test_data_sources_simple.py)
- [tests/test_env_config.py](tests/test_env_config.py)
- [tests/test_final_config.py](tests/test_final_config.py)
- [tests/test_mongodb_utils.py](tests/test_mongodb_utils.py)
- [tests/test_smart_system.py](tests/test_smart_system.py)
- [tests/verify_config.py](tests/verify_config.py)
- [tradingagents/config/database_config.py](tradingagents/config/database_config.py)
- [tradingagents/config/mongodb_utils.py](tradingagents/config/mongodb_utils.py)

</details>



## Purpose and Scope

This page documents the environment-based configuration system for TradingAgents-CN, including configuration files, environment variables, and the loading mechanism. Environment configuration controls database connections, API credentials, service settings, and deployment-specific parameters.

For runtime configuration management through the web UI and database, see [Configuration System](#7). For LLM provider-specific configuration, see [LLM Provider Configuration](#7.2). For data source configuration, see [Data Source Configuration](#7.3).

Sources: [.env.example:1-12](), [app/core/config.py:1-25]()

---

## Configuration Files Overview

TradingAgents-CN uses multiple environment configuration files for different deployment scenarios:

### Configuration File Hierarchy

```mermaid
graph TB
    EnvExample[".env.example<br/>(Template File)"]
    EnvLocal[".env<br/>(Local Development)"]
    EnvDocker[".env.docker<br/>(Docker Deployment)"]
    
    EnvExample -->|"Copy & Customize"| EnvLocal
    EnvExample -->|"Reference"| EnvDocker
    
    EnvLocal -->|"Loaded by"| LocalApp["Local Application<br/>python app/main.py"]
    EnvDocker -->|"Loaded by"| DockerApp["Docker Container<br/>docker-compose up"]
    
    LocalApp --> SettingsClass["Settings Class<br/>app/core/config.py"]
    DockerApp --> SettingsClass
    
    SettingsClass --> Application["Running Application<br/>with merged config"]
```
Sources: [.env.example:1-10](), [app/core/config.py:23-35]()

### File Descriptions

| File | Purpose | Version Control | Environment |
|------|---------|----------------|-------------|
| `.env.example` | Configuration template with all available options and documentation | ✅ Committed | Reference |
| `.env` | Local development configuration with actual credentials | ❌ Gitignored | Local |
| `.env.docker` | Docker-specific configuration with container service names | ❌ Gitignored | Docker |

Sources: [.env.example:1-11](), [app/main.py:108-118]()

---

## Configuration Loading Mechanism

### Pydantic Settings Integration

The system uses Pydantic Settings (`BaseSettings` and `SettingsConfigDict`) to load and validate environment variables with type safety:

```mermaid
graph LR
    EnvFile[".env File"]
    EnvVars["Environment Variables<br/>(System/Docker)"]
    Defaults["Code Defaults<br/>Field(default=...)"]
    
    EnvFile --> PydanticSettings["Pydantic Settings<br/>app/core/config.py"]
    EnvVars --> PydanticSettings
    Defaults --> PydanticSettings
    
    PydanticSettings -->|"Priority: ENV > File > Default"| ValidatedConfig["Validated Settings<br/>settings instance"]
    
    ValidatedConfig --> AppMain["app/main.py<br/>Application Startup"]
    ValidatedConfig --> ConfigBridge["config_bridge.py<br/>TradingAgents Core"]
    ValidatedConfig --> Services["Service Classes<br/>(Database, Cache, etc)"]
```
Sources: [app/core/config.py:1-30](), [app/main.py:29-32]()

### Settings Class Structure

The `Settings` class in `app/core/config.py` defines all configuration parameters with types and defaults [app/core/config.py:23-50]():

```python
class Settings(BaseSettings):
    # Basic Configuration
    DEBUG: bool = Field(default=True)
    HOST: str = Field(default="0.0.0.0")
    PORT: int = Field(default=8000)
    
    # Database Configuration
    MONGODB_HOST: str = Field(default="localhost")
    MONGODB_PORT: int = Field(default=27017)
    # ...
```

**Key Features**:
- **Type Validation**: Automatic type conversion and validation via Pydantic [app/core/config.py:1-3]()
- **Default Values**: Fallback values if not specified [app/core/config.py:23-50]()
- **Property Methods**: Dynamic configuration like `MONGO_URI` [app/core/config.py:53-59]() and `REDIS_URL` [app/core/config.py:74-80]()

Sources: [app/core/config.py:23-80]()

### Legacy Environment Variable Handling

The system maintains backward compatibility with deprecated variable names (`API_HOST`, `API_PORT`, `API_DEBUG`) by mapping them dynamically at module load time:

```python
# Legacy env var aliases (deprecated): map API_HOST/PORT/DEBUG -> HOST/PORT/DEBUG
_LEGACY_ENV_ALIASES = {
    "API_HOST": "HOST",
    "API_PORT": "PORT",
    "API_DEBUG": "DEBUG",
}
```
Sources: [app/core/config.py:8-21]()

---

## Environment Variable Categories

### Database Configuration

#### MongoDB Settings & Connection Strings

MongoDB connection strings are centrally constructed via `build_mongodb_connection_string()` in `tradingagents/config/mongodb_utils.py` [tradingagents/config/mongodb_utils.py:11-78]():

```mermaid
graph TB
    subgraph "MongoDB Configuration"
        MONGODB_HOST["MONGODB_HOST<br/>default: localhost"]
        MONGODB_PORT["MONGODB_PORT<br/>default: 27017"]
        MONGODB_USERNAME["MONGODB_USERNAME"]
        MONGODB_PASSWORD["MONGODB_PASSWORD"]
        MONGODB_DATABASE["MONGODB_DATABASE<br/>default: tradingagents"]
        MONGODB_AUTH_SOURCE["MONGODB_AUTH_SOURCE<br/>default: admin"]
    end
    
    subgraph "Computed Properties & Utils"
        MONGO_URI["MONGO_URI<br/>app/core/config.py"]
        MONGO_DB["MONGO_DB<br/>app/core/config.py"]
        BUILD_FUNC["build_mongodb_connection_string()<br/>tradingagents/config/mongodb_utils.py"]
    end
    
    MONGODB_HOST --> BUILD_FUNC
    MONGODB_PORT --> BUILD_FUNC
    MONGODB_USERNAME --> BUILD_FUNC
    MONGODB_PASSWORD --> BUILD_FUNC
    MONGODB_DATABASE --> BUILD_FUNC
    MONGODB_AUTH_SOURCE --> BUILD_FUNC
    
    BUILD_FUNC --> MONGO_URI
    MONGODB_DATABASE --> MONGO_DB
```
Sources: [app/core/config.py:38-64](), [tradingagents/config/mongodb_utils.py:11-78]()

#### Redis Settings

```mermaid
graph TB
    subgraph "Redis Configuration"
        REDIS_HOST["REDIS_HOST<br/>default: localhost"]
        REDIS_PORT["REDIS_PORT<br/>default: 6379"]
        REDIS_PASSWORD["REDIS_PASSWORD"]
        REDIS_DB["REDIS_DB<br/>default: 0"]
        REDIS_MAX_CONNECTIONS["REDIS_MAX_CONNECTIONS<br/>default: 20"]
    end
    
    subgraph "Computed Property"
        REDIS_URL["REDIS_URL<br/>app/core/config.py"]
        REDIS_BUILD["build_redis_connection_string()<br/>tradingagents/config/mongodb_utils.py"]
    end
    
    REDIS_HOST --> REDIS_BUILD
    REDIS_PORT --> REDIS_BUILD
    REDIS_PASSWORD --> REDIS_BUILD
    REDIS_DB --> REDIS_BUILD
    
    REDIS_BUILD --> REDIS_URL
```
Sources: [app/core/config.py:65-80](), [tradingagents/config/mongodb_utils.py:110-164]()

---

### Security Configuration

#### JWT Authentication & CSRF

| Variable | Default | Purpose |
|----------|---------|---------|
| `JWT_SECRET` | `"change-me-in-production"` | Secret key for JWT signing |
| `JWT_ALGORITHM` | `"HS256"` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Access token validity period |
| `CSRF_SECRET` | `"change-me-csrf-secret"` | CSRF protection secret token |

Sources: [app/core/config.py:81-86](), [app/core/config.py:135-136]()

---

### LLM Provider Configuration

Environment variables for Large Language Model API credentials supply bootstrap parameters before runtime database overrides take effect:

```mermaid
graph TB
    subgraph "LLM Environment Variables"
        DASHSCOPE_API_KEY["DASHSCOPE_API_KEY"]
        DEEPSEEK_API_KEY["DEEPSEEK_API_KEY"]
        DEEPSEEK_BASE_URL["DEEPSEEK_BASE_URL"]
        OPENAI_API_KEY["OPENAI_API_KEY"]
        AI302_API_KEY["AI302_API_KEY"]
    end
    
    DASHSCOPE_API_KEY --> Settings["Settings Class<br/>app/core/config.py"]
    DEEPSEEK_API_KEY --> Settings
    OPENAI_API_KEY --> Settings
    AI302_API_KEY --> Settings
    
    Settings --> AppMain["app/main.py"]
```
Sources: [.env.example:81-193](), [app/core/config.py:1-30]()

---

### Data Source Configuration

```bash
# Default Chinese stock data source selection
DEFAULT_CHINA_DATA_SOURCE=akshare  # Options: akshare, tushare, baostock
```
Sources: [.env.example:96-98]()

---

## Configuration Validation and Startup Summary

The application prints a structured configuration summary at startup via `_print_config_summary()` in `app/main.py` [app/main.py:94-174]():

```mermaid
graph TB
    Startup["Application Startup<br/>app/main.py lifespan"]
    
    Startup --> PrintConfig["_print_config_summary()<br/>app/main.py:94-174"]
    
    PrintConfig --> EnvFileCheck["Check .env file locations<br/>Display file preview"]
    PrintConfig --> SettingsCheck["Pydantic Settings Status<br/>ENV vs Default values"]
    PrintConfig --> DatabaseCheck["Database Connections<br/>MongoDB/Redis"]
    
    EnvFileCheck --> LogOutput["Logger Output<br/>logging_manager"]
    SettingsCheck --> LogOutput
    DatabaseCheck --> LogOutput
```
Sources: [app/main.py:94-174](), [app/core/logging_config.py:1-30]()

---

## Best Practices and Testing

Automated tests under `tests/` ensure that environment files and configuration loaders work seamlessly [tests/test_env_config.py:10-143](), [tests/test_final_config.py:9-130](), [tests/test_mongodb_utils.py:19-44]():

1. **Never commit `.env` or `.env.docker` files** to version control.
2. **Change default secrets** like `JWT_SECRET` and `CSRF_SECRET` in production.
3. **Run configuration verification scripts** (`tests/verify_config.py` or `tests/test_env_config.py`) to validate local settings prior to deployment.

Sources: [.env.example:1-4](), [tests/test_env_config.py:10-143]()

---

# Page: Database Setup and Migrations

# Database Setup and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/database.py](app/core/database.py)
- [migrations/base.py](migrations/base.py)
- [migrations/runner.py](migrations/runner.py)
- [migrations/v2_0_0.py](migrations/v2_0_0.py)
- [migrations/v2_0_1.py](migrations/v2_0_1.py)
- [migrations/v2_1_0.py](migrations/v2_1_0.py)
- [migrations/v3_0_0-beta_4.py](migrations/v3_0_0-beta_4.py)
- [migrations/v3_0_0.py](migrations/v3_0_0.py)
- [migrations/v3_2_0.py](migrations/v3_2_0.py)
- [tests/0.1.14/create_sample_reports.py](tests/0.1.14/create_sample_reports.py)
- [tests/0.1.14/test_analysis_save.py](tests/0.1.14/test_analysis_save.py)
- [tests/0.1.14/test_data_structure.py](tests/0.1.14/test_data_structure.py)
- [tests/test_analysis_result.py](tests/test_analysis_result.py)
- [tests/test_mongodb_check.py](tests/test_mongodb_check.py)
- [tests/test_reports_api.py](tests/test_reports_api.py)
- [tests/verify_mongodb_data.py](tests/verify_mongodb_data.py)
- [tradingagents/config/database_manager.py](tradingagents/config/database_manager.py)

</details>



## Purpose and Scope

This document details the database infrastructure setup, connection management, collection structures, indexing strategies, and automated migration runner for TradingAgents-CN. It covers both MongoDB (primary persistence and vector storage) and Redis (caching and state tracking). For general environment setup, see [Environment Configuration](#12.2) [app/core/database.py:1-4](); for health monitoring, see [System Monitoring and Maintenance](#12.4) [app/core/database.py:171-192]().

---

## Database Architecture Overview

TradingAgents-CN implements a dual-database pattern consisting of MongoDB as the primary store for state, analysis reports, and vector embeddings, alongside Redis for session caching, task queues, and progress tracking [app/core/database.py:40-50]().

```mermaid
graph TB
    subgraph "Application Layer"
        FastAPI["FastAPI Backend<br/>app/main.py"]
        CLI["CLI Interface<br/>cli/main.py"]
        Worker["Analysis Worker<br/>app/worker/analysis_worker.py"]
    end
    
    subgraph "Database Connection Layer"
        DBMgr["DatabaseManager / init_db<br/>app/core/database.py"]
        MongoMotor["AsyncIOMotorClient"]
        RedisClient["redis.asyncio.Redis"]
    end
    
    subgraph "MongoDB Instance"
        MongoDB["MongoDB 4.4+<br/>Port: 27017"]
        DBTradingAgents["Database: tradingagents"]
        
        subgraph "Collections & Indexes"
            Reports["analysis_reports"]
            Configs["system_configs & agent_configs"]
            Vectors["Vector Collections & mem0_memories"]
            History["migration_history"]
        end
    end
    
    subgraph "Redis Instance"
        Redis["Redis 7-alpine<br/>Port: 6379"]
        RedisDB["DB 0: Sessions, Cache & Queue"]
    end
    
    FastAPI --> DBMgr
    CLI --> DBMgr
    Worker --> DBMgr
    
    DBMgr --> MongoMotor
    DBMgr --> RedisClient
    
    MongoMotor --> MongoDB
    MongoDB --> DBTradingAgents
    DBTradingAgents --> Reports
    DBTradingAgents --> Configs
    DBTradingAgents --> Vectors
    DBTradingAgents --> History
    
    RedisClient --> Redis
    Redis --> RedisDB
```

**Sources:** [app/core/database.py:40-50](), [migrations/runner.py:20-22](), [migrations/v3_0_0.py:44-179]()

---

## Configuration and Connection Management

Database connections are managed via asynchronous connection pools in FastAPI (`app/core/database.py`) and an intelligent connection manager for background utilities (`tradingagents/config/database_manager.py`) [app/core/database.py:57-141](), [tradingagents/config/database_manager.py:19-40]().

```mermaid
graph LR
    Env[".env / Environment Variables"]
    Settings["app/core/config.py Settings"]
    AsyncDB["DatabaseManager<br/>app/core/database.py"]
    SyncDB["DatabaseManager<br/>tradingagents/config/database_manager.py"]
    
    Env --> Settings
    Settings --> AsyncDB
    Settings --> SyncDB
    
    AsyncDB -->|"Motor Async Client"| MongoAsync["MongoDB Async"]
    AsyncDB -->|"aioredis Pool"| RedisAsync["Redis Async"]
    
    SyncDB -->|"PyMongo Client"| MongoSync["MongoDB Sync"]
    SyncDB -->|"redis-py Client"| RedisSync["Redis Sync"]
```

### Connection Pooling and Fallback
- **MongoDB**: Configured with customizable connection pools (`MONGO_MIN_CONNECTIONS`, `MONGO_MAX_CONNECTIONS`) and timeout boundaries (`MONGO_CONNECT_TIMEOUT_MS`, `MONGO_SOCKET_TIMEOUT_MS`) [app/core/database.py:70-87]().
- **Redis**: Features automatic fallback mechanisms [app/core/database.py:120-131](). If authentication fails due to an unconfigured password on a local instance, the client automatically retries without credentials [app/core/database.py:27-39]().

**Sources:** [app/core/database.py:57-141](), [tradingagents/config/database_manager.py:19-170]()

---

## Collection Structure and Indexing

MongoDB stores business models, configuration states, vector embeddings, and migration audit logs across several specialized collections [migrations/v3_0_0.py:44-179](), [migrations/v3_2_0.py:26-50]().

| Collection Name | Document Schema Purpose | Primary Indexes |
|-----------------|-------------------------|-----------------|
| `analysis_reports` | Persists execution findings, states, and markdown reports | `task_id_1`, `stock_symbol`, `created_at` |
| `agent_configs` | Workshop Agent metadata, statuses, and category settings | `agent_id` (Unique), `enabled_version_runtime_status`, `workflow_stage_1` [migrations/v3_0_0.py:45-66]() |
| `agent_versions` | Version control records for user-built or system agents | `version_id` (Unique), `spec_id_version_desc` [migrations/v3_0_0.py:69-85]() |
| `agent_specs` | Agent blueprint specifications and ownership data | `spec_id` (Unique), `owner_user_id_1` [migrations/v3_0_0.py:88-105]() |
| `agent_workshop_sessions` | Interactive workspace sessions for agent generation | `session_id` (Unique), `user_id_created_at_desc` [migrations/v3_0_0.py:107-128]() |
| `skill_bindings` | Skill-to-Agent associations | `skill_id_agent_id` (Unique), `agent_id_1` [migrations/v3_0_0.py:144-155]() |
| `tool_execution_logs` | Audit trail for agent tool invocation outputs and status | `execution_id_1`, `agent_id_timestamp_desc` [migrations/v3_0_0.py:158-178]() |
| `user_manual_v3` / `knowledge_finance` | Flat vector collections with raw text and embedded vectors | `title_idx`, `manual_type_idx`, `provider_idx`, `agent_id_idx` [migrations/v3_2_0.py:26-42]() |
| `mem0_memories_*` | Nested payload vector collections for agent memory subsystems | `payload.user_id`, `payload.agent_id`, `payload.scope` [migrations/v3_2_0.py:31-50]() |
| `migration_history` | Audit log tracking executed database migration versions | `version`, `applied_at`, `status` [migrations/runner.py:20-22](), [migrations/v2_1_0.py:39-41]() |

**Sources:** [migrations/v3_0_0.py:44-179](), [migrations/v3_2_0.py:26-50](), [migrations/runner.py:20-22]()

---

## Database Migrations Engine

Database schema upgrades and index provisions are managed programmatically via `MigrationRunner` located in `migrations/runner.py` [migrations/runner.py:17-201]().

```mermaid
sequenceDiagram
    participant CLI as "Migration Command / Startup"
    participant Runner as "MigrationRunner<br/>migrations/runner.py"
    participant History as "migration_history collection"
    participant Mod as "Versioned Migration Script<br/>migrations/v*.py"
    
    CLI->>Runner: discover_migrations()
    Runner->>Runner: Scan pkgutil for modules starting with 'v'
    Runner->>Runner: Sort modules by version tuple
    
    CLI->>Runner: run_pending()
    Runner->>History: get_applied_versions()
    History-->>Runner: List of successful versions
    
    loop For each unapplied migration
        Runner->>Mod: await upgrade(db)
        Mod-->>Runner: Schema changes / indexes created
        Runner->>History: Insert success/failure record
    end
    
    Runner-->>CLI: Return execution results
```

### Key Functions in `MigrationRunner`
- `discover_migrations()`: Dynamically scans the `migrations` package for files matching `v*.py`, extracts `VERSION`, `DESCRIPTION`, `upgrade`, and `downgrade` hooks, and sorts them via semantic versioning keys (`_version_key`) [migrations/runner.py:30-70, 187-200]().
- `get_applied_versions()`: Queries `migration_history` for records where `status == "success"` [migrations/runner.py:72-79]().
- `run_pending()`: Identifies unapplied migration items and executes `upgrade(db)` sequentially, recording execution telemetry (`duration_ms`, `applied_at`, `status`) [migrations/runner.py:81-112, 131-171]().

**Sources:** [migrations/runner.py:17-201]()

---

## Versioned Migration Scripts

Migration modules implement idempotent schema adjustments and index creation rules so they can be run repeatedly without adverse side effects [migrations/v3_0_0.py:13-14](), [migrations/v3_2_0.py:14]().

```mermaid
graph TB
    subgraph "Migration Version Modules"
        V210["migrations/v2_1_0.py<br/>Index: migration_history & stock_industry_mappings"]
        V300["migrations/v3_0_0.py<br/>Indexes: agent_configs, agent_specs, skill_bindings, tool_execution_logs"]
        V320["migrations/v3_2_0.py<br/>Indexes: MongoDB Vector Stores & mem0 payload filters"]
    end
    
    Runner["MigrationRunner"] --> V210
    Runner --> V300
    Runner --> V320
    
    V210 --> SafeCreate["_create_index_safely()<br/>Idempotent Error Catching"]
    V300 --> SafeCreate
    V320 --> SafeCreate
```

### Script Highlights
- **`migrations/v2_1_0.py`**: Ensures baseline indexes on `migration_history` and `stock_industry_mappings` [migrations/v2_1_0.py:36-58]().
- **`migrations/v3_0_0.py`**: Provisions collections and unique/compound indexes for the agent workshop, agent versions, session management, skill bindings, and tool execution logs [migrations/v3_0_0.py:41-179]().
- **`migrations/v3_2_0.py`**: Manages the architectural transition of vector store backends from Qdrant to MongoDB, provisioning metadata filter indexes for flat vector collections and nested `mem0` payload structures (`_FLAT_INDEX_FIELDS`, `_MEM0_PAYLOAD_INDEX_FIELDS`) [migrations/v3_2_0.py:2-50, 79-128]().

**Sources:** [migrations/v2_1_0.py:36-58](), [migrations/v3_0_0.py:41-179](), [migrations/v3_2_0.py:2-148]()

---

## Health Checks and Troubleshooting

System health check endpoints query both MongoDB and Redis drivers to verify end-to-end database connectivity [app/core/database.py:171-192]().

- **MongoDB Health Probe**: Executes an `admin.command('ping')` to verify server responsiveness [app/core/database.py:186]().
- **Redis Health Probe**: Invokes `client.ping()` across the connection pool.

Common connection issues, such as authentication mismatches or socket timeouts, are mitigated by the built-in retry and fallback logic defined in `DatabaseManager` [app/core/database.py:27-39, 120-131]().

**Sources:** [app/core/database.py:27-39, 120-131, 171-192]()

---

# Page: System Monitoring and Maintenance

# System Monitoring and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/logging_config.py](app/core/logging_config.py)
- [app/middleware/operation_log_middleware.py](app/middleware/operation_log_middleware.py)
- [app/models/operation_log.py](app/models/operation_log.py)
- [app/routers/logs.py](app/routers/logs.py)
- [app/routers/operation_logs.py](app/routers/operation_logs.py)
- [app/services/log_export_service.py](app/services/log_export_service.py)
- [app/services/operation_log_service.py](app/services/operation_log_service.py)
- [config/logging.toml](config/logging.toml)
- [config/logging_docker.toml](config/logging_docker.toml)
- [core/tools/execution_logger.py](core/tools/execution_logger.py)
- [frontend/src/api/logs.ts](frontend/src/api/logs.ts)
- [frontend/src/api/operationLogs.ts](frontend/src/api/operationLogs.ts)
- [tradingagents/utils/logging_manager.py](tradingagents/utils/logging_manager.py)
- [tradingagents/utils/tool_logging.py](tradingagents/utils/tool_logging.py)

</details>



## Purpose and Scope

This document covers the monitoring, maintenance, and health validation capabilities of the TradingAgents-CN system. It explains the built-in health checks, monitoring endpoints, logging infrastructure (`app/core/logging_config.py`, `tradingagents/utils/logging_manager.py`), log export services (`app/services/log_export_service.py`), operation log auditing (`app/services/operation_log_service.py`, `app/middleware/operation_log_middleware.py`), cache management strategies, database maintenance procedures, and diagnostic tools available for system administrators.

For system deployment and configuration, see [Deployment](#12). For troubleshooting common issues, see [Troubleshooting Guide](#16.3). For database setup details, see [Database Setup and Migrations](#12.3).

---

## Health Check System

### Health Check Architecture

The system implements multi-layer health checks across all critical components to ensure system availability and early fault detection.

```mermaid
graph TB
    subgraph "Health Check Entry Points"
        HTTPAPI["HTTP Health Endpoint<br/>GET /api/health"]
        DockerHealthCheck["Docker Health Check<br/>curl -f /api/health"]
    end
    
    subgraph "Component Health Validators"
        DBHealth["MongoDB Health<br/>db.command('ping')"]
        RedisHealth["Redis Health<br/>redis.ping()"]
        AppHealth["Application Health<br/>startup_complete flag"]
        SchedulerHealth["Scheduler Health<br/>scheduler.running"]
    end
    
    subgraph "Health Check Response"
        HealthStatus["Health Status<br/>healthy/degraded/unhealthy"]
        ComponentDetails["Component Details<br/>MongoDB/Redis/App/Scheduler"]
        Timestamp["Check Timestamp<br/>datetime.utcnow()"]
    end
    
    HTTPAPI --> DBHealth
    HTTPAPI --> RedisHealth
    HTTPAPI --> AppHealth
    HTTPAPI --> SchedulerHealth
    DockerHealthCheck --> HTTPAPI
    
    DBHealth --> HealthStatus
    RedisHealth --> HealthStatus
    AppHealth --> HealthStatus
    SchedulerHealth --> HealthStatus
    
    HealthStatus --> ComponentDetails
    ComponentDetails --> Timestamp
```

Sources: `app/main.py` [51-56](), `docker-compose.yml` [51-56]()

### Health Check Endpoint

The primary health check endpoint is `/api/health`, which validates all critical system components.

**Endpoint Definition:**
- **URL:** `GET /api/health`
- **Response Format:** JSON
- **Timeout:** 10 seconds (Docker health check)
- **Authentication:** None (public endpoint)

**Response Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `status` | string | Overall system status: `healthy`, `degraded`, `unhealthy` |
| `timestamp` | string | ISO 8601 timestamp of the check |
| `components` | object | Status of individual components |
| `components.mongodb` | object | MongoDB connection status |
| `components.redis` | object | Redis connection status |
| `components.application` | object | Application startup status |
| `components.scheduler` | object | Background scheduler status |

Sources: `app/routers/health.py` [], `app/main.py` [686]()

---

## Log Management and Operation Auditing

### Logging Architecture & Configuration

TradingAgents-CN utilizes a robust logging setup configurable via TOML profiles (`config/logging.toml`, `config/logging_docker.toml`) and managed by `app/core/logging_config.py` and `tradingagents/utils/logging_manager.py`. It features multi-process safe concurrent rotating file handlers (`ConcurrentRotatingFileHandler`), JSON formatters (`SimpleJsonFormatter`, `StructuredFormatter`), and noise filtering (`ErrorLogNoiseFilter`).

```mermaid
graph TB
    subgraph "Code Entity Space: Logging Components"
        SetupLogging["setup_logging()<br/>app/core/logging_config.py"]
        ResolvePath["resolve_logging_cfg_path()<br/>config/logging.toml or logging_docker.toml"]
        ConcurrentHandler["ConcurrentRotatingFileHandler<br/>Multi-process Safe I/O"]
        TradingLogger["TradingAgentsLogger<br/>tradingagents/utils/logging_manager.py"]
        ToolLogger["tool_logger<br/>tradingagents/utils/tool_logging.py"]
    end
    
    subgraph "Log Routing & Output"
        ConsoleStream["Console Output<br/>stdout (Colored/Plain)"]
        FileStream["File Rotation<br/>logs/tradingagents.log<br/>logs/webapi.log<br/>logs/worker.log"]
        ErrorStream["Error File<br/>logs/error.log"]
    end
    
    ResolvePath --> SetupLogging
    SetupLogging --> ConcurrentHandler
    ConcurrentHandler --> FileStream
    TradingLogger --> ConsoleStream
    TradingLogger --> FileStream
    ToolLogger --> ErrorStream
```

Sources: `app/core/logging_config.py` [1-177](), `tradingagents/utils/logging_manager.py` [37-195](), `config/logging.toml` [1-41]()

### Log Export and Analysis Service

The `LogExportService` class (`app/services/log_export_service.py`) and its associated router (`app/routers/logs.py`) enable administrative users to query, filter, inspect, and export log files (`.log`, `.zip`).

```mermaid
graph LR
    subgraph "Code Entity Space: Log Export & API"
        VueClient["OperationLogsApi<br/>frontend/src/api/operationLogs.ts"]
        LogRouter["Logs Router<br/>app/routers/logs.py"]
        ExportService["LogExportService<br/>app/services/log_export_service.py"]
        LogFiles["Log Storage<br/>./logs/*.log*"]
    end
    
    VueClient -->|"/api/system-logs/*"| LogRouter
    LogRouter --> ExportService
    ExportService -->|"list_log_files() / read_log_file()"| LogFiles
    ExportService -->|"export_logs()"| LogRouter
```

Sources: `app/services/log_export_service.py` [18-127](), `app/routers/logs.py` [66-170](), `frontend/src/api/operationLogs.ts` [97-169]()

### Operation Audit Logs

User actions and system operations are automatically tracked via `OperationLogMiddleware` (`app/middleware/operation_log_middleware.py`) and persisted through `OperationLogService` (`app/services/operation_log_service.py`) in the MongoDB `operation_logs` collection.

**Operation Log Data Model (`app/models/operation_log.py`):**
- **`OperationLogCreate`**: Pydantic schema for inbound log entries (`action_type`, `action`, `details`, `success`, `duration_ms`, `ip_address`, `user_agent`).
- **`OperationLogResponse`**: Serialized response including MongoDB `_id` mapped to `id` and ISO-formatted timestamps.
- **`ActionType`**: Enum/Constants covering `STOCK_ANALYSIS`, `CONFIG_MANAGEMENT`, `CACHE_OPERATION`, `DATA_IMPORT`, `USER_LOGIN`, `USER_MANAGEMENT`, and `REPORT_GENERATION`.

**API Endpoints (`app/routers/operation_logs.py`):**
- `GET /api/logs/list`: Paginated operation log retrieval with filtering by date, `action_type`, `success`, and keyword.
- `GET /api/logs/stats`: Aggregates success rates, action type distributions, and hourly execution frequencies over a sliding window (`days`).
- `POST /api/logs/clear`: Prunes operation logs older than `days` or matching `action_type`.
- `GET /api/logs/export/csv`: Streams operation logs as a downloadable CSV.

Sources: `app/middleware/operation_log_middleware.py` [27-120](), `app/services/operation_log_service.py` [24-125](), `app/routers/operation_logs.py` [25-147](), `app/models/operation_log.py` [11-113]()

---

## Scheduled Task Monitoring

### Scheduler Architecture

The system uses APScheduler (AsyncIOScheduler) to manage all background tasks, including data synchronization, cache cleanup, and health checks.

```mermaid
graph TB
    subgraph "Scheduler Initialization"
        LifespanManager["lifespan() context manager<br/>app/main.py"]
        SchedulerSetup["AsyncIOScheduler<br/>timezone=Asia/Shanghai"]
        JobRegistration["Register Jobs<br/>CronTrigger/IntervalTrigger"]
    end
    
    subgraph "Scheduled Jobs Categories"
        BasicsSync["Stock Basics Sync<br/>Multi-source basics sync<br/>CRON: 06:30 daily"]
        QuotesIngest["Quotes Ingestion<br/>Real-time quotes<br/>Interval: 360s"]
        TushareSync["Tushare Sync Jobs<br/>Basic/Quotes/Historical/Financial"]
        AKShareSync["AKShare Sync Jobs<br/>Basic/Quotes/Historical/Financial"]
        BaoStockSync["BaoStock Sync Jobs<br/>Basic/Daily/Historical"]
        NewsSync["News Sync Job<br/>CRON: 0 */2 * * *"]
    end
    
    subgraph "Job Management"
        SchedulerInstance["Scheduler Instance<br/>set_scheduler_instance()"]
        APIEndpoints["Scheduler API<br/>/api/scheduler/jobs"]
    end
    
    LifespanManager --> SchedulerSetup
    SchedulerSetup --> JobRegistration
    
    JobRegistration --> BasicsSync
    JobRegistration --> QuotesIngest
    JobRegistration --> TushareSync
    JobRegistration --> AKShareSync
    JobRegistration --> BaoStockSync
    JobRegistration --> NewsSync
    
    SchedulerSetup --> SchedulerInstance
    SchedulerInstance --> APIEndpoints
```

Sources: `app/main.py` [271-579]()

---

## Cache Management

### Cache Architecture

TradingAgents-CN implements a multi-tier caching strategy (Application memory, MongoDB collections, Redis keys, and File system caches) to optimize performance and reduce external API calls. Automated cleanup is supported via maintenance scripts located under `scripts/maintenance/cleanup_cache.py`.

Sources: `app/core/config.py` [119-121](), `config/logging.toml` [121-127]()

---

## Maintenance Best Practices

### Daily & Weekly Checklists

| Task | Frequency | Action | Tool/Command |
|------|-----------|--------|--------------|
| Health Check | Daily | Verify all services healthy | `curl http://localhost:8000/api/health` |
| Log Review | Daily | Check for errors and warnings | `grep ERROR logs/tradingagents.log` |
| Operation Log Audit | Daily | Review operation audit logs | Frontend `/logs` view or `OperationLogsApi` |
| Cache Cleanup | Weekly | Remove old cache entries | `python scripts/maintenance/cleanup_cache.py` |
| Database Backup | Monthly | Full database backup | `mongodump` command |

Sources: `app/services/log_export_service.py` [45-101](), `app/routers/operation_logs.py` [25-96]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)

</details>



This page serves as the high-level overview and entry point for contributors looking to extend, test, maintain, or contribute to the **TradingAgents-CN** multi-agent LLM financial analysis platform. The codebase combines a Vue 3 frontend (`frontend/`), a FastAPI backend (`app/`), a modular agent and workflow platform (`core/`), and a quantitative engine (`tradingagents/`). 

For deep technical details, implementation specifics, and step-by-step instructions, please navigate to the child pages linked below.

Sources: [README.md:1-174](), [CONTRIBUTING.md:1-117]()

---

## 13.1 Project Structure

The repository is organized into distinct top-level directories separating the application layer, core intelligence engine, legacy adapters, user interfaces, documentation, and test suites. 

For a complete breakdown of directory layouts including `app/`, `core/`, `tradingagents/`, `frontend/`, `cli/`, `skills/`, `migrations/`, `docs/`, `e2e/`, `tests/`, `utils/`, `assets/`, `prompts/`, and `reports/`, see the child page:
- **[Project Structure](#13.1)** (Child Page)

```mermaid
graph TD
    Root["TradingAgents-CN Root"] --> App["app/ (FastAPI Backend & Routers)"]
    Root --> Core["core/ (Workflow Engine, Tools, Memory, LLM)"]
    Root --> TradingAgents["tradingagents/ (Legacy Engine & Adapters)"]
    Root --> Frontend["frontend/ (Vue 3 UI & Pinia Stores)"]
    Root --> CLI["cli/ (Command Line Interface & Init)"]
    Root --> Tests["tests/ & e2e/ (Pytest & Playwright Suites)"]
    Root --> Migrations["migrations/ (DB Runners & Version Scripts)"]

    subgraph "Core Subsystems"
        Core --> Workflow["core/workflow/"]
        Core --> Tools["core/tools/"]
        Core --> SkillRuntime["core/skill_runtime/"]
        Core --> LLM["core/llm/"]
    end

    subgraph "Application Subsystems"
        App --> Routers["app/routers/"]
        App --> Services["app/services/"]
        App --> Worker["app/worker/"]
    end
```

Sources: [README.md:160-168](), [CONTRIBUTING.md:85-90]()

---

## 13.2 Adding New Agents

Adding specialized financial analyst or trading agents to the platform involves creating v2 agent adapters, registering metadata, and wiring them into workflow templates and prompt files. 

For detailed implementation patterns, class definitions, and prompt integration workflows, see the child page:
- **[Adding New Agents](#13.2)** (Child Page)

```mermaid
graph LR
    Define["Define v2 Agent Adapter"] --> Register["Register AgentMetadata"]
    Register --> WireWorkflow["Wire into Workflow Templates"]
    WireWorkflow --> WirePrompts["Bind Prompts in prompts/"]
    WirePrompts --> TestAgent["Validate via Test Suite"]
```

Sources: [README.md:25-33](), [CONTRIBUTORS.md:22-29]()

---

## 13.3 Adding New Data Sources

To support new financial data providers or custom data backends, developers implement standardized adapter interfaces, follow patterns like `example_sdk_sync_service`, and register the provider within `DataSourceManager` alongside priority configuration settings.

For step-by-step guides on integrating new data providers, see the child page:
- **[Adding New Data Sources](#13.3)** (Child Page)

```mermaid
graph LR
    Adapter["Implement Adapter Interface"] --> SyncService["Create Sync Service (e.g. example_sdk_sync_service)"]
    SyncService --> Manager["Register in DataSourceManager"]
    Manager --> Priority["Configure Priority & Fallbacks"]
```

Sources: [CONTRIBUTORS.md:63-70](), [README.md:125-128]()

---

## 13.4 Testing

The validation framework relies on a comprehensive `pytest` layout covering unit, integration, acceptance, services, qmt, and script validation, alongside a Playwright `e2e` test suite and database consistency scripts.

For details on running test suites, writing unit tests, and executing end-to-end browser validation, see the child page:
- **[Testing](#13.4)** (Child Page)

```mermaid
graph TD
    TestRoot["Test Suites"] --> Unit["tests/unit/"]
    TestRoot --> Integration["tests/integration/"]
    TestRoot --> Acceptance["tests/acceptance/"]
    TestRoot --> Services["tests/services/"]
    TestRoot --> QMT["tests/qmt/"]
    TestRoot --> Scripts["tests/scripts/"]
    TestRoot --> E2E["e2e/ (Playwright Suite)"]
```

Sources: [CONTRIBUTING.md:85-97]()

---

## 13.5 Version Management and Contribution

Versioning, changelogs, and contribution policies govern how code transitions from local development to the main repository. This includes managing `VERSION` and `BUILD_INFO` files, configuring `cliff.toml`, adhering to `CONTRIBUTING.md`, signing the Contributor License Agreement (`CLA.md`), and ensuring automated version consistency checks.

For contribution prerequisites, licensing rules, CLA procedures, and release guidelines, see the child page:
- **[Version Management and Contribution](#13.5)** (Child Page)

```mermaid
graph TD
    Commit["Conventional Commits"] --> PR["Pull Request Review"]
    PR --> CLA["Contributor License Agreement (CLA.md)"]
    CLA --> VersionCheck["Version Consistency & BUILD_INFO Check"]
    VersionCheck --> Release["Changelog Generation (cliff.toml)"]
```

Sources: [CONTRIBUTORS.md:1-153](), [CONTRIBUTING.md:1-117](), [CLA.md:1-43]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)
- [core/tools/implementations/__init__.py](core/tools/implementations/__init__.py)
- [core/tools/implementations/fundamentals/__init__.py](core/tools/implementations/fundamentals/__init__.py)
- [core/tools/implementations/fundamentals/statistical_tools.py](core/tools/implementations/fundamentals/statistical_tools.py)
- [core/tools/implementations/market/__init__.py](core/tools/implementations/market/__init__.py)
- [core/tools/implementations/trade_review/__init__.py](core/tools/implementations/trade_review/__init__.py)
- [e2e/portfolio.spec.ts](e2e/portfolio.spec.ts)
- [e2e/trading_plan.spec.ts](e2e/trading_plan.spec.ts)
- [tests/acceptance/test_05_portfolio_trading.py](tests/acceptance/test_05_portfolio_trading.py)
- [tests/unit/tools/test_trade_review_tools.py](tests/unit/tools/test_trade_review_tools.py)

</details>



This page documents the top-level and modular layout of the TradingAgents-CN codebase. It serves as a comprehensive directory map covering `app/`, `core/`, `tradingagents/`, `frontend/`, `cli/`, `skills/`, `migrations/`, `docs/`, `e2e/`, `tests/`, `utils/`, `assets/`, `prompts/`, and `reports/`.

---

## Overview & Directory Map

TradingAgents-CN is organized as a multi-tier modular platform separating user presentation, FastAPI backend services, core workflow/agent execution engines (`core/`, `tradingagents/`), and system storage/migrations.

```
TradingAgents-CN/
├── app/                    # FastAPI backend application & routers
├── core/                   # Core workflow engine, tools, skill runtime, agents
├── tradingagents/          # Legacy/compat multi-agent engine and graph orchestrators
├── frontend/               # Vue 3 + Element Plus Single Page Application
├── cli/                    # Interactive command-line interface tools
├── skills/                 # Custom packaged skill modules
├── migrations/             # Versioned database migration scripts
├── docs/                   # System documentation and user guides
├── e2e/                    # Playwright end-to-end test suites
├── tests/                  # Pytest unit, integration, and acceptance tests
├── utils/                  # Shared utility scripts and helpers
├── assets/                 # Static assets and template files
├── prompts/                # Prompt templates for LLM agents
└── reports/                # Generated markdown, PDF, and DOCX analysis reports
```

### Top-Level Module Relationship

```mermaid
graph TB
    subgraph "Interfaces"
        CLI["cli/main.py"]
        FE["frontend/src/"]
    end
    
    subgraph "Backend Application"
        App["app/main.py"]
        Routers["app/routers/"]
    end
    
    subgraph "Core Engine"
        Core["core/"]
        TA["tradingagents/"]
    end
    
    subgraph "Persistence & Migrations"
        DB[("MongoDB / Redis")]
        Migrations["migrations/"]
    end

    CLI --> TA
    FE --> Routers
    Routers --> App
    App --> Core
    Core --> TA
    Migrations -.-> DB
    Core -.-> DB
```

Sources: [.env.example:1-40](), [app/main.py:1-40]()

---

## Backend & Application Directories (`app/`, `core/`, `tradingagents/`)

### 1. `app/` - FastAPI Backend Services

The `app/` directory houses the FastAPI application entry point, middleware, REST routers, background workers, and service classes [app/main.py:1-68]().

- **`app/main.py`**: Initializes the FastAPI app, registers CORS middleware, configures `AsyncIOScheduler` background synchronization tasks [app/main.py:16-67](), and loads application versions via `get_version()` and `get_build_info()` [app/main.py:69-90]().
- **`app/core/config.py`**: Defines the `Settings` Pydantic class managing database connections (`MONGO_URI`, `REDIS_URL`), JWT authentication parameters (`JWT_SECRET`), rate limits, and proxy configuration [app/core/config.py:23-165]().
- **`app/routers/`**: Grouped HTTP API endpoints for authentication, analysis tasks, stocks, reports, configuration, and paper trading [app/main.py:32]().
- **`app/services/`**: Business logic encapsulation, including analysis execution and multi-source data managers [app/main.py:33-66]().
- **`app/worker/`**: Background data synchronization workers (Tushare, AKShare, BaoStock, ETF, and favorites) [app/main.py:36-58]().

Sources: [app/main.py:1-703](), [app/core/config.py:1-183]()

### 2. `core/` - Core Workflow & Tool Platform

The `core/` directory contains the modern agent-workflow engine, tool registry, memory systems, skill runtimes, and specialized implementations [core/tools/implementations/__init__.py:1-197]().

- **`core/tools/`**: Houses tool metadata definitions, execution loggers, legacy bridges, and granular implementations across `market`, `fundamentals`, `risk`, `portfolio`, `technical`, `news`, `social`, and `trade_review` [core/tools/implementations/__init__.py:8-196]().
- **`core/skill_runtime/`**: Factor catalogs, schema validators, standard financial APIs, and project access interfaces [core/tools/implementations/fundamentals/statistical_tools.py:21-23]().
- **`core/agents/`**: Agent configurations, metadata (`BUILTIN_AGENTS`), and execution adapters [tests/unit/tools/test_trade_review_tools.py:87-158]().

Sources: [core/tools/implementations/__init__.py:1-328](), [tests/unit/tools/test_trade_review_tools.py:1-162]()

### 3. `tradingagents/` - Multi-Agent Engine

The `tradingagents/` directory provides the foundational LangGraph orchestrator (`TradingAgentsGraph`), legacy functional analysts, data providers (Tushare, AKShare, BaoStock, YFinance, Finnhub), and LLM adapters [tradingagents/graph/trading_graph.py]().

Sources: [tradingagents/graph/trading_graph.py:1-100]()

---

## Frontend & User Interfaces (`frontend/`, `web/`, `cli/`)

### 1. `frontend/` - Vue 3 Single Page Application

The `frontend/` directory contains the modern Vue 3 + Element Plus dashboard application.

- **`src/views/`**: Page modules including analysis configuration, stock details (`Stocks/Detail.vue`), report management (`Reports/ReportDetail.vue`), paper trading (`Paper/`), and portfolio views [e2e/portfolio.spec.ts:22-196]().
- **`src/api/`**: Axios request clients and API modules [e2e/trading_plan.spec.ts:1-100]().
- **`src/stores/`**: Pinia state management stores for application state, user sessions, and preferences.

Sources: [e2e/portfolio.spec.ts:1-197](), [e2e/trading_plan.spec.ts:1-100]()

### 2. `cli/` - Command-Line Interface

The `cli/` directory contains interactive terminal utilities (`cli/main.py`, `cli/utils.py`) allowing users to execute stock analysis tasks, select markets, choose analyst groups, and configure depth levels directly from the shell.

Sources: [cli/main.py:1-100]()

---

## Infrastructure, Scripts, and Migration Directories (`migrations/`, `skills/`, `utils/`, `assets/`, `prompts/`, `reports/`)

- **`migrations/`**: Contains versioned database migration scripts for MongoDB collection schemas, indexes, and data format upgrades.
- **`skills/`**: Houses user-contributed or extension skill packages executable by the `core/skill_runtime` engine.
- **`utils/`**: General-purpose helper scripts, administrative CLI tools, and cache cleanup utilities.
- **`assets/`**: Static images, icons, and UI style templates used across report generation or frontend components.
- **`prompts/`**: Prompt template texts consumed by agent roles (analysts, debate managers, risk officers).
- **`reports/`**: Default output storage directory for exported Markdown, PDF, and DOCX analysis deliverables.

Sources: [app/main.py:124-126](), [.env.example:1-40]()

---

## Testing & Quality Assurance Directories (`tests/`, `e2e/`, `docs/`)

- **`tests/`**: Pytest test suite covering unit tests (`tests/unit/tools/`), integration tests, service validations, and QMT/script tests [tests/unit/tools/test_trade_review_tools.py:1-162]().
- **`e2e/`**: Playwright browser automation specs covering portfolio management, paper trading loops, trade review tables, and trading plan configurations [e2e/portfolio.spec.ts:1-197](), [e2e/trading_plan.spec.ts:1-100]().
- **`docs/`**: Comprehensive project documentation, changelogs, API guides, and architecture notes.

Sources: [tests/unit/tools/test_trade_review_tools.py:1-162](), [e2e/portfolio.spec.ts:1-197](), [e2e/trading_plan.spec.ts:1-100]()

---

## Architecture & Data Flow Cross-Reference

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Vue 3 Frontend<br/>frontend/"]
        CLI["CLI Interface<br/>cli/"]
    end
    
    subgraph "API Layer"
        FastAPI["FastAPI Backend<br/>app/main.py"]
        Routers["API Routers<br/>app/routers/"]
    end
    
    subgraph "Engine Layer"
        Workflow["Workflow Engine<br/>core/"]
        Graph["Agent Graph<br/>tradingagents/"]
    end
    
    subgraph "Storage & Migration"
        Mongo[("MongoDB")]
        Redis[("Redis Cache")]
        Migrate["migrations/"]
    end

    Browser -->|HTTP/REST| Routers
    CLI --> Graph
    Routers --> FastAPI
    FastAPI --> Workflow
    Workflow --> Graph
    Workflow --> Mongo
    Workflow --> Redis
    Migrate -.-> Mongo
```

Sources: [app/main.py:16-68](), [app/core/config.py:38-79]()

---

# Page: Adding New Agents

# Adding New Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/agent_base_classes_example.yaml](config/agent_base_classes_example.yaml)
- [config/post_processors_example.yaml](config/post_processors_example.yaml)
- [config/workflow_with_post_processing_example.yaml](config/workflow_with_post_processing_example.yaml)
- [core/agents/adapters/bear_researcher_v2.py](core/agents/adapters/bear_researcher_v2.py)
- [core/agents/adapters/chip_distribution_analyst_v2.py](core/agents/adapters/chip_distribution_analyst_v2.py)
- [core/agents/adapters/fundamentals_analyst_v2.py](core/agents/adapters/fundamentals_analyst_v2.py)
- [core/agents/adapters/review/review_manager.py](core/agents/adapters/review/review_manager.py)
- [core/agents/adapters/review/review_manager_v2.py](core/agents/adapters/review/review_manager_v2.py)
- [core/agents/config.py](core/agents/config.py)
- [core/agents/post_processors/data_preparer_v2.py](core/agents/post_processors/data_preparer_v2.py)
- [core/agents/post_processors/report_generator_v2.py](core/agents/post_processors/report_generator_v2.py)
- [core/agents/post_processors/report_saver.py](core/agents/post_processors/report_saver.py)

</details>



## Purpose and Scope

This wiki page provides a comprehensive developer guide on how to add new agents to the TradingAgents-CN codebase using the v2 agent adapter architecture, register their metadata, and wire them into workflow templates and prompts.

For related information, see [Agent System](#5) and [Workflow Engine and Builder](#17.1).

---

## 1. V2 Agent Adapter Architecture

TradingAgents-CN utilizes a modular, class-based v2 agent architecture built on top of `BaseAgent` [core/agents/base.py]() and decorated with `@register_agent` [core/agents/registry.py]() for dynamic discovery. 

Below is an overview mapping the natural language concept of agent creation to the actual code entities and files responsible for implementation:

```mermaid
graph TB
    subgraph "Natural Language Space"
        Concept[""Custom Analyst / Researcher / Manager Agent""]
    end

    subgraph "Code Entity Space"
        BaseClass[""BaseAgent (core/agents/base.py)""]
        SubClasses[""AnalystAgent / ResearcherAgent / ManagerAgent / PostProcessorAgent""]
        AdapterFile[""core/agents/adapters/<agent_name>.py""]
        Registry[""register_agent decorator (core/agents/registry.py)""]
        Config[""AgentMetadata & AgentConfig (core/agents/config.py)""]
    end

    Concept --> BaseClass
    BaseClass --> SubClasses
    SubClasses --> AdapterFile
    AdapterFile --> Registry
    AdapterFile --> Config
```

Sources: [core/agents/base.py](), [core/agents/registry.py](), [core/agents/config.py]()

---

## 2. Implementing a V2 Agent Adapter

When creating a new v2 agent, you inherit from the appropriate base class (e.g., `AnalystAgent`, `ResearcherAgent`, `ManagerAgent`, or `PostProcessorAgent`) and declare an `AgentMetadata` object.

For example, the fundamental analyst v2 adapter [core/agents/adapters/fundamentals_analyst_v2.py]() demonstrates how metadata, inputs, outputs, and tool bindings are structured:

```python
@register_agent
class FundamentalsAnalystAgentV2(BaseAgent):
    metadata = AgentMetadata(
        id="fundamentals_analyst_v2",
        name="基本面分析师 v2.0",
        description="分析公司财务数据、盈利能力、成长性和基本面指标",
        category=AgentCategory.ANALYST,
        version="2.0.0",
        default_tools=["get_stock_fundamentals_unified", "get_financial_statements"],
        inputs=[
            AgentInput(name="ticker", type="string", description="股票代码"),
            AgentInput(name="analysis_date", type="string", description="分析日期"),
        ],
        outputs=[
            AgentOutput(name="fundamentals_report", type="string", description="基本面分析报告"),
        ],
        requires_tools=True,
        output_field="fundamentals_report",
        workflow_stage="analyst",
    )
```

Sources: [core/agents/adapters/fundamentals_analyst_v2.py:30-78](), [core/agents/config.py:147-205]()

---

## 3. Registering Metadata and Configuration

Every agent must be registered in the system registry using the `@register_agent` decorator. You can also define sample runtime configs or templates in YAML (e.g., [config/agent_base_classes_example.yaml]() or [config/workflow_with_post_processing_example.yaml]()).

```mermaid
graph LR
    subgraph "Natural Language Space"
        YAMLConfig[""YAML Configuration & Prompt Templates""]
    end

    subgraph "Code Entity Space"
        RegistryDict[""BUILTIN_AGENTS & registry.py""]
        Decorator[""register_agent()""]
        MetadataObj[""AgentMetadata""]
    end

    YAMLConfig --> RegistryDict
    Decorator --> MetadataObj
    MetadataObj --> RegistryDict
```

Sources: [core/agents/registry.py](), [core/agents/config.py](), [config/agent_base_classes_example.yaml]()

---

## 4. Wiring into Workflow Templates and Prompts

Once implemented and registered, the new agent needs to be wired into workflow templates (like [config/workflow_with_post_processing_example.yaml]()) and prompt templates so that the workflow engine can execute it in sequence or parallel with other nodes.

```mermaid
graph TB
    subgraph "Natural Language Space"
        WorkflowDef[""Analysis Workflow Pipeline & Prompt Templates""]
    end

    subgraph "Code Entity Space"
        WorkflowYAML[""config/workflow_with_post_processing_example.yaml""]
        AgentAdapter[""v2 Agent Adapter (e.g. BearResearcherV2, ReviewManagerV2)""]
        PromptClient[""template_client.py (get_agent_prompt / get_user_prompt)""]
    end

    WorkflowDef --> WorkflowYAML
    WorkflowYAML --> AgentAdapter
    AgentAdapter --> PromptClient
```

Sources: [config/workflow_with_post_processing_example.yaml:1-178](), [core/agents/adapters/bear_researcher_v2.py:111-154](), [core/agents/adapters/review/review_manager_v2.py:106-179]()

---

## 5. Summary and Checklist

When adding a new agent to TradingAgents-CN:
1. **Choose a Base Class**: Inherit from `AnalystAgent`, `ResearcherAgent`, `ManagerAgent`, or `PostProcessorAgent` (e.g., [core/agents/adapters/bear_researcher_v2.py]()).
2. **Define Metadata**: Populate `AgentMetadata` with unique `id`, `category`, `inputs`, `outputs`, and default tools (e.g., [core/agents/config.py]()).
3. **Implement Execution**: Implement `execute(state)` leveraging `BaseAgent` tool-calling loops or LLM bindings (e.g., [core/agents/adapters/fundamentals_analyst_v2.py]()).
4. **Register**: Decorate the class with `@register_agent` (e.g., [core/agents/registry.py]()).
5. **Wire into Workflows**: Add the agent node and its execution edges in your workflow YAML configuration (e.g., [config/workflow_with_post_processing_example.yaml]()).

Sources: [core/agents/base.py](), [core/agents/config.py](), [core/agents/registry.py](), [config/workflow_with_post_processing_example.yaml]()

---

# Page: Adding New Data Sources

# Adding New Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/akshare_init.py](app/routers/akshare_init.py)
- [app/routers/baostock_init.py](app/routers/baostock_init.py)
- [app/routers/financial_data.py](app/routers/financial_data.py)
- [app/routers/internal_messages.py](app/routers/internal_messages.py)
- [app/routers/multi_market_stocks.py](app/routers/multi_market_stocks.py)
- [app/routers/multi_period_sync.py](app/routers/multi_period_sync.py)
- [app/routers/news_data.py](app/routers/news_data.py)
- [app/routers/stock_data.py](app/routers/stock_data.py)
- [app/routers/tushare_init.py](app/routers/tushare_init.py)
- [app/services/internal_message_service.py](app/services/internal_message_service.py)
- [app/services/news_data_service.py](app/services/news_data_service.py)
- [app/worker/akshare_sync_service.py](app/worker/akshare_sync_service.py)
- [app/worker/baostock_init_service.py](app/worker/baostock_init_service.py)
- [app/worker/baostock_sync_service.py](app/worker/baostock_sync_service.py)
- [app/worker/example_sdk_sync_service.py](app/worker/example_sdk_sync_service.py)
- [app/worker/news_data_sync_service.py](app/worker/news_data_sync_service.py)
- [app/worker/tushare_sync_service.py](app/worker/tushare_sync_service.py)
- [cli/baostock_init.py](cli/baostock_init.py)
- [tests/test_quotes_sync_status.py](tests/test_quotes_sync_status.py)
- [tests/test_trading_time_logic.py](tests/test_trading_time_logic.py)
- [tradingagents/dataflows/data_source_manager.py](tradingagents/dataflows/data_source_manager.py)
- [tradingagents/dataflows/providers/china/akshare.py](tradingagents/dataflows/providers/china/akshare.py)
- [tradingagents/dataflows/providers/china/baostock.py](tradingagents/dataflows/providers/china/baostock.py)
- [tradingagents/dataflows/providers/china/tushare.py](tradingagents/dataflows/providers/china/tushare.py)

</details>



## Purpose and Scope

This document details the technical procedure for integrating new data providers into TradingAgents-CN. It covers implementing the provider adapter interface, establishing data synchronization workers using the `example_sdk_sync_service` design pattern, registering data sources within `DataSourceManager`, and configuring priority-based fallback rules through MongoDB and runtime settings.

For details on existing data providers, see [Data Providers](#6.2). For caching mechanisms, see [Caching Architecture](#6.3). For how agents consume data via toolkits, see [Unified Toolkit System](#6.4).

Sources: [tradingagents/dataflows/data_source_manager.py:1-100](), [app/worker/akshare_sync_service.py:1-50]()

---

## System Architecture Overview

The multi-source data acquisition subsystem decouples low-level SDK calls from high-level agent tools and synchronization workers. Providers inherit from `BaseStockDataProvider`, while app-level adapters coordinate with `DataSourceManager` for priority routing, market detection, and database persistence.

### Data Source Architecture Diagram

```mermaid
graph TB
    subgraph "Agent & Tool Layer"
        Toolkit["get_stock_*_unified()<br/>tradingagents/dataflows/interface.py"]
    end

    subgraph "Manager & Routing Layer"
        DSM["DataSourceManager<br/>tradingagents/dataflows/data_source_manager.py"]
        ChinaEnum["ChinaDataSource<br/>tradingagents/dataflows/data_source_manager.py"]
    end

    subgraph "Provider & Adapter Layer"
        BaseProv["BaseStockDataProvider<br/>tradingagents/dataflows/providers/base_provider.py"]
        TushareProv["TushareProvider<br/>tradingagents/dataflows/providers/china/tushare.py"]
        AKShareProv["AKShareProvider<br/>tradingagents/dataflows/providers/china/akshare.py"]
        BaoStockProv["BaoStockProvider<br/>tradingagents/dataflows/providers/china/baostock.py"]
    end

    subgraph "Sync Worker Layer"
        TushareSync["TushareSyncService<br/>app/worker/tushare_sync_service.py"]
        AKShareSync["AKShareSyncService<br/>app/worker/akshare_sync_service.py"]
        BaoStockSync["BaoStockSyncService<br/>app/worker/baostock_sync_service.py"]
        ExampleSync["ExampleSdkSyncService<br/>app/worker/example_sdk_sync_service.py"]
    end

    subgraph "Storage Layer"
        MongoDB[("MongoDB<br/>system_configs<br/>stock_basic_info<br/>market_quotes")]
    end

    Toolkit --> DSM
    DSM --> ChinaEnum
    DSM --> TushareProv
    DSM --> AKShareProv
    DSM --> BaoStockProv
    TushareProv -.implements.-> BaseProv
    AKShareProv -.implements.-> BaseProv
    BaoStockProv -.implements.-> BaseProv
    TushareSync --> TushareProv
    AKShareSync --> AKShareProv
    BaoStockSync --> BaoStockProv
    ExampleSync --> BaseProv
    DSM --> MongoDB
    TushareSync --> MongoDB
    AKShareSync --> MongoDB
    BaoStockSync --> MongoDB
```

Sources: [tradingagents/dataflows/data_source_manager.py:28-110](), [app/worker/akshare_sync_service.py:29-83](), [app/worker/tushare_sync_service.py:44-81]()

---

## 1. Provider and Adapter Interface

All data providers must implement the standardized abstract base class `BaseStockDataProvider` to ensure uniform interactions across historical data fetching, real-time quotes, and stock list resolution.

### Base Provider Methods

- `connect() -> bool`: Establishes the connection or initializes the SDK client using database or environment credentials [tradingagents/dataflows/providers/china/tushare.py:117-181]().
- `is_available() -> bool`: Returns a boolean indicating whether the provider client is connected and healthy [tradingagents/dataflows/providers/china/baostock.py:45-64]().
- `get_stock_list() -> List[Dict[str, Any]]`: Fetches the complete list of available symbols for the target market [tradingagents/dataflows/providers/china/baostock.py:110-167]().
- `get_stock_quotes(symbol: str) -> Optional[Dict[str, Any]]`: Retrieves real-time quote data for a specific ticker [app/routers/stock_data.py:80-115]().

Sources: [tradingagents/dataflows/providers/china/tushare.py:44-125](), [tradingagents/dataflows/providers/china/baostock.py:17-40]()

---

## 2. The `example_sdk_sync_service` Pattern

For background synchronization and periodic updates into MongoDB standardized collections, TradingAgents-CN defines a standard sync worker pattern exemplified by `app/worker/example_sdk_sync_service.py` (alongside `TushareSyncService`, `AKShareSyncService`, and `BaoStockSyncService`).

### Sync Service Lifecycle & Workflow

```mermaid
graph LR
    A["Initialize Service<br/>initialize()"] --> B["Connect Provider<br/>provider.connect()"]
    B --> C["Fetch Stock List<br/>provider.get_stock_list()"]
    C --> D["Batch Processing Loop<br/>_process_batch()"]
    D --> E["Standardize & Upsert<br/>MongoDB Collections"]
    E --> F["Update Scheduler Task<br/>mark_job_completed()"]
```

Sources: [app/worker/akshare_sync_service.py:59-158](), [app/worker/baostock_sync_service.py:55-144]()

### Core Sync Service Structure

A standard synchronization service implements asynchronous batching, rate-limiting, and error tolerance:

- **Initialization**: Connects to MongoDB via `get_mongo_db()` and initializes the target provider instance [app/worker/akshare_sync_service.py:59-78]().
- **Batch Iteration**: Chunks the stock list into configurable batches (e.g., `batch_size = 100`) to prevent memory spikes and API throttling [app/worker/akshare_sync_service.py:120-138]().
- **State Reporting**: Integrates with `app.services.scheduler_service` to report progress metrics (`success_count`, `error_count`, `total_processed`) and update job completion status [app/worker/akshare_sync_service.py:150-172]().

Sources: [app/worker/akshare_sync_service.py:29-172](), [app/worker/baostock_sync_service.py:34-128]()

---

## 3. Registering in `DataSourceManager` and Priority Config

To enable dynamic switching and automated fallback between multiple data sources, the new provider must be registered within `DataSourceManager` and mapped to system configuration rules.

### DataSourceManager and Enums

Data source codes are defined in `ChinaDataSource` within `tradingagents/dataflows/data_source_manager.py` and synchronized with `DataSourceCode` [tradingagents/dataflows/data_source_manager.py:28-40]().

```python
class ChinaDataSource(Enum):
    MONGODB = DataSourceCode.MONGODB
    LOCAL = "local"
    TUSHARE = DataSourceCode.TUSHARE
    AKSHARE = DataSourceCode.AKSHARE
    BAOSTOCK = DataSourceCode.BAOSTOCK
```

Sources: [tradingagents/dataflows/data_source_manager.py:28-40]()

### Priority Configuration Logic

`DataSourceManager._get_data_source_priority_order(symbol)` queries the active document in the MongoDB `system_configs` collection, filters enabled sources matching the target market category (`market_categories`), and sorts them by priority descending [tradingagents/dataflows/data_source_manager.py:110-155]().

```mermaid
graph TD
    A["Query active config<br/>system_configs.find_one({'is_active': True})"] --> B["Extract data_source_configs"]
    B --> C["Filter by enabled=true & market_category"]
    C --> D["Sort by priority descending (higher number = higher priority)"]
    D --> E["Return ordered fallback list"]
```

Sources: [tradingagents/dataflows/data_source_manager.py:123-174]()

---

## 4. Exposing Data via Unified Toolkit and Interface

Once registered in the provider layer and `DataSourceManager`, the data source can be exposed to downstream agent toolkits and REST endpoints.

- **Unified Interface Routing**: Implement wrapper functions in `tradingagents/dataflows/interface.py` that invoke `DataSourceManager` methods with automatic fallback handling.
- **REST Endpoints**: Expose data initialization and status checks through routers such as `app/routers/stock_data.py` and initialization controllers (`app/routers/baostock_init.py`, `app/routers/tushare_init.py`).

Sources: [app/routers/stock_data.py:43-115](), [app/routers/baostock_init.py:44-81]()

---

## Summary Checklist for New Data Sources

| Step | Component | Target File / Collection |
|------|-----------|--------------------------|
| 1 | Implement Provider | `tradingagents/dataflows/providers/china/` |
| 2 | Create Sync Worker | `app/worker/` (following `example_sdk_sync_service` pattern) |
| 3 | Register Enum | `ChinaDataSource` in `tradingagents/dataflows/data_source_manager.py` |
| 4 | Configure Priority | MongoDB `system_configs` collection (`data_source_configs`) |
| 5 | Expose Interface | `tradingagents/dataflows/interface.py` & FastAPI routers |

Sources: [tradingagents/dataflows/data_source_manager.py:28-40](), [app/worker/akshare_sync_service.py:29-78]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/tools/implementations/__init__.py](core/tools/implementations/__init__.py)
- [core/tools/implementations/fundamentals/__init__.py](core/tools/implementations/fundamentals/__init__.py)
- [core/tools/implementations/fundamentals/statistical_tools.py](core/tools/implementations/fundamentals/statistical_tools.py)
- [core/tools/implementations/market/__init__.py](core/tools/implementations/market/__init__.py)
- [core/tools/implementations/trade_review/__init__.py](core/tools/implementations/trade_review/__init__.py)
- [e2e/portfolio.spec.ts](e2e/portfolio.spec.ts)
- [e2e/trading_plan.spec.ts](e2e/trading_plan.spec.ts)
- [tests/acceptance/test_04_analysis.py](tests/acceptance/test_04_analysis.py)
- [tests/acceptance/test_05_portfolio_trading.py](tests/acceptance/test_05_portfolio_trading.py)
- [tests/test_async_analysis.py](tests/test_async_analysis.py)
- [tests/test_final_integration.py](tests/test_final_integration.py)
- [tests/test_frontend_backend_integration.py](tests/test_frontend_backend_integration.py)
- [tests/test_frontend_display.py](tests/test_frontend_display.py)
- [tests/test_mcp_endpoint.py](tests/test_mcp_endpoint.py)
- [tests/test_news_analyst_integration.py](tests/test_news_analyst_integration.py)
- [tests/test_non_blocking.py](tests/test_non_blocking.py)
- [tests/test_quick_async.py](tests/test_quick_async.py)
- [tests/test_quick_fix.py](tests/test_quick_fix.py)
- [tests/test_unified_news_tool.py](tests/test_unified_news_tool.py)
- [tests/test_workflow_integration.py](tests/test_workflow_integration.py)
- [tests/unit/tools/test_trade_review_tools.py](tests/unit/tools/test_trade_review_tools.py)

</details>



## Purpose and Scope

This page documents the testing framework, `pytest` layout, Playwright end-to-end (E2E) test suite, and asynchronous validation scripts for TradingAgents-CN. The testing architecture validates multi-layer data pipelines, asynchronous FastAPI backend endpoints (`app/main.py`), agent workflow integrations (`core/`), and Vue frontend user interfaces (`frontend/src/`).

---

## 1. Testing Architecture Overview

The testing suite is organized into distinct categories separating unit logic, integration workflows, acceptance criteria, QMT/data provider sanity checks, frontend-backend integration flows, and Playwright browser-based UI validation.

```mermaid
graph TB
    subgraph "Test Execution Surfaces"
        PytestSuite["Pytest Suite<br/>tests/unit, integration, acceptance, services, qmt"]
        E2ESuite["Playwright E2E Suite<br/>e2e/*.spec.ts"]
        ValidationScripts["Validation & Diagnostic Scripts<br/>tests/test_async_analysis.py, tests/test_non_blocking.py"]
    end
    
    subgraph "System Boundaries"
        FastAPIBackend["FastAPI REST & WebSocket Backend<br/>app/main.py"]
        AgentPlatform["Agent & Workflow Platform<br/>core/"]
        DataSources["Data Source & Tools Layer<br/>core/tools/implementations/"]
        VueFrontend["Vue 3 Frontend Application<br/>frontend/src/"]
    end
    
    PytestSuite --> FastAPIBackend
    PytestSuite --> AgentPlatform
    PytestSuite --> DataSources
    ValidationScripts --> FastAPIBackend
    E2ESuite --> VueFrontend
    VueFrontend --> FastAPIBackend
```
Sources: [tests/test_async_analysis.py:14-100](), [tests/test_frontend_backend_integration.py:11-75](), [e2e/portfolio.spec.ts:16-30]()

---

## 2. Pytest Suite Layout

The test directory structure segregates tests by domain:
- `tests/unit/`: Isolated unit tests for individual tool functions, adapters, and utility classes.
- `tests/integration/`: Cross-component integration tests verifying end-to-end data flow between data managers, adapters, and storage layers.
- `tests/acceptance/`: High-level behavior and workflow acceptance tests.
- `tests/services/`: Service-layer validation for background task workers, progress trackers, and caching.
- `tests/qmt/`: QMT/miniQMT market data provider integration and fallback tests.
- `tests/`: Root-level diagnostic scripts, tool integration tests, and asynchronous non-blocking verifications.

Sources: [tests/test_final_integration.py:1-30](), [tests/test_workflow_integration.py:1-40]()

---

## 3. Asynchronous and Non-Blocking Test Scripts

To guarantee that heavy LLM analysis tasks do not block FastAPI event loops, specialized asynchronous validation scripts test `BackgroundTasks`, memory state management, and WebSocket streaming progress (`tests/test_async_analysis.py`, `tests/test_non_blocking.py`, `tests/test_frontend_backend_integration.py`).

```mermaid
sequenceDiagram
    participant TestScript as "test_async_analysis.py"
    participant AuthRouter as "/api/auth/login"
    participant AnalysisRouter as "/api/analysis/single"
    participant TaskWorker as "BackgroundTasks / Worker"
    participant WSRouter as "/api/analysis/ws/task/{task_id}"
    
    TestScript->>AuthRouter: POST /api/auth/login (admin credentials)
    AuthRouter-->>TestScript: Return access_token
    TestScript->>AnalysisRouter: POST /api/analysis/single (stock_code, parameters)
    Note over AnalysisRouter,TaskWorker: Request must return immediately (< 2.0s) without blocking
    AnalysisRouter-->>TestScript: Return task_id (200 OK)
    TestScript->>WSRouter: Connect WebSocket progress stream
    TaskWorker-->>WSRouter: Broadcast progress_update events
    WSRouter-->>TestScript: Receive real-time progress messages
```
Sources: [tests/test_async_analysis.py:14-175](), [tests/test_non_blocking.py:12-106](), [tests/test_frontend_backend_integration.py:11-135]()

### Key Verification Functions
- `test_async_analysis()`: Logs in, submits an asynchronous single stock analysis task, verifies sub-2-second API response time, and listens to WebSocket updates (`tests/test_async_analysis.py:14-152()`).
- `test_non_blocking_analysis()`: Asserts that submit operations on `/api/analysis/single` leave health-check and status endpoints fully responsive (`tests/test_non_blocking.py:12-106()`).
- `test_frontend_backend_integration()`: Simulates exact payload formatting expected by the Vue frontend (`frontend/src/`) and checks response keys (`success`, `data`, `task_id`) (`tests/test_frontend_backend_integration.py:41-93()`).

Sources: [tests/test_async_analysis.py:14-69](), [tests/test_non_blocking.py:37-93](), [tests/test_frontend_backend_integration.py:41-93]()

---

## 4. Tool and Workflow Integration Tests

Tool wrappers—such as `create_unified_news_tool` in `tradingagents/tools/unified_news_tool.py` and analyst factories like `create_news_analyst` in `tradingagents/agents/analysts/news_analyst.py`—are rigorously tested for multi-market support (A-shares, Hong Kong, US stocks) and proper LLM tool binding (`llm.bind_tools(tools)`).

### Integration Test Workflow

```mermaid
graph TB
    subgraph "Test Suite Execution"
        TestEntry["test_final_integration()<br/>tests/test_final_integration.py"]
        WorkflowTest["test_news_analyst_integration()<br/>tests/test_workflow_integration.py"]
    end
    
    subgraph "Components Verified"
        MockToolkit["MockToolkit<br/>Simulated Data Provider"]
        UnifiedNewsTool["get_stock_news_unified<br/>tradingagents/tools/unified_news_tool.py"]
        NewsAnalyst["create_news_analyst()<br/>tradingagents/agents/analysts/news_analyst.py"]
        LLMBind["llm.bind_tools(tools)<br/>Tool Binding Verification"]
    end
    
    TestEntry --> MockToolkit
    MockToolkit --> UnifiedNewsTool
    WorkflowTest --> NewsAnalyst
    NewsAnalyst --> LLMBind
```
Sources: [tests/test_final_integration.py:14-105](), [tests/test_workflow_integration.py:38-96](), [tests/test_news_analyst_integration.py:14-115]()

- `test_final_integration()`: Validates unified news tool generation across different market types and checks source code integration patterns (`tests/test_final_integration.py:14-105()`).
- `test_news_analyst_integration()`: Verifies tool binding, prompt insertion, and fallback behavior for `DashScope` and other models (`tests/test_workflow_integration.py:38-96()`, `tests/test_news_analyst_integration.py:14-115()`).

Sources: [tests/test_final_integration.py:52-75](), [tests/test_workflow_integration.py:70-96](), [tests/test_news_analyst_integration.py:116-170]()

---

## 5. Playwright E2E Test Suite

The Playwright test suite (`e2e/portfolio.spec.ts`, etc.) simulates user interactions against the Vue 3 frontend application.

```mermaid
graph LR
    PlaywrightRunner["Playwright Test Runner<br/>e2e/portfolio.spec.ts"] --> LoginHelper["login(page)<br/>e2e/utils.ts"]
    LoginHelper --> NavPortfolio["page.goto('/portfolio')"]
    NavPortfolio --> WaitForLoad["waitForLoadingDone(page)"]
    WaitForLoad --> Assertions["expect(totalAssets).toBeVisible()"]
    Assertions --> PaperTrading["page.goto('/paper')"]
    PaperTrading --> BuyFlow["Execute Buy/Sell Flow"]
    BuyFlow --> ReviewFlow["page.goto('/review')"]
    ReviewFlow --> WinRateCheck["Verify Win Rate Statistics"]
```
Sources: [e2e/portfolio.spec.ts:16-197]()

### Covered E2E Test Scenarios
- **Portfolio Management (`/portfolio`)**: Verifies asset list rendering, asset summary calculations, and transition into analysis tasks (`e2e/portfolio.spec.ts:16-57()`).
- **Paper Trading (`/paper`)**: Tests buy/sell forms, stock code input, quantity inputs, order submission, transaction history tables, and position breakdown lists (`e2e/portfolio.spec.ts:59-146()`).
- **Trade Review (`/review`)**: Confirms review overview rendering, detail tabs, profit-loss analysis, and win-rate statistics cards (`e2e/portfolio.spec.ts:148-197()`).

Sources: [e2e/portfolio.spec.ts:21-57](), [e2e/portfolio.spec.ts:64-146](), [e2e/portfolio.spec.ts:153-197]()

---

## 6. Validation and Diagnostic Scripts

In addition to pytest and Playwright, the repository maintains standalone script utilities for debugging complex scenarios:
- `tests/test_quick_async.py`: Verifies rapid API responsiveness and non-blocking task submission (`tests/test_quick_async.py:11-75()`).
- `tests/test_frontend_display.py`: Submits an analysis task, polls task status until completion, and inspects the raw report structure returned by `/api/analysis/tasks/{task_id}/result` (`tests/test_frontend_display.py:10-146()`).
- `tests/test_unified_news_tool.py`: Executes end-to-end news tool integration against real data source clients (`tests/test_unified_news_tool.py:18-94()`).

Sources: [tests/test_quick_async.py:11-75](), [tests/test_frontend_display.py:10-146](), [tests/test_unified_news_tool.py:18-94]()

---

# Page: Version Management and Contribution

# Version Management and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [tests/test_akshare_alternative.py](tests/test_akshare_alternative.py)
- [tests/test_akshare_api.py](tests/test_akshare_api.py)
- [tests/test_akshare_debug.py](tests/test_akshare_debug.py)
- [tests/test_akshare_direct.py](tests/test_akshare_direct.py)
- [tests/test_akshare_priority.py](tests/test_akshare_priority.py)
- [tests/test_batch_analysis_planA.py](tests/test_batch_analysis_planA.py)
- [tests/test_financial_metrics_fix.py](tests/test_financial_metrics_fix.py)
- [tests/test_target_price.py](tests/test_target_price.py)
- [utils/check_version_consistency.py](utils/check_version_consistency.py)
- [utils/cleanup_unnecessary_dirs.py](utils/cleanup_unnecessary_dirs.py)

</details>



## Purpose and Scope

This page documents the version management, release tracking, version consistency checking tools, cleanup utilities, and contribution framework for TradingAgents-CN. It outlines how semantic versioning is maintained across the repository, how version consistency is programmatically validated, and the contribution lifecycle governed by `CONTRIBUTING.md` and Contributor License Agreements (CLA).

For configuration management details, see [UnifiedConfigManager](#7.1). For deployment procedures, see [Deployment](#12).

---

## Version Number Format and Storage

TradingAgents-CN uses semantic versioning with pre-release identifiers, tracking the canonical version in a root file and synchronizing across distribution manifests.

### Versioning Scheme
The project follows the format `v{MAJOR}.{MINOR}.{PATCH}[-{PRERELEASE}]`:
- `MAJOR`: Incompatible API changes or architectural shifts (e.g., `v1.0.0`, `v3.0`).
- `MINOR`: Backwards-compatible feature additions (e.g., `v0.1.15`).
- `PATCH`: Bug fixes and minor improvements.

The single source of truth for the version string is the root `VERSION` file, read by validation utilities and deployment scripts.

Sources: [README.md:1-34](), [utils/check_version_consistency.py:16-22]()

---

## Version Consistency Checks

To prevent version drift between the canonical `VERSION` file, package configurations (`pyproject.toml`), and documentation badges (`README.md`), the codebase implements an automated consistency checker in `utils/check_version_consistency.py`.

### Version Consistency Architecture

```mermaid
graph TD
    subgraph "Canonical Source"
        VERSION_FILE["VERSION file<br/>utils/check_version_consistency.py:get_target_version()"]
    end
    
    subgraph "Validation Engine"
        CHECKER["check_file_versions()<br/>utils/check_version_consistency.py:76-95"]
        NORM["normalize_version()<br/>utils/check_version_consistency.py:26-34"]
        SPEC["check_special_files()<br/>utils/check_version_consistency.py:37-73"]
    end
    
    subgraph "Target Artifacts"
        PYPROJECT["pyproject.toml<br/>Numeric version validation"]
        README["README.md<br/>Badge & tip verification"]
        CHANGELOG["docs/releases/CHANGELOG.md<br/>History preservation"]
    end
    
    VERSION_FILE --> CHECKER
    CHECKER --> NORM
    CHECKER --> SPEC
    SPEC --> PYPROJECT
    SPEC --> README
    SPEC --> CHANGELOG

    style VERSION_FILE fill:#fff,stroke:#333,stroke-width:2px
    style CHECKER fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [utils/check_version_consistency.py:16-95]()

### Key Functions in Consistency Checker
- `get_target_version()`: Reads the raw string from the root `VERSION` file [utils/check_version_consistency.py:16-22]().
- `normalize_version(v: str)`: Strips prefixes like `version-`, `版本`, and leading `v` for comparison [utils/check_version_consistency.py:26-34]().
- `check_special_files(file_path, content, target_version)`: Performs targeted regex validation on `pyproject.toml` and `README.md` badges while ignoring historical changelog entries [utils/check_version_consistency.py:37-73]().

Sources: [utils/check_version_consistency.py:16-73]()

---

## Changelog Management

The project maintains a structured changelog under `docs/releases/CHANGELOG.md` following the [Keep a Changelog](https://keepachangelog.com/) convention. 

### Change Categories
- 🎉 **重大更新** (Major Updates / Architecture)
- ✨ **新增功能** (New Features)
- 🔧 **修复问题** (Bug Fixes)
- 🚀 **性能优化** (Performance Improvements)

Releases are cataloged in reverse chronological order with explicit version headers, dates, and categorized bullet points.

Sources: [README.md:25-34](), [docs/releases/CHANGELOG.md:1-100]()

---

## Contribution Guidelines and Workflow

Contributions to TradingAgents-CN are managed via GitHub Pull Requests as outlined in `CONTRIBUTING.md`. The project adopts a community co-building model.

### Contribution Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ForkAndClone: "Fork repo & git clone"
    ForkAndClone --> CreateBranch: "Create fix/ or feat/ branch"
    CreateBranch --> LocalDev: "Code changes & test execution"
    LocalDev --> Validation: "py_compile / vue-tsc checks"
    Validation --> SubmitPR: "Open Pull Request with Conventional Commits"
    SubmitPR --> CodeReview: "Maintainer review & feedback"
    CodeReview --> CLA: "Sign Contributor License Agreement"
    CLA --> Merge: "Merge into main branch"
    Merge --> [*]

    note right of SubmitPR
        Adhere to Conventional Commits
        (feat:, fix:, docs:, refactor:)
    end note
```
Sources: [CONTRIBUTING.md:76-98]()

### Compliance Red Lines
Contributors must adhere strictly to compliance constraints:
- Do not introduce investment instructions (target prices, stop-loss/take-profit, buy/sell timing).
- Do not remove or weaken compliance disclaimers ("not investment advice").
- Do not add dependencies with strong copyleft licenses (GPL/AGPL); only permissive licenses (MIT/Apache-2.0/BSD) are accepted.

Sources: [CONTRIBUTING.md:98-107]()

---

## Contributor Ecosystem and CLA

### Contributor License Agreement (CLA)
Upon submitting an initial Pull Request, contributors receive a CLA prompt. 
- **Copyright Retention**: Copyright remains with the author, and Git history records original authorship [CONTRIBUTING.md:67]().
- **Perpetual License**: Contributors grant the project a permanent, global, royalty-free license to integrate, modify, and commercially distribute the contribution under the project's hybrid licensing structure [CONTRIBUTING.md:68-74]().

### Contributor Recognition
Recognized contributors and their primary focus areas are maintained in `CONTRIBUTORS.md`. Contributions span Docker containerization, report export systems, AI model integrations (SiliconFlow, GLM, Qianfan), CLI enhancements, and critical bug fixes.

Sources: [CONTRIBUTORS.md:1-153](), [CONTRIBUTING.md:60-75]()

---

## Maintenance and Cleanup Utilities

To keep the development environment tidy and prevent junk files from being committed, the repository provides automated maintenance scripts under `utils/`.

### Cleanup Service Architecture

```mermaid
graph TD
    subgraph "Cleanup Runner"
        MAIN_CLEAN["utils/cleanup_unnecessary_dirs.py:main()"]
    end
    
    subgraph "Execution Actions"
        CLEAN_DIRS["cleanup_directories()<br/>utils/cleanup_unnecessary_dirs.py:16-64"]
        UPDATE_GI["update_gitignore()<br/>utils/cleanup_unnecessary_dirs.py:66-128"]
        ANALYZE_UP["analyze_upstream_contribution()<br/>utils/cleanup_unnecessary_dirs.py:129-158"]
    end
    
    subgraph "Target File System"
        PYCACHE["__pycache__ / .pytest_cache"]
        EGGINFO["tradingagents.egg-info"]
        GITIGNORE[".gitignore rules"]
    end
    
    MAIN_CLEAN --> CLEAN_DIRS
    MAIN_CLEAN --> UPDATE_GI
    MAIN_CLEAN --> ANALYZE_UP
    
    CLEAN_DIRS --> PYCACHE
    CLEAN_DIRS --> EGGINFO
    UPDATE_GI --> GITIGNORE

    style MAIN_CLEAN fill:#fff,stroke:#333,stroke-width:2px
    style CLEAN_DIRS fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [utils/cleanup_unnecessary_dirs.py:16-128]()

- `cleanup_directories()`: Removes temporary directories such as `__pycache__`, `.pytest_cache`, and `*.egg-info` [utils/cleanup_unnecessary_dirs.py:16-64]().
- `update_gitignore()`: Appends standard Python and build-artifact ignore rules to `.gitignore` automatically [utils/cleanup_unnecessary_dirs.py:66-128]().

Sources: [utils/cleanup_unnecessary_dirs.py:1-193]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)

</details>



This page provides an overview of the FastAPI router surface under `app/routers` (comprising 58 modules) [app/main.py:1-67](), serving as the backend HTTP and WebSocket interface for the TradingAgents-CN platform. The API layer exposes endpoints for analysis tasks, multi-market stock data, system and LLM configurations, generated reports, and intelligent assistant interactions.

For detailed documentation on specific endpoint groups, please refer to the child pages linked below:
- [Analysis and Task Endpoints](#14.1)
- [Stock Data Endpoints](#14.2)
- [Configuration Endpoints](#14.3)
- [Report Endpoints](#14.4)
- [Assistant, Skills and Knowledge Endpoints](#14.5)

## API Architecture Overview

The FastAPI backend is initialized in `app/main.py` [app/main.py:16-67](), where middleware layers (such as CORS, trusted hosts, session handling, and operation logging) are registered alongside lifecycle event handlers and asynchronous task schedulers. Router registration is managed centrally via `app/router_registry.py`, mounting modular endpoint groups under standardized URI prefixes.

```mermaid
graph TB
    subgraph "FastAPI Core [app/main.py]"
        App["FastAPI Instance"] --> Middleware["OperationLogMiddleware & CORS"]
        Middleware --> Reg["register_routers() app/router_registry.py"]
    end

    subgraph "Router Modules Surface [app/routers/]"
        Reg --> Analysis["/api/analysis<br/>Analysis and Task Routers"]
        Reg --> Stocks["/api/stocks<br/>Stock & Market Data Routers"]
        Reg --> Config["/api/config<br/>Configuration & Settings Routers"]
        Reg --> Reports["/api/reports<br/>Report Management Routers"]
        Reg --> Assistant["/api/assistant<br/>Assistant & MCP Routers"]
    end

    Analysis -.-> Child1["Child Page 14.1"]
    Stocks -.-> Child2["Child Page 14.2"]
    Config -.-> Child3["Child Page 14.3"]
    Reports -.-> Child4["Child Page 14.4"]
    Assistant -.-> Child5["Child Page 14.5"]
```

Sources: [app/main.py:16-67]()

## Request Processing Pipeline

Incoming HTTP requests traverse through middleware components before hitting specific router endpoints, background worker services, or database persistence layers.

```mermaid
graph LR
    Client["HTTP/WebSocket Client"] --> CORS["CORSMiddleware app/main.py"]
    CORS --> OpLog["OperationLogMiddleware app/middleware/operation_log_middleware.py"]
    OpLog --> Router["FastAPI Router app/routers/"]
    Router --> Service["Service Layer app/services/"]
    Service --> Worker["Background Workers app/worker/"]
    Service --> DB[(MongoDB & Redis app/core/database.py)]
```

Sources: [app/main.py:16-67](), [app/middleware/operation_log_middleware.py:1-30]()

---

## 14.1 Analysis and Task Endpoints

The `/api/analysis` endpoint group handles unified multi-agent analysis tasks, background queue execution, scheduler management, and workflow execution. These modules manage task state transitions, real-time progress broadcasting via Server-Sent Events (SSE), and asynchronous runner coordination.

For detailed route definitions, request/response schemas, and execution flow, see [Analysis and Task Endpoints](#14.1).

Sources: [app/main.py:32-56]()

---

## 14.2 Stock Data Endpoints

The `/api/stocks` and related data routers handle multi-market data ingestion, financial statements, news feeds, quote synchronization, and database initialization. They provide unified abstractions over Tushare, AKShare, BaoStock, and other data adapters.

For detailed parameter listings and routing logic, see [Stock Data Endpoints](#14.2).

Sources: [app/main.py:36-58]()

---

## 14.3 Configuration Endpoints

The `/api/config` router family exposes endpoints for managing system settings, LLM provider parameters, data source priorities, and field mappings. Configuration changes support hot-reloading and cascading overrides across database, environment, and code defaults.

For detailed configuration schemas and management APIs, see [Configuration Endpoints](#14.3).

Sources: [app/core/config.py:1-50]()

---

## 14.4 Report Endpoints

The `/api/reports` routers provide capabilities for listing, retrieving, filtering, and exporting analysis reports in various formats (such as Markdown, DOCX, and PDF). They interact directly with MongoDB report collections and formatting utilities.

For complete endpoint specifications, see [Report Endpoints](#14.4).

Sources: [app/main.py:32-35]()

---

## 14.5 Assistant, Skills and Knowledge Endpoints

The `/api/assistant`, `/api/skills`, and associated routers power the interactive assistant chat interface, dynamic skill generation, vector knowledge base management, embedded nanobot tools, and Model Context Protocol (MCP) integrations.

For detailed interaction flows and schema references, see [Assistant, Skills and Knowledge Endpoints](#14.5).

Sources: [app/main.py:32-35]()

---

# Page: Analysis and Task Endpoints

# Analysis and Task Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/redis_client.py](app/core/redis_client.py)
- [app/routers/analysis.py](app/routers/analysis.py)
- [app/routers/scheduler.py](app/routers/scheduler.py)
- [app/routers/unified_tasks.py](app/routers/unified_tasks.py)
- [app/routers/workflow_api.py](app/routers/workflow_api.py)
- [app/routers/workflows.py](app/routers/workflows.py)
- [app/services/analysis_service.py](app/services/analysis_service.py)
- [app/services/intelligent_assistant_service.py](app/services/intelligent_assistant_service.py)
- [app/services/progress/tracker.py](app/services/progress/tracker.py)
- [app/services/queue/__init__.py](app/services/queue/__init__.py)
- [app/services/queue/helpers.py](app/services/queue/helpers.py)
- [app/services/queue/keys.py](app/services/queue/keys.py)
- [app/services/queue_service.py](app/services/queue_service.py)
- [app/services/scheduler_service.py](app/services/scheduler_service.py)
- [app/services/simple_analysis_service.py](app/services/simple_analysis_service.py)
- [app/services/task_analysis_service.py](app/services/task_analysis_service.py)
- [app/services/unified_analysis_engine.py](app/services/unified_analysis_engine.py)
- [app/services/unified_analysis_service.py](app/services/unified_analysis_service.py)
- [app/services/workflow_growth_service.py](app/services/workflow_growth_service.py)
- [app/utils/report_formatter.py](app/utils/report_formatter.py)
- [app/utils/report_saver.py](app/utils/report_saver.py)
- [core/api/workflow_api.py](core/api/workflow_api.py)
- [core/tools/implementations/assistant_ops/data_sync_status.py](core/tools/implementations/assistant_ops/data_sync_status.py)
- [frontend/src/api/unifiedTasks.ts](frontend/src/api/unifiedTasks.ts)

</details>



## Purpose and Scope

This page documents the complete suite of analysis, unified tasks, queue, scheduler, and workflow execution endpoints under `/api/analysis/*`, `/api/unified-tasks/*`, `/api/scheduler/*`, and `/api/workflows/*`. These endpoints form the primary FastAPI router surface for creating, monitoring, executing, and scheduling multi-agent financial research workflows and single/batch stock analysis tasks.

For report retrieval and export, see [Report Endpoints](#14.4). For stock data queries, see [Stock Data Endpoints](#14.2). For configuration management, see [Configuration Endpoints](#14.3).

Sources: [app/routers/analysis.py:1-32](), [app/routers/scheduler.py:1-25](), [app/routers/workflows.py:1-30]()

## Overview

The backend exposes robust asynchronous execution primitives across multiple router modules. Long-running AI operations—ranging from 2-minute quick checks to 25-minute comprehensive multi-agent debates—are handled via non-blocking job submission, Redis-backed queues, workflow definition engines, and background schedulers.

**Key Component Modules:**
- **`app/routers/analysis.py`**: Classic single and batch stock analysis APIs.
- **`app/routers/unified_tasks.py`**: Unified task lifecycle control operating on `UnifiedAnalysisTask` models.
- **`app/routers/workflows.py` & `core/api/workflow_api.py`**: Workflow CRUD and direct graph execution bindings (`WorkflowEngine`).
- **`app/routers/scheduler.py`**: Periodic and cron-based task scheduling and execution control.
- **`app/services/queue_service.py`**: Redis-backed concurrency, priority queues, and task dispatching.

Sources: [app/routers/analysis.py:1-30](), [app/routers/scheduler.py:1-22](), [app/routers/workflows.py:1-28](), [app/services/queue_service.py:1-50]()

## Endpoint Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserReq[""User Analysis / Workflow / Schedule Request""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RouterAnalysis["app/routers/analysis.py"]
        RouterUnified["app/routers/unified_tasks.py"]
        RouterWorkflows["app/routers/workflows.py"]
        RouterScheduler["app/routers/scheduler.py"]
        
        TaskService["app/services/task_analysis_service.py<br/>TaskAnalysisService"]
        UnifiedService["app/services/unified_analysis_service.py<br/>UnifiedAnalysisService"]
        QueueService["app/services/queue_service.py<br/>QueueService"]
        SchedulerService["app/services/scheduler_service.py<br/>SchedulerService"]
        WorkflowEngine["core/workflow/engine.py<br/>WorkflowEngine"]
        
        Mongo[(MongoDB<br/>unified_analysis_tasks<br/>analysis_reports)]
        Redis[(Redis<br/>READY_LIST<br/>task:status:*)]
    end

    UserReq --> RouterAnalysis
    UserReq --> RouterUnified
    UserReq --> RouterWorkflows
    UserReq --> RouterScheduler

    RouterAnalysis --> TaskService
    RouterUnified --> TaskService
    RouterWorkflows --> WorkflowEngine
    RouterScheduler --> SchedulerService

    TaskService --> UnifiedService
    TaskService --> QueueService
    QueueService --> Redis
    UnifiedService --> WorkflowEngine
    TaskService --> Mongo
    SchedulerService --> Mongo
```

**Architecture Notes:**
- Routers delegate business logic to dedicated domain services (`TaskAnalysisService`, `UnifiedAnalysisService`, `SchedulerService`).
- `QueueService` uses Redis lists (`READY_LIST`) and hashes to manage FIFO task distribution across background workers.
- `WorkflowEngine` executes dynamic workflow definitions loaded from templates or the database.

Sources: [app/routers/analysis.py:15-32](), [app/services/task_analysis_service.py:65-93](), [app/services/queue_service.py:45-53]()

## Core Analysis Endpoints (`/api/analysis`)

### POST /api/analysis/single

Initiates a single stock analysis request asynchronously. Returns immediately with a task ID.

**Request Model:**
```json
{
  "symbol": "600036",
  "parameters": {
    "market_type": "A股",
    "research_depth": "标准",
    "selected_analysts": ["market", "fundamentals"]
  }
}
```

**Response Structure:**
```json
{
  "success": true,
  "data": {
    "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "status": "pending",
    "message": "分析任务已在后台启动"
  }
}
```

Sources: [app/routers/analysis.py:40-96](), [app/models/analysis.py:20-45]()

### GET /api/analysis/tasks/{task_id}/status

Queries real-time status, progress percentages, and current step descriptors for an active or completed task.

Sources: [app/routers/analysis.py:105-150]()

---

## Unified Tasks and Workflow Execution Endpoints

### Unified Task Management (`/api/unified-tasks`)
`TaskAnalysisService` [app/services/task_analysis_service.py:65-93]() provides centralized task creation, cancellation, and status reconciliation backed by the `UnifiedAnalysisTask` model [app/models/analysis.py:15-35](). 

- **Creation & Execution**: `TaskAnalysisService.create_task()` [app/services/task_analysis_service.py:94-143]() and `execute_task()` [app/services/task_analysis_service.py:145-213]() initialize execution tracking, coordinate with `MemoryStateManager`, and invoke `UnifiedAnalysisEngine`.
- **Workflow Routing**: `UnifiedAnalysisEngine` [app/services/unified_analysis_engine.py:22-35]() resolves workflow identifiers (`_resolve_workflow_id()` [app/services/unified_analysis_engine.py:66-131]()) checking explicit task parameters, user custom flow configurations, and system fallback definitions.

### Workflow Execution (`/api/workflows`)
The router in `app/routers/workflows.py` [app/routers/workflows.py:24-27]() exposes CRUD interfaces and execution triggers for custom workflow definitions:
- **`GET /api/workflows`**: Lists registered workflows via `WorkflowAPI` [app/routers/workflows.py:131-143]().
- **`POST /api/workflows/{workflow_id}/execute`**: Binds execution parameters (`ticker`, `research_depth`, `selected_analysts`, `quick_model_config`, `deep_model_config`) [app/routers/workflows.py:97-120]() to the underlying `WorkflowEngine`.

Sources: [app/services/task_analysis_service.py:65-213](), [app/services/unified_analysis_engine.py:22-131](), [app/routers/workflows.py:97-143]()

---

## Queue Management and Worker Integration

Task distribution and concurrency control are managed by `QueueService` [app/services/queue_service.py:45-53]() using Redis data structures.

```mermaid
graph TB
    subgraph NaturalLanguageSpaceQueue["Natural Language Space"]
        TaskSubmit[""Client Submits Task""]
    end

    subgraph CodeEntitySpaceQueue["Code Entity Space"]
        EnqueueMethod["app/services/queue_service.py<br/>QueueService.enqueue_task()"]
        ReadyList["Redis: READY_LIST<br/>(FIFO Queue)"]
        TaskHash["Redis: task:{task_id}<br/>(Task Hash Metadata)"]
        DequeueMethod["app/services/queue_service.py<br/>QueueService.dequeue_task()"]
        AnalysisWorker["app/worker/analysis_worker.py<br/>Worker Process"]
    end

    TaskSubmit --> EnqueueMethod
    EnqueueMethod --> TaskHash
    EnqueueMethod --> ReadyList
    ReadyList --> DequeueMethod
    TaskHash --> DequeueMethod
    DequeueMethod --> AnalysisWorker
```

- **`enqueue_task()`** [app/services/queue_service.py:130-188](): Cleans parameters for JSON serialization, records task metadata in a Redis hash (`TASK_PREFIX + task_id`), and pushes the task ID to the FIFO list (`READY_LIST`).
- **`dequeue_task()`** [app/services/queue_service.py:190-207](): Pops items from `READY_LIST` and fetches task context for background execution workers.

Sources: [app/services/queue_service.py:1-207]()

---

## Scheduler and Cron Job Endpoints (`/api/scheduler`)

Managed through `app/routers/scheduler.py` [app/routers/scheduler.py:20]() and backed by `SchedulerService`, these endpoints allow administrators and users to oversee recurring data synchronizations and automated background jobs.

- **`GET /api/jobs`**: Returns all registered scheduled jobs and their next execution times [app/routers/scheduler.py:155-170]().
- **`PUT /api/jobs/{job_id}/metadata`**: Updates job display names and descriptions with RBAC checks (`is_admin`) [app/routers/scheduler.py:173-207]().
- **Progress Caching**: Execution states are cached in Redis via `_update_scheduler_progress_cache()` [app/routers/scheduler.py:76-134]() using keys defined in `RedisKeys.SCHEDULER_JOB_PROGRESS`.

Sources: [app/routers/scheduler.py:1-134](), [app/routers/scheduler.py:155-207]()

---

## State Management and Lifecycle

Tasks transition through explicit lifecycle phases (`pending` $\rightarrow$ `running` $\rightarrow$ `completed` / `failed` / `cancelled`). State updates propagate through a three-tier system:
1. **Tier 1 (Memory)**: `MemoryStateManager` provides ultra-fast in-memory tracking.
2. **Tier 2 (Redis)**: `RedisProgressTracker` and status keys maintain distributed synchronization with TTLs.
3. **Tier 3 (MongoDB)**: `unified_analysis_tasks` and `analysis_reports` collections ensure persistent durability.

Sources: [app/services/task_analysis_service.py:169-213](), [app/models/analysis.py:15-50]()

---

## Error Handling

All endpoints utilize standard FastAPI exception patterns combined with `ErrorFormatter` [app/routers/analysis.py:36-37]() to return structured errors:
- **`400 Bad Request`**: Invalid parameter configuration or malformed workflow definitions.
- **`403 Forbidden`**: Insufficient permissions (e.g., non-admin attempting metadata updates [app/routers/scheduler.py:190-192] or non-pro user accessing restricted workflows [app/routers/workflows.py:131]()).
- **`404 Not Found`**: Missing task, scheduler job, or workflow ID.
- **`500 Internal Server Error`**: Execution failures caught inside `WorkflowEngine` or `TaskAnalysisService`.

Sources: [app/routers/analysis.py:36-37](), [app/routers/scheduler.py:190-203](), [app/routers/workflows.py:131-168]()

---

# Page: Stock Data Endpoints

# Stock Data Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/financial_data.py](app/routers/financial_data.py)
- [app/routers/internal_messages.py](app/routers/internal_messages.py)
- [app/routers/multi_market_stocks.py](app/routers/multi_market_stocks.py)
- [app/routers/multi_period_sync.py](app/routers/multi_period_sync.py)
- [app/routers/news_data.py](app/routers/news_data.py)
- [app/routers/paper.py](app/routers/paper.py)
- [app/routers/stock_data.py](app/routers/stock_data.py)
- [app/routers/stocks.py](app/routers/stocks.py)
- [app/services/data_sources/akshare_adapter.py](app/services/data_sources/akshare_adapter.py)
- [app/services/data_sources/baostock_adapter.py](app/services/data_sources/baostock_adapter.py)
- [app/services/internal_message_service.py](app/services/internal_message_service.py)
- [app/services/news_data_service.py](app/services/news_data_service.py)
- [app/services/quotes_service.py](app/services/quotes_service.py)
- [app/services/trading_calendar_service.py](app/services/trading_calendar_service.py)
- [app/worker/news_data_sync_service.py](app/worker/news_data_sync_service.py)
- [frontend/src/utils/market.ts](frontend/src/utils/market.ts)
- [tradingagents/core/engine/phase_executors/data_collection.py](tradingagents/core/engine/phase_executors/data_collection.py)
- [tradingagents/dataflows/data_source_manager.py](tradingagents/dataflows/data_source_manager.py)
- [tradingagents/dataflows/providers/china/akshare.py](tradingagents/dataflows/providers/china/akshare.py)
- [tradingagents/dataflows/providers/china/baostock.py](tradingagents/dataflows/providers/china/baostock.py)
- [tradingagents/dataflows/providers/china/tushare.py](tradingagents/dataflows/providers/china/tushare.py)

</details>



## Purpose and Scope

This document details the REST API endpoints responsible for stock data retrieval, multi-market queries, financial reporting, real-time quotes, news aggregation, and synchronization workflows. These functionalities span several FastAPI router namespaces under `app/routers/`, including `/api/stocks`, `/api/markets`, `/api/stock-data`, `/api/financial-data`, and `/api/news-data`. 

For analysis task management endpoints, refer to [Analysis and Task Endpoints](#14.1). For configuration management, refer to [Configuration Endpoints](#14.3).

**Sources:** [app/routers/stocks.py:1-25](), [app/routers/multi_market_stocks.py:1-25](), [app/routers/financial_data.py:1-22](), [app/routers/news_data.py:1-19]()

---

## Authentication and Middleware

All stock data endpoints enforce authentication through the `get_current_user` dependency from `app.routers.auth_db`. Callers must supply a valid JSON Web Token (JWT) via the `Authorization: Bearer <token>` HTTP header. Certain synchronization and administrative endpoints may additionally require elevated permissions via `require_pro` [app/core/permissions.py]().

**Sources:** [app/routers/stocks.py:8-15](), [app/routers/financial_data.py:10-14](), [app/routers/news_data.py:10-13]()

---

## Market Detection and Code Normalization

The platform automatically classifies stock instruments and normalizes symbols across A-shares (CN), Hong Kong equities (HK), and US equities (US) using rule-based parsing implemented in `_detect_market_and_code` and related helper functions.

```mermaid
graph TB
    Input["StockCodeInput"]
    
    HKCheck{"EndsWithHK<br/>or4-5Digits?"}
    USCheck{"PureLetters<br/>AZOnly?"}
    CNCheck{"6Digits?"}
    
    HKResult["Market: HK<br/>Normalized: 5 digits"]
    USResult["Market: US<br/>Normalized: uppercase"]
    CNResult["Market: CN<br/>Normalized: 6 digits"]
    Default["Default: CN<br/>(A-share)"]
    
    Input --> HKCheck
    HKCheck -->|Yes| HKResult
    HKCheck -->|No| USCheck
    USCheck -->|Yes| USResult
    USCheck -->|No| CNCheck
    CNCheck -->|Yes| CNResult
    CNCheck -->|No| Default
```

**Pattern Matching Rules:**
| Market Type | Pattern / Rule | Example | Normalized Format |
|------------|----------------|---------|-------------------|
| Hong Kong (HK) | `\d{4,5}\.HK$` or `\d{4,5}$` | `0700.HK`, `9988` | 5-digit zero-padded |
| US Stocks (US) | `^[A-Z]+$` | `AAPL`, `TSLA` | Uppercase letters |
| A-Share (CN) | `^\d{6}$` | `000001`, `600519` | 6-digit zero-padded |

**Sources:** [app/routers/paper.py:38-68](), [frontend/src/utils/market.ts:1-50]()

---

## Stock Detail Endpoints (`/api/stocks/*`)

Defined in `app/routers/stocks.py`, the `/api/stocks` router provides comprehensive single-stock views including real-time quotes, multi-period candlestick data (K-lines), fundamental factor snapshots, and corporate news.

### GET /api/stocks/{code}/quote
Retrieves real-time or latest available stock quotes with automatic market-specific routing. It calculates derived trading metrics like price amplitude `(high - low) / prev_close * 100` and infers previous close prices if absent [app/routers/stocks.py:156-190]().

### GET /api/stocks/{code}/fundamentals
Aggregates fundamental indicators (PE, PB, PS, ROE, debt-to-assets ratio, market capitalization) combining static registry data (`stock_basic_info`), financial report data (`stock_financial_data`), and real-time market calculation engines (`realtime_metrics.py`) [app/routers/stocks.py:326-413]().

### GET /api/stocks/{code}/kline
Returns historical candlestick bar data (`period=day`, `week`, `month`, `5m`, `15m`, etc.) backed by MongoDB caching adapters (`MongoDBCacheAdapter`) with a 10-second timeout on fallback upstream provider calls [app/routers/stocks.py:421-548](). For A-shares during active trading hours, today's real-time quote is dynamically merged as the latest bar [app/routers/stocks.py:561-605]().

**Sources:** [app/routers/stocks.py:21-621](), [tradingagents/dataflows/cache/mongodb_cache_adapter.py:1-100]()

---

## Multi-Market Endpoints (`/api/markets/*`)

Implemented in `app/routers/multi_market_stocks.py`, this router unifies cross-market queries for A-shares, Hong Kong stocks, and US stocks under the `/markets` prefix.

```mermaid
sequenceDiagram
    participant Client
    participant Router as multi_market_stocks.py
    participant Service as UnifiedStockService
    participant DB as MongoDB database
    
    Client->>Router: GET /markets/HK/stocks/search?q=tencent
    Router->>Router: Validate market "HK"
    Router->>Service: search_stocks("HK", "tencent", 20)
    Service->>DB: Query collection with multi-source priority
    DB-->>Service: Stock documents
    Service-->>Router: Formatted stock list
    Router-->>Client: JSON response {success: true, data: {...}}
```

**Key Endpoints:**
- `GET /api/markets`: Returns supported markets (`CN`, `HK`, `US`), their currencies, timezones, and trading hours [app/routers/multi_market_stocks.py:26-75]().
- `GET /api/markets/{market}/stocks/search`: Searches stocks across registries by keyword [app/routers/multi_market_stocks.py:78-133]().
- `GET /api/markets/{market}/stocks/{code}/info`: Retrieves detailed cross-market metadata and valuation info [app/routers/multi_market_stocks.py:135-196]().

**Sources:** [app/routers/multi_market_stocks.py:1-241]()

---

## Stock Data and Batch Endpoints (`/api/stock-data/*`)

Defined in `app/routers/stock_data.py`, this router handles lower-level basic info management, batch imports, and structured data models for stock registries.

- `GET /api/stock-data/basic-info/{symbol}`: Fetches standard basic metadata [app/routers/stock_data.py:43-78]().
- `GET /api/stock-data/quotes/{symbol}`: Returns persisted quote records [app/routers/stock_data.py:80-115]().
- `GET /api/stock-data/list`: Paginated stock list lookup with filtering by market and industry [app/routers/stock_data.py:117-163]().
- `GET /api/stock-data/combined/{symbol}`: Gathers basic information and quotes in parallel using `asyncio.gather` [app/routers/stock_data.py:165-221]().

**Sources:** [app/routers/stock_data.py:1-243]()

---

## Financial Data Endpoints (`/api/financial-data/*`)

Implemented in `app/routers/financial_data.py`, these endpoints expose financial reporting data (balance sheets, income statements, cash flow statements, and financial indicator summaries) and control background synchronization tasks.

```mermaid
graph LR
    Req["POST /api/financial-data/sync/start"] --> Router["financial_data.py"]
    Router --> Worker["FinancialSyncService"]
    Worker --> BG["BackgroundTasks.add_task"]
    BG --> Providers["Tushare / AKShare / BaoStock Providers"]
    Providers --> DB["MongoDB stock_financial_data"]
```

**Key Endpoints:**
- `GET /api/financial-data/query/{symbol}`: Queries historical financial reports filtered by report period, report type (`quarterly`/`annual`), or data source [app/routers/financial_data.py:58-96]().
- `GET /api/financial-data/latest/{symbol}`: Retrieves the most recent financial statement snapshot [app/routers/financial_data.py:99-130]().
- `POST /api/financial-data/sync/start`: Dispatches asynchronous background tasks via `BackgroundTasks` to sync financial statements across multiple providers [app/routers/financial_data.py:156-190]().

**Sources:** [app/routers/financial_data.py:1-225]()

---

## News Data Endpoints (`/api/news-data/*`)

Implemented in `app/routers/news_data.py` and backed by `NewsDataService`, this router manages corporate news, announcements, and sentiment-tagged articles.

- `GET /api/news-data/query/{symbol}`: Implements a database-first strategy. If local MongoDB collections lack recent items within `hours_back`, it automatically triggers a real-time fetch via AKShare providers and persists them [app/routers/news_data.py:51-138]().
- `POST /api/news-data/query`: Advanced multi-parameter news search supporting keyword arrays, sentiment filtering, and category constraints [app/routers/news_data.py:141-188]().
- `GET /api/news-data/latest`: Retrieves recent global or symbol-specific news feeds [app/routers/news_data.py:191-211]().

**Sources:** [app/routers/news_data.py:1-211](), [app/services/news_data_service.py:1-150]()

---

# Page: Configuration Endpoints

# Configuration Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/config.py](app/models/config.py)
- [app/routers/config.py](app/routers/config.py)
- [app/services/config_service.py](app/services/config_service.py)
- [core/llm/models.py](core/llm/models.py)
- [core/llm/tool_normalizer.py](core/llm/tool_normalizer.py)
- [frontend/src/api/config.ts](frontend/src/api/config.ts)

</details>



## Purpose and Scope

This document describes the REST API endpoints for runtime configuration management in TradingAgents-CN. These endpoints enable dynamic configuration of LLM providers, data sources, databases, and system settings without requiring service restarts.

For the underlying configuration architecture and priority system, see [Configuration System](#7). For LLM integration details, see [LLM Integration](#8). For data source configuration, see [Data Management](#6).

## Configuration Management Architecture

The configuration endpoints implement a three-tier priority system where MongoDB takes precedence over environment variables, which take precedence over code defaults. All sensitive information (API keys, passwords) is sanitized in API responses to prevent credential leakage.

```mermaid
graph TB
    subgraph "API Layer"
        Router["app/routers/config.py<br/>FastAPI Router<br/>/api/config/*"]
    end
    
    subgraph "Service Layer"
        ConfigService["app/services/config_service.py<br/>ConfigService"]
        ConfigProvider["app/services/config_provider.py<br/>config_provider"]
    end
    
    subgraph "Data Models"
        SystemConfig["app/models/config.py<br/>SystemConfig"]
        LLMProvider["app/models/config.py<br/>LLMProvider"]
        LLMConfig["app/models/config.py<br/>LLMConfig"]
        DataSourceConfig["app/models/config.py<br/>DataSourceConfig"]
        MarketCategory["app/models/config.py<br/>MarketCategory"]
    end
    
    subgraph "Storage"
        SystemConfigsCollection["MongoDB<br/>system_configs collection"]
        ProvidersCollection["MongoDB<br/>llm_providers collection"]
        CategoriesCollection["MongoDB<br/>market_categories collection"]
        GroupingsCollection["MongoDB<br/>datasource_groupings collection"]
        CatalogCollection["MongoDB<br/>model_catalogs collection"]
    end
    
    subgraph "Bridge Layer"
        ConfigBridge["app/core/config_bridge.py<br/>reload_bridged_config()"]
    end
    
    Router --> ConfigService
    Router --> ConfigProvider
    ConfigService --> SystemConfig
    ConfigService --> LLMProvider
    ConfigService --> DataSourceConfig
    ConfigService --> MarketCategory
    
    ConfigService --> SystemConfigsCollection
    ConfigService --> ProvidersCollection
    ConfigService --> CategoriesCollection
    ConfigService --> GroupingsCollection
    ConfigService --> CatalogCollection
    
    ConfigService --> ConfigBridge
    ConfigBridge -.->|os.environ| TradingAgents["TradingAgents Core"]
```

**Sources:** [app/routers/config.py:1-181](), [app/services/config_service.py:1-177](), [app/models/config.py:1-177]()

## Configuration Reload Endpoint

### POST /api/config/reload

Reloads configuration from MongoDB and bridges changes to the TradingAgents core library environment variables, enabling dynamic configuration updates without service restart.

**Request:**
- Authentication required
- No request body

**Response:**
```json
{
  "success": true,
  "message": "配置重载成功",
  "data": {
    "reloaded_at": "2025-01-12T10:30:00+08:00"
  }
}
```

**Implementation Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant Router as "app/routers/config.py"
    participant Bridge as "app/core/config_bridge.py"
    participant DB as "MongoDB"
    participant Env as "os.environ"
    
    Client->>Router: POST /api/config/reload
    Router->>Bridge: reload_bridged_config()
    Bridge->>DB: Fetch latest SystemConfig
    DB-->>Bridge: system_configs document
    Bridge->>Bridge: Convert to env format
    Bridge->>Env: Update environment variables
    Bridge-->>Router: success=True
    Router-->>Client: 200 OK {success: true}
```

**Sources:** [app/routers/config.py:37-46]()

## System Configuration Endpoints

### GET /api/config/system

Retrieves the active system configuration including LLM configs, data source configs, and system settings. Sensitive fields (API keys, passwords) are sanitized before returning.

**Response Model:**
```typescript
{
  config_name: string
  config_type: string
  llm_configs: LLMConfig[]        // API keys sanitized
  default_llm: string
  data_source_configs: DataSourceConfig[]  // API keys sanitized
  default_data_source: string
  database_configs: DatabaseConfig[]       // Passwords sanitized
  system_settings: Record<string, any>     // Sensitive keys sanitized
  version: number
  is_active: boolean
  created_at: string
  updated_at: string
}
```

**Sanitization Process:**

```mermaid
graph LR
    A["Raw SystemConfig<br/>from MongoDB"] --> B["_sanitize_llm_configs()<br/>api_key -> null"]
    A --> C["_sanitize_datasource_configs()<br/>api_key -> truncated or null"]
    A --> D["_sanitize_database_configs()<br/>password -> null"]
    A --> E["_sanitize_kv()<br/>sensitive keys -> null"]
    
    B --> F["SystemConfigResponse"]
    C --> F
    D --> F
    E --> F
```

**Sources:** [app/routers/config.py:1-181]()

## LLM Provider Management

LLM providers represent AI model vendors (厂家) like OpenAI, Anthropic, DeepSeek, etc. The provider directory stores vendor metadata, API endpoints, and supported features.

### GET /api/config/llm/providers

Lists all LLM providers with API key status indicators.

**Response:**
```json
[
  {
    "id": "507f1f77bcf86cd799439011",
    "name": "openai",
    "display_name": "OpenAI",
    "description": "GPT series models",
    "website": "https://openai.com",
    "api_doc_url": "https://platform.openai.com/docs",
    "is_active": true,
    "supported_features": ["chat", "streaming", "function_calling"],
    "default_base_url": "https://api.openai.com/v1",
    "api_key": "sk-99054...nZ8wN",
    "extra_config": {
      "has_api_key": true,
      "source": "environment"
    }
  }
]
```

**API Key Resolution Logic:**

```mermaid
graph TD
    Start["GET /api/config/llm/providers"] --> CheckDB["Check provider.api_key<br/>in MongoDB"]
    CheckDB -->|Valid| TruncateDB["Truncate API key<br/>sk-xxx...xxx"]
    CheckDB -->|Invalid/Empty| CheckEnv["Check environment variable<br/>get_env_api_key_for_provider()"]
    CheckEnv -->|Found| TruncateEnv["Truncate env key<br/>sk-xxx...xxx"]
    CheckEnv -->|Not found| NoKey["api_key: null<br/>has_api_key: false"]
    TruncateDB --> Response["LLMProviderResponse"]
    TruncateEnv --> Response
    NoKey --> Response
```

**Sources:** [frontend/src/api/config.ts:10-36](), [app/models/config.py:43-70]()

### POST /api/config/llm/providers

Adds a new LLM provider to the directory.

**Request Body:**
```json
{
  "name": "anthropic",
  "display_name": "Anthropic",
  "description": "Claude series models",
  "website": "https://anthropic.com",
  "api_doc_url": "https://docs.anthropic.com",
  "default_base_url": "https://api.anthropic.com",
  "supported_features": ["chat", "streaming", "vision"],
  "is_active": true,
  "api_key": "sk-ant-xxx"
}
```

**Important:** For security, API keys in the request body are cleared during processing. Keys should be configured via environment variables or the update endpoint.

**Sources:** [app/models/config.py:103-125]()

### PUT /api/config/llm/providers/{provider_id}

Updates an existing LLM provider. Implements smart API key handling:
- Empty string (`""`) -> Clears the key
- Truncated key (`"sk-99054..."`) -> No update (preserves existing)
- Valid complete key -> Updates the key

**Sources:** [app/services/config_service.py:26-177]()

### DELETE /api/config/llm/providers/{provider_id}

Deletes a provider from the directory. Cascading validation ensures no active models depend on this provider.

**Sources:** [app/services/config_service.py:26-177]()

### PATCH /api/config/llm/providers/{provider_id}/toggle

Enables or disables a provider. When disabled, all models using this provider become unavailable.

**Request:**
```json
{
  "is_active": false
}
```

**Sources:** [frontend/src/api/config.ts:18-24]()

### POST /api/config/llm/providers/{provider_id}/fetch-models

Fetches the model list directly from the provider's API. Supports OpenAI-compatible, Google AI, DeepSeek, and DashScope APIs.

**Response:**
```json
{
  "success": true,
  "models": [
    {
      "id": "gpt-4-turbo",
      "name": "GPT-4 Turbo",
      "context_length": 128000
    }
  ]
}
```

**Provider-Specific Handlers:**

| Provider | API Endpoint | Response Format |
|----------|-------------|----------------|
| OpenAI-compatible | `/v1/models` | Standard models list |
| Google AI | `generativelanguage.googleapis.com/v1beta/models` | `models[].name` |
| DeepSeek | `api.deepseek.com/models` | `data[].id` |
| DashScope | `dashscope.aliyuncs.com/compatible-mode/v1/models` | `data[].id` |

**Sources:** [app/models/config.py:72-90]()

### POST /api/config/llm/providers/migrate-env

Migrates API keys from environment variables into the provider directory. Scans for `{PROVIDER}_API_KEY` patterns and creates/updates provider entries.

**Sources:** [app/services/config_service.py:1-177]()

### POST /api/config/llm/providers/init-aggregators

Initializes aggregator platform providers (302.AI, OpenRouter, OneAPI) that support multiple vendors through a single API key.

**Response:**
```json
{
  "success": true,
  "message": "初始化完成",
  "data": {
    "added_count": 3,
    "skipped_count": 0
  }
}
```

**Sources:** [frontend/src/api/config.ts:250-254]()

### POST /api/config/llm/providers/{provider_id}/test

Tests a provider's API connectivity by sending a test completion request.

**Test Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant Router as "app/routers/config.py"
    participant Service as "app/services/config_service.py"
    participant Provider as "External API"
    
    Client->>Router: POST /test
    Router->>Service: test_provider_api(provider_id)
    Service->>Service: Resolve API key (DB -> ENV)
    Service->>Service: Select test method by provider type
    
    alt OpenAI-compatible
        Service->>Provider: POST /v1/chat/completions
    else Google AI
        Service->>Provider: POST /v1beta/models/gemini:generateContent
    else DeepSeek
        Service->>Provider: POST /chat/completions
    else DashScope
        Service->>Provider: POST /services/aigc/text-generation/generation
    end
    
    Provider-->>Service: Response
    Service-->>Router: {success: true, response_time: 1.23s}
    Router-->>Client: Test result
```

**Sources:** [app/routers/config.py:1-181], [app/services/config_service.py:1-177]()

## LLM Configuration Management

LLM configurations define specific model instances (e.g., `gpt-4-turbo`, `qwen-max`) with their parameters.

### GET /api/config/llm

Returns all configured models grouped by provider.

**Response:**
```json
[
  {
    "provider": "openai",
    "model_name": "gpt-4-turbo",
    "model_display_name": "GPT-4 Turbo",
    "api_base": "https://api.openai.com/v1",
    "max_tokens": 4000,
    "temperature": 0.7,
    "timeout": 180,
    "retry_times": 3,
    "enabled": true,
    "input_price_per_1k": 0.01,
    "output_price_per_1k": 0.03,
    "currency": "USD",
    "capability_level": 5,
    "suitable_roles": ["deep_analysis"],
    "recommended_depths": ["深度", "全面"]
  }
]
```

**Sources:** [frontend/src/api/config.ts:38-71]()

### POST /api/config/llm

Adds or updates a model configuration. Automatically inherits API key from the parent provider.

**Key Inheritance Logic:**

```mermaid
graph TD
    Request["POST /api/config/llm<br/>{provider, model_name}"] --> CheckKey{"api_key provided?"}
    CheckKey -->|Yes| ValidateKey["Validate key format"]
    CheckKey -->|No| FetchProvider["Fetch provider config<br/>by name"]
    
    ValidateKey -->|Invalid| ClearKey["Clear api_key"]
    ValidateKey -->|Valid| UseProvided["Use provided key"]
    
    FetchProvider --> ProviderFound{"Provider found?"}
    ProviderFound -->|Yes| InheritKey["Inherit provider.api_key"]
    ProviderFound -->|No| EmptyKey["api_key = ''"]
    
    ClearKey --> Save["Save to system_configs"]
    UseProvided --> Save
    InheritKey --> Save
    EmptyKey --> Save
```

**Sources:** [app/services/config_service.py:44-177]()

### DELETE /api/config/llm/{provider}/{model_name}

Removes a model configuration from the system.

**Sources:** [app/services/config_service.py:1-177]()

### POST /api/config/llm/test

Tests a specific model configuration with a real API call.

**Request:**
```json
{
  "provider": "openai",
  "model_name": "gpt-4-turbo",
  "api_key": "sk-...",
  "api_base": "https://api.openai.com/v1",
  "max_tokens": 200,
  "temperature": 0.1
}
```

**Response:**
```json
{
  "success": true,
  "message": "测试成功",
  "response_time": 2.34,
  "details": {
    "model": "gpt-4-turbo",
    "response": "OK"
  }
}
```

**Sources:** [frontend/src/api/config.ts:159-168]()

### POST /api/config/llm/set-default

Sets the default LLM model for system operations.

**Request:**
```json
{
  "name": "gpt-4-turbo"
}
```

**Sources:** [app/services/config_service.py:1-177]()

## Data Source Configuration

Data source endpoints manage market data providers (Tushare, AKShare, BaoStock, Yahoo Finance, Finnhub).

### GET /api/config/datasource

Lists all configured data sources with truncated API keys.

**Sources:** [frontend/src/api/config.ts:87-106]()

### POST /api/config/datasource

Adds a new data source configuration.

**Request:**
```json
{
  "name": "AlphaVantage",
  "type": "alphavantage",
  "display_name": "Alpha Vantage - US Stocks",
  "provider": "Alpha Vantage Inc",
  "endpoint": "https://www.alphavantage.co/query",
  "timeout": 30,
  "rate_limit": 5,
  "priority": 3,
  "enabled": true,
  "api_key": "DEMO",
  "config_params": {}
}
```

**Sources:** [app/models/config.py:153-177]()

### PUT /api/config/datasource/{name}

Updates a data source configuration with smart key handling (same as provider updates).

**Sources:** [app/services/config_service.py:1-177]()

### DELETE /api/config/datasource/{name}

Removes a data source from the system.

**Sources:** [app/services/config_service.py:1-177]()

### POST /api/config/datasource/test

Tests data source connectivity by fetching a sample quote.

**Sources:** [frontend/src/api/config.ts:159-168]()

## Market Categories and Groupings

Market categories organize data sources by market type (A-shares, US stocks, HK stocks, crypto, futures). Data source groupings define priority ordering within each category.

### Market Category Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/config/market-categories` | List all categories |
| POST | `/api/config/market-categories` | Create category |
| PUT | `/api/config/market-categories/{id}` | Update category |
| DELETE | `/api/config/market-categories/{id}` | Delete category |

**Category Structure:**
```json
{
  "id": "a_shares",
  "name": "a_shares",
  "display_name": "A股",
  "description": "中国A股市场数据源",
  "enabled": true,
  "sort_order": 1
}
```

**Sources:** [frontend/src/api/config.ts:107-117]()

### Data Source Grouping Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/config/datasource-groupings` | List all groupings |
| POST | `/api/config/datasource-groupings` | Add source to category |
| DELETE | `/api/config/datasource-groupings` | Remove source from category |
| PUT | `/api/config/datasource-groupings/priority` | Update source priority |
| PUT | `/api/config/datasource-groupings/order` | Reorder sources in category |

**Priority Synchronization:**

When updating data source priority via grouping endpoints, the system synchronizes to both collections:

```mermaid
graph LR
    Request["PUT /datasource-groupings/priority"] --> UpdateGrouping["Update datasource_groupings<br/>collection"]
    UpdateGrouping --> GetActiveConfig["Fetch active system_configs<br/>(is_active=true)"]
    GetActiveConfig --> UpdateDSConfig["Update data_source_configs<br/>array in system_configs"]
    UpdateDSConfig --> IncrementVersion["Increment version number"]
    IncrementVersion --> Response["Return success"]
```

**Why Both Collections?**
- `datasource_groupings`: Frontend display and category management
- `system_configs.data_source_configs`: Runtime data source priority used by `DataSourceManager`

**Sources:** [frontend/src/api/config.ts:119-128]()

## Database Configuration

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/config/database` | List database configs |
| POST | `/api/config/database` | Add database |
| PUT | `/api/config/database/{name}` | Update database |
| DELETE | `/api/config/database/{name}` | Delete database |
| POST | `/api/config/database/test` | Test connection |

**Database Types:**
- `mongodb`: MongoDB connections
- `redis`: Redis connections
- `postgresql`: PostgreSQL connections
- `mysql`: MySQL connections

**Sources:** [frontend/src/api/config.ts:129-142]()

## System Settings

System settings control operational parameters like concurrency limits, timeouts, analysis defaults, and feature flags.

### GET /api/config/system-settings

Retrieves current system settings with metadata indicating source and editability.

**Response:**
```json
{
  "max_concurrent_tasks": 3,
  "default_analysis_timeout": 300,
  "enable_cache": true,
  "cache_ttl": 3600,
  "log_level": "INFO",
  "quick_analysis_model": "qwen-turbo",
  "deep_analysis_model": "qwen-max",
  "worker_heartbeat_interval_seconds": 30,
  "sse_poll_timeout_seconds": 1.0,
  "ta_use_app_cache": true
}
```

**Sources:** [frontend/src/api/config.ts:202-210]()

### PUT /api/config/system-settings

Updates system settings. Changes are immediately persisted to MongoDB and synchronized to the file system.

**Request:**
```json
{
  "max_concurrent_tasks": 5,
  "log_level": "DEBUG",
  "quick_analysis_model": "qwen-plus"
}
```

**Update Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant Router as "app/routers/config.py"
    participant Service as "app/services/config_service.py"
    participant UnifiedConfig as "app/core/unified_config.py"
    participant DB as "MongoDB"
    participant FileSystem
    
    Client->>Router: PUT /system-settings
    Router->>Service: update_system_settings(settings)
    Service->>DB: Fetch active SystemConfig
    Service->>Service: Merge settings config.system_settings.update()
    Service->>DB: Save SystemConfig (increment version)
    Service->>UnifiedConfig: sync_to_legacy_format()
    UnifiedConfig->>FileSystem: Write config files
    Service-->>Router: success=True
    Router-->>Client: 200 OK
```

**Sources:** [app/routers/config.py:1-181](), [app/services/config_service.py:1-177]()

## Configuration Import/Export

### POST /api/config/export

Exports the entire system configuration to JSON format with sensitive fields sanitized.

**Response:**
```json
{
  "config_name": "生产配置",
  "config_type": "system",
  "llm_configs": [],
  "data_source_configs": [],
  "database_configs": [],
  "system_settings": {},
  "exported_at": "2025-01-12T10:30:00",
  "version": 42
}
```

**Sanitization Rules:**
- `api_key`, `api_secret` -> `""`
- `password` -> `""`
- System settings keys containing `"key"`, `"secret"`, `"password"`, `"token"` -> `null`

**Sources:** [app/services/config_service.py:1-177]()

### POST /api/config/import

Imports a configuration JSON file. All sensitive fields are ignored during import to prevent credential injection.

**Request:**
```json
{
  "config_name": "导入的配置",
  "llm_configs": [],
  "data_source_configs": [],
  "database_configs": [],
  "system_settings": {}
}
```

**Import Process:**

```mermaid
graph TD
    Upload["Upload JSON file"] --> Validate["Validate structure (required fields)"]
    Validate -->|Invalid| Reject["Return 400 error"]
    Validate -->|Valid| Sanitize["Sanitize sensitive fields (clear api_key, password)"]
    Sanitize --> CreateConfig["Create SystemConfig object"]
    CreateConfig --> Save["Save to system_configs (is_active=true)"]
    Save --> DeactivateOld["Deactivate previous configs"]
    DeactivateOld --> Success["Return success"]
```

**Sources:** [app/services/config_service.py:1-177]()

## Model Catalog Management

The model catalog stores metadata about available models including display names, pricing, context lengths, and capabilities.

### GET /api/config/model-catalog

Returns all model catalogs grouped by provider.

**Response:**
```json
[
  {
    "provider": "openai",
    "provider_name": "OpenAI",
    "models": [
      {
        "name": "gpt-4-turbo",
        "display_name": "GPT-4 Turbo",
        "description": "Most capable GPT-4 model",
        "context_length": 128000,
        "max_tokens": 4096,
        "input_price_per_1k": 0.01,
        "output_price_per_1k": 0.03,
        "currency": "USD",
        "capabilities": ["function_calling", "vision", "json_mode"],
        "is_deprecated": false
      }
    ]
  }
]
```

**Sources:** [app/models/config.py:72-100]()

### GET /api/config/model-catalog/{provider}

Fetches catalog for a specific provider.

**Sources:** [app/models/config.py:91-100]()

### POST /api/config/model-catalog

Saves or updates a provider's model catalog.

**Request:**
```json
{
  "provider": "anthropic",
  "provider_name": "Anthropic",
  "models": [
    {
      "name": "claude-3-opus",
      "display_name": "Claude 3 Opus",
      "description": "Most capable Claude model",
      "context_length": 200000,
      "max_tokens": 4096,
      "capabilities": ["vision", "tool_use"]
    }
  ]
}
```

**Sources:** [app/models/config.py:91-100]()

### DELETE /api/config/model-catalog/{provider}

Deletes a provider's model catalog.

**Sources:** [app/models/config.py:91-100]()

### POST /api/config/model-catalog/init

Initializes default model catalogs for built-in providers (OpenAI, Anthropic, Google, etc.).

**Sources:** [app/models/config.py:91-100]()

## Security and Sanitization

All configuration endpoints implement defense-in-depth security:

**1. Response Sanitization**

```python
def _sanitize_llm_configs(items):
    return [LLMConfig(**{**i.model_dump(), "api_key": None}) for i in items]

def _sanitize_datasource_configs(items):
    for item in items:
        if is_valid_api_key(item.api_key):
            item.api_key = truncate_api_key(item.api_key)
        else:
            env_key = get_env_api_key_for_datasource(item.type)
            item.api_key = truncate_api_key(env_key) if env_key else None
```

**2. Request Sanitization**

```python
def add_llm_provider(request: LLMProviderRequest):
    sanitized = request.model_dump()
    sanitized['api_key'] = ""
    provider = LLMProvider(**sanitized)
```

**3. Smart Update Handling**

```python
def update_llm_provider(provider_id: str, request: LLMProviderRequest):
    update_data = request.model_dump(exclude_unset=True)
    if 'api_key' in update_data:
        if should_skip_api_key_update(update_data['api_key']):
            del update_data['api_key']
```

**API Key Handling Matrix:**

| Input Value | Action | Reason |
|-------------|--------|--------|
| `""` (empty string) | Save as-is | User wants to clear key |
| `"sk-99054...nZ8wN"` (truncated) | Skip update | Preserve existing key |
| `"your_api_key_here"` (placeholder) | Clear to `""` | Invalid placeholder |
| `"sk-proj-..."` (valid key) | Update | User provides new key |
| `None` / not provided | Skip update | No change requested |

**Sources:** [app/routers/config.py:1-181](), [app/services/config_service.py:1-177]()

## Frontend Integration

The frontend Vue components consume these endpoints through typed TypeScript clients:

**API Client Structure:**

```mermaid
graph LR
    Components["frontend/src/views/Settings/ConfigManagement.vue<br/>Vue Components"] --> TypedAPI["frontend/src/api/config.ts<br/>configApi object"]
    
    TypedAPI --> Auth["ApiClient<br/>(with auth headers)"]
    Auth --> Endpoints["app/routers/config.py<br/>/api/config/* endpoints"]
    
    TypedAPI -.->|Type Safety| Models["app/models/config.py<br/>TypeScript Interfaces"]
```

**Key Frontend Features:**
1. **Real-time validation** - Test buttons for providers and models
2. **Smart key display** - Shows truncated keys with source indicator (ENV/DB)
3. **Drag-and-drop ordering** - For data source priority in categories
4. **Confirmation dialogs** - For destructive operations (delete, reset)

**Sources:** [frontend/src/api/config.ts:1-255]()

---

# Page: Report Endpoints

# Report Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/database.py](app/core/database.py)
- [tests/0.1.14/create_sample_reports.py](tests/0.1.14/create_sample_reports.py)
- [tests/0.1.14/test_analysis_save.py](tests/0.1.14/test_analysis_save.py)
- [tests/0.1.14/test_data_structure.py](tests/0.1.14/test_data_structure.py)
- [tests/test_analysis_result.py](tests/test_analysis_result.py)
- [tests/test_mongodb_check.py](tests/test_mongodb_check.py)
- [tests/test_reports_api.py](tests/test_reports_api.py)
- [tests/verify_mongodb_data.py](tests/verify_mongodb_data.py)
- [tradingagents/config/database_manager.py](tradingagents/config/database_manager.py)

</details>



This document describes the REST API endpoints for managing and retrieving stock analysis reports. These endpoints handle listing, retrieving, and exporting completed analysis reports stored in MongoDB. For information about creating analysis tasks, see [Analysis and Task Endpoints](#14.1). For details on the underlying report storage system, see [Report Generation and Storage](#11.1).

## Overview

The Report Endpoints provide read access to completed stock analysis reports generated by the multi-agent analysis graph system. Reports are stored in MongoDB's analysis collections and contain comprehensive analysis data including market analysis, fundamental analysis, investment debate results, trading plans, and risk assessments.

Key capabilities:
- List reports with filtering by stock symbol, date range, status
- Retrieve full report details including all agent outputs
- Export reports in multiple formats (Markdown, DOCX, PDF, JSON)
- Access report metadata (model info, confidence scores, risk levels)

Sources: [tests/test_reports_api.py:68-121](), [tests/test_analysis_result.py:43-116](), [app/core/database.py:1-192]()

## Report Data Model

### Report Document Structure

Reports are stored as MongoDB documents containing key analytical fields and sub-documents:

| Field | Type | Description |
|-------|------|-------------|
| `analysis_id` | string | Unique identifier: `{symbol}_{YYYYMMDD_HHMMSS}` |
| `stock_symbol` | string | Stock ticker code (e.g., "600519", "AAPL", "0700.HK") |
| `stock_name` | string | Company name (e.g., "贵州茅台", "Apple Inc.") |
| `market_type` | string | Market classification: "A股", "港股", "美股" |
| `analysis_date` | string | Date in YYYY-MM-DD format |
| `timestamp` | datetime | Creation timestamp |
| `status` | string | Report status: "completed", "failed", "pending" |
| `model_info` | string | LLM model identifier used for analysis |
| `summary` | string | Executive summary of analysis |
| `recommendation` | string | Investment recommendation (BUY/SELL/HOLD) |
| `confidence_score` | number | Model confidence scale |
| `risk_level` | string | Risk assessment label |
| `analysts` | array | List of analyst types used: `["market_analyst", "fundamentals_analyst", "trader_agent"]` |
| `research_depth` | number | Analysis depth level |
| `reports` | object | Map of report sections to markdown content |

### Report Sections Map

The `reports` (or `state`) object contains markdown content for each analysis stage:

```json
{
  "market_report": "# 市场分析\n...",
  "fundamentals_report": "# 基本面分析\n...",
  "news_report": "# 新闻分析\n...",
  "final_trade_decision": "# 最终决策\n..."
}
```

Sources: [tests/0.1.14/create_sample_reports.py:24-133](), [tests/test_analysis_result.py:106-116]()

## Report Lifecycle Diagram

```mermaid
graph TB
    subgraph "Report Creation"
        Analysis["UnifiedAnalysisEngine<br/>Analysis Execution"]
        SaveReport["mongodb_report_manager<br/>save_analysis_report()"]
        MongoDB[(MongoDB<br/>analysis_reports collection)]
    end
    
    subgraph "Report Retrieval"
        ListEndpoint["/api/reports/list<br/>GET"]
        DetailEndpoint["/api/reports/{id}/detail<br/>GET"]
        DownloadEndpoint["/api/reports/{id}/download<br/>GET"]
    end
    
    subgraph "Frontend Display"
        ReportList["Reports List View<br/>frontend/src/views/Reports"]
        ReportDetail["Report Detail View<br/>ReportDetail.vue"]
        Export["Download Dialog<br/>Markdown/DOCX/PDF/JSON"]
    end
    
    Analysis -->|"generate reports"| SaveReport
    SaveReport -->|"insert document"| MongoDB
    
    ReportList -->|"fetch list"| ListEndpoint
    ListEndpoint -->|"query with filters"| MongoDB
    MongoDB -->|"return documents"| ListEndpoint
    
    ReportDetail -->|"fetch detail"| DetailEndpoint
    DetailEndpoint -->|"find by analysis_id"| MongoDB
    
    ReportDetail -->|"download request"| DownloadEndpoint
    DownloadEndpoint -->|"retrieve report"| MongoDB
    DownloadEndpoint -->|"convert format"| Export
    Export -->|"return file blob"| ReportDetail
```

Sources: [tests/test_reports_api.py:68-159](), [tests/test_analysis_result.py:43-116](), [app/core/database.py:69-140]()

## API Endpoints

### GET /api/reports/list

Retrieve a list of analysis reports with optional filtering and pagination.

**Authentication**: Required (JWT Bearer Token)

**Query Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `limit` | integer | No | 100 | Maximum number of reports to return |
| `page_size` | integer | No | 20 | Page size for pagination |
| `stock_symbol` | string | No | null | Filter by stock symbol |

**Response Format**:

```json
{
  "success": true,
  "data": {
    "reports": [
      {
        "id": "600519_20250731_120000",
        "stock_code": "600519",
        "analysis_date": "2025-07-31",
        "status": "completed",
        "analysts": ["market_analyst", "fundamentals_analyst"],
        "created_at": "2025-07-31T12:00:00Z"
      }
    ],
    "total": 1,
    "page": 1,
    "page_size": 20
  }
}
```

**Example Request**:

```bash
GET /api/reports/list?page_size=10
Authorization: Bearer {jwt_token}
```

Sources: [tests/test_reports_api.py:69-80](), [tests/test_analysis_result.py:45-48]()

### GET /api/reports/{id}/detail

Retrieve complete details of a specific analysis report including all report sections.

**Authentication**: Required (JWT Token)

**Path Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | string | Yes | The identifier of the report |

**Response Format**:

```json
{
  "success": true,
  "data": {
    "id": "600519_20250731_120000",
    "stock_symbol": "600519",
    "analysis_date": "2025-07-31",
    "status": "completed",
    "reports": {
      "market_report": "# Market Analysis...",
      "fundamentals_report": "# Fundamentals..."
    },
    "decision": {
      "action": "buy",
      "confidence": 0.85
    }
  }
}
```

Sources: [tests/test_reports_api.py:99-121](), [tests/test_analysis_result.py:63-78]()

### GET /api/reports/{id}/download

Download a report in the specified format (e.g., Markdown, JSON).

**Authentication**: Required (JWT Token)

**Path Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | string | Yes | The identifier of the report |

**Query Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `format` | string | No | markdown | Export format: "markdown", "docx", "pdf", "json" |

**Response**: Binary file stream with corresponding content type and headers.

Sources: [tests/test_reports_api.py:123-141]()

## Export Pipeline Diagram

```mermaid
graph LR
    subgraph "Download Request"
        FrontendReq["Frontend Client"]
        DownloadBtn["Export Action"]
    end
    
    subgraph "Backend Processing"
        ReportEndpoint["/api/reports/{id}/download"]
        ReportManager["Database Manager / Report Manager"]
    end
    
    subgraph "Format Conversion"
        MarkdownGen["Markdown Exporter"]
        PandocDocx["DOCX Exporter"]
        PandocPDF["PDF Exporter"]
        JSONGen["JSON Exporter"]
    end
    
    subgraph "Storage"
        MongoDB[(MongoDB Storage)]
    end
    
    FrontendReq -->|"user click"| DownloadBtn
    DownloadBtn -->|"GET /download?format=X"| ReportEndpoint
    ReportEndpoint -->|"query record"| ReportManager
    ReportManager -->|"fetch document"| MongoDB
    MongoDB -->|"return data"| ReportManager
    
    ReportEndpoint -->|"markdown"| MarkdownGen
    ReportEndpoint -->|"docx"| PandocDocx
    ReportEndpoint -->|"pdf"| PandocPDF
    ReportEndpoint -->|"json"| JSONGen
    
    MarkdownGen -->|"file stream"| FrontendReq
    PandocDocx -->|"file stream"| FrontendReq
    PandocPDF -->|"file stream"| FrontendReq
    JSONGen -->|"file stream"| FrontendReq
```

Sources: [tests/test_reports_api.py:123-141](), [app/core/database.py:69-140]()

## MongoDB Integration

### Collection Configuration and Connection

The application uses `DatabaseManager` and MongoDB collections to persist reports. Connection properties are configured via environment variables and checked through async ping operations.

```python
class DatabaseManager:
    """Database connection manager for async Motor client and Redis pools."""
    async def init_mongodb(self):
        self.mongo_client = _create_async_mongo_client()
        self.mongo_db = self.mongo_client[settings.MONGO_DB]
        await self.mongo_client.admin.command('ping')
```

Sources: [app/core/database.py:57-83](), [tradingagents/config/database_manager.py:19-40]()

## Error Handling

### Common Error Scenarios

| Error | HTTP Status | Cause | Solution |
|-------|-------------|-------|----------|
| Report not found | 404 | Invalid report ID | Verify report exists in database |
| Authentication failed | 401 | Missing/invalid JWT token | Refresh authentication token |
| Export tool missing | 500 | pandoc/wkhtmltopdf not installed | Install required system tools |
| Database connection failed | 503 | MongoDB unavailable | Verify MongoDB service status via health endpoint |

Sources: [tests/test_reports_api.py:31-65](), [tests/test_analysis_result.py:25-27]()

## Integration with Analysis Workflow

### Complete Report Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Frontend["Frontend App"]
    participant API["FastAPI /api/reports"]
    participant DB[(MongoDB)]
    
    User->>Frontend: View Analysis Results
    Frontend->>API: GET /api/reports/list
    API->>DB: Query reports collection
    DB-->>API: Return report summary list
    API-->>Frontend: Return JSON results
    
    User->>Frontend: Select Report Detail
    Frontend->>API: GET /api/reports/{id}/detail
    API->>DB: Find document by id
    DB-->>API: Return full document
    API-->>Frontend: Return complete report state & sections
    
    User->>Frontend: Download Report (Markdown/PDF)
    Frontend->>API: GET /api/reports/{id}/download?format=markdown
    API->>DB: Retrieve report contents
    API-->>Frontend: Stream file bytes
    Frontend-->>User: Trigger browser download
```

Sources: [tests/test_reports_api.py:67-142](), [tests/test_analysis_result.py:43-120]()

## Security and Performance

- **Authentication**: JWT validation is required for all `/api/reports` routes.
- **Indexes**: Compound and single-field indexing are applied on `analysis_reports` / `stock_basic_info` collections to optimize read latencies.
- **Data Integrity**: Verification scripts ensure required fields (`code`, `name`, `sse`) and document structures remain intact across updates.

Sources: [tests/test_reports_api.py:10-35](), [tests/verify_mongodb_data.py:130-144]()

---

# Page: Assistant, Skills and Knowledge Endpoints

# Assistant, Skills and Knowledge Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/embedded_nanobot.py](app/routers/embedded_nanobot.py)
- [app/routers/intelligent_assistant.py](app/routers/intelligent_assistant.py)
- [app/routers/knowledge.py](app/routers/knowledge.py)
- [app/routers/skill_generation.py](app/routers/skill_generation.py)
- [app/routers/skills.py](app/routers/skills.py)
- [app/schemas/intelligent_assistant.py](app/schemas/intelligent_assistant.py)
- [app/services/planned_analysis_service.py](app/services/planned_analysis_service.py)
- [app/services/skill_generation_service.py](app/services/skill_generation_service.py)
- [core/knowledge/financial_knowledge_manager.py](core/knowledge/financial_knowledge_manager.py)
- [core/knowledge/user_manual_manager.py](core/knowledge/user_manual_manager.py)
- [core/tools/implementations/assistant_ops/manual_reader.py](core/tools/implementations/assistant_ops/manual_reader.py)
- [frontend/src/api/assistant.ts](frontend/src/api/assistant.ts)
- [frontend/src/api/skillGeneration.ts](frontend/src/api/skillGeneration.ts)
- [frontend/src/api/skills.ts](frontend/src/api/skills.ts)

</details>



This leaf page details the implementation, data flows, and routing architecture for the intelligent assistant, skill management, skill generation workshop, RAG-based financial knowledge bases, user manuals, and embedded nanobot services in TradingAgents-CN. These capabilities are exposed via FastAPI routers located under `app/routers/` and backed by core services in `app/services/` and `core/`.

---

## 1. Intelligent Assistant and Planned Analysis Endpoints

The intelligent assistant subsystem provides chat, thread conversation memory, scoping context, and a 3-tier Plan-then-Execute analysis workflow (`seed_flow`, `llm_plan`, `react`). The primary entry points are defined in `app/routers/intelligent_assistant.py` and supported by `app/services/planned_analysis_service.py` [app/routers/intelligent_assistant.py:31-49]().

### Core Architecture and SSE Heartbeat Streaming
To accommodate long-running tool executions (e.g., valuation Excel generation or multi-step tool calls lasting 30–180 seconds), standard HTTP connections use Server-Sent Events (SSE) wrapped with a resilient heartbeat mechanism (`sse_stream_with_heartbeat`) [app/routers/intelligent_assistant.py:60-116](). Instead of timing out the underlying generator, an isolated `_pump()` background task pushes items into an `asyncio.Queue`, while `asyncio.wait_for` emits `: keepalive\n\n` heartbeat events every 15 seconds without killing the active generator [app/routers/intelligent_assistant.py:80-116]().

```mermaid
graph TD
    Client["Client fetchSSE"] -->|"POST /api/assistant/chat"| Router["app/routers/intelligent_assistant.py"]
    Router --> Wrapper["sse_stream_with_heartbeat"]
    Wrapper --> Pump["_pump Task"]
    Pump --> Agen["Async Generator (LLM / Tool Execution)"]
    Agen -->|"Queue Put"| Queue["asyncio.Queue"]
    Queue -->|"Get with 15s Timeout"| Waiter["asyncio.wait_for"]
    Waiter -->|"Timeout"| Heartbeat[": keepalive\n\n"]
    Waiter -->|"Chunk"| Stream["SSE Event Stream"]
    
    sub: "Code Entity Space"
    Router -.->|"calls"| Wrapper
    Wrapper -.->|"spawns"| Pump
    Pump -.->|"consumes"| Agen
    Wrapper -.->|"reads"| Queue
    end

    sub: "Natural Language Space"
    Client -.->|"User Chat / Planned Analysis Request"| Router
    end
```
**Sources:** `app/routers/intelligent_assistant.py:60-116` [app/routers/intelligent_assistant.py:60-116]()

### Planned Analysis Workflow (Plan-then-Execute)
Handled via `PlannedAnalysisService`, the assistant evaluates queries through a tripartite guarantee pipeline [app/services/planned_analysis_service.py:1-157]():
1. **Seed Flow Matching**: Direct template routing for standard queries.
2. **LLM Autonomous Planning**: Generating structured step graphs (`AnalysisPlan`, `PlanStep`) [core/agents/planner_models.py]().
3. **ReAct Fallback**: Dynamic tool-calling loop using `UnifiedLLMClient` injected with tool definitions from `get_tool_registry()` [app/services/planned_analysis_service.py:180-208]().

---

## 2. Skill Management and Execution Endpoints

The Skill Management API (`app/routers/skills.py`) provides CRUD operations, SKILL.md parsing, URL imports, and integration with the system's `ToolRegistry` [app/routers/skills.py:1-37](). Skills can be written as pure Python functions, HTTP webhooks, or MCP (Model Context Protocol) servers [app/routers/skills.py:28-32]().

### Key Data Structures and Converters
* **`SkillResponse` & `SkillCreateRequest`**: Pydantic models capturing metadata, parameters (`parameters`), return types (`returns`), execution implementations (`implementation`), and instruction prompts (`instructions`) [app/routers/skills.py:46-88]().
* **`_doc_to_response`**: Serializes MongoDB documents into API response contracts, detecting execution types (`knowledge`, `python`, `http`, `mcp`) [app/routers/skills.py:109-140]().
* **`_kwargs_to_cli_args`**: Translates LLM keyword arguments into script command-line arguments, supporting explicit `cli_args` arrays, positional fallbacks (`query`, `question`, `q`, `input`), and boolean flag formatting [app/routers/skills.py:164-211]().

```mermaid
graph TD
    API["app/routers/skills.py"] -->|"Parses SKILL.md"| Parser["core.skills.parser.SkillParser"]
    API -->|"Converts Schema"| Converter["core.skills.converter.SkillConverter"]
    API -->|"Executes Script"| ScriptExec["core.skills.script_executor.ScriptSkillExecutor"]
    API -->|"Registers Tool"| Registry["core.tools.registry.get_tool_registry()"]
    
    sub: "Code Entity Space"
    API -.->|_doc_to_response| SkillResp["SkillResponse Model"]
    API -.->|_kwargs_to_cli_args| CLIArgs["CLI Arguments List"]
    end
    
    sub: "Natural Language Space"
    Parser -.->|"Read SKILL.md Metadata"| API
    end
```
**Sources:** `app/routers/skills.py:1-213` [app/routers/skills.py:1-213]()

---

## 3. Skill Generation Workshop Endpoints

The Skill Generation service (`app/services/skill_generation_service.py`) orchestrates automated skill creation through requirement interviews, tool reconnaissance, code synthesis, and whitebox/blackbox evaluation [app/services/skill_generation_service.py:1-93]().

### Pipeline Orchestration Components
* **`RequirementAnalyzer`**: Analyzes natural language descriptions, verifies boundary limits (`BoundaryCheck`), and classifies requirement modes (`local_data` vs `external_api`) [app/services/skill_generation_service.py:75-80]() [frontend/src/api/skillGeneration.ts:138-237]().
* **`DefaultReconnaissanceController`**: Probes external interfaces and queries vector capability indices (`CapabilityIndexService`) to recommend suitable data sources and existing tools [app/services/skill_generation_service.py:81-84, 131-163]().
* **`IterationController`**: Manages up to `SKILL_PIPELINE_MAX_ITERATIONS` (default 10) build-and-test loops, evaluating executability, authenticity, completeness, and relevance via LLM judge评分 [app/services/skill_generation_service.py:44-92]().

---

## 4. Financial & User Manual Knowledge Endpoints

Knowledge endpoints (`app/routers/knowledge.py`) expose RAG-based search and document management backed by Qdrant vector storage [app/core/knowledge/financial_knowledge_manager.py:1-157]() [app/routers/knowledge.py:1-19]().

### Knowledge Managers
* **`FinancialKnowledgeManager`**: Singleton managing domain concepts, investment methodologies, and patterns inside the `knowledge_finance` Qdrant collection [core/knowledge/financial_knowledge_manager.py:25, 106-121](). It delegates embedding calculations to `EmbeddingManager` [core/knowledge/financial_knowledge_manager.py:140-142]() and handles deterministic UUID hashing via `uuid.uuid5` [core/knowledge/financial_knowledge_manager.py:199]().
* **`UserManualManager`**: Operates on a dedicated `user_manual_v3` vector collection, slicing markdown user manuals (`user-manual-v3.0.md` or `jdyun-user-manual-v3.0.md`) by heading hierarchy [core/knowledge/user_manual_manager.py:1-33](). 
* **`read_user_manual_section` Tool**: A registered assistant tool (`core/tools/implementations/assistant_ops/manual_reader.py`) that performs fuzzy matching and multi-fragment substring analysis against manual files to answer user operational queries without flooding system prompts [core/tools/implementations/assistant_ops/manual_reader.py:114-175]().

```mermaid
graph TD
    Client["Client / API Request"] -->|"POST /api/knowledge/search"| Router["app/routers/knowledge.py"]
    Router --> KM["FinancialKnowledgeManager"]
    KM --> EM["EmbeddingManager"]
    KM --> VS["VectorStoreManager (Qdrant)"]
    VS --> Q[collection: knowledge_finance]
    
    ManualClient["Assistant Tool Call"] --> Reader["read_user_manual_section"]
    Reader --> UMM["UserManualManager"]
    UMM --> VSU[collection: user_manual_v3]

    sub: "Code Entity Space"
    Router -.->|_get_km| KM
    KM -.->|get_embedding| EM
    end
```
**Sources:** `app/routers/knowledge.py:1-125` [app/routers/knowledge.py:1-125](), `core/knowledge/financial_knowledge_manager.py:106-207` [core/knowledge/financial_knowledge_manager.py:106-207](), `core/tools/implementations/assistant_ops/manual_reader.py:114-175` [core/tools/implementations/assistant_ops/manual_reader.py:114-175]()

---

## 5. Embedded Nanobot Endpoints

The embedded nanobot router (`app/routers/embedded_nanobot.py`) manages sandbox chat sessions, thread archiving, context updating, and event tracing under `/api/embedded-nanobot` [app/routers/embedded_nanobot.py:1-18]().

### Audit and Event Logging
* **`_append_nanobot_event_log`**: Captures streaming events into NDJSON files (`logs/embedded_nanobot_events/`) for session debugging and post-mortem analysis [app/routers/embedded_nanobot.py:24-41]().
* **`EmbeddedNanobotService`**: Orchestrates stateful execution across thread repositories in MongoDB, applying session keys and thread contexts (`EmbeddedNanobotChatRequest`) [app/routers/embedded_nanobot.py:133-161]().

---

## API Router Summary Table

| Endpoint Prefix | Primary Router File | Key Operations / Functions | Core Service / Manager |
| :--- | :--- | :--- | :--- |
| `/api/assistant` | `app/routers/intelligent_assistant.py` [app/routers/intelligent_assistant.py:37]() | `/chat`, `/threads`, `/conversation`, `/user-manual-index/rebuild` | `IntelligentAssistantService`, `PlannedAnalysisService`, `UserManualManager` |
| `/api/skills` | `app/routers/skills.py` [app/routers/skills.py:37]() | CRUD, SKILL.md import, URL import, tool registration | `SkillParser`, `SkillExecutor`, `ToolRegistry` |
| `/api/skill-generation` | `app/routers/skill_generation.py` | Session start, code iteration, Judge evaluation | `SkillGenerationService`, `IterationController` |
| `/api/knowledge` | `app/routers/knowledge.py` [app/routers/knowledge.py:19]() | `/search`, `/documents`, `/init`, `/stats` | `FinancialKnowledgeManager`, `EmbeddingManager` |
| `/api/embedded-nanobot` | `app/routers/embedded_nanobot.py` [app/routers/embedded-nanobot:18]() | `/chat`, `/threads`, `/threads/{id}/context` | `EmbeddedNanobotService` |

**Sources:** `app/routers/skills.py:37` [app/routers/skills.py:37](), `app/routers/intelligent_assistant.py:37` [app/routers/intelligent_assistant.py:37](), `app/routers/knowledge.py:19` [app/routers/knowledge.py:19](), `app/routers/embedded_nanobot.py:18` [app/routers/embedded_nanobot.py:18]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agents/adapters/__init__.py](core/agents/adapters/__init__.py)
- [core/agents/adapters/position/__init__.py](core/agents/adapters/position/__init__.py)
- [core/agents/adapters/review/__init__.py](core/agents/adapters/review/__init__.py)
- [core/agents/analyst_registry.py](core/agents/analyst_registry.py)
- [docs/07-courses/v3.0/phase-01-discover/lesson-01-stock-screening.md](docs/07-courses/v3.0/phase-01-discover/lesson-01-stock-screening.md)
- [docs/07-courses/v3.0/phase-01-discover/lesson-03-single-analysis-basic.md](docs/07-courses/v3.0/phase-01-discover/lesson-03-single-analysis-basic.md)
- [docs/07-courses/v3.0/real-frontend-display-names.md](docs/07-courses/v3.0/real-frontend-display-names.md)
- [frontend/src/constants/agentLabels.ts](frontend/src/constants/agentLabels.ts)

</details>



This page provides an overview of worked examples, practical tutorials, and the structured learning materials located under `docs/07-courses/` [docs/07-courses/v3.0/phase-01-discover/lesson-03-single-analysis-basic.md:1-3]() for the TradingAgents-CN platform. These resources bridge user-facing analysis workflows with underlying codebase implementations, supporting both basic exploration and advanced multi-agent orchestration.

For installation details, see [Getting Started](#2). For complete API routing specifications, see [API Reference](#14).

## 15.1 Basic Analysis Examples

Basic analysis examples cover single-stock walkthroughs via the command-line interface, the Vue 3 web frontend, and REST API endpoints. Learning materials such as `lesson-03-single-analysis-basic.md` provide step-by-step guidance on entering stock symbols (e.g., `600519` for Kweichow Moutai), executing data validation checks, selecting analysis depths, and interpreting structured outputs [docs/07-courses/v3.0/phase-01-discover/lesson-03-single-analysis-basic.md:27-49]().

For detailed CLI command references, web UI navigation flows, and API payload examples, see [Basic Analysis Examples](#15.1).

```mermaid
graph TD
    UserAction[""UserStockInput""] --> WebUI[""SingleAnalysis.vue""]
    WebUI --> FastAPI[""app/main.py:analysis_router""]
    FastAPI --> Engine[""UnifiedAnalysisService""]
    Engine --> Registry[""AnalystRegistry<br/>core/agents/analyst_registry.py""]
    Registry --> Agents[""MarketAnalystV2 & FundamentalsAnalystV2""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [docs/07-courses/v3.0/phase-01-discover/lesson-03-single-analysis-basic.md:27-49](), [core/agents/analyst_registry.py:26-65]()

## 15.2 Advanced Workflows

Advanced workflows transition from single-stock execution to multi-stock screening-to-analysis pipelines, batch processing, and paper trading loops. Using natural language stock screening (as documented in `lesson-01-stock-screening.md`), users can filter thousands of A-share instruments down to targeted watchlists and push them directly into batch analysis workflows [docs/07-courses/v3.0/phase-01-discover/lesson-01-stock-screening.md:11-14]().

For batch execution logic, custom workflow templates, and portfolio review loops, see [Advanced Workflows](#15.2).

```mermaid
graph TD
    ScreeningUI[""Screening/index.vue""] --> NLPQuery[""NaturalLanguageFilter""]
    NLPQuery --> ScreeningSvc[""ScreeningService""]
    ScreeningSvc --> BatchView[""BatchAnalysis.vue""]
    BatchView --> TaskWorker[""app/worker/analysis_worker.py""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [docs/07-courses/v3.0/phase-01-discover/lesson-01-stock-screening.md:11-28](), [frontend/src/constants/agentLabels.ts:1-20]()

## 15.3 Configuration Examples

Configuration examples demonstrate how to customize agent behaviors, adjust analysis depths, and manage LLM provider bindings using YAML configuration files and environment overrides. The platform supports multiple research depth tiers and specialized analyst roles registered through `AnalystRegistry` [core/agents/analyst_registry.py:64-75]().

For sample YAML configuration templates, cost- versus quality-oriented setup guides, and runtime parameter overrides, see [Configuration Examples](#15.3).

```mermaid
graph TD
    YAMLConfig[""Config YAML / .env""] --> ConfigMgr[""UnifiedConfigManager""]
    ConfigMgr --> RegistrySetup[""AnalystRegistry<br/>core/agents/analyst_registry.py""]
    RegistrySetup --> BuiltinAgents[""BUILTIN_AGENTS mapping""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [core/agents/analyst_registry.py:64-75](), [core/agents/adapters/__init__.py:132-154]()

---

# Page: Basic Analysis Examples

# Basic Analysis Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/ModelConfig.vue](frontend/src/components/ModelConfig.vue)
- [frontend/src/views/Analysis/SingleAnalysis.vue](frontend/src/views/Analysis/SingleAnalysis.vue)
- [frontend/src/views/Favorites/index.vue](frontend/src/views/Favorites/index.vue)
- [frontend/src/views/Reports/ReportDetail.vue](frontend/src/views/Reports/ReportDetail.vue)
- [frontend/src/views/Stocks/Detail.vue](frontend/src/views/Stocks/Detail.vue)
- [tests/test_api_analysis.py](tests/test_api_analysis.py)
- [tests/test_api_format.py](tests/test_api_format.py)
- [tests/test_decision_data.py](tests/test_decision_data.py)
- [tests/test_existing_results.py](tests/test_existing_results.py)
- [tests/test_fixed_analysis.py](tests/test_fixed_analysis.py)
- [tests/test_mongodb_save.py](tests/test_mongodb_save.py)
- [tests/test_progress_steps.py](tests/test_progress_steps.py)
- [tests/test_reports_fix.py](tests/test_reports_fix.py)

</details>



This page provides technical walkthroughs demonstrating the three primary methods for executing single-stock and ETF analyses in TradingAgents-CN: the Command Line Interface (CLI), the Vue 3 web application interface, and direct programmatic REST API calls. 

For advanced multi-agent batch analysis and custom workflows, refer to subsequent workflow documentation. For initial platform setup, see installation guides.

Sources: [frontend/src/views/Analysis/SingleAnalysis.vue:1-167](), [tests/test_api_analysis.py:10-130]()

---

## 1. Overview of Analysis Interfaces

TradingAgents-CN supports three distinct entry points for triggering and monitoring single-analysis tasks. Each interface communicates with the unified backend analysis services.

| Interface | Primary Entry Point / File | Target Audience / Use Case |
|-----------|---------------------------|----------------------------|
| **CLI** | `cli/main.py` | Developers, automated pipeline scripting, terminal environments |
| **Vue 3 Web App** | `frontend/src/views/Analysis/SingleAnalysis.vue` | End users, interactive exploration, real-time visual progress monitoring |
| **REST API** | `/api/analysis/single` via `tests/test_api_analysis.py` | System integrators, programmatic backend services, custom clients |

Sources: [frontend/src/views/Analysis/SingleAnalysis.vue:1-50](), [tests/test_api_analysis.py:10-65]()

### Analysis Interface Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIUser["UserCLIInput<br/>cli/main.py"]
        WebUser["UserBrowser<br/>SingleAnalysis.vue"]
        APIClient["APIClientScript<br/>test_api_analysis.py"]
    end
    
    subgraph "CodeEntitySpace"
        CLIHandler["cli_main_entry()<br/>cli/main.py"]
        APIEndpoint["POST_/api/analysis/single<br/>app/routers/analysis.py"]
        TaskService["TaskAnalysisService<br/>app/services/task_service.py"]
        UnifiedEngine["UnifiedAnalysisEngine<br/>core/workflow/"]
    end
    
    CLIUser --> CLIHandler
    WebUser --> APIEndpoint
    APIClient --> APIEndpoint
    
    APIEndpoint --> TaskService
    CLIHandler --> TaskService
    TaskService --> UnifiedEngine
```

Sources: [frontend/src/views/Analysis/SingleAnalysis.vue:1-167](), [tests/test_api_analysis.py:30-65]()

---

## 2. Command Line Interface (CLI) Analysis Example

The command-line interface provides an interactive terminal session that guides users through market selection, ticker entry, analysis depth, and analyst team selection.

### Running a CLI Analysis

Execute the CLI module from the root directory:

```bash
# Start interactive CLI
python -m cli.main
```

### CLI Execution Workflow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PromptInput["InteractiveTerminalPrompt"]
    end
    
    subgraph "CodeEntitySpace"
        MainModule["main()<br/>cli/main.py"]
        MarketSelect["select_market()<br/>cli/utils.py"]
        TickerInput["get_ticker()<br/>cli/utils.py"]
        GraphPropagate["graph.propagate()<br/>tradingagents/graph/"]
    end
    
    PromptInput --> MainModule
    MainModule --> MarketSelect
    MarketSelect --> TickerInput
    TickerInput --> GraphPropagate
```

Sources: [cli/main.py:1-50](), [tests/test_progress_steps.py:48-80]()

---

## 3. Vue 3 Web Application Walkthrough

The modern Vue 3 frontend replaces legacy Streamlit interfaces, offering dedicated views for single analysis configuration, model tuning, and report inspection.

### Single Analysis View (`SingleAnalysis.vue`)

Users configure and launch single analyses using `frontend/src/views/Analysis/SingleAnalysis.vue`. The form collects:
- **Stock Code & Market**: Supports 6-digit A-share codes (e.g., `000001`), ETFs (e.g., `512400`), and market classification [frontend/src/views/Analysis/SingleAnalysis.vue:50-98]().
- **Analysis Date & Validation**: Selects benchmarking dates with pre-flight data verification via `handleValidateData` [frontend/src/views/Analysis/SingleAnalysis.vue:100-123]().
- **Research Depth**: 1 to 5 scaling options determining debate rounds and model complexity [frontend/src/views/Analysis/SingleAnalysis.vue:125-145]().
- **Analyst Team Selection**: Granular selection of market, fundamentals, sentiment, and risk analysts [frontend/src/views/Analysis/SingleAnalysis.vue:147-167]().

### Model Configuration Component (`ModelConfig.vue`)

Model parameters (such as `quickAnalysisModel` and `deepAnalysisModel`) are configured via `frontend/src/components/ModelConfig.vue`, which categorizes models by capability level (`capability_level`) and suitable roles [frontend/src/components/ModelConfig.vue:1-89]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        WebForm["SingleAnalysisForm<br/>SingleAnalysis.vue"]
        ModelSelector["ModelConfigComponent<br/>ModelConfig.vue"]
    end
    
    subgraph "CodeEntitySpace"
        SubmitForm["handleValidateData()<br/>SingleAnalysis.vue"]
        ModelProps["ModelConfigProps<br/>ModelConfig.vue:135"]
        ApiCaller["analysisApi.submitTask()<br/>frontend/src/api/analysis.ts"]
    end
    
    WebForm --> ModelSelector
    ModelSelector --> ModelProps
    WebForm --> SubmitForm
    SubmitForm --> ApiCaller
```

Sources: [frontend/src/views/Analysis/SingleAnalysis.vue:34-167](), [frontend/src/components/ModelConfig.vue:1-118]()

---

## 4. REST API Single-Analysis Walkthrough

Programmatic integration relies on FastAPI endpoints. A complete integration cycle involves authentication, task submission, and asynchronous status polling.

### 1. Authentication and Token Retrieval

Clients authenticate against `/api/auth/login` to obtain a Bearer access token [tests/test_api_format.py:19-38]():

```python
login_data = {
    "username": "admin",
    "password": "admin123"
}
response = requests.post("http://localhost:8000/api/auth/login", json=login_data)
access_token = response.json()["data"]["access_token"]
```

### 2. Submitting an Analysis Request

Submit analysis payloads to `/api/analysis/single` with required stock code and parameters [tests/test_api_format.py:40-65]():

```python
analysis_request = {
    "stock_code": "000008",
    "parameters": {
        "market_type": "A股",
        "analysis_date": "2025-08-20",
        "research_depth": "快速",
        "selected_analysts": ["market"],
        "quick_analysis_model": "qwen-turbo",
        "deep_analysis_model": "qwen-max"
    }
}
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {access_token}"
}
response = requests.post("http://localhost:8000/api/analysis/single", json=analysis_request, headers=headers)
task_id = response.json()["data"]["task_id"]
```

### 3. Monitoring Task Status and Fetching Results

Poll the status endpoint `/api/analysis/tasks/{task_id}/status` until completion, then retrieve structured reports via `/api/analysis/tasks/{task_id}/result` [tests/test_api_format.py:76-113]():

```python
status_response = requests.get(f"http://localhost:8000/api/analysis/tasks/{task_id}/status", headers=headers)
status_data = status_response.json()["data"]

if status_data["status"] == "completed":
    result_response = requests.get(f"http://localhost:8000/api/analysis/tasks/{task_id}/result", headers=headers)
    reports = result_response.json()["data"]["reports"]
```

Sources: [tests/test_api_format.py:10-150](), [tests/test_api_analysis.py:30-112]()

---

## 5. Basic Configuration Setup

All analysis entry points rely on unified environment variables defined in `.env` files for LLM provider keys and data source integrations.

### Minimum Required Environment Variables

```bash
# LLM Provider Configuration
DASHSCOPE_API_KEY=sk-your_dashscope_key

# Data Sources
TUSHARE_TOKEN=your_tushare_token
FINNHUB_API_KEY=your_finnhub_key

# Persistence
MONGODB_URI=mongodb://localhost:27017/
REDIS_HOST=localhost
```

Sources: [tests/test_existing_results.py:15-40]()

---

# Page: Advanced Workflows

# Advanced Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/screening.py](app/routers/screening.py)
- [app/services/database_screening_service.py](app/services/database_screening_service.py)
- [app/services/enhanced_screening/utils.py](app/services/enhanced_screening/utils.py)
- [app/services/enhanced_screening_service.py](app/services/enhanced_screening_service.py)
- [app/services/screening/eval_utils.py](app/services/screening/eval_utils.py)
- [app/services/screening_service.py](app/services/screening_service.py)
- [core/agents/analyst.py](core/agents/analyst.py)
- [core/agents/assertion_executor.py](core/agents/assertion_executor.py)
- [core/agents/manager.py](core/agents/manager.py)
- [core/agents/researcher.py](core/agents/researcher.py)
- [core/agents/trader.py](core/agents/trader.py)
- [core/agents/universal.py](core/agents/universal.py)
- [core/workflow/builder.py](core/workflow/builder.py)
- [tests/test_akshare_alternative.py](tests/test_akshare_alternative.py)
- [tests/test_akshare_api.py](tests/test_akshare_api.py)
- [tests/test_akshare_debug.py](tests/test_akshare_debug.py)
- [tests/test_akshare_direct.py](tests/test_akshare_direct.py)
- [tests/test_akshare_priority.py](tests/test_akshare_priority.py)
- [tests/test_batch_analysis_planA.py](tests/test_batch_analysis_planA.py)
- [tests/test_financial_metrics_fix.py](tests/test_financial_metrics_fix.py)
- [tests/test_target_price.py](tests/test_target_price.py)
- [utils/check_version_consistency.py](utils/check_version_consistency.py)
- [utils/cleanup_unnecessary_dirs.py](utils/cleanup_unnecessary_dirs.py)

</details>



## Purpose and Scope

This document covers complex analysis workflows, batch orchestration, screening-to-analysis pipelines, custom agent workflows, and advanced configuration patterns in the `TradingAgents-CN` system. It bridges high-level financial analysis concepts with concrete code entities (`EnhancedScreeningService`, `DatabaseScreeningService`, `app/routers/screening.py`, `core/workflow/builder.py`, etc.). For basic usage examples, see [Basic Analysis Examples](#15.1).

---

## 1. Batch Analysis Workflows

### Batch Analysis Architecture

The batch analysis subsystem supports concurrent execution of multi-agent LLM analysis across multiple stock symbols. The execution flow manages task distribution, worker pools, and isolated graph instances via `TradingAgentsGraph` to avoid shared-state corruption.

```mermaid
graph TB
    BatchRequest["BatchAnalysisRequest<br/>symbols: List[str]<br/>parameters: AnalysisParameters"] --> AnalysisService["AnalysisService<br/>app/services/analysis_service.py"]
    
    AnalysisService --> BatchCreation["create_analysis_batch()<br/>batch_id generation"]
    BatchCreation --> TaskGeneration["Task Generation Loop"]
    
    TaskGeneration --> Task1["AnalysisTask<br/>symbol: '600519'"]
    TaskGeneration --> Task2["AnalysisTask<br/>symbol: '000001'"]
    TaskGeneration --> Task3["AnalysisTask<br/>symbol: '600036'"]
    
    Task1 --> QueueService["QueueService<br/>Redis-based queue"]
    Task2 --> QueueService
    Task3 --> QueueService
    
    QueueService --> WorkerPool["Worker Pool<br/>ThreadPoolExecutor<br/>max_workers=3"]
    
    WorkerPool --> Worker1["Worker 1<br/>execute_analysis_sync()"]
    WorkerPool --> Worker2["Worker 2<br/>execute_analysis_sync()"]
    WorkerPool --> Worker3["Worker 3<br/>execute_analysis_sync()"]
    
    Worker1 --> TradingGraph1["TradingAgentsGraph<br/>Instance 1"]
    Worker2 --> TradingGraph2["TradingAgentsGraph<br/>Instance 2"]
    Worker3 --> TradingGraph3["TradingAgentsGraph<br/>Instance 3"]
    
    TradingGraph1 --> ProgressTracker["RedisProgressTracker<br/>per-task progress"]
    TradingGraph2 --> ProgressTracker
    TradingGraph3 --> ProgressTracker
    
    ProgressTracker --> BatchMonitor["Batch Monitor<br/>aggregate progress<br/>update batch status"]
```

Each worker instantiates an isolated `TradingAgentsGraph` pipeline. Task distribution and concurrency bounds are managed through Redis-backed queues [app/services/analysis_service.py:46-98]().

Sources: [app/services/analysis_service.py:46-98](), [app/services/simple_analysis_service.py:591-729]()

### Batch Submission via API

Batch analysis tasks are submitted through FastAPI routers [app/routers/analysis.py:97-171]():

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `title` | string | Batch title | `"今日蓝筹股分析"` |
| `description` | string (optional) | Batch description | `"分析前10大蓝筹股"` |
| `symbols` | List[string] | Stock codes (1-10) | `["600519", "000001", "600036"]` |
| `parameters` | AnalysisParameters | Shared configuration | `{"research_depth": "标准"}` |

Sources: [app/routers/analysis.py:97-171](), [app/models/analysis.py:165-174]()

---

## 2. Screening-to-Analysis Pipelines

### Automated Screening and Pipeline Integration

A common advanced workflow involves filtering stocks via `EnhancedScreeningService` and automatically piping the resulting symbols into the multi-agent analysis engine or a batch processing queue.

```mermaid
graph TB
    ScreeningRequest["ScreeningRequest<br/>app/routers/screening.py"] --> EnhancedService["EnhancedScreeningService<br/>app/services/enhanced_screening_service.py"]
    
    EnhancedService --> ConditionAnalysis["_analyze_conditions()<br/>Evaluate filters"]
    
    ConditionAnalysis --> DBCheck{Database Can Handle?}
    DBCheck -->|Yes| DBScreen["DatabaseScreeningService<br/>app/services/database_screening_service.py<br/>Collection: stock_screening_view"]
    DBCheck -->|No| TraditionalScreen["ScreeningService<br/>Fallback API method"]
    
    DBScreen --> Enrichment["Enrich Quotes<br/>market_quotes collection<br/>PE/PB/ROE metrics"]
    TraditionalScreen --> Enrichment
    
    Enrichment --> ScreenedSymbols["List of Filtered Tickers<br/>e.g., ['000001', '600036']"]
    
    ScreenedSymbols --> BatchPipeline["AnalysisService / Batch Queue<br/>Trigger Multi-Agent Analysis"]
```

The `EnhancedScreeningService` inspects user-defined criteria (`ScreeningCondition`) and routes queries to `DatabaseScreeningService` using MongoDB aggregation pipelines (`stock_screening_view`) before enriching results with real-time quotes [app/services/enhanced_screening_service.py:37-142](), [app/services/database_screening_service.py:34-118]().

Sources: [app/services/enhanced_screening_service.py:37-142](), [app/services/database_screening_service.py:34-118](), [app/routers/screening.py:170-194]()

---

## 3. Custom Agent and Workflow Creation

### Creating Custom Analyst Agents

Custom workflows can be built by defining specialized agents that inherit from `AnalystAgent`, `ResearcherAgent`, or `ManagerAgent`.

```mermaid
graph TB
    CustomAgent["Custom Analyst Agent<br/>e.g., IndustryAnalyst"] --> AgentDefinition["Agent Definition<br/>_build_system_prompt()<br/>_build_user_prompt()"]
    
    AgentDefinition --> ToolBinding["Tool Binding<br/>llm.bind_tools()"]
    
    ToolBinding --> Tool1["get_custom_metric_unified<br/>Custom API / SDK"]
    
    CustomAgent --> GraphIntegration["Workflow Definition<br/>core/workflow/builder.py"]
    
    GraphIntegration --> AgentNode["Add State Node<br/>graph.add_node()"]
    GraphIntegration --> ConditionalEdge["Add Conditional Edge<br/>graph.add_conditional_edges()"]
```

Custom agents implement `execute(state)` to inspect incoming state (such as `ticker`, `analysis_date`), execute tool calls via LangChain bindings, and persist structured reports back into the shared workflow state dictionary [core/agents/analyst.py:21-105](), [core/workflow/builder.py:40-160]().

Sources: [core/agents/analyst.py:21-105](), [core/workflow/builder.py:40-160]()

---

## 4. Multi-Market Comparison Workflows

### Cross-Market Analysis Architecture

The platform provides unified data access across A-Shares, Hong Kong, and US equities via market detection and adapter routing:

| Market | Pattern | Example Codes | Primary Data Sources |
|--------|---------|---------------|---------------------|
| **A-Share** | `^\d{6}$` | `600519`, `000001` | Tushare, AKShare, BaoStock [tests/test_akshare_priority.py:15-35]() |
| **Hong Kong** | `^\d{4,5}\.HK$` | `09988.HK`, `00700.HK` | AKShare, Yahoo Finance |
| **US Stock** | `^[A-Z]+$` | `AAPL`, `TSLA` | Finnhub, Yahoo Finance |

Sources: [tests/test_akshare_priority.py:15-35](), [tests/test_akshare_direct.py:10-68]()

---

## 5. Advanced Configuration Patterns

### Research Depth and Debate Round Control

The system supports 5 research depth tiers that configure the amount of deliberation between bull/bear researchers and risk assessment nodes [app/services/simple_analysis_service.py:372-588]():

| Depth Level | Chinese Name | Debate Rounds | Risk Rounds | Memory Integration | Estimated Runtime |
|-------------|--------------|---------------|-------------|--------------------|-------------------|
| **1** | 快速 | 1 | 1 | Disabled | 2–4 minutes |
| **2** | 基础 | 1 | 1 | Enabled | 4–6 minutes |
| **3** | 标准 | 1 | 2 | Enabled | 6–10 minutes |
| **4** | 深度 | 2 | 2 | Enabled | 10–15 minutes |
| **5** | 全面 | 3 | 3 | Enabled | 15–25 minutes |

Sources: [app/services/simple_analysis_service.py:372-588](), [core/workflow/builder.py:200-212]()

---

## 6. Usage Tracking and Cost Management

### Token Usage and Cost Recording

LLM execution costs and token consumption are recorded via token tracking hooks attached to agent invocations, storing telemetry into MongoDB collections (`usage_records`) for auditing and dashboard rendering.

Sources: [app/services/usage_statistics_service.py](), [app/models/config.py]()

---
Sources: [app/services/analysis_service.py](), [app/routers/screening.py](), [app/services/enhanced_screening_service.py](), [app/services/database_screening_service.py](), [core/agents/analyst.py](), [core/workflow/builder.py]()

---

# Page: Configuration Examples

# Configuration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/agent_base_classes_example.yaml](config/agent_base_classes_example.yaml)
- [config/post_processors_example.yaml](config/post_processors_example.yaml)
- [config/workflow_with_post_processing_example.yaml](config/workflow_with_post_processing_example.yaml)
- [core/agents/post_processors/report_saver.py](core/agents/post_processors/report_saver.py)
- [tests/test_akshare_priority_clean.py](tests/test_akshare_priority_clean.py)
- [tests/test_config_loading.py](tests/test_config_loading.py)
- [tests/test_detailed_progress_display.py](tests/test_detailed_progress_display.py)
- [tests/test_prompt_optimization_effect.py](tests/test_prompt_optimization_effect.py)

</details>



This document provides practical configuration examples for different deployment scenarios, YAML-based agent/workflow setups, and cost- vs quality-oriented strategies in TradingAgents-CN. These examples demonstrate how to configure the platform to balance cost, performance, and functionality based on your specific needs.

For detailed information about the configuration system architecture, see [Configuration System](#7). For runtime configuration updates, see [Runtime Configuration Updates](#7.4). For LLM provider configuration details, see [LLM Provider Configuration](#7.2).

---

## Configuration Methods Overview

TradingAgents-CN supports three configuration methods with a clear priority hierarchy, managed via `ConfigManager` [app/core/config.py]() and `UnifiedConfigManager` [app/core/unified_config.py:34-146]().

```mermaid
graph TB
    EnvVars["Environment Variables<br/>.env / .env.docker<br/>Priority: High"]
    Database["MongoDB Configuration<br/>system_configs collection<br/>Priority: Medium"]
    CodeDefaults["Code Defaults<br/>default_config.py<br/>Priority: Low"]
    
    UnifiedConfig["UnifiedConfigManager<br/>app/core/unified_config.py"]
    
    EnvVars --> UnifiedConfig
    Database --> UnifiedConfig
    CodeDefaults --> UnifiedConfig
    
    UnifiedConfig --> Application["Application Runtime"]
    
    WebUI["Web UI Configuration<br/>ConfigManagement.vue"]
    WebUI --> Database
```

**Sources:** [app/core/unified_config.py:34-146](), [app/services/config_service.py:362-394](), [.env.example:1-555]()

| Method | Use Case | Persistence | Hot Reload |
|--------|----------|-------------|------------|
| Environment Variables | Infrastructure, secrets, initial setup | File system | Requires restart |
| Database (MongoDB) | Runtime settings, dynamic changes | MongoDB | Yes (via `/api/config/reload`) |
| Code Defaults | Fallback values | Codebase | Requires restart |

---

## Example 1: Cost-Optimized Configuration

**Goal:** Minimize API costs while maintaining acceptable analysis quality. Ideal for high-volume analysis or budget-constrained deployments.

### Configuration Strategy

```mermaid
graph LR
    subgraph "Quick Analysis Tasks"
        Q1["Market Analyst<br/>market_analyst"]
        Q2["News Analyst<br/>news_analyst"]
        Q3["Fundamentals Analyst<br/>fundamentals_analyst"]
        Q4["Social Media Analyst<br/>social_analyst"]
    end
    
    subgraph "Deep Analysis Tasks"
        D1["Bull/Bear Debate<br/>research_manager"]
        D2["Risk Assessment<br/>risk_manager"]
        D3["Final Decision<br/>trader"]
    end
    
    QuickModel["DeepSeek V3<br/>$0.014/1M tokens<br/>Fast & Economical"]
    DeepModel["Qwen-Plus<br/>$0.043/1M tokens<br/>Cost-effective reasoning"]
    
    Q1 --> QuickModel
    Q2 --> QuickModel
    Q3 --> QuickModel
    Q4 --> QuickModel
    
    D1 --> DeepModel
    D2 --> DeepModel
    D3 --> DeepModel
```

**Sources:** [app/services/config_service.py:396-514](), [frontend/src/views/Settings/ConfigManagement.vue:186-364]()

### Environment Variables (.env)

```bash
# Cost-Optimized LLM Configuration
DEEPSEEK_API_KEY=sk-your-deepseek-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_ENABLED=true

DASHSCOPE_API_KEY=sk-your-dashscope-key-here
DASHSCOPE_ENABLED=true

# Data Source: Free options prioritized
DEFAULT_CHINA_DATA_SOURCE=akshare
TUSHARE_ENABLED=false  # Skip paid Tushare

# Analysis Settings: Minimize depth
MARKET_ANALYST_LOOKBACK_DAYS=30  # Reduced from 60
```

**Sources:** [.env.example:58-83](), [app/core/config.py:186-231]()

### Cost Comparison Table

| Scenario | Models Used | Est. Cost/Analysis | Monthly (100 analyses) |
|----------|-------------|-------------------|------------------------|
| Cost-Optimized | DeepSeek V3 + Qwen-Plus | ¥0.15 | ¥15 |
| Balanced | Qwen-Max + GPT-4o-mini | ¥0.80 | ¥80 |
| Premium | GPT-4 + Claude-3.5-Sonnet | ¥3.50 | ¥350 |

**Sources:** [app/services/config_service.py:396-514]()

---

## Example 2: Quality-Focused Configuration

**Goal:** Maximize analysis quality and depth using premium models. Suitable for critical decisions or institutional use.

### Configuration Strategy

```mermaid
graph TB
    subgraph "Analyst Layer"
        A1["Market Analyst<br/>GPT-4 Turbo"]
        A2["News Analyst<br/>Claude-3.5-Sonnet"]
        A3["Fundamentals<br/>Gemini 1.5 Pro"]
        A4["Social Media<br/>GPT-4o"]
    end
    
    subgraph "Synthesis Layer"
        S1["Bull/Bear Debate<br/>ResearchManagerV2"]
        S2["Trading Plan<br/>TraderAgent"]
        S3["Risk Assessment<br/>RiskManager"]
    end
    
    subgraph "Decision Layer"
        F["Portfolio Manager<br/>UnifiedAnalysisEngine<br/>Final Decision"]
    end
    
    A1 --> S1
    A2 --> S1
    A3 --> S1
    A4 --> S1
    
    S1 --> S2
    S2 --> S3
    S3 --> F
```

**Sources:** [app/services/config_service.py:878-951](), [frontend/src/views/Settings/components/LLMConfigDialog.vue:1-500]()

### Environment Variables (.env)

```bash
# Premium LLM Providers
OPENAI_API_KEY=sk-your-openai-key-here
OPENAI_ENABLED=true

ANTHROPIC_API_KEY=sk-ant-your-anthropic-key-here
ANTHROPIC_ENABLED=true

GOOGLE_API_KEY=your-google-ai-key-here
GOOGLE_ENABLED=true

# Premium Data Sources
TUSHARE_TOKEN=your-premium-tushare-token
TUSHARE_ENABLED=true
TUSHARE_TIER=premium  # Premium subscription

FINNHUB_API_KEY=your-finnhub-premium-key
FINNHUB_ENABLED=true

# Analysis Settings: Maximum depth
MARKET_ANALYST_LOOKBACK_DAYS=365  # Full year of data
```

**Sources:** [.env.example:99-161](), [app/core/config.py:186-231]()

---

## Example 3: YAML Agent Base Class and Workflow Configurations

TradingAgents-CN supports declarative YAML configurations for agents (based on `AgentMetadata` and v2 classes in `core/agents/`) and end-to-end workflows (executed via `WorkflowEngine`).

### Agent Base Classes Configuration (`agent_base_classes_example.yaml`)

The following example demonstrates how individual agent base classes (`AnalystAgent`, `ResearcherAgent`, `ManagerAgent`, `TraderAgent`, and `PostProcessorAgent`) are configured with specific tools, output fields, and prompt templates.

```yaml
# Agent基类配置示例
market_analyst:
  base_class: AnalystAgent
  analyst_type: market
  output_field: market_report
  tools:
    - get_stock_price
    - get_technical_indicators
    - get_volume_data
  prompts:
    system: |
      你是一位专业的市场分析师，擅长技术分析。
    user_template: |
      请分析 {ticker} 在 {analysis_date} 的市场表现：
      {price_data}

bull_researcher:
  base_class: ResearcherAgent
  researcher_type: bull
  output_field: bull_report
  stance: bull
  required_reports:
    - market_report
    - news_report
    - fundamentals_report

research_manager:
  base_class: ManagerAgent
  manager_type: research
  output_field: investment_plan
  enable_debate: true
  debate_rounds: 2
  required_inputs:
    - bull_report
    - bear_report

trader:
  base_class: TraderAgent
  output_field: trading_plan

report_saver:
  base_class: PostProcessorAgent
  processor_type: save_report
  operations:
    - type: save_to_mongodb
      collection: analysis_reports
      fields:
        - analysis_id
        - ticker
        - analysis_date
        - investment_plan
        - trading_plan
    - type: save_to_file
      path: "data/reports/{ticker}_{date}.json"
      format: json
```

**Sources:** [config/agent_base_classes_example.yaml:1-324](), [core/agents/post_processors/report_saver.py:21-42]()

### Complete Workflow with Post-Processing (`workflow_with_post_processing_example.yaml`)

Workflows bind analysts, researchers, managers, traders, and post-processors together into a directed acyclic graph (DAG) executed by the workflow engine.

```mermaid
graph TB
    subgraph "Analysis Nodes"
        MA[market_analyst] --> BR[bull_researcher]
        NA[news_analyst] --> BR
        FA[fundamentals_analyst] --> BR
        MA --> BER[bear_researcher]
        NA --> BER
        FA --> BER
        BR --> RM[research_manager]
        BER --> RM
        RM --> TR[trader]
    end
    
    subgraph "Post-Processor Nodes"
        TR --> SR[save_report]
        TR --> SE[send_email]
        TR --> SN[send_notification]
    end
```

**Sources:** [config/workflow_with_post_processing_example.yaml:1-178](), [core/agents/post_processors/report_saver.py:1-100]()

---

## Example 4: Post-Processor Pipeline Configuration

Post-processor agents (`ReportSaverAgent`, email notifiers, system notifications) handle asynchronous or conditional tasks after the core trading decision has been reached [core/agents/post_processors/report_saver.py:21-72]().

```yaml
# 后处理Agent配置示例
report_saver:
  enabled: true
  agent_id: report_saver
  operations:
    - type: save_to_mongodb
      collection: analysis_reports
      fields:
        - analysis_id
        - ticker
        - analysis_date
        - investment_plan
        - trading_plan
    - type: save_to_file
      path: "data/reports/{ticker}_{date}.json"
      format: json
  conditions:
    - field: success
      operator: equals
      value: true

email_notifier:
  enabled: true
  agent_id: email_notifier
  operations:
    - type: send_email
      to: "{user.email}"
      subject: "{ticker} 分析完成 - {recommendation}"
      template: analysis_complete
      use_llm_summary: true
  conditions:
    - field: investment_plan.recommendation
      operator: in
      value: ["买入", "卖出"]
    - field: investment_plan.confidence_score
      operator: greater_than
      value: 0.7
```

**Sources:** [config/post_processors_example.yaml:1-128](), [core/agents/post_processors/report_saver.py:76-150]()

---

## Configuration Management via Web UI

### Step-by-Step Configuration Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as ConfigManagement.vue
    participant API as /api/config/*
    participant Service as ConfigService
    participant DB as MongoDB
    participant Bridge as config_bridge.py
    participant Runtime as Application Runtime
    
    User->>UI: Navigate to Settings
    UI->>API: GET /api/config/system
    API->>Service: get_system_config()
    Service->>DB: Query system_configs
    DB-->>Service: Return config
    Service-->>API: SystemConfig
    API-->>UI: Display config
    
    User->>UI: Update LLM config
    UI->>API: PUT /api/config/llm
    API->>Service: update_llm_config()
    Service->>DB: Update system_configs
    Service->>DB: Increment version
    DB-->>Service: Success
    Service-->>API: Success response
    
    User->>UI: Click "Reload Config"
    UI->>API: POST /api/config/reload
    API->>Bridge: reload_bridged_config()
    Bridge->>Service: get_system_config()
    Service->>DB: Query latest config
    DB-->>Service: Return config
    Bridge->>Runtime: Update environment variables
    Runtime-->>Bridge: Config applied
    Bridge-->>API: Success
    API-->>UI: Notify user
```

**Sources:** [frontend/src/views/Settings/ConfigManagement.vue:1-100](), [app/routers/config.py:36-78](), [app/services/config_service.py:362-574]()

---

## Configuration Validation and Testing

### API Endpoint for Configuration Testing

```bash
# Test LLM Provider Configuration
curl -X POST http://localhost:8000/api/config/llm/providers/{provider_id}/test \
  -H "Authorization: Bearer $TOKEN"

# Response
{
  "success": true,
  "message": "API test successful",
  "response_time": 1.234,
  "details": {
    "model": "gpt-4o",
    "response": "OK",
    "latency_ms": 1234
  }
}
```

**Sources:** [app/routers/config.py:561-578](), [app/services/config_service.py:878-951]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)

</details>



## Purpose and Scope

This page serves as the parent overview for advanced operational, performance, security, and scaling concerns within the `TradingAgents-CN` platform. It addresses high-throughput execution models, hardening against security threats, diagnosing runtime failures, and scaling the backend architecture for production loads. 

For granular implementation details, refer to the respective child pages:
- Performance tuning and caching: [Performance Optimization](#16.1)
- Authentication, API keys, and sandboxing: [Security and Permissions](#16.2)
- Diagnostics and common failure recovery: [Troubleshooting Guide](#16.3)
- Multi-worker scaling and database topology: [Scaling and High Availability](#16.4)

Sources: [app/main.py:1-68](), [app/core/config.py:23-95]()

---

## 16.1 Performance Optimization

System performance is governed by a multi-tier caching architecture, Redis-backed state management, and adaptive concurrency controls defined in `app/core/config.py`. To prevent LLM tool hangs and network bottlenecks, the platform implements strict timeout tiers and rate-limiting middleware.

For detailed strategies on caching layers, parallel execution workers, and tool timeout adjustments, see [Performance Optimization](#16.1).

```mermaid
graph TB
    subgraph "Performance Subsystems"
        ConfigSettings["Settings<br/>app/core/config.py"]
        RedisConn["Redis Client<br/>app/core/config.py"]
        AsyncWorker["Background Workers<br/>app/main.py"]
    end
    
    subgraph "Optimization Layers"
        RateLimit["Rate Limiter<br/>RATE_LIMIT_ENABLED"]
        CacheStore["Multi-Tier Cache<br/>CACHE_TTL"]
        TimeoutTiers["Tool Timeouts<br/>Execution Control"]
    end
    
    ConfigSettings --> RedisConn
    RedisConn --> CacheStore
    AsyncWorker --> RateLimit
    RateLimit --> TimeoutTiers
```
Sources: [app/core/config.py:100-131](), [app/main.py:30-67]()

---

## 16.2 Security and Permissions

Security hardening covers environment variable validation, API key isolation, CSRF mitigation, and session management. As configured in `app/core/config.py`, secrets such as `JWT_SECRET` and `CSRF_SECRET` enforce strict production checks, while middleware components audit operation trails and secure cross-origin requests.

For comprehensive documentation on API key inheritance, auth cookies, data sanitization, and sandboxed skill execution, see [Security and Permissions](#16.2).

```mermaid
graph LR
    subgraph "Security Controls"
        EnvValidation["Env Verification<br/>app/core/config.py"]
        AuditMiddleware["Audit Middleware<br/>app/middleware/operation_log_middleware.py"]
        SessionStore["Session & JWT<br/>app/main.py"]
    end
    
    subgraph "Execution Boundaries"
        KeyManager["API Key Isolation"]
        Sandbox["Sandboxed Skills"]
    end
    
    EnvValidation --> KeyManager
    SessionStore --> AuditMiddleware
    AuditMiddleware --> Sandbox
```
Sources: [.env.example:35-57](), [app/core/config.py:132-136](), [app/main.py:16-20]()

---

## 16.3 Troubleshooting Guide

Operational issues—such as infinite tool-call loops, market data synchronization gaps, API rate limits, and time-zone drift—are mitigated through structured logging and diagnostic scripts. The FastAPI backend initializes comprehensive logging via `app/core/logging_config.py` and records telemetry traces.

For step-by-step resolution of common failures, error codes, and debug utilities, see [Troubleshooting Guide](#16.3).

```mermaid
graph TB
    subgraph "Diagnostics Pipeline"
        LogSetup["Logging Configuration<br/>app/core/logging_config.py"]
        MainApp["App Entrypoint<br/>app/main.py"]
    end
    
    subgraph "Failure Domains"
        ToolLoops["Tool-Call Loops"]
        DataGaps["Market Data Sync Gaps"]
        RateLimits["Provider Rate Limits"]
    end
    
    MainApp --> LogSetup
    LogSetup --> ToolLoops
    LogSetup --> DataGaps
    LogSetup --> RateLimits
```
Sources: [app/main.py:21-32](), [app/core/config.py:107-111]()

---

## 16.4 Scaling and High Availability

Scaling `TradingAgents-CN` for high-availability environments involves partitioning background task queues, tuning MongoDB connection pools (`MONGO_MAX_CONNECTIONS`), and deploying independent worker nodes. The system separates HTTP routing from asynchronous processing tasks.

For deployment patterns, queue partitioning, database indexing strategies, and worker scaling instructions, see [Scaling and High Availability](#16.4).

```mermaid
graph TB
    subgraph "Cluster Topology"
        FastAPIApp["FastAPI Backend<br/>app/main.py"]
        MongoPool["MongoDB Connection Pool<br/>app/core/config.py"]
        RedisQueue["Redis Task Queue<br/>app/core/config.py"]
    end
    
    subgraph "Scaling Target"
        Workers["Analysis Workers<br/>app/worker/analysis_worker.py"]
        Partition["Queue Partitioning"]
    end
    
    FastAPIApp --> MongoPool
    FastAPIApp --> RedisQueue
    RedisQueue --> Workers
    Workers --> Partition
```
Sources: [app/main.py:33-67](), [app/core/config.py:45-51]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/knowledge/knowledge_data.py](core/knowledge/knowledge_data.py)
- [core/tools/config.py](core/tools/config.py)
- [core/tools/implementations/fundamentals/financial_tools.py](core/tools/implementations/fundamentals/financial_tools.py)
- [core/tools/implementations/legacy_bridge.py](core/tools/implementations/legacy_bridge.py)
- [core/tools/implementations/market/sector_market_tools.py](core/tools/implementations/market/sector_market_tools.py)
- [core/tools/implementations/market/technical_indicators.py](core/tools/implementations/market/technical_indicators.py)
- [core/tools/implementations/trade_review/market_snapshot.py](core/tools/implementations/trade_review/market_snapshot.py)
- [core/tools/sector_tools.py](core/tools/sector_tools.py)
- [tests/quick_redis_test.py](tests/quick_redis_test.py)
- [tests/test_complete_tool_workflow.py](tests/test_complete_tool_workflow.py)
- [tests/test_dashscope_adapter_fix.py](tests/test_dashscope_adapter_fix.py)
- [tests/test_dashscope_tool_call_fix.py](tests/test_dashscope_tool_call_fix.py)
- [tests/test_finnhub_fundamentals.py](tests/test_finnhub_fundamentals.py)
- [tests/test_full_analysis_debug.py](tests/test_full_analysis_debug.py)
- [tests/test_llm_tool_calling_comparison.py](tests/test_llm_tool_calling_comparison.py)
- [tests/test_redis_performance.py](tests/test_redis_performance.py)
- [tests/test_toolkit_tools.py](tests/test_toolkit_tools.py)
- [tradingagents/dataflows/cache/adaptive.py](tradingagents/dataflows/cache/adaptive.py)
- [tradingagents/dataflows/cache/db_cache.py](tradingagents/dataflows/cache/db_cache.py)
- [tradingagents/dataflows/cache/file_cache.py](tradingagents/dataflows/cache/file_cache.py)
- [tradingagents/dataflows/cache/integrated.py](tradingagents/dataflows/cache/integrated.py)
- [tradingagents/dataflows/providers/us/yfinance.py](tradingagents/dataflows/providers/us/yfinance.py)

</details>



This leaf page covers performance optimization strategies, multi-layer caching architectures, Redis benchmarking tools, tool timeout tiers, and rate limiting mechanisms implemented across TradingAgents-CN to ensure low-latency data access and robust agent execution under high concurrency. For general system configuration, see [Configuration Guide](#2.2). For cache integration patterns in data flows, see [DataSourceManager](#6.1).

## 1. Multi-Layer Caching Architecture

TradingAgents-CN implements a sophisticated multi-layer caching system combining in-memory structures, local file caches [tradingagents/dataflows/cache/file_cache.py:21-95](), distributed Redis memory caching [tradingagents/dataflows/cache/db_cache.py:41-94](), and persistent MongoDB document storage [tradingagents/dataflows/cache/db_cache.py:150-188] via `IntegratedCacheManager` [tradingagents/dataflows/cache/integrated.py:31-72] and `DatabaseCacheManager` [tradingagents/dataflows/cache/db_cache.py:41-94]().

### Integrated Cache Management and Data Flow

The following diagram bridges the natural language cache flow concept to the underlying Python classes and modules responsible for routing cache queries across memory, file, Redis, and MongoDB backends.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Req["UserCacheRequest"]
        Hit["CacheHitCheck"]
        Miss["CacheMissFallback"]
    end

    subgraph "CodeEntitySpace"
        ICM["IntegratedCacheManager\ntradingagents/dataflows/cache/integrated.py"]
        ACS["AdaptiveCacheSystem\ntradingagents/dataflows/cache/adaptive.py"]
        DCM["DatabaseCacheManager\ntradingagents/dataflows/cache/db_cache.py"]
        SFC["StockDataCache\ntradingagents/dataflows/cache/file_cache.py"]
        RedisClient["redis.Redis\nRedis Server"]
        MongoClient["pymongo.MongoClient\nMongoDB Collections"]
    end

    Req --> ICM
    ICM --> ACS
    ACS --> DCM
    DCM --> RedisClient
    DCM --> MongoClient
    ICM --> SFC
    
    RedisClient -.->|"Fast Path Hit"| Hit
    MongoClient -.->|"Persistent Hit"| Hit
    SFC -.->|"File Cache Hit"| Hit
    RedisClient -.->|"Miss"| Miss
    MongoClient -.->|"Miss"| Miss
    SFC -.->|"Miss"| Miss
```

Sources: [tradingagents/dataflows/cache/integrated.py:31-107](), [tradingagents/dataflows/cache/db_cache.py:41-149](), [tradingagents/dataflows/cache/file_cache.py:21-53]()

### Cache Layer Characteristics and TTLs

Different market data types require distinct Time-to-Live (TTL) configurations to balance freshness against API throttling limits:

| Cache Layer | Response Time | Backend Technology | Primary Use Case | TTL / Expiration Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **L1 Memory** | `< 1ms` | Python Dict / LRU | Active agent session states | Session lifespan |
| **L2 File Cache** | `10 - 100ms` | JSON / Pickle files [tradingagents/dataflows/cache/file_cache.py:8-10]() | Cross-session offline fallback | Market-specific (US stock: 2h, China stock: 1h) [tradingagents/dataflows/cache/file_cache.py:55-86]() |
| **L3 Redis Cache** | `1 - 10ms` | Redis In-Memory DB [tradingagents/dataflows/cache/db_cache.py:128-149]() | Distributed rate limiting & short-term keys | Configurable via `DatabaseCacheManager` |
| **L4 MongoDB Cache** | `100 - 1000ms` | MongoDB [tradingagents/dataflows/cache/db_cache.py:95-127]() | Persistent historical stock data, financial metrics, and sector caches | Long-term (e.g., sector lists: 30 days) [core/tools/sector_tools.py:17-21]() |

Sources: [tradingagents/dataflows/cache/file_cache.py:55-86](), [tradingagents/dataflows/cache/db_cache.py:95-149](), [core/tools/sector_tools.py:17-21]()

Sources: [tradingagents/dataflows/cache/integrated.py:31-107](), [tradingagents/dataflows/cache/file_cache.py:21-86](), [tradingagents/dataflows/cache/db_cache.py:41-188](), [core/tools/sector_tools.py:17-78]()

---

## 2. Redis Performance and Benchmarking

TradingAgents-CN includes benchmarking utilities via `RedisPerformanceTester` [tests/test_redis_performance.py:13-153]() to monitor connection latency, throughput, and concurrent connection scaling under load.

### Redis Connection & Testing Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TestReq["RunPerformanceBenchmark"]
        MetricsOut["AnalyzeLatencyAndThroughput"]
    end

    subgraph "CodeEntitySpace"
        RPT["RedisPerformanceTester\ntests/test_redis_performance.py"]
        PingTest["RedisPerformanceTester.test_connection_latency()\ntests/test_redis_performance.py:47-91"]
        ThroughputTest["RedisPerformanceTester.test_throughput()\ntests/test_redis_performance.py:93-151"]
        ConcurrentTest["RedisPerformanceTester.test_concurrent_connections()\ntests/test_redis_performance.py:154-185"]
        Client["redis.Redis\nConnection Pool"]
    end

    TestReq --> RPT
    RPT --> PingTest
    RPT --> ThroughputTest
    RPT --> ConcurrentTest
    PingTest --> Client
    ThroughputTest --> Client
    ConcurrentTest --> Client
    Client --> MetricsOut
```

Sources: [tests/test_redis_performance.py:13-185]()

### Connection Pool Configuration and Optimization

To prevent connection starvation during high-concurrency multi-agent analyses, Redis clients are instantiated with strict timeouts and pooling parameters:
- **Socket Timeout**: Configured to `5` seconds to fail fast on network partitions [tradingagents/dataflows/cache/db_cache.py:137-138]().
- **Connection Timeout**: `socket_connect_timeout=5` [tradingagents/dataflows/cache/db_cache.py:138]().
- **Decoding**: `decode_responses=True` ensures string-based retrieval without manual byte conversions [tradingagents/dataflows/cache/db_cache.py:139]().

Sources: [tests/test_redis_performance.py:24-45](), [tradingagents/dataflows/cache/db_cache.py:128-149]()

---

## 3. Tool Timeout Tiers and Execution Control

To prevent slow external APIs or deep agent sub-graphs from blocking the main analysis pipeline, tools are categorized into three distinct execution timeout tiers defined in `core/tools/config.py` [core/tools/config.py:27-38]().

### Timeout Tier Classifications

```mermaid
graph LR
    subgraph "Tool Timeout Tiers"
        Light["LIGHT (15s)\nDatabase queries, list operations\ncore/tools/config.py:29"]
        Medium["MEDIUM (45s)\nExternal API calls\ncore/tools/config.py:30"]
        Heavy["HEAVY (180s)\nSub-agents / Workflow engines\ncore/tools/config.py:31"]
    end

    ToolMeta["ToolMetadata\ncore/tools/config.py:51-97"] --> Light
    ToolMeta --> Medium
    ToolMeta --> Heavy
```

Sources: [core/tools/config.py:27-38]()

### Async Execution and Synchronization in Tools

Many underlying data providers and tools operate asynchronously, but synchronous agent runners invoke them via helper wrappers like `_run_async` [core/tools/implementations/fundamentals/financial_tools.py:103-118]():
- If an active event loop exists in the current thread, execution is offloaded to a `ThreadPoolExecutor` with a strict timeout [core/tools/implementations/fundamentals/financial_tools.py:110-116]().
- If no event loop is running, `asyncio.run()` is invoked directly [core/tools/implementations/fundamentals/financial_tools.py:117-118]().

Sources: [core/tools/config.py:27-38](), [core/tools/implementations/fundamentals/financial_tools.py:103-118]()

---

## 4. Rate Limiting and Data Provider Performance

Data fetching from Chinese market providers (Tushare, AKShare, BaoStock) requires strict rate limiting to comply with API quotas and prevent IP blocking.

### Rate Limiting and Fallback Logic

- **Optimized Data Providers**: Implement internal timers (`min_api_interval`) to space out consecutive HTTP requests.
- **Multi-Tier Fallback Chain**: When live API calls fail or exceed timeout thresholds, the data layer attempts to retrieve records from the local MongoDB financial cache (`_get_financial_data_from_cache_or_api`) [core/tools/implementations/fundamentals/financial_tools.py:121-149] or falls back to legacy file caches.
- **Sector Caching**: Heavy sector classification and component queries (`_get_ths_index_list_cached`, `_get_ths_member_cached`) are cached in MongoDB with a 30-day TTL (`SECTOR_CACHE_TTL_DAYS = 30`) to minimize external Tushare load [core/tools/sector_tools.py:17-109]().

Sources: [core/tools/sector_tools.py:17-126](), [core/tools/implementations/fundamentals/financial_tools.py:121-149]()

---

## 5. System Monitoring and Maintenance

Performance tuning is maintained via automated maintenance and diagnostic scripts available in the repository.

### Maintenance Commands

| Operation | Command Script | Description |
| :--- | :--- | :--- |
| **Cache Cleanup** | `python scripts/maintenance/cleanup_cache.py` | Purges expired file and database cache entries based on TTL rules. |
| **System Status Check** | `python scripts/validation/check_system_status.py` | Validates MongoDB, Redis, and LLM provider response times. |
| **Redis Benchmarking** | `python tests/test_redis_performance.py --test all` | Executes latency, throughput, and concurrency tests against Redis [tests/test_redis_performance.py:266-296](). |

Sources: [tests/test_redis_performance.py:266-296]()

---

# Page: Security and Permissions

# Security and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/permissions.py](app/core/permissions.py)
- [app/services/license_service.py](app/services/license_service.py)
- [core/licensing/__init__.py](core/licensing/__init__.py)
- [core/licensing/community_stub.py](core/licensing/community_stub.py)
- [core/mcp/__init__.py](core/mcp/__init__.py)
- [core/mcp/__main__.py](core/mcp/__main__.py)
- [core/mcp/server.py](core/mcp/server.py)
- [core/skill_runtime/project_access.py](core/skill_runtime/project_access.py)
- [core/skills/__init__.py](core/skills/__init__.py)
- [core/skills/executor.py](core/skills/executor.py)
- [core/skills/models.py](core/skills/models.py)
- [core/tools/external/recon_tools.py](core/tools/external/recon_tools.py)
- [core/tools/external/sandbox_runner.py](core/tools/external/sandbox_runner.py)
- [core/tools/implementations/assistant_ops/analysis_trigger.py](core/tools/implementations/assistant_ops/analysis_trigger.py)
- [core/tools/implementations/assistant_ops/position_analysis.py](core/tools/implementations/assistant_ops/position_analysis.py)
- [core/tools/mcp/__init__.py](core/tools/mcp/__init__.py)
- [core/tools/mcp/client_manager.py](core/tools/mcp/client_manager.py)
- [frontend/src/stores/license.ts](frontend/src/stores/license.ts)
- [tests/unit/core/licensing/test_community_stub.py](tests/unit/core/licensing/test_community_stub.py)

</details>



This page documents the security architecture, API key management, permissions control, environment variable hardening, sandboxed skill execution, and project data sanitization mechanisms implemented in TradingAgents-CN.

---

## 1. Licensing and Permissions Architecture

The system implements a role-based and tier-based feature gating model. In the open-source community edition, authorization and permissions are managed via community stubs that enforce free-tier limits without relying on an external authorization server.

* **Community Stubs**: `core/licensing/community_stub.py` provides the FastAPI dependencies and authorization logic for the open-source distribution [core/licensing/community_stub.py:1-40]().
* **License Model**: `LicenseInfo` defines user plan status, valid feature lists, device registration, and trial expiration parameters [core/licensing/community_stub.py:69-87]().
* **FastAPI Dependencies**: Endpoints can enforce permissions using `require_pro` or `require_feature(feature_name)`, which passthrough or validate based on active tier status [core/licensing/community_stub.py:173-199]().
* **Frontend Store**: `frontend/src/stores/license.ts` maintains parity with the Pro interface while defaulting state to the `free` tier and checking against `FREE_ACCESS_FEATURES` [frontend/src/stores/license.ts:1-67]().

```mermaid
graph TB
    subgraph "FastAPI Routing Layer"
        REQ[Incoming Request]
        DEP_USER[get_current_user]
        DEP_LIC[get_license_info]
        REQ --> DEP_USER
        DEP_USER --> DEP_LIC
    end

    subgraph "Permission Gating core/licensing/community_stub.py"
        REQ_PRO[require_pro]
        REQ_FEAT[require_feature]
        COMM_SERV[CommunityLicenseService]
        DEP_LIC --> COMM_SERV
        COMM_SERV --> REQ_PRO
        COMM_SERV --> REQ_FEAT
    end

    subgraph "Frontend Pinia Store frontend/src/stores/license.ts"
        STORE[useLicenseStore]
        HAS_FEAT[hasFeature]
        STORE --> HAS_FEAT
    end

    style COMM_SERV fill:#ffe6e6
    style STORE fill:#e6ffe6
```

Sources: [core/licensing/community_stub.py:1-199](), [frontend/src/stores/license.ts:1-138]()

---

## 2. API Key Management and Environment Security

The system secures API keys and credentials for multiple LLM providers, financial data feeds, and persistence layers using local environment variables loaded at runtime.

* **Environment Separation**: Configuration values are loaded via `.env` files, which are explicitly ignored in `.gitignore` to prevent secret leakage [app/main.py]() [.gitignore:10-13]().
* **Required vs. Optional Keys**: Critical keys include `DASHSCOPE_API_KEY` and database credentials, while optional integrations include OpenAI, Anthropic, FinnHub, and Alpha Vantage [.env.example:7-98]().
* **Runtime Validation**: Application startup routines check for required environment variables and gracefully report missing credentials rather than exposing stack traces.

Sources: [.env.example:1-115](), [.gitignore:10-13]()

---

## 3. Sandboxed Code and Skill Execution

Generated Python code and agentic skill scripts are executed within isolated sub-processes using `SandboxRunner` to prevent arbitrary code execution vulnerabilities and protect host resources [core/tools/external/sandbox_runner.py:1-37]().

* **Subprocess Isolation**: `SandboxRunner.run` spawns a managed Python executable with configurable timeouts (default 30 seconds) and captures `stdout`, `stderr`, and execution status [core/tools/external/sandbox_runner.py:59-93]().
* **Decorator & Import Stripping**: Unsafe or redundant decorators (`@tool`, `@register_tool`) and internal project imports are programmatically stripped from dynamically generated code before execution [core/tools/external/sandbox_runner.py:136-155]().
* **Skill Executor Integration**: `SkillExecutor._execute_python_code` utilizes temporary files and JSON-serialized input/output arguments to pass payloads safely between the agent context and the sandboxed subprocess [core/skills/executor.py:155-192]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_REQ[UserSkillRequest]
    end

    subgraph "Code Entity Space core/tools/external/sandbox_runner.py"
        RUNNER[SandboxRunner.run]
        STRIP[SandboxRunner._strip_decorators_and_imports]
        SCRIPT[SandboxRunner._build_runner_script]
        SUBPROC[SandboxRunner._execute_in_subprocess]
    end

    subgraph "Execution Output"
        RES[SandboxResult]
    end

    NL_REQ --> RUNNER
    RUNNER --> STRIP
    STRIP --> SCRIPT
    SCRIPT --> SUBPROC
    SUBPROC --> RES

    style RUNNER fill:#ffe6e6
    style SUBPROC fill:#e6ffe6
```

Sources: [core/tools/external/sandbox_runner.py:32-93](), [core/skills/executor.py:155-192]()

---

## 4. Project Data Access and Sanitization

To ensure that tools and skill runtimes query storage securely without exposing internal database structures or overflowing context windows, database interactions are strictly bounded and sanitized [core/skill_runtime/project_access.py:1-523]().

* **Collection Whitelisting**: `query_stock_collection` and `aggregate_stock_collection` validate collection names against `SUPPORTED_COLLECTIONS` to prevent unauthorized database introspection [core/skill_runtime/project_access.py:161-211]().
* **Object ID Removal**: `_strip_object_id` strips internal MongoDB `_id` fields from return payloads [core/skill_runtime/project_access.py:54-57]().
* **Output Truncation & Preview Limits**: Scalar text properties are truncated at `_SCALAR_PREVIEW_LIMIT` (160 characters), and document limits are hard-capped between 1 and 500 records to protect LLM context windows against denial-of-service via massive payloads [core/skill_runtime/project_access.py:23-114]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        TOOL_CALL[ToolFunctionCall]
    end

    subgraph "Code Entity Space core/skill_runtime/project_access.py"
        QUERY[query_stock_collection]
        CHECK[SUPPORTED_COLLECTIONS Validation]
        STRIP[_strip_object_id]
        TRUNC[_truncate_text]
        LIMIT[Limit Check 1 to 500]
    end

    subgraph "Sanitized Output"
        SAFE_DOCS[SanitizedDocumentList]
    end

    TOOL_CALL --> QUERY
    QUERY --> CHECK
    CHECK --> LIMIT
    LIMIT --> STRIP
    STRIP --> TRUNC
    TRUNC --> SAFE_DOCS

    style QUERY fill:#ffe6e6
    style TRUNC fill:#e6ffe6
```

Sources: [core/skill_runtime/project_access.py:47-194](), [core/tools/external/recon_tools.py:26-84]()

---

## 5. Model Context Protocol (MCP) Security and Authentication

The system includes an integrated Model Context Protocol (MCP) server (`core/mcp/server.py`) and client manager (`core/tools/mcp/client_manager.py`) to expose multi-agent analysis safely to external MCP clients [core/mcp/server.py:1-51]() [core/tools/mcp/client_manager.py:1-49]().

* **Authentication Configuration**: `FastMCP` instances accept `AuthSettings` and `token_verifier` (`mcp_auth`), which can be toggled via the `MCP_AUTH_ENABLED` environment variable [core/mcp/server.py:28-51]().
* **Transport Protocols**: `MCPClientManager` supports secure connection sessions across `sse`, `streamable_http`, and `stdio` transports [core/tools/mcp/client_manager.py:63-105]().
* **Context Propagation**: Tools invoked through MCP bind user context securely via `set_current_user_id` and `Context` parameters [core/mcp/server.py:102-105]().

Sources: [core/mcp/server.py:20-51](), [core/tools/mcp/client_manager.py:63-105]()

---

## 6. Threat Model and Mitigation

| Threat Vector | Affected Component | Mitigation Control | Reference |
|---------------|-------------------|--------------------|-----------|
| Hardcoded Credentials | Source Code / Git | Environment variables only, `.gitignore` rules | [.gitignore:10-13]() |
| Arbitrary Code Injection | Skill Execution | Subprocess isolation, 30s timeout, decorator stripping | [core/tools/external/sandbox_runner.py:32-155]() |
| Unbounded Data Scraping | MongoDB / Tool Queries | Collection whitelist (`SUPPORTED_COLLECTIONS`), row caps (500 max) | [core/skill_runtime/project_access.py:161-194]() |
| Unauthorized MCP Access | MCP Server / API | Optional `AuthSettings` and token verifier middleware | [core/mcp/server.py:28-51]() |

Sources: [.gitignore:10-13](), [core/tools/external/sandbox_runner.py:32-155](), [core/skill_runtime/project_access.py:161-194](), [core/mcp/server.py:28-51]()

---

# Page: Troubleshooting Guide

# Troubleshooting Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/0.1.14/test_tool_selection_logic.py](tests/0.1.14/test_tool_selection_logic.py)
- [tests/0.1.14/test_us_stock_independence.py](tests/0.1.14/test_us_stock_independence.py)
- [tests/debug_baostock_fields.py](tests/debug_baostock_fields.py)
- [tests/debug_baostock_stock_list.py](tests/debug_baostock_stock_list.py)
- [tests/debug_test_execution.py](tests/debug_test_execution.py)
- [tests/debug_tool_binding_issue.py](tests/debug_tool_binding_issue.py)
- [tests/test_baostock_fixed.py](tests/test_baostock_fixed.py)
- [tests/test_baostock_quick.py](tests/test_baostock_quick.py)
- [tests/test_baostock_stock_filter.py](tests/test_baostock_stock_filter.py)
- [tests/test_baostock_valuation.py](tests/test_baostock_valuation.py)
- [tests/test_chinese_output.py](tests/test_chinese_output.py)
- [tests/test_dashscope_quick_fix.py](tests/test_dashscope_quick_fix.py)
- [tests/test_data_config_cli.py](tests/test_data_config_cli.py)
- [tests/test_dataframe_fix.py](tests/test_dataframe_fix.py)
- [tests/test_fix.py](tests/test_fix.py)
- [tests/test_hk_priority.py](tests/test_hk_priority.py)
- [tests/test_level3_deadlock_debug.py](tests/test_level3_deadlock_debug.py)
- [tests/test_level3_fix.py](tests/test_level3_fix.py)
- [tests/test_signal_processing_logging.py](tests/test_signal_processing_logging.py)
- [tests/test_signal_processor_debug.py](tests/test_signal_processor_debug.py)
- [tests/test_symbol_field_fix.py](tests/test_symbol_field_fix.py)
- [tests/test_tool_call_issue.py](tests/test_tool_call_issue.py)
- [tests/test_tool_interception.py](tests/test_tool_interception.py)
- [tests/test_us_stock_analysis.py](tests/test_us_stock_analysis.py)
- [tests/test_web_config_page.py](tests/test_web_config_page.py)

</details>



## Purpose and Scope

This page provides technical troubleshooting procedures, diagnostic workflows, and code-level resolution patterns for `TradingAgents-CN`. It addresses complex runtime failures including tool call recursion loops, multi-source data gaps, provider rate limits, timezone synchronization anomalies, and Pandas Arrow conversion errors. 

---

## Diagnostic Framework and System Health Scripts

The platform provides integrated diagnostic utilities and system validation scripts to isolate infrastructure, configuration, and runtime faults.

```mermaid
flowchart TD
    Start[""User Reports System Failure""] --> CheckScript[""scripts/validation/check_system_status.py""]
    CheckScript --> EnvCheck[""Environment & .env Validation""]
    CheckScript --> DBCheck[""Database & Redis Ping""]
    CheckScript --> CacheCheck[""IntegratedCache Storage Test""]
    
    EnvCheck -->|Failure| FixEnv[""Update .env / ConfigManager""]
    DBCheck -->|Failure| FixDB[""Check MongoDB / Redis daemons""]
    CacheCheck -->|Failure| FixCache[""Run cleanup_cache.py""]
    
    FixEnv --> Verify[""Re-run Diagnostic""]
    FixDB --> Verify
    CacheCheck --> Verify
    Verify --> End[""System Operational""]
```
Sources: [scripts/validation/check_system_status.py:19-241](), [scripts/maintenance/cleanup_cache.py:53-177]()

---

## Common Failure Modes and Code Resolutions

### Tool Call Loops and Interception

#### Symptoms
- Agents repeatedly invoke the same data retrieval tool without advancing state.
- Stack overflow or recursion limit errors within LangChain execution graphs (`LangGraph`).

#### Code Entity Mapping
```mermaid
flowchart TD
    NL1[""Natural Language: Tool Call Loop / Recursion""] --> CE1[""tradingagents.agents.analysts.fundamentals_analyst:create_fundamentals_analyst""]
    NL2[""Market Specific Tool Routing""] --> CE2[""tradingagents.agents.utils.agent_utils:Toolkit""]
    NL3[""Stock Type & Market Resolution""] --> CE3[""tradingagents.utils.stock_utils:StockUtils.get_market_info""]
    
    CE1 --> CE2
    CE2 --> CE3
    CE3 -->|""Intercept & Force Correct Tool""| CE2
```
Sources: [tests/test_tool_interception.py:10-104](), [tradingagents/agents/utils/agent_utils.py]()

#### Resolution
Tool call loops occur when LLMs fail to map ticker symbols to market-specific APIs. The toolkit implements an interception layer in [tests/test_tool_interception.py:110-164]() that detects market type (e.g., HK vs A-share vs US) via `StockUtils.get_market_info` and forces appropriate tool binding without caching stale LLM states.

---

### Data Gaps, Source Failures, and Priority Routing

#### Symptoms
- Missing stock lists or `None` returns from `BaoStock` or `AKShare`.
- `daily_basic` returning empty DataFrames or missing PE/PB metrics.

#### Code Entity Mapping
```mermaid
flowchart TD
    NL4[""Data Gap / Missing Stock Records""] --> CE4[""app.services.data_source_adapters:BaoStockAdapter""]
    NL5[""Multi-Source Fallback Manager""] --> CE5[""app.services.data_source_adapters:DataSourceManager""]
    NL6[""Unified HK/A-Share Interface""] --> CE6[""tradingagents.dataflows.interface:get_hk_stock_info_unified""]
    
    CE4 -->|""query_all_stock / query_history_k_data_plus""| CE5
    CE5 --> CE6
```
Sources: [tests/test_baostock_fixed.py:18-145](), [tests/test_hk_priority.py:14-110]()

#### Resolution
- **BaoStock Date Parameters:** When querying stock lists via `baostock`, ensure the `day` parameter is explicitly provided [tests/test_baostock_fixed.py:45]().
- **Priority Routing:** `DataSourceManager` prioritizes AKShare for HK/A-share data with Yahoo Finance and BaoStock as fallback adapters [tests/test_hk_priority.py:162-200]().

---

### Provider Rate Limits and API Authentication

#### Symptoms
- HTTP 429 Too Many Requests from DashScope, Finnhub, or Tushare.
- `DASHSCOPE_API_KEY not found` or token expiration errors.

#### Resolution
1. Verify API key availability using `ConfigManager.get_env_config_status()` [tradingagents/config/config_manager.py:392-408]().
2. Implement exponential backoff in provider adapters under `core/llm/providers` and `tradingagents/llm_adapters`.

---

### Timezone, Progress Tracking, and DataFrame Arrow Conversion

#### Symptoms
- Streamlit or Vue frontend crash with `ArrowInvalid: Expected string, got int` when rendering mixed-type DataFrames.
- Redis progress tracker reporting stale task states.

#### Code Entity Mapping
```mermaid
flowchart TD
    NL7[""DataFrame Arrow Conversion Error""] --> CE7[""web.components.analysis_results:safe_dataframe""]
    NL8[""Progress Tracking State""] --> CE8[""app.services.progress.tracker:ProgressTracker""]
    
    CE7 -->|""Cast mixed columns to string/object""| CE8
```
Sources: [tests/test_dataframe_fix.py:15-57](), [app/services/progress/tracker.py]()

#### Resolution
Use `safe_dataframe()` in [tests/test_dataframe_fix.py:18]() to normalize mixed integer/string/datetime columns into `object` (string) types before serializing via PyArrow [tests/test_dataframe_fix.py:139-165]().

---

## Debug Scripts and Diagnostic Execution

The repository includes a comprehensive test and diagnostic suite to pinpoint failures prior to running full production tasks.

| Diagnostic Script | Target Subsystem | Execution Command |
|-------------------|------------------|-------------------|
| `tests/debug_test_execution.py` | Environment & LLM Binding | `python tests/debug_test_execution.py` |
| `scripts/validation/check_system_status.py` | Full Stack Health | `python scripts/validation/check_system_status.py` |
| `tests/test_tool_interception.py` | Tool Call Loops | `python tests/test_tool_interception.py` |
| `tests/test_baostock_fixed.py` | BaoStock Data Flows | `python tests/test_baostock_fixed.py` |
| `tests/test_dataframe_fix.py` | Arrow & Frontend Data | `python tests/test_dataframe_fix.py` |

Sources: [tests/debug_test_execution.py:11-216](), [scripts/validation/check_system_status.py:19-256](), [tests/test_tool_interception.py:10-104]()

---

## Recovery and Maintenance Procedures

1. **Complete System Reset:**
   ```bash
   python -m cli.main data-config --reset
   redis-cli FLUSHALL
   python scripts/maintenance/cleanup_cache.py --days 7
   ```
2. **Database Health Verification:**
   ```python
   from tradingagents.config.database_manager import get_database_manager
   print(get_database_manager().get_status_report())
   ```
Sources: [scripts/maintenance/cleanup_cache.py:53-177](), [tradingagents/config/database_manager.py]()

---

# Page: Scaling and High Availability

# Scaling and High Availability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/redis_client.py](app/core/redis_client.py)
- [app/routers/unified_tasks.py](app/routers/unified_tasks.py)
- [app/routers/workflow_api.py](app/routers/workflow_api.py)
- [app/services/queue/__init__.py](app/services/queue/__init__.py)
- [app/services/queue/helpers.py](app/services/queue/helpers.py)
- [app/services/queue/keys.py](app/services/queue/keys.py)
- [app/services/queue_service.py](app/services/queue_service.py)
- [app/worker/analysis_worker.py](app/worker/analysis_worker.py)
- [cli/akshare_init.py](cli/akshare_init.py)
- [cli/tushare_init.py](cli/tushare_init.py)
- [frontend/src/api/unifiedTasks.ts](frontend/src/api/unifiedTasks.ts)
- [tests/skills/test_create_cashflow_skill.py](tests/skills/test_create_cashflow_skill.py)
- [tests/test_akshare_code_format.py](tests/test_akshare_code_format.py)
- [tests/test_code_normalization.py](tests/test_code_normalization.py)
- [tests/test_model_config.py](tests/test_model_config.py)
- [tests/test_quotes_ingestion.py](tests/test_quotes_ingestion.py)

</details>



This page covers the architectural patterns, configuration options, and deployment strategies for scaling TradingAgents-CN horizontally and ensuring high availability in production environments. 

**Scope**: This document focuses on infrastructure-level scaling (multiple backend instances, load balancing, database replication) and system resilience (health checks, automatic recovery, data persistence). For performance optimization within a single instance (caching, rate limiting), see [Performance Optimization](#16.1). For database setup details, see [Database Setup and Migrations](#12.3).

---

## System Architecture for Scaling

The TradingAgents-CN system is designed with a microservices-inspired architecture that separates stateless computation (FastAPI backend) from stateful storage (MongoDB, Redis), enabling horizontal scaling of the API layer while maintaining data consistency.

```mermaid
graph TB
    subgraph "Load Balancer Layer"
        LB["Nginx Load Balancer<br/>PORT: 80<br/>[NGINX_PORT]"]
    end
    
    subgraph "Application Layer (Stateless)"
        BE1["Backend Instance 1<br/>FastAPI<br/>HOST: 0.0.0.0<br/>PORT: 8000"]
        BE2["Backend Instance 2<br/>FastAPI<br/>HOST: 0.0.0.0<br/>PORT: 8001"]
        BE3["Backend Instance N<br/>FastAPI<br/>HOST: 0.0.0.0<br/>PORT: 800N"]
    end
    
    subgraph "Frontend Layer"
        FE["Vue 3 Frontend<br/>Nginx Static Server<br/>PORT: 3000"]
    end
    
    subgraph "State Management Layer"
        Redis["Redis<br/>Session/Progress Cache<br/>MAX_CONNECTIONS: 20-50<br/>TTL: 24h"]
        MongoDB["MongoDB<br/>Persistent Storage<br/>MAX_CONNECTIONS: 100<br/>MIN_CONNECTIONS: 10"]
    end
    
    subgraph "Background Workers"
        Scheduler["AsyncIOScheduler<br/>CRON Jobs"]
        AnalysisWorker["AnalysisWorker<br/>app/worker/analysis_worker.py"]
        SyncWorker["Multi-source Sync Services<br/>Tushare/AKShare/BaoStock"]
    end
    
    LB --> FE
    LB --> BE1
    LB --> BE2
    LB --> BE3
    
    BE1 --> Redis
    BE2 --> Redis
    BE3 --> Redis
    
    BE1 --> MongoDB
    BE2 --> MongoDB
    BE3 --> MongoDB
    
    Scheduler --> MongoDB
    AnalysisWorker --> MongoDB
    SyncWorker --> MongoDB
    
    BE1 -.-> Scheduler
    BE2 -.-> Scheduler
    BE3 -.-> Scheduler
```

**Key Design Principles**:
- **Stateless Backend**: All session state stored in Redis, enabling any backend instance to handle any request
- **Shared Storage**: MongoDB and Redis are shared across all backend instances
- **Independent Workers**: Background tasks such as `AnalysisWorker` can run on dedicated instances or share backend instances [app/worker/analysis_worker.py:1-30]()
- **Health-Based Routing**: Load balancer removes unhealthy instances automatically

Sources: [app/worker/analysis_worker.py:1-30](), [app/core/config.py:22-286](), [app/main.py:215-601]()

---

## Horizontal Scaling Configuration

### Backend Instance Scaling

The FastAPI backend is designed to be stateless, allowing multiple instances to run in parallel. Each instance connects to shared MongoDB and Redis services.

**Connection Pooling Configuration**:

| Parameter | Default | Recommended (Production) | Purpose |
|-----------|---------|-------------------------|---------|
| `MONGO_MAX_CONNECTIONS` | 100 | 100-200 per instance | Maximum MongoDB connections per backend |
| `MONGO_MIN_CONNECTIONS` | 10 | 20-50 per instance | Minimum MongoDB connections to keep alive |
| `REDIS_MAX_CONNECTIONS` | 20 | 50-100 per instance | Maximum Redis connections per backend |
| `GLOBAL_CONCURRENT_LIMIT` | 50 | 100-500 | Maximum concurrent analysis tasks across all instances |
| `DEFAULT_USER_CONCURRENT_LIMIT` | 3 | 5-10 | Maximum concurrent tasks per user |

**Docker Compose Multi-Instance Setup**:

```mermaid
graph LR
    subgraph "docker-compose.yml Configuration"
        Backend1["backend-1<br/>service<br/>replicas: 1<br/>ports: 8001:8000"]
        Backend2["backend-2<br/>service<br/>replicas: 1<br/>ports: 8002:8000"]
        Backend3["backend-3<br/>service<br/>replicas: 1<br/>ports: 8003:8000"]
    end
    
    subgraph "Shared Services"
        MongoService["mongodb service<br/>container_name:<br/>tradingagents-mongodb<br/>ports: 27017:27017"]
        RedisService["redis service<br/>container_name:<br/>tradingagents-redis<br/>ports: 6379:6379"]
    end
    
    Backend1 --> MongoService
    Backend2 --> MongoService
    Backend3 --> MongoService
    
    Backend1 --> RedisService
    Backend2 --> RedisService
    Backend3 --> RedisService
```

**Implementation Steps**:

1. **Update docker-compose.yml** to replicate backend service:
   ```yaml
   services:
     backend-1:
       build:
         context: .
         dockerfile: Dockerfile.backend
       ports:
         - "8001:8000"
       environment:
         MONGODB_HOST: mongodb
         REDIS_HOST: redis
       depends_on:
         - mongodb
         - redis
     
     backend-2:
       build:
         context: .
         dockerfile: Dockerfile.backend
       ports:
         - "8002:8000"
       environment:
         MONGODB_HOST: mongodb
         REDIS_HOST: redis
       depends_on:
         - mongodb
         - redis
   ```

2. **Configure Environment Variables** for each instance:
   - Adjust `MONGO_MAX_CONNECTIONS` based on total instances (e.g., 100 per instance × 3 instances = 300 total)
   - Set `GLOBAL_CONCURRENT_LIMIT` to coordinate across instances using Redis locks
   - Use shared `REDIS_HOST=redis` and `MONGODB_HOST=mongodb` for service discovery

3. **Add Nginx Load Balancer**:
   ```nginx
   upstream backend {
       server backend-1:8000 max_fails=3 fail_timeout=30s;
       server backend-2:8000 max_fails=3 fail_timeout=30s;
       server backend-3:8000 max_fails=3 fail_timeout=30s;
   }
   ```

Sources: [app/core/config.py:36-72](), [.env.example:308-323]()

---

## High Availability Features

### Health Checks and Auto-Recovery

Each service in the Docker Compose stack has health checks that enable automatic failure detection and recovery.

**Health Check Matrix**:

| Service | Health Check Command | Interval | Timeout | Retries | Start Period |
|---------|---------------------|----------|---------|---------|--------------|
| Backend (FastAPI) | `curl -f http://localhost:8000/api/health` | 30s | 10s | 3 | 60s |
| MongoDB | `echo 'db.runCommand("ping").ok' \| mongo` | 30s | 10s | 3 | 40s |
| Redis | `redis-cli --raw incr ping` | 30s | 10s | 3 | 30s |
| Frontend (Nginx) | `wget --quiet --tries=1 --spider http://localhost` | 30s | 10s | 3 | 30s |

**Backend Health Check Implementation**:

The backend implements a comprehensive health check at `/api/health` that verifies:

```mermaid
graph TD
    HealthCheck["/api/health<br/>health.router"]
    
    MongoCheck["MongoDB Connection Check<br/>client.admin.command('ping')"]
    RedisCheck["Redis Connection Check<br/>redis_client.ping()"]
    SystemCheck["System Status Check<br/>CPU/Memory/Disk"]
    
    HealthCheck --> MongoCheck
    HealthCheck --> RedisCheck
    HealthCheck --> SystemCheck
    
    MongoCheck -->|Success| Healthy
    MongoCheck -->|Failure| Unhealthy
    RedisCheck -->|Success| Healthy
    RedisCheck -->|Failure| Unhealthy
    SystemCheck -->|Within Limits| Healthy
    SystemCheck -->|Resource Critical| Unhealthy
    
    Healthy["HTTP 200<br/>status: healthy"]
    Unhealthy["HTTP 503<br/>status: unhealthy"]
```

**Docker Compose Health Check Configuration**:
```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/api/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 60s
```

**Restart Policy**:
```yaml
restart: unless-stopped
```

This ensures containers automatically restart on failure, with health checks preventing traffic to unhealthy instances.

Sources: [app/main.py:215-228]()

---

## Database High Availability

### MongoDB Configuration

**Connection Resilience**:

The system uses connection pooling with configurable timeouts to handle large data volumes and network latency [app/core/config.py:36-50]():

```python
# MongoDB超时参数（毫秒）- 用于处理大量历史数据
MONGO_CONNECT_TIMEOUT_MS: int = Field(default=30000)  # 30秒
MONGO_SOCKET_TIMEOUT_MS: int = Field(default=60000)   # 60秒
MONGO_SERVER_SELECTION_TIMEOUT_MS: int = Field(default=5000)  # 5秒
```

**MongoDB Replica Set Setup** (Production):

```mermaid
graph TB
    subgraph "Primary-Secondary-Arbiter Architecture"
        Primary["MongoDB Primary<br/>Read/Write Operations<br/>Port: 27017"]
        Secondary1["MongoDB Secondary 1<br/>Read Operations<br/>Port: 27018"]
        Secondary2["MongoDB Secondary 2<br/>Read Operations<br/>Port: 27019"]
        Arbiter["MongoDB Arbiter<br/>Election Only<br/>Port: 27020"]
    end
    
    subgraph "Backend Instances"
        BE1["Backend Instance 1"]
        BE2["Backend Instance 2"]
        BE3["Backend Instance 3"]
    end
    
    BE1 -->|Write| Primary
    BE2 -->|Write| Primary
    BE3 -->|Write| Primary
    
    BE1 -->|Read| Secondary1
    BE2 -->|Read| Secondary2
    BE3 -->|Read| Secondary1
    
    Primary -.->|Replication| Secondary1
    Primary -.->|Replication| Secondary2
    
    Primary -.->|Heartbeat| Arbiter
    Secondary1 -.->|Heartbeat| Arbiter
    Secondary2 -.->|Heartbeat| Arbiter
```

**MongoDB Connection String for Replica Set**:
```bash
MONGODB_URL=mongodb://admin:password@mongo1:27017,mongo2:27018,mongo3:27019/tradingagents?replicaSet=rs0&authSource=admin
```

### Redis Configuration

**Redis Persistence**:
```yaml
command: redis-server --appendonly yes --requirepass tradingagents123
```

**Redis Sentinel Setup** (Production):

For Redis high availability, configure Redis Sentinel to monitor the primary instance and perform automatic failover.

Sources: [app/core/config.py:36-72](), [.env.example:14-28]()

---

## State Management for Distributed Systems

### Multi-Layer State Architecture

The system uses a four-layer state management strategy to balance performance, durability, and scalability:

```mermaid
graph TB
    subgraph "Layer 1: In-Memory (Fastest)"
        Memory["MemoryStateManager<br/>Python dict<br/>Access: microseconds<br/>Scope: Single process"]
    end
    
    subgraph "Layer 2: Redis (Fast, Distributed)"
        Redis["Redis Cache<br/>TTL: 24h (SESSION_EXPIRE_HOURS)<br/>Access: milliseconds<br/>Scope: All instances"]
    end
    
    subgraph "Layer 3: MongoDB (Persistent)"
        MongoDB["MongoDB Collections<br/>analysis_tasks<br/>analysis_reports<br/>system_configs<br/>Access: 10-50ms<br/>Scope: All instances"]
    end
    
    subgraph "Layer 4: File System (Compatibility)"
        FileSystem["File-based Storage<br/>./data/sessions<br/>./data/analysis_results<br/>Access: 10-100ms<br/>Scope: Single host"]
    end
    
    APIRequest["API Request"] --> Memory
    Memory -->|Miss| Redis
    Redis -->|Miss| MongoDB
    MongoDB -->|Miss| FileSystem
    
    Memory -.->|Write-through| Redis
    Redis -.->|Persist| MongoDB
    MongoDB -.->|Export| FileSystem
```

**State Synchronization Pattern**:

1. **Write Path**: 
   - Update in-memory state (immediate)
   - Write to Redis with TTL (background)
   - Persist to MongoDB (background)
   - Optional: Export to file system

2. **Read Path**:
   - Check in-memory cache (if same process)
   - Check Redis (if distributed)
   - Fallback to MongoDB (if expired in Redis)
   - Fallback to file system (if legacy)

**Configuration** [app/core/config.py:119-126]():
```python
CACHE_TTL: int = Field(default=3600)  # 1 hour
SCREENING_CACHE_TTL: int = Field(default=1800)  # 30 minutes
SESSION_EXPIRE_HOURS: int = Field(default=24)
```

Sources: [app/main.py:215-257](), [app/core/config.py:119-126](), [.env.example:236-241]()

---

## Concurrency Control and Rate Limiting

### Queue-Based Task Management & QueueService

The system uses `QueueService` implemented in `app/services/queue_service.py` to manage concurrent analysis tasks, with limits enforced via Redis helper utilities (`app/services/queue/helpers.py`) at both global and per-user levels.

**Queue Configuration** [app/core/config.py:79-94]():

```python
# Queue configuration
QUEUE_MAX_SIZE: int = Field(default=10000)
QUEUE_VISIBILITY_TIMEOUT: int = Field(default=300)  # 5 minutes
QUEUE_MAX_RETRIES: int = Field(default=3)
WORKER_HEARTBEAT_INTERVAL: int = Field(default=30)  # 30 seconds

# Concurrency control
DEFAULT_USER_CONCURRENT_LIMIT: int = Field(default=3)
GLOBAL_CONCURRENT_LIMIT: int = Field(default=50)
```

**Concurrency Control Flow**:

```mermaid
sequenceDiagram
    participant User
    participant API as "FastAPI Backend"
    participant Queue as "QueueService<br/>(app/services/queue_service.py)"
    participant Redis as "Redis<br/>(Concurrency Lock)"
    participant Worker as "AnalysisWorker<br/>(app/worker/analysis_worker.py)"
    
    User->>API: POST /api/analysis/create
    API->>Redis: Check user concurrent limit via check_user_concurrent_limit()
    Redis-->>API: Current count < limit
    
    API->>Redis: Check global concurrent limit via check_global_concurrent_limit()
    Redis-->>API: Current count < limit
    
    API->>Queue: enqueue_task()<br/>(status: queued)
    Queue-->>API: task_id
    
    API-->>User: 202 Accepted<br/>task_id: abc123
    
    Worker->>Queue: dequeue_task()<br/>(FIFO ready list)
    Queue-->>Worker: Task abc123
    
    Worker->>Redis: mark_task_processing()<br/>(SET_PROCESSING)
    
    Worker->>Worker: Execute analysis<br/>(jit_sync_stock_data & TradingAgentsGraph)
    
    Worker->>Queue: Update status: COMPLETED
    Worker->>Redis: unmark_task_processing()
```

**Key Classes and Helper Functions**:
- `QueueService`: Manages task enqueueing, dequeuing, parameter cleanup, and Redis hashing [app/services/queue_service.py:45-190]().
- `check_user_concurrent_limit` and `check_global_concurrent_limit`: Inspect Redis sets to enforce concurrency limits [app/services/queue/helpers.py:18-29]().
- `mark_task_processing` and `unmark_task_processing`: Track active tasks across worker nodes [app/services/queue/helpers.py:31-42]().
- `AnalysisWorker`: Background consumer process running task loops and executing JIT stock data synchronization [app/worker/analysis_worker.py:1-40]().

Sources: [app/services/queue_service.py:45-190](), [app/services/queue/helpers.py:1-61](), [app/worker/analysis_worker.py:1-40]()

---

## Background Worker Isolation

### Scheduler Service Architecture

The system uses `AsyncIOScheduler` to manage background tasks (data sync, quote ingestion, status checks). These can run on dedicated worker instances for better isolation.

**Background Task Types** [app/main.py:276-576]():

```mermaid
graph TB
    subgraph "Scheduler Configuration"
        Scheduler["AsyncIOScheduler<br/>timezone: Asia/Shanghai<br/>set_scheduler_instance()"]
    end
    
    subgraph "Data Sync Tasks (CRON)"
        BasicsSync["Stock Basics Sync<br/>CRON: 06:30 daily<br/>MultiSourceBasicsSyncService"]
        TushareSync["Tushare Data Sync<br/>CRON: 0 2 * * *<br/>run_tushare_basic_info_sync"]
        AKShareSync["AKShare Data Sync<br/>CRON: 0 3 * * *<br/>run_akshare_basic_info_sync"]
        BaoStockSync["BaoStock Data Sync<br/>CRON: 0 4 * * *<br/>run_baostock_basic_info_sync"]
        NewsSync["News Data Sync<br/>CRON: 0 */2 * * *<br/>run_news_sync"]
    end
    
    subgraph "Real-time Tasks (Interval)"
        QuotesIngest["Quotes Ingestion<br/>INTERVAL: 360s<br/>QuotesIngestionService"]
    end
    
    subgraph "Status Checks (CRON)"
        TushareCheck["Tushare Status Check<br/>CRON: 0 * * * *<br/>run_tushare_status_check"]
        AKShareCheck["AKShare Status Check<br/>CRON: 30 * * * *<br/>run_akshare_status_check"]
        BaoStockCheck["BaoStock Status Check<br/>CRON: 45 * * * *<br/>run_baostock_status_check"]
    end
    
    Scheduler --> BasicsSync
    Scheduler --> TushareSync
    Scheduler --> AKShareSync
    Scheduler --> BaoStockSync
    Scheduler --> NewsSync
    Scheduler --> QuotesIngest
    Scheduler --> TushareCheck
    Scheduler --> AKShareCheck
    Scheduler --> BaoStockCheck
```

**Worker Isolation Pattern**:

To run background tasks on dedicated instances:

```yaml
# docker-compose.yml
services:
  # API-only instances (no scheduler)
  backend-api-1:
    build: .
    environment:
      - QUOTES_INGEST_ENABLED=false
      - SYNC_STOCK_BASICS_ENABLED=false
      - TUSHARE_UNIFIED_ENABLED=false
    
  # Worker-only instance (with scheduler)
  backend-worker:
    build: .
    environment:
      - QUOTES_INGEST_ENABLED=true
      - SYNC_STOCK_BASICS_ENABLED=true
      - TUSHARE_UNIFIED_ENABLED=true
    deploy:
      replicas: 1
```

Sources: [app/main.py:276-576](), [.env.example:333-393]()

---

## Load Balancing and Session Affinity

### Nginx Configuration

For multiple backend instances, configure Nginx as a reverse proxy with load balancing:

**Round-Robin Load Balancing**:
```nginx
upstream tradingagents_backend {
    server backend-1:8000;
    server backend-2:8000;
    server backend-3:8000;
}

server {
    listen 80;
    
    location /api/ {
        proxy_pass http://tradingagents_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

**Session Affinity (Sticky Sessions)**:

Since all session state is stored in Redis, sticky sessions are **not required**. However, for WebSocket or SSE streaming connections, use IP-based affinity:

```nginx
upstream tradingagents_backend {
    ip_hash;
    server backend-1:8000;
    server backend-2:8000;
    server backend-3:8000;
}
```

Sources: [app/core/config.py:27-28](), [.env.example:293-294]()

---

## Monitoring and Observability

### Metrics and Logging

**Operation Log Middleware** [app/main.py:631]():
```python
app.add_middleware(OperationLogMiddleware)
```

This middleware logs all API requests with:
- Request ID (`X-Request-ID` header)
- User ID (from JWT token)
- Endpoint and method
- Response status and timing
- Error details (if any)

**Health Check Endpoints**:

| Endpoint | Purpose | Response |
|----------|---------|----------|
| `/api/health` | Overall system health | `{"status": "healthy", "mongodb": true, "redis": true}` |
| `/api/system/database/status` | Database connection status | `{"mongodb": {...}, "redis": {...}}` |
| `/api/system/logs` | Recent system logs | `{"logs": [...]}` |

Sources: [app/main.py:631-676](), [app/core/config.py:141-142]()

---

## Production Deployment Checklist

### Pre-Deployment Configuration

1. **Security Hardening**:
   ```bash
   JWT_SECRET=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
   CSRF_SECRET=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
   DEBUG=false
   ```

2. **Database Configuration**:
   ```bash
   MONGO_MAX_CONNECTIONS=200
   MONGO_MIN_CONNECTIONS=50
   REDIS_MAX_CONNECTIONS=100
   ```

3. **Concurrency Limits**:
   ```bash
   GLOBAL_CONCURRENT_LIMIT=500
   DEFAULT_USER_CONCURRENT_LIMIT=10
   QUEUE_MAX_SIZE=10000
   ```

Sources: [.env.docker:1-361](), [app/core/config.py:22-286]()

---

# Page: Workflow and Tool Platform

# Workflow and Tool Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agents/analyst.py](core/agents/analyst.py)
- [core/agents/assertion_executor.py](core/agents/assertion_executor.py)
- [core/agents/manager.py](core/agents/manager.py)
- [core/agents/researcher.py](core/agents/researcher.py)
- [core/agents/trader.py](core/agents/trader.py)
- [core/agents/universal.py](core/agents/universal.py)
- [core/tools/base.py](core/tools/base.py)
- [core/tools/external_skill_loader.py](core/tools/external_skill_loader.py)
- [core/tools/registry.py](core/tools/registry.py)
- [core/workflow/builder.py](core/workflow/builder.py)
- [tests/skills/test_create_moat_skill.py](tests/skills/test_create_moat_skill.py)

</details>



This page provides an architectural overview of the workflow engine, tool registry, skills runtime, and memory subsystems located under the `core/` directory of TradingAgents-CN. This platform drives multi-agent orchestration, dynamic tool provisioning, skill execution, and state persistence.

For detailed technical specifications, refer to the respective child pages:
- [Workflow Engine and Builder](#17.1) — `core/workflow`
- [Tool Registry and Metadata](#17.2) — `core/tools`
- [Tool Implementations Catalog](#17.3) — Survey of `core/tools/implementations`
- [Skill Runtime and Skills](#17.4) — `core/skill_runtime` & `core/skills`
- [Memory and Knowledge Systems](#17.5) — `core/memory`
- [MCP, Gateway and Embedded Nanobot](#17.6) — `core/mcp`

```mermaid
graph TD
    subgraph "Core Orchestration & Tool Platform"
        WE["Workflow Engine & Builder\ncore/workflow/builder.py"]
        TR["Tool Registry & Metadata\ncore/tools/registry.py"]
        SR["Skill Runtime & Skills\ncore/tools/external_skill_loader.py"]
        MS["Memory & Knowledge\ncore/memory"]
        MCP["MCP & Gateway\ncore/mcp"]
    end

    WE -->|invokes agents & tools| TR
    TR -->|loads external code| SR
    WE -->|persists state & lessons| MS
    MCP -->|exposes tools| TR

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [core/workflow/builder.py:1-33](), [core/tools/registry.py:26-65](), [core/tools/external_skill_loader.py:161-200]()*

---

## 17.1 Workflow Engine and Builder

The workflow subsystem translates high-level analysis definitions into executable LangGraph graphs. It manages nodes, conditional branches, debate rounds, and execution loops. The workflow builder constructs state graphs from `WorkflowDefinition` models while handling dynamic behaviors such as debate reflection triggers and manager validations [core/workflow/builder.py:1-60]().

For details, see [Workflow Engine and Builder](#17.1).

*Sources: [core/workflow/builder.py:1-60]()*

---

## 17.2 Tool Registry and Metadata

The tool registry manages tool discovery, categorization, metadata validation, and function registration via the singleton `ToolRegistry` class [core/tools/registry.py:26-65](). It supports parameter type mapping, online/offline status checks, and automatic tool loading from implementation modules. Tools are decorated and registered using `register_tool` to convert Python functions and classes into schema-compliant tool definitions [core/tools/base.py:75-160]().

For details, see [Tool Registry and Metadata](#17.2).

*Sources: [core/tools/registry.py:26-65](), [core/tools/base.py:75-160]()*

---

## 17.3 Tool Implementations Catalog

The platform includes a rich catalog of built-in and dynamically loaded tool implementations across domains such as market data, fundamentals, technical indicators, risk assessment, news, social sentiment, screening, and assistant operations. These tools adhere to uniform timeout tiers and execution logging standards.

For details, see [Tool Implementations Catalog](#17.3).

*Sources: [core/tools/registry.py:66-80](), [core/tools/base.py:16-52]()*

---

## 17.4 Skill Runtime and Skills

The skill runtime and skills subsystem supports factor catalogs, standard financial APIs, and AI-generated skill packages. Generated skills are securely loaded into the execution registry using isolated process sandboxes and wrapper functions [core/tools/external_skill_loader.py:49-143](). This enables agents to invoke dynamically synthesized analytical tools at runtime.

For details, see [Skill Runtime and Skills](#17.4).

*Sources: [core/tools/external_skill_loader.py:49-143]()*

---

## 17.5 Memory and Knowledge Systems

Memory and knowledge management systems handle vector storage (Chroma, Qdrant, MongoDB, and `mem0`), project memory services, agent growth memory loops, and reflection mechanisms [core/workflow/builder.py:40-60](). They allow agents to extract structured lessons from debates and historical runs, caching insights to improve future decision-making.

For details, see [Memory and Knowledge Systems](#17.5).

*Sources: [core/workflow/builder.py:40-60]()*

---

## 17.6 MCP, Gateway and Embedded Nanobot

The Model Context Protocol (MCP), gateway, and embedded nanobot subsystem provides server and client managers for external tools, sandbox execution environments, instant messaging gateway routers, and embedded agent builders. This layer bridges external integrations with the core analysis workflows.

For details, see [MCP, Gateway and Embedded Nanobot](#17.6).

*Sources: [core/tools/external_skill_loader.py:49-95]()*

---

# Page: Workflow Engine and Builder

# Workflow Engine and Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/analysis.py](app/routers/analysis.py)
- [app/routers/scheduler.py](app/routers/scheduler.py)
- [app/routers/workflows.py](app/routers/workflows.py)
- [app/services/analysis_service.py](app/services/analysis_service.py)
- [app/services/intelligent_assistant_service.py](app/services/intelligent_assistant_service.py)
- [app/services/progress/tracker.py](app/services/progress/tracker.py)
- [app/services/scheduler_service.py](app/services/scheduler_service.py)
- [app/services/simple_analysis_service.py](app/services/simple_analysis_service.py)
- [app/services/task_analysis_service.py](app/services/task_analysis_service.py)
- [app/services/unified_analysis_engine.py](app/services/unified_analysis_engine.py)
- [app/services/unified_analysis_service.py](app/services/unified_analysis_service.py)
- [app/services/workflow_growth_service.py](app/services/workflow_growth_service.py)
- [app/utils/report_formatter.py](app/utils/report_formatter.py)
- [app/utils/report_saver.py](app/utils/report_saver.py)
- [core/agents/analyst.py](core/agents/analyst.py)
- [core/agents/assertion_executor.py](core/agents/assertion_executor.py)
- [core/agents/manager.py](core/agents/manager.py)
- [core/agents/researcher.py](core/agents/researcher.py)
- [core/agents/trader.py](core/agents/trader.py)
- [core/agents/universal.py](core/agents/universal.py)
- [core/api/workflow_api.py](core/api/workflow_api.py)
- [core/tools/implementations/assistant_ops/data_sync_status.py](core/tools/implementations/assistant_ops/data_sync_status.py)
- [core/workflow/builder.py](core/workflow/builder.py)

</details>



## Purpose and Scope
This document details the core workflow subsystem located in `core/workflow` and its integration with FastAPI in `core/api/workflow_api.py`. The workflow platform provides a schema-driven orchestration framework for multi-agent financial analysis tasks. It models multi-agent topologies using `WorkflowDefinition` specifications, compiles them into executable LangGraph `StateGraph` instances via `WorkflowBuilder`, executes them through `WorkflowEngine`, and validates or generates graph layouts dynamically.

---

## 1. Workflow Definition Models and Schema Structure
The workflow subsystem relies on Pydantic models to define graph topologies, nodes, edges, and input parameters. These definitions are stored in MongoDB and can be queried or updated via API endpoints.

* `WorkflowDefinition`: The root schema representing a complete analysis workflow, containing metadata (`workflow_id`, `name`, `description`, `version`), list of nodes (`nodes`), list of edges (`edges`), and input configurations (`input_config`).
* `NodeDefinition`: Represents an individual agent or processing step within the graph. It specifies `node_id`, `agent_id` (mapping to the agent registry), `node_type` (`NodeType`), and optional execution parameters.
* `EdgeDefinition`: Defines the transitions between nodes, supporting conditional routing, sequential steps, and entry points.
* `NodeType` & `EdgeType`: Enumerations categorizing nodes (e.g., standard agent, debate controller, tool node) and edges (e.g., direct, conditional, start/end).

Sources: `core/workflow/builder.py:27-33` [core/workflow/builder.py](), `core/api/workflow_api.py:19-23` [core/api/workflow_api.py]()

---

## 2. Workflow Builder and Compilation Pipeline
`core/workflow/builder.py` implements the compilation logic that transforms a declarative `WorkflowDefinition` into an executable LangGraph `StateGraph` object (`langgraph.graph.StateGraph`).

### Key Mechanisms
1. **Analyst and Agent Mapping**: Maps agent identifiers (`agent_id`) to execution runtimes, including specialized analyst tool mappings (`ANALYST_TOOL_MAPPING`) for market, news, fundamentals, and social analysts [core/workflow/builder.py:187-197]().
2. **Debate State & Reflection**: Manages debate control flags and triggers reflection routines post-debate. For instance, `_trigger_debate_reflection` captures debate history and final adjudication from `research_manager` or `risk_manager` nodes, distilling lessons into structured memories under `AGENT_EXPERIENCE` scope [core/workflow/builder.py:40-159]().
3. **Deep Thinking Agents**: Identifies heavy reasoning nodes (`_DEEP_AGENTS`) such as `research_manager_v2` and `risk_manager_v2` to assign appropriate reasoning effort budgets [core/workflow/builder.py:201-209]().

```mermaid
graph TD
  A["WorkflowDefinition"] --> B["WorkflowBuilder"]
  B --> C["NodeDefinition Parsing"]
  B --> D["EdgeDefinition Parsing"]
  C --> E["StateGraph Initialization"]
  D --> E
  E --> F["ANALYST_TOOL_MAPPING Binding"]
  F --> G["Compiled StateGraph"]
```
*Sources: `core/workflow/builder.py:1-212` [core/workflow/builder.py]()*

---

## 3. Workflow Engine Execution Lifecycle
`WorkflowEngine` manages the runtime execution of compiled graphs, coordinating state passing, task execution status updates, and progress reporting back to persistence layers.

### Execution Flow
1. **Engine Selection**: `UnifiedAnalysisEngine` resolves whether an analysis task uses a database-stored custom workflow or a system prebuilt workflow template [app/services/unified_analysis_engine.py:66-130]().
2. **System Variable Preparation**: Prepares base environment variables (such as company name, industry classification, and latest market quotes) prior to graph invocation [app/services/unified_analysis_service.py:135-207]().
3. **State Propagation**: Injects input parameters, analysis dates, and initial memory contexts into the LangGraph state dictionary.

```mermaid
graph TD
  A["UnifiedAnalysisService.execute_task"] --> B["WorkflowEngine"]
  B --> C["_resolve_workflow_id"]
  C --> D["WorkflowBuilder.build"]
  D --> E["StateGraph.invoke"]
  E --> F["Node Execution / Debate Loop"]
  F --> G["Post-Processor & Report Generation"]
```
*Sources: `core/workflow/engine.py:1-50` [core/workflow/engine.py](), `app/services/unified_analysis_service.py:51-185` [app/services/unified_analysis_service.py]()*

---

## 4. Templates, Validator, and Generator
The workflow package includes predefined graph templates, schema validation logic, and automated generation utilities.

* **Templates (`core/workflow/templates.py`)**: Supplies out-of-the-box workflow definitions including `BLANK_WORKFLOW`, `V2_STOCK_ANALYSIS_WORKFLOW`, `V2_ETF_ANALYSIS_WORKFLOW`, `TRADE_REVIEW_WORKFLOW_V2`, and `POSITION_ANALYSIS_WORKFLOW_V2` [core/api/workflow_api.py:24-30]().
* **Validator (`WorkflowValidator`)**: Inspects node reachability, orphan nodes, valid entry/exit points, and parameter type compliance.
* **Generator (`core/workflow/generator.py`)**: Dynamically generates workflow JSON structures and UI input binding definitions based on natural language prompts or template parameters.

Sources: `core/api/workflow_api.py:19-32` [core/api/workflow_api.py]()

---

## 5. Workflow API and Default Providers
`core/api/workflow_api.py` exposes RESTful endpoints for workflow management, input schema generation, and CRUD operations.

### Input Configuration Fallbacks
When legacy or custom workflows lack explicit frontend form definitions, `_get_default_input_config()` dynamically builds form field schemas (such as textarea boxes for analysis targets, dropdowns for analysis models, and date selectors) corresponding to workflow types like `general`, `etf_analysis`, `position_analysis`, and `trade_review` [core/api/workflow_api.py:64-194]().

* `_merge_input_config`: Merges pre-existing field settings with default definitions while preserving user customizations [core/api/workflow_api.py:38-61]().
* `WorkflowAPI`: Manages database persistence for user-defined workflows, ensuring backward compatibility with stock screening, backtesting, and paper trading pipelines.

Sources: `core/api/workflow_api.py:1-194` [core/api/workflow_api.py]()

---

# Page: Tool Registry and Metadata

# Tool Registry and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/knowledge/knowledge_data.py](core/knowledge/knowledge_data.py)
- [core/tools/base.py](core/tools/base.py)
- [core/tools/config.py](core/tools/config.py)
- [core/tools/external_skill_loader.py](core/tools/external_skill_loader.py)
- [core/tools/implementations/__init__.py](core/tools/implementations/__init__.py)
- [core/tools/implementations/fundamentals/__init__.py](core/tools/implementations/fundamentals/__init__.py)
- [core/tools/implementations/fundamentals/financial_tools.py](core/tools/implementations/fundamentals/financial_tools.py)
- [core/tools/implementations/fundamentals/statistical_tools.py](core/tools/implementations/fundamentals/statistical_tools.py)
- [core/tools/implementations/legacy_bridge.py](core/tools/implementations/legacy_bridge.py)
- [core/tools/implementations/market/__init__.py](core/tools/implementations/market/__init__.py)
- [core/tools/implementations/market/sector_market_tools.py](core/tools/implementations/market/sector_market_tools.py)
- [core/tools/implementations/market/technical_indicators.py](core/tools/implementations/market/technical_indicators.py)
- [core/tools/implementations/trade_review/__init__.py](core/tools/implementations/trade_review/__init__.py)
- [core/tools/implementations/trade_review/market_snapshot.py](core/tools/implementations/trade_review/market_snapshot.py)
- [core/tools/registry.py](core/tools/registry.py)
- [core/tools/sector_tools.py](core/tools/sector_tools.py)
- [e2e/portfolio.spec.ts](e2e/portfolio.spec.ts)
- [e2e/trading_plan.spec.ts](e2e/trading_plan.spec.ts)
- [tests/acceptance/test_05_portfolio_trading.py](tests/acceptance/test_05_portfolio_trading.py)
- [tests/skills/test_create_moat_skill.py](tests/skills/test_create_moat_skill.py)
- [tests/unit/tools/test_trade_review_tools.py](tests/unit/tools/test_trade_review_tools.py)
- [tradingagents/dataflows/providers/us/yfinance.py](tradingagents/dataflows/providers/us/yfinance.py)

</details>



## Purpose and Scope
The `core/tools` package serves as the centralized orchestration and metadata management layer for all execution capabilities (tools, skills, and data functions) available to agents and workflows in TradingAgents-CN. It standardizes tool descriptions, parameter typing, function calling metadata, execution timeout tiers, and caching behaviors. This subsystem allows agents to discover, validate, and execute both built-in Python tools and dynamically generated external skills in a thread-safe, sandboxed environment.

Sources: `core/tools/config.py:1-33` [core/tools/config.py](), `core/tools/registry.py:1-12` [core/tools/registry.py]()

---

## 1. Core Configuration & Metadata Schemas (`core/tools/config.py`)
The configuration module defines the structural primitives used across the tool ecosystem, ensuring clean mapping between agent prompt generation, OpenAI/DashScope function calling schemas, and runtime execution.

### Tool Categories (`ToolCategory`)
Tools are categorized by domain to facilitate filtered discovery by specific analyst agents [core/tools/config.py:10-25]():
- `MARKET` (`market`): Historical prices, OHLCV, market indices [core/tools/config.py:12]().
- `FUNDAMENTALS` (`fundamentals`): Financial statements, valuation, balance sheets [core/tools/config.py:13]().
- `NEWS` (`news`): Global and stock-specific news aggregation [core/tools/config.py:14]().
- `SOCIAL` (`social`): Social sentiment and discussion boards [core/tools/config.py:15]().
- `TECHNICAL` (`technical`): Technical indicators and chart patterns [core/tools/config.py:16]().
- `CHINA` (`china`): Specialized A-share and Chinese market tooling [core/tools/config.py:17]().
- `TRADE_REVIEW` (`trade_review`): Trade review and performance attribution [core/tools/config.py:18]().
- `ASSISTANT_OPS` (`assistant_ops`): Assistant actions, triggers, watchlist management [core/tools/config.py:19]().
- `SCREENING` (`screening`): Stock screening and profit validation [core/tools/config.py:20]().
- `UTILITY` / `KNOWLEDGE` / `MCP` / `EXTERNAL`: Extensions, vector knowledge, and external skill integrations [core/tools/config.py:21-24]().

### Timeout Tiers (`ToolTimeoutTier`)
Execution timeouts are structured into three distinct tiers to prevent long-running calls from blocking agent loops [core/tools/config.py:27-38]():
- `LIGHT`: 15 seconds (DB lookups, list operations) [core/tools/config.py:29]()
- `MEDIUM`: 45 seconds (External API calls) [core/tools/config.py:30]()
- `HEAVY`: 180 seconds (Sub-agent execution, heavy workflow engines) [core/tools/config.py:31]()

### Metadata Model (`ToolMetadata`)
Each tool is fully defined by `ToolMetadata`, capturing its identifier, display attributes, parameter schemas, function-calling instructions (`when_to_use`, `when_not_to_use`, `returns`, `example`), and agent builder routing tags [core/tools/config.py:51-96]().

Sources: `core/tools/config.py:1-96` [core/tools/config.py]()

---

## 2. The Tool Registry Singleton (`core/tools/registry.py`)
`ToolRegistry` is implemented as a thread-safe singleton responsible for holding active tool metadata and executable function pointers [core/tools/registry.py:26-65]().

### Key Methods
- `__init__(self)`: Automatically loads built-in tool metadata from `BUILTIN_TOOLS` and invokes `ToolLoader` to discover dynamic implementations [core/tools/registry.py:54-64]().
- `register(self, metadata: ToolMetadata, override: bool)`: Adds or updates a tool's metadata entry [core/tools/registry.py:81-85]().
- `register_function(...)`: Validates and sanitizes `tool_id` to comply with function calling naming rules (`^[a-zA-Z0-9_-]+$`), binds python callables, and merges timeout tiers [core/tools/registry.py:130-205]().
- `get_by_category(self, category: str)`: Filters registered tools by their category [core/tools/registry.py:112-114]().

Sources: `core/tools/registry.py:26-206` [core/tools/registry.py]()

---

## 3. Tool Bases & Decorators (`core/tools/base.py`)
Custom tools can be implemented either as subclasses of `BaseTool` or as annotated Python functions [core/tools/base.py:16-159]().

### The `@register_tool` Decorator
The `@register_tool` decorator handles automatic inspection of function signatures, extracting type hints, default values, and `Annotated[...]` docstrings to construct corresponding `ToolParameter` objects without manual schema writing [core/tools/base.py:75-235]().

Sources: `core/tools/base.py:75-159` [core/tools/base.py]()

---

## 4. Execution Logging, Timeouts, and Sandboxing (`core/tools/external_skill_loader.py`)
AI-generated external skills stored in MongoDB (`external_skills` collection) are dynamically loaded into the registry using `external_skill_loader.py` [core/tools/external_skill_loader.py:161-200]().

### Sandbox Wrapper Execution
When an external skill is invoked, `_build_sandbox_wrapper` strips unauthorized imports/decorators, serializes arguments to JSON, and executes the code inside a controlled Python subprocess via `subprocess.run` with strict timeout constraints and captured stderr/stdout [core/tools/external_skill_loader.py:48-142]().

Sources: `core/tools/external_skill_loader.py:48-142` [core/tools/external_skill_loader.py]()

---

## 5. Legacy Bridge Integration (`core/tools/implementations/legacy_bridge.py`)
To maintain backward compatibility with older versions of TradingAgents, `legacy_bridge.py` wraps legacy `Toolkit` methods and registers them into the modern `ToolRegistry` [core/tools/implementations/legacy_bridge.py:1-46]().

Sources: `core/tools/implementations/legacy_bridge.py:1-46` [core/tools/implementations/legacy_bridge.py]()

---

## Architectural Diagrams

### Diagram 1: Tool Registry & Metadata Architecture (Code Entities)
This diagram illustrates how configuration schemas, registry singletons, and loaders interact within `core/tools`.

```mermaid
graph TD
    subcode["Code Entity Space"]
        Config["core/tools/config.py<br/>(ToolMetadata, ToolCategory, ToolTimeoutTier)"] --> Registry["core/tools/registry.py<br/>(ToolRegistry Singleton)"]
        Base["core/tools/base.py<br/>(@register_tool, BaseTool)"] --> Registry
        Loader["core/tools/external_skill_loader.py<br/>(load_external_skills_to_registry)"] --> Registry
        Legacy["core/tools/implementations/legacy_bridge.py<br/>(legacy_bridge)"] --> Registry
        Impl["core/tools/implementations/<br/>(*.py tools)"] --> Registry
    end

    Registry --> Exec["Runtime Function Dispatch & Execution"]

    style Config fill:none,stroke:#000,stroke-width:1px
    style Registry fill:none,stroke:#000,stroke-width:1px
    style Base fill:none,stroke:#000,stroke-width:1px
    style Loader fill:none,stroke:#000,stroke-width:1px
    style Legacy fill:none,stroke:#000,stroke-width:1px
    style Impl fill:none,stroke:#000,stroke-width:1px
    style Exec fill:none,stroke:#000,stroke-width:1px
```

Sources: `core/tools/config.py:51-100` [core/tools/config.py](), `core/tools/registry.py:26-65` [core/tools/registry.py](), `core/tools/base.py:75-159` [core/tools/base.py](), `core/tools/external_skill_loader.py:161-200` [core/tools/external_skill_loader.py]()

### Diagram 2: Tool Discovery and Function Calling Execution Flow
This diagram bridges the Natural Language Space (Agent prompt / LLM Tool Call) to the Code Entity Space (`ToolRegistry` and specific implementation functions).

```mermaid
graph TD
    NL["Natural Language Request / Agent Prompt"] --> LLM["LLM Function Calling Decision"]
    LLM -->|Tool ID & Arguments| Router["ToolRegistry.get_function(tool_id)"]
    
    subcode["Code Entity Space"]
        Router --> Check{Source Type?}
        Check -->|Builtin| Func["core/tools/implementations/*.py"]
        Check -->|Legacy| Bridge["core/tools/implementations/legacy_bridge.py"]
        Check -->|External Skill| Sandbox["core/tools/external_skill_loader.py<br/>(_build_sandbox_wrapper)"]
        
        Func --> ExecNode["Python Callable Execution"]
        Bridge --> ExecNode
        Sandbox --> Subproc["Subprocess Sandbox Execution"]
    end
    
    ExecNode --> Result["Structured JSON / Report String"]
    Subproc --> Result
    Result --> LLM

    style NL fill:none,stroke:#000,stroke-width:1px
    style LLM fill:none,stroke:#000,stroke-width:1px
    style Router fill:none,stroke:#000,stroke-width:1px
    style Check fill:none,stroke:#000,stroke-width:1px
    style Func fill:none,stroke:#000,stroke-width:1px
    style Bridge fill:none,stroke:#000,stroke-width:1px
    style Sandbox fill:none,stroke:#000,stroke-width:1px
    style ExecNode fill:none,stroke:#000,stroke-width:1px
    style Subproc fill:none,stroke:#000,stroke-width:1px
    style Result fill:none,stroke:#000,stroke-width:1px
```

Sources: `core/tools/registry.py:130-205` [core/tools/registry.py](), `core/tools/external_skill_loader.py:48-142` [core/tools/external_skill_loader.py](), `core/tools/implementations/legacy_bridge.py:12-23` [core/tools/implementations/legacy_bridge.py]()

---

# Page: Tool Implementations Catalog

# Tool Implementations Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/services/basics_sync/utils.py](app/services/basics_sync/utils.py)
- [app/services/data_sources/tushare_adapter.py](app/services/data_sources/tushare_adapter.py)
- [core/skill_runtime/fundamental_factors.py](core/skill_runtime/fundamental_factors.py)
- [core/tools/implementations/fundamentals/factor_bundle_tools.py](core/tools/implementations/fundamentals/factor_bundle_tools.py)
- [core/tools/implementations/market/china_market_overview.py](core/tools/implementations/market/china_market_overview.py)
- [core/tools/implementations/market/index_market_tools.py](core/tools/implementations/market/index_market_tools.py)
- [core/tools/implementations/risk/altman_zscore.py](core/tools/implementations/risk/altman_zscore.py)
- [core/tools/implementations/risk/beneish_mscore.py](core/tools/implementations/risk/beneish_mscore.py)
- [core/tools/implementations/risk/earnings_quality.py](core/tools/implementations/risk/earnings_quality.py)
- [core/tools/implementations/risk/fraud_signals.py](core/tools/implementations/risk/fraud_signals.py)
- [core/tools/implementations/risk/piotroski_fscore.py](core/tools/implementations/risk/piotroski_fscore.py)
- [core/tools/implementations/technical/advanced_technical.py](core/tools/implementations/technical/advanced_technical.py)
- [core/tools/implementations/technical/candlestick_patterns.py](core/tools/implementations/technical/candlestick_patterns.py)
- [core/tools/implementations/technical/crossover_signals.py](core/tools/implementations/technical/crossover_signals.py)
- [core/tools/implementations/technical/fibonacci_tools.py](core/tools/implementations/technical/fibonacci_tools.py)
- [core/tools/implementations/technical/indicators.py](core/tools/implementations/technical/indicators.py)
- [core/tools/implementations/technical/volume_analysis.py](core/tools/implementations/technical/volume_analysis.py)
- [core/tools/index_tools.py](core/tools/index_tools.py)
- [tradingagents/dataflows/data_completeness_checker.py](tradingagents/dataflows/data_completeness_checker.py)
- [tradingagents/tools/analysis/indicators.py](tradingagents/tools/analysis/indicators.py)

</details>



The purpose of this page is to provide a comprehensive technical survey of the tool implementation modules located under `core/tools/implementations/`. These tools serve as deterministic computational blocks, mathematical indicator calculators, and structured data wrappers utilized by analyst and researcher agents across the TradingAgents-CN platform.

---

## 1. Technical Analysis Tools

Technical analysis tools provide pure mathematical and statistical calculations on price and volume series without LLM intervention. They are housed in `core/tools/implementations/technical/`.

### Core Indicators and Calculations
The foundational indicators include moving averages, exponential moving averages, MACD, RSI, Bollinger Bands, ATR, and KDJ [core/tools/implementations/technical/indicators.py:1-223](). 
- **`ma` & `ema`**: Compute simple and exponential moving averages with configurable periods and minimum periods [core/tools/implementations/technical/indicators.py:25-53]().
- **`macd`**: Computes fast/slow EMA difference (DIF), signal line (DEA), and histogram [core/tools/implementations/technical/indicators.py:56-75]().
- **`rsi`**: Supports international Wilder's smoothing (`'ema'`), simple moving average (`'sma'`), and Chinese market standard (`'china'`, ewm with com=N-1) [core/tools/implementations/technical/indicators.py:78-150]().
- **`boll`**: Calculates Bollinger Bands middle, upper, and lower bounds [core/tools/implementations/technical/indicators.py:124-147]().
- **`atr` & `kdj`**: Measure true volatility ranges and stochastic oscillator components (`k`, `d`, `j`) [core/tools/implementations/technical/indicators.py:149-213]().

Note that legacy paths such as `tradingagents/tools/analysis/indicators.py` emit a `DeprecationWarning` and redirect imports to the new `core/tools/implementations/technical/indicators.py` module [tradingagents/tools/analysis/indicators.py:1-37]().

```mermaid
graph TD
    A["DataFrame Input"] --> B["core/tools/implementations/technical/indicators.py"]
    B --> C["ma() / ema()"]
    B --> D["macd()"]
    B --> E["rsi(method='china')"]
    B --> F["boll() / atr() / kdj()"]
    C --> G["Indicator Series Output"]
    D --> G
    E --> G
    F --> G
    
    subclass Sources: core/tools/implementations/technical/indicators.py
```
*Sources: [core/tools/implementations/technical/indicators.py:1-223](), [tradingagents/tools/analysis/indicators.py:1-37]()*

### Advanced Technical Analysis
Advanced technical modules implement trend strength and divergence detection in `advanced_technical.py`:
- **`get_adx_trend_strength`**: Calculates the Average Directional Index (ADX) alongside $\pm\text{DI}$ to evaluate trend strength (`strong`, `moderate`, `weak`) and direction [core/tools/implementations/technical/advanced_technical.py:92-146]().
- **Divergence Detection**: Locates local price extremes (`_find_local_extrema_prices`) to evaluate MACD and RSI divergences.

```mermaid
graph TD
    S["get_adx_trend_strength()"] --> Q["get_stock_daily_quotes()"]
    Q --> DF["Pandas DataFrame OHLCV"]
    DF --> TR["True Range & ±DM Calculation"]
    TR --> WE["_wilder_ema() Smoothing"]
    WE --> ADX["ADX & ±DI Series"]
    ADX --> JSON["Structured JSON Output"]
    
    subclass Sources: core/tools/implementations/technical/advanced_technical.py
```
*Sources: [core/tools/implementations/technical/advanced_technical.py:1-204]()*

### Volume, Crossover, and Fibonacci Tools
- **Volume Analysis (`volume_analysis.py`)**: Computes VWAP, rolling VWAP (5d/20d), OBV, turnover analysis, and volume profiles [core/tools/implementations/technical/volume_analysis.py:1-196]().
- **Crossover Signals (`crossover_signals.py`)**: Detects MA gold/death crosses, MACD zero-line crossovers, and KDJ overbought/oversold crossing events [core/tools/implementations/technical/crossover_signals.py:1-205]().
- **Fibonacci Retracements (`fibonacci_tools.py`)**: Automatically computes Fibonacci retracement levels (`0.0`, `0.236`, `0.382`, `0.5`, `0.618`, `0.786`, `1.0`) and extension levels based on swing highs and lows [core/tools/implementations/technical/fibonacci_tools.py:1-187]().

*Sources: [core/tools/implementations/technical/volume_analysis.py:1-196](), [core/tools/implementations/technical/crossover_signals.py:1-205](), [core/tools/implementations/technical/fibonacci_tools.py:1-187]()*

---

## 2. Fundamentals & Factor Bundle Tools

Fundamental tooling standardizes financial reporting metrics, valuation ratios, and factor health snapshots.

### Factor Bundle Architecture
Factor bundles are exposed as LangChain tools via `core/tools/implementations/fundamentals/factor_bundle_tools.py`:
- **`get_value_factor_bundle_tool`**: Retrieves cross-sectional valuation inputs including `pe`, `pe_ttm`, `pb`, `pb_mrq`, `ps_ttm`, `dividend_yield`, `peg`, and industry PE/PB medians [core/tools/implementations/fundamentals/factor_bundle_tools.py:24-95]().
- **`get_quality_factor_bundle_tool`**: Extracts profitability, leverage, and reporting quality metrics such as `roe`, `roa`, `gross_margin`, `netprofit_margin`, `debt_to_assets`, `roic`, `interest_coverage`, alongside scores like Piotroski F-Score and Altman Z-Score [core/tools/implementations/fundamentals/factor_bundle_tools.py:103-186]().

```mermaid
graph TD
    T["get_value_factor_bundle_tool() / get_quality_factor_bundle_tool()"] --> R["core/skill_runtime/fundamental_factors.py"]
    R --> D["Data Access Layer"]
    D --> F["Raw Financial Statements"]
    F --> N["Normalization & Fallback Engine"]
    N --> W["Factor Warnings & Diagnostics"]
    W --> J["Structured JSON Factor Bundle"]
    
    subclass Sources: core/tools/implementations/fundamentals/factor_bundle_tools.py, core/skill_runtime/fundamental_factors.py
```
*Sources: [core/tools/implementations/fundamentals/factor_bundle_tools.py:1-195](), [core/skill_runtime/fundamental_factors.py:1-135]()*

---

## 3. Risk & Financial Health Tools

Risk tools evaluate bankruptcy risk, earnings manipulation, and fundamental quality.

### Bankruptcy and Quality Scoring
- **Altman Z-Score (`altman_zscore.py`)**: Computes the Z-Score based on working capital, retained earnings, EBIT, market capitalization, and sales relative to total assets [core/tools/implementations/risk/altman_zscore.py:39-92](). It detects interim reporting periods and annualizes revenue components [core/tools/implementations/risk/altman_zscore.py:104-123]().
- **Piotroski F-Score (`piotroski_fscore.py`)**: Evaluates 9 binary criteria across profitability, leverage/liquidity, and operating efficiency using historical annual series (`get_historical_financial_annual_series`) [core/tools/implementations/risk/piotroski_fscore.py:32-90]().

*Sources: [core/tools/implementations/risk/altman_zscore.py:1-195](), [core/tools/implementations/risk/piotroski_fscore.py:1-173]()*

---

## 4. Market & Index Tools

Market-level analysis tools evaluate broad indices, sector performance, and market breadth.

### Index and Breadth Utilities
- **`get_index_data`**: Located in `core/tools/implementations/market/index_market_tools.py`, this tool queries major indices (SSE Composite, Shenzhen Component, ChiNext, CSI 300) to assess market trends and moving average alignment [core/tools/implementations/market/index_market_tools.py:180-204]().
- **QMT Fallback Routing**: If primary Tushare data sources are unavailable, index and market breadth queries gracefully degrade to QMT adapters (`_qmt_fallback_index_trend`, `_qmt_fallback_market_breadth`) [core/tools/implementations/market/index_market_tools.py:44-85]().
- **Index Trend Aggregator (`core/tools/index_tools.py`)**: Handles stable data cutoff policies (`apply_stable_data_cutoff`) and multi-day lookups to resolve the latest available trading date [core/tools/index_tools.py:115-170]().

*Sources: [core/tools/implementations/market/index_market_tools.py:1-204](), [core/tools/index_tools.py:1-220]()*

---

## 5. Tool Catalog Architecture & Mapping

To illustrate how user queries and agent intents bridge natural language space into precise Python code entities and tool registrations, the following mappings are provided.

### Natural Language Space to Code Entity Space

```mermaid
graph TD
    NL1["Natural Language: '计算贵州茅台的ADX趋势强度'"] --> A1["core/tools/implementations/technical/advanced_technical.py"]
    A1 --> F1["get_adx_trend_strength(symbol, lookback_days, period)"]
    
    NL2["Natural Language: '评估公司的Altman破产风险'"] --> A2["core/tools/implementations/risk/altman_zscore.py"]
    A2 --> F2["get_altman_zscore(symbol)"]
    
    NL3["Natural Language: '获取标准价值因子包'"] --> A3["core/tools/implementations/fundamentals/factor_bundle_tools.py"]
    A3 --> F3["get_value_factor_bundle_tool(symbol)"]

    subclass Sources: core/tools/implementations/technical/advanced_technical.py, core/tools/implementations/risk/altman_zscore.py, core/tools/implementations/fundamentals/factor_bundle_tools.py
```
*Sources: [core/tools/implementations/technical/advanced_technical.py:111-115](), [core/tools/implementations/risk/altman_zscore.py:58-59](), [core/tools/implementations/fundamentals/factor_bundle_tools.py:60-63]()*

### Execution and Tool Registration Pipeline

```mermaid
graph LR
    Reg["@register_tool() decorator"] --> Meta["ToolMetadata & ToolRegistry"]
    Meta --> LLM["Agent Tool Calling Binding"]
    LLM --> Exec["Tool Execution (Timeout Tier / Logger)"]
    Exec --> Res["Structured JSON / Markdown Result"]
    
    subclass Sources: core/tools/base.py
```
*Sources: [core/tools/implementations/technical/advanced_technical.py:92-100](), [core/tools/implementations/risk/altman_zscore.py:40-47]() *

---

# Page: Skill Runtime and Skills

# Skill Runtime and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/skill_generation.py](app/routers/skill_generation.py)
- [app/routers/skills.py](app/routers/skills.py)
- [app/services/skill_generation_service.py](app/services/skill_generation_service.py)
- [app/utils/timezone.py](app/utils/timezone.py)
- [core/assistant/__init__.py](core/assistant/__init__.py)
- [core/assistant/models.py](core/assistant/models.py)
- [core/assistant/reply_gate.py](core/assistant/reply_gate.py)
- [core/skill_runtime/__init__.py](core/skill_runtime/__init__.py)
- [core/skill_runtime/factor_catalog.py](core/skill_runtime/factor_catalog.py)
- [core/skill_runtime/factor_schema.py](core/skill_runtime/factor_schema.py)
- [core/skill_runtime/standard_financial_apis.py](core/skill_runtime/standard_financial_apis.py)
- [core/tools/implementations/fundamentals/cashflow_enhancement.py](core/tools/implementations/fundamentals/cashflow_enhancement.py)
- [core/tools/implementations/fundamentals/standard_financial_tools.py](core/tools/implementations/fundamentals/standard_financial_tools.py)
- [frontend/src/api/skillGeneration.ts](frontend/src/api/skillGeneration.ts)
- [frontend/src/api/skills.ts](frontend/src/api/skills.ts)
- [skills/ifind-repilot-finance-data-search/scripts/fetch_data.py](skills/ifind-repilot-finance-data-search/scripts/fetch_data.py)
- [skills/ifind-repilot-news-search/scripts/fetch_data.py](skills/ifind-repilot-news-search/scripts/fetch_data.py)
- [start_dev.py](start_dev.py)
- [tests/demo_fallback_system.py](tests/demo_fallback_system.py)
- [tests/test_all_analysts_hk_fix.py](tests/test_all_analysts_hk_fix.py)
- [tests/test_timezone_fix.py](tests/test_timezone_fix.py)
- [tests/test_vscode_config.py](tests/test_vscode_config.py)
- [tradingagents/config/runtime_settings.py](tradingagents/config/runtime_settings.py)
- [tradingagents/dataflows/cache/__init__.py](tradingagents/dataflows/cache/__init__.py)

</details>



## Purpose and Scope

This page documents the **Skill Runtime and Skills** subsystem (`core/skill_runtime`, `core/skills`, `skills/`, and `app/services/skill_generation_service.py`), which forms the modular agent capability, factor cataloging, and runtime execution engine of TradingAgents-CN. 

The subsystem addresses several core requirements:
- **Factor Cataloging & Schema Enforcement**: Providing structured, auditable financial factor definitions (`core/skill_runtime/factor_catalog.py`) with strict semantic contracts (`core/skill_runtime/factor_schema.py`) to prevent LLMs from calculating metrics arbitrarily from raw text.
- **Standard Financial APIs**: Offering pre-tested, standardized financial query wrappers (`core/skill_runtime/standard_financial_apis.py`) that map natural language queries or security codes to structured JSON outputs.
- **Skill Execution Engine**: Supporting multi-type skill implementations (`python`, `http`, `mcp`) via `core/skills/executor.py` and `core/skills/script_executor.py`.
- **External Skills & Generation Service**: Managing third-party packages in `skills/` (such as `ifind-repilot-finance-data-search`) and automated skill generation via multi-LLM reasoning and capability vector indexing (`app/services/skill_generation_service.py`).

---

## 1. Skill Runtime Subsystems (`core/skill_runtime`)

The `core/skill_runtime` module provides an abstraction layer between raw database documents, external vendor APIs, and agent reasoning. It exposes standard entrypoints through `core/skill_runtime/__init__.py` [core/skill_runtime/__init__.py:1-194]().

### Factor Catalog and Semantic Contracts
The factor catalog system organizes financial metrics into structured definitions (`FactorDefinition`) categorized by valuation, quality, growth, cashflow, momentum, and technical indicators [core/skill_runtime/factor_catalog.py:76-111](). Each factor definition incorporates primary data sources, helper functions, fallback rules, and warning triggers [core/skill_runtime/factor_catalog.py:100-108]().

```mermaid
graph TD
    sub5["Natural_Language_Query"] -->|"_resolve_security_query_to_symbol"| NC["Normalized_Symbol_6_Digits"]
    NC -->|DataAccessLayer| DB[(MongoDB_Collections)]
    DB -->|Raw_Financial_Records| FA["Factor_Definition_Catalog"]
    FA -->|COMMON_FACTOR_CATALOG| SC["RuntimeSemanticContract"]
    SC -->|Structured_JSON| AI["Agent_Reasoning_Context"]

    style sub5 fill:#none,stroke:#333,stroke-width:2px
    style NC fill:#none,stroke:#333,stroke-width:2px
    style DB fill:#none,stroke:#333,stroke-width:2px
    style FA fill:#none,stroke:#333,stroke-width:2px
    style SC fill:#none,stroke:#333,stroke-width:2px
    style AI fill:#none,stroke:#333,stroke-width:2px
```

*Diagram 1: Factor Runtime & Semantic Flow linking natural language security queries to structured semantic contracts.*

Sources: `core/skill_runtime/factor_catalog.py` [core/skill_runtime/factor_catalog.py:1-190](), `core/skill_runtime/standard_financial_apis.py` [core/skill_runtime/standard_financial_apis.py:34-87](), `core/skill_runtime/__init__.py` [core/skill_runtime/__init__.py:1-24]().

---

## 2. Standard Financial APIs and Data Access

To ensure deterministic financial calculations, `core/skill_runtime/standard_financial_apis.py` implements robust parsing and normalization wrappers. 

### Key Functions
- `_resolve_security_query_to_symbol(query: str)`: Normalizes ticker prefixes (`SH`, `SZ`, `BJ`) or performs fuzzy name matching against the `stock_basic_info` MongoDB collection to prevent LLM hallucination of stock codes [core/skill_runtime/standard_financial_apis.py:45-87]().
- **Financial Trend and Stability Calculators**: Functions like `get_cashflow_quality_deep` [core/tools/implementations/fundamentals/cashflow_enhancement.py:102-141]() leverage underlying period queries to compute metrics such as Free Cash Flow (FCF) yield, OCF-to-net-profit ratios, stability scores (0–100), and deterioration warning flags without relying on unconstrained LLM arithmetic.

```mermaid
graph TD
    Q[ClientQuery] --> RS["_resolve_security_query_to_symbol"]
    RS -->|MatchedCode| DB[("stock_basic_info / Financial Collections")]
    DB -->|RawRecords| ND["_dedupe_by_year / Normalizers"]
    ND --> FA["Financial Analytics Functions"]
    FA -->|JSON Response| AG[Agent Consumer]

    style Q fill:#none,stroke:#333,stroke-width:2px
    style RS fill:#none,stroke:#333,stroke-width:2px
    style DB fill:#none,stroke:#333,stroke-width:2px
    style ND fill:#none,stroke:#333,stroke-width:2px
    style FA fill:#none,stroke:#333,stroke-width:2px
    style AG fill:#none,stroke:#333,stroke-width:2px
```

*Diagram 2: Standard Financial API Resolution and Dataflow Architecture.*

Sources: `core/skill_runtime/standard_financial_apis.py` [core/skill_runtime/standard_financial_apis.py:34-87](), `core/tools/implementations/fundamentals/cashflow_enhancement.py` [core/tools/implementations/fundamentals/cashflow_enhancement.py:81-141]().

---

## 3. Skills Package Layout and Executors (`core/skills` & `skills/`)

External and custom agent capabilities reside under the `skills/` directory as self-contained packages containing metadata (`SKILL.md`) and executable scripts (`scripts/fetch_data.py`).

### Skill Implementation Types
As defined in frontend types and backend schema models, skills support multiple implementation protocols [frontend/src/api/skills.ts:20-37]():
1. **Python**: Executed via `ScriptSkillExecutor`, invoking local module functions or shell scripts with mapped arguments.
2. **HTTP**: Invokes remote REST endpoints using parameter templates and auth headers.
3. **MCP (Model Context Protocol)**: Connects to external MCP servers and tool registries.

### Argument Translation (`_kwargs_to_cli_args`)
When executing python-based script skills, dictionary keyword arguments are automatically translated into command-line arguments. Positional queries (`query`, `question`, `q`, `input`) are prioritized as leading arguments, while remaining keyword parameters are formatted as `--name value` flags [app/routers/skills.py:164-211]().

Sources: `app/routers/skills.py` [app/routers/skills.py:164-211](), `frontend/src/api/skills.ts` [frontend/src/api/skills.ts:20-37](), `skills/ifind-repilot-finance-data-search/scripts/fetch_data.py` [skills/ifind-repilot-finance-data-search/scripts/fetch_data.py:54-97]().

---

## 4. Skill Generation Service and REST API

The skill generation subsystem (`app/services/skill_generation_service.py` and `app/routers/skills.py`) allows users to generate, test, and register custom skills dynamically using a multi-LLM workflow.

### Service Architecture
- **Reasoning LLM**: Handles requirement analysis, definition spec generation, and clarification conversations (`RequirementAnalyzer`) [app/services/skill_generation_service.py:55-80]().
- **Coding LLM**: Generates script implementations, validates constraints, and executes judgment scoring (`IterationController`) [app/services/skill_generation_service.py:85-92]().
- **Capability Index Search**: Queries the Qdrant vector store via `CapabilityIndexService` to retrieve relevant built-in or MCP tools (top-k = 12) during skill synthesis [app/services/skill_generation_service.py:125-163]().

### REST Endpoints Summary
Managed through FastAPI routers under `/api/skills` [app/routers/skills.py:37]():
- `POST /api/skills/`: Create or update custom skill records.
- `POST /api/skills/import-md`: Import skills from `SKILL.md` string payloads.
- `POST /api/skills/import-url`: Fetch and parse remote raw Markdown specs.
- `POST /api/skills/toggle`: Enable or disable tool function calling (`fc_enabled`) for individual skills.

Sources: `app/services/skill_generation_service.py` [app/services/skill_generation_service.py:48-163](), `app/routers/skills.py` [app/routers/skills.py:1-213]().

---

# Page: Memory and Knowledge Systems

# Memory and Knowledge Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/project_memory.py](app/models/project_memory.py)
- [app/routers/knowledge.py](app/routers/knowledge.py)
- [app/services/project_memory_defaults.py](app/services/project_memory_defaults.py)
- [app/services/project_memory_service.py](app/services/project_memory_service.py)
- [core/assistant/lexicon.py](core/assistant/lexicon.py)
- [core/knowledge/financial_knowledge_manager.py](core/knowledge/financial_knowledge_manager.py)
- [core/knowledge/user_manual_manager.py](core/knowledge/user_manual_manager.py)
- [core/tools/implementations/agent_builder/__init__.py](core/tools/implementations/agent_builder/__init__.py)
- [core/tools/implementations/assistant_ops/manual_reader.py](core/tools/implementations/assistant_ops/manual_reader.py)
- [core/tools/implementations/skill_builder/__init__.py](core/tools/implementations/skill_builder/__init__.py)
- [tests/core/agents/test_manager_memory.py](tests/core/agents/test_manager_memory.py)
- [tests/core/agents/test_researcher_memory.py](tests/core/agents/test_researcher_memory.py)
- [tests/core/skill_runtime/test_a_share_public_runtime_access.py](tests/core/skill_runtime/test_a_share_public_runtime_access.py)
- [tests/core/skill_runtime/test_standard_financial_apis.py](tests/core/skill_runtime/test_standard_financial_apis.py)
- [tests/scripts/test_validate_agent_workshop_l6_forward_consumption_loop.py](tests/scripts/test_validate_agent_workshop_l6_forward_consumption_loop.py)
- [tests/scripts/test_validate_agent_workshop_production_review_project_memory_loop.py](tests/scripts/test_validate_agent_workshop_production_review_project_memory_loop.py)
- [tests/scripts/test_validate_agent_workshop_prompt_template_project_memory_loop.py](tests/scripts/test_validate_agent_workshop_prompt_template_project_memory_loop.py)
- [tests/scripts/test_validate_manager_memory_runtime.py](tests/scripts/test_validate_manager_memory_runtime.py)
- [tests/scripts/test_validate_mem0_cutover_routing.py](tests/scripts/test_validate_mem0_cutover_routing.py)
- [tests/scripts/test_validate_memory_consumption_loops.py](tests/scripts/test_validate_memory_consumption_loops.py)
- [tests/scripts/test_validate_project_memory_l4_loop.py](tests/scripts/test_validate_project_memory_l4_loop.py)
- [tests/services/test_project_memory_service.py](tests/services/test_project_memory_service.py)
- [tests/services/test_workflow_growth_memory_bridge.py](tests/services/test_workflow_growth_memory_bridge.py)
- [tests/unit/app/test_im_topic_digest_service.py](tests/unit/app/test_im_topic_digest_service.py)
- [tests/unit/test_assistant_quality.py](tests/unit/test_assistant_quality.py)

</details>



## Purpose and Scope
This page details the implementation of memory and knowledge management subsystems within `TradingAgents-CN`. The architecture combines vector stores (Chroma, Qdrant, MongoDB) via abstraction managers (`VectorStoreManager`), mem0-style semantic memory for agent growth and context retrieval, structured project memory (`ProjectMemoryService`), financial domain RAG (`FinancialKnowledgeManager`), and user manual semantic search (`UserManualManager`). These systems support multi-agent continuity, dynamic context injection, and precise tool-assisted documentation queries.

---

## 1. Vector Stores and Low-Level Memory Backends
The low-level memory layer abstracts vector database operations, enabling seamless switching between backends such as Qdrant, Chroma, and MongoDB. The infrastructure relies on collection management routines in `core/memory/memory_manager.py` and data structures defined in `core/memory/models.py`.

* **VectorStoreManager**: Manages vector collections, handling collection creation, vector dimension configuration, and persistence.
* **EmbeddingManager**: Interacts with LLM embedding providers to vectorize text inputs (`core/knowledge/financial_knowledge_manager.py:139-143`).
* **StoreResult**: Standardizes storage operation outcomes across mem0 integration layers (`tests/services/test_workflow_growth_memory_bridge.py:6-6`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        VS[VectorStoreManager] -->|get_or_create_collection| QC[QdrantCollection]
        EM[EmbeddingManager] -->|get_embedding| VS
        MS[MemoryService] -->|store/search| VS
    end
    subgraph "Natural Language Space"
        NLQ["Natural Language Text"] --> EM
    end

    style VS fill:#none,stroke:#000,stroke-width:2px
    style EM fill:#none,stroke:#000,stroke-width:2px
    style QC fill:#none,stroke:#000,stroke-width:2px
```
*Sources: `core/knowledge/financial_knowledge_manager.py:136-157`*, `[tests/services/test_workflow_growth_memory_bridge.py:54-62]()`

---

## 2. Financial Knowledge Manager and RAG
The `FinancialKnowledgeManager` singleton (`core/knowledge/financial_knowledge_manager.py:106-131`) provides domain-specific knowledge storage and semantic retrieval for Retrieval-Augmented Generation (RAG). It targets the `knowledge_finance` Qdrant collection (`core/knowledge/financial_knowledge_manager.py:25-25`).

### Key Classes and Operations
* `KnowledgeDocument`: Defines structured knowledge payloads including `id`, `category`, `title`, `content`, `tags`, and `priority` (`core/knowledge/financial_knowledge_manager.py:33-80`).
* `KnowledgeSnippet`: Represents formatted search return units containing similarity scores and metadata (`core/knowledge/financial_knowledge_manager.py:83-104`).
* `FinancialKnowledgeManager.add_knowledge()`: Idempotently upserts documents by deterministically mapping string IDs to UUIDv5 points (`core/knowledge/financial_knowledge_manager.py:167-208`).
* API Endpoints (`app/routers/knowledge.py`): Exposes REST routes under `/api/knowledge` for statistics (`/stats`), semantic search (`/search`), document addition (`/documents`), and batch initialization (`/init`) (`[app/routers/knowledge.py:19-212]()`).

```mermaid
graph TD
    API["router(/api/knowledge)"] -->|search_knowledge| FKM[FinancialKnowledgeManager]
    FKM -->|get_embedding| EM[EmbeddingManager]
    FKM -->|vector search| VSM[VectorStoreManager]
    VSM -->|query| QDR["Qdrant(knowledge_finance)"]

    style API fill:#none,stroke:#000,stroke-width:2px
    style FKM fill:#none,stroke:#000,stroke-width:2px
    style VSM fill:#none,stroke:#000,stroke-width:2px
```
*Sources: `core/knowledge/financial_knowledge_manager.py:1-227`*, `[app/routers/knowledge.py:1-230]()`

---

## 3. User Manual Vector Index Manager
To resolve natural language queries regarding system operations, configuration, and troubleshooting without overloading system prompts, the platform uses `UserManualManager` (`core/knowledge/user_manual_manager.py:1-12`).

### Implementation Details
* **Markdown Parsing**: `_split_markdown_sections` segments documentation into hierarchical blocks using 1-4 level Markdown headings (`core/knowledge/user_manual_manager.py:167-217`).
* **Environment-Aware Resolution**: Supports dual modes, prioritizing `jdyun-user-manual-v3.0.md` under `JDYUN_MODE=true` and standard `user-manual-v3.0.md` otherwise (`[core/tools/implementations/assistant_ops/manual_reader.py:22-55]`, `core/knowledge/user_manual_manager.py:98-164`).
* **Tool Integration**: The `@tool` registered function `read_user_manual_section` allows conversational assistant agents to perform fuzzy/fragment-based section lookups (`[core/tools/implementations/assistant_ops/manual_reader.py:159-178]()`).

```mermaid
graph TD
    UserReq["User Natural Language Question"] --> Tool[read_user_manual_section]
    Tool -->|fuzzy match/search| UMM[UserManualManager]
    UMM -->|split sections| MD["user-manual-v3.0.md / jdyun-user-manual-v3.0.md"]
    UMM -->|vector query| VSM2[VectorStoreManager(user_manual_v3)]

    style Tool fill:#none,stroke:#000,stroke-width:2px
    style UMM fill:#none,stroke:#000,stroke-width:2px
    style VSM2 fill:#none,stroke:#000,stroke-width:2px
```
*Sources: `core/knowledge/user_manual_manager.py:1-217`*, `[core/tools/implementations/assistant_ops/manual_reader.py:1-178]()`

---

## 4. Project Memory Service and Defaults
`ProjectMemoryService` (`app/services/project_memory_service.py:35-179`) manages long-term project rules, governance constraints, output rules, and research templates stored in the `project_memory_items` MongoDB collection (`app/services/project_memory_service.py:18-18`).

### Core Methods
* `upsert_item()`: Creates or updates policy directives with priority sorting (`app/services/project_memory_service.py:40-78`).
* `build_prompt_block()`: Aggregates active memory records into a structured Markdown prompt block injected into agent system contexts (`app/services/project_memory_service.py:97-133`).
* `seed_default_items()`: Idempotently populates baseline project rules from `app/services/project_memory_defaults.py` (`app/services/project_memory_service.py:135-157`, `[tests/services/test_project_memory_service.py:146-158]()`).

```mermaid
graph TD
    Seed[seed_default_items] --> Defs[project_memory_defaults.py]
    Defs --> Upsert[ProjectMemoryService.upsert_item]
    Upsert --> Mongo[MongoDB(project_memory_items)]
    Mongo --> BPB[ProjectMemoryService.build_prompt_block]
    BPB --> LLM[Agent System Prompt Context]

    style Upsert fill:#none,stroke:#000,stroke-width:2px
    style Mongo fill:#none,stroke:#000,stroke-width:2px
    style BPB fill:#none,stroke:#000,stroke-width:2px
```
*Sources: `app/services/project_memory_service.py:1-179`*, `[tests/services/test_project_memory_service.py:90-158]()`

---

## 5. Agent Growth Memory Loops and Bridging
Agent growth memory bridges task execution outcomes, workflow reviews, and mem0 long-term storage pools. `WorkflowGrowthService` coordinates agent learning loops and explicit human-in-the-loop approvals (`tests/services/test_workflow_growth_memory_bridge.py:1-182`).

### Memory Lifecycle and Bridging Flow
1. **Extraction**: Completed unified analysis tasks or trade reviews generate growth candidates stored with status `PENDING` (`[tests/services/test_workflow_growth_memory_bridge.py:74-93]()`).
2. **Approval**: `approve_memory_item()` updates the internal collection status to `APPROVED` and bridges the insight into mem0 via `get_memory_service()` (`[tests/services/test_workflow_growth_memory_bridge.py:74-112]()`).
3. **Recall Context**: `build_recall_context()` aggregates approved patterns and research assets across scopes (`GrowthMemoryScope.PATTERN`, `GrowthMemoryScope.RESEARCH_ASSET`) for downstream agents (`[tests/services/test_workflow_growth_memory_bridge.py:153-182]()`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        WGS[WorkflowGrowthService] -->|approve_memory_item| GCol[GrowthMemoryCollection]
        WGS -->|get_memory_service| M0[Mem0MemoryService]
        WGS -->|build_recall_context| Context[Agent Recall Context]
    end
    subgraph "Execution Flow"
        Task[UnifiedAnalysisTask] -->|extract insights| WGS
        User[Human Reviewer] -->|approve| WGS
    end

    style WGS fill:#none,stroke:#000,stroke-width:2px
    style M0 fill:#none,stroke:#000,stroke-width:2px
    style GCol fill:#none,stroke:#000,stroke-width:2px
```
*Sources: `[tests/services/test_workflow_growth_memory_bridge.py:1-182]()`*, `[core/agents/test_manager_memory.py:72-107]()`

---

# Page: MCP, Gateway and Embedded Nanobot

# MCP, Gateway and Embedded Nanobot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/notification.py](app/models/notification.py)
- [app/services/channel_notifier.py](app/services/channel_notifier.py)
- [app/services/notifications_service.py](app/services/notifications_service.py)
- [core/gateway/adapters/qq_ws.py](core/gateway/adapters/qq_ws.py)
- [core/gateway/router.py](core/gateway/router.py)
- [core/mcp/__init__.py](core/mcp/__init__.py)
- [core/mcp/__main__.py](core/mcp/__main__.py)
- [core/mcp/server.py](core/mcp/server.py)
- [core/skill_runtime/project_access.py](core/skill_runtime/project_access.py)
- [core/skills/__init__.py](core/skills/__init__.py)
- [core/skills/executor.py](core/skills/executor.py)
- [core/skills/models.py](core/skills/models.py)
- [core/tools/external/recon_tools.py](core/tools/external/recon_tools.py)
- [core/tools/external/sandbox_runner.py](core/tools/external/sandbox_runner.py)
- [core/tools/implementations/assistant_ops/analysis_trigger.py](core/tools/implementations/assistant_ops/analysis_trigger.py)
- [core/tools/implementations/assistant_ops/position_analysis.py](core/tools/implementations/assistant_ops/position_analysis.py)
- [core/tools/mcp/__init__.py](core/tools/mcp/__init__.py)
- [core/tools/mcp/client_manager.py](core/tools/mcp/client_manager.py)
- [tests/core/tools/implementations/test_nanobot_agent_builder_tools.py](tests/core/tools/implementations/test_nanobot_agent_builder_tools.py)

</details>



## 1. Overview and Scope

This page documents the integration subsystems of TradingAgents-CN, covering the Model Context Protocol (MCP) server implementation (`core/mcp/server.py`), the asynchronous MCP client manager (`core/tools/mcp/client_manager.py`), external tool sandboxing and reconnaissance (`core/tools/external/sandbox_runner.py`, `core/tools/external/recon_tools.py`), the instant messaging (IM) gateway router and adapters (`core/gateway/router.py`, `core/gateway/adapters/qq_ws.py`), the notification platform (`app/services/notifications_service.py`, `app/services/channel_notifier.py`), and the embedded nanobot agent builder framework.

Sources: `core/mcp/server.py:1-51` [core/mcp/server.py:1-51](), `core/gateway/router.py:1-35` [core/gateway/router.py:1-35](), `app/services/notifications_service.py:1-25` [app/services/notifications_service.py:1-25]()

---

## 2. Model Context Protocol (MCP) Server and Client Manager

### MCP Server (`core/mcp/server.py`)
The MCP server leverages `fastmcp` to expose platform capabilities as remote MCP tools. Optional API key authentication is supported via `AuthSettings` and `mcp_auth` when `MCP_AUTH_ENABLED` is true.
- Tools exposed:
  - `analyze_stock`: Triggers asynchronous or blocking multi-agent stock analysis (`core/mcp/server.py:77-137`) [core/mcp/server.py:77-137]().
  - `get_report`: Queries analysis reports by `task_id` or `symbol` (`core/mcp/server.py:144-205`) [core/mcp/server.py:144-205]().
  - `chat_with_assistant`, `list_workflows`, `screen_stocks`, and `get_market_overview` (`core/mcp/server.py:1-13`) [core/mcp/server.py:1-13]().

### MCP Client Manager (`core/tools/mcp/client_manager.py`)
`MCPClientManager` is a thread-safe singleton that runs a dedicated background `asyncio` event loop in thread `mcp-event-loop` (`core/tools/mcp/client_manager.py:18-49`) [core/tools/mcp/client_manager.py:18-49](). It bridges synchronous agent execution with asynchronous MCP servers across three transport protocols:
- Server-Sent Events (`sse_client`) (`core/tools/mcp/client_manager.py:73-81`) [core/tools/mcp/client_manager.py:73-81]().
- Streamable HTTP (`streamablehttp_client`) (`core/tools/mcp/client_manager.py:82-90`) [core/tools/mcp/client_manager.py:82-90]().
- Standard IO (`stdio_client` with `StdioServerParameters`) (`core/tools/mcp/client_manager.py:91-102`) [core/tools/mcp/client_manager.py:91-102]().

Key methods include `discover_tools()`, `call_tool()`, and `test_connection()` (`core/tools/mcp/client_manager.py:111-180`) [core/tools/mcp/client_manager.py:111-180]().

```mermaid
title "MCP Server and Client Architecture"
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["External MCP Client"] -->| "JSON-RPC / Tool Calls" | B["FastMCP Server (core/mcp/server.py)"]
        C["Agent Workflow Engine"] -->| "Call Remote MCP Tools" | D["MCPClientManager (core/tools/mcp/client_manager.py)"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> E["analyze_stock()"]
        B --> F["get_report()"]
        D --> G["_with_session()"]
        G --> H["sse_client() / streamablehttp_client() / stdio_client()"]
        H --> I["ClientSession"]
    end
```
Sources: `core/mcp/server.py:1-51` [core/mcp/server.py:1-51](), `core/tools/mcp/client_manager.py:18-106` [core/tools/mcp/client_manager.py:18-106]()

---

## 3. External Tools and Sandbox Runner

### Sandbox Execution (`core/tools/external/sandbox_runner.py`)
`SandboxRunner` executes generated Python code inside isolated child subprocesses to protect the main process (`core/tools/external/sandbox_runner.py:32-37`) [core/tools/external/sandbox_runner.py:32-37]().
- Features: 30-second default timeout, environment variable python executable resolution (`resolve_python_executable`), stripping forbidden decorators (`@tool`, `@register_tool`) and imports (`core/tools.base`, `langchain_core.tools`), and capturing `stdout`, `stderr`, and execution return values (`core/tools/external/sandbox_runner.py:39-92`) [core/tools/external/sandbox_runner.py:39-92]().
- `run_diagnostic_script()` executes temporary diagnostic scripts during skill generation to verify data schemas (`core/tools/external/sandbox_runner.py:94-135`) [core/tools/external/sandbox_runner.py:94-135]().

### Reconnaissance Layer (`core/tools/external/recon_tools.py`)
Provides read-only probe utilities wrapped for LLM function calling:
- `list_available_collections()` (`core/tools/external/recon_tools.py:26-31`) [core/tools/external/recon_tools.py:26-31]().
- `inspect_collection_schema()` (`core/tools/external/recon_tools.py:38-47`) [core/tools/external/recon_tools.py:38-47]().
- `check_field_coverage()` (`core/tools/external/recon_tools.py:54-66`) [core/tools/external/recon_tools.py:54-66]().
- `inspect_symbol_sample()` (`core/tools/external/recon_tools.py:73-83`) [core/tools/external/recon_tools.py:73-83]().
- `describe_runtime_helper()` & `list_runtime_functions()` (`core/tools/external/recon_tools.py:90-148`) [core/tools/external/recon_tools.py:90-148]().

```mermaid
title "Sandbox and Reconnaissance Dataflow"
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        J["Skill Code Generation"] -->| "Raw Python Code" | K["SandboxRunner.run() (core/tools/external/sandbox_runner.py)"]
        L["Schema Exploration"] -->| "Query Collections" | M["Recon Tools (core/tools/external/recon_tools.py)"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        K --> N["_strip_decorators_and_imports()"]
        N --> O["_build_runner_script()"]
        O --> P["_execute_in_subprocess()"]
        M --> Q["inspect_stock_collection_schema()"]
        M --> R["query_stock_collection()"]
    end
```
Sources: `core/tools/external/sandbox_runner.py:32-92` [core/tools/external/sandbox_runner.py:32-92](), `core/tools/external/recon_tools.py:26-116` [core/tools/external/recon_tools.py:26-116]()

---

## 4. Gateway Routers and IM Adapters

### Gateway Router (`core/gateway/router.py`)
`GatewayRouter` acts as the central routing singleton for incoming instant messaging (IM) webhooks and WebSocket events (`core/gateway/router.py:28-35`) [core/gateway/router.py:28-35]().
- `handle_webhook()` validates signatures, parses raw webhook requests into `GatewayMessage` objects via the platform adapter, handles slash commands (`_handle_command`), resolves user identity (`_resolve_user`), invokes `IntelligentAssistantService` (`chat_with_assistant`), and dispatches replies via `adapter.send_response()` (`core/gateway/router.py:57-116`) [core/gateway/router.py:57-116]().
- Sets current IM channel context via `set_current_im_channel()` to allow background asynchronous analysis tasks to push completion notices back to the originating chat session (`core/gateway/router.py:150-164`) [core/gateway/router.py:150-164]().

### QQ WebSocket Client (`core/gateway/adapters/qq_ws.py`)
`QQWebSocketClient` maintains a persistent WebSocket connection to the QQ Bot gateway without requiring a public IP address (`core/gateway/adapters/qq_ws.py:3-10`) [core/gateway/adapters/qq_ws.py:3-10]().
- Manages OAuth access tokens (`_ensure_access_token`) (`core/gateway/adapters/qq_ws.py:76-92`) [core/gateway/adapters/qq_ws.py:76-92]().
- Handles OP codes (`OP_HELLO`, `OP_IDENTIFY`, `OP_HEARTBEAT`, `OP_DISPATCH`) and exponential backoff reconnection loops (`core/gateway/adapters/qq_ws.py:27-134`) [core/gateway/adapters/qq_ws.py:27-134]().

Sources: `core/gateway/router.py:28-116` [core/gateway/router.py:28-116](), `core/gateway/adapters/qq_ws.py:42-134` [core/gateway/adapters/qq_ws.py:42-134]()

---

## 5. Notification Platform and Channel Dispatch

### Notifications Service (`app/services/notifications_service.py`)
`NotificationsService` manages notification persistence in the MongoDB `notifications` collection (`app/services/notifications_service.py:19-25`) [app/services/notifications_service.py:19-25]().
- `create_and_publish()` inserts notification documents, triggers real-time delivery over WebSockets (`websocket_notifications`), dispatches asynchronous alerts via `ChannelNotifier`, and executes retention cleanup policies (`app/services/notifications_service.py:34-115`) [app/services/notifications_service.py:34-115]().
- Provides helper APIs for unread counts, pagination listing, and marking items as read (`app/services/notifications_service.py:117-156`) [app/services/notifications_service.py:117-156]().

### Channel Notifier (`app/services/channel_notifier.py`)
`ChannelNotifier` handles multi-channel notification dispatching (`app/services/channel_notifier.py:25-27`) [app/services/channel_notifier.py:25-27]().
- Reads user channel configurations from MongoDB `user_channel_configs` (`app/services/channel_notifier.py:32-38`) [app/services/channel_notifier.py:32-38]().
- Filters channels by active status and event type subscription (`app/services/channel_notifier.py:120-127`) [app/services/channel_notifier.py:120-127]().
- Performs concurrent `fire-and-forget` dispatches (`_send_one`) to Webhook-based platforms (Feishu, DingTalk, WeChat Work), SMTP email (`_send_email`), and active IM channels (`_send_im_notification` via `GatewayRouter`) (`app/services/channel_notifier.py:88-170`) [app/services/channel_notifier.py:88-170]().

Sources: `app/services/notifications_service.py:19-156` [app/services/notifications_service.py:19-156](), `app/services/channel_notifier.py:25-170` [app/services/channel_notifier.py:25-170]()

---

## 6. Embedded Nanobot Agent Builder

The embedded nanobot agent builder framework provides programmatic tooling to scaffold, inspect, and validate custom runtime agents and workshop versions. 

Key test suites and tool modules (such as `tests/core/tools/implementations/test_nanobot_agent_builder_tools.py`) exercise functions covering:
- Requirement intake and gap analysis (`prepare_agent_requirement_intake`, `analyze_agent_workshop_gaps`) (`tests/core/tools/implementations/test_nanobot_agent_builder_tools.py:33-37`) [tests/core/tools/implementations/test_nanobot_agent_builder_tools.py:33-37]().
- Draft creation, tooling plan generation, and candidate validation (`create_or_update_agent_workshop_draft`, `generate_agent_workshop_tooling_plan`, `bind_agent_tools_and_validate_candidate`) (`tests/core/tools/implementations/test_nanobot_agent_builder_tools.py:14-22`) [tests/core/tools/implementations/test_nanobot_agent_builder_tools.py:14-22]().
- Prompt template tuning, runtime agent config registration, and real-data testing (`run_agent_workshop_real_data_test`, `publish_agent_workshop_version`) (`tests/core/tools/implementations/test_nanobot_agent_builder_tools.py:31-41`) [tests/core/tools/implementations/test_nanobot_agent_builder_tools.py:31-41]().

Sources: `tests/core/tools/implementations/test_nanobot_agent_builder_tools.py:1-43` [tests/core/tools/implementations/test_nanobot_agent_builder_tools.py:1-43]()

---

# Page: Portfolio, Trading and Screening

# Portfolio, Trading and Screening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/views/Portfolio/components/AccountCard.vue](frontend/src/views/Portfolio/components/AccountCard.vue)
- [frontend/src/views/Portfolio/components/AnalysisHistoryDialog.vue](frontend/src/views/Portfolio/components/AnalysisHistoryDialog.vue)
- [frontend/src/views/Portfolio/components/AnalysisResultDialog.vue](frontend/src/views/Portfolio/components/AnalysisResultDialog.vue)
- [frontend/src/views/Portfolio/components/CurrencyAccount.vue](frontend/src/views/Portfolio/components/CurrencyAccount.vue)
- [frontend/src/views/Portfolio/components/HistoryPositionsDialog.vue](frontend/src/views/Portfolio/components/HistoryPositionsDialog.vue)
- [frontend/src/views/Portfolio/components/PositionAnalysisDetailDialog.vue](frontend/src/views/Portfolio/components/PositionAnalysisDetailDialog.vue)
- [frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue](frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue)
- [frontend/src/views/Portfolio/components/PositionAnalysisHistoryDialog.vue](frontend/src/views/Portfolio/components/PositionAnalysisHistoryDialog.vue)
- [frontend/src/views/Portfolio/components/PositionChangesDialog.vue](frontend/src/views/Portfolio/components/PositionChangesDialog.vue)
- [frontend/src/views/Portfolio/components/PositionDetailsDialog.vue](frontend/src/views/Portfolio/components/PositionDetailsDialog.vue)
- [frontend/src/views/Portfolio/components/StockOperationHistoryDialog.vue](frontend/src/views/Portfolio/components/StockOperationHistoryDialog.vue)
- [frontend/src/views/TradeReview/components/NewReviewDialog.vue](frontend/src/views/TradeReview/components/NewReviewDialog.vue)
- [frontend/src/views/TradeReview/components/PositionReviewDialog.vue](frontend/src/views/TradeReview/components/PositionReviewDialog.vue)

</details>



This page provides a high-level overview of the portfolio tracking, paper trading, trade review, and stock screening features in TradingAgents-CN. These capabilities allow users to manage capital accounts, track open positions and historical trades, perform multi-dimensional AI-driven trade reviews, and execute factor-based stock screening. 

As a parent page, this section introduces the core architectural components and routes to detailed child pages for deeper technical reference.

---

## Portfolio and Paper Trading

The portfolio and paper trading subsystem manages capital accounts across currencies (such as CNY for A-shares), maintains position snapshots, tracks position changes, and initiates agent-driven position and portfolio risk analyses [frontend/src/views/Portfolio/components/AccountCard.vue:1-18](), [frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue:1-40](). Users can initialize funds, execute deposits and withdrawals, view detailed operation histories, and run AI health checks on their portfolios [frontend/src/views/Portfolio/components/StockOperationHistoryDialog.vue:1-42](), [frontend/src/views/Portfolio/components/AnalysisResultDialog.vue:1-35]().

For detailed implementation of the paper trading API, account and position data models, position analysis agents, and Portfolio Vue dialog components, see [Portfolio and Paper Trading](#18.1).

### Portfolio Management Component Flow

```mermaid
graph TD
  subgraph "UserInterface"
    A["AccountCard"] --> B["CurrencyAccount"]
    C["PositionAnalysisDialog"] --> D["PositionAnalysisDetailDialog"]
    E["StockOperationHistoryDialog"] --> F["PositionChangesDialog"]
  end
  subgraph "APIClientSpace"
    B --> G["portfolioApi"]
    D --> G
    F --> G
  end
  G --> H["FastAPIBackendEndpoints"]
  
  style A fill:#fff,stroke:#333,stroke-width:1px
  style C fill:#fff,stroke:#333,stroke-width:1px
  style E fill:#fff,stroke:#333,stroke-width:1px
  style G fill:#fff,stroke:#333,stroke-width:1px
  style H fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `frontend/src/views/Portfolio/components/AccountCard.vue:1-18`, `frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue:1-40`, `frontend/src/views/Portfolio/components/StockOperationHistoryDialog.vue:1-42`

---

## Trade Review

The trade review subsystem provides structured post-trade analysis across multiple evaluation dimensions: market timing, position sizing, emotional discipline, and return attribution [frontend/src/views/TradeReview/components/PositionReviewDialog.vue:1-38](). Users can select completed or active trades, link specific trading plans for execution consistency checks, and generate AI-driven review reports [frontend/src/views/TradeReview/components/NewReviewDialog.vue:1-20]().

For detailed coverage of `TradeReviewService`, specialized review agents, review managers, and TradeReview UI tables, see [Trade Review](#18.2).

### Trade Review Execution Flow

```mermaid
graph TD
  subgraph "FrontendViewSpace"
    A["NewReviewDialog"] --> B["PositionReviewDialog"]
  end
  subgraph "APIServiceSpace"
    B --> C["reviewApi"]
  end
  subgraph "BackendEngineSpace"
    C --> D["TradeReviewService"]
    D --> E["ReviewManagerV2"]
    E --> F["TimingAgent"]
    E --> G["PositionAgent"]
    E --> H["EmotionAgent"]
    E --> I["AttributionAgent"]
  end

  style A fill:#fff,stroke:#333,stroke-width:1px
  style B fill:#fff,stroke:#333,stroke-width:1px
  style C fill:#fff,stroke:#333,stroke-width:1px
  style D fill:#fff,stroke:#333,stroke-width:1px
  style E fill:#fff,stroke:#333,stroke-width:1px
  style F fill:#fff,stroke:#333,stroke-width:1px
  style G fill:#fff,stroke:#333,stroke-width:1px
  style H fill:#fff,stroke:#333,stroke-width:1px
  style I fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `frontend/src/views/TradeReview/components/PositionReviewDialog.vue:1-38`, `frontend/src/views/TradeReview/components/NewReviewDialog.vue:1-20`

---

## Stock Screening

Stock screening features enable users to filter equities and ETFs based on quantitative technical, fundamental, and custom factor expressions. The screening infrastructure integrates enhanced database services with factor registries to quickly narrow down investment universes.

For detailed information on enhanced/database screening services, factor registries, screening models, and the Screening user interface, see [Stock Screening](#18.3).

Sources: `core/` (conceptual reference)

---

## Backtesting and Valuation Deliverables

Quantitative validation is supported through dedicated backtesting modules and valuation model generators. These components allow strategies to be evaluated against historical market data and export structured Excel or specification deliverables for quantitative auditing.

For implementation details on core backtesting modules and valuation Excel/specification generators, see [Backtesting and Valuation Deliverables](#18.4).

Sources: `core/backtest/` (conceptual reference)

---

# Page: Portfolio and Paper Trading

# Portfolio and Paper Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/paper.py](app/routers/paper.py)
- [app/routers/stocks.py](app/routers/stocks.py)
- [app/services/data_sources/akshare_adapter.py](app/services/data_sources/akshare_adapter.py)
- [app/services/data_sources/baostock_adapter.py](app/services/data_sources/baostock_adapter.py)
- [app/services/quotes_service.py](app/services/quotes_service.py)
- [app/services/trading_calendar_service.py](app/services/trading_calendar_service.py)
- [core/agents/adapters/position/action_advisor.py](core/agents/adapters/position/action_advisor.py)
- [core/agents/adapters/position/action_advisor_v2.py](core/agents/adapters/position/action_advisor_v2.py)
- [core/agents/adapters/position/fundamental_analyst_v2.py](core/agents/adapters/position/fundamental_analyst_v2.py)
- [core/agents/adapters/position/risk_assessor.py](core/agents/adapters/position/risk_assessor.py)
- [core/agents/adapters/position/risk_assessor_v2.py](core/agents/adapters/position/risk_assessor_v2.py)
- [core/agents/adapters/position/technical_analyst_v2.py](core/agents/adapters/position/technical_analyst_v2.py)
- [core/agents/adapters/risk_manager_v2.py](core/agents/adapters/risk_manager_v2.py)
- [frontend/src/utils/market.ts](frontend/src/utils/market.ts)
- [frontend/src/views/Portfolio/components/AccountCard.vue](frontend/src/views/Portfolio/components/AccountCard.vue)
- [frontend/src/views/Portfolio/components/AnalysisHistoryDialog.vue](frontend/src/views/Portfolio/components/AnalysisHistoryDialog.vue)
- [frontend/src/views/Portfolio/components/AnalysisResultDialog.vue](frontend/src/views/Portfolio/components/AnalysisResultDialog.vue)
- [frontend/src/views/Portfolio/components/CurrencyAccount.vue](frontend/src/views/Portfolio/components/CurrencyAccount.vue)
- [frontend/src/views/Portfolio/components/HistoryPositionsDialog.vue](frontend/src/views/Portfolio/components/HistoryPositionsDialog.vue)
- [frontend/src/views/Portfolio/components/PositionAnalysisDetailDialog.vue](frontend/src/views/Portfolio/components/PositionAnalysisDetailDialog.vue)
- [frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue](frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue)
- [frontend/src/views/Portfolio/components/PositionAnalysisHistoryDialog.vue](frontend/src/views/Portfolio/components/PositionAnalysisHistoryDialog.vue)
- [frontend/src/views/Portfolio/components/PositionChangesDialog.vue](frontend/src/views/Portfolio/components/PositionChangesDialog.vue)
- [frontend/src/views/Portfolio/components/PositionDetailsDialog.vue](frontend/src/views/Portfolio/components/PositionDetailsDialog.vue)
- [frontend/src/views/Portfolio/components/StockOperationHistoryDialog.vue](frontend/src/views/Portfolio/components/StockOperationHistoryDialog.vue)
- [frontend/src/views/TradeReview/components/NewReviewDialog.vue](frontend/src/views/TradeReview/components/NewReviewDialog.vue)
- [frontend/src/views/TradeReview/components/PositionReviewDialog.vue](frontend/src/views/TradeReview/components/PositionReviewDialog.vue)
- [tradingagents/core/engine/phase_executors/data_collection.py](tradingagents/core/engine/phase_executors/data_collection.py)

</details>



## Purpose and Scope
This section covers the technical architecture and implementation details of the Portfolio management and Paper Trading subsystem within TradingAgents-CN. It encompasses the FastAPI paper trading backend (`app/routers/paper.py`), multi-currency cash accounts, commission rules, T+1 position enforcement, specialized position analysis agents (`FundamentalAnalystV2`, `TechnicalAnalystV2`, `RiskManagerV2`), and the Vue 3 frontend portfolio dialog components under `frontend/src/views/Portfolio/components/`.

Sources: [app/routers/paper.py:1-25](), [core/agents/adapters/position/fundamental_analyst_v2.py:1-45](), [frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue:1-40]()

---

## 1. Paper Trading API & Account Management

The paper trading backend is implemented in `app/routers/paper.py`. It provides endpoints for placing simulated orders, managing multi-currency cash accounts, calculating transaction commissions, and enforcing market-specific trading restrictions (such as T+1 holding rules).

### Account Initialization & Multi-Currency Support
Accounts are managed per user via MongoDB collection `paper_accounts`. The function `_get_or_create_account(user_id: str)` initializes multi-currency cash balances upon first access, conforming to `INITIAL_CASH_BY_MARKET`:
- **CNY (A-shares/ETFs)**: ¥1,000,000.0
- **HKD (Hong Kong Stocks)**: HK$1,000,000.0
- **USD (US Stocks)**: $100,000.0

Legacy single-currency scalar structures are dynamically migrated to multi-currency dictionaries during account retrieval.

```mermaid
graph TD
    Client["HTTP Client"] -->|POST /paper/order| Router["app/routers/paper.py"]
    Router -->|_get_or_create_account| MongoAcc["MongoDB: paper_accounts"]
    Router -->|_resolve_market_and_code| MarketDetector["_detect_market_and_code"]
    Router -->|_calculate_commission| RuleCheck["MongoDB: paper_market_rules"]
    Router -->|Execute Order| MongoPos["MongoDB: paper_positions"]
```
Sources: [app/routers/paper.py:19-150]()

### Commission Calculation and Market Rules
Transaction fees are determined dynamically via `_calculate_commission(market, side, amount, rules)`, incorporating market-specific parameters:
- **A-Shares / ETFs (CN)**: Configurable commission rate and minimum fees, plus stamp duty on sell orders.
- **Hong Kong Stocks (HK)**: Includes transaction levy, trading fee, and settlement fee components.
- **US Stocks (US)**: Includes SEC fee rates on sell orders.

Sources: [app/routers/paper.py:152-192]()

---

## 2. Position Analysis Agents

Position analysis utilizes specialized V2 agent adapters built on top of `ResearcherAgent` and `ManagerAgent` base classes. These agents evaluate user holdings and generate granular reports without issuing direct, actionable financial trade execution directives (maintaining regulatory compliance).

### Fundamental and Technical Analysts
- **`FundamentalAnalystV2`**: Defined in `core/agents/adapters/position/fundamental_analyst_v2.py`, this agent evaluates financial statement data, valuation levels (PE/PB/PEG), and industry standing. It dynamically retrieves templates via `_get_prompt_from_template` and injects variables such as ticker, market name, and current date.
- **`TechnicalAnalystV2`**: Defined in `core/agents/adapters/position/technical_analyst_v2.py`, this agent examines K-line structures, indicator states (MACD, KDJ, RSI), and support/resistance zones. It includes strict date guards for market data tool calls.

### Risk and Decision Assessment
- **`RiskManagerV2`**: Defined in `core/agents/adapters/risk_manager_v2.py`, this manager agent orchestrates multi-scenario risk debates (high-elasticity vs. defensive observations). It enforces strict JSON output schemas (`RiskAssessmentOutput`, `FinalTradeDecision`) where action orientations are limited to neutral, conservative, or optimistic perspectives ("乐观", "审慎", "中性") rather than raw buy/sell directives.

```mermaid
graph TD
    Trigger["Position Analysis Trigger"] -->|State Context| FundAnalyst["FundamentalAnalystV2<br/>core/agents/adapters/position/fundamental_analyst_v2.py"]
    Trigger -->|State Context| TechAnalyst["TechnicalAnalystV2<br/>core/agents/adapters/position/technical_analyst_v2.py"]
    FundAnalyst -->|Fundamental Report| RiskMgr["RiskManagerV2<br/>core/agents/adapters/risk_manager_v2.py"]
    TechAnalyst -->|Technical Report| RiskMgr
    RiskMgr -->|Schema Validation| Schema["RiskAssessmentOutput<br/>Pydantic Model"]
    Schema -->|Structured JSON| ResultStore["MongoDB: analysis_reports"]
```
Sources: [core/agents/adapters/position/fundamental_analyst_v2.py:1-125](), [core/agents/adapters/position/technical_analyst_v2.py:1-137](), [core/agents/adapters/risk_manager_v2.py:39-95]()

---

## 3. Portfolio Dialog Components (Frontend)

The Vue 3 frontend provides a modular suite of dialogs and cards under `frontend/src/views/Portfolio/components/` to handle account operations, position analysis, and transaction reviews.

### Key Components Catalog
- **`AccountCard.vue`**: Manages capital account summaries, supporting multi-currency deposits, withdrawals, and initial fund setup.
- **`PositionAnalysisDialog.vue`**: Configures and triggers single-stock or ETF position analysis workflows, allowing parameter tuning (target profit percentage, capital constraints) and real-time status tracking.
- **`PositionAnalysisDetailDialog.vue`**: Renders comprehensive position analysis reports including position snapshots, user views (`user_view`), research appendices, and Markdown-formatted conclusions.
- **`AnalysisResultDialog.vue`**: Displays aggregate portfolio health scores, concentration analyses (HHI index, top-N holding percentages), and AI-driven portfolio strengths and weaknesses.
- **`StockOperationHistoryDialog.vue`**: Tracks historical position changes, quantity shifts, price updates, and links to operation review reports.

Sources: [frontend/src/views/Portfolio/components/PositionAnalysisDetailDialog.vue:1-89](), [frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue:1-67](), [frontend/src/views/Portfolio/components/AccountCard.vue:1-41](), [frontend/src/views/Portfolio/components/AnalysisResultDialog.vue:1-55](), [frontend/src/views/Portfolio/components/StockOperationHistoryDialog.vue:1-43]()

---

## 4. End-to-End Data Flow

The lifecycle of a portfolio position analysis request spans from the Vue frontend UI through FastAPI routers down to MongoDB storage and agent execution.

```mermaid
graph TD
    UserUI["PositionAnalysisDialog.vue"] -->|HTTP POST| APIRouter["app/routers/paper.py"]
    APIRouter -->|Fetch Position State| MongoPos["MongoDB: paper_positions"]
    APIRouter -->|Trigger Workflow Engine| Engine["UnifiedAnalysisService"]
    Engine -->|Execute Agents| Agents["FundamentalAnalystV2 & TechnicalAnalystV2"]
    Agents -->|Synthesize Review| Manager["RiskManagerV2"]
    Manager -->|Persist Report| MongoRep["MongoDB: analysis_reports"]
    MongoRep -->|Stream / Polling Response| DetailUI["PositionAnalysisDetailDialog.vue"]
```
Sources: [frontend/src/views/Portfolio/components/PositionAnalysisDialog.vue:1-70](), [app/routers/paper.py:194-220](), [core/agents/adapters/risk_manager_v2.py:114-179]()

---

# Page: Trade Review

# Trade Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/services/trade_review_service.py](app/services/trade_review_service.py)
- [core/agents/adapters/position/technical_analyst.py](core/agents/adapters/position/technical_analyst.py)
- [core/agents/adapters/review/attribution_analyst.py](core/agents/adapters/review/attribution_analyst.py)
- [core/agents/adapters/review/attribution_analyst_v2.py](core/agents/adapters/review/attribution_analyst_v2.py)
- [core/agents/adapters/review/emotion_analyst.py](core/agents/adapters/review/emotion_analyst.py)
- [core/agents/adapters/review/emotion_analyst_v2.py](core/agents/adapters/review/emotion_analyst_v2.py)
- [core/agents/adapters/review/position_analyst.py](core/agents/adapters/review/position_analyst.py)
- [core/agents/adapters/review/position_analyst_v2.py](core/agents/adapters/review/position_analyst_v2.py)
- [core/agents/adapters/review/timing_analyst.py](core/agents/adapters/review/timing_analyst.py)
- [core/agents/adapters/review/timing_analyst_v2.py](core/agents/adapters/review/timing_analyst_v2.py)
- [core/tools/implementations/trade_review/trade_info.py](core/tools/implementations/trade_review/trade_info.py)
- [frontend/src/views/TradeReview/components/CaseLibraryTable.vue](frontend/src/views/TradeReview/components/CaseLibraryTable.vue)
- [frontend/src/views/TradeReview/components/HistoryPositionsTable.vue](frontend/src/views/TradeReview/components/HistoryPositionsTable.vue)
- [frontend/src/views/TradeReview/components/PositionChangesTable.vue](frontend/src/views/TradeReview/components/PositionChangesTable.vue)
- [frontend/src/views/TradeReview/components/PositionReviewHistoryTable.vue](frontend/src/views/TradeReview/components/PositionReviewHistoryTable.vue)
- [frontend/src/views/TradeReview/components/ReviewHistoryTable.vue](frontend/src/views/TradeReview/components/ReviewHistoryTable.vue)
- [frontend/src/views/TradeReview/components/ReviewableTradesTable.vue](frontend/src/views/TradeReview/components/ReviewableTradesTable.vue)

</details>



## Purpose and Scope

This section covers the **Trade Review** subsystem (`TradeReviewService`), review agents (`PositionAnalystV2`, `TimingAnalystV2`, `EmotionAnalystV2`, and `AttributionAnalystV2`), review manager pipelines, and the Vue frontend UI tables under `frontend/src/views/TradeReview/`. The trade review platform allows traders to ingest paper trading positions or historical closed trades, execute multi-agent reviews covering position control, timing, emotion, and attribution, persist structured lessons into the `mem0` memory database (under `MemoryScope.TRADE_PATTERN`), and manage records through dedicated Vue components.

---

## 1. Trade Review Backend Architecture and Service

The backend trade review service is orchestrated via `app/services/trade_review_service.py`. It coordinates trade log extraction, market snapshots, tool integrations (`core.tools.implementations.trade_review`), and LLM evaluation loops.

Feature toggles control execution behavior:
- `_use_template_prompts()`: Reads `USE_TEMPLATE_PROMPTS` to determine whether prompts should be fetched from the template client system [app/services/trade_review_service.py:18-27]().
- `_use_workflow_review()`: Reads `USE_STOCK_ENGINE` to determine whether the graph/workflow engine handles multi-dimensional review pipelines [app/services/trade_review_service.py:29-40]().

When a review concludes, `_store_trade_pattern_memory()` and `_reflect_trade_review_lesson()` extract core takeaways, weaknesses, and plan deviations, storing them as structured memory points via `core.memory.service` under `MemoryScope.TRADE_PATTERN` with `metadata.memory_kind = "trade_lesson"` [app/services/trade_review_service.py:76-180]().

```mermaid
title "Trade Review Data Flow & Memory Storage"
flowchart TD
    subgraph "Client / UI"
        A["Frontend UI Table"] -->|"/api/reviews/start"| B["TradeReviewService"]
    end
    subgraph "Backend Services [app/services/trade_review_service.py]"
        B --> C{"USE_STOCK_ENGINE Enabled?"}
        C -->|Yes| D["Workflow Engine / Graph"]
        C -->|No| E["Legacy Review Runner"]
        D --> F["Review Agents (v2)"]
        E --> F
    end
    subgraph "Review Agents"
        F --> G["PositionAnalystV2"]
        F --> H["TimingAnalystV2"]
        F --> I["EmotionAnalystV2"]
        F --> J["AttributionAnalystV2"]
    end
    subgraph "Memory & Persistence"
        F --> K["_store_trade_pattern_memory()"]
        F --> L["_reflect_trade_review_lesson()"]
        K --> M[("MongoDB / mem0: TRADE_PATTERN")]
        L --> M
    end
```

**Sources:** `app/services/trade_review_service.py`

---

## 2. Review Agents (Position, Timing, Emotion, Attribution)

The review agent framework uses `v2.0` adapters built on top of `ResearcherAgent` (`core.researcher.ResearcherAgent`) [core/agents/adapters/review/position_analyst_v2.py:10-26](). These agents incorporate specialized prompt construction, template injection, and strict constraints.

### 2.1 Position Analyst (`PositionAnalystV2`)
Evaluates initial positioning, position scaling rules, and single-stock capital caps [core/agents/adapters/review/position_analyst_v2.py:26-76](). It injects active trading plan rules (`trading_plan_section`) into the system prompt if a trading plan is associated with the trade [core/agents/adapters/review/position_analyst_v2.py:126-153]().

### 2.2 Timing Analyst (`TimingAnalystV2`)
Reviews entry and exit decisions against market data and technical signals [core/agents/adapters/review/timing_analyst_v2.py:28-80](). It restricts the LLM from outputting future price targets or execution orders, focusing strictly on evidence verification and discipline adherence [core/agents/adapters/review/timing_analyst_v2.py:110-125]().

### 2.3 Emotion Analyst (`EmotionAnalystV2`)
Analyzes psychological factors, FOMO chasing, panic selling, and greed-driven holding [core/agents/adapters/review/emotion_analyst_v2.py:28-79](). It requires `manual_required` review levels for specific compliance workflows [core/agents/adapters/review/emotion_analyst_v2.py:77]().

### 2.4 Attribution Analyst (`AttributionAnalystV2`)
Decomposes total return into Beta (market contribution), sector excess, and stock-specific Alpha to assess reproducibility versus random chance [core/agents/adapters/review/attribution_analyst_v2.py:28-79]().

```mermaid
title "Review Agent Class Hierarchy & Execution"
classDiagram
    class BaseAgent {
        +execute(state)
    }
    class ResearcherAgent {
        +researcher_type
        +_get_prompt_from_template()
    }
    class PositionAnalystV2 {
        +metadata: AgentMetadata
        +_build_system_prompt()
        +_build_user_prompt()
    }
    class TimingAnalystV2 {
        +metadata: AgentMetadata
        +_build_system_prompt()
        +_build_user_prompt()
    }
    class EmotionAnalystV2 {
        +metadata: AgentMetadata
        +_build_system_prompt()
        +_build_user_prompt()
    }
    class AttributionAnalystV2 {
        +metadata: AgentMetadata
        +_build_system_prompt()
        +_build_user_prompt()
    }

    BaseAgent <|-- ResearcherAgent
    ResearcherAgent <|-- PositionAnalystV2
    ResearcherAgent <|-- TimingAnalystV2
    ResearcherAgent <|-- EmotionAnalystV2
    ResearcherAgent <|-- AttributionAnalystV2
```

**Sources:** `core/agents/adapters/review/position_analyst_v2.py`, `core/agents/adapters/review/timing_analyst_v2.py`, `core/agents/adapters/review/emotion_analyst_v2.py`, `core/agents/adapters/review/attribution_analyst_v2.py`

---

## 3. Review Manager and Workflow Coordination

The review manager coordinates the multi-agent graph, aggregating outputs from the four review analysts into a cohesive report manifest. 

```mermaid
title "Review Manager Coordination Flow"
flowchart LR
    subgraph "Input State"
        A["Trade Records & Snapshot"]
    end
    subgraph "Parallel Review Execution"
        A --> B1["PositionAnalystV2"]
        A --> B2["TimingAnalystV2"]
        A --> B3["EmotionAnalystV2"]
        A --> B4["AttributionAnalystV2"]
    end
    subgraph "Synthesis & Persistence"
        B1 --> C["ReviewManagerV2 / Synthesizer"]
        B2 --> C
        B3 --> C
        B4 --> C
        C --> D["AITradeReview Report"]
        D --> E["MongoDB Persistence"]
    end
```

**Sources:** `app/services/trade_review_service.py`, `core/agents/adapters/review/position_analyst_v2.py`

---

## 4. Trade Review UI Tables and Components

The Vue 3 frontend under `frontend/src/views/TradeReview/` provides specialized data tables for managing reviewable trades, history, historical positions, and case libraries.

| Component File Path | Primary Role & Features |
| :--- | :--- |
| `frontend/src/views/TradeReview/components/ReviewableTradesTable.vue` | Lists active and closed paper trades eligible for review; provides triggers for starting reviews or viewing reports [frontend/src/views/TradeReview/components/ReviewableTradesTable.vue:1-97](). |
| `frontend/src/views/TradeReview/components/ReviewHistoryTable.vue` | Displays past review executions, realization PnL, review timestamps, and case library addition controls [frontend/src/views/TradeReview/components/ReviewHistoryTable.vue:1-70](). |
| `frontend/src/views/TradeReview/components/HistoryPositionsTable.vue` | Renders cleared historical positions with hold days, realized percentages, and quick-review buttons [frontend/src/views/TradeReview/components/HistoryPositionsTable.vue:1-58](). |
| `frontend/src/views/TradeReview/components/CaseLibraryTable.vue` | Curates successful or educational review cases tagged for trader self-improvement and future assistant prompt grounding [frontend/src/views/TradeReview/components/CaseLibraryTable.vue:1-69](). |

```mermaid
title "Trade Review Frontend View & Component Structure"
flowchart TD
    subgraph "TradeReview View [frontend/src/views/TradeReview/]"
        A["Index / Main View"] --> B["ReviewableTradesTable.vue"]
        A --> C["ReviewHistoryTable.vue"]
        A --> D["HistoryPositionsTable.vue"]
        A --> E["CaseLibraryTable.vue"]
    end
    subgraph "User Actions"
        B -->|Clicks '发起复盘'| F["Start Review API Endpoint"]
        C -->|Clicks '加入案例库'| G["Save Case API Endpoint"]
        D -->|Clicks '查看详情'| H["Review Report Detail Page"]
    end
```

**Sources:** `frontend/src/views/TradeReview/components/ReviewableTradesTable.vue`, `frontend/src/views/TradeReview/components/ReviewHistoryTable.vue`, `frontend/src/views/TradeReview/components/HistoryPositionsTable.vue`, `frontend/src/views/TradeReview/components/CaseLibraryTable.vue`

---

# Page: Stock Screening

# Stock Screening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/screening.py](app/models/screening.py)
- [app/routers/screening.py](app/routers/screening.py)
- [app/services/database_screening_service.py](app/services/database_screening_service.py)
- [app/services/enhanced_screening/utils.py](app/services/enhanced_screening/utils.py)
- [app/services/enhanced_screening_service.py](app/services/enhanced_screening_service.py)
- [app/services/factor_registry_service.py](app/services/factor_registry_service.py)
- [app/services/screening/eval_utils.py](app/services/screening/eval_utils.py)
- [app/services/screening_service.py](app/services/screening_service.py)
- [core/tools/implementations/market/stock_screening_tool.py](core/tools/implementations/market/stock_screening_tool.py)
- [frontend/src/api/screening.ts](frontend/src/api/screening.ts)
- [tests/services/test_quotes_backfill.py](tests/services/test_quotes_backfill.py)
- [tests/services/test_quotes_ingestion_and_enrichment.py](tests/services/test_quotes_ingestion_and_enrichment.py)
- [tests/services/test_scheduler_quotes_job.py](tests/services/test_scheduler_quotes_job.py)
- [tests/services/test_screening_roe_field.py](tests/services/test_screening_roe_field.py)
- [tests/services/test_stop_gain_alert_service.py](tests/services/test_stop_gain_alert_service.py)
- [tests/test_enhanced_screening.py](tests/test_enhanced_screening.py)
- [tests/test_field_config_api.py](tests/test_field_config_api.py)
- [tests/test_industries_api.py](tests/test_industries_api.py)
- [tests/test_industry_screening_fix.py](tests/test_industry_screening_fix.py)
- [tests/test_real_estate_api.py](tests/test_real_estate_api.py)
- [tests/test_screening_fields.py](tests/test_screening_fields.py)
- [tests/test_screening_fix.py](tests/test_screening_fix.py)

</details>



## Purpose and Scope
This document details the stock screening subsystem (`section 18.3`) within the `TradingAgents-CN` platform. The screening infrastructure bridges high-performance MongoDB-backed filtering (`DatabaseScreeningService`), enhanced multi-source orchestration (`EnhancedScreeningService`), dynamic factor governance (`FactorRegistryService`), FastAPI routing (`app/routers/screening.py`), LLM tool integration (`screen_stocks_by_criteria`), and frontend UI contracts (`frontend/src/api/screening.ts`).

---

## 1. Screening Architecture and Data Flow

The screening platform supports two primary execution modalities:
1. **Database-Optimized Screening**: Queries pre-materialized MongoDB collections and views (`stock_screening_view`) for high-throughput multi-factor screening.
2. **Traditional/API Fallback**: Delegates queries to legacy external data provider APIs when complex runtime calculations or non-indexed metrics are requested.

The diagram below bridges natural language screening intents and agent tool calls to the underlying code entities:

```mermaid
graph TD
    UserQuery[""Natural Language / UI Request""] --> FastAPI[""app/routers/screening.py:run_screening()""]
    FastAPI --> Enhanced[""app/services/enhanced_screening_service.py:EnhancedScreeningService""]
    Enhanced --> Analyzer[""app/services/enhanced_screening/utils.py:analyze_conditions()""]
    
    Enhanced -->|Use Database Opt| DBService[""app/services/database_screening_service.py:DatabaseScreeningService""]
    Enhanced -->|Fallback| TradService[""app/services/screening_service.py:ScreeningService""]
    
    DBService --> MongoView[""MongoDB: stock_screening_view""]
    MongoView --> Enrich[""Real-time Quote & Metric Enrichment""]
    
    LLMTool[""core/tools/implementations/market/stock_screening_tool.py:screen_stocks_by_criteria""] --> DBService
    
    subgraph CodeEntitySpace
        FastAPI
        Enhanced
        DBService
        TradService
        LLMTool
    end
    
    subgraph NaturalLanguageSpace
        UserQuery
    end
```

**Sources:**
- `app/services/enhanced_screening_service.py:25-90`
- `app/services/database_screening_service.py:29-118`
- `app/routers/screening.py:170-194`
- `core/tools/implementations/market/stock_screening_tool.py:82-114`

---

## 2. Enhanced and Database Screening Services

### EnhancedScreeningService
The `EnhancedScreeningService` class (`[app/services/enhanced_screening_service.py:25-142]()`) orchestrates condition analysis to decide whether database acceleration can fulfill a query. 

Key responsibilities:
- **Condition Analysis**: Evaluates whether filters reference fields supported by the local database index/view structure.
- **Result Enrichment**: Attaches real-time quotes (`market_quotes`), price changes (`pct_chg`), volume/amounts, and real-time PE/PB metrics before returning payloads.
- **Error Handling & Metrics**: Measures execution duration (`took_ms`) and returns optimization source metadata (`mongodb` vs `api`).

### DatabaseScreeningService
The `DatabaseScreeningService` class (`[app/services/database_screening_service.py:29-158]()`) interfaces directly with MongoDB. It uses `stock_screening_view` to merge basic company information, fundamental factors, and technical snapshots.

Supported field groups mapped in `self.basic_fields`:
- **Basic Info**: `code`, `name`, `industry`, `area`, `market`, `list_date`, `is_st`
- **Market Value**: `total_mv`, `circ_mv`, `market_cap`
- **Financial Indicators**: `pe`, `pb`, `pe_ttm`, `pb_mrq`, `roe`, `roa`, `gross_margin`, `netprofit_margin`, `revenue_yoy`, `net_profit_yoy`, `peg`, `roic`, `fcf`, `dividend_yield`, etc.
- **Trading & Technical Indicators**: `turnover_rate`, `volume_ratio`, `ma20`, `rsi14`, `kdj_k`, `kdj_d`, `kdj_j`, `macd_hist`

Supported operators (`self.operators`):
- Comparison: `>`, `<`, `>=`, `<=`, `==`, `!=`
- Set/Range: `between`, `in`, `not_in`, `contains`

**Sources:**
- `app/services/enhanced_screening_service.py:25-142`
- `app/services/database_screening_service.py:29-158`

---

## 3. Factor Registry Service and Screening Models

### Factor Registry Service
`FactorRegistryService` (`[app/services/factor_registry_service.py:21-120]()`) centralizes factor governance, metadata schemas, and UI categorization. It unifies P0 fundamental factors (`P0_FACTOR_FIELD_SCHEMA`) and technical indicators (`TECHNICAL_FACTOR_FIELD_SCHEMA`) into standardized queryable catalog entries.

Key methods:
- `list_registry(...)`: Filters factors by category, governance scope (`p0`, `technical`, `catalog_only`), and screening availability (`[app/services/factor_registry_service.py:122-150]()`).
- `_build_registry_item(...)`: Combines factor schema, runtime semantic contracts, and recommended packs (`[app/services/factor_registry_service.py:100-120]`).

### Screening Data Models
Defined in `[app/models/screening.py:35-71]()`, the Pydantic models structure all incoming requests and outgoing payloads:
- `ScreeningCondition`: Holds `field`, `operator` (`OperatorType`), `value`, and `field_type`.
- `ScreeningRequest`: Contains `market`, `date`, `adj`, `conditions`, `order_by`, `limit`, `offset`, and `use_database_optimization`.
- `FieldInfo`: Describes display metadata, data types, units, and supported operators for frontend dynamic form rendering.

**Sources:**
- `app/services/factor_registry_service.py:21-150`
- `app/models/screening.py:35-71`

---

## 4. FastAPI Routing and LLM Tool Integration

### FastAPI Screening Router
The screening router (`[app/routers/screening.py:73-194]`) exposes endpoints under `/api/screening`:
- `GET /fields`: Returns field configurations and category layouts via `FactorRegistryService` (`[app/routers/screening.py:73-86]()`).
- `POST /run`: Executes screening requests. It includes legacy condition translation (`_convert_legacy_conditions_to_new_format`) to handle older frontend payloads and unit conversions (e.g., scaling `market_cap` from 10,000s CNY to 100,000,000s CNY) before passing criteria to `EnhancedScreeningService` (`[app/routers/screening.py:170-194]()`).

### LLM Tool Integration
The LangChain tool `screen_stocks_by_criteria` (`[core/tools/implementations/market/stock_screening_tool.py:82-114]()`) enables autonomous agent workflows to execute multi-factor stock screening via function calling.

```mermaid
sequenceDiagram
    participant LLM as Agent LLM
    participant Tool as screen_stocks_by_criteria
    participant DBService as DatabaseScreeningService
    participant Mongo as MongoDB stock_screening_view

    LLM->>Tool: Invoke with conditions_json, limit, order_by
    Tool->>Tool: Parse JSON array & validate limits
    Tool->>DBService: screen_stocks(conditions, limit, order_by)
    DBService->>Mongo: Execute aggregated query & sort
    Mongo-->>DBService: Return raw candidate docs & total count
    DBService-->>Tool: Return (items, total)
    Tool->>Tool: Format compact candidate lines & ticker lists
    Tool-->>LLM: Return structured text summary with top candidates
```

**Sources:**
- `app/routers/screening.py:73-194`
- `core/tools/implementations/market/stock_screening_tool.py:82-114`

---

## 5. Frontend Integration and API Client

The Vue 3 frontend interacts with the screening backend through `[frontend/src/api/screening.ts]()`. 

Key TypeScript interfaces:
- `ScreeningConditionItem`: Defines individual filter criteria structures sent to `/api/screening/run` (`[frontend/src/api/screening.ts:22-26]()`).
- `ScreeningRunReq` / `ScreeningRunResp`: Type definitions for screening batch execution payloads and tabular results (`[frontend/src/api/screening.ts:27-35]`, `[frontend/src/api/screening.ts:70]()`).
- `FieldConfigResponse` / `FactorRegistryItem`: Powers the dynamic screening builder UI with factor names, descriptions, units, and data quality diagnostics (`[frontend/src/api/screening.ts:83-136]()`).

**Sources:**
- `frontend/src/api/screening.ts:21-136`

---

# Page: Backtesting and Valuation Deliverables

# Backtesting and Valuation Deliverables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/deliverables/valuation_excel.py](core/deliverables/valuation_excel.py)
- [core/deliverables/valuation_spec_generator.py](core/deliverables/valuation_spec_generator.py)
- [core/skill_runtime/fundamental_factors.py](core/skill_runtime/fundamental_factors.py)
- [core/tools/implementations/fundamentals/factor_bundle_tools.py](core/tools/implementations/fundamentals/factor_bundle_tools.py)
- [core/tools/implementations/fundamentals/valuation_excel_tool.py](core/tools/implementations/fundamentals/valuation_excel_tool.py)
- [core/tools/implementations/risk/altman_zscore.py](core/tools/implementations/risk/altman_zscore.py)
- [core/tools/implementations/risk/beneish_mscore.py](core/tools/implementations/risk/beneish_mscore.py)
- [core/tools/implementations/risk/earnings_quality.py](core/tools/implementations/risk/earnings_quality.py)
- [core/tools/implementations/risk/fraud_signals.py](core/tools/implementations/risk/fraud_signals.py)
- [core/tools/implementations/risk/piotroski_fscore.py](core/tools/implementations/risk/piotroski_fscore.py)
- [tests/unit/test_valuation_excel.py](tests/unit/test_valuation_excel.py)
- [tests/unit/test_valuation_spec_generator.py](tests/unit/test_valuation_spec_generator.py)

</details>



### Purpose and Scope
This section details the quantitative validation subsystems, deterministic spreadsheet deliverable generators, and risk/factor scoring models within TradingAgents-CN. Specifically, it covers the architecture of declarative valuation deliverables (`core/deliverables/`), structured model spec generation using LLM prompt-feedback loops (`core/deliverables/valuation_spec_generator.py`), openpyxl-based deterministic Excel rendering with formula integrity checks (`core/deliverables/valuation_excel.py`), and quantitative risk/quality scoring tools (`core/tools/implementations/risk/` and `core/tools/implementations/fundamentals/`).

---

## 1. Valuation Deliverable Pipeline Architecture

The valuation deliverable architecture separates AI-driven judgment (such as growth assumptions and scenario tuning) from deterministic financial calculations and file verification. When an agent invokes the deliverable generation workflow, the system proceeds through data assembly, spec generation, Excel formula rendering, and post-generation tampering checks.

```mermaid
graph TD
    UserReq["User Request / Agent Action"] --> ToolExec["generate_valuation_excel_tool()"]
    ToolExec --> BundleBuild["build_valuation_bundle()"]
    BundleBuild --> SpecGen["generate_valuation_spec()"]
    SpecGen --> LLMClient["UnifiedLLMClient.chat()"]
    LLMClient --> SpecVal["validate_spec()"]
    SpecVal -- "Validation Error" --> SpecGen
    SpecVal -- "Passed" --> ExcelRender["render_valuation_excel()"]
    ExcelRender --> ExcelVerify["validate_valuation_excel()"]
    ExcelVerify -- "Valid" --> SignedURL["sign_deliverable_query()"]
    SignedURL --> MarkdownOut["Structured Markdown & Download Link"]

    subCode1["core/deliverables/valuation_spec_generator.py"]
    subCode2["core/deliverables/valuation_excel.py"]
    subCode3["core/tools/implementations/fundamentals/valuation_excel_tool.py"]
```
*Sources: `core/deliverables/valuation_spec_generator.py:150-200()`, `core/deliverables/valuation_excel.py:58-163()`, `core/tools/implementations/fundamentals/valuation_excel_tool.py:111-187()`*

---

## 2. Model Spec Generation Layer (`valuation_spec_generator.py`)

The spec generation layer coordinates LLM reasoning with strict numerical grounding. Historical figures, share counts, and current market prices are injected by the pipeline (`build_valuation_bundle`) to prevent hallucinations on core anchors, restricting the LLM to qualitative judgments, forecast assumptions, and valuation scenarios.

### Key Components & Data Flows
- **`generate_valuation_spec()`**: Manages the multi-attempt retry loop `[core/deliverables/valuation_spec_generator.py:150-199()]`. If `validate_spec()` fails, errors are fed back into the message history for correction.
- **`extract_json_block()`**: Parses JSON payloads from LLM outputs, supporting markdown code fences and surrounding text extraction `[core/deliverables/valuation_spec_generator.py:109-127()]`.
- **`merge_spec()`**: Enforces that real data fields from the valuation bundle overwrite any model-generated overrides for tickers, share counts, and financial history `[core/deliverables/valuation_spec_generator.py:130-146()]`.

```mermaid
graph LR
    InputBundle[("bundle: Dict[str, Any]")] --> PromptBuilder["build_spec_user_prompt()"]
    PromptBuilder --> LLMCall["llm.chat(messages)"]
    LLMCall --> Extractor["extract_json_block()"]
    Extractor --> Merger["merge_spec()"]
    Merger --> Validator["validate_spec()"]
    Validator -- "Errors Found" --> FeedbackLoop["Append Error to Messages"]
    FeedbackLoop --> LLMCall
    Validator -- "Passed" --> FinalSpec["Valid Model Spec JSON"]
```
*Sources: `core/deliverables/valuation_spec_generator.py:74-146()`, `tests/unit/test_valuation_spec_generator.py:107-144()`*

---

## 3. Deterministic Excel Rendering & Verification Engine (`valuation_excel.py`)

Once a valid spec is produced, `render_valuation_excel()` constructs an Excel workbook (`.xlsx`) containing native formulas (`openpyxl`) rather than static calculated values. This ensures full auditability and allows third-party spreadsheet verification.

### Key Functions and Validation Rules
- **`render_valuation_excel()`**: Populates the `盈利推演` (Earnings Projection) and `估值情景` (Valuation Scenarios) sheets, setting formulas like `=B5*(1+C6)` for revenue roll-forward and `=盈利推演!E6/$B$2` for per-share earnings `[core/deliverables/valuation_excel.py:13-19()]`.
- **`validate_spec()`**: Enforces domain-specific rules aligned with the v4.0 verification specification, including required field checks, positive-number bounds for share counts and prices, non-triviality constraints (non-zero growth rates and net margins), and applicability checks (requiring positive net income for PE-based valuation) `[core/deliverables/valuation_spec_generator.py:58-163()]`.
- **`validate_valuation_excel()`**: Reopens the generated file to verify formula presence, input consistency against the original spec, and calculation self-consistency `[core/deliverables/valuation_excel.py:7-12()]`.

Sources: `core/deliverables/valuation_excel.py:13-19()`, `core/deliverables/valuation_spec_generator.py:58-163()`

---

## 4. Quantitative Validation & Risk Scoring Tools

In addition to spreadsheet deliverables, the quantitative validation stack includes specialized scoring tools for distress prediction, fundamental quality, and accounting fraud screening. These modules bridge natural language agent requests to structured JSON evaluation routines under `core/tools/implementations/risk/`.

```mermaid
graph TD
    AgentQuery["Agent Tool Request"] --> AltmanTool["get_altman_zscore()"]
    AgentQuery --> PiotroskiTool["get_piotroski_fscore()"]
    AgentQuery --> BeneishTool["get_beneish_mscore()"]
    AgentQuery --> FraudTool["get_financial_fraud_signals()"]
    AgentQuery --> QualityTool["get_earnings_quality_score()"]

    AltmanTool --> AltmanImpl["core/tools/implementations/risk/altman_zscore.py"]
    PiotroskiTool --> PiotroskiImpl["core/tools/implementations/risk/piotroski_fscore.py"]
    BeneishTool --> BeneishImpl["core/tools/implementations/risk/beneish_mscore.py"]
    FraudTool --> FraudImpl["core/tools/implementations/risk/fraud_signals.py"]
    QualityTool --> QualityImpl["core/tools/implementations/risk/earnings_quality.py"]

    AltmanImpl --> FinancialAPI["core/skill_runtime/standard_financial_apis.py"]
    PiotroskiImpl --> FinancialAPI
    BeneishImpl --> FinancialAPI
    FraudImpl --> FinancialAPI
    QualityImpl --> FinancialAPI
```
*Sources: `core/tools/implementations/risk/altman_zscore.py:39-57()`, `core/tools/implementations/risk/piotroski_fscore.py:32-50()`, `core/tools/implementations/risk/fraud_signals.py:74-92()`*

### Core Quantitative Models Table

| Tool Function Name | Code Entity / File Path | Core Metric / Model | Output Structure |
| :--- | :--- | :--- | :--- |
| `get_altman_zscore` | `core/tools/implementations/risk/altman_zscore.py:58()` | Altman Z-Score (5 financial ratios) | JSON (`z_score`, `zone`, `components`, `raw_data`) |
| `get_piotroski_fscore` | `core/tools/implementations/risk/piotroski_fscore.py:51()` | Piotroski F-Score (9 binary fundamental checks) | JSON (`f_score`, `rating`, `categories`) |
| `get_beneish_mscore` | `core/tools/implementations/risk/beneish_mscore.py:69()` | Beneish M-Score (8 manipulation ratios) | JSON (`m_score`, `threshold`, `components`) |
| `get_financial_fraud_signals` | `core/tools/implementations/risk/fraud_signals.py:93()` | 7-dimension fraud/anomaly scoring | JSON (`total_score`, `rating`, `categories`) |
| `get_earnings_quality_score` | `core/tools/implementations/risk/earnings_quality.py:56()` | 5-dimension earnings quality (100 pts) | JSON (`total_score`, `rating`, `dimensions`) |

Sources: `core/tools/implementations/risk/altman_zscore.py:39-92()`, `core/tools/implementations/risk/piotroski_fscore.py:32-89()`, `core/tools/implementations/risk/fraud_signals.py:74-126()`

---

## 5. Testing & Tamper-Detection Pipeline

Comprehensive unit tests under `tests/unit/` validate both spreadsheet rendering constraints and LLM spec generation resiliency. 

- **Tamper Detection**: `test_tampered_dead_value_detected()` ensures that if formula cells are overwritten with static dead values, `validate_valuation_excel()` successfully detects the tampering and rejects the report `[tests/unit/test_valuation_excel.py:137-150()]`.
- **Input Drifts**: `test_tampered_input_value_detected()` catches unauthorized modifications to assumption cells relative to the original specification model `[tests/unit/test_valuation_excel.py:152-165()]`.
- **Negative Profit Blocking**: `test_pe_with_negative_profit_blocked()` checks that PE valuation methods applied to loss-making earnings periods are blocked at both spec validation and rendering time `[tests/unit/test_valuation_excel.py:105-117()]`.

Sources: `tests/unit/test_valuation_excel.py:58-184()`, `tests/unit/test_valuation_spec_generator.py:79-173()`

---

# Page: Platform Operations and Governance

# Platform Operations and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/logging_config.py](app/core/logging_config.py)
- [config/logging.toml](config/logging.toml)
- [config/logging_docker.toml](config/logging_docker.toml)
- [core/tools/execution_logger.py](core/tools/execution_logger.py)
- [tradingagents/utils/logging_manager.py](tradingagents/utils/logging_manager.py)
- [tradingagents/utils/tool_logging.py](tradingagents/utils/tool_logging.py)

</details>



This page provides a high-level overview of the cross-cutting operational subsystems within TradingAgents-CN, covering logging, operation auditing, licensing, permissions, notifications, messaging channels, usage statistics, and quotas. 

For detailed technical specifications, implementation internals, and configurations, refer to the respective child pages:
- [Logging and Operation Audit](#19.1)
- [Licensing and Permissions](#19.2)
- [Notifications and Messaging Channels](#19.3)
- [Usage Statistics and Quotas](#19.4)

---

## 19.1. Logging and Operation Audit

The logging and operation audit subsystem captures system diagnostics, trace context, tool executions, and security events across asynchronous backend services and workers. It supports multi-process safe file rotation using `concurrent_log_handler` [app/core/logging_config.py:14-18] and dynamically resolves configuration profiles from TOML templates (`config/logging.toml` and `config/logging_docker.toml`) [app/core/logging_config.py:34-41].

Tool calls and data source requests are intercepted by decorators like `log_tool_call` and `log_data_source_call` [tradingagents/utils/tool_logging.py:25-120], while the singleton `ToolExecutionLogger` persists granular execution outcomes into MongoDB [core/tools/execution_logger.py:15-30].

```mermaid
graph TD
    subgraph "Natural Language Space: Logging & Audit"
      A[""Structured Logging Config""] --> B[""Tool & Data Execution Tracing""]
      B --> C[""MongoDB Audit Sink""]
    end
    subgraph "Code Entity Space"
      D["app/core/logging_config.py:setup_logging"] --> E["tradingagents/utils/logging_manager.py:TradingAgentsLogger"]
      E --> F["tradingagents/utils/tool_logging.py:log_tool_call"]
      F --> G["core/tools/execution_logger.py:ToolExecutionLogger"]
    end
    A -.-> D
    B -.-> F
    C -.-> G

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 19.1: Logging subsystems bridging concepts to code entities.*

For details, see [Logging and Operation Audit](#19.1).

Sources: `app/core/logging_config.py`, `tradingagents/utils/logging_manager.py`, `config/logging.toml`, `config/logging_docker.toml`, `tradingagents/utils/tool_logging.py`, `core/tools/execution_logger.py`

---

## 19.2. Licensing and Permissions

The platform governance model incorporates structural stubs and validation checkpoints for managing enterprise licenses, community feature tiers, and role-based permissions. This subsystem controls access to advanced analysis depths, multi-market data endpoints, and custom skill execution sandboxes.

For details, see [Licensing and Permissions](#19.2).

Sources: `core/licensing`

---

## 19.3. Notifications and Messaging Channels

TradingAgents-CN includes an outbound notification engine capable of dispatching analysis alerts, risk warnings, and scheduled report deliverables across multiple messaging protocols. It bridges internal event triggers with external channels through email templates stored under `prompts/` and dedicated IM gateway adapters.

For details, see [Notifications and Messaging Channels](#19.3).

Sources: `prompts/`

---

## 19.4. Usage Statistics and Quotas

To prevent resource exhaustion and track operational costs associated with large language model API consumption, the usage statistics and quotas subsystem records token expenditures, execution durations, and frequency limits. It exposes maintenance endpoints for background cleanup jobs and feeds usage metrics to frontend management views.

```mermaid
graph TD
    subgraph "Operations Architecture"
      U[""User Activity""] --> T[""Token Tracker & Cost Aggregator""]
      T --> Q[""Quota Enforcement & Cleanup Jobs""]
      Q --> M[""MongoDB Metrics Store""]
    end
```
*Figure 19.2: Overview of usage governance and telemetry flow.*

For details, see [Usage Statistics and Quotas](#19.4).

Sources: `app/core/logging_config.py`, `core/tools/execution_logger.py`

---

# Page: Logging and Operation Audit

# Logging and Operation Audit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/logging_config.py](app/core/logging_config.py)
- [app/middleware/operation_log_middleware.py](app/middleware/operation_log_middleware.py)
- [app/models/operation_log.py](app/models/operation_log.py)
- [app/routers/logs.py](app/routers/logs.py)
- [app/routers/operation_logs.py](app/routers/operation_logs.py)
- [app/services/log_export_service.py](app/services/log_export_service.py)
- [app/services/operation_log_service.py](app/services/operation_log_service.py)
- [config/logging.toml](config/logging.toml)
- [config/logging_docker.toml](config/logging_docker.toml)
- [core/tools/execution_logger.py](core/tools/execution_logger.py)
- [frontend/src/api/logs.ts](frontend/src/api/logs.ts)
- [frontend/src/api/operationLogs.ts](frontend/src/api/operationLogs.ts)
- [tradingagents/utils/logging_manager.py](tradingagents/utils/logging_manager.py)
- [tradingagents/utils/tool_logging.py](tradingagents/utils/tool_logging.py)

</details>



This page details the logging and operation audit architecture of TradingAgents-CN, covering system log configuration via TOML, backend log management and export services, FastAPI routers, the automated operation audit middleware, and frontend API integrations.

---

## 1. Core Logging Infrastructure & Configuration

TradingAgents-CN implements a dual-tier logging configuration strategy split between the FastAPI application backend (`app/`) and the legacy/core engine (`tradingagents/`). Logging behavior is configured via `config/logging.toml` [config/logging.toml:1-140]() and `config/logging_docker.toml` [config/logging_docker.toml:1-137]().

### Logging Setup and TOML Resolution
The backend configuration initializer `setup_logging` located in `app/core/logging_config.py` detects whether the application is running inside a Docker environment or via a local profile (`LOGGING_PROFILE=docker`), loading `config/logging_docker.toml` or `config/logging.toml` accordingly [app/core/logging_config.py:34-42](). 

To ensure multi-process safety across the FastAPI backend and background workers writing to shared log files, `app/core/logging_config.py` and `tradingagents/utils/logging_manager.py` conditionally import `ConcurrentRotatingFileHandler` from `concurrent_log_handler` [app/core/logging_config.py:14-24](), [tradingagents/utils/logging_manager.py:18-31]().

```mermaid
graph TD
    A["EnvironmentDetection"] --> B{"IsDockerOrDockerProfile"}
    B -- "Yes" --> C["config/logging_docker.toml"]
    B -- "No" --> D["config/logging.toml"]
    C --> E["setup_logging()"]
    D --> E
    E --> F{"ConcurrentLogHandlerAvailable"}
    F -- "Yes" --> G["ConcurrentRotatingFileHandler"]
    F -- "No" --> H["Standard RotatingFileHandler"]
    G --> I["app/core/logging_config.py"]
    H --> I

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [app/core/logging_config.py:34-42](), [config/logging.toml:1-15](), [config/logging_docker.toml:1-15]()*,

The core engine utilizes `TradingAgentsLogger` in `tradingagents/utils/logging_manager.py` to instantiate structured JSON formatters (`StructuredFormatter`) or colored terminal formatters (`ColoredFormatter`) depending on runtime specifications [tradingagents/utils/logging_manager.py:37-85]().

Sources: [app/core/logging_config.py:1-42](), [tradingagents/utils/logging_manager.py:37-85](), [config/logging.toml:1-56]()

---

## 2. Operation Audit Middleware and Service

All mutating API requests (`POST`, `PUT`, `DELETE`, `PATCH`) are automatically tracked by `OperationLogMiddleware` in `app/middleware/operation_log_middleware.py` [app/middleware/operation_log_middleware.py:27-120](). The middleware inspects request paths, maps them to `ActionType` constants defined in `app/models/operation_log.py`, computes execution duration, extracts client metadata, and invokes `OperationLogService` [app/middleware/operation_log_middleware.py:45-96]().

### Action Types and Mapping
The system categorizes audit logs into distinct operational domains using `ActionType` [app/models/operation_log.py:99-113]():
- `stock_analysis`: Single and batch stock analysis workflows (`/api/analysis/`) [app/middleware/operation_log_middleware.py:47]().
- `screening`: Database or enhanced stock screening operations (`/api/screening/`) [app/middleware/operation_log_middleware.py:48]().
- `config_management`: LLM, datasource, and system setting modifications (`/api/config/`) [app/middleware/operation_log_middleware.py:49]().
- `database_operation`: Database backups and maintenance (`/api/system/database/`) [app/middleware/operation_log_middleware.py:50]().
- `user_login` / `user_logout`: Authentication lifecycle (`/api/auth/login`, `/api/auth/logout`) [app/middleware/operation_log_middleware.py:51-52]().
- `report_generation`: Report export and compilation (`/api/reports/`) [app/middleware/operation_log_middleware.py:54]().

### Operation Audit Data Flow
```mermaid
graph TD
    A["FastAPIRequest"] --> B["OperationLogMiddleware.dispatch()"]
    B --> C{"_should_skip_logging()"}
    C -- "Yes" --> D["CallNextWithoutLogging"]
    C -- "No" --> E["CaptureStartTimeAndUser"]
    E --> F["call_next(request)"]
    F --> G["CalculateDurationMs"]
    G --> H["OperationLogService.create_log()"]
    H --> I["MongoDBCollection: operation_logs"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [app/middleware/operation_log_middleware.py:57-96](), [app/services/operation_log_service.py:30-65]()*,

`OperationLogService` persists audit records into the `operation_logs` MongoDB collection using naive local timestamps (`now_tz().replace(tzinfo=None)`) to prevent timezone offset conversion mismatches [app/services/operation_log_service.py:24-65]().

Sources: [app/middleware/operation_log_middleware.py:27-120](), [app/services/operation_log_service.py:24-70](), [app/models/operation_log.py:99-113]()

---

## 3. Log Management, Export, and API Endpoints

The backend exposes two dedicated router modules for inspecting and exporting file-based system logs and database-backed operation audit logs.

### System Log Management (`app/routers/logs.py`)
Managed via `app/routers/logs.py` under the `/system-logs` prefix [app/routers/logs.py:15](), interacting with `LogExportService` [app/services/log_export_service.py:18-19]():
- `GET /system-logs/files`: Lists all log files inside `./logs` with sizes, modification timestamps, and inferred types (`error`, `webapi`, `worker`, `access`) [app/routers/logs.py:66-86](), [app/services/log_export_service.py:45-127]().
- `POST /system-logs/read`: Reads tail lines from a specified log file with optional filtering by severity level, keywords, and ISO time ranges [app/routers/logs.py:88-122](), [app/services/log_export_service.py:128-195]().
- `POST /system-logs/export`: Bundles selected log files into a `.zip` archive or merged `.txt` file and returns a `FileResponse` [app/routers/logs.py:124-170]().
- `GET /system-logs/statistics`: Compiles aggregated log metrics over a sliding window of 1 to 30 days [app/routers/logs.py:172-197]().

### Operation Log Audit APIs (`app/routers/operation_logs.py`)
Managed via `app/routers/operation_logs.py` under the `/logs` prefix [app/routers/operation_logs.py:21]():
- `GET /logs/list`: Paginated query supporting filtering by date range, `action_type`, success status, and keyword search [app/routers/operation_logs.py:25-71]().
- `GET /logs/stats`: Generates statistical distributions including success rates, action type breakdowns, and hourly invocation frequencies [app/routers/operation_logs.py:73-97](), [app/services/operation_log_service.py:131-185]().
- `POST /logs/clear`: Purges historical logs based on retention days or specific action categories [app/routers/operation_logs.py:133-166]().

Sources: [app/routers/logs.py:1-234](), [app/routers/operation_logs.py:1-270](), [app/services/log_export_service.py:18-195]()

---

## 4. Tool Execution and Data Source Tracing

For granular diagnostics during multi-agent reasoning loops and external data retrieval, `tradingagents/utils/tool_logging.py` provides execution decorators `log_tool_call` and `log_data_source_call` [tradingagents/utils/tool_logging.py:25-197]().

- `log_tool_call`: Wraps agent tool functions, recording start times, serialized keyword/positional arguments, execution duration, success status, and structured exceptions to the `tools` logger [tradingagents/utils/tool_logging.py:25-116]().
- `log_data_source_call`: Specialized decorator tracking calls to external providers (`tushare`, `akshare`, `yfinance`), validating payload health, measuring fetch latency, and logging structured attributes (`data_source`, `symbol`, `event_type`) [tradingagents/utils/tool_logging.py:119-197]().

Sources: [tradingagents/utils/tool_logging.py:25-197]()

---

## 5. Frontend Log Views and API Client Integration

The Vue 3 frontend interfaces with the backend logging and operation audit services via `frontend/src/api/operationLogs.ts` and `frontend/src/api/logs.ts`.

`OperationLogsApi` provides static methods mapping directly to backend audit routes [frontend/src/api/operationLogs.ts:97-169]():
- `OperationLogsApi.getOperationLogs(params)`: Queries `/api/system/logs/list` with filtering parameters [frontend/src/api/operationLogs.ts:101-114]().
- `OperationLogsApi.getOperationLogStats(days)`: Retrieves audit analytics from `/api/system/logs/stats` [frontend/src/api/operationLogs.ts:119-122]().
- `OperationLogsApi.exportOperationLogsCSV(params)`: Downloads audit records as a CSV blob [frontend/src/api/operationLogs.ts:155-168]().

Additionally, constants such as `ActionTypes`, `ActionTypeNames`, and `ActionTypeTagColors` map machine-readable action identifiers to localized UI display labels and badge color schemes [frontend/src/api/operationLogs.ts:171-227]().

Sources: [frontend/src/api/operationLogs.ts:1-236]()

---

# Page: Licensing and Permissions

# Licensing and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/core/permissions.py](app/core/permissions.py)
- [app/services/license_service.py](app/services/license_service.py)
- [core/licensing/__init__.py](core/licensing/__init__.py)
- [core/licensing/community_stub.py](core/licensing/community_stub.py)
- [frontend/src/stores/license.ts](frontend/src/stores/license.ts)
- [tests/unit/core/licensing/test_community_stub.py](tests/unit/core/licensing/test_community_stub.py)

</details>



The licensing and permissions subsystem manages feature access, tier quotas, and authorization boundaries within TradingAgents-CN. In the open-source community edition, this subsystem implements a decoupled community stub architecture that removes external server dependencies while preserving interface compatibility with enterprise licensing models.

---

## 1. Core Licensing Architecture & Community Stub

The licensing engine is structured to cleanly separate commercial validation logic from the open-source community baseline. Under `core/licensing/`, the module defines base tier features, license data structures, and the `CommunityLicenseService` / `CommunityLicenseManager` implementations [core/licensing/community_stub.py:1-146](), [core/licensing/__init__.py:1-18]().

Free-tier quotas are statically configured via `COMMUNITY_TIER_FEATURES`, restricting resources such as maximum analysts, researchers, workflow depth, and daily API call limits [core/licensing/community_stub.py:43-56](). Certain core modules—specifically portfolio analysis and trade review—are classified under `FREE_ACCESS_FEATURES` to ensure baseline usability [core/licensing/community_stub.py:58-59]().

### Diagram: Licensing and Quota Enforcement Flow
```mermaid
graph TD
    UserRequest["User Request"] --> AuthCheck["get_current_user()"]
    AuthCheck --> LicenseInfo["get_license_info()"]
    LicenseInfo --> SvcCheck["CommunityLicenseService.has_feature()"]
    SvcCheck -->|Feature in FREE_ACCESS_FEATURES| Allow["Allow Execution"]
    SvcCheck -->|Feature Restricted| Block["Block or Fallback"]
    Manager["CommunityLicenseManager.check_limit()"] --> QuotaCheck["Validate Quota Limits"]
    QuotaCheck -->|Within max_analysts/daily_api_calls| Allow
    QuotaCheck -->|Exceeded| Block
```
*Sources: [core/licensing/community_stub.py:43-130](), [core/licensing/__init__.py:10-18]()*

---

## 2. FastAPI Permission Checks and Decorators

Backend authorization routes rely on FastAPI dependency injections defined in `app/core/permissions.py`, which re-exports interfaces from the licensing module to maintain a thin integration layer [app/core/permissions.py:1-15](). 

The permission framework provides several core dependency functions:
* `get_app_token`: Extracts the `X-App-Token` header [core/licensing/community_stub.py:152-157]().
* `get_license_info`: Combines token inspection with user authentication context from `get_current_user` [core/licensing/community_stub.py:159-171]().
* `require_pro`: Acts as a pass-through in the community edition since pro features are removed at the build/pipeline level [core/licensing/community_stub.py:173-183]().
* `require_feature`: Dependency factory checking feature eligibility per endpoint [core/licensing/community_stub.py:185-199]().

### Sources
- [app/core/permissions.py:1-15]()
- [core/licensing/community_stub.py:152-199]()

---

## 3. License Service and Quota Verification

The `CommunityLicenseService` and `CommunityLicenseManager` classes govern runtime evaluations without querying remote validation endpoints [core/licensing/community_stub.py:97-146](). 

Key verification rules include:
* `is_pro()`: Returns `False` universally in the community edition [core/licensing/community_stub.py:117-119]().
* `has_feature()`: Evaluates requests against `FREE_ACCESS_FEATURES` and explicit feature flags [core/licensing/community_stub.py:121-129]().
* `check_limit()`: Evaluates resource utilization against thresholds such as `max_analysts` (capped at `4`) and `daily_api_calls` (capped at `100`) [tests/unit/core/licensing/test_community_stub.py:97-108]() [core/licensing/community_stub.py:43-56]().

### Diagram: FastAPI Permission Injection Mapping
```mermaid
graph TD
    RouterEndpoint["Router Endpoint Decorator"] --> DepRequireFeature["Depends(require_feature)"]
    DepRequireFeature --> DepGetLicense["Depends(get_license_info)"]
    DepGetLicense --> DepGetUser["Depends(get_current_user)"]
    DepGetUser --> UserContext["User Dict Context"]
    UserContext --> BuildInfo["_community_license_info()"]
    BuildInfo --> LicenseInfoModel["LicenseInfo Object"]
    LicenseInfoModel --> PassthroughEval["require_pro / require_feature Pass-through"]
```
*Sources: [app/core/permissions.py:9-15](), [core/licensing/community_stub.py:152-199]()*

---

## 4. Frontend License Store

The frontend authorization state is managed via a Pinia store located at `frontend/src/stores/license.ts` [frontend/src/stores/license.ts:1-138](). Designed as a drop-in match for enterprise builds, the community store operates entirely locally without sending network telemetry or validation requests [frontend/src/stores/license.ts:1-12]().

The store exposes reactive state and actions:
* `licenseInfo`: Initialized with `COMMUNITY_LICENSE_INFO`, fixing the tier to `free` [frontend/src/stores/license.ts:59-71]().
* `hasFeature`: Client-side guard verifying membership in the local `FREE_ACCESS_FEATURES` set (`portfolio_analysis`, `trade_review`) [frontend/src/stores/license.ts:52-56](), [frontend/src/stores/license.ts:91-93]().
* `verifyLicense`: A local mock action returning `true` immediately without network overhead [frontend/src/stores/license.ts:107-111]().
* `setAppToken` / `clearAppToken`: Manages local storage persistence for `app-token` keys [frontend/src/stores/license.ts:96-105]().

### Sources
- [frontend/src/stores/license.ts:1-138]()

---

## 5. Testing and Validation

Unit tests under `tests/unit/core/licensing/test_community_stub.py` validate the licensing stub behavior across models, service semantics, FastAPI dependencies, and quota managers [tests/unit/core/licensing/test_community_stub.py:1-143]().

Tested assertions include:
* Verification that `LicenseInfo.plan` is fixed to `"free"` [tests/unit/core/licensing/test_community_stub.py:40-41]().
* Validation that `is_pro` resolves to `False` while free access features pass and restricted features are blocked [tests/unit/core/licensing/test_community_stub.py:51-62]().
* Concurrency and quota enforcement tests confirming `COMMUNITY_TIER_FEATURES` constraints [tests/unit/core/licensing/test_community_stub.py:97-108]().

### Sources
- [tests/unit/core/licensing/test_community_stub.py:1-143]()

---

# Page: Notifications and Messaging Channels

# Notifications and Messaging Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/notification.py](app/models/notification.py)
- [app/routers/embedded_nanobot.py](app/routers/embedded_nanobot.py)
- [app/routers/intelligent_assistant.py](app/routers/intelligent_assistant.py)
- [app/schemas/intelligent_assistant.py](app/schemas/intelligent_assistant.py)
- [app/services/channel_notifier.py](app/services/channel_notifier.py)
- [app/services/notifications_service.py](app/services/notifications_service.py)
- [app/services/planned_analysis_service.py](app/services/planned_analysis_service.py)
- [core/gateway/adapters/qq_ws.py](core/gateway/adapters/qq_ws.py)
- [core/gateway/router.py](core/gateway/router.py)
- [frontend/src/api/assistant.ts](frontend/src/api/assistant.ts)

</details>



## Purpose and Scope
This page details the notification architecture, real-time push services, multi-channel dispatchers, email integrations, and Instant Messaging (IM) gateway adapters within TradingAgents-CN. The notification subsystem is responsible for persisting system alerts, analysis completion notices, and risk warnings, pushing them via WebSockets or Server-Sent Events (SSE), and dispatching them across external channels (Feishu, DingTalk, WeChat Work, Email, and QQ Bots).

---

## 1. Notification Service and Database Layer

The core notification engine is managed by `NotificationsService` defined in `[app/services/notifications_service.py:19-158]()`. It handles database persistence in MongoDB (`notifications` collection), automatic index management, unread counting, status updates (`read` vs `unread`), and retention cleanup policies.

### Data Model and Persistence
Notifications are structured via Pydantic models in `[app/models/notification.py:25-59]()`:
- `NotificationCreate`: Captures `user_id`, `type` (`analysis`, `alert`, `system`), `title`, `content`, `link`, `source`, `severity`, and `metadata`.
- `NotificationDB`: Represents the MongoDB document including status (`unread`) and `created_at` timestamp.

```
+-------------------------------------------------------------+
|                     NotificationsService                    |
|-------------------------------------------------------------|
| - create_and_publish(payload: NotificationCreate)           |
| - unread_count(user_id: str)                                |
| - list(user_id: str, status, ntype, page, page_size)        |
| - mark_read(user_id: str, notif_id: str)                    |
+-------------------------------------------------------------+
```

When `create_and_publish()` is invoked, it inserts the notification document, ensures MongoDB indexes on `[user_id, created_at]` and `[user_id, status]`, and enforces retention rules (deleting notifications older than 90 days and capping users at a maximum of 1,000 notifications) `[app/services/notifications_service.py:26-114]()`.

Sources: `[app/services/notifications_service.py:19-158]()`, `[app/models/notification.py:25-59]()`

---

## 2. Real-Time Push and WebSocket Integration

To deliver notifications instantly to the Vue frontend, `NotificationsService` triggers a real-time push immediately after database persistence `[app/services/notifications_service.py:63-70]`.

### WebSocket and SSE Streaming
- **WebSockets**: The payload is formatted and pushed via `send_notification_via_websocket` in `[app/services/notifications_service.py:65-66]()`.
- **SSE Heartbeat**: Long-running asynchronous streams (such as intelligent assistant chats and long tool executions) employ `sse_stream_with_heartbeat` in `[app/routers/intelligent_assistant.py:60-116]()`. A background pump task pushes chunks to an `asyncio.Queue`, while `asyncio.wait_for` enforces a 15-second heartbeat (`: keepalive\n\n`) without canceling the underlying generator. This avoids connection drops during heavy quantitative analysis or valuation Excel generation.

Sources: `[app/services/notifications_service.py:63-70]()`, `[app/routers/intelligent_assistant.py:60-116]()`

---

## 3. Multi-Channel Notifier and Webhook Senders

External channel routing is handled by `ChannelNotifier` in `[app/services/channel_notifier.py:25-132]()`. It operates asynchronously via a `fire-and-forget` pattern so that channel delivery failures do not block the main execution flow.

### Channel Dispatch Flow
1. **Configuration Lookup**: Retrieves the user's channel configuration array from the MongoDB collection `user_channel_configs` `[app/services/channel_notifier.py:32-38]()`.
2. **Filtering**: Matches channels that are `enabled` and have subscribed to the given `event_type` (`analysis_complete`, `alert`, `skill_gap`, `system`) `[app/services/channel_notifier.py:120-124]()`.
3. **Concurrent Dispatch**: Gathers tasks using `asyncio.gather(*tasks, return_exceptions=True)` `[app/services/channel_notifier.py:130-131]()`.

```
+-----------------------------------------------------------------------+
|                         ChannelNotifier.dispatch                      |
|-----------------------------------------------------------------------+
|  1. Read user_channel_configs from MongoDB                            |
|  2. Filter: ch.enabled == True and event_type in ch.events            |
|  3. Concurrently invoke senders (Webhook / Email / IM Callback)       |
+-----------------------------------------------------------------------+
```

For Webhook-based channels (`FEISHU`, `DINGTALK`, `WECHATWORK`), `_send_one()` delegates to `send_webhook` in `[app/services/channel_notifier.py:136-141]()`.

Sources: `[app/services/channel_notifier.py:25-147]()`

---

## 4. Email Notifications and Prompt Templates

Email notifications are integrated as a standard channel type (`ChannelType.EMAIL`) within `ChannelNotifier` `[app/services/channel_notifier.py:142-143]()`.

### Implementation Details
- **Email Service Integration**: `_send_email()` retrieves SMTP settings via `EmailService` and invokes `_send_smtp()` `[app/services/channel_notifier.py:171-188]()`.
- **Templates**: Standardized notification and report templates reside in the `prompts/` directory, providing structured markdown and text layouts for automated alert dispatching.

Sources: `[app/services/channel_notifier.py:171-188]()`

---

## 5. Gateway IM Adapters and Routing

To interact with users via external IM platforms (such as QQ bots and Feishu bots), the platform provides `GatewayRouter` in `[core/gateway/router.py:28-349]()` and platform-specific adapters like `QQWebSocketClient` in `[core/gateway/adapters/qq_ws.py:42-295]()`.

### Gateway Router Responsibilities
- **Adapter Registration**: Registers and manages IM platform adapters via `register_adapter()` `[core/gateway/router.py:40-45]()`.
- **Webhook Handling**: Verifies request signatures, parses incoming messages, and executes slash command routing (`/help`) `[core/gateway/router.py:57-97]()`.
- **User Mapping**: Automatically maps IM users to the system's first active user in single-user mode via `_resolve_user()` `[core/gateway/router.py:130-139]()`.
- **Assistant Invocation**: Delegates messages to `chat_with_assistant` inside `IntelligentAssistantService` while binding IM channel contexts via `set_current_im_channel()` `[core/gateway/router.py:141-182]()`.

### QQ WebSocket Client
`QQWebSocketClient` connects directly to the QQ Bot WebSocket gateway without requiring a public IP address. It manages AccessTokens, handles the lifecycle loop (`Hello` -> `Identify` -> `Ready`), and maintains a heartbeat interval `[core/gateway/adapters/qq_ws.py:42-192]()`.

Sources: `[core/gateway/router.py:28-182]`, `[core/gateway/adapters/qq_ws.py:42-192]()`

---

## 6. Natural Language to Code Entity Mapping

The following diagrams illustrate the bridge between natural language operational intent and the underlying code architecture.

### Diagram 1: Notification Generation and Channel Dispatch Pipeline

```mermaid
graph TD
    A["Natural Language Alert"] --> B["NotificationsService.create_and_publish"]
    B --> C["MongoDB notifications collection"]
    B --> D["WebSocket Push app.routers.websocket_notifications"]
    B --> E["ChannelNotifier.dispatch"]
    E --> F["MongoDB user_channel_configs"]
    F --> G["WebhookSender.send_webhook"]
    F --> H["ChannelNotifier._send_email"]
    F --> I["ChannelNotifier._send_im_notification"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G,H,I default;
```
Sources: `[app/services/notifications_service.py:34-96]()`, `[app/services/channel_notifier.py:88-147]()`

### Diagram 2: IM Gateway and Assistant Integration Flow

```mermaid
graph TD
    A["IM Platform Event"] --> B["QQWebSocketClient._connect_and_listen"]
    B --> C["GatewayRouter.handle_webhook"]
    C --> D["GatewayRouter._resolve_user"]
    C --> E["GatewayRouter._invoke_assistant"]
    E --> F["IntelligentAssistantService.chat_with_assistant"]
    E --> G["GatewayRouter.send_im_notification"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G default;
```
Sources: `[core/gateway/router.py:57-182]()`, `[core/gateway/adapters/qq_ws.py:150-192]()`

---

# Page: Usage Statistics and Quotas

# Usage Statistics and Quotas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/usage_statistics.py](app/routers/usage_statistics.py)
- [app/services/database/cleanup.py](app/services/database/cleanup.py)
- [app/services/usage_statistics_service.py](app/services/usage_statistics_service.py)
- [core/tools/implementations/assistant_ops/token_usage.py](core/tools/implementations/assistant_ops/token_usage.py)
- [frontend/src/api/usage.ts](frontend/src/api/usage.ts)
- [tradingagents/config/config_manager.py](tradingagents/config/config_manager.py)
- [tradingagents/config/mongodb_storage.py](tradingagents/config/mongodb_storage.py)
- [tradingagents/config/usage_models.py](tradingagents/config/usage_models.py)
- [utils/data_config.py](utils/data_config.py)

</details>



This page documents the usage statistics service, token usage tracking models, quota resolution mechanisms (including JDYUN mode support), assistant integration tools, database cleanup routines, and frontend API bindings for the TradingAgents-CN platform.

---

## 1. Usage Statistics Service and Data Models

The usage statistics subsystem tracks Large Language Model (LLM) token consumption (input/output tokens), request counts, and financial costs across different providers and models. The core persistence layer relies on MongoDB collections (`token_usage`), managed via `UsageStatisticsService` [app/services/usage_statistics_service.py:17-182] and structured data models [tradingagents/config/usage_models.py:1-46].

### Core Data Models
- **`UsageRecord`**: Represents a single LLM invocation event, storing timestamp, provider, model name, input/output tokens, cost, currency, session ID, and analysis type [tradingagents/config/usage_models.py:12-23].
- **`UsageStatistics`**: Aggregate statistics container holding total requests, total input/output tokens, cumulative costs, currency breakdowns (`cost_by_currency`), and granular grouping dictionaries (`by_provider`, `by_model`, `by_date`) [frontend/src/api/usage.ts:21-30].

### Service Implementation
`UsageStatisticsService` provides asynchronous methods to record usage events and aggregate statistics over sliding time windows (e.g., last $N$ days) [app/services/usage_statistics_service.py:17-182]:
- `add_usage_record()`: Inserts raw `UsageRecord` documents into the MongoDB `token_usage` collection [app/services/usage_statistics_service.py:24-37].
- `get_usage_statistics()`: Queries records within a date range, utilizing `defaultdict` accumulators to aggregate metrics by provider, model name, and date [app/services/usage_statistics_service.py:79-182].

```mermaid
graph TD
    A["LLMInvocation"] --> B["UsageStatisticsService"]
    B -->|add_usage_record| C["MongoDB token_usage collection"]
    C -->|get_usage_statistics| D["UsageStatistics Aggregation"]
    D --> E["by_provider / by_model / by_date"]

    subgraph "Code Entity Space"
        B["app.services.usage_statistics_service.UsageStatisticsService"]
        C["app.core.database.get_mongo_db()"]
        D["app.models.config.UsageStatistics"]
    end
```
*Sources: `app/services/usage_statistics_service.py`, `tradingagents/config/usage_models.py`*

---

## 2. FastAPI Usage Statistics Router and Quota Resolution

The FastAPI router exposes REST endpoints under `/api/usage` for dashboards, record filtering, and cost breakdowns [app/routers/usage_statistics.py:17-200].

### Quota Resolution (`_resolve_token_quota`)
To support specialized enterprise deployments (such as JDYUN mode), the router and assistant tools resolve token quota ceilings dynamically from environment variables:
- **JDYUN Mode**: When `JDYUN_MODE` is enabled, the quota ceiling is read from `JDYUN_TOKEN_QUOTA` [app/routers/usage_statistics.py:29-35].
- **Standard Mode**: Returns `0` (unlimited quota by default, extensible via the licensing module) [app/routers/usage_statistics.py:34-35].

### Key Endpoints
- `GET /api/usage/stats`: Returns KPI-friendly summary metrics (`used_tokens`, `quota_tokens`, `percentage`, `reset_at`) tailored for dashboard widgets [app/routers/usage_statistics.py:38-85].
- `GET /api/usage/records`: Retrieves filtered log entries supporting query parameters for provider, model name, date ranges, and pagination limits [app/routers/usage_statistics.py:88-123].
- `GET /api/usage/cost/by-provider` & `GET /api/usage/cost/by-model`: Aggregates cost metrics across distinct providers and models [app/routers/usage_statistics.py:150-186].

```mermaid
graph TD
    Client["Frontend Dashboard /api/usage"] --> Router["app.routers.usage_statistics"]
    Router --> Service["app.services.usage_statistics_service"]
    Router --> Quota["_resolve_token_quota()"]
    Quota --> Env["JDYUN_TOKEN_QUOTA Env Var"]
    Service --> Mongo["MongoDB token_usage"]

    subgraph "Code Entity Space"
        Router["app.routers.usage_statistics.get_usage_stats"]
        Service["app.services.usage_statistics_service.UsageStatisticsService"]
    end
```
*Sources: `app/routers/usage_statistics.py`, `app/services/usage_statistics_service.py`*

---

## 3. Intelligent Assistant Token Usage Tool

The platform includes an assistant-operable tool that allows conversational AI agents to inspect current token consumption and remaining quotas directly [core/tools/implementations/assistant_ops/token_usage.py:1-77].

### Tool Definition (`get_token_usage`)
Registered under the `assistant_ops` category with `tool_id="get_token_usage"`, this function is invoked when users query consumption metrics in natural language (e.g., *"How many tokens have I used today?"* or *"What is my remaining quota?"*) [core/tools/implementations/assistant_ops/token_usage.py:46-77]:
- **Parameters**: Accepts a `days` integer parameter (defaulting to `7` days, with support for `1` for today, `7` for this week, or `30` for this month) [core/tools/implementations/assistant_ops/token_usage.py:72-77].
- **Execution Flow**: Calls `usage_statistics_service.get_usage_statistics()` and compares aggregate totals against `_resolve_token_quota()` to output structured text summaries containing usage rates, model breakdowns, and warning thresholds [core/tools/implementations/assistant_ops/token_usage.py:78-156].

```mermaid
graph TD
    NL["Natural Language Query: 'How many tokens left?'"] --> Tool["core.tools.implementations.assistant_ops.token_usage.get_token_usage"]
    Tool --> Svc["app.services.usage_statistics_service.UsageStatisticsService"]
    Tool --> Quota["_resolve_token_quota()"]
    Tool --> Formatter["Markdown Summary Formatter"]
    Formatter --> Response["Assistant Response Output"]

    subgraph "Code Entity Space"
        Tool["core.tools.implementations.assistant_ops.token_usage.get_token_usage"]
        Svc["app.services.usage_statistics_service.usage_statistics_service"]
    end
```
*Sources: `core/tools/implementations/assistant_ops/token_usage.py`*

---

## 4. Database Cleanup and Retention Jobs

To prevent unbounded growth of historical data and token logs, automated cleanup routines purge expired records from MongoDB [app/services/database/cleanup.py:1-99].

### Cleanup Operations
- **`cleanup_old_data(days)`**: Deletes completed or failed analysis tasks, user sessions, and login attempts older than the specified retention threshold [app/services/database/cleanup.py:12-42].
- **`cleanup_analysis_results(days)`**: Cleans up expired analysis tasks and corresponding result records in `analysis_results` [app/services/database/cleanup.py:44-68].
- **`cleanup_operation_logs(days)`**: Purges expired user sessions, login attempts, and operation audit logs [app/services/database/cleanup.py:71-97].

*Sources: `app/services/database/cleanup.py`*

---

## 5. Frontend Usage Integration

The Vue 3 frontend provides API clients to consume usage data and render metrics in operational dashboards [frontend/src/api/usage.ts:1-105].

### API Client Functions (`frontend/src/api/usage.ts`)
- **`getUsageRecords(params)`**: Fetches paginated usage records filtered by provider, model, or date range [frontend/src/api/usage.ts:35-46].
- **`getUsageStatistics(params)`**: Queries aggregated usage statistics for a given number of days [frontend/src/api/usage.ts:51-60].
- **`getCostByProvider(days)` / `getCostByModel(days)` / `getDailyCost(days)`**: Requests specialized cost distributions for chart rendering [frontend/src/api/usage.ts:65-93].
- **`deleteOldRecords(days)`**: Invokes administrative cleanup routes for data retention management [frontend/src/api/usage.ts:98-104].

*Sources: `frontend/src/api/usage.ts`*

---

# Page: Glossary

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