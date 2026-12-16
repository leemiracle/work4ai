<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/ai-hedge-fund · page 3 Backend Components · fetched 2026-11-19 -->

# Backend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/backend/README.md](app/backend/README.md)
- [app/backend/__init__.py](app/backend/__init__.py)
- [app/backend/models/__init__.py](app/backend/models/__init__.py)
- [app/backend/models/schemas.py](app/backend/models/schemas.py)
- [app/backend/routes/health.py](app/backend/routes/health.py)
- [app/backend/routes/hedge_fund.py](app/backend/routes/hedge_fund.py)
- [app/backend/services/__init__.py](app/backend/services/__init__.py)
- [app/backend/services/graph.py](app/backend/services/graph.py)
- [app/frontend/src/hooks/use-flow-connection.ts](app/frontend/src/hooks/use-flow-connection.ts)
- [app/frontend/src/services/backtest-api.ts](app/frontend/src/services/backtest-api.ts)
- [app/frontend/src/services/types.ts](app/frontend/src/services/types.ts)
- [src/agents/portfolio_manager.py](src/agents/portfolio_manager.py)
- [src/backtester.py](src/backtester.py)
- [src/main.py](src/main.py)
- [src/utils/visualize.py](src/utils/visualize.py)

</details>



This page provides an overview of the backend Python modules and their responsibilities. The backend is organized into four main subsystems: the CLI interface for terminal-based execution, the backtesting engine for historical simulations, the LangGraph orchestration layer that coordinates multi-agent workflows, and the FastAPI endpoints that serve the web frontend.

