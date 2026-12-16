<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 16 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitguardian.yml](.gitguardian.yml)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/docs/release.md](.github/docs/release.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_ko.md](README_ko.md)
- [assets/cognee_benefits.png](assets/cognee_benefits.png)
- [assets/community/README.pt.md](assets/community/README.pt.md)
- [assets/community/README.ru.md](assets/community/README.ru.md)
- [assets/community/README.zh.md](assets/community/README.zh.md)
- [cognee-starter-kit/.env.template](cognee-starter-kit/.env.template)
- [cognee/context_global_variables.py](cognee/context_global_variables.py)
- [cognee/infrastructure/databases/dataset_database_handler/__init__.py](cognee/infrastructure/databases/dataset_database_handler/__init__.py)
- [cognee/infrastructure/databases/dataset_database_handler/dataset_database_handler_interface.py](cognee/infrastructure/databases/dataset_database_handler/dataset_database_handler_interface.py)
- [cognee/infrastructure/databases/dataset_database_handler/use_dataset_database_handler.py](cognee/infrastructure/databases/dataset_database_handler/use_dataset_database_handler.py)
- [cognee/infrastructure/databases/dataset_queue/__init__.py](cognee/infrastructure/databases/dataset_queue/__init__.py)
- [cognee/infrastructure/databases/dataset_queue/queue.py](cognee/infrastructure/databases/dataset_queue/queue.py)
- [cognee/infrastructure/databases/graph/get_graph_engine.py](cognee/infrastructure/databases/graph/get_graph_engine.py)
- [cognee/infrastructure/databases/graph/kuzu/KuzuDatasetDatabaseHandler.py](cognee/infrastructure/databases/graph/kuzu/KuzuDatasetDatabaseHandler.py)
- [cognee/infrastructure/databases/graph/ladybug/LadybugDatasetDatabaseHandler.py](cognee/infrastructure/databases/graph/ladybug/LadybugDatasetDatabaseHandler.py)
- [cognee/infrastructure/databases/utils/closing_lru_cache.py](cognee/infrastructure/databases/utils/closing_lru_cache.py)
- [cognee/infrastructure/databases/utils/get_or_create_dataset_database.py](cognee/infrastructure/databases/utils/get_or_create_dataset_database.py)
- [cognee/infrastructure/databases/vector/create_vector_engine.py](cognee/infrastructure/databases/vector/create_vector_engine.py)
- [cognee/infrastructure/databases/vector/get_vector_engine.py](cognee/infrastructure/databases/vector/get_vector_engine.py)
- [cognee/infrastructure/databases/vector/lancedb/LanceDBDatasetDatabaseHandler.py](cognee/infrastructure/databases/vector/lancedb/LanceDBDatasetDatabaseHandler.py)
- [cognee/infrastructure/engine/models/DataPoint.py](cognee/infrastructure/engine/models/DataPoint.py)
- [cognee/infrastructure/session/get_session_manager.py](cognee/infrastructure/session/get_session_manager.py)
- [cognee/modules/chunking/models/DocumentChunk.py](cognee/modules/chunking/models/DocumentChunk.py)
- [cognee/modules/engine/models/Entity.py](cognee/modules/engine/models/Entity.py)
- [cognee/modules/engine/models/EntityType.py](cognee/modules/engine/models/EntityType.py)
- [cognee/modules/pipelines/models/PipelineContext.py](cognee/modules/pipelines/models/PipelineContext.py)
- [cognee/modules/pipelines/operations/run_pipeline.py](cognee/modules/pipelines/operations/run_pipeline.py)
- [cognee/modules/pipelines/operations/run_tasks_base.py](cognee/modules/pipelines/operations/run_tasks_base.py)
- [cognee/modules/pipelines/tasks/task.py](cognee/modules/pipelines/tasks/task.py)
- [cognee/modules/users/models/DatasetDatabase.py](cognee/modules/users/models/DatasetDatabase.py)
- [cognee/pipelines/__init__.py](cognee/pipelines/__init__.py)
- [cognee/pipelines/types.py](cognee/pipelines/types.py)
- [cognee/shared/CodeGraphEntities.py](cognee/shared/CodeGraphEntities.py)
- [cognee/tasks/graph/extract_graph_and_summarize.py](cognee/tasks/graph/extract_graph_and_summarize.py)
- [cognee/tasks/memify/global_context_index/models.py](cognee/tasks/memify/global_context_index/models.py)
- [cognee/tasks/summarization/README.md](cognee/tasks/summarization/README.md)
- [cognee/tasks/summarization/models.py](cognee/tasks/summarization/models.py)
- [cognee/tasks/summarization/summarize_text.py](cognee/tasks/summarization/summarize_text.py)
- [cognee/tasks/web_scraper/README.md](cognee/tasks/web_scraper/README.md)
- [cognee/tests/unit/infrastructure/databases/graph/test_ladybug_subprocess_lock_race.py](cognee/tests/unit/infrastructure/databases/graph/test_ladybug_subprocess_lock_race.py)
- [cognee/tests/unit/infrastructure/databases/test_closing_lru_cache.py](cognee/tests/unit/infrastructure/databases/test_closing_lru_cache.py)
- [cognee/tests/unit/infrastructure/dataset_queue/test_dataset_queue.py](cognee/tests/unit/infrastructure/dataset_queue/test_dataset_queue.py)
- [cognee/tests/unit/infrastructure/engine/test_identity_fields.py](cognee/tests/unit/infrastructure/engine/test_identity_fields.py)
- [cognee/tests/unit/pipelines/test_simplified_pipelines.py](cognee/tests/unit/pipelines/test_simplified_pipelines.py)
- [cognee/tests/unit/test_context_global_variables.py](cognee/tests/unit/test_context_global_variables.py)
- [deployment/setup_ubuntu_instance.sh](deployment/setup_ubuntu_instance.sh)
- [examples/README.md](examples/README.md)
- [examples/guides/resolve_conflicts.py](examples/guides/resolve_conflicts.py)

