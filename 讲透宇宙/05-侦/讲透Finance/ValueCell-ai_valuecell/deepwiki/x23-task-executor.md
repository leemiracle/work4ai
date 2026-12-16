<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Task Executor · fetched 2026-11-12 -->

# Task Execution and Conversation Management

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

This document explains how ValueCell executes multi-agent workflows and manages conversation state. It covers:

- **TaskExecutor**: Orchestrates ExecutionPlan execution, manages task lifecycle, and streams agent responses
- **ConversationService**: High-level API for conversation state management and item persistence
- **ExecutionContext**: Enables pause/resume capabilities for Human-in-the-Loop (HITL) workflows
- **Response Streaming Pipeline**: How streaming responses are buffered, persisted, and delivered to clients

The TaskExecutor is the runtime engine that translates ExecutionPlans into running tasks, coordinates with remote agents via A2A protocol, and handles both one-time and scheduled/recurring task patterns. ConversationService provides the state layer that tracks conversation status and persists conversation items through pluggable storage backends.

For upstream planning that creates ExecutionPlans, see [SuperAgent Triage and Execution Planning](#2.1.2). For the overall orchestration lifecycle, see [AgentOrchestrator and Request Lifecycle](#2.1.1).

---

## System Architecture Overview

The task execution and conversation management layer consists of three primary components that work together to run multi-agent workflows:

### Component Interaction Diagram

```mermaid
graph TB
    subgraph "Execution Layer"
        Orch["AgentOrchestrator"]
        TE["TaskExecutor"]
        ExecCtx["ExecutionContext<br/>(Dict[str, ExecutionContext])"]
    end
    
    subgraph "State Management Layer"
        CS["ConversationService"]
        ConvMgr["ConversationManager"]
        TS["TaskService"]
        TaskMgr["TaskManager"]
    end
    
    subgraph "Response Processing"
        ES["EventResponseService"]
        RespFactory["ResponseFactory"]
        RespBuffer["ResponseBuffer"]
    end
    
    subgraph "Agent Communication"
        RC["RemoteConnections"]
        AgentClient["AgentClient"]
    end
    
    subgraph "Persistence"
        ItemStore["ItemStore<br/>(SQLite/InMemory)"]
        ConvItem["ConversationItem"]
    end
    
    Orch -->|"execute_plan()"| TE
    Orch --> ExecCtx
    Orch --> CS
    
    TE --> TS
    TE --> ES
    TE --> RC
    TE --> CS
    
    CS --> ConvMgr
    TS --> TaskMgr
    
    ES --> RespFactory
    ES --> RespBuffer
    ES --> CS
    
    RC --> AgentClient
    
    ConvMgr --> ItemStore
    ItemStore --> ConvItem
```

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:67-91](), [python/valuecell/core/task/executor.py:95-110](), [python/valuecell/core/conversation/service.py:18-26]()

### Component Responsibilities

| Component | Responsibility | Persistence |
|-----------|---------------|-------------|
| **TaskExecutor** | Execute ExecutionPlans, manage task lifecycle, stream agent responses | Delegates to services |
| **ConversationService** | High-level conversation state API, wrap ConversationManager | Via ItemStore |
| **ExecutionContext** | Store metadata for paused HITL workflows | Ephemeral (in-memory, expires) |
| **TaskService** | Task state management wrapper | Via TaskManager (in-memory) |
| **EventResponseService** | Route and buffer responses for persistence and streaming | Delegates to ConversationService |

**Sources:** [python/valuecell/core/task/executor.py:95-110](), [python/valuecell/core/conversation/service.py:18-26](), [python/valuecell/core/coordinate/orchestrator.py:30-65]()

---

## TaskExecutor: Plan Execution Engine

`TaskExecutor` is the runtime engine that translates `ExecutionPlan` objects into executing tasks. It manages task lifecycle, coordinates with remote agents via the A2A protocol, handles streaming responses, and supports both one-time and scheduled/recurring task patterns.

### TaskExecutor Initialization

```python
# TaskExecutor initialization in AgentOrchestrator
self.task_executor = TaskExecutor(
    agent_connections=agent_connections,
    task_service=task_service,
    event_service=event_service,
    conversation_service=conversation_service,
    poll_interval=DEFAULT_EXECUTION_POLL_INTERVAL,
)
```

**Key Dependencies:**
- `agent_connections` (RemoteConnections): Manages agent client pool for A2A communication
- `task_service` (TaskService): Wrapper around TaskManager for task state updates
- `event_service` (EventResponseService): Routes and persists responses
- `conversation_service` (ConversationService): Manages conversation state

