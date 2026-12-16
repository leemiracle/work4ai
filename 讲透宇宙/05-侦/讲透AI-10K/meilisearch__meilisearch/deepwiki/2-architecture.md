<!-- source: DeepWiki mcp.deepwiki.com · repo meilisearch/meilisearch · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/build-info/Cargo.toml](crates/build-info/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/file-store/Cargo.toml](crates/file-store/Cargo.toml)
- [crates/flatten-serde-json/Cargo.toml](crates/flatten-serde-json/Cargo.toml)
- [crates/index-scheduler/Cargo.toml](crates/index-scheduler/Cargo.toml)
- [crates/index-scheduler/src/insta_snapshot.rs](crates/index-scheduler/src/insta_snapshot.rs)
- [crates/index-scheduler/src/lib.rs](crates/index-scheduler/src/lib.rs)
- [crates/index-scheduler/src/scheduler/mod.rs](crates/index-scheduler/src/scheduler/mod.rs)
- [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs](crates/index-scheduler/src/scheduler/process_snapshot_creation.rs)
- [crates/index-scheduler/src/test_utils.rs](crates/index-scheduler/src/test_utils.rs)
- [crates/json-depth-checker/Cargo.toml](crates/json-depth-checker/Cargo.toml)
- [crates/meilisearch-auth/Cargo.toml](crates/meilisearch-auth/Cargo.toml)
- [crates/meilisearch-types/Cargo.toml](crates/meilisearch-types/Cargo.toml)
- [crates/meilisearch/Cargo.toml](crates/meilisearch/Cargo.toml)
- [crates/meilisearch/src/lib.rs](crates/meilisearch/src/lib.rs)
- [crates/meilitool/Cargo.toml](crates/meilitool/Cargo.toml)
- [crates/milli/Cargo.toml](crates/milli/Cargo.toml)
- [crates/openapi-generator/Cargo.toml](crates/openapi-generator/Cargo.toml)
- [crates/tracing-trace/Cargo.toml](crates/tracing-trace/Cargo.toml)
- [crates/xtask/Cargo.toml](crates/xtask/Cargo.toml)

</details>



## Purpose and Scope

This document provides a system-level overview of Meilisearch's architecture, describing the layered design from the HTTP API layer through orchestration to the core search engine and persistent storage. It identifies the major architectural components, their responsibilities, and how they interact.

