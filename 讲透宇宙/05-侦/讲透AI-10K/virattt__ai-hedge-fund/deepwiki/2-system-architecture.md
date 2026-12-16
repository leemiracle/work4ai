<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/ai-hedge-fund · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/backend/models/schemas.py](app/backend/models/schemas.py)
- [app/backend/routes/hedge_fund.py](app/backend/routes/hedge_fund.py)
- [app/backend/services/graph.py](app/backend/services/graph.py)
- [app/frontend/src/data/agents.ts](app/frontend/src/data/agents.ts)
- [app/frontend/src/hooks/use-flow-connection.ts](app/frontend/src/hooks/use-flow-connection.ts)
- [app/frontend/src/services/backtest-api.ts](app/frontend/src/services/backtest-api.ts)
- [app/frontend/src/services/types.ts](app/frontend/src/services/types.ts)
- [src/agents/mohnish_pabrai.py](src/agents/mohnish_pabrai.py)
- [src/agents/nassim_taleb.py](src/agents/nassim_taleb.py)
- [src/agents/news_sentiment.py](src/agents/news_sentiment.py)
- [src/agents/portfolio_manager.py](src/agents/portfolio_manager.py)
- [src/backtester.py](src/backtester.py)
- [src/main.py](src/main.py)
- [src/utils/analysts.py](src/utils/analysts.py)
- [src/utils/visualize.py](src/utils/visualize.py)

</details>



## Purpose and Scope

This document describes the overall system architecture of the AI Hedge Fund application, including the separation between frontend and backend, the communication protocol, core component relationships, and execution flow patterns. It provides a technical overview of how the React-based visual flow editor communicates with the Python backend to orchestrate multi-agent trading simulations.

