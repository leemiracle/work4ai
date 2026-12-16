<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page AgentOrchestrator and Request Lifecycle · fetched 2026-11-12 -->

# AgentOrchestrator and Request Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/valuecell/core/agent/decorator.py](python/valuecell/core/agent/decorator.py)
- [python/valuecell/core/agent/responses.py](python/valuecell/core/agent/responses.py)
- [python/valuecell/core/coordinate/orchestrator.py](python/valuecell/core/coordinate/orchestrator.py)
- [python/valuecell/core/coordinate/tests/test_orchestrator.py](python/valuecell/core/coordinate/tests/test_orchestrator.py)
- [python/valuecell/core/task/executor.py](python/valuecell/core/task/executor.py)
- [python/valuecell/core/types.py](python/valuecell/core/types.py)

</details>



## Purpose and Scope

This document details the `AgentOrchestrator` class and the complete lifecycle of processing user requests through the ValueCell platform. The orchestrator coordinates all services (conversation, planning, task execution, event emission) and manages the state machine for request processing, including interruptions for human-in-the-loop interactions.

For details on SuperAgent triage logic, see [3.1.2](#3.1.2). For ExecutionPlanner task decomposition, see [3.1.3](#3.1.3). For TaskExecutor implementation, see [3.1.4](#3.1.4).

---

## Core Components

### AgentOrchestrator Class

The `AgentOrchestrator` class ([python/valuecell/core/coordinate/orchestrator.py:68-643]()) is the central coordinator that orchestrates the complete request processing pipeline. It manages:

- **Service composition**: Aggregates `ConversationService`, `EventResponseService`, `SuperAgentService`, `PlanService`, and `TaskExecutor`
- **Request routing**: Determines whether to handle a new request or resume an interrupted execution
- **Execution context tracking**: Maintains state for paused planning/execution awaiting user input
- **Background execution**: Decouples long-running tasks from HTTP/SSE connection lifetimes

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `conversation_service` | `ConversationService` | Manages conversation lifecycle and persistence |
| `event_service` | `EventResponseService` | Routes events to conversation items and emits responses |
| `super_agent_service` | `SuperAgentService` | Handles intent triage before planning |
| `plan_service` | `PlanService` | Creates and manages execution plans |
| `task_executor` | `TaskExecutor` | Executes individual tasks from plans |
| `_execution_contexts` | `Dict[str, ExecutionContext]` | Tracks paused executions awaiting user input |

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:68-95]()

---

### ExecutionContext

The `ExecutionContext` class ([python/valuecell/core/coordinate/orchestrator.py:31-66]()) stores lightweight metadata about interrupted executions that require user input. It enables the orchestrator to resume planning or execution after the user provides additional information.

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `stage` | `str` | Execution stage: `"planning"` or other stages |
| `conversation_id` | `str` | Conversation identifier |
| `thread_id` | `str` | Current thread identifier |
| `user_id` | `str` | User who initiated the request |
| `created_at` | `float` | Timestamp for TTL-based expiration |
| `metadata` | `Dict` | Arbitrary stage-specific data (e.g., `planning_task`, `original_user_input`) |

**TTL and Validation:**

- Default timeout: `DEFAULT_CONTEXT_TIMEOUT_SECONDS = 3600` (1 hour) ([python/valuecell/core/coordinate/orchestrator.py:27]())
- `is_expired()` checks if the context is older than the configured TTL ([python/valuecell/core/coordinate/orchestrator.py:48-53]())
- `validate_user()` ensures the resuming user matches the original requester ([python/valuecell/core/coordinate/orchestrator.py:55-57]())

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:31-66]()

---

### UserInput Structure

The `UserInput` model ([python/valuecell/core/types.py:20-36]()) is the unified abstraction for all user requests entering the system:

```python
class UserInput(BaseModel):
    query: str                        # User's input text
    target_agent_name: Optional[str]  # Specific agent to invoke (or None for auto-routing)
    meta: UserInputMetadata           # conversation_id, user_id
```

