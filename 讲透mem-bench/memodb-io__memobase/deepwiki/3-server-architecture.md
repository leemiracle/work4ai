<!-- source: DeepWiki mcp.deepwiki.com · repo memodb-io/memobase · page 3 Server Architecture · fetched 2026-11-18 -->

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/api.py](src/server/api/api.py)
- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/controllers/modal/chat/__init__.py](src/server/api/memobase_server/controllers/modal/chat/__init__.py)
- [src/server/api/memobase_server/controllers/modal/chat/extract.py](src/server/api/memobase_server/controllers/modal/chat/extract.py)
- [src/server/api/memobase_server/controllers/modal/chat/merge.py](src/server/api/memobase_server/controllers/modal/chat/merge.py)
- [src/server/api/memobase_server/controllers/modal/chat/organize.py](src/server/api/memobase_server/controllers/modal/chat/organize.py)
- [src/server/api/memobase_server/controllers/modal/chat/summary.py](src/server/api/memobase_server/controllers/modal/chat/summary.py)
- [src/server/api/memobase_server/controllers/modal/chat/types.py](src/server/api/memobase_server/controllers/modal/chat/types.py)
- [src/server/api/memobase_server/controllers/profile.py](src/server/api/memobase_server/controllers/profile.py)
- [src/server/api/memobase_server/env.py](src/server/api/memobase_server/env.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/models/response.py](src/server/api/memobase_server/models/response.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/api/tests/test_api.py](src/server/api/tests/test_api.py)

</details>



This document provides an overview of the Memobase server architecture, including the FastAPI application structure, request processing flow, and core subsystem components. It describes how the server components interact and the role of each major architectural element.

