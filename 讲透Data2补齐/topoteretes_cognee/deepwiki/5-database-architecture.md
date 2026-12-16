<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 5 Database Architecture · fetched 2026-11-22 -->

# Database Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [cognee/infrastructure/session/get_session_manager.py](cognee/infrastructure/session/get_session_manager.py)
- [cognee/modules/users/models/DatasetDatabase.py](cognee/modules/users/models/DatasetDatabase.py)
- [cognee/tests/unit/infrastructure/databases/graph/test_ladybug_subprocess_lock_race.py](cognee/tests/unit/infrastructure/databases/graph/test_ladybug_subprocess_lock_race.py)
- [cognee/tests/unit/infrastructure/databases/test_closing_lru_cache.py](cognee/tests/unit/infrastructure/databases/test_closing_lru_cache.py)
- [cognee/tests/unit/infrastructure/dataset_queue/test_dataset_queue.py](cognee/tests/unit/infrastructure/dataset_queue/test_dataset_queue.py)
- [cognee/tests/unit/test_context_global_variables.py](cognee/tests/unit/test_context_global_variables.py)

</details>



Cognee utilizes a triple-database architecture designed to handle semantic, relational, and structural data efficiently. This architecture is abstracted through an adapter pattern, allowing the system to support various database providers while maintaining a consistent internal API.

## Purpose and Scope

The system separates concerns across three specialized storage layers:

| Database Type | Purpose | Primary Operations |
|---------------|---------|-------------------|
| **Vector Database** | Semantic similarity search | Storing and querying high-dimensional embeddings for chunks and entities. |
| **Graph Database** | Knowledge structure | Managing nodes and edges, graph traversals, and relationship-based retrieval. |
| **Relational Database** | System metadata | Handling users, datasets, permissions, and pipeline execution history. |

This separation ensures that Cognee can scale semantic retrieval (Vector) independently of complex knowledge mapping (Graph) and administrative metadata (Relational).

Sources: [cognee/infrastructure/databases/graph/get_graph_engine.py:1-18](), [cognee/infrastructure/databases/vector/create_vector_engine.py:1-14]()

## Triple-Database Architecture

The architecture bridges "Natural Language Space" (unstructured text) to "Code Entity Space" (structured database objects) through a unified engine factory layer.

### Database Engine Factory and Adapter Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_QUERY["User Query & Ingestion"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        VEC_FACTORY["create_vector_engine()"]
        GRAPH_FACTORY["_GraphEngineHandle"]
        REL_FACTORY["get_relational_engine()"]
        DS_MODEL["DatasetDatabase Model"]
        
        LANCE["LanceDBAdapter"]
        PGV["PGVectorAdapter"]
        LADY["LadybugAdapter"]
        NEO["Neo4jAdapter"]
        SQLA["SQLAlchemyAdapter"]
    end

    subgraph "PhysicalStorage"
        VDB[(".lance.db / PGVector")]
        GDB[(".kuzu / Neo4j / PG")]
        RDB[("SQLite / Postgres")]
    end

    NL_QUERY --> VEC_FACTORY
    NL_QUERY --> GRAPH_FACTORY
    NL_QUERY --> REL_FACTORY

    VEC_FACTORY --> LANCE
    VEC_FACTORY --> PGV
    GRAPH_FACTORY --> LADY
    GRAPH_FACTORY --> NEO
    REL_FACTORY --> SQLA

    LANCE --> VDB
    PGV --> VDB
    LADY --> GDB
    NEO --> GDB
    SQLA --> RDB

    REL_FACTORY --> DS_MODEL