**Sources:** [python/valuecell/core/task/executor.py:95-110](), [python/valuecell/core/coordinate/orchestrator.py:78-91]()

### Plan Execution Flow

The TaskExecutor's primary entry point is `execute_plan()`, which processes all tasks in an ExecutionPlan sequentially:

#### Plan Execution Sequence Diagram

```mermaid
sequenceDiagram
    participant Orch as "AgentOrchestrator"
    participant TE as "TaskExecutor.execute_plan()"
    participant CS as "ConversationService"
    participant Task
    participant A2A as "AgentClient (A2A)"
    participant ES as "EventResponseService"
    
    Orch->>TE: "execute_plan(plan, thread_id)"
    
    alt "plan.guidance_message exists"
        TE->>ES: "emit guidance as message_chunk"
        TE-->>Orch: "yield guidance response"
        Note over TE: "Early return - no tasks to execute"
    end
    
    loop "for each task in plan.tasks"
        alt "task.handoff_from_super_agent"
            TE->>CS: "ensure_conversation(subagent_conversation_id)"
            TE->>ES: "emit subagent START component"
            TE->>ES: "emit thread_started"
        end
        
        TE->>TE: "_execute_task(task, thread_id)"
        TE->>Task: "update status to RUNNING"
        TE->>A2A: "send_message(task.query)"
        
        loop "streaming responses"
            A2A-->>TE: "TaskArtifactUpdateEvent"
            TE->>ES: "route and buffer response"
            TE-->>Orch: "yield response"
        end
        
        alt "task.handoff_from_super_agent"
            TE->>ES: "emit subagent END component"
        end
        
        TE->>Task: "update status to COMPLETED"
    end
    
    TE-->>Orch: "final responses"
```

**Sources:** [python/valuecell/core/task/executor.py:112-204]()

### Task Execution with Streaming

The `_execute_task()` method handles individual task execution with full streaming support:

**Execution Steps:**
1. **Start task**: Update TaskService status to RUNNING
2. **Prepare metadata**: Inject user profile, language, timezone into `dependencies`
3. **Handle scheduled tasks**: Emit controller component for recurring tasks
4. **Execute run loop**: 
   - For one-time tasks: Single execution
   - For scheduled tasks: Loop with calculated delays between runs
5. **Stream responses**: Process A2A events via `_execute_single_task_run()`
6. **Complete task**: Update status to COMPLETED/FAILED

**Key Code Structure:**

```python
async def _execute_task(
    self,
    task: Task,
    thread_id: str,
    metadata: Optional[dict] = None,
    *,
    on_before_done: Optional[Callable[[], Awaitable[Optional[BaseResponse]]]] = None,
) -> AsyncGenerator[BaseResponse, None]:
    await self._task_service.start_task(task_id)
    
    # Prepare execution metadata with dependencies
    exec_metadata[DEPENDENCIES] = {
        USER_PROFILE: get_user_profile_metadata(task.user_id),
        CURRENT_CONTEXT: {},
        LANGUAGE: get_current_language(),
        TIMEZONE: get_current_timezone(),
    }
    
    # Scheduled task handling
    if task.is_scheduled():
        yield await self._event_service.emit(
            self._event_service.factory.schedule_task_controller_component(...)
        )
    
    # Execution loop (one-time or recurring)
    try:
        while True:
            async for response in self._execute_single_task_run(task, thread_id, exec_metadata):
                yield response
            
            if not task.is_scheduled():
                break
            
            delay = calculate_next_execution_delay(task.schedule_config)
            await self._sleep_with_cancellation(task, delay)
            
            if task.is_finished():
                break
        
        await self._task_service.complete_task(task_id)
    except Exception as exc:
        await self._task_service.fail_task(task_id, str(exc))
        raise
```

**Sources:** [python/valuecell/core/task/executor.py:232-315]()

### Single Task Run Execution

The `_execute_single_task_run()` method performs one execution of a task, handling A2A communication and response streaming:

**Execution Flow:**
1. Get agent client via `RemoteConnections`
2. Check agent streaming capability from agent card
3. Send message via A2A protocol
4. Process streaming events:
   - `TaskArtifactUpdateEvent`: Artifact/message chunks
   - `TaskStatusUpdateEvent`: Status updates (submitted, working, completed, failed)
5. Accumulate results for scheduled tasks via `ScheduledTaskResultAccumulator`
6. Emit final component for scheduled task results

**A2A Event Processing:**

