<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 1 Overview · fetched 2026-11-12 -->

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

