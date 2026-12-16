<!-- source: DeepWiki mcp.deepwiki.com · repo Mirix-AI/MIRIX · page 6 Agent System · fetched 2026-11-18 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mirix/agent/agent.py](mirix/agent/agent.py)
- [mirix/constants.py](mirix/constants.py)
- [mirix/functions/function_sets/memory_tools.py](mirix/functions/function_sets/memory_tools.py)
- [mirix/sdk.py](mirix/sdk.py)
- [mirix/server/server.py](mirix/server/server.py)
- [mirix/services/agent_manager.py](mirix/services/agent_manager.py)
- [mirix/services/tool_manager.py](mirix/services/tool_manager.py)
- [mirix/utils.py](mirix/utils.py)

</details>



## Purpose and Scope

The Agent System is the core execution engine of MIRIX, responsible for processing messages, managing conversational context, executing tools, and orchestrating memory operations. This page provides an overview of agent types, hierarchy, lifecycle, and execution patterns.

For detailed information on specific aspects:
- Agent execution mechanics and message processing: see [Agent Execution Engine](#6.1)
- Agent creation, updates, and state management: see [Agent Manager and Lifecycle](#6.2)
- Meta-agent orchestration and memory delegation: see [Meta-Agent Architecture](#6.3)
- Tool registration and execution: see [Tool System and Execution](#6.4)

Sources: [mirix/agent/agent.py:191-208](), [mirix/services/agent_manager.py:64-74]()

---

## Agent Types and Specialization

MIRIX implements a hierarchical agent system with specialized agents for different memory types. Each agent type is defined in the `AgentType` enum and serves a specific purpose.

### Agent Type Classification

| Agent Type | Purpose | Tools Provided | Parent Relationship |
|------------|---------|----------------|---------------------|
| `meta_memory_agent` | Orchestrates memory operations and delegates to specialized sub-agents | `trigger_memory_update`, search tools | None (root agent) |
| `episodic_memory_agent` | Manages time-bound event memories | `episodic_memory_insert`, `episodic_memory_merge`, `episodic_memory_replace`, `check_episodic_memory` | Parent: meta_memory_agent |
| `semantic_memory_agent` | Manages conceptual knowledge and facts | `semantic_memory_insert`, `semantic_memory_update`, `check_semantic_memory` | Parent: meta_memory_agent |
| `procedural_memory_agent` | Manages step-by-step procedures and workflows | `procedural_memory_insert`, `procedural_memory_update` | Parent: meta_memory_agent |
| `resource_memory_agent` | Manages documents and file resources | `resource_memory_insert`, `resource_memory_update` | Parent: meta_memory_agent |
| `knowledge_memory_agent` | Manages sensitive data with security filtering | `knowledge_insert`, `knowledge_update` | Parent: meta_memory_agent |
| `core_memory_agent` | Manages persona and human core memory blocks | `core_memory_append`, `core_memory_rewrite` | Parent: meta_memory_agent |
| `reflexion_agent` | Self-reflection and memory consolidation | Search tools, chat tools, extras | Parent: meta_memory_agent |
| `background_agent` | Background task processing | Varies | Parent: meta_memory_agent |
| `chat_agent` | General conversational agent | Chat tools, extras, MCP tools | None (standalone) |

The tool assignments are configured in [mirix/services/agent_manager.py:136-164](), with constants defined in [mirix/constants.py:103-168]().

Sources: [mirix/schemas/agent.py](), [mirix/services/agent_manager.py:136-164](), [mirix/constants.py:103-168]()

---

## Agent Hierarchy and Relationships

```mermaid
graph TB
    subgraph "Agent Instantiation"
        BaseAgent["BaseAgent (Abstract)<br/>mirix/agent/agent.py:191"]
        Agent["Agent (Concrete)<br/>mirix/agent/agent.py:208"]
        BaseAgent --> Agent
    end
    
    subgraph "Specialized Agent Classes"
        MetaMemoryAgent["MetaMemoryAgent<br/>Orchestrates memory operations"]
        EpisodicMemoryAgent["EpisodicMemoryAgent<br/>Time-bound events"]
        SemanticMemoryAgent["SemanticMemoryAgent<br/>Conceptual knowledge"]
        ProceduralMemoryAgent["ProceduralMemoryAgent<br/>Workflows & procedures"]
        ResourceMemoryAgent["ResourceMemoryAgent<br/>Documents & files"]
        KnowledgeMemoryAgent["KnowledgeMemoryAgent<br/>Sensitive data"]
        CoreMemoryAgent["CoreMemoryAgent<br/>Persona & human blocks"]
        ReflexionAgent["ReflexionAgent<br/>Self-reflection"]
        BackgroundAgent["BackgroundAgent<br/>Background tasks"]
        ChatAgent["ChatAgent<br/>General conversation"]
    end
    
    subgraph "Agent State Storage"
        AgentState["AgentState (Pydantic)<br/>mirix/schemas/agent.py"]
        AgentModel["AgentModel (ORM)<br/>mirix/orm/agent.py"]
        PostgreSQL[("PostgreSQL<br/>agents table")]
        Redis[("Redis Cache<br/>idx:agents")]
    end
    
    subgraph "Agent Lifecycle Management"
        AgentManager["AgentManager<br/>mirix/services/agent_manager.py"]
        CreateAgent["CreateAgent schema<br/>create_agent()"]
        UpdateAgent["UpdateAgent schema<br/>update_agent()"]
        CreateMetaAgent["CreateMetaAgent schema<br/>create_meta_agent()"]
    end
    
    Agent --> MetaMemoryAgent
    Agent --> EpisodicMemoryAgent
    Agent --> SemanticMemoryAgent
    Agent --> ProceduralMemoryAgent
    Agent --> ResourceMemoryAgent
    Agent --> KnowledgeMemoryAgent
    Agent --> CoreMemoryAgent
    Agent --> ReflexionAgent
    Agent --> BackgroundAgent
    Agent --> ChatAgent
    
    AgentManager --> CreateAgent
    AgentManager --> UpdateAgent
    AgentManager --> CreateMetaAgent
    
    CreateAgent --> AgentState
    UpdateAgent --> AgentState
    CreateMetaAgent --> AgentState
    
    AgentState --> AgentModel
    AgentModel --> PostgreSQL
    AgentModel -.cache.-> Redis
    
    MetaMemoryAgent -.parent_id.-> EpisodicMemoryAgent
    MetaMemoryAgent -.parent_id.-> SemanticMemoryAgent
    MetaMemoryAgent -.parent_id.-> ProceduralMemoryAgent
    MetaMemoryAgent -.parent_id.-> ResourceMemoryAgent
    MetaMemoryAgent -.parent_id.-> KnowledgeMemoryAgent
    MetaMemoryAgent -.parent_id.-> CoreMemoryAgent
    MetaMemoryAgent -.parent_id.-> ReflexionAgent
    MetaMemoryAgent -.parent_id.-> BackgroundAgent
```

### Parent-Child Relationships

The meta-agent pattern establishes hierarchical relationships via the `parent_id` field in `AgentState`. When creating a meta-agent:

1. **Meta agent creation**: [mirix/services/agent_manager.py:198-362]() creates the `meta_memory_agent` first
2. **Child agent creation**: Loops through the requested sub-agents and creates each with `parent_id` set to the meta agent's ID
3. **Tool configuration**: Meta agent receives either `trigger_memory_update` (with children) or direct memory tools (without children) at [mirix/services/agent_manager.py:436-463]()

The parent-child relationship enables:
- **Delegation**: Meta agent delegates memory operations to specialized children via `trigger_memory_update`
- **Inheritance**: Children inherit LLM configs and embedding configs from parent
- **Tracing**: Memory queue traces link parent and child executions via `parent_trace_id`

Sources: [mirix/agent/agent.py:191-318](), [mirix/services/agent_manager.py:198-362](), [mirix/server/server.py:512-572]()

---

## Agent Lifecycle

```mermaid
sequenceDiagram
    participant Client as MirixClient
    participant API as FastAPI /agents
    participant AgentMgr as AgentManager
    participant DB as PostgreSQL
    participant Cache as Redis Cache
    participant Server as SyncServer
    participant AgentInst as Agent Instance

    Note over Client,AgentInst: Creation Phase
    Client->>API: POST /agents/meta<br/>CreateMetaAgent
    API->>AgentMgr: create_meta_agent()
    AgentMgr->>AgentMgr: create_agent()<br/>(meta_memory_agent)
    AgentMgr->>DB: INSERT agents<br/>(meta agent)
    
    loop For each sub-agent
        AgentMgr->>AgentMgr: create_agent()<br/>(sub-agent with parent_id)
        AgentMgr->>DB: INSERT agents<br/>(sub-agent)
    end
    
    AgentMgr->>AgentMgr: update_agent()<br/>(add tools to meta agent)
    AgentMgr->>DB: UPDATE agents
    DB-->>AgentMgr: Agent IDs
    AgentMgr-->>API: AgentState
    API-->>Client: AgentState

    Note over Client,AgentInst: Loading Phase
    Client->>API: POST /memory/add
    API->>Server: _step()
    Server->>Server: load_agent(agent_id)
    Server->>AgentMgr: get_agent_by_id()
    AgentMgr->>Cache: Check idx:agents
    
    alt Cache Hit
        Cache-->>AgentMgr: AgentState (cached)
    else Cache Miss
        AgentMgr->>DB: SELECT agents<br/>WHERE id=?
        DB-->>AgentMgr: AgentModel
        AgentMgr->>Cache: SET idx:agents
    end
    
    AgentMgr-->>Server: AgentState
    Server->>Server: Instantiate Agent class<br/>based on agent_type
    Server->>AgentInst: __init__(agent_state)
    AgentInst->>AgentInst: Initialize managers<br/>(block, message, memory)

    Note over Client,AgentInst: Execution Phase
    Server->>AgentInst: step(messages)
    AgentInst->>AgentInst: _get_ai_reply()<br/>(LLM request)
    AgentInst->>AgentInst: execute_tool_and_persist_state()
    AgentInst->>AgentInst: update_memory_if_changed()
    AgentInst->>DB: UPDATE blocks<br/>(if changed)
    AgentInst-->>Server: MirixUsageStatistics
    Server-->>API: Usage stats
    API-->>Client: Response

    Note over Client,AgentInst: Update Phase
    Client->>API: PATCH /agents/{id}
    API->>AgentMgr: update_agent()
    AgentMgr->>DB: UPDATE agents
    AgentMgr->>Cache: DEL idx:agents<br/>(invalidate)
    AgentMgr-->>API: Updated AgentState
    API-->>Client: AgentState
```

### Lifecycle Stages

1. **Creation** ([mirix/services/agent_manager.py:111-196]())
   - Validate LLM and embedding configs
   - Derive system message from agent type
   - Assign tools based on agent type
   - Persist to PostgreSQL and cache in Redis

2. **Loading** ([mirix/server/server.py:512-572]())
   - Retrieve `AgentState` from database/cache
   - Instantiate appropriate agent class based on `agent_type`
   - Initialize agent-specific managers (block, message, memory)
   - Acquire per-agent lock for concurrent access control

3. **Execution** ([mirix/agent/agent.py:1368-1597]())
   - Build message sequence with system prompt and memory
   - Call LLM via `_get_ai_reply()`
   - Execute tool calls via `execute_tool_and_persist_state()`
   - Update agent state and persist changes

4. **Update** ([mirix/services/agent_manager.py:738-844]())
   - Modify agent configuration (system, tools, configs)
   - Rebuild system prompt if changed
   - Invalidate cache entries
   - Update children if meta-agent

Sources: [mirix/services/agent_manager.py:111-196](), [mirix/server/server.py:512-572](), [mirix/agent/agent.py:1368-1597]()

---

## Agent Execution Flow

### Message Processing Pipeline

The `Agent.step()` method orchestrates the core execution loop:

```mermaid
graph TB
    start["step(messages)"] --> prepare["Prepare input messages<br/>prepare_input_message_create()"]
    prepare --> rebuild["Rebuild system prompt<br/>rebuild_system_prompt()"]
    rebuild --> memory["Retrieve memory context<br/>retrieve_with_conversation()"]
    memory --> sequence["Build message sequence<br/>_prepend_to_messages()"]
    sequence --> llm["LLM Request<br/>_get_ai_reply()"]
    
    llm --> check_tools{"Has tool_calls?"}
    check_tools -->|Yes| execute["Execute tools<br/>execute_tool_and_persist_state()"]
    check_tools -->|No| check_message{"Has content?"}
    
    execute --> routing{"Tool type?"}
    routing -->|MIRIX_CORE| core_exec["Direct execution<br/>get_function_from_module()"]
    routing -->|MIRIX_MEMORY_CORE| mem_exec["Memory modification<br/>update_memory_if_changed()"]
    routing -->|USER_DEFINED| sandbox_exec["Sandboxed execution<br/>ToolExecutionSandbox.run()"]
    routing -->|MIRIX_MCP| mcp_exec["MCP execution<br/>_execute_mcp_tool()"]
    
    core_exec --> persist["Persist agent state<br/>update_memory_if_changed()"]
    mem_exec --> persist
    sandbox_exec --> persist
    mcp_exec --> persist
    
    persist --> check_chain{"continue_chaining?"}
    check_chain -->|true| llm
    check_chain -->|false| finish["Return usage stats"]
    
    check_message -->|Yes| interface["Send to interface<br/>assistant_message()"]
    check_message -->|No| error["Handle error"]
    
    interface --> finish
    error --> finish
```

### Key Methods

| Method | Location | Purpose |
|--------|----------|---------|
| `step()` | [mirix/agent/agent.py:1368-1597]() | Top-level message handler, orchestrates entire execution flow |
| `_get_ai_reply()` | [mirix/agent/agent.py:591-899]() | Sends LLM request with tools, handles retries and errors |
| `execute_tool_and_persist_state()` | [mirix/agent/agent.py:453-589]() | Executes tool calls and persists state changes |
| `update_memory_if_changed()` | [mirix/agent/agent.py:340-385]() | Detects and persists memory modifications |
| `_compile_system_message()` | [mirix/agent/agent.py:1235-1319]() | Builds system prompt with memory context |

### Execution Context

Each agent instance maintains:

- **Agent State** (`self.agent_state`): Contains LLM config, tools, system prompt, memory
- **Actor** (`self.actor`): Client performing operations (for audit trail and multi-tenancy)
- **User** (`self.user`): End-user for data filtering and block scoping
- **Filter Tags** (`self.filter_tags`): Data isolation tags for multi-tenancy
- **Use Cache** (`self.use_cache`): Whether to use Redis cache for this request

Sources: [mirix/agent/agent.py:191-318](), [mirix/agent/agent.py:1368-1597](), [mirix/agent/agent.py:591-899]()

---

## Tool Integration

Agents interact with tools through a structured pipeline that routes execution based on tool type.

### Tool Type Routing

```mermaid
graph LR
    ToolCall["ToolCall from LLM<br/>function_name + args"] --> Router{"ToolType?"}
    
    Router -->|MIRIX_CORE| Core["MIRIX_CORE<br/>Direct execution<br/>send_message, search_in_memory"]
    Router -->|MIRIX_MEMORY_CORE| Memory["MIRIX_MEMORY_CORE<br/>State modification<br/>episodic_insert, semantic_insert"]
    Router -->|MIRIX_EXTRA| Extra["MIRIX_EXTRA<br/>Extra utilities<br/>web_search, image_generation"]
    Router -->|USER_DEFINED| User["USER_DEFINED<br/>Sandboxed execution<br/>custom functions"]
    Router -->|MIRIX_MCP| MCP["MIRIX_MCP<br/>MCP protocol<br/>auto-generated tools"]
    
    Core --> Execute["Execute function<br/>get_function_from_module()"]
    Memory --> Execute
    Extra --> Execute
    User --> Sandbox["ToolExecutionSandbox<br/>Isolated environment"]
    MCP --> MCPExec["_execute_mcp_tool()<br/>exec() with namespace"]
    
    Execute --> Result["Function result"]
    Sandbox --> Result
    MCPExec --> Result
    
    Result --> Persist["Persist state<br/>update_memory_if_changed()"]
```

### Tool Categories and Sources

| Tool Type | Module | Examples | Security Level |
|-----------|--------|----------|----------------|
| `MIRIX_CORE` | [mirix/functions/function_sets/base.py]() | `send_message`, `search_in_memory` | High (direct agent access) |
| `MIRIX_MEMORY_CORE` | [mirix/functions/function_sets/memory_tools.py]() | `episodic_memory_insert`, `core_memory_append` | High (state modification) |
| `MIRIX_EXTRA` | [mirix/functions/function_sets/extras.py]() | `web_search`, `fetch_and_read_pdf` | Medium (external APIs) |
| `USER_DEFINED` | User-provided source code | Custom functions | Low (sandboxed) |
| `MIRIX_MCP` | Auto-generated from MCP servers | Provider-specific tools | Medium (isolated exec) |

### Tool Registration

Tools are registered via `ToolManager.upsert_base_tools()` at [mirix/services/tool_manager.py:166-245](), which:

1. Loads function sets from Python modules
2. Derives OpenAI JSON schemas from function signatures
3. Assigns tool types based on predefined categories in [mirix/constants.py:103-168]()
4. Creates or updates `Tool` records in PostgreSQL

Agent-tool associations are managed through the `agent_tools` join table, with many-to-many relationships.

Sources: [mirix/agent/agent.py:453-589](), [mirix/services/tool_manager.py:166-245](), [mirix/constants.py:103-168]()

---

## Agent State Management

### AgentState Schema

The `AgentState` Pydantic model ([mirix/schemas/agent.py]()) contains:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | str | Unique agent identifier |
| `name` | str | Human-readable agent name |
| `agent_type` | AgentType | Enum defining agent specialization |
| `system` | str | System prompt template |
| `llm_config` | LLMConfig | LLM provider and model configuration |
| `embedding_config` | EmbeddingConfig | Embedding model configuration |
| `memory_config` | dict | Memory decay and retention settings |
| `memory` | Memory | Core memory blocks (persona, human) |
| `tools` | List[Tool] | Available tools for this agent |
| `tool_rules` | List[ToolRule] | Constraints on tool usage |
| `parent_id` | Optional[str] | Parent agent ID (for hierarchy) |
| `children` | List[AgentState] | Child agents (populated for meta-agent) |
| `message_ids` | List[str] | In-context message history |

### State Persistence

Agent state is persisted using a dual-layer approach:

**PostgreSQL (Source of Truth)**
- `agents` table stores all agent configuration
- Relationships to `tools`, `blocks`, `messages` via foreign keys
- Supports complex queries and transactions
- Located at [mirix/orm/agent.py]()

**Redis Cache (Performance)**
- `idx:agents` hash index for fast lookups
- TTL-based expiration (configurable)
- Invalidated on updates via [mirix/services/agent_manager.py:738-844]()
- 40-60% faster than PostgreSQL for reads

### Memory Management

Core memory blocks (persona, human) are:
- **User-scoped**: Associated with `user_id`, not `agent_id` (allows sharing across agents)
- **Template-based**: Created from default blocks during meta-agent creation
- **Auto-created**: Missing blocks are created on-demand during `step()`
- **Limit-enforced**: Character limits defined in [mirix/constants.py:18-23]()

Memory updates are detected via diff comparison in `update_memory_if_changed()` at [mirix/agent/agent.py:340-385]().

Sources: [mirix/schemas/agent.py](), [mirix/orm/agent.py](), [mirix/agent/agent.py:340-385](), [mirix/constants.py:18-23]()

---

## Configuration and Initialization

### Agent Configuration Options

When creating an agent via `CreateAgent` schema:

```python
CreateAgent(
    name="my_agent",
    agent_type=AgentType.chat_agent,
    system="You are a helpful assistant",
    llm_config=LLMConfig(
        model="gpt-4o-mini",
        model_endpoint_type="openai",
        context_window=128000
    ),
    embedding_config=EmbeddingConfig(
        embedding_model="text-embedding-3-small",
        embedding_dim=1536
    ),
    tool_ids=["tool-id-1", "tool-id-2"],
    tool_rules=[TerminalToolRule(tool_name="send_message")],
    include_base_tools=True,
    parent_id=None  # or parent agent ID
)
```

### Meta-Agent Configuration

Creating a full meta-agent hierarchy via `CreateMetaAgent` at [mirix/services/agent_manager.py:198-493]():

```python
CreateMetaAgent(
    name="my_meta_agent",
    llm_config=LLMConfig(...),
    embedding_config=EmbeddingConfig(...),
    agents=[
        "core_memory_agent",
        "episodic_memory_agent",
        "semantic_memory_agent",
        "procedural_memory_agent",
        "resource_memory_agent",
        "knowledge_memory_agent"
    ],
    system_prompts={
        "episodic_memory_agent": "Custom prompt for episodic...",
        "semantic_memory_agent": "Custom prompt for semantic..."
    },
    memory={
        "core": [
            {"label": "persona", "value": "I am a helpful assistant"},
            {"label": "human", "value": ""}
        ],
        "decay": {
            "fade_after_days": 30,
            "expire_after_days": 90
        }
    }
)
```

This creates 7+ agents in a single transaction:
1. One `meta_memory_agent` (parent)
2. Six memory-specialized sub-agents (children)
3. Optional utility agents (reflexion, background)

Default system prompts are loaded from [mirix/prompts/system/base/]() at [mirix/services/agent_manager.py:279-289]().

Sources: [mirix/services/agent_manager.py:111-196](), [mirix/services/agent_manager.py:198-493](), [mirix/prompts/system/base/]()

---

## Concurrency and Thread Safety

### Per-Agent Locking

The `PerAgentLockManager` ([mirix/services/per_agent_lock_manager.py]()) ensures concurrent requests to the same agent are serialized:

```python
agent_lock = self.per_agent_lock_manager.get_lock(agent_id)
with agent_lock:
    # Load and execute agent
    agent = self.load_agent(agent_id)
    usage_stats = agent.step(messages)
```

This prevents:
- Race conditions on agent state updates
- Concurrent tool executions that could corrupt state
- Memory block conflicts during writes

Used in [mirix/server/server.py:517]() during agent loading.

### Cache Invalidation

Redis cache is invalidated on agent updates to prevent stale reads:

```python
# After updating agent in PostgreSQL
AgentModel.update(db_session, actor)
# Redis cache automatically invalidated via ORM hooks
```

**Monitoring**: Stale write detection at [mirix/services/agent_manager.py:75-106]() logs when an agent is updated with stale data, helping identify cache conflicts.

Sources: [mirix/services/per_agent_lock_manager.py](), [mirix/server/server.py:517](), [mirix/services/agent_manager.py:75-106]()

---

