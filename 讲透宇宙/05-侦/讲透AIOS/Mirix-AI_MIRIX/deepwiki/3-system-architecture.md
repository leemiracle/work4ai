<!-- source: DeepWiki mcp.deepwiki.com · repo Mirix-AI/MIRIX · page 3 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mirix/__init__.py](mirix/__init__.py)
- [mirix/client/remote_client.py](mirix/client/remote_client.py)
- [mirix/constants.py](mirix/constants.py)
- [mirix/functions/function_sets/memory_tools.py](mirix/functions/function_sets/memory_tools.py)
- [mirix/sdk.py](mirix/sdk.py)
- [mirix/server/rest_api.py](mirix/server/rest_api.py)
- [mirix/server/server.py](mirix/server/server.py)
- [mirix/services/tool_manager.py](mirix/services/tool_manager.py)
- [mirix/utils.py](mirix/utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [samples/run_client.py](samples/run_client.py)

</details>



## Purpose and Scope

This document describes the overall system architecture of MIRIX, explaining how the major components—client SDKs, REST API server, agent system, memory management, and persistence layers—interact to provide a multi-agent personal assistant with advanced memory capabilities.

For detailed information about specific subsystems, see:
- Client SDK implementation details: [Client SDK](#4)
- REST API endpoint specifications: [REST API Server](#5)
- Agent execution and lifecycle: [Agent System](#6)
- Memory types and retrieval: [Memory System](#7)
- Asynchronous processing: [Asynchronous Processing](#8)
- Database schema and ORM: [Data Layer](#10)

## Architectural Overview

MIRIX follows a client-server architecture with five primary layers:

```mermaid
graph TB
    subgraph "Layer 1: Client Applications"
        SDK["MirixClient<br/>(Remote REST)"]
        Terminal["MirixTerminalClient<br/>(Local Direct)"]
        External["External Frameworks<br/>(LangGraph, etc.)"]
    end
    
    subgraph "Layer 2: REST API (FastAPI)"
        Gateway["app = FastAPI()<br/>lifespan context"]
        Routes["APIRouter<br/>/agents, /memory, /tools"]
        Middleware["inject_client_org_headers<br/>Authentication"]
    end
    
    subgraph "Layer 3: Core Server"
        SyncServer["SyncServer<br/>Main orchestrator"]
        Managers["*Manager classes<br/>AgentManager, ToolManager, etc."]
    end
    
    subgraph "Layer 4: Agent & Memory Layer"
        MetaAgent["MetaMemoryAgent<br/>Parent orchestrator"]
        SubAgents["Specialized Memory Agents<br/>6 types + utilities"]
        MemoryMgrs["*MemoryManager classes<br/>EpisodicMemoryManager, etc."]
    end
    
    subgraph "Layer 5: Persistence"
        Redis["redis_client<br/>Cache + Vector Search"]
        PG["engine = create_engine()<br/>PostgreSQL/SQLite"]
    end
    
    SDK -->|HTTP| Gateway
    Terminal -->|Direct| SyncServer
    External -->|HTTP| Gateway
    
    Gateway --> Routes
    Gateway --> Middleware
    Routes --> SyncServer
    
    SyncServer --> Managers
    Managers --> MetaAgent
    MetaAgent --> SubAgents
    SubAgents --> MemoryMgrs
    
    MemoryMgrs --> Redis
    MemoryMgrs --> PG
    Managers --> PG
```

Sources: [mirix/__init__.py:1-36](), [mirix/server/rest_api.py:1-160](), [mirix/server/server.py:439-490]()

## Layer 1: Client Applications

### MirixClient (Remote)

The `MirixClient` class provides a REST-based interface for remote communication with a MIRIX server. It implements session management with retry logic and API key authentication.

```mermaid
graph LR
    Client["MirixClient"]
    Session["requests.Session<br/>with retry strategy"]
    Auth["X-API-Key header"]
    
    Client --> Session
    Client --> Auth
    
    Session -->|POST /memory/add| API["REST API"]
    Session -->|GET /memory/retrieve| API
    Session -->|POST /agents| API
```

**Key attributes:**
- `base_url`: API endpoint (default: `http://localhost:8531` or `MIRIX_API_URL`)
- `api_key`: Authentication token resolved to client_id and org_id
- `session`: Configured with `HTTPAdapter` and `Retry` strategy
- `_meta_agent`: Cached reference to initialized meta agent

Sources: [mirix/client/remote_client.py:217-308]()

### MirixTerminalClient (Local)

The `MirixTerminalClient` bypasses the REST API layer and directly instantiates a `SyncServer` for local development and testing.

```mermaid
graph TB
    TermClient["MirixTerminalClient"]
    LocalServer["SyncServer<br/>(local instance)"]
    
    TermClient -->|"Direct method calls"| LocalServer
    TermClient -->|"No HTTP overhead"| LocalServer
```

Sources: [mirix/__init__.py:6](), [samples/run_client.py:398-400]()

## Layer 2: REST API Server

### FastAPI Application Structure

The REST API server is implemented in `mirix/server/rest_api.py` using FastAPI with a lifespan context manager for startup/shutdown.

```mermaid
graph TB
    subgraph "FastAPI App Initialization"
        Lifespan["@asynccontextmanager<br/>lifespan()"]
        Init["initialize()<br/>Creates SyncServer"]
        Queue["initialize_queue()<br/>Starts workers"]
        Cleanup["cleanup()<br/>Stops workers"]
    end
    
    subgraph "Request Processing"
        AppMiddleware["@app.middleware('http')<br/>inject_client_org_headers"]
        Router["router = APIRouter()"]
        GetServer["get_server()<br/>Returns singleton"]
    end
    
    Lifespan -->|Startup| Init
    Init --> Queue
    Lifespan -->|Shutdown| Cleanup
    
    AppMiddleware -->|Resolve X-API-Key| ClientOrg["X-Client-Id<br/>X-Org-Id"]
    Router --> GetServer
    GetServer -->|"_server: SyncServer"| Singleton
```

**Core initialization sequence:**
1. `lifespan()` context manager creates `SyncServer` singleton via `get_server()`
2. `initialize_queue()` starts worker threads for async memory processing
3. Middleware `inject_client_org_headers()` resolves API keys to client/org IDs
4. All requests access the same `_server` instance

Sources: [mirix/server/rest_api.py:58-125](), [mirix/server/rest_api.py:148-204]()

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Middleware as inject_client_org_headers
    participant Server as get_server()
    participant ClientMgr as client_manager
    
    Client->>Middleware: Request with X-API-Key
    Middleware->>Server: get_server()
    Server-->>Middleware: SyncServer instance
    Middleware->>ClientMgr: get_client_by_api_key(x_api_key)
    ClientMgr-->>Middleware: Client object
    Middleware->>Middleware: Verify client.status == 'active'
    Middleware->>Middleware: Extract organization_id
    Middleware->>Client: Inject X-Client-Id, X-Org-Id headers
```

Sources: [mirix/server/rest_api.py:148-204](), [mirix/server/rest_api.py:211-243]()

### Endpoint Categories

| Category | Endpoints | Manager |
|----------|-----------|---------|
| Agents | `/agents`, `/agents/{agent_id}`, `/agents/{agent_id}/system` | `AgentManager` |
| Memory | `/memory/add`, `/memory/retrieve`, `/memory/search` | Various `*MemoryManager` classes |
| Tools | `/tools`, `/tools/{tool_id}` | `ToolManager` |
| Blocks | `/blocks`, `/blocks/{block_id}` | `BlockManager` |
| Config | `/config/llm`, `/config/llm/supported-models` | `server.list_llm_models()` |
| Users | `/users/create_or_get` | `UserManager` |

Sources: [mirix/server/rest_api.py:468-917]()

## Layer 3: Core Server (SyncServer)

### SyncServer Initialization

The `SyncServer` class in `mirix/server/server.py` serves as the main orchestrator, initializing all manager instances and coordinating between layers.

```mermaid
graph TB
    subgraph "SyncServer.__init__()"
        Config["MirixConfig.load()"]
        OrgMgr["OrganizationManager()"]
        UserMgr["UserManager()"]
        ClientMgr["ClientManager()"]
        ToolMgr["ToolManager()"]
        BlockMgr["BlockManager()"]
        MsgMgr["MessageManager()"]
        AgentMgr["AgentManager()"]
        StepMgr["StepManager()"]
        
        EpisodicMgr["EpisodicMemoryManager()"]
        SemanticMgr["SemanticMemoryManager()"]
        ProceduralMgr["ProceduralMemoryManager()"]
        ResourceMgr["ResourceMemoryManager()"]
        KnowledgeMgr["KnowledgeMemoryManager()"]
        
        ProviderMgr["ProviderManager()"]
        LockMgr["PerAgentLockManager()"]
    end
    
    Config --> OrgMgr
    OrgMgr --> UserMgr
    UserMgr --> ClientMgr
    ClientMgr --> ToolMgr
    ToolMgr --> BlockMgr
    BlockMgr --> MsgMgr
    MsgMgr --> AgentMgr
    AgentMgr --> StepMgr
    StepMgr --> EpisodicMgr
    EpisodicMgr --> SemanticMgr
    SemanticMgr --> ProceduralMgr
    ProceduralMgr --> ResourceMgr
    ResourceMgr --> KnowledgeMgr
    KnowledgeMgr --> ProviderMgr
    ProviderMgr --> LockMgr
```

**Key responsibilities:**
- **Configuration management**: Loads `MirixConfig` from persistent storage
- **Manager initialization**: Creates all `*Manager` instances for business logic
- **Multi-tenancy support**: Initializes default organization and admin user
- **Agent lifecycle**: Coordinates agent creation, update, and execution via `AgentManager`

Sources: [mirix/server/server.py:439-520]()

### Manager Classes

Each manager class encapsulates business logic and database operations for a specific domain:

| Manager Class | Responsibility | ORM Model |
|---------------|----------------|-----------|
| `OrganizationManager` | Multi-tenant organization management | `Organization` |
| `ClientManager` | Tenant application management, API keys | `Client` |
| `UserManager` | End-user management within clients | `User` |
| `AgentManager` | Agent CRUD and state management | `AgentState` |
| `ToolManager` | Tool registration and validation | `Tool` |
| `BlockManager` | Core memory block management | `Block` |
| `MessageManager` | Message history management | `Message` |
| `EpisodicMemoryManager` | Event-based memory operations | `EpisodicEvent` |
| `SemanticMemoryManager` | Concept/fact management | `SemanticMemoryItem` |
| `ProceduralMemoryManager` | Workflow/procedure storage | `ProceduralMemoryItem` |
| `ResourceMemoryManager` | Document storage | `ResourceMemoryItem` |
| `KnowledgeMemoryManager` | Secret/credential storage | `Knowledge` |

Sources: [mirix/server/server.py:476-520]()

## Layer 4: Agent & Memory Architecture

### Hierarchical Agent System

MIRIX implements a parent-child agent hierarchy where a `MetaMemoryAgent` orchestrates specialized memory sub-agents.

```mermaid
graph TB
    Meta["MetaMemoryAgent<br/>parent_id: None<br/>AgentType: meta_memory_agent"]
    
    subgraph "Memory Sub-Agents (parent_id = meta.id)"
        Core["CoreMemoryAgent<br/>CORE_MEMORY_TOOLS"]
        Episodic["EpisodicMemoryAgent<br/>EPISODIC_MEMORY_TOOLS"]
        Semantic["SemanticMemoryAgent<br/>SEMANTIC_MEMORY_TOOLS"]
        Procedural["ProceduralMemoryAgent<br/>PROCEDURAL_MEMORY_TOOLS"]
        Resource["ResourceMemoryAgent<br/>RESOURCE_MEMORY_TOOLS"]
        Knowledge["KnowledgeMemoryAgent<br/>KNOWLEDGE_MEMORY_TOOLS"]
    end
    
    subgraph "Utility Agents"
        Reflexion["ReflexionAgent<br/>SEARCH_MEMORY_TOOLS"]
        Background["BackgroundAgent<br/>Background processing"]
    end
    
    Meta -->|trigger_memory_update| Core
    Meta -->|trigger_memory_update| Episodic
    Meta -->|trigger_memory_update| Semantic
    Meta -->|trigger_memory_update| Procedural
    Meta -->|trigger_memory_update| Resource
    Meta -->|trigger_memory_update| Knowledge
    Meta --> Reflexion
    Meta --> Background
    
    Core -->|core_memory_append<br/>core_memory_rewrite| BlockMgr["BlockManager"]
    Episodic -->|episodic_memory_insert<br/>episodic_memory_merge| EpiMgr["EpisodicMemoryManager"]
    Semantic -->|semantic_memory_insert| SemMgr["SemanticMemoryManager"]
```

**Agent creation pattern:**
- `SyncServer.create_agent()` accepts `CreateAgent` request
- `AgentManager.create_agent()` persists `AgentState` to database
- For meta agents, `AgentManager.create_meta_agent()` creates all sub-agents
- Each sub-agent has `parent_id` pointing to meta agent

Sources: [mirix/server/server.py:1102-1200](), [mirix/functions/function_sets/memory_tools.py:1-147]()

### Memory Manager Architecture

Each memory manager follows a consistent pattern for CRUD operations with dual-storage (PostgreSQL + Redis).

```mermaid
graph TB
    subgraph "Example: EpisodicMemoryManager"
        Insert["insert_event()"]
        Update["update_event()"]
        Delete["delete_event_by_id()"]
        Get["get_episodic_memory_by_id()"]
        List["list_episodic_events()"]
        Search["search_episodic_events()"]
    end
    
    subgraph "Persistence Pattern"
        CheckCache{"Redis cache?"}
        WriteDB["INSERT INTO episodic_memory<br/>(PostgreSQL)"]
        WriteCache["set_json()<br/>(Redis)"]
        ReadDB["SELECT FROM episodic_memory"]
        ReadCache["get_json()"]
    end
    
    Insert --> WriteDB
    WriteDB --> WriteCache
    
    Get --> CheckCache
    CheckCache -->|Hit| ReadCache
    CheckCache -->|Miss| ReadDB
    ReadDB --> WriteCache
```

**Common manager methods:**
- `insert_*()`: Create new memory items, write to both DB and cache
- `update_*()`: Modify existing items, invalidate cache
- `delete_*_by_id()`: Soft delete (set `is_deleted=True`)
- `get_*_by_id()`: Retrieve single item, check cache first
- `list_*()`: Paginated retrieval with filtering
- `search_*()`: BM25 or embedding-based search

Sources: [mirix/services/episodic_memory_manager.py]() (not provided but referenced in code)

## Layer 5: Persistence Layer

### Dual Storage Architecture

MIRIX uses a **cache-aside pattern** with Redis for performance and PostgreSQL (or SQLite) as the source of truth.

```mermaid
graph TB
    subgraph "Application Layer"
        Manager["*MemoryManager<br/>or BlockManager"]
    end
    
    subgraph "Cache Layer (Redis)"
        RedisClient["redis_client<br/>Initialized at module load"]
        HashIdx["Hash Indexes<br/>idx:blocks, idx:messages"]
        VectorIdx["JSON+Vector Indexes<br/>idx:episodic_memory<br/>idx:semantic_memory"]
    end
    
    subgraph "Database Layer"
        Engine["engine = create_engine()<br/>PostgreSQL or SQLite"]
        SessionMaker["SessionLocal = sessionmaker()"]
        ORM["SQLAlchemy ORM Models"]
    end
    
    Manager -->|"1. Try cache"| RedisClient
    RedisClient --> HashIdx
    RedisClient --> VectorIdx
    
    Manager -->|"2. Fallback"| SessionMaker
    SessionMaker --> ORM
    ORM --> Engine
    
    Manager -->|"3. Populate cache"| RedisClient
```

### Database Initialization

The database engine is initialized at module load time in `mirix/server/server.py`:

```mermaid
graph TB
    EnvCheck{"MIRIX_PG_URI set?"}
    
    PGPath["PostgreSQL Mode"]
    PGEngine["engine = create_engine(<br/>settings.mirix_pg_uri,<br/>pool_size=20,<br/>max_overflow=30)"]
    
    SQLitePath["SQLite Mode"]
    SQLiteEngine["engine = create_engine(<br/>'sqlite:///path/sqlite.db',<br/>pool_size=20,<br/>check_same_thread=False)"]
    
    CreateTables["Base.metadata.create_all(bind=engine)"]
    SessionMaker["SessionLocal = sessionmaker(<br/>bind=engine)"]
    
    EnvCheck -->|Yes| PGPath
    EnvCheck -->|No| SQLitePath
    
    PGPath --> PGEngine
    SQLitePath --> SQLiteEngine
    
    PGEngine --> CreateTables
    SQLiteEngine --> CreateTables
    CreateTables --> SessionMaker
```

**Configuration variables:**
- `MIRIX_PG_URI`: PostgreSQL connection string (format: `postgresql+pg8000://user:pass@host:port/db`)
- `pg_pool_size`: Connection pool size (default: 20)
- `pg_max_overflow`: Max overflow connections (default: 30)
- SQLite path: `~/.mirix/sqlite.db` (for local development)

Sources: [mirix/server/server.py:294-395]()

### Redis Integration

Redis client is initialized at module load for caching and vector search:

```mermaid
graph LR
    Init["initialize_redis_client()"]
    Client["redis.Redis()<br/>with connection pool"]
    Check{"Redis available?"}
    
    Init --> Client
    Client --> Check
    Check -->|Yes| Enable["redis_client = client<br/>40-60% faster blocks/messages<br/>10-40x faster vector search"]
    Check -->|No| Disable["redis_client = None<br/>System continues without cache"]
```

**Redis index types:**
- **Hash indexes**: For simple entities without embeddings (blocks, messages, agents)
  - Key pattern: `blocks:{block_id}`, `messages:{message_id}`
  - Methods: `set_json()`, `get_json()`
- **JSON+Vector indexes**: For memory types with embeddings
  - Schema: `FT.CREATE idx:episodic_memory ON JSON ...`
  - Supports hybrid text + vector search via RediSearch

Sources: [mirix/server/server.py:405-416]()

## Request Flow Patterns

### Synchronous Agent Message Flow

When a client sends a message to an agent (e.g., via `/agents/{agent_id}/messages`), the request is processed synchronously through the queue system:

```mermaid
sequenceDiagram
    participant Client as MirixClient
    participant API as POST /agents/{agent_id}/messages
    participant Queue as put_messages()
    participant Worker as QueueWorker
    participant Agent as Agent.step()
    participant LLM as LLM Provider
    
    Client->>API: SendMessageRequest
    API->>Queue: Enqueue message
    Queue->>Queue: Add to MemoryQueue/<br/>PartitionedMemoryQueue
    Queue-->>API: 202 Accepted
    API-->>Client: MirixResponse (empty)
    
    Worker->>Queue: Dequeue message
    Worker->>Agent: agent.step(messages)
    Agent->>LLM: Chat completion request
    LLM-->>Agent: Response with tool_calls
    Agent->>Agent: execute_tool_and_persist_state()
    Agent-->>Worker: MirixMessage
    Worker->>Queue: Mark complete
```

**Key classes:**
- `put_messages()`: Enqueues messages to `MemoryQueue` or `PartitionedMemoryQueue`
- `QueueWorker`: Background thread consuming from queue
- `Agent.step()`: Main execution loop with LLM and tool calls

Sources: [mirix/server/rest_api.py:801-859](), [mirix/queue/queue_util.py]() (referenced but not provided)

### Asynchronous Memory Addition Flow

Memory addition requests (`/memory/add`) use a trace-based async pattern for non-blocking responses:

```mermaid
sequenceDiagram
    participant Client
    participant API as POST /memory/add
    participant Trace as MemoryQueueTraceManager
    participant Queue as QueueManager
    participant Worker as Worker Thread
    participant Meta as MetaMemoryAgent
    participant SubAgents as Memory Sub-Agents
    participant DB as PostgreSQL
    participant Cache as Redis
    
    Client->>API: messages, user_id, filter_tags
    API->>Trace: create_trace(status='queued')
    Trace->>DB: INSERT INTO memory_queue_traces
    Trace-->>API: trace_id
    
    API->>Queue: put_messages(messages)
    Queue-->>API: 202 Accepted {trace_id}
    API-->>Client: Async response
    
    Note over Worker,Cache: Background Processing
    
    Worker->>Queue: Dequeue
    Worker->>Trace: mark_started(trace_id)
    Worker->>Meta: step(messages)
    Meta->>Meta: Extract topics & memory types
    
    par Parallel Memory Updates
        Meta->>SubAgents: trigger_memory_update
        SubAgents->>DB: INSERT INTO episodic_memory
        SubAgents->>DB: INSERT INTO semantic_memory
        SubAgents->>Cache: Populate cache
    end
    
    SubAgents-->>Meta: Completion
    Meta->>Trace: mark_completed(success=true)
    Trace->>DB: UPDATE status='completed'
```

**Trace monitoring:**
- Client polls `GET /memory/queue-traces/{trace_id}` for status
- Trace states: `queued` → `processing` → `completed` or `failed`
- Aggregated counts: `episodic_count`, `semantic_count`, etc.

Sources: [mirix/server/rest_api.py:260-386]() (topic extraction), [mirix/schemas/memory_queue_trace.py]() (referenced)

### Memory Retrieval with Topic Extraction

Memory retrieval uses LLM-based topic and temporal extraction for intelligent filtering:

```mermaid
sequenceDiagram
    participant Client
    participant API as POST /memory/retrieve
    participant Extract as extract_topics_and_temporal_info()
    participant LLM as LLM (topic extraction)
    participant Parser as Temporal Parser
    participant Redis as Redis Cache
    participant Search as search_* methods
    participant Format as Formatter
    
    Client->>API: messages, limit, filter_tags
    API->>Extract: Extract topics & temporal
    Extract->>LLM: Analyze conversation<br/>call update_topic_and_time
    LLM-->>Extract: {topic, temporal_expression}
    Extract->>Parser: Parse "last week", "today"
    Parser-->>Extract: date_range {start, end}
    
    Extract-->>API: topics, temporal_expr, date_range
    
    par Query All Memory Types
        API->>Redis: Search episodic (with temporal filter)
        API->>Redis: Search semantic
        API->>Redis: Search procedural
        API->>Redis: Search resource
        API->>Redis: Search knowledge
        Redis-->>API: Cached results (10-40x faster)
    end
    
    API->>Format: Aggregate & format results
    Format-->>API: Structured memory response
    API-->>Client: {memories: {...}, temporal_expression, date_range}
```

**Topic extraction function:**
- `extract_topics_and_temporal_info()` uses LLM with function calling
- Function schema: `update_topic_and_time(topic: str, temporal_expression: str)`
- Topics used for semantic search, temporal expressions for date filtering

Sources: [mirix/server/rest_api.py:260-386]()

## External Service Integration

### LLM Provider Architecture

MIRIX supports multiple LLM providers through a unified `LLMClient` interface:

```mermaid
graph TB
    subgraph "LLM Configuration"
        LLMConfig["LLMConfig<br/>model, endpoint, api_key"]
        ProviderMgr["ProviderManager<br/>Load from YAML configs"]
    end
    
    subgraph "LLM Client Factory"
        Create["LLMClient.create(llm_config)"]
        OpenAI["OpenAIClient"]
        Anthropic["AnthropicClient"]
        Google["GoogleAIClient"]
        Azure["AzureOpenAIClient"]
    end
    
    subgraph "Provider Configs"
        OpenAIYAML["providers/openai.yaml"]
        ClaudeYAML["providers/anthropic.yaml"]
        GeminiYAML["providers/google_ai.yaml"]
    end
    
    LLMConfig --> Create
    ProviderMgr --> OpenAIYAML
    ProviderMgr --> ClaudeYAML
    ProviderMgr --> GeminiYAML
    
    Create --> OpenAI
    Create --> Anthropic
    Create --> Google
    Create --> Azure
    
    OpenAI -->|gpt-4o-mini| API1["api.openai.com"]
    Anthropic -->|claude-sonnet-4| API2["api.anthropic.com"]
    Google -->|gemini-2.0-flash| API3["generativelanguage.googleapis.com"]
```

**Key configuration fields:**
- `model_endpoint_type`: Provider identifier (`openai`, `anthropic`, `google_ai`, `azure`)
- `model_endpoint`: Base URL for API calls
- `model`: Specific model name
- `context_window`: Maximum token limit
- `api_key`: Authentication token (from env vars or config)

Sources: [mirix/client/remote_client.py:40-100](), [mirix/server/rest_api.py:988-1023]()

### Embedding Model Configuration

Embedding generation is similarly abstracted through `EmbeddingConfig`:

```mermaid
graph LR
    EmbedConfig["EmbeddingConfig<br/>embedding_model<br/>embedding_endpoint<br/>embedding_dim"]
    
    Factory["embedding_model(config)"]
    
    OpenAIEmbed["OpenAI Embeddings<br/>text-embedding-3-small<br/>dim: 1536"]
    GoogleEmbed["Google Embeddings<br/>text-embedding-004<br/>dim: 768"]
    
    EmbedConfig --> Factory
    Factory --> OpenAIEmbed
    Factory --> GoogleEmbed
    
    OpenAIEmbed --> Vectors["Vector arrays<br/>stored in pgvector + Redis"]
    GoogleEmbed --> Vectors
```

**Embedding usage:**
- Memory items generate embeddings for semantic search
- Stored in `*_embedding` columns (pgvector type)
- Cached in Redis as part of JSON+Vector indexes
- Used for `search_method="embedding"` queries

Sources: [mirix/client/remote_client.py:56-99]()

### External Tool Integration (Composio)

MIRIX supports external tools via Composio integration:

```mermaid
graph TB
    ToolMgr["ToolManager"]
    ToolType["ToolType enum:<br/>USER_DEFINED<br/>MIRIX_CORE<br/>MIRIX_MEMORY_CORE<br/>MIRIX_EXTRA<br/>MIRIX_MCP"]
    
    Composio["COMPOSIO_TOOL_TAG_NAME<br/>'composio'"]
    Sandbox["ToolExecutionSandbox"]
    
    ToolMgr --> ToolType
    ToolMgr --> Composio
    
    ToolType -->|USER_DEFINED| Sandbox
    ToolType -->|MIRIX_EXTRA| Extras["web_search<br/>fetch_and_read_pdf"]
    ToolType -->|MIRIX_MCP| MCP["Model Context Protocol"]
```

Sources: [mirix/constants.py:25-28](), [mirix/services/tool_manager.py:1-246]()

## Multi-Tenancy and Data Isolation

### Three-Tier Hierarchy

MIRIX implements a three-level organizational hierarchy:

```mermaid
graph TB
    Org["Organization<br/>org_id<br/>DEFAULT_ORG_ID"]
    
    Org --> Client1["Client 1<br/>client_id<br/>scope: project_alpha<br/>API Keys"]
    Org --> Client2["Client 2<br/>client_id<br/>scope: project_beta<br/>API Keys"]
    
    Client1 --> User1["User 1<br/>user_id"]
    Client1 --> User2["User 2<br/>user_id"]
    
    Client2 --> User3["User 3<br/>user_id"]
    Client2 --> User4["User 4<br/>user_id"]
    
    User1 -->|Owns| Memory1["Memories<br/>filter_tags.scope: project_alpha"]
    User2 -->|Owns| Memory2["Memories<br/>filter_tags.scope: project_alpha"]
```

**Data isolation mechanisms:**
1. **Organization-level**: Hard boundary via `organization_id` in all queries
2. **Client-level**: Soft boundary via `filter_tags.scope` (e.g., project identifier)
3. **User-level**: Memories scoped to `user_id` for per-user privacy

**Filter tags structure:**
```python
filter_tags = {
    "scope": "project_alpha",  # Client-level isolation
    "expert_id": "expert-123",  # Custom dimensions
    "department": "sales"
}
```

Sources: [mirix/constants.py:9-10](), [mirix/server/rest_api.py:148-243]()

### API Key Resolution

The `inject_client_org_headers` middleware resolves API keys to client/org context:

```mermaid
graph TB
    Request["HTTP Request<br/>X-API-Key: sk-..."]
    
    Middleware["inject_client_org_headers"]
    
    Lookup["ClientManager.get_client_by_api_key()"]
    Verify{"client.status == 'active'<br/>AND<br/>!client.is_deleted"}
    
    Inject["Inject headers:<br/>X-Client-Id<br/>X-Org-Id"]
    
    Request --> Middleware
    Middleware --> Lookup
    Lookup --> Verify
    Verify -->|Yes| Inject
    Verify -->|No| Error["401/403 Error"]
    
    Inject --> NextHandler["Route handler<br/>receives client context"]
```

**Key methods:**
- `get_client_by_api_key()`: Verifies API key hash, returns `Client` object
- `get_client_and_org()`: Helper extracting IDs from headers or API key
- Middleware runs before all endpoints except public paths (`/admin/auth/*`, `/health`)

Sources: [mirix/server/rest_api.py:148-243]()

## Performance Optimizations

### Redis Cache Performance Gains

| Operation | Without Redis | With Redis | Speedup |
|-----------|---------------|------------|---------|
| Block read/write | Baseline | 40-60% faster | 1.4-1.6x |
| Message read/write | Baseline | 40-60% faster | 1.4-1.6x |
| Vector similarity search | pgvector | RediSearch | 10-40x |
| Hybrid text+vector search | PostgreSQL ts_rank + pgvector | RediSearch FT.SEARCH | 10-40x |

**Cache invalidation strategy:**
- Write operations invalidate cache immediately
- Read operations populate cache on miss (cache-aside pattern)
- TTL-based expiration via `settings.redis_ttl_default`

Sources: [mirix/server/server.py:405-416]()

### Database Connection Pooling

| Configuration | SQLite | PostgreSQL |
|---------------|--------|------------|
| `pool_size` | 20 | 20 (configurable) |
| `max_overflow` | 30 | 30 (configurable) |
| `pool_timeout` | 30s | 30s (configurable) |
| `pool_recycle` | 3600s | Variable |
| `pool_pre_ping` | True | False |

Sources: [mirix/server/server.py:320-366]()

## Summary

MIRIX's architecture achieves the following design goals:

1. **Scalability**: Dual storage (Redis + PostgreSQL) enables sub-second queries even with millions of memories
2. **Multi-tenancy**: Three-tier hierarchy (org/client/user) with filter tags for flexible data isolation
3. **Modularity**: Manager classes encapsulate business logic, enabling independent testing and evolution
4. **Provider Agnostic**: Unified LLM and embedding interfaces support multiple providers
5. **Asynchronous Processing**: Queue system decouples API responses from memory processing for high throughput
6. **Observability**: Trace system provides visibility into async operations and debugging

The system's layered architecture ensures separation of concerns while maintaining tight integration between components through well-defined interfaces (`*Manager` classes) and data contracts (Pydantic schemas).

---