The `UserInputMetadata` ([python/valuecell/core/types.py:11-17]()) contains:
- `conversation_id`: Optional identifier (generated if not provided)
- `user_id`: Required user identifier

**Sources:** [python/valuecell/core/types.py:11-36]()

---

### Response Hierarchy

All responses inherit from `BaseResponse` ([python/valuecell/core/types.py:309-322]()), which wraps:
- `event`: The event type (enumeration)
- `data`: `UnifiedResponseData` containing conversation_id, thread_id, task_id, payload, metadata

**Key Response Types:**

| Response Class | Event Type | Purpose |
|----------------|------------|---------|
| `ConversationStartedResponse` | `CONVERSATION_STARTED` | Signals new conversation creation |
| `ThreadStartedResponse` | `THREAD_STARTED` | Marks the beginning of a thread (user query) |
| `MessageResponse` | `MESSAGE_CHUNK` / `MESSAGE` | Streams content chunks |
| `ToolCallResponse` | `TOOL_CALL_STARTED` / `TOOL_CALL_COMPLETED` | Represents tool invocation lifecycle |
| `ReasoningResponse` | `REASONING_STARTED` / `REASONING` / `REASONING_COMPLETED` | Agent reasoning/thought process |
| `TaskStartedResponse` / `TaskCompletedResponse` / `TaskFailedResponse` | Task status events | Task lifecycle updates |
| `PlanRequireUserInputResponse` | `PLAN_REQUIRE_USER_INPUT` | Requests additional user input |
| `DoneResponse` | `DONE` | Signals thread/conversation completion |

**Sources:** [python/valuecell/core/types.py:309-447]()

---

## Request Processing Flow

### High-Level Processing Pipeline

```mermaid
graph TB
    UserInput["UserInput<br/>(query, target_agent_name, meta)"]
    ProcessInput["process_user_input()"]
    
    subgraph Background["Background Producer Task (_run_session)"]
        GenResponses["_generate_responses()"]
        EnsureConv["ensure_conversation()"]
        CheckStatus{"Conversation<br/>Status?"}
        
        subgraph NewRequest["New Request Path"]
            HandleNew["_handle_new_request()"]
            SuperAgent["SuperAgent.run()<br/>(triage)"]
            SuperDecision{"Decision?"}
            CreatePlan["start_planning_task()"]
            MonitorPlan["_monitor_planning_task()"]
            ExecutePlan["task_executor.execute_plan()"]
        end
        
        subgraph Continuation["Continuation Path"]
            HandleCont["_handle_conversation_continuation()"]
            ValidateCtx["Validate ExecutionContext"]
            ProvideResp["plan_service.provide_user_response()"]
            ContinuePlanning["_continue_planning()"]
        end
    end
    
    subgraph Consumer["Foreground Consumer (SSE stream)"]
        Queue["asyncio.Queue"]
        YieldResp["yield responses"]
    end
    
    UserInput --> ProcessInput
    ProcessInput --> Queue
    ProcessInput -.spawns.-> GenResponses
    
    GenResponses --> EnsureConv
    EnsureConv --> CheckStatus
    
    CheckStatus -->|ACTIVE| HandleNew
    CheckStatus -->|REQUIRE_USER_INPUT| HandleCont
    
    HandleNew --> SuperAgent
    SuperAgent --> SuperDecision
    SuperDecision -->|ANSWER| YieldResp
    SuperDecision -->|HANDOFF_TO_PLANNER| CreatePlan
    CreatePlan --> MonitorPlan
    MonitorPlan --> ExecutePlan
    ExecutePlan -.emits.-> Queue
    
    HandleCont --> ValidateCtx
    ValidateCtx --> ProvideResp
    ProvideResp --> ContinuePlanning
    ContinuePlanning --> ExecutePlan
    
    Queue --> YieldResp
```

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:98-225]()

---

