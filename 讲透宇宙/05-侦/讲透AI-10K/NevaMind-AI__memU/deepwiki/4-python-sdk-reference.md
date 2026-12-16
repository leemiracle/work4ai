<!-- source: DeepWiki mcp.deepwiki.com · repo NevaMind-AI/memU · page 4 Python SDK Reference · fetched 2026-11-19 -->

# Python SDK Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/memorize.py](src/memu/app/memorize.py)
- [src/memu/app/retrieve.py](src/memu/app/retrieve.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)
- [src/memu/llm/openai_sdk.py](src/memu/llm/openai_sdk.py)
- [src/memu/llm/wrapper.py](src/memu/llm/wrapper.py)

</details>



This document provides comprehensive API documentation for the memU Python SDK. It covers the `MemoryService` class—the primary interface for interacting with memU's memory system—along with its configuration models, data structures, and extension mechanisms.

**Scope:** This page documents the public API surface for Python applications. For REST API usage, see [REST API Reference](#5). For deployment configuration via environment variables, see [Server Deployment](#6).

---

## MemoryService Class

The `MemoryService` class ([src/memu/app/service.py:49-427]()) is the central entry point for all memory operations. It orchestrates the memorize and retrieve pipelines, manages LLM client connections, and provides CRUD operations for memory management.

### Class Architecture

```mermaid
graph TB
    MS["MemoryService"]
    
    subgraph "Mixin Composition"
        MEMO["MemorizeMixin"]
        RETR["RetrieveMixin"]
        CRUD["CRUDMixin"]
    end
    
    subgraph "Core Dependencies"
        DB["Database<br/>(build_database factory)"]
        FS["LocalFS<br/>(blob_config.resources_dir)"]
        WFR["WorkflowRunner<br/>(resolve_workflow_runner)"]
        PM["PipelineManager<br/>(_pipelines)"]
    end
    
    subgraph "LLM Infrastructure"
        LLC["_llm_clients<br/>(lazy cache dict)"]
        LLI["LLMInterceptorRegistry<br/>(_llm_interceptors)"]
        WFI["WorkflowInterceptorRegistry<br/>(_workflow_interceptors)"]
    end
    
    subgraph "Configuration State"
        LLP["llm_profiles: LLMProfilesConfig"]
        DBC["database_config: DatabaseConfig"]
        MEC["memorize_config: MemorizeConfig"]
        REC["retrieve_config: RetrieveConfig"]
        BLC["blob_config: BlobConfig"]
        USC["user_config: UserConfig"]
    end
    
    MS --> MEMO
    MS --> RETR
    MS --> CRUD
    
    MS --> DB
    MS --> FS
    MS --> WFR
    MS --> PM
    
    MS --> LLC
    MS --> LLI
    MS --> WFI
    
    MS --> LLP
    MS --> DBC
    MS --> MEC
    MS --> REC
    MS --> BLC
    MS --> USC
```

**Sources:** [src/memu/app/service.py:49-95]()

### Initialization

The constructor accepts configuration dictionaries or Pydantic model instances for all subsystems:

| Parameter | Type | Description |
|-----------|------|-------------|
| `llm_profiles` | `LLMProfilesConfig \| dict \| None` | LLM provider configurations (default, embedding profiles) |
| `blob_config` | `BlobConfig \| dict \| None` | Local file storage settings |
| `database_config` | `DatabaseConfig \| dict \| None` | Metadata store and vector index configuration |
| `memorize_config` | `MemorizeConfig \| dict \| None` | Memory extraction and categorization settings |
| `retrieve_config` | `RetrieveConfig \| dict \| None` | Retrieval method and filtering configuration |
| `workflow_runner` | `WorkflowRunner \| str \| None` | Workflow execution backend ("local", "langgraph", or custom) |
| `user_config` | `UserConfig \| dict \| None` | Custom user scope model for multi-tenancy |

**Configuration validation:** All configuration parameters are validated via `_validate_config` ([src/memu/app/service.py:380-388]()), which accepts either Pydantic model instances or dictionaries that will be validated against the model schema.

**Sources:** [src/memu/app/service.py:50-95]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant Client
    participant MS["MemoryService.__init__"]
    participant VLD["_validate_config"]
    participant DBF["build_database"]
    participant PM["PipelineManager"]
    
    Client->>MS: __init__(configs)
    
    MS->>VLD: Validate llm_profiles
    VLD-->>MS: LLMProfilesConfig
    
    MS->>VLD: Validate database_config
    VLD-->>MS: DatabaseConfig
    
    MS->>VLD: Validate memorize_config
    VLD-->>MS: MemorizeConfig
    
    MS->>VLD: Validate retrieve_config
    VLD-->>MS: RetrieveConfig
    
    MS->>VLD: Validate blob_config
    VLD-->>MS: BlobConfig
    
    MS->>VLD: Validate user_config
    VLD-->>MS: UserConfig
    
    Note over MS: Initialize LocalFS(blob_config.resources_dir)
    
    MS->>DBF: build_database(database_config, user_model)
    DBF-->>MS: Database instance
    
    Note over MS: Initialize empty _llm_clients cache
    Note over MS: Initialize LLMInterceptorRegistry
    Note over MS: Initialize WorkflowInterceptorRegistry
    
    MS->>PM: PipelineManager(capabilities, llm_profiles)
    PM-->>MS: PipelineManager instance
    
    MS->>MS: _register_pipelines()
    Note over MS: Registers 8 pipelines:<br/>memorize, retrieve_rag, retrieve_llm,<br/>patch_create, patch_update, patch_delete,<br/>crud_list_memory_items,<br/>crud_list_memory_categories,<br/>crud_clear_memory
    
    MS-->>Client: MemoryService instance
```

**Sources:** [src/memu/app/service.py:50-95](), [src/memu/app/service.py:315-348]()

---

## Core API Methods

### memorize()

Processes input resources and extracts structured memory items through a 7-step pipeline. See [Memory Processing Pipeline](#7.1) for detailed workflow documentation.

**Method signature:**
```python
async def memorize(
    self,
    *,
    resource_url: str,
    modality: str,
    user: dict[str, Any] | None = None,
) -> dict[str, Any]
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `resource_url` | `str` | Yes | File path or URL to the resource to memorize |
| `modality` | `str` | Yes | Type of content: "conversation", "document", "image", "video", or "audio" |
| `user` | `dict[str, Any]` | No | User scope filter (e.g., `{"user_id": "123"}`) for multi-tenancy |

**Return value:** Dictionary containing:
- `resource`: Resource metadata (type, url, timestamps)
- `items`: List of extracted memory items (profile/event/skill/tool)
- `categories`: List of updated category summaries

**Sources:** [src/memu/app/memorize.py:65-95]()

### retrieve()

Queries memory using either RAG-based (embedding similarity) or LLM-based (semantic ranking) retrieval. See [Retrieval Pipeline](#7.2) for detailed workflow documentation.

**Method signature:**
```python
async def retrieve(
    self,
    queries: list[dict[str, Any]],
    where: dict[str, Any] | None = None,
) -> dict[str, Any]
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `queries` | `list[dict]` | Yes | List of conversational turns with `{"role": "user/assistant", "content": "..."}` |
| `where` | `dict[str, Any]` | No | Scope filter (e.g., `{"user_id": "123"}`, `{"agent_id__in": ["a1", "a2"]}`) |

**Return value:** Dictionary containing:
- `categories`: List of relevant category summaries
- `items`: List of relevant memory items
- `resources`: List of relevant source resources
- `next_step_query`: LLM-predicted follow-up context (LLM mode only)

**Sources:** [src/memu/app/retrieve.py:42-85]()

---

## Configuration System

All configuration in memU uses Pydantic models for validation and type safety. Configuration can be provided as dictionaries during initialization, which are automatically validated.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "MemoryService.__init__ Parameters"
        LLP["llm_profiles: LLMProfilesConfig"]
        DBC["database_config: DatabaseConfig"]
        MEC["memorize_config: MemorizeConfig"]
        REC["retrieve_config: RetrieveConfig"]
        BLC["blob_config: BlobConfig"]
        USC["user_config: UserConfig"]
    end
    
    subgraph "LLMProfilesConfig (Root Model)"
        DEF_PROF["default: LLMConfig<br/>(chat operations)"]
        EMB_PROF["embedding: LLMConfig<br/>(vectorization)"]
        CUSTOM_PROF["custom profiles...<br/>(user-defined)"]
    end
    
    subgraph "LLMConfig Fields"
        PROV["provider: str<br/>(openai/grok/openrouter)"]
        BASE["base_url: str"]
        KEY["api_key: str"]
        CHAT["chat_model: str"]
        EMBED["embed_model: str"]
        BACKEND["client_backend: str<br/>(sdk/httpx/lazyllm_backend)"]
    end
    
    subgraph "DatabaseConfig Fields"
        META_STORE["metadata_store: MetadataStoreConfig<br/>(provider, ddl_mode, dsn)"]
        VEC_IDX["vector_index: VectorIndexConfig<br/>(provider, dsn)"]
    end
    
    subgraph "MemorizeConfig Fields"
        MEM_TYPES["memory_types: list[str]<br/>(profile/event/skill/tool)"]
        MEM_CATS["memory_categories: list[CategoryConfig]<br/>(10 default categories)"]
        MEM_PROMPTS["memory_type_prompts: dict<br/>(extraction prompts)"]
        CAT_SUMMARY["default_category_summary_prompt: str"]
        ENABLE_REFS["enable_item_references: bool"]
        ENABLE_REINF["enable_item_reinforcement: bool"]
    end
    
    subgraph "RetrieveConfig Fields"
        METHOD["method: Literal['rag', 'llm']"]
        CAT_CFG["category: RetrieveCategoryConfig<br/>(enabled, top_k)"]
        ITEM_CFG["item: RetrieveItemConfig<br/>(enabled, top_k, ranking)"]
        RES_CFG["resource: RetrieveResourceConfig<br/>(enabled, top_k)"]
        SUFF["sufficiency_check: bool"]
    end
    
    LLP --> DEF_PROF
    LLP --> EMB_PROF
    LLP --> CUSTOM_PROF
    
    DEF_PROF --> PROV
    DEF_PROF --> BASE
    DEF_PROF --> KEY
    DEF_PROF --> CHAT
    DEF_PROF --> EMBED
    DEF_PROF --> BACKEND
    
    DBC --> META_STORE
    DBC --> VEC_IDX
    
    MEC --> MEM_TYPES
    MEC --> MEM_CATS
    MEC --> MEM_PROMPTS
    MEC --> CAT_SUMMARY
    MEC --> ENABLE_REFS
    MEC --> ENABLE_REINF
    
    REC --> METHOD
    REC --> CAT_CFG
    REC --> ITEM_CFG
    REC --> RES_CFG
    REC --> SUFF
```

**Sources:** [src/memu/app/settings.py:1-322]()

### LLMProfilesConfig

A `RootModel[dict[str, LLMConfig]]` that manages multiple LLM provider configurations. The `default` profile is used for chat operations, and the `embedding` profile (defaults to `default` if not specified) is used for vectorization.

**Key fields:**
- `root`: Dictionary mapping profile names to `LLMConfig` instances
- `profiles`: Property accessor for the root dictionary
- `default`: Property returning the default profile configuration

**Sources:** [src/memu/app/settings.py:263-297]()

### LLMConfig

Defines a single LLM provider configuration with client backend selection.

**Key fields:**

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `provider` | `str` | `"openai"` | Provider identifier (openai, grok, openrouter, doubao) |
| `base_url` | `str` | `"https://api.openai.com/v1"` | API base URL |
| `api_key` | `str` | `"OPENAI_API_KEY"` | API key (can be environment variable name) |
| `chat_model` | `str` | `"gpt-4o-mini"` | Model for chat completions |
| `embed_model` | `str` | `"text-embedding-3-small"` | Model for embeddings |
| `client_backend` | `str` | `"sdk"` | Backend type: "sdk", "httpx", or "lazyllm_backend" |
| `lazyllm_source` | `LazyLLMSource` | `LazyLLMSource()` | LazyLLM-specific configuration |

**Sources:** [src/memu/app/settings.py:102-139]()

### DatabaseConfig

Configures the metadata store and vector index backends.

**Key fields:**

| Field | Type | Description |
|-------|------|-------------|
| `metadata_store` | `MetadataStoreConfig` | Metadata storage configuration |
| `vector_index` | `VectorIndexConfig \| None` | Vector similarity search configuration |

**MetadataStoreConfig fields:**
- `provider`: `"inmemory"`, `"postgres"`, or `"sqlite"`
- `ddl_mode`: `"create"` (auto-create tables) or `"validate"` (verify schema)
- `dsn`: Database connection string (required for postgres/sqlite)

**Sources:** [src/memu/app/settings.py:299-322]()

---

## LLM Client Management

MemoryService lazily initializes and caches LLM clients per profile to avoid eager network setup.

### Client Initialization Pattern

```mermaid
sequenceDiagram
    participant Caller
    participant MS["MemoryService"]
    participant Cache["_llm_clients: dict"]
    participant Init["_init_llm_client"]
    participant Wrap["_wrap_llm_client"]
    
    Caller->>MS: _get_llm_client(profile="embedding")
    MS->>MS: _get_llm_base_client(profile)
    MS->>Cache: Check cache[profile]
    
    alt Cache miss
        Cache-->>MS: None
        MS->>MS: Get LLMConfig for profile
        MS->>Init: _init_llm_client(config)
        
        alt client_backend == "sdk"
            Init->>Init: Import OpenAISDKClient
            Init-->>MS: OpenAISDKClient instance
        else client_backend == "httpx"
            Init->>Init: Create HTTPLLMClient
            Init-->>MS: HTTPLLMClient instance
        else client_backend == "lazyllm_backend"
            Init->>Init: Import LazyLLMClient
            Init-->>MS: LazyLLMClient instance
        end
        
        MS->>Cache: Store client in cache
    else Cache hit
        Cache-->>MS: Cached client
    end
    
    MS->>Wrap: _wrap_llm_client(client, profile, step_context)
    Wrap->>Wrap: Extract metadata from step_context
    Wrap->>Wrap: Create LLMClientWrapper with interceptors
    Wrap-->>MS: LLMClientWrapper instance
    
    MS-->>Caller: Wrapped client
```

**Sources:** [src/memu/app/service.py:97-194]()

---

## Interceptor System

MemoryService provides two interceptor registries for observability and extension:

### LLM Interceptors

Register hooks around LLM API calls (before, after, on_error). See [LLM Interceptors](#4.6) for details.

**Methods:**
- `intercept_before_llm_call(fn, name=None, priority=0, where=None)`
- `intercept_after_llm_call(fn, name=None, priority=0, where=None)`
- `intercept_on_error_llm_call(fn, name=None, priority=0, where=None)`

**Sources:** [src/memu/app/service.py:228-256]()

### Workflow Interceptors

Register hooks around workflow steps (before, after, on_error).

**Methods:**
- `intercept_before_workflow_step(fn, name=None)`
- `intercept_after_workflow_step(fn, name=None)`
- `intercept_on_error_workflow_step(fn, name=None)`

**Sources:** [src/memu/app/service.py:258-295]()

---

## Subsection Overview

The following child pages provide detailed documentation for specific aspects of the Python SDK:

| Section | Title | Coverage |
|---------|-------|----------|
| [MemoryService API](#4.1) | MemoryService API | Complete method signatures for memorize() and retrieve(). |
| [Configuration Models](#4.2) | Configuration Models | Exhaustive field documentation for LLMConfig, DatabaseConfig, etc. |
| [Data Models](#4.3) | Data Models | Models for Resource, MemoryItem, and Category. |
| [CRUD Operations](#4.4) | CRUD Operations | Direct memory manipulation (create, update, delete, list). |
| [Pipeline Customization](#4.5) | Pipeline Customization | Customizing workflow steps and capabilities. |
| [LLM Interceptors](#4.6) | LLM Interceptors | Observability hooks and usage tracking. |

**Sources:** Table of contents structure from input.

---