For detailed information about specific subsystems, see:
- Multi-agent orchestration and `ANALYST_CONFIG`: [Multi-Agent System](#2.1)
- Backend architecture and LangGraph execution: [Backend Architecture](#2.2)
- React Flow editor and UI components: [Frontend Architecture](#2.3)
- SSE streaming and state synchronization: [Data Flow & Communication](#2.4)

---

## Component Architecture

The system follows a client-server architecture with clear separation between the visual workflow editor (frontend) and the agent execution engine (backend).

### System Boundary Diagram

```mermaid
graph TB
    subgraph Frontend["Frontend Layer (React + TypeScript)"]
        FlowUI["React Flow Canvas<br/>Flow.tsx"]
        StateManagement["State Management<br/>FlowContext, NodeContext, TabsContext"]
        ApiClient["API Client<br/>api.ts, backtest-api.ts"]
    end
    
    subgraph Backend["Backend Layer (Python + FastAPI)"]
        APIRoutes["API Routes<br/>/hedge-fund/run<br/>/hedge-fund/backtest<br/>/hedge-fund/agents"]
        GraphService["Graph Service<br/>create_graph()<br/>run_graph_async()"]
        AgentSystem["Agent System<br/>ANALYST_CONFIG<br/>portfolio_management_agent<br/>risk_management_agent"]
    end
    
    subgraph External["External Systems"]
        LLMProviders["LLM Providers<br/>OpenAI, Anthropic, Groq, etc."]
        FinancialAPIs["Financial APIs<br/>get_company_news()<br/>get_financial_metrics()"]
        Database["Database<br/>SQLite/Postgres<br/>Flows, API Keys"]
    end
    
    FlowUI --> StateManagement
    StateManagement --> ApiClient
    ApiClient -->|"POST /hedge-fund/run (SSE)"| APIRoutes
    ApiClient -->|"POST /hedge-fund/backtest (SSE)"| APIRoutes
    ApiClient -->|"GET /hedge-fund/agents"| APIRoutes
    
    APIRoutes --> GraphService
    GraphService --> AgentSystem
    AgentSystem --> LLMProviders
    AgentSystem --> FinancialAPIs
    
    StateManagement --> Database
    APIRoutes --> Database
```

**Sources**: [app/backend/routes/hedge_fund.py:16-155](), [app/backend/services/graph.py:36-129](), [src/utils/analysts.py:25-192](), [app/frontend/src/hooks/use-flow-connection.ts:115-184]()

---

## Technology Stack

| Layer | Technology | Key Components |
|-------|-----------|----------------|
| **Frontend** | React 18 + TypeScript | React Flow, Context API, `useFlowConnection` hook |
| **Backend** | Python 3.11 + FastAPI | LangGraph, LangChain, Pydantic models |
| **Communication** | Server-Sent Events (SSE) | `StreamingResponse`, `ProgressUpdateEvent` |
| **Agent Orchestration** | LangGraph `StateGraph` | `create_workflow` in `main.py`, `create_graph` in `services/graph.py` |
| **LLM Integration** | LangChain `ChatModels` | `call_llm` utility, Multi-provider support |
| **Data Storage** | SQLAlchemy ORM | `get_db` dependency, `ApiKeyService` |
| **Financial Data** | REST APIs | `get_company_news`, financial datasets integration |

**Sources**: [app/backend/routes/hedge_fund.py:1-26](), [src/main.py:100-130](), [app/backend/models/schemas.py:1-131](), [app/frontend/src/services/types.ts:1-58]()

---

## Request Flow Architecture

### Hedge Fund Run Flow

The following diagram shows the complete request-response cycle for a single hedge fund simulation, mapping high-level steps to specific code entities:

```mermaid
sequenceDiagram
    participant User
    participant FlowUI["Flow.tsx<br/>React Flow Canvas"]
    participant NodeCtx["NodeContext<br/>useNodeContext()"]
    participant ApiSvc["api.ts<br/>runHedgeFund()"]
    participant Router["hedge_fund.py<br/>/hedge-fund/run"]
    participant GraphSvc["graph.py<br/>create_graph()"]
    participant LangGraph["LangGraph<br/>StateGraph.compile()"]
    participant Agents["Agent Functions<br/>warren_buffett_agent<br/>portfolio_management_agent"]
    
    User->>FlowUI: Click Run button
    FlowUI->>NodeCtx: resetAllNodes(flowId)
    FlowUI->>ApiSvc: runHedgeFund(HedgeFundRequest)
    
    Note over ApiSvc,Router: SSE Connection Established
    
    ApiSvc->>Router: POST with graph_nodes, graph_edges
    Router->>Router: Hydrate API keys via ApiKeyService
    Router->>Router: create_portfolio()
    Router->>GraphSvc: create_graph(graph_nodes, graph_edges)
    GraphSvc->>LangGraph: Build StateGraph from nodes/edges
    LangGraph-->>GraphSvc: Compiled graph
    
    Router->>Router: run_graph_async()
    Router->>LangGraph: Execute graph.invoke()
    
    loop For each agent in topology
        LangGraph->>Agents: Execute agent function
        Agents->>Agents: Fetch data (e.g. get_company_news)
        Agents->>Agents: call_llm() for analysis
        Agents->>Router: progress.update_status()
        Router->>ApiSvc: ProgressUpdateEvent (SSE)
        ApiSvc->>NodeCtx: Update agent node status
        NodeCtx->>FlowUI: Re-render with updated status
    end
    
    LangGraph-->>Router: Final state with decisions
    Router->>ApiSvc: CompleteEvent (SSE)
    ApiSvc->>NodeCtx: Store decisions/signals
    NodeCtx->>FlowUI: Display results
```

**Sources**: [app/backend/routes/hedge_fund.py:26-155](), [app/backend/services/graph.py:36-129](), [src/main.py:46-93](), [app/frontend/src/hooks/use-flow-connection.ts:115-149]()

### Backtest Flow

Backtesting extends the single-run flow with a date iteration loop handled by the `BacktestEngine` or `BacktestService`:

```mermaid
sequenceDiagram
    participant User
    participant BacktestApi["backtest-api.ts<br/>runBacktest()"]
    participant Router["hedge_fund.py<br/>/hedge-fund/backtest"]
    participant BacktestSvc["BacktestService<br/>run_backtest_async()"]
    participant Graph["LangGraph<br/>Compiled StateGraph"]
    
    User->>BacktestApi: Start backtest
    BacktestApi->>Router: POST BacktestRequest
    
    Router->>Router: create_portfolio()
    Router->>Router: create_graph()
    Router->>BacktestSvc: Initialize with graph + portfolio
    
    loop For each business day in date range
        BacktestSvc->>Graph: run_graph_async(current_date)
        Graph-->>BacktestSvc: Trading decisions
        BacktestSvc->>BacktestSvc: Execute trades & update portfolio
        BacktestSvc->>Router: progress_callback(BacktestDayResult)
        Router->>BacktestApi: ProgressUpdateEvent (SSE)
    end
    
    BacktestSvc-->>Router: Final PerformanceMetrics
    Router->>BacktestApi: CompleteEvent (SSE)
```

**Sources**: [app/backend/routes/hedge_fund.py:162-170](), [src/backtester.py:13-66](), [app/backend/models/schemas.py:94-127](), [app/frontend/src/hooks/use-flow-connection.ts:151-184]()

---

## Agent Graph Compilation

The system dynamically compiles agent workflows from the React Flow graph structure into executable LangGraph `StateGraph` instances.

### Graph Construction Process

```mermaid
graph TB
    subgraph Frontend_Graph["Frontend Graph Representation"]
        ReactNodes["graph_nodes: GraphNode[]<br/>{id, type, data}"]
        ReactEdges["graph_edges: GraphEdge[]<br/>{id, source, target}"]
    end
    
    subgraph Backend_Compilation["Backend Graph Compilation"]
        CreateGraph["create_graph()<br/>app/backend/services/graph.py"]
        AnalystConfig["ANALYST_CONFIG<br/>src/utils/analysts.py"]
        StateGraphBuilder["LangGraph StateGraph(AgentState)"]
    end
    
    subgraph Compiled_Workflow["Compiled Workflow"]
        StartNode["start_node<br/>Parallel fanout"]
        AgentNodes["Agent Nodes<br/>warren_buffett_agent<br/>valuation_analyst_agent"]
        RiskNode["risk_management_agent"]
        PortfolioNode["portfolio_manager"]
        EndNode["END"]
    end
    
    ReactNodes --> CreateGraph
    ReactEdges --> CreateGraph
    
    CreateGraph --> AnalystConfig
    AnalystConfig -->|"Lookup agent_func"| CreateGraph
    
    CreateGraph --> StateGraphBuilder
    StateGraphBuilder --> StartNode
    
    StartNode --> AgentNodes
    AgentNodes --> RiskNode
    RiskNode --> PortfolioNode
    PortfolioNode --> EndNode
```

### Graph Node Mapping

The `create_graph` function translates frontend node definitions to backend agent functions by stripping unique suffixes from node IDs:

| Frontend Node ID (example) | Base Agent Key | Backend Agent Function |
|---------------------------|----------------|------------------------|
| `warren_buffett_abc123` | `warren_buffett` | `warren_buffett_agent` |
| `valuation_analyst_xyz789` | `valuation_analyst` | `valuation_analyst_agent` |
| `growth_analyst_lmn456` | `growth_analyst` | `growth_analyst_agent` |
| `portfolio_manager_def456` | `portfolio_manager` | `portfolio_management_agent` |
| `risk_management_agent_def456` | `risk_management` | `risk_management_agent` |

**Sources**: [app/backend/services/graph.py:15-82](), [src/utils/analysts.py:25-192](), [app/backend/models/schemas.py:35-49](), [src/main.py:100-130]()

---

## Agent State Machine

All agents share a common state structure, `AgentState`, passed through the LangGraph execution.

### AgentState Structure

```mermaid
graph TB
    subgraph AgentState["AgentState (TypedDict)"]
        Messages["messages: List[BaseMessage]<br/>Conversation history"]
        Data["data: Dict"]
        Metadata["metadata: Dict"]
    end
    
    subgraph DataDict["data: Dict"]
        Tickers["tickers: List[str]"]
        Portfolio["portfolio: Dict<br/>{cash, positions, margin_used}"]
        AnalystSignals["analyst_signals: Dict[agent_id, Dict[ticker, Signal]]"]
        CurrentPrices["current_prices: Dict[ticker, float]"]
    end
    
    subgraph MetadataDict["metadata: Dict"]
        ShowReasoning["show_reasoning: bool"]
        ModelName["model_name: str"]
        ModelProvider["model_provider: str"]
    end
    
    AgentState --> Messages
    AgentState --> Data
    AgentState --> Metadata
    
    Data --> Tickers
    Data --> Portfolio
    Data --> AnalystSignals
    Data --> CurrentPrices
    
    Metadata --> ShowReasoning
    Metadata --> ModelName
    Metadata --> ModelProvider
```

**Sources**: [src/graph/state.py:1-20](), [src/main.py:64-83](), [src/agents/portfolio_manager.py:25-35]()

---

## Communication Protocol

The system uses Server-Sent Events (SSE) for real-time streaming updates from backend to frontend.

### SSE Event Types

| Event Type | Data Structure | Purpose |
|-----------|---------------|---------|
| `start` | `StartEvent` | Signal start of execution |
| `progress` | `ProgressUpdateEvent` | Agent execution status and partial analysis |
| `complete` | `CompleteEvent` | Final decisions and aggregated signals |
| `error` | `ErrorEvent` | Error message and details |

**Sources**: [app/backend/routes/hedge_fund.py:63-138](), [app/backend/models/events.py:1-50]()

### Progress Update Flow

```mermaid
sequenceDiagram
    participant Agent["Agent Function<br/>news_sentiment_agent()"]
    participant Progress["progress.py<br/>ProgressTracker"]
    participant Handler["progress_handler<br/>in hedge_fund.py"]
    participant Queue["asyncio.Queue"]
    participant Generator["event_generator()"]
    participant SSE["SSE Stream"]
    
    Agent->>Progress: progress.update_status(agent_id, ticker, "Fetching news")
    Progress->>Handler: Call registered handler
    Handler->>Queue: queue.put_nowait(ProgressUpdateEvent)
    
    Generator->>Queue: await queue.get()
    Generator->>SSE: Yield event.to_sse()
```

**Sources**: [app/backend/routes/hedge_fund.py:63-117](), [src/utils/progress.py:1-50](), [src/agents/news_sentiment.py:47-159]()

---

## Portfolio & Risk Management

Portfolio state management ensures trading decisions adhere to financial constraints.

### Decision Pipeline

1. **Analyst Signals**: Multiple agents (e.g., `warren_buffett_agent`, `news_sentiment_agent`, `growth_analyst_agent`) populate `state["data"]["analyst_signals"]`. [src/agents/news_sentiment.py:157-158](), [src/utils/analysts.py:146-151]()
2. **Risk Limits**: `risk_management_agent` calculates `remaining_position_limit` per ticker based on current portfolio equity and volatility. [src/agents/portfolio_manager.py:46-47]()
3. **Allowed Actions**: `portfolio_management_agent` computes deterministic `allowed_actions` (buy, sell, short, cover, hold) and max quantities based on cash and margin. [src/agents/portfolio_manager.py:96-157]()
4. **Final Decision**: The Portfolio Manager uses an LLM to select the best action from the `allowed_actions` set, incorporating analyst signals. [src/agents/portfolio_manager.py:177-185]()

**Sources**: [src/agents/portfolio_manager.py:25-157](), [src/main.py:145-167](), [app/backend/services/portfolio.py:1-50]()

---

## Frontend State Management

The frontend uses a combination of Context API and specialized hooks to manage flow state and execution.

### State Hierarchy

- **FlowContext**: Manages structural graph state (nodes, edges, viewport). [app/backend/models/schemas.py:144-182]()
- **NodeContext**: Manages runtime node data, execution status, and analysis results. [app/frontend/src/hooks/use-flow-connection.ts:81-112]()
- **FlowConnectionManager**: A global manager that tracks active SSE connections and abort controllers. [app/frontend/src/hooks/use-flow-connection.ts:19-73]()

**Sources**: [app/frontend/src/hooks/use-flow-connection.ts:1-250](), [app/frontend/src/services/types.ts:1-58]()

---

## Summary

The AI Hedge Fund system architecture is designed for:
1. **Extensibility**: New agents can be added simply by updating the `ANALYST_CONFIG` registry, such as the `growth_analyst`. [src/utils/analysts.py:146-151]()
2. **Real-time Feedback**: SSE streaming provides immediate visibility into agent reasoning.
3. **Safety**: Risk and Portfolio management agents act as deterministic filters on LLM-generated signals.
4. **Visual Orchestration**: React Flow allows users to visually define complex agent topologies that map directly to executable graphs.

**Sources**: [README.md:1-25](), [src/utils/analysts.py:25-192](), [app/backend/services/graph.py:36-129]()

---