### Background Execution Model

The orchestrator implements a **producer-consumer pattern** to decouple request processing from SSE connection lifetimes. This ensures long-running tasks (scheduled tasks, multi-step plans) continue executing even if the client disconnects.

**Architecture:**

1. **`process_user_input()`** ([python/valuecell/core/coordinate/orchestrator.py:98-147]()): Creates a per-request queue and spawns a background task (`_run_session()`)
2. **Background Producer** (`_run_session()`): Runs the processing pipeline and emits responses to the queue
3. **Foreground Consumer**: Yields responses from the queue to the SSE stream

```mermaid
sequenceDiagram
    participant Client as SSE Client
    participant ProcessInput as process_user_input()
    participant Queue as asyncio.Queue
    participant RunSession as _run_session()<br/>(background)
    participant GenResp as _generate_responses()
    
    Client->>ProcessInput: await process_user_input(user_input)
    ProcessInput->>Queue: Create local queue
    ProcessInput->>RunSession: asyncio.create_task()
    
    ProcessInput-->>Client: Start yielding from queue
    
    par Background Execution
        RunSession->>GenResp: Execute pipeline
        loop For each response
            GenResp->>Queue: queue.put(response)
            Queue->>ProcessInput: Dequeue item
            ProcessInput-->>Client: yield response
        end
        GenResp->>Queue: queue.put(None) [signal completion]
    end
    
    Queue->>ProcessInput: Receive None
    ProcessInput-->>Client: Stop iteration
    
    Note over RunSession: Continues even if client disconnects
```

**Key Implementation Details:**

- **Active flag**: `active = {"value": True}` tracks whether the consumer is still listening ([python/valuecell/core/coordinate/orchestrator.py:112]())
- **Emit function**: Drops emissions if `active["value"]` is `False` to avoid queue buildup ([python/valuecell/core/coordinate/orchestrator.py:114-122]())
- **Consumer cancellation**: Sets `active["value"] = False` but does NOT cancel the producer task ([python/valuecell/core/coordinate/orchestrator.py:138-141]())
- **Producer completion**: Always sends `None` to signal end ([python/valuecell/core/coordinate/orchestrator.py:170-174]())

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:98-174]()

---

### New Request Processing

The `_handle_new_request()` method ([python/valuecell/core/coordinate/orchestrator.py:292-402]()) handles brand-new user queries through a multi-phase pipeline:

**Phase 1: SuperAgent Triage**

If `target_agent_name` equals `super_agent_service.name` (default for user-initiated chat), the SuperAgent performs intent classification:

1. Emit `REASONING_STARTED` event
2. Stream reasoning chunks from `super_agent_service.run(user_input)`
3. Collect final `SuperAgentOutcome`
4. Emit `REASONING_COMPLETED` event

**Outcome Handling:**

| Decision | Action |
|----------|--------|
| `ANSWER` | Stream the answer content directly and return (skip planning) |
| `HANDOFF_TO_PLANNER` | Update `user_input.query` with enriched query and proceed to planning |

**Phase 2: Planning Task Creation**

```python
context_aware_callback = self._create_context_aware_callback(conversation_id)
planning_task = self.plan_service.start_planning_task(
    user_input, thread_id, context_aware_callback
)
```

The callback allows the planner to request additional user input by calling it with a `UserInputRequest` object.

**Phase 3: Planning Monitoring**

`_monitor_planning_task()` ([python/valuecell/core/coordinate/orchestrator.py:419-510]()) polls the planning task while watching for user input requests:

```mermaid
stateDiagram-v2
    [*] --> MonitoringPlan
    MonitoringPlan --> CheckPending: Every 100ms
    CheckPending --> SaveContext: has_pending_request()
    CheckPending --> CheckDone: No pending request
    SaveContext --> RequireInput: Create ExecutionContext
    RequireInput --> [*]: Return plan_require_user_input
    CheckDone --> ExecutePlan: planning_task.done()
    CheckDone --> MonitoringPlan: Not done
    ExecutePlan --> [*]: Execute tasks
```

