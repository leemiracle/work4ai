<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [README.zh_Hant.md](README.zh_Hant.md)
- [assets/product/AutoTradingAgent.png](assets/product/AutoTradingAgent.png)
- [assets/product/Model_Configuration.png](assets/product/Model_Configuration.png)
- [assets/product/agent_market.png](assets/product/agent_market.png)
- [assets/product/homepage.png](assets/product/homepage.png)
- [assets/product/superagent.png](assets/product/superagent.png)
- [assets/valuecell.png](assets/valuecell.png)
- [docs/CONFIGURATION_GUIDE.md](docs/CONFIGURATION_GUIDE.md)
- [frontend/src-tauri/tauri.conf.json](frontend/src-tauri/tauri.conf.json)
- [python/pyproject.toml](python/pyproject.toml)
- [python/uv.lock](python/uv.lock)
- [python/valuecell/adapters/assets/baostock_adapter.py](python/valuecell/adapters/assets/baostock_adapter.py)
- [python/valuecell/adapters/assets/types.py](python/valuecell/adapters/assets/types.py)

</details>



## Purpose and Scope

ValueCell is a **desktop-based, multi-agent financial platform** that combines AI-powered analysis, trading automation, and market research capabilities. This document provides a comprehensive overview of the system's architecture, core components, and design patterns.

ValueCell is implemented as a **hybrid desktop application** with:
- **Tauri runtime** wrapping a React-based frontend
- **Python FastAPI backend** hosting the agent orchestration engine
- **Specialized financial agents** for research, trading, and market monitoring
- **Local-first data storage** with SQLite, LanceDB, and file-based knowledge repositories