</details>



## Purpose and Scope
This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the **Cognee** knowledge engine. It details technical implementations, data flows, and code pointers to core classes, database adapters, and orchestration tasks.

Sources: [`README.md:1-62`](), [`cognee/infrastructure/engine/models/DataPoint.py:28-93`]()

---

## Core Domain Concepts

### ECL Pipeline
**Definition:**  
Extract, Cognify, Load (ECL) is Cognee's primary data processing pipeline model. Unlike traditional ETL pipelines, ECL transforms raw text, files, code, and web data into structured knowledge graphs and vector embeddings.

**Implementation Details:**  
- Ingestion occurs via `cognee.add()` or `cognee.remember()`.
- Knowledge graph generation and entity extraction happen via `cognee.cognify()`.
- Persistence and indexing are handled across the triple-database architecture [`README.md:42-43`]().

Sources: [`README.md:42-43`]()

### Cognify
**Definition:**  
The central orchestration process that transforms raw ingested data into a structured knowledge graph through document classification, chunking, entity extraction, relationship detection, graph construction, and summarization.

**Implementation Details:**  
- Triggered via `cognee.cognify()` or wrapped inside `cognee.remember()`.
- Runs registered tasks via task orchestration engines.

Sources: [`README.md:1-62`]()

### Memify & Improve
**Definition:**  
The graph enrichment and self-improvement pipeline stage that extracts coding rules, consolidates entities, persists sessions, updates global context indices, and applies user feedback weights.

**Implementation Details:**  
- Executed via `cognee.improve()` or low-level `cognee.memify()` operations.

Sources: [`examples/README.md:1-30`]()

### Keyless Mode
**Definition:**  
An operational mode allowing Cognee to run locally without external cloud API keys (such as OpenAI or Anthropic). It leverages local extraction models (like GLiNER) and embedded `fastembed` models for zero-configuration ingestion and semantic retrieval.

