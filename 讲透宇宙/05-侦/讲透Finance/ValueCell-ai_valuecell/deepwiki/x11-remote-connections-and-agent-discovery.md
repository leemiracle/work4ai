<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Remote Connections and Agent Discovery · fetched 2026-11-12 -->

# Agent Discovery and Remote Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/valuecell/core/agent/connect.py](python/valuecell/core/agent/connect.py)
- [python/valuecell/core/agent/tests/test_connect.py](python/valuecell/core/agent/tests/test_connect.py)
- [python/valuecell/server/api/app.py](python/valuecell/server/api/app.py)
- [python/valuecell/server/services/agent_stream_service.py](python/valuecell/server/services/agent_stream_service.py)

</details>



## Purpose and Scope

This document explains how ValueCell discovers available agents from configuration files, manages their connections and lifecycle through the `RemoteConnections` class, and maintains per-agent runtime state via the `AgentContext` dataclass. This covers agent discovery, connection management, and the distinction between local in-process agents and remote HTTP-based agents.

For information about the A2A protocol used for agent communication, see [Agent-to-Agent Protocol](#2.2.2). For guidance on implementing new agents, see [Creating and Wrapping Agents](#2.2.3).

---

## Agent Discovery System

### Configuration-Based Discovery

ValueCell discovers agents by reading JSON configuration files from `configs/agent_cards/`. Each file defines an agent's capabilities, URL, and metadata. The system loads these files on-demand when the first agent operation is performed.

**Agent Card Structure**:

```json
{
  "name": "StrategyAgent",
  "url": "http://localhost:8001",
  "description": "Trading strategy execution agent",
  "enabled": true,
  "capabilities": {
    "streaming": true,
    "push_notifications": true
  },
  "skills": [...],
  "metadata": {
    "local_agent_class": "valuecell.agents.strategy.agent:StrategyAgent",
    "planner_passthrough": false,
    "hidden": false
  }
}
```

**Key Fields**:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | string | Unique agent identifier |
| `url` | string | HTTP endpoint where agent is accessible |
| `enabled` | boolean | Whether to load this agent (defaults to `true`) |
| `capabilities` | object | Declares agent capabilities (streaming, push notifications) |
| `metadata` | object | Additional configuration (see below) |

**Metadata Keys**:

| Key | Type | Purpose |
|-----|------|---------|
| `local_agent_class` | string | Module:Class specification for local agent instantiation |
| `planner_passthrough` | boolean | If `true`, bypasses ExecutionPlanner for direct routing |
| `hidden` | boolean | If `true`, excluded from UI agent lists |

**Sources**: [python/valuecell/core/agent/connect.py:167-220]()

---

### AgentContext Dataclass

The `AgentContext` dataclass maintains comprehensive runtime state for each agent, supporting both local and remote execution modes.

```mermaid
classDiagram
    class AgentContext {
        +string name
        +string url
        +AgentCard local_agent_card
        +asyncio.Task listener_task
        +string listener_url
        +AgentClient client
        +dict metadata
        +string desired_listener_host
        +int desired_listener_port
        +callable notification_callback
        +string agent_class_spec
        +BaseAgent agent_instance
        +Type agent_instance_class
        +asyncio.Task agent_task
        +bool planner_passthrough
        +bool hidden
    }
    
    class RemoteConnections {
        -dict~string,AgentContext~ _contexts
        -bool _remote_contexts_loaded
        -dict~string,asyncio.Lock~ _agent_locks
        +start_agent()
        +stop_agent()
        +get_client()
        +list_available_agents()
    }
    
    RemoteConnections "1" --> "*" AgentContext : manages
```

**State Categories**:

| Category | Fields | Purpose |
|----------|--------|---------|
| **Identity** | `name`, `url`, `metadata` | Basic agent identification |
| **Agent Card** | `local_agent_card` | Parsed AgentCard from config file |
| **Client Connection** | `client` | AgentClient instance for remote communication |
| **Listener** | `listener_task`, `listener_url`, `notification_callback` | Push notification support |
| **Local Runtime** | `agent_class_spec`, `agent_instance`, `agent_instance_class`, `agent_task` | In-process agent execution |

**Derived Properties**:

- `planner_passthrough`: Returns `metadata["planner_passthrough"]` if present, else `False`
- `hidden`: Returns `metadata["hidden"]` if present, else `False`

**Sources**: [python/valuecell/core/agent/connect.py:21-69]()

---

## RemoteConnections Manager

The `RemoteConnections` class is the central manager for all agent connections, handling discovery, lifecycle, and resource management.

### Architecture Overview

```mermaid
graph TB
    ConfigFiles["Agent Card JSON Files<br/>(configs/agent_cards/*.json)"]
    
    RemoteConnections["RemoteConnections<br/>Manager"]
    
    Contexts["Dict[str, AgentContext]<br/>_contexts"]
    
    Locks["Dict[str, asyncio.Lock]<br/>_agent_locks"]
    
    AgentContext1["AgentContext<br/>(StrategyAgent)"]
    AgentContext2["AgentContext<br/>(DeepResearch)"]
    
    Client1["AgentClient"]
    Client2["AgentClient"]
    
    LocalAgent["Local BaseAgent<br/>Instance + Task"]
    
    ConfigFiles -->|"_load_remote_contexts()"| RemoteConnections
    
    RemoteConnections --> Contexts
    RemoteConnections --> Locks
    
    Contexts --> AgentContext1
    Contexts --> AgentContext2
    
    AgentContext1 --> Client1
    AgentContext1 --> LocalAgent
    
    AgentContext2 --> Client2
    
    Locks -->|"Prevents concurrent<br/>start_agent calls"| AgentContext1
```

**Sources**: [python/valuecell/core/agent/connect.py:144-160]()

---

### Loading Agent Contexts

The `_load_remote_contexts` method scans the agent card directory and creates `AgentContext` entries for each enabled agent.

**Loading Process**:

1. **Locate Directory**: Defaults to `python/configs/agent_cards` relative to `connect.py`
2. **Scan JSON Files**: Iterates through `*.json` files in the directory
3. **Parse Cards**: Uses `parse_local_agent_card_dict` to validate and normalize each card
4. **Filter Disabled**: Skips agents where `enabled: false`
5. **Extract Metadata**: Reads `metadata` object for `local_agent_class` and other flags
6. **Create Context**: Instantiates `AgentContext` with card data

**Code Flow**:

```mermaid
sequenceDiagram
    participant Caller
    participant RC as RemoteConnections
    participant FS as File System
    participant Parser as parse_local_agent_card_dict
    
    Caller->>RC: list_available_agents()
    RC->>RC: _ensure_remote_contexts_loaded()
    
    alt Not loaded yet
        RC->>RC: _load_remote_contexts()
        RC->>FS: glob("*.json")
        FS-->>RC: [file1.json, file2.json, ...]
        
        loop For each JSON file
            RC->>FS: read file
            FS-->>RC: agent_card_dict
            
            alt enabled != false
                RC->>Parser: parse_local_agent_card_dict()
                Parser-->>RC: AgentCard
                RC->>RC: Create AgentContext
                RC->>RC: Store in _contexts
            end
        end
        
        RC->>RC: Set _remote_contexts_loaded = true
    end
    
    RC-->>Caller: List of agent names
```

**Custom Directory Loading**:

```python
# Test or development scenario
remote_connections = RemoteConnections()
remote_connections.load_from_dir("/custom/path/to/agent_cards")
```

**Sources**: [python/valuecell/core/agent/connect.py:167-229]()

---

### Agent Lifecycle Management

#### Starting Agents

The `start_agent` method orchestrates the complete initialization sequence, including optional listener setup.

```mermaid
flowchart TD
    Start["start_agent(agent_name,<br/>with_listener,<br/>listener_port)"]
    
    Lock["Acquire agent-specific<br/>asyncio.Lock"]
    
    GetContext["_get_or_create_context()"]
    
    RecordPrefs["Record listener preferences<br/>in AgentContext"]
    
    EnsureRuntime["_ensure_agent_runtime()<br/>(Launch local agent if needed)"]
    
    CheckClient{"Client already<br/>connected?"}
    
    EnsureClient["_ensure_client()<br/>(Connect AgentClient)"]
    
    CheckListener{"with_listener<br/>requested?"}
    
    EnsureListener["_ensure_listener()<br/>(Start NotificationListener)"]
    
    Return["Return AgentCard"]
    
    Start --> Lock
    Lock --> GetContext
    GetContext --> RecordPrefs
    RecordPrefs --> EnsureRuntime
    EnsureRuntime --> CheckClient
    
    CheckClient -->|Yes| CheckListener
    CheckClient -->|No| EnsureClient
    
    EnsureClient --> CheckListener
    
    CheckListener -->|Yes| EnsureListener
    CheckListener -->|No| Return
    
    EnsureListener --> Return
```

**Parameters**:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `agent_name` | str | - | Name of agent to start |
| `with_listener` | bool | `False` | Enable push notification listener |
| `listener_port` | int | `None` | Specific port (auto-allocated if `None`) |
| `listener_host` | str | `"localhost"` | Host for listener binding |
| `notification_callback` | callable | `None` | Callback for notification events |

**Concurrency Protection**: Each agent has a dedicated `asyncio.Lock` to prevent race conditions from concurrent `start_agent` calls for the same agent.

**Sources**: [python/valuecell/core/agent/connect.py:231-267](), [python/valuecell/core/agent/tests/test_connect.py:256-284]()

---

#### Stopping Agents

The `stop_agent` method performs graceful shutdown of all agent resources.

**Cleanup Sequence**:

1. **Agent Task**: If local agent is running, call `shutdown()` if available, then wait with 5s timeout
2. **Timeout Handling**: Cancel task if shutdown exceeds timeout
3. **Client Closure**: Call `client.close()` to release HTTP connections
4. **Listener Cancellation**: Cancel listener task if active
5. **Context Preservation**: Keep `AgentContext` in `_contexts` for quick restart

```python
# Stop specific agent
await remote_connections.stop_agent("StrategyAgent")

# Stop all agents
await remote_connections.stop_all()
```

**Note**: Contexts are **not** deleted after stopping, allowing `list_available_agents()` to remain stable and enabling quick reconnection.

**Sources**: [python/valuecell/core/agent/connect.py:427-481]()

---

### Query and Retrieval Methods

The `RemoteConnections` class provides several methods for querying agent state and retrieving connections.

**Available Methods**:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `list_available_agents()` | `List[str]` | All agents from config files (running or not) |
| `list_running_agents()` | `List[str]` | Agents with active client connections |
| `get_client(agent_name)` | `AgentClient` | Get or create client for agent |
| `get_agent_card(agent_name)` | `AgentCard` | Get agent card (from client or config) |
| `get_all_agent_cards()` | `Dict[str, AgentCard]` | All available agent cards |
| `get_planable_agent_cards()` | `Dict[str, AgentCard]` | Cards for planning (excludes `hidden` and `planner_passthrough`) |
| `is_planner_passthrough(agent_name)` | `bool` | Check if agent bypasses planner |

**Running vs Available**:

- **Available**: Agent has a JSON config file and `enabled: true`
- **Running**: Agent has an active `AgentClient` with resolved `agent_card`

**Filtering Logic**:

```python
# get_planable_agent_cards implementation
planable_cards = {}
for name, ctx in self._contexts.items():
    if ctx.planner_passthrough or ctx.hidden:
        continue  # Exclude from planning
    card = ctx.client.agent_card if ctx.client else ctx.local_agent_card
    if card:
        planable_cards[name] = card
```

**Sources**: [python/valuecell/core/agent/connect.py:470-554]()

---

## Local Agent Runtime

ValueCell supports running agents in-process as Python classes, not just as remote HTTP services. This enables faster development and eliminates network overhead for built-in agents.

### Agent Class Resolution

The `_resolve_local_agent_class` function converts a module:class specification string into a Python class object.

**Specification Format**: `"module.path:ClassName"`

Example: `"valuecell.agents.strategy.agent:StrategyAgent"`

**Resolution Process**:

```mermaid
flowchart LR
    Spec["agent_class_spec<br/>'module:Class'"]
    
    Cache["_LOCAL_AGENT_CLASS_CACHE"]
    
    CheckCache{"In cache?"}
    
    Split["Split on ':'<br/>→ module, class_name"]
    
    Import["import_module(module)"]
    
    GetAttr["getattr(module, class_name)"]
    
    StoreCache["Cache result"]
    
    Return["Return class"]
    
    Error["Log error<br/>Return None"]
    
    Spec --> CheckCache
    CheckCache -->|Yes| Return
    CheckCache -->|No| Split
    Split --> Import
    Import -->|Success| GetAttr
    Import -->|Failure| Error
    GetAttr -->|Success| StoreCache
    GetAttr -->|Failure| Error
    StoreCache --> Return
```

**Caching**: Results are cached in `_LOCAL_AGENT_CLASS_CACHE` to avoid repeated imports. Cache is shared across all `RemoteConnections` instances.

**Thread Safety**: Since imports can block the event loop, `_resolve_local_agent_class` is called via `asyncio.to_thread()` from async contexts.

**Sources**: [python/valuecell/core/agent/connect.py:71-102]()

---

### Building Local Agent Instances

The `_build_local_agent` coroutine creates a wrapped agent instance from an `AgentContext`.

**Build Process**:

1. **Class Resolution**: If `agent_instance_class` is `None`, resolve from `agent_class_spec` (off event loop)
2. **Validation**: Return `None` if no class can be resolved
3. **Wrapping**: Call `create_wrapped_agent(agent_cls)` to add HTTP server capabilities
4. **Return**: Wrapped agent instance ready for serving

```python
# Simplified conceptual flow
async def _build_local_agent(ctx: AgentContext):
    agent_cls = ctx.agent_instance_class
    if agent_cls is None and ctx.agent_class_spec:
        # Resolve in worker thread to avoid blocking
        agent_cls = await asyncio.to_thread(
            _resolve_local_agent_class, ctx.agent_class_spec
        )
        ctx.agent_instance_class = agent_cls
    
    if agent_cls is None:
        return None
    
    # Wrap with HTTP server (on event loop)
    return create_wrapped_agent(agent_cls)
```

**Note**: The `create_wrapped_agent` decorator call is **not** async because it may set up event loop primitives that must be created in the correct thread/loop context. See [Creating and Wrapping Agents](#2.2.3) for details on the wrapping mechanism.

**Sources**: [python/valuecell/core/agent/connect.py:104-142]()

---

### Agent Task Management

The `_ensure_agent_runtime` method manages the lifecycle of local agent processes.

**Task States**:

```mermaid
stateDiagram-v2
    [*] --> NoTask: agent_task = None
    
    NoTask --> Building: _build_local_agent()
    
    Building --> NoTask: Build fails<br/>(no class spec)
    Building --> HasInstance: Build succeeds
    
    HasInstance --> Running: Create task<br/>asyncio.create_task(agent.serve())
    
    Running --> Running: Task healthy
    Running --> Failed: Task raises exception
    Running --> Completed: Task completes normally
    
    Failed --> NoTask: Clean up<br/>raise error
    Completed --> NoTask: Clean up
    
    NoTask --> [*]
```

**Startup Sequence**:

1. **Check Existing Task**: If task exists and not done, return immediately
2. **Handle Finished Tasks**: If task is done, retrieve result to propagate exceptions
3. **Build Instance**: Call `_build_local_agent()` if `agent_instance` is `None`
4. **Create Task**: Spawn `asyncio.create_task(agent_instance.serve())`
5. **Initial Check**: Yield to event loop (`await asyncio.sleep(0)`) and check if task failed immediately

**Error Handling**: If the task fails during startup or is found in a failed state, the exception is propagated as a `RuntimeError` with the agent name in the message, and the task/instance are cleared from the context.

**Sources**: [python/valuecell/core/agent/connect.py:320-357]()

---

## Client and Listener Management

### Client Connection Management

The `_ensure_client` method establishes an `AgentClient` connection to the agent's HTTP endpoint.

**Connection Flow**:

```mermaid
sequenceDiagram
    participant RC as RemoteConnections
    participant Ctx as AgentContext
    participant TmpClient as AgentClient (temp)
    participant HTTP as Agent HTTP Server
    
    RC->>Ctx: Check if client exists<br/>with agent_card
    
    alt Client ready
        RC-->>RC: Return (no-op)
    else Client missing or incomplete
        RC->>RC: Determine URL from context
        RC->>TmpClient: Create AgentClient(url, listener_url)
        
        RC->>RC: _initialize_client(tmp_client, ctx)
        RC->>TmpClient: ensure_initialized()
        TmpClient->>HTTP: GET /agent/card
        HTTP-->>TmpClient: AgentCard JSON
        TmpClient->>TmpClient: Parse and store agent_card
        
        alt Initialization succeeds
            RC->>Ctx: ctx.client = tmp_client
            RC->>RC: Log success
        else Initialization fails
            RC->>TmpClient: close()
            RC->>RC: Log error and raise
        end
    end
```

**Retry Logic**: The `_initialize_client` helper implements retry logic with exponential backoff for local agents (where the HTTP server may still be starting). Remote agents get only one attempt.

| Agent Type | Retries | Initial Delay | Max Delay |
|------------|---------|---------------|-----------|
| Local (`agent_task` present) | 3 | 0.2s | 1.0s |
| Remote | 1 | N/A | N/A |

**Sources**: [python/valuecell/core/agent/connect.py:291-319](), [python/valuecell/core/agent/connect.py:358-377]()

---

### Notification Listener Support

The `_ensure_listener` method starts a `NotificationListener` if the agent supports push notifications.

**Listener Decision Tree**:

```mermaid
flowchart TD
    Start["_ensure_listener(ctx)"]
    
    CheckTask{"listener_task<br/>already exists?"}
    
    CheckCap{"Agent card has<br/>push_notifications<br/>capability?"}
    
    StartListener["_start_listener()<br/>(host, port, callback)"]
    
    AllocPort["get_next_available_port(5000)"]
    
    CreateListener["NotificationListener(host, port, callback)"]
    
    StartTask["asyncio.create_task(listener.start_async())"]
    
    RecordState["ctx.listener_task = task<br/>ctx.listener_url = url"]
    
    Return["Return"]
    
    Start --> CheckTask
    CheckTask -->|Yes| Return
    CheckTask -->|No| CheckCap
    CheckCap -->|No| Return
    CheckCap -->|Yes| StartListener
    
    StartListener --> AllocPort
    AllocPort --> CreateListener
    CreateListener --> StartTask
    StartTask --> RecordState
    RecordState --> Return
```

**Port Allocation**: If `listener_port` is `None`, the system calls `get_next_available_port(5000)` to find an available port starting from 5000.

**Listener URL Format**: `http://{host}:{port}/notify`

**Callback Signature**: The `notification_callback` must match `NotificationCallbackType`, which receives push notification data from the agent.

**Sources**: [python/valuecell/core/agent/connect.py:269-290](), [python/valuecell/core/agent/connect.py:379-408]()

---

## Integration with Orchestration

The `RemoteConnections` class is instantiated by the `AgentOrchestrator` and used throughout request processing.

**Orchestrator Integration**:

```mermaid
graph LR
    Orch["AgentOrchestrator"]
    RC["RemoteConnections"]
    TaskExec["TaskExecutor"]
    
    StrategyAgentRouter["StrategyAgentRouter"]
    
    Orch -->|"Owns instance"| RC
    
    Orch -->|"Passes to"| TaskExec
    
    TaskExec -->|"get_client(agent_name)"| RC
    
    StrategyAgentRouter -->|"start_agent()<br/>stop_agent()"| RC
    
    RC -->|"Returns"| AgentClient["AgentClient"]
    
    AgentClient -->|"send_message()"| RemoteAgent["Remote/Local Agent<br/>HTTP Endpoint"]
```

**Usage Patterns**:

1. **Task Execution**: `TaskExecutor` calls `remote_connections.get_client(agent_name)` to obtain an `AgentClient` for sending messages during plan execution
2. **Strategy Management**: `StrategyAgentRouter` calls `start_agent()` and `stop_agent()` when creating/deleting trading strategies
3. **Planning**: `ExecutionPlanner` retrieves agent cards via `get_planable_agent_cards()` to determine which agents can handle specific tasks

**Sources**: [python/valuecell/core/agent/connect.py:470-476]()

---

## Example Usage Scenarios

### Scenario 1: Starting a Remote Agent

```python
# Initialize manager
remote_connections = RemoteConnections()

# Start agent with listener
agent_card = await remote_connections.start_agent(
    agent_name="StrategyAgent",
    with_listener=True,
    listener_port=5001,
    notification_callback=my_callback
)

# Get client and send message
client = await remote_connections.get_client("StrategyAgent")
async for response in client.send_message("Create BTC strategy"):
    print(response)
```

**Sources**: [python/valuecell/core/agent/tests/test_connect.py:166-199]()

---

### Scenario 2: Starting a Local Agent

When an agent card includes `metadata.local_agent_class`, the system launches it in-process:

```json
{
  "name": "LocalAgent",
  "url": "http://localhost:8002",
  "metadata": {
    "local_agent_class": "my_package.agents:MyAgent"
  }
}
```

```python
# Start local agent (launches HTTP server automatically)
await remote_connections.start_agent("LocalAgent")

# Client connects to localhost:8002
client = await remote_connections.get_client("LocalAgent")
```

The agent's `serve()` method runs in an `asyncio.Task`, and the `AgentClient` connects to its HTTP endpoint.

**Sources**: [python/valuecell/core/agent/connect.py:320-357](), [python/valuecell/core/agent/tests/test_connect.py:420-463]()

---

### Scenario 3: Filtering Agents for Planning

```python
# Get agents available for ExecutionPlanner
planable_cards = remote_connections.get_planable_agent_cards()

# Excludes agents with:
# - metadata.hidden = true
# - metadata.planner_passthrough = true

for name, card in planable_cards.items():
    print(f"{name}: {card.description}")
```

**Sources**: [python/valuecell/core/agent/connect.py:530-544]()

---

## Configuration Reference

### Minimal Agent Card

```json
{
  "name": "MinimalAgent",
  "url": "http://localhost:8000",
  "description": "A minimal agent example",
  "enabled": true,
  "capabilities": {
    "streaming": true,
    "push_notifications": false
  },
  "skills": []
}
```

---

### Local Agent Card

```json
{
  "name": "LocalStrategyAgent",
  "url": "http://localhost:8001",
  "description": "Local trading strategy agent",
  "enabled": true,
  "capabilities": {
    "streaming": true,
    "push_notifications": true
  },
  "skills": [
    {
      "name": "create_strategy",
      "description": "Create a new trading strategy"
    }
  ],
  "metadata": {
    "local_agent_class": "valuecell.agents.strategy.agent:StrategyAgent",
    "planner_passthrough": false,
    "hidden": false
  }
}
```

---

### Hidden Agent Card

```json
{
  "name": "InternalAgent",
  "url": "http://localhost:8010",
  "description": "Internal system agent (not shown in UI)",
  "enabled": true,
  "capabilities": {
    "streaming": true,
    "push_notifications": false
  },
  "skills": [],
  "metadata": {
    "hidden": true
  }
}
```

**Sources**: [python/valuecell/core/agent/connect.py:167-220](), [python/valuecell/core/agent/tests/test_connect.py:20-42]()

---

## Testing Support

The test suite extensively validates `RemoteConnections` behavior using mocked clients and listeners.

**Key Test Patterns**:

| Test | Purpose |
|------|---------|
| `test_load_from_dir_and_list` | Verify JSON loading and listing |
| `test_start_agent_without_listener` | Basic connection without push notifications |
| `test_start_agent_with_listener_when_supported` | Full connection with listener |
| `test_start_agent_failure_does_not_set_client` | Ensure failed connections don't leave partial state |
| `test_concurrent_start_calls_single_initialization` | Verify locking prevents duplicate initialization |
| `test_disabled_agents_are_skipped` | Confirm `enabled: false` is respected |
| `test_get_planable_agent_cards_filters_flags` | Validate filtering logic |

**Mock Objects**:

- `FakeAgentClient`: Simulates HTTP client without real network calls
- `DummyNotificationListener`: Simulates listener without binding real ports

**Sources**: [python/valuecell/core/agent/tests/test_connect.py:1-674]()

---