Detailed documentation for each subsystem:
- **[Main Application & CLI](#3.1)** — Document the `main.py` entrypoint, CLI interface, and `run_hedge_fund` workflow orchestration.
- **[Backtesting Engine](#3.2)** — Explain the modular `BacktestEngine` implementation in `src/backtesting/`, daily iteration logic, trade execution, performance metrics calculation (Sharpe, Sortino, max drawdown), and benchmark comparison.
- **[Agent Graph Orchestration](#3.3)** — Detail how LangGraph workflows are compiled from `graph_nodes`/`edges`, execution order, and `StateGraph` patterns.
- **[API Endpoints](#3.4)** — Document FastAPI routes (`/hedge-fund/run`, `/backtest`, `/agents`), request schemas, SSE response streaming, and supporting routes (flows, storage, API keys).

For the individual AI agents that execute analysis, see **[AI Agents](#4)**. For the broader backend architecture including database and API structure, see **[Backend Architecture](#2.2)**.

---

## Architecture Overview

The backend is structured around two execution modes: **CLI execution** for local testing and **API execution** for the web frontend. Both modes share core orchestration and agent logic but differ in their entry points and state management.

**Diagram: Backend Module Organization**

```mermaid
graph TB
    subgraph "Entry Points"
        CLI_MAIN["main.py<br/>run_hedge_fund()"]
        CLI_BT["backtester.py<br/>run_backtest()"]
        API_RUN["POST /hedge-fund/run<br/>routes/hedge_fund.py"]
        API_BT["POST /hedge-fund/backtest<br/>routes/hedge_fund.py"]
    end

    subgraph "Orchestration Layer"
        CW["create_workflow()<br/>main.py:100-130"]
        CG["create_graph()<br/>services/graph.py"]
        RGA["run_graph_async()<br/>services/graph.py"]
        PM["portfolio_management_agent<br/>agents/portfolio_manager.py"]
        RM["risk_management_agent<br/>agents/risk_manager.py"]
    end

    subgraph "Backtesting"
        BE["BacktestEngine<br/>backtesting/engine.py"]
        BS["BacktestService<br/>services/backtest_service.py"]
    end

    subgraph "Agent System"
        ACFG["ANALYST_CONFIG<br/>utils/analysts.py"]
        AGENTS["AI Agent Functions<br/>agents/*.py"]
    end

    CLI_MAIN --> CW
    CLI_BT --> BE
    BE --> CLI_MAIN
    
    API_RUN --> CG
    API_RUN --> RGA
    API_BT --> BS
    BS --> RGA

    CW --> PM
    CW --> RM
    CG --> PM
    CG --> RM
    
    PM --> AGENTS
    RM --> AGENTS
    ACFG --> AGENTS
    
    RGA --> PM
    RGA --> RM
```

Sources: [src/main.py:46-130](), [src/backtester.py:13-63](), [app/backend/routes/hedge_fund.py:18-161](), [app/backend/services/graph.py:36-129]()

---

## Module Responsibilities

### CLI Entry Points (Page 3.1)

The CLI interface provides terminal-based execution for development and testing. Two main entry points exist:

**`src/main.py`** - Single-run execution

| Function | Line Range | Purpose |
|---|---|---|
| `run_hedge_fund()` | [src/main.py:46-92]() | Orchestrates workflow compilation and execution |
| `create_workflow()` | [src/main.py:100-130]() | Builds `StateGraph` from analyst selection |
| `parse_hedge_fund_response()` | [src/main.py:30-42]() | Parses portfolio manager JSON output |

**`src/backtester.py`** - Historical backtesting

Wraps `BacktestEngine` with CLI-specific error handling and progress display. Delegates core backtesting logic to the engine while providing graceful `KeyboardInterrupt` handling for long-running simulations [src/backtester.py:13-40]().

For detailed CLI usage, argument parsing, and workflow construction, see **[Main Application & CLI](#3.1)**.

Sources: [src/main.py:1-180](), [src/backtester.py:1-67]()

---

### Graph Orchestration (Page 3.3)

The system uses LangGraph's `StateGraph` to coordinate multi-agent workflows. Two graph construction paths exist:

**Diagram: Graph Construction Paths**

```mermaid
flowchart TB
    subgraph "CLI Construction"
        CLI_INPUT["selected_analysts<br/>list of str keys"]
        CW["create_workflow()<br/>main.py:100-130"]
        GET_NODES["get_analyst_nodes()<br/>utils/analysts.py"]
    end

    subgraph "API Construction"
        API_INPUT["graph_nodes, graph_edges<br/>from React Flow"]
        CG["create_graph()<br/>services/graph.py"]
        LOOKUP["ANALYST_CONFIG lookup<br/>by agent_id"]
    end

    subgraph "Execution"
        SG["StateGraph[AgentState]<br/>LangGraph workflow"]
        COMPILE[".compile()"]
        INVOKE[".invoke() or<br/>run_graph_async()"]
    end

    CLI_INPUT --> CW
    CW --> GET_NODES
    GET_NODES --> SG

    API_INPUT --> CG
    CG --> LOOKUP
    LOOKUP --> SG

    SG --> COMPILE
    COMPILE --> INVOKE
```

| Construction Function | Input Format | Use Case |
|---|---|---|
| `create_workflow()` | List of analyst key strings | CLI execution with simple selection [src/main.py:100-130]() |
| `create_graph()` | ReactFlow `GraphNode` and `GraphEdge` objects | Web UI with visual topology [app/backend/services/graph.py:36-129]() |

Both paths produce identical `StateGraph` structures using `AgentState` [src/graph/state.py:1-20](). The graph always includes `risk_management_agent` and `portfolio_manager` as terminal nodes. Execution occurs via synchronous `.invoke()` (CLI) [src/main.py:64-84]() or `run_graph_async()` (API) [app/backend/services/graph.py:132-138]().

For details on graph compilation, node ordering, and StateGraph patterns, see **[Agent Graph Orchestration](#3.3)**.

Sources: [src/main.py:100-130](), [app/backend/services/graph.py:36-150]()

---

### Backtesting (Page 3.2)

The backtesting subsystem simulates hedge fund performance over historical periods by executing the agent workflow for each business day in the date range.

**Diagram: Backtest Execution Flow**

```mermaid
sequenceDiagram
    participant Entry as "CLI or API Entry"
    participant Engine as "BacktestEngine or<br/>BacktestService"
    participant Loop as "Daily Loop"
    participant Graph as "run_hedge_fund() or<br/>run_graph_async()"
    participant Trade as "execute_trade()"

    Entry->>Engine: "start backtest"
    
    loop "Each business day"
        Engine->>Loop: "get data for date"
        Loop->>Graph: "invoke agent workflow"
        Graph-->>Loop: "decisions dict"
        loop "Each ticker decision"
            Loop->>Trade: "execute_trade(ticker, action, qty)"
        end
    end
    
    Engine-->>Entry: "results + performance_metrics"
```

| Implementation | File | Primary Method | Execution Mode |
|---|---|---|---|
| `BacktestEngine` | `src/backtesting/engine.py` | `run_backtest()` | Synchronous (CLI) |
| `BacktestService` | `app/backend/services/backtest_service.py` | `run_backtest_async()` | Asynchronous (API) |

Both implementations share the same core logic for calculating portfolio value, tracking margin, and updating performance metrics like the Sharpe ratio [src/backtester.py:24-35]().

For detailed trade execution logic, performance metric formulas, and daily iteration mechanics, see **[Backtesting Engine](#3.2)**.

Sources: [src/backtester.py:53-63](), [app/backend/routes/hedge_fund.py:162-170]()

---

### API Endpoints (Page 3.4)

The FastAPI application exposes routes under the `/hedge-fund` prefix [app/backend/routes/hedge_fund.py:16]():

| Method | Path | Handler Function | Purpose |
|---|---|---|---|
| `POST` | `/hedge-fund/run` | `run()` | Execute single analysis with SSE streaming [app/backend/routes/hedge_fund.py:18-161]() |
| `POST` | `/hedge-fund/backtest` | `backtest()` | Execute historical backtest with SSE streaming |

**Diagram: API Request Flow**

```mermaid
sequenceDiagram
    participant FE as "Frontend"
    participant Route as "/hedge-fund/run"
    participant Auth as "ApiKeyService"
    participant Graph as "create_graph()"
    participant Exec as "run_graph_async()"
    participant SSE as "StreamingResponse"

    FE->>Route: "POST with HedgeFundRequest"
    Route->>Auth: "hydrate API keys"
    Route->>Graph: "compile StateGraph"
    Route->>Exec: "start execution task"
    Route-->>FE: "StartEvent (SSE)"
    
    loop "During execution"
        Exec->>SSE: "ProgressUpdateEvent"
        SSE-->>FE: "SSE stream"
    end
    
    Exec-->>Route: "final results"
    Route-->>FE: "CompleteEvent (SSE)"
```

**SSE Event Types** (defined in `app/backend/models/events.py`):
- `StartEvent`: Signals stream opened [app/backend/routes/hedge_fund.py:96]().
- `ProgressUpdateEvent`: Real-time agent progress updates [app/backend/routes/hedge_fund.py:71-72]().
- `CompleteEvent`: Final results including decisions and analyst signals [app/backend/routes/hedge_fund.py:130-137]().

**Request Schemas** (defined in `app/backend/models/schemas.py`):
- `HedgeFundRequest`: Contains tickers, graph topology, and initial cash [app/backend/models/schemas.py:131-135]().
- `BacktestRequest`: Extends base request with `start_date` and `end_date` [app/backend/models/schemas.py:94-97]().

For detailed route implementations, request/response schemas, and SSE streaming protocols, see **[API Endpoints](#3.4)**.

Sources: [app/backend/routes/hedge_fund.py:1-161](), [app/backend/models/schemas.py:61-142]()

---

## Display Utilities

`src/utils/display.py` contains CLI-only formatting helpers used to render agent signals and trading decisions as colored terminal tables [src/main.py:179](). These utilities are bypassed in the API execution path in favor of JSON serialization via `parse_hedge_fund_response` [src/main.py:30-42]().

Sources: [src/main.py:11](), [src/utils/display.py:1-396]()

---