```python
async for remote_task, event in remote_response:
    if event is None:
        # Initial task submission
        task.remote_task_ids.append(remote_task.id)
        continue
    
    if isinstance(event, TaskArtifactUpdateEvent):
        # Stream artifact chunks
        for response in self._event_service.route_artifact_update(...):
            accumulated_responses = accumulator.consume([response])
            for resp in accumulated_responses:
                yield resp
    
    elif isinstance(event, TaskStatusUpdateEvent):
        # Handle task status changes
        for response in self._event_service.route_task_status(...):
            yield response
```

**Sources:** [python/valuecell/core/task/executor.py:317-432]()

### Scheduled Task Handling

The TaskExecutor supports recurring task patterns using `ScheduleConfig`:

**Schedule Types:**
- **Interval-based**: `interval_minutes` - Run every N minutes
- **Daily time**: `daily_time` - Run once per day at specific time (HH:MM format)

**Scheduled Task Result Accumulation:**

The `ScheduledTaskResultAccumulator` class collects streaming output from scheduled task runs and emits a single result component:

```mermaid
graph LR
    A["Agent streams<br/>MESSAGE_CHUNK"] --> B["Accumulator<br/>buffers content"]
    B --> C["Task completes"]
    C --> D["Accumulator.finalize()<br/>emits result component"]
    D --> E["ScheduledTaskComponentContent<br/>with aggregated result"]
```

**Result Filtering:**
- Collects: `MESSAGE_CHUNK` events
- Filters out: `REASONING`, `TOOL_CALL` events (not shown in final result)

**Sources:** [python/valuecell/core/task/executor.py:39-93, 290-298]()

### Task Model and Status

Tasks follow a state machine managed by TaskService/TaskManager:

#### Task Status State Machine

```mermaid
stateDiagram-v2
    [*] --> "PENDING": "Task created in plan"
    "PENDING" --> "RUNNING": "start_task()"
    "RUNNING" --> "COMPLETED": "complete_task()"
    "RUNNING" --> "FAILED": "fail_task(error)"
    "RUNNING" --> "CANCELLED": "cancel_task()"
    "COMPLETED" --> [*]
    "FAILED" --> [*]
    "CANCELLED" --> [*]
```

**Task Model Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `task_id` | str | Unique task identifier |
| `conversation_id` | str | Parent conversation |
| `thread_id` | str | Parent thread within conversation |
| `user_id` | str | User who initiated task |
| `agent_name` | str | Target agent name |
| `query` | str | Task query/instruction |
| `status` | TaskStatus | Current execution status |
| `pattern` | TaskPattern | ONCE or RECURRING |
| `schedule_config` | Optional[ScheduleConfig] | Scheduling parameters |
| `remote_task_ids` | List[str] | A2A remote task IDs |
| `handoff_from_super_agent` | bool | Whether subagent handoff |

**Sources:** [python/valuecell/core/task/models.py]() (referenced), [python/valuecell/core/task/executor.py:232-246]()

---

## ConversationService: State Management

`ConversationService` provides a high-level API for conversation state management, wrapping the lower-level `ConversationManager` to expose clean conversation operations without coupling callers to implementation details.

### ConversationService Architecture

```mermaid
graph TB
    TE["TaskExecutor"]
    ES["EventResponseService"]
    Orch["AgentOrchestrator"]
    
    CS["ConversationService<br/>High-level API"]
    ConvMgr["ConversationManager<br/>Implementation"]
    ItemStore["ItemStore<br/>(SQLite/InMemory)"]
    
    TE --> CS
    ES --> CS
    Orch --> CS
    
    CS --> ConvMgr
    ConvMgr --> ItemStore
    
    ConvMgr --> ConvModel["Conversation<br/>conversation_id, status,<br/>user_id, title"]
    ItemStore --> ConvItem["ConversationItem<br/>item_id, role, event,<br/>payload, metadata"]
```

**Sources:** [python/valuecell/core/conversation/service.py:18-26](), [python/valuecell/core/coordinate/orchestrator.py:86-88]()

### ConversationService API

The `ConversationService` class exposes conversation operations through a clean interface:

| Method | Description | Returns |
|--------|-------------|---------|
| `ensure_conversation(user_id, conversation_id, title, agent_name)` | Get or create conversation | `(Conversation, bool)` - conversation and created flag |
| `get_conversation(conversation_id)` | Retrieve conversation by id | `Optional[Conversation]` |
| `activate(conversation_id)` | Set status to ACTIVE | `bool` - success |
| `require_user_input(conversation_id)` | Set status to REQUIRE_USER_INPUT (HITL pause) | `bool` - success |
| `set_status(conversation_id, status)` | Set arbitrary status | `bool` - success |
| `add_item(role, event, conversation_id, thread_id, task_id, payload, item_id, agent_name, metadata)` | Persist conversation item | `Optional[ConversationItem]` |
| `get_conversation_items(conversation_id, event, component_type, limit, offset)` | Query conversation items with filtering | `List[ConversationItem]` |