**Implementation Details:**  
- Enabled automatically when no LLM key or custom embedding provider is supplied [`README.md:44-46`]().
- Configures CPU-based inference and local embedding paths automatically.

Sources: [`README.md:44-46`]()

---

## Data Models & Graph Entities

### DataPoint
**Definition:**  
The base Pydantic model for every graph node and entity managed within Cognee. Subclasses define custom schema properties, edge relationships, identity derivation fields, and embeddable text attributes.

**Implementation Details:**  
- Defined in `cognee/infrastructure/engine/models/DataPoint.py` inheriting from `BaseModel` [`cognee/infrastructure/engine/models/DataPoint.py:28-35`]().
- Manages metadata dictionaries (`index_fields`, `identity_fields`, `transparent`), versioning, timestamps, and provenance [`cognee/infrastructure/engine/models/DataPoint.py:36-84`]().

Sources: [`cognee/infrastructure/engine/models/DataPoint.py:28-93`]()

### Triplet
**Definition:**  
A fundamental unit of knowledge representation consisting of a subject, predicate, and object (edge property), which forms the core relationship structures within knowledge graph construction and triplet-based embeddings.

Sources: [`cognee/infrastructure/engine/models/DataPoint.py:28-93`]()

### NodeSet & belongs_to_set
**Definition:**  
`NodeSet` represents a logical grouping of nodes or data points within a dataset. The `belongs_to_set` field on `DataPoint` maintains lineage and set membership across pipeline executions and dataset partitions.

**Implementation Details:**  
- Declared as an optional attribute on `DataPoint` to associate entities with specific sets or pipeline contexts [`cognee/infrastructure/engine/models/DataPoint.py:85-88`]().

Sources: [`cognee/infrastructure/engine/models/DataPoint.py:85-88`]()

---

## Infrastructure, Execution & Caching

### Closing LRU Cache (`closing_lru_cache`)
**Definition:**  
A specialized LRU cache wrapper used around database engine factories (such as graph and vector engines) to ensure proper asynchronous or synchronous cleanup and closing of database adapters upon cache eviction.

**Implementation Details:**  
- Prevents resource leaks and file lock conflicts in embedded subprocess-backed databases (e.g., Ladybug, Kuzu, LanceDB) [`cognee/infrastructure/databases/graph/get_graph_engine.py:61-97`]() and [`cognee/infrastructure/databases/vector/create_vector_engine.py:121-125`]().
- The cache manages the lifecycle of database engine instances, ensuring they are properly closed when no longer needed, even if references are still held by other parts of the system [`cognee/infrastructure/databases/utils/closing_lru_cache.py:1-84`]().

Sources: [`cognee/infrastructure/databases/graph/get_graph_engine.py:61-110`](), [`cognee/infrastructure/databases/vector/create_vector_engine.py:121-125`](), [`cognee/infrastructure/databases/utils/closing_lru_cache.py:1-84`]()

### DatasetQueue
**Definition:**  
A semaphore-backed concurrency-limiting queue and pinning mechanism designed to coordinate dataset-level background operations, serializing resource-intensive tasks across shared database adapters with ref-counting and idle TTL eviction.

**Implementation Details:**  
- Managed via `DatasetQueue` and configured via environment settings [`cognee/infrastructure/databases/dataset_queue/queue.py:1-46`]().
- It tracks slots per task and dataset, ensuring that the number of concurrently active datasets does not exceed a configured maximum [`cognee/infrastructure/databases/dataset_queue/queue.py:1-46`]().

Sources: [`cognee/infrastructure/databases/dataset_queue/queue.py:1-46`]()

### Backend Access Control
**Definition:**  
A multi-tenant security architecture that isolates dataset databases and vector collections per user/tenant context when enabled.