If the planner requests user input:
1. Create `ExecutionContext` with stage `"planning"`
2. Store planning task and callback in context metadata
3. Update conversation status to `REQUIRE_USER_INPUT`
4. Emit `plan_require_user_input` response with prompt
5. Return (pausing execution)

If planning completes:
1. Await the planning task to get `ExecutionPlan`
2. Set conversation title from first task title (if not already set)
3. Execute the plan via `task_executor.execute_plan()`

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:292-510]()

---

### Conversation Continuation (Resume After User Input)

When the user provides additional input for a conversation in `REQUIRE_USER_INPUT` status, `_handle_conversation_continuation()` ([python/valuecell/core/coordinate/orchestrator.py:227-290]()) resumes execution:

**Validation Steps:**

1. Check `ExecutionContext` exists for the conversation ([python/valuecell/core/coordinate/orchestrator.py:243-249]())
2. Validate context integrity and user match ([python/valuecell/core/coordinate/orchestrator.py:254-261]())
3. Check TTL expiration via `context.is_expired()`

**Resume Flow:**

```mermaid
graph TB
    UserInput["User provides<br/>additional input"]
    Validate["Validate ExecutionContext"]
    ThreadStart["Emit thread_started"]
    StoreResponse["Store user response<br/>in context.metadata"]
    ProvideResponse["plan_service.provide_user_response()"]
    ActivateConv["conversation_service.activate()"]
    
    CheckStage{"context.stage?"}
    
    ContinuePlan["_continue_planning()"]
    MonitorAgain["Monitor planning task<br/>(may request input again)"]
    ExecutePlan["Execute completed plan"]
    
    UserInput --> Validate
    Validate --> ThreadStart
    ThreadStart --> StoreResponse
    StoreResponse --> ProvideResponse
    ProvideResponse --> ActivateConv
    ActivateConv --> CheckStage
    
    CheckStage -->|"planning"| ContinuePlan
    CheckStage -->|other| UnsupportedError["Emit system_failed<br/>(not yet supported)"]
    
    ContinuePlan --> MonitorAgain
    MonitorAgain --> ExecutePlan
```

**_continue_planning() Logic** ([python/valuecell/core/coordinate/orchestrator.py:531-579]()):

1. Retrieve `planning_task` and `original_user_input` from context metadata
2. Monitor the planning task again (same as initial monitoring)
3. If the planner requests more input, emit another `plan_require_user_input` and return
4. When planning completes, delete the execution context and execute the plan

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:227-290](), [python/valuecell/core/coordinate/orchestrator.py:531-579]()

---

## Conversation State Management

### Status Transitions

The `ConversationStatus` enumeration defines three states:

| Status | Meaning | Transitions To |
|--------|---------|----------------|
| `ACTIVE` | Normal processing state | `REQUIRE_USER_INPUT` (when planner needs input) |
| `REQUIRE_USER_INPUT` | Execution paused, awaiting user response | `ACTIVE` (when user provides input) |
| `CLOSED` | Conversation ended | N/A |

**State Machine:**

```mermaid
stateDiagram-v2
    [*] --> ACTIVE: ensure_conversation()
    ACTIVE --> REQUIRE_USER_INPUT: planner requests input<br/>(require_user_input)
    REQUIRE_USER_INPUT --> ACTIVE: user provides input<br/>(activate)
    ACTIVE --> CLOSED: User closes conversation
    REQUIRE_USER_INPUT --> CLOSED: User closes conversation
    CLOSED --> [*]
```

**Methods:**

- `conversation_service.require_user_input(conversation_id)`: Transitions to `REQUIRE_USER_INPUT` ([python/valuecell/core/coordinate/orchestrator.py:470]())
- `conversation_service.activate(conversation_id)`: Transitions back to `ACTIVE` ([python/valuecell/core/coordinate/orchestrator.py:275]())