**Implementation:**

```python
class ConversationService:
    def __init__(self, manager: ConversationManager) -> None:
        self._manager = manager
    
    async def ensure_conversation(
        self,
        user_id: str,
        conversation_id: str,
        title: Optional[str] = None,
        agent_name: Optional[str] = None,
    ) -> Tuple[Conversation, bool]:
        """Return the conversation, creating it if it does not exist."""
        conversation = await self._manager.get_conversation(conversation_id)
        created = False
        if conversation is None:
            conversation = await self._manager.create_conversation(
                user_id=user_id,
                title=title,
                conversation_id=conversation_id,
                agent_name=agent_name,
            )
            created = True
        return conversation, created
```

**Sources:** [python/valuecell/core/conversation/service.py:18-141]()

### Conversation Status Lifecycle

Conversations track execution state through status values:

#### Conversation Status State Machine

```mermaid
stateDiagram-v2
    [*] --> "ACTIVE": "ensure_conversation()"
    "ACTIVE" --> "REQUIRE_USER_INPUT": "require_user_input()<br/>(Planner needs input)"
    "REQUIRE_USER_INPUT" --> "ACTIVE": "activate()<br/>(User provides input)"
    "ACTIVE" --> [*]: "Conversation ends"
    "REQUIRE_USER_INPUT" --> [*]: "Conversation timeout"
```

**Status Values:**

| Status | Description | Trigger |
|--------|-------------|---------|
| `ACTIVE` | Normal execution, no user input needed | Default state, after user responds |
| `REQUIRE_USER_INPUT` | Execution paused waiting for user clarification | Planner requests input via UserInputRequest |

**Usage in Orchestrator:**

```python
# Check conversation status to determine flow
async def process_user_input(self, user_input: UserInput):
    conversation, created = await self.conversation_service.ensure_conversation(...)
    
    if conversation.status == ConversationStatus.REQUIRE_USER_INPUT:
        # Resume interrupted execution
        async for response in self._handle_conversation_continuation(user_input):
            yield response
    else:
        # Start new request
        async for response in self._handle_new_request(user_input):
            yield response
```

**Sources:** [python/valuecell/core/conversation/service.py:52-76](), [python/valuecell/core/coordinate/orchestrator.py:182-201]()

### Item Persistence Flow

ConversationService delegates item persistence to ConversationManager, which uses pluggable ItemStore backends:

```mermaid
sequenceDiagram
    participant Caller
    participant CS as "ConversationService"
    participant CM as "ConversationManager"
    participant IS as "ItemStore<br/>(SQLite)"
    
    Caller->>CS: "add_item(role, event, ...)"
    CS->>CM: "add_item(role, event, ...)"
    CM->>CM: "Create ConversationItem"
    CM->>IS: "add_item(item)"
    IS->>IS: "INSERT INTO conversation_items"
    IS-->>CM: "item persisted"
    CM-->>CS: "ConversationItem"
    CS-->>Caller: "ConversationItem"
```

**ItemStore Implementations:**

- **SQLiteItemStore**: Durable persistence to SQLite database
  - Default location: `~/.valuecell/valuecell.db` (OS-specific)
  - Indexed columns: `conversation_id`, `thread_id`, `task_id`, `event`, `created_at`
- **InMemoryItemStore**: Ephemeral in-memory storage for testing

**Sources:** [python/valuecell/core/conversation/service.py:78-115](), [python/valuecell/core/coordinate/orchestrator.py:86-88]()


---

## ExecutionContext: Pause/Resume Capability

For Human-in-the-Loop (HITL) workflows, `AgentOrchestrator` maintains ephemeral `ExecutionContext` objects that enable pausing and resuming execution when the planner requires user input. ExecutionContext stores lightweight metadata about interrupted workflows.

### ExecutionContext Structure

`ExecutionContext` is stored in-memory and deliberately not persisted to disk:

#### ExecutionContext Class Diagram

```mermaid
classDiagram
    class ExecutionContext {
        +str stage
        +str conversation_id
        +str thread_id
        +str user_id
        +float created_at
        +Dict~str,Any~ metadata
        +is_expired(max_age_seconds) bool
        +validate_user(user_id) bool
        +add_metadata(**kwargs)
        +get_metadata(key, default)
    }
    
    class AgentOrchestrator {
        -Dict~str,ExecutionContext~ _execution_contexts
        +process_user_input(user_input)
        +_handle_conversation_continuation(user_input)
        +_cancel_execution(conversation_id)
        +_cleanup_expired_contexts()
    }
    
    AgentOrchestrator --> ExecutionContext
```

