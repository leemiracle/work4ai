<!-- source: DeepWiki mcp.deepwiki.com · repo Mirix-AI/MIRIX · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/env.example](docker/env.example)
- [mirix/__init__.py](mirix/__init__.py)
- [mirix/client/__init__.py](mirix/client/__init__.py)
- [mirix/client/remote_client_terminal.py](mirix/client/remote_client_terminal.py)
- [mirix/server/rest_api_terminal.py](mirix/server/rest_api_terminal.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/start_server.py](scripts/start_server.py)

</details>



MIRIX is a multi-agent memory system designed to provide advanced, structured memory capabilities for AI applications. It functions as a pluggable memory layer that can be integrated into existing agent systems, enabling them to maintain persistent, queryable memory across six specialized memory types: Core, Episodic, Semantic, Procedural, Resource, and Knowledge.

This page provides a high-level introduction to MIRIX's architecture, deployment models, and core components. For detailed information about specific subsystems, see:
- System Architecture: [System Architecture](#3)
- Client SDK usage: [Client SDK](#4)
- REST API details: [REST API Server](#5)
- Agent system internals: [Agent System](#6)
- Memory system details: [Memory System](#7)

## What is MIRIX?

MIRIX (Multi-Agent Interactive Repository for Intelligent eXperiences) is a memory-augmented AI platform that:

- **Stores and retrieves structured memories** across multiple memory types
- **Orchestrates specialized memory agents** through a hierarchical meta-agent architecture
- **Scales with dual-storage strategy**: PostgreSQL for durability, Redis for performance (10-40x faster vector searches)
- **Supports multi-tenancy** with organization/client/user isolation
- **Integrates with multiple LLM providers**: OpenAI, Anthropic (Claude), Google (Gemini), Azure OpenAI
- **Processes memory asynchronously** through a queue-based worker system

**Sources:** [README.md:3-28](), [pyproject.toml:6-8]()

## Deployment Models

MIRIX supports three primary deployment configurations, each utilizing different client implementations and authentication mechanisms.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Cloud Deployment (Option A)"
        CloudApp["Application Code"]
        MirixClient["MirixClient<br/>(mirix.client.remote_client)"]
        CloudAPI["Hosted API<br/>app.mirix.io"]
        
        CloudApp -->|"api_key=..."| MirixClient
        MirixClient -->|"REST/HTTP<br/>X-API-Key header"| CloudAPI
    end
    
    subgraph "Local with Dashboard (Option B)"
        LocalApp["Application Code"]
        LocalClient["MirixClient<br/>(mirix.client.remote_client)"]
        LocalServer["Local Server<br/>mirix.server.rest_api<br/>localhost:8531"]
        Dashboard["React Dashboard<br/>localhost:5173"]
        
        LocalApp -->|"api_key from dashboard"| LocalClient
        LocalClient -->|"REST/HTTP<br/>X-API-Key header"| LocalServer
        Dashboard -->|"JWT auth<br/>Manage keys"| LocalServer
    end
    
    subgraph "Local Terminal Mode (Option C)"
        TermApp["Application Code"]
        TermClient["MirixTerminalClient<br/>(mirix.client.remote_client_terminal)"]
        TermServer["Local Server<br/>mirix.server.rest_api_terminal<br/>localhost:8531"]
        
        TermApp -->|"client_id/client_name"| TermClient
        TermClient -->|"REST/HTTP<br/>X-Client-Id header"| TermServer
        TermServer -->|"Bootstrap endpoint<br/>/terminal/clients"| TermClient
    end
    
    subgraph "Shared Backend Components"
        SyncServer["SyncServer<br/>(mirix.server.server.SyncServer)"]
        PostgreSQL[("PostgreSQL<br/>pgvector")]
        RedisCache[("Redis Cache<br/>RediSearch")]
        QueueMgr["QueueManager<br/>(mirix.queue.manager)"]
        
        LocalServer --> SyncServer
        TermServer --> SyncServer
        CloudAPI --> SyncServer
        
        SyncServer --> PostgreSQL
        SyncServer --> RedisCache
        SyncServer --> QueueMgr
    end
```

**Sources:** [README.md:29-94](), [mirix/__init__.py:4-14](), [mirix/client/__init__.py:1-14](), [mirix/server/rest_api_terminal.py:1-56]()

### Authentication Models

| Deployment | Client Class | Auth Method | Use Case |
|------------|-------------|-------------|----------|
| **Cloud** | `MirixClient` | API Key (X-API-Key header) | Production apps, hosted service |
| **Local + Dashboard** | `MirixClient` | API Key (created via dashboard) | Development with UI management |
| **Local Terminal** | `MirixTerminalClient` | Client ID (X-Client-Id header) | Scripts, prototyping, no auth needed |

**Sources:** [mirix/client/remote_client_terminal.py:217-326](), [mirix/server/rest_api_terminal.py:148-191]()

## Core Architecture Components

MIRIX follows a layered architecture with clear separation between client, API, server, and persistence layers.

### System Layers and Code Entities

```mermaid
graph TB
    subgraph "Client Layer"
        MirixClient["MirixClient<br/>mirix.client.remote_client"]
        MirixTermClient["MirixTerminalClient<br/>mirix.client.remote_client_terminal"]
    end
    
    subgraph "API Layer (FastAPI)"
        FastAPIApp["FastAPI app<br/>mirix.server.rest_api"]
        FastAPITermApp["FastAPI app (terminal)<br/>mirix.server.rest_api_terminal"]
        
        subgraph "API Routers"
            AgentRoutes["/agents/*<br/>create_agent, list_agents<br/>update_agent_system_prompt"]
            MemoryRoutes["/memory/*<br/>add_memory, retrieve_with_conversation<br/>retrieve_with_topic"]
            UserRoutes["/users/*<br/>create_or_get_user"]
            ToolRoutes["/tools/*"]
        end
        
        FastAPIApp --> AgentRoutes
        FastAPIApp --> MemoryRoutes
        FastAPITermApp --> AgentRoutes
        FastAPITermApp --> MemoryRoutes
    end
    
    subgraph "Server Core"
        SyncServer["SyncServer<br/>mirix.server.server.SyncServer"]
        
        subgraph "Managers"
            AgentMgr["AgentManager<br/>mirix.services.agent_manager"]
            MemMgrs["Memory Managers<br/>EpisodicMemoryManager<br/>SemanticMemoryManager<br/>ProceduralMemoryManager<br/>ResourceMemoryManager<br/>KnowledgeMemoryManager"]
            BlockMgr["BlockManager<br/>mirix.services.block_manager"]
            QueueMgr["QueueManager<br/>mirix.queue.manager"]
        end
        
        SyncServer --> AgentMgr
        SyncServer --> MemMgrs
        SyncServer --> BlockMgr
        SyncServer --> QueueMgr
    end
    
    subgraph "Agent Execution"
        MetaAgent["Meta Memory Agent<br/>AgentType.meta_memory_agent"]
        SubAgents["Specialized Agents<br/>core_memory_agent<br/>episodic_memory_agent<br/>semantic_memory_agent<br/>procedural_memory_agent<br/>resource_memory_agent<br/>knowledge_memory_agent"]
        
        MetaAgent --> SubAgents
    end
    
    subgraph "Data Layer"
        PGORM["SQLAlchemy ORM<br/>mirix.orm.*"]
        RedisClient["Redis Client<br/>mirix.services.redis_manager"]
        
        subgraph "ORM Models"
            AgentStateORM["AgentState<br/>mirix.orm.agent"]
            EpisodicORM["EpisodicEvent<br/>mirix.orm.episodic_memory"]
            SemanticORM["SemanticMemoryItem<br/>mirix.orm.semantic_memory"]
            MessageORM["Message<br/>mirix.orm.message"]
        end
        
        PGORM --> AgentStateORM
        PGORM --> EpisodicORM
        PGORM --> SemanticORM
        PGORM --> MessageORM
    end
    
    MirixClient -->|"HTTP POST/GET"| FastAPIApp
    MirixTermClient -->|"HTTP POST/GET"| FastAPITermApp
    
    AgentRoutes --> SyncServer
    MemoryRoutes --> SyncServer
    UserRoutes --> SyncServer
    
    AgentMgr --> MetaAgent
    MemMgrs --> PGORM
    MemMgrs --> RedisClient
    
    QueueMgr --> MetaAgent
```

**Sources:** [mirix/__init__.py:1-36](), [mirix/server/rest_api_terminal.py:58-68](), [mirix/server/server.py](), [mirix/services/agent_manager.py](), [mirix/queue/manager.py]()

## Multi-Tenancy Model

MIRIX implements a three-tier multi-tenancy hierarchy that provides data isolation at multiple levels.

### Tenant Hierarchy

```mermaid
graph TB
    Org["Organization<br/>organization_id<br/>(mirix.schemas.organization.Organization)"]
    
    Org --> Client1["Client 1<br/>client_id, scope<br/>(mirix.schemas.client.Client)"]
    Org --> Client2["Client 2<br/>client_id, scope"]
    
    Client1 --> User1["User 1<br/>user_id<br/>(mirix.schemas.user.User)"]
    Client1 --> User2["User 2<br/>user_id"]
    Client2 --> User3["User 3<br/>user_id"]
    
    User1 --> Mem1["Memories<br/>filter_tags.scope<br/>episodic_memory<br/>semantic_memory<br/>etc."]
    User2 --> Mem2["Memories<br/>filter_tags.scope"]
    User3 --> Mem3["Memories<br/>filter_tags.scope"]
    
    subgraph "Database Filtering"
        Query["Query: SELECT * FROM episodic_memory<br/>WHERE organization_id = ?<br/>AND filter_tags->>'scope' = ?<br/>AND user_id = ?<br/>AND is_deleted = false"]
    end
    
    Mem1 -.applies.-> Query
    Mem2 -.applies.-> Query
    Mem3 -.applies.-> Query
```

**Isolation Levels:**

1. **Organization**: Top-level boundary, hard filter in all queries via `organization_id`
2. **Client (Tenant Application)**: Identified by `client_id`, soft boundary via `filter_tags.scope`
3. **User**: Individual end-users within a client, scoped by `user_id`

**Database Implementation:**
- All memory tables include `organization_id`, `user_id`, and `filter_tags` (JSONB) columns
- `filter_tags.scope` typically contains the client's scope identifier
- Queries automatically filter by these three dimensions plus `is_deleted=false`

**Sources:** [mirix/server/rest_api_terminal.py:198-230](), [mirix/schemas/organization.py](), [mirix/schemas/client.py](), [mirix/schemas/user.py]()

## Memory Processing Flow

MIRIX processes memory additions asynchronously to decouple API response time from LLM-based memory extraction.

### Add Memory Request Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "MirixClient<br/>or MirixTerminalClient"
    participant API as "FastAPI<br/>/memory/add"
    participant Queue as "QueueManager<br/>put_messages()"
    participant Trace as "MemoryQueueTraceManager"
    participant Worker as "QueueWorker"
    participant Meta as "Meta Agent<br/>(meta_memory_agent)"
    participant Sub as "Sub-Agents<br/>(episodic_memory_agent, etc.)"
    participant DB as "PostgreSQL + Redis"
    
    App->>Client: client.add(user_id, messages)
    Client->>API: POST /memory/add<br/>{meta_agent_id, messages, user_id}
    
    API->>Trace: create_trace(status='queued')
    Trace->>DB: INSERT memory_queue_traces
    Trace-->>API: trace_id
    
    API->>Queue: put_messages(actor, messages)
    Queue->>Queue: Enqueue to MemoryQueue
    Queue-->>API: Success
    
    API-->>Client: 202 Accepted {trace_id, status: 'queued'}
    Client-->>App: Response
    
    Note over Worker,Sub: Asynchronous Processing
    
    Worker->>Queue: Consume message
    Worker->>Trace: mark_started(trace_id)
    
    Worker->>Meta: step(messages, filter_tags)
    Meta->>Meta: Analyze conversation<br/>Determine memory types
    Meta->>Sub: trigger_memory_update(types)
    
    par Parallel Extraction
        Sub->>Sub: Extract episodic events
        Sub->>Sub: Extract semantic concepts
        Sub->>Sub: Extract procedures
    end
    
    Sub->>DB: INSERT episodic_memory, semantic_memory, etc.
    Sub->>DB: Cache in Redis
    
    Sub-->>Meta: Completion
    Meta->>Trace: mark_completed(status='completed')
    Trace->>DB: UPDATE memory_queue_traces
```

**Key Components:**
- **Queue Manager** (`mirix.queue.manager.QueueManager`): Manages message queues and worker threads
- **Memory Queue** (`mirix.queue.memory_queue.MemoryQueue`): In-memory or partitioned queue implementation
- **Queue Worker** (`mirix.queue.worker.QueueWorker`): Consumes messages and triggers agent processing
- **Trace Manager** (`mirix.services.memory_queue_trace_manager.MemoryQueueTraceManager`): Tracks job status

**Sources:** [mirix/server/rest_api_terminal.py:1998-2012](), [mirix/queue/manager.py](), [mirix/queue/queue_util.py:48-120](), [mirix/services/memory_queue_trace_manager.py]()

## Data Persistence Strategy

MIRIX employs a dual-storage architecture to optimize for both speed and durability.

### Storage Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        MemMgr["Memory Managers<br/>EpisodicMemoryManager<br/>SemanticMemoryManager<br/>etc."]
    end
    
    subgraph "Cache Layer (Performance)"
        RedisMgr["RedisManager<br/>mirix.services.redis_manager"]
        
        subgraph "Redis Indexes"
            HashIdx["Hash Indexes<br/>idx:blocks<br/>idx:messages<br/>idx:agents<br/>40-60% faster"]
            VectorIdx["JSON+Vector Indexes<br/>idx:episodic_memory<br/>idx:semantic_memory<br/>idx:procedural_memory<br/>10-40x faster search"]
        end
        
        RedisMgr --> HashIdx
        RedisMgr --> VectorIdx
    end
    
    subgraph "Persistence Layer (Durability)"
        SQLA["SQLAlchemy Engine<br/>mirix.orm.sqlalchemy_base"]
        
        subgraph "PostgreSQL Tables"
            AgentTable["agents table<br/>AgentState ORM"]
            EpisTable["episodic_memory table<br/>EpisodicEvent ORM<br/>summary_embedding vector<br/>details_embedding vector"]
            SemTable["semantic_memory table<br/>SemanticMemoryItem ORM<br/>name/summary/details vectors"]
            MsgTable["messages table<br/>Message ORM"]
        end
        
        SQLA --> AgentTable
        SQLA --> EpisTable
        SQLA --> SemTable
        SQLA --> MsgTable
    end
    
    MemMgr -->|"Read: check cache"| RedisMgr
    RedisMgr -.->|"Cache miss"| MemMgr
    MemMgr -->|"Read: fallback to DB"| SQLA
    
    MemMgr -->|"Write: persist"| SQLA
    MemMgr -->|"Write: populate cache"| RedisMgr
    
    SQLA -->|"Source of truth"| MemMgr
```

**Performance Characteristics:**

| Operation | PostgreSQL | Redis Cache | Speedup |
|-----------|------------|-------------|---------|
| Block operations | Baseline | 40-60% faster | 1.4-1.6x |
| Vector similarity search | pgvector | RediSearch KNN | 10-40x |
| Full-text search | ts_rank_cd | RediSearch | 5-20x |

**Cache Strategy:**
- **Cache-aside pattern**: Read-through on miss, write-through on update
- **TTL-based expiration**: Configurable via `settings.redis_ttl_default`
- **Automatic invalidation**: Updates to PostgreSQL trigger cache refresh

**Sources:** [mirix/services/redis_manager.py](), [mirix/services/episodic_memory_manager.py](), [mirix/services/semantic_memory_manager.py](), [mirix/orm/sqlalchemy_base.py]()

## Agent System Overview

MIRIX implements a hierarchical agent architecture where a meta-agent orchestrates specialized memory agents.

### Agent Hierarchy

```mermaid
graph TB
    Meta["Meta Memory Agent<br/>AgentType.meta_memory_agent<br/>mirix.schemas.agent.AgentType"]
    
    Meta --> Core["Core Memory Agent<br/>core_memory_agent<br/>Manages persona/human blocks"]
    Meta --> Epi["Episodic Memory Agent<br/>episodic_memory_agent<br/>Event tracking & temporal"]
    Meta --> Sem["Semantic Memory Agent<br/>semantic_memory_agent<br/>Concept & fact storage"]
    Meta --> Proc["Procedural Memory Agent<br/>procedural_memory_agent<br/>Step-by-step processes"]
    Meta --> Res["Resource Memory Agent<br/>resource_memory_agent<br/>Document storage"]
    Meta --> Know["Knowledge Memory Agent<br/>knowledge_memory_agent<br/>Secret storage (encrypted)"]
    Meta --> Reflex["Reflexion Agent<br/>reflexion_agent<br/>Memory consolidation"]
    Meta --> Back["Background Agent<br/>background_agent<br/>Async tasks"]
    
    subgraph "Tool Execution"
        Meta -->|"Routes to"| ToolMgr["ToolManager<br/>mirix.services.tool_manager"]
        
        ToolMgr --> CoreTools["MIRIX_CORE Tools<br/>send_message<br/>search_in_memory<br/>finish_memory_update"]
        ToolMgr --> MemTools["MIRIX_MEMORY_CORE Tools<br/>episodic_memory_insert<br/>semantic_memory_insert<br/>trigger_memory_update"]
        ToolMgr --> UserTools["USER_DEFINED Tools<br/>Custom functions<br/>ToolExecutionSandbox"]
    end
    
    Core -.->|"parent_id"| Meta
    Epi -.->|"parent_id"| Meta
    Sem -.->|"parent_id"| Meta
```

**Agent Configuration:**
- Created via `POST /agents/meta/initialize` endpoint
- System prompts loaded from `mirix/prompts/system/base/*.txt`
- Each sub-agent inherits `llm_config` and `embedding_config` from meta-agent
- Agent relationships stored in `agents.parent_id` column

**Sources:** [mirix/schemas/agent.py](), [mirix/services/agent_manager.py](), [mirix/services/tool_manager.py](), [mirix/server/rest_api_terminal.py:1816-1996]()

## Memory Retrieval Architecture

MIRIX supports multiple retrieval strategies optimized for different query patterns.

### Retrieval Methods and Code Flow

```mermaid
graph TB
    Client["Client Application"]
    
    Client -->|"retrieve_with_conversation()"| ConvAPI["POST /memory/retrieve/conversation<br/>mirix.server.rest_api_terminal"]
    Client -->|"retrieve_with_topic()"| TopicAPI["POST /memory/retrieve/topic<br/>mirix.server.rest_api_terminal"]
    
    ConvAPI --> Extract["extract_topics_and_temporal_info()<br/>Uses LLM to extract:<br/>- Topics<br/>- Temporal expressions"]
    TopicAPI --> Strategy["Search Strategy Selection"]
    
    Extract --> Strategy
    
    Strategy -->|"method='embedding'"| EmbedSearch["Vector Similarity Search<br/>embedding_model().get_text_embedding()"]
    Strategy -->|"method='bm25'"| BM25Search["BM25 Full-Text Search<br/>PostgreSQL ts_rank_cd"]
    Strategy -->|"method='string_match'"| StringSearch["String Match<br/>PostgreSQL ILIKE"]
    
    EmbedSearch --> CacheCheck{"Redis Cache Hit?"}
    BM25Search --> CacheCheck
    StringSearch --> CacheCheck
    
    CacheCheck -->|"Hit"| RedisQuery["RediSearch<br/>search_text() or search_vector()<br/>10-40x faster"]
    CacheCheck -->|"Miss"| PGQuery["PostgreSQL<br/>pgvector <=> for embeddings<br/>ts_rank_cd for full-text"]
    
    RedisQuery --> Aggregate["Aggregate Results<br/>Group by memory type<br/>Apply decay filters<br/>Limit per type"]
    PGQuery --> Aggregate
    
    subgraph "Memory Types Retrieved"
        Aggregate --> CoreMem["Core Memory<br/>Always retrieved first"]
        Aggregate --> EpiMem["Episodic Memory<br/>occurred_at filtering"]
        Aggregate --> SemMem["Semantic Memory"]
        Aggregate --> ProcMem["Procedural Memory"]
        Aggregate --> ResMem["Resource Memory"]
        Aggregate --> KnowMem["Knowledge Memory<br/>Sensitivity filtering"]
    end
    
    CoreMem --> Format["Format for LLM Context<br/>Core memory first<br/>Chronological order<br/>Include IDs + summaries"]
    EpiMem --> Format
    SemMem --> Format
```

**Temporal Parsing:**
- Natural language expressions like "last week", "yesterday" are converted to date ranges
- Implemented in topic extraction with LLM function calling
- Filters episodic memories by `occurred_at` timestamp

**Memory Decay:**
- `fade_after_days`: Memories older than this are deprioritized in retrieval
- `expire_after_days`: Memories older than this are excluded from retrieval
- Configured in `MemoryDecayConfig` during agent initialization

**Sources:** [mirix/server/rest_api_terminal.py:261-387](), [mirix/services/episodic_memory_manager.py](), [mirix/services/semantic_memory_manager.py](), [mirix/topic_extraction.py]()

## LLM Provider Integration

MIRIX supports multiple LLM providers through a unified client interface.

### Provider Architecture

```mermaid
graph TB
    subgraph "Configuration"
        LLMConfig["LLMConfig<br/>mirix.schemas.llm_config<br/>model, model_endpoint<br/>model_endpoint_type<br/>context_window"]
        EmbedConfig["EmbeddingConfig<br/>mirix.schemas.embedding_config<br/>embedding_model<br/>embedding_endpoint<br/>embedding_endpoint_type"]
    end
    
    subgraph "Client Layer"
        LLMClient["LLMClient.create()<br/>mirix.llm_api.llm_client"]
        EmbedClient["embedding_model()<br/>mirix.embeddings"]
    end
    
    LLMConfig --> LLMClient
    EmbedConfig --> EmbedClient
    
    LLMClient -->|"endpoint_type='openai'"| OpenAI["OpenAIClient<br/>mirix.llm_api.openai_client<br/>gpt-4o-mini, gpt-4o"]
    LLMClient -->|"endpoint_type='anthropic'"| Claude["AnthropicClient<br/>claude-sonnet-4"]
    LLMClient -->|"endpoint_type='google_ai'"| Gemini["GoogleAIClient<br/>gemini-2.0-flash"]
    LLMClient -->|"endpoint_type='azure'"| Azure["AzureClient<br/>Azure OpenAI"]
    
    EmbedClient -->|"endpoint_type='openai'"| OpenAIEmbed["OpenAI Embeddings<br/>text-embedding-3-small"]
    EmbedClient -->|"endpoint_type='google_ai'"| GeminiEmbed["Google Embeddings<br/>text-embedding-004"]
    
    subgraph "Usage Tracking"
        OpenAI --> Usage["Usage Statistics<br/>mirix.schemas.usage<br/>Token counting<br/>Cost calculation"]
        Claude --> Usage
        Gemini --> Usage
    end
    
    subgraph "Credit System"
        Usage --> Credits["ClientManager.deduct_credits()<br/>mirix.services.client_manager<br/>1 credit = $1"]
    end
```

**Provider Configuration Locations:**
- YAML configs: `mirix/configs/examples/mirix_*.yaml` (for local development)
- Runtime configs: Passed to `client.initialize_meta_agent(provider="openai")`
- Environment variables: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, etc.

**Pricing and Credits:**
- Token-based pricing defined in `mirix/pricing.py`
- Clients start with 10.0 credits (configurable)
- Usage tracked per LLM call and deducted from client credits

**Sources:** [mirix/llm_api/llm_client.py](), [mirix/schemas/llm_config.py](), [mirix/schemas/embedding_config.py](), [mirix/client/remote_client_terminal.py:40-174](), [mirix/services/client_manager.py]()

## Key Configuration Files

MIRIX configuration is distributed across multiple files and mechanisms:

| Configuration Type | Location | Purpose |
|-------------------|----------|---------|
| **Application Settings** | `mirix/settings.py` | Server ports, database URLs, Redis config, queue workers |
| **Model Settings** | `mirix/model_settings.py` | Default LLM models, embedding models, Ollama base URL |
| **Provider Examples** | `mirix/configs/examples/mirix_*.yaml` | Sample configurations for different LLM providers |
| **System Prompts** | `mirix/prompts/system/base/*.txt` | System prompts for each specialized agent |
| **Environment Variables** | `docker/env.example` | API keys, Redis settings, log levels |
| **Pricing Data** | `mirix/pricing.py` | Token pricing for different LLM models |

**Runtime Configuration Priority:**
1. Explicit parameters passed to `client.initialize_meta_agent(config={...})`
2. Environment variables (e.g., `OPENAI_API_KEY`, `MIRIX_API_URL`)
3. Default values from settings files

**Sources:** [mirix/settings.py](), [mirix/model_settings.py](), [docker/env.example:1-51](), [mirix/client/remote_client_terminal.py:103-174]()

## Package Structure

MIRIX is structured as a monorepo with both client and server components:

```
mirix/
├── __init__.py                          # Package entry point, exports MirixClient
├── client/                              # Client SDK implementations
│   ├── remote_client.py                 # MirixClient (API key auth)
│   └── remote_client_terminal.py        # MirixTerminalClient (client_id auth)
├── server/                              # FastAPI server implementations
│   ├── rest_api.py                      # Dashboard-enabled API (JWT + API keys)
│   ├── rest_api_terminal.py             # Terminal-only API (client_id auth)
│   └── server.py                        # SyncServer core logic
├── services/                            # Business logic managers
│   ├── agent_manager.py                 # Agent CRUD and lifecycle
│   ├── episodic_memory_manager.py       # Episodic memory operations
│   ├── semantic_memory_manager.py       # Semantic memory operations
│   ├── redis_manager.py                 # Redis caching layer
│   └── ...
├── orm/                                 # SQLAlchemy ORM models
│   ├── agent.py                         # AgentState ORM
│   ├── episodic_memory.py               # EpisodicEvent ORM
│   ├── semantic_memory.py               # SemanticMemoryItem ORM
│   └── ...
├── schemas/                             # Pydantic schemas
│   ├── agent.py                         # AgentState, CreateAgent
│   ├── llm_config.py                    # LLMConfig
│   ├── embedding_config.py              # EmbeddingConfig
│   └── ...
├── queue/                               # Asynchronous processing
│   ├── manager.py                       # QueueManager
│   ├── memory_queue.py                  # MemoryQueue implementation
│   ├── worker.py                        # QueueWorker threads
│   └── queue_util.py                    # put_messages() helper
├── llm_api/                             # LLM client integrations
│   ├── llm_client.py                    # LLMClient factory
│   ├── openai_client.py                 # OpenAI implementation
│   └── ...
└── prompts/                             # System prompt templates
    └── system/base/*.txt                # Agent-specific prompts
```

**Installation:**
- Client-only: `pip install mirix==0.1.6` (from PyPI)
- Full development: `pip install -r requirements.txt` (from repository)

**Sources:** [pyproject.toml:1-180](), [requirements.txt:1-57](), [mirix/__init__.py:1-36]()

## Getting Started

To begin using MIRIX, choose a deployment model and follow the quick start:

**Cloud Deployment (Simplest):**
```python
from mirix import MirixClient

client = MirixClient(api_key="your_api_key_here")
client.initialize_meta_agent(provider="openai")

client.add(
    user_id="demo-user",
    messages=[
        {"role": "user", "content": [{"type": "text", "text": "The moon now has a president."}]},
        {"role": "assistant", "content": [{"type": "text", "text": "Noted."}]},
    ],
)

memories = client.retrieve_with_conversation(
    user_id="demo-user",
    messages=[{"role": "user", "content": [{"type": "text", "text": "What did we discuss?"}]}],
    limit=5,
)
```

**Local Development:**
```bash
# Terminal 1: Start server
python scripts/start_server.py --allow-terminal-user-creation

# Terminal 2: Use client
python
>>> from mirix import MirixTerminalClient
>>> client = MirixTerminalClient(client_name="demo-client")
>>> client.initialize_meta_agent(provider="openai")
```

For detailed setup instructions, see [Getting Started](#2).

**Sources:** [README.md:29-168](), [scripts/start_server.py:1-150](), [mirix/client/remote_client_terminal.py:217-373]()

---