For detailed information on specific subsystems:
- Configuration and LLM provider management → [Configuration System](#2)
- Agent orchestration and execution → [Agent Orchestration](#3.1)
- Trading strategy execution → [Strategy Trading System](#3.4)
- Frontend architecture and real-time communication → [Frontend Application](#4)

**Sources:** [README.md:38-44](), [python/pyproject.toml:6-8](), [frontend/src-tauri/tauri.conf.json:1-11]()

---

## System Architecture

ValueCell employs a **three-tier architecture** with clear separation between presentation, orchestration, and execution layers.

### High-Level Component Map

```mermaid
graph TB
    subgraph "Desktop Layer"
        TauriRuntime["Tauri Runtime<br/>(Rust)"]
        ReactApp["React Application<br/>(TypeScript + Bun)"]
    end
    
    subgraph "Backend Layer"
        FastAPIApp["FastAPI Application<br/>main.py"]
        AgentOrchestrator["AgentOrchestrator<br/>orchestration/orchestrator.py"]
        SuperAgent["SuperAgent<br/>orchestration/super_agent.py"]
        ExecutionPlanner["ExecutionPlanner<br/>orchestration/planner.py"]
        TaskExecutor["TaskExecutor<br/>orchestration/executor.py"]
    end
    
    subgraph "Agent Layer"
        StrategyAgent["StrategyAgent<br/>agents/strategy/"]
        ResearchAgent["ResearchAgent<br/>agents/research/"]
        NewsAgent["NewsAgent<br/>agents/news/"]
    end
    
    subgraph "Infrastructure Layer"
        ModelFactory["ModelFactory<br/>config/model_factory.py"]
        ConfigManager["ConfigManager<br/>config/manager.py"]
        SQLiteDB[("SQLite DB<br/>valuecell.db")]
        LanceDB[("LanceDB<br/>vector storage")]
        KnowledgeFS[(".knowledge/<br/>file storage")]
    end
    
    TauriRuntime --> FastAPIApp
    ReactApp --> TauriRuntime
    FastAPIApp --> AgentOrchestrator
    AgentOrchestrator --> SuperAgent
    AgentOrchestrator --> ExecutionPlanner
    ExecutionPlanner --> TaskExecutor
    TaskExecutor --> StrategyAgent
    TaskExecutor --> ResearchAgent
    TaskExecutor --> NewsAgent
    
    AgentOrchestrator --> ModelFactory
    StrategyAgent --> ModelFactory
    ResearchAgent --> ModelFactory
    
    AgentOrchestrator --> ConfigManager
    ConfigManager --> ModelFactory
    
    StrategyAgent --> SQLiteDB
    ResearchAgent --> LanceDB
    ResearchAgent --> KnowledgeFS
```

**Sources:** [python/valuecell/orchestration/orchestrator.py](), [python/valuecell/config/manager.py](), [frontend/src-tauri/tauri.conf.json]()

### Application Lifecycle

The Tauri application manages the complete lifecycle of the Python backend:

| Stage | Component | Responsibility |
|-------|-----------|----------------|
| **Startup** | `TauriRuntime` | Launches Python backend via `uv run` |
| **Backend Init** | `FastAPI.lifespan` | Initializes database, loads configuration |
| **Agent Discovery** | `RemoteConnections` | Loads agent cards from `configs/agent_cards/` |
| **Ready** | `AgentOrchestrator` | Begins accepting user requests |
| **Shutdown** | `TauriRuntime` | Gracefully terminates backend process |

**Sources:** [frontend/src-tauri/tauri.conf.json:29-31](), [python/valuecell/api/main.py]()

---

## Core Components

### Desktop Application Layer

ValueCell uses **Tauri 2.x** to create a native desktop application that embeds a web-based frontend.

```mermaid
graph LR
    TauriApp["Tauri App<br/>tauri.conf.json"]
    ReactBuild["React Build<br/>build/client/"]
    PythonBackend["Python Backend<br/>bundled in resources/"]
    UVBinary["uv binary<br/>bundled in externalBin/"]
    
    TauriApp --> ReactBuild
    TauriApp --> PythonBackend
    TauriApp --> UVBinary
    
    UVBinary -.->|executes| PythonBackend
```

**Key configuration:**
- Product name: `ValueCell` (version `0.1.18`)
- Minimum window size: 1300×780 pixels
- Bundled resources: Python code at `../../python` → `backend/`
- External binary: `uv` package manager for Python execution
- Update mechanism: GitHub releases with `createUpdaterArtifacts: true`

**Sources:** [frontend/src-tauri/tauri.conf.json:4-46]()

### Backend Orchestration Layer

The orchestration layer implements a **hierarchical decision-making pipeline**:

```mermaid
sequenceDiagram
    participant User
    participant AgentOrchestrator
    participant SuperAgent
    participant ExecutionPlanner
    participant TaskExecutor
    participant SpecializedAgent
    
    User->>AgentOrchestrator: process_user_input(UserInput)
    AgentOrchestrator->>SuperAgent: run(user_input)
    
    alt Simple Query
        SuperAgent-->>AgentOrchestrator: ANSWER decision
        AgentOrchestrator-->>User: Direct response
    else Complex Query
        SuperAgent-->>AgentOrchestrator: HANDOFF_TO_PLANNER
        AgentOrchestrator->>ExecutionPlanner: create_plan(user_input)
        ExecutionPlanner-->>AgentOrchestrator: ExecutionPlan
        
        loop For each task
            AgentOrchestrator->>TaskExecutor: execute_task(task)
            TaskExecutor->>SpecializedAgent: A2A protocol message
            SpecializedAgent-->>TaskExecutor: Stream responses
            TaskExecutor-->>AgentOrchestrator: Stream events
            AgentOrchestrator-->>User: SSE events
        end
    end
```

**Orchestration components:**

| Class | File | Purpose |
|-------|------|---------|
| `AgentOrchestrator` | `orchestration/orchestrator.py` | Main coordinator; manages conversation state and execution context |
| `SuperAgent` | `orchestration/super_agent.py` | Intent triage; decides ANSWER vs HANDOFF_TO_PLANNER |
| `ExecutionPlanner` | `orchestration/planner.py` | Task decomposition; creates multi-step execution plans |
| `TaskExecutor` | `orchestration/executor.py` | Task execution; communicates with agents via A2A protocol |

**Sources:** [python/valuecell/orchestration/](), Diagram 2 from context

### Agent Layer

Specialized agents implement domain-specific capabilities:

```mermaid
graph TB
    BaseAgent["BaseAgent<br/>abstract interface"]
    
    StrategyAgent["StrategyAgent<br/>agents/strategy/agent.py"]
    ResearchAgent["ResearchAgent<br/>agents/research/agent.py"]
    NewsAgent["NewsAgent<br/>agents/news/agent.py"]
    
    BaseAgent --> StrategyAgent
    BaseAgent --> ResearchAgent
    BaseAgent --> NewsAgent
    
    StrategyAgent --> StrategyRuntime["StrategyRuntime<br/>strategy/runtime.py"]
    ResearchAgent --> RAGPipeline["RAG Pipeline<br/>research/document_processor.py"]
    NewsAgent --> NewsScheduler["NewsScheduler<br/>news/scheduler.py"]
    
    StrategyRuntime --> DecisionCoordinator["DecisionCoordinator<br/>strategy/coordinator.py"]
    StrategyRuntime --> ExecutionGateway["ExecutionGateway<br/>strategy/gateway.py"]
    
    ExecutionGateway --> CCXT["CCXT<br/>exchange integration"]
```

**Agent capabilities:**

| Agent | Primary Function | Key Dependencies |
|-------|------------------|------------------|
| **StrategyAgent** | Automated trading with LLM or grid logic | CCXT, ModelFactory, SQLite |
| **ResearchAgent** | Document analysis and fundamental research | LanceDB, Agno, ModelFactory |
| **NewsAgent** | Scheduled market monitoring and alerts | Market data adapters, ModelFactory |

**Sources:** [python/valuecell/agents/](), [README.md:81-86]()

### Configuration System

ValueCell implements a **three-tier configuration hierarchy** with runtime provider management:

```mermaid
graph TB
    EnvVars["Environment Variables<br/>highest priority"]
    EnvFile[".env File<br/>user configuration"]
    YAMLFiles["YAML Files<br/>configs/*.yaml"]
    
    ConfigLoader["ConfigLoader<br/>config/loader.py"]
    ConfigManager["ConfigManager<br/>config/manager.py"]
    ModelFactory["ModelFactory<br/>config/model_factory.py"]
    
    EnvVars --> ConfigLoader
    EnvFile --> ConfigLoader
    YAMLFiles --> ConfigLoader
    
    ConfigLoader --> ConfigManager
    ConfigManager --> ModelFactory
    
    ModelFactory --> OpenRouter["OpenRouter Provider"]
    ModelFactory --> SiliconFlow["SiliconFlow Provider"]
    ModelFactory --> Google["Google Gemini Provider"]
    ModelFactory --> OpenAI["OpenAI Provider"]
    ModelFactory --> Azure["Azure Provider"]
    ModelFactory --> DeepSeek["DeepSeek Provider"]
    ModelFactory --> DashScope["DashScope Provider"]
```

**Configuration resolution:**
1. `ConfigLoader` merges sources by priority: ENV → `.env` → YAML
2. `ConfigManager` validates and provides runtime access
3. `ModelFactory` abstracts LLM providers with auto-detection and fallback

**Supported providers:** OpenRouter, SiliconFlow, Google Gemini, OpenAI, Azure, DeepSeek, DashScope (7+ providers)

**Sources:** [python/valuecell/config/](), [docs/CONFIGURATION_GUIDE.md:1-78](), Diagram 4 from context

### Data Persistence Layer

ValueCell uses a **hybrid storage architecture** optimized for different data types:

| Storage System | Location | Purpose | Data Types |
|----------------|----------|---------|------------|
| **SQLite** | `valuecell.db` | Relational data | Strategies, trades, portfolios, conversations |
| **LanceDB** | `lancedb/` | Vector embeddings | Document embeddings, semantic search |
| **File System** | `.knowledge/` | Unstructured data | Documents, market data cache |

**Platform-specific paths:**
- **macOS:** `~/Library/Application Support/ValueCell/`
- **Linux:** `~/.config/valuecell/`
- **Windows:** `%APPDATA%\ValueCell\`

**Sources:** [README.md:134-145](), [.gitignore:209-217]()

---

## Technology Stack

### Backend Stack

```mermaid
graph TB
    subgraph "Core Framework"
        Python["Python 3.12+"]
        FastAPI["FastAPI 0.104+<br/>async web framework"]
        Uvicorn["Uvicorn<br/>ASGI server"]
        Pydantic["Pydantic 2.0+<br/>data validation"]
    end
    
    subgraph "AI/ML Layer"
        Agno["Agno 2.1.4<br/>agent framework"]
        A2ASDK["a2a-sdk 0.3.4<br/>agent protocol"]
        ModelProviders["LLM Providers<br/>OpenAI, Google, etc."]
    end
    
    subgraph "Financial Data"
        YFinance["yfinance 0.2.65+<br/>US market data"]
        AKShare["akshare 1.17.87+<br/>CN/HK market data"]
        BaoStock["baostock 0.8.9<br/>CN market data"]
        CCXT["ccxt 4.5.15+<br/>crypto exchanges"]
    end
    
    subgraph "Storage"
        SQLAlchemy["SQLAlchemy 2.0.43+<br/>ORM"]
        Aiosqlite["aiosqlite 0.19.0+<br/>async SQLite"]
        LanceDBLib["lancedb<br/>vector storage"]
    end
    
    subgraph "Document Processing"
        Unstructured["unstructured 0.18.15+<br/>document parsing"]
        Crawl4AI["crawl4ai 0.7.4+<br/>web scraping"]
        Edgartools["edgartools 4.12.2+<br/>SEC filings"]
    end
    
    Python --> FastAPI
    FastAPI --> Uvicorn
    FastAPI --> Pydantic
    
    Agno --> A2ASDK
    Agno --> ModelProviders
```

**Core dependencies** (from `pyproject.toml`):

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **Web Framework** | `fastapi` | ≥0.104.0 | REST API and SSE streaming |
| **AI Framework** | `agno` | ≥2.0, <3.0 | Agent orchestration and LLM integration |
| **Agent Protocol** | `a2a-sdk` | ≥0.3.4 | Standardized agent-to-agent communication |
| **Validation** | `pydantic` | ≥2.0.0 | Request/response validation |
| **Database** | `sqlalchemy` | ≥2.0.43 | ORM for strategy persistence |
| **Vector DB** | `lancedb` | (via agno) | Embedding storage for RAG |
| **Trading** | `ccxt` | ≥4.5.15 | Multi-exchange connectivity |

**Sources:** [python/pyproject.toml:11-34](), [python/uv.lock:1-8]()

### Frontend Stack

```mermaid
graph TB
    subgraph "Build Tools"
        Bun["Bun<br/>package manager + runtime"]
        TypeScript["TypeScript<br/>type safety"]
    end
    
    subgraph "UI Framework"
        React["React 18<br/>component framework"]
        ReactRouter["React Router<br/>navigation"]
        TanStackQuery["TanStack Query<br/>server state"]
    end
    
    subgraph "State Management"
        AgentStore["AgentConversationsStore<br/>hierarchical agent state"]
        Mutative["mutative<br/>immutable updates"]
    end
    
    subgraph "Communication"
        SSEClient["SSEClient<br/>EventSource wrapper"]
        FetchAPI["Fetch API<br/>REST client"]
    end
    
    subgraph "UI Components"
        TailwindCSS["Tailwind CSS<br/>utility styling"]
        ShadcnUI["shadcn/ui<br/>component library"]
        Markdown["react-markdown<br/>content rendering"]
    end
    
    Bun --> React
    TypeScript --> React
    React --> ReactRouter
    React --> TanStackQuery
    React --> AgentStore
    AgentStore --> Mutative
    React --> SSEClient
    React --> FetchAPI
    React --> TailwindCSS
    React --> ShadcnUI
    React --> Markdown
```

**Key frontend patterns:**
- **SSE Streaming:** `SSEClient` wraps native `EventSource` for real-time updates
- **State Management:** `AgentConversationsStore` maintains conversation → thread → task → items hierarchy
- **API Layer:** React Query caches REST responses; SSE bypasses cache for live data
- **Dynamic Rendering:** `COMPONENT_RENDERER_MAP` maps event types to React components

**Sources:** [frontend/package.json](), Diagram 5 from context

### Desktop Runtime

**Tauri 2.x configuration:**

| Property | Value | Purpose |
|----------|-------|---------|
| **Bundle ID** | `com.valuecell.valuecellapp` | Application identifier |
| **Version** | `0.1.18` | Synchronized with backend version |
| **Build Command** | `sh scripts/pre-build.sh && bun run build` | Frontend compilation |
| **Dev URL** | `http://localhost:1420` | Development server |
| **External Binaries** | `binaries/uv` | Bundled Python package manager |
| **Resources** | `../../python` → `backend/` | Python code bundling |

**Update mechanism:**
- Auto-updater enabled via `createUpdaterArtifacts: true`
- Release artifacts published to GitHub
- Public key verification: `dW50cnVzdGVkIGNvbW1lbnQ...`

**Sources:** [frontend/src-tauri/tauri.conf.json:1-62]()

---

## Data Flow Patterns

### Request Processing Flow

ValueCell implements a **dual-channel communication pattern** for user interactions:

```mermaid
sequenceDiagram
    participant Frontend
    participant FastAPI
    participant AgentOrchestrator
    participant ExecutionPlanner
    participant SpecializedAgent
    participant LLMProvider
    participant Database
    
    Frontend->>FastAPI: POST /agent/stream<br/>UserInput
    FastAPI->>AgentOrchestrator: process_user_input()
    AgentOrchestrator->>ExecutionPlanner: create_plan()
    ExecutionPlanner->>LLMProvider: Planning LLM call
    LLMProvider-->>ExecutionPlanner: ExecutionPlan
    
    loop For each task in plan
        AgentOrchestrator->>SpecializedAgent: Execute via A2A
        SpecializedAgent->>LLMProvider: Task LLM call
        LLMProvider-->>SpecializedAgent: Response stream
        SpecializedAgent->>Database: Persist results
        SpecializedAgent-->>AgentOrchestrator: SSEData events
        AgentOrchestrator-->>FastAPI: Stream events
        FastAPI-->>Frontend: Server-Sent Events
    end
    
    AgentOrchestrator->>Database: Save conversation
    AgentOrchestrator-->>FastAPI: Done event
    FastAPI-->>Frontend: Connection close
```

**Communication channels:**
1. **SSE (Server-Sent Events):** Real-time streaming at `/agent/stream`
2. **REST API:** Configuration and queries at `/models/*`, `/strategies/*`, etc.

**Sources:** Diagram 2 and Diagram 6 from context, [python/valuecell/api/routes/agent_stream.py]()

### Trading Execution Flow

The trading subsystem implements a **continuous decision cycle** architecture:

```mermaid
graph TB
    StrategyAgent["StrategyAgent"]
    StrategyRuntime["StrategyRuntime"]
    DecisionCoordinator["DecisionCoordinator"]
    
    Portfolio["PortfolioService<br/>in-memory positions"]
    Features["FeaturesPipeline<br/>market indicators"]
    Composer["Composer<br/>LLM or grid logic"]
    Gateway["ExecutionGateway<br/>live or paper"]
    
    StreamController["StreamController<br/>lifecycle manager"]
    Persistence["StrategyPersistence<br/>database layer"]
    
    StrategyAgent --> StrategyRuntime
    StrategyRuntime --> DecisionCoordinator
    StrategyRuntime --> StreamController
    
    DecisionCoordinator --> Portfolio
    DecisionCoordinator --> Features
    DecisionCoordinator --> Composer
    DecisionCoordinator --> Gateway
    
    StreamController --> Persistence
    
    Gateway --> Exchange[("Exchange APIs<br/>Binance, OKX, etc.")]
    Persistence --> SQLite[("SQLite<br/>strategy tables")]
```

**Decision cycle steps:**
1. **Fetch Portfolio:** Load current positions and cash balance
2. **Compute Features:** Calculate technical indicators (candles, RSI, MACD, etc.)
3. **Compose Trade:** LLM analyzes context → generates trade instructions
4. **Execute Orders:** Gateway routes to exchange (live) or simulates (paper)
5. **Update State:** Apply fills to portfolio; persist cycle results

**Persistence tables:**
- `strategies` - Strategy metadata
- `strategy_holdings` - Position snapshots
- `strategy_portfolio` - Portfolio snapshots
- `strategy_compose_cycles` - Decision cycle history
- `strategy_instructions` - Trade instruction logs

**Sources:** Diagram 3 from context, [python/valuecell/agents/strategy/]()

---

## Key Design Patterns

### Agent-to-Agent (A2A) Protocol

ValueCell uses the **A2A SDK** for standardized agent communication, enabling interoperability with frameworks like LangChain and Agno.

**A2A Message Types:**
- `task.created` - New task assigned to agent
- `task.updated` - Task status change
- `task.completed` - Task finished successfully
- `task.failed` - Task encountered error
- `stream.data` - Incremental response data
- `stream.end` - Stream completion marker

**Sources:** [python/uv.lock:11-31]() (a2a-sdk dependency)

### Provider Abstraction with Fallback

The `ModelFactory` implements the **factory pattern** with automatic provider selection and fallback:

```mermaid
graph LR
    Agent["Agent Request"]
    ModelFactory["ModelFactory"]
    
    Primary["Primary Provider<br/>auto-detected"]
    Fallback1["Fallback 1"]
    Fallback2["Fallback 2"]
    
    Agent --> ModelFactory
    ModelFactory -->|1st attempt| Primary
    ModelFactory -->|2nd attempt| Fallback1
    ModelFactory -->|3rd attempt| Fallback2
    
    Primary -.->|failure| Fallback1
    Fallback1 -.->|failure| Fallback2
```

**Auto-detection priority:**
1. OpenRouter
2. SiliconFlow
3. Google Gemini
4. OpenAI
5. Azure
6. DeepSeek
7. DashScope

**Configuration override:**
```bash
PRIMARY_PROVIDER=siliconflow
FALLBACK_PROVIDERS=google,openai
```

**Sources:** [docs/CONFIGURATION_GUIDE.md:319-395](), [python/valuecell/config/manager.py]()

### Hierarchical State Management

The frontend uses a **normalized, hierarchical state structure** optimized for SSE streaming:

```
AgentConversationsStore
├── conversations (Map<id, Conversation>)
│   └── threads (Map<id, Thread>)
│       └── tasks (Map<id, Task>)
│           └── items (Array<ChatItem>)
```

**State update pattern:**
1. SSE event arrives with `conversationId`, `threadId`, `taskId`
2. Store navigates hierarchy to target location
3. `mutative` library provides immutable updates
4. React re-renders affected components only

This design enables **efficient incremental updates** during long-running agent executions without full state replacement.

**Sources:** Diagram 5 from context, [frontend/src/stores/]()

---

## Security and Data Privacy

ValueCell implements a **local-first architecture** to protect sensitive data:

| Data Type | Storage Location | Access Control |
|-----------|------------------|----------------|
| **API Keys** | `.env` file (local device) | File system permissions |
| **Trade History** | `valuecell.db` (local device) | SQLite file permissions |
| **Documents** | `.knowledge/` (local device) | File system permissions |
| **Embeddings** | `lancedb/` (local device) | Directory permissions |

**Network communication:**
- **Outbound only:** App initiates all connections to LLM providers and exchanges
- **No telemetry:** No data sent to ValueCell servers (except update checks)
- **HTTPS required:** All API communications use TLS encryption

**Exchange API security:**
- API keys stored locally in `.env`
- Keys never logged or transmitted to third parties
- Users responsible for key rotation and permissions (recommend read-only + trading, no withdrawal)

**Sources:** [README.md:127-130](), [.gitignore:138-145]()

---

## Deployment and Distribution

### Desktop Application Packaging

ValueCell bundles the complete stack into a **single executable** using Tauri:

**Bundled components:**
- Tauri runtime (Rust binary)
- React frontend (compiled static assets)
- Python backend (source code)
- `uv` package manager (platform-specific binary)
- Configuration templates (`.env.example`, YAML defaults)

**Platform targets:**
- **macOS:** `.dmg` installer (Universal binary for Intel/Apple Silicon)
- **Windows:** `.msi` installer via NSIS
- **Linux:** `.AppImage` or `.deb` package

**Update mechanism:**
1. App checks `https://github.com/ValueCell-ai/valuecell/releases/latest/download/latest.json`
2. Compares version with current `0.1.18`
3. If newer, downloads and verifies signature
4. Prompts user to install update

**Sources:** [frontend/src-tauri/tauri.conf.json:23-53]()

### Development Workflow

**Prerequisites:**
- Python 3.12+ with `uv` package manager
- Bun for frontend development
- Rust toolchain for Tauri builds

**Quick start commands:**

| Platform | Command | Purpose |
|----------|---------|---------|
| **Linux/macOS** | `bash start.sh` | Launch full stack |
| **Windows** | `.\start.ps1` | Launch full stack (PowerShell) |
| **Development** | `bun run dev:tauri` | Frontend hot-reload mode |

**Sources:** [README.md:156-184]()

---

## System Requirements and Constraints

### Runtime Requirements

**Minimum specifications:**
- **Display:** 1300×780 pixels
- **Python:** 3.12 or higher
- **Memory:** 4GB RAM recommended
- **Storage:** 500MB for app + variable for data

### Current Limitations

**Trading:**
- Only supports **leverage/perpetual contract trading** (spot simulated as 1x contracts)
- Users must ensure sufficient balance in perpetual contract accounts
- Supported exchanges: Binance (fully tested), Hyperliquid (fully tested), OKX (fully tested), others (partially tested)

**Market data:**
- US markets: via `yfinance`
- China markets: via `akshare`, `baostock`
- Crypto markets: via `ccxt`
- Other markets: limited or no support

**LLM providers:**
- Requires at least one provider API key
- Free tier limits may affect usage
- Fallback requires multiple provider credentials

**Sources:** [README.md:110-125](), [python/valuecell/adapters/assets/types.py:16-31]()

---

## Version Information

**Current version:** `0.1.18` (synchronized across Tauri, Python package, and release artifacts)

**Release cadence:** Continuous deployment via GitHub Actions

**Compatibility:**
- Configuration files: Forward-compatible within 0.1.x series
- Database schema: May require migration between versions (manual cleanup instructions in README)
- Agent protocol: A2A SDK 0.3.4+ compatible

**Sources:** [frontend/src-tauri/tauri.conf.json:4](), [python/pyproject.toml:7]()

---