**ExecutionContext Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `stage` | str | Execution stage: `"planning"` or `"execution"` |
| `conversation_id` | str | Conversation that is paused |
| `thread_id` | str | Thread that is paused |
| `user_id` | str | User who initiated request (for validation) |
| `created_at` | float | Timestamp from `asyncio.get_event_loop().time()` |
| `metadata` | Dict | Arbitrary stage-specific data |

**Common Metadata Keys for Planning Stage:**

| Key | Description |
|-----|-------------|
| `original_user_input` | The original UserInput that started planning |
| `planning_task` | The asyncio.Task running `planner.create_plan()` |
| `planner_callback` | Callback to provide user input to planner |

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:30-65]()

### HITL Pause/Resume Flow

When the planner requires user input via `UserInputRequest`, the orchestrator pauses execution and stores an ExecutionContext:

#### HITL Lifecycle Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Orch as "AgentOrchestrator"
    participant CS as "ConversationService"
    participant PS as "PlanService"
    participant Planner as "ExecutionPlanner"
    participant ExecCtx as "_execution_contexts<br/>[conversation_id]"
    
    User->>Orch: "process_user_input(query)"
    Orch->>CS: "ensure_conversation()"
    CS-->>Orch: "Conversation (status=ACTIVE)"
    
    Orch->>PS: "start_planning_task(user_input, callback)"
    PS->>Planner: "create_plan() async"
    
    rect rgb(255, 250, 240)
        Note over Planner: "Planner needs clarification<br/>(e.g., missing ticker symbol)"
        Planner->>PS: "callback(UserInputRequest)"
        PS->>PS: "register_user_input()"
        PS-->>Orch: "has_pending_request() = True"
    end
    
    Orch->>ExecCtx: "Create ExecutionContext<br/>stage='planning'"
    Note over ExecCtx: "metadata={<br/>  planning_task,<br/>  original_user_input,<br/>  planner_callback<br/>}"
    
    Orch->>CS: "require_user_input(conversation_id)"
    Note over CS: "status = REQUIRE_USER_INPUT"
    
    Orch-->>User: "PLAN_REQUIRE_USER_INPUT event<br/>with prompt"
    
    Note over User: "User provides answer<br/>(e.g., 'AAPL')"
    
    User->>Orch: "process_user_input(response='AAPL')"
    Orch->>CS: "get_conversation(conversation_id)"
    CS-->>Orch: "status = REQUIRE_USER_INPUT"
    
    Note over Orch: "Detect continuation flow"
    
    Orch->>ExecCtx: "Retrieve context"
    Orch->>ExecCtx: "validate_user(user_id)"
    ExecCtx-->>Orch: "Valid"
    
    Orch->>ExecCtx: "add_metadata(pending_response='AAPL')"
    Orch->>PS: "provide_user_response('AAPL')"
    PS->>Planner: "Resume planning_task"
    
    Orch->>CS: "activate(conversation_id)"
    Note over CS: "status = ACTIVE"
    
    Note over Planner: "Planning completes"
    
    Planner-->>Orch: "ExecutionPlan"
    Orch->>ExecCtx: "Delete context"
```

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:214-278, 346-389, 420-469]()

### UserInputRequest and PlanService Integration

The planner uses `UserInputRequest` objects to pause execution:

**UserInputRequest Structure:**

```python
class UserInputRequest:
    def __init__(self, prompt: str):
        self.prompt = prompt
        self.response: Optional[str] = None
        self.event = asyncio.Event()
    
    async def wait_for_response(self) -> str:
        """Block until a response is provided and return it."""
        await self.event.wait()
        return self.response
    
    def provide_response(self, response: str):
        """Supply the user's response and wake any waiter."""
        self.response = response
        self.event.set()