**Sources:** [python/valuecell/core/conversation/service.py]() (referenced), [python/valuecell/core/coordinate/orchestrator.py:470,275]()

---

### ExecutionContext Lifecycle

```mermaid
sequenceDiagram
    participant Orch as AgentOrchestrator
    participant Planner as PlanService
    participant Contexts as _execution_contexts
    participant Conversation
    
    Orch->>Planner: start_planning_task()
    Planner->>Planner: LLM analysis
    
    alt Planner needs user input
        Planner->>Planner: request_user_input()
        Orch->>Orch: Detect pending request
        Orch->>Contexts: Create ExecutionContext("planning")
        Orch->>Contexts: Store planning_task, original_user_input
        Orch->>Conversation: require_user_input()
        Orch-->>Client: Emit plan_require_user_input
        
        Note over Orch,Contexts: Execution paused
        
        Client->>Orch: User provides input (new UserInput)
        Orch->>Contexts: Retrieve ExecutionContext
        Orch->>Orch: Validate context (TTL, user_id)
        Orch->>Planner: provide_user_response()
        Orch->>Conversation: activate()
        Orch->>Planner: Continue monitoring planning_task
        
        alt Planner needs MORE input
            Note over Orch: Repeat cycle (keep context)
        else Planning completes
            Planner-->>Orch: ExecutionPlan
            Orch->>Contexts: Delete ExecutionContext
            Orch->>Orch: Execute plan
        end
    else Planner completes directly
        Planner-->>Orch: ExecutionPlan
        Orch->>Orch: Execute plan
    end
```

**Cleanup:**

- `_cancel_execution()` ([python/valuecell/core/coordinate/orchestrator.py:608-623]()): Cancels planning task, removes context, clears pending request, activates conversation
- `_cleanup_expired_contexts()` ([python/valuecell/core/coordinate/orchestrator.py:625-643]()): Sweeps expired contexts based on TTL (not currently invoked automatically, but available for background cleanup jobs)

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:459-579](), [python/valuecell/core/coordinate/orchestrator.py:608-643]()

---

## Service Dependencies

### AgentServiceBundle Composition

The `AgentServiceBundle` class ([python/valuecell/core/coordinate/services.py]() - not shown but referenced in orchestrator) uses the **Service Locator pattern** to compose all required services with automatic dependency injection:

**Composition in AgentOrchestrator.__init__()** ([python/valuecell/core/coordinate/orchestrator.py:71-91]()):

```python
services = AgentServiceBundle.compose(
    conversation_service=conversation_service,
    event_service=event_service,
    plan_service=plan_service,
    super_agent_service=super_agent_service,
    task_executor=task_executor,
)

self.conversation_service = services.conversation_service
self.event_service = services.event_service
self.super_agent_service = services.super_agent_service
self.plan_service = services.plan_service
self.task_executor = services.task_executor
```

**Dependency Graph:**

```mermaid
graph TB
    Orch["AgentOrchestrator"]
    
    ConvSvc["ConversationService"]
    EventSvc["EventResponseService"]
    SuperSvc["SuperAgentService"]
    PlanSvc["PlanService"]
    TaskExec["TaskExecutor"]
    
    TaskSvc["TaskService"]
    AgentConn["RemoteConnections"]
    
    Orch --> ConvSvc
    Orch --> EventSvc
    Orch --> SuperSvc
    Orch --> PlanSvc
    Orch --> TaskExec
    
    EventSvc --> ConvSvc
    PlanSvc --> AgentConn
    TaskExec --> AgentConn
    TaskExec --> TaskSvc
    TaskExec --> EventSvc
    TaskExec --> ConvSvc
```

**Service Responsibilities:**

