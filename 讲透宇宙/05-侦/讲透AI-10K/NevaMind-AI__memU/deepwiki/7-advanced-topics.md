<!-- source: DeepWiki mcp.deepwiki.com · repo NevaMind-AI/memU · page 7 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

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



This section provides in-depth technical documentation for developers who need to understand MemU's internal architecture, customize behavior beyond configuration, or contribute to the codebase. It covers the implementation details of memory processing, retrieval algorithms, storage abstraction, and extension mechanisms.

**Scope**: This document introduces the structure of advanced topics and maps high-level system concepts to concrete code entities. For detailed walkthroughs of specific subsystems, see the child pages: [Memory Processing Pipeline](#7.1), [Retrieval Pipeline](#7.2), [Query Rewriting and Intent Prediction](#7.3), [LLM Prompts System](#7.4), [Embedding and Vector Search](#7.5), [Storage Layer Architecture](#7.6), and [LLM Interception System](#7.7).

**Prerequisites**: Familiarity with [Core Concepts](#2) and [Configuration Basics](#3.3) is recommended. For API-level usage, see [MemoryService API](#4.1).

---

## Navigating Advanced Topics

The advanced topics are organized by system layer and concern:

| Section | Focus | Key Use Cases |
|---------|-------|---------------|
| [Memory Processing Pipeline](#7.1) | Memory Processing Pipeline | Understanding ingestion flow, adding custom preprocessing |
| [Retrieval Pipeline](#7.2) | Retrieval Pipeline | Optimizing search strategy, debugging recall behavior |
| [Query Rewriting and Intent Prediction](#7.3) | Query Rewriting | Improving context resolution, customizing rewrite logic |
| [LLM Prompts System](#7.4) | LLM Prompts System | Overriding extraction/summary prompts, fine-tuning output |
| [Embedding and Vector Search](#7.5) | Embedding & Vector Search | Integrating custom embedders, performance tuning |
| [Storage Layer Architecture](#7.6) | Storage Layer | Multi-tenancy setup, custom backends, migration strategies |
| [LLM Interception System](#7.7) | LLM Interception | Monitoring, logging, request modification, error handling |
| [Tool Memory and Statistics](#7.8) | Tool Memory | Tracking tool performance and success rates |
| [Framework Integrations](#7.9) | Framework Integrations | Connecting to LangGraph or OpenAI SDKs |

---

## Pipeline Architecture Overview

MemU implements memory operations as composable workflows consisting of discrete steps. Each workflow is defined by a list of `WorkflowStep` objects that declare their data dependencies, capabilities, and handler functions.

### Workflow System Structure

```mermaid
graph TB
    subgraph "Workflow_Definition"
        WS1["WorkflowStep<br/>step_id='ingest_resource'<br/>role='ingest'<br/>handler=_memorize_ingest_resource"]
        WS2["WorkflowStep<br/>step_id='preprocess_multimodal'<br/>role='preprocess'"]
        WS3["WorkflowStep<br/>step_id='extract_items'<br/>role='extract'"]
        WS4["WorkflowStep<br/>More steps..."]
    end
    
    subgraph "Workflow_Execution"
        STATE["WorkflowState<br/>TypeAlias for dict[str, Any]<br/>Shared mutable state"]
        RUNNER["WorkflowRunner.run()<br/>PipelineManager.build()<br/>Returns: WorkflowState"]
    end
    
    subgraph "Step_Handlers"
        INGEST["MemorizeMixin._memorize_ingest_resource<br/>src/memu/app/memorize.py"]
        PREPROC["MemorizeMixin._memorize_preprocess_multimodal<br/>src/memu/app/memorize.py"]
        EXTRACT["MemorizeMixin._memorize_extract_items<br/>src/memu/app/memorize.py"]
    end
    
    WS1 --> RUNNER
    WS2 --> RUNNER
    WS3 --> RUNNER
    WS4 --> RUNNER
    
    RUNNER --> STATE
    STATE --> INGEST
    STATE --> PREPROC
    STATE --> EXTRACT
    
    INGEST -.updates.-> STATE
    PREPROC -.updates.-> STATE
    EXTRACT -.updates.-> STATE
```

**Key Concepts**:
- **WorkflowStep**: Immutable dataclass defined in `src/memu/workflow/step.py` with fields: `step_id`, `role`, `handler`, `requires`, `produces`, `capabilities`, `config`.
- **WorkflowState**: Type alias for `dict[str, Any]` passed through pipeline, accumulating data as steps execute.
- **Handler Functions**: Async methods that transform and return updated state.
- **PipelineManager**: Manages registered pipelines via `_pipelines` attribute in `MemoryService`, initialized in `_register_pipelines()` at [src/memu/app/service.py:91-95]().
- **Capabilities**: Set of strings like `{"llm", "vector", "db", "io", "vision"}` validated against `available_capabilities` at [src/memu/app/service.py:92-94]().

**Sources**: [src/memu/app/service.py:89-95](), [src/memu/workflow/step.py:1-40](), [docs/adr/0001-workflow-pipeline-architecture.md:1-21]()

---

## Code Organization: Mapping Concepts to Entities

This diagram maps high-level system components to their implementing classes and modules:

```mermaid
graph TB
    subgraph "Public_API"
        MS["MemoryService<br/>src/memu/app/service.py:49"]
        MEMORIZE_API["memorize()<br/>MemorizeMixin"]
        RETRIEVE_API["retrieve()<br/>RetrieveMixin"]
    end
    
    subgraph "Mixin_Implementations"
        MM["MemorizeMixin<br/>src/memu/app/memorize.py"]
        RM["RetrieveMixin<br/>src/memu/app/retrieve.py"]
        CM["CRUDMixin<br/>src/memu/app/crud.py"]
    end
    
    subgraph "Workflow_Management"
        PM["PipelineManager<br/>src/memu/workflow/pipeline.py"]
        WR["WorkflowRunner<br/>src/memu/workflow/runner.py"]
    end
    
    subgraph "Storage_Layer"
        DB_IF["Database (Protocol)<br/>src/memu/database/interfaces.py"]
        DB_FACTORY["build_database()<br/>src/memu/database/factory.py"]
        INMEM["InMemoryStore<br/>src/memu/database/inmemory/repo.py"]
        PG["PostgresStore<br/>src/memu/database/postgres/postgres.py"]
    end
    
    subgraph "LLM_Layer"
        LW["LLMClientWrapper<br/>src/memu/llm/wrapper.py"]
        LC["HTTPLLMClient<br/>src/memu/llm/http_client.py"]
    end
    
    MS --> MM
    MS --> RM
    MS --> CM
    MS --> PM
    MS --> WR
    
    MEMORIZE_API --> MM
    RETRIEVE_API --> RM
    
    MS -.creates.-> DB_FACTORY
    DB_FACTORY --> INMEM
    DB_FACTORY --> PG
    
    MM -.uses.-> DB_IF
    RM -.uses.-> DB_IF
    
    MS -.initializes.-> LW
    LW -.wraps.-> LC
```

**Key Relationships**:
- `MemoryService` at [src/memu/app/service.py:49]() uses multiple inheritance: `class MemoryService(MemorizeMixin, RetrieveMixin, CRUDMixin)`.
- **Storage Abstraction**: Storage is abstracted through a `Database` protocol with four repositories: `ResourceRepo`, `MemoryItemRepo`, `MemoryCategoryRepo`, and `CategoryItemRepo` [docs/architecture.md:113-121]().
- **Backend Selection**: `build_database()` selects the backend based on `database_config.metadata_store.provider` [docs/architecture.md:122-130]().
- **LLM Client Wrapper**: `LLMClientWrapper` provides interception hooks and usage tracking [src/memu/app/service.py:27-32]().

**Sources**: [src/memu/app/service.py:49-95](), [docs/architecture.md:32-51](), [docs/adr/0002-pluggable-storage-and-vector-strategy.md:1-28]()

---

## Memorize Pipeline: Step-by-Step Code Flow

The memorize workflow consists of seven steps defined in the `memorize` pipeline:

1.  **ingest_resource**: Fetches local/remote resources into the blob store via `LocalFS`.
2.  **preprocess_multimodal**: Modality-specific preprocessing (e.g., conversation segmentation or vision API for images).
3.  **extract_items**: LLM extraction into structured memory entries based on memory types.
4.  **dedupe_merge**: Placeholder stage for future deduplication logic.
5.  **categorize_items**: Persists resources, items, and relations; generates embeddings.
6.  **persist_index**: Updates category summaries and item references.
7.  **build_response**: Returns the final structured response.

**Sources**: [docs/architecture.md:73-86](), [src/memu/app/service.py:70-72]()

---

## Retrieval Pipeline: Dual-Method Architecture

MemU implements two distinct retrieval workflows, selected by configuration:

- **retrieve_rag**: Fast, embedding-driven ranking using vector similarity.
- **retrieve_llm**: Deep, LLM-driven ranking for complex semantic queries.

Both pipelines follow a staged pattern:
1.  **Route Intention**: Optional query rewriting and intent prediction.
2.  **Category Recall**: Fetching relevant memory categories.
3.  **Item Recall**: Fetching specific memory items (with optional salience ranking in RAG mode).
4.  **Resource Recall**: Fetching original source artifacts.
5.  **Sufficiency Checks**: Each stage can stop early if the LLM decides the gathered context is sufficient.

**Sources**: [docs/architecture.md:87-110](), [src/memu/app/settings.py:175-202]()

---

## Storage Layer: Architecture and Scope

MemU uses a repository-based storage abstraction behind a `Database` protocol.

- **Multi-Tenancy**: `UserConfig.model` is merged into record models so scope fields (like `user_id`) become first-class columns [docs/architecture.md:132-136]().
- **Vector Strategy**: 
    - `inmemory` and `sqlite` use brute-force cosine search.
    - `postgres` uses `pgvector` distance queries when enabled [docs/adr/0002-pluggable-storage-and-vector-strategy.md:20-28]().
- **Migrations**: For Postgres, the system runs migration bootstrap and attempts to enable the `vector` extension [docs/architecture.md:129-130]().

**Sources**: [docs/adr/0003-user-scope-in-data-model.md:1-18](), [src/memu/app/service.py:77-80](), [src/memu/database/postgres/__init__.py:10-33]()

---

## LLM Prompts System: Customization Architecture

The prompt system is modular, allowing overrides for specific memory types or categories.

- **Prompt Blocks**: Prompts are composed of blocks (`PromptBlock`) with ordinals to control ordering [src/memu/app/settings.py:38-42]().
- **Memory Types**: Default prompts are provided for `profile`, `event`, `skill`, `tool`, `behavior`, and `knowledge` [src/memu/app/settings.py:12-18]().
- **Category Summaries**: Categories use a summary prompt to condense multiple items into a single narrative [src/memu/app/settings.py:6-11]().

**Sources**: [src/memu/app/settings.py:38-64](), [src/memu/app/settings.py:74-89]()

---

## Next Steps

For detailed implementations of each subsystem:

- **Memory Processing Details**: See [Memory Processing Pipeline](#7.1).
- **Retrieval Algorithms**: See [Retrieval Pipeline](#7.2).
- **Query Optimization**: See [Query Rewriting and Intent Prediction](#7.3).
- **Prompt Engineering**: See [LLM Prompts System](#7.4).
- **Vector Search Tuning**: See [Embedding and Vector Search](#7.5).
- **Database Architecture**: See [Storage Layer Architecture](#7.6).
- **Observability**: See [LLM Interception System](#7.7).
- **Specialized Memory**: See [Tool Memory and Statistics](#7.8).
- **Integrations**: See [Framework Integrations](#7.9).

---