For detailed information about specific layers, see:
- HTTP Server implementation: [HTTP Server Layer](#2.1)
- Task queue and background processing: [Index Scheduler](#2.2)
- Core search engine internals: [Search Engine Core (milli)](#2.3)
- Persistent storage architecture: [Data Storage](#2.4)

For workspace organization and crate dependencies, see [Workspace Structure](#1.2). For technology stack details, see [Technology Stack](#1.1).

---

## Layered Architecture

Meilisearch follows a layered architecture pattern that separates concerns across five primary layers:

```mermaid
graph TB
    subgraph "Layer 1: Interface Layer"
        HTTP["HTTP Server<br/>(actix-web)<br/>meilisearch crate"]
        CLI["CLI Tools<br/>meilitool crate"]
    end
    
    subgraph "Layer 2: Application Layer"
        Routes["API Routes<br/>routes module"]
        Auth["Authentication<br/>meilisearch-auth"]
        Analytics["Analytics<br/>analytics module"]
    end
    
    subgraph "Layer 3: Orchestration Layer"
        Scheduler["IndexScheduler<br/>index-scheduler crate"]
        Features["Feature Flags<br/>InstanceFeatures<br/>RuntimeFeatures"]
        FileStore["File Management<br/>file-store crate"]
    end
    
    subgraph "Layer 4: Engine Layer"
        Milli["Search Engine<br/>milli crate<br/>Index struct"]
        Embedders["Vector Embeddings<br/>RuntimeEmbedders"]
        Settings["Settings Management<br/>IndexSettings"]
    end
    
    subgraph "Layer 5: Storage Layer"
        LMDB["LMDB Databases<br/>heed wrapper<br/>tasks, indexes, auth"]
        FileSystem["File Store<br/>Update files<br/>Documents"]
        S3["S3 Storage<br/>Enterprise"]
    end
    
    HTTP --> Routes
    CLI --> Scheduler
    Routes --> Auth
    Routes --> Analytics
    Routes --> Scheduler
    
    Scheduler --> Features
    Scheduler --> FileStore
    Scheduler --> Milli
    
    Milli --> Embedders
    Milli --> Settings
    
    Scheduler --> LMDB
    Auth --> LMDB
    Milli --> LMDB
    FileStore --> FileSystem
    Scheduler --> S3
```

**Sources:** [Cargo.toml:3-26](), [crates/meilisearch/src/lib.rs:149-174](), [crates/index-scheduler/src/lib.rs:5-22](), [crates/milli/Cargo.toml:1-12]()

### Layer Responsibilities

| Layer | Primary Components | Responsibilities |
|-------|-------------------|------------------|
| **Interface Layer** | `meilisearch` crate, `meilitool` crate | Accept HTTP requests, parse CLI commands, route to appropriate handlers |
| **Application Layer** | Route handlers, `meilisearch-auth`, Analytics | Request validation, authentication/authorization, telemetry, business logic |
| **Orchestration Layer** | `index-scheduler`, `file-store`, Feature flags | Task queue management, batch processing, file lifecycle, feature gating |
| **Engine Layer** | `milli`, Embedders, Settings | Document indexing, search execution, vector operations, configuration |
| **Storage Layer** | LMDB (via `heed`), File system, S3 | Data persistence, transactional consistency, file storage |

**Sources:** [Cargo.toml:3-26](), [crates/meilisearch/Cargo.toml:15-114](), [crates/index-scheduler/Cargo.toml:13-49](), [crates/milli/Cargo.toml:14-125]()

---

## Core Components

### Interface Layer Components

The interface layer provides entry points into the system:

#### HTTP Server (`meilisearch` crate)

The primary interface is an HTTP API server built with `actix-web`. The server is initialized in the `meilisearch` crate and exposes RESTful endpoints.

**Key Code Entities:**
- Main server setup: [crates/meilisearch/src/lib.rs:136-174]()
- Route registration: [crates/meilisearch/src/lib.rs:151-152]()
- Server configuration: `Opt` struct in [crates/meilisearch/src/option.rs]()

The server supports configuration via command-line arguments, environment variables, and configuration files.

#### CLI Tools (`meilitool` crate)

Administrative command-line tools for maintenance operations.

**Key Code Entities:**
- Tool entry point: [crates/meilitool/Cargo.toml:1-12]()

**Sources:** [crates/meilisearch/Cargo.toml:22-28](), [crates/meilitool/Cargo.toml:1-12]()

### Application Layer Components

#### Route Handlers

Route handlers are organized by resource type and registered using the `Routes` trait.

**Key Code Entities:**
- Route registration: [crates/meilisearch/src/lib.rs:151]() (`<routes::MeilisearchApi as Routes>::configure`)
- Middleware (Metrics, CORS, Compression): [crates/meilisearch/src/lib.rs:162-173]()

#### Authentication (`meilisearch-auth` crate)

The authentication system manages API keys and tenant tokens, providing an `AuthController` used by the API routes.

**Key Code Entities:**
- `AuthController` initialization: [crates/meilisearch/src/lib.rs:44]()
- Auth Environment: [crates/meilisearch/src/lib.rs:44]() (`open_auth_store_env`)

**Sources:** [crates/meilisearch/src/lib.rs:44](), [crates/meilisearch/src/lib.rs:151-173]()

### Orchestration Layer Components

#### IndexScheduler

The `IndexScheduler` is the central orchestrator for all asynchronous operations, managing the task queue and batch processing.

```mermaid
graph TB
    subgraph "IndexScheduler Structure"
        Env["env: Env<br/>LMDB environment"]
        ProcessingTasks["processing_tasks: Arc<RwLock<ProcessingTasks>>"]
        Queue["queue: Queue<br/>TaskQueue & BatchQueue"]
        Mapper["index_mapper: IndexMapper<br/>Index management"]
    end
    
    subgraph "Core Methods"
        Tick["tick()<br/>Main scheduler loop"]
        CreateBatch["create_next_batch()<br/>Autobatching logic"]
        ProcessBatch["process_batch()<br/>Execute batch"]
    end
    
    Tick --> CreateBatch
    CreateBatch --> ProcessBatch
    ProcessBatch --> ProcessingTasks
```

**Key Code Entities:**
- `IndexScheduler` struct: [crates/index-scheduler/src/lib.rs:174-213]()
- `tick()` method: [crates/index-scheduler/src/scheduler/mod.rs:168-208]()
- `IndexSchedulerOptions`: [crates/index-scheduler/src/lib.rs:115-170]()

The scheduler maintains several LMDB databases for tasks, batches, and index mapping.

**Sources:** [crates/index-scheduler/src/lib.rs:174-213](), [crates/index-scheduler/src/scheduler/mod.rs:168-208]()

### Engine Layer Components

#### Milli (`milli` crate)

The core search engine providing indexing and search capabilities. It utilizes LMDB for low-level storage.

**Key Code Entities:**
- `Index` struct: [crates/index-scheduler/src/lib.rs:74]()
- Indexer Configuration: [crates/index-scheduler/src/lib.rs:69]() (`IndexerConfig`)
- Vector Search: Integration with `arroy` and `hannoy` [crates/milli/Cargo.toml:94-95]()

#### Vector Subsystem

Vector search capabilities are provided through multiple embedder implementations.

**Key Code Entities:**
- `Embedder` and `RuntimeEmbedders`: [crates/index-scheduler/src/lib.rs:71-73]()
- Vector Storage: `arroy` [crates/milli/Cargo.toml:94]()

**Sources:** [crates/index-scheduler/src/lib.rs:69-74](), [crates/milli/Cargo.toml:94-95]()

---

## Data Persistence and Storage

Meilisearch uses a multi-faceted storage approach:

| Storage Type | Purpose | Component |
|--------------|---------|-----------|
| **LMDB (heed)** | Tasks, Batches, Index Metadata, Inverted Index | `IndexScheduler`, `milli` |
| **File Store** | Update payloads, export files | `file-store` crate |
| **S3** | Snapshot persistence (Enterprise) | `IndexScheduler` |

### LMDB Environment Layout

```mermaid
graph LR
    subgraph "IndexScheduler Env"
        TDB["tasks<br/>Database"]
        BDB["batches<br/>Database"]
        IMDB["index-mapper<br/>Database"]
    end
    
    subgraph "Index Env (Milli)"
        Docs["documents<br/>Database"]
        Words["word_docids<br/>Database"]
        Vectors["vector_arroy<br/>Database"]
    end
```

**Key Code Entities:**
- Task Database names: [crates/index-scheduler/src/lib.rs:105-112]()
- Snapshot to S3: [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:88-102]()

**Sources:** [crates/index-scheduler/src/lib.rs:105-112](), [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:81-103]()

---

## Architectural Patterns

### Asynchronous Task Processing

Meilisearch processes all destructive operations (document addition, settings updates) asynchronously via a `tick` loop in the `IndexScheduler`.

**Pattern:**
1. API handler enqueues a `Task`.
2. `IndexScheduler::tick()` wakes up.
3. `create_next_batch()` groups compatible tasks.
4. `process_batch()` executes the operations against `milli`.

**Sources:** [crates/index-scheduler/src/lib.rs:10-21](), [crates/index-scheduler/src/scheduler/mod.rs:168-191]()

### Shared Type System

The `meilisearch-types` crate provides a unified type system for tasks, errors, and indexing structures, ensuring consistency between the HTTP layer and the core engine.

**Key Code Entities:**
- `Task` definition: [crates/index-scheduler/src/lib.rs:81]()
- `Batch` definition: [crates/index-scheduler/src/lib.rs:59]()

**Sources:** [crates/index-scheduler/src/lib.rs:59-81]()

---

