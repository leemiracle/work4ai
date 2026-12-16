<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Agent Streaming Service · fetched 2026-11-12 -->

# Agent Streaming Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/valuecell/core/agent/connect.py](python/valuecell/core/agent/connect.py)
- [python/valuecell/core/agent/tests/test_connect.py](python/valuecell/core/agent/tests/test_connect.py)
- [python/valuecell/server/api/app.py](python/valuecell/server/api/app.py)
- [python/valuecell/server/services/agent_stream_service.py](python/valuecell/server/services/agent_stream_service.py)

</details>



## Purpose and Scope

The Agent Streaming Service provides the core infrastructure for handling real-time streaming interactions between users and agents. This service manages the lifecycle of agent queries, coordinates with the orchestration layer, and handles Server-Sent Events (SSE) delivery to the frontend. It also implements a task auto-resume mechanism that restarts recurring tasks after application restarts.

For information about the FastAPI application structure and router setup, see [FastAPI Application Structure](#3.3.1). For details about response data structures and event types, see [Response Types and Events](#3.3.3). For the underlying orchestration logic, see [Agent Orchestration](#3.1).

---

## Service Architecture

The `AgentStreamService` acts as a bridge between the API layer and the core orchestration system. It encapsulates session management, streaming coordination, and system initialization tasks.

### Component Overview

```mermaid
graph TB
    subgraph "API Layer"
        Router["agent_stream_router<br/>/agent/stream endpoint"]
    end
    
    subgraph "AgentStreamService"
        Service["AgentStreamService<br/>class instance"]
        StreamMethod["stream_query_agent()<br/>method"]
        PreloadFn["_preload_agent_classes_once()<br/>function"]
        AutoResume["_auto_resume_recurring_tasks()<br/>function"]
    end
    
    subgraph "Core Orchestration"
        Orchestrator["AgentOrchestrator<br/>instance"]
        TaskExecutor["TaskExecutor<br/>instance"]
    end
    
    subgraph "Agent Management"
        RemoteConns["RemoteConnections<br/>manager"]
        AgentCards["Agent card configs<br/>JSON files"]
    end
    
    subgraph "Task Persistence"
        TaskService["TaskService<br/>get_task_service()"]
        TaskDB["Task database<br/>SQLite storage"]
    end
    
    Router -->|"POST request"| StreamMethod
    StreamMethod -->|"process_user_input()"| Orchestrator
    
    Service -->|"initializes"| Orchestrator
    PreloadFn -->|"preload classes"| RemoteConns
    RemoteConns -->|"reads"| AgentCards
    
    AutoResume -->|"list_tasks()"| TaskService
    TaskService -->|"queries"| TaskDB
    AutoResume -->|"execute_task()"| TaskExecutor
    
    Orchestrator -.->|"contains"| TaskExecutor
    
    style Service fill:#e1f5ff
    style Orchestrator fill:#fff4e1
    style AutoResume fill:#ffe1e1
```

**Sources:** [python/valuecell/server/services/agent_stream_service.py:44-54](), [python/valuecell/server/services/agent_stream_service.py:100-142]()

---

## AgentStreamService Class

### Initialization

The `AgentStreamService` class manages streaming agent interactions. During initialization, it performs two critical operations:

1. **Agent class preloading**: Invokes `_preload_agent_classes_once()` to avoid Windows import lock deadlocks
2. **Orchestrator creation**: Instantiates an `AgentOrchestrator` for coordinating agent execution

```mermaid
sequenceDiagram
    participant Init as "Service __init__()"
    participant Preload as "_preload_agent_classes_once()"
    participant RC as "RemoteConnections"
    participant Orch as "AgentOrchestrator"
    
    Init->>Preload: Call preload function
    Preload->>Preload: Check global flag
    alt First call
        Preload->>RC: Create instance
        Preload->>RC: preload_local_agent_classes(names)
        RC-->>Preload: Classes loaded
    else Already preloaded
        Preload-->>Init: Skip
    end
    
    Init->>Orch: Create new instance
    Orch-->>Init: Orchestrator ready
    
    Note over Init: Service initialized
```

**Sources:** [python/valuecell/server/services/agent_stream_service.py:47-54](), [python/valuecell/server/services/agent_stream_service.py:22-42]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `orchestrator` | `AgentOrchestrator` | Core orchestration system for managing agent execution and task planning |

**Sources:** [python/valuecell/server/services/agent_stream_service.py:53]()

---

## Streaming Query Processing

### stream_query_agent Method

The `stream_query_agent` method is the primary interface for processing user queries and streaming responses back to clients via SSE.

**Method Signature:**
```python
async def stream_query_agent(
    self,
    query: str,
    agent_name: Optional[str] = None,
    conversation_id: Optional[str] = None,
) -> AsyncGenerator[str, None]
```

**Parameters:**
- `query`: The user's natural language query
- `agent_name`: Optional target agent name (bypasses triage if provided)
- `conversation_id`: Optional conversation ID for maintaining context across multiple queries

**Sources:** [python/valuecell/server/services/agent_stream_service.py:56-72]()

### Streaming Flow

```mermaid
sequenceDiagram
    participant Client as "SSE Client<br/>(Frontend)"
    participant Router as "/agent/stream<br/>endpoint"
    participant Service as "AgentStreamService"
    participant Orch as "AgentOrchestrator"
    participant Super as "SuperAgent"
    participant Planner as "ExecutionPlanner"
    participant Agent as "Specialized Agent"
    
    Client->>Router: POST with query
    Router->>Service: stream_query_agent(query)
    
    Service->>Service: Generate conversation_id
    Service->>Service: Build UserInput object
    
    Service->>Orch: process_user_input(UserInput)
    
    Orch->>Super: Triage intent
    
    alt Direct answer
        Super-->>Orch: ANSWER response
        Orch-->>Service: Stream response chunk
        Service-->>Router: Yield chunk
        Router-->>Client: SSE event
    else Needs planning
        Super-->>Orch: HANDOFF_TO_PLANNER
        Orch->>Planner: create_plan()
        Planner-->>Orch: ExecutionPlan
        
        loop For each task
            Orch->>Agent: Execute via A2A protocol
            Agent-->>Orch: Stream responses
            Orch-->>Service: Stream response chunk
            Service-->>Router: Yield chunk
            Router-->>Client: SSE event
        end
    end
    
    Service-->>Router: Final chunk
    Router-->>Client: Connection closed
```

**Sources:** [python/valuecell/server/services/agent_stream_service.py:73-97]()

### UserInput Construction

The service constructs a `UserInput` object that flows through the orchestration pipeline:

| Field | Source | Description |
|-------|--------|-------------|
| `query` | Method parameter | User's natural language query |
| `target_agent_name` | Method parameter (optional) | Explicit agent routing |
| `meta.user_id` | Hardcoded `"default_user"` | User identifier (single-user system) |
| `meta.conversation_id` | Generated or provided | Conversation context tracking |

**Sources:** [python/valuecell/server/services/agent_stream_service.py:76-87]()

### Response Streaming

The service uses an async generator pattern to stream responses:

```mermaid
graph LR
    A["Orchestrator yields<br/>BaseResponse objects"] --> B["Service converts to dict<br/>model_dump(exclude_none=True)"]
    B --> C["Service yields<br/>dict chunks"]
    C --> D["Router serializes<br/>to SSE format"]
    D --> E["Client receives<br/>SSE events"]
    
    style B fill:#e1f5ff
```

Each response chunk is converted to a dictionary with `model_dump(exclude_none=True)` to remove null fields before transmission.

**Sources:** [python/valuecell/server/services/agent_stream_service.py:90-93]()

---

## Agent Class Preloading

### Windows Import Lock Deadlock Issue

Python's import system uses a global import lock. When imports occur in worker threads while the main thread (event loop) also performs imports, deadlocks can occur on Windows. The preloading mechanism resolves this by importing all agent classes synchronously in the main thread before any async operations begin.

### Implementation

```mermaid
graph TB
    subgraph "Startup Sequence"
        A["Service.__init__()"]
        B["_preload_agent_classes_once()"]
        C["Check _AGENT_CLASSES_PRELOADED<br/>global flag"]
        D["RemoteConnections()"]
        E["preload_local_agent_classes()<br/>with names filter"]
        F["_resolve_local_agent_class_sync()<br/>for each agent"]
        G["import_module(module_path)"]
        H["Cache resolved class"]
    end
    
    A --> B
    B --> C
    C -->|"First call"| D
    C -->|"Already called"| Z["Return"]
    D --> E
    E --> F
    F --> G
    G --> H
    H --> Z
    
    style B fill:#ffe1e1
    style G fill:#e1f5ff
```

**Sources:** [python/valuecell/server/services/agent_stream_service.py:22-42](), [python/valuecell/core/agent/connect.py:289-341]()

### Singleton Pattern

The preloading uses a global flag to ensure it runs exactly once:

```python
_AGENT_CLASSES_PRELOADED = False

def _preload_agent_classes_once() -> None:
    global _AGENT_CLASSES_PRELOADED
    if _AGENT_CLASSES_PRELOADED:
        return
    _AGENT_CLASSES_PRELOADED = True
    # ... preload logic
```

**Sources:** [python/valuecell/server/services/agent_stream_service.py:19-42]()

### Selective Preloading

The service only preloads strategy agents that are known to run in-process:

| Agent Name | Module Spec |
|------------|-------------|
| `GridStrategyAgent` | `valuecell.agents.grid_strategy_agent.core:GridStrategyAgent` |
| `PromptBasedStrategyAgent` | `valuecell.agents.prompt_strategy_agent.core:PromptBasedStrategyAgent` |

These agents are passed to `preload_local_agent_classes(names=[...])` to limit preloading scope.

**Sources:** [python/valuecell/server/services/agent_stream_service.py:36-38]()

---

## Task Auto-Resume System

### Purpose

The task auto-resume system ensures that recurring tasks (such as long-running trading strategies) automatically restart after application shutdown or restart. This provides resilience and continuity for scheduled operations.

### Auto-Resume Flow

```mermaid
sequenceDiagram
    participant Startup as "Application Startup"
    participant Router as "agent_stream_router"
    participant AutoResume as "_auto_resume_recurring_tasks()"
    participant TaskSvc as "TaskService"
    participant DB as "Task Database"
    participant Executor as "TaskExecutor"
    
    Startup->>Router: include_router()
    Router->>AutoResume: asyncio.create_task()
    AutoResume->>AutoResume: Check _TASK_AUTORESTART_STARTED
    
    alt First invocation
        AutoResume->>TaskSvc: list_tasks(status=RUNNING)
        TaskSvc->>DB: Query running tasks
        DB-->>TaskSvc: Return task list
        TaskSvc-->>AutoResume: Running tasks
        
        AutoResume->>AutoResume: Filter RECURRING pattern
        
        loop For each recurring task
            AutoResume->>TaskSvc: Reset to PENDING status
            TaskSvc->>DB: Update task
            AutoResume->>Executor: create_task(_drain_execute_task)
            Note over Executor: Task resumes execution
        end
    else Already started
        AutoResume-->>Router: Skip
    end
```

**Sources:** [python/valuecell/server/services/agent_stream_service.py:100-142]()

### Task Selection Criteria

The auto-resume system only restarts tasks matching these criteria:

| Criterion | Value | Reason |
|-----------|-------|--------|
| `status` | `TaskStatus.RUNNING` | Task was active before shutdown |
| `pattern` | `TaskPattern.RECURRING` | Task is designed for continuous execution |

**Sources:** [python/valuecell/server/services/agent_stream_service.py:109-116]()

### Resume Implementation

```mermaid
graph TB
    A["Load running tasks"] --> B["Filter by<br/>TaskPattern.RECURRING"]
    B --> C["For each task"]
    C --> D["Reset status to<br/>TaskStatus.PENDING"]
    D --> E["update_task()"]
    E --> F["Create async task<br/>_drain_execute_task()"]
    F --> G["TaskExecutor.execute_task()<br/>with resumed=True"]
    G --> H["Consume responses<br/>(discard output)"]
    
    style D fill:#ffe1e1
    style G fill:#e1f5ff
```

**Key Design Decisions:**

1. **Status Reset**: Tasks are reset to `PENDING` before re-execution to match the expected state machine
2. **Async Task Creation**: Each task is resumed in a separate `asyncio.create_task()` to allow concurrent execution
3. **Response Draining**: The `_drain_execute_task` helper consumes all responses but discards them since there's no connected client at startup
4. **Resumed Flag**: The `resumed=True` parameter signals to the executor that this is a restart, not a new task

**Sources:** [python/valuecell/server/services/agent_stream_service.py:124-141](), [python/valuecell/server/services/agent_stream_service.py:144-154]()

### Global Singleton Pattern

Similar to agent preloading, task auto-resume uses a global flag:

```python
_TASK_AUTORESTART_STARTED = False

async def _auto_resume_recurring_tasks(agent_service: AgentStreamService) -> None:
    global _TASK_AUTORESTART_STARTED
    if _TASK_AUTORESTART_STARTED:
        return
    _TASK_AUTORESTART_STARTED = True
    # ... resume logic
```

This ensures the resume logic runs exactly once even if multiple router instances are created or the function is called multiple times.

**Sources:** [python/valuecell/server/services/agent_stream_service.py:18](), [python/valuecell/server/services/agent_stream_service.py:102-105]()

---

## Integration with FastAPI

### Router Registration

The agent streaming service is exposed via a dedicated router created in `create_agent_stream_router()`. The router is registered during application initialization:

```mermaid
graph LR
    A["create_app()"] --> B["_add_routes()"]
    B --> C["create_agent_stream_router()"]
    C --> D["app.include_router()<br/>prefix=/api/v1"]
    
    C -.->|"triggers"| E["_auto_resume_recurring_tasks()"]
    
    style C fill:#e1f5ff
    style E fill:#ffe1e1
```

**Sources:** [python/valuecell/server/api/app.py:227-228](), [python/valuecell/server/api/app.py:187]()

### Service Lifecycle

| Phase | Action | Location |
|-------|--------|----------|
| Router creation | Router imports and instantiates `AgentStreamService` | `agent_stream_router` module |
| Service initialization | Preloads agent classes and creates orchestrator | `AgentStreamService.__init__` |
| Router registration | FastAPI includes router with `/api/v1` prefix | `app.py:_add_routes()` |
| Auto-resume trigger | Router triggers task auto-resume on first import | Router module initialization |

**Sources:** [python/valuecell/server/api/app.py:190-237]()

---

## Error Handling

The service implements defensive error handling to prevent system-wide failures:

### Stream Query Errors

```python
try:
    # ... streaming logic
    async for response_chunk in self.orchestrator.process_user_input(user_input):
        yield response_chunk.model_dump(exclude_none=True)
except Exception as e:
    logger.error(f"Error in stream_query_agent: {str(e)}")
    yield f"Error processing query: {str(e)}"
```

Errors during streaming are caught, logged, and converted to error message chunks that are streamed to the client. This prevents SSE connection drops and provides feedback to users.

**Sources:** [python/valuecell/server/services/agent_stream_service.py:95-97]()

### Auto-Resume Errors

```python
try:
    running_tasks = await task_service.list_tasks(status=TaskStatus.RUNNING)
except Exception:
    logger.exception("Task auto-resume: failed to load tasks from store")
    return
```

If task loading fails during auto-resume, the error is logged and the function returns early. This prevents application startup failures due to task persistence issues.

**Sources:** [python/valuecell/server/services/agent_stream_service.py:108-112]()

Individual task resume failures are also caught and logged without blocking other tasks:

```python
for task in candidates:
    try:
        # ... resume logic
    except Exception:
        logger.exception("Task auto-resume: failed to schedule task {}", task.task_id)
```

**Sources:** [python/valuecell/server/services/agent_stream_service.py:138-141]()

---

## Testing Considerations

The test suite for agent connections includes several test cases relevant to the streaming service:

| Test | Purpose | File |
|------|---------|------|
| `test_preload_agent_classes` | Verifies class preloading mechanism | `test_connect.py:135-162` |
| `test_preload_with_names_loads_only_specified` | Tests selective preloading | `test_connect.py:243-273` |
| `test_concurrent_start_calls_single_initialization` | Ensures thread-safe agent initialization | `test_connect.py:474-502` |
| `test_resolve_local_agent_class_async_import_failure` | Tests import failure handling | `test_connect.py:759-778` |

**Sources:** [python/valuecell/core/agent/tests/test_connect.py:135-778]()

---

