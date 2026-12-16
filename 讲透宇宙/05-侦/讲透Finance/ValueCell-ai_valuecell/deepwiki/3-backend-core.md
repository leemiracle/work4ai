<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · page 3 Backend Core · fetched 2026-11-12 -->

# Backend Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/valuecell/core/agent/connect.py](python/valuecell/core/agent/connect.py)
- [python/valuecell/core/agent/decorator.py](python/valuecell/core/agent/decorator.py)
- [python/valuecell/core/agent/responses.py](python/valuecell/core/agent/responses.py)
- [python/valuecell/core/agent/tests/test_connect.py](python/valuecell/core/agent/tests/test_connect.py)
- [python/valuecell/core/coordinate/orchestrator.py](python/valuecell/core/coordinate/orchestrator.py)
- [python/valuecell/core/coordinate/tests/test_orchestrator.py](python/valuecell/core/coordinate/tests/test_orchestrator.py)
- [python/valuecell/core/task/executor.py](python/valuecell/core/task/executor.py)
- [python/valuecell/core/types.py](python/valuecell/core/types.py)
- [python/valuecell/server/api/app.py](python/valuecell/server/api/app.py)
- [python/valuecell/server/services/agent_stream_service.py](python/valuecell/server/services/agent_stream_service.py)

</details>



## Overview

The backend core is the Python-based orchestration engine that powers ValueCell's multi-agent financial platform. It coordinates all agent interactions, manages conversation state, executes trading strategies, and exposes REST and SSE streaming APIs to the frontend.

**Core Responsibilities:**
- **Request Orchestration**: Route user queries through triage, planning, and execution phases
- **Agent Management**: Discover, connect to, and communicate with specialized agents via A2A protocol
- **State Persistence**: Manage conversation history, task status, and execution contexts
- **API Services**: Serve REST endpoints and SSE streams to the Tauri frontend
- **Strategy Execution**: Run automated trading strategies with live/paper trading support

The backend is structured into four major subsystems, each documented in detail in the following sections:
- **Agent Orchestration** (3.1): `AgentOrchestrator` and the triage → planning → execution pipeline
- **Agent Framework** (3.2): `RemoteConnections`, `AgentClient`, and the A2A protocol implementation
- **API Server** (3.3): FastAPI application structure and streaming services
- **Strategy Trading System** (3.4): Trading strategy runtime and exchange integration

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:1-644](), [python/valuecell/server/api/app.py:1-242]()

---

## Architecture Overview

### System Component Diagram

The backend core follows a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "API Layer"
        FastAPI["create_app()<br/>FastAPI instance"]
        AgentStreamRouter["/api/v1/agent/stream<br/>AgentStreamService"]
        StrategyRouter["/api/v1/strategies<br/>Strategy API"]
        ConvRouter["/api/v1/conversations<br/>Conversation API"]
    end
    
    subgraph "Orchestration Layer"
        Orchestrator["AgentOrchestrator<br/>process_user_input()"]
        SuperAgent["SuperAgentService<br/>run()"]
        Planner["ExecutionPlanner<br/>create_plan()"]
        TaskExec["TaskExecutor<br/>execute_plan()"]
    end
    
    subgraph "Agent Layer"
        RemoteConn["RemoteConnections<br/>start_agent()"]
        AgentClient["AgentClient<br/>send_message()"]
        BaseAgent["BaseAgent<br/>stream() / notify()"]
    end
    
    subgraph "Service Layer"
        ConvService["ConversationService<br/>ensure_conversation()"]
        TaskService["TaskService<br/>start_task()"]
        EventService["EventResponseService<br/>emit()"]
        PlanService["PlanService<br/>start_planning_task()"]
    end
    
    AgentStreamRouter --> Orchestrator
    StrategyRouter --> RemoteConn
    
    Orchestrator --> SuperAgent
    Orchestrator --> Planner
    Orchestrator --> TaskExec
    Orchestrator --> ConvService
    Orchestrator --> EventService
    
    Planner --> PlanService
    TaskExec --> TaskService
    TaskExec --> RemoteConn
    
    RemoteConn --> AgentClient
    AgentClient --> BaseAgent
    
    ConvRouter --> ConvService