```

**PlanService Coordination:**

The `PlanService` tracks pending `UserInputRequest` objects and provides orchestrator APIs:

| Method | Description |
|--------|-------------|
| `register_user_input(conversation_id, request)` | Register pending request for conversation |
| `has_pending_request(conversation_id)` | Check if request exists |
| `get_request_prompt(conversation_id)` | Get prompt text |
| `provide_user_response(conversation_id, response)` | Supply response and set event |
| `clear_pending_request(conversation_id)` | Remove request |

**Sources:** [python/valuecell/core/plan/planner.py:39-75](), [python/valuecell/core/plan/service.py]() (referenced)

### Context Expiration and Cleanup

ExecutionContexts expire after a configurable TTL to prevent stale state:

**Expiration Constants:**

```python
DEFAULT_CONTEXT_TIMEOUT_SECONDS = 3600  # 1 hour
```

**Expiration Check:**

```python
def is_expired(self, max_age_seconds: int = DEFAULT_CONTEXT_TIMEOUT_SECONDS) -> bool:
    """Return True when the context is older than the configured TTL."""
    current_time = asyncio.get_event_loop().time()
    return current_time - self.created_at > max_age_seconds
```

**Cleanup Sweep:**

```python
async def _cleanup_expired_contexts(
    self, max_age_seconds: int = DEFAULT_CONTEXT_TIMEOUT_SECONDS
):
    """Sweep and remove execution contexts older than `max_age_seconds`."""
    expired_conversations = [
        conversation_id
        for conversation_id, context in self._execution_contexts.items()
        if context.is_expired(max_age_seconds)
    ]
    
    for conversation_id in expired_conversations:
        await self._cancel_execution(conversation_id)
        logger.warning(
            f"Cleaned up expired execution context for conversation {conversation_id}"
        )
```

**Context Cancellation:**

When cancelling execution, the orchestrator:
1. Cancels the planning task (if running)
2. Removes ExecutionContext from `_execution_contexts`
3. Clears pending user input from PlanService
4. Resets conversation status to ACTIVE

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:26-27, 47-65, 497-532]()

### User Validation

ExecutionContext validates that the resuming user matches the original requester:

```python
def validate_user(self, user_id: str) -> bool:
    """Validate that the user ID matches the original request"""
    return self.user_id == user_id
```

This prevents user A from providing input for user B's paused execution.

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:54-56, 241-248]()

---

## Response Streaming and Persistence

TaskExecutor and ConversationService work together with EventResponseService to stream agent responses and persist conversation history.

### Response Processing Pipeline

The response pipeline transforms A2A events into persisted ConversationItems:

#### Response Pipeline Architecture Diagram

```mermaid
graph TB
    subgraph "A2A Layer"
        Agent["Remote Agent"]
        A2AClient["AgentClient"]
    end
    
    subgraph "TaskExecutor"
        Execute["_execute_single_task_run()"]
    end
    
    subgraph "EventResponseService"
        Router["ResponseRouter"]
        Factory["ResponseFactory"]
        Buffer["ResponseBuffer"]
    end
    
    subgraph "Persistence"
        CS["ConversationService"]
        CM["ConversationManager"]
        IS["ItemStore<br/>(SQLite)"]
    end
    
    Agent -->|"TaskArtifactUpdateEvent<br/>TaskStatusUpdateEvent"| A2AClient
    A2AClient -->|"stream events"| Execute
    Execute -->|"route_artifact_update()<br/>route_task_status()"| Router
    Router -->|"Create BaseResponse"| Factory
    Factory -->|"annotate() + ingest()"| Buffer
    Buffer -->|"SaveItem list"| CS
    CS -->|"add_item()"| CM
    CM -->|"persist"| IS
    
    Execute -.->|"yield BaseResponse"| UI["UI Client"]
```

**Sources:** [python/valuecell/core/task/executor.py:317-432](), [python/valuecell/core/event/service.py]() (referenced)

### ResponseBuffer and SaveItem

`ResponseBuffer` aggregates streaming responses and generates `SaveItem` objects for persistence:

**Key Responsibilities:**
1. **Assign stable `item_id`**: Generate deterministic IDs based on context for idempotent persistence
2. **Aggregate chunks**: Buffer multiple MESSAGE_CHUNK events into complete paragraphs
3. **Produce SaveItems**: Emit persistence objects when items are complete

**ResponseBuffer Flow:**

```python
# Annotate response with stable item_id
annotated = response_buffer.annotate(response)

# Ingest response and produce SaveItems when ready
save_items = response_buffer.ingest(annotated)

# Persist SaveItems
for item in save_items:
    await conversation_service.add_item(
        role=item.role,
        event=item.event,
        conversation_id=item.conversation_id,
        thread_id=item.thread_id,
        task_id=item.task_id,
        payload=item.payload,
        item_id=item.item_id,
        agent_name=item.agent_name,
        metadata=item.metadata,
    )

