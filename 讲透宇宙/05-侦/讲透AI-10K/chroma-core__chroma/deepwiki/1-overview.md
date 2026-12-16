<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [chromadb/__init__.py](chromadb/__init__.py)
- [clients/js/README.md](clients/js/README.md)
- [clients/js/examples/node/README.md](clients/js/examples/node/README.md)
- [clients/js/examples/node/app.js](clients/js/examples/node/app.js)
- [clients/js/examples/node/package.json](clients/js/examples/node/package.json)
- [clients/js/packages/chromadb-client/README.md](clients/js/packages/chromadb-client/README.md)
- [clients/js/packages/chromadb/README.md](clients/js/packages/chromadb/README.md)
- [clients/js/tsconfig.json](clients/js/tsconfig.json)
- [clients/js/tsup.config.ts](clients/js/tsup.config.ts)
- [clients/new-js/packages/chromadb/README.md](clients/new-js/packages/chromadb/README.md)
- [clients/new-js/packages/chromadb/package.json](clients/new-js/packages/chromadb/package.json)
- [deployments/aws/chroma.cf.json](deployments/aws/chroma.cf.json)
- [deployments/azure/chroma.tfvars.tf](deployments/azure/chroma.tfvars.tf)
- [deployments/azure/main.tf](deployments/azure/main.tf)
- [deployments/gcp/chroma.tfvars](deployments/gcp/chroma.tfvars)
- [deployments/gcp/main.tf](deployments/gcp/main.tf)
- [docs/mintlify/docs/overview/introduction.mdx](docs/mintlify/docs/overview/introduction.mdx)
- [docs/mintlify/integrations/frameworks/voltagent.mdx](docs/mintlify/integrations/frameworks/voltagent.mdx)
- [pull_request_template.md](pull_request_template.md)
- [rust/api-types/Cargo.toml](rust/api-types/Cargo.toml)
- [rust/api-types/src/get.rs](rust/api-types/src/get.rs)
- [rust/api-types/src/lib.rs](rust/api-types/src/lib.rs)
- [rust/chroma/Cargo.toml](rust/chroma/Cargo.toml)
- [rust/error/Cargo.toml](rust/error/Cargo.toml)
- [rust/frontend/Cargo.toml](rust/frontend/Cargo.toml)
- [rust/frontend/src/lib.rs](rust/frontend/src/lib.rs)
- [rust/frontend/src/types/errors.rs](rust/frontend/src/types/errors.rs)
- [rust/types/Cargo.toml](rust/types/Cargo.toml)
- [rust/types/src/lib.rs](rust/types/src/lib.rs)
- [rust/worker/Cargo.toml](rust/worker/Cargo.toml)

</details>



## Purpose and Scope

This page provides a high-level introduction to ChromaDB's architecture, core concepts, and operational patterns. It explains the system's component organization, data hierarchy, and execution flows at a conceptual level.