```

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:68-95](), [python/valuecell/server/api/app.py:85-163](), [python/valuecell/core/agent/connect.py:203-284]()

---

## Module Organization

The backend is organized into two top-level packages within the `valuecell` namespace:

### Package Structure

```
valuecell/
├── server/                          # API and infrastructure layer
│   ├── api/
│   │   ├── app.py                   # create_app() - FastAPI factory
│   │   ├── routers/
│   │   │   ├── agent_stream.py      # SSE streaming endpoint
│   │   │   ├── strategy_api.py      # Strategy CRUD
│   │   │   └── conversation.py      # Conversation history
│   │   └── schemas/                 # Pydantic request/response models
│   ├── db/
│   │   ├── models/                  # SQLAlchemy models
│   │   └── repositories/            # Data access layer
│   ├── services/
│   │   └── agent_stream_service.py  # AgentStreamService wrapper
│   └── config/                      # Settings and environment
│
└── core/                            # Orchestration and business logic
    ├── coordinate/
    │   ├── orchestrator.py          # AgentOrchestrator (main coordinator)
    │   └── services.py              # AgentServiceBundle
    ├── super_agent/
    │   └── service.py               # SuperAgentService (triage)
    ├── plan/
    │   ├── planner.py               # ExecutionPlanner
    │   └── service.py               # PlanService
    ├── task/
    │   ├── executor.py              # TaskExecutor
    │   └── service.py               # TaskService
    ├── agent/
    │   ├── connect.py               # RemoteConnections
    │   ├── client.py                # AgentClient
    │   └── decorator.py             # create_wrapped_agent()
    ├── conversation/
    │   └── service.py               # ConversationService
    ├── event/
    │   ├── service.py               # EventResponseService
    │   └── factory.py               # ResponseFactory
    └── types.py                     # BaseAgent, UserInput, BaseResponse