# Flush remaining buffered items at task completion
final_items = response_buffer.flush_task(conversation_id, thread_id, task_id)
```

**Sources:** [python/valuecell/core/coordinate/orchestrator.py]() (referenced for usage patterns)

### ConversationItem Structure

`ConversationItem` is the persisted representation of conversation events:

#### ConversationItem Schema

```mermaid
classDiagram
    class ConversationItem {
        +str item_id
        +Role role
        +ConversationItemEvent event
        +str conversation_id
        +Optional~str~ thread_id
        +Optional~str~ task_id
        +Optional~str~ agent_name
        +str payload
        +str metadata
    }
    
    class Role {
        <<enumeration>>
        USER
        AGENT
        SYSTEM
    }
    
    class ConversationItemEvent {
        <<union>>
        StreamResponseEvent
        NotifyResponseEvent
        SystemResponseEvent
        CommonResponseEvent
        TaskStatusEvent
    }
    
    ConversationItem --> Role
    ConversationItem --> ConversationItemEvent
```

**ConversationItem Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `item_id` | str | Unique item identifier (stable for idempotency) |
| `role` | Role | USER, AGENT, or SYSTEM |
| `event` | ConversationItemEvent | Event type (message_chunk, tool_call, etc.) |
| `conversation_id` | str | Parent conversation |
| `thread_id` | Optional[str] | Parent thread within conversation |
| `task_id` | Optional[str] | Parent task within thread |
| `agent_name` | Optional[str] | Agent that produced this item |
| `payload` | str | JSON-serialized response payload |
| `metadata` | str | JSON-serialized additional metadata |

**Sources:** [python/valuecell/core/types.py:260-282]()

### Hierarchical Item Organization

ConversationItems follow a three-level hierarchy:

#### Item Hierarchy Diagram

```mermaid
graph TB
    Conv["Conversation<br/>conversation_id<br/>(User session)"]
    
    Thread1["Thread 1<br/>thread_id<br/>(User message + responses)"]
    Thread2["Thread 2<br/>thread_id"]
    
    Task1["Task 1<br/>task_id<br/>(Agent execution)"]
    Task2["Task 2<br/>task_id"]
    Task3["Task 3<br/>task_id"]
    
    Item1["ConversationItem<br/>item_id<br/>event=message_chunk"]
    Item2["ConversationItem<br/>item_id<br/>event=tool_call_started"]
    Item3["ConversationItem<br/>item_id<br/>event=task_completed"]
    Item4["ConversationItem<br/>item_id<br/>event=component_generator"]
    
    Conv --> Thread1
    Conv --> Thread2
    
    Thread1 --> Task1
    Thread1 --> Task2
    Thread2 --> Task3
    
    Task1 --> Item1
    Task1 --> Item2
    Task2 --> Item3
    Task3 --> Item4
```

**Hierarchy Levels:**

| Level | Identifier | Cardinality | Description |
|-------|------------|-------------|-------------|
| **Conversation** | `conversation_id` | 1 per user session | Persistent context across multiple interactions |
| **Thread** | `thread_id` | N per conversation | Single user query and all responses |
| **Task** | `task_id` | N per thread | Single agent execution (one task per agent in plan) |
| **Item** | `item_id` | N per task | Atomic events (message chunks, tool calls, status updates) |

**Sources:** [python/valuecell/core/types.py:260-282](), [python/valuecell/core/coordinate/orchestrator.py:279-294]()

### Event Types

ConversationItems are categorized by event type for filtering and rendering:

**Event Categories:**

| Category | Events | Produced By | Usage |
|----------|--------|-------------|-------|
| **SystemResponseEvent** | `conversation_started`, `thread_started`, `plan_require_user_input`, `done` | AgentOrchestrator | Lifecycle events |
| **StreamResponseEvent** | `message_chunk`, `tool_call_started`, `tool_call_completed`, `reasoning` | Remote agents (streaming) | Agent output |
| **NotifyResponseEvent** | `message` | Remote agents (notify) | Push notifications |
| **TaskStatusEvent** | `task_started`, `task_completed`, `task_failed` | TaskExecutor | Task lifecycle |
| **CommonResponseEvent** | `component_generator` | Agents | UI component generation |

**Sources:** [python/valuecell/core/types.py:38-79]()


---

## Integration: Orchestrator to Executor to Services

The components work together through `AgentOrchestrator` to enable reliable, resumable multi-agent workflows:

### Component Wiring in AgentOrchestrator

The orchestrator initializes and coordinates all execution and state management components:

**AgentOrchestrator Initialization (Simplified):**

```python
class AgentOrchestrator:
    def __init__(self, ...):
        # Service initialization via AgentServiceBundle
        services = AgentServiceBundle.compose(
            conversation_service=conversation_service,
            event_service=event_service,
            plan_service=plan_service,
            super_agent_service=super_agent_service,
            task_executor=task_executor,
        )
        
        self.conversation_service = services.conversation_service
        self.event_service = services.event_service
        self.plan_service = services.plan_service
        self.task_executor = services.task_executor
        
        # HITL state management
        self._execution_contexts: Dict[str, ExecutionContext] = {}
