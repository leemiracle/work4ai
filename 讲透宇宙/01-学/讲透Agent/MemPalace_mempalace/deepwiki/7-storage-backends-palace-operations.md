<!-- source: DeepWiki mcp.deepwiki.com · repo MemPalace/mempalace · page 7 Storage Backends & Palace Operations · fetched 2026-11-13 -->

# Storage Backends & Palace Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/backends/__init__.py](mempalace/backends/__init__.py)
- [mempalace/backends/_magic.py](mempalace/backends/_magic.py)
- [mempalace/backends/base.py](mempalace/backends/base.py)
- [mempalace/backends/embedding_wrapper.py](mempalace/backends/embedding_wrapper.py)
- [mempalace/backends/milvus.py](mempalace/backends/milvus.py)
- [mempalace/backends/pgvector.py](mempalace/backends/pgvector.py)
- [mempalace/backends/qdrant.py](mempalace/backends/qdrant.py)
- [mempalace/backends/registry.py](mempalace/backends/registry.py)
- [mempalace/palace/__init__.py](mempalace/palace/__init__.py)
- [mempalace/palace/backend.py](mempalace/palace/backend.py)
- [mempalace/palace/closets.py](mempalace/palace/closets.py)
- [mempalace/palace/collection.py](mempalace/palace/collection.py)
- [mempalace/palace/mined.py](mempalace/palace/mined.py)
- [mempalace/palace/palace_lock.py](mempalace/palace/palace_lock.py)
- [tests/_backend_conformance.py](tests/_backend_conformance.py)
- [tests/test_backend_conformance.py](tests/test_backend_conformance.py)
- [tests/test_embedding_wrapper.py](tests/test_embedding_wrapper.py)
- [tests/test_milvus_backend.py](tests/test_milvus_backend.py)
- [tests/test_mine_file_errors.py](tests/test_mine_file_errors.py)
- [tests/test_pgvector_backend.py](tests/test_pgvector_backend.py)
- [tests/test_qdrant_backend.py](tests/test_qdrant_backend.py)
- [tests/test_qdrant_bulk_metadata_scroll.py](tests/test_qdrant_bulk_metadata_scroll.py)

</details>



This parent page provides an overview of the pluggable storage backend abstraction, the backend registry, and the shared palace operation logic contained within `mempalace/palace/`. MemPalace separates high-level domain operations (such as mining, search, and graph traversal) from the underlying storage mechanism via a clean abstract interface [mempalace/backends/base.py:1-14](). 

