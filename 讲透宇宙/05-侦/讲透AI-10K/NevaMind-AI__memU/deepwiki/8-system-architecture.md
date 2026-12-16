<!-- source: DeepWiki mcp.deepwiki.com · repo NevaMind-AI/memU · page 8 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/adr/0001-workflow-pipeline-architecture.md](docs/adr/0001-workflow-pipeline-architecture.md)
- [docs/adr/0002-pluggable-storage-and-vector-strategy.md](docs/adr/0002-pluggable-storage-and-vector-strategy.md)
- [docs/adr/0003-user-scope-in-data-model.md](docs/adr/0003-user-scope-in-data-model.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/architecture.md](docs/architecture.md)
- [src/memu/app/__init__.py](src/memu/app/__init__.py)
- [src/memu/app/service.py](src/memu/app/service.py)
- [src/memu/app/settings.py](src/memu/app/settings.py)
- [src/memu/database/inmemory/__init__.py](src/memu/database/inmemory/__init__.py)
- [src/memu/database/postgres/__init__.py](src/memu/database/postgres/__init__.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the memU system, focusing on component relationships, deployment models, and the configuration-driven design. It covers the core service orchestration, LLM client abstraction, storage backends, and workflow execution infrastructure.

For detailed information about specific subsystems:
- For overall design principles and ADRs, see [Overall System Design](#8.1)
- For the Rust performance layer, see [Python-Rust Hybrid Architecture](#8.2)
- For LLM provider integration, see [LLM Client Abstraction](#8.3)
- For the workflow engine, see [Workflow System](#8.4)

---

## Deployment Models

memU supports two primary deployment models: **Cloud** (hosted service) and **Self-Hosted** (direct SDK integration). Both models share the same core system but differ in how they expose the memory service.

```mermaid
graph TB
    subgraph "Cloud Deployment"
        CLOUD_API["memU Cloud API<br/>api.memu.so"]
        MEMU_SERVER["memu-server<br/>FastAPI REST endpoints"]
        
        CLOUD_API --> MEMU_SERVER
    end
    
    subgraph "Self-Hosted Deployment"
        SDK_APP["Application Code"]
        SDK_IMPORT["from memu.app import MemoryService"]
    end
    
    subgraph "Core memU System"
        MS["MemoryService<br/>src/memu/app/service.py"]
        
        MS --> WORKFLOWS["Workflow Pipelines"]
        MS --> LLM_LAYER["LLM Client Layer"]
        MS --> DB_LAYER["Storage Backends"]
    end
    
    MEMU_SERVER --> MS
    SDK_APP --> SDK_IMPORT
    SDK_IMPORT --> MS
    
    WORKFLOWS --> MEMO["memorize pipeline"]
    WORKFLOWS --> RETR["retrieve_rag pipeline"]
    WORKFLOWS --> CRUD["CRUD pipelines"]
```

**Sources:** [docs/architecture.md:5-30](), [src/memu/app/service.py:49-60]()

---

## MemoryService: Composition Root

The `MemoryService` class ([src/memu/app/service.py:49-60]()) serves as the central orchestrator, combining three mixin classes and managing all subsystems through lazy initialization and dependency injection.

```mermaid
graph TB
    MS["MemoryService"]
    
    subgraph "Mixin Classes"
        MEMO_MIX["MemorizeMixin<br/>src/memu/app/memorize.py"]
        RETR_MIX["RetrieveMixin<br/>src/memu/app/retrieve.py"]
        CRUD_MIX["CRUDMixin<br/>src/memu/app/crud.py"]
    end
    
    subgraph "Configuration Models"
        LLM_PROF["LLMProfilesConfig"]
        MEMO_CFG["MemorizeConfig"]
        RETR_CFG["RetrieveConfig"]
        DB_CFG["DatabaseConfig"]
        USER_CFG["UserConfig"]
        BLOB_CFG["BlobConfig"]
    end
    
    subgraph "Managed Subsystems"
        DB["Database<br/>build_database()"]
        LLM_CLIENTS["_llm_clients: dict<br/>Lazy-initialized cache"]
        WF_RUNNER["_workflow_runner<br/>WorkflowRunner"]
        PIPELINES["_pipelines<br/>PipelineManager"]
        FS["fs: LocalFS<br/>Blob storage"]
    end
    
    MS --> MEMO_MIX
    MS --> RETR_MIX
    MS --> CRUD_MIX
    
    MS --> LLM_PROF
    MS --> MEMO_CFG
    MS --> RETR_CFG
    MS --> DB_CFG
    MS --> USER_CFG
    MS --> BLOB_CFG
    
    MS --> DB
    MS --> LLM_CLIENTS
    MS --> WF_RUNNER
    MS --> PIPELINES
    MS --> FS
```

**Key responsibilities:**
- **Configuration validation** ([src/memu/app/service.py:61-68]()): Validates all configuration models on initialization.
- **Lazy LLM client creation** ([src/memu/app/service.py:137-151]()): Clients instantiated on first use via `_get_llm_base_client()`.
- **Database factory delegation** ([src/memu/app/service.py:77-80]()): Uses `build_database()` to construct storage backend.
- **Pipeline registration** ([src/memu/app/service.py:95]()): Registers standard pipelines in `_register_pipelines()`.

**Sources:** [src/memu/app/service.py:49-96](), [AGENTS.md:9-12]()

---

## Configuration-Driven Architecture

All system behavior is controlled by Pydantic configuration models ([src/memu/app/settings.py]()). This enables zero-code changes for switching providers, storage backends, or retrieval methods.

| Config Class | Purpose | Key Fields |
|--------------|---------|------------|
| `LLMProfilesConfig` | Profile management | `profiles`, `default` |
| `LLMConfig` | Provider settings | `provider`, `base_url`, `chat_model`, `client_backend` |
| `DatabaseConfig` | Storage settings | `metadata_store`, `vector_index` |
| `UserConfig` | Data scoping | `model` (merged into records) |
| `MemorizeConfig` | Extraction logic | `memory_types`, `memory_categories` |

**User Scope Propagation:**
As defined in [ADR 0003](docs/adr/0003-user-scope-in-data-model.md:1-20), `UserConfig.model` is merged into all persisted entities. This ensures that fields like `user_id` or `agent_id` are first-class columns in the database, enabling strict data isolation.

**Sources:** [src/memu/app/settings.py:67-322](), [docs/adr/0003-user-scope-in-data-model.md:12-18]()

---

## LLM Client Abstraction Layer

The LLM client layer provides a unified interface across multiple providers through three backends defined in `LLMConfig.client_backend` ([src/memu/app/settings.py:110-113]()):

1. **`sdk`**: Official OpenAI SDK wrapper ([src/memu/app/service.py:102-110]()).
2. **`httpx`**: Provider-adapted HTTP backend supporting OpenAI, Doubao, Grok, and OpenRouter ([src/memu/app/service.py:111-119]()).
3. **`lazyllm_backend`**: Adapter for LazyLLM sources ([src/memu/app/service.py:120-132]()).

For details on backends and proxy support, see [LLM Client Abstraction](#8.3).

---

## Storage Layer Architecture

Storage is abstracted through a `Database` protocol with four specific repositories: `ResourceRepo`, `MemoryItemRepo`, `MemoryCategoryRepo`, and `CategoryItemRepo` ([docs/architecture.md:115-120]()).

```mermaid
graph LR
    subgraph "Factory"
        F["build_database()"]
    end
    
    subgraph "Backends"
        IM["inmemory<br/>Brute-force similarity"]
        SQ["sqlite<br/>JSON-based vectors"]
        PG["postgres<br/>pgvector native search"]
    end
    
    F -->|config.provider| IM
    F -->|config.provider| SQ
    F -->|config.provider| PG
```

**Vector Strategy:**
- **Postgres**: Uses `pgvector` for native distance queries ([ADR 0002](docs/adr/0002-pluggable-storage-and-vector-strategy.md:20-29)).
- **SQLite/InMemory**: Uses local brute-force cosine similarity ([docs/architecture.md:126-128]()).

**Sources:** [src/memu/database/factory.py:24-30](), [docs/adr/0002-pluggable-storage-and-vector-strategy.md:18-29]()

---

## Workflow Execution System

Core operations like `memorize` and `retrieve` are modeled as named pipelines composed of ordered `WorkflowStep` units ([ADR 0001](docs/adr/0001-workflow-pipeline-architecture.md:14-20)).

- **`PipelineManager`**: Manages registration and runtime mutation of pipelines ([src/memu/workflow/pipeline.py]()).
- **`WorkflowRunner`**: Executes the steps. The default is `LocalWorkflowRunner` ([src/memu/workflow/runner.py:13]()).
- **`WorkflowStep`**: Defines the work unit with `requires` and `produces` keys for state validation ([src/memu/workflow/step.py]()).

For the full list of the 8 named pipelines and execution details, see [Workflow System](#8.4).

**Sources:** [docs/adr/0001-workflow-pipeline-architecture.md:1-20](), [src/memu/app/service.py:89-95]()

---