```

| Package | Purpose |
|---------|---------|
| `valuecell.server` | HTTP API layer, database models, repositories, configuration |
| `valuecell.core` | Agent orchestration, planning, execution, conversation management |

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:1-10](), [python/valuecell/server/api/app.py:1-33](), [python/valuecell/core/agent/connect.py:1-18]()

---

## Core Components

The backend is built around four primary subsystems:

### 1. Agent Orchestration

**Entry Point:** `AgentOrchestrator.process_user_input(user_input: UserInput)` [python/valuecell/core/coordinate/orchestrator.py:98-147]()

The orchestrator manages the complete request lifecycle:
1. **Triage**: `SuperAgentService.run()` determines if the query can be answered directly or needs planning
2. **Planning**: `ExecutionPlanner.create_plan()` decomposes complex requests into task sequences
3. **Execution**: `TaskExecutor.execute_plan()` runs tasks and streams responses

**Key Classes:**
- `AgentOrchestrator` [python/valuecell/core/coordinate/orchestrator.py:68-644]() - Central coordinator
- `ExecutionContext` [python/valuecell/core/coordinate/orchestrator.py:31-66]() - Manages paused execution state for HITL
- `AgentServiceBundle` [python/valuecell/core/coordinate/services.py]() - Dependency injection container

Detailed documentation: **Agent Orchestration (3.1)**

### 2. Agent Framework

**Entry Point:** `RemoteConnections.start_agent(agent_name: str)` [python/valuecell/core/agent/connect.py:348-387]()

The agent framework handles discovery, connection, and communication:
- Loads agent cards from `python/configs/agent_cards/*.json`
- Manages `AgentContext` for each agent (URL, client, listener, local class)
- Implements A2A protocol via `AgentClient.send_message()` [python/valuecell/core/agent/client.py]()
- Supports local in-process agents via `create_wrapped_agent()` [python/valuecell/core/agent/decorator.py:262-284]()

**Key Classes:**
- `RemoteConnections` [python/valuecell/core/agent/connect.py:203-684]() - Agent registry and lifecycle manager
- `AgentContext` [python/valuecell/core/agent/connect.py:22-71]() - Per-agent state container
- `AgentClient` [python/valuecell/core/agent/client.py]() - A2A protocol client
- `BaseAgent` [python/valuecell/core/types.py:449-496]() - Abstract base for agent implementations

Detailed documentation: **Agent Framework (3.2)**

### 3. API Server

**Entry Point:** `create_app()` [python/valuecell/server/api/app.py:85-163]()

The FastAPI application provides HTTP REST and SSE endpoints:
- **SSE Streaming**: `/api/v1/agent/stream` via `AgentStreamService` [python/valuecell/server/services/agent_stream_service.py:44-98]()
- **Strategy API**: `/api/v1/strategies/*` for strategy management
- **Conversation API**: `/api/v1/conversations/*` for history queries
- **Lifespan Management**: Database init, adapter configuration [python/valuecell/server/api/app.py:91-144]()

**Key Components:**
- `create_app()` [python/valuecell/server/api/app.py:85-163]() - FastAPI factory
- `AgentStreamService` [python/valuecell/server/services/agent_stream_service.py:44-155]() - SSE orchestration wrapper
- Router modules [python/valuecell/server/api/routers/]() - Endpoint implementations

Detailed documentation: **API Server (3.3)**

### 4. Strategy Trading System

**Entry Point:** Strategy agents implement `BaseAgent` interface [python/valuecell/core/types.py:449-496]()

The trading subsystem executes automated strategies:
- **Strategy Runtime**: Decision cycles, portfolio management, guardrails
- **Exchange Integration**: CCXT-based abstraction for Binance, OKX, Hyperliquid
- **Persistence**: Complete audit trail via `StrategyRepository` [python/valuecell/server/db/repositories/]()
- **Paper Trading**: Virtual execution mode for testing

Strategy agents are special-purpose agents registered in the agent framework and invoked through the standard orchestration pipeline.

Detailed documentation: **Strategy Trading System (3.4)**

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:68-95](), [python/valuecell/core/agent/connect.py:203-347](), [python/valuecell/server/api/app.py:85-163](), [python/valuecell/core/types.py:449-496]()

---

## Request Processing Flow

### End-to-End Execution Path

The diagram below traces a user query from HTTP request to streamed response:

```mermaid
sequenceDiagram
    participant Frontend
    participant Router as "/api/v1/agent/stream<br/>AgentStreamService"
    participant Orch as "AgentOrchestrator<br/>process_user_input()"
    participant Super as "SuperAgentService<br/>run()"
    participant Planner as "ExecutionPlanner<br/>create_plan()"
    participant Exec as "TaskExecutor<br/>execute_plan()"
    participant Conn as "RemoteConnections<br/>get_client()"
    participant Client as "AgentClient<br/>send_message()"
    participant Event as "EventResponseService<br/>emit()"
    
    Frontend->>Router: POST /api/v1/agent/stream<br/>{"query": "...", "agent_name": "..."}
    Router->>Orch: process_user_input(UserInput)
    
    Note over Orch: Phase 1: Triage
    Orch->>Super: run(user_input)
    Super->>Super: LLM triage decision
    
    alt Decision: ANSWER
        Super-->>Orch: SuperAgentOutcome(decision=ANSWER)
        Orch->>Event: emit(message_response)
        Event-->>Frontend: SSE: {"event": "message_chunk", ...}
    else Decision: HANDOFF_TO_PLANNER
        Super-->>Orch: SuperAgentOutcome(decision=HANDOFF)
        
        Note over Orch: Phase 2: Planning
        Orch->>Planner: create_plan(enriched_query)
        Planner->>Planner: Generate task sequence
        Planner-->>Orch: ExecutionPlan(tasks=[...])
        
        Note over Orch: Phase 3: Execution
        loop For each Task
            Orch->>Exec: execute_task(task, thread_id)
            Exec->>Conn: get_client(agent_name)
            Conn-->>Exec: AgentClient instance
            
            Exec->>Client: send_message(query, metadata)
            
            loop Stream responses
                Client-->>Exec: (RemoteTask, TaskArtifactUpdateEvent)
                Exec->>Event: route_task_status(task, event)
                Event->>Event: Convert to BaseResponse
                Event-->>Frontend: SSE: {"event": "...", "data": {...}}
            end
        end
    end
    
    Orch->>Event: emit(done)
    Event-->>Frontend: SSE: {"event": "done"}
```

**Key Method Signatures:**
- `AgentOrchestrator.process_user_input(user_input: UserInput) -> AsyncGenerator[BaseResponse, None]` [python/valuecell/core/coordinate/orchestrator.py:98-147]()
- `SuperAgentService.run(user_input: UserInput) -> AsyncGenerator[str | SuperAgentOutcome, None]` [python/valuecell/core/super_agent/service.py]()
- `ExecutionPlanner.create_plan(user_input: UserInput, callback) -> ExecutionPlan` [python/valuecell/core/plan/planner.py]()
- `TaskExecutor.execute_plan(plan: ExecutionPlan, thread_id: str) -> AsyncGenerator[BaseResponse, None]` [python/valuecell/core/task/executor.py:112-203]()
- `EventResponseService.emit(response: BaseResponse) -> BaseResponse` [python/valuecell/core/event/service.py]()

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:176-225](), [python/valuecell/core/task/executor.py:231-443](), [python/valuecell/server/services/agent_stream_service.py:56-97]()

---

## Background Task Processing

The orchestrator decouples response production from SSE consumer lifecycle to support **long-running background tasks**:

```mermaid
sequenceDiagram
    participant Consumer as "SSE Consumer<br/>(Frontend)"
    participant Generator as "process_user_input()<br/>async generator"
    participant Producer as "_run_session()<br/>background task"
    participant Queue as "asyncio.Queue"
    participant Pipeline as "Orchestration Pipeline<br/>(triage→plan→execute)"
    
    Consumer->>Generator: Start consuming
    Generator->>Producer: asyncio.create_task(_run_session)
    Generator->>Queue: Create queue
    
    Note over Producer: Background execution
    Producer->>Pipeline: _generate_responses()
    
    loop Stream responses
        Pipeline-->>Producer: BaseResponse
        Producer->>Queue: queue.put(response)
        Queue-->>Generator: item
        Generator-->>Consumer: yield response
    end
    
    alt Consumer disconnects
        Consumer->>Generator: CancelledError
        Note over Generator: Mark inactive<br/>Do NOT cancel producer
        Generator-->>Consumer: Raise CancelledError
    end
    
    Note over Producer: Continues execution
    Producer->>Queue: queue.put(None)
    Queue-->>Generator: None (done signal)
```

**Implementation Details:**
- `process_user_input()` spawns `_run_session()` as a background task [python/valuecell/core/coordinate/orchestrator.py:129]()
- Producer emits responses to a queue, consumer yields from queue
- Consumer cancellation does **not** cancel producer, enabling scheduled tasks to continue
- `ExecutionContext` tracks paused planning/execution for later resumption [python/valuecell/core/coordinate/orchestrator.py:31-66]()

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:98-174](), [python/valuecell/server/services/agent_stream_service.py:100-155]()

---

## Key Technologies

The backend leverages these core frameworks and libraries:

| Technology | Role |
|------------|------|
| **FastAPI** | HTTP API framework with OpenAPI documentation |
| **a2a-sdk** | Agent-to-Agent protocol implementation (task submission, streaming) |
| **Pydantic** | Data validation and serialization for requests/responses |
| **SQLAlchemy** | ORM for database models and repository pattern |
| **asyncio** | Async/await primitives for non-blocking I/O throughout |
| **loguru** | Structured logging with context propagation |

The backend is **100% async**, using async generators extensively for streaming responses without buffering.

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:1-4](), [python/valuecell/server/api/app.py:7-10](), [python/valuecell/core/agent/client.py]()


---

## Summary

The Python backend provides a robust, async-first platform for financial agent orchestration:

- **Modular Architecture**: Clear separation between `valuecell.server` (API layer) and `valuecell.core` (orchestration)
- **FastAPI Foundation**: Modern web framework with OpenAPI docs and SSE streaming
- **Agent-to-Agent Protocol**: Standardized communication via `a2a-sdk` for extensibility
- **Multi-Exchange Trading**: CCXT abstraction supporting Binance, OKX, Hyperliquid, and more
- **Comprehensive Persistence**: SQLite for structured data, LanceDB for vectors
- **Quality Assurance**: 90% test coverage requirement, automated linting and formatting
- **Async Throughout**: Non-blocking I/O, streaming responses, reentrancy support

The architecture enables community contributions through well-defined interfaces: implement `BaseAgent` for new agents, add routers for new API endpoints, or extend the planner for new orchestration patterns.

**Sources:** [python/README.md:1-61](), [docs/CORE_ARCHITECTURE.md:1-302]()

---