For deep technical dives into specific backends, configuration, embeddings, and adapters, refer to the child pages:
- **[ChromaDB Backend](#7.1)** — ChromaBackend/ChromaCollection internals, preflight validation, and HNSW quarantine checks.
- **[Alternative Backends: SQLite-Exact, pgvector, Qdrant, Milvus, Rust](#7.2)** — Non-Chroma backends, remote adapters, embedding wrappers, and the conformance test suite.
- **[Configuration System](#7.3)** — `MempalaceConfig` resolution order, XDG paths, validation, and project configuration files.
- **[Embeddings & Model Loading](#7.4)** — Local model selection, pinning, ONNX/CoreML paths, and embedder identity sidecars.
- **[Source Adapter Plugin Framework](#7.5)** — RFC 002 source adapters, entry-point discovery, and transform tracking.

---

## Pluggable Storage Backends

MemPalace defines its storage contract in `mempalace/backends/base.py`, establishing `BaseBackend` as the per-palace factory and `BaseCollection` as the per-collection read/write interface [mempalace/backends/base.py:3-14](). Backends are selected via an environment variable, configuration file, or explicit CLI/MCP flag, resolved through the backend registry [mempalace/backends/registry.py:1-13]().

Typed result dataclasses such as `QueryResult` and `GetResult` decouple backend data fetching from application logic, replacing raw dictionary returns with strongly-typed structures [mempalace/backends/base.py:7-14](). Backends can either manage their own embeddings or use the `EmbeddingCollection` wrapper to compute vectors locally prior to writes [mempalace/backends/embedding_wrapper.py:1-14]().

For details on ChromaDB implementation, see **[ChromaDB Backend](#7.1)**. For alternative vector stores and the conformance suite, see **[Alternative Backends: SQLite-Exact, pgvector, Qdrant, Milvus, Rust](#7.2)**.

Sources:
* [mempalace/backends/base.py:1-214]()
* [mempalace/backends/registry.py:1-172]()
* [mempalace/backends/embedding_wrapper.py:1-150]()

---

## Palace Operations Package (`mempalace/palace/`)

The `mempalace/palace/` package groups shared utilities for writing, locking, collection initialization, and closet index maintenance [mempalace/palace/__init__.py](). It coordinates safe concurrent access across miners, searchers, and MCP tools.

Concurrency control is managed via file-based locking (`mine_palace_lock`) using `fcntl` on POSIX systems and `msvcrt` on Windows to prevent race conditions during HNSW updates or bulk writes [mempalace/palace/palace_lock.py:1-145](). The package also handles SQLite integrity checks, FTS5 auto-healing, and duplicate detection during project mining [mempalace/palace/mined.py:1-140]().

Sources:
* [mempalace/palace/palace_lock.py:1-145]()
* [mempalace/palace/mined.py:1-140]()

---

## Configuration & Model Loading

Storage behavior, paths, and model parameters are controlled by `MempalaceConfig`, which implements a strict configuration resolution order (environment variables > project-level `mempalace.yaml` > user settings > built-in defaults) [mempalace/config.py](). 

Embedding generation and model pinning are managed via `embedding.py` and dedicated ONNX graph runtimes, ensuring that vector dimensions remain synchronized across database opens [mempalace/embedding.py]().

For details on configuration rules, see **[Configuration System](#7.3)**. For embedding pipelines, see **[Embeddings & Model Loading](#7.4)**.

Sources:
* [mempalace/config.py]()
* [mempalace/embedding.py]()

---

## Source Adapters

To ingest heterogeneous data sources (git repositories, chat transcripts, documents), MemPalace implements an extensible RFC 002 source adapter plugin architecture [mempalace/sources/base.py](). Adapters register via entry points, translating external formats into normalized text chunks and structured metadata records.

For details on building and invoking source adapters, see **[Source Adapter Plugin Framework](#7.5)**.

Sources:
* [mempalace/sources/base.py]()

---

## Architecture: Natural Language to Code Mapping

### Backend Resolution Flow
Mapping user intent and configuration states to concrete backend collections.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq[""Initialize Palace with Chroma""]
        EnvSetting[""Configure External Qdrant/PgVector""]
    end

    subgraph "Code Entity Space"
        Resolver["registry.py: resolve_backend_for_palace()"]
        GetBackend["registry.py: get_backend()"]
        ChromaFactory["ChromaBackend: get_collection()"]
        RemoteFactory["QdrantBackend / PgVectorBackend: get_collection()"]
        Wrapper["EmbeddingCollection: wrapper"]
    end

    UserReq --> Resolver
    EnvSetting --> Resolver
    Resolver --> GetBackend
    GetBackend -- ""if chroma"" --> ChromaFactory
    GetBackend -- ""if remote/explicit"" --> RemoteFactory
    RemoteFactory --> Wrapper
```
Sources:
* [mempalace/backends/registry.py:1-172]()
* [mempalace/backends/base.py:1-100]()
* [mempalace/backends/embedding_wrapper.py:144-183]()

### Concurrency and Locking Flow
Preventing data corruption and runaway write collisions during ingestion.

```mermaid
graph LR
    subgraph "Natural Language Space"
        MineAction[""Run mempalace mine""]
        ConcurrentWrite[""Concurrent MCP Tool Write""]
    end

    subgraph "Code Entity Space"
        LockModule["palace_lock.py: mine_palace_lock()"]
        LockError["palace_lock.py: MineAlreadyRunning"]
        CollectionUpsert["BaseCollection: upsert()"]
    end

    MineAction --> LockModule
    ConcurrentWrite --> LockModule
    LockModule -- ""If locked by another process"" --> LockError
    LockModule -- ""If lock acquired or re-entrant"" --> CollectionUpsert
```
Sources:
* [mempalace/palace/palace_lock.py:1-145]()
* [mempalace/backends/base.py:170-200]()

---