For detailed information about specific subsystems, see:
- [FastAPI Application and Routes](#3.1) — Document the FastAPI app structure, all API endpoints, middleware, and request/response flow
- [Configuration System](#3.2) — Explain the config.yaml structure, environment variables, and configuration loading
- [Buffer System and Async Processing](#3.3) — Detail the buffering mechanism, Redis queue system, and background worker architecture
- [Memory Processing Pipeline](#3.4) — Explain the blob-to-profile-to-event processing flow with all LLM stages
- [LLM Integration](#3.5) — Document LLM provider abstraction, llm_complete function, billing, and telemetry
- [Profile Management](#3.6) — Explain profile structure (topic/subtopic), caching, truncation, and CRUD operations
- [Event Management](#3.7) — Document event storage, tagging, semantic search, and gist generation
- [Context Generation](#3.8) — Explain how user context is assembled from profiles and events with token budgeting
- [Database and Storage](#3.9) — Document database schema, models, pgvector integration, and Redis usage
- [Authentication and Middleware](#3.10) — Explain authentication, CORS, telemetry middleware, and request validation
- [Embedding Service Integration](#3.11) — Document embedding providers (OpenAI, Jina, Ollama, LM Studio) and vector storage

---

## High-Level Architecture

The server follows a layered architecture with clear separation between API, controller, and storage layers. The system is built on FastAPI and uses PostgreSQL with `pgvector` for storage and Redis for caching and async task queuing.

**System Layers Diagram**

```mermaid
graph TB
    subgraph "API Layer"
        FastAPIApp["FastAPI Application<br/>(api.py)"]
        Router["APIRouter<br/>(/api/v1)"]
        Middleware["Middleware Stack"]
    end
    
    subgraph "Middleware Stack"
        AuthMiddleware["AuthMiddleware"]
        GlobalWrapper["global_wrapper_middleware"]
        CORS["CORSMiddleware"]
        Telemetry["FastAPIInstrumentor"]
    end
    
    subgraph "Controller Layer"
        BlobCtrl["blob controller<br/>(api_layer.blob)"]
        BufferCtrl["buffer controller<br/>(api_layer.buffer)"]
        ProfileCtrl["profile controller<br/>(api_layer.profile)"]
        EventCtrl["event controller<br/>(api_layer.event)"]
        ModalCtrl["modal.chat.process_blobs"]
    end
    
    subgraph "Processing Layer"
        BufferMgmt["Buffer Management<br/>(controllers/buffer.py)"]
        BgWorker["Background Worker<br/>(controllers/buffer_background.py)"]
        ChatPipeline["Chat Processing Pipeline<br/>(controllers/modal/chat/__init__.py)"]
    end
    
    subgraph "LLM Integration"
        LLMComplete["llm_complete<br/>(llms/__init__.py)"]
        Factories["FACTORIES dict<br/>openai, doubao_cache"]
    end
    
    subgraph "Storage Layer"
        DBSession["Session<br/>(connectors.py)"]
        RedisClient["get_redis_client<br/>(connectors.py)"]
        Models["SQLAlchemy Models<br/>(models.database)"]
    end
    
    subgraph "External Dependencies"
        Postgres["PostgreSQL<br/>DB_ENGINE"]
        Redis["Redis<br/>REDIS_POOL"]
        LLMAPIs["LLM APIs<br/>(OpenAI, Doubao)"]
        EmbedAPIs["Embedding APIs"]
    end
    
    FastAPIApp --> Router
    FastAPIApp --> Middleware
    Router --> BlobCtrl
    Router --> BufferCtrl
    Router --> ProfileCtrl
    Router --> EventCtrl
    
    BlobCtrl --> BufferMgmt
    BufferCtrl --> BufferMgmt
    BufferMgmt --> BgWorker
    BgWorker --> ChatPipeline
    ChatPipeline --> ModalCtrl
    
    ProfileCtrl --> Models
    EventCtrl --> Models
    ModalCtrl --> LLMComplete
    LLMComplete --> Factories
    
    Models --> DBSession
    ProfileCtrl --> RedisClient
    BufferMgmt --> RedisClient
    
    DBSession --> Postgres
    RedisClient --> Redis
    Factories --> LLMAPIs
    Factories --> EmbedAPIs
```

**Sources:** [src/server/api/api.py:31-250](), [src/server/api/memobase_server/controllers/modal/chat/__init__.py:38-118](), [src/server/api/memobase_server/models/database.py:1-42]()

---

## FastAPI Application Initialization

The server initializes through a lifecycle management pattern using FastAPI's lifespan context manager. The initialization sequence ensures all dependencies are available before accepting requests.

**Initialization Sequence**

```mermaid
graph TB
    Start["Application Start"]
    Lifespan["@asynccontextmanager<br/>lifespan(app)"]
    InitRedis["init_redis_pool()"]
    CheckEmbed["check_embedding_sanity()"]
    CheckLLM["llm_sanity_check()"]
    LogStart["LOG.info('Start Memobase...')"]
    Yield["yield"]
    Shutdown["await close_connection()"]
    
    Start --> Lifespan
    Lifespan --> InitRedis
    InitRedis --> CheckEmbed
    CheckEmbed --> CheckLLM
    CheckLLM --> LogStart
    LogStart --> Yield
    Yield --> Shutdown
    
    subgraph "App Configuration"
        LoadConfig["Config.load_config()"]
        EnvVars["Environment Variables"]
        ConfigYAML["config.yaml"]
    end
    
    LoadConfig --> ConfigYAML
    LoadConfig --> EnvVars
```

**Sources:** [src/server/api/api.py:21-33](), [src/server/api/memobase_server/env.py:175-191](), [src/server/api/memobase_server/api_layer/chore.py:1-20]()

### Application Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `FastAPI()` | [src/server/api/api.py:31]() | Main application instance with lifespan management |
| `APIRouter(prefix="/api/v1")` | [src/server/api/api.py:88]() | API route namespace |
| `lifespan` | [src/server/api/api.py:21-29]() | Async context manager for startup/shutdown logic |
| `CONFIG` | [src/server/api/memobase_server/env.py:175]() | Global configuration singleton loaded via `Config.load_config()` |
| `NO_AUTH` | [src/server/api/api.py:51]() | Set of routes that bypass authentication |

**Sources:** [src/server/api/api.py:21-88](), [src/server/api/memobase_server/env.py:175-191]()

---

## Request Processing Flow

Each API request flows through multiple layers before reaching storage. The system uses a `Promise` pattern for async error handling and result propagation.

**API Request Flow Diagram**

```mermaid
sequenceDiagram
    participant Client
    participant Router as "APIRouter"
    participant Ctrl as "Controller<br/>(api_layer.blob)"
    participant Buffer as "buffer.insert_blob_to_buffer"
    participant Detect as "buffer.detect_buffer_full_or_not"
    participant BgWorker as "Background Task"
    
    Client->>Router: POST /blobs/insert/{user_id}
    Router->>Ctrl: insert_blob()
    Ctrl->>Buffer: insert_blob_to_buffer()
    Buffer-->>Ctrl: Promise.resolve(IdData)
    
    Ctrl->>Detect: detect_buffer_full_or_not()
    
    alt Buffer Full
        Detect->>BgWorker: asyncio.create_task(flush_buffer_by_ids_in_background)
    end
    
    Ctrl-->>Router: BaseResponse(errno=0)
    Router-->>Client: JSON Response
```

**Sources:** [src/server/api/api.py:170-173](), [src/server/api/memobase_server/controllers/modal/chat/__init__.py:38-40](), [src/server/api/memobase_server/models/response.py:251-255]()

### Promise Pattern

Controllers use the `Promise` class defined in `models/utils.py` for consistent error handling. All controller functions return `Promise[T]` which can be checked with `.ok()` and unwrapped with `.data()`. Failed promises contain an error code from the `CODE` IntEnum.

**Sources:** [src/server/api/memobase_server/models/utils.py:1-50](), [src/server/api/memobase_server/models/response.py:12-32]()

---

## Memory Processing Pipeline

The core logic of Memobase lies in the transformation of raw data (blobs) into structured memory (profiles and events). This pipeline is orchestrated by `process_blobs`.

**Pipeline Orchestration Diagram**

```mermaid
graph TB
    Start["process_blobs()"]
    Truncate["truncate_chat_blobs()"]
    Summary["entry_chat_summary()"]
    
    subgraph "Parallel Processing"
        ProfileFlow["process_profile_res()"]
        EventFlow["process_event_res()"]
    end
    
    Extract["extract_topics()"]
    Merge["merge_or_valid_new_memos()"]
    Organize["organize_profiles()"]
    ReSummary["re_summary()"]
    
    Tag["tag_event()"]
    
    DBUpdate["handle_user_profile_db()"]
    EventUpdate["handle_session_event()"]
    
    Start --> Truncate
    Truncate --> Summary
    Summary --> ProfileFlow
    Summary --> EventFlow
    
    ProfileFlow --> Extract
    Extract --> Merge
    Merge --> Organize
    Organize --> ReSummary
    
    EventFlow --> Tag
    
    ReSummary --> DBUpdate
    Tag --> EventUpdate
```

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/__init__.py:38-118](), [src/server/api/memobase_server/controllers/modal/chat/extract.py:26-32](), [src/server/api/memobase_server/controllers/modal/chat/merge.py:15-23]()

### Key Pipeline Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `extract_topics` | [extract.py:26]() | Uses LLM to extract facts from the summarized user interaction |
| `merge_or_valid_new_memos` | [merge.py:15]() | Compares extracted facts with existing profiles to decide on ADD/UPDATE/ABORT |
| `organize_profiles` | [organize.py:12]() | Triggers when a topic has too many sub-topics to keep context manageable |
| `re_summary` | [summary.py:1-20]() | Re-summarizes profile content if it exceeds token limits |
| `tag_event` | [event_summary.py:1-20]() | Extracts metadata and tags for the specific interaction event |

**Sources:** [src/server/api/memobase_server/controllers/modal/chat/extract.py:26-114](), [src/server/api/memobase_server/controllers/modal/chat/merge.py:15-184](), [src/server/api/memobase_server/controllers/modal/chat/organize.py:12-58]()

---

## Database and Storage Architecture

Memobase uses SQLAlchemy ORM for structured data and Redis for caching and transient state management.

**Primary Database Models:**

- `UserProfile`: Stores the long-term memory facts, categorized by `topic` and `sub_topic` [models/database.py:440-480]().
- `UserEvent`: Stores the history of interactions and the `profile_delta` resulting from them [models/database.py:530-570]().
- `GeneralBlob`: Stores raw input data before it is processed [models/database.py:350-390]().
- `BufferZone`: Manages the state of blobs waiting to be flushed [models/database.py:395-435]().

**Redis Usage:**

- **Profile Cache**: `get_user_profiles` attempts to fetch from Redis using key `user_profiles::{project_id}::{user_id}` before falling back to DB [controllers/profile.py:75-117]().
- **Async Queue**: Redis lists are used to queue buffer IDs for the background worker [controllers/buffer_background.py:40-99]().

**Sources:** [src/server/api/memobase_server/models/database.py:350-570](), [src/server/api/memobase_server/controllers/profile.py:75-117]()

---

## Configuration System

The configuration is managed by the `Config` dataclass, which supports loading from `config.yaml` and environment variable overrides.

- **Precedence**: `Environment Variables` > `config.yaml` > `Dataclass Defaults`.
- **Environment Variable Pattern**: `MEMOBASE_{FIELD_NAME_UPPER}` [env.py:144]().
- **Validation**: Uses `typeguard.check_type` to ensure overrides match expected types [env.py:153]().

**Sources:** [src/server/api/memobase_server/env.py:74-226]()

---