**Implementation Details:**  
- Controlled via the `ENABLE_BACKEND_ACCESS_CONTROL` environment variable [`cognee/context_global_variables.py:98-107`]().
- Validates database handlers using context variables (`session_user`, `current_dataset_id`) [`cognee/context_global_variables.py:31-42`]() and [`cognee/context_global_variables.py:48-95`]().
- Ensures that the configured graph and vector database providers are compatible with the selected dataset database handlers for multi-user support [`cognee/context_global_variables.py:78-93`]().

Sources: [`cognee/context_global_variables.py:31-108`]()

### Enola Snapshot
**Definition:**  
Deterministic code graph extraction mechanism powered by the `enola-cli` binary, producing code snapshots (`facts.jsonl`, `insights.json`, `receipt.json`) for precise source code repository resolution and code graph search (`SearchType.CODE`).

**Implementation Details:**  
- Integrated via dependency resolution and stored in local cache directories [`.gitignore:227-229`]().
- These snapshots are typically stored in a `.enola/` directory within the scanned repository [`.gitignore:231-231`]().

Sources: [`.gitignore:227-229`](), [`.gitignore:231-231`]()

---

## Natural Language Space to Code Entity Space

Title: "Ingestion and Cognify Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Remember["User requests memory storage via remember()"] --> NL_Cognify["System processes content via cognify"]
    end

    subgraph "Code_Entity_Space"
        NL_Remember --> API_Remember["cognee.remember()"]
        API_Remember --> API_Add["cognee.add()"]
        API_Remember --> API_Cognify["cognee.cognify()"]
        API_Cognify --> RunPipeline["run_tasks_base()"]
        RunPipeline --> DataPointModel["DataPoint instantiation"]
        DataPointModel --> GraphEngine["get_graph_engine()"]
        GraphEngine --> GraphDBInterface["GraphDBInterface"]
    end
```

Sources: [`README.md:100-125`](), [`cognee/infrastructure/engine/models/DataPoint.py:28-93`](), [`cognee/infrastructure/databases/graph/get_graph_engine.py:580-580`]()

Title: "Database Engine and Caching Lifecycle"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Access["User queries or updates dataset records"] --> NL_Resolve["System resolves database adapter connection"]
    end

    subgraph "Code_Entity_Space"
        NL_Resolve --> GraphFactory["get_graph_engine()"]
        NL_Resolve --> VectorFactory["create_vector_engine()"]
        GraphFactory --> LRUCache["_create_graph_engine@closing_lru_cache"]
        VectorFactory --> LRUCache["_create_vector_engine@closing_lru_cache"]
        LRUCache --> AdapterClose["Adapter.close()"]
        AdapterClose --> FileLockRelease["Release File Locks (e.g., Ladybug)"]
    end
```

Sources: [`cognee/infrastructure/databases/graph/get_graph_engine.py:61-110`](), [`cognee/infrastructure/databases/vector/create_vector_engine.py:121-125`](), [`cognee/infrastructure/databases/utils/closing_lru_cache.py:1-84`]()

---

## Abbreviations and Terminology Table

| Term | Meaning / Description | Code Pointer / Source |
| :--- | :--- | :--- |
| **ECL** | Extract, Cognify, Load pipeline pattern | [`README.md:42-43`]() |
| **RAG** | Retrieval-Augmented Generation | [`README.md:42-43`]() |
| **CoT** | Chain of Thought reasoning retriever | [`examples/README.md:55-63`]() |
| **DLT** | Data Load Tool integration | [`examples/README.md:77-88`]() |
| **OTEL** | OpenTelemetry tracing and monitoring | [`cognee/context_global_variables.py:39-41`]() |
| **UUID** | Universally Unique Identifier | [`cognee/infrastructure/engine/models/DataPoint.py:4-4`]() |
| **MCP** | Model Context Protocol server interface | [`CONTRIBUTING.md:120-125`]() |

Sources: [`README.md:42-43`](), [`cognee/infrastructure/engine/models/DataPoint.py:4-4`](), [`CONTRIBUTING.md:120-125`]()