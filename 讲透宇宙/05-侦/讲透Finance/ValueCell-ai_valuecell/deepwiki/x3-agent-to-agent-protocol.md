<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Agent-to-Agent Protocol · fetched 2026-11-12 -->

# Agent-to-Agent (A2A) Protocol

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

This page documents the Agent-to-Agent (A2A) Protocol used for inter-agent communication in ValueCell. The protocol provides a standardized way for agents to discover each other, advertise capabilities, and exchange messages in a location-transparent manner. This enables agents to run as independent services (local or remote) while communicating through a common interface.

For information about implementing agents that use this protocol, see [Agent Framework](#2.2.1). For details on connection management and client-side orchestration, see [Remote Connections](#2.2.3).

---

## Protocol Overview

The A2A protocol is implemented using the `a2a-sdk` library and provides the foundation for multi-agent coordination in ValueCell. It solves several key challenges:

- **Location Transparency**: Agents can run as separate processes, on different machines, or even in different languages, communicating over HTTP
- **Capability Discovery**: Agents advertise their capabilities via standardized Agent Cards
- **Flexible Communication**: Supports both streaming (Server-Sent Events) and push notification (webhook) patterns
- **Typed Messages**: Strongly-typed message schemas ensure consistent data exchange

### Core Components

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| Agent Card | Metadata and capability advertisement | `AgentCard`, `AgentCapabilities` |
| Message | User or agent communication unit | `Message`, `Part`, `Role` |
| Task | Execution unit with lifecycle tracking | `Task`, `TaskState` |
| Event Queue | Streaming response delivery | `EventQueue`, `TaskStatusUpdateEvent` |

**Protocol Stack Diagram**

```mermaid
graph TB
    subgraph "Agent Service (e.g., SEC Agent on :10003)"
        Card["AgentCard<br/>.well-known/agent-card"]
        Server["A2AStarletteApplication<br/>HTTP Server"]
        Executor["GenericAgentExecutor<br/>Task Handler"]
    end
    
    subgraph "Orchestrator Process"
        Client["AgentClient<br/>HTTP Client"]
        Resolver["A2ACardResolver<br/>Card Fetcher"]
        RemoteConn["RemoteConnections<br/>Manager"]
    end
    
    subgraph "A2A Protocol Layer"
        HTTP["HTTP/HTTPS Transport"]
        SSE["Server-Sent Events"]
        Webhook["Push Notifications"]
    end
    
    RemoteConn --> Client
    Client --> Resolver
    Resolver -->|"GET /.well-known/agent-card"| Card
    Client -->|"POST /agent/messages"| Server
    Server --> Executor
    Executor -->|"Streaming"| SSE
    Executor -->|"Push Mode"| Webhook
    SSE --> Client
    Webhook -->|"POST /notify"| RemoteConn
    
    Server -.->|"Uses"| HTTP
    SSE -.->|"Over"| HTTP
    Webhook -.->|"Over"| HTTP
```

Sources: [python/valuecell/core/agent/client.py:1-139](), [python/valuecell/core/agent/decorator.py:1-266](), [python/valuecell/core/agent/connect.py:1-316]()

---

## Agent Cards

Agent Cards are JSON documents that describe an agent's identity, capabilities, and endpoint information. They serve as the primary mechanism for capability discovery and agent selection during planning.

### Card Structure

An Agent Card contains:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Unique identifier for the agent (e.g., "SecAgent") |
| `url` | string | Base URL where the agent is served |
| `description` | string | Human-readable description of agent purpose |
| `capabilities` | object | Supported communication modes |
| `skills` | array | List of skills/capabilities the agent provides |
| `version` | string | Agent version identifier |
| `default_input_modes` | array | Supported input formats |
| `default_output_modes` | array | Supported output formats |

### Capabilities Object

The `capabilities` field specifies communication modes:

```json
{
  "streaming": true,
  "push_notifications": false
}
```

- **`streaming`**: Agent supports real-time streaming responses via SSE
- **`push_notifications`**: Agent supports webhook-based push notifications

### Example Agent Card

```json
{
  "name": "SecAgent",
  "url": "http://localhost:10003",
  "description": "Agent for querying SEC financial data",
  "capabilities": {
    "streaming": true,
    "push_notifications": false
  },
  "skills": [
    "Query SEC filings",
    "Analyze 13F reports",
    "Monitor institutional holdings"
  ],
  "version": "1.0.0",
  "default_input_modes": ["text"],
  "default_output_modes": ["text"]
}
```

Sources: [python/valuecell/core/agent/card.py:1-91](), [python/configs/agent_cards/]()

---

## Agent Discovery Flow

Agents are discovered through a two-phase process: local configuration loading and remote card resolution.

**Agent Discovery Sequence**

```mermaid
sequenceDiagram
    autonumber
    participant Orch as "AgentOrchestrator"
    participant RC as "RemoteConnections"
    participant FS as "File System<br/>configs/agent_cards/*.json"
    participant Resolver as "A2ACardResolver"
    participant Agent as "Agent Service<br/>:10003"
    
    Note over RC: Phase 1: Load Local Configs
    Orch->>RC: "list_available_agents()"
    RC->>RC: "_ensure_remote_contexts_loaded()"
    RC->>FS: "glob(*.json)"
    FS-->>RC: "Agent card JSON files"
    RC->>RC: "parse_local_agent_card_dict()"
    RC-->>Orch: "['SecAgent', 'TradingAgents', ...]"
    
    Note over RC: Phase 2: Connect & Resolve
    Orch->>RC: "start_agent('SecAgent')"
    RC->>RC: "create AgentContext"
    RC->>Resolver: "new A2ACardResolver(url)"
    Resolver->>Agent: "GET /.well-known/agent-card"
    Agent-->>Resolver: "AgentCard JSON"
    Resolver-->>RC: "AgentCard object"
    RC->>RC: "store in AgentContext"
    RC-->>Orch: "AgentCard"
```

### Discovery Implementation Details

1. **Local Configuration Loading** [python/valuecell/core/agent/connect.py:63-105]()
   - `RemoteConnections._load_remote_contexts()` scans `configs/agent_cards/` directory
   - Parses JSON files into `AgentContext` objects
   - Stores agent name, URL, and local card metadata

2. **Remote Card Resolution** [python/valuecell/core/agent/client.py:39-70]()
   - `AgentClient._setup_client()` creates `A2ACardResolver`
   - Resolver fetches card from `{agent_url}/.well-known/agent-card` endpoint
   - Card is validated against `AgentCard` Pydantic model
   - Stored in `AgentClient.agent_card` for runtime use

3. **Card Parsing** [python/valuecell/core/agent/card.py:12-46]()
   - `parse_local_agent_card_dict()` fills missing required fields
   - Removes custom fields not in `AgentCard` model (e.g., `enabled`, `metadata`)
   - Validates structure and returns `AgentCard` instance

Sources: [python/valuecell/core/agent/connect.py:63-105](), [python/valuecell/core/agent/client.py:33-70](), [python/valuecell/core/agent/card.py:12-46]()

---

## Message Flow and Schemas

The A2A protocol defines structured message types for request/response communication.

### Message Structure

Messages are the primary communication unit in A2A:

```python
Message(
    role=Role.user,              # user | agent
    parts=[Part(root=TextPart(text="query"))],
    message_id="msg_...",
    context_id="ctx_...",        # Conversation identifier
    metadata={"key": "value"}    # Optional metadata
)
```

Key fields:
- **`role`**: `Role.user` for user messages, `Role.agent` for agent responses
- **`parts`**: Array of content parts (TextPart, ToolCallPart, etc.)
- **`context_id`**: Links messages to a conversation/thread
- **`metadata`**: Arbitrary key-value pairs for routing and context

### Task Structure

Tasks represent execution units with lifecycle tracking:

```python
Task(
    id="task_...",
    context_id="ctx_...",
    state=TaskState.working,      # working | completed | failed
    message=Message(...),
    metadata={"response_event": "message_chunk"}
)
```

Task states:
- **`working`**: Task is actively executing
- **`completed`**: Task finished successfully
- **`failed`**: Task encountered an error

**Message Exchange Pattern**

```mermaid
sequenceDiagram
    autonumber
    participant Client as "AgentClient"
    participant Server as "A2AStarletteApplication"
    participant Handler as "DefaultRequestHandler"
    participant Executor as "GenericAgentExecutor"
    participant Agent as "BaseAgent Implementation"
    
    Client->>Server: "POST /agent/messages<br/>Message(role=user)"
    Server->>Handler: "handle_request()"
    Handler->>Executor: "execute(context, event_queue)"
    Executor->>Executor: "Create Task if needed"
    Executor->>Agent: "stream(query, ctx_id, task_id)"
    
    loop "Streaming responses"
        Agent-->>Executor: "yield StreamResponse"
        Executor->>Executor: "Convert to Task update"
        Executor->>Handler: "event_queue.enqueue_event(Task)"
        Handler-->>Client: "SSE: TaskStatusUpdateEvent"
    end
    
    Executor->>Handler: "TaskUpdater.complete()"
    Handler-->>Client: "SSE: Task(state=completed)"
```

Sources: [python/valuecell/core/agent/client.py:72-120](), [python/valuecell/core/agent/decorator.py:127-215]()

---

## Communication Patterns

The A2A protocol supports two primary communication patterns, selected based on agent capabilities.

### Streaming Mode (Server-Sent Events)

Default mode for most agents. Responses stream incrementally over HTTP using SSE.

**Characteristics:**
- Real-time updates as agent processes the request
- Single HTTP connection maintained during execution
- Client parses SSE stream into `Task` objects
- Suitable for interactive, user-facing workflows

**Implementation** [python/valuecell/core/agent/client.py:72-120]():

```python
async def send_message(
    self,
    query: str,
    conversation_id: str = None,
    metadata: dict = None,
    streaming: bool = False
) -> AsyncIterator[RemoteAgentResponse]:
    # Create message with context_id
    message = Message(
        role=Role.user,
        parts=[Part(root=TextPart(text=query))],
        context_id=conversation_id or generate_uuid("ctx")
    )
    
    # Send via a2a-sdk client (streaming)
    source_gen = self._client.send_message(message)
    async for item in source_gen:
        yield item  # (Task, event) tuples
```

### Push Notification Mode (Webhooks)

Alternative mode for long-running or background tasks.

**Characteristics:**
- Agent posts updates to a callback URL
- Client provides webhook endpoint via `PushNotificationConfig`
- Decouples request from response timing
- Suitable for batch processing, monitoring, scheduled tasks

**Implementation** [python/valuecell/core/agent/client.py:48-59]():

```python
# Client configures push notification endpoint
push_notification_configs = [
    PushNotificationConfig(
        id=generate_uuid("pushcfg"),
        token="token",
        url=self.push_notification_url  # e.g., http://localhost:5000/notify
    )
]
config.push_notification_configs = push_notification_configs
config.streaming = False
config.polling = True
```

**NotificationListener** [python/valuecell/core/agent/listener.py:15-86]() receives webhooks:

```python
class NotificationListener:
    def __init__(self, host: str, port: int, notification_callback):
        self.app = Starlette()
        self.app.add_route("/notify", self.handle_notification, methods=["POST"])
    
    async def handle_notification(self, request: Request):
        task_dict = await request.json()
        task = Task.model_validate(task_dict)
        await self.notification_callback(task)
        return JSONResponse({"status": "ok"})
```

**Communication Mode Comparison**

```mermaid
graph TB
    subgraph "Streaming Mode"
        SC["AgentClient"]
        SS["Agent Server<br/>A2AStarletteApplication"]
        SC -->|"POST /agent/messages<br/>streaming=true"| SS
        SS -->|"SSE Stream<br/>TaskStatusUpdateEvents"| SC
    end
    
    subgraph "Push Notification Mode"
        PC["AgentClient<br/>with PushNotificationConfig"]
        PS["Agent Server"]
        PL["NotificationListener<br/>:5000/notify"]
        
        PC -->|"POST /agent/messages<br/>with callback_url"| PS
        PC -.->|"Start Listener"| PL
        PS -->|"POST callback_url<br/>Task updates"| PL
        PL -->|"notification_callback(task)"| PC
    end
```

Sources: [python/valuecell/core/agent/client.py:48-120](), [python/valuecell/core/agent/listener.py:15-86]()

---

## Capability Negotiation

Agents negotiate capabilities during connection establishment to determine optimal communication patterns.

### Capability Resolution Flow

1. **Agent Advertises Capabilities** [python/valuecell/core/agent/decorator.py:61-92]()
   - Agent card served at `/.well-known/agent-card` endpoint
   - Specifies `streaming` and `push_notifications` support

2. **Client Detects Capabilities** [python/valuecell/core/agent/connect.py:152-172]()
   - `RemoteConnections._ensure_listener()` checks `agent_card.capabilities.push_notifications`
   - Only starts `NotificationListener` if agent supports push mode

3. **Runtime Mode Selection** [python/valuecell/core/agent/client.py:48-59]()
   - `AgentClient` configures `ClientConfig` based on push notification availability
   - If push URL provided: `streaming=False, polling=True`
   - Otherwise: default streaming mode

### Capability Flags

| Capability | Default | Impact |
|------------|---------|--------|
| `streaming` | `true` | Enables SSE-based real-time responses |
| `push_notifications` | `false` | Enables webhook-based updates |

**Capability-Based Connection Setup**

```mermaid
flowchart TD
    Start["start_agent(name, with_listener=True)"]
    LoadCard["Load AgentContext from local config"]
    CreateClient["Create AgentClient"]
    ResolveCard["A2ACardResolver.get_agent_card()"]
    CheckPush{"agent_card.capabilities<br/>.push_notifications?"}
    StartListener["Start NotificationListener<br/>on free port"]
    NoListener["Skip listener setup"]
    Connected["Agent Connected"]
    
    Start --> LoadCard
    LoadCard --> CreateClient
    CreateClient --> ResolveCard
    ResolveCard --> CheckPush
    CheckPush -->|"true"| StartListener
    CheckPush -->|"false"| NoListener
    StartListener --> Connected
    NoListener --> Connected
```

Sources: [python/valuecell/core/agent/connect.py:116-172](), [python/valuecell/core/agent/client.py:33-70]()

---

## Task Lifecycle and Status Events

Tasks progress through well-defined states, with status updates streamed to clients.

### Task States

```mermaid
stateDiagram-v2
    [*] --> working: "Task created"
    working --> working: "Progress updates<br/>(message_chunk, tool_call)"
    working --> completed: "Success"
    working --> failed: "Error/Exception"
    completed --> [*]
    failed --> [*]
```

### Status Update Events

During execution, `GenericAgentExecutor` [python/valuecell/core/agent/decorator.py:127-215]() emits `TaskStatusUpdateEvent` instances:

**Event Types and Metadata:**

| Event Type | Metadata Keys | Purpose |
|------------|--------------|---------|
| `message_chunk` | `response_event` | Incremental text/content |
| `tool_call` | `tool_call_id`, `tool_name`, `tool_result` | Tool invocation results |
| `reasoning` | `response_event` | Internal reasoning steps |
| `component_generator` | `component_type`, `response_event` | Structured UI components |

**Task Update Implementation** [python/valuecell/core/agent/decorator.py:154-205]():

```python
async for response in query_handler(query, context_id, task_id):
    response_event = response.event
    metadata = {"response_event": response_event.value}
    
    if EventPredicates.is_tool_call(response_event):
        metadata["tool_call_id"] = response.metadata.get("tool_call_id")
        metadata["tool_name"] = response.metadata.get("tool_name")
        metadata["tool_result"] = response.metadata.get("content")
        await updater.update_status(
            TaskState.working,
            message=new_agent_text_message(response.content or ""),
            metadata=metadata
        )
```

Sources: [python/valuecell/core/agent/decorator.py:127-215]()

---

## A2A Server Implementation

Agents expose A2A endpoints using `A2AStarletteApplication` from `a2a-sdk`.

### Server Stack

**Agent Server Architecture**

```mermaid
graph TB
    subgraph "HTTP Layer"
        Uvicorn["uvicorn.Server<br/>host:port"]
    end
    
    subgraph "A2A Application Layer"
        StarletteApp["A2AStarletteApplication"]
        CardEndpoint["GET /.well-known/agent-card<br/>Serves AgentCard"]
        MessagesEndpoint["POST /agent/messages<br/>Handles requests"]
        RequestHandler["DefaultRequestHandler"]
    end
    
    subgraph "Execution Layer"
        Executor["GenericAgentExecutor"]
        BaseAgentImpl["BaseAgent Implementation<br/>(SecAgent, TradingAgents)"]
        EventQueue["EventQueue<br/>Task updates"]
    end
    
    subgraph "Storage"
        TaskStore["InMemoryTaskStore"]
        PushConfigStore["InMemoryPushNotificationConfigStore"]
    end
    
    Uvicorn --> StarletteApp
    StarletteApp --> CardEndpoint
    StarletteApp --> MessagesEndpoint
    MessagesEndpoint --> RequestHandler
    RequestHandler --> Executor
    RequestHandler --> TaskStore
    RequestHandler --> PushConfigStore
    Executor --> BaseAgentImpl
    Executor --> EventQueue
    EventQueue --> RequestHandler
```

### Server Setup

Agent serving is configured via `create_wrapped_agent` decorator [python/valuecell/core/agent/decorator.py:243-265]():

```python
def create_wrapped_agent(agent_class: Type[BaseAgent]):
    # Load agent card from configs/agent_cards/*.json
    agent_card = find_local_agent_card_by_agent_name(agent_class.__name__)
    
    # Wrap with server capabilities
    return _serve(agent_card)(agent_class)()

# Decorated agent has serve() method
async def serve(self):
    self._executor = GenericAgentExecutor(self)
    
    # Setup A2A components
    request_handler = DefaultRequestHandler(
        agent_executor=self._executor,
        task_store=InMemoryTaskStore(),
        push_config_store=InMemoryPushNotificationConfigStore(),
        push_sender=BasePushNotificationSender(...)
    )
    
    server_app = A2AStarletteApplication(
        agent_card=self.agent_card,
        http_handler=request_handler
    )
    
    # Start uvicorn
    server = uvicorn.Server(config)
    await server.serve()
```

Sources: [python/valuecell/core/agent/decorator.py:34-108](), [python/valuecell/core/agent/decorator.py:243-265]()

---

## Integration with External Agent Frameworks

The A2A protocol provides a standardized interface that enables ValueCell to integrate with agents built using popular multi-agent frameworks like Langchain and Agno. This interoperability allows the platform to leverage existing agent ecosystems while maintaining a consistent orchestration layer.

### Framework Integration Pattern

External framework agents can be integrated by:

1. **Wrapping Framework Agents**: Wrap framework-specific agents (e.g., Langchain's `AgentExecutor` or Agno agents) with A2A protocol handlers
2. **Serving via A2A Endpoints**: Expose the wrapped agent via A2A-compatible HTTP endpoints (agent card, message handling)
3. **Registering Agent Card**: Create an agent card JSON file in `configs/agent_cards/` with appropriate metadata

**Framework Integration Architecture**

```mermaid
graph TB
    subgraph "ValueCell Core"
        TE["TaskExecutor"]
        AC["AgentClient"]
    end
    
    subgraph "Langchain Agent Service"
        LCWrapper["A2AStarletteApplication<br/>HTTP Server"]
        LCExecutor["AgentExecutor<br/>Langchain"]
        LCAgent["Langchain Agent<br/>Implementation"]
        LCTools["Langchain Tools<br/>Search, SQL, APIs"]
    end
    
    subgraph "Agno Agent Service"
        AgnoWrapper["A2AStarletteApplication<br/>HTTP Server"]
        AgnoAgent["Agno Agent<br/>Implementation"]
        AgnoTools["Agno Toolset"]
    end
    
    subgraph "Native ValueCell Agent"
        NativeWrapper["create_wrapped_agent()"]
        BaseAgentImpl["BaseAgent<br/>Implementation"]
    end
    
    TE --> AC
    AC -->|"HTTP/SSE<br/>A2A Protocol"| LCWrapper
    AC -->|"HTTP/SSE<br/>A2A Protocol"| AgnoWrapper
    AC -->|"HTTP/SSE<br/>A2A Protocol"| NativeWrapper
    
    LCWrapper --> LCExecutor
    LCExecutor --> LCAgent
    LCAgent --> LCTools
    
    AgnoWrapper --> AgnoAgent
    AgnoAgent --> AgnoTools
    
    NativeWrapper --> BaseAgentImpl
```

### Integration Benefits

| Benefit | Description |
|---------|-------------|
| **Framework Agnostic** | `TaskExecutor` communicates via A2A protocol regardless of agent implementation |
| **Ecosystem Access** | Leverage pre-built agents and tools from Langchain/Agno communities |
| **Flexible Deployment** | Framework agents run as independent services (containers, separate processes) |
| **Consistent Interface** | All agents expose the same `AgentCard`, `Message`, and `Task` structures |
| **Mixed Workflows** | Combine agents from different frameworks in a single execution plan |

### Implementation Considerations

When integrating external framework agents, developers must handle:

**Message Translation** [python/valuecell/core/agent/decorator.py:140-225]()
- Convert framework-specific message formats to A2A `Message` types
- Map framework outputs to `StreamResponse` or `NotifyResponse` events
- Preserve metadata for routing (e.g., `tool_call_id`, `component_type`)

**Capability Mapping**
- Accurately reflect framework agent capabilities in the `AgentCard`
- Set `streaming: true` if framework supports incremental responses
- Enable `push_notifications: true` for long-running framework agents

**Error Handling**
- Catch framework-specific exceptions
- Convert to A2A `TaskState.failed` with descriptive error messages
- Ensure graceful degradation when framework features aren't supported

**Tool Integration**
- Map framework tools (e.g., Langchain's `Tool` class) to A2A tool call events
- Emit `TOOL_CALL` events with `tool_name`, `tool_call_id`, and `tool_result` metadata
- Support streaming tool execution if framework allows

### Example Integration Flow

```python
# Hypothetical Langchain agent integration
class LangchainA2AExecutor(AgentExecutor):
    async def execute(self, context: RequestContext, event_queue: EventQueue):
        # Get user input from A2A message
        query = context.get_user_input()
        
        # Execute Langchain agent
        langchain_result = await self.langchain_agent.arun(query)
        
        # Convert to A2A Task update
        task = context.current_task
        await updater.update_status(
            TaskState.completed,
            message=new_agent_text_message(langchain_result)
        )
```

Sources: README.md (lines 83, 250), [python/valuecell/core/agent/connect.py:1-554](), [python/valuecell/core/agent/decorator.py:125-248]()

---

## Error Handling

The A2A protocol defines standard error patterns for robust communication.

### Error Types

| Error | Source | Handling |
|-------|--------|----------|
| `UnsupportedOperationError` | Unsupported operations (e.g., cancel) | `ServerError` response |
| Card resolution failure | Network/DNS/invalid URL | `RuntimeError` with guidance message |
| Task execution failure | Agent implementation exception | `TaskState.failed` with error message |
| Listener startup failure | Port binding, network issues | Logged error, raises `RuntimeError` |

### Error Flow

**Task Failure Handling** [python/valuecell/core/agent/decorator.py:207-215]():

```python
try:
    async for response in query_handler(query, context_id, task_id):
        # Process response
        ...
except Exception as e:
    message = f"Error during {agent_name} agent execution: {e}"
    logger.error(message)
    await updater.update_status(
        TaskState.failed,
        message=new_agent_text_message(message, context_id, task_id)
    )
```

**Card Resolution Failure** [python/valuecell/core/agent/client.py:63-69]():

```python
try:
    self.agent_card = await card_resolver.get_agent_card()
except Exception as e:
    raise RuntimeError(
        "Failed to resolve agent card. Maybe the agent URL is incorrect "
        "or the agent is unreachable. Agents could be launched via "
        "`scripts/launch_agent.py`."
    ) from e
```

Sources: [python/valuecell/core/agent/decorator.py:207-215](), [python/valuecell/core/agent/client.py:63-69](), [python/valuecell/core/agent/connect.py:170-172]()

---

## Summary

The A2A protocol provides a robust, flexible foundation for inter-agent communication in ValueCell:

- **Agent Cards** advertise capabilities and enable discovery via `.well-known/agent-card` endpoints
- **Typed Messages and Tasks** ensure consistent data exchange with lifecycle tracking
- **Dual Communication Modes** support both real-time streaming and asynchronous push notifications
- **Capability Negotiation** allows optimal mode selection based on agent and client capabilities
- **Standard Error Handling** ensures graceful degradation and helpful error messages

This protocol layer enables location transparency, allowing agents to be deployed as independent services while maintaining clean integration with the orchestration layer.

---