For detailed information about specific subsystems:
- Client APIs and language bindings: see [Client Libraries](#2)
- Internal service architecture: see [Type System and Data Model](#3)
- Data organization and multi-tenancy: see [API Layer](#4)
- Vector indexing and storage: see [Core Services](#5)
- Infrastructure and configuration: see [Data Operations](#6)

## What is ChromaDB

ChromaDB is a distributed vector database system designed for AI applications, providing storage, indexing, and retrieval of embeddings alongside their associated documents and metadata. The system enables semantic search, hybrid search (combining dense and sparse vectors), and filtered queries over large-scale vector datasets.

**Core Design Principles:**

1. **Log-Structured Architecture**: Writes append to an immutable write-ahead log (`wal3`), while reads query optimized segment indexes (HNSW, SPANN). Background compaction asynchronously materializes logs into segments.

2. **Separation of Concerns**: Specialized microservices handle different responsibilities:
   - `FrontendServer`: HTTP API gateway, authentication, routing.
   - `LogService`: Durable write-ahead log with S3 persistence.
   - `QueryService`: Vector similarity search execution (stateless, horizontally scalable).
   - `CompactionService`: Background segment materialization and garbage collection.
   - `SysDB`: Metadata storage for tenants, databases, collections, and segments.

3. **Flexible Deployment**: The same Rust codebase supports multiple deployment modes:
   - **Embedded**: Single-process via `RustBindingsAPI` (PyO3 FFI) [Cargo.toml:71]().
   - **Single-Node**: Docker Compose with all services.
   - **Distributed**: Kubernetes StatefulSets with service discovery via `MemberList` [Cargo.toml:111]().
   - **Cloud**: Fully managed with multi-region support (Spanner-backed SysDB) [Cargo.toml:92-94]().

4. **Polyglot Implementation**: Core services in Rust for performance, client libraries in Python, JavaScript, and Rust for ease of use.

Sources: [chromadb/__init__.py:1-270](), [Cargo.toml:1-127](), [rust/types/src/lib.rs:1-50]()

## System Architecture

ChromaDB's architecture follows a microservices pattern with clear separation between client SDKs, API/frontend layer, metadata coordination, data processing, and persistence.

### High-Level Component Architecture

**Overall System Architecture**

```mermaid
graph TB
    subgraph ClientSDKs["Client SDKs"]
        PythonClient["Python Client<br/>chromadb.Client<br/>chromadb/__init__.py"]
        JSClient["JavaScript Client<br/>chromadb-client<br/>clients/new-js/packages/chromadb"]
        RustClient["Rust Client<br/>ChromaHttpClient<br/>rust/chroma"]
    end
    
    subgraph APIFrontend["API/Frontend Layer"]
        FastAPIServer["FastAPI Server<br/>chromadb.server.fastapi<br/>Python Implementation"]
        RustFrontend["Rust Frontend Service<br/>FrontendServer<br/>rust/frontend/src/server.rs"]
        Auth["Authentication<br/>& Authorization"]
        RateLimit["Rate Limiting<br/>& Quotas"]
    end
    
    subgraph MetadataCoord["Metadata & Coordination"]
        SysDB["SysDB Service<br/>Collection & Segment Metadata<br/>rust/sysdb"]
        Coordinator["Coordinator<br/>Catalog & Transaction Management"]
    end
    
    subgraph DataProcessing["Data Processing Layer"]
        QueryService["Query Service<br/>KNN Search & Filtering<br/>rust/worker/src/bin/query_service.rs"]
        CompactionService["Compaction Service<br/>Background Data Consolidation<br/>rust/worker/src/bin/compaction_service.rs"]
        GarbageCollector["Garbage Collector<br/>Version Cleanup"]
        WorkQueueService["Work Queue Service<br/>Async Task Execution<br/>rust/worker/src/bin/work_queue_service.rs"]
    end
    
    subgraph Persistence["Persistence Layer"]
        LogService["Log Service<br/>Write-Ahead Log<br/>rust/log-service/src/lib.rs"]
        Storage["Storage Layer<br/>S3/GCS/Local<br/>rust/storage"]
        MetaDB[("PostgreSQL/SQLite/Spanner<br/>System Metadata")]
    end
    
    subgraph Indexing["Indexing & Vector Storage"]
        HNSW["HNSW Index<br/>Dense Vectors<br/>rust/index"]
        SPANN["SPANN Index<br/>Hierarchical ANN<br/>rust/segment"]
        SparseIndex["Sparse Vector Index<br/>BM25 Support"]
        Blockstore["Blockstore<br/>Arrow Format<br/>rust/blockstore"]
    end
    
    PythonClient -->|"HTTP/gRPC"| FastAPIServer
    JSClient -->|HTTP| FastAPIServer
    RustClient -->|HTTP| RustFrontend
    
    FastAPIServer --> Auth
    RustFrontend --> Auth
    Auth --> RateLimit
    
    FastAPIServer --> SysDB
    RustFrontend --> SysDB
    
    RustFrontend -->|"Query Requests"| QueryService
    RustFrontend -->|"Write Operations"| LogService
    
    SysDB --> Coordinator
    Coordinator --> MetaDB
    
    QueryService --> SysDB
    QueryService --> Storage
    QueryService --> HNSW
    QueryService --> SPANN
    
    CompactionService --> SysDB
    CompactionService --> LogService
    CompactionService --> Storage
    CompactionService --> HNSW
    CompactionService --> SPANN
    
    LogService --> Storage
    
    HNSW --> Blockstore
    SPANN --> Blockstore
    Blockstore --> Storage

    GarbageCollector --> SysDB
    GarbageCollector --> Storage

    WorkQueueService --> SysDB
    WorkQueueService --> Storage
```

Sources: [rust/frontend/src/lib.rs:47-116](), [rust/frontend/src/server.rs:9-30](), [Cargo.toml:96-129](), [chromadb/__init__.py:172-260](), [clients/new-js/packages/chromadb/package.json:1-88](), [rust/worker/Cargo.toml:9-28]()

## Core Concepts

### Multi-Tenancy Hierarchy

ChromaDB implements a three-level organizational hierarchy to support multi-tenant deployments with strong isolation guarantees.

```mermaid
graph TB
    subgraph "Tenant Layer"
        T1["Tenant<br/>chroma_types::Tenant<br/>ID: tenant_name"]
    end
    
    subgraph "Database Layer"
        T1 --> D1["Database<br/>chroma_types::Database<br/>UUID: database_id"]
    end
    
    subgraph "Collection Layer"
        D1 --> C1["Collection<br/>chroma_types::Collection<br/>UUID: collection_id"]
    end
    
    subgraph "Segment Layer"
        C1 --> S1["Vector Segment<br/>Type: HNSW"]
        C1 --> S2["Metadata Segment<br/>Type: BLOCKFILE_METADATA"]
    end
```

Sources: [chromadb/api/types.py:1-49](), [rust/types/src/lib.rs:1-43]()

### Data model and Types

| Entity | Rust Type | Description |
|--------|-----------|-------------|
| **Tenant** | `Tenant` | Top-level isolation boundary |
| **Database** | `Database` | Logical grouping within tenant |
| **Collection** | `Collection` | Container for vectors and metadata |
| **Segment** | `Segment` | Physical storage unit (HNSW, Metadata, etc.) |
| **Log Record** | `LogRecord` | Write-ahead log entry for atomicity |

Sources: [rust/api-types/src/lib.rs:1-11](), [chromadb/api/types.py:16-49]()

### Data Write & Query Flow

ChromaDB implements a log-structured architecture where writes append to a write-ahead log (WAL) for durability, while queries read from compacted segments in S3.

**Write Path**

```mermaid
sequenceDiagram
    participant Client
    participant Frontend as "FrontendServer"
    participant SysDB as "SysDB"
    participant Log as "LogService"
    participant Storage as "S3 Storage"
    
    Client->>Frontend: "POST /collections/{id}/add"
    Frontend->>SysDB: "Get Collection Metadata"
    Frontend->>Log: "push_logs(OperationRecords)"
    Log->>Storage: "Persist WAL Entries (wal3)"
    Log-->>Frontend: Success
    Frontend-->>Client: "201 Created"
```

Sources: [rust/frontend/src/server.rs:1-116](), [rust/log-service/src/lib.rs:1-20](), [Cargo.toml:128]()

## Deployment Modes

ChromaDB supports several deployment patterns, from local development to global scale.

| Mode | Implementation | Persistence | Use Case |
|------|----------------|-------------|----------|
| **Ephemeral** | `EphemeralClient` | In-memory | Testing/Notebooks |
| **Persistent** | `PersistentClient` | Local Disk (SQLite) | Local Dev |
| **Single-Node** | `docker-compose` | Local S3/Postgres | Small Production |
| **Distributed** | Kubernetes | S3/Postgres/Spanner | Enterprise Scale |

Sources: [chromadb/__init__.py:172-231](), [deployments/aws/chroma.cf.json:1-36](), [deployments/gcp/main.tf:1-143](), [deployments/azure/main.tf:1-211]()

## Key Subsystems

### Frontend Server
The Rust-based `FrontendServer` implements the HTTP REST API gateway. It handles authentication via `AuthenticateAndAuthorize` and quota enforcement via `QuotaEnforcer` [rust/frontend/src/lib.rs:47-57]().

### Log Service (wal3)
Implements durable write-ahead logging. It is defined in the `wal3` crate and utilized by the `chroma-log-service` [Cargo.toml:128]().

### Storage & Indexing
ChromaDB uses a blockstore architecture [Cargo.toml:100]() for efficient record management and supports multiple vector index types including HNSW [Cargo.toml:79]() and SPANN [Cargo.toml:113]().

### Deployment Infrastructure
Deployment is supported across major cloud providers using Terraform and CloudFormation templates:
- **AWS**: CloudFormation stack [deployments/aws/chroma.cf.json:1-241]().
- **GCP**: Terraform with `google_compute_instance` [deployments/gcp/main.tf:85-137]().
- **Azure**: Terraform with `azurerm_linux_virtual_machine` [deployments/azure/main.tf:149-205]().

Sources: [Cargo.toml:96-129](), [rust/frontend/src/lib.rs:47-116](), [deployments/aws/chroma.cf.json:1-50]()

---