```

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:67-94]()

### Execution Flow: process_user_input

The orchestrator's main entry point delegates to TaskExecutor after planning:

**High-Level Flow:**

```python
async def process_user_input(self, user_input: UserInput):
    # 1. Ensure conversation exists
    conversation, created = await self.conversation_service.ensure_conversation(...)
    
    # 2. Check conversation status for HITL continuation
    if conversation.status == ConversationStatus.REQUIRE_USER_INPUT:
        async for response in self._handle_conversation_continuation(user_input):
            yield response
    else:
        async for response in self._handle_new_request(user_input):
            yield response

async def _handle_new_request(self, user_input: UserInput):
    # 3. SuperAgent triage (may answer directly or handoff)
    super_outcome = await self.super_agent_service.run(user_input)
    
    # 4. Create execution plan
    planning_task = self.plan_service.start_planning_task(...)
    async for response in self._monitor_planning_task(...):
        yield response
    
    # 5. Execute plan via TaskExecutor
    plan = await planning_task
    async for response in self.task_executor.execute_plan(plan, thread_id):
        yield response
```

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:97-212, 279-399]()

### Conversation Status Management

ConversationService status determines whether to resume or start new execution:

**Status Check Flow:**

```mermaid
flowchart TD
    Input["process_user_input(user_input)"]
    GetConv["conversation_service.ensure_conversation()"]
    CheckStatus{"conversation.status"}
    
    Continue["_handle_conversation_continuation()"]
    RetrieveCtx["Retrieve ExecutionContext"]
    ValidateCtx["Validate user & expiration"]
    Resume["Resume planning_task"]
    
    NewReq["_handle_new_request()"]
    Triage["SuperAgent triage"]
    Plan["Create ExecutionPlan"]
    Execute["TaskExecutor.execute_plan()"]
    
    Input --> GetConv
    GetConv --> CheckStatus
    
    CheckStatus -->|"REQUIRE_USER_INPUT"| Continue
    Continue --> RetrieveCtx
    RetrieveCtx --> ValidateCtx
    ValidateCtx --> Resume
    
    CheckStatus -->|"ACTIVE"| NewReq
    NewReq --> Triage
    Triage --> Plan
    Plan --> Execute
```

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:182-201, 214-278]()

### Cleanup and Resource Management

The orchestrator provides methods to clean up expired contexts and cancel running tasks:

**Cleanup Methods:**

```python
async def _cancel_execution(self, conversation_id: str):
    """Cancel and clean up execution resources for a conversation."""
    if conversation_id in self._execution_contexts:
        context = self._execution_contexts.pop(conversation_id)
        planning_task = context.get_metadata(PLANNING_TASK)
        if planning_task and not planning_task.done():
            planning_task.cancel()
    
    self.plan_service.clear_pending_request(conversation_id)
    await self.conversation_service.activate(conversation_id)

async def _cleanup_expired_contexts(
    self, max_age_seconds: int = DEFAULT_CONTEXT_TIMEOUT_SECONDS
):
    """Sweep and remove execution contexts older than max_age_seconds."""
    expired_conversations = [
        conversation_id
        for conversation_id, context in self._execution_contexts.items()
        if context.is_expired(max_age_seconds)
    ]
    
    for conversation_id in expired_conversations:
        await self._cancel_execution(conversation_id)
        logger.warning(f"Cleaned up expired execution context for conversation {conversation_id}")
```

**Sources:** [python/valuecell/core/coordinate/orchestrator.py:497-532]()

---

## Summary

ValueCell's task and conversation management subsystems provide:

1. **Dual State Tracking**: `TaskManager` for ephemeral execution state, `ConversationManager` for durable conversation history
2. **Pluggable Persistence**: `ConversationStore` and `ItemStore` interfaces support both in-memory and SQLite backends
3. **HITL Resumption**: `ExecutionContext` and `UserInputManager` enable pausing and resuming workflows for user input
4. **Hierarchical Structure**: Conversation → Thread → Task → Item hierarchy organizes multi-turn, multi-agent interactions
5. **Idempotent Persistence**: `ResponseBuffer` ensures safe retry and resume semantics with stable `item_id` generation

These components work together in `AgentOrchestrator` to provide reliable, auditable, and resumable multi-agent workflows.

---