```

Sources: [cognee/infrastructure/databases/vector/create_vector_engine.py:54-118](), [cognee/infrastructure/databases/graph/get_graph_engine.py:61-110](), [cognee/modules/users/models/DatasetDatabase.py:8-24]()

## Adapter Pattern and Interfaces

Cognee enforces strict protocols for database interactions to ensure provider interchangeability across vector, graph, and relational tiers.

### Vector Database Adapters
All vector storage providers implement uniform interfaces for embedding indexing and similarity lookups. For details on `VectorDBInterface`, supported providers (LanceDB, PGVector, Chroma, Qdrant, Weaviate, Milvus, Turso), and provider-specific features, see [Vector Database Adapters](#5.1).

Sources: [cognee/infrastructure/databases/vector/create_vector_engine.py:121-173]()

### Graph Database Adapters
Graph providers manage structural knowledge representation and traversal patterns. For details on `GraphDBInterface`, providers (Kuzu/Ladybug, Neo4j, Neptune, NetworkX, Postgres hybrid), and query patterns, see [Graph Database Adapters](#5.2).

Sources: [cognee/infrastructure/databases/graph/get_graph_engine.py:61-110]()

### Relational Database Adapter
Relational persistence handles transaction logs, user tables, and metadata records via SQLAlchemy. For details on `SQLAlchemyAdapter`, SQLite/PostgreSQL support, async session management, and `TursoAdapter`, see [Relational Database Adapter](#5.3).

Sources: [cognee/modules/users/models/DatasetDatabase.py:8-52]()

## Database Configuration and Selection

Database bindings are resolved dynamically via environment variables and configuration objects. For details on configuration via environment variables, factory functions, provider selection, `closing_lru_cache` engine lifecycle, and database exceptions, see [Database Configuration and Selection](#5.4).

Sources: [cognee/infrastructure/databases/graph/get_graph_engine.py:21-58](), [cognee/infrastructure/databases/vector/create_vector_engine.py:17-52]()

## Lifecycle and Resource Management

Cognee manages database connections through a sophisticated caching, proxying, and queuing system to handle concurrent access and file locking safely.

### Database Lifecycle and Caching Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        REQ["Pipeline Run Request"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        GET_VEC["create_vector_engine()"]
        GET_GRA["_GraphEngineHandle"]
        CACHE["closing_lru_cache"]
        QUEUE["DatasetQueue"]
    end

    subgraph "ExecutionState"
        ACTIVE["Active Engine Proxy"]
        EVICTED["Evicted / Closing"]
        WORKER["cognee_db_workers Harness"]
    end

    REQ --> GET_VEC
    REQ --> GET_GRA
    GET_VEC --> CACHE
    GET_GRA --> CACHE
    CACHE --> ACTIVE
    ACTIVE --> QUEUE
    ACTIVE -- "LRU Eviction" --> EVICTED
    EVICTED --> WORKER
```

- **`closing_lru_cache`**: A specialized LRU cache managing database engine lifecycles and ensuring graceful resource closure [cognee/infrastructure/databases/utils/closing_lru_cache.py:1-84]().
- **`_GraphEngineHandle`**: Provides stable references to graph engines, transparently recovering from cache evictions [cognee/infrastructure/databases/graph/get_graph_engine.py:61-97]().
- **`DatasetQueue`**: A semaphore-backed concurrency limiter preventing resource exhaustion during parallel dataset operations [cognee/infrastructure/databases/dataset_queue/queue.py:124-150]().

For details, see [Cache Layer](#5.6) and [Subprocess Workers and Resource Isolation](#5.7).

Sources: [cognee/infrastructure/databases/utils/closing_lru_cache.py:1-84](), [cognee/infrastructure/databases/graph/get_graph_engine.py:61-97](), [cognee/infrastructure/databases/dataset_queue/queue.py:124-150]()

## Multi-Tenant Access Control

When `backend_access_control_enabled()` returns `True`, Cognee isolates data at the database level using `ContextVars` and dataset-specific routing [cognee/context_global_variables.py:98-107](). For details on the `DatasetDatabase` model, per-dataset/user isolation, and support matrices, see [Multi-Tenant Access Control](#5.5).

Sources: [cognee/context_global_variables.py:98-107](), [cognee/modules/users/models/DatasetDatabase.py:8-24]()

## Cache Layer

Caching mechanisms operate across Redis, filesystem, and SQL backends to speed up intermediate query evaluations. For details on `CacheDBInterface`, session caching, and `CACHE_BACKEND` configuration, see [Cache Layer](#5.6).

Sources: [cognee/infrastructure/databases/utils/closing_lru_cache.py:1-127]()

## Subprocess Workers and Resource Isolation

File-locked backends like LanceDB and Kuzu leverage subprocess isolation to avoid deadlocks and memory contention. For details on the `cognee_db_workers` harness and concurrent access patterns, see [Subprocess Workers and Resource Isolation](#5.7).

Sources: [cognee/infrastructure/databases/graph/get_graph_engine.py:61-110]()

## Memory Migration and Import Sources

Cognee provides modules for exporting and importing graph structures across different environments and third-party tools. For details on export formats, import sources (Mem0, Zep/Graphiti, Letta, LangMem, COGX), and relational migrations via `cognee.migration`, see [Memory Migration and Import Sources](#5.8).

Sources: [cognee/modules/users/models/DatasetDatabase.py:31-40]()

---

