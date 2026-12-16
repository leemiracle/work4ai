<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openviking/server/routers/tasks.py](openviking/server/routers/tasks.py)
- [openviking/service/core.py](openviking/service/core.py)
- [openviking/service/task_store.py](openviking/service/task_store.py)
- [openviking/service/task_tracker.py](openviking/service/task_tracker.py)
- [openviking/storage/queuefs/queue_manager.py](openviking/storage/queuefs/queue_manager.py)
- [openviking_cli/utils/config/queue_worker_config.py](openviking_cli/utils/config/queue_worker_config.py)
- [tests/storage/test_queue_manager.py](tests/storage/test_queue_manager.py)
- [tests/test_session_task_tracking.py](tests/test_session_task_tracking.py)
- [tests/test_task_tracker.py](tests/test_task_tracker.py)

</details>



OpenViking implements a multi-layered architecture that separates client interfaces, business logic, storage abstraction, and backend implementations. This design enables flexible deployment modes (embedded, HTTP server, CLI) while providing a unified context management interface for AI agents.

This page provides a technical overview of the core architecture. For detailed information about specific components, see the sub-pages:
- **System Overview** ([System Overview](#3.1)) — `OpenVikingService` initialization, component orchestration, service registry.
- **Client Layer** ([Client Layer](#3.2)) — Client architecture, `BaseClient` interface, embedded vs HTTP modes.
- **Service Layer** ([Service Layer](#3.3)) — Service responsibilities (`FSService`, `ResourceService`, `SearchService`, `SessionService`, etc.).
- **Viking Filesystem** ([Viking Filesystem (VikingFS)](#3.4)) — `VikingFS` abstraction, URI handling, AGFS integration.
- **Vector Database Layer** ([Vector Database Layer](#3.5)) — `VikingVectorIndexBackend`, multi-tenancy, collection adapters.
- **Three-Level Context Model** ([Three-Level Context Model (L0/L1/L2)](#3.6)) — L0/L1/L2 hierarchical model, progressive loading.
- **Data Flow Pipeline** ([Data Flow and Processing Pipeline](#3.7)) — End-to-end resource processing, queue-based async operations.

---

## System Architecture Overview

OpenViking's architecture consists of four primary layers that collaboratively provide a context database tailored for AI agents.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        AsyncOpenViking["AsyncOpenViking<br/>async_client.py"]
        SyncOpenViking["SyncOpenViking<br/>sync_client.py"]
        AsyncHTTPClient["AsyncHTTPClient<br/>openviking_sdk/client/http.py"]
        OvCLI["ov CLI<br/>crates/ov_cli/src/main.rs"]
    end
    
    subgraph ServiceLayer["Service Layer - openviking/service/"]
        OpenVikingService["OpenVikingService<br/>service/core.py"]
        FSService["FSService<br/>service/fs_service.py"]
        ResourceService["ResourceService<br/>service/resource_service.py"]
        SearchService["SearchService<br/>service/search_service.py"]
        SessionService["SessionService<br/>service/session_service.py"]
        PackService["PackService<br/>service/pack_service.py"]
        DebugService["DebugService<br/>service/debug_service.py"]
    end
    
    subgraph InfraLayer["Infrastructure Layer - openviking/storage/"]
        VikingFS["VikingFS<br/>storage/viking_fs.py"]
        VikingDBManager["VikingDBManager<br/>storage/vikingdb_manager.py"]
        QueueManager["QueueManager<br/>storage/queuefs/queue_manager.py"]
    end
    
    subgraph BackendLayer["Backend Implementations"]
        AGFSClient["RAGFSBindingClient<br/>pyagfs/"]
        VikingVectorBackend["VikingVectorIndexBackend<br/>storage/viking_vector_index_backend.py"]
        CollectionAdapters["Collection Adapters<br/>storage/vectordb_adapters/"]
    end
    
    subgraph AIServices["AI/ML Services"]
        Embedder["EmbedderBase<br/>models/embedder/base.py"]
        VLMProvider["VLM Configuration<br/>ov.conf"]
    end
    
    AsyncOpenViking --> OpenVikingService
    SyncOpenViking --> AsyncOpenViking
    AsyncHTTPClient --> OpenVikingService
    OvCLI --> AsyncHTTPClient
    
    OpenVikingService --> FSService
    OpenVikingService --> ResourceService
    OpenVikingService --> SearchService
    OpenVikingService --> SessionService
    OpenVikingService --> PackService
    OpenVikingService --> DebugService
    
    FSService --> VikingFS
    ResourceService --> VikingFS
    ResourceService --> VikingDBManager
    SearchService --> VikingFS
    SessionService --> VikingFS
    
    VikingFS --> VikingDBManager
    VikingDBManager --> QueueManager
    VikingDBManager --> VikingVectorBackend
    VikingVectorBackend --> CollectionAdapters
    
    ResourceService --> Embedder
    SessionService --> VLMProvider
```

**Sources:** [openviking/service/core.py:89-118](), [openviking/storage/queuefs/queue_manager.py:79-87](), [openviking/storage/viking_vector_index_backend.py:132-168]()

### Architecture Layers

| Layer                | Responsibility                                   | Key Components                               | Details                    |
|----------------------|------------------------------------------------|----------------------------------------------|----------------------------|
| **Client Layer**      | User-facing APIs, protocol adapters             | `AsyncOpenViking`, `AsyncHTTPClient`, `ov` CLI | See page 3.2               |
| **Service Layer**     | Business logic orchestration, resource lifecycle | `OpenVikingService`, `FSService`, `ResourceService`, `SearchService`, `SessionService`, etc. | See page 3.3               |
| **Infrastructure Layer** | Storage abstraction, async processing, multi-tenancy | `VikingFS`, `VikingDBManager`, `QueueManager` | See pages 3.4, 3.5         |
| **Backend Layer**     | Physical storage, indexing, embedding computation | RAGFS Client (Rust binding), `VikingVectorIndexBackend` | See pages 3.4, 3.5         |
| **AI/ML Services**    | Embedding generation, VLM interactions           | `EmbedderBase` hierarchy, VLM configuration | See page 4.5               |

**Sources:** [openviking/service/core.py:107-118](), [openviking/storage/viking_fs.py:40](), [openviking/storage/viking_vector_index_backend.py:132-155](), [openviking/storage/queuefs/queue_manager.py:153-173]()

---

## Component Interaction and Data Flow

### Request Processing Flow

The following diagram illustrates the typical flow of operations and component collaborations. For detailed initialization lifecycle and service orchestration, see [System Overview](#3.1).

```mermaid
sequenceDiagram
    participant Client as "BaseClient (SDK/CLI)"
    participant OVS as "OpenVikingService"
    participant RS as "ResourceService"
    participant VFS as "VikingFS"
    participant AGFS as "RAGFSBindingClient"
    participant VDBM as "VikingDBManager"
    participant QM as "QueueManager"
    
    Note over Client,QM: Resource Addition Flow
    Client->>OVS: add_resource(path, to)
    OVS->>RS: add_resource(path, to)
    RS->>VFS: write_file(uri, content)
    VFS->>AGFS: write(path, content)
    VFS->>QM: enqueue(EMBEDDING, EmbeddingMsg)
    Note over QM: QueueManager processes tasks asynchronously
    QM->>VDBM: upsert_vectors()
    
    Note over Client,QM: Semantic Search Flow
    Client->>OVS: find(query)
    OVS->>RS: find(query)
    RS->>VFS: find(query)
    VFS->>VDBM: search_collection(query_vector)
    VDBM-->>VFS: Matching URIs + scores
    VFS->>AGFS: read(uri) for L0/L1
    AGFS-->>VFS: .abstract.md / .overview.md content
    VFS-->>Client: Ranked Context results
```

**Sources:** [openviking/service/core.py:108-115](), [openviking/storage/viking_fs.py:40](), [openviking/storage/queuefs/queue_manager.py:157-173](), [openviking/storage/viking_vector_index_backend.py:34-66]()

### OpenVikingService Component Registry

`OpenVikingService` serves as the central orchestrator that composes all sub-services and manages infrastructure lifecycle.

| Property                    | Type                      | Purpose                                   | Reference                   |
|-----------------------------|---------------------------|-------------------------------------------|-----------------------------|
| `_fs_service`               | `FSService`               | File system operations (ls, tree, read)   | [openviking/service/core.py:116-118]()  |
| `_resource_service`         | `ResourceService`         | Resource ingestion and processing         | [openviking/service/core.py:122-124]()  |
| `_search_service`           | `SearchService`           | Semantic search and retrieval              | [openviking/service/core.py:120-121]()  |
| `_session_service`          | `SessionService`          | Session management and memory extraction  | [openviking/service/core.py:123]()      |
| `_viking_fs`                | `VikingFS`                | Virtual filesystem abstraction             | [openviking/service/core.py:97]()       |
| `_vikingdb_manager`         | `VikingDBManager`         | Vector database management                  | [openviking/service/core.py:96]()       |
| `_queue_manager`            | `QueueManager`            | Manages async task queues (Embedding/Semantic) | [openviking/service/core.py:95]()  |
| `_privacy_config_service`   | `UserPrivacyConfigService`| Privacy configuration management           | [openviking/service/core.py:107]()      |

**Sources:** [openviking/service/core.py:89-120]()

---

## Storage Layer Overview

OpenViking’s storage layer leverages a dual-backend design accessed through the `VikingFS` abstraction, integrating hierarchical content storage with semantic indexing for AI-powered retrieval.

### Dual-Backend Architecture

```mermaid
graph TB
    subgraph VikingFSLayer["VikingFS Abstraction"]
        VikingFS["VikingFS<br/>storage/viking_fs.py"]
        URIHandling["URI Handling<br/>viking:// resources/user/agent"]
        L0L1Reading["L0/L1 Tiered Loading<br/>.abstract.md / .overview.md"]
    end
    
    subgraph AGFSBackend["AGFS: Hierarchical File System"]
        RAGFSBinding["RAGFSBindingClient<br/>(Rust Binding)"]
        Backends["Local / S3 / Memory"]
    end
    
    subgraph VectorBackend["VectorDB: Semantic Index"]
        VikingDBManager["VikingDBManager<br/>storage/vikingdb_manager.py"]
        VectorIndexBackend["VikingVectorIndexBackend<br/>Facade"]
        Adapters["Collection Adapters<br/>(Volcengine, VikingDB, Local, cuVS)"]
    end
    
    subgraph QueueLayer["Asynchronous Processing"]
        QueueManager["QueueManager<br/>storage/queuefs/queue_manager.py"]
        Queues["Named Queues<br/>(Embedding, Semantic, AddResource, SessionCommit)"]
    end
    
    VikingFS --> RAGFSBinding
    VikingFS --> VikingDBManager
    
    VikingDBManager --> VectorIndexBackend
    VikingDBManager --> QueueManager
    VectorIndexBackend --> Adapters
    QueueManager --> Queues
```

**Sources:** [openviking/storage/viking_fs.py:40](), [openviking/storage/viking_vector_index_backend.py:132-155](), [openviking/storage/queuefs/queue_manager.py:79-87](), [openviking/storage/collection_schemas.py:114-120]()

### Storage Backend Characteristics

| Backend           | Purpose                 | Key Features                                          | Details    |
|-------------------|-------------------------|-------------------------------------------------------|------------|
| **AGFS (RAGFS)**  | Hierarchical content storage | URI-to-path mapping for `viking://` scheme, multi-tenant isolation, supports local, S3, and in-memory backends | See page 3.4 |
| **VectorDB**      | Semantic indexing       | Multi-tenant isolation with `_SingleAccountBackend`, supports dense, sparse, and hybrid embedding types | See page 3.5 |
| **QueueManager**  | Asynchronous processing | Background workers for embedding, semantic tasks, and resource ingestion queues | See page 3.7 |

**Sources:** [openviking/storage/viking_fs.py:40](), [openviking/storage/viking_vector_index_backend.py:132-155](), [openviking/storage/queuefs/queue_manager.py:157-173](), [openviking/storage/collection_schemas.py:114-120]()

---

## Multi-Tenancy and Authentication

Multi-tenancy is a fundamental design aspect of OpenViking, enforced end-to-end to isolate user data and access.

- **Identity Management**: `RequestContext` carries account and user identifiers with associated roles (e.g., USER, ADMIN, ROOT) ensuring API-level authorization checks [openviking/server/identity.py:18-21]().
- **Tenant-Aware VectorDB**: The `VikingVectorIndexBackend` implements a facade that delegates operations scoped by `bound_account_id` to per-tenant backends, guaranteeing data isolation [openviking/storage/viking_vector_index_backend.py:132-168]().
- **Unified Schema Enforcement**: The context collections incorporate `account_id` and `owner_user_id`, making it mandatory to index and query data within tenant boundaries [openviking/storage/collection_schemas.py:121-131]().
- **Access Control**: `AclManager` governs permission policies, supporting RBAC and ACL-based fine-grained access at the filesystem and vector index layers.

**Sources:** [openviking/storage/viking_vector_index_backend.py:132-168](), [openviking/storage/collection_schemas.py:121-131](), [openviking/server/identity.py:18-21]()

---

## Core Design Principles

1.  **Filesystem Paradigm for Context**  
    All context entities, whether they are resources, memories, or AI skills, are identified and accessed through a consistent `viking://` URI scheme. This uniform URI-based abstraction enables natural, hierarchical navigation and management of agent knowledge [README.md:32-34]().
2.  **Three-Level Tiered Content Model (L0/L1/L2)**  
    OpenViking organizes textual context into three progressive levels to optimize token usage and retrieval efficiency:  
    - **L0:** Abstracts, minimal metadata (e.g. `.abstract.md`)  
    - **L1:** Overviews, summaries (e.g. `.overview.md`)  
    - **L2:** Full detailed content (e.g. original files)  
    This tiered approach supports recursive directory retrieval with progressive loading to balance speed and completeness [README.md:73-77]().
3.  **Asynchronous, Queue-Based Processing**  
    High-latency operations such as document embedding, semantic tree generation, and session commit are offloaded to background workers managed by the `QueueManager`. This design improves responsiveness and fault isolation [openviking/storage/queuefs/queue_manager.py:79-87]().
4.  **Service Composition and Lifecycle Management**  
    `OpenVikingService` centrally composes and manages lifecycle events across sub-services like `ResourceService`, `FSService`, `SearchService`, and others, coordinating initialization, storage binding, and shutdown [openviking/service/core.py:66-150]().
5.  **Tenant-Aware Security**  
    The system enforces multi-tenancy not only at API boundaries but also deep inside vector index operations and filesystem abstractions, ensuring strict data isolation and authorization enforcement [openviking/storage/viking_vector_index_backend.py:132-168]().

**Sources:** [README.md:32-77](), [openviking/service/core.py:66-150](), [openviking/storage/queuefs/queue_manager.py:79-87]()

---

This high-level overview establishes the core architecture of OpenViking, linking users and agents to a powerful, scalable, and secure context management backend using layered abstractions and asynchronous processing.

For detailed technical descriptions, implementation specifics, and component APIs, please consult the child pages listed at the start of this section.

---