| Service | Primary Responsibility | Key Methods |
|---------|------------------------|-------------|
| `ConversationService` | Conversation CRUD, status management | `ensure_conversation()`, `require_user_input()`, `activate()` |
| `EventResponseService` | Response factory and persistence | `emit()`, `factory.*`, `route_task_status()` |
| `SuperAgentService` | Intent triage before planning | `run(user_input)` → `SuperAgentOutcome` |
| `PlanService` | Planning task management | `start_planning_task()`, `provide_user_response()` |
| `TaskExecutor` | Task execution and streaming | `execute_plan()`, `execute_task()` |

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:71-91]()

---

## Response Streaming and Persistence

### Event Emission Flow

Every response emitted by the orchestrator follows this path:

```mermaid
graph LR
    Factory["EventResponseService.factory<br/>(ResponseFactory)"]
    Emit["event_service.emit()"]
    Persist["conversation_service.manager<br/>.add_item()"]
    Return["return BaseResponse"]
    
    Factory -->|"Create BaseResponse"| Emit
    Emit -->|"Persist to DB"| Persist
    Persist --> Return
    Return -->|"Yield to client"| SSE["SSE stream"]
```

**ResponseFactory Methods** (referenced from event_service.factory):

| Method | Event Type | Purpose |
|--------|------------|---------|
| `conversation_started()` | `CONVERSATION_STARTED` | New conversation created |
| `thread_started()` | `THREAD_STARTED` | New thread (user query) started |
| `tool_call()` | `TOOL_CALL_STARTED` / `TOOL_CALL_COMPLETED` | Tool invocation lifecycle |
| `reasoning()` | `REASONING_STARTED` / `REASONING` / `REASONING_COMPLETED` | Agent reasoning stream |
| `message_response_general()` | `MESSAGE_CHUNK` | General message content |
| `plan_require_user_input()` | `PLAN_REQUIRE_USER_INPUT` | Request user input during planning |
| `task_started()` | `TASK_STARTED` | Task execution started |
| `task_completed()` | `TASK_COMPLETED` | Task completed successfully |
| `task_failed()` | `TASK_FAILED` | Task failed with error |
| `system_failed()` | `SYSTEM_FAILED` | System-level error |
| `done()` | `DONE` | Thread/conversation completion |

**Persistence:**

Each emitted response is persisted as a `ConversationItem` ([python/valuecell/core/types.py:260-282]()) to the conversation manager's storage layer (SQLite). This enables:
1. Conversation history retrieval
2. Resume interrupted conversations across sessions
3. Audit trails for all agent interactions

**Sources:** [python/valuecell/core/event/service.py]() (referenced), [python/valuecell/core/types.py:260-282]()

---

## Response Types and Events

### Event Type Hierarchy

```mermaid
graph TB
    ConvItemEvent["ConversationItemEvent<br/>(Union type)"]
    
    SysEvent["SystemResponseEvent"]
    TaskEvent["TaskStatusEvent"]
    StreamEvent["StreamResponseEvent"]
    NotifyEvent["NotifyResponseEvent"]
    CommonEvent["CommonResponseEvent"]
    
    ConvItemEvent --> SysEvent
    ConvItemEvent --> TaskEvent
    ConvItemEvent --> StreamEvent
    ConvItemEvent --> NotifyEvent
    ConvItemEvent --> CommonEvent
    
    SysEvent --> ConvStart["CONVERSATION_STARTED"]
    SysEvent --> ThreadStart["THREAD_STARTED"]
    SysEvent --> PlanReq["PLAN_REQUIRE_USER_INPUT"]
    SysEvent --> PlanFail["PLAN_FAILED"]
    SysEvent --> SysFail["SYSTEM_FAILED"]
    SysEvent --> Done["DONE"]
    
    TaskEvent --> TaskStart["TASK_STARTED"]
    TaskEvent --> TaskComp["TASK_COMPLETED"]
    TaskEvent --> TaskFail["TASK_FAILED"]
    TaskEvent --> TaskCancel["TASK_CANCELLED"]
    
    StreamEvent --> MsgChunk["MESSAGE_CHUNK"]
    StreamEvent --> ToolStart["TOOL_CALL_STARTED"]
    StreamEvent --> ToolComp["TOOL_CALL_COMPLETED"]
    StreamEvent --> ReasonStart["REASONING_STARTED"]
    StreamEvent --> Reason["REASONING"]
    StreamEvent --> ReasonComp["REASONING_COMPLETED"]
    
    NotifyEvent --> Msg["MESSAGE"]
    
    CommonEvent --> CompGen["COMPONENT_GENERATOR"]
```

**Sources:** [python/valuecell/core/types.py:38-79]()

---

## Key Implementation Patterns

### Context-Aware Callback for User Input Requests

The orchestrator provides the planner with a callback that automatically associates user input requests with the correct conversation:

```python
def _create_context_aware_callback(self, conversation_id: str):
    async def context_aware_handle(request):
        request.conversation_id = conversation_id
        self.plan_service.register_user_input(conversation_id, request)
    return context_aware_handle
```

**Flow:**

1. Planner calls callback with `UserInputRequest`
2. Callback tags request with `conversation_id`
3. Callback registers request in `plan_service`
4. Orchestrator detects pending request via `plan_service.has_pending_request(conversation_id)`
5. Orchestrator emits `plan_require_user_input` to client

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:404-417]()

---

### Conversation Title Auto-Setting

The orchestrator automatically sets a conversation title from the first task's title after planning completes (if no title exists):

```python
async def _maybe_set_conversation_title(
    self, conversation_id: str, title: Optional[str]
):
    if not title or not str(title).strip():
        return
    conversation = await self.conversation_service.get_conversation(conversation_id)
    if not conversation or conversation.title:
        return  # Already has title
    conversation.title = str(title).strip()
    await self.conversation_service.manager.update_conversation(conversation)
```

**Invocation Points:**
- After planning completes in `_monitor_planning_task()` ([python/valuecell/core/coordinate/orchestrator.py:506-508]())
- After planning completes in `_continue_planning()` ([python/valuecell/core/coordinate/orchestrator.py:574-576]())

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:581-606]()

---

### Error Handling and Recovery

The orchestrator implements multiple layers of error handling:

**Layer 1: Pipeline-Level Try/Except** ([python/valuecell/core/coordinate/orchestrator.py:216-225]()):

Catches all exceptions during `_generate_responses()` and emits `system_failed` + `done` events.

**Layer 2: Session Runner Wrapper** ([python/valuecell/core/coordinate/orchestrator.py:160-174]()):

Catches exceptions in the background producer task to prevent crashes. Ensures `None` is always sent to signal completion.

**Layer 3: Task Executor Error Handling**:

Individual tasks handle their own errors via `task_executor.execute_task()`, emitting `task_failed` events as needed.

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:150-225]()

---

## Testing Patterns

The test suite ([python/valuecell/core/coordinate/tests/test_orchestrator.py]()) demonstrates key usage patterns:

**Test: Happy Path Streaming** ([python/valuecell/core/coordinate/tests/test_orchestrator.py:309-337]()):
- Mocks agent card, client, and task manager
- Simulates streaming response with chunks
- Verifies task lifecycle methods called

**Test: Sets Conversation Title** ([python/valuecell/core/coordinate/tests/test_orchestrator.py:340-368]()):
- Forces conversation creation path
- Verifies title set from first task's title

**Test: SuperAgent Answer Short-Circuits** ([python/valuecell/core/coordinate/tests/test_orchestrator.py:504-539]()):
- SuperAgent returns `ANSWER` decision
- Verifies planner never called

**Test: Require User Input** ([python/valuecell/core/coordinate/tests/test_orchestrator.py:542-568]()):
- Mocks conversation in `REQUIRE_USER_INPUT` status
- Verifies `_handle_conversation_continuation()` invoked

**Sources:** [python/valuecell/core/coordinate/tests/test_orchestrator.py:309-568]()

---

