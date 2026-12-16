# Page: Overview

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

# Page: Client Libraries

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/__init__.py](chromadb/__init__.py)
- [chromadb/api/__init__.py](chromadb/api/__init__.py)
- [chromadb/api/async_api.py](chromadb/api/async_api.py)
- [chromadb/api/async_client.py](chromadb/api/async_client.py)
- [chromadb/api/async_fastapi.py](chromadb/api/async_fastapi.py)
- [chromadb/api/client.py](chromadb/api/client.py)
- [chromadb/api/fastapi.py](chromadb/api/fastapi.py)
- [chromadb/api/models/AsyncCollection.py](chromadb/api/models/AsyncCollection.py)
- [chromadb/api/models/Collection.py](chromadb/api/models/Collection.py)
- [chromadb/api/segment.py](chromadb/api/segment.py)
- [chromadb/api/types.py](chromadb/api/types.py)
- [chromadb/db/__init__.py](chromadb/db/__init__.py)
- [chromadb/server/fastapi/__init__.py](chromadb/server/fastapi/__init__.py)
- [chromadb/server/fastapi/types.py](chromadb/server/fastapi/types.py)
- [chromadb/test/test_api.py](chromadb/test/test_api.py)
- [clients/js/DEVELOP.md](clients/js/DEVELOP.md)
- [clients/js/package.json](clients/js/package.json)
- [clients/js/packages/chromadb-client/package.json](clients/js/packages/chromadb-client/package.json)
- [clients/js/packages/chromadb-core/package.json](clients/js/packages/chromadb-core/package.json)
- [clients/js/packages/chromadb-core/src/ChromaClient.ts](clients/js/packages/chromadb-core/src/ChromaClient.ts)
- [clients/js/packages/chromadb-core/src/Collection.ts](clients/js/packages/chromadb-core/src/Collection.ts)
- [clients/js/packages/chromadb-core/test/auth.basic.test.ts](clients/js/packages/chromadb-core/test/auth.basic.test.ts)
- [clients/js/packages/chromadb-core/test/collection.client.test.ts](clients/js/packages/chromadb-core/test/collection.client.test.ts)
- [clients/js/packages/chromadb/package.json](clients/js/packages/chromadb/package.json)
- [clients/js/pnpm-lock.yaml](clients/js/pnpm-lock.yaml)
- [clients/new-js/packages/chromadb/examples/conditional-transactions.ts](clients/new-js/packages/chromadb/examples/conditional-transactions.ts)
- [clients/new-js/packages/chromadb/package.json](clients/new-js/packages/chromadb/package.json)
- [clients/new-js/packages/chromadb/src/chroma-client.ts](clients/new-js/packages/chromadb/src/chroma-client.ts)
- [clients/new-js/packages/chromadb/src/chroma-fetch.ts](clients/new-js/packages/chromadb/src/chroma-fetch.ts)
- [clients/new-js/packages/chromadb/src/collection-configuration.ts](clients/new-js/packages/chromadb/src/collection-configuration.ts)
- [clients/new-js/packages/chromadb/src/collection.ts](clients/new-js/packages/chromadb/src/collection.ts)
- [clients/new-js/packages/chromadb/src/embedding-function.ts](clients/new-js/packages/chromadb/src/embedding-function.ts)
- [clients/new-js/packages/chromadb/src/errors.ts](clients/new-js/packages/chromadb/src/errors.ts)
- [clients/new-js/packages/chromadb/src/index.ts](clients/new-js/packages/chromadb/src/index.ts)
- [clients/new-js/packages/chromadb/src/schema.ts](clients/new-js/packages/chromadb/src/schema.ts)
- [clients/new-js/packages/chromadb/test/collection.handle.test.ts](clients/new-js/packages/chromadb/test/collection.handle.test.ts)
- [clients/new-js/packages/chromadb/test/conditional-transaction.test.ts](clients/new-js/packages/chromadb/test/conditional-transaction.test.ts)
- [clients/new-js/packages/chromadb/test/schema.test.ts](clients/new-js/packages/chromadb/test/schema.test.ts)
- [deployments/aws/chroma.cf.json](deployments/aws/chroma.cf.json)
- [deployments/azure/chroma.tfvars.tf](deployments/azure/chroma.tfvars.tf)
- [deployments/azure/main.tf](deployments/azure/main.tf)
- [deployments/gcp/chroma.tfvars](deployments/gcp/chroma.tfvars)
- [deployments/gcp/main.tf](deployments/gcp/main.tf)
- [docs/mintlify/cloud/schema/index-reference.mdx](docs/mintlify/cloud/schema/index-reference.mdx)

</details>



## Purpose and Scope

This document provides an overview of ChromaDB's client libraries across Python, JavaScript, and Rust, and describes how they connect to ChromaDB servers. It covers the client factory pattern, deployment modes, and communication protocols used by clients.

For detailed API documentation of the Python client, see [Python Client API](#2.1). For information about specific deployment modes (EphemeralClient, PersistentClient, etc.), see [Client Factory and Deployment Modes](#2.2). For Rust and JavaScript client implementation details, see [Rust Client Library](#2.3) and [JavaScript Client](#2.4) respectively.

For server-side API implementation, see [API Layer](#4). For authentication mechanisms, see [Authentication and Authorization](#4.3).

## Client Library Architecture

ChromaDB provides client libraries in three languages: Python, JavaScript, and Rust. All clients share a common architectural pattern where they abstract server communication and provide a consistent API for collection operations.

### Client-Server Communication Model

```mermaid
graph TB
    subgraph "Client Languages"
        PythonApp["Python Application"]
        JSApp["JavaScript Application"]
        RustApp["Rust Application"]
    end
    
    subgraph "Python Client Library<br/>chromadb package"
        ClientFactory["chromadb.__init__<br/>HttpClient()<br/>CloudClient()<br/>EphemeralClient()"]
        FastAPIClient["chromadb.api.fastapi.FastAPI<br/>ServerAPI implementation"]
        SegmentAPIClient["chromadb.api.segment.SegmentAPI<br/>In-process ServerAPI"]
        AsyncFastAPIClient["chromadb.api.async_fastapi.AsyncFastAPI<br/>Async ServerAPI"]
        ClientClass["chromadb.api.client.Client<br/>ClientAPI facade"]
        CollectionClass["chromadb.api.models.Collection<br/>Collection operations"]
    end
    
    subgraph "JavaScript Client"
        JSClient["ChromaClient<br/>@chromadb/chromadb"]
        JSCollection["Collection<br/>Operations wrapper"]
    end
    
    subgraph "Rust Client"
        RustClient["ChromaClient<br/>chroma crate"]
        RustCollection["Collection<br/>Type-safe operations"]
    end
    
    subgraph "Server Layer"
        FastAPIServer["FastAPI Server<br/>chromadb.server.fastapi"]
        RustFrontend["Rust Frontend Service<br/>chroma-frontend"]
    end
    
    PythonApp --> ClientFactory
    ClientFactory --> ClientClass
    ClientClass --> FastAPIClient
    ClientClass --> SegmentAPIClient
    ClientClass --> AsyncFastAPIClient
    ClientClass --> CollectionClass
    
    JSApp --> JSClient
    JSClient --> JSCollection
    
    RustApp --> RustClient
    RustClient --> RustCollection
    
    FastAPIClient -->|"HTTP/REST"| FastAPIServer
    FastAPIClient -->|"HTTP/REST"| RustFrontend
    AsyncFastAPIClient -->|"HTTP/REST"| FastAPIServer
    JSClient -->|"HTTP/REST"| FastAPIServer
    JSClient -->|"HTTP/REST"| RustFrontend
    RustClient -->|"HTTP/REST"| RustFrontend
    
    SegmentAPIClient -->|"In-process"| SegmentAPIClient
Sources: [chromadb/__init__.py:6-49](), [chromadb/api/client.py:6-30](), [chromadb/api/fastapi.py:73-109](), [chromadb/api/segment.py:127-151](), [chromadb/api/models/Collection.py:46-95]()

### Client Hierarchy and Interfaces

ChromaDB defines core API interfaces that clients implement to ensure consistency across deployment modes:

| Interface | Purpose | Key Implementations |
|-----------|---------|---------------------|
| `BaseAPI` | Core collection operations (create, get, list, delete) | All client types |
| `ClientAPI` | User-facing client interface with tenant/database scoping | `Client`, `AsyncClient` |
| `ServerAPI` | Server-side implementation interface | `FastAPI`, `SegmentAPI`, `AsyncFastAPI` |
| `AdminAPI` | Administrative operations (tenant/database management) | `AdminClient` |

```mermaid
graph TB
    BaseAPI["BaseAPI<br/>chromadb.api.BaseAPI<br/>Abstract base class"]
    ClientAPI["ClientAPI<br/>chromadb.api.ClientAPI<br/>Extends BaseAPI"]
    ServerAPI["ServerAPI<br/>chromadb.api.ServerAPI<br/>Extends BaseAPI"]
    AdminAPI["AdminAPI<br/>chromadb.api.AdminAPI<br/>Admin operations"]
    
    Client["Client<br/>chromadb.api.client.Client<br/>Main sync client"]
    
    FastAPI["FastAPI<br/>chromadb.api.fastapi.FastAPI<br/>HTTP client"]
    SegmentAPI["SegmentAPI<br/>chromadb.api.segment.SegmentAPI<br/>In-process API"]
    
    AdminClient["AdminClient<br/>chromadb.api.client.AdminClient"]
    
    BaseAPI --> ClientAPI
    BaseAPI --> ServerAPI
    ClientAPI --> Client
    ServerAPI --> FastAPI
    ServerAPI --> SegmentAPI
    
    Client --> FastAPI
    Client --> SegmentAPI
    
    AdminAPI --> AdminClient
Sources: [chromadb/api/__init__.py:93-121](), [chromadb/api/client.py:43-60](), [chromadb/api/fastapi.py:73-75](), [chromadb/api/segment.py:127-140]()

## Available Client Libraries

### Python Client Library

The Python client library is the most feature-complete implementation and serves as the reference implementation. It is distributed via PyPI as the `chromadb` package. For details, see [Python Client API](#2.1).

**Package Structure:**
- **Factory Functions:** `EphemeralClient()`, `PersistentClient()`, `RustClient()`, `HttpClient()` [chromadb/__init__.py:172-258]()
- **Client Implementation:** `Client` class [chromadb/api/client.py:43-100]()
- **Server API Implementations:** 
  - `FastAPI` for HTTP communication [chromadb/api/fastapi.py:73-139]()
  - `SegmentAPI` for in-process operation [chromadb/api/segment.py:127-156]()
- **Collection Wrapper:** `Collection` class [chromadb/api/models/Collection.py:46-192]()

**Key Features:**
- Synchronous and asynchronous client variants
- Multiple deployment modes (embedded, client-server)
- Built-in embedding functions and validation
- Type hints and validation using Pydantic [chromadb/api/types.py:24-41]()

Sources: [chromadb/__init__.py:1-258](), [chromadb/api/client.py:1-100](), [chromadb/api/types.py:1-134]()

### JavaScript Client Library

The JavaScript/TypeScript client library provides browser and Node.js compatibility. It is distributed via NPM as `chromadb`. For details, see [JavaScript Client](#2.4).

**Key Features:**
- TypeScript type definitions [clients/new-js/packages/chromadb/package.json:15]()
- Browser and Node.js support [clients/new-js/packages/chromadb/package.json:13]()
- HTTP/REST communication
- Optional peer dependencies for embedding providers like OpenAI and Cohere [clients/js/package.json:70-93]()

Sources: [clients/js/package.json:1-99](), [clients/new-js/packages/chromadb/package.json:1-88]()

### Rust Client Library

The Rust client library provides a type-safe, high-performance client implementation. It is available as the `chroma` crate. For details, see [Rust Client Library](#2.3).

**Key Features:**
- Type-safe API using Rust's type system
- Async/await support using `reqwest`
- Support for dense and sparse embeddings
- Integrated embedding functions like Qwen

Sources: [rust/chroma/src/lib.rs](), [rust/chroma/src/collection.rs:1-173](), [rust/chroma/src/client/chroma_http_client.rs]()

## Client Factory Pattern

ChromaDB uses a factory pattern to create clients with different configurations. The factory functions in [chromadb/__init__.py]() instantiate the appropriate client type based on settings. For details, see [Client Factory and Deployment Modes](#2.2).

### Factory Function to Client Type Mapping

```mermaid
graph LR
    subgraph "Factory Functions<br/>chromadb.__init__"
        EphemeralClient["EphemeralClient()<br/>Line 172"]
        PersistentClient["PersistentClient()<br/>Line 201"]
        RustClient["RustClient()<br/>Line 233"]
        HttpClient["HttpClient()<br/>Line 265"]
        CloudClient["CloudClient()<br/>Line 297"]
    end
    
    subgraph "Settings Configuration<br/>chromadb.config.Settings"
        Settings["Settings object<br/>chroma_api_impl<br/>is_persistent<br/>persist_directory"]
    end
    
    subgraph "Client Implementations"
        ClientClass["chromadb.api.client.Client<br/>ClientCreator"]
    end
    
    subgraph "Server API Implementations"
        SegmentAPI["chromadb.api.segment.SegmentAPI<br/>In-process"]
        FastAPI["chromadb.api.fastapi.FastAPI<br/>HTTP client"]
    end
    
    EphemeralClient --> Settings
    PersistentClient --> Settings
    RustClient --> Settings
    HttpClient --> Settings
    CloudClient --> Settings
    
    Settings --> ClientClass
    
    ClientClass --> SegmentAPI
    ClientClass --> FastAPI
Sources: [chromadb/__init__.py:172-309](), [chromadb/api/client.py:43-100]()

### Client Configuration via Settings

Each factory function configures a `Settings` object that determines the underlying implementation:

| Factory Function | `chroma_api_impl` | `is_persistent` | `persist_directory` | Use Case |
|------------------|-------------------|-----------------|---------------------|----------|
| `EphemeralClient()` | Default | `False` | N/A | In-memory testing [chromadb/__init__.py:192]() |
| `PersistentClient()` | Default | `True` | User path | Local development [chromadb/__init__.py:223-224]() |
| `RustClient()` | `chromadb.api.rust...` | Configurable | Optional path | Rust-backed local [chromadb/__init__.py:251]() |
| `HttpClient()` | `chromadb.api.fastapi.FastAPI` | N/A | N/A | Remote HTTP server [chromadb/__init__.py:274]() |
| `CloudClient()` | `chromadb.api.fastapi.FastAPI` | N/A | N/A | Chroma Cloud service [chromadb/__init__.py:306]() |

Sources: [chromadb/__init__.py:172-309]()

## Communication Protocols

### HTTP/REST Communication

Remote clients communicate with ChromaDB servers using HTTP/REST.

**HTTP Client Configuration:**
- **Python FastAPI Client:** [chromadb/api/fastapi.py:73-109]()
  - Uses `httpx.Client` for synchronous requests.
  - URL construction: `resolve_url()` method combining host, port, and SSL settings [chromadb/api/fastapi.py:83-88]().
  - Request serialization: `orjson` for fast JSON encoding [chromadb/api/fastapi.py:128-130]().
  - Headers: User-Agent set to identify the Python client and version [chromadb/api/fastapi.py:101-105]().

**API Endpoints:**
HTTP clients make requests to versioned API endpoints. Example patterns from [chromadb/api/fastapi.py:148-210]():
- `POST /tenants/{tenant}/databases` - Create database
- `GET /tenants/{tenant}/databases/{name}` - Get database
- `GET /heartbeat` - Check server status [chromadb/api/fastapi.py:144]()

Sources: [chromadb/api/fastapi.py:73-210](), [chromadb/server/fastapi/__init__.py:192-213]()

### Authentication and Headers

Clients support authentication via headers, often managed by a `ClientAuthProvider`.

**Header Management:**
- **Custom Headers:** [chromadb/api/fastapi.py:99-100]()
  - Clients accept a dictionary of headers from settings.
  - `Content-Type` is forced to `application/json` [chromadb/api/fastapi.py:100]().
- **Auth Provider:** [chromadb/api/fastapi.py:110-114]()
  - If a `chroma_client_auth_provider` is specified, it is used to generate authentication headers (e.g., Bearer tokens).

Sources: [chromadb/api/fastapi.py:99-114](), [chromadb/__init__.py:11]()

### Request Serialization and Validation

ChromaDB clients serialize data efficiently before sending to servers.

**Embedding Serialization:**
- **Base64 Encoding:** Dense embeddings are encoded as base64 strings for efficient transmission [chromadb/api/types.py:181-202]().
  - `pack_embedding_safely()` uses `struct.pack` to convert float arrays to binary before base64 encoding [chromadb/api/types.py:181-190]().

**Validation:**
- `validate_batch()` ensures that IDs, embeddings, and metadata arrays have matching lengths before submission [chromadb/api/segment.py:56]().
- Server-side validation uses Pydantic models like `AddEmbedding` and `QueryEmbedding` [chromadb/server/fastapi/types.py:61-71]().

Sources: [chromadb/api/types.py:164-202](), [chromadb/server/fastapi/types.py:61-71](), [chromadb/api/fastapi.py:128-130]()

## Collection Operations

All clients provide access to collections through a common `Collection` interface. The collection object wraps the client and provides methods for data operations.

**Collection Methods:**
The `Collection` class [chromadb/api/models/Collection.py:46-192]() provides:
- `add()` - Add records with IDs, embeddings, and metadata [chromadb/api/models/Collection.py:96-145]().
- `get()` - Retrieve records by ID or filter [chromadb/api/models/Collection.py:147-192]().
- `query()` - K-nearest neighbor search (documented in child pages).
- `count()` - Return the number of records in the collection [chromadb/api/models/Collection.py:61-78]().
- `get_indexing_status()` - Check progress of background indexing [chromadb/api/models/Collection.py:80-94]().

Sources: [chromadb/api/models/Collection.py:46-192](), [rust/chroma/src/collection.rs:70-74]()

---

# Page: Python Client API

# Python Client API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/__init__.py](chromadb/__init__.py)
- [chromadb/api/__init__.py](chromadb/api/__init__.py)
- [chromadb/api/async_api.py](chromadb/api/async_api.py)
- [chromadb/api/async_client.py](chromadb/api/async_client.py)
- [chromadb/api/async_fastapi.py](chromadb/api/async_fastapi.py)
- [chromadb/api/client.py](chromadb/api/client.py)
- [chromadb/api/fastapi.py](chromadb/api/fastapi.py)
- [chromadb/api/models/AsyncCollection.py](chromadb/api/models/AsyncCollection.py)
- [chromadb/api/models/AsyncConditionalCollectionTransaction.py](chromadb/api/models/AsyncConditionalCollectionTransaction.py)
- [chromadb/api/models/Collection.py](chromadb/api/models/Collection.py)
- [chromadb/api/models/ConditionalCollectionTransaction.py](chromadb/api/models/ConditionalCollectionTransaction.py)
- [chromadb/api/segment.py](chromadb/api/segment.py)
- [chromadb/api/types.py](chromadb/api/types.py)
- [chromadb/config.py](chromadb/config.py)
- [chromadb/db/__init__.py](chromadb/db/__init__.py)
- [chromadb/errors.py](chromadb/errors.py)
- [chromadb/server/fastapi/__init__.py](chromadb/server/fastapi/__init__.py)
- [chromadb/server/fastapi/types.py](chromadb/server/fastapi/types.py)
- [chromadb/test/api/test_conditional_transaction.py](chromadb/test/api/test_conditional_transaction.py)
- [chromadb/test/test_api.py](chromadb/test/test_api.py)
- [chromadb/test/test_chroma.py](chromadb/test/test_chroma.py)
- [clients/new-js/packages/chromadb/package.json](clients/new-js/packages/chromadb/package.json)
- [clients/python/pyproject.toml](clients/python/pyproject.toml)
- [clients/python/requirements.txt](clients/python/requirements.txt)
- [clients/python/requirements_dev.txt](clients/python/requirements_dev.txt)
- [deployments/aws/chroma.cf.json](deployments/aws/chroma.cf.json)
- [deployments/azure/chroma.tfvars.tf](deployments/azure/chroma.tfvars.tf)
- [deployments/azure/main.tf](deployments/azure/main.tf)
- [deployments/gcp/chroma.tfvars](deployments/gcp/chroma.tfvars)
- [deployments/gcp/main.tf](deployments/gcp/main.tf)
- [docs/mintlify/docs/collections/conditional-transactions.mdx](docs/mintlify/docs/collections/conditional-transactions.mdx)
- [examples/conditional_transactions.py](examples/conditional_transactions.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [rust/chroma/examples/conditional_transactions.rs](rust/chroma/examples/conditional_transactions.rs)
- [rust/chroma/src/conditional_transaction.rs](rust/chroma/src/conditional_transaction.rs)
- [rust/frontend-core/src/errors.rs](rust/frontend-core/src/errors.rs)
- [rust/python_bindings/src/errors.rs](rust/python_bindings/src/errors.rs)
- [rust/types/src/conditional_transaction.rs](rust/types/src/conditional_transaction.rs)
- [rust/types/src/data_chunk.rs](rust/types/src/data_chunk.rs)
- [rust/types/src/operation.rs](rust/types/src/operation.rs)

</details>





The Python client library provides the primary interface for interacting with ChromaDB from Python applications. It offers multiple client implementations supporting both local and remote deployments, synchronous and asynchronous operations, and various backend storage options.

## Client Factory and Deployment Modes

ChromaDB provides several factory functions in the main `chromadb` module for creating different types of client instances. Each factory function is optimized for specific deployment scenarios and use cases.

### Client Factory Overview

```mermaid
graph TB
    User["User Application"] --> EphemeralClient["EphemeralClient()"]
    User --> PersistentClient["PersistentClient()"]
    User --> RustClient["RustClient()"]
    User --> HttpClient["HttpClient()"]
    User --> AsyncHttpClient["AsyncHttpClient()"]
    User --> CloudClient["CloudClient()"]
    User --> Client["Client()"]
    User --> AdminClient["AdminClient()"]
    
    EphemeralClient --> ClientCreator["ClientCreator"]
    PersistentClient --> ClientCreator
    RustClient --> ClientCreator
    HttpClient --> ClientCreator
    AsyncHttpClient --> AsyncClientCreator["AsyncClientCreator"]
    CloudClient --> ClientCreator
    Client --> ClientCreator
    AdminClient --> AdminClientCreator["AdminClientCreator"]
    
    ClientCreator --> SegmentAPI["SegmentAPI"]
    ClientCreator --> RustBindingsAPI["RustBindingsAPI"]
    ClientCreator --> FastAPI["FastAPI"]
    AsyncClientCreator --> AsyncFastAPI["AsyncFastAPI"]
    AdminClientCreator --> ServerAPI["ServerAPI"]
```

**Sources:** [chromadb/__init__.py:172-365](), [chromadb/api/client.py:41-75]()

### Local Client Types

*   **EphemeralClient**: Creates an in-memory instance suitable for testing and development. It configures the underlying system with `is_persistent = False`, ensuring all data exists only in memory. [chromadb/__init__.py:172-198]()
*   **PersistentClient**: Creates a local instance that stores data on disk at a specified path. It sets `persist_directory` and `is_persistent = True` in the settings. [chromadb/__init__.py:201-230]()
*   **RustClient**: Creates a client backed by Rust bindings for improved performance. It sets `chroma_api_impl = "chromadb.api.rust.RustBindingsAPI"` and can operate in either ephemeral or persistent mode based on the `path` parameter. [chromadb/__init__.py:233-272]()

### Remote Client Types

*   **HttpClient**: Creates a client that connects to a remote ChromaDB server over HTTP. It configures the `chroma_api_impl = "chromadb.api.fastapi.FastAPI"` and sets server connection parameters including host, port, SSL settings, and headers. [chromadb/__init__.py:275-313]()
*   **AsyncHttpClient**: Provides an asynchronous version of the HTTP client using `chroma_api_impl = "chromadb.api.async_fastapi.AsyncFastAPI"`. [chromadb/__init__.py:316-354]()
*   **CloudClient**: Creates a client specifically for connecting to ChromaDB cloud instances. It handles API key authentication and automatically configures cloud-specific endpoints. [chromadb/__init__.py:357-394]()

## Client Implementation Architecture

The Python client follows a layered architecture where client facades delegate to underlying `ServerAPI` implementations, which in turn utilize different backend strategies.

### Client Class Hierarchy

The library defines two primary client interfaces: `ClientAPI` for standard data operations and `AdminAPI` for administrative tasks like tenant and database management.

```mermaid
classDiagram
    class ClientAPI {
        <<interface>>
        +list_collections()
        +create_collection()
        +get_collection()
        +delete_collection()
        +heartbeat()
    }
    
    class AsyncClientAPI {
        <<interface>>
        +list_collections()
        +create_collection()
        +get_collection()
        +delete_collection()
        +heartbeat()
    }
    
    class Client {
        -_server: ServerAPI
        -tenant: str
        -database: str
        +set_tenant()
        +set_database()
    }
    
    class AsyncClient {
        -_server: AsyncServerAPI
        -tenant: str
        -database: str
        +create()
        +set_tenant()
        +set_database()
    }
    
    class AdminClient {
        -_server: ServerAPI
        +create_database()
        +create_tenant()
    }
    
    ClientAPI <|-- Client
    AsyncClientAPI <|-- AsyncClient
    AdminAPI <|-- AdminClient
```

**Sources:** [chromadb/api/client.py:41-539](), [chromadb/api/async_client.py:40-522](), [chromadb/api/__init__.py:93-330]()

### ServerAPI Implementation Strategy

The client delegates all operations to `ServerAPI` implementations, which provide the actual database functionality through different backend strategies:

```mermaid
graph TB
    ClientCreator["ClientCreator"] --> Settings["Settings.chroma_api_impl"]
    
    Settings --> SegmentAPI["chromadb.api.segment.SegmentAPI"]
    Settings --> RustBindingsAPI["chromadb.api.rust.RustBindingsAPI"]
    Settings --> FastAPI["chromadb.api.fastapi.FastAPI"]
    Settings --> AsyncFastAPI["chromadb.api.async_fastapi.AsyncFastAPI"]
    
    SegmentAPI --> LocalComponents["Local Components"]
    RustBindingsAPI --> RustBindings["chromadb_rust_bindings.Bindings"]
    FastAPI --> HTTPClient["httpx.Client"]
    AsyncFastAPI --> AsyncHTTPClient["httpx.AsyncClient"]
    
    LocalComponents --> SysDB["chromadb.db.system.SysDB"]
    LocalComponents --> SegmentManager["chromadb.segment.SegmentManager"]
    LocalComponents --> Executor["chromadb.execution.executor.abstract.Executor"]
    LocalComponents --> Producer["chromadb.ingest.Producer"]
    
    FastAPI --> ChromaServer["Remote FastAPI Server"]
```

**Sources:** [chromadb/api/client.py:72-73](), [chromadb/config.py:120](), [chromadb/api/segment.py:127-151](), [chromadb/api/fastapi.py:73-115]()

## Local Implementation Details

### SegmentAPI Implementation

The `SegmentAPI` class provides a local implementation using ChromaDB's segment-based architecture. It directly manages collections and embeddings through local components:

*   **SysDB**: Manages collection metadata and system state. [chromadb/api/segment.py:144]()
*   **SegmentManager**: Handles segment creation and lifecycle. [chromadb/api/segment.py:145]()
*   **Executor**: Processes queries using local execution plans. [chromadb/api/segment.py:146]()
*   **Producer**: Manages embedding ingestion via the write path. [chromadb/api/segment.py:150]()
*   **QuotaEnforcer**: Enforces resource limits (e.g., `CREATE_DATABASE`). [chromadb/api/segment.py:147]()

The `SegmentAPI` implements query planning through execution expressions including `Scan`, `Filter`, `Limit`, `KNN`, and `Projection` operators. [chromadb/api/segment.py:659-855]()

### RustBindingsAPI Implementation

The `RustBindingsAPI` wraps the Rust bindings to provide high-performance local operations. It translates Python API calls to Rust function calls through the `chromadb_rust_bindings.Bindings` interface. Key configuration includes HNSW cache sizing based on system file handle limits. [chromadb/api/rust.py:64-580]()

## Remote Implementation Details (HTTP Client)

The `FastAPI` class (and its async counterpart `AsyncFastAPI`) implements HTTP-based communication with remote ChromaDB servers.

### HTTP Request Flow

The client utilizes `httpx` for networking and `orjson` for high-performance serialization of numpy-heavy payloads.

```mermaid
sequenceDiagram
    participant Client as "chromadb.api.fastapi.FastAPI"
    participant HTTP as "httpx.Client"
    participant Server as "FastAPI Server"
    
    Client->>Client: _make_request(method, path, json)
    Client->>Client: orjson.dumps(json, OPT_SERIALIZE_NUMPY)
    Client->>HTTP: request(method, url, content)
    HTTP->>Server: HTTP POST /api/v2/collections/.../add
    Server->>HTTP: HTTP 201 Created
    HTTP->>Client: response.text
    Client->>Client: BaseHTTPClient._raise_chroma_error(response)
    Client->>Client: orjson.loads(response.text)
```

**Sources:** [chromadb/api/fastapi.py:124-138](), [chromadb/api/base_http_client.py:33-66]()

## Collection API

All client implementations provide access to collections through the `Collection` and `AsyncCollection` classes. These models encapsulate the logic for interacting with a specific collection within a tenant/database namespace.

### Key Collection Methods

| Method | Description | Source |
| :--- | :--- | :--- |
| `add()` | Adds records (IDs, embeddings, metadatas, documents) to the collection. | [chromadb/api/models/Collection.py:96-145]() |
| `get()` | Retrieves records based on IDs or metadata filters (`where`). | [chromadb/api/models/Collection.py:147-192]() |
| `query()` | Performs a K-Nearest Neighbor (KNN) search. | [chromadb/api/models/Collection.py:246-310]() |
| `upsert()` | Updates existing records or adds new ones if the ID is not found. | [chromadb/api/models/Collection.py:350-399]() |
| `delete()` | Removes records matching the provided IDs or filters. | [chromadb/api/models/Collection.py:448-479]() |
| `count()` | Returns the total number of records in the collection. | [chromadb/api/models/Collection.py:61-78]() |

### Data Flow for `Collection.add`

1.  **Validation**: `_validate_and_prepare_add_request` ensures IDs, embeddings, and metadatas have matching lengths. [chromadb/api/models/Collection.py:127]()
2.  **Embedding Generation**: If embeddings are missing, the collection's `EmbeddingFunction` is called to generate them. [chromadb/api/models/CollectionCommon.py:186-200]()
3.  **Client Dispatch**: The model calls `self._client._add(...)`, which routes to the specific `ServerAPI` implementation. [chromadb/api/models/Collection.py:136-145]()

**Sources:** [chromadb/api/models/Collection.py](), [chromadb/api/models/CollectionCommon.py]()

## Type System and Serialization

The Python client uses a specific set of types for data exchange, defined primarily in `chromadb/api/types.py`.

*   **Embeddings**: Represented as `List[List[float]]` or `np.ndarray`. [chromadb/api/types.py:159-161]()
*   **Metadata**: A dictionary of keys to `str`, `int`, `float`, or `bool`. [chromadb/api/types.py:259]()
*   **Sparse Vectors**: Supported via the `SparseVector` typed dictionary containing `indices` and `values`. [chromadb/api/types.py:40-41]()
*   **Serialization**: Dense embeddings are packed into base64 strings using `struct.pack('<f')` for efficient HTTP transport. [chromadb/api/types.py:181-189]()

**Sources:** [chromadb/api/types.py:1-260]()

---

# Page: Client Factory and Deployment Modes

# Client Factory and Deployment Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/__init__.py](chromadb/__init__.py)
- [chromadb/api/configuration.py](chromadb/api/configuration.py)
- [chromadb/cli/cli.py](chromadb/cli/cli.py)
- [chromadb/cli/utils.py](chromadb/cli/utils.py)
- [chromadb/config.py](chromadb/config.py)
- [chromadb/db/impl/sqlite.py](chromadb/db/impl/sqlite.py)
- [chromadb/migrations/sysdb/00008-maintenance-log.sqlite.sql](chromadb/migrations/sysdb/00008-maintenance-log.sqlite.sql)
- [chromadb/segment/impl/vector/hnsw_params.py](chromadb/segment/impl/vector/hnsw_params.py)
- [chromadb/test/configurations/test_configurations.py](chromadb/test/configurations/test_configurations.py)
- [chromadb/test/test_chroma.py](chromadb/test/test_chroma.py)
- [chromadb/test/test_cli.py](chromadb/test/test_cli.py)
- [clients/new-js/packages/chromadb/package.json](clients/new-js/packages/chromadb/package.json)
- [clients/new-js/packages/chromadb/src/cli.ts](clients/new-js/packages/chromadb/src/cli.ts)
- [clients/python/pyproject.toml](clients/python/pyproject.toml)
- [clients/python/requirements.txt](clients/python/requirements.txt)
- [clients/python/requirements_dev.txt](clients/python/requirements_dev.txt)
- [deployments/aws/chroma.cf.json](deployments/aws/chroma.cf.json)
- [deployments/azure/chroma.tfvars.tf](deployments/azure/chroma.tfvars.tf)
- [deployments/azure/main.tf](deployments/azure/main.tf)
- [deployments/gcp/chroma.tfvars](deployments/gcp/chroma.tfvars)
- [deployments/gcp/main.tf](deployments/gcp/main.tf)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>





## Purpose and Scope

This document explains ChromaDB's client factory pattern and how it determines deployment modes. The factory functions in [chromadb/__init__.py]() provide convenient entry points that configure the underlying `Settings` object to select appropriate implementations for different deployment scenarios. This page focuses on the client-side factory pattern; for details about the API implementations themselves, see [Python Client API](#2.1). For deployment infrastructure configuration, see [Configuration System](#8.1) and specific deployment mode documentation ([Embedded Mode Deployment](#8.2), [Single-Node Server Deployment](#8.3), [Kubernetes Distributed Deployment](#8.4)).

---

## Client Factory Pattern Overview

ChromaDB provides seven factory functions that create client instances configured for different deployment modes:

| Factory Function | Deployment Mode | Persistence | API Implementation |
|-----------------|----------------|-------------|-------------------|
| `EphemeralClient()` | Embedded | In-memory only | Auto-selected |
| `PersistentClient()` | Embedded | Local disk | Auto-selected |
| `RustClient()` | Embedded | Optional | `RustBindingsAPI` |
| `HttpClient()` | Client-Server | Remote | `FastAPI` |
| `AsyncHttpClient()` | Client-Server | Remote | `AsyncFastAPI` |
| `CloudClient()` | Cloud | Remote | `FastAPI` (with auth) |
| `Client()` | Configurable | Configurable | From settings |

All factory functions internally create a `Settings` object and pass it to `ClientCreator()`, which uses the Component/System pattern to instantiate the appropriate implementation.

**Factory Function Call Flow**

```mermaid
graph TB
    subgraph "Client Factory Functions"
        Ephemeral["EphemeralClient()"]
        Persistent["PersistentClient(path)"]
        Rust["RustClient(path)"]
        Http["HttpClient(host, port)"]
        Cloud["CloudClient(api_key)"]
        Generic["Client(settings)"]
    end
    
    subgraph "Settings Configuration"
        Settings["Settings Object"]
    end
    
    subgraph "Client Creator"
        ClientCreator["ClientCreator(settings, tenant, database)"]
    end
    
    subgraph "System Instantiation"
        System["System(settings)"]
        Component["system.instance(ClientAPI)"]
    end
    
    subgraph "Implementation Resolution"
        ResolveAPI["Resolve chroma_api_impl setting"]
        ConcreteAPI["Instantiate concrete API class"]
    end
    
    Ephemeral -->|"is_persistent=False"| Settings
    Persistent -->|"is_persistent=True<br/>persist_directory=path"| Settings
    Rust -->|"chroma_api_impl=<br/>RustBindingsAPI"| Settings
    Http -->|"chroma_api_impl=FastAPI<br/>chroma_server_host=host<br/>chroma_server_http_port=port"| Settings
    Cloud -->|"chroma_api_impl=FastAPI<br/>chroma_server_host=cloud_host<br/>auth settings"| Settings
    Generic -->|"Uses provided settings"| Settings
    
    Settings --> ClientCreator
    ClientCreator --> System
    System --> Component
    Component --> ResolveAPI
    ResolveAPI --> ConcreteAPI
```

**Sources:** [chromadb/__init__.py:172-433](), [chromadb/api/client.py]()

---

## Settings-Based Implementation Selection

The `Settings` class ([chromadb/config.py:112-329]()) is a Pydantic `BaseSettings` that holds all configuration parameters. The Component/System pattern uses this to resolve abstract types to concrete implementations.

**Key Settings Properties for Client Factory**

| Setting Key | Purpose | Default Value |
|------------|---------|---------------|
| `chroma_api_impl` | API implementation class path | `"chromadb.api.rust.RustBindingsAPI"` |
| `is_persistent` | Enable persistence | `False` |
| `persist_directory` | Storage location | `"./chroma"` |
| `chroma_server_host` | Remote server hostname | `None` |
| `chroma_server_http_port` | Remote server port | `None` |
| `chroma_server_ssl_enabled` | Use HTTPS | `False` |
| `chroma_server_headers` | Custom HTTP headers | `None` |
| `chroma_client_auth_provider` | Authentication provider | `None` |
| `chroma_client_auth_credentials` | Auth credentials | `None` |

**Abstract Type Resolution Mechanism**

The `_abstract_type_keys` dictionary ([chromadb/config.py:60-81]()) maps abstract component types to settings keys that specify concrete implementations:

```python
_abstract_type_keys: Dict[str, str] = {
    "chromadb.api.API": "chroma_api_impl",
    "chromadb.api.ServerAPI": "chroma_api_impl",
    "chromadb.db.system.SysDB": "chroma_sysdb_impl",
    "chromadb.segment.SegmentManager": "chroma_segment_manager_impl",
    # ... more mappings
}
```

When `system.instance(type)` is called ([chromadb/config.py:441-460]()):
1. Check if `type` is abstract
2. Get the fully qualified type name
3. Look up the corresponding settings key in `_abstract_type_keys`
4. Retrieve the concrete class path from settings
5. Import and instantiate the concrete class

**Sources:** [chromadb/config.py:60-81](), [chromadb/config.py:112-329](), [chromadb/config.py:441-460]()

---

## Deployment Mode Selection

The factory functions configure settings to select one of three deployment architectures:

```mermaid
graph TB
    subgraph "Factory Functions"
        EphemeralFn["EphemeralClient()"]
        PersistentFn["PersistentClient()"]
        RustFn["RustClient()"]
        HttpFn["HttpClient()"]
        CloudFn["CloudClient()"]
    end
    
    subgraph "Deployment Modes"
        Embedded["Embedded Mode<br/>Single Process"]
        Server["Server Mode<br/>HTTP Client"]
        Cloud["Cloud Mode<br/>Managed Service"]
    end
    
    subgraph "API Implementations"
        SegmentAPI["chromadb.api.segment.SegmentAPI<br/>(Legacy Python)"]
        RustBindingsAPI["chromadb.api.rust.RustBindingsAPI<br/>(Rust In-Process)"]
        FastAPI["chromadb.api.fastapi.FastAPI<br/>(HTTP Client)"]
        AsyncFastAPI["chromadb.api.async_fastapi.AsyncFastAPI<br/>(Async HTTP Client)"]
    end
    
    subgraph "Storage Backends"
        SQLite["SQLite<br/>(Local)"]
        LocalFS["Local Filesystem"]
        RemoteServer["Remote Server<br/>(FastAPI/Rust Frontend)"]
        CloudService["Chroma Cloud<br/>(api.trychroma.com)"]
    end
    
    EphemeralFn --> Embedded
    PersistentFn --> Embedded
    RustFn --> Embedded
    
    HttpFn --> Server
    
    CloudFn --> Cloud
    
    Embedded --> RustBindingsAPI
    Embedded -.Legacy.-> SegmentAPI
    
    Server --> FastAPI
    Server --> AsyncFastAPI
    
    Cloud --> FastAPI
    
    RustBindingsAPI --> SQLite
    RustBindingsAPI --> LocalFS
    SegmentAPI --> SQLite
    SegmentAPI --> LocalFS
    
    FastAPI --> RemoteServer
    AsyncFastAPI --> RemoteServer
    
    FastAPI --> CloudService
```

**Sources:** [chromadb/__init__.py:172-245](), [chromadb/config.py:112-329]()

---

## EphemeralClient: In-Memory Instance

`EphemeralClient()` creates a non-persistent, in-memory Chroma instance suitable for testing and development.

**Function Signature**
```python
def EphemeralClient(
    settings: Optional[Settings] = None,
    tenant: str = DEFAULT_TENANT,
    database: str = DEFAULT_DATABASE,
) -> ClientAPI
```

**Implementation Details** ([chromadb/__init__.py:172-199]()):
- Creates new `Settings()` if not provided
- Sets `is_persistent = False` (disables disk storage)
- Uses default `chroma_api_impl` (currently `RustBindingsAPI`)
- Returns `ClientCreator(settings, tenant, database)`

**Configuration Applied**
```python
settings.is_persistent = False  # In-memory only
# persist_directory is ignored
```

**Use Cases**
- Unit testing
- Jupyter notebooks
- Temporary data exploration
- CI/CD pipelines where data doesn't need to persist

**Limitations**
- All data lost when process terminates
- No horizontal scaling
- Limited to single-process memory capacity

**Sources:** [chromadb/__init__.py:172-199]()

---

## PersistentClient: Local Disk Storage

`PersistentClient()` creates a persistent instance that saves data to local disk. This client is intended for local development and testing.

**Function Signature**
```python
def PersistentClient(
    path: Union[str, Path] = "./chroma",
    settings: Optional[Settings] = None,
    tenant: str = DEFAULT_TENANT,
    database: str = DEFAULT_DATABASE,
) -> ClientAPI
```

**Implementation Details** ([chromadb/__init__.py:201-231]()):
- Creates new `Settings()` if not provided
- Sets `persist_directory` to specified path (default: `"./chroma"`)
- Sets `is_persistent = True` (enables disk storage)
- Uses default `chroma_api_impl` (currently `RustBindingsAPI`)

**Configuration Applied**
```python
settings.persist_directory = str(path)  # Storage location
settings.is_persistent = True           # Enable persistence
```

**Storage Layout**
```
./chroma/
├── chroma.sqlite3          # Metadata (collections, segments)
└── <collection_id>/        # Per-collection data
    ├── segments/           # HNSW indexes, blockfiles
    └── ...
```

**Use Cases**
- Development environments
- Small production deployments
- Single-machine applications
- Local caching of embeddings

**Limitations**
- Single machine only (no distributed setup)
- Vertical scaling only
- Manual backup required

**Sources:** [chromadb/__init__.py:201-231]()

---

## RustClient: Rust Bindings API

`RustClient()` explicitly selects the Rust-based implementation for embedded mode, supporting both ephemeral and persistent configurations.

**Function Signature**
```python
def RustClient(
    path: Optional[str] = None,
    settings: Optional[Settings] = None,
    tenant: str = DEFAULT_TENANT,
    database: str = DEFAULT_DATABASE,
) -> ClientAPI
```

**Implementation Details** ([chromadb/__init__.py:233-259]()):
- Creates new `Settings()` if not provided
- Explicitly sets `chroma_api_impl = "chromadb.api.rust.RustBindingsAPI"`
- If `path` provided: persistent mode (saves to path)
- If `path` is `None`: ephemeral mode (in-memory)

**Configuration Applied**
```python
settings.chroma_api_impl = "chromadb.api.rust.RustBindingsAPI"
settings.is_persistent = (path is not None)
settings.persist_directory = path or ""
```

**Advantages of Rust Implementation**
- Higher performance than Python-only implementation
- Lower memory overhead
- Better concurrency handling
- More efficient vector operations

**Use Cases**
- Performance-critical embedded applications
- Explicitly preferring Rust implementation
- Migrating from legacy `SegmentAPI`

**Sources:** [chromadb/__init__.py:233-259]()

---

## HttpClient: Remote Server Connection

`HttpClient()` creates a client that connects to a remote Chroma server via HTTP/REST, enabling client-server deployment.

**Function Signature**
```python
def HttpClient(
    host: str = "localhost",
    port: int = 8000,
    ssl: bool = False,
    headers: Optional[Dict[str, str]] = None,
    settings: Optional[Settings] = None,
    tenant: str = DEFAULT_TENANT,
    database: str = DEFAULT_DATABASE,
) -> ClientAPI
```

**Implementation Details** ([chromadb/__init__.py:262-310]()):
- Creates new `Settings()` if not provided
- Sets `chroma_api_impl = "chromadb.api.fastapi.FastAPI"`
- Configures server connection parameters
- Validates no conflicts with existing settings
- Supports custom headers (e.g., for authentication)

**Configuration Applied**
```python
settings.chroma_api_impl = "chromadb.api.fastapi.FastAPI"
settings.chroma_server_host = host
settings.chroma_server_http_port = port
settings.chroma_server_ssl_enabled = ssl
settings.chroma_server_headers = headers
```

**Connection Parameters**

| Parameter | Description | Default |
|-----------|-------------|---------|
| `host` | Server hostname or IP | `"localhost"` |
| `port` | HTTP port | `8000` |
| `ssl` | Enable HTTPS | `False` |
| `headers` | Custom HTTP headers | `{}` |

**Configuration Validation**

The function validates that provided parameters don't conflict with existing settings ([chromadb/__init__.py:297-308]()):
```python
if settings.chroma_server_host and settings.chroma_server_host != host:
    raise ValueError(
        f"Chroma server host provided in settings[{settings.chroma_server_host}] "
        f"is different to the one provided in HttpClient: [{host}]"
    )
```

**Use Cases**
- Multi-client production deployments
- Centralized Chroma server
- Containerized deployments (Docker)
- Load-balanced server pools

**Sources:** [chromadb/__init__.py:262-310]()

---

## AsyncHttpClient: Asynchronous Remote Client

`AsyncHttpClient()` provides an async/await compatible client for remote server connections.

**Function Signature**
```python
async def AsyncHttpClient(
    host: str = "localhost",
    port: int = 8000,
    ssl: bool = False,
    headers: Optional[Dict[str, str]] = None,
    settings: Optional[Settings] = None,
    tenant: str = DEFAULT_TENANT,
    database: str = DEFAULT_DATABASE,
) -> AsyncClientAPI
```

**Implementation Details** ([chromadb/__init__.py:313-363]()):
- Identical configuration to `HttpClient()`
- Sets `chroma_api_impl = "chromadb.api.async_fastapi.AsyncFastAPI"`
- Returns `await AsyncClientCreator.create()` (async initialization)

**Configuration Applied**
```python
settings.chroma_api_impl = "chromadb.api.async_fastapi.AsyncFastAPI"
# ... same connection settings as HttpClient
```

**Usage Pattern**
```python
# Must be called with await
client = await chromadb.AsyncHttpClient(host="localhost", port=8000)
collection = await client.get_or_create_collection("my_collection")
await collection.add(...)
```

**Use Cases**
- Async Python applications (FastAPI, aiohttp)
- High-concurrency workloads
- Event-driven architectures

**Sources:** [chromadb/__init__.py:313-363]()

---

## CloudClient: Managed Cloud Service

`CloudClient()` configures connection to Chroma's managed cloud service with built-in authentication.

**Function Signature**
```python
def CloudClient(
    tenant: Optional[str] = None,
    database: Optional[str] = None,
    api_key: Optional[str] = None,
    settings: Optional[Settings] = None,
    *,  # Keyword-only arguments for testing
    cloud_host: str = "api.trychroma.com",
    cloud_port: int = 443,
    enable_ssl: bool = True,
) -> ClientAPI
```

**Implementation Details** ([chromadb/__init__.py:366-428]()):
- Requires `api_key` (from parameter or `CHROMA_API_KEY` env var)
- Optional `tenant` and `database` (can be inferred from API key scope)
- Configures token-based authentication
- Enables SSL by default (port 443)
- Uses `FastAPI` implementation with auth provider

**Configuration Applied**
```python
settings.chroma_api_impl = "chromadb.api.fastapi.FastAPI"
settings.chroma_server_host = cloud_host  # "api.trychroma.com"
settings.chroma_server_http_port = cloud_port  # 443
settings.chroma_server_ssl_enabled = enable_ssl  # True

# Authentication configuration
settings.chroma_client_auth_provider = (
    "chromadb.auth.token_authn.TokenAuthClientProvider"
)
settings.chroma_client_auth_credentials = api_key
settings.chroma_auth_token_transport_header = (
    TokenTransportHeader.X_CHROMA_TOKEN
)
settings.chroma_overwrite_singleton_tenant_database_access_from_auth = True
```

**Environment Variables**

| Variable | Purpose | Required |
|----------|---------|----------|
| `CHROMA_API_KEY` | Authentication token | Yes (if not passed as param) |
| `CHROMA_TENANT` | Tenant name | Optional |
| `CHROMA_DATABASE` | Database name | Optional |

**Required Arguments Resolution** ([chromadb/__init__.py:385-399]()):
```python
required_args = [
    CloudClientArg(name="api_key", env_var="CHROMA_API_KEY", value=api_key),
]

# Try to load from environment if not provided
if not all([arg.value for arg in required_args]):
    for arg in required_args:
        arg.value = arg.value or os.environ.get(arg.env_var)

missing_args = [arg for arg in required_args if arg.value is None]
if missing_args:
    raise ValueError(f"Missing required arguments: ...")
```

**Use Cases**
- Production deployments without infrastructure management
- Multi-region availability
- Automatic backups and scaling
- Managed authentication and authorization

**Sources:** [chromadb/__init__.py:366-428]()

---

## Client: Generic Configuration-Based Factory

`Client()` provides a generic factory that uses provided or global settings without additional configuration.

**Function Signature**
```python
def Client(
    settings: Settings = __settings,
    tenant: str = DEFAULT_TENANT,
    database: str = DEFAULT_DATABASE,
) -> ClientAPI
```

**Implementation Details** ([chromadb/__init__.py:431-447]()):
- Uses global `__settings` if not provided (configured via `configure()`)
- No additional settings manipulation
- Directly passes settings to `ClientCreator()`

**Global Settings Configuration** ([chromadb/__init__.py:162-169]()):
```python
# Module-level settings instance
__settings = Settings()

def configure(**kwargs) -> None:
    """Override Chroma's default settings"""
    global __settings
    __settings = chromadb.config.Settings(**kwargs)
```

**Usage Patterns**

**Pattern 1: Explicit Settings**
```python
settings = chromadb.Settings(
    chroma_api_impl="chromadb.api.segment.SegmentAPI",
    persist_directory="/data/chroma",
    is_persistent=True
)
client = chromadb.Client(settings=settings)
```

**Pattern 2: Global Configuration**
```python
chromadb.configure(
    chroma_api_impl="chromadb.api.fastapi.FastAPI",
    chroma_server_host="production.server.com",
    chroma_server_http_port=8000
)
client = chromadb.Client()  # Uses global settings
```

**Pattern 3: Environment Variables**

Settings can be overridden via environment variables ([chromadb/config.py:326-328]()):
```bash
export CHROMA_API_IMPL=chromadb.api.fastapi.FastAPI
export CHROMA_SERVER_HOST=localhost
export CHROMA_SERVER_HTTP_PORT=8000
```

```python
# Settings loaded from environment
client = chromadb.Client()
```

**Use Cases**
- Advanced configuration scenarios
- Testing with custom settings
- Programmatic configuration
- Legacy code migration

**Sources:** [chromadb/__init__.py:162-169](), [chromadb/__init__.py:431-447](), [chromadb/config.py:326-328]()

---

## AdminClient: Tenant and Database Management

`AdminClient()` provides administrative operations for multi-tenant deployments.

**Function Signature**
```python
def AdminClient(settings: Settings = Settings()) -> AdminAPI
```

**Implementation Details** ([chromadb/__init__.py:450-456]()):
- Returns `AdminClientCreator(settings=settings)`
- Does not require tenant/database parameters
- Operates at system level, not collection level

**Administrative Operations**
- Create tenants
- List tenants
- Create databases
- List databases
- Manage tenant/database lifecycle

**Use Cases**
- Multi-tenant SaaS applications
- Organizational isolation
- Database provisioning

**Sources:** [chromadb/__init__.py:450-456]()

---

## Implementation Resolution Flow

The following diagram shows how the Component/System pattern resolves abstract types to concrete implementations:

```mermaid
sequenceDiagram
    participant User
    participant FactoryFn as "Factory Function"
    participant Settings as "Settings Object"
    participant ClientCreator
    participant System
    participant Instance as "system.instance(type)"
    participant AbstractCheck as "inspect.isabstract()"
    participant Lookup as "_abstract_type_keys"
    participant Import as "get_class()"
    participant Constructor as "type(system)"
    participant ConcreteImpl as "Concrete Implementation"

    User->>FactoryFn: Call factory function<br/>(e.g., HttpClient())
    FactoryFn->>Settings: Create/configure Settings
    Note over Settings: chroma_api_impl =<br/>"chromadb.api.fastapi.FastAPI"
    FactoryFn->>ClientCreator: ClientCreator(settings, tenant, database)
    ClientCreator->>System: System(settings)
    ClientCreator->>Instance: system.instance(ClientAPI)
    
    Instance->>AbstractCheck: Check if ClientAPI is abstract
    AbstractCheck-->>Instance: True (abstract class)
    
    Instance->>Lookup: Get type FQN<br/>"chromadb.api.ServerAPI"
    Lookup-->>Instance: settings key = "chroma_api_impl"
    
    Instance->>Settings: settings["chroma_api_impl"]
    Settings-->>Instance: "chromadb.api.fastapi.FastAPI"
    
    Instance->>Import: get_class(fqn, type)
    Import-->>Instance: FastAPI class
    
    Instance->>Constructor: FastAPI(system)
    Constructor->>ConcreteImpl: Initialize FastAPI instance
    ConcreteImpl-->>Instance: FastAPI instance
    Instance-->>ClientCreator: ClientAPI implementation
    ClientCreator-->>User: Client ready
```

**Key Steps in Resolution:**

1. **Factory Function** ([chromadb/__init__.py:262-428]()): Configures `Settings` with appropriate `chroma_api_impl` value
2. **System Initialization** ([chromadb/config.py:376-439]()): Creates `System` instance with settings
3. **Instance Request** ([chromadb/config.py:441-460]()): Calls `system.instance(ClientAPI)`
4. **Abstract Check** ([chromadb/config.py:445]()): `inspect.isabstract(type)` returns `True`
5. **FQN Lookup** ([chromadb/config.py:446-449]()): Maps type to settings key via `_abstract_type_keys`
6. **Settings Retrieval** ([chromadb/config.py:450]()): Gets concrete class path from settings
7. **Class Import** ([chromadb/config.py:451]()): Dynamically imports concrete class
8. **Instantiation** ([chromadb/config.py:454-457]()): Creates instance, caches it, starts if system running

**Sources:** [chromadb/__init__.py:262-428](), [chromadb/config.py:376-460]()

---

## Thin Client vs Full Client

ChromaDB provides two Python packages with different dependency footprints:

| Package | Name | Dependencies | Use Case |
|---------|------|--------------|----------|
| Full Client | `chromadb` | All dependencies (including Rust bindings) | Embedded + HTTP modes |
| Thin Client | `chromadb-client` | HTTP client only | HTTP-only deployments |

**Thin Client Detection** ([chromadb/config.py:19-24](), [chromadb/__init__.py:130-136]()):
```python
is_thin_client = False
try:
    from chromadb.is_thin_client import is_thin_client
except ImportError:
    is_thin_client = False
```

**Thin Client Restrictions** ([chromadb/config.py:377-386]()):
When `is_thin_client = True`, the System enforces that only `FastAPI` or `AsyncFastAPI` can be used:
```python
if is_thin_client:
    if settings["chroma_api_impl"] not in [
        "chromadb.api.fastapi.FastAPI",
        "chromadb.api.async_fastapi.AsyncFastAPI",
    ]:
        raise RuntimeError(
            "Chroma is running in http-only client mode, and can only be run "
            "with 'chromadb.api.fastapi.FastAPI' or "
            "'chromadb.api.async_fastapi.AsyncFastAPI' as the chroma_api_impl."
        )
```

**Package Dependencies Comparison**

*Full Client* ([pyproject.toml:10]()):
- Includes `build >= 1.0.3` (for Rust compilation)
- Includes `chroma-hnswlib==0.7.6` (vector index)
- Includes `fastapi>=0.115.9` (server mode support)
- Full set of production dependencies

*Thin Client* ([clients/python/pyproject.toml:16-31]()):
- Only HTTP client dependencies: `httpx>=0.27.0`
- Core types and telemetry
- Significantly smaller installation size

**Sources:** [chromadb/__init__.py:130-136](), [chromadb/config.py:19-24](), [chromadb/config.py:377-386](), [pyproject.toml:10](), [clients/python/pyproject.toml:16-31]()

---

## SQLite Version Compatibility

ChromaDB requires SQLite >= 3.35.0 for embedded modes. The client factory includes automatic handling for Google Colab environments with outdated SQLite.

**Compatibility Check** ([chromadb/__init__.py:118-159]()):
```python
IN_COLAB = is_in_colab()

if not is_client:
    import sqlite3
    
    if sqlite3.sqlite_version_info < (3, 35, 0):
        if IN_COLAB:
            # Auto-upgrade SQLite in Colab
            import subprocess
            import sys

            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "pysqlite3-binary"]
            )
            __import__("pysqlite3")
            sys.modules["sqlite3"] = sys.modules.pop("pysqlite3")
        else:
            raise RuntimeError(
                "\033[91mYour system has an unsupported version of sqlite3. Chroma \
                    requires sqlite3 >= 3.35.0.\033[0m\n"
                "\033[94mPlease visit \
                    https://docs.trychroma.com/troubleshooting#sqlite to learn how \
                    to upgrade.\033[0m"
            )
```

This check only runs for non-thin-client installations since the thin client doesn't use SQLite.

**Sources:** [chromadb/__init__.py:118-159]()

---

## Summary: Factory Function Selection Guide

```mermaid
graph TB
    Start["Select Client Type"]
    
    Question1{"Local or<br/>Remote?"}
    Question2{"Persist<br/>data?"}
    Question3{"Need async?"}
    Question4{"Cloud or<br/>self-hosted?"}
    Question5{"Need admin<br/>operations?"}
    
    Ephemeral["EphemeralClient()"]
    Persistent["PersistentClient()"]
    RustLocal["RustClient(path)"]
    HttpSync["HttpClient()"]
    HttpAsync["AsyncHttpClient()"]
    Cloud["CloudClient()"]
    Admin["AdminClient()"]
    
    Start --> Question5
    Question5 -->|"Yes"| Admin
    Question5 -->|"No"| Question1
    
    Question1 -->|"Local"| Question2
    Question2 -->|"No"| Ephemeral
    Question2 -->|"Yes"| Persistent
    
    Question1 -->|"Remote"| Question4
    Question4 -->|"Cloud"| Cloud
    Question4 -->|"Self-hosted"| Question3
    Question3 -->|"No"| HttpSync
    Question3 -->|"Yes"| HttpAsync
```

**Quick Reference Decision Matrix**

| Scenario | Recommended Factory | Key Settings |
|----------|-------------------|--------------|
| Testing/prototyping | `EphemeralClient()` | `is_persistent=False` |
| Local development | `PersistentClient("./data")` | `is_persistent=True` |
| Performance-critical embedded | `RustClient("./data")` | `chroma_api_impl=RustBindingsAPI` |
| Production client-server | `HttpClient(host, port, ssl=True)` | `chroma_api_impl=FastAPI` |
| Async Python app | `AsyncHttpClient(host, port)` | `chroma_api_impl=AsyncFastAPI` |
| Managed cloud service | `CloudClient(api_key=...)` | `FastAPI + auth` |
| Multi-tenant management | `AdminClient(settings)` | Admin-level operations |
| Custom configuration | `Client(settings)` | Full control over settings |

**Sources:** [chromadb/__init__.py:172-456]()

---

# Page: Rust Client Library

# Rust Client Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/blockstore/src/arrow/block/value/f32_value.rs](rust/blockstore/src/arrow/block/value/f32_value.rs)
- [rust/chroma/README.md](rust/chroma/README.md)
- [rust/chroma/src/client/chroma_http_client.rs](rust/chroma/src/client/chroma_http_client.rs)
- [rust/chroma/src/client/metrics.rs](rust/chroma/src/client/metrics.rs)
- [rust/chroma/src/client/mod.rs](rust/chroma/src/client/mod.rs)
- [rust/chroma/src/client/options.rs](rust/chroma/src/client/options.rs)
- [rust/chroma/src/collection.rs](rust/chroma/src/collection.rs)
- [rust/chroma/src/embed/bm25_tokenizer.rs](rust/chroma/src/embed/bm25_tokenizer.rs)
- [rust/chroma/src/embed/mod.rs](rust/chroma/src/embed/mod.rs)
- [rust/chroma/src/embed/murmur3_abs_hasher.rs](rust/chroma/src/embed/murmur3_abs_hasher.rs)
- [rust/chroma/src/embed/ollama.rs](rust/chroma/src/embed/ollama.rs)
- [rust/chroma/src/lib.rs](rust/chroma/src/lib.rs)
- [rust/chroma/src/types.rs](rust/chroma/src/types.rs)
- [rust/cli/Cargo.toml](rust/cli/Cargo.toml)
- [rust/cli/install/install.ps1](rust/cli/install/install.ps1)
- [rust/cli/install/install.sh](rust/cli/install/install.sh)
- [rust/cli/src/commands/browse.rs](rust/cli/src/commands/browse.rs)
- [rust/cli/src/commands/copy.rs](rust/cli/src/commands/copy.rs)
- [rust/cli/src/commands/db.rs](rust/cli/src/commands/db.rs)
- [rust/cli/src/commands/install.rs](rust/cli/src/commands/install.rs)
- [rust/cli/src/commands/login.rs](rust/cli/src/commands/login.rs)
- [rust/cli/src/commands/mod.rs](rust/cli/src/commands/mod.rs)
- [rust/cli/src/commands/profile.rs](rust/cli/src/commands/profile.rs)
- [rust/cli/src/commands/run.rs](rust/cli/src/commands/run.rs)
- [rust/cli/src/commands/update.rs](rust/cli/src/commands/update.rs)
- [rust/cli/src/commands/vacuum.rs](rust/cli/src/commands/vacuum.rs)
- [rust/cli/src/config_store.rs](rust/cli/src/config_store.rs)
- [rust/cli/src/terminal.rs](rust/cli/src/terminal.rs)
- [rust/cli/src/ui_utils.rs](rust/cli/src/ui_utils.rs)
- [rust/cli/src/utils.rs](rust/cli/src/utils.rs)
- [rust/index/src/spann/fast_writer.rs](rust/index/src/spann/fast_writer.rs)
- [rust/js_bindings/npm/darwin-arm64/package.json](rust/js_bindings/npm/darwin-arm64/package.json)
- [rust/js_bindings/npm/darwin-x64/package.json](rust/js_bindings/npm/darwin-x64/package.json)
- [rust/js_bindings/npm/linux-arm64-gnu/package.json](rust/js_bindings/npm/linux-arm64-gnu/package.json)
- [rust/js_bindings/npm/linux-x64-gnu/package.json](rust/js_bindings/npm/linux-x64-gnu/package.json)
- [rust/js_bindings/npm/win32-arm64-msvc/package.json](rust/js_bindings/npm/win32-arm64-msvc/package.json)
- [rust/js_bindings/npm/win32-x64-msvc/package.json](rust/js_bindings/npm/win32-x64-msvc/package.json)

</details>



## Purpose and Scope

The Rust client library (`chroma` crate) provides a type-safe HTTP client for interacting with ChromaDB. It implements the complete ChromaDB API including collection management, record operations (add/update/upsert/delete), and advanced search capabilities with hybrid ranking.

The client communicates exclusively with ChromaDB servers via HTTP/REST. It supports multiple authentication methods including Chroma Cloud API keys, automatic tenant/database resolution, connection pooling via `reqwest::Client`, and exponential backoff retry policies via `backon::Retryable`.

Key features:
- **Type Safety**: Request/response types with compile-time validation.
- **Embedding Functions**: Built-in support for Ollama (local) and Chroma Cloud (Qwen/Splade) embedding functions [rust/chroma/src/embed/mod.rs:1-20]().
- **Search API**: Hybrid search with `RankExpr` DSL for combining dense and sparse vectors.
- **Sparse Vectors**: Built-in BM25 and SPLADE support with coordinate list (COO) serialization [rust/chroma/src/types.rs:92-96]().
- **Observability**: Optional OpenTelemetry metrics integration for request latency and retry tracking [rust/chroma/src/client/metrics.rs:1-15]().

**Sources:** [rust/chroma/src/lib.rs:1-100](), [rust/chroma/README.md:1-79]()

---

## Client Architecture

The Rust client library is structured as a lightweight HTTP wrapper over ChromaDB's REST API. The core architecture consists of three main components: the `ChromaHttpClient` for database-level operations, `ChromaCollection` handles for collection-specific operations, and a comprehensive type system for requests and responses.

```mermaid
graph TB
    subgraph "Client Crate (rust/chroma)"
        Client["ChromaHttpClient<br/>rust/chroma/src/client/chroma_http_client.rs"]
        Collection["ChromaCollection<br/>rust/chroma/src/collection.rs"]
        Options["ChromaHttpClientOptions<br/>rust/chroma/src/client/options.rs"]
        EF["EmbeddingFunction Trait<br/>rust/chroma/src/embed/mod.rs"]
    end
    
    subgraph "Type System (rust/types)"
        Metadata["Metadata & MetadataValue<br/>rust/chroma/src/types.rs"]
        SparseVec["SparseVector<br/>rust/chroma/src/types.rs"]
        Schema["Schema & VectorIndexConfig<br/>rust/chroma/src/types.rs"]
    end
    
    subgraph "HTTP Layer"
        Reqwest["reqwest::Client<br/>Connection pooling"]
        Retry["backon::Retryable<br/>Exponential backoff"]
        Breaker["failsafe::CircuitBreaker<br/>Backend protection"]
    end
    
    Client -->|contains| Reqwest
    Client -->|uses| Retry
    Client -->|uses| Breaker
    Client -->|creates| Collection
    Client -->|configured by| Options
    
    Collection -->|manages| EF
    Collection -->|uses| Schema
    Collection -->|uses| Metadata
    
    Reqwest -->|HTTP/REST| API["Chroma API<br/>Frontend Service"]
    
    style Client fill:#e1f5ff
    style Collection fill:#fff4e1
    style Options fill:#f0e1ff
```

**Sources:** [rust/chroma/src/client/chroma_http_client.rs:108-121](), [rust/chroma/src/collection.rs:69-74](), [rust/chroma/src/client/options.rs:165-186]()

---

## Client Initialization

### ChromaHttpClient Construction

The `ChromaHttpClient` is the primary entry point for all database operations. It manages HTTP connection pooling, authentication, and automatic retries. The client is constructed from `ChromaHttpClientOptions`, which bundles endpoint configuration, authentication method, and retry behavior.

```mermaid
graph LR
    subgraph "Construction Methods"
        New["ChromaHttpClient::new()<br/>Line 174"]
        FromEnv["ChromaHttpClient::from_env()<br/>Line 216"]
        Cloud["ChromaHttpClient::cloud()<br/>Line 239"]
    end
    
    subgraph "Configuration"
        Options["ChromaHttpClientOptions<br/>Line 170"]
        Endpoint["endpoint: reqwest::Url"]
        Auth["auth_method: ChromaAuthMethod"]
        Retry["retry_options: ChromaRetryOptions"]
        Tenant["tenant_id: Option<String>"]
        Database["database_name: Option<String>"]
    end
    
    subgraph "Client State"
        ReqwestClient["reqwest::Client<br/>with connection pool"]
        RetryPolicy["ExponentialBuilder<br/>retry policy"]
        TenantCache["Arc<Mutex<Option<String>>><br/>cached tenant_id"]
        DbCache["Arc<Mutex<Option<String>>><br/>cached database_name"]
        Breakers["Arc<Mutex<HashMap<Url, Breaker>>>"]
    end
    
    Options -->|contains| Endpoint
    Options -->|contains| Auth
    Options -->|contains| Retry
    Options -->|contains| Tenant
    Options -->|contains| Database
    
    New -->|takes| Options
    FromEnv -->|builds| Options
    Cloud -->|builds| Options
    
    New -->|creates| ReqwestClient
    New -->|creates| RetryPolicy
    New -->|initializes| TenantCache
    New -->|initializes| DbCache
    New -->|initializes| Breakers
```

**Sources:** [rust/chroma/src/client/chroma_http_client.rs:163-195](), [rust/chroma/src/client/options.rs:165-186]()

### Configuration Options

`ChromaHttpClientOptions` supports multiple construction patterns:

| Method | Use Case | Environment Variables | Default Endpoint |
|--------|----------|----------------------|------------------|
| `ChromaHttpClientOptions::default()` | Local development | None | `http://localhost:8000` |
| `ChromaHttpClientOptions::from_env()` | Self-hosted | `CHROMA_ENDPOINT`, `CHROMA_TENANT`, `CHROMA_DATABASE` | `http://localhost:8000` |
| `ChromaHttpClientOptions::from_cloud_env()` | Chroma Cloud | `CHROMA_API_KEY`, `CHROMA_ENDPOINT`, `CHROMA_TENANT`, `CHROMA_DATABASE` | `https://api.trychroma.com` |
| `ChromaHttpClientOptions::cloud()` | Chroma Cloud (explicit) | None | `https://api.trychroma.com` |

**Sources:** [rust/chroma/src/client/options.rs:188-250](), [rust/chroma/README.md:38-64]()

### Circuit Breaking and Failover

The Rust client implements a sophisticated failover mechanism using `failsafe` circuit breakers. If a backend returns 5xx errors or `TOO_MANY_REQUESTS`, the breaker trips, and the client will attempt to route requests to alternative endpoints if configured in `ChromaHttpClientOptions.endpoints` [rust/chroma/src/client/chroma_http_client.rs:102-121]().

**Failure Predicate:** The `BackendFailurePredicate` defines what constitutes a backend failure:
- `reqwest::Error` (Network issues) [rust/chroma/src/client/chroma_http_client.rs:141]()
- `serde_json::Error` (Serialization issues) [rust/chroma/src/client/chroma_http_client.rs:141]()
- `StatusCode::TOO_MANY_REQUESTS` or 5xx server errors [rust/chroma/src/client/chroma_http_client.rs:142-144]()

**Sources:** [rust/chroma/src/client/chroma_http_client.rs:102-161]()

---

## Embedding Functions

The Rust client provides a trait-based system for embedding functions, allowing for both client-side and server-side (via metadata configuration) embedding.

### EmbeddingFunction Trait
Defined in `rust/chroma/src/embed/mod.rs`, this trait requires two methods:
- `embed_strs`: Embeds a batch of strings for storage [rust/chroma/src/collection.rs:107-112]().
- `embed_query_strs`: Embeds strings for querying (often uses different prompts/tasks) [rust/chroma/src/collection.rs:114-122]().

### Built-in Providers
1. **Ollama**: Connects to a local Ollama server (default `http://localhost:11434`) for private inference [rust/chroma/src/embed/ollama.rs:25-48]().
2. **Chroma Cloud Qwen**: A dense embedding function optimized for Chroma Cloud [rust/chroma/src/embed/chroma_cloud.rs:21-30]().
3. **Chroma Cloud Splade**: A sparse embedding function for lexical matching [rust/chroma/src/embed/chroma_cloud.rs:223-232]().

### Default Resolution
When a `ChromaCollection` is retrieved, the client attempts to resolve a default embedding function based on the collection's `Schema`. If the schema specifies a known configuration (like Qwen), the client automatically initializes the corresponding embedder using the provided API key [rust/chroma/src/collection.rs:135-152]().

**Sources:** [rust/chroma/src/embed/mod.rs:1-20](), [rust/chroma/src/collection.rs:98-152](), [rust/chroma/src/embed/ollama.rs:1-134]()

---

## Collection Operations

### Type-Safe CRUD
The `ChromaCollection` handle provides methods for managing records. The `add`, `update`, and `upsert` methods accept optional embeddings. If embeddings are omitted but an `EmbeddingFunction` is configured, the client automatically computes them from the provided documents [rust/chroma/src/collection.rs:693-710]().

### Search and Query DSL
The Rust client supports the full expressiveness of the Chroma search engine:

| Operation | Method | Payload Type |
|-----------|--------|--------------|
| **Query** | `query()` | `QueryRequest` [rust/chroma/src/collection.rs:64-65]() |
| **Search** | `search()` | `SearchPayload` [rust/chroma/src/collection.rs:439-445]() |

**Hybrid Search Example:**
The client can combine multiple `RankExpr` variants, such as combining dense KNN and sparse KNN results using Reciprocal Rank Fusion (RRF) or linear weights [rust/chroma/examples/embeddings.rs:165-189]().

```mermaid
graph LR
    subgraph "Search DSL (rust/types/src/operator.rs)"
        Payload["SearchPayload"]
        Rank["RankExpr"]
        Knn["Knn { query, key, limit }"]
        RRF["Rrf { children, k, weights }"]
    end
    
    Payload -->|contains| Rank
    Rank -->|can be| Knn
    Rank -->|can be| RRF
    RRF -->|fuses| Knn
```

**Sources:** [rust/chroma/src/collection.rs:43-74](), [rust/chroma/src/collection.rs:439-486](), [rust/chroma/examples/embeddings.rs:165-189]()

---

## Error Handling

The client uses `ChromaHttpClientError` to categorize failures:

| Variant | Cause |
|---------|-------|
| `RequestError` | Network-level failure (e.g., timeout) [rust/chroma/src/client/chroma_http_client.rs:41-42]() |
| `ApiError` | Server returned a structured error (e.g., 404, 403) [rust/chroma/src/client/chroma_http_client.rs:43-47]() |
| `NoBackendAvailable` | All circuit breakers for configured endpoints are tripped [rust/chroma/src/client/chroma_http_client.rs:58-59]() |
| `EmbeddingFunctionError` | Failure during local embedding computation [rust/chroma/src/client/chroma_http_client.rs:76-77]() |
| `StaleReadError` | Transactional read token is no longer valid [rust/chroma/src/client/chroma_http_client.rs:82-83]() |

**Sources:** [rust/chroma/src/client/chroma_http_client.rs:38-87]()

---

## OpenTelemetry and Metrics

When the `opentelemetry` feature is enabled, the client uses a global `Metrics` singleton to track performance [rust/chroma/src/client/chroma_http_client.rs:98-100]().

**Key Metrics:**
- **Request Latency**: Measured per operation type.
- **Retry Counts**: Tracks how often exponential backoff is triggered.
- **Circuit Breaker Status**: Monitor backend availability.

**Sources:** [rust/chroma/src/client/metrics.rs:1-76](), [rust/chroma/src/client/chroma_http_client.rs:98-100]()

---

# Page: JavaScript Client

# JavaScript Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/js/DEVELOP.md](clients/js/DEVELOP.md)
- [clients/js/package.json](clients/js/package.json)
- [clients/js/packages/chromadb-client/package.json](clients/js/packages/chromadb-client/package.json)
- [clients/js/packages/chromadb-core/package.json](clients/js/packages/chromadb-core/package.json)
- [clients/js/packages/chromadb-core/src/ChromaClient.ts](clients/js/packages/chromadb-core/src/ChromaClient.ts)
- [clients/js/packages/chromadb-core/src/Collection.ts](clients/js/packages/chromadb-core/src/Collection.ts)
- [clients/js/packages/chromadb-core/test/auth.basic.test.ts](clients/js/packages/chromadb-core/test/auth.basic.test.ts)
- [clients/js/packages/chromadb-core/test/collection.client.test.ts](clients/js/packages/chromadb-core/test/collection.client.test.ts)
- [clients/js/packages/chromadb/package.json](clients/js/packages/chromadb/package.json)
- [clients/js/pnpm-lock.yaml](clients/js/pnpm-lock.yaml)
- [clients/new-js/packages/ai-embeddings/default-embed/src/index.ts](clients/new-js/packages/ai-embeddings/default-embed/src/index.ts)
- [clients/new-js/packages/chromadb/examples/conditional-transactions.ts](clients/new-js/packages/chromadb/examples/conditional-transactions.ts)
- [clients/new-js/packages/chromadb/scripts/gen-api.ts](clients/new-js/packages/chromadb/scripts/gen-api.ts)
- [clients/new-js/packages/chromadb/scripts/start-chroma-common.ts](clients/new-js/packages/chromadb/scripts/start-chroma-common.ts)
- [clients/new-js/packages/chromadb/scripts/start-chroma-jest.ts](clients/new-js/packages/chromadb/scripts/start-chroma-jest.ts)
- [clients/new-js/packages/chromadb/scripts/start-chroma.ts](clients/new-js/packages/chromadb/scripts/start-chroma.ts)
- [clients/new-js/packages/chromadb/scripts/tsconfig.json](clients/new-js/packages/chromadb/scripts/tsconfig.json)
- [clients/new-js/packages/chromadb/src/chroma-client.ts](clients/new-js/packages/chromadb/src/chroma-client.ts)
- [clients/new-js/packages/chromadb/src/chroma-fetch.ts](clients/new-js/packages/chromadb/src/chroma-fetch.ts)
- [clients/new-js/packages/chromadb/src/collection-configuration.ts](clients/new-js/packages/chromadb/src/collection-configuration.ts)
- [clients/new-js/packages/chromadb/src/collection.ts](clients/new-js/packages/chromadb/src/collection.ts)
- [clients/new-js/packages/chromadb/src/embedding-function.ts](clients/new-js/packages/chromadb/src/embedding-function.ts)
- [clients/new-js/packages/chromadb/src/errors.ts](clients/new-js/packages/chromadb/src/errors.ts)
- [clients/new-js/packages/chromadb/src/index.ts](clients/new-js/packages/chromadb/src/index.ts)
- [clients/new-js/packages/chromadb/src/schema.ts](clients/new-js/packages/chromadb/src/schema.ts)
- [clients/new-js/packages/chromadb/src/types.ts](clients/new-js/packages/chromadb/src/types.ts)
- [clients/new-js/packages/chromadb/src/utils.ts](clients/new-js/packages/chromadb/src/utils.ts)
- [clients/new-js/packages/chromadb/test/collection.config.client.test.ts](clients/new-js/packages/chromadb/test/collection.config.client.test.ts)
- [clients/new-js/packages/chromadb/test/collection.handle.test.ts](clients/new-js/packages/chromadb/test/collection.handle.test.ts)
- [clients/new-js/packages/chromadb/test/conditional-transaction.test.ts](clients/new-js/packages/chromadb/test/conditional-transaction.test.ts)
- [clients/new-js/packages/chromadb/test/get.collection.test.ts](clients/new-js/packages/chromadb/test/get.collection.test.ts)
- [clients/new-js/packages/chromadb/test/schema.test.ts](clients/new-js/packages/chromadb/test/schema.test.ts)
- [clients/new-js/packages/chromadb/tsconfig.json](clients/new-js/packages/chromadb/tsconfig.json)
- [docs/mintlify/cloud/schema/index-reference.mdx](docs/mintlify/cloud/schema/index-reference.mdx)
- [rust/chroma/examples/embeddings.rs](rust/chroma/examples/embeddings.rs)
- [rust/chroma/src/embed/chroma_cloud.rs](rust/chroma/src/embed/chroma_cloud.rs)
- [rust/js_bindings/package.json](rust/js_bindings/package.json)

</details>



## Purpose and Scope

This document describes the JavaScript/TypeScript client library for ChromaDB, which provides a REST API-based interface for interacting with ChromaDB servers from JavaScript and TypeScript applications. The JavaScript client is a thin HTTP client that communicates with ChromaDB's REST API endpoints exposed by either the Rust Frontend Service or Python FastAPI Server.

The JavaScript client is maintained in the `clients/js/` and `clients/new-js/` directories and published to npm. The library is designed to support both Node.js and browser environments, with full TypeScript support for type-safe interactions with the vector database.

For information about other client libraries, see:
- Python Client API: [2.1]()
- Rust Client Library: [2.3]()
- Client deployment modes and factory functions: [2.2]()

**Sources:** [clients/js/package.json:1-8](), [clients/new-js/packages/chromadb/src/chroma-client.ts:1-25]()

## Client Architecture

The JavaScript client follows a modern TypeScript architecture, leveraging generated API bindings and a high-level `ChromaClient` class to manage connections and collection operations.

### Component Map: Natural Language to Code Entity

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserApp["User Application"]
        CollObj["Collection Object"]
        Connection["Server Connection"]
        VectorOp["Vector Operation"]
    end

    subgraph "Code Entity Space"
        ClientClass["ChromaClient class<br/>(chroma-client.ts)"]
        CollectionInt["Collection interface<br/>(collection.ts)"]
        CollectionImpl["CollectionImpl class<br/>(collection.ts)"]
        APIService["CollectionService / RecordService<br/>(api/index.ts)"]
        FetchClient["chromaFetch<br/>(chroma-fetch.ts)"]
    end

    UserApp -->|"initializes"| ClientClass
    CollObj -->|"represented by"| CollectionInt
    ClientClass -->|"creates"| CollectionImpl
    CollectionImpl -->|"calls"| APIService
    Connection -->|"managed by"| FetchClient
    VectorOp -->|"executed via"| APIService
```

**Sources:** [clients/new-js/packages/chromadb/src/chroma-client.ts:81-145](), [clients/new-js/packages/chromadb/src/collection.ts:140-230]()

### Client-Server Communication Flow

The JavaScript client is exclusively a remote client. It does not support an embedded/in-memory mode like the Python client.

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Client as "ChromaClient"
    participant Coll as "CollectionImpl"
    participant API as "RecordService (Generated)"
    participant Fetch as "chromaFetch"
    participant Server as "ChromaDB Server"

    App->>Client: createCollection({ name: "docs" })
    Client->>Coll: new CollectionImpl(...)
    App->>Coll: add({ ids, embeddings, documents })
    Coll->>API: addCollectionRecords({ collectionId, payload })
    API->>Fetch: chromaFetch(url, options)
    Fetch->>Server: HTTP POST /api/v2/collections/{id}/add
    Server-->>Fetch: 201 Created
    Fetch-->>App: Promise<void>
```

**Sources:** [clients/new-js/packages/chromadb/src/chroma-client.ts:143-145](), [clients/new-js/packages/chromadb/src/collection.ts:335-360](), [clients/new-js/packages/chromadb/src/chroma-fetch.ts:1-20]()

## Core Classes and Interfaces

### ChromaClient

The `ChromaClient` is the main entry point for the library. It handles authentication, tenant/database context, and collection management.

| Method | Description | Source |
|:-------|:------------|:-------|
| `constructor(args)` | Initializes the client with host, port, and auth headers. | [clients/new-js/packages/chromadb/src/chroma-client.ts:92-145]() |
| `createCollection(args)` | Creates a new collection with optional schema and metadata. | [clients/new-js/packages/chromadb/src/chroma-client.ts:253-300]() |
| `getCollection(args)` | Retrieves an existing collection by name. | [clients/new-js/packages/chromadb/src/chroma-client.ts:311-344]() |
| `listCollections(args)` | Lists all collections in the current database. | [clients/new-js/packages/chromadb/src/chroma-client.ts:232-243]() |
| `heartbeat()` | Checks server connectivity and returns a nanosecond timestamp. | [clients/new-js/packages/chromadb/src/chroma-client.ts:225-230]() |

**Sources:** [clients/new-js/packages/chromadb/src/chroma-client.ts:81-400]()

### Collection

The `Collection` interface defines operations for interacting with data within a specific collection.

| Method | Description | Source |
|:-------|:------------|:-------|
| `add(args)` | Adds new records (IDs, embeddings, metadata, documents) to the collection. | [clients/new-js/packages/chromadb/src/collection.ts:174-185]() |
| `query(args)` | Performs similarity search using query embeddings or text. | [clients/new-js/packages/chromadb/src/collection.ts:218-230]() |
| `get(args)` | Retrieves records by ID or using `where` filters. | [clients/new-js/packages/chromadb/src/collection.ts:192-205]() |
| `upsert(args)` | Updates existing records or adds them if they don't exist. | [clients/new-js/packages/chromadb/src/collection.ts:262-273]() |
| `count()` | Returns the total number of records in the collection. | [clients/new-js/packages/chromadb/src/collection.ts:161-169]() |

**Sources:** [clients/new-js/packages/chromadb/src/collection.ts:140-280]()

## Advanced Features

### Conditional Transactions (OCC)

The JavaScript client supports Optimistic Concurrency Control (OCC) through conditional transactions. This allows users to perform atomic read-modify-write operations.

```mermaid
graph LR
    subgraph "Conditional Transaction"
        Get["transaction.get()"]
        Buffer["Buffer Writes<br/>(add/update/delete)"]
        Commit["transaction.commit()"]
    end
    
    Get -->|"captures version"| Buffer
    Buffer --> Commit
    Commit -->|"Success"| Done["Done"]
    Commit -->|"Conflict"| Retry["Retry Loop"]
    Retry --> Get
```

The `ConditionalCollectionTransaction` interface provides a `run` method that automatically handles retries for `ChromaConditionalWriteConflictError` and `ChromaStaleReadError`.

**Sources:** [clients/new-js/packages/chromadb/src/collection.ts:100-134](), [clients/new-js/packages/chromadb/src/errors.ts:50-70]()

### Schema and Embedding Functions

Chroma JavaScript client integrates with various embedding providers (OpenAI, Cohere, etc.) through the `EmbeddingFunction` interface. When a collection is created with a `Schema`, the client can automatically generate embeddings for text documents.

The `Schema` class [clients/new-js/packages/chromadb/src/schema.ts:229-231]() allows defining the structure and indexing configuration for a collection. It supports configuring default behaviors for different data types (string, float list, sparse vector, int, float, boolean) and overriding these defaults for specific keys like `DOCUMENT_KEY` and `EMBEDDING_KEY` [clients/new-js/packages/chromadb/src/schema.ts:19-20]().

The `EmbeddingFunction` [clients/new-js/packages/chromadb/src/embedding-function.ts:15-53]() and `SparseEmbeddingFunction` [clients/new-js/packages/chromadb/src/embedding-function.ts:60-94]() interfaces define how text is converted into dense or sparse vector embeddings. These functions can be registered using `registerEmbeddingFunction` [clients/new-js/packages/chromadb/src/embedding-function.ts:193-203]() and `registerSparseEmbeddingFunction` [clients/new-js/packages/chromadb/src/embedding-function.ts:211-221]() respectively. The client automatically resolves the appropriate embedding function based on the collection's schema [clients/new-js/packages/chromadb/src/chroma-client.ts:33-50]().

The `Cmek` class [clients/new-js/packages/chromadb/src/schema.ts:62-166]() provides support for Customer-Managed Encryption Keys (CMEK), currently for Google Cloud Platform (GCP). This allows users to specify their own encryption keys for collection data.

**Sources:** [clients/new-js/packages/chromadb/src/schema.ts:1-68](), [clients/new-js/packages/chromadb/src/embedding-function.ts:1-18](), [clients/new-js/packages/chromadb/src/schema.ts:19-20](), [clients/new-js/packages/chromadb/src/schema.ts:229-231](), [clients/new-js/packages/chromadb/src/embedding-function.ts:15-53](), [clients/new-js/packages/chromadb/src/embedding-function.ts:60-94](), [clients/new-js/packages/chromadb/src/embedding-function.ts:193-203](), [clients/new-js/packages/chromadb/src/embedding-function.ts:211-221](), [clients/new-js/packages/chromadb/src/chroma-client.ts:33-50](), [clients/new-js/packages/chromadb/src/schema.ts:62-166]()

## Internal Package Structure

The project is structured as a monorepo using `pnpm`.

| Package Path | Purpose |
|:-------------|:--------|
| `clients/js/` | Root directory for the JavaScript client monorepo. |
| `clients/new-js/packages/chromadb/` | The primary modern TypeScript client implementation. |
| `clients/js/packages/chromadb-client/` | Public package with peer dependencies for embedding libraries. |
| `clients/js/packages/chromadb/` | Public package with bundled dependencies for embedding libraries. |
| `clients/js/packages/@internal/chromadb-core/` | Internal package containing shared core functionality. |
| `rust/js_bindings/` | Rust-based Node.js bindings (N-API) for performance-critical tasks. |

**Sources:** [clients/js/package.json:1-62](), [clients/js/DEVELOP.md:6-12](), [clients/js/packages/chromadb-client/package.json:1-79](), [clients/js/packages/chromadb/package.json:1-65](), [clients/js/packages/chromadb-core/package.json:1-53](), [rust/js_bindings/package.json:1-38]()

## Development and Build

The client uses `tsup` for bundling and `jest` for testing. The API layer is generated from the server's OpenAPI specification using a custom script.

- **Build Command**: `pnpm build` runs `tsup` to generate CJS and ESM builds for all packages [clients/js/package.json:52]().
- **API Generation**: `pnpm genapi` executes `./genapi.sh` [clients/js/package.json:60]() which in turn uses `openapi-generator-plus` [clients/js/package.json:12]() to update the generated API clients.
- **Testing**: `pnpm test` runs the Jest test suite [clients/js/package.json:55](), often using `testcontainers` [clients/js/package.json:24]() to spin up a real ChromaDB instance.

**Sources:** [clients/js/package.json:51-61](), [clients/js/package.json:24-28](), [clients/js/package.json:12](), [clients/js/package.json:52](), [clients/js/package.json:55](), [clients/js/package.json:60]()

---

# Page: Type System and Data Model

# Type System and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/db/impl/grpc/client.py](chromadb/db/impl/grpc/client.py)
- [chromadb/db/impl/grpc/server.py](chromadb/db/impl/grpc/server.py)
- [chromadb/db/mixins/sysdb.py](chromadb/db/mixins/sysdb.py)
- [chromadb/db/system.py](chromadb/db/system.py)
- [chromadb/proto/convert.py](chromadb/proto/convert.py)
- [chromadb/test/api/test_schema.py](chromadb/test/api/test_schema.py)
- [chromadb/test/api/test_schema_e2e.py](chromadb/test/api/test_schema_e2e.py)
- [chromadb/types.py](chromadb/types.py)
- [clients/new-js/packages/chromadb/src/api/sdk.gen.ts](clients/new-js/packages/chromadb/src/api/sdk.gen.ts)
- [clients/new-js/packages/chromadb/src/api/types.gen.ts](clients/new-js/packages/chromadb/src/api/types.gen.ts)
- [rust/sqlite/migrations/metadb/00006-metadata-array-support.sqlite.sql](rust/sqlite/migrations/metadb/00006-metadata-array-support.sqlite.sql)
- [rust/sqlite/src/helpers.rs](rust/sqlite/src/helpers.rs)
- [rust/sqlite/src/lib.rs](rust/sqlite/src/lib.rs)
- [rust/sqlite/src/table.rs](rust/sqlite/src/table.rs)
- [rust/types/src/collection_schema.rs](rust/types/src/collection_schema.rs)
- [rust/types/src/record.rs](rust/types/src/record.rs)
- [rust/types/src/segment_scope.rs](rust/types/src/segment_scope.rs)
- [rust/types/src/validators.rs](rust/types/src/validators.rs)

</details>



## Purpose and Scope

This document describes ChromaDB's type system and data model, which define how data is structured, validated, and stored throughout the system. It covers the fundamental types (IDs, embeddings, metadata), the tenant/database/collection hierarchy, the schema configuration system, and how records flow through operations.

For information about specific collection configuration options and index types, see [Collection Types and Schema Configuration](#3.1). For details on metadata structures and validation, see [Record and Metadata Types](#3.2). For query filtering and ranking expressions, see [Query Expression System](#3.3).

## Multi-Tenant Hierarchy

ChromaDB organizes data in a three-level hierarchy: **Tenant → Database → Collection**. This structure enables multi-tenancy with isolation boundaries at each level.

```mermaid
graph TB
    subgraph "Multi-Tenant Hierarchy"
        Tenant["Tenant<br/>(name: str)"]
        Database["Database<br/>(id: UUID, name: str, tenant: str)"]
        Collection["Collection<br/>(id: UUID, name: str,<br/>tenant: str, database: str)"]
    end
    
    Tenant -->|"owns many"| Database
    Database -->|"contains many"| Collection
    
    subgraph "Collection Contents"
        Records["Records<br/>(id, embedding, metadata,<br/>document, uri)"]
        Segments["Segments<br/>(vector, metadata, record)"]
    end
    
    Collection -->|"stores"| Records
    Collection -->|"backed by"| Segments
```

**Sources:** [chromadb/types.py:41-52](), [chromadb/types.py:202-211]()

### Tenant

A `Tenant` represents the top-level isolation boundary.

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Unique tenant identifier |

**Sources:** [chromadb/types.py:208-210]()

### Database

A `Database` belongs to a tenant and groups collections:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `UUID` | Unique database identifier |
| `name` | `str` | Database name |
| `tenant` | `str` | Parent tenant name |

**Sources:** [chromadb/types.py:202-206]()

### Collection

A `Collection` is the primary container for records. Each collection has a unique configuration defining its indexes and schema.

**Sources:** [chromadb/types.py:70-115]()

## Collection Data Model

The `Collection` class is the central model for transport, serialization, and storage.

```mermaid
graph LR
    subgraph "Collection Structure [chromadb/types.py]"
        CollectionModel["Collection Class"]
        
        subgraph "Identity Fields"
            ID["id: UUID"]
            Name["name: str"]
            Tenant["tenant: str"]
            Database["database: str"]
        end
        
        subgraph "Configuration Fields"
            Schema["serialized_schema:<br/>Optional[Dict[str, Any]]"]
            ConfigJSON["configuration_json:<br/>Dict[str, Any]"]
            Metadata["metadata:<br/>Optional[Dict[str, Any]]"]
            Dimension["dimension:<br/>Optional[int]"]
            Version["version: int"]
        end
        
        subgraph "Internal Fields"
            LogPosition["log_position: int"]
        end
    end
    
    CollectionModel --> ID
    CollectionModel --> Name
    CollectionModel --> Tenant
    CollectionModel --> Database
    CollectionModel --> Schema
    CollectionModel --> ConfigJSON
    CollectionModel --> Metadata
    CollectionModel --> Dimension
    CollectionModel --> Version
    CollectionModel --> LogPosition
```

**Sources:** [chromadb/types.py:70-90]()

### Collection Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | `UUID` | Unique collection identifier |
| `name` | `str` | Collection name |
| `tenant` | `str` | Parent tenant |
| `database` | `str` | Parent database |
| `serialized_schema` | `Optional[Dict]` | The new Schema configuration [rust/types/src/collection_schema.rs:131-157]() |
| `configuration_json` | `Dict[str, Any]` | Serialized `CollectionConfiguration` (HNSW/SPANN/EF) |
| `metadata` | `Optional[Metadata]` | User-provided metadata |
| `dimension` | `Optional[int]` | Vector dimensionality |
| `version` | `int` | Collection version for optimistic concurrency |
| `log_position` | `int` | Write-ahead log sequence position |

**Sources:** [chromadb/types.py:76-89]()

## Fundamental Data Types

ChromaDB uses a consistent set of types across Python and Rust implementations for representing records and their components.

### Core Type Mappings

```mermaid
graph TB
    subgraph "Natural Language / Client Space"
        InputID["ID: string"]
        InputEmb["Embedding: float[]"]
        InputMeta["Metadata: object"]
        InputDoc["Document: string"]
        InputURI["URI: string"]
    end

    subgraph "Code Entity Space (Python/JS)"
        PyID["ID (str)"]
        PyEmb["Vector (np.ndarray)"]
        PyMeta["Metadata (Dict)"]
        PyDoc["Document (str)"]
        PyURI["URI (str)"]
    end

    subgraph "System Representation (Rust/Protobuf)"
        RustID["String"]
        RustVec["chroma_proto::Vector"]
        RustMeta["UpdateMetadata (HashMap)"]
        RustDoc["String (via metadata)"]
        RustURI["String (via metadata)"]
    end

    InputID --> PyID --> RustID
    InputEmb --> PyEmb --> RustVec
    InputMeta --> PyMeta --> RustMeta
    InputDoc --> PyDoc --> RustDoc
    InputURI --> PyURI --> RustURI
```

**Sources:** [chromadb/base_types.py:24-37](), [chromadb/proto/convert.py:53-68](), [rust/types/src/metadata.rs:15-60](), [rust/types/src/record.rs:18-21]()

### Type Definitions Table

| Type Name | Python Type | Rust Type | Description |
|-----------|-------------|-----------|-------------|
| `ID` | `str` | `String` | Unique record identifier |
| `Vector` | `np.ndarray` | `Vec<f32>` | Dense vector embedding |
| `Metadata` | `Dict[str, Any]` | `HashMap<String, MetadataValue>` | Key-value metadata |
| `Document` | `str` | `String` | Text document content, stored as a special metadata key |
| `URI` | `str` | `String` | URI associated with the record, stored as a special metadata key |
| `Operation` | `Enum` | `chroma_proto::Operation` | ADD, UPDATE, UPSERT, DELETE |

**Sources:** [chromadb/base_types.py:24-37](), [chromadb/proto/convert.py:89-100](), [rust/types/src/record.rs:18-21]()

## Metadata Type System

Metadata supports primitive types and specialized structures like sparse vectors. Keys are validated to prevent collision with system-reserved keys.

### Metadata Constraints and Validation
- **Reserved Prefixes**: Metadata keys cannot start with `#` or `$` as these are reserved for system use [rust/types/src/validators.rs:94-104]().
- **Special Keys**: `#document` and `#embedding` are used internally for indexing [rust/types/src/collection_schema.rs:154-155]().
- **Value Types**: Supported types include `string`, `int`, `float`, `bool`, and `sparse_vector` [rust/types/src/collection_schema.rs:137-142]().

**Sources:** [rust/types/src/validators.rs:94-119](), [rust/types/src/collection_schema.rs:131-157]()

## Schema System

Collections use a `Schema` to define field types and index configurations. This enables advanced indexing like Full-Text Search (FTS) and hybrid dense/sparse search.

```mermaid
graph TB
    subgraph "Schema Structure [rust/types/src/collection_schema.rs]"
        SchemaObj["Schema Class"]
        
        subgraph "Defaults"
            DefStr["StringValueType"]
            DefInt["IntValueType"]
            DefFloat["FloatValueType"]
            DefBool["BoolValueType"]
            DefVec["FloatListValueType"]
            DefSparseVec["SparseVectorValueType"]
        end
        
        subgraph "Key Overrides"
            DocKey["#document: StringValueType<br/>(FTS Enabled)"]
            EmbKey["#embedding: FloatListValueType<br/>(Vector Index Enabled)"]
        end
    end
    
    SchemaObj --> DefStr
    SchemaObj --> DefInt
    SchemaObj --> DefFloat
    SchemaObj --> DefBool
    SchemaObj --> DefVec
    SchemaObj --> DefSparseVec
    SchemaObj --> Key Overrides
```

**Sources:** [rust/types/src/collection_schema.rs:131-157](), [chromadb/test/api/test_schema.py:79-151]()

### Index Configuration Types
ChromaDB supports multiple index types, configurable through the schema:
- **VectorIndex**: Supports `HNSW` and `SPANN` [rust/types/src/collection_schema.rs:10-14]().
- **FTSIndex**: Enabled on the `#document` key for full-text search [rust/types/src/collection_schema.rs:154]().
- **InvertedIndex**: Available for `string`, `int`, `float`, and `bool` metadata types [rust/types/src/collection_schema.rs:148-151]().
- **SparseVectorIndex**: Configurable for specific keys to enable sparse vector search [rust/types/src/collection_schema.rs:147]().

**Sources:** [rust/types/src/collection_schema.rs:144-151](), [rust/types/src/spann_configuration.rs:100-146]()

## Record Operations and Payloads

Data is submitted to the API via specific payload structures that group IDs, embeddings, and metadata.

### AddCollectionRecordsPayload
Used for adding records in batches. All arrays must have the same length [clients/new-js/packages/chromadb/src/api/types.gen.ts:19-31]().

| Field | Type | Description |
|-------|------|-------------|
| `ids` | `Array<string>` | Unique identifiers |
| `embeddings` | `EmbeddingsPayload` | Raw f32 arrays or base64 strings |
| `metadatas` | `Array<HashMap>` | Associated metadata |
| `documents` | `Array<string>` | Text content |
| `uris` | `Array<string>` | URIs associated with the records |

**Sources:** [clients/new-js/packages/chromadb/src/api/types.gen.ts:19-31]()

### Conditional Transaction Operations
Chroma supports atomic operations through `ConditionalTransactionOperationPayload`, allowing `add`, `update`, `upsert`, and `delete` within a single transaction [clients/new-js/packages/chromadb/src/api/types.gen.ts:196-208]().

**Sources:** [clients/new-js/packages/chromadb/src/api/types.gen.ts:196-208]()

---

For information about specific collection configuration options and index types, see [Collection Types and Schema Configuration](#3.1). For details on metadata structures and validation, see [Record and Metadata Types](#3.2). For query filtering and ranking expressions, see [Query Expression System](#3.3).

---

# Page: Collection Types and Schema Configuration

# Collection Types and Schema Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/api/collection_configuration.py](chromadb/api/collection_configuration.py)
- [chromadb/api/models/CollectionCommon.py](chromadb/api/models/CollectionCommon.py)
- [chromadb/base_types.py](chromadb/base_types.py)
- [chromadb/test/api/test_schema.py](chromadb/test/api/test_schema.py)
- [chromadb/test/api/test_schema_e2e.py](chromadb/test/api/test_schema_e2e.py)
- [chromadb/test/configurations/test_collection_configuration.py](chromadb/test/configurations/test_collection_configuration.py)
- [chromadb/test/ef/test_ef.py](chromadb/test/ef/test_ef.py)
- [chromadb/test/server/test_fastapi_security.py](chromadb/test/server/test_fastapi_security.py)
- [chromadb/test/utils/test_embedding_function_config_validation.py](chromadb/test/utils/test_embedding_function_config_validation.py)
- [chromadb/utils/embedding_functions/__init__.py](chromadb/utils/embedding_functions/__init__.py)
- [chromadb/utils/embedding_functions/bm25_embedding_function.py](chromadb/utils/embedding_functions/bm25_embedding_function.py)
- [chromadb/utils/embedding_functions/config_validation.py](chromadb/utils/embedding_functions/config_validation.py)
- [chromadb/utils/embedding_functions/fastembed_sparse_embedding_function.py](chromadb/utils/embedding_functions/fastembed_sparse_embedding_function.py)
- [chromadb/utils/embedding_functions/huggingface_sparse_embedding_function.py](chromadb/utils/embedding_functions/huggingface_sparse_embedding_function.py)
- [chromadb/utils/sparse_embedding_utils.py](chromadb/utils/sparse_embedding_utils.py)
- [clients/js/packages/chromadb-core/src/generated/api.ts](clients/js/packages/chromadb-core/src/generated/api.ts)
- [clients/js/packages/chromadb-core/src/generated/models.ts](clients/js/packages/chromadb-core/src/generated/models.ts)
- [clients/js/packages/chromadb-core/src/types.ts](clients/js/packages/chromadb-core/src/types.ts)
- [clients/js/packages/chromadb-core/src/utils.ts](clients/js/packages/chromadb-core/src/utils.ts)
- [clients/js/packages/chromadb-core/test/query.collection.test.ts](clients/js/packages/chromadb-core/test/query.collection.test.ts)
- [clients/js/packages/chromadb-core/test/testEnvSetup.ts](clients/js/packages/chromadb-core/test/testEnvSetup.ts)
- [clients/new-js/packages/chromadb/src/api/sdk.gen.ts](clients/new-js/packages/chromadb/src/api/sdk.gen.ts)
- [clients/new-js/packages/chromadb/src/api/types.gen.ts](clients/new-js/packages/chromadb/src/api/types.gen.ts)
- [go/pkg/sysdb/coordinator/model/collection_configuration.go](go/pkg/sysdb/coordinator/model/collection_configuration.go)
- [rust/types/src/collection_configuration.rs](rust/types/src/collection_configuration.rs)
- [rust/types/src/collection_schema.rs](rust/types/src/collection_schema.rs)
- [rust/types/src/hnsw_configuration.rs](rust/types/src/hnsw_configuration.rs)
- [rust/types/src/spann_configuration.rs](rust/types/src/spann_configuration.rs)
- [rust/types/src/validators.rs](rust/types/src/validators.rs)

</details>



This document describes the core collection data structures in ChromaDB, including the `Collection` type, configuration options for vector indexes (HNSW, SPANN, sparse vectors), schema definitions, and metadata handling. Collections are the primary organizational unit in ChromaDB for storing and querying embeddings.

---

## Collection Data Structure

The `Collection` type is the core data structure representing a collection of embeddings. It contains metadata about the collection, its configuration, schema, and state.

```mermaid
classDiagram
    class Collection {
        +CollectionUuid collection_id
        +String name
        +InternalCollectionConfiguration config
        +Option~Schema~ schema
        +Option~Metadata~ metadata
        +Option~i32~ dimension
        +String tenant
        +String database
        +i64 log_position
        +i32 version
        +u64 total_records_post_compaction
        +u64 size_bytes_post_compaction
        +u64 last_compaction_time_secs
        +Option~String~ version_file_path
        +Option~CollectionUuid~ root_collection_id
        +Option~String~ lineage_file_path
        +SystemTime updated_at
        +DatabaseUuid database_id
        +i32 compaction_failure_count
    }
    
    class CollectionUuid {
        +Uuid uuid
    }
    
    class DatabaseUuid {
        +Uuid uuid
    }
    
    class InternalCollectionConfiguration {
        +VectorIndexConfiguration vector_index
        +Option~EmbeddingFunctionConfiguration~ embedding_function
    }
    
    class Schema {
        +HashMap~String,SchemaField~ keys
        +SchemaDefaults defaults
    }
    
    Collection --> CollectionUuid : has
    Collection --> DatabaseUuid : has
    Collection --> InternalCollectionConfiguration : has
    Collection --> Schema : has optional
```
Sources: [rust/types/src/collection.rs:101-139](), [rust/types/src/collection_configuration.rs:110-114](), [rust/types/src/collection_schema.rs:300-303]()

### Key Collection Fields

| Field | Type | Purpose |
|-------|------|---------|
| `collection_id` | `CollectionUuid` | Unique identifier for the collection |
| `name` | `String` | Human-readable collection name (unique within database) |
| `config` | `InternalCollectionConfiguration` | Vector index configuration (HNSW, SPANN) and embedding function |
| `schema` | `Option<Schema>` | Optional schema defining field types and constraints |
| `metadata` | `Option<Metadata>` | User-defined key-value metadata |
| `dimension` | `Option<i32>` | Embedding dimension (set automatically or explicitly) |
| `tenant` | `String` | Multi-tenancy tenant identifier |
| `database` | `String` | Database name containing this collection |
| `log_position` | `i64` | Log offset of last compacted operation |
| `version` | `i32` | Collection version number (incremented on updates) |
| `total_records_post_compaction` | `u64` | Number of records after last compaction |
| `size_bytes_post_compaction` | `u64` | Size in bytes after last compaction |
| `version_file_path` | `Option<String>` | S3 path to version history file |
| `root_collection_id` | `Option<CollectionUuid>` | For forked collections, points to root |
| `lineage_file_path` | `Option<String>` | S3 path to lineage tracking file |
| `database_id` | `DatabaseUuid` | UUID of the parent database |
| `compaction_failure_count` | `i32` | Number of consecutive compaction failures |

Sources: [rust/types/src/collection.rs:101-139]()

---

## Collection Configuration

Collection configuration controls how embeddings are indexed and queried. ChromaDB supports multiple index types, each with distinct configuration options.

### Configuration Type Hierarchy

```mermaid
graph TD
    CollectionConfiguration_API["CollectionConfiguration<br/>(Public API - Python/JS)"]
    InternalCollectionConfiguration_Rust["InternalCollectionConfiguration<br/>(Internal Representation - Rust)"]
    UpdateCollectionConfiguration_API["UpdateCollectionConfiguration<br/>(Public Update API - Python/JS)"]
    InternalUpdateCollectionConfiguration_Rust["InternalUpdateCollectionConfiguration<br/>(Internal Update - Rust)"]
    
    VectorIndexConfiguration_Rust["VectorIndexConfiguration<br/>(Rust Enum)"]
    EmbeddingFunctionConfiguration_Rust["EmbeddingFunctionConfiguration<br/>(Rust Enum)"]

    HnswConfiguration_Rust["InternalHnswConfiguration<br/>(Rust)"]
    SpannConfiguration_Rust["InternalSpannConfiguration<br/>(Rust)"]
    
    CollectionConfiguration_API -- "Deserializes to" --> InternalCollectionConfiguration_Rust
    UpdateCollectionConfiguration_API -- "Deserializes to" --> InternalUpdateCollectionConfiguration_Rust
    
    InternalCollectionConfiguration_Rust --> VectorIndexConfiguration_Rust
    InternalCollectionConfiguration_Rust --> EmbeddingFunctionConfiguration_Rust
    
    VectorIndexConfiguration_Rust --> HnswConfiguration_Rust
    VectorIndexConfiguration_Rust --> SpannConfiguration_Rust
```
Sources: [chromadb/api/collection_configuration.py:1-10](), [rust/types/src/collection_configuration.rs:110-114](), [rust/types/src/collection_configuration.rs:64-67](), [rust/types/src/collection_configuration.rs:35-42]()

### Internal Collection Configuration

The `InternalCollectionConfiguration` struct holds the active index and embedding function configuration for a collection.

```mermaid
classDiagram
    class InternalCollectionConfiguration {
        +VectorIndexConfiguration vector_index
        +Option~EmbeddingFunctionConfiguration~ embedding_function
    }
    
    class VectorIndexConfiguration {
        <<enumeration>>
        Hnsw(InternalHnswConfiguration)
        Spann(InternalSpannConfiguration)
    }
    
    class EmbeddingFunctionConfiguration {
        <<enumeration>>
        Legacy
        Known(EmbeddingFunctionNewConfiguration)
        Unknown
    }

    class EmbeddingFunctionNewConfiguration {
        +String name
        +serde_json::Value config
    }
    
    class InternalHnswConfiguration {
        +Space space
        +usize m
        +usize ef_construction
        +usize ef_search
        +usize batch_size
        +usize sync_threshold
        +f32 resize_factor
        +u32 num_threads
    }
    
    class InternalSpannConfiguration {
        +u32 search_nprobe
        +f32 search_rng_factor
        +f32 search_rng_epsilon
        +u32 write_nprobe
        +u32 nreplica_count
        +f32 write_rng_factor
        +f32 write_rng_epsilon
        +u32 split_threshold
        +usize num_samples_kmeans
        +f32 initial_lambda
        +u32 reassign_neighbor_count
        +u32 merge_threshold
        +u32 num_centers_to_merge_to
        +Space space
        +usize ef_construction
        +usize ef_search
        +usize max_neighbors
    }
    
    InternalCollectionConfiguration --> VectorIndexConfiguration
    InternalCollectionConfiguration --> EmbeddingFunctionConfiguration
    VectorIndexConfiguration --> InternalHnswConfiguration
    VectorIndexConfiguration --> InternalSpannConfiguration
    EmbeddingFunctionConfiguration --> EmbeddingFunctionNewConfiguration
```
Sources: [rust/types/src/collection_configuration.rs:110-114](), [rust/types/src/collection_configuration.rs:64-67](), [rust/types/src/collection_configuration.rs:35-42](), [rust/types/src/hnsw_configuration.rs:100-108](), [rust/types/src/spann_configuration.rs:100-146]()

### HNSW Configuration

HNSW (Hierarchical Navigable Small World) is a common vector index in ChromaDB. Its parameters are defined in `InternalHnswConfiguration`.

#### HNSW Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `space` | `Space` | `L2` | Distance metric (L2, Cosine, IP) |
| `m` | `usize` | 16 | Number of bi-directional links per node |
| `ef_construction` | `usize` | 100 | Dynamic candidate list size during construction |
| `ef_search` | `usize` | 10 | Dynamic candidate list size during search |
| `batch_size` | `usize` | 100 | Batch size for index construction |
| `sync_threshold` | `usize` | 1000 | Threshold for syncing index to storage |
| `resize_factor` | `f32` | 1.2 | Factor by which to grow index capacity |
| `num_threads` | `u32` | 16 | Number of threads for index operations |

Sources: [rust/types/src/hnsw_configuration.rs:100-108](), [rust/types/src/hnsw_configuration.rs:10-24]()

### SPANN Configuration

SPANN (Space Partitioning ANd Navigation) is a distributed approximate nearest neighbor index. Its parameters are defined in `InternalSpannConfiguration`.

#### SPANN Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `search_nprobe` | `u32` | 64 | Number of probes for search |
| `search_rng_factor` | `f32` | 1.0 | Search RNG factor |
| `search_rng_epsilon` | `f32` | 10.0 | Search RNG epsilon |
| `write_nprobe` | `u32` | 32 | Number of probes for write |
| `nreplica_count` | `u32` | 8 | Number of replicas |
| `write_rng_factor` | `f32` | 1.0 | Write RNG factor |
| `write_rng_epsilon` | `f32` | 5.0 | Write RNG epsilon |
| `split_threshold` | `u32` | 50 | Threshold for splitting segments |
| `num_samples_kmeans` | `usize` | 1000 | Number of samples for KMeans |
| `initial_lambda` | `f32` | 100.0 | Initial lambda value |
| `reassign_neighbor_count` | `u32` | 64 | Number of neighbors to reassign |
| `merge_threshold` | `u32` | 25 | Threshold for merging segments |
| `num_centers_to_merge_to` | `u32` | 8 | Number of centers to merge to |
| `space` | `Space` | `L2` | Distance metric (L2, Cosine, IP) |
| `ef_construction` | `usize` | 200 | Dynamic candidate list size during construction |
| `ef_search` | `usize` | 200 | Dynamic candidate list size during search |
| `max_neighbors` | `usize` | 64 | Number of bi-directional links per node |

Sources: [rust/types/src/spann_configuration.rs:100-146](), [rust/types/src/spann_configuration.rs:7-73]()

---

## Schema System

Schemas define the structure and constraints for collection fields, including specialized indexes for metadata and documents. The `Schema` object is used to configure indexing behavior for different data types and keys within a collection.

### Schema Constants and Types

ChromaDB uses special keys and reserved names for schema definitions.

| Constant | Value | Purpose |
|----------|-------|---------|
| `DOCUMENT_KEY` | `#document` | Key reserved for full-text search indexing |
| `EMBEDDING_KEY` | `#embedding` | Key reserved for dense vector search indexing |
| `FTS_INDEX_NAME` | `fts_index` | Identifier for full-text search index type |
| `VECTOR_INDEX_NAME` | `vector_index` | Identifier for dense vector index type |
| `SPARSE_VECTOR_INDEX_NAME` | `sparse_vector_index` | Identifier for sparse vector index type |
| `STRING_INVERTED_INDEX_NAME` | `string_inverted_index` | Identifier for string inverted index type |
| `INT_INVERTED_INDEX_NAME` | `int_inverted_index` | Identifier for integer inverted index type |
| `FLOAT_INVERTED_INDEX_NAME` | `float_inverted_index` | Identifier for float inverted index type |
| `BOOL_INVERTED_INDEX_NAME` | `bool_inverted_index` | Identifier for boolean inverted index type |

Sources: [rust/types/src/collection_schema.rs:137-156]()

### Schema Validation and Creation

Schemas are validated using the `validate_schema` function before collection creation. The `Schema` class in the Python client provides methods like `create_index` to define indexing configurations.

```mermaid
sequenceDiagram
    participant C as Client (Python)
    participant S_API as Schema API (Python)
    participant F as Frontend Service (Rust)
    participant V as Validator (Rust)
    participant S_DB as SysDB (Rust)
    
    C->>S_API: schema = Schema()
    C->>S_API: schema.create_index(key="my_key", config=StringInvertedIndexConfig())
    C->>F: create_collection(name, schema=schema)
    F->>V: validate_schema(schema_json)
    V-->>F: Result<(), SchemaError>
    F->>S_DB: create_collection(..., serialized_schema)
    S_DB-->>F: CollectionModel
    F-->>C: Collection (Python object)
```
Sources: [chromadb/api/types.py:100-101](), [chromadb/test/api/test_schema.py:154-158](), [rust/types/src/collection_schema.rs:300-303](), [rust/frontend/src/impls/service_based_frontend.rs:142-148]()

### Schema Field Types and Indexing

The `Schema` allows configuring indexing for different data types and specific keys.

```mermaid
classDiagram
    class Schema {
        +HashMap~String,SchemaField~ keys
        +SchemaDefaults defaults
    }

    class SchemaField {
        +Option~StringValueType~ string
        +Option~IntValueType~ int_value
        +Option~FloatValueType~ float_value
        +Option~BoolValueType~ boolean
        +Option~FloatListValueType~ float_list
        +Option~SparseVectorValueType~ sparse_vector
    }

    class StringValueType {
        +Option~StringInvertedIndexType~ string_inverted_index
        +Option~FtsIndexType~ fts_index
    }

    class IntValueType {
        +Option~IntInvertedIndexType~ int_inverted_index
    }

    class FloatValueType {
        +Option~FloatInvertedIndexType~ float_inverted_index
    }

    class BoolValueType {
        +Option~BoolInvertedIndexType~ bool_inverted_index
    }

    class FloatListValueType {
        +Option~VectorIndexType~ vector_index
    }

    class SparseVectorValueType {
        +Option~SparseVectorIndexType~ sparse_vector_index
    }

    class VectorIndexType {
        +bool enabled
        +VectorIndexConfig config
    }

    class SparseVectorIndexType {
        +bool enabled
        +SparseVectorIndexConfig config
    }

    class StringInvertedIndexType {
        +bool enabled
        +StringInvertedIndexConfig config
    }

    class FtsIndexType {
        +bool enabled
        +FtsIndexConfig config
    }

    Schema --> SchemaField : "keys" contains
    Schema --> SchemaDefaults : "defaults" contains
    SchemaField --> StringValueType
    SchemaField --> IntValueType
    SchemaField --> FloatValueType
    SchemaField --> BoolValueType
    SchemaField --> FloatListValueType
    SchemaField --> SparseVectorValueType
    StringValueType --> StringInvertedIndexType
    StringValueType --> FtsIndexType
    IntValueType --> IntInvertedIndexType
    FloatValueType --> FloatInvertedIndexType
    BoolValueType --> BoolInvertedIndexType
    FloatListValueType --> VectorIndexType
    SparseVectorValueType --> SparseVectorIndexType
    VectorIndexType --> VectorIndexConfig
    SparseVectorIndexType --> SparseVectorIndexConfig
```
Sources: [rust/types/src/collection_schema.rs:300-303](), [rust/types/src/collection_schema.rs:310-317](), [rust/types/src/collection_schema.rs:320-323](), [rust/types/src/collection_schema.rs:326-329](), [rust/types/src/collection_schema.rs:332-335](), [rust/types/src/collection_schema.rs:338-341](), [rust/types/src/collection_schema.rs:344-347]()

#### VectorIndexConfig

The `VectorIndexConfig` is used within `FloatListValueType` to configure dense vector indexing. It can specify the distance `space`, an `embedding_function`, a `source_key` (e.g., `#document`), and specific HNSW or SPANN configurations.

```mermaid
classDiagram
    class VectorIndexConfig {
        +Option~Space~ space
        +Option~EmbeddingFunctionConfiguration~ embedding_function
        +Option~String~ source_key
        +Option~HnswIndexConfig~ hnsw
        +Option~SpannIndexConfig~ spann
    }

    class HnswIndexConfig {
        +Option~usize~ ef_construction
        +Option~usize~ max_neighbors
        +Option~usize~ ef_search
        +Option~u32~ num_threads
        +Option~usize~ batch_size
        +Option~usize~ sync_threshold
        +Option~f32~ resize_factor
    }

    class SpannIndexConfig {
        +Option~u32~ search_nprobe
        +Option~u32~ write_nprobe
        +Option~Space~ space
        +Option~usize~ ef_construction
        +Option~usize~ ef_search
        +Option~usize~ max_neighbors
        +Option~u32~ reassign_neighbor_count
        +Option~u32~ split_threshold
        +Option~u32~ merge_threshold
    }

    VectorIndexConfig --> HnswIndexConfig
    VectorIndexConfig --> SpannIndexConfig
```
Sources: [rust/types/src/collection_schema.rs:350-357](), [rust/types/src/collection_schema.rs:360-367](), [rust/types/src/collection_schema.rs:370-380]()

#### SparseVectorIndexConfig

The `SparseVectorIndexConfig` is used within `SparseVectorValueType` to configure sparse vector indexing. It can specify an `embedding_function` and a `source_key`.

```mermaid
classDiagram
    class SparseVectorIndexConfig {
        +Option~SparseEmbeddingFunctionConfiguration~ embedding_function
        +Option~String~ source_key
    }

    class SparseEmbeddingFunctionConfiguration {
        <<enumeration>>
        Legacy
        Known(SparseEmbeddingFunctionNewConfiguration)
        Unknown
    }

    class SparseEmbeddingFunctionNewConfiguration {
        +String name
        +serde_json::Value config
    }

    SparseVectorIndexConfig --> SparseEmbeddingFunctionConfiguration
    SparseEmbeddingFunctionConfiguration --> SparseEmbeddingFunctionNewConfiguration
```
Sources: [rust/types/src/collection_schema.rs:383-386](), [rust/types/src/collection_schema.rs:390-396](), [rust/types/src/collection_schema.rs:399-402]()

### Embedding Functions

Embedding functions are used to convert raw data (like text documents) into dense or sparse vector embeddings. They can be configured at the collection level or within the schema for specific keys.

```mermaid
classDiagram
    class EmbeddingFunctionConfiguration {
        <<enumeration>>
        Legacy
        Known(EmbeddingFunctionNewConfiguration)
        Unknown
    }

    class EmbeddingFunctionNewConfiguration {
        +String name
        +serde_json::Value config
    }

    class SparseEmbeddingFunctionConfiguration {
        <<enumeration>>
        Legacy
        Known(SparseEmbeddingFunctionNewConfiguration)
        Unknown
    }

    class SparseEmbeddingFunctionNewConfiguration {
        +String name
        +serde_json::Value config
    }

    EmbeddingFunctionConfiguration --> EmbeddingFunctionNewConfiguration
    SparseEmbeddingFunctionConfiguration --> SparseEmbeddingFunctionNewConfiguration
```
Sources: [rust/types/src/collection_configuration.rs:35-42](), [rust/types/src/collection_configuration.rs:56-59](), [rust/types/src/collection_schema.rs:390-396](), [rust/types/src/collection_schema.rs:399-402]()

ChromaDB supports a variety of built-in embedding functions, which can be registered and used.
Examples include:
- `OpenAIEmbeddingFunction`
- `CohereEmbeddingFunction`
- `HuggingFaceEmbeddingFunction`
- `SentenceTransformerEmbeddingFunction`
- `Bm25EmbeddingFunction` (for sparse embeddings)
- `ChromaCloudSpladeEmbeddingFunction` (for sparse embeddings)

Sources: [chromadb/utils/embedding_functions/__init__.py:147-185]()

---

## Metadata Configuration

Collections support user-defined metadata for organizing and filtering.

### Metadata Operations

Metadata is managed via the `CollectionMetadataUpdate` enum, which supports `UpdateMetadata` (set/modify) and `ResetMetadata` operations.

```mermaid
graph TD
    CollectionMetadataUpdate["CollectionMetadataUpdate"]
    CollectionMetadataUpdate --> UpdateMetadata["UpdateMetadata(UpdateMetadata)"]
    CollectionMetadataUpdate --> ResetMetadata["ResetMetadata"]
    
    UpdateMetadata["UpdateMetadata (HashMap<String, UpdateMetadataValue>)"]
    UpdateMetadataValue["UpdateMetadataValue"]
    UpdateMetadataValue --> Str["String"]
    UpdateMetadataValue --> Int["i64"]
    UpdateMetadataValue --> Float["f64"]
    UpdateMetadataValue --> Bool["bool"]
    UpdateMetadataValue --> SparseVector["SparseVector"]
```
Sources: [rust/types/src/api_types.rs:41-44](), [rust/types/src/api_types.rs:50-56]()

### Metadata Storage and Validation

Metadata is validated during batch operations using `validate_metadata_vec` and `validate_update_metadata_vec`. Keys starting with `#` or `$` are reserved and cannot be used for user-defined metadata. Sparse vectors within metadata are also validated.

Sources: [rust/types/src/validators.rs:137-147](), [rust/types/src/validators.rs:150-162](), [rust/types/src/validators.rs:94-103](), [rust/types/src/validators.rs:107-117]()

---

## Collection Versioning and Forking

ChromaDB supports versioning and forking of collections for data lineage and consistency.

### Version Management

Each collection tracks its state through:
- `log_position`: The offset in the WAL (Write Ahead Log) up to which the collection state is consistent.
- `version`: An integer incremented on each significant update.
- `version_file_path`: A pointer to a version manifest in object storage (e.g., S3).

Sources: [rust/types/src/collection.rs:117-126]()

### Forking

Forking creates a new collection lineage derived from a `root_collection_id`. This allows for creating experimental branches of data without affecting the original collection.

```mermaid
graph LR
    Root["Root Collection (ID: A)"]
    Fork1["Fork Collection (ID: B)"]
    Fork2["Fork Collection (ID: C)"]
    
    Fork1 -->|"root_collection_id: A"| Root
    Fork2 -->|"root_collection_id: A"| Root
    
    Root -- "lineage_file_path" --> LineageFile["Lineage File (S3)"]
    Fork1 -- "lineage_file_path" --> LineageFile
```
Sources: [rust/types/src/collection.rs:128-130]()

---

## Implementation Citations

- **Collection Structure:** [rust/types/src/collection.rs:101-139]()
- **HNSW Parameters:** [rust/types/src/hnsw_configuration.rs:100-108]()
- **SPANN Parameters:** [rust/types/src/spann_configuration.rs:100-146]()
- **Schema Constants:** [rust/types/src/collection_schema.rs:137-156]()
- **Schema Field Types:** [rust/types/src/collection_schema.rs:310-347]()
- **VectorIndexConfig:** [rust/types/src/collection_schema.rs:350-357]()
- **SparseVectorIndexConfig:** [rust/types/src/collection_schema.rs:383-386]()
- **EmbeddingFunctionConfiguration:** [rust/types/src/collection_configuration.rs:35-42]()
- **SparseEmbeddingFunctionConfiguration:** [rust/types/src/collection_schema.rs:390-396]()
- **Metadata Update Types:** [rust/types/src/api_types.rs:41-44]()
- **Metadata Validation:** [rust/types/src/validators.rs:137-147]()
- **Collection Versioning:** [rust/types/src/collection.rs:117-126]()
- **Collection Forking:** [rust/types/src/collection.rs:128-130]()
- **Python Schema API:** [chromadb/api/types.py:100-101]()
- **Python Embedding Functions:** [chromadb/utils/embedding_functions/__init__.py:147-185]()

---

# Page: Record and Metadata Types

# Record and Metadata Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/db/impl/grpc/client.py](chromadb/db/impl/grpc/client.py)
- [chromadb/db/impl/grpc/server.py](chromadb/db/impl/grpc/server.py)
- [chromadb/db/mixins/sysdb.py](chromadb/db/mixins/sysdb.py)
- [chromadb/db/system.py](chromadb/db/system.py)
- [chromadb/proto/convert.py](chromadb/proto/convert.py)
- [chromadb/types.py](chromadb/types.py)
- [rust/segment/src/blockfile_metadata.rs](rust/segment/src/blockfile_metadata.rs)
- [rust/segment/src/blockfile_record.rs](rust/segment/src/blockfile_record.rs)
- [rust/segment/src/bloom_filter.rs](rust/segment/src/bloom_filter.rs)
- [rust/segment/src/sqlite_metadata.rs](rust/segment/src/sqlite_metadata.rs)
- [rust/segment/src/test.rs](rust/segment/src/test.rs)
- [rust/segment/src/types.rs](rust/segment/src/types.rs)
- [rust/sqlite/migrations/metadb/00006-metadata-array-support.sqlite.sql](rust/sqlite/migrations/metadb/00006-metadata-array-support.sqlite.sql)
- [rust/sqlite/src/helpers.rs](rust/sqlite/src/helpers.rs)
- [rust/sqlite/src/lib.rs](rust/sqlite/src/lib.rs)
- [rust/sqlite/src/table.rs](rust/sqlite/src/table.rs)
- [rust/types/src/metadata.rs](rust/types/src/metadata.rs)
- [rust/types/src/record.rs](rust/types/src/record.rs)
- [rust/types/src/segment.rs](rust/types/src/segment.rs)
- [rust/types/src/segment_scope.rs](rust/types/src/segment_scope.rs)
- [rust/types/src/strategies.rs](rust/types/src/strategies.rs)
- [rust/worker/src/execution/operators/filter.rs](rust/worker/src/execution/operators/filter.rs)

</details>



## Purpose and Scope

This page documents the type system for records and metadata in ChromaDB. It covers the core data structures used to represent individual records (embeddings, documents, IDs, metadata), validation logic, and serialization formats (JSON and Protobuf). It also details the support for Sparse Vectors and how they are handled across the Python and Rust layers.

For collection-level schema configuration and index types, see [Collection Types and Schema Configuration](#3.1). For query filtering expressions and the `Where` clause system, see [Query Expression System](#3.3).

---

## Overview: Record Components

A record in ChromaDB is a composite entity. While only an `ID` is strictly required for some operations, a full record typically includes an embedding, document text, and metadata.

**Core Record Components Diagram**

```mermaid
graph TB
    Record["Record"]
    
    Record --> ID["ID (string identifier)"]
    Record --> Embedding["Embedding (dense vector)"]
    Record --> Document["Document (text content)"]
    Record --> Metadata["Metadata (key-value pairs)"]
    Record --> URI["URI (data source)"]
    
    Metadata --> StringValue["String"]
    Metadata --> IntValue["Integer / i64"]
    Metadata --> FloatValue["Float / f64"]
    Metadata --> BoolValue["Boolean"]
    Metadata --> SparseVectorValue["SparseVector"]
    Metadata --> ArrayValues["Array Types (IntArray, BoolArray, etc.)"]
    
    SparseVectorValue --> Indices["indices: Vec&lt;u32&gt;"]
    SparseVectorValue --> Values["values: Vec&lt;f32&gt;"]
    SparseVectorValue --> Tokens["tokens: Option&lt;Vec&lt;String&gt;&gt;"]
```

Sources: [rust/types/src/metadata.rs:37-46](), [rust/segment/src/types.rs:2-6](), [chromadb/types.py:70-89]()

---

## Record Identifiers (IDs)

Record IDs are string identifiers that uniquely identify each record within a collection. In the Rust backend, these are often associated with an internal `offset_id` (u32) for indexing efficiency.

| Type | Representation | Description |
|------|----------------|-------------|
| `user_id` | `String` / `str` | The unique identifier provided by the user. |
| `offset_id` | `u32` | Internal monotonic ID used for blockfile lookups and bitmask filtering. |

**Validation Rules:**
- User IDs must be strings.
- User IDs must be unique within a collection.
- In the record segment, the mapping between `user_id` and `offset_id` is maintained in specialized blockfiles: `user_id_to_offset_id` and `offset_id_to_user_id`.

Sources: [rust/types/src/segment.rs:14-15](), [rust/segment/src/blockfile_record.rs:182-196]()

---

## Metadata Type System

Metadata in ChromaDB is a dictionary of key-value pairs. Chroma supports primitive scalars, arrays of scalars, and specialized types like Sparse Vectors.

### Supported Value Types
The Rust implementation uses the `MetadataValue` enum to represent values stored in the metadata segment.

| Rust Enum Variant | Python Equivalent | Storage Note |
|-------------------|-------------------|--------------|
| `String(String)` | `str` | Stored in `string_metadata` blockfile |
| `Int(i64)` | `int` | Stored in `int_metadata` blockfile |
| `Float(f64)` | `float` | Stored in `f32_metadata` blockfile |
| `Bool(bool)` | `bool` | Stored in `bool_metadata` blockfile |
| `IntArray(Vec<i64>)` | `List[int]` | Supported for filtering via `contains` |
| `BoolArray(Vec<bool>)` | `List[bool]` | Supported for filtering via `contains` |
| `SparseVector(SparseVector)` | `Dict` (with `#type`) | Indexed in sparse posting lists |

Sources: [rust/types/src/metadata.rs:228-260](), [rust/segment/src/types.rs:2-6](), [rust/types/src/segment.rs:22-25]()

### Metadata Normalization and Merging
During ingestion, updates are materialized by merging new metadata with existing state.
- **`materialize_update_metadata`**: Converts `UpdateMetadata` (which allows `None` for deletion) into a `Metadata` map and a set of `DeletedMetadata` keys. [rust/segment/src/types.rs:30-52]()
- **`merge_update_metadata`**: Combines base metadata with updates, handling key overwrites and deletions. [rust/segment/src/types.rs:56-103]()

Sources: [rust/segment/src/types.rs:30-103]()

---

## Sparse Vectors

Sparse vectors are a first-class metadata type in Chroma, designed for efficient hybrid search. They represent high-dimensional vectors where most components are zero.

### Data Structure
A `SparseVector` consists of parallel arrays of indices and values, and optionally, the tokens that generated them.

```rust
pub struct SparseVector {
    pub indices: Vec<u32>,
    pub values: Vec<f32>,
    pub tokens: Option<Vec<String>>,
}
```
Sources: [rust/types/src/metadata.rs:37-46]()

### Serialization and Format
Sparse vectors are serialized to JSON using a type-tagging approach to distinguish them from standard dictionaries.
- **Serialization**: Always includes `"#type": "sparse_vector"`. [rust/types/src/metadata.rs:75-88]()
- **Deserialization**: Accepts both the new tagged format and legacy formats for backward compatibility. [rust/types/src/metadata.rs:49-72]()

### Validation
Strict validation is performed before indexing:
1. **Length Match**: `indices`, `values`, and `tokens` (if present) must have identical lengths. [rust/types/src/metadata.rs:188-197]()
2. **Sorted Indices**: Indices must be in strictly ascending order (no duplicates). [rust/types/src/metadata.rs:200-204]()

Sources: [rust/types/src/metadata.rs:186-208]()

---

## Record Storage Segments

Chroma separates record data into specialized segments to optimize different access patterns.

**Data Flow: Log to Segment Materialization**

```mermaid
graph LR
    LogRecord["LogRecord (WAL)"]
    Materializer["materialize_logs()"]
    
    subgraph "Segments (Blockfiles)"
        RecordSeg["Record Segment<br/>(ID Mappings & Data)"]
        MetadataSeg["Metadata Segment<br/>(Scalar & Sparse Indexes)"]
    end
    
    LogRecord --> Materializer
    Materializer --> RecordSeg
    Materializer --> MetadataSeg
```

### 1. Record Segment (`BlockfileRecord`)
Stores the primary mapping between user IDs and internal offset IDs, as well as the raw data records.
- **Key Files**: `USER_ID_TO_OFFSET_ID`, `OFFSET_ID_TO_USER_ID`, `OFFSET_ID_TO_DATA`. [rust/types/src/segment.rs:14-16]()
- **Bloom Filter**: A `USER_ID_BLOOM_FILTER` is maintained for fast existence checks during upserts. [rust/types/src/segment.rs:18]()

### 2. Metadata Segment (`BlockfileMetadata`)
Stores inverted indexes for metadata keys and specialized sparse vector indexes.
- **Scalar Indexes**: Separate blockfiles for `STRING_METADATA`, `BOOL_METADATA`, `F32_METADATA`, and `U32_METADATA`. [rust/types/src/segment.rs:22-25]()
- **Sparse Indexes**: Supports two algorithms:
    - **WAND**: Uses `SPARSE_MAX` and `SPARSE_OFFSET_VALUE` blockfiles. [rust/types/src/segment.rs:27-28]()
    - **MaxScore**: Uses `SPARSE_POSTING` blockfiles. [rust/types/src/segment.rs:29]()
    These sparse index blockfiles can be namespaced per metadata key using `sparse_max_key`, `sparse_offset_value_key`, and `sparse_posting_key` functions. [rust/types/src/segment.rs:50-60]()

Sources: [rust/segment/src/blockfile_record.rs:182-196](), [rust/segment/src/blockfile_metadata.rs:59-82](), [rust/types/src/segment.rs:14-60]()

---

## Internal Record Representations

### `LogRecord`
Represents a record in the write-ahead log (WAL). It contains an `Operation` (Add, Update, Upsert, Delete) and the `OperationRecord` data.
Sources: [chromadb/proto/convert.py:143-157]()

### `MaterializedLogRecord`
Used during compaction. It resolves several log entries for the same ID into a single final operation (e.g., if a log has `[Insert, Update, Delete]`, the final operation is `Delete`).
Sources: [rust/segment/src/types.rs:143-165]()

### `DataRecord`
The final storage format for a record, containing the `user_id`, `embedding`, `metadata`, and `document`.
Sources: [rust/worker/src/execution/operators/filter.rs:25-29]()

---

## Serialization and Transport

### Protobuf Conversion
Chroma uses Protobuf for communication between the Python client and the Rust backend. The `chromadb/proto/convert.py` file handles these mappings:
- **`to_proto_vector`**: Converts NumPy arrays to `chroma_pb.Vector` with specified `ScalarEncoding` (FLOAT32 or INT32). [chromadb/proto/convert.py:53-68]()
- **`from_proto_metadata`**: Converts Protobuf metadata maps back to Python dictionaries, handling different value types (bool, string, int, float). [chromadb/proto/convert.py:103-134]()

### gRPC SysDB
The `GrpcSysDB` client in Python interacts with the Coordinator to manage collection and segment metadata.
Sources: [chromadb/db/impl/grpc/client.py:68-86]()

---

## Summary of Metadata Blockfile Keys

| Key | Segment Type | Purpose |
|-----|--------------|---------|
| `USER_ID_TO_OFFSET_ID` | Record | Lookup internal ID by User ID |
| `OFFSET_ID_TO_DATA` | Record | Retrieve full record by internal ID |
| `STRING_METADATA` | Metadata | Inverted index for string values |
| `BOOL_METADATA` | Metadata | Inverted index for boolean values |
| `F32_METADATA` | Metadata | Inverted index for float values |
| `U32_METADATA` | Metadata | Inverted index for unsigned 32-bit integer values |
| `SPARSE_POSTING` | Metadata | MaxScore posting list for legacy anonymous sparse index |
| `SPARSE_POSTING::[key]` | Metadata | MaxScore posting list for a specific sparse metadata field |
| `SPARSE_MAX` | Metadata | WAND block-max for legacy anonymous sparse index |
| `SPARSE_MAX::[key]` | Metadata | WAND block-max for a specific sparse metadata field |
| `SPARSE_OFFSET_VALUE` | Metadata | WAND offset-value for legacy anonymous sparse index |
| `SPARSE_OFFSET_VALUE::[key]` | Metadata | WAND offset-value for a specific sparse metadata field |
| `FULL_TEXT_PLS` | Metadata | Posting lists for full-text search index |
| `FULL_TEXT_TOKEN` | Metadata | Token information for full-text search index |

Sources: [rust/types/src/segment.rs:14-36](), [rust/segment/src/blockfile_metadata.rs:122-133]()

---

# Page: Query Expression System

# Query Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/execution/expression/__init__.py](chromadb/execution/expression/__init__.py)
- [chromadb/execution/expression/operator.py](chromadb/execution/expression/operator.py)
- [chromadb/execution/expression/plan.py](chromadb/execution/expression/plan.py)
- [clients/new-js/packages/chromadb/test/search.expression.test.ts](clients/new-js/packages/chromadb/test/search.expression.test.ts)
- [docs/mintlify/cloud/search-api/filtering.mdx](docs/mintlify/cloud/search-api/filtering.mdx)
- [docs/mintlify/cloud/search-api/group-by.mdx](docs/mintlify/cloud/search-api/group-by.mdx)
- [docs/mintlify/cloud/search-api/ranking.mdx](docs/mintlify/cloud/search-api/ranking.mdx)
- [docs/mintlify/cloud/search-api/search-basics.mdx](docs/mintlify/cloud/search-api/search-basics.mdx)
- [docs/mintlify/reference/search.mdx](docs/mintlify/reference/search.mdx)
- [idl/chromadb/proto/query_executor.proto](idl/chromadb/proto/query_executor.proto)
- [rust/log/src/test.rs](rust/log/src/test.rs)
- [rust/types/src/execution/operator.rs](rust/types/src/execution/operator.rs)
- [rust/types/src/execution/plan.rs](rust/types/src/execution/plan.rs)
- [rust/worker/src/execution/operators/idf.rs](rust/worker/src/execution/operators/idf.rs)
- [rust/worker/src/execution/operators/rank.rs](rust/worker/src/execution/operators/rank.rs)
- [rust/worker/src/execution/operators/ranked_group_by.rs](rust/worker/src/execution/operators/ranked_group_by.rs)
- [rust/worker/src/execution/operators/select.rs](rust/worker/src/execution/operators/select.rs)
- [rust/worker/src/execution/operators/sparse_index_knn.rs](rust/worker/src/execution/operators/sparse_index_knn.rs)
- [rust/worker/src/execution/operators/sparse_log_knn.rs](rust/worker/src/execution/operators/sparse_log_knn.rs)
- [rust/worker/src/execution/orchestration/rank.rs](rust/worker/src/execution/orchestration/rank.rs)
- [rust/worker/src/execution/orchestration/sparse_knn.rs](rust/worker/src/execution/orchestration/sparse_knn.rs)

</details>



## Purpose and Scope

The Query Expression System in ChromaDB serves as a foundational layer for building complex search queries by combining vector similarity search, sparse vector search, metadata filtering, field projection, and aggregation/grouping. It abstracts query semantics into composable, type-safe expressions that represent filters, ranking mechanisms, keys, and grouping, bridging user-level query construction and backend execution plans.

This system is implemented across multiple layers: Python/JS client libraries expose high-level interfaces to build expressions; these are serialized, validated, and converted into Rust-native types such as `SearchPayload`, `RankExpr`, `Filter`, and `GroupBy` for efficient execution by the query engine.

**Sources:**  
[rust/types/src/execution/operator.rs:182-185](),  
[rust/types/src/execution/plan.rs:159-233](),  
[chromadb/execution/expression/plan.py:39-204](),  
[chomadb/execution/expression/operator.py:43-181](),  
[clients/new-js/packages/chromadb/test/search.expression.test.ts:43-187]()

---

## Overview

The query expression system decomposes queries into several components:

- **SearchPayload:** The unified structure encapsulating the entire search query combining filtering, ranking, pagination, field selection, and grouping.
- **RankExpr:** Expressions defining ranking semantics, such as k-NN (nearest neighbors) search, linear/composite score combinations, and Reciprocal Rank Fusion (RRF).
- **QueryVector:** A unified abstraction for dense or sparse query vectors.
- **Key:** A typed identifier representing document IDs, fields (metadata), embedding vectors, or document content.
- **Filter:** Expressions and predicates over metadata and document content used to prune results.
- **GroupBy:** Configuration expressing aggregation operations on grouped results.

### Query Expression Concept to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Concept"
        SearchQuery["Search Query"]
        FilterCriteria["Filtering (where, where_document)"]
        RankingLogic["Ranking Expressions (RankExpr)"]
        FieldSelection["Field Projection (select)"]
        Aggregation["Grouping & Aggregation (GroupBy)"]
        VectorQuery["Input vector (dense/sparse)"]
        KeyAbstraction["Key identifiers"]
    end
    
    subgraph "Code Entity Space"
        SearchPayload["SearchPayload (rust/types/src/execution/plan.rs)"]
        RankExpr["RankExpr (rust/types/src/execution/operator.rs)"]
        QueryVector["QueryVector (idl/chromadb/proto/query_executor.proto)"]
        Filter["Filter (rust/types/src/execution/operator.rs)"]
        Where["Where (chromadb/execution/expression/operator.py)"]
        GroupBy["GroupBy (rust/types/src/execution/operator.rs)"]
        Key["Key / K (chromadb/execution/expression/operator.py)"]
    end
    
    SearchQuery --> SearchPayload
    FilterCriteria --> Filter
    Filter --> Where
    RankingLogic --> RankExpr
    VectorQuery --> QueryVector
    FieldSelection --> Select["Select (rust/types/src/execution/operator.rs)"]
    Aggregation --> GroupBy
    KeyAbstraction --> Key
    KeyAbstraction --> Filter
    KeyAbstraction --> Select
```

**Sources:**  
[rust/types/src/execution/plan.rs:159-233](),  
[rust/types/src/execution/operator.rs:180-185, 182-185](),  
[chromadb/execution/expression/operator.py:43-181](),  
[clients/new-js/packages/chromadb/test/search.expression.test.ts:43-150]()

---

## SearchPayload

`SearchPayload` is the primary object representing a search request consisting of:

| Field       | Type          | Description                                                                                          |
|-------------|---------------|--------------------------------------------------------------------------------------------------|
| `filter`    | `Filter`      | Predicates over metadata and document fields to restrict candidate results.                        |
| `rank`      | `RankExpr`    | Ranking expression defining how results are scored and ranked, commonly KNN or hybrids.           |
| `group_by`  | `GroupBy`     | Aggregation/grouping instructions applied post-ranking.                                           |
| `limit`     | `Limit`       | Pagination controls defining offset and maximum number of results.                                |
| `select`    | `Select`      | Specifies which fields (document, embedding, metadata, score) are returned in the results.        |

`SearchPayload` supports a fluent builder pattern in Python/JS and structs in Rust, enabling gradual composition of complex queries with filtering, ranking, grouping, slicing, and selection.

Example snippet constructing a search in Rust:

```rust
let search = SearchPayload::default()
    .rank(RankExpr::Knn {
        query: QueryVector::Dense(vec![0.1, 0.2, 0.3]),
        key: Key::Embedding,
        limit: 100,
        default: None,
        return_rank: false,
    })
    .limit(Some(10), 0)
    .select(vec![Key::Document, Key::Score]);
```

**Sources:**  
[rust/types/src/execution/plan.rs:159-233](),  
[chromadb/execution/expression/plan.py:38-129](),  
[clients/new-js/packages/chromadb/test/search.expression.test.ts:43-70]()

---

## RankExpr — Ranking Expressions

`RankExpr` models ranking expressions which compute scores for result records. It supports:

- **KNN**: Standard vector nearest neighbor search on dense or sparse vectors through `RankExpr::Knn`.
- **Linear Combinations**: Operators `Add`, `Sub`, `Mul`, `Div` allow combining multiple rankings into hybrids.
- **RRF (Reciprocal Rank Fusion)**: Combines orderings from several ranking expressions improving recall and ranking robustness.
- **Other math operators**: Absolute value, logarithm, exponentiation, min, max, summation are supported for flexible score transformations.

Each KNN expression specifies:

| Field       | Description                                                   |
|-------------|---------------------------------------------------------------|
| `query`     | The `QueryVector` containing dense or sparse embedding query  |
| `key`       | Field key representing the indexed embedding to search       |
| `limit`     | Number of nearest neighbors to return                         |
| `default`   | Optional default score for records missing in KNN result     |
| `return_rank`| Whether to rank by position instead of similarity score      |

Internally, `RankExpr` is evaluated into a `RankDomain` which represents scores per record and optional default scores.

```mermaid
graph TD
    RankExpr -- "evaluated by" --> RankProvider
    RankProvider -- "produces" --> RankDomain
    RankDomain -- "maps records to scores" --> RecordScores["Record Measures"]
    RankExpr -.-> LinearCombination["Add / Mul / Sub / Div"]
    RankExpr -.-> KNN["Knn(rank)"]
    RankExpr -.-> RRF["Reciprocal Rank Fusion (RRF)"]
```

**Sources:**  
[rust/worker/src/execution/operators/rank.rs:1-165](),  
[chomadb/execution/expression/plan.py:40-100](),  
[clients/new-js/packages/chromadb/test/search.expression.test.ts:43-70]()

---

## QueryVector: Dense and Sparse Representation

`QueryVector` supports two distinct forms:

- **Dense Vectors:** Standard fixed-length floating-point vectors represented as `Vec<f32>` or numpy arrays.
- **Sparse Vectors:** Contains `indices` and `values` arrays to represent sparse embeddings, enabling keyword or token-based matching.

Representation in the proto file:

```protobuf
message QueryVector {
    oneof vector {
        Vector dense = 1;
        SparseVector sparse = 2;
    }
}
```

Use of `QueryVector` in defining KNN queries ensures support for hybrid dense-sparse ranking systems.

**Sources:**  
[idl/chromadb/proto/query_executor.proto:100-105](),  
[chromadb/api/types.py:160-180]()

---

## Key Abstraction

The `Key` type (also called `K` in Python/JS) is a polymorphic identifier used in expressions referencing data fields:

- Special keys: `K.ID` for document IDs, `K.DOCUMENT` for document text, `K.EMBEDDING` for vector embeddings, `K.SCORE` for search scores.
- Metadata keys are expressed as `Key::MetadataField(String)` or by dereferencing with indexing (`K["field_name"]`).

This abstraction allows filters and selections to uniformly reference data fields regardless of type.

Example usages:

```python
K.ID.is_in(["id1", "id2"])
K.field("status").eq("active")
K.DOCUMENT.contains("machine learning")
```

**Sources:**  
[chromadb/execution/expression/operator.py:10-75](),  
[clients/new-js/packages/chromadb/test/search.expression.test.ts:135-157]()

---

## Filtering: `where` and `where_document`

Filtering expressions prune the candidate matches based on metadata (`where`) or document content (`where_document`).

- **`where` filtering:** Uses `Where` expressions supporting comparison operators (`$eq`, `$ne`, `$gt`, `$lt`, `$in`, etc.), logical operators (`$and`, `$or`), and set membership. These expressions are parsed from dicts into expression trees.

- **`where_document` filtering:** Applied specifically on document textual content, typically for substring or regex matching (`$contains`, `$not_contains`). Implemented as a separate `WhereDocument` expression due to behavioral differences.

Serialization and validation in client libraries convert user-supplied dicts into these typed filters, which are then embedded into `Filter` structs sent to the query engine.

**Diagram: Filter Expression Serialization**

```mermaid
graph LR
    ClientInput["Client: where dict / where_document dict"]
    Validation["Validation: parse and validate expressions"]
    FilterExpr["Filter (rust/types/src/execution/operator.rs)"]
    WhereExpr["Where (chromadb/execution/expression/operator.py)"]
    WhereDocumentExpr["WhereDocument (not shown, separate)"]

    ClientInput --> Validation
    Validation --> FilterExpr
    FilterExpr --> WhereExpr
    FilterExpr --> WhereDocumentExpr
```

**Sources:**  
[rust/types/src/execution/operator.rs:182-185](),  
[chromadb/execution/expression/operator.py:43-181](),  
[clients/new-js/packages/chromadb/test/search.expression.test.ts:135-157]()

---

## GroupBy Aggregation

`GroupBy` groups search results by specified metadata keys and applies aggregation functions within each group.

- Supports aggregate functions such as:
  - `MinK`: Keep top-k smallest values per group.
  - `MaxK`: Keep top-k largest values per group.
  - Other aggregates may also be supported.

- The Rust operator `RankedGroupBy` implements grouping logic, maintaining min-heaps or max-heaps for each group to efficiently aggregate results before final limiting and selection.

- Typical use is to group search hits by a common key (e.g., document ID or category) and aggregate scores or properties.

Example configuration:

```rust
let groupby = GroupBy {
    keys: vec!["document_id".to_string()],
    aggregate: Aggregate::MinK {
        keys: vec!["score".to_string()],
        k: 5,
    },
};
```

**Sources:**  
[rust/types/src/execution/operator.rs:340-380](),  
[chromadb/execution/expression/__init__.py:23-40](),  
[rust/worker/src/execution/operators/ranked_group_by.rs:1-40]()

---

## Data Flow and Serialization

The Query Expression System undergoes multiple transformations from client code to backend worker execution:

1. **Client Layer:**  
   Python/JS clients construct `Search` or `SearchPayload` objects by combining `where` filters, `rank` expressions, select keys, and group aggregation.

2. **Validation and Conversion:**  
   Validation functions ensure filters and ranks are semantically correct; dictionaries are parsed into expression classes like `Where` and `RankExpr`.

3. **Serialization:**  
   Expressions are serialized either as JSON (API payloads) or Protocol Buffers for backend services. Sparse vectors are encoded carefully to preserve index-value pairs.

4. **Rust Backend:**  
   The Proto messages convert into Rust-native structs (`Scan`, `Filter`, `RankExpr`, `SearchPayload`), which serve as the input to execution operators and orchestrators.

5. **Execution:**  
   Operators for filtering, KNN ranking, grouping, limit slicing, and field projection run on worker shards and merge results to produce final search results.

**Mermaid Diagram: End-to-End Query Expression Pipeline**

```mermaid
graph LR
    subgraph Client Layer
        UserInput["User Search API"]
        Builder["Search / SearchPayload Builder"]
    end

    subgraph Validation Layer
        Validate["validate_where() & validate_rank()"]
    end

    subgraph Serialization Layer
        JSONorProto["Serialize to JSON / Protobuf"]
    end

    subgraph Backend Rust Layer
        ProtoConversion["Proto -> Rust structs"]
        Operators["Operators: Filter, Knn, Rank, GroupBy, Select"]
        Orchestrators["Orchestrators: SparseKnn, RankOrchestrator"]
    end

    UserInput --> Builder --> Validate --> JSONorProto --> ProtoConversion --> Operators --> Orchestrators
```

**Sources:**  
[rust/types/src/execution/operator.rs:1-100,182-185](),  
[chromadb/execution/expression/plan.py:150-190](),  
[rust/worker/src/execution/orchestration/rank.rs:80-210](),  
[chromadb/api/segment.py:50-70]() (conceptual)

---

# Summary Table: Key Query Expression Types and Roles

| Expression Type  | Language Layer               | Key Files / Modules                                     | Description                                       |
|------------------|-----------------------------|--------------------------------------------------------|-------------------------------------------------|
| `SearchPayload`  | Rust                        | `rust/types/src/execution/plan.rs`                      | Encapsulates full hybrid search request          |
| `RankExpr`       | Rust                        | `rust/worker/src/execution/operators/rank.rs`           | Ranking expressions supporting KNN, RRF, math ops|
| `QueryVector`    | Proto / Rust                | `idl/chromadb/proto/query_executor.proto`               | Dense or sparse query vector representation      |
| `Filter`         | Rust                        | `rust/types/src/execution/operator.rs`                   | Filter combining metadata and document filters   |
| `Where`          | Python / Rust               | `chromadb/execution/expression/operator.py`              | Filter expression AST for metadata predicates    |
| `Key` / `K`      | Python / Rust               | `chromadb/execution/expression/operator.py`              | Typed field/key identifiers for expressions       |
| `GroupBy`        | Rust                        | `rust/types/src/execution/operator.rs`                   | Expression for grouping and aggregation          |
| `Select`         | Rust                        | `rust/worker/src/execution/operators/select.rs`           | Field projection for search result documents     |

---

# Conclusion

ChromaDB’s Query Expression System combines flexible filtering, robust ranking expressions over dense and sparse vectors, and advanced grouping capabilities to enable powerful hybrid search queries. Its multi-language implementation spans user-facing Python/JS libraries through to low-level Rust query execution, connected by strong typing, serialization, and validation layers.

This architecture makes ChromaDB capable of complex, scalable vector search with rich metadata and textual filtering along with user-defined aggregation.

---

**Sources:**  
- [rust/types/src/execution/operator.rs:180-185,182-185,133-188,340-390]()  
- [rust/types/src/execution/plan.rs:159-233]()  
- [rust/worker/src/execution/operators/rank.rs:1-165]()  
- [idl/chromadb/proto/query_executor.proto:100-140]()  
- [chromadb/execution/expression/operator.py:43-181]()  
- [chromadb/execution/expression/plan.py:39-129]()  
- [rust/worker/src/execution/orchestration/rank.rs:80-210]()  
- [clients/new-js/packages/chromadb/test/search.expression.test.ts:43-187]()

---

# Page: API Layer

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/api/__init__.py](chromadb/api/__init__.py)
- [chromadb/api/async_api.py](chromadb/api/async_api.py)
- [chromadb/api/async_client.py](chromadb/api/async_client.py)
- [chromadb/api/async_fastapi.py](chromadb/api/async_fastapi.py)
- [chromadb/api/client.py](chromadb/api/client.py)
- [chromadb/api/fastapi.py](chromadb/api/fastapi.py)
- [chromadb/api/models/AsyncCollection.py](chromadb/api/models/AsyncCollection.py)
- [chromadb/api/models/Collection.py](chromadb/api/models/Collection.py)
- [chromadb/api/rust.py](chromadb/api/rust.py)
- [chromadb/api/segment.py](chromadb/api/segment.py)
- [chromadb/api/types.py](chromadb/api/types.py)
- [chromadb/db/__init__.py](chromadb/db/__init__.py)
- [chromadb/server/fastapi/__init__.py](chromadb/server/fastapi/__init__.py)
- [chromadb/server/fastapi/types.py](chromadb/server/fastapi/types.py)
- [chromadb/test/test_api.py](chromadb/test/test_api.py)
- [go/pkg/sysdb/grpc/proto_model_convert.go](go/pkg/sysdb/grpc/proto_model_convert.go)
- [idl/chromadb/proto/chroma.proto](idl/chromadb/proto/chroma.proto)
- [rust/frontend/src/executor/local.rs](rust/frontend/src/executor/local.rs)
- [rust/frontend/src/impls/in_memory_frontend.rs](rust/frontend/src/impls/in_memory_frontend.rs)
- [rust/frontend/src/impls/service_based_frontend.rs](rust/frontend/src/impls/service_based_frontend.rs)
- [rust/frontend/src/server.rs](rust/frontend/src/server.rs)
- [rust/frontend/tests/proptest_helpers/arbitrary.rs](rust/frontend/tests/proptest_helpers/arbitrary.rs)
- [rust/python_bindings/src/bindings.rs](rust/python_bindings/src/bindings.rs)
- [rust/sysdb/src/sqlite.rs](rust/sysdb/src/sqlite.rs)
- [rust/types/src/api_types.rs](rust/types/src/api_types.rs)
- [rust/types/src/collection.rs](rust/types/src/collection.rs)

</details>



The API Layer provides HTTP and gRPC endpoints that expose ChromaDB's functionality to client applications. This layer acts as the primary entry point for all client requests, handling authentication, validation, request routing, and coordination with backend services like SysDB, Log Service, Query Service, and Compaction Service.

For information about client libraries that consume these APIs, see [Client Libraries](#2). For backend service implementations, see [Core Services](#5).

---

## API Architecture Overview

ChromaDB provides two primary API server implementations that expose different deployment modes while maintaining API compatibility:

```mermaid
graph TB
    subgraph "Client Libraries"
        PyClient["Python Client"]
        RustClient["Rust ChromaHttpClient"]
        JSClient["JavaScript Client"]
    end
    
    subgraph "API Layer - Rust Frontend"
        RustServer["FrontendServer<br/>(Axum/Tower)<br/>rust/frontend/src/server.rs"]
        RustFrontend["ServiceBasedFrontend<br/>rust/frontend/src/impls/<br/>service_based_frontend.rs"]
        RustExecutor["Executor"]
    end
    
    subgraph "API Layer - Python FastAPI"
        PyServer["FastAPI Server<br/>chromadb/server/fastapi/__init__.py"]
        SegmentAPI["SegmentAPI<br/>chromadb/api/segment.py"]
        LocalSegmentMgr["LocalSegmentManager"]
    end
    
    subgraph "Backend Services"
        SysDB["SysDB Service"]
        LogService["Log Service"]
        QueryService["Query Service"]
        CompactionService["Compaction Service"]
    end
    
    PyClient -->|HTTP| RustServer
    PyClient -->|HTTP| PyServer
    RustClient -->|HTTP| RustServer
    JSClient -->|HTTP| RustServer
    
    RustServer --> RustFrontend
    PyServer --> SegmentAPI
    
    RustFrontend -->|gRPC| SysDB
    RustFrontend -->|gRPC| LogService
    RustFrontend -->|gRPC| QueryService
    RustFrontend -->|gRPC| CompactionService
    RustFrontend --> RustExecutor
    
    SegmentAPI --> LocalSegmentMgr
    SegmentAPI -->|Direct| SysDB
    SegmentAPI -->|Direct| LogService
```

**Rust Frontend (Distributed/Production)**: The `FrontendServer` uses Axum and Tower middleware for HTTP serving [rust/frontend/src/server.rs:2-8](), coordinating requests across distributed backend services via gRPC. This is the primary production deployment model.

**Python FastAPI (Local/Single-Node)**: The `FastAPI` server provides a Python-based HTTP interface [chromadb/server/fastapi/__init__.py:192-209]() that uses `SegmentAPI` for direct, in-process access to storage components [chromadb/api/segment.py:127-151](). This supports embedded and single-node deployments.

**Sources**: [rust/frontend/src/server.rs:1-136](), [chromadb/server/fastapi/__init__.py:1-213](), [rust/frontend/src/impls/service_based_frontend.rs:132-157](), [chromadb/api/segment.py:127-151]()

---

## API Interfaces and Contracts

ChromaDB defines abstract API interfaces that all implementations must satisfy:

```mermaid
classDiagram
    class BaseAPI {
        <<abstract>>
        +heartbeat() int
        +count_collections() int
        +delete_collection(name)
        +_add(ids, collection_id, embeddings, ...)
        +_update(collection_id, ids, ...)
        +_upsert(collection_id, ids, ...)
        +_get(collection_id, ids, where, ...)
        +_delete(collection_id, ids, where, ...)
        +_count(collection_id)
        +_query(collection_id, query_embeddings, ...)
        +_peek(collection_id, limit)
    }
    
    class ClientAPI {
        <<abstract>>
        +list_collections()
        +get_collection(name)
        +get_or_create_collection(name)
        +create_collection(name, ...)
    }
    
    class AdminAPI {
        <<abstract>>
        +create_database(name, tenant)
        +get_database(name, tenant)
        +delete_database(name, tenant)
        +list_databases(tenant)
        +create_tenant(name)
        +get_tenant(name)
    }
    
    class ServerAPI {
        <<abstract>>
    }
    
    BaseAPI <|-- ClientAPI
    BaseAPI <|-- AdminAPI
    ClientAPI <|-- ServerAPI
    AdminAPI <|-- ServerAPI
    
    ServerAPI <|.. SegmentAPI : implements
    ServerAPI <|.. FastAPI : implements
    ServerAPI <|.. Bindings : implements
```

The hierarchy provides core collection operations via `BaseAPI` [chromadb/api/__init__.py:93-103](), management operations via `ClientAPI` and `AdminAPI` [chromadb/api/__init__.py:87-90](), and a unified `ServerAPI` [chromadb/api/segment.py:127]().

Concrete implementations include:
- **SegmentAPI**: Local Python implementation with direct segment access [chromadb/api/segment.py:127-151]().
- **FastAPI**: HTTP client making REST calls [chromadb/api/fastapi.py:73-89]().
- **Bindings**: Python bindings to Rust implementation via FFI [rust/python_bindings/src/bindings.rs:44-51]().

**Sources**: [chromadb/api/__init__.py:85-242](), [chromadb/api/segment.py:127-151](), [chromadb/api/fastapi.py:73-89](), [rust/python_bindings/src/bindings.rs:44-51]()

---

## REST API Endpoints

The API layer exposes endpoints following a hierarchical tenant/database/collection structure. The Rust `FrontendServer` defines these routes using Axum's router [rust/frontend/src/server.rs:2-8]().

```mermaid
graph LR
    Router["Axum Router (rust/frontend/src/server.rs)"]
    
    Router --> Heartbeat["GET /api/v2/heartbeat"]
    Router --> Tenants["POST /api/v2/tenants"]
    Router --> Databases["GET /tenants/{t}/databases"]
    Router --> Collections["POST /tenants/{t}/databases/{db}/collections"]
    Router --> Add["POST .../collections/{id}/add"]
    Router --> Query["POST .../collections/{id}/query"]
    Router --> Get["POST .../collections/{id}/get"]
```

The Python FastAPI implementation mirrors these routes [chromadb/server/fastapi/__init__.py:192-213](), exposing them via a `ChromaAPIRouter` [chromadb/server/fastapi/__init__.py:164-190]().

**Sources**: [rust/frontend/src/server.rs:2-8](), [chromadb/server/fastapi/__init__.py:164-190]()

---

## Request/Response Type System

The API layer uses strongly-typed request and response structures defined in `rust/types/src/api_types.rs` and Python equivalents in `chromadb/api/types.py`.

```mermaid
classDiagram
    class CreateCollectionRequest {
        +tenant_id: String
        +database_name: DatabaseName
        +name: String
        +metadata: Option~Metadata~
        +configuration: Option~InternalCollectionConfiguration~
        +schema: Option~Schema~
    }
    
    class AddCollectionRecordsRequest {
        +ids: Vec~String~
        +embeddings: Option~Embeddings~
        +documents: Option~Vec~String~~
        +metadatas: Option~Vec~Metadata~~
    }
    
    class QueryResponse {
        +ids: Vec~Vec~String~~
        +embeddings: Option~Vec~Vec~f32~~~
        +documents: Option~Vec~Vec~String~~~
        +distances: Option~Vec~Vec~f32~~~
    }
```

**Embeddings Encoding**: Dense embeddings are often base64-encoded for transmission [chromadb/api/types.py:181-190](). Rust decodes these into `f32` vectors for internal processing [rust/types/src/api_types.rs:32]().

**Metadata Handling**: The system handles complex metadata serialization between JSON and gRPC/Protobuf formats [rust/types/src/api_types.rs:34]().

**Sources**: [rust/types/src/api_types.rs:1-40](), [chromadb/api/types.py:135-220]()

---

## Frontend Implementations

### ServiceBasedFrontend (Rust)
The `ServiceBasedFrontend` coordinates distributed backend services [rust/frontend/src/impls/service_based_frontend.rs:133-148](). It uses a `CollectionsWithSegmentsProvider` to resolve metadata and routing for requests [rust/frontend/src/impls/service_based_frontend.rs:138](). This frontend also handles metering events for reads, writes, and forks, and implements retry logic for certain operations [rust/frontend/src/impls/service_based_frontend.rs:64-75]().

### SegmentAPI (Python)
The `SegmentAPI` provides local execution for embedded deployments. It manages segments via a `SegmentManager` [chromadb/api/segment.py:145]() and executes queries using an internal `Executor` [chromadb/api/segment.py:146](). This API also includes rate limiting functionality [chromadb/api/segment.py:118-124]() and enforces quotas for operations like database creation [chromadb/api/segment.py:163-167]().

**Sources**: [rust/frontend/src/impls/service_based_frontend.rs:64-75](), [rust/frontend/src/impls/service_based_frontend.rs:133-148](), [chromadb/api/segment.py:118-124](), [chromadb/api/segment.py:145-146](), [chromadb/api/segment.py:163-167]()

---

## Child Pages

- [Rust Frontend Service](#4.1) — Detailed implementation of `FrontendServer` and Axum routing.
- [Python FastAPI Server](#4.2) — FastAPI route definitions and Python-specific middleware.
- [Authentication and Authorization](#4.3) — Pluggable providers like `ServerAuthenticationProvider` [chromadb/server/fastapi/__init__.py:46-48]().
- [Rate Limiting and Quota Enforcement](#4.4) — Mechanisms like `QuotaEnforcer` [chromadb/server/fastapi/__init__.py:58]() and `AsyncRateLimitEnforcer` [chromadb/server/fastapi/__init__.py:59]().
- [Foundation API Service](#4.5) — High-level routes and agent integration.
- [Agent System and MCP Server](#4.6) — Agent loop and trajectory recording.

**Sources**: [rust/frontend/src/server.rs:65-74](), [chromadb/server/fastapi/__init__.py:42-60](), [chromadb/api/segment.py:141-152]()

---

# Page: Rust Frontend Service

# Rust Frontend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [chromadb/api/rust.py](chromadb/api/rust.py)
- [go/pkg/sysdb/grpc/proto_model_convert.go](go/pkg/sysdb/grpc/proto_model_convert.go)
- [go/pkg/sysdb/metastore/db/migrations/20260604123000.sql](go/pkg/sysdb/metastore/db/migrations/20260604123000.sql)
- [idl/chromadb/proto/chroma.proto](idl/chromadb/proto/chroma.proto)
- [rust/api-types/Cargo.toml](rust/api-types/Cargo.toml)
- [rust/api-types/src/get.rs](rust/api-types/src/get.rs)
- [rust/api-types/src/lib.rs](rust/api-types/src/lib.rs)
- [rust/chroma/Cargo.toml](rust/chroma/Cargo.toml)
- [rust/error/Cargo.toml](rust/error/Cargo.toml)
- [rust/frontend-core/Cargo.toml](rust/frontend-core/Cargo.toml)
- [rust/frontend-core/src/attached_function.rs](rust/frontend-core/src/attached_function.rs)
- [rust/frontend-core/src/attached_function_ops.rs](rust/frontend-core/src/attached_function_ops.rs)
- [rust/frontend-core/src/lib.rs](rust/frontend-core/src/lib.rs)
- [rust/frontend-core/src/retry.rs](rust/frontend-core/src/retry.rs)
- [rust/frontend-core/src/routes.rs](rust/frontend-core/src/routes.rs)
- [rust/frontend/Cargo.toml](rust/frontend/Cargo.toml)
- [rust/frontend/sample_configs/distributed.yaml](rust/frontend/sample_configs/distributed.yaml)
- [rust/frontend/sample_configs/distributed2.yaml](rust/frontend/sample_configs/distributed2.yaml)
- [rust/frontend/sample_configs/distributed_mcmr.yaml](rust/frontend/sample_configs/distributed_mcmr.yaml)
- [rust/frontend/src/config.rs](rust/frontend/src/config.rs)
- [rust/frontend/src/executor/local.rs](rust/frontend/src/executor/local.rs)
- [rust/frontend/src/impls/in_memory_frontend.rs](rust/frontend/src/impls/in_memory_frontend.rs)
- [rust/frontend/src/impls/service_based_frontend.rs](rust/frontend/src/impls/service_based_frontend.rs)
- [rust/frontend/src/lib.rs](rust/frontend/src/lib.rs)
- [rust/frontend/src/server.rs](rust/frontend/src/server.rs)
- [rust/frontend/src/types/errors.rs](rust/frontend/src/types/errors.rs)
- [rust/frontend/tests/proptest_helpers/arbitrary.rs](rust/frontend/tests/proptest_helpers/arbitrary.rs)
- [rust/python_bindings/src/bindings.rs](rust/python_bindings/src/bindings.rs)
- [rust/sysdb/src/sqlite.rs](rust/sysdb/src/sqlite.rs)
- [rust/types/Cargo.toml](rust/types/Cargo.toml)
- [rust/types/src/api_types.rs](rust/types/src/api_types.rs)
- [rust/types/src/collection.rs](rust/types/src/collection.rs)
- [rust/types/src/lib.rs](rust/types/src/lib.rs)
- [rust/worker/Cargo.toml](rust/worker/Cargo.toml)

</details>



The Rust Frontend Service is a high-performance HTTP API server that provides the primary client-facing interface for ChromaDB operations. It handles collection management, data operations (add, update, query, search), tenant/database administration, and coordinates requests across backend services (SysDB, Log Service, Query Service).

For information about the Python FastAPI server implementation, see [Python FastAPI Server](#4.2). For details on authentication mechanisms, see [Authentication and Authorization](#4.3). For rate limiting specifics, see [Rate Limiting and Quota Enforcement](#4.4).

---

## Architecture Overview

The Rust Frontend Service follows a layered architecture where the HTTP server delegates to a service layer that orchestrates backend operations.

**Component Architecture**

```mermaid
graph TB
    Client["HTTP Client"]
    
    subgraph "FrontendServer (rust/frontend/src/server.rs)"
        AxumRouter["Axum Router<br/>Route Handlers"]
        Middleware["Middleware Stack<br/>- Tracing<br/>- CORS<br/>- Error Handling<br/>- Content Type"]
        Auth["AuthenticateAndAuthorize"]
        Quota["QuotaEnforcer"]
        Scorecard["Scorecard<br/>Rate Limiter"]
        Metrics["Metrics<br/>OpenTelemetry Counters"]
    end
    
    subgraph "ServiceBasedFrontend (rust/frontend/src/impls/service_based_frontend.rs)"
        Frontend["Frontend Logic<br/>Validation & Orchestration"]
        Executor["Executor<br/>Query/Search Execution"]
        CollProvider["CollectionsWithSegmentsProvider<br/>Metadata Cache"]
    end
    
    subgraph "Backend Services"
        SysDb["SysDb<br/>Collection/Database Metadata"]
        Log["Log<br/>Write-Ahead Log"]
        QuerySvc["Query Service<br/>KNN/Search via gRPC"]
        LocalSegman["LocalSegmentManager<br/>HNSW Index Access"]
    end
    
    Client -->|"HTTP/JSON"| AxumRouter
    AxumRouter --> Middleware
    Middleware --> Auth
    Auth --> Quota
    Quota --> Scorecard
    Scorecard --> AxumRouter
    AxumRouter --> Frontend
    
    Frontend --> Executor
    Frontend --> CollProvider
    Frontend --> SysDb
    Frontend --> Log
    
    Executor --> QuerySvc
    Executor --> LocalSegman
    CollProvider --> SysDb
```

Sources: [rust/frontend/src/server.rs:185-222](), [rust/frontend/src/impls/service_based_frontend.rs:133-155](), [rust/frontend/src/lib.rs:1-146]()

---

## Server Components

### FrontendServer

The `FrontendServer` struct manages the HTTP server lifecycle, routes, and request handling infrastructure.

| Field | Type | Purpose |
|-------|------|---------|
| `config` | `FrontendServerConfig` | Server configuration (port, limits, CORS) |
| `frontend` | `Frontend` | Business logic implementation |
| `scorecard_enabled` | `Arc<AtomicBool>` | Dynamic rate limiting toggle |
| `scorecard` | `Arc<Scorecard>` | Rate limiting enforcement |
| `metrics` | `Arc<Metrics>` | OpenTelemetry counters |
| `auth` | `Arc<dyn AuthenticateAndAuthorize>` | Authentication/authorization provider |
| `quota_enforcer` | `Arc<dyn QuotaEnforcer>` | Quota checking |
| `system` | `System` | Chroma system handle |

**Key Methods:**
- `new()` - Initialize server with dependencies [rust/frontend/src/server.rs:198-222]()
- `run()` - Start HTTP server with Axum and handle graceful shutdown [rust/frontend/src/server.rs:225-394]()
- `scorecard_request()` - Rate limit check before request processing [rust/frontend/src/server.rs:396-408]()

Sources: [rust/frontend/src/server.rs:185-222]()

### ServiceBasedFrontend

The `ServiceBasedFrontend` implements the core business logic for all API operations, interacting with `SysDb` and the `Log` service.

| Field | Type | Purpose |
|-------|------|---------|
| `allow_reset` | `bool` | Whether reset endpoint is enabled |
| `executor` | `Executor` | Query/search execution engine |
| `log_client` | `Log` | Write-ahead log interface |
| `sysdb_client` | `SysDb` | Metadata database interface |
| `collections_with_segments_provider` | `CollectionsWithSegmentsProvider` | Cached collection metadata |
| `max_batch_size` | `u32` | Maximum records per batch operation |
| `default_knn_index` | `KnnIndex` | Default index type (HNSW/SPANN) |
| `enable_schema` | `bool` | Schema enforcement toggle |

Sources: [rust/frontend/src/impls/service_based_frontend.rs:133-155]()

### Metrics

OpenTelemetry counters track request volumes for all endpoints in the `Metrics` struct.

```rust
pub struct Metrics {
    system: SystemMetrics,
    reset: Counter<u64>,
    create_tenant: Counter<u64>,
    get_tenant: Counter<u64>,
    list_databases: Counter<u64>,
    create_database: Counter<u64>,
    create_collection: Counter<u64>,
    list_collections: Counter<u64>,
    collection_add: Counter<u64>,
    collection_query: Counter<u64>,
    collection_search: Counter<u64>,
    // ...
}
```

Sources: [rust/frontend/src/server.rs:138-173]()

---

## Request Processing Flow

**End-to-End Request Flow**

```mermaid
sequenceDiagram
    participant Client
    participant AxumRouter
    participant Auth as AuthenticateAndAuthorize
    participant Scorecard
    participant Handler as server.rs::collection_add
    participant Frontend as ServiceBasedFrontend
    participant SysDb
    participant Log as LogService
    
    Client->>AxumRouter: POST /api/v2/.../add
    AxumRouter->>Auth: authenticate_and_authorize()
    Auth-->>AxumRouter: UserIdentity
    AxumRouter->>Scorecard: track(tags)
    
    alt Rate limit exceeded
        Scorecard-->>Client: 429 Too Many Requests
    end
    
    Scorecard-->>AxumRouter: ScorecardGuard
    AxumRouter->>Handler: collection_add()
    Handler->>Frontend: add_records()
    
    Frontend->>SysDb: get_cached_collection()
    SysDb-->>Frontend: Collection
    
    Frontend->>Log: push_logs()
    Log-->>Frontend: Success
    
    Frontend-->>Handler: AddCollectionRecordsResponse
    Handler-->>Client: 201 Created
```

Sources: [rust/frontend/src/server.rs:396-408](), [rust/frontend/src/impls/service_based_frontend.rs:561-634](), [rust/frontend/src/server.rs:1064-1099]()

### Middleware Stack

Applied in order within `run()`:

1. **Tracing Middleware** - OpenTelemetry span creation via `add_tracing_middleware()` [rust/frontend/src/server.rs:341]()
2. **CORS Layer** - Cross-origin request handling [rust/frontend/src/server.rs:345]()
3. **Always JSON Errors** - Ensures error responses are JSON-formatted [rust/frontend/src/server.rs:356]()
4. **DefaultBodyLimit** - Request size limit (default 40MB) [rust/frontend/src/server.rs:340]()

Sources: [rust/frontend/src/server.rs:340-368]()

---

## Configuration

### FrontendServerConfig

Top-level server configuration loaded from YAML or environment variables.

```rust
pub struct FrontendServerConfig {
    pub frontend: FrontendConfig,
    pub port: u16,                          // Default: 8000
    pub listen_address: String,             // Default: "0.0.0.0"
    pub max_payload_size_bytes: usize,      // Default: 40MB
    pub scorecard_enabled: bool,
    pub scorecard: Vec<ScorecardRule>,
    pub open_telemetry: Option<OpenTelemetryConfig>,
    pub persist_path: String,               // Default: "./chroma"
    pub sqlite_filename: String,            // Default: "chroma.sqlite3"
}
```

Sources: [rust/frontend/src/config.rs:163-191]()

### FrontendConfig

Business logic configuration for backend service connections.

```rust
pub struct FrontendConfig {
    pub allow_reset: bool,
    pub sqlitedb: Option<SqliteDBConfig>,
    pub segment_manager: Option<LocalSegmentManagerConfig>,
    pub sysdb: SysDbConfig,
    pub log: LogConfig,
    pub executor: ExecutorConfig,
    pub default_knn_index: KnnIndex,
    pub enable_schema: bool,
    pub min_records_for_invocation: u64,
}
```

Sources: [rust/frontend/src/config.rs:48-87]()

---

## API Endpoints

### Route Table

All routes are prefixed with `/api/v2` and defined in `rust/frontend/src/server.rs`.

| Method | Path | Handler Function | Purpose |
|--------|------|------------------|---------|
| GET | `/heartbeat` | `heartbeat()` | Nanosecond timestamp [rust/frontend/src/server.rs:445]() |
| POST | `/reset` | `reset()` | Clear all data [rust/frontend/src/server.rs:483]() |
| POST | `/tenants` | `create_tenant()` | Create tenant [rust/frontend/src/server.rs:555]() |
| POST | `/tenants/{tenant}/databases` | `create_database()` | Create database [rust/frontend/src/server.rs:643]() |
| POST | `/tenants/{tenant}/databases/{database}/collections` | `create_collection()` | Create collection [rust/frontend/src/server.rs:756]() |
| POST | `/tenants/{tenant}/databases/{database}/collections/{collection_id}/add` | `collection_add()` | Add records [rust/frontend/src/server.rs:1064]() |
| POST | `/tenants/{tenant}/databases/{database}/collections/{collection_id}/query` | `collection_query()` | KNN query [rust/frontend/src/server.rs:1366]() |
| POST | `/tenants/{tenant}/databases/{database}/collections/{collection_id}/search` | `collection_search()` | Advanced search [rust/frontend/src/server.rs:1417]() |

Sources: [rust/frontend/src/server.rs:242-337]()

---

## Integration with Backend Services

### SysDB Integration

The frontend uses the `SysDb` enum to communicate with the metadata store, which can be either a gRPC client or a local SQLite instance.

```mermaid
graph LR
    Frontend["ServiceBasedFrontend"]
    SysDb["SysDb enum (rust/sysdb/src/sysdb.rs)"]
    Grpc["GrpcSysDb"]
    Sqlite["SqliteSysDb"]
    
    Frontend --> SysDb
    SysDb --> Grpc
    SysDb --> Sqlite
```

Sources: [rust/sysdb/src/sysdb.rs:103-108]()

### Log Service Integration

Mutations are converted to `OperationRecord`s and pushed to the Log Service via the `push_logs` method.

```rust
// rust/frontend/src/impls/service_based_frontend.rs:621
self.log_client
    .push_logs(collection.id, records)
    .await
```

Sources: [rust/frontend/src/impls/service_based_frontend.rs:621-634]()

---

## Entrypoint and Initialization

The service starts via `frontend_service_entrypoint`, which loads configuration and initializes the `FrontendServer`.

**Graceful Shutdown:**
The server handles `SIGTERM` and `SIGINT` to stop the system and join all tasks before exiting.

Sources: [rust/frontend/src/server.rs:93-136](), [rust/frontend/src/lib.rs:47-57]()

---

# Page: Python FastAPI Server

# Python FastAPI Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/api/__init__.py](chromadb/api/__init__.py)
- [chromadb/api/async_api.py](chromadb/api/async_api.py)
- [chromadb/api/async_client.py](chromadb/api/async_client.py)
- [chromadb/api/async_fastapi.py](chromadb/api/async_fastapi.py)
- [chromadb/api/client.py](chromadb/api/client.py)
- [chromadb/api/fastapi.py](chromadb/api/fastapi.py)
- [chromadb/api/models/AsyncCollection.py](chromadb/api/models/AsyncCollection.py)
- [chromadb/api/models/Collection.py](chromadb/api/models/Collection.py)
- [chromadb/api/segment.py](chromadb/api/segment.py)
- [chromadb/api/types.py](chromadb/api/types.py)
- [chromadb/db/__init__.py](chromadb/db/__init__.py)
- [chromadb/db/impl/grpc/client.py](chromadb/db/impl/grpc/client.py)
- [chromadb/db/impl/grpc/server.py](chromadb/db/impl/grpc/server.py)
- [chromadb/db/mixins/sysdb.py](chromadb/db/mixins/sysdb.py)
- [chromadb/db/system.py](chromadb/db/system.py)
- [chromadb/proto/convert.py](chromadb/proto/convert.py)
- [chromadb/server/fastapi/__init__.py](chromadb/server/fastapi/__init__.py)
- [chromadb/server/fastapi/types.py](chromadb/server/fastapi/types.py)
- [chromadb/test/test_api.py](chromadb/test/test_api.py)
- [chromadb/types.py](chromadb/types.py)

</details>



## Purpose and Scope

The Python FastAPI Server is an HTTP server implementation that provides RESTful API access to ChromaDB functionality. It serves as the API layer for single-node and embedded deployments, wrapping the `SegmentAPI` backend with HTTP endpoints. This server is distinct from the production Rust Frontend Service (see [4.1]()) which is used for distributed deployments.

The FastAPI server supports both synchronous and asynchronous HTTP clients, handles authentication/authorization, enforces rate limits and quotas, and provides comprehensive telemetry. It is primarily used for:
- Single-node server deployments
- Local development and testing
- Backward compatibility with Python-based tooling

For information about the HTTP client that connects to this server, see the FastAPI client implementation in `chromadb/api/fastapi.py` [chromadb/api/fastapi.py:73-73]().

## Architecture Overview

The FastAPI server acts as an HTTP wrapper around the `ServerAPI` interface, translating HTTP requests into internal API calls.

Title: Python FastAPI Server Architecture
```mermaid
graph TB
    subgraph "Client Layer"
        HTTPClient["FastAPI Client<br/>(chromadb.api.fastapi.FastAPI)"]
        AsyncClient["AsyncFastAPI Client<br/>(chromadb.api.async_fastapi.AsyncFastAPI)"]
    end
    
    subgraph "FastAPI Server Process"
        FastAPIServer["FastAPI Server<br/>(chromadb.server.fastapi.FastAPI)"]
        
        subgraph "Middleware Stack"
            HTTPVersion["check_http_version_middleware"]
            ExceptionHandler["catch_exceptions_middleware"]
            TraceID["add_trace_id_to_response_middleware"]
            CORS["CORSMiddleware"]
        end
        
        subgraph "Router & Handlers"
            Router["ChromaAPIRouter"]
            V2Routes["V2 Route Handlers<br/>/api/v2/*"]
            V1Routes["V1 Route Handlers<br/>/api/v1/*"]
        end
        
        subgraph "Request Processing"
            AuthN["Authentication<br/>ServerAuthenticationProvider"]
            AuthZ["Authorization<br/>ServerAuthorizationProvider"]
            RateLimit["AsyncRateLimitEnforcer"]
            Quota["QuotaEnforcer"]
        end
        
        ServerAPI["ServerAPI<br/>(SegmentAPI)"]
    end
    
    subgraph "Backend Services"
        SysDB["SysDB<br/>(SqliteDB)"]
        SegmentMgr["SegmentManager<br/>(LocalSegmentManager)"]
        Producer["Producer<br/>(SqliteDB)"]
        Executor["Executor<br/>(LocalExecutor)"]
    end
    
    HTTPClient -->|"HTTP POST/GET<br/>application/json"| FastAPIServer
    AsyncClient -->|"Async HTTP"| FastAPIServer
    
    FastAPIServer --> HTTPVersion
    HTTPVersion --> ExceptionHandler
    ExceptionHandler --> TraceID
    TraceID --> CORS
    CORS --> Router
    
    Router --> V2Routes
    Router --> V1Routes
    
    V2Routes --> AuthN
    V2Routes --> AuthZ
    V2Routes --> RateLimit
    V2Routes --> Quota
    
    AuthN --> ServerAPI
    AuthZ --> ServerAPI
    RateLimit --> ServerAPI
    Quota --> ServerAPI
    
    ServerAPI --> SysDB
    ServerAPI --> SegmentMgr
    ServerAPI --> Producer
    ServerAPI --> Executor
```

**Sources:** [chromadb/server/fastapi/__init__.py:192-244](), [chromadb/api/fastapi.py:73-138](), [chromadb/api/async_fastapi.py:69-174]()

## Server Initialization

The `FastAPI` class [chromadb/server/fastapi/__init__.py:192-192]() initializes the server with a dependency injection system based on `System` and `Settings`.

### Component Dependencies

Title: FastAPI Server Dependency Injection
```mermaid
graph LR
    Settings["Settings<br/>(chromadb.config.Settings)"]
    System["System<br/>(chromadb.config.System)"]
    
    Settings --> System
    
    System --> ServerAPI["ServerAPI<br/>(SegmentAPI)"]
    System --> OpenTelemetry["OpenTelemetryClient"]
    System --> ProductTelemetry["ProductTelemetryClient"]
    System --> QuotaEnforcer["QuotaEnforcer"]
    System --> RateLimitEnforcer["AsyncRateLimitEnforcer"]
    System --> AuthNProvider["ServerAuthenticationProvider"]
    System --> AuthZProvider["ServerAuthorizationProvider"]
    
    FastAPIApp["FastAPI() instance<br/>(chromadb.server.fastapi.FastAPI)"]
    
    System --> FastAPIApp
    FastAPIApp --> ServerAPI
    FastAPIApp --> OpenTelemetry
    FastAPIApp --> QuotaEnforcer
    FastAPIApp --> RateLimitEnforcer
    FastAPIApp --> AuthNProvider
    FastAPIApp --> AuthZProvider
```

The initialization sequence in `FastAPI.__init__()` [chromadb/server/fastapi/__init__.py:193-244]():

1.  **Create FastAPI app**: Instantiates `fastapi.FastAPI` with `ORJSONResponse` [chromadb/server/fastapi/__init__.py:196-196]().
2.  **Initialize System**: Creates `System(settings)` [chromadb/server/fastapi/__init__.py:197-197]().
3.  **Resolve ServerAPI**: Gets `ServerAPI` instance (typically `SegmentAPI`) [chromadb/server/fastapi/__init__.py:198-198]().
4.  **Configure middleware**: Adds HTTP version check, exception handler, trace ID injection, and CORS [chromadb/server/fastapi/__init__.py:210-217]().
5.  **Setup authentication**: Loads `ServerAuthenticationProvider` and `ServerAuthorizationProvider` [chromadb/server/fastapi/__init__.py:226-232]().
6.  **Setup rate limiting**: Configures `AsyncRateLimitEnforcer` and `QuotaEnforcer` [chromadb/server/fastapi/__init__.py:207-207]().
7.  **Register routes**: Calls `setup_v1_routes()` and `setup_v2_routes()` [chromadb/server/fastapi/__init__.py:236-237]().
8.  **Enable telemetry**: Instruments with OpenTelemetry and sends startup event [chromadb/server/fastapi/__init__.py:242-244]().

**Sources:** [chromadb/server/fastapi/__init__.py:192-244]()

## API Versioning and Route Structure

The server exposes two API versions. V2 is the current standard with full tenant/database hierarchy support.

### V2 API Endpoints

Key V2 endpoints registered in `setup_v2_routes()` [chromadb/server/fastapi/__init__.py:328-441]():

| Method | Path | Handler | Description |
|--------|------|---------|-------------|
| `GET` | `/api/v2/heartbeat` | `heartbeat()` | Server health check [chromadb/server/fastapi/__init__.py:560-562]() |
| `POST` | `/api/v2/tenants` | `create_tenant()` | Create tenant [chromadb/server/fastapi/__init__.py:596-602]() |
| `POST` | `/api/v2/tenants/{tenant}/databases` | `create_database()` | Create database [chromadb/server/fastapi/__init__.py:616-623]() |
| `GET` | `/api/v2/tenants/{tenant}/databases/{database_name}/collections` | `list_collections()` | List collections [chromadb/server/fastapi/__init__.py:717-727]() |
| `POST` | `/api/v2/tenants/{tenant}/databases/{database_name}/collections` | `create_collection()` | Create collection [chromadb/server/fastapi/__init__.py:756-773]() |
| `POST` | `/api/v2/tenants/{tenant}/databases/{database_name}/collections/{collection_id}/add` | `add()` | Add records [chromadb/server/fastapi/__init__.py:1052-1064]() |
| `POST` | `/api/v2/tenants/{tenant}/databases/{database_name}/collections/{collection_id}/query` | `get_nearest_neighbors()` | Query records [chromadb/server/fastapi/__init__.py:953-966]() |

**Sources:** [chromadb/server/fastapi/__init__.py:328-441]()

## Request/Response Flow

### Data Operation Flow

Title: FastAPI Request Execution Flow
```mermaid
sequenceDiagram
    participant Client
    participant Middleware
    participant Handler as "Route Handler<br/>(add/update/query)"
    participant Auth as "Authentication<br/>Authorization"
    participant RateLimit as "Rate Limiter"
    participant Quota as "Quota Enforcer"
    participant ThreadPool as "Thread Pool<br/>(to_thread.run_sync)"
    participant ServerAPI as "ServerAPI<br/>(SegmentAPI)"
    
    Client->>Middleware: POST /api/v2/.../collections/{id}/add
    Note over Client,Middleware: JSON body with ids, embeddings, metadata
    
    Middleware->>Middleware: check_http_version_middleware
    Middleware->>Middleware: catch_exceptions_middleware
    Middleware->>Middleware: add_trace_id_to_response_middleware
    
    Middleware->>Handler: route to add()
    
    Handler->>Handler: await request.body()
    Handler->>ThreadPool: to_thread.run_sync(process_add)
    
    ThreadPool->>ThreadPool: validate_model(AddEmbedding)
    ThreadPool->>Auth: sync_auth_request(headers, action, tenant, db, collection)
    
    ThreadPool->>RateLimit: @rate_limit decorator
    
    ThreadPool->>Quota: _set_request_context(request)
    
    ThreadPool->>ServerAPI: _add(collection_id, ids, embeddings, metadata, ...)
    ServerAPI-->>ThreadPool: Success
    
    ThreadPool-->>Handler: Result
    Handler-->>Client: HTTP 201 Created
```

**Sources:** [chromadb/server/fastapi/__init__.py:1052-1101](), [chromadb/server/fastapi/__init__.py:473-496](), [chromadb/server/fastapi/__init__.py:92-98]()

## Middleware Stack

The middleware is applied in order [chromadb/server/fastapi/__init__.py:210-217]():

1.  **check_http_version_middleware**: Validates HTTP version is 1.1 or 2 [chromadb/server/fastapi/__init__.py:144-150]().
2.  **catch_exceptions_middleware**: Converts `ChromaError` and other exceptions to JSON responses [chromadb/server/fastapi/__init__.py:122-141]().
3.  **add_trace_id_to_response_middleware**: Injects OpenTelemetry trace ID into response headers [chromadb/server/fastapi/__init__.py:113-119]().
4.  **CORSMiddleware**: Handles cross-origin requests [chromadb/server/fastapi/__init__.py:212-217]().

**Sources:** [chromadb/server/fastapi/__init__.py:112-150]()

## Authentication and Authorization

The server supports pluggable `ServerAuthenticationProvider` and `ServerAuthorizationProvider` [chromadb/server/fastapi/__init__.py:46-48]().

The `sync_auth_request()` method [chromadb/server/fastapi/__init__.py:498-498]() handles the logic:
1.  **Authenticate**: Calls `authenticate_or_raise()` to get `UserIdentity` [chromadb/server/fastapi/__init__.py:504-505]().
2.  **Authorize**: Calls `authorize_or_raise()` with the requested `AuthzAction` and `AuthzResource` [chromadb/server/fastapi/__init__.py:534-536]().

**Sources:** [chromadb/server/fastapi/__init__.py:498-544]()

## Rate Limiting and Quota Enforcement

### Rate Limiting
The `@rate_limit` decorator [chromadb/server/fastapi/__init__.py:93-93]() wraps handler methods. It delegates to `_async_rate_limit_enforcer.rate_limit(func)` [chromadb/server/fastapi/__init__.py:97-97](). If a limit is exceeded, the `rate_limit_exception_handler` returns HTTP 429 [chromadb/server/fastapi/__init__.py:448-454]().

### Quota Enforcement
Before processing, handlers call `_set_request_context(request)` [chromadb/server/fastapi/__init__.py:473-473]() to pass request metadata to the `QuotaEnforcer`. If quotas are exceeded, the `quota_exception_handler` returns HTTP 400 [chromadb/server/fastapi/__init__.py:459-465]().

**Sources:** [chromadb/server/fastapi/__init__.py:92-99](), [chromadb/server/fastapi/__init__.py:448-477]()

## Request Processing with Thread Pools

FastAPI server uses `anyio.to_thread.run_sync()` to execute blocking operations without blocking the event loop [chromadb/server/fastapi/__init__.py:1091-1098](). A `CapacityLimiter` [chromadb/server/fastapi/__init__.py:204-206]() is used to bound the number of concurrent threads based on `settings.chroma_server_thread_pool_size`.

**Sources:** [chromadb/server/fastapi/__init__.py:203-206](), [chromadb/server/fastapi/__init__.py:1091-1098]()

## Request/Response Type System

The server uses Pydantic models defined in `chromadb/server/fastapi/types.py` for request validation.

| Model | Purpose | Fields |
|-------|---------|--------|
| `AddEmbedding` | Add records | `ids`, `embeddings`, `metadatas`, `documents`, `uris` [chromadb/server/fastapi/types.py:11-19]() |
| `QueryEmbedding` | Search KNN | `query_embeddings`, `n_results`, `where`, `where_document`, `include` [chromadb/server/fastapi/types.py:30-38]() |
| `GetEmbedding` | Filter records | `ids`, `where`, `where_document`, `limit`, `offset`, `include` [chromadb/server/fastapi/types.py:41-47]() |
| `CreateCollection` | Collection setup | `name`, `configuration`, `metadata`, `get_or_create` [chromadb/server/fastapi/types.py:57-65]() |

**Sources:** [chromadb/server/fastapi/types.py:1-79]()

## Client Implementation

The synchronous `FastAPI` client [chromadb/api/fastapi.py:73-73]() and `AsyncFastAPI` client [chromadb/api/async_fastapi.py:69-69]() handle the communication. They use `orjson` for high-performance serialization, specifically handling NumPy arrays via `orjson.OPT_SERIALIZE_NUMPY` [chromadb/api/fastapi.py:129-129]().

**Sources:** [chromadb/api/fastapi.py:124-138](), [chromadb/api/async_fastapi.py:158-174]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/api/__init__.py](chromadb/api/__init__.py)
- [chromadb/api/async_api.py](chromadb/api/async_api.py)
- [chromadb/api/async_client.py](chromadb/api/async_client.py)
- [chromadb/api/async_fastapi.py](chromadb/api/async_fastapi.py)
- [chromadb/api/client.py](chromadb/api/client.py)
- [chromadb/api/conditional_http.py](chromadb/api/conditional_http.py)
- [chromadb/api/fastapi.py](chromadb/api/fastapi.py)
- [chromadb/api/models/AsyncCollection.py](chromadb/api/models/AsyncCollection.py)
- [chromadb/api/models/Collection.py](chromadb/api/models/Collection.py)
- [chromadb/api/segment.py](chromadb/api/segment.py)
- [chromadb/api/types.py](chromadb/api/types.py)
- [chromadb/db/__init__.py](chromadb/db/__init__.py)
- [chromadb/server/fastapi/__init__.py](chromadb/server/fastapi/__init__.py)
- [chromadb/server/fastapi/types.py](chromadb/server/fastapi/types.py)
- [chromadb/test/distributed/test_conditional_transaction.py](chromadb/test/distributed/test_conditional_transaction.py)
- [chromadb/test/test_api.py](chromadb/test/test_api.py)
- [plans/foundation_edit-page_command_0a3a0511.plan.md](plans/foundation_edit-page_command_0a3a0511.plan.md)
- [rust/chroma/tests/test_k8s_integration_conditional_transactions.rs](rust/chroma/tests/test_k8s_integration_conditional_transactions.rs)
- [rust/error/src/lib.rs](rust/error/src/lib.rs)
- [rust/error/src/sqlx.rs](rust/error/src/sqlx.rs)
- [rust/error/src/tonic.rs](rust/error/src/tonic.rs)
- [rust/foundation-api/src/wiki/chunking.rs](rust/foundation-api/src/wiki/chunking.rs)
- [rust/foundation-api/src/wiki/embed.rs](rust/foundation-api/src/wiki/embed.rs)
- [rust/foundation-api/src/wiki/mod.rs](rust/foundation-api/src/wiki/mod.rs)
- [rust/frontend-core/src/ac.rs](rust/frontend-core/src/ac.rs)
- [rust/frontend-core/src/auth.rs](rust/frontend-core/src/auth.rs)
- [rust/frontend-core/src/config.rs](rust/frontend-core/src/config.rs)
- [rust/frontend-core/src/middleware.rs](rust/frontend-core/src/middleware.rs)
- [rust/frontend-core/src/traced_json.rs](rust/frontend-core/src/traced_json.rs)
- [rust/frontend-core/src/tracing.rs](rust/frontend-core/src/tracing.rs)
- [rust/frontend/src/quota/mod.rs](rust/frontend/src/quota/mod.rs)

</details>



## Purpose and Scope

This document describes ChromaDB's authentication and authorization system, which controls access to API endpoints and resources. The system implements a two-phase security model: **authentication** verifies the identity of the requester, while **authorization** determines whether the authenticated identity has permission to perform a specific action on a resource.

For information about quota enforcement and rate limiting, see sections 4.4. For details on API endpoint implementations, see [Rust Frontend Service](#4.1) and [Python FastAPI Server](#4.2).

## Architecture Overview

ChromaDB uses a **provider-based plugin architecture** for authentication and authorization. This allows different authentication methods (token-based, API keys, cloud provider IAM) and authorization policies (RBAC, ABAC) to be plugged in without changing the core API logic.

The system is implemented consistently across both the Rust frontend (primary production deployment) and Python FastAPI server (single-node and embedded deployments):

| Component | Rust Implementation | Python Implementation |
|-----------|---------------------|----------------------|
| Client Auth | Headers added to requests | `ClientAuthProvider` |
| Server Authn | `AuthenticateAndAuthorize` trait | `ServerAuthenticationProvider` |
| Server Authz | `AuthenticateAndAuthorize` trait | `ServerAuthorizationProvider` |
| Result Type | `GetUserIdentityResponse` | `UserIdentity` |

Sources: [chromadb/server/fastapi/__init__.py:42-48](), [chromadb/api/fastapi.py:58-61](), [chromadb/api/fastapi.py:110-115]()

## Core Components

### Authentication and Authorization Trait

```mermaid
classDiagram
    class AuthenticateAndAuthorize {
        <<trait>>
        +authenticate_and_authorize(headers, action, resource) Future
        +authenticate_and_authorize_collection(headers, action, resource, collection) Future
        +get_user_identity(headers) Future
    }
    
    class ServerAuthenticationProvider {
        <<Python Interface>>
        +authenticate_or_raise(headers) UserIdentity
    }
    
    class ServerAuthorizationProvider {
        <<Python Interface>>
        +authorize_or_raise(user, action, resource) void
    }
    
    class UserIdentity {
        +user_id: str
        +tenant: str
        +databases: List[str]
    }
    
    ServerAuthenticationProvider ..> UserIdentity : returns
    ServerAuthorizationProvider ..> UserIdentity : consumes
```

Sources: [chromadb/server/fastapi/__init__.py:42-48](), [chromadb/api/fastapi.py:58-61]()

### Authorization Actions and Resources

**AuthzAction** - Enum defining all operations that require authorization. In the Python implementation, these are imported from `chromadb.auth` and applied across the FastAPI routes.

| Action | Applies To | Example Endpoint |
|--------|-----------|------------------|
| `Reset` | System | `POST /api/v1/reset` |
| `CreateTenant` | Tenant | `POST /api/v1/tenants` |
| `GetTenant` | Tenant | `GET /api/v1/tenants/{name}` |
| `CreateDatabase` | Database | `POST /api/v1/tenants/{tenant}/databases` |
| `GetDatabase` | Database | `GET /api/v1/tenants/{tenant}/databases/{db}` |
| `DeleteDatabase` | Database | `DELETE /api/v1/tenants/{tenant}/databases/{db}` |
| `ListDatabases` | Tenant | `GET /api/v1/tenants/{tenant}/databases` |
| `CreateCollection` | Database | `POST /api/v1/collections` |
| `GetCollection` | Collection | `GET /api/v1/collections/{id}` |
| `UpdateCollection` | Collection | `PUT /api/v1/collections/{id}` |
| `DeleteCollection` | Collection | `DELETE /api/v1/collections/{id}` |
| `Add` | Collection | `POST /api/v1/collections/{id}/add` |
| `Query` | Collection | `POST /api/v1/collections/{id}/query` |

Sources: [chromadb/server/fastapi/__init__.py:43-45](), [chromadb/api/fastapi.py:148-190](), [rust/frontend/src/quota/mod.rs:15-30]()

### User Identity

Authentication returns a `UserIdentity` (Python) containing:

```python
@dataclass
class UserIdentity:
    user_id: str              # Unique identifier for the user
    tenant: str               # Default tenant for the user
    databases: List[str]      # List of accessible databases
```

Sources: [chromadb/server/fastapi/__init__.py:42-42](), [chromadb/api/fastapi.py:58-58]()

## Authentication Flow

### Request Flow with Authentication

```mermaid
sequenceDiagram
    participant Client as "FastAPI Client"
    participant AuthProvider as "ClientAuthProvider"
    participant HTTP as "httpx.Client"
    participant Server as "FastAPI Server"
    participant Authn as "ServerAuthenticationProvider"
    participant Authz as "ServerAuthorizationProvider"
    
    Client->>AuthProvider: authenticate()
    AuthProvider-->>Client: Headers (e.g. x-chroma-token)
    
    Client->>HTTP: request(method, url, headers)
    HTTP->>Server: HTTP Request
    
    Server->>Authn: authenticate_or_raise(headers)
    Authn-->>Server: UserIdentity
    
    Server->>Authz: authorize_or_raise(UserIdentity, action, resource)
    Authz-->>Server: OK
    
    Server->>Server: Execute API Handler
```

Sources: [chromadb/api/fastapi.py:110-115](), [chromadb/api/fastapi.py:124-138](), [chromadb/server/fastapi/__init__.py:192-212]()

### Client-Side Authentication

Clients configure authentication through the `ClientAuthProvider` interface. The provider's `authenticate()` method returns headers that are added to the `httpx.Client` session.

**Python Client Implementation**:
In `chromadb/api/fastapi.py`, the client checks for a configured auth provider during initialization. If present, it calls `authenticate()` and updates the session headers with the secret values [chromadb/api/fastapi.py:110-115]().

### Server-Side Authentication

The Python FastAPI server extracts authentication information from request headers. The server-side logic is encapsulated in the `FastAPI` class which initializes providers based on system settings [chromadb/server/fastapi/__init__.py:192-212]().

## Authorization and Multi-Tenancy

### Resource Hierarchy and Scoping

Authorization is scoped to the resource hierarchy: **Tenant → Database → Collection**. 

Multi-tenancy is enforced by requiring a `tenant` parameter in most management APIs. For example, `create_database` requires a `tenant` name (defaulting to `DEFAULT_TENANT`) [chromadb/api/fastapi.py:150-154](). The same applies to `list_databases` [chromadb/api/fastapi.py:192-199]() and `create_collection` [chromadb/api/fastapi.py:236-241]().

### Collection-Specific Authorization

Operations on collection data (add, get, query) are authorized using the `collection_id` (UUID). The `Collection` model class in the Python API provides methods like `add`, `get`, and `query` which wrap the underlying client calls, passing the `collection_id`, `tenant`, and `database` context [chromadb/api/models/Collection.py:96-145]().

## API Integration

### Endpoint Protection Pattern

The FastAPI server implementation uses middleware and provider calls to ensure every request is validated. The `FastAPI` server class in `chromadb/server/fastapi/__init__.py` instruments the app and sets up the internal API [chromadb/server/fastapi/__init__.py:192-212]().

### Integration with Quota Enforcement

Authentication and quota enforcement work together. The `QuotaEnforcer` is required by the `FastAPI` server and the `SegmentAPI` [chromadb/server/fastapi/__init__.py:207-207](), [chromadb/api/segment.py:147-147](). In Rust, the `QuotaPayload` carries the `api_token` along with the action and tenant to enforce resource limits [rust/frontend/src/quota/mod.rs:75-102]().

## Configuration

### Enabling Authentication and Authorization

Authentication and authorization are enabled through the `Settings` object. The `FastAPI` server and client both check for `chroma_client_auth_provider` or server-side equivalents in the settings [chromadb/api/fastapi.py:110-110]().

**Rust Frontend Configuration**:
The Rust `FrontendConfig` includes flags for enabling schemas and transactions, which intersect with authorization logic for specific tenants [rust/frontend-core/src/config.rs:47-87]().

### Authentication in Distributed Mode

In distributed deployments, the `FastAPI` client (and its async counterpart `AsyncFastAPI`) manages connections to the server host and port, ensuring headers are correctly propagated [chromadb/api/fastapi.py:74-108](), [chromadb/api/async_fastapi.py:80-95]().

## Error Handling

ChromaDB defines specific error types for authentication and authorization failures:

- **AuthorizationError**: Returned when a user is not authorized for an action (typically HTTP 401) [chromadb/errors.py:88-97]().
- **ChromaAuthError**: A specialized error for authentication failures (typically HTTP 403) [chromadb/errors.py:41-54]().
- **QuotaError**: Returned when a user has exceeded their allocated resource quota [chromadb/errors.py:176-185]().

Sources: [chromadb/errors.py:41-54](), [chromadb/errors.py:88-97](), [chromadb/errors.py:176-185]()

---

# Page: Rate Limiting and Quota Enforcement

# Rate Limiting and Quota Enforcement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/api/conditional_http.py](chromadb/api/conditional_http.py)
- [chromadb/quota/__init__.py](chromadb/quota/__init__.py)
- [chromadb/quota/simple_quota_enforcer/__init__.py](chromadb/quota/simple_quota_enforcer/__init__.py)
- [chromadb/test/distributed/test_conditional_transaction.py](chromadb/test/distributed/test_conditional_transaction.py)
- [rust/chroma/tests/test_k8s_integration_conditional_transactions.rs](rust/chroma/tests/test_k8s_integration_conditional_transactions.rs)
- [rust/error/src/lib.rs](rust/error/src/lib.rs)
- [rust/error/src/sqlx.rs](rust/error/src/sqlx.rs)
- [rust/error/src/tonic.rs](rust/error/src/tonic.rs)
- [rust/frontend/src/quota/mod.rs](rust/frontend/src/quota/mod.rs)

</details>



## Purpose and Scope

This document describes ChromaDB's dual-layer admission control system: **rate limiting** and **quota enforcement**. Rate limiting protects the system from request floods by applying per-operation throttling, while quota enforcement implements tenant-level resource limits. Together, these mechanisms ensure fair resource allocation and prevent abuse.

For authentication and authorization mechanisms that precede these checks, see [Authentication and Authorization](4.3). For the API layer where these controls are applied, see [Rust Frontend Service](4.1) and [Python FastAPI Server](4.2).

---

## System Overview

ChromaDB implements two distinct admission control mechanisms:

| Mechanism | Purpose | Error Code | Implementation |
|-----------|---------|------------|----------------|
| **Rate Limiting** | Throttle request velocity per pattern | 429 (Too Many Requests) | Scorecard (mdac library) in Rust; Decorator-based in Python |
| **Quota Enforcement** | Enforce tenant resource limits | 400 (Bad Request) | Action-based quota checks with `QuotaEnforcer` |

Both mechanisms operate at the API layer, between authentication and business logic execution.

**Architecture Flow**

```mermaid
graph TB
    Client["Client Request"]
    Auth["Authentication<br/>(4.3)"]
    RateLimit["Rate Limit Check<br/>scorecard_request()"]
    QuotaCheck["Quota Enforcement<br/>quota_enforcer.enforce()"]
    BusinessLogic["Business Logic<br/>(Collection/DB Operations)"]
    
    RateLimitErr["RateLimitError<br/>HTTP 429"]
    QuotaErr["QuotaError<br/>HTTP 400"]
    Success["Success Response"]
    
    Client --> Auth
    Auth --> RateLimit
    RateLimit -->|Rejected| RateLimitErr
    RateLimit -->|Accepted| QuotaCheck
    QuotaCheck -->|Rejected| QuotaErr
    QuotaCheck -->|Accepted| BusinessLogic
    BusinessLogic --> Success
```

**Sources:** [chromadb/server/fastapi/__init__.py:54-58](), [chromadb/server/fastapi/__init__.py:218-222]()

---

## Rate Limiting

### Scorecard-Based Rate Limiting (Rust Frontend)

The Rust frontend uses a `Scorecard` component to implement pattern-based rate limiting. The scorecard tracks requests against configurable patterns and enforces limits. When a rate limit is exceeded, a `ResourceExhausted` error is returned [rust/error/src/lib.rs:55]().

**Scorecard Architecture**

```mermaid
graph LR
    Request["Incoming Request<br/>(operation + tags)"]
    Guard["scorecard_request()"]
    Scorecard["Arc&lt;Scorecard&gt;"]
    Rules["ScorecardRule[]"]
    
    Ticket["ScorecardGuard<br/>(RAII Ticket)"]
    RateLimitError["RateLimitError<br/>ResourceExhausted"]
    
    Request --> Guard
    Guard --> Scorecard
    Scorecard --> Rules
    Scorecard -->|"limit exceeded"| RateLimitError
    Scorecard -->|"within limit"| Ticket
    Ticket -->|"on drop"| Scorecard
```

**Sources:** [rust/error/src/lib.rs:55]()

### Decorator-Based Rate Limiting (Python)

The Python FastAPI server uses a decorator pattern with `AsyncRateLimitEnforcer`. This enforcer is required from the system during server initialization [chromadb/server/fastapi/__init__.py:222]().

**Python Rate Limiting Flow**

```mermaid
sequenceDiagram
    participant API as "API Method"
    participant Decorator as "@rate_limit decorator"
    participant Enforcer as "AsyncRateLimitEnforcer"
    participant Handler as "Exception Handler"
    
    API->>Decorator: Call decorated function
    Decorator->>Enforcer: rate_limit(func)(*args, **kwargs)
    alt Rate limit exceeded
        Enforcer-->>Decorator: Raise RateLimitError
        Decorator-->>Handler: RateLimitError
        Handler-->>API: HTTP 429 Response
    else Within limit
        Enforcer->>API: Execute function
        API-->>Decorator: Return result
    end
```

**Sources:** [chromadb/server/fastapi/__init__.py:93-99](), [chromadb/rate_limit/__init__.py:17-17]()

**Implementation Details**

1.  **Rate Limit Decorator**
    The `rate_limit` decorator wraps API functions and delegates to the `AsyncRateLimitEnforcer` [chromadb/server/fastapi/__init__.py:93-99]().

2.  **Exception Handler**
    When a `RateLimitError` is caught by the FastAPI middleware, it returns a 429 status code [chromadb/server/fastapi/__init__.py:448-454]().

### SegmentAPI Rate Limiting (Local Mode)

The `SegmentAPI` (used for local/embedded mode) also implements rate limiting using a synchronous `RateLimitEnforcer` required from the system [chromadb/api/segment.py:151]().

```python
def rate_limit(func: T) -> T:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        self = args[0]
        return self._rate_limit_enforcer.rate_limit(func)(*args, **kwargs)
    return wrapper
```
[chromadb/api/segment.py:118-124]()

---

## Quota Enforcement

Quota enforcement implements tenant-level resource limits through the `QuotaEnforcer` interface [chromadb/quota/__init__.py:16-17](). Unlike rate limiting, quotas enforce absolute resource caps.

### Quota Actions

Quota checks are action-based. The `Action` enum defines the operations subject to enforcement. The Rust `Action` enum [rust/frontend/src/quota/mod.rs:15-30]() and Python `Action` enum [chromadb/quota/__init__.py:19-30]() define similar sets of actions.

| Action (Rust) | Action (Python) | Description |
|---------------|-----------------|-------------|
| `CreateDatabase` | `CREATE_DATABASE` | New database creation [rust/frontend/src/quota/mod.rs:17-17]() |
| `CreateCollection` | `CREATE_COLLECTION` | New collection creation [rust/frontend/src/quota/mod.rs:18-18]() |
| `ListCollections` | `LIST_COLLECTIONS` | Listing collections [rust/frontend/src/quota/mod.rs:19-19]() |
| `UpdateCollection` | `UPDATE_COLLECTION` | Updating collection metadata [rust/frontend/src/quota/mod.rs:20-20]() |
| `Add` | `ADD` | Record insertion [rust/frontend/src/quota/mod.rs:21-21]() |
| `Get` | `GET` | Retrieving records [rust/frontend/src/quota/mod.rs:22-22]() |
| `Delete` | `DELETE` | Deleting records [rust/frontend/src/quota/mod.rs:23-23]() |
| `Update` | `UPDATE` | Updating records [rust/frontend/src/quota/mod.rs:24-24]() |
| `Upsert` | `UPSERT` | Upserting records [rust/frontend/src/quota/mod.rs:25-25]() |
| `Query` | `QUERY` | Query execution [rust/frontend/src/quota/mod.rs:26-26]() |
| `Search` | (N/A) | Searching (Rust-specific) [rust/frontend/src/quota/mod.rs:27-27]() |
| `ForkCollection` | (N/A) | Forking a collection (Rust-specific) [rust/frontend/src/quota/mod.rs:28-28]() |
| `AttachFunction` | (N/A) | Attaching a function (Rust-specific) [rust/frontend/src/quota/mod.rs:29-29]() |

**Sources:** [rust/frontend/src/quota/mod.rs:15-30](), [chromadb/quota/__init__.py:19-30]()

### QuotaPayload Structure

The `QuotaPayload` carries context information for quota enforcement in the Rust frontend. It includes the action, tenant, and relevant resource metadata (e.g., number of IDs, embeddings, or documents) [rust/frontend/src/quota/mod.rs:75-102]().

```rust
pub struct QuotaPayload<'other> {
    pub action: Action,
    pub tenant: String,
    pub api_token: Option<String>,
    pub create_collection_metadata: Option<&'other Metadata>,
    pub update_collection_metadata: Option<&'other UpdateMetadata>,
    pub ids: Option<&'other [String]>,
    pub add_embeddings: Option<&'other [Vec<f32>]>,
    pub update_embeddings: Option<&'other [Option<Vec<f32>>]>,
    pub documents: Option<&'other [Option<String>]>,
    pub uris: Option<&'other [Option<String>]>,
    pub metadatas: Option<&'other [Option<Metadata>]>,
    pub update_metadatas: Option<&'other [Option<UpdateMetadata>]>,
    pub r#where: Option<&'other Where>,
    pub collection_name: Option<&'other str>,
    pub collection_new_name: Option<&'other str>,
    pub limit: Option<u32>,
    pub offset: Option<u32>,
    pub n_results: Option<u32>,
    pub query_embeddings: Option<&'other [Vec<f32>]>,
    pub query_ids: Option<&'other [String]>,
    pub collection_uuid: Option<CollectionUuid>,
    pub search_payloads: &'other [SearchPayload],
    pub schema: Option<&'other Schema>,
}
```
[rust/frontend/src/quota/mod.rs:75-102]()

The Python `QuotaEnforcer.enforce` method takes similar parameters, allowing for flexible quota checks based on the action and associated data [chromadb/quota/__init__.py:48-67]().

### Enforcement Points

Quota enforcement occurs at critical resource allocation points:

1.  **FastAPI Server**: The `FastAPI` server requires a `QuotaEnforcer` [chromadb/server/fastapi/__init__.py:207]() and sets request context before calling API methods [chromadb/server/fastapi/__init__.py:473-477]().
2.  **SegmentAPI**: Directly calls `self._quota_enforcer.enforce()` during operations like `create_database` [chromadb/api/segment.py:163-167]().

**Python FastAPI Enforcement Example**
In `process_create_database`, the server sets the request context for the enforcer before delegating to the backend [chromadb/server/fastapi/__init__.py:583-585]().

**SegmentAPI Enforcement Example**
```python
self._quota_enforcer.enforce(
    action=Action.CREATE_DATABASE,
    tenant=tenant,
    name=name,
)
```
[chromadb/api/segment.py:163-167]()

A `SimpleQuotaEnforcer` is provided as a naive implementation that allows all requests, serving as a placeholder or for environments where quotas are not strictly enforced [chromadb/quota/simple_quota_enforcer/__init__.py:21-26]().

### Conditional Transactions and Quotas

Conditional transactions, as seen in tests like `test_conditional_concurrent_insert_after_absent_read_aborts` [chromadb/test/distributed/test_conditional_transaction.py:45-58]() and `test_k8s_integration_conditional_transactions_proptest` [rust/chroma/tests/test_k8s_integration_conditional_transactions.rs:89-114](), involve read-then-write operations that must be atomic. While not directly a quota enforcement mechanism, the `ConditionalWriteConflictError` [chromadb/errors.py:10]() indicates a failure due to concurrent modification, which can be seen as a form of resource contention or a "soft" quota on concurrent writes to the same resource. The `ConditionalHttpTransaction` class manages the state and operations for these conditional writes [chromadb/api/conditional_http.py:22-31]().

---

## Error Handling and HTTP Responses

Both rate limiting and quota enforcement produce distinct error responses handled by FastAPI exception handlers [chromadb/server/fastapi/__init__.py:218-221](). The `chroma_error` crate defines standard error codes, including `ResourceExhausted` for rate limiting and `InvalidArgument` or `UnprocessableEntity` for quota violations, which map to appropriate HTTP status codes [rust/error/src/lib.rs:55](), [rust/error/src/lib.rs:90-113]().

**Handler Implementations**

```python
async def quota_exception_handler(
    self, request: Request, exc: QuotaError
) -> ORJSONResponse:
    return ORJSONResponse(
        status_code=400,
        content={"message": exc.message()},
    )

async def rate_limit_exception_handler(
    self, request: Request, exc: RateLimitError
) -> ORJSONResponse:
    return ORJSONResponse(
        status_code=429,
        content={"message": "Rate limit exceeded."},
    )
```
[chromadb/server/fastapi/__init__.py:448-465]()

The Rust `ChromaError` trait provides a `code()` method to retrieve an `ErrorCodes` enum variant, which can then be converted into an HTTP status code [rust/error/src/lib.rs:139-141](), [rust/error/src/lib.rs:90-113](). Similarly, for gRPC, `ErrorCodes` can be converted to `tonic::Code` [rust/error/src/tonic.rs:4-26]().

---

## Configuration and Integration

### Component Dependencies

The system uses the `System.require` pattern to inject enforcers into the API servers.

```mermaid
graph TB
    System["chromadb.config.System"]
    FastAPI["chromadb.server.fastapi.FastAPI"]
    SegmentAPI["chromadb.api.segment.SegmentAPI"]
    
    QuotaEnforcer["chromadb.quota.QuotaEnforcer"]
    RateLimitEnforcer["chromadb.rate_limit.RateLimitEnforcer"]
    
    System -->|provides| QuotaEnforcer
    System -->|provides| RateLimitEnforcer
    
    FastAPI -->|requires| QuotaEnforcer
    FastAPI -->|requires| RateLimitEnforcer
    
    SegmentAPI -->|requires| QuotaEnforcer
    SegmentAPI -->|requires| RateLimitEnforcer
```

**Sources:** [chromadb/server/fastapi/__init__.py:207-222](), [chromadb/api/segment.py:147-151]()

### QuotaPayload Builder (Rust)

The Rust implementation uses a builder pattern to construct `QuotaPayload` objects with specific metadata for different actions [rust/frontend/src/quota/mod.rs:136-220]().

```rust
pub fn with_ids(mut self, ids: &'other [String]) -> Self {
    self.ids = Some(ids);
    self
}
```
[rust/frontend/src/quota/mod.rs:152-155]()

**Sources:** [rust/frontend/src/quota/mod.rs:136-220]()

---

# Page: Foundation API Service

# Foundation API Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plans/foundation_edit-page_command_0a3a0511.plan.md](plans/foundation_edit-page_command_0a3a0511.plan.md)
- [rust/foundation-api/Cargo.toml](rust/foundation-api/Cargo.toml)
- [rust/foundation-api/src/agent_tools/read_page_tool.rs](rust/foundation-api/src/agent_tools/read_page_tool.rs)
- [rust/foundation-api/src/config.rs](rust/foundation-api/src/config.rs)
- [rust/foundation-api/src/lib.rs](rust/foundation-api/src/lib.rs)
- [rust/foundation-api/src/routes/apply_patch.rs](rust/foundation-api/src/routes/apply_patch.rs)
- [rust/foundation-api/src/routes/init.rs](rust/foundation-api/src/routes/init.rs)
- [rust/foundation-api/src/routes/mod.rs](rust/foundation-api/src/routes/mod.rs)
- [rust/foundation-api/src/routes/read_page.rs](rust/foundation-api/src/routes/read_page.rs)
- [rust/foundation-api/src/routes/search.rs](rust/foundation-api/src/routes/search.rs)
- [rust/foundation-api/src/routes/trajectories.rs](rust/foundation-api/src/routes/trajectories.rs)
- [rust/foundation-api/src/routes/upsert_page.rs](rust/foundation-api/src/routes/upsert_page.rs)
- [rust/foundation-api/src/server.rs](rust/foundation-api/src/server.rs)
- [rust/foundation-api/src/trajectories/chroma_store.rs](rust/foundation-api/src/trajectories/chroma_store.rs)
- [rust/foundation-api/src/trajectories/error.rs](rust/foundation-api/src/trajectories/error.rs)
- [rust/foundation-api/src/trajectories/mod.rs](rust/foundation-api/src/trajectories/mod.rs)
- [rust/foundation-api/src/trajectories/model.rs](rust/foundation-api/src/trajectories/model.rs)
- [rust/foundation-api/src/trajectories/record_format.rs](rust/foundation-api/src/trajectories/record_format.rs)
- [rust/foundation-api/src/trajectories/tests.rs](rust/foundation-api/src/trajectories/tests.rs)
- [rust/foundation-api/src/trajectories/validate.rs](rust/foundation-api/src/trajectories/validate.rs)
- [rust/foundation-api/src/wiki/chunking.rs](rust/foundation-api/src/wiki/chunking.rs)
- [rust/foundation-api/src/wiki/embed.rs](rust/foundation-api/src/wiki/embed.rs)
- [rust/foundation-api/src/wiki/mod.rs](rust/foundation-api/src/wiki/mod.rs)
- [rust/foundation-api/src/wiki/page.rs](rust/foundation-api/src/wiki/page.rs)
- [rust/frontend-core/src/ac.rs](rust/frontend-core/src/ac.rs)
- [rust/frontend-core/src/auth.rs](rust/frontend-core/src/auth.rs)
- [rust/frontend-core/src/config.rs](rust/frontend-core/src/config.rs)
- [rust/frontend-core/src/middleware.rs](rust/frontend-core/src/middleware.rs)
- [rust/frontend-core/src/traced_json.rs](rust/frontend-core/src/traced_json.rs)
- [rust/frontend-core/src/tracing.rs](rust/frontend-core/src/tracing.rs)

</details>



The Foundation API service, implemented in the `foundation-api` crate, provides a high-level orchestration layer for Chroma's research and knowledge management capabilities. Unlike the core Chroma frontend which focuses on raw vector CRUD, the Foundation API manages a structured "Wiki" system, research agents, and automated data pipelines using attached functions.

## Service Architecture

The service is built using the `axum` web framework and follows a component-based architecture defined in `chroma-system` [rust/foundation-api/src/lib.rs:87-148](). It serves as a specialized gateway that coordinates between the System Database (SysDB) for metadata/schema management and the Chroma Frontend for record I/O.

### Component Relationship: Code Entity Space to System Space

The following diagram illustrates how the Rust structs and traits in the `foundation-api` crate map to the functional components of the Foundation service.

**Diagram: Foundation Service Entity Mapping**
```mermaid
graph TD
    subgraph "Foundation API Service (foundation-api)"
        A["FoundationApiServer [rust/foundation-api/src/server.rs:49-65]"] -- "coordinates" --> B["FoundationChromaClient [rust/foundation-api/src/foundation_chroma.rs]"]
        A -- "manages" --> C["WikiEmbedder [rust/foundation-api/src/wiki/embed.rs]"]
        A -- "executes" --> D["AgentLoop [rust/foundation-api/src/routes/agent/mod.rs]"]
    end

    subgraph "External & Core Services"
        B -- "Proxies Record I/O" --> E["Chroma Frontend (FE)"]
        A -- "Schema/Collection Ops" --> F["SysDb [chroma_sysdb::SysDb]"]
        D -- "Inference" --> G["Anthropic API"]
        D -- "Research" --> H["Deep Research API"]
    end

    subgraph "Data Structures"
        I["FoundationPage [rust/foundation-api/src/routes/read_page.rs:40-54]"]
        J["AgentSseEvent [rust/foundation-api/src/routes/agent/events.rs]"]
    end

    A -.-> I
    D -.-> J
```
Sources: [rust/foundation-api/src/server.rs:49-65](), [rust/foundation-api/src/routes/agent/mod.rs](), [rust/foundation-api/src/foundation_chroma.rs](), [rust/foundation-api/src/wiki/embed.rs](), [rust/foundation-api/src/routes/read_page.rs:40-54]()

---

## Core API Routes

The service exposes a specialized route surface under `/api/` to support the Foundation workspace [rust/foundation-api/src/routes/mod.rs:59-101]().

### Workspace Initialization (`/api/init`)
The `foundation_init` handler is an idempotent bootstrap process that ensures the existence of a Foundation database and its required collections [rust/foundation-api/src/routes/init.rs:58-61]().

It creates several specialized collections:
*   **Wiki & Wiki Revisions:** The primary storage for processed knowledge and its version history [rust/foundation-api/src/routes/init.rs:85-108](). The wiki collection uses Qwen 0.6B for dense embeddings (1024 dimensions) and SPLADE for sparse embeddings [rust/foundation-api/src/routes/init.rs:91-96](). The wiki revisions collection uses 1-dimensional embeddings [rust/foundation-api/src/routes/init.rs:105]().
*   **Trajectories:** Stores agent execution logs, using 1-dimensional embeddings [rust/foundation-api/src/routes/init.rs:112-121]().
*   **Currents:** A derived collection for real-time status, updated via attached functions. It also uses 1-dimensional embeddings [rust/foundation-api/src/routes/init.rs:126-128]().
*   **File Uploads:** A per-user collection for file uploads, named `{base}_{user_id}`. It uses Qwen 0.6B for dense embeddings and SPLADE for sparse embeddings [rust/foundation-api/src/routes/init.rs:149-161]().
*   **Agent Sessions:** A per-user collection for coding agent sessions, named `{base}_{user_id}`. It uses Qwen 0.6B for dense embeddings and SPLADE for sparse embeddings, and includes metadata for chunk-sibling grouping [rust/foundation-api/src/routes/init.rs:168-179]().
*   **Slack Raw:** An append-only log for raw Slack ingest. This collection is metadata-indexed only, with text/vector indexing deferred downstream [rust/foundation-api/src/routes/init.rs:33-37]().

Sources: [rust/foundation-api/src/routes/init.rs:21-50](), [rust/foundation-api/src/routes/init.rs:81-180]()

### Wiki Management
The Wiki system abstracts raw vector storage into a "Page" concept, where a single page is composed of multiple chunks.

*   **Upsert Page (`/api/upsert-page`):** Replaces a page's chunks. It performs a transactional read-modify-write: re-chunking content, computing dense (Qwen) and sparse (SPLADE) embeddings, and atomically updating the collection while deleting stale chunks [rust/foundation-api/src/routes/upsert_page.rs:1-9](). The process involves fetching existing chunks, calculating new chunks, embedding them in batches of `DENSE_EMBED_BATCH_SIZE` (100) [rust/foundation-api/src/routes/upsert_page.rs:37](), and then performing a conditional upsert/delete operation. The maximum number of writes in one transaction is `MAX_TRANSACTION_WRITES` (300) [rust/foundation-api/src/routes/upsert_page.rs:41]().
*   **Read Page (`/api/read-page`):** Reconstructs a full page by fetching all chunks associated with a `slug`, ordering them by `chunk_id`, and joining the text [rust/foundation-api/src/routes/read_page.rs:1-7](). This is implemented as a filter-only search (no rank) against the wiki collection [rust/foundation-api/src/routes/read_page.rs:166-169](). The `FoundationPage` struct represents the reconstructed page, including its slug, title, categories, source IDs, version, timestamps, content, and an optional URL [rust/foundation-api/src/routes/read_page.rs:40-54]().
*   **Apply Patch (`/api/apply-patch`):** Applies an exact-string patch to an existing wiki page. It reads the current page, applies a single exact string replacement, unions metadata additions (source IDs, categories), and then writes the complete patched page through the `/api/upsert-page` flow [rust/foundation-api/src/routes/apply_patch.rs:1-5]().
*   **Search (`/api/search`):** Performs hybrid search over the wiki collection. It computes dense and sparse vectors for the query using `WikiEmbedder` [rust/foundation-api/src/routes/search.rs:154-184](), fuses results using Reciprocal Rank Fusion (RRF) with a smoothing constant `RRF_K` (60) [rust/foundation-api/src/routes/search.rs:48](), and groups hits by `slug` to return unique pages [rust/foundation-api/src/routes/search.rs:154-184](). The search requests `KNN_CANDIDATES` (100) from each KNN arm before fusion [rust/foundation-api/src/routes/search.rs:40](). The maximum number of unique pages returned is `MAX_PAGE_LIMIT` (25) [rust/foundation-api/src/routes/search.rs:53]().

Sources: [rust/foundation-api/src/routes/upsert_page.rs:62-103](), [rust/foundation-api/src/routes/read_page.rs:40-54](), [rust/foundation-api/src/routes/search.rs:154-184](), [rust/foundation-api/src/routes/upsert_page.rs:37](), [rust/foundation-api/src/routes/upsert_page.rs:41](), [rust/foundation-api/src/routes/read_page.rs:166-169](), [rust/foundation-api/src/routes/apply_patch.rs:1-5](), [rust/foundation-api/src/routes/search.rs:48](), [rust/foundation-api/src/routes/search.rs:40](), [rust/foundation-api/src/routes/search.rs:53]()

---

## Agent System and MCP Integration

The Foundation API hosts a provider-agnostic agent loop that interacts with the knowledge base via tools.

### Agent Loop (`/api/agent`)
The `foundation_agent` route runs the `chroma-agent` loop, which uses an `AnthropicAgentInferenceModel` to drive reasoning [rust/foundation-api/src/routes/agent/mod.rs:1-8](). The loop is driven inside an `async_stream`, emitting Server-Sent Events (SSE) for every action and observation [rust/foundation-api/src/routes/agent/mod.rs:4-8]().

**Standard Agent Tools:**
1.  **SearchTool:** Executes hybrid search against the wiki [rust/foundation-api/src/agent_tools/search_tool.rs]().
2.  **ReadPageTool:** Reconstructs full pages for the agent to analyze [rust/foundation-api/src/agent_tools/read_page_tool.rs]().
3.  **SubagentSearchTool:** Delegates complex research to an external "context-1" deep-research API [rust/foundation-api/src/routes/subagent_search/mod.rs:1-13]().

### Model Context Protocol (MCP) Server
The service includes a native MCP server implementation, allowing LLMs (like Claude Desktop) to connect directly to the Foundation knowledge base as a resource [rust/foundation-api/src/routes/mcp/server.rs](). It exposes the `search` and `read_page` capabilities as MCP tools.

**Diagram: Data Flow for Agent Search**
```mermaid
sequenceDiagram
    participant C as "Client (SSE)"
    participant A as "AgentLoop [rust/foundation-api/src/routes/agent/mod.rs]"
    participant T as "SearchTool [rust/foundation-api/src/agent_tools/search_tool.rs]"
    participant E as "WikiEmbedder [rust/foundation-api/src/wiki/embed.rs]"
    participant FE as "Chroma Frontend"

    C->>A: "POST /api/agent (query)"
    A->>T: "call(query)"
    T->>E: "compute_embeddings(text)"
    E-->>T: "Dense + Sparse Vectors"
    T->>FE: "POST /search (RRF + GroupBy: slug)"
    FE-->>T: "Chunk Hits"
    T-->>A: "Observation (Ranked Pages)"
    A->>C: "SSE data: {\"type\": \"observation\", ...}"
```
Sources: [rust/foundation-api/src/routes/agent/mod.rs:141-160](), [rust/foundation-api/src/routes/search.rs:154-184](), [rust/foundation-api/src/wiki/embed.rs:16-30]()

---

## Attached Functions Integration

Foundation relies on Chroma's "Attached Functions" to automate data pipelines during the compaction process.

*   **Revision History:** Attached to the `wiki` collection; it automatically archives every mutation into the `wiki_revisions` collection [rust/foundation-api/src/routes/init.rs:132-138]().
*   **Currents:** Attached to the `wiki` collection; it invokes the `http_currents` function to update the `currents` collection whenever wiki pages change [rust/foundation-api/src/routes/init.rs:139-145]().
*   **Ingest Pipeline:** Ingest sources (Notion, GDrive, etc.) are wired to the `wiki` collection via the `http_generate` function, which handles the transformation from raw source records to wiki chunks [rust/foundation-api/src/routes/init.rs:164-180](). The `function_batch_size` configuration parameter controls the maximum number of records sent to the generation endpoint in one request [rust/foundation-api/src/config.rs:93-96](). The `min_records_for_invocation` parameter determines how many new source-collection records accumulate before the attached function is invoked [rust/foundation-api/src/config.rs:98-100]().

Sources: [rust/foundation-api/src/routes/init.rs:132-145](), [rust/foundation-api/src/config.rs:71-76](), [rust/foundation-api/src/config.rs:93-96](), [rust/foundation-api/src/config.rs:98-100]()

## Configuration and Deployment

The service is configured via `FoundationApiConfig`, which flattens base server settings (port, telemetry) with foundation-specific settings like collection names and API URLs [rust/foundation-api/src/config.rs:12-26]().

Key configuration parameters:
| Parameter | Description |
| :--- | :--- |
| `database_name` | The target Foundation database (default: `FOUNDATION`) [rust/foundation-api/src/config.rs:32](). |
| `frontend_ingress_url` | Base URL of the Chroma frontend (FE) ingress that record-I/O routes proxy to. If unset, dependent routes are disabled [rust/foundation-api/src/config.rs:36-41](). |
| `deep_research_api_url` | Base URL of the external "context-1" deep-research API. If unset, the `subagent_search` route is disabled [rust/foundation-api/src/config.rs:101-103](). |
| `function_endpoint_url` | Modal endpoint the attached function POSTs to. Required, no default [rust/foundation-api/src/config.rs:88-91](). |
| `api_public_origin` | Public origin for this service as seen by browser-based clients. MCP resource metadata derives route URLs from this origin [rust/foundation-api/src/config.rs:105-107](). |
| `mcp_authorization_server_url` | Public dashboard-api issuer URL that hosts the OAuth authorization server metadata and token endpoints for the Foundation MCP resource [rust/foundation-api/src/config.rs:109-111](). |
| `foundation_ui_origin` | Public origin for wiki page redirect links. When unset, MCP results omit `url` [rust/foundation-api/src/config.rs:113-115](). |
| `max_source_ids_value_bytes` | Maximum combined UTF-8 byte length of source IDs in one page chunk's `source_ids` metadata value (default: 3 KiB) [rust/foundation-api/src/config.rs:45-48](). |

Sources: [rust/foundation-api/src/config.rs:26-108](), [rust/foundation-api/src/config.rs:32](), [rust/foundation-api/src/config.rs:36-41](), [rust/foundation-api/src/config.rs:101-103](), [rust/foundation-api/src/config.rs:88-91](), [rust/foundation-api/src/config.rs:105-107](), [rust/foundation-api/src/config.rs:109-111](), [rust/foundation-api/src/config.rs:113-115](), [rust/foundation-api/src/config.rs:45-48]()

---

# Page: Agent System and MCP Server

# Agent System and MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plans/foundation_agent_and_tools_d6d72ead.plan.md](plans/foundation_agent_and_tools_d6d72ead.plan.md)
- [plans/rust_agent_port_1bfabf45.plan.md](plans/rust_agent_port_1bfabf45.plan.md)
- [rust/agent/Cargo.toml](rust/agent/Cargo.toml)
- [rust/agent/src/agent.rs](rust/agent/src/agent.rs)
- [rust/agent/src/error.rs](rust/agent/src/error.rs)
- [rust/agent/src/inference/anthropic.rs](rust/agent/src/inference/anthropic.rs)
- [rust/agent/src/inference/mod.rs](rust/agent/src/inference/mod.rs)
- [rust/agent/src/lib.rs](rust/agent/src/lib.rs)
- [rust/agent/src/tool.rs](rust/agent/src/tool.rs)
- [rust/agent/src/trajectory/anthropic.rs](rust/agent/src/trajectory/anthropic.rs)
- [rust/agent/src/trajectory/mod.rs](rust/agent/src/trajectory/mod.rs)
- [rust/foundation-api/src/agent_tools/mod.rs](rust/foundation-api/src/agent_tools/mod.rs)
- [rust/foundation-api/src/agent_tools/search_tool.rs](rust/foundation-api/src/agent_tools/search_tool.rs)
- [rust/foundation-api/src/agent_tools/subagent_search_tool.rs](rust/foundation-api/src/agent_tools/subagent_search_tool.rs)
- [rust/foundation-api/src/routes/agent/events.rs](rust/foundation-api/src/routes/agent/events.rs)
- [rust/foundation-api/src/routes/agent/mod.rs](rust/foundation-api/src/routes/agent/mod.rs)
- [rust/foundation-api/src/routes/agent/tests/01_drive.rs](rust/foundation-api/src/routes/agent/tests/01_drive.rs)
- [rust/foundation-api/src/routes/agent/tests/02_live.rs](rust/foundation-api/src/routes/agent/tests/02_live.rs)
- [rust/foundation-api/src/routes/links.rs](rust/foundation-api/src/routes/links.rs)
- [rust/foundation-api/src/routes/mcp/server.rs](rust/foundation-api/src/routes/mcp/server.rs)
- [rust/foundation-api/src/routes/subagent_search/events.rs](rust/foundation-api/src/routes/subagent_search/events.rs)
- [rust/foundation-api/src/routes/subagent_search/mod.rs](rust/foundation-api/src/routes/subagent_search/mod.rs)
- [rust/foundation-api/src/routes/subagent_search/tests/00_unit.rs](rust/foundation-api/src/routes/subagent_search/tests/00_unit.rs)
- [rust/foundation-api/src/routes/subagent_search/tests/01_integration.rs](rust/foundation-api/src/routes/subagent_search/tests/01_integration.rs)
- [rust/foundation-api/src/routes/subagent_search/tests/02_live.rs](rust/foundation-api/src/routes/subagent_search/tests/02_live.rs)

</details>



The Agent System provides a provider-agnostic framework for autonomous research and knowledge base interaction. It is implemented primarily in the `chroma-agent` crate and integrated into the Foundation API to provide both a streaming REST agent loop and a Model Context Protocol (MCP) server.

## Agent Core Architecture

The `chroma-agent` crate implements a state-machine driver that manages the interaction between an LLM (inference model) and a set of tools. It is designed to be provider-agnostic, using a dispatch seam to handle different model wire formats.

### Key Components

| Component | Description | File |
| :--- | :--- | :--- |
| `Agent` | The state-machine driver that executes the loop: Observe -> Infer -> Act. | [rust/agent/src/agent.rs:19-25]() |
| `Tool` | A trait for defining typed tools with model-supplied and runtime parameters. | [rust/agent/src/tool.rs:1-15]() |
| `ToolSet` | A collection of `DynTool` objects used for tool discovery and schema generation. | [rust/agent/src/tool.rs:27-27]() |
| `Trajectory` | A record of the agent's history, including actions, observations, and reasoning. | [rust/agent/src/trajectory/mod.rs:1-10]() |
| `AgentInferenceModel` | Abstraction for LLM providers (e.g., Anthropic). | [rust/agent/src/inference/mod.rs:1-10]() |

### Agent Data Flow and Space Mapping

The following diagram illustrates how the Agent System bridges the **Natural Language Space** (User queries and LLM reasoning) to the **Code Entity Space** (Tool implementations and Chroma API calls).

**Diagram: Agent Execution Loop and Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Input (String)"]
        Reasoning["LLM Reasoning (Thinking Block)"]
        Response["Final Answer (Markdown)"]
    end

    subgraph "Agent Core (chroma-agent)"
        AgentLoop["Agent::run()"]
        Trajectory["Trajectory Record"]
        Model["AnthropicAgentInferenceModel"]
    end

    subgraph "Code Entity Space (Tools & API)"
        SearchTool["SearchTool::call()"]
        ReadPageTool["ReadPageTool::call()"]
        SubagentTool["SubagentSearchTool::call()"]
        ChromaAPI["ChromaHttpClient::search()"]
    end

    UserQuery --> AgentLoop
    AgentLoop --> Model
    Model --> Reasoning
    Reasoning --> Trajectory
    Trajectory --> AgentLoop
    AgentLoop -- "ToolCall" --> SearchTool
    AgentLoop -- "ToolCall" --> ReadPageTool
    AgentLoop -- "ToolCall" --> SubagentTool
    SearchTool --> ChromaAPI
    ReadPageTool --> ChromaAPI
    SubagentTool --> Response
    Response --> UserQuery
```
Sources: [rust/agent/src/lib.rs:1-32](), [rust/agent/src/agent.rs:19-25](), [rust/foundation-api/src/routes/agent/mod.rs:38-42]()

## Anthropic Inference Integration

The system primarily uses the Anthropic Messages API. It supports "thinking" blocks (interleaved reasoning) and tool-use blocks.

- **Thinking Budget**: The model is configured with a `thinking_budget` (default 6000 tokens) to allow for internal reasoning before tool calls [rust/agent/src/inference/anthropic.rs:129-131]().
- **Beta Features**: It uses the `interleaved-thinking-2025-05-14` beta header to support reasoning interleaved with tool usage [rust/agent/src/inference/anthropic.rs:24-30]().
- **Model Support**: Supports `claude-opus-4-5-20251101` and `claude-sonnet-4-5-20250929` snapshots [rust/agent/src/inference/anthropic.rs:79-84]().

Sources: [rust/agent/src/inference/anthropic.rs:1-152]()

## Foundation Tools

The Foundation API provides concrete tool implementations that the agent uses to interact with the wiki and external research APIs.

| Tool Name | Implementation | Description |
| :--- | :--- | :--- |
| `search` | `SearchTool` | Performs vector search (dense + sparse) across wiki chunks. |
| `read_page` | `ReadPageTool` | Reconstructs a full wiki page from its constituent chunks by slug. |
| `subagent_search` | `SubagentSearchTool` | Delegates complex queries to a "deep-research" subagent. |

### Page Reconstruction (`read_page`)
The `read_page` tool reassembles a page by fetching all chunks associated with a `slug` metadata field, ordering them by `chunk_id`, and joining the text. This is handled by the `run_read_page` function [rust/foundation-api/src/routes/read_page.rs:135-160]().

Sources: [rust/foundation-api/src/routes/read_page.rs:135-160](), [rust/foundation-api/src/agent_tools/mod.rs:1-17]()

## Subagent Search and Deep Research

The `subagent_search` tool interacts with an external deep-research API (context-1). This is used for broad, multi-part research questions that require iterative searching [rust/foundation-api/src/routes/subagent_search/mod.rs:1-13]().

- **Wire Protocol**: Communicates via SSE (Server-Sent Events) with the upstream service [rust/foundation-api/src/routes/subagent_search/mod.rs:18-21]().
- **Credential Forwarding**: Forwards the caller's `x-chroma-token` and tenant context to the subagent so it can search the same collection [rust/foundation-api/src/routes/subagent_search/mod.rs:58-63]().
- **Result Processing**: The `stream_subagent_search` function processes the SSE stream from the deep-research API, parsing `action`, `observation`, `usage`, `result`, `done`, and `error` events into `SubagentSearchEvent`s [rust/foundation-api/src/routes/subagent_search/mod.rs:166-171](). The `collect_subagent_search_final` function collects the final ranked documents and usage data [rust/foundation-api/src/routes/subagent_search/mod.rs:209-214]().

Sources: [rust/foundation-api/src/routes/subagent_search/mod.rs:1-82](), [rust/foundation-api/src/routes/subagent_search/events.rs:1-10](), [rust/foundation-api/src/routes/subagent_search/tests/01_integration.rs:57-78]()

## MCP Server Integration

The Foundation API hosts an MCP (Model Context Protocol) server, allowing external LLM clients (like Claude Desktop) to use the Foundation tools directly. The `FoundationMcpServer` struct handles these requests [rust/foundation-api/src/routes/mcp/server.rs:37-40]().

**Diagram: MCP Server Request Handling**
```mermaid
sequenceDiagram
    participant Client as MCP Client (e.g. Claude)
    participant Server as FoundationMcpServer
    participant Auth as whoami_and_authorize
    participant Tool as Tool Implementation

    Client->>Server: call_tool("search", {query: "..."})
    Server->>Auth: authorize_and_scorecard(ctx, "op")
    Auth-->>Server: Identity (Tenant, Headers, ScorecardGuard)
    Server->>Tool: call_search_tool(params, headers, tenant)
    Tool-->>Server: SearchHits
    Server-->>Client: CallToolResult (JSON)
```
Sources: [rust/foundation-api/src/routes/mcp/server.rs:36-76](), [rust/foundation-api/src/routes/mcp/server.rs:183-195]()

### MCP Tools
The MCP server exposes the same core functionality as the agent loop through standard MCP tool definitions:
- `search`: Implemented by `call_search_tool` [rust/foundation-api/src/routes/mcp/server.rs:167-172]().
- `read_page`: Implemented by `call_read_page_tool` [rust/foundation-api/src/routes/mcp/server.rs:175-181]().
- `subagent_search`: Implemented by `call_subagent_search_tool` [rust/foundation-api/src/routes/mcp/server.rs:104-107]().

Sources: [rust/foundation-api/src/routes/mcp/server.rs:103-200]()

## Trajectory Recording

Every agent run generates a `Trajectory`, which is a serializable record of the agent's steps.

- **Action**: Represents the agent's output (text or tool calls) [rust/agent/src/trajectory/mod.rs:30-30]().
- **Observation**: Represents the environment's response (tool results or user input) [rust/agent/src/trajectory/mod.rs:30-30]().
- **Finalization**: The Foundation API records these trajectories into a specialized Chroma collection for auditing and revision history [rust/foundation-api/src/trajectories/mod.rs:1-15]().

Sources: [rust/agent/src/trajectory/mod.rs:29-32](), [rust/foundation-api/src/trajectories/record_format.rs:16-20]()

---

# Page: Core Services

# Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [chromadb/test/property/test_add_mcmr.py](chromadb/test/property/test_add_mcmr.py)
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
- [rust/worker/chroma_config.yaml](rust/worker/chroma_config.yaml)
- [rust/worker/chroma_mcmr.yaml](rust/worker/chroma_mcmr.yaml)
- [rust/worker/chroma_mcmr2.yaml](rust/worker/chroma_mcmr2.yaml)
- [rust/worker/src/config.rs](rust/worker/src/config.rs)
- [rust/worker/src/lib.rs](rust/worker/src/lib.rs)
- [rust/worker/src/server.rs](rust/worker/src/server.rs)

</details>



This document describes the backend microservices that power ChromaDB's distributed architecture. These services handle metadata management, write-ahead logging, query execution, background compaction, and garbage collection. Each service can be deployed independently in distributed mode or run in-process for embedded deployments.

For client-side APIs and deployment configurations, see [Client Libraries](#2) and [Deployment](#8). For data structures and indexing details, see [Storage Layer](#7).

---

## Service Architecture Overview

ChromaDB's core services communicate via gRPC and coordinate through a metadata layer (SysDB) and a log service (WAL). The following diagram maps high-level service names to their primary code implementations:

```mermaid
graph TB
    subgraph "Core Services"
        SysDB["SysDB Service<br/>(Coordinator/Catalog)"]
        LogService["Log Service<br/>(WAL3 + gRPC)"]
        QueryService["Query Service<br/>(WorkerServer)"]
        CompactionService["Compaction Service<br/>(CompactionManager)"]
        GCService["Garbage Collection Service<br/>(GarbageCollector)"]
        WorkQueue["Work Queue Service<br/>(Async Tasks)"]
        FnConsumerService["FnConsumer Service<br/>(FnConsumer)"]
    end
    
    subgraph "Key Code Entities"
        SysDBEnum["SysDb<br/>rust/sysdb/src/sysdb.rs"]
        SqliteSysDb["SqliteSysDb<br/>rust/sysdb/src/sqlite.rs"]
        LogEnum["Log<br/>rust/log/src/lib.rs"]
        WorkerServerStruct["WorkerServer<br/>rust/worker/src/server.rs"]
        CompactionManagerStruct["CompactionManager<br/>rust/worker/src/compactor/compaction_manager.rs"]
        WorkQueueServiceConfig["WorkQueueServiceConfig<br/>rust/worker/src/config.rs"]
        FnConsumerServiceConfig["FnConsumerServiceConfig<br/>rust/worker/src/config.rs"]
    end
    
    SysDB --> SysDBEnum
    SysDBEnum --> SqliteSysDb
    LogService --> LogEnum
    QueryService --> WorkerServerStruct
    CompactionService --> CompactionManagerStruct
    WorkQueue --> WorkQueueServiceConfig
    FnConsumerService --> FnConsumerServiceConfig
    
    WorkerServerStruct -->|"gRPC"| SysDBEnum
    WorkerServerStruct -->|"gRPC"| LogEnum
    CompactionManagerStruct -->|"gRPC"| SysDBEnum
    CompactionManagerStruct -->|"gRPC"| LogEnum
    
    style SysDB fill:#ffe1e1
    style LogService fill:#e1ffe1
    style QueryService fill:#f0e1ff
    style CompactionService fill:#fff4e1
    style GCService fill:#e1f5ff
    style WorkQueue fill:#fff9c4
    style FnConsumerService fill:#d4edda
```

**Sources:** [rust/sysdb/src/sysdb.rs:101-108](), [rust/worker/src/server.rs:61-68](), [rust/worker/src/compactor/compaction_manager.rs:100-110](), [rust/worker/src/config.rs:20-48](), [rust/worker/src/config.rs:71-130]()

---

## Service Communication Flow

The following sequence diagram shows how services interact during a typical write-query-compact cycle:

```mermaid
sequenceDiagram
    participant Client
    participant Frontend["FrontendServer<br/>(rust/frontend/src/server.rs)"]
    participant SysDB["SysDb<br/>(rust/sysdb/src/sysdb.rs)"]
    participant LogSvc["Log<br/>(rust/log/src/lib.rs)"]
    participant QuerySvc["WorkerServer<br/>(rust/worker/src/server.rs)"]
    
    rect rgb(240, 240, 240)
        Note over Client,LogSvc: Write Path
        Client->>Frontend: POST /collections/{id}/add
        Frontend->>SysDB: get_collection(id)
        SysDB-->>Frontend: Collection metadata
        Frontend->>LogSvc: push_logs(records)
        LogSvc-->>Frontend: Success
        Frontend-->>Client: 201 Created
    end
    
    rect rgb(240, 240, 240)
        Note over Client,QuerySvc: Query Path
        Client->>Frontend: POST /collections/{id}/query
        Frontend->>SysDB: get_collection_with_segments(id)
        SysDB-->>Frontend: Collection + Segments
        Frontend->>QuerySvc: execute_knn(plan)
        QuerySvc->>LogSvc: pull_logs(offset)
        LogSvc-->>QuerySvc: LogRecords
        QuerySvc-->>Frontend: Results
        Frontend-->>Client: Query response
    end
```

**Sources:** [rust/frontend/src/server.rs:158-168](), [rust/frontend/src/impls/service_based_frontend.rs:7-21](), [rust/sysdb/src/sysdb.rs:244-250]()

---

## 5.1 System Database (SysDB)

### Purpose and Architecture
SysDB manages all system metadata including tenants, databases, collections, and segments. It provides a unified abstraction layer via the `SysDb` enum, allowing the system to switch between local and distributed implementations.

### Implementations
*   **SQLite SysDB**: Used for local and single-node deployments. It handles persistence via a local `chroma.sqlite3` file. [rust/sysdb/src/sysdb.rs:105]()
*   **gRPC SysDB**: Used in distributed deployments to communicate with a centralized Go-based coordinator or a Rust-native SysDB service. [rust/sysdb/src/sysdb.rs:104]()
*   **Test SysDB**: An in-memory mock implementation for integration testing. [rust/sysdb/src/test_sysdb.rs:48-50]()

For details on implementation specifics, see [System Database (SysDB)](#5.1).

**Sources:** [rust/sysdb/src/sysdb.rs:101-108](), [rust/sysdb/src/test_sysdb.rs:48-84]()

---

## 5.2 Log Service Architecture

### Purpose and Implementation
The Log Service provides a distributed write-ahead log (WAL) for operation records. It ensures that writes are durable and ordered before they are eventually compacted into permanent segments. The implementation uses `wal3` for managing log fragments and manifests, typically backed by S3 or local storage.

### Core Operations
*   **PushLogs**: Appends new records to the log. [rust/log/src/lib.rs:46]()
*   **PullLogs**: Retrieves records starting from a specific offset, used by Query and Compaction services. [rust/log/src/lib.rs:46]()
*   **Dirty Log Tracking**: Monitors which collections have uncompacted data to trigger background jobs.

For details, see [Log Service Architecture](#5.2).

**Sources:** [rust/log/src/lib.rs:46](), [rust/worker/chroma_config.yaml:38-47]()

---

## 5.3 Query Service

### Purpose and Architecture
The Query Service (implemented as `WorkerServer` [rust/worker/src/server.rs:61]()) is responsible for executing search and retrieval plans. It orchestrates the process of loading segments from storage, fetching recent uncompacted logs, and performing KNN or metadata filtering. The configuration for the Query Service is defined by `QueryServiceConfig` [rust/worker/src/config.rs:220-250]().

### Query Pipeline
1.  Receive `QueryRequest` via gRPC.
2.  Load collection segments (Vector, Metadata, etc.).
3.  Pull recent records from the `LogService`.
4.  Execute the `KnnBatch` or `Scan` operators. [rust/types/src/operators.rs:10-15]()
5.  Merge and project results for the client.

For details, see [Query Service](#5.3).

**Sources:** [rust/worker/src/server.rs:47-64](), [rust/types/src/operators.rs:10-15](), [rust/worker/src/config.rs:220-250]()

---

## 5.4 Compaction Service

### Purpose and Architecture
The Compaction Service manages the lifecycle of data by converting log-based records into optimized, read-only segments (like HNSW indexes or Arrow blockfiles). It ensures that the `LogService` doesn't grow indefinitely and that query performance remains high. The `CompactionServiceConfig` [rust/worker/src/config.rs:253-283]() defines its operational parameters.

### Compaction Workflow
*   **Scheduler**: Identifies collections needing compaction based on log size or time.
*   **Compaction Manager**: Orchestrates the pulling of logs and the rebuilding of segment files. [rust/worker/src/compactor/compaction_manager.rs:100-110]()
*   **Registration**: Atomically updates SysDB with new segment paths and log offsets.

For details, see [Compaction Service](#5.4).

**Sources:** [rust/worker/src/compactor/compaction_manager.rs:100-110](), [rust/worker/chroma_config.yaml:120-126](), [rust/worker/src/config.rs:253-283]()

---

## 5.5 Garbage Collection Service

### Purpose and Architecture
The Garbage Collector (GC) service is responsible for cleaning up orphaned data and old versions of collections. In Chroma's versioned architecture, compaction creates new files; the GC service reclaims storage by deleting files that are no longer referenced by any active collection version in SysDB.

For details, see [Garbage Collection Service](#5.5).

**Sources:** [rust/worker/chroma_config.yaml:225-231](), [rust/sysdb/src/sysdb.rs:25-29]()

---

## 5.6 Attached Functions and Work Queue

### Purpose and Architecture
Chroma supports "Attached Functions"—asynchronous tasks that run automatically on collection data, typically triggered during or after compaction. These are managed via a `WorkQueueService` [rust/worker/src/config.rs:20-48]() and executed by `FnConsumer` instances [rust/worker/src/config.rs:71-130]().

### Built-in Function Types
*   **Statistics**: Computes data distributions.
*   **Revision History**: Maintains record lineage.
*   **HTTP Generate/Currents**: Integrates with external APIs for data processing.
*   **Count to File**: Asynchronously exports record counts.

For details, see [Attached Functions and Work Queue](#5.6).

**Sources:** [rust/worker/src/config.rs:20-48](), [rust/worker/src/config.rs:71-130](), [rust/worker/chroma_config.yaml:187-191]()

---

# Page: System Database (SysDB)

# System Database (SysDB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/db/impl/grpc/client.py](chromadb/db/impl/grpc/client.py)
- [chromadb/db/impl/grpc/server.py](chromadb/db/impl/grpc/server.py)
- [chromadb/db/mixins/sysdb.py](chromadb/db/mixins/sysdb.py)
- [chromadb/db/system.py](chromadb/db/system.py)
- [chromadb/proto/convert.py](chromadb/proto/convert.py)
- [chromadb/test/distributed/test_task_api.py](chromadb/test/distributed/test_task_api.py)
- [chromadb/types.py](chromadb/types.py)
- [go/pkg/sysdb/coordinator/create_task_test.go](go/pkg/sysdb/coordinator/create_task_test.go)
- [go/pkg/sysdb/coordinator/list_attached_functions_test.go](go/pkg/sysdb/coordinator/list_attached_functions_test.go)
- [go/pkg/sysdb/coordinator/task.go](go/pkg/sysdb/coordinator/task.go)
- [go/pkg/sysdb/grpc/task_service.go](go/pkg/sysdb/grpc/task_service.go)
- [go/pkg/sysdb/metastore/db/dao/attached_function_test.go](go/pkg/sysdb/metastore/db/dao/attached_function_test.go)
- [go/pkg/sysdb/metastore/db/dao/task.go](go/pkg/sysdb/metastore/db/dao/task.go)
- [go/pkg/sysdb/metastore/db/dbmodel/mocks/IAttachedFunctionDb.go](go/pkg/sysdb/metastore/db/dbmodel/mocks/IAttachedFunctionDb.go)
- [go/pkg/sysdb/metastore/db/dbmodel/task.go](go/pkg/sysdb/metastore/db/dbmodel/task.go)
- [idl/chromadb/proto/coordinator.proto](idl/chromadb/proto/coordinator.proto)
- [rust/sysdb/src/sysdb.rs](rust/sysdb/src/sysdb.rs)
- [rust/sysdb/src/test_sysdb.rs](rust/sysdb/src/test_sysdb.rs)

</details>



The System Database (SysDB) is ChromaDB's metadata management layer responsible for storing and retrieving information about tenants, databases, collections, and segments. It maintains the catalog of all system entities, tracks collection versions, manages compaction state, and coordinates metadata updates across distributed deployments.

For information about the actual vector and document storage, see [Storage Layer](#7). For information about data operations on collections, see [Data Operations](#6).

## Architecture Overview

SysDB provides a unified abstraction layer with multiple backend implementations optimized for different deployment modes. The system separates the metadata management interface from its implementation, enabling seamless switching between local SQLite storage and distributed PostgreSQL storage.

### SysDB Abstraction Layer

The core abstraction is defined as an enum with three variants:

```mermaid
graph TB
    subgraph "SysDB Enum"
        SysDbEnum["SysDb enum<br/>(rust/sysdb/src/sysdb.rs)"]
        Grpc["Grpc(GrpcSysDb)<br/>Distributed Mode"]
        Sqlite["Sqlite(SqliteSysDb)<br/>Local Mode"]
        Test["Test(TestSysDb)<br/>Testing Mode"]
    end
    
    subgraph "Backend Implementations"
        SqliteDB["SqliteDb<br/>(chroma_sqlite::db)"]
        GoCoordinator["Go Coordinator<br/>(go/pkg/sysdb/coordinator)"]
        InMemory["In-Memory HashMap<br/>(Arc<Mutex<Inner>>)"]
    end
    
    subgraph "Clients"
        Frontend["Frontend Service"]
        CompactionSvc["Compaction Service"]
        GarbageCollector["Garbage Collector"]
        WorkQueueService["Work Queue Service"]
    end
    
    Frontend --> SysDbEnum
    CompactionSvc --> SysDbEnum
    GarbageCollector --> SysDbEnum
    WorkQueueService --> SysDbEnum
    
    SysDbEnum --> Grpc
    SysDbEnum --> Sqlite
    SysDbEnum --> Test
    
    Grpc --> GoCoordinator
    Sqlite --> SqliteDB
    Test --> InMemory
    
    GoCoordinator --> PostgreSQL[(PostgreSQL)]
    GoCoordinator --> S3Store["S3 Version Files"]
    SqliteDB --> SQLiteFile[(SQLite File)]
```

**Sources:** [rust/sysdb/src/sysdb.rs:101-109](), [rust/sysdb/src/sqlite.rs:50-54](), [rust/sysdb/src/test_sysdb.rs:48-50]()

### Implementation Selection

The choice of SysDB implementation depends on the deployment configuration:

| Deployment Mode | Implementation | Backend | Use Case |
|----------------|----------------|---------|----------|
| **Embedded** | `SqliteSysDb` | SQLite file | Local development, single-process |
| **Single-Node** | `SqliteSysDb` | SQLite file | Single server, no horizontal scaling |
| **Distributed** | `GrpcSysDb` | Go Coordinator + PostgreSQL | Multi-service Kubernetes deployment |
| **Testing** | `TestSysDb` | In-memory HashMap | Unit and integration tests |

**Sources:** [rust/sysdb/src/sysdb.rs:101-109](), [rust/python_bindings/src/bindings.rs:123-128]()

## Data Model

### Entity Hierarchy

SysDB manages a four-level hierarchy of entities:

```mermaid
graph TB
    Tenant["Tenant<br/>• name (primary key)<br/>• resource_name<br/>• last_compaction_time"]
    Database["Database<br/>• id (UUID)<br/>• name<br/>• tenant_id (FK)"]
    Collection["Collection<br/>• id (UUID)<br/>• name<br/>• configuration_json_str<br/>• schema_str<br/>• dimension<br/>• metadata<br/>• database_id (FK)<br/>• log_position<br/>• version<br/>• version_file_name<br/>• root_collection_id<br/>• lineage_file_name"]
    Segment["Segment<br/>• id (UUID)<br/>• type (HNSW/Record/Metadata)<br/>• scope (VECTOR/METADATA)<br/>• collection_id (FK)<br/>• file_paths"]
    AttachedFunction["AttachedFunction<br/>• id (UUID)<br/>• name<br/>• input_collection_id (FK)<br/>• output_collection_name<br/>• function_id<br/>• function_params<br/>• completion_offset"]
    
    Tenant -->|"1:N"| Database
    Database -->|"1:N"| Collection
    Collection -->|"1:N"| Segment
    Collection -->|"1:N"| AttachedFunction
    Collection -.->|"forked from"| Collection
```

**Sources:** [go/pkg/sysdb/metastore/db/dbmodel/collection.go:9-32](), [go/pkg/sysdb/coordinator/model/collection.go:9-22](), [rust/types/src/collection.rs:89-113](), [go/pkg/sysdb/metastore/db/dbmodel/task.go:9-32]()

### Collection Metadata Tables

Collections store both structured fields and flexible key-value metadata:

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `collections` | Core collection information | `id`, `name`, `database_id`, `dimension`, `version`, `log_position` |
| `collection_metadata` | Flexible metadata KV pairs | `collection_id`, `key`, `str_value`, `int_value`, `float_value`, `bool_value` |

**Sources:** [go/pkg/sysdb/metastore/db/dbmodel/collection.go:9-32](), [go/pkg/sysdb/coordinator/table_catalog.go:361-369]()

### Version Management Fields

Collections track compaction history and versioning:

| Field | Type | Purpose |
|-------|------|---------|
| `version` | `int32` | Current version number (incremented on compaction) |
| `version_file_name` | `string` | S3 path to version history file |
| `log_position` | `int64` | Offset in write-ahead log |
| `root_collection_id` | `string` | Parent collection ID (for forks) |
| `lineage_file_name` | `string` | S3 path to fork lineage file |
| `total_records_post_compaction` | `uint64` | Record count after last compaction |
| `size_bytes_post_compaction` | `uint64` | Size in bytes after last compaction |
| `last_compaction_time_secs` | `uint64` | Unix timestamp of last compaction |

**Sources:** [go/pkg/sysdb/metastore/db/dbmodel/collection.go:21-28](), [rust/types/src/collection.rs:97-108]()

### Attached Function Fields

Attached functions, which are automated tasks that run on collection data, are also managed by SysDB.

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `UUID` | Unique identifier for the attached function |
| `name` | `string` | User-defined name for the function |
| `input_collection_id` | `string` | ID of the collection the function operates on |
| `output_collection_name` | `string` | Name of the collection where results are stored |
| `function_id` | `UUID` | Identifier for the specific function implementation (e.g., `RECORD_COUNTER_FUNCTION`) |
| `function_params` | `JSONB` | Parameters for the function |
| `completion_offset` | `int64` | The log position up to which the function has processed data |
| `is_ready` | `bool` | Indicates if the function is ready to be invoked |
| `heap_entry_pending` | `bool` | Flag indicating if the function needs to be added to the work queue heap |
| `failure_count` | `int32` | Number of consecutive failures for the function |

**Sources:** [go/pkg/sysdb/metastore/db/dbmodel/task.go:9-32](), [go/pkg/sysdb/metastore/db/dao/task.go:69-89]()

## SQLite Implementation

The `SqliteSysDb` implementation provides local metadata storage for embedded and single-node deployments. For details, see [SQLite SysDB Implementation](#5.1.1).

### Core Structure

```mermaid
graph LR
    subgraph "SqliteSysDb"
        SqliteSysDbStruct["SqliteSysDb<br/>(rust/sysdb/src/sqlite.rs)"]
        SqliteDb["SqliteDb<br/>(chroma_sqlite::db)"]
        LogConfig["log_topic_namespace<br/>log_tenant"]
    end
    
    subgraph "SQLite Tables"
        TenantsTable["tenants"]
        DatabasesTable["databases"]
        CollectionsTable["collections"]
        CollectionMetadataTable["collection_metadata"]
        SegmentsTable["segments"]
        SegmentMetadataTable["segment_metadata"]
        AttachedFunctionsTable["attached_functions"]
    end
    
    SqliteSysDbStruct --> SqliteDb
    SqliteSysDbStruct --> LogConfig
    
    SqliteDb --> TenantsTable
    SqliteDb --> DatabasesTable
    SqliteDb --> CollectionsTable
    SqliteDb --> CollectionMetadataTable
    SqliteDb --> SegmentsTable
    SqliteDb --> SegmentMetadataTable
    SqliteDb --> AttachedFunctionsTable
```

**Sources:** [rust/sysdb/src/sqlite.rs:50-64](), [rust/sqlite/src/db.rs:8-28]()

## Go Coordinator and PostgreSQL Implementation

The distributed implementation consists of three layers: gRPC service, Coordinator logic, and data access layer (DAO) backed by PostgreSQL. For details, see [Go Coordinator and PostgreSQL Implementation](#5.1.2).

### Architecture Layers

```mermaid
graph TB
    subgraph "gRPC Service Layer"
        GrpcServer["Server<br/>(go/pkg/sysdb/grpc)"]
        CreateCollectionRPC["CreateCollection()"]
        GetCollectionsRPC["GetCollections()"]
        AttachFunctionRPC["AttachFunction()"]
        DetachFunctionRPC["DetachFunction()"]
        GetAttachedFunctionsRPC["GetAttachedFunctions()"]
    end
    
    subgraph "Coordinator Layer"
        Coordinator["Coordinator<br/>(go/pkg/sysdb/coordinator)"]
        Catalog["Catalog<br/>(table_catalog.go)"]
    end
    
    subgraph "DAO Layer"
        MetaDomain["IMetaDomain"]
        CollectionDb["ICollectionDb"]
        DatabaseDb["IDatabaseDb"]
        AttachedFunctionDb["IAttachedFunctionDb"]
    end
    
    subgraph "Storage"
        GORM["GORM ORM"]
        PostgreSQL[(PostgreSQL)]
        S3["S3 Version Files"]
    end
    
    GrpcServer --> Coordinator
    Coordinator --> Catalog
    Catalog --> MetaDomain
    MetaDomain --> CollectionDb
    MetaDomain --> DatabaseDb
    MetaDomain --> AttachedFunctionDb
    CollectionDb --> GORM
    DatabaseDb --> GORM
    AttachedFunctionDb --> GORM
    GORM --> PostgreSQL
    Catalog --> S3
```

**Sources:** [go/pkg/sysdb/coordinator/coordinator.go:20-29](), [go/pkg/sysdb/coordinator/table_catalog.go:31-45](), [go/pkg/sysdb/grpc/collection_service.go:60-135](), [go/pkg/sysdb/grpc/task_service.go:15-150]()

## Rust SysDB and Spanner Backend

In multi-region or high-scale deployments, Chroma utilizes a native Rust SysDB implementation (the `rust-sysdb` crate) which supports backends like Google Spanner. For details, see [Rust SysDB and Spanner Backend](#5.1.3).

## Key Operations

### Flush Compaction State

Compaction services update collection state after successful compaction by writing version files to S3 and updating SysDB records.

**Sources:** [go/pkg/sysdb/coordinator/table_catalog.go:1082-1204](), [rust/sysdb/src/sysdb.rs:44-45]()

### Fork Collection

Collection forking creates a new collection that shares history with a source, setting the `root_collection_id` and generating a `lineage_file_name`.

**Sources:** [go/pkg/sysdb/coordinator/table_catalog.go:1264-1378](), [rust/sysdb/src/sysdb.rs:111-120]()

### Attached Function Management

SysDB handles the lifecycle of attached functions, including creation, retrieval, updates, and deletion. This involves managing the `AttachedFunction` entities and their state, such as `completion_offset` and `failure_count`.

**Sources:** [go/pkg/sysdb/coordinator/task.go:33-88](), [go/pkg/sysdb/metastore/db/dao/task.go:27-166](), [chromadb/test/distributed/test_task_api.py:168-205]()

## Integration Points

### Frontend Service Integration

The Frontend service uses SysDB for all metadata operations, including collection management and segment lookup.

**Sources:** [rust/frontend/src/impls/service_based_frontend.rs:133-137](), [rust/frontend/src/server.rs:148-155]()

### Garbage Collector Integration

The GC service uses SysDB to identify collections with old versions for storage reclamation. It also identifies attached functions that are marked for garbage collection.

**Sources:** [go/pkg/sysdb/metastore/db/dao/collection.go:97-144](), [rust/sysdb/src/sysdb.rs:489-504](), [go/pkg/sysdb/metastore/db/dbmodel/task.go:61-61]()

### Work Queue Service Integration

The Work Queue Service interacts with SysDB to manage the state of attached functions, including updating their `completion_offset`, `heap_entry_pending` status, and `failure_count`.

**Sources:** [go/pkg/sysdb/metastore/db/dao/task.go:69-166](), [go/pkg/sysdb/grpc/task_service.go:152-171]()

---

# Page: SQLite SysDB Implementation

# SQLite SysDB Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/rust_single_node_integration_test_config.yaml](bin/rust_single_node_integration_test_config.yaml)
- [chromadb/api/rust.py](chromadb/api/rust.py)
- [chromadb/db/mixins/embeddings_queue.py](chromadb/db/mixins/embeddings_queue.py)
- [chromadb/ingest/__init__.py](chromadb/ingest/__init__.py)
- [chromadb/logservice/logservice.py](chromadb/logservice/logservice.py)
- [chromadb/segment/__init__.py](chromadb/segment/__init__.py)
- [chromadb/segment/impl/manager/distributed.py](chromadb/segment/impl/manager/distributed.py)
- [chromadb/segment/impl/manager/local.py](chromadb/segment/impl/manager/local.py)
- [chromadb/segment/impl/metadata/sqlite.py](chromadb/segment/impl/metadata/sqlite.py)
- [chromadb/segment/impl/vector/batch.py](chromadb/segment/impl/vector/batch.py)
- [chromadb/segment/impl/vector/brute_force_index.py](chromadb/segment/impl/vector/brute_force_index.py)
- [chromadb/segment/impl/vector/local_hnsw.py](chromadb/segment/impl/vector/local_hnsw.py)
- [chromadb/segment/impl/vector/local_persistent_hnsw.py](chromadb/segment/impl/vector/local_persistent_hnsw.py)
- [chromadb/test/property/test_filtering.py](chromadb/test/property/test_filtering.py)
- [go/pkg/sysdb/grpc/proto_model_convert.go](go/pkg/sysdb/grpc/proto_model_convert.go)
- [idl/chromadb/proto/chroma.proto](idl/chromadb/proto/chroma.proto)
- [rust/frontend/sample_configs/single_node_full.yaml](rust/frontend/sample_configs/single_node_full.yaml)
- [rust/frontend/src/executor/local.rs](rust/frontend/src/executor/local.rs)
- [rust/frontend/src/impls/in_memory_frontend.rs](rust/frontend/src/impls/in_memory_frontend.rs)
- [rust/frontend/src/impls/service_based_frontend.rs](rust/frontend/src/impls/service_based_frontend.rs)
- [rust/frontend/src/server.rs](rust/frontend/src/server.rs)
- [rust/frontend/tests/proptest_helpers/arbitrary.rs](rust/frontend/tests/proptest_helpers/arbitrary.rs)
- [rust/log/src/local_compaction_manager.rs](rust/log/src/local_compaction_manager.rs)
- [rust/log/src/sqlite_log.rs](rust/log/src/sqlite_log.rs)
- [rust/python_bindings/src/bindings.rs](rust/python_bindings/src/bindings.rs)
- [rust/sqlite/Cargo.toml](rust/sqlite/Cargo.toml)
- [rust/sqlite/src/config.rs](rust/sqlite/src/config.rs)
- [rust/sqlite/src/db.rs](rust/sqlite/src/db.rs)
- [rust/sysdb/src/sqlite.rs](rust/sysdb/src/sqlite.rs)
- [rust/types/src/api_types.rs](rust/types/src/api_types.rs)
- [rust/types/src/collection.rs](rust/types/src/collection.rs)

</details>



This document describes the SQLite-based implementation of ChromaDB's System Database (SysDB), which stores metadata about tenants, databases, collections, and segments. The SQLite implementation is designed for embedded, local, and single-node deployments where a lightweight, file-based or in-memory database is appropriate.

**Scope:** This page covers the `SqliteSysDb` implementation class, its configuration, data model, and operations. For information about the overall SysDB abstraction and role in the system, see [5.1](). For the distributed PostgreSQL-based implementation, see [5.1.2]().

---

## Architecture Overview

### SysDb Abstraction Layer

ChromaDB uses a `SysDB` abstraction to provide a unified interface for different metadata storage backends. In Python, this is defined as an abstract base class `SysDB` [chromadb/db/system.py:13-13](), while in Rust it is typically handled via a `SysDb` enum or trait implementations. The SQLite implementation is primarily provided by `SqlSysDB` in Python [chromadb/db/mixins/sysdb.py:53-53]() and `SqliteSysDb` in Rust [rust/sysdb/src/sqlite.rs:43-54]().

**SysDb Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        Tenant["Tenant"]
        Database["Database"]
        Collection["Collection"]
        Segment["Segment"]
    end

    subgraph "Code Entity Space (Python)"
        PyTenant["chromadb.types.Tenant"]
        PyDatabase["chromadb.types.Database"]
        PyCollection["chromadb.types.Collection"]
        PySegment["chromadb.types.Segment"]
        SqlSysDB["chromadb.db.mixins.sysdb.SqlSysDB"]
    end

    subgraph "Code Entity Space (Rust)"
        RSSysDB["chroma_sysdb::sqlite::SqliteSysDb"]
        RSLog["chroma_log::sqlite_log::SqliteLog"]
        RSMetadata["chromadb.segment.impl.metadata.sqlite.SqliteMetadataSegment"]
    end

    Tenant --- PyTenant
    Database --- PyDatabase
    Collection --- PyCollection
    Segment --- PySegment

    PyCollection --- RSSysDB
    PySegment --- RSMetadata
    SqlSysDB --- RSSysDB
    SqlSysDB --- RSLog
```
Sources: [chromadb/types.py:70-74](), [chromadb/db/mixins/sysdb.py:53-53](), [rust/sysdb/src/sqlite.rs:43-54](), [rust/log/src/sqlite_log.rs:152-158](), [chromadb/segment/impl/metadata/sqlite.py:43-52]()

### SqliteSysDb Structure

The SQLite SysDB implementation leverages a shared connection pool managed by `SqliteDb` [rust/sqlite/src/db.rs:19-22](). This component handles migrations and provides the underlying `SqlitePool` for executing queries.

**SQLite Data Flow**

```mermaid
graph LR
    subgraph "Request Handling"
        API["FastAPI / Rust Frontend"]
        Exec["LocalExecutor"]
    end

    subgraph "SysDB Implementation"
        SqlSysDB["SqliteSysDb (Rust)"]
        SqliteLog["SqliteLog (Rust)"]
        MetaReader["SqliteMetadataSegment (Python)"]
    end

    subgraph "Storage"
        DB["SqliteDb [rust/sqlite/src/db.rs]"]
        File[".sqlite file / :memory:"]
    end

    API --> Exec
    Exec --> SqlSysDB
    Exec --> SqliteLog
    Exec --> MetaReader
    SqlSysDB --> DB
    SqliteLog --> DB
    MetaReader --> DB
    DB --> File
```
Sources: [rust/sqlite/src/db.rs:19-34](), [rust/frontend/src/executor/local.rs:35-46](), [rust/sysdb/src/sqlite.rs:43-54](), [rust/log/src/sqlite_log.rs:152-169](), [chromadb/segment/impl/metadata/sqlite.py:43-52]()

---

## Configuration

### Configuration Types

The SQLite SysDB is configured through the `SqliteDBConfig` [rust/sqlite/src/config.rs:1-10](). Key parameters include:
- `url`: The connection string. If `None`, it defaults to an in-memory database.
- `migration_mode`: Determines if migrations should be applied automatically (`Apply`) or just verified (`Validate`).
- `hash_type`: The algorithm used to verify migration integrity (MD5 or SHA256).

Sources: [rust/sqlite/src/db.rs:1-6](), [rust/sqlite/src/config.rs:1-10]()

### Initialization and Migrations

Upon startup, the `SqliteDb` component runs migrations defined in `MIGRATION_DIRS` [rust/sqlite/src/db.rs:63-63](). It maintains a `migrations` table to track applied versions and hashes [rust/sqlite/src/db.rs:173-182]().

**Migration Flow:**
1. `initialize_migrations_table()`: Creates the tracking table if it doesn't exist [rust/sqlite/src/db.rs:172-183]().
2. `apply_all_migration()`: Reads migration files from disk, compares them with the database state, and applies unapplied scripts in a transaction [rust/sqlite/src/db.rs:61-76]().

Sources: [rust/sqlite/src/db.rs:61-76](), [rust/sqlite/src/db.rs:172-183]()

---

## Data Model

### Database Schema

The SQLite implementation stores system metadata across several core tables. Unlike the distributed version which uses PostgreSQL, the SQLite version is often used in "Persistent" or "Ephemeral" modes where all metadata and logs reside in a single file.

| Table | Purpose | Code Reference |
|-------|---------|----------------|
| `tenants` | Root organizational unit | [rust/sysdb/src/sqlite.rs:210-210]() |
| `databases` | Logical grouping of collections | [rust/sysdb/src/sqlite.rs:74-75]() |
| `collections` | Vector and metadata storage units | [rust/sysdb/src/sqlite.rs:260-260]() |
| `segments` | Physical storage definitions (HNSW, Metadata, etc.) | [rust/sysdb/src/sqlite.rs:400-400]() |
| `max_seq_id` | Tracks the last applied log record per segment | [chromadb/segment/impl/vector/local_persistent_hnsw.py:155-170]() |

Sources: [rust/sysdb/src/sqlite.rs:74-75](), [rust/sysdb/src/sqlite.rs:210-210](), [rust/sysdb/src/sqlite.rs:260-260](), [rust/sysdb/src/sqlite.rs:400-400](), [chromadb/segment/impl/vector/local_persistent_hnsw.py:155-170]()

---

## Core Operations

### Tenant and Database Management

`SqliteSysDb` implements the standard management interface.
- **Create Database**: Inserts into the `databases` table, linking it to a `tenant_id` [rust/sysdb/src/sqlite.rs:73-87]().
- **Delete Database**: Performs a manual cascade delete (since foreign keys are often disabled by default in SQLite configurations) to remove collections and associated metadata [rust/sysdb/src/sqlite.rs:117-170]().

Sources: [rust/sysdb/src/sqlite.rs:73-87](), [rust/sysdb/src/sqlite.rs:117-170]()

### Collection and Segment Operations

Collections are the primary unit of search. In SQLite mode, the `Collection` object includes a `configuration_json` field for storing HNSW and other index parameters [rust/types/src/collection.rs:108-108]().

Segments represent the physical manifestation of a collection. A typical collection has:
- A **Vector Segment** (e.g., `PersistentLocalHnswSegment`) [chromadb/segment/impl/vector/local_persistent_hnsw.py:116-116]().
- A **Metadata Segment** (e.g., `SqliteMetadataSegment`) [chromadb/segment/impl/metadata/sqlite.py:43-52]().

Sources: [rust/types/src/collection.rs:108-108](), [chromadb/segment/impl/vector/local_persistent_hnsw.py:116-116](), [chromadb/segment/impl/metadata/sqlite.py:43-52]()

### Log and Backfill Coordination

In local/single-node mode, the `LocalExecutor` manages the synchronization between the write-ahead log (stored in SQLite) and the localized segments.

**Backfill Process:**
When a query (Count, Get, or KNN) is executed, the system first ensures the segments are up-to-date by calling `try_backfill_collection` [rust/frontend/src/impls/service_based_frontend.rs:290-300]().
1. The `LocalCompactionManager` pulls logs from the `SqliteLog` [rust/log/src/local_compaction_manager.rs:183-185]().
2. It compares the log's `seq_id` with the segment's `max_seq_id` [rust/log/src/local_compaction_manager.rs:156-179]().
3. It applies missing `LogRecord` entries to the segments [rust/log/src/local_compaction_manager.rs:81-102]().

Sources: [rust/frontend/src/impls/service_based_frontend.rs:290-300](), [rust/log/src/local_compaction_manager.rs:127-155]()

---

## Implementation Details: Rust vs Python

ChromaDB uses a hybrid approach for SQLite SysDB:
- **Python (`SqliteMetadataSegment`)**: Primarily handles metadata filtering and retrieval for segments using `pypika` query building [chromadb/segment/impl/metadata/sqlite.py:151-159]().
- **Rust (`SqliteSysDb` / `SqliteLog`)**: Handles core SysDB operations (tenants, databases, collections, segments) and log management, including pushing and pulling log records [rust/sysdb/src/sqlite.rs:73-87](), [rust/log/src/sqlite_log.rs:198-203]().

### Log Storage in SQLite

The `SqliteLog` component manages the `embeddings_queue` table (or similar topic-based tables). It supports:
- `push_logs`: Appending new operation records [rust/log/src/sqlite_log.rs:47-66]().
- `read`: Pulling logs for a specific collection from a given offset [rust/log/src/sqlite_log.rs:198-203]().

Sources: [rust/log/src/sqlite_log.rs:152-187](), [rust/log/src/sqlite_log.rs:47-66](), [rust/log/src/sqlite_log.rs:198-203]()

---

## Transaction Management

The SQLite implementation uses standard SQL transactions to ensure atomicity. In Python, this is managed via the `tx()` context manager [chromadb/db/impl/sqlite.py:101-101](). In Rust, `SqliteDb` provides methods to execute migrations and queries within the connection pool [rust/sqlite/src/db.rs:101-125]().

**Reset Logic:**
The `reset()` function in `SqliteDb` drops all tables and re-initializes migrations, effectively wiping the system state [rust/sqlite/src/db.rs:40-57]().

Sources: [rust/sqlite/src/db.rs:40-57](), [chromadb/db/impl/sqlite.py:101-101]()

---

# Page: Go Coordinator and PostgreSQL Implementation

# Go Coordinator and PostgreSQL Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/telemetry/opentelemetry/grpc.py](chromadb/telemetry/opentelemetry/grpc.py)
- [go/Makefile](go/Makefile)
- [go/README.md](go/README.md)
- [go/cmd/coordinator/cmd.go](go/cmd/coordinator/cmd.go)
- [go/go.mod](go/go.mod)
- [go/go.sum](go/go.sum)
- [go/pkg/grpcutils/config.go](go/pkg/grpcutils/config.go)
- [go/pkg/grpcutils/service.go](go/pkg/grpcutils/service.go)
- [go/pkg/sysdb/coordinator/coordinator.go](go/pkg/sysdb/coordinator/coordinator.go)
- [go/pkg/sysdb/coordinator/coordinator_test.go](go/pkg/sysdb/coordinator/coordinator_test.go)
- [go/pkg/sysdb/coordinator/model/collection.go](go/pkg/sysdb/coordinator/model/collection.go)
- [go/pkg/sysdb/coordinator/model/segment.go](go/pkg/sysdb/coordinator/model/segment.go)
- [go/pkg/sysdb/coordinator/model_db_convert.go](go/pkg/sysdb/coordinator/model_db_convert.go)
- [go/pkg/sysdb/coordinator/table_catalog.go](go/pkg/sysdb/coordinator/table_catalog.go)
- [go/pkg/sysdb/coordinator/table_catalog_test.go](go/pkg/sysdb/coordinator/table_catalog_test.go)
- [go/pkg/sysdb/grpc/collection_service.go](go/pkg/sysdb/grpc/collection_service.go)
- [go/pkg/sysdb/grpc/collection_service_test.go](go/pkg/sysdb/grpc/collection_service_test.go)
- [go/pkg/sysdb/grpc/segment_service.go](go/pkg/sysdb/grpc/segment_service.go)
- [go/pkg/sysdb/grpc/server.go](go/pkg/sysdb/grpc/server.go)
- [go/pkg/sysdb/metastore/db/dao/collection.go](go/pkg/sysdb/metastore/db/dao/collection.go)
- [go/pkg/sysdb/metastore/db/dao/collection_test.go](go/pkg/sysdb/metastore/db/dao/collection_test.go)
- [go/pkg/sysdb/metastore/db/dao/common.go](go/pkg/sysdb/metastore/db/dao/common.go)
- [go/pkg/sysdb/metastore/db/dao/segment_test.go](go/pkg/sysdb/metastore/db/dao/segment_test.go)
- [go/pkg/sysdb/metastore/db/dao/test_utils.go](go/pkg/sysdb/metastore/db/dao/test_utils.go)
- [go/pkg/sysdb/metastore/db/dbcore/core.go](go/pkg/sysdb/metastore/db/dbcore/core.go)
- [go/pkg/sysdb/metastore/db/dbmodel/collection.go](go/pkg/sysdb/metastore/db/dbmodel/collection.go)
- [go/pkg/sysdb/metastore/db/dbmodel/mocks/ICollectionDb.go](go/pkg/sysdb/metastore/db/dbmodel/mocks/ICollectionDb.go)
- [go/pkg/sysdb/metastore/s3/impl.go](go/pkg/sysdb/metastore/s3/impl.go)
- [go/shared/otel/main.go](go/shared/otel/main.go)
- [idl/chromadb/proto/garbage_collector.proto](idl/chromadb/proto/garbage_collector.proto)

</details>



This document describes the Go-based coordinator implementation of ChromaDB's System Database (SysDB), which provides metadata management for single-region and distributed deployments. For information about the SQLite-based SysDB implementation, see [SQLite SysDB Implementation](5.1.1). For general SysDB concepts and interfaces, see [System Database (SysDB)](5.1).

## Purpose and Scope

The Go Coordinator is the **primary production implementation** of ChromaDB's metadata layer, managing:

- **Tenants and Databases**: Multi-tenant isolation and database namespacing.
- **Collections and Segments**: Collection metadata, schema, and segment organization.
- **Collection Versioning**: Version files, lineage tracking for forks, and GC metadata.
- **Compaction Coordination**: Log position tracking and segment file path registration.

The coordinator uses **GORM** as an ORM layer and supports multiple database backends, primarily **PostgreSQL** for production. It also integrates with **S3** for version file persistence and supports a **Heap Service** for log service assignment.

Sources: [go/pkg/sysdb/coordinator/coordinator.go:21-29](), [go/pkg/sysdb/coordinator/table_catalog.go:30-45](), [idl/chromadb/proto/coordinator.proto:11-138]()

## Architecture Overview

### System Architecture

The Go Coordinator sits between the API frontend (Python/Rust) and the underlying metadata storage (PostgreSQL and S3).

```mermaid
graph TB
    subgraph "Client Layer"
        Frontend["Frontend Service<br/>(Rust/FastAPI)"]
        Compaction["Compaction Service"]
        Worker["Query Worker"]
    end
    
    subgraph "Go Coordinator (sysdb service)"
        GrpcServer["gRPC Server<br/>(grpc/server.go)"]
        Coord["Coordinator<br/>(coordinator.go)"]
        Catalog["Table Catalog<br/>(table_catalog.go)"]
        Heap["Heap Client<br/>(heap_client.go)"]
    end
    
    subgraph "Storage Layer"
        Postgres[("PostgreSQL<br/>(SysDB Metadata)")]
        S3Store[("S3 / MinIO<br/>(Version Files)")]
    end
    
    Frontend -->|"gRPC"| GrpcServer
    Compaction -->|"gRPC"| GrpcServer
    Worker -->|"gRPC"| GrpcServer
    
    GrpcServer --> Coord
    Coord --> Catalog
    Coord --> Heap
    
    Catalog --> Postgres
    Catalog --> S3Store
```
Sources: [go/pkg/sysdb/coordinator/coordinator.go:24-29](), [go/pkg/sysdb/grpc/server.go:22-35](), [go/pkg/sysdb/coordinator/table_catalog.go:31-36]()

### Code Entity Mapping

This diagram maps system components to specific Go classes and interfaces.

```mermaid
graph LR
    subgraph "Logic Layer"
        ICoord["Coordinator struct"]
        ICatalog["Catalog struct"]
    end

    subgraph "Data Access Layer (DAO)"
        ICollDb["ICollectionDb interface"]
        ISegDb["ISegmentDb interface"]
        ITenantDb["ITenantDb interface"]
        IDbDb["IDatabaseDb interface"]
        ICollMetaDb["ICollectionMetadataDb interface"]
        ISegMetaDb["ISegmentMetadataDb interface"]
    end

    subgraph "Persistence"
        GORM["gorm.DB"]
        S3Int["S3MetaStoreInterface"]
    end

    ICoord["Coordinator"] -->|"uses"| ICatalog["Catalog"]
    ICatalog["Catalog"] -->|"uses"| ICollDb["ICollectionDb"]
    ICatalog["Catalog"] -->|"uses"| ISegDb["ISegmentDb"]
    ICatalog["Catalog"] -->|"uses"| ITenantDb["ITenantDb"]
    ICatalog["Catalog"] -->|"uses"| IDbDb["IDatabaseDb"]
    ICatalog["Catalog"] -->|"uses"| ICollMetaDb["ICollectionMetadataDb"]
    ICatalog["Catalog"] -->|"uses"| ISegMetaDb["ISegmentMetadataDb"]
    ICatalog["Catalog"] -->|"uses"| S3Int["S3MetaStoreInterface"]

    ICollDb["ICollectionDb"] -->|"implemented by"| GORM["gorm.DB"]
    ISegDb["ISegmentDb"] -->|"implemented by"| GORM["gorm.DB"]
    ITenantDb["ITenantDb"] -->|"implemented by"| GORM["gorm.DB"]
    IDbDb["IDatabaseDb"] -->|"implemented by"| GORM["gorm.DB"]
    ICollMetaDb["ICollectionMetadataDb"] -->|"implemented by"| GORM["gorm.DB"]
    ISegMetaDb["ISegmentMetadataDb"] -->|"implemented by"| GORM["gorm.DB"]
    S3Int["S3MetaStoreInterface"] -->|"implemented by"| S3MetaStore["S3MetaStore"]
```
Sources: [go/pkg/sysdb/coordinator/coordinator.go:24-29](), [go/pkg/sysdb/coordinator/table_catalog.go:31-36](), [go/pkg/sysdb/metastore/db/dbmodel/collection.go:56-81](), [go/pkg/sysdb/metastore/s3/impl.go:92-99]()

## Core Components

### Coordinator Struct
The `Coordinator` is the top-level entry point, managing the lifecycle of the catalog and optional heap client for log service discovery.

**Key Responsibilities:**
- Initializing the `Catalog` with database transactions and S3 storage [go/pkg/sysdb/coordinator/coordinator.go:54-56]().
- Managing the `HeapClient` for log service assignment if enabled [go/pkg/sysdb/coordinator/coordinator.go:59-80]().
- Providing high-level wrappers for Database, Tenant, and Collection operations [go/pkg/sysdb/coordinator/coordinator.go:89-181]().

Sources: [go/pkg/sysdb/coordinator/coordinator.go:24-29](), [go/pkg/sysdb/coordinator/coordinator.go:47-83]()

### Table Catalog
The `Catalog` implementation (`table_catalog.go`) contains the core business logic, orchestrating database transactions across multiple DAOs.

**Key Logic:**
- **State Reset**: `ResetState` wipes metadata and initializes default tenant/database [go/pkg/sysdb/coordinator/table_catalog.go:47-103]().
- **Atomic Creation**: `CreateCollectionAndSegments` ensures that a collection and its initial segments are created within a single database transaction [go/pkg/sysdb/coordinator/table_catalog.go:1074-1213]().
- **Soft Deletion**: Implements logic to mark collections as deleted before final cleanup [go/pkg/sysdb/coordinator/table_catalog.go:189-217]().

Sources: [go/pkg/sysdb/coordinator/table_catalog.go:31-45](), [go/pkg/sysdb/coordinator/coordinator.go:47-83]()

## PostgreSQL Implementation (DAOs)

The system uses GORM-based DAOs to interact with PostgreSQL. The `dbmodel` package defines the Go structs that map to database tables, and the `dao` package provides the data access objects.

### Collection DAO
The `collectionDb` struct ([go/pkg/sysdb/metastore/db/dao/collection.go:20-23]()) handles complex queries for collection discovery and metadata retrieval. It implements the `dbmodel.ICollectionDb` interface [go/pkg/sysdb/metastore/db/dbmodel/collection.go:56-81]().

| Function | Description |
|----------|-------------|
| `GetCollections` | Retrieves collections by ID, name, tenant, and database, with options for soft-deleted items [go/pkg/sysdb/metastore/db/dao/collection.go:64-72](). |
| `GetCollectionByResourceName` | Finds a collection using the unique resource name assigned to a tenant, database, and collection name [go/pkg/sysdb/metastore/db/dao/collection.go:74-95](). |
| `ListCollectionsToGc` | Identifies collections eligible for version garbage collection based on `cutoffTimeSecs` and `minVersionsIfAlive`. It groups by fork "trees" to ensure proper GC of related collections [go/pkg/sysdb/metastore/db/dao/collection.go:97-144](). |
| `UpdateLogPositionVersionTotalRecordsAndLogicalSize` | Updates a collection's log position, version, total records, and size after compaction [go/pkg/sysdb/metastore/db/dao/collection.go:509-530](). |
| `UpdateLogPositionAndVersionInfo` | Performs an optimistic update of collection metadata, ensuring the version hasn't changed since the read [go/pkg/sysdb/metastore/db/dao/collection.go:532-574](). |
| `LockCollectionRow` | Acquires a row-level lock on a collection to prevent concurrent modifications [go/pkg/sysdb/metastore/db/dao/collection.go:600-607](). |

### Segment DAO
Segments are sub-units of collections (e.g., vector index, metadata store). The `segmentDb` manages their file paths and scopes.
- **File Paths**: Segments track their physical location in storage via a `map[string][]string` [go/pkg/sysdb/grpc/collection_service.go:96-100]().
- **Scopes**: Defines whether a segment is for vector search, metadata, or record storage [idl/chromadb/proto/coordinator.proto:97-102]().

Sources: [go/pkg/sysdb/metastore/db/dao/collection.go:20-25](), [go/pkg/sysdb/metastore/db/dbmodel/collection.go:56-81](), [go/pkg/sysdb/grpc/collection_service.go:96-100]()

## gRPC Service Interface

The coordinator implements the `SysDB` gRPC service defined in `coordinator.proto`. The `grpc/server.go` file defines the `Server` struct which embeds `coordinatorpb.UnimplementedSysDBServer` and handles incoming gRPC requests.

### Key RPC Methods

- **Collection Management**:
    - `CreateCollection`: Handles `get_or_create` logic and segment initialization. It converts the protobuf request to internal models and calls the `Coordinator`'s `CreateCollectionAndSegments` method [go/pkg/sysdb/grpc/collection_service.go:60-135]().
    - `GetCollection`: Retrieves a collection by ID or name, converting the result from the `Coordinator` to a protobuf response [go/pkg/sysdb/grpc/collection_service.go:137-162]().
    - `GetCollections`: Retrieves multiple collections based on various filters [go/pkg/sysdb/grpc/collection_service.go:164-207]().
    - `CheckCollections`: Returns log positions and deletion status for a list of IDs [idl/chromadb/proto/coordinator.proto:229-236]().
- **Compaction & Maintenance**:
    - `FlushCollectionCompaction`: Updates SysDB after a compaction job completes, including new file paths and log positions [idl/chromadb/proto/coordinator.proto:310-321]().
    - `ResetState`: Resets the entire system to a clean state (primarily used in testing) [go/pkg/sysdb/grpc/collection_service.go:20-29]().

### Data Flow: CreateCollection

```mermaid
sequenceDiagram
    participant Client
    participant GrpcServer as "grpc.Server"
    participant Coordinator as "coordinator.Coordinator"
    participant Catalog as "coordinator.Catalog"
    participant MetaDomain as "dbmodel.IMetaDomain"
    participant CollectionDb as "dbmodel.ICollectionDb"
    participant CollectionMetadataDb as "dbmodel.ICollectionMetadataDb"
    participant SegmentDb as "dbmodel.ISegmentDb"
    participant SegmentMetadataDb as "dbmodel.ISegmentMetadataDb"
    participant TxImpl as "dbmodel.ITransaction"
    participant Postgres as "PostgreSQL (GORM)"

    Client->>GrpcServer: CreateCollection(req *coordinatorpb.CreateCollectionRequest)
    GrpcServer->>Coordinator: CreateCollectionAndSegments(ctx, createCollectionModel, createSegmentsModel)
    Coordinator->>Catalog: CreateCollectionAndSegments(ctx, createCollectionModel, createSegmentsModel, ts)
    Catalog->>TxImpl: Transaction(ctx, func(txCtx context.Context) error)
    activate TxImpl
    TxImpl->>Postgres: BEGIN TRANSACTION
    Catalog->>MetaDomain: CollectionDb(txCtx)
    MetaDomain->>CollectionDb: Insert(dbCollection)
    CollectionDb->>Postgres: INSERT INTO collections (...)
    Catalog->>MetaDomain: CollectionMetadataDb(txCtx)
    MetaDomain->>CollectionMetadataDb: Insert(dbCollectionMetadata)
    CollectionMetadataDb->>Postgres: INSERT INTO collection_metadata (...)
    Catalog->>MetaDomain: SegmentDb(txCtx)
    MetaDomain->>SegmentDb: Insert(dbSegment)
    SegmentDb->>Postgres: INSERT INTO segments (...)
    Catalog->>MetaDomain: SegmentMetadataDb(txCtx)
    MetaDomain->>SegmentMetadataDb: Insert(dbSegmentMetadata)
    SegmentMetadataDb->>Postgres: INSERT INTO segment_metadata (...)
    TxImpl->>Postgres: COMMIT TRANSACTION
    deactivate TxImpl
    Catalog-->>Coordinator: (collection, created, err)
    Coordinator-->>GrpcServer: (collection, created, err)
    GrpcServer-->>Client: CreateCollectionResponse
```
Sources: [go/pkg/sysdb/grpc/collection_service.go:60-135](), [go/pkg/sysdb/coordinator/table_catalog.go:1074-1213](), [go/pkg/sysdb/metastore/db/dbmodel/collection.go:56-81](), [go/pkg/sysdb/metastore/db/dbmodel/mocks/ICollectionDb.go:1-10](), [go/pkg/sysdb/coordinator/table_catalog_test.go:27-70]()

## Collection Versioning and GC

The Go implementation includes support for tracking collection versions, specifically for forking and garbage collection.

- **Forking**: Collections can be forked, creating a lineage. The `Catalog` tracks the `root_collection_id` and `lineage_file_name` to manage these relationships [go/pkg/sysdb/metastore/db/dbmodel/collection.go:23-24](), [go/pkg/sysdb/coordinator/table_catalog.go:1214-1432]().
- **Garbage Collection**: The system tracks `oldest_version_ts` and `num_versions`. The `ListCollectionsToGc` query groups by fork "trees" to identify candidates for deletion [go/pkg/sysdb/metastore/db/dao/collection.go:97-144](). The `CollectionToGc` model [go/pkg/sysdb/coordinator/model/collection.go:34-41]() is used to represent collections eligible for GC.
- **Version Files**: When `versionFileEnabled` is true (configured via `CoordinatorConfig.VersionFileEnabled` [go/pkg/sysdb/coordinator/coordinator.go:37]()), collection state is also persisted as version files in S3 via `S3MetaStore` [go/pkg/sysdb/coordinator/table_catalog.go:34-36](). The `S3MetaStore` provides methods like `GetVersionFile` and `PutVersionFile` to interact with these files [go/pkg/sysdb/metastore/s3/impl.go:95-96]().

Sources: [go/pkg/sysdb/metastore/db/dbmodel/collection.go:9-32](), [go/pkg/sysdb/metastore/db/dao/collection.go:97-144](), [go/pkg/sysdb/coordinator/table_catalog.go:1214-1432](), [go/pkg/sysdb/coordinator/model/collection.go:34-41](), [go/pkg/sysdb/coordinator/coordinator.go:37](), [go/pkg/sysdb/metastore/s3/impl.go:95-96]()

---

# Page: Rust SysDB and Spanner Backend

# Rust SysDB and Spanner Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [k8s/distributed-chroma/templates/rust-sysdb-service.yaml](k8s/distributed-chroma/templates/rust-sysdb-service.yaml)
- [rust/rust-sysdb/Cargo.toml](rust/rust-sysdb/Cargo.toml)
- [rust/rust-sysdb/src/backend.rs](rust/rust-sysdb/src/backend.rs)
- [rust/rust-sysdb/src/config.rs](rust/rust-sysdb/src/config.rs)
- [rust/rust-sysdb/src/lib.rs](rust/rust-sysdb/src/lib.rs)
- [rust/rust-sysdb/src/server.rs](rust/rust-sysdb/src/server.rs)
- [rust/rust-sysdb/src/spanner.rs](rust/rust-sysdb/src/spanner.rs)
- [rust/rust-sysdb/src/types.rs](rust/rust-sysdb/src/types.rs)
- [rust/spanner-migrations/Cargo.toml](rust/spanner-migrations/Cargo.toml)
- [rust/spanner-migrations/migrations/0012-insert_default_tenant.spanner.sql](rust/spanner-migrations/migrations/0012-insert_default_tenant.spanner.sql)
- [rust/spanner-migrations/migrations/0013-insert_default_database.spanner.sql](rust/spanner-migrations/migrations/0013-insert_default_database.spanner.sql)
- [rust/spanner-migrations/migrations/0014-create-databases-list-index.spanner.sql](rust/spanner-migrations/migrations/0014-create-databases-list-index.spanner.sql)
- [rust/spanner-migrations/migrations/0015-add_tenant_to_compaction_cursors.spanner.sql](rust/spanner-migrations/migrations/0015-add_tenant_to_compaction_cursors.spanner.sql)
- [rust/spanner-migrations/migrations/0016-add_database_id_to_compaction_cursors.spanner.sql](rust/spanner-migrations/migrations/0016-add_database_id_to_compaction_cursors.spanner.sql)
- [rust/spanner-migrations/migrations/0017-create_sysdb_cdc_change_stream.spanner.sql](rust/spanner-migrations/migrations/0017-create_sysdb_cdc_change_stream.spanner.sql)
- [rust/spanner-migrations/migrations/0018-add_is_deleted_to_compaction_cursors.spanner.sql](rust/spanner-migrations/migrations/0018-add_is_deleted_to_compaction_cursors.spanner.sql)
- [rust/spanner-migrations/migrations/migrations.sum](rust/spanner-migrations/migrations/migrations.sum)
- [rust/spanner-migrations/src/bootstrap.rs](rust/spanner-migrations/src/bootstrap.rs)
- [rust/spanner-migrations/src/config.rs](rust/spanner-migrations/src/config.rs)
- [rust/spanner-migrations/src/main.rs](rust/spanner-migrations/src/main.rs)
- [rust/spanner-migrations/src/migrations.rs](rust/spanner-migrations/src/migrations.rs)
- [rust/spanner-migrations/src/runner.rs](rust/spanner-migrations/src/runner.rs)

</details>



The Rust-native System Database (`rust-sysdb`) is a high-performance implementation of Chroma's metadata management layer. It is designed to support multi-cloud, multi-region (MCMR) deployments using Google Cloud Spanner as its primary distributed backend. It provides a gRPC interface that mirrors the SysDB requirements of the coordinator and frontend services.

## Architecture Overview

The `rust-sysdb` crate is structured to decouple the gRPC service layer from the underlying storage implementation. It uses an "Assignable/Runnable" pattern to route requests to the appropriate backend based on the data's topology.

### Data Flow and Entity Mapping

The following diagram illustrates how a gRPC request is transformed into a Spanner operation.

**Diagram: Request to Spanner Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["gRPC Request"]
        B["Request Routing"]
        C["Database Operation"]
    end

    subgraph "Code Entity Space"
        A1["SysDbServer (server.rs)"]
        B1["Assignable Trait (backend.rs)"]
        B2["BackendFactory (backend.rs)"]
        C1["SpannerBackend (spanner.rs)"]
        C2["google-cloud-spanner Client"]
    end

    A1 -- "calls assign()" --> B1
    B1 -- "queries" --> B2
    B2 -- "returns" --> C1
    C1 -- "executes Statement" --> C2
```
**Sources:** [rust/rust-sysdb/src/server.rs:63-120](), [rust/rust-sysdb/src/backend.rs:5-61](), [rust/rust-sysdb/src/spanner.rs:108-152]()

## Spanner Backend Implementation

The `SpannerBackend` struct in `rust/rust-sysdb/src/spanner.rs` is the core implementation of the SysDB interface for Google Cloud Spanner. It manages connection pools, region-aware reads/writes, and transaction lifecycle.

### Key Components
- **Client Management**: Wraps `google_cloud_spanner::client::Client` and configures session pools and channels [rust/rust-sysdb/src/spanner.rs:108-119](). The `to_session_config` and `to_channel_config` functions convert internal configuration types to the `google-cloud-spanner` library's `SessionConfig` and `ChannelConfig` respectively [rust/rust-sysdb/src/spanner.rs:39-56]().
- **Multi-Region Awareness**: The backend tracks all `regions` in its topology for multi-region writes and a `local_region` for optimized local reads [rust/rust-sysdb/src/spanner.rs:113-116]().
- **Transaction Handling**: Uses `read_write_transaction` for atomic operations, such as checking for existing tenants before insertion [rust/rust-sysdb/src/spanner.rs:165-180]().

### CRUD Operations
The backend implements standard metadata operations, converting protobuf types to internal types defined in `rust/rust-sysdb/src/types.rs` before processing.
- **Tenant Operations**: `create_tenant`, `get_tenants`, `set_tenant_resource_name` [rust/rust-sysdb/src/spanner.rs:158-200]().
- **Database Operations**: `create_database`, `get_database`, `list_databases` [rust/rust-sysdb/src/spanner.rs:202-250]().
- **Collection Operations**: `create_collection`, `get_collections`, `update_collection`, and `finish_collection_deletion` [rust/rust-sysdb/src/spanner.rs:252-350]().

**Sources:** [rust/rust-sysdb/src/spanner.rs:108-152](), [rust/rust-sysdb/src/spanner.rs:165-180](), [rust/rust-sysdb/src/spanner.rs:39-56](), [rust/rust-sysdb/src/types.rs:90-195]()

## gRPC Server and Service Layer

The `SysdbService` implements the `SysDb` trait defined in Chroma's protobuf definitions. It acts as the entry point for all system metadata requests.

| Component | Responsibility | File Reference |
| :--- | :--- | :--- |
| `SysdbService` | Manages the gRPC server lifecycle and backend factory. | [rust/rust-sysdb/src/server.rs:63-77]() |
| `SysDbServer` | Tonic-generated wrapper for the SysDB gRPC service. | [rust/rust-sysdb/src/server.rs:15]() |
| `BackendFactory` | Holds a mapping of `TopologyName` to `SpannerBackend` instances. | [rust/rust-sysdb/src/backend.rs:88-91]() |
| `Assignable` | Trait implemented by request types to determine which backend to use. | [rust/rust-sysdb/src/backend.rs:18-21]() |

### Service Lifecycle
The service initializes by loading a `RootConfig`, setting up OpenTelemetry tracing, and starting the gRPC server on the configured port (default `50051`) [rust/rust-sysdb/src/lib.rs:15-35](). It handles `SIGTERM` and `SIGINT` signals to gracefully close backend connections [rust/rust-sysdb/src/server.rs:103-115](). The `SysdbService` is configured using the `Configurable` trait, allowing it to be instantiated from a `RootConfig` [rust/rust-sysdb/src/server.rs:140-152]().

**Sources:** [rust/rust-sysdb/src/server.rs:63-120](), [rust/rust-sysdb/src/lib.rs:15-35](), [rust/rust-sysdb/src/config.rs:26-58](), [rust/rust-sysdb/src/server.rs:140-152]()

## Schema Migrations

The `spanner-migrations` crate manages the evolution of the Spanner schema. It uses a versioned approach with checksum validation to ensure consistency across distributed environments.

**Diagram: Migration Execution Logic**
```mermaid
graph LR
    subgraph "Migration Management"
        M1["MigrationRunner (runner.rs)"]
        M2["MigrationDir (migrations.rs)"]
        M3["SQL Files (migrations/*.sql)"]
    end

    subgraph "Spanner State"
        S1["migrations table"]
        S2["System Tables (tenants, etc)"]
    end

    M1 -- "reads" --> M3
    M1 -- "validates checksum" --> S1
    M1 -- "executes DDL" --> S2
    M1 -- "updates version" --> S1
```

### Migration Process
1. **Source Discovery**: Migrations are embedded in the binary using `rust-embed` and discovered via `MigrationDir` [rust/spanner-migrations/src/migrations.rs:12]().
2. **Checksum Validation**: Each migration has a SHA256 hash stored in `migrations.sum`. The runner validates that applied migrations match the source hashes [rust/spanner-migrations/migrations/migrations.sum:1-23]().
3. **Execution**: The `MigrationRunner` applies unapplied SQL files in sequence using the Spanner Admin API (`UpdateDatabaseDdlRequest`) [rust/spanner-migrations/src/runner.rs:146-182]().
4. **Legacy Hash Migration**: A mechanism exists to remap legacy migration hashes to the new rolling hash format for backwards compatibility [rust/spanner-migrations/src/runner.rs:68-75](). This is run as part of `apply_all_migrations` [rust/spanner-migrations/src/runner.rs:175-178]().

**Sources:** [rust/spanner-migrations/src/runner.rs:29-35](), [rust/spanner-migrations/src/runner.rs:146-182](), [rust/spanner-migrations/migrations/migrations.sum:1-23](), [rust/spanner-migrations/src/runner.rs:68-75](), [rust/spanner-migrations/src/runner.rs:175-178]()

## Multi-Region Deployment

In a distributed Kubernetes environment, the `rust-sysdb-service` is deployed as a `Deployment` with a corresponding `Service` [k8s/distributed-chroma/templates/rust-sysdb-service.yaml:21-102]().

### Configuration
The service is configured via a `config.yaml` injected through a `ConfigMap`. This configuration defines the `regions_and_topologies`, which maps cloud regions to specific Spanner instances [rust/rust-sysdb/src/config.rs:35-37](). The `CONFIG_PATH` environment variable points to this mounted configuration file [k8s/distributed-chroma/templates/rust-sysdb-service.yaml:69-71]().

### Health Checks
The service implements the gRPC Health Checking Protocol. Kubernetes readiness probes target the `chroma.SysDB` service on port `50051` [k8s/distributed-chroma/templates/rust-sysdb-service.yaml:50-55]().

**Sources:** [k8s/distributed-chroma/templates/rust-sysdb-service.yaml:1-102](), [rust/rust-sysdb/src/config.rs:26-37](), [k8s/distributed-chroma/templates/rust-sysdb-service.yaml:69-71]()

---

# Page: Log Service Architecture

# Log Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/rust_single_node_integration_test_config.yaml](bin/rust_single_node_integration_test_config.yaml)
- [chromadb/test/property/test_fork.py](chromadb/test/property/test_fork.py)
- [idl/chromadb/proto/logservice.proto](idl/chromadb/proto/logservice.proto)
- [rust/config/Cargo.toml](rust/config/Cargo.toml)
- [rust/config/src/lib.rs](rust/config/src/lib.rs)
- [rust/config/src/spanner.rs](rust/config/src/spanner.rs)
- [rust/frontend/sample_configs/single_node_full.yaml](rust/frontend/sample_configs/single_node_full.yaml)
- [rust/log-service/proptest-regressions/lib.txt](rust/log-service/proptest-regressions/lib.txt)
- [rust/log-service/src/lib.rs](rust/log-service/src/lib.rs)
- [rust/log-service/src/scrub.rs](rust/log-service/src/scrub.rs)
- [rust/log/src/grpc_log.rs](rust/log/src/grpc_log.rs)
- [rust/log/src/local_compaction_manager.rs](rust/log/src/local_compaction_manager.rs)
- [rust/log/src/log.rs](rust/log/src/log.rs)
- [rust/log/src/sqlite_log.rs](rust/log/src/sqlite_log.rs)
- [rust/spanner-migrations/src/lib.rs](rust/spanner-migrations/src/lib.rs)
- [rust/sqlite/Cargo.toml](rust/sqlite/Cargo.toml)
- [rust/sqlite/src/config.rs](rust/sqlite/src/config.rs)
- [rust/sqlite/src/db.rs](rust/sqlite/src/db.rs)
- [rust/wal3/README.md](rust/wal3/README.md)
- [rust/wal3/src/bin/wal3-construct-garbage-from-manifest.rs](rust/wal3/src/bin/wal3-construct-garbage-from-manifest.rs)
- [rust/wal3/src/copy.rs](rust/wal3/src/copy.rs)
- [rust/wal3/src/cursors.rs](rust/wal3/src/cursors.rs)
- [rust/wal3/src/gc.rs](rust/wal3/src/gc.rs)
- [rust/wal3/src/interfaces/batch_manager.rs](rust/wal3/src/interfaces/batch_manager.rs)
- [rust/wal3/src/interfaces/mod.rs](rust/wal3/src/interfaces/mod.rs)
- [rust/wal3/src/interfaces/repl/fragment_manager.rs](rust/wal3/src/interfaces/repl/fragment_manager.rs)
- [rust/wal3/src/interfaces/repl/manifest_manager.rs](rust/wal3/src/interfaces/repl/manifest_manager.rs)
- [rust/wal3/src/interfaces/repl/mod.rs](rust/wal3/src/interfaces/repl/mod.rs)
- [rust/wal3/src/interfaces/s3/fragment_puller.rs](rust/wal3/src/interfaces/s3/fragment_puller.rs)
- [rust/wal3/src/interfaces/s3/manifest_manager.rs](rust/wal3/src/interfaces/s3/manifest_manager.rs)
- [rust/wal3/src/interfaces/s3/mod.rs](rust/wal3/src/interfaces/s3/mod.rs)
- [rust/wal3/src/lib.rs](rust/wal3/src/lib.rs)
- [rust/wal3/src/manifest.rs](rust/wal3/src/manifest.rs)
- [rust/wal3/src/reader.rs](rust/wal3/src/reader.rs)
- [rust/wal3/src/writer.rs](rust/wal3/src/writer.rs)
- [rust/wal3/tests/common.rs](rust/wal3/tests/common.rs)
- [rust/wal3/tests/mocks.rs](rust/wal3/tests/mocks.rs)

</details>



## Purpose and Scope

The Log Service provides a distributed, durable write-ahead log (WAL) for ChromaDB's write operations. It acts as the single source of truth for all uncompacted data. The service is responsible for:

- Accepting and persisting write operations (embeddings, documents, metadata).
- Serving reads of uncompacted log records for the query and compaction paths.
- Tracking which collections need compaction via a "dirty log" mechanism.
- Supporting collection forking and multi-region replication via the **WAL3** library.
- Applying backpressure when logs grow too large and require compaction.

**Sources:** [rust/log-service/src/lib.rs:26-37](), [idl/chromadb/proto/logservice.proto:248-265]()

---

## System Components Overview

The Log Service architecture consists of a gRPC server that wraps the `wal3` library, which handles the actual persistence to object storage or replicated backends.

```mermaid
graph TB
    subgraph "Client Layer"
        LogEnum["Log enum<br/>(Sqlite/Grpc/InMemory)"]
        GrpcLog["GrpcLog<br/>Client Implementation"]
    end
    
    subgraph "Log Service Instance"
        LogServer["LogService<br/>gRPC Service Implementation"]
        StateHashTable["StateHashTable<br/>(LogKey, LogStub)"]
        DirtyLogWriter["Dirty Log Writer<br/>(per-instance WAL)"]
    end
    
    subgraph "WAL3 Library"
        LogWriter["LogWriter"]
        LogReader["LogReader"]
        ManifestManager["ManifestManager<br/>(S3 or Spanner)"]
    end
    
    subgraph "Storage Layer"
        S3Backend["S3/Object Storage<br/>(Fragments & Manifests)"]
        Spanner["Google Spanner<br/>(Manifest Metadata)"]
    end
    
    LogEnum --> GrpcLog
    GrpcLog -->|"gRPC calls"| LogServer
    LogServer --> StateHashTable
    LogServer --> DirtyLogWriter
    StateHashTable --> LogWriter
    LogServer --> LogReader
    LogWriter --> ManifestManager
    LogReader --> ManifestManager
    ManifestManager --> S3Backend
    ManifestManager --> Spanner
    
    style LogServer fill:#f9f9f9
    style StateHashTable fill:#f9f9f9
    style DirtyLogWriter fill:#f9f9f9
```

**Key Entities:**

| Entity | Path | Purpose |
|-----------|------|---------|
| `LogService` | [rust/log-service/src/lib.rs:34-35]() | The main gRPC service implementation handling RPC requests. |
| `LogWriter` | [rust/wal3/src/writer.rs:71-84]() | Core WAL3 component for appending records and managing fragment lifecycle. |
| `LogReader` | [rust/wal3/src/reader.rs:151-161]() | Core WAL3 component for scanning manifests and reading fragment data. |
| `StateHashTable` | [rust/log-service/src/state_hash_table.rs:1-1]() | Manages the lifecycle of active `LogWriter` instances to prevent resource leaks. |
| `DirtyMarker` | [chroma_types::DirtyMarker]() | Record type written to the local dirty log to track uncompacted data. |

**Sources:** [rust/log-service/src/lib.rs:1-100](), [rust/wal3/src/writer.rs:71-84](), [rust/wal3/src/reader.rs:151-161](), [rust/log-service/src/state_hash_table.rs:1-1]()

---

## WAL3 Implementation

The Log Service uses the `wal3` library to implement a durable, distributed write-ahead log. Data is stored in **Fragments** (Parquet files in object storage) described by **Manifests**.

### Fragments and Manifests

- **Fragment:** A contiguous range of log records stored as a Parquet file. It is identified by a `FragmentIdentifier` (either a sequence number or a UUID) [rust/wal3/src/lib.rs:18]().
- **Manifest:** A metadata record that transitively names every file in object storage belonging to the log [rust/wal3/src/manifest.rs:1-6](). It tracks the `enumeration_offset` (next write position) and `collected` (compaction progress) [rust/wal3/src/interfaces/repl/manifest_manager.rs:86-112]().

### Replicated vs. S3-Only Backends

The service supports two primary deployment modes via `FactoryCreationContext`:

1.  **S3-Only:** Uses `create_s3_factories()` [rust/wal3/src/lib.rs:33-36](). The manifest is a JSON file stored in S3.
2.  **Replicated (Multi-Region):** Uses `create_repl_factories()` [rust/wal3/src/lib.rs:29-32](). Manifests are stored in **Google Spanner** for strong consistency and atomic updates across regions [rust/wal3/src/interfaces/repl/manifest_manager.rs:24-39]().

**Sources:** [rust/log-service/src/lib.rs:215-235](), [rust/wal3/src/manifest.rs:1-6](), [rust/wal3/src/interfaces/repl/manifest_manager.rs:24-39](), [rust/wal3/src/lib.rs:18]()

---

## gRPC Service Interface

The `LogService` gRPC interface defines the contract between the frontend/compaction services and the log storage.

### Core RPC Methods

| Method | Request Type | Description |
|--------|--------------|-------------|
| `PushLogs` | `PushLogsRequest` | Appends records. Supports `PushLogsCondition` for optimistic concurrency [idl/chromadb/proto/logservice.proto:15-23](). |
| `PullLogs` | `PullLogsRequest` | Reads a batch of records starting from a specific offset [idl/chromadb/proto/logservice.proto:60-68](). |
| `ScoutLogs` | `ScoutLogsRequest` | Returns the `first_uninserted_record_offset` and `first_uncompacted_record_offset` [idl/chromadb/proto/logservice.proto:44-58](). |
| `ScoutLogFragments`| `ScoutLogFragmentsRequest`| Returns fragment pointers (S3 paths) for a log window, used by high-performance readers [idl/chromadb/proto/logservice.proto:234-246](). |
| `GetAllCollectionInfoToCompact` | `GetAllCollectionInfoToCompactRequest` | Scans dirty logs to find collections exceeding `min_compaction_size` [idl/chromadb/proto/logservice.proto:104-112](). |

**Sources:** [idl/chromadb/proto/logservice.proto:248-265](), [rust/log-service/src/lib.rs:26-37]()

---

## Dirty Log Tracking

To avoid expensive global scans of all collection manifests, the Log Service uses a **Dirty Log**.

### The Dirty Log Flow

```mermaid
sequenceDiagram
    participant LW as "LogWriter (WAL3)"
    participant LS as "LogService"
    participant D as "Dirty Log File (S3)"
    participant C as "Compaction Service"

    LW->>LS: mark_dirty(log_position, num_records)
    LS->>D: Write DirtyMarker (collection_id, log_position)
    C->>LS: GetAllCollectionInfoToCompact()
    LS->>D: Read all Dirty Log Files
    LS->>LS: Coalesce DirtyMarkers per collection
    LS-->>C: List of collections needing compaction
```

1.  **Write:** When `LogWriter` successfully appends a fragment, it calls `mark_dirty()` [rust/wal3/src/writer.rs:58-60]().
2.  **Persistence:** The `MarkDirty` implementation for `LogService` writes a `DirtyMarker` to a local, per-instance log file in S3 [rust/log-service/src/lib.rs:1015-1058](). The path for this dirty log is generated using `dirty_log_path_from_hostname` [chroma_types::dirty_log_path_from_hostname]().
3.  **Rollup:** The `GetAllCollectionInfoToCompact` RPC triggers a "rollup" process. It reads the dirty log files from all known hostnames in the cluster [rust/log-service/src/lib.rs:829-957]().
4.  **Coalescing:** The `RollupPerCollection` struct aggregates these markers to determine the total uncompacted record count and the oldest uncompacted timestamp for each collection [rust/log-service/src/lib.rs:1376-1450]().

**Sources:** [rust/log-service/src/lib.rs:1015-1058](), [rust/log-service/src/lib.rs:829-957](), [rust/wal3/src/writer.rs:58-60](), [chroma_types::dirty_log_path_from_hostname]()

---

## Conditional Writes and Concurrency

The Log Service supports optimistic concurrency control via `PushLogsCondition`.

```mermaid
sequenceDiagram
    participant C as Client
    participant S as LogService
    participant W as LogWriter (WAL3)
    participant M as ManifestManager (Spanner)

    C->>S: PushLogs(records, condition)
    Note over S: condition.observed_log_offset = 100
    S->>S: create_conditional_write_request()
    S->>W: append(records, options)
    W->>M: assign_timestamp()
    M->>M: Spanner Transaction
    Note over M: Check if enumeration_offset == 100
    alt Offset Matches
        M-->>W: Success (New Offset)
        W-->>S: Success
        S-->>C: PushLogsResponse(OK)
    else Offset Changed (Conflict)
        M-->>W: Error (LogContentionRetry)
        W-->>S: Error
        S-->>C: gRPC Aborted (Conflict)
    end
```

**Implementation Details:**
- `create_conditional_write_request` validates that the observed offset is non-negative and normalizes read/write IDs [rust/log-service/src/lib.rs:143-171]().
- Conflicts result in a `tonic::Code::Aborted` with the message `CONDITIONAL_WRITE_CONFLICT_MESSAGE` [rust/log-service/src/lib.rs:12]().

**Sources:** [rust/log-service/src/lib.rs:143-171](), [rust/log-service/src/lib.rs:12]()

---

## Lifecycle Management (StateHashTable)

To manage memory and handle thousands of collections, `LogService` uses a `StateHashTable` to cache open `LogWriter` instances.

```mermaid
sequenceDiagram
    participant R as Request
    participant SHT as StateHashTable
    participant LW as LogWriter
    participant AL as ActiveLog
    participant BT as Background Task

    R->>SHT: acquire(collection_id)
    alt LogWriter exists in cache
        SHT-->>R: Return existing LogWriter
        SHT->>AL: Update collect_after timestamp
    else LogWriter not in cache
        SHT->>LW: Create new LogWriter
        SHT->>AL: Add new ActiveLog entry
        SHT-->>R: Return new LogWriter
    end
    loop Periodically
        BT->>AL: Check collect_after timestamps
        alt collect_after < now
            BT->>SHT: Remove ActiveLog entry
            SHT->>LW: Drop LogWriter (resource reclamation)
        end
    end
```

- **Acquisition:** When a request arrives for a `collection_id`, the server calls `state_hash_table.acquire()` [rust/log-service/src/lib.rs:1255-1256]().
- **ActiveLog:** The `ActiveLog` struct tracks the `LogWriter` and an `collect_after` timestamp [rust/log-service/src/lib.rs:476-488]().
- **Idle Timeout:** A background task monitors the `ActiveLog`. If no activity occurs for a configured duration (default 60s), the `LogWriter` is dropped and resources are reclaimed [rust/log-service/src/lib.rs:701-717]().

**Sources:** [rust/log-service/src/lib.rs:453-528](), [rust/log-service/src/lib.rs:701-717]()

---

## Caching Strategy

The Log Service employs a multi-tier caching strategy to accelerate log reads and manifest lookups.

| Cache Component | Implementation | Purpose |
|-----------------|----------------|---------|
| **Manifest Cache** | `PersistentCache<String, CachedBytes>` | Caches the manifest content and its ETag to avoid redundant S3 `GET` requests [rust/log-service/src/lib.rs:729-731](). |
| **Fragment Cache** | `PersistentCache<String, CachedBytes>` | Caches raw Parquet fragment data [rust/log-service/src/lib.rs:737-739](). |
| **Snapshot Cache** | `PersistentSnapshotCache` | A specialized WAL3 `SnapshotCache` that stores intermediate log snapshots to speed up manifest scans [rust/log-service/src/lib.rs:773-786](). |

**Sources:** [rust/log-service/src/lib.rs:728-786](), [rust/wal3/src/snapshot_cache.rs]() (referenced).

---

## Metrics

The service tracks several critical performance and health metrics:

- `log_total_uncompacted_records_count`: Total records pending compaction [rust/log-service/src/lib.rs:125-131]().
- `dirty_log_records_read`: Throughput of the rollup process [rust/log-service/src/lib.rs:145-151]().
- `snapshot_cache_get_errors`: Health of the snapshot caching layer [rust/log-service/src/lib.rs:787-792]().

**Sources:** [rust/log-service/src/lib.rs:119-160]()

---

# Page: Query Service

# Query Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/test/property/test_add_mcmr.py](chromadb/test/property/test_add_mcmr.py)
- [idl/chromadb/proto/query_executor.proto](idl/chromadb/proto/query_executor.proto)
- [rust/log/src/test.rs](rust/log/src/test.rs)
- [rust/types/src/execution/operator.rs](rust/types/src/execution/operator.rs)
- [rust/types/src/execution/plan.rs](rust/types/src/execution/plan.rs)
- [rust/worker/benches/filter.rs](rust/worker/benches/filter.rs)
- [rust/worker/benches/get.rs](rust/worker/benches/get.rs)
- [rust/worker/benches/limit.rs](rust/worker/benches/limit.rs)
- [rust/worker/benches/query.rs](rust/worker/benches/query.rs)
- [rust/worker/chroma_config.yaml](rust/worker/chroma_config.yaml)
- [rust/worker/chroma_mcmr.yaml](rust/worker/chroma_mcmr.yaml)
- [rust/worker/chroma_mcmr2.yaml](rust/worker/chroma_mcmr2.yaml)
- [rust/worker/src/config.rs](rust/worker/src/config.rs)
- [rust/worker/src/execution/operators/count_records.rs](rust/worker/src/execution/operators/count_records.rs)
- [rust/worker/src/execution/operators/idf.rs](rust/worker/src/execution/operators/idf.rs)
- [rust/worker/src/execution/operators/knn_log.rs](rust/worker/src/execution/operators/knn_log.rs)
- [rust/worker/src/execution/operators/knn_projection.rs](rust/worker/src/execution/operators/knn_projection.rs)
- [rust/worker/src/execution/operators/limit.rs](rust/worker/src/execution/operators/limit.rs)
- [rust/worker/src/execution/operators/projection.rs](rust/worker/src/execution/operators/projection.rs)
- [rust/worker/src/execution/operators/rank.rs](rust/worker/src/execution/operators/rank.rs)
- [rust/worker/src/execution/operators/ranked_group_by.rs](rust/worker/src/execution/operators/ranked_group_by.rs)
- [rust/worker/src/execution/operators/select.rs](rust/worker/src/execution/operators/select.rs)
- [rust/worker/src/execution/operators/sparse_index_knn.rs](rust/worker/src/execution/operators/sparse_index_knn.rs)
- [rust/worker/src/execution/operators/sparse_log_knn.rs](rust/worker/src/execution/operators/sparse_log_knn.rs)
- [rust/worker/src/execution/orchestration/count.rs](rust/worker/src/execution/orchestration/count.rs)
- [rust/worker/src/execution/orchestration/get.rs](rust/worker/src/execution/orchestration/get.rs)
- [rust/worker/src/execution/orchestration/knn.rs](rust/worker/src/execution/orchestration/knn.rs)
- [rust/worker/src/execution/orchestration/knn_filter.rs](rust/worker/src/execution/orchestration/knn_filter.rs)
- [rust/worker/src/execution/orchestration/rank.rs](rust/worker/src/execution/orchestration/rank.rs)
- [rust/worker/src/execution/orchestration/spann_knn.rs](rust/worker/src/execution/orchestration/spann_knn.rs)
- [rust/worker/src/execution/orchestration/sparse_knn.rs](rust/worker/src/execution/orchestration/sparse_knn.rs)
- [rust/worker/src/lib.rs](rust/worker/src/lib.rs)
- [rust/worker/src/server.rs](rust/worker/src/server.rs)

</details>



## Purpose and Scope

The Query Service is a stateless, horizontally-scalable microservice responsible for executing read operations (KNN searches, filtered gets, counts, and hybrid searches) on ChromaDB collections. It coordinates between the log service (for recent uncommitted data) and segment storage (for compacted data) to provide consistent query results. It also hosts the `WorkerServer` which implements the `QueryExecutor` gRPC interface.

For information about how data is written and compacted, see [Compaction Service](#5.4). For details on the log service, see [Log Service Architecture](#5.2).

## Service Architecture

The Query Service is implemented in `rust/worker/src/server.rs` as `WorkerServer`, which implements the `QueryExecutor` gRPC service. The service is stateless and maintains no durable state, making it suitable for horizontal scaling via Kubernetes StatefulSets.

```mermaid
graph TB
    subgraph "Query Service Pod [WorkerServer]"
        WS["WorkerServer<br/>(rust/worker/src/server.rs)"]
        Dispatcher["Dispatcher<br/>(chroma_system::Dispatcher)"]
        
        subgraph "Index Providers"
            HnswProv["HnswIndexProvider"]
            BlockfileProv["BlockfileProvider"]
            SpannProv["SpannProvider"]
        end
        
        subgraph "Orchestrators [rust/worker/src/execution/orchestration/]"
            KnnOrch["KnnOrchestrator"]
            GetOrch["GetOrchestrator"]
            CountOrch["CountOrchestrator"]
            RankOrch["RankOrchestrator"]
            SpannOrch["SpannKnnOrchestrator"]
            KnnFilterOrch["KnnFilterOrchestrator"]
            ProjectionOrch["ProjectionOrchestrator"]
            QuantizedSpannKnnOrch["QuantizedSpannKnnOrchestrator"]
            SparseKnnOrch["SparseKnnOrchestrator"]
        end
        
        WS --> Dispatcher
        WS --> HnswProv
        WS --> BlockfileProv
        WS --> SpannProv
        Dispatcher --> KnnOrch
        Dispatcher --> GetOrch
        Dispatcher --> CountOrch
        Dispatcher --> RankOrch
        Dispatcher --> SpannOrch
        Dispatcher --> KnnFilterOrch
        Dispatcher --> ProjectionOrch
        Dispatcher --> QuantizedSpannKnnOrch
        Dispatcher --> SparseKnnOrch
    end
    
    subgraph "External Services"
        LogSvc["Log Service<br/>(chroma_log::Log)"]
        SysDB["SysDB<br/>(chroma_sysdb::SysDb)"]
        S3["Storage<br/>(chroma_storage::Storage)"]
    end
    
    Client["gRPC Client"] --> WS
    WS --> LogSvc
    WS --> SysDB
    HnswProv --> S3
    BlockfileProv --> S3
    SpannProv --> S3
```

**Sources:** [rust/worker/src/server.rs:61-85](), [rust/worker/src/server.rs:31-48]()

## Service Configuration

The Query Service is configured via `QueryServiceConfig` with the following key parameters:

| Configuration Parameter | Default | Description |
|------------------------|---------|-------------|
| `my_port` | 50051 | gRPC listening port |
| `fetch_log_batch_size` | 1000 | Number of log entries per batch for `FetchLogOperator` |
| `fetch_log_concurrency` | 10 | Max concurrent log fetch requests |
| `bounded_wal_limit` | 250 | Upper bound on the number of WAL entries to fetch |
| `bruteforce_candidate_limit` | 1000 | Limit for brute-force search fallback |
| `use_fragment_fetch` | false | Enable optimized fragment fetching for large collections |
| `collections_for_fragment_fetch` | [] | List of collection UUIDs for which fragment fetch is enabled |
| `jemalloc_pprof_server_port` | None | Port for jemalloc pprof server |
| `grpc_shutdown_grace_period` | 30s | Grace period for gRPC server shutdown |

**Sources:** [rust/worker/src/server.rs:88-174](), [rust/worker/src/config.rs:31-85](), [rust/worker/chroma_config.yaml:5-119]()

## gRPC Service Interface

The Query Service implements the `QueryExecutor` trait defined in `idl/chromadb/proto/query_executor.proto` with four primary RPC methods:

```mermaid
graph LR
    subgraph "chroma_proto::QueryExecutor"
        CountRPC["count()<br/>CountPlan → CountResult"]
        GetRPC["get()<br/>GetPlan → GetResult"]
        KnnRPC["knn()<br/>KnnPlan → KnnBatchResult"]
        SearchRPC["search()<br/>SearchPlan → SearchResult"]
    end
    
    CountRPC --> CountOrchestrator
    GetRPC --> GetOrchestrator
    KnnRPC --> KnnOrchestrator
    SearchRPC --> RankOrchestrator
```

Each RPC method accepts a query plan and returns results with metadata about `pulled_log_bytes` for observability and resource tracking.

**Sources:** [rust/worker/src/server.rs:18-26](), [rust/worker/src/server.rs:177-183]()

## Query Execution Pipeline

All queries follow a common execution pattern coordinated by orchestrators. A typical KNN query flow involves:

```mermaid
sequenceDiagram
    participant Client
    participant WorkerServer
    participant KnnFilterOrch as KnnFilterOrchestrator
    participant FetchLog as FetchLogOperator
    participant LogService
    participant Filter as FilterOperator
    participant Blockfile as BlockfileProvider
    participant KnnOrch as KnnOrchestrator
    participant HnswIndex
    participant Projection as ProjectionOperator
    
    Client->>WorkerServer: gRPC KnnRequest
    WorkerServer->>WorkerServer: orchestrate_knn()
    
    WorkerServer->>KnnFilterOrch: run()
    
    KnnFilterOrch->>FetchLog: Fetch logs
    FetchLog->>LogService: get_messages(collection_id, offset)
    LogService-->>FetchLog: LogRecords
    FetchLog-->>KnnFilterOrch: Chunk<LogRecord>
    
    KnnFilterOrch->>Filter: Apply where_clause
    Filter->>Blockfile: Query metadata segment
    Blockfile-->>Filter: Filtered offset_ids
    Filter-->>KnnFilterOrch: FilterOutput
    
    KnnFilterOrch-->>WorkerServer: KnnFilterOutput
    
    WorkerServer->>KnnOrch: run()
    KnnOrch->>HnswIndex: query(vector, k, allowed_ids)
    HnswIndex-->>KnnOrch: (offset_ids, distances)
    KnnOrch-->>WorkerServer: RecordDistances
    
    WorkerServer->>Projection: run()
    Projection->>Blockfile: materialize_logs() + read_records()
    Blockfile-->>Projection: ProjectionOutput
    Projection-->>WorkerServer: KnnResult
    
    WorkerServer-->>Client: KnnBatchResult
```

**Key Execution Phases:**
1. **Filter Phase**: Uses `KnnFilterOrchestrator` to apply metadata filters and fetch recent logs from the WAL.
2. **KNN Phase**: Executes vector similarity search on filtered records (using HNSW, SPANN, or brute-force).
3. **Projection Phase**: Uses `ProjectionOperator` to fetch requested fields like documents, metadata, and embeddings.

**Sources:** [rust/worker/src/execution/orchestration/knn_filter.rs:158-175](), [rust/worker/src/execution/operators/projection.rs:76-85]()

## Orchestrators

Orchestrators coordinate multi-operator workflows. Each orchestrator is a `Component` in the `chroma_system`.

### KnnFilterOrchestrator
Located in `rust/worker/src/execution/orchestration/knn_filter.rs`, this handles the filtering phase. It respects the `ReadLevel`:
- `INDEX_ONLY`: Reads only from compacted segments.
- `INDEX_AND_WAL`: Reads segments + recent logs for linearizable consistency.

**Sources:** [rust/worker/src/execution/orchestration/knn_filter.rs:1-45]()

### GetOrchestrator
The `GetOrchestrator` handles `get` queries. It chains `FetchLogOperator`, `FilterOperator`, `LimitOperator`, and `ProjectionOperator` to retrieve records based on filters and limits.

```mermaid
graph TD
    Start["on_start()"] --> FetchLogOp["FetchLogOperator"]
    FetchLogOp --> FilterOp["FilterOperator"]
    FilterOp --> LimitOp["LimitOperator"]
    LimitOp --> ProjectionOp["ProjectionOperator"]
    ProjectionOp --> Result["result_channel"]
```

**Sources:** [rust/worker/src/execution/orchestration/get.rs:83-128](), [rust/worker/src/execution/orchestration/get.rs:130-197]()

### CountOrchestrator
The `CountOrchestrator` handles `count` queries. It uses `FetchLogOperator` and `CountRecordsOperator` to determine the total number of records in a collection, accounting for both committed segments and uncommitted log records.

```mermaid
graph TD
    Start["on_start()"] --> FetchLogOp["FetchLogOperator"]
    FetchLogOp --> CountRecordsOp["CountRecordsOperator"]
    CountRecordsOp --> Result["result_channel"]
```

**Sources:** [rust/worker/src/execution/orchestration/count.rs:83-128](), [rust/worker/src/execution/orchestration/count.rs:130-197]()

### RankOrchestrator
Handles hybrid search with rank fusion (RRF) and group-by operations. It coordinates multiple KNN queries (dense and sparse) and merges them using the `RankOperator`.

**Sources:** [rust/worker/src/execution/orchestration/rank.rs:1-50](), [rust/worker/src/execution/operators/rank.rs:1-30]()

### ProjectionOrchestrator
Responsible for final record hydration. It uses the `Projection` operator to retrieve document content, metadata, and embeddings by offset IDs.

**Sources:** [rust/worker/src/execution/orchestration/projection.rs:1-20](), [rust/worker/src/execution/operators/projection.rs:36-44]()

### SpannKnnOrchestrator
This orchestrator handles KNN queries for collections using the SPANN index. It involves a multi-stage process including prefetching segments, searching cluster centers, fetching posting lists, and performing brute-force KNN on the results.

**Sources:** [rust/worker/src/execution/orchestration/spann_knn.rs:1-45]()

### QuantizedSpannKnnOrchestrator
Similar to `SpannKnnOrchestrator`, but specifically designed for quantized SPANN indexes, which involve additional steps for loading quantized cluster data.

**Sources:** [rust/worker/src/execution/orchestration/quantized_spann_knn.rs:1-45]()

### SparseKnnOrchestrator
Handles sparse KNN queries. It uses the `Idf` operator to scale sparse query vectors and then performs sparse index KNN search.

**Sources:** [rust/worker/src/execution/orchestration/sparse_knn.rs:1-45]()

## Key Operators

Operators are atomic units of execution.

### FetchLogOperator
Fetches logs from the log service. It manages batching and concurrency to prevent overwhelming the log service.
- **File:** `rust/worker/src/execution/operators/fetch_log.rs`
- **Inputs:** `FetchLog` [rust/types/src/execution/operator.rs:127-131]()

### FilterOperator
Applies metadata filters using the blockfile provider. It translates `Where` clauses into bitsets of allowed offset IDs.
- **File:** `rust/worker/src/execution/operators/filter.rs`
- **Inputs:** `FilterInput` [rust/worker/src/execution/operators/filter.rs:36-42]()
- **Outputs:** `FilterOutput` [rust/worker/src/execution/operators/filter.rs:44-47]()

### Projection Operator
Retrieves record content by offset IDs. It materializes logs and reads from record segments.
- **Function:** `run()` [rust/worker/src/execution/operators/projection.rs:76-139]()
- **Struct:** `ProjectionInput` [rust/worker/src/execution/operators/projection.rs:37-44]()
- **Struct:** `ProjectionOutput` [rust/types/src/execution/operator.rs:1300-1302]()

### CountRecordsOperator
Counts the number of records in a collection by reconciling records from the compacted segment and the log.
- **File:** `rust/worker/src/execution/operators/count_records.rs`
- **Function:** `run()` [rust/worker/src/execution/operators/count_records.rs:85-174]()
- **Struct:** `CountRecordsInput` [rust/worker/src/execution/operators/count_records.rs:31-47]()
- **Struct:** `CountRecordsOutput` [rust/worker/src/execution/operators/count_records.rs:52-54]()

### Idf Operator
Calculates and applies Inverse Document Frequency (IDF) scaling to sparse query vectors. This is crucial for sparse vector search to weigh terms based on their rarity.
- **File:** `rust/worker/src/execution/operators/idf.rs`
- **Function:** `run()` [rust/worker/src/execution/operators/idf.rs:95-220]()
- **Struct:** `IdfInput` [rust/worker/src/execution/operators/idf.rs:40-47]()
- **Struct:** `IdfOutput` [rust/worker/src/execution/operators/idf.rs:51-53]()

### Limit Operator
Applies a limit to the number of results returned by a query.
- **File:** `rust/worker/src/execution/operators/limit.rs`
- **Function:** `run()` [rust/worker/src/execution/operators/limit.rs:39-44]()
- **Struct:** `LimitInput` [rust/worker/src/execution/operators/limit.rs:24-27]()
- **Struct:** `LimitOutput` [rust/worker/src/execution/operators/limit.rs:29-31]()

### Rank Operator
Combines results from multiple sub-queries (e.g., dense and sparse KNN) using techniques like Reciprocal Rank Fusion (RRF).
- **File:** `rust/worker/src/execution/operators/rank.rs`
- **Function:** `run()` [rust/worker/src/execution/operators/rank.rs:100-105]()
- **Struct:** `RankInput` [rust/worker/src/execution/operators/rank.rs:36-40]()
- **Struct:** `RankOutput` [rust/worker/src/execution/operators/rank.rs:42-44]()

### SparseIndexKnn Operator
Performs K-Nearest Neighbors search on sparse indexes.
- **File:** `rust/worker/src/execution/operators/sparse_index_knn.rs`
- **Function:** `run()` [rust/worker/src/execution/operators/sparse_index_knn.rs:98]()
- **Struct:** `SparseIndexKnnInput` [rust/worker/src/execution/operators/sparse_index_knn.rs:40-48]()
- **Struct:** `SparseIndexKnnOutput` [rust/worker/src/execution/operators/sparse_index_knn.rs:50-52]()

### SparseLogKnn Operator
Performs K-Nearest Neighbors search on sparse vectors within the log.
- **File:** `rust/worker/src/execution/operators/sparse_log_knn.rs`
- **Function:** `run()` [rust/worker/src/execution/operators/sparse_log_knn.rs:100-105]()
- **Struct:** `SparseLogKnnInput` [rust/worker/src/execution/operators/sparse_log_knn.rs:40-48]()
- **Struct:** `SparseLogKnnOutput` [rust/worker/src/execution/operators/sparse_log_knn.rs:50-52]()

## Read Consistency Levels

The Query Service supports consistency levels via the `ReadLevel` enum:

| Read Level | Behavior | Use Case |
|-----------|----------|----------|
| `INDEX_ONLY` | Reads only from compacted segments | Fast, eventually consistent reads |
| `INDEX_AND_WAL` | Reads segments + recent logs | Linearizable consistency (default) |

**Sources:** [rust/types/src/execution/plan.rs:1-20]() (referenced), [rust/worker/src/server.rs:23-26]()

## Segment Type Routing

The `WorkerServer` routes queries based on the segment type of the collection:

```mermaid
graph TB
    Query["KNN Query"] --> CheckType{"vector_segment.type"}
    
    CheckType -->|HnswDistributed| HnswOrch["KnnOrchestrator"]
    CheckType -->|Spann| SpannOrch["SpannKnnOrchestrator"]
    CheckType -->|QuantizedSpann| QSpannOrch["QuantizedSpannKnnOrchestrator"]
    
    HnswOrch --> Projection["ProjectionOperator"]
    SpannOrch --> Projection
    QSpannOrch --> Projection
```

**Sources:** [rust/worker/src/server.rs:31-48](), [rust/worker/src/server.rs:23-26]()

## Caching Strategy

The Query Service employs multi-tiered caching:
- **HNSW Index Cache**: Managed by `HnswIndexProvider` to keep hot indexes in memory. Configured via `hnsw_cache_config` [rust/worker/chroma_config.yaml:81-85]().
- **Blockfile Cache**: Two-tier (Memory + Disk) cache for metadata and document blocks. Configured via `block_cache_config` [rust/worker/chroma_config.yaml:58-73]().
- **USearch Cache**: Used by `SpannProvider` for `usearch` indexes. Configured via `usearch_provider.cache_config` [rust/worker/chroma_config.yaml:89-92]().
- **Bloom Filter Cache**: Managed by `BloomFilterManager` to cache bloom filters. Configured via `bloom_filter_manager.cache_config` [rust/worker/chroma_config.yaml:94-97]().
- **Fragment Fetch Cache**: Used when `use_fragment_fetch` is enabled to cache record fragments. Configured via `fragment_fetcher_cache` [rust/worker/chroma_config.yaml:104-107]().

**Sources:** [rust/worker/src/server.rs:104-122](), [rust/worker/src/server.rs:132-145](), [rust/worker/chroma_config.yaml:58-73](), [rust/worker/chroma_config.yaml:81-85](), [rust/worker/chroma_config.yaml:89-92](), [rust/worker/chroma_config.yaml:94-97](), [rust/worker/chroma_config.yaml:104-107]()

## Graceful Shutdown

The service implements graceful shutdown to ensure in-flight queries complete before the process exits. It listens for `SIGTERM` and `SIGINT` signals.
- **Shutdown Period:** Configured via `grpc_shutdown_grace_period` [rust/worker/src/server.rs:84-85]().
- **Logic:** Stops the gRPC server and waits for the dispatcher to drain the task queue.

**Sources:** [rust/worker/src/server.rs:84-85](), [rust/worker/src/server.rs:28-30](), [rust/worker/src/lib.rs:74-85]()

## Observability

The Query Service integrates with OpenTelemetry for tracing and metrics.
- **Metrics:** Tracks `total_logs_applied_flushed` (during compaction-related tasks) and query latencies.
- **Tracing:** Spans are created for each query plan execution, covering orchestrator and operator phases.

**Sources:** [rust/worker/src/execution/orchestration/compact.rs:74-90](), [rust/worker/src/execution/orchestration/knn_filter.rs:19-23]()

---

# Page: Compaction Service

# Compaction Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idl/chromadb/proto/compactor.proto](idl/chromadb/proto/compactor.proto)
- [rust/worker/benches/load.rs](rust/worker/benches/load.rs)
- [rust/worker/src/compactor/compaction_client.rs](rust/worker/src/compactor/compaction_client.rs)
- [rust/worker/src/compactor/compaction_manager.rs](rust/worker/src/compactor/compaction_manager.rs)
- [rust/worker/src/compactor/compaction_server.rs](rust/worker/src/compactor/compaction_server.rs)
- [rust/worker/src/compactor/config.rs](rust/worker/src/compactor/config.rs)
- [rust/worker/src/compactor/scheduler.rs](rust/worker/src/compactor/scheduler.rs)
- [rust/worker/src/compactor/scheduler_policy.rs](rust/worker/src/compactor/scheduler_policy.rs)
- [rust/worker/src/compactor/types.rs](rust/worker/src/compactor/types.rs)
- [rust/worker/src/execution/functions/statistics.rs](rust/worker/src/execution/functions/statistics.rs)
- [rust/worker/src/execution/operators/fetch_log.rs](rust/worker/src/execution/operators/fetch_log.rs)
- [rust/worker/src/execution/operators/fragment_fetch.rs](rust/worker/src/execution/operators/fragment_fetch.rs)
- [rust/worker/src/execution/operators/knn_hnsw.rs](rust/worker/src/execution/operators/knn_hnsw.rs)
- [rust/worker/src/execution/operators/knn_merge.rs](rust/worker/src/execution/operators/knn_merge.rs)
- [rust/worker/src/execution/operators/mod.rs](rust/worker/src/execution/operators/mod.rs)
- [rust/worker/src/execution/operators/register.rs](rust/worker/src/execution/operators/register.rs)
- [rust/worker/src/execution/orchestration/attached_function_orchestrator.rs](rust/worker/src/execution/orchestration/attached_function_orchestrator.rs)
- [rust/worker/src/execution/orchestration/compact.rs](rust/worker/src/execution/orchestration/compact.rs)
- [rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs](rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs)
- [rust/worker/src/execution/orchestration/mod.rs](rust/worker/src/execution/orchestration/mod.rs)
- [rust/worker/src/utils/convert.rs](rust/worker/src/utils/convert.rs)

</details>



The Compaction Service is a background microservice responsible for consolidating write-ahead log (WAL) entries into durable, indexed segment files. It continuously pulls uncompacted log records from the Log Service, applies them to collection segments (metadata, record, and vector segments), rebuilds indexes (HNSW/SPANN), and persists the results to object storage. This process enables efficient query performance by maintaining optimized segment structures while allowing fast writes via append-only logging.

For information about query execution using compacted segments, see [Query Service](#5.3). For details on the write-ahead log architecture, see [Log Service Architecture](#5.2). For garbage collection of old segment versions, see [Garbage Collection Service](#5.5).

---

## Architecture Overview

### Core Components

The Compaction Service consists of three primary components that work together to manage the compaction lifecycle:

```mermaid
graph TB
    subgraph "Compaction Service Process"
        CompactionManager["CompactionManager<br/>(compaction_manager.rs)"]
        Scheduler["Scheduler<br/>(scheduler.rs)"]
        CompactionContext["CompactionContext<br/>(compact.rs)"]
    end
    
    subgraph "External Dependencies"
        SysDB["SysDB<br/>(metadata)"]
        LogService["Log Service<br/>(WAL)"]
        Storage["S3/Object Storage<br/>(segments)"]
        Memberlist["Memberlist<br/>(service discovery)"]
        WorkQueueClient["WorkQueueClient<br/>(async functions)"]
    end
    
    subgraph "Execution Infrastructure"
        Dispatcher["Dispatcher<br/>(task executor)"]
        BlockfileProvider["BlockfileProvider<br/>(segment I/O)"]
        HnswProvider["HnswIndexProvider<br/>(HNSW indexes)"]
        SpannProvider["SpannProvider<br/>(SPANN indexes)"]
        BloomFilterManager["BloomFilterManager<br/>(bloom filters)"]
        FragmentFetcher["FragmentFetcher<br/>(direct log reads)"]
    end
    
    CompactionManager --> Scheduler
    CompactionManager --> Dispatcher
    Scheduler --> SysDB
    Scheduler --> LogService
    Scheduler --> Memberlist
    
    CompactionManager --> CompactionContext
    CompactionContext --> SysDB
    CompactionContext --> LogService
    CompactionContext --> BlockfileProvider
    CompactionContext --> HnswProvider
    CompactionContext --> SpannProvider
    CompactionContext --> Dispatcher
    CompactionContext --> WorkQueueClient
    CompactionContext --> FragmentFetcher
    CompactionContext --> BloomFilterManager
```

**Sources:** [rust/worker/src/compactor/compaction_manager.rs:80-113](), [rust/worker/src/compactor/scheduler.rs:72-91](), [rust/worker/src/execution/orchestration/compact.rs:174-194]()

| Component | File | Responsibility |
|-----------|------|----------------|
| `CompactionManager` | [rust/worker/src/compactor/compaction_manager.rs:115-122]() | Orchestrates compaction lifecycle, manages job queue, handles completion callbacks |
| `Scheduler` | [rust/worker/src/compactor/scheduler.rs:72-91]() | Identifies collections needing compaction, applies assignment policy, maintains job state |
| `CompactionContext` | [rust/worker/src/execution/orchestration/compact.rs:174-194]() | Executes individual compaction jobs through multi-stage orchestration workflow |
| `CompactionServer` | [rust/worker/src/compactor/compaction_server.rs]() | Exposes gRPC API for administrative commands (one-off compactions, rebuilds) |

**Sources:** [rust/worker/src/compactor/compaction_manager.rs:115-122](), [rust/worker/src/compactor/scheduler.rs:72-91](), [rust/worker/src/execution/orchestration/compact.rs:174-194]()

---

## Compaction Workflow

### Execution State Machine

The compaction process follows a fixed state machine with distinct phases. Each collection compaction transitions through these states sequentially:

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> PullLogs: "run_get_logs()"
    PullLogs --> Partition: "LogFetchOrchestrator"
    
    Partition --> MaterializeApplyCommitFlush: "Parallel execution"
    
    state MaterializeApplyCommitFlush {
        [*] --> ApplyLogs: "run_apply_logs()"
        ApplyLogs --> CommitSegments: "ApplyLogsOrchestrator"
        CommitSegments --> FlushSegments: "Commit writers"
        FlushSegments --> [*]: "Write to S3"
    }
    
    MaterializeApplyCommitFlush --> Register: "run_register()"
    Register --> Finished: "RegisterOrchestrator"
    Finished --> [*]
    
    PullLogs --> RequireRepair: "Offset mismatch detected"
    RequireRepair --> [*]
    
    PullLogs --> RequireBackfill: "Attached function needs backfill"
    RequireBackfill --> Backfill: "run_backfill_attached_function_workflow()"
    Backfill --> Register
```

**Sources:** [rust/worker/src/execution/orchestration/compact.rs:54-71](), [rust/worker/src/execution/orchestration/compact.rs:93-98]()

### Phase-by-Phase Execution

#### 1. PullLogs Phase

The `LogFetchOrchestrator` retrieves uncompacted log entries from the Log Service. It can use either gRPC pull or direct fragment fetching from object storage.

```mermaid
graph LR
    Start["CompactionContext::run_get_logs()"] --> LogFetchOrch["LogFetchOrchestrator::new()"]
    LogFetchOrch --> FetchMeta["Fetch collection metadata<br/>from SysDB"]
    FetchMeta --> CreateWriters["Create segment writers<br/>(metadata, record, vector)"]
    CreateWriters --> PullLogs["FetchLogOperator<br/>pull logs from Log Service"]
    PullLogs --> Materialize["MaterializeLogOperator<br/>convert to records"]
    Materialize --> Partition["PartitionLogOperator<br/>split by partition key"]
    Partition --> Response["LogFetchOrchestratorResponse"]
```

The orchestrator returns one of three responses:
- `Success`: Logs fetched successfully, proceed to apply phase [rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs:36]()
- `RequireCompactionOffsetRepair`: Offset mismatch detected between SysDB and Log Service [rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs:36]()
- `RequireFunctionBackfill`: Collection has an attached function requiring backfill [rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs:36]()

The `FetchLogOperator` supports two strategies for fetching logs:
1. **gRPC pull**: Uses `ScoutLogs` and chunked concurrent `PullLogs` calls to the Log Service. [rust/worker/src/execution/operators/fetch_log.rs:87-156]()
2. **Pointer fetch**: When `fragment_fetcher` is configured, it uses `ScoutLogFragments` to get fragment pointers and then reads parquet data directly from object storage via `FragmentFetcher`. [rust/worker/src/execution/operators/fetch_log.rs:158-200]()

**Sources:** [rust/worker/src/execution/orchestration/compact.rs:380-462](), [rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs:1-142](), [rust/worker/src/execution/operators/fetch_log.rs:16-59]()

#### 2. MaterializeApplyCommitFlush Phase

The `ApplyLogsOrchestrator` applies materialized log records to segment writers:

```mermaid
sequenceDiagram
    participant Context as CompactionContext
    participant ApplyOrch as ApplyLogsOrchestrator
    participant Writers as Segment Writers
    participant Commit as CommitSegmentWriter
    participant Flush as FlushSegmentWriter
    participant Storage as S3 Storage
    
    Context->>ApplyOrch: run_apply_logs(log_records)
    ApplyOrch->>Writers: ApplyLogToSegmentWriter
    Note over Writers: Apply records to:<br/>- MetadataSegmentWriter<br/>- RecordSegmentWriter<br/>- VectorSegmentWriter
    Writers-->>ApplyOrch: Application complete
    
    ApplyOrch->>Commit: CommitSegmentWriter
    Note over Commit: Finalize segment state
    Commit-->>ApplyOrch: Commit complete
    
    ApplyOrch->>Flush: FlushSegmentWriter
    Flush->>Storage: Write blockfiles to S3
    Flush->>Storage: Write HNSW/SPANN indexes
    Storage-->>Flush: Persisted
    Flush-->>ApplyOrch: SegmentFlushInfo
    
    ApplyOrch-->>Context: ApplyLogsOrchestratorResponse
```

**Sources:** [rust/worker/src/execution/orchestration/compact.rs:464-510](), [rust/worker/src/execution/orchestration/apply_logs_orchestrator.rs]()

#### 3. Register Phase

The `RegisterOrchestrator` atomically updates metadata and log offsets:

```mermaid
graph TB
    Start["RegisterOrchestrator::run()"] --> BuildInput["Build RegisterInput<br/>for each collection"]
    BuildInput --> Parallel["Parallel execution<br/>via Dispatcher"]
    
    Parallel --> RegOp1["RegisterOperator"]
    Parallel --> RegOp2["RegisterOperator<br/>(if attached function)"]
    
    RegOp1 --> SysDB1["SysDB::flush_compaction()<br/>- Update log_position<br/>- Increment version<br/>- Update segment file_paths"]
    RegOp2 --> SysDB2["SysDB::flush_compaction()<br/>for output collection"]
    
    SysDB1 --> LogUpdate1["Log::update_collection_log_offset()"]
    SysDB2 --> LogUpdate2["Log::update_collection_log_offset()"]
    
    LogUpdate1 --> Complete["Registration complete"]
    LogUpdate2 --> Complete
```

**Sources:** [rust/worker/src/execution/orchestration/compact.rs:723-753](), [rust/worker/src/execution/operators/register.rs:125-173]()

---

## Scheduling and Job Management

### Scheduler Architecture

The `Scheduler` determines which collections require compaction and assigns them to compaction service instances in a distributed deployment:

```mermaid
graph TB
    Scheduler["Scheduler::schedule()"] --> GetCollections["Log::get_collections_with_new_data()<br/>(min_compaction_size threshold)"]
    GetCollections --> Verify["SysDB::get_collections()<br/>(verify collections exist)"]
    Verify --> Filter["Filter by assignment policy<br/>(rendezvous hashing)"]
    
    Filter --> Policy["SchedulerPolicy::determine()<br/>(LasCompactionTimeSchedulerPolicy)"]
    Policy --> JobQueue["job_queue: Vec<CompactionJob>"]
    
    JobQueue --> InProgress["Add to in_progress_jobs<br/>(deduplication + expiry)"]
    InProgress --> Manager["CompactionManager<br/>starts compaction tasks"]
    
    subgraph "Job State Tracking"
        InProgress
        Succeed["succeed_job()"]
        Fail["fail_job()"]
    end
    
    Manager --> Complete["Compaction completes"]
    Complete --> Succeed
    Complete --> Fail
    
    Fail --> SysDBIncrement["SysDB::increment_compaction_failure_count()"]
```

**Sources:** [rust/worker/src/compactor/scheduler.rs:484-499](), [rust/worker/src/compactor/scheduler.rs:320-388]()

### Assignment Policy

In distributed deployments with multiple compaction service instances, the `AssignmentPolicy` (typically rendezvous hashing) ensures each collection is compacted by exactly one instance:

| Configuration | Purpose |
|---------------|---------|
| `my_member_id` | Unique identifier for this compaction service instance (e.g., `compaction-service-0`) |
| `memberlist_provider` | Kubernetes custom resource for discovering peer instances |
| `assignment_policy.rendezvous_hashing.hasher` | Hash algorithm (Murmur3) for consistent assignment |

**Sources:** [rust/worker/chroma_config.yaml:126-135](), [rust/worker/src/compactor/scheduler.rs:291-319]()

### Job Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> Queued: "Scheduler adds to job_queue"
    Queued --> InProgress: "CompactionManager starts task"
    
    InProgress --> Success: "Compaction completes"
    InProgress --> Failed: "Error occurs"
    InProgress --> Expired: "job_expiry_seconds timeout"
    
    Success --> [*]: "succeed_job()"
    Failed --> IncrementFailure: "fail_job()"
    Expired --> IncrementFailure
    
    IncrementFailure --> CheckFailureCount: "SysDB::increment_compaction_failure_count()"
    CheckFailureCount --> [*]: "failure_count < max_failure_count"
    CheckFailureCount --> Disabled: "failure_count >= max_failure_count"
    Disabled --> [*]: "Excluded from future scheduling"
```

**Sources:** [rust/worker/src/compactor/scheduler.rs:413-421](), [rust/worker/src/compactor/scheduler.rs:424-458](), [rust/worker/src/compactor/compaction_manager.rs:332-372]()

---

## Configuration

### Compaction Service Configuration

The service is configured via `CompactionServiceConfig` loaded from `chroma_config.yaml` or environment variables prefixed with `CHROMA_`:

```mermaid
graph TB
    Config["CompactionServiceConfig"] --> Compactor["compactor: CompactorConfig"]
    Config --> SysDB["sysdb: SysDbConfig"]
    Config --> Log["log: LogConfig"]
    Config --> Storage["storage: StorageConfig"]
    Config --> Dispatcher["dispatcher: DispatcherConfig"]
    Config --> BlockfileProvider["blockfile_provider"]
    Config --> HnswProvider["hnsw_provider"]
    Config --> SpannProvider["spann_provider"]
    Config --> Assignment["assignment_policy"]
    Config --> Memberlist["memberlist_provider"]
    
    Compactor --> CompactionInterval["compaction_interval_sec: u64"]
    Compactor --> MaxConcurrent["max_concurrent_jobs: usize"]
    Compactor --> MinSize["min_compaction_size: usize"]
    Compactor --> MaxSize["max_compaction_size: usize"]
    Compactor --> DisabledCollections["disabled_collections: Vec<String>"]
    Compactor --> JobExpiry["job_expiry_seconds: u64"]
    Compactor --> UseFragmentFetch["use_fragment_fetch: bool"]
    Compactor --> ShardSize["shard_size: Option<u64>"]
    Compactor --> ShardingEnabledTenantPatterns["sharding_enabled_tenant_patterns: Vec<String>"]
```

**Sources:** [rust/worker/src/config.rs:171-181](), [rust/worker/src/compactor/config.rs:88-198]()

### Key Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `compaction_interval_sec` | 10 | Interval between scheduled compaction batches |
| `max_concurrent_jobs` | 100 | Maximum number of parallel compaction jobs |
| `min_compaction_size` | 10 | Minimum log entries before collection is eligible |
| `max_compaction_size` | 10,000 | Maximum log entries to compact in a single job |
| `max_partition_size` | 5,000 | Maximum records per partition during apply phase |
| `job_expiry_seconds` | 3,600 | Time before in-progress job is considered expired |
| `fetch_log_batch_size` | 100 | Batch size for pulling logs from Log Service |
| `fetch_log_concurrency` | 10 | Maximum concurrent log fetch requests |
| `disabled_collections` | `[]` | Collection UUIDs to exclude from compaction |
| `max_failure_count` | 5 | Maximum failures before collection is disabled |
| `use_fragment_fetch` | `false` | When true, use pointer-based fetch (ScoutLogFragments + direct storage reads) instead of gRPC PullLogs for log fetching. |
| `shard_size` | `None` | Global shard size limit. When a shard exceeds this size, it will be sealed and a new shard created. Only applies to tenants with sharding enabled. |
| `sharding_enabled_tenant_patterns` | `[]` | List of tenant patterns that have sharding enabled. Supports wildcards. |

**Sources:** [rust/worker/chroma_config.yaml:177-186](), [rust/worker/src/compactor/config.rs:119-175]()

---

## Parallel Execution and Attached Functions

### Parallel Compaction Paths

When a collection has an attached function, the compaction service executes two parallel workflows using `tokio::try_join!`:

```mermaid
graph TB
    Start["run_compaction()"] --> FetchLogs["run_get_logs()<br/>materialized logs"]
    FetchLogs --> Split["Clone logs for parallel execution"]
    
    Split --> Path1["Input Collection Path<br/>(regular compaction)"]
    Split --> Path2["Output Collection Path<br/>(attached function)"]
    
    Path1 --> ApplyInput["run_regular_compaction_workflow()"]
    Path2 --> RunFunction["run_attached_function_workflow()"]
    
    ApplyInput --> ApplyInputLogs["ApplyLogsOrchestrator<br/>(input collection)"]
    RunFunction --> ExecuteFunction["AttachedFunctionOrchestrator<br/>(execute function)"]
    
    ExecuteFunction --> ApplyOutput["ApplyLogsOrchestrator<br/>(output collection)"]
    
    ApplyInputLogs --> Join["tokio::try_join!<br/>Wait for both paths"]
    ApplyOutput --> Join
    
    Join --> Register["RegisterOrchestrator<br/>(both collections)"]
    Register --> Complete["Compaction complete"]
```

**Sources:** [rust/worker/src/execution/orchestration/compact.rs:822-889]()

### Attached Function Backfill

If an attached function's `completion_offset` is less than the collection's `log_position`, the service performs a backfill operation before normal compaction:

```mermaid
sequenceDiagram
    participant Compact as CompactionContext
    participant GetFn as GetAttachedFunctionOperator
    participant SysDB
    participant Backfill as Backfill Workflow
    
    Compact->>GetFn: Check for attached function
    GetFn->>SysDB: Query attached_function table
    SysDB-->>GetFn: function + completion_offset
    GetFn-->>Compact: AttachedFunction
    
    alt completion_offset < log_position
        Compact->>Compact: needs_backfill() returns true
        Compact->>Backfill: run_backfill_attached_function_workflow()
        Backfill->>Compact: Fetch compacted logs<br/>(is_getting_compacted_logs=true)
        Backfill->>Backfill: Execute function on historical data
        Backfill->>Compact: Apply to output collection
        Backfill-->>Compact: BackfillResult::BackfillCompleted
    else completion_offset >= log_position
        Compact->>Compact: No backfill needed
    end
```

**Sources:** [rust/worker/src/execution/orchestration/compact.rs:578-635](), [rust/worker/src/execution/orchestration/compact.rs:637-680]()

---

## Distributed Deployment

### Service Entrypoint

The compaction service binary is initialized via [rust/worker/src/lib.rs:87-188]():

```mermaid
graph TB
    Main["compaction_service_entrypoint()"] --> LoadConfig["Load RootConfig<br/>(YAML + env vars)"]
    LoadConfig --> InitTracing["Init OpenTelemetry tracing"]
    InitTracing --> CreateSystem["Create System"]
    
    CreateSystem --> InitMemberlist["CustomResourceMemberlistProvider<br/>(K8s CR)"]
    CreateSystem --> InitDispatcher["Dispatcher<br/>(task executor)"]
    CreateSystem --> InitManager["CompactionManager"]
    
    InitManager --> Subscribe["Subscribe to memberlist updates"]
    Subscribe --> StartComponents["Start all components"]
    
    StartComponents --> StartServer["CompactionServer::run()<br/>(gRPC on port 50051)"]
    StartServer --> WaitSignal["Wait for SIGTERM"]
    
    WaitSignal --> Shutdown["Stop components in order:<br/>1. Memberlist<br/>2. Dispatcher<br/>3. CompactionManager<br/>4. System"]
```

**Sources:** [rust/worker/src/lib.rs:87-188](), [rust/worker/src/compactor/compaction_server.rs]()

### Memberlist Integration

The compaction service subscribes to memberlist updates to track peer instances:

```mermaid
sequenceDiagram
    participant Manager as CompactionManager
    participant Memberlist as CustomResourceMemberlistProvider
    participant K8s as Kubernetes API
    participant Scheduler
    
    Memberlist->>K8s: Watch MemberList custom resource
    K8s-->>Memberlist: MemberList change event
    Memberlist->>Manager: MembershipUpdate message
    Manager->>Scheduler: Update internal memberlist
    Scheduler->>Scheduler: Recompute assignment policy<br/>(rendezvous hashing)
    
    Note over Scheduler: Collections are reassigned<br/>across all active instances
```

**Sources:** [rust/worker/src/lib.rs:111-149](), [rust/worker/chroma_config.yaml:131-135]()

---

## Background Tasks

### Scheduled Compaction

The `CompactionManager` schedules periodic compaction batches:

```mermaid
graph LR
    OnStart["Component::on_start()"] --> Schedule["Schedule ScheduledCompactMessage"]
    Schedule --> Wait["Wait compaction_interval_sec"]
    Wait --> Handle["Handler::handle()<br/>(ScheduledCompactMessage)"]
    
    Handle --> Batch["start_compaction_batch()"]
    Batch --> Scheduler["Scheduler::schedule()"]
    Scheduler --> Jobs["Get job_queue"]
    Jobs --> Submit["Submit CompactionTask to awaiter"]
    Submit --> Process["process_completions()"]
    Process --> Purge["purge_dirty_log()"]
    Purge --> Repair["repair_log_offsets()"]
    Repair --> Reschedule["Schedule next batch"]
    Reschedule --> Wait
```

**Sources:** [rust/worker/src/compactor/compaction_manager.rs:643-692](), [rust/worker/src/compactor/compaction_manager.rs:190-230]()

### Dirty Log Purging

When collections are deleted, the compaction service purges their logs from the Log Service:

```mermaid
graph TB
    Scheduler["Scheduler::verify_and_enrich_collections()"] --> DetectDeleted["Detect deleted collections<br/>(not in SysDB response)"]
    DetectDeleted --> Track["Add to deleted_collections map"]
    
    Track --> PurgeDirtyLog["CompactionManager::purge_dirty_log()"]
    PurgeDirtyLog --> Drain["drain_deleted_collections()"]
    Drain --> CreateOp["PurgeDirtyLog operator"]
    CreateOp --> Dispatch["Submit to Dispatcher"]
    Dispatch --> Execute["Log::purge_collection_logs()"]
```

**Sources:** [rust/worker/src/compactor/compaction_manager.rs:253-287](), [rust/worker/src/compactor/scheduler.rs:236-262]()

### Log Offset Repair

When a compaction detects offset mismatches between SysDB and the Log Service, the scheduler repairs them:

```mermaid
graph TB
    Compact["Compaction detects mismatch"] --> Return["Return RequireCompactionOffsetRepair"]
    Return --> ProcessCompletion["CompactionManager::process_completions()"]
    ProcessCompletion --> RequireRepair["Scheduler::require_repair()"]
    RequireRepair --> Track["Add to collections_needing_repair"]
    
    Track --> RepairOffset["CompactionManager::repair_log_offsets()"]
    RepairOffset --> Drain["drain_collections_requiring_repair()"]
    Drain --> CreateOp["RepairLogOffsets operator"]
    CreateOp --> Dispatch["Submit to Dispatcher"]
    Dispatch --> Execute["Log::update_collection_log_offset()"]
```

**Sources:** [rust/worker/src/compactor/compaction_manager.rs:289-320](), [rust/worker/src/compactor/scheduler.rs:210-222]()

---

## Administrative API

The `CompactionServer` exposes a gRPC API for administrative operations:

| RPC Method | Handler | Purpose |
|------------|---------|---------|
| `OneOffCompact` | `OneOffCompactMessage` | Trigger immediate compaction for specific collections |
| `Rebuild` | `RebuildMessage` | Rebuild specific segment scopes (VECTOR, METADATA) |
| `ListInProgressJobs` | `ListInProgressJobsMessage` | Query jobs currently being executed |

**Sources:** [rust/worker/src/compactor/compaction_server.rs](), [rust/worker/src/compactor/types.rs]()

---

## Metrics and Observability

The compaction service emits OpenTelemetry metrics:

| Metric | Type | Description |
|--------|------|-------------|
| `total_logs_applied_flushed` | Counter | Total log records applied and flushed during compaction |
| `compactor_job_failure_count` | Counter | Number of compaction job failures |
| `compactor_unaddressable_jobs_count` | Gauge | Number of jobs skipped due to scheduler capacity limits |

**Sources:** [rust/worker/src/execution/orchestration/compact.rs:74-90](), [rust/worker/src/compactor/scheduler.rs:20-42]()

Traces are emitted for each compaction job with span hierarchies:
- `Compacting job` (parent span, created in [rust/worker/src/compactor/compaction_manager.rs:196-215]())
  - `Pending` → `PullLogs` → `MaterializeApplyCommitFlush` → `Register`

**Sources:** [rust/worker/src/compactor/compaction_manager.rs:196-215](), [rust/worker/chroma_config.yaml:122-125]()

---

# Page: Garbage Collection Service

# Garbage Collection Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/blockstore/src/test_utils/sparse_index_test_utils.rs](rust/blockstore/src/test_utils/sparse_index_test_utils.rs)
- [rust/blockstore/src/types/writer_options.rs](rust/blockstore/src/types/writer_options.rs)
- [rust/garbage_collector/Cargo.toml](rust/garbage_collector/Cargo.toml)
- [rust/garbage_collector/garbage_collector_config.yaml](rust/garbage_collector/garbage_collector_config.yaml)
- [rust/garbage_collector/src/bin/garbage_collector_tool.rs](rust/garbage_collector/src/bin/garbage_collector_tool.rs)
- [rust/garbage_collector/src/config.rs](rust/garbage_collector/src/config.rs)
- [rust/garbage_collector/src/construct_version_graph_orchestrator.rs](rust/garbage_collector/src/construct_version_graph_orchestrator.rs)
- [rust/garbage_collector/src/garbage_collector_component.rs](rust/garbage_collector/src/garbage_collector_component.rs)
- [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs](rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs)
- [rust/garbage_collector/src/helper.rs](rust/garbage_collector/src/helper.rs)
- [rust/garbage_collector/src/lib.rs](rust/garbage_collector/src/lib.rs)
- [rust/garbage_collector/src/operators/compute_unused_between_versions.rs](rust/garbage_collector/src/operators/compute_unused_between_versions.rs)
- [rust/garbage_collector/src/operators/compute_unused_files.rs](rust/garbage_collector/src/operators/compute_unused_files.rs)
- [rust/garbage_collector/src/operators/compute_versions_to_delete.rs](rust/garbage_collector/src/operators/compute_versions_to_delete.rs)
- [rust/garbage_collector/src/operators/delete_unused_files.rs](rust/garbage_collector/src/operators/delete_unused_files.rs)
- [rust/garbage_collector/src/operators/delete_unused_logs.rs](rust/garbage_collector/src/operators/delete_unused_logs.rs)
- [rust/garbage_collector/src/operators/delete_versions_at_sysdb.rs](rust/garbage_collector/src/operators/delete_versions_at_sysdb.rs)
- [rust/garbage_collector/src/operators/fetch_sparse_index_files.rs](rust/garbage_collector/src/operators/fetch_sparse_index_files.rs)
- [rust/garbage_collector/src/operators/fetch_version_file.rs](rust/garbage_collector/src/operators/fetch_version_file.rs)
- [rust/garbage_collector/src/operators/list_files_at_version.rs](rust/garbage_collector/src/operators/list_files_at_version.rs)
- [rust/garbage_collector/src/operators/truncate_dirty_log.rs](rust/garbage_collector/src/operators/truncate_dirty_log.rs)
- [rust/garbage_collector/src/types.rs](rust/garbage_collector/src/types.rs)
- [rust/garbage_collector/tests/proptest_helpers/garbage_collector_under_test.rs](rust/garbage_collector/tests/proptest_helpers/garbage_collector_under_test.rs)

</details>



## Purpose and Scope

The Garbage Collection (GC) Service is a critical background service in ChromaDB responsible for reclaiming storage by cleaning up old log fragments, version snapshots, and orphaned storage files. It ensures that the distributed storage (e.g., S3) does not grow indefinitely as collections are updated or deleted.

The service operates on two primary levels:
1. **Version Cleanup**: Reclaiming storage from old collection versions based on retention policies and version graphs.
2. **Log Reclamation**: Cleaning up consumed log fragments in the Write-Ahead Log (WAL3) after they have been compacted into permanent storage.
3. **Storage Reclamation**: Hard-deleting files from storage for collections that have been soft-deleted and passed their grace period.

Sources: [rust/garbage_collector/src/garbage_collector_component.rs:43-59](), [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs:60-93]()

## Architecture and Components

The GC service is implemented as a Rust component that runs periodically or can be triggered manually via gRPC.

### Component Structure
The `GarbageCollector` struct manages the lifecycle of GC jobs. It uses a `Dispatcher` to parallelize tasks and interacts with `SysDb` to discover collections needing cleanup.

```mermaid
graph TD
    subgraph "Garbage Collector Component"
        GC["GarbageCollector (Component)"]
        GCO["GarbageCollectorOrchestrator"]
        CVG["ConstructVersionGraphOrchestrator"]
    end

    subgraph "External Services"
        SysDb["SysDb (Metadata)"]
        Storage["Storage (S3/Local)"]
        Log["Log Service (WAL3)"]
    end

    GC -->|1. Get Collections| SysDb
    GC -->|2. Spawn| GCO
    GCO -->|3. Build Lineage| CVG
    CVG -->|4. Read Version Files| Storage
    GCO -->|5. Delete Files| Storage
    GCO -->|6. Truncate Logs| Log
    GCO -->|7. Update Metadata| SysDb
```
Sources: [rust/garbage_collector/src/garbage_collector_component.rs:88-130](), [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs:97-152]()

### Configuration
The service is configured via `GarbageCollectorConfig`, which defines retention periods, intervals, and safety limits.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `gc_interval_mins` | - | Interval between automatic GC runs. |
| `version_cutoff_time` | - | Relative time (Duration) before which versions are eligible for GC. |
| `min_versions_to_keep` | 1 | Minimum number of versions to retain regardless of age. |
| `collection_soft_delete_grace_period` | 1 day | Time to wait before hard-deleting a soft-deleted collection. |
| `cleanup_mode` | `DryRunV2` | Operational mode: `DryRunV2`, `Rename`, or `DeleteV2`. |
| `max_attached_functions_to_gc_per_run` | - | Maximum number of attached functions to garbage collect per run. |

Sources: [rust/garbage_collector/src/config.rs:24-92](), [rust/garbage_collector/src/types.rs:12-22]()

## Garbage Collection Workflow (V2)

The `GarbageCollectorOrchestrator` implements the version-aware cleanup logic. It uses a graph-based approach to identify which files are safe to delete.

### 1. Version Graph Construction
Because collections can be forked, versions form a directed acyclic graph (DAG) rather than a simple list. The `ConstructVersionGraphOrchestrator` fetches `CollectionVersionFile` and `LineageFile` from storage to build this graph.

Sources: [rust/garbage_collector/src/construct_version_graph_orchestrator.rs:47-62](), [rust/garbage_collector/src/construct_version_graph_orchestrator.rs:171-205]()

### 2. Identifying Unused Files
The service uses several operators to calculate the set of files to delete:
- **`ListFilesAtVersionsOperator`**: Traverses the version graph to list all files (HNSW, Blockfiles, Sparse Indexes) associated with specific versions. [rust/garbage_collector/src/operators/list_files_at_version.rs:79-82]()
- **`ComputeVersionsToDeleteOperator`**: Applies retention policies (age and count) to the graph to mark nodes for deletion. [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs:5-7]()
- **`ComputeUnusedFilesOperator`**: Compares the set of files in "deleted" versions against files referenced by "alive" versions. [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs:11-13]()

Sources: [rust/garbage_collector/src/operators/list_files_at_version.rs:79-82](), [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs:5-7](), [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs:11-13]()

### 3. Execution (Phase 3)
Once the files and versions are identified, the orchestrator executes the cleanup:

```mermaid
sequenceDiagram
    participant O as GarbageCollectorOrchestrator
    participant S as Storage
    participant L as LogService
    participant DB as SysDb

    O->>S: DeleteUnusedFiles (Hard delete or Rename)
    Note over O,S: Based on CleanupMode
    O->>L: DeleteUnusedLogs (WAL3 GC)
    Note over O,L: Truncate log fragments up to last retained version
    O->>DB: DeleteVersionsAtSysDb
    Note over O,DB: Finalize metadata cleanup
```
Sources: [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs:154-184](), [rust/garbage_collector/src/operators/delete_unused_files.rs:70-80](), [rust/garbage_collector/src/operators/delete_unused_logs.rs:123-182]()

## Log and Fragment Reclamation

For the Write-Ahead Log (WAL3), the `DeleteUnusedLogsOperator` coordinates with the log service to truncate consumed fragments.

### MCMR (Multi-Cloud Multi-Region) Log GC
In distributed deployments, the GC service must handle replicated logs. It uses `ReplTopologyContext` to identify the correct storage wrappers and Spanner instances for the database topology.

- It computes the `LogPosition` of the oldest version being retained.
- It calls `wal3::GarbageCollector::garbage_collect_phase1_compute_garbage` to identify fragments before that position. [rust/garbage_collector/src/operators/delete_unused_logs.rs:107-110]()
- It executes the deletion across all replicas in the topology. [rust/garbage_collector/src/operators/delete_unused_logs.rs:112-115]()

Sources: [rust/garbage_collector/src/operators/delete_unused_logs.rs:124-182](), [rust/garbage_collector/src/operators/delete_unused_logs.rs:184-210]()

## Implementation Details: File Path Tracking

The service uses a specialized `FilePathSet` to track files across different segment types.

| File Category | Handling Logic |
|---------------|----------------|
| **Blockfiles** | Tracked by `prefix` and `block_id`. Formatted using `BlockManager::format_key`. |
| **HNSW Index** | Four binary files per index ID. Formatted using `HnswIndexProvider::format_key`. |
| **SPANN Index** | Raw and Quantized centroids. Formatted using `USearchIndex::format_storage_key`. |
| **Sparse Index** | Root files and all associated block IDs. |

Sources: [rust/garbage_collector/src/types.rs:79-131](), [rust/garbage_collector/src/operators/list_files_at_version.rs:109-176]()

## Operational Modes

The `CleanupMode` enum controls the destructive nature of the GC run:
1. **`DryRunV2`**: Logs the files and versions that would be deleted but performs no IO.
2. **`Rename`**: Moves files to a `gc/renamed/` prefix in storage instead of deleting them. This allows for recovery in case of bugs. [rust/garbage_collector/src/types.rs:10]()
3. **`DeleteV2`**: Permanently removes files from storage and records from SysDb.

Sources: [rust/garbage_collector/src/types.rs:12-22](), [rust/garbage_collector/src/operators/delete_unused_files.rs:91-143]()

---

# Page: Attached Functions and Work Queue

# Attached Functions and Work Queue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/tilt-setup-prebuild/pull_external_images.sh](.github/actions/tilt-setup-prebuild/pull_external_images.sh)
- [chromadb/api/functions.py](chromadb/api/functions.py)
- [examples/work_queue_config.yaml](examples/work_queue_config.yaml)
- [go/pkg/sysdb/metastore/db/dbmodel/constants.go](go/pkg/sysdb/metastore/db/dbmodel/constants.go)
- [go/pkg/sysdb/metastore/db/migrations/atlas.sum](go/pkg/sysdb/metastore/db/migrations/atlas.sum)
- [idl/chromadb/proto/workqueue.proto](idl/chromadb/proto/workqueue.proto)
- [k8s/distributed-chroma/templates/work-queue-service.yaml](k8s/distributed-chroma/templates/work-queue-service.yaml)
- [k8s/work-queue-config.yaml](k8s/work-queue-config.yaml)
- [rust/frontend-core/src/foundation.rs](rust/frontend-core/src/foundation.rs)
- [rust/garbage_collector/src/operators/compute_versions_to_delete_from_graph.rs](rust/garbage_collector/src/operators/compute_versions_to_delete_from_graph.rs)
- [rust/garbage_collector/src/operators/mod.rs](rust/garbage_collector/src/operators/mod.rs)
- [rust/types/src/operators_generated.rs](rust/types/src/operators_generated.rs)
- [rust/types/src/task.rs](rust/types/src/task.rs)
- [rust/worker/src/bin/work_queue_cli.rs](rust/worker/src/bin/work_queue_cli.rs)
- [rust/worker/src/execution/functions/count_to_file_async.rs](rust/worker/src/execution/functions/count_to_file_async.rs)
- [rust/worker/src/execution/functions/http_currents.rs](rust/worker/src/execution/functions/http_currents.rs)
- [rust/worker/src/execution/functions/http_generate.rs](rust/worker/src/execution/functions/http_generate.rs)
- [rust/worker/src/execution/functions/mod.rs](rust/worker/src/execution/functions/mod.rs)
- [rust/worker/src/execution/functions/revision_history.rs](rust/worker/src/execution/functions/revision_history.rs)
- [rust/worker/src/execution/operators/execute_task.rs](rust/worker/src/execution/operators/execute_task.rs)
- [rust/worker/src/execution/operators/queue_function.rs](rust/worker/src/execution/operators/queue_function.rs)
- [rust/worker/src/execution/orchestration/function_execution.rs](rust/worker/src/execution/orchestration/function_execution.rs)
- [rust/worker/src/fn_consumer/config.rs](rust/worker/src/fn_consumer/config.rs)
- [rust/worker/src/fn_consumer/fn_consumer_manager.rs](rust/worker/src/fn_consumer/fn_consumer_manager.rs)
- [rust/worker/src/fn_consumer/mod.rs](rust/worker/src/fn_consumer/mod.rs)
- [rust/worker/src/fn_consumer/server.rs](rust/worker/src/fn_consumer/server.rs)
- [rust/worker/src/work_queue/mod.rs](rust/worker/src/work_queue/mod.rs)
- [rust/worker/src/work_queue/server.rs](rust/worker/src/work_queue/server.rs)
- [rust/worker/src/work_queue/state.rs](rust/worker/src/work_queue/state.rs)
- [rust/worker/src/work_queue/tests/integration.rs](rust/worker/src/work_queue/tests/integration.rs)
- [rust/worker/src/work_queue/types.rs](rust/worker/src/work_queue/types.rs)
- [rust/worker/src/work_queue/work_queue_client.rs](rust/worker/src/work_queue/work_queue_client.rs)
- [rust/worker/src/work_queue/work_queue_manager.rs](rust/worker/src/work_queue/work_queue_manager.rs)
- [rust/worker/src/work_queue/work_queue_server.rs](rust/worker/src/work_queue/work_queue_server.rs)

</details>



The Attached Functions system allows users to register logic that runs automatically on collection data, typically triggered during or after the compaction process. This system supports both synchronous execution (blocking compaction) and asynchronous execution (offloaded to a work queue). The **Work Queue** service provides a persistent, distributed mechanism for managing these asynchronous tasks, ensuring they are executed by the **Function Consumer** even if individual worker nodes fail.

## System Overview and Data Flow

Attached functions operate as a transformation pipeline. When data is written to an "input collection," the system triggers functions that process the new records and optionally write results to an "output collection."

### High-Level Component Mapping
The following diagram maps natural language concepts to their specific implementation entities in the codebase.

**Attached Function Component Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        AF["Attached Function"]
        WQ["Work Queue"]
        FC["Function Consumer"]
        Builtin["Built-in Logic"]
    end

    subgraph "Code Entity Space"
        AF_Model["types::AttachedFunction"]
        WQ_Manager["WorkQueueManager"]
        FC_Manager["FnConsumerManager"]
        AF_Executor["AttachedFunctionExecutor"]
        AF_Op["ExecuteAttachedFunctionOperator"]
    end

    AF --- AF_Model
    WQ --- WQ_Manager
    FC --- FC_Manager
    Builtin --- AF_Executor
    AF_Op --- AF_Executor
```
Sources: [rust/types/src/task.rs:80-125](), [rust/worker/src/work_queue/work_queue_manager.rs:72-101](), [rust/worker/src/fn_consumer/fn_consumer_manager.rs:122-128](), [rust/worker/src/execution/operators/execute_task.rs:37-52]()

### Data Flow
1.  **Registration**: A client calls `attach_function` on a collection [chromadb/api/functions.py:10-11](). The **Coordinator** validates the request and stores the function metadata in **SysDB** [go/pkg/sysdb/metastore/db/migrations/20250303211712.sql:1-2]().
2.  **Triggering**: During compaction, the system identifies attached functions for the segment being compacted.
3.  **Queueing (Async)**: For asynchronous functions, a record is pushed to the **Work Queue** [rust/worker/src/work_queue/work_queue_manager.rs:20-26]().
4.  **Consumption**: The **FnConsumerManager** polls the work queue [rust/worker/src/fn_consumer/fn_consumer_manager.rs:153-162]().
5.  **Execution**: The **ExecuteAttachedFunctionOperator** invokes the specific `AttachedFunctionExecutor` [rust/worker/src/execution/operators/execute_task.rs:186-192]().
6.  **Persistence**: Results are written to the output collection, and the `completion_offset` is updated in SysDB [go/pkg/sysdb/metastore/db/migrations/20250303211712.sql:1-2]().

## Work Queue Service

The Work Queue is a stateful service responsible for the reliable delivery of tasks to consumers. It is implemented in Rust and uses a Parquet-based persistence layer on top of the configured storage backend (e.g., S3).

### WorkQueueManager
The `WorkQueueManager` handles the core logic of task lifecycle:
-   **State Management**: It maintains a `QueueState` containing a `VecDeque` of `WorkQueueRecord` for FIFO ordering [rust/worker/src/work_queue/state.rs:28-39]().
-   **Persistence**: It periodically serializes the queue state to Parquet and saves it to storage using ETags to ensure only one manager is active at a time (leader election via storage) [rust/worker/src/work_queue/work_queue_manager.rs:142-191]().
-   **Deduplication**: It uses a `dedup_index` mapping `(fn_id, input_coll_id)` to ensure redundant work isn't queued if a previous task for the same collection version is already pending [rust/worker/src/work_queue/state.rs:32]().

### Work Queue Messages
| Message | Role |
| :--- | :--- |
| `PushWorkMessage` | Adds a new task to the queue with a `compaction_offset` [rust/worker/src/work_queue/work_queue_manager.rs:20-26](). |
| `GetWorkMessage` | Requests a batch of tasks for a consumer [rust/worker/src/work_queue/work_queue_manager.rs:39-44](). |
| `FinishWorkMessage` | Signals completion and provides a new `completion_offset` [rust/worker/src/work_queue/work_queue_manager.rs:30-35](). |

Sources: [rust/worker/src/work_queue/work_queue_manager.rs:1-101](), [rust/worker/src/work_queue/state.rs:1-117]()

## Function Consumer

The `FnConsumerManager` is a background component that bridges the Work Queue and the execution engine.

-   **Polling**: It runs a loop that checks for available capacity and fetches tasks via the `WorkQueueClient` [rust/worker/src/fn_consumer/fn_consumer_manager.rs:202-206]().
-   **Orchestration**: When a task is received, it dispatches a `FunctionExecutionContext` [rust/worker/src/execution/orchestration/function_execution.rs:50-52]().
-   **Concurrency Control**: It limits the number of active workers based on `max_concurrent_workers` configuration [rust/worker/src/fn_consumer/fn_consumer_manager.rs:158]().

Sources: [rust/worker/src/fn_consumer/fn_consumer_manager.rs:1-200](), [rust/worker/src/execution/orchestration/function_execution.rs:1-100]()

## Built-in Function Types

Chroma provides several built-in function executors that implement the `AttachedFunctionExecutor` trait [rust/worker/src/execution/operators/execute_task.rs:37-52]().

| Function ID / Name | Description | Code Entity |
| :--- | :--- | :--- |
| `FUNCTION_STATISTICS_ID` | Computes statistical aggregates over collection data. | `StatisticsFunctionExecutor` [rust/worker/src/execution/operators/execute_task.rs:26]() |
| `FUNCTION_REVISION_HISTORY_ID` | Tracks changes to records over time. | `RevisionHistoryExecutor` [rust/worker/src/execution/operators/execute_task.rs:26]() |
| `FUNCTION_HTTP_GENERATE_ID` | Sends collection data to an external HTTP endpoint for processing (e.g., LLM generation). | `HttpGenerateExecutor` [rust/worker/src/execution/functions/http_generate.rs:61-68]() |
| `FUNCTION_HTTP_CURRENTS_ID` | Syncs collection state to an external system. | `HttpCurrentsExecutor` [rust/worker/src/execution/operators/execute_task.rs:25]() |
| `FUNCTION_COUNT_TO_FILE_ASYNC_ID` | Asynchronously writes record counts to a file in S3. | `CountToFileAsyncExecutor` [rust/worker/src/execution/operators/execute_task.rs:25]() |
| `FUNCTION_RECORD_COUNTER_ID` | A simple counting attached function that maintains a running total of records processed. | `CountAttachedFunction` [rust/worker/src/execution/operators/execute_task.rs:57-157]() |
| `FUNCTION_DUMMY_ASYNC_ID` | A dummy attached function for testing that logs a message and returns empty output. | `DummyAttachedFunction` [rust/worker/src/execution/operators/execute_task.rs:160-181]()

### HttpGenerateExecutor Details
The `HttpGenerateExecutor` is a complex executor that facilitates integration with external workers (like Modal). It:
1.  Batches records into `GenerateRequest` objects [rust/worker/src/execution/functions/http_generate.rs:45-47]().
2.  POSTs to a `/generate` endpoint and receives a `call_id` [rust/worker/src/execution/functions/http_generate.rs:154-197]().
3.  Polls a `/status/{call_id}` endpoint until completion [rust/worker/src/execution/functions/http_generate.rs:199-201]().

Sources: [rust/worker/src/execution/operators/execute_task.rs:1-181](), [rust/worker/src/execution/functions/http_generate.rs:1-201]()

## System Database (SysDB) Integration

The Go-based SysDB coordinator manages the lifecycle of attached functions in the metadata layer.

-   **Creation**: The `CreateAttachedFunction` method in the SysDB client handles the creation of attached functions, including setting up the output collection and marking the function as ready [go/pkg/sysdb/metastore/db/migrations/20250303211712.sql:1-2]().
-   **Offset Tracking**: SysDB tracks the `completion_offset` for every attached function. The `UpdateAttachedFunctionCompletionOffset` method ensures that offsets only move forward and manages the `heap_entry_pending` flag to trigger re-execution if the collection advances [go/pkg/sysdb/metastore/db/migrations/20250303211712.sql:1-2]().

**SysDB Task Interaction**
```mermaid
sequenceDiagram
    participant C as Coordinator
    participant DB as SysDB
    participant H as S3HeapService

    C->>DB: CreateAttachedFunction(AttachedFunction)
    Note over C,DB: SysDB creates output collection and sets is_ready=false
    C->>H: Register(CollectionID, FunctionID)
    C->>DB: FinishCreateAttachedFunction(AttachedFunctionID, output_schema)
    Note over C,DB: SysDB sets is_ready=true
```
Sources: [go/pkg/sysdb/metastore/db/migrations/20250303211712.sql:1-2](), [go/pkg/sysdb/metastore/db/migrations/20250307212458.sql:1-2]()

---

# Page: Data Operations

# Data Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/api/rust.py](chromadb/api/rust.py)
- [go/pkg/sysdb/grpc/proto_model_convert.go](go/pkg/sysdb/grpc/proto_model_convert.go)
- [idl/chromadb/proto/chroma.proto](idl/chromadb/proto/chroma.proto)
- [rust/frontend/src/executor/local.rs](rust/frontend/src/executor/local.rs)
- [rust/frontend/src/impls/in_memory_frontend.rs](rust/frontend/src/impls/in_memory_frontend.rs)
- [rust/frontend/src/impls/service_based_frontend.rs](rust/frontend/src/impls/service_based_frontend.rs)
- [rust/frontend/src/server.rs](rust/frontend/src/server.rs)
- [rust/frontend/tests/proptest_helpers/arbitrary.rs](rust/frontend/tests/proptest_helpers/arbitrary.rs)
- [rust/python_bindings/src/bindings.rs](rust/python_bindings/src/bindings.rs)
- [rust/sysdb/src/sqlite.rs](rust/sysdb/src/sqlite.rs)
- [rust/types/src/api_types.rs](rust/types/src/api_types.rs)
- [rust/types/src/collection.rs](rust/types/src/collection.rs)
- [rust/worker/src/execution/functions/statistics.rs](rust/worker/src/execution/functions/statistics.rs)
- [rust/worker/src/execution/operators/knn_hnsw.rs](rust/worker/src/execution/operators/knn_hnsw.rs)
- [rust/worker/src/execution/operators/knn_merge.rs](rust/worker/src/execution/operators/knn_merge.rs)
- [rust/worker/src/execution/operators/mod.rs](rust/worker/src/execution/operators/mod.rs)
- [rust/worker/src/execution/orchestration/attached_function_orchestrator.rs](rust/worker/src/execution/orchestration/attached_function_orchestrator.rs)
- [rust/worker/src/execution/orchestration/compact.rs](rust/worker/src/execution/orchestration/compact.rs)
- [rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs](rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs)
- [rust/worker/src/execution/orchestration/mod.rs](rust/worker/src/execution/orchestration/mod.rs)

</details>



This page provides an overview of data operations in ChromaDB, covering the complete lifecycle of data from ingestion through querying to compaction. Data operations encompass write operations (add, update, upsert, delete), read operations (get, query, search, count), and background maintenance operations (compaction, garbage collection).

For information about the underlying storage layer, see [Storage Layer](#7). For details about specific services (Log Service, Query Service, Compaction Service), see [Core Services](#5).

---

## Data Flow Architecture

ChromaDB follows a **log-structured merge tree (LSM)** pattern where writes are immediately appended to a write-ahead log (WAL), reads merge compacted data from storage with recent uncompacted log entries, and background compaction consolidates log entries into optimized segment files.

### Natural Language to Code Entity Mapping

This diagram maps the high-level data operations to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Ingest["Data Ingestion"]
        Retrieval["Vector Search"]
        Maintenance["Compaction"]
        Management["Tenant/Database Management"]
    end

    subgraph "Code Entity Space"
        Ingest --> AddMethod["Frontend::add()<br/>rust/frontend/src/impls/service_based_frontend.rs"]
        Ingest --> PushLogs["Log::push_logs()<br/>chroma_log::Log"]
        
        Retrieval --> QueryMethod["Frontend::query()<br/>rust/frontend/src/impls/service_based_frontend.rs"]
        Retrieval --> Worker["WorkerServer<br/>rust/worker/src/server.rs"]
        Retrieval --> KnnOrch["KnnOrchestrator<br/>rust/worker/src/execution/orchestration/knn.rs"]
        
        Maintenance --> CompactionMgr["CompactionManager<br/>rust/worker/src/compactor/compaction_manager.rs"]
        Maintenance --> CompactOrch["CompactionOrchestrator<br/>rust/worker/src/execution/orchestration/compact.rs"]

        Management --> CreateTenant["Frontend::create_tenant()<br/>rust/frontend/src/impls/service_based_frontend.rs"]
        Management --> CreateDatabase["Frontend::create_database()<br/>rust/frontend/src/impls/service_based_frontend.rs"]
        Management --> SysDb["SysDb<br/>chroma_sysdb::SysDb"]
    end
```
Sources: [rust/frontend/src/impls/service_based_frontend.rs:39-57](), [rust/frontend/src/impls/service_based_frontend.rs:136-137](), [rust/worker/src/server.rs:61-85](), [rust/worker/src/execution/orchestration/compact.rs:380-400](), [rust/worker/src/compactor/compaction_manager.rs:115-122](), [rust/sysdb/src/sqlite.rs:68-90](), [rust/sysdb/src/sqlite.rs:73-74]()

### Overall Data Flow Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        Client["Client<br/>(Python/JS/Rust)"]
    end
    
    subgraph "Frontend Service"
        FE["FrontendServer<br/>rust/frontend/src/server.rs"]
        Auth["Authentication<br/>frontend_core::auth"]
        Quota["QuotaEnforcer<br/>crate::quota"]
    end
    
    subgraph "Write Path"
        LogService["Log Service<br/>chroma_log::Log"]
        SysDB_W["SysDb<br/>(Write Metadata)"]
    end
    
    subgraph "Read Path"
        QueryService["WorkerServer<br/>rust/worker/src/server.rs"]
        FetchLogOp["FetchLogOperator<br/>rust/worker/src/execution/operators/fetch_log.rs"]
        KnnMergeOp["KnnMergeOperator<br/>rust/worker/src/execution/operators/knn_merge.rs"]
        SysDB_R["SysDb<br/>(Read Metadata)"]
    end
    
    subgraph "Background Processing"
        CompactionMgr["CompactionManager<br/>rust/worker/src/compactor/compaction_manager.rs"]
        Scheduler["Scheduler<br/>rust/worker/src/compactor/scheduler.rs"]
        CompactOrch["CompactionOrchestrator<br/>rust/worker/src/execution/orchestration/compact.rs"]
        AttachedFnOrch["AttachedFunctionOrchestrator<br/>rust/worker/src/execution/orchestration/attached_function_orchestrator.rs"]
        WorkQueue["WorkQueueClient<br/>rust/worker/src/work_queue/work_queue_client.rs"]
    end
    
    Client -- "API Calls" --> FE
    FE -- "Auth/Quota" --> Auth
    FE -- "Auth/Quota" --> Quota

    FE -- "Write Request (Add/Update/Upsert/Delete)" --> LogService
    LogService -- "Update Collection Metadata" --> SysDB_W

    FE -- "Read Request (Query/Get/Count)" --> QueryService
    QueryService -- "Fetch Logs" --> FetchLogOp
    QueryService -- "Merge Results" --> KnnMergeOp
    QueryService -- "Get Collection/Segment Info" --> SysDB_R
    
    CompactionMgr -- "Schedule Compaction" --> Scheduler
    Scheduler -- "Trigger Compaction" --> CompactOrch
    CompactOrch -- "Fetch Logs" --> FetchLogOp
    CompactOrch -- "Apply Logs to Segments" --> SysDB_W
    CompactOrch -- "Execute Attached Functions" --> AttachedFnOrch
    AttachedFnOrch -- "Queue Async Functions" --> WorkQueue
```
Sources: [rust/frontend/src/server.rs:1-74](), [rust/frontend/src/impls/service_based_frontend.rs:136-137](), [rust/worker/src/server.rs:61-85](), [rust/worker/src/execution/operators/fetch_log.rs:39-40](), [rust/worker/src/execution/operators/knn_merge.rs:1-2](), [rust/worker/src/compactor/compaction_manager.rs:115-122](), [rust/worker/src/compactor/scheduler.rs:72-91](), [rust/worker/src/execution/orchestration/compact.rs:380-400](), [rust/worker/src/execution/orchestration/attached_function_orchestrator.rs:78-103](), [rust/worker/src/work_queue/work_queue_client.rs:1-2]()

---

## Key Components in Data Operations

### Frontend Service
The `FrontendServer` in [rust/frontend/src/server.rs:7] handles all client-facing API operations. It performs authentication via `AuthenticateAndAuthorize` [rust/frontend/src/server.rs:66]() and quota enforcement via `QuotaEnforcer` [rust/frontend/src/server.rs:69](), and routes operations to appropriate backend services.

### Query Service
The `WorkerServer` in [rust/worker/src/server.rs:61-85]() executes read operations by merging compacted segments with recent log entries. It orchestrates complex plans like `KnnOrchestrator`, `SparseKnnOrchestrator`, and `SpannKnnOrchestrator` [rust/worker/src/server.rs:38-44]().

### Compaction Service
The `CompactionManager` in [rust/worker/src/compactor/compaction_manager.rs:115-122]() coordinates background compaction jobs. It uses a `Scheduler` [rust/worker/src/compactor/scheduler.rs:72-91]() to determine which collections need maintenance based on uncompacted log volume.

---

## Write Operations Overview

Writes follow a **fast-path, log-append model**. All mutations (`add`, `update`, `upsert`, `delete`) are converted to `OperationRecord` entries and appended to the log service. The `Frontend` trait defines these operations, implemented by `ServiceBasedFrontend` [rust/frontend/src/impls/service_based_frontend.rs:133-134]().

### Write Operation Mapping

| Operation | Client Method | Frontend Method | Code Entity |
|-----------|---------------|-----------------|-------------|
| **add** | `Collection.add()` | `Frontend::add()` | `AddCollectionRecordsRequest` [rust/frontend/src/impls/service_based_frontend.rs:32]() |
| **update** | `Collection.update()` | `Frontend::update()` | `UpdateCollectionRecordsRequest` [rust/frontend/src/impls/service_based_frontend.rs:53]() |
| **upsert** | `Collection.upsert()` | `Frontend::upsert()` | `UpsertCollectionRecordsRequest` [rust/frontend/src/impls/service_based_frontend.rs:55]() |
| **delete** | `Collection.delete()` | `Frontend::delete()` | `DeleteCollectionRecordsRequest` [rust/frontend/src/impls/service_based_frontend.rs:40]() |

Sources: [rust/frontend/src/impls/service_based_frontend.rs:32-55](), [rust/python_bindings/src/bindings.rs:104-111]()

### Write Path Sequence

```mermaid
sequenceDiagram
    participant Client as Python Client
    participant FE as FrontendServer
    participant Log as Log Service
    participant SysDB as SysDb

    Client->>FE: add(ids, embeddings, metadatas)
    activate FE
    FE->>FE: Validate input (e.g., `validate_name` [rust/types/src/api_types.rs:20]())
    FE->>Log: push_logs(OperationRecord[]) [rust/frontend/src/impls/service_based_frontend.rs:11]
    activate Log
    Log-->>FE: LogOffset
    deactivate Log
    FE->>SysDB: Update collection `log_position` [rust/sysdb/src/sqlite.rs:300-301]()
    activate SysDB
    SysDB-->>FE: Success
    deactivate SysDB
    FE-->>Client: Success
    deactivate FE
```
Sources: [rust/frontend/src/impls/service_based_frontend.rs:11](), [rust/types/src/api_types.rs:20](), [rust/sysdb/src/sqlite.rs:300-301]()

For details, see [Write Path and Log Append](#6.2).

---

## Read Operations Overview

Reads **merge two data sources** to provide consistent views: (1) compacted segments in storage, and (2) recent uncompacted log records. The `Frontend::get()`, `Frontend::query()`, and `Frontend::search()` methods handle these operations [rust/frontend/src/impls/service_based_frontend.rs:48-52]().

### Read Consistency Levels
ChromaDB supports different `ReadLevel` options in [rust/types/src/api_types.rs:18]():
- `INDEX_AND_WAL`: (Default) Read from both compacted index and WAL.
- `INDEX_ONLY`: Read only from the compacted index (faster, but potentially stale).
- `INDEX_AND_BOUNDED_WAL`: Read from index and a limited number of WAL entries.

Sources: [rust/types/src/api_types.rs:18](), [rust/frontend/src/impls/service_based_frontend.rs:48-52]()

For details, see [Query Execution Pipeline](#6.3).

---

## Compaction Workflow Overview

Compaction is a background process that applies accumulated log operations to segments, rebuilding indexes. The `CompactionOrchestrator` manages this process [rust/worker/src/execution/orchestration/compact.rs:380-400]().

### Compaction State Machine
The `CompactionOrchestrator` transitions through several `ExecutionState` steps [rust/worker/src/execution/orchestration/compact.rs:93-98]():
1. **Pending**: Job is initialized.
2. **Partition**: Logs are partitioned for processing.
3. **MaterializeApplyCommitFlush**: The core loop where logs are applied to `CompactWriters` [rust/worker/src/execution/orchestration/compact.rs:121-126]() and flushed to storage.
4. **Register**: The new segment version is registered with SysDB.

```mermaid
graph TD
    A[Pending] --> B{PullLogs/SourceRecord}
    B --> C[Partition]
    C --> D{MaterializeApplyCommitFlush}
    D --> E[Register]
    E --> F[Finished]
```
Sources: [rust/worker/src/execution/orchestration/compact.rs:54-71](), [rust/worker/src/execution/orchestration/compact.rs:93-98](), [rust/worker/src/execution/orchestration/compact.rs:121-126]()

For details, see [Compaction Workflow](#6.4).

---

## Attached Functions

ChromaDB supports **Attached Functions** that run automatically on collection data during compaction. These functions are managed by the `AttachedFunctionOrchestrator` [rust/worker/src/execution/orchestration/attached_function_orchestrator.rs:78-103]().

- **Execution**: The `ExecuteAttachedFunctionOperator` handles the execution of these functions [rust/worker/src/execution/operators/execute_task.rs:34-37]().
- **Types**: Includes built-in functions like `statistics` [rust/worker/src/execution/functions/statistics.rs](), `revision_history`, `http_generate`, `http_currents`, and `count_to_file_async` [rust/types/src/api_types.rs:10-15]().
- **Orchestration**: Uses the `QueueFunctionOperator` to manage async execution via a work queue [rust/worker/src/execution/operators/queue_function.rs:1-2]().

Sources: [rust/worker/src/execution/orchestration/attached_function_orchestrator.rs:1-103](), [rust/worker/src/execution/operators/execute_task.rs:34-37](), [rust/worker/src/execution/functions/statistics.rs:1-2](), [rust/types/src/api_types.rs:10-15](), [rust/worker/src/execution/operators/queue_function.rs:1-2]()

---

## Sub-Topics

For detailed implementation details, see the following child pages:

- **[Multi-Tenancy and Database Management](#6.1)**: Document tenant and database management, isolation, and namespace organization.
- **[Write Path and Log Append](#6.2)**: The write path from client to log service, validation, and backpressure.
- **[Query Execution Pipeline](#6.3)**: Complete query execution flow including filtering and result merging.
- **[Compaction Workflow](#6.4)**: Log pulling, segment application, and index rebuilding.
- **[Segments and Record Management](#6.5)**: Segment types (vector, record, metadata) and lifecycle.
- **[Version Management and Collection Forking](#6.6)**: Version tracking and collection lineage in S3.

---

# Page: Multi-Tenancy and Database Management

# Multi-Tenancy and Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/test/distributed/test_task_api.py](chromadb/test/distributed/test_task_api.py)
- [go/pkg/sysdb/coordinator/coordinator.go](go/pkg/sysdb/coordinator/coordinator.go)
- [go/pkg/sysdb/coordinator/coordinator_test.go](go/pkg/sysdb/coordinator/coordinator_test.go)
- [go/pkg/sysdb/coordinator/create_task_test.go](go/pkg/sysdb/coordinator/create_task_test.go)
- [go/pkg/sysdb/coordinator/list_attached_functions_test.go](go/pkg/sysdb/coordinator/list_attached_functions_test.go)
- [go/pkg/sysdb/coordinator/model/collection.go](go/pkg/sysdb/coordinator/model/collection.go)
- [go/pkg/sysdb/coordinator/model_db_convert.go](go/pkg/sysdb/coordinator/model_db_convert.go)
- [go/pkg/sysdb/coordinator/table_catalog.go](go/pkg/sysdb/coordinator/table_catalog.go)
- [go/pkg/sysdb/coordinator/table_catalog_test.go](go/pkg/sysdb/coordinator/table_catalog_test.go)
- [go/pkg/sysdb/coordinator/task.go](go/pkg/sysdb/coordinator/task.go)
- [go/pkg/sysdb/grpc/collection_service.go](go/pkg/sysdb/grpc/collection_service.go)
- [go/pkg/sysdb/grpc/collection_service_test.go](go/pkg/sysdb/grpc/collection_service_test.go)
- [go/pkg/sysdb/grpc/task_service.go](go/pkg/sysdb/grpc/task_service.go)
- [go/pkg/sysdb/metastore/db/dao/attached_function_test.go](go/pkg/sysdb/metastore/db/dao/attached_function_test.go)
- [go/pkg/sysdb/metastore/db/dao/collection.go](go/pkg/sysdb/metastore/db/dao/collection.go)
- [go/pkg/sysdb/metastore/db/dao/collection_test.go](go/pkg/sysdb/metastore/db/dao/collection_test.go)
- [go/pkg/sysdb/metastore/db/dao/segment_test.go](go/pkg/sysdb/metastore/db/dao/segment_test.go)
- [go/pkg/sysdb/metastore/db/dao/task.go](go/pkg/sysdb/metastore/db/dao/task.go)
- [go/pkg/sysdb/metastore/db/dao/test_utils.go](go/pkg/sysdb/metastore/db/dao/test_utils.go)
- [go/pkg/sysdb/metastore/db/dbmodel/collection.go](go/pkg/sysdb/metastore/db/dbmodel/collection.go)
- [go/pkg/sysdb/metastore/db/dbmodel/mocks/IAttachedFunctionDb.go](go/pkg/sysdb/metastore/db/dbmodel/mocks/IAttachedFunctionDb.go)
- [go/pkg/sysdb/metastore/db/dbmodel/mocks/ICollectionDb.go](go/pkg/sysdb/metastore/db/dbmodel/mocks/ICollectionDb.go)
- [go/pkg/sysdb/metastore/db/dbmodel/task.go](go/pkg/sysdb/metastore/db/dbmodel/task.go)
- [idl/chromadb/proto/coordinator.proto](idl/chromadb/proto/coordinator.proto)
- [rust/sysdb/src/sysdb.rs](rust/sysdb/src/sysdb.rs)
- [rust/sysdb/src/test_sysdb.rs](rust/sysdb/src/test_sysdb.rs)

</details>



This document describes ChromaDB's multi-tenancy architecture and database management system. It covers the hierarchical organization of tenants, databases, and collections, as well as the API endpoints and internal implementations for managing these entities. This page focuses on the administrative layer that provides isolation and namespace organization for data.

For information about collection management and data operations within databases, see [Data Operations](#6). For details on the System Database (SysDB) service architecture, see [System Database (SysDB)](#5.1).

---

## Hierarchical Resource Model

ChromaDB organizes data in a three-tier hierarchy: **Tenant → Database → Collection**. Each level provides a namespace boundary with specific access control and isolation properties.

### Resource Hierarchy Diagram

```mermaid
graph TB
    Tenant["Tenant<br/>(id: string)<br/>(resource_name: optional string)<br/>(last_compaction_time: int64)"]
    Database1["Database<br/>(id: UUID)<br/>(name: string)<br/>(tenant_id: string)"]
    Database2["Database<br/>(id: UUID)<br/>(name: string)<br/>(tenant_id: string)"]
    Collection1["Collection<br/>(id: UUID)<br/>(name: string)<br/>(database_id: string)<br/>(tenant: string)<br/>(database: string)"]
    Collection2["Collection<br/>(id: UUID)<br/>(name: string)<br/>(database_id: string)<br/>(tenant: string)<br/>(database: string)"]
    Collection3["Collection<br/>(id: UUID)<br/>(name: string)<br/>(database_id: string)<br/>(tenant: string)<br/>(database: string)"]
    
    Tenant -->|1:N| Database1
    Tenant -->|1:N| Database2
    Database1 -->|1:N| Collection1
    Database1 -->|1:N| Collection2
    Database2 -->|1:N| Collection3
```

**Sources:** [rust/types/src/api_types.rs:211-222](), [rust/types/src/collection.rs:1-50](), [go/pkg/sysdb/coordinator/model/collection.go:1-30]()

---

## Tenant Management

Tenants are the top-level isolation boundary in ChromaDB. Each tenant represents an independent namespace with its own databases and collections.

### Tenant Data Model

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Globally unique tenant identifier (minimum 3 characters) |
| `resource_name` | optional string | Human-friendly name for external systems |
| `last_compaction_time` | int64 | Timestamp for compaction scheduling |

The tenant ID serves as the primary identifier and must be globally unique across the entire ChromaDB deployment. The optional `resource_name` field can be set once to provide a more readable identifier for integration with external systems.

**Sources:** [rust/types/src/api_types.rs:211-222](), [go/pkg/sysdb/metastore/db/dbmodel/tenant.go:1-10]()

### Tenant API Endpoints

```mermaid
graph LR
    Client["HTTP Client"]
    
    CreateTenant["POST /api/v2/tenants<br/>CreateTenantPayload"]
    GetTenant["GET /api/v2/tenants/{tenant_name}<br/>"]
    UpdateTenant["PATCH /api/v2/tenants/{tenant_name}<br/>UpdateTenantPayload"]
    
    Client --> CreateTenant
    Client --> GetTenant
    Client --> UpdateTenant
    
    CreateTenant --> Response1["CreateTenantResponse"]
    GetTenant --> Response2["GetTenantResponse<br/>(name, resource_name)"]
    UpdateTenant --> Response3["UpdateTenantResponse"]
```

**Sources:** [rust/frontend/src/server.rs:141-143](), [rust/frontend/src/server.rs:180-182]()

### Tenant Operations

#### Create Tenant

Creates a new tenant with a unique name. The operation validates that the name is at least 3 characters long.

- **HTTP Endpoint:** `POST /api/v2/tenants`
- **Request Type:** `CreateTenantRequest`
- **Implementation:** [rust/frontend/src/impls/service_based_frontend.rs:381-386]()
- **SysDB Method:** `SysDb::create_tenant(tenant_name: String)` [rust/sysdb/src/sysdb.rs:111-120]()
- **Error Cases:**
  - `CreateTenantError::AlreadyExists` if tenant name already exists
  - Validation error if name is less than 3 characters

**Sources:** [rust/types/src/api_types.rs:209-243](), [rust/sysdb/src/sysdb.rs:111-120](), [go/pkg/sysdb/coordinator/table_catalog.go:219-243]()

#### Get Tenant

Retrieves tenant information by name.

- **HTTP Endpoint:** `GET /api/v2/tenants/{tenant_name}`
- **Request Type:** `GetTenantRequest`
- **Response Type:** `GetTenantResponse` containing name and optional resource_name
- **Implementation:** [rust/frontend/src/impls/service_based_frontend.rs:388-393]()
- **Error Cases:**
  - `GetTenantError::NotFound` if tenant does not exist

**Sources:** [rust/types/src/api_types.rs:245-298](), [rust/sysdb/src/sysdb.rs:122-131](), [go/pkg/sysdb/coordinator/table_catalog.go:245-260]()

#### Update Tenant

Sets the resource name for a tenant. This operation can only be performed once per tenant.

- **HTTP Endpoint:** `PATCH /api/v2/tenants/{tenant_name}`
- **Request Type:** `UpdateTenantRequest` with `resource_name` field
- **Implementation:** [rust/frontend/src/impls/service_based_frontend.rs:395-406]()
- **SysDB Method:** `SysDb::update_tenant(tenant_id: String, resource_name: String)` [rust/sysdb/src/sysdb.rs:133-143]()
- **Error Cases:**
  - `UpdateTenantError::NotFound` if tenant does not exist
  - `UpdateTenantError::FailedToSetResourceName` if resource name already set

**Sources:** [rust/types/src/api_types.rs:299-348](), [rust/sysdb/src/sysdb.rs:133-143]()

---

## Database Management

Databases provide the second level of organization within a tenant. Each database contains collections and is identified by both a UUID and a human-readable name.

### Database Data Model

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Unique database identifier |
| `name` | string | Database name (minimum 3 characters) |
| `tenant` | string | Parent tenant identifier |

The database name must be unique within a tenant and must be at least 3 characters long. The default database is named `"default_database"` under the default tenant `"default_tenant"`.

**Sources:** [rust/types/src/api_types.rs:416-455](), [go/pkg/sysdb/metastore/db/dbmodel/database.go:1-15]()

### Database API Endpoints

```mermaid
graph LR
    Client["HTTP Client"]
    
    CreateDB["POST /api/v2/tenants/{tenant}/databases<br/>CreateDatabasePayload"]
    ListDB["GET /api/v2/tenants/{tenant}/databases<br/>?limit&offset"]
    GetDB["GET /api/v2/tenants/{tenant}/databases/{database}"]
    DeleteDB["DELETE /api/v2/tenants/{tenant}/databases/{database}"]
    
    Client --> CreateDB
    Client --> ListDB
    Client --> GetDB
    Client --> DeleteDB
    
    CreateDB --> CreateResp["CreateDatabaseResponse"]
    ListDB --> ListResp["ListDatabasesResponse<br/>(array of Database)"]
    GetDB --> GetResp["GetDatabaseResponse<br/>(Database)"]
    DeleteDB --> DeleteResp["DeleteDatabaseResponse"]
```

**Sources:** [rust/frontend/src/server.rs:144-147](), [rust/frontend/src/server.rs:184-187]()

### Database Operations

#### Create Database

Creates a new database within a tenant. Validates the tenant exists and the database name meets minimum length requirements.

- **HTTP Endpoint:** `POST /api/v2/tenants/{tenant}/databases`
- **Request Type:** `CreateDatabaseRequest` with fields:
  - `database_id`: UUID (generated)
  - `tenant_id`: string
  - `database_name`: DatabaseName (minimum 3 characters)
- **Implementation:** [rust/frontend/src/impls/service_based_frontend.rs:408-420]()
- **Validation:** Name validation via `validate_name()` function
- **SysDB Method:** `SysDb::create_database(database_id: Uuid, database_name: DatabaseName, tenant: String)` [rust/sysdb/src/sysdb.rs:145-165]()
- **Error Cases:**
  - `CreateDatabaseError::AlreadyExists` if database name exists in tenant
  - Validation error if name is less than 3 characters
  - Error if tenant does not exist

**Sources:** [rust/types/src/api_types.rs:350-414](), [rust/sysdb/src/sysdb.rs:145-165](), [go/pkg/sysdb/coordinator/table_catalog.go:105-150]()

#### List Databases

Returns paginated list of databases for a tenant.

- **HTTP Endpoint:** `GET /api/v2/tenants/{tenant}/databases`
- **Query Parameters:**
  - `limit`: optional u32
  - `offset`: u32 (default: 0)
- **Request Type:** `ListDatabasesRequest`
- **Response Type:** `Vec<Database>`
- **Implementation:** [rust/frontend/src/impls/service_based_frontend.rs:422-434]()
- **SysDB Method:** `SysDb::list_databases(tenant_id: String, limit: Option<u32>, offset: u32)` [rust/sysdb/src/sysdb.rs:167-178]()

**Sources:** [rust/types/src/api_types.rs:457-499](), [rust/sysdb/src/sysdb.rs:167-178](), [go/pkg/sysdb/coordinator/table_catalog.go:167-177]()

#### Get Database

Retrieves a specific database by name within a tenant.

- **HTTP Endpoint:** `GET /api/v2/tenants/{tenant}/databases/{database}`
- **Request Type:** `GetDatabaseRequest`
- **Response Type:** `Database`
- **Implementation:** [rust/frontend/src/impls/service_based_frontend.rs:436-447]()
- **SysDB Method:** `SysDb::get_database(database_name: DatabaseName, tenant: String)` [rust/sysdb/src/sysdb.rs:180-190]()
- **Error Cases:**
  - `GetDatabaseError::NotFound` if database does not exist

**Sources:** [rust/types/src/api_types.rs:501-546](), [rust/sysdb/src/sysdb.rs:180-190](), [go/pkg/sysdb/coordinator/table_catalog.go:152-165]()

#### Delete Database

Soft-deletes a database and all its collections. The deletion is a two-phase process:

1. **Soft Delete:** Marks the database and all its collections as deleted
2. **Hard Delete:** Background cleanup removes metadata after a cutoff time

- **HTTP Endpoint:** `DELETE /api/v2/tenants/{tenant}/databases/{database}`
- **Request Type:** `DeleteDatabaseRequest`
- **Implementation:** [rust/frontend/src/impls/service_based_frontend.rs:449-460]()
- **SysDB Method:** `SysDb::delete_database(database_name: DatabaseName, tenant: String)` [rust/sysdb/src/sysdb.rs:192-202]()
- **Cascade Behavior:** Automatically soft-deletes all collections in the database [go/pkg/sysdb/coordinator/table_catalog.go:189-209]()
- **Error Cases:**
  - `DeleteDatabaseError::NotFound` if database does not exist

The hard deletion is performed by calling `SysDb::finish_database_deletion(cutoff_time)` [rust/sysdb/src/sysdb.rs:204-213]() which permanently removes databases that have been soft-deleted before the cutoff time.

**Sources:** [rust/types/src/api_types.rs:548-606](), [rust/sysdb/src/sysdb.rs:192-213](), [go/pkg/sysdb/coordinator/table_catalog.go:179-216](), [idl/chromadb/proto/coordinator.proto:50-56]()

---

## Implementation Architecture

The multi-tenancy and database management system is implemented across multiple layers, from HTTP API endpoints to database storage.

### Implementation Stack Diagram

```mermaid
graph TB
    subgraph "API Layer"
        Routes["HTTP Routes<br/>rust/frontend/src/server.rs"]
        Handlers["Route Handlers<br/>async fn create_tenant()<br/>async fn create_database()"]
    end
    
    subgraph "Frontend Service Layer"
        Frontend["ServiceBasedFrontend<br/>rust/frontend/src/impls/service_based_frontend.rs"]
        CreateTenantImpl["create_tenant(CreateTenantRequest)"]
        CreateDBImpl["create_database(CreateDatabaseRequest)"]
    end
    
    subgraph "SysDB Abstraction"
        SysDbEnum["SysDb enum<br/>rust/sysdb/src/sysdb.rs"]
        SysDbMethods["create_tenant(name)<br/>create_database(id, name, tenant)"]
    end
    
    subgraph "Backend Implementations"
        SqliteSysDb["SqliteSysDb<br/>rust/sysdb/src/sqlite.rs"]
        GrpcSysDb["GrpcSysDb<br/>rust/sysdb/src/sysdb.rs"]
    end
    
    subgraph "Go SysDB Service"
        GrpcServer["Server<br/>go/pkg/sysdb/grpc/collection_service.go"]
        Coordinator["Coordinator<br/>go/pkg/sysdb/coordinator/coordinator.go"]
        Catalog["Catalog (TableCatalog)<br/>go/pkg/sysdb/coordinator/table_catalog.go"]
    end
    
    Routes --> Handlers
    Handlers --> Frontend
    Frontend --> CreateTenantImpl
    Frontend --> CreateDBImpl
    
    CreateTenantImpl --> SysDbEnum
    CreateDBImpl --> SysDbEnum
    
    SysDbEnum --> SysDbMethods
    SysDbMethods --> SqliteSysDb
    SysDbMethods --> GrpcSysDb
    
    GrpcSysDb --> GrpcServer
    GrpcServer --> Coordinator
    Coordinator --> Catalog
```

**Sources:** [rust/frontend/src/server.rs:1-173](), [rust/frontend/src/impls/service_based_frontend.rs:381-460](), [rust/sysdb/src/sysdb.rs:101-213](), [go/pkg/sysdb/coordinator/table_catalog.go:1-100]()

### SysDB Abstraction Layer

The `SysDb` enum provides a unified interface across different storage backends:

```rust
pub enum SysDb {
    Grpc(GrpcSysDb),      // Distributed mode with gRPC to Go service
    Sqlite(SqliteSysDb),  // Local mode with SQLite
    Test(TestSysDb),      // Testing implementation
}
```

This abstraction allows the same frontend code to work in both local (embedded) and distributed deployments by implementing common methods like `create_tenant()` and `get_database()`.

**Sources:** [rust/sysdb/src/sysdb.rs:101-108]()

### SQLite Backend

For local/embedded deployments, `SqliteSysDb` directly accesses SQLite tables:

**Key Methods:**
- `create_database()`: [rust/sysdb/src/sqlite.rs:68-90]()
- `get_database()`: [rust/sysdb/src/sqlite.rs:92-115]()
- `list_databases()`: [rust/sysdb/src/sqlite.rs:172-208]()

**Sources:** [rust/sysdb/src/sqlite.rs:43-208]()

### gRPC/PostgreSQL Backend

For distributed deployments, the Rust frontend communicates via gRPC to the Go-based SysDB service:

**Architecture:**
1. **Rust Client (`GrpcSysDb`)**: Marshals requests to gRPC.
2. **Go gRPC Server (`Server`)**: Receives requests in `go/pkg/sysdb/grpc/collection_service.go`.
3. **Coordinator**: Business logic in `go/pkg/sysdb/coordinator/coordinator.go`.
4. **Catalog (`TableCatalog`)**: Data access layer using GORM ORM in `go/pkg/sysdb/coordinator/table_catalog.go`.

**Sources:** [go/pkg/sysdb/coordinator/table_catalog.go:31-45](), [go/pkg/sysdb/grpc/collection_service.go:60-135]()

---

## Isolation and Access Control

### Tenant Isolation

Tenants provide the primary isolation boundary in ChromaDB:

1. **Data Isolation**: All data queries are scoped by tenant_id to prevent cross-tenant access.
2. **Resource Isolation**: Quotas and rate limits are enforced per-tenant in the `FrontendServer`.
3. **Compaction Scheduling**: Each tenant tracks its own `last_compaction_time` in the SysDB.

**Sources:** [rust/frontend/src/server.rs:69-74](), [go/pkg/sysdb/coordinator/table_catalog.go:219-243](), [go/pkg/sysdb/metastore/db/dao/tenant.go:1-20]()

### Database Namespacing

Databases provide namespacing within a tenant:

1. **Name Uniqueness**: Database names must be unique within a tenant.
2. **Deletion Cascading**: Deleting a database soft-deletes all its collections.

**Sources:** [go/pkg/sysdb/coordinator/table_catalog.go:179-216](), [go/pkg/sysdb/metastore/db/dao/collection.go:31-54]()

---

## Default Values and Conventions

### Default Tenant and Database

ChromaDB uses default values for simplified single-tenant deployments:

| Constant | Value | Usage |
|----------|-------|-------|
| `DEFAULT_TENANT` | `"default_tenant"` | Default tenant for single-node mode |
| `DEFAULT_DATABASE` | `"default_database"` | Default database within a tenant |

**Sources:** [rust/python_bindings/src/bindings.rs:40-41](), [chromadb/api/rust.py:27](), [go/pkg/sysdb/coordinator/table_catalog.go:76-85]()

### Naming Validation

Both tenant names and database names must meet minimum length requirements:

- **Minimum Length:** 3 characters.
- **Validation Function:** `validate_name()` in the validators module.

**Sources:** [rust/types/src/api_types.rs:21-23](), [rust/frontend/src/server.rs:19-20]()

---

## Transaction Management and Consistency

### Database Creation

Database creation uses transactional semantics to ensure consistency:

1. Verify tenant exists.
2. Generate UUID for database.
3. Insert database record within transaction.

**Sources:** [go/pkg/sysdb/coordinator/table_catalog.go:105-150]()

### Database Deletion Lifecycle

Database deletion follows a two-phase commit pattern:

**Phase 1: Soft Delete**
1. Mark database as deleted (`is_deleted = true`).
2. Cascade soft-delete to all collections in the database.
3. Commit transaction.

**Phase 2: Hard Delete** (background cleanup)
1. `FinishDatabaseDeletionRequest` called periodically.
2. Permanently removes databases deleted before cutoff.

**Sources:** [go/pkg/sysdb/coordinator/table_catalog.go:179-216](), [idl/chromadb/proto/coordinator.proto:50-56]()

---

# Page: Write Path and Log Append

# Write Path and Log Append

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/api/rust.py](chromadb/api/rust.py)
- [chromadb/db/mixins/embeddings_queue.py](chromadb/db/mixins/embeddings_queue.py)
- [chromadb/ingest/__init__.py](chromadb/ingest/__init__.py)
- [chromadb/logservice/logservice.py](chromadb/logservice/logservice.py)
- [chromadb/segment/__init__.py](chromadb/segment/__init__.py)
- [chromadb/segment/impl/manager/distributed.py](chromadb/segment/impl/manager/distributed.py)
- [chromadb/segment/impl/manager/local.py](chromadb/segment/impl/manager/local.py)
- [chromadb/segment/impl/metadata/sqlite.py](chromadb/segment/impl/metadata/sqlite.py)
- [chromadb/segment/impl/vector/batch.py](chromadb/segment/impl/vector/batch.py)
- [chromadb/segment/impl/vector/brute_force_index.py](chromadb/segment/impl/vector/brute_force_index.py)
- [chromadb/segment/impl/vector/local_hnsw.py](chromadb/segment/impl/vector/local_hnsw.py)
- [chromadb/segment/impl/vector/local_persistent_hnsw.py](chromadb/segment/impl/vector/local_persistent_hnsw.py)
- [chromadb/test/property/test_filtering.py](chromadb/test/property/test_filtering.py)
- [chromadb/test/property/test_fork.py](chromadb/test/property/test_fork.py)
- [go/pkg/sysdb/grpc/proto_model_convert.go](go/pkg/sysdb/grpc/proto_model_convert.go)
- [idl/chromadb/proto/chroma.proto](idl/chromadb/proto/chroma.proto)
- [idl/chromadb/proto/logservice.proto](idl/chromadb/proto/logservice.proto)
- [rust/frontend/src/executor/local.rs](rust/frontend/src/executor/local.rs)
- [rust/frontend/src/impls/in_memory_frontend.rs](rust/frontend/src/impls/in_memory_frontend.rs)
- [rust/frontend/src/impls/service_based_frontend.rs](rust/frontend/src/impls/service_based_frontend.rs)
- [rust/frontend/src/server.rs](rust/frontend/src/server.rs)
- [rust/frontend/tests/proptest_helpers/arbitrary.rs](rust/frontend/tests/proptest_helpers/arbitrary.rs)
- [rust/log-service/proptest-regressions/lib.txt](rust/log-service/proptest-regressions/lib.txt)
- [rust/log-service/src/lib.rs](rust/log-service/src/lib.rs)
- [rust/log/src/grpc_log.rs](rust/log/src/grpc_log.rs)
- [rust/log/src/log.rs](rust/log/src/log.rs)
- [rust/python_bindings/src/bindings.rs](rust/python_bindings/src/bindings.rs)
- [rust/sysdb/src/sqlite.rs](rust/sysdb/src/sqlite.rs)
- [rust/types/src/api_types.rs](rust/types/src/api_types.rs)
- [rust/types/src/collection.rs](rust/types/src/collection.rs)
- [rust/wal3/src/bin/wal3-construct-garbage-from-manifest.rs](rust/wal3/src/bin/wal3-construct-garbage-from-manifest.rs)
- [rust/wal3/src/copy.rs](rust/wal3/src/copy.rs)
- [rust/wal3/src/gc.rs](rust/wal3/src/gc.rs)
- [rust/wal3/src/lib.rs](rust/wal3/src/lib.rs)
- [rust/wal3/src/manifest.rs](rust/wal3/src/manifest.rs)
- [rust/wal3/src/reader.rs](rust/wal3/src/reader.rs)
- [rust/wal3/src/writer.rs](rust/wal3/src/writer.rs)

</details>



## Purpose and Scope

This document describes how ChromaDB processes write operations (add, update, upsert, delete) from the client through to durable storage in the write-ahead log. It covers the HTTP API entry points, request validation, transformation to log records, and the mechanics of appending to the log service (WAL3).

For information about how these logs are subsequently transformed into optimized indexes, see [Compaction Workflow](#6.4). For details on the log storage format and garbage collection, see [Blockstore and Arrow Provider](#7.3). For query operations that read from both logs and segments, see [Query Execution Pipeline](#6.3).

---

## Overview

ChromaDB's write path follows a log-structured design where all mutations are first durably written to an append-only log before being acknowledged to the client. This provides strong durability guarantees while keeping write latency low. The log is later compacted asynchronously into optimized index structures.

### Write Path Flow

```mermaid
sequenceDiagram
    participant Client
    participant Frontend["FrontendServer (Axum)"]
    participant ServiceFrontend["ServiceBasedFrontend"]
    participant LogService["LogService (gRPC)"]
    participant LogWriter["LogWriter (WAL3)"]
    participant S3["S3/Object Storage"]
    
    Client->>Frontend: POST /add (JSON)
    Frontend->>Frontend: authenticate_and_authorize()
    Frontend->>ServiceFrontend: collection_add()
    ServiceFrontend->>ServiceFrontend: validate_embedding()
    ServiceFrontend->>ServiceFrontend: to_records()
    ServiceFrontend->>LogService: PushLogs(records)
    LogService->>LogService: get_log_from_handle()
    LogService->>LogWriter: append_many(messages)
    LogWriter->>LogWriter: Create Arrow RecordBatch
    LogWriter->>S3: PUT fragment/{uuid}.parquet
    LogWriter->>LogWriter: Update manifest (ETag check)
    LogWriter->>S3: PUT manifest/MANIFEST (If-Match)
    LogWriter->>LogService: mark_dirty()
    LogService-->>ServiceFrontend: log_offset
    ServiceFrontend-->>Frontend: Success
    Frontend-->>Client: 200 OK
```

Sources: [rust/frontend/src/server.rs:157-161](), [rust/frontend/src/impls/service_based_frontend.rs:483-550](), [rust/log-service/src/lib.rs:527-705](), [rust/wal3/src/writer.rs:246-261]()

---

## HTTP API Entry Points

The Rust frontend (`FrontendServer`) exposes REST endpoints for write operations on collections. These handlers are metered and subject to admission control.

| Endpoint | Handler Function | Operation Type |
|----------|-----------------|----------------|
| `POST /api/v2/tenants/{tenant}/.../add` | `collection_add` | Add new records |
| `POST /api/v2/tenants/{tenant}/.../update` | `collection_update` | Update existing records |
| `POST /api/v2/tenants/{tenant}/.../upsert` | `collection_upsert` | Add or update records |
| `POST /api/v2/tenants/{tenant}/.../delete` | `collection_delete` | Delete records |

### Request Handling Logic
Each handler in `rust/frontend/src/server.rs` performs a standardized sequence:
1. **Authentication/Authorization**: Calls `authenticate_and_authorize` to validate the `AuthzAction::Create` or `AuthzAction::Update` permissions [rust/frontend/src/server.rs:1282-1312]().
2. **Quota Enforcement**: Uses `QuotaEnforcer` to check tenant-level limits [rust/frontend/src/server.rs:411-442]().
3. **Admission Control**: Wraps the call in `AdmissionControlledService` to prevent server saturation [rust/frontend/src/server.rs:66-74]().
4. **Metering**: Instruments the call using `MeteredFutureExt` to track `WriteAction` events [rust/frontend/src/server.rs:12-15]().

Sources: [rust/frontend/src/server.rs:1282-1312](), [rust/frontend/src/server.rs:411-442](), [rust/frontend/src/impls/service_based_frontend.rs:11-16]()

---

## Request Validation and Transformation

### Embedding Validation
Before data enters the log, `ServiceBasedFrontend` ensures data integrity. If a collection has a defined dimension, all incoming embeddings must match it. If the dimension is unset, the first write defines it via `set_collection_dimension` [rust/frontend/src/impls/service_based_frontend.rs:225-276]().

### Data Transformation (to_records)
Incoming payloads are converted into `OperationRecord` structures. This process includes:
- **Embedding Encoding**: Vectors are serialized into `EmbeddingsPayload` [rust/types/src/api_types.rs:32-40]().
- **Metadata Validation**: Metadata is checked against schema constraints using `validate_metadata_vec` [rust/types/src/api_types.rs:20-23]().
- **Record Batching**: Records are grouped into a `Vec<OperationRecord>` for the gRPC push to the log service [rust/frontend/src/impls/utils.rs:1-150]().

Sources: [rust/frontend/src/impls/service_based_frontend.rs:225-276](), [rust/types/src/api_types.rs:20-40]()

---

## Log Append Operation

### Log Service gRPC Interface
The `LogService` provides the `PushLogs` RPC, which accepts a `PushLogsRequest` containing the collection ID and a list of `OperationRecord` [rust/log-service/src/lib.rs:27-37]().

### LogWriter Lifecycle and State Management
The log service manages writers using a `StateHashTable`. This table maps a `LogKey` (tenant/database/collection) to a `LogStub` [rust/log-service/src/lib.rs:79-81]().
- **Lazy Initialization**: Writers are opened on the first request via `get_log_from_handle` [rust/log-service/src/lib.rs:433-508]().
- **Keep-Alive**: Each write updates a `collect_after` timestamp. A background task closes writers that have been idle for a configured duration [rust/log-service/src/lib.rs:475-500]().

### WAL3 Fragment Creation
The `LogWriter` (WAL3 implementation) performs the following steps to append data:
1. **Batching**: Messages are accumulated into an Arrow `RecordBatch` [rust/wal3/src/writer.rs:7-13]().
2. **Parquet Serialization**: The batch is written to a Parquet file using `ArrowWriter` with LZ4 compression [rust/wal3/src/writer.rs:11-13]().
3. **Storage Upload**: The Parquet file (fragment) is uploaded to the storage backend (e.g., S3) [rust/wal3/src/interfaces/s3.rs:18-22]().
4. **Manifest Update**: The `Manifest` is updated to include the new fragment's `FragmentPointer` [rust/wal3/src/manifest.rs:74-85]().

Sources: [rust/log-service/src/lib.rs:433-508](), [rust/wal3/src/writer.rs:7-13](), [rust/wal3/src/manifest.rs:74-85]()

---

## Durability and Concurrency

### Conditional Manifest Writes
To ensure consistency across multiple writer instances, WAL3 uses **Conditional Writes**. When updating the `MANIFEST` file in S3, the writer provides the ETag of the manifest it last read. If the ETag has changed (meaning another writer appended data), the write fails with `Error::LogContentionDurable` [rust/wal3/src/lib.rs:82-83]().

### Contention Recovery
If contention is detected:
1. The `LogWriter` increments its internal `epoch` [rust/wal3/src/writer.rs:35-40]().
2. It re-reads the latest manifest from storage.
3. It retries the manifest update. This loop ensures that even with concurrent writers, no fragments are lost [rust/wal3/src/writer.rs:346-395]().

### Dirty Log Tracking
Once a write is durable, the log service calls `mark_dirty` [rust/wal3/src/writer.rs:58-60](). This records that the collection has uncompacted data at a specific `LogPosition`. The compaction service uses these markers to schedule rollup tasks [rust/log-service/src/lib.rs:807-909]().

Sources: [rust/wal3/src/lib.rs:82-87](), [rust/wal3/src/writer.rs:35-60](), [rust/log-service/src/lib.rs:807-909]()

---

## Backpressure Mechanisms

ChromaDB implements backpressure at multiple levels to protect the log and storage layers:

1. **Scorecard Admission**: The `FrontendServer` uses a `Scorecard` to limit the number of concurrent active requests per tenant or globally [rust/frontend/src/server.rs:43-51]().
2. **Batch Size Limits**: The `max_batch_size` setting limits the number of records in a single `PushLogs` request [rust/frontend/src/impls/service_based_frontend.rs:139-140]().
3. **Log Service Backoff**: If the log service is overloaded or undergoing maintenance, it returns a `tonic::Status` with a `backoff-reason` metadata key, signaling the client to use exponential backoff [rust/log-service/src/lib.rs:105-116]().
4. **Compaction-aware Backpressure**: If the log grows too large relative to compaction progress, the log service may return `GrpcPushLogsError::BackoffCompaction` [rust/log/src/grpc_log.rs:136-137]().

Sources: [rust/frontend/src/server.rs:43-51](), [rust/log-service/src/lib.rs:105-116](), [rust/log/src/grpc_log.rs:136-137]()

---

# Page: Query Execution Pipeline

# Query Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idl/chromadb/proto/query_executor.proto](idl/chromadb/proto/query_executor.proto)
- [rust/log/src/test.rs](rust/log/src/test.rs)
- [rust/segment/src/blockfile_metadata.rs](rust/segment/src/blockfile_metadata.rs)
- [rust/segment/src/blockfile_record.rs](rust/segment/src/blockfile_record.rs)
- [rust/segment/src/bloom_filter.rs](rust/segment/src/bloom_filter.rs)
- [rust/segment/src/sqlite_metadata.rs](rust/segment/src/sqlite_metadata.rs)
- [rust/segment/src/test.rs](rust/segment/src/test.rs)
- [rust/segment/src/types.rs](rust/segment/src/types.rs)
- [rust/types/src/execution/operator.rs](rust/types/src/execution/operator.rs)
- [rust/types/src/execution/plan.rs](rust/types/src/execution/plan.rs)
- [rust/types/src/metadata.rs](rust/types/src/metadata.rs)
- [rust/types/src/segment.rs](rust/types/src/segment.rs)
- [rust/types/src/strategies.rs](rust/types/src/strategies.rs)
- [rust/worker/benches/filter.rs](rust/worker/benches/filter.rs)
- [rust/worker/benches/get.rs](rust/worker/benches/get.rs)
- [rust/worker/benches/limit.rs](rust/worker/benches/limit.rs)
- [rust/worker/benches/query.rs](rust/worker/benches/query.rs)
- [rust/worker/src/execution/operators/count_records.rs](rust/worker/src/execution/operators/count_records.rs)
- [rust/worker/src/execution/operators/filter.rs](rust/worker/src/execution/operators/filter.rs)
- [rust/worker/src/execution/operators/idf.rs](rust/worker/src/execution/operators/idf.rs)
- [rust/worker/src/execution/operators/knn_log.rs](rust/worker/src/execution/operators/knn_log.rs)
- [rust/worker/src/execution/operators/knn_projection.rs](rust/worker/src/execution/operators/knn_projection.rs)
- [rust/worker/src/execution/operators/limit.rs](rust/worker/src/execution/operators/limit.rs)
- [rust/worker/src/execution/operators/projection.rs](rust/worker/src/execution/operators/projection.rs)
- [rust/worker/src/execution/operators/rank.rs](rust/worker/src/execution/operators/rank.rs)
- [rust/worker/src/execution/operators/ranked_group_by.rs](rust/worker/src/execution/operators/ranked_group_by.rs)
- [rust/worker/src/execution/operators/select.rs](rust/worker/src/execution/operators/select.rs)
- [rust/worker/src/execution/operators/sparse_index_knn.rs](rust/worker/src/execution/operators/sparse_index_knn.rs)
- [rust/worker/src/execution/operators/sparse_log_knn.rs](rust/worker/src/execution/operators/sparse_log_knn.rs)
- [rust/worker/src/execution/orchestration/count.rs](rust/worker/src/execution/orchestration/count.rs)
- [rust/worker/src/execution/orchestration/get.rs](rust/worker/src/execution/orchestration/get.rs)
- [rust/worker/src/execution/orchestration/knn.rs](rust/worker/src/execution/orchestration/knn.rs)
- [rust/worker/src/execution/orchestration/knn_filter.rs](rust/worker/src/execution/orchestration/knn_filter.rs)
- [rust/worker/src/execution/orchestration/rank.rs](rust/worker/src/execution/orchestration/rank.rs)
- [rust/worker/src/execution/orchestration/spann_knn.rs](rust/worker/src/execution/orchestration/spann_knn.rs)
- [rust/worker/src/execution/orchestration/sparse_knn.rs](rust/worker/src/execution/orchestration/sparse_knn.rs)

</details>



This page documents the complete query execution flow in ChromaDB's query service, from receiving a query request through filtering, KNN search, projection, and result merging. It covers the orchestration of operators that execute queries against both compacted segments and recent log entries.

For information about the query service architecture and configuration, see [Query Service](#5.3). For details on compaction workflows, see [Compaction Workflow](#6.4). For information on write operations, see [Write Path and Log Append](#6.2).

## Overview

Query execution in ChromaDB follows a pipeline architecture where requests are processed through a series of orchestrators and operators. The pipeline merges data from two sources: compacted segments stored in S3 and recent uncompacted log entries, ensuring consistent reads at query time.

```mermaid
flowchart TB
    Client["Client Request"]
    Server["WorkerServer<br/>gRPC Endpoint"]
    FetchLog["FetchLogOperator<br/>Pull Recent Logs"]
    Filter["KnnFilterOrchestrator<br/>Apply Metadata Filters"]
    KNN["KNN Search<br/>(HNSW/SPANN/Sparse)"]
    Projection["ProjectionOrchestrator<br/>Select Fields"]
    Response["Query Response"]
    
    Client --> Server
    Server --> FetchLog
    FetchLog --> Filter
    Filter --> KNN
    KNN --> Projection
    Projection --> Response
    
    LogService["Log Service<br/>Uncompacted WAL"]
    S3["S3 Storage<br/>Compacted Segments"]
    
    FetchLog -.->|"Read"| LogService
    Filter -.->|"Read Metadata"| S3
    KNN -.->|"Read Indexes"| S3
    Projection -.->|"Read Records"| S3
```

**Query Execution Pipeline Overview**

The pipeline consists of the following phases:

1.  **Request Handling**: `WorkerServer` receives gRPC requests and routes them to appropriate orchestrators.
2.  **Log Fetching**: `FetchLogOperator` retrieves recent uncompacted logs from the log service [rust/worker/src/execution/operators/fetch_log.rs:127-131]().
3.  **Filtering**: `KnnFilterOrchestrator` applies metadata and ID filters to identify matching records [rust/worker/src/execution/orchestration/knn_filter.rs:158-185]().
4.  **KNN Search**: Various orchestrators execute approximate nearest neighbor search based on segment type [rust/worker/src/execution/orchestration/knn.rs:1-300]().
5.  **Projection**: `Projection` operator retrieves selected fields from matching records [rust/worker/src/execution/operators/projection.rs:22-35]().
6.  **Result Merging**: Results from log and segment sources are merged and ranked.

Sources: [rust/worker/src/execution/orchestration/knn_filter.rs:158-185](), [rust/worker/src/execution/operators/projection.rs:22-35](), [rust/worker/src/execution/operators/fetch_log.rs:127-131]()

## Request Handling at WorkerServer

The `WorkerServer` implements the `QueryExecutor` gRPC service and routes incoming requests to specialized orchestrators based on the operation type.

```mermaid
flowchart LR
    subgraph "WorkerServer gRPC Service"
        CountRPC["CountPlan RPC"]
        GetRPC["GetPlan RPC"]
        KnnRPC["KnnPlan RPC"]
        SearchRPC["SearchPlan RPC"]
    end
    
    subgraph "Orchestrators"
        CountOrch["CountOrchestrator"]
        GetOrch["GetOrchestrator"]
        KnnOrch["KnnOrchestrator<br/>SpannKnnOrchestrator<br/>QuantizedSpannKnnOrchestrator"]
        RankOrch["RankOrchestrator"]
    end
    
    CountRPC --> CountOrch
    GetRPC --> GetOrch
    KnnRPC --> KnnOrch
    SearchRPC --> RankOrch
    
    FetchLog["FetchLogOperator"]
    CountOrch --> FetchLog
    GetOrch --> FetchLog
    KnnOrch --> FetchLog
    RankOrch --> FetchLog
```

**Request Routing in WorkerServer**

The `WorkerServer` structure contains the core dependencies needed for query execution:

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `system` | `System` | Orchestration runtime |
| `dispatcher` | `ComponentHandle<Dispatcher>` | Task execution dispatcher |
| `log` | `Log` | Log service client for fetching recent records |
| `hnsw_index_provider` | `HnswIndexProvider` | HNSW index management |
| `blockfile_provider` | `BlockfileProvider` | Blockfile storage access |
| `spann_provider` | `SpannProvider` | SPANN index management |

Sources: [rust/worker/src/execution/orchestration/knn_filter.rs:1-150](), [rust/segment/src/test.rs:41-49]()

## Log Fetching Phase

The `FetchLogOperator` retrieves uncompacted log entries from the log service to ensure queries see the most recent writes. This operator is the first step in all query orchestrators.

The `FetchLogOperator` parameters:

| Parameter | Type | Purpose |
| :--- | :--- | :--- |
| `collection_uuid` | `CollectionUuid` | Target collection [rust/worker/src/execution/operators/fetch_log.rs:128]() |
| `start_log_offset_id` | `u32` | Starting offset [rust/worker/src/execution/operators/fetch_log.rs:130]() |
| `maximum_fetch_count` | `Option<u32>` | Optional limit on total logs fetched [rust/worker/src/execution/operators/fetch_log.rs:129]() |

Execution steps involve calling the log service to pull records that haven't been compacted into the segments yet.

Sources: [rust/worker/src/execution/operators/fetch_log.rs:120-131]()

## Filtering Phase

The `KnnFilterOrchestrator` applies metadata and ID filters to identify which records match the query predicates. This phase produces a filtered set of offset IDs that subsequent KNN search operators will use.

```mermaid
flowchart TB
    subgraph "KnnFilterOrchestrator Pipeline"
        Scan["Scan Operator<br/>Collection Info"]
        FetchLog["FetchLogOperator<br/>Recent Records"]
        Prefetch["PrefetchSegmentOperator<br/>Load Segment Readers"]
        Filter["Filter Operator<br/>Apply Where Clause"]
        FilterLogsForShard["FilterLogsForShardOperator<br/>Partition Logs"]
        Merge["Merge Results<br/>Log + Segment"]
    end
    
    Scan --> FetchLog
    FetchLog --> Prefetch
    Prefetch --> Filter
    Filter --> FilterLogsForShard
    FilterLogsForShard --> Merge
    
    MetadataSegment["Metadata Segment<br/>BlockfileProvider"]
    RecordSegment["Record Segment<br/>BlockfileProvider"]
    
    Prefetch -.->|"Load"| MetadataSegment
    Prefetch -.->|"Load"| RecordSegment
    Filter -.->|"Query"| MetadataSegment
```

**KnnFilterOrchestrator Data Flow**

### Filter Execution

The `Filter` operator applies criteria to both log records and segment data:

1.  **Log Filtering**: Evaluated using `MetadataLogReader` which mimics the metadata segment layout [rust/worker/src/execution/operators/filter.rs:103-114]().
2.  **Segment Filtering**: Query blockfile-backed metadata segment using `MetadataSegmentReaderShard` [rust/worker/src/execution/operators/filter.rs:11-14]().
3.  **Result Merging**: Combine filtered offset IDs from both sources.

The `Filter` operator takes a `FilterInput` [rust/worker/src/execution/operators/filter.rs:51-59]() and produces a `FilterOutput` [rust/worker/src/execution/operators/filter.rs:62-65](). The `FilterInput` includes the latest `logs`, `blockfile_provider`, `metadata_segment`, `record_segment`, `bloom_filter_manager`, `bruteforce_candidate_limit`, and `shard_index`.

The output is a `FilterOutput` containing:
*   `log_offset_ids`: `SignedRoaringBitmap` of IDs in logs [rust/worker/src/execution/operators/filter.rs:63]().
*   `compact_offset_ids`: `SignedRoaringBitmap` of IDs in blockfiles [rust/worker/src/execution/operators/filter.rs:64]().

Sources: [rust/worker/src/execution/operators/filter.rs:50-65](), [rust/worker/src/execution/operators/filter.rs:103-114](), [rust/worker/src/execution/operators/filter.rs:51-59]()

## KNN Search Phase

KNN search execution varies based on the vector segment type. ChromaDB supports three index types: HNSW (flat), SPANN (hierarchical), and Sparse indexes.

```mermaid
flowchart TB
    FilterOutput["KnnFilterOrchestrator Output<br/>Filtered Offset IDs"]
    
    Decision{"Segment Type?"}
    FilterOutput --> Decision
    
    HNSW["HNSW Path"]
    SPANN["SPANN Path"]
    Sparse["Sparse Path"]
    
    Decision -->|"SegmentType::HnswDistributed"| HNSW
    Decision -->|"SegmentType::Spann"| SPANN
    Decision -->|"Sparse Index"| Sparse
    
    HNSWOrch["KnnOrchestrator"]
    HNSWSearch["KnnHnsw Operator"]
    LogSearch["KnnLog Operator"]
    MergeKnn["KnnMerge Operator"]
    
    HNSW --> HNSWOrch
    HNSWOrch --> HNSWSearch
    HNSWOrch --> LogSearch
    HNSWSearch --> MergeKnn
    LogSearch --> MergeKnn

    SpannOrch["SpannKnnOrchestrator"]
    SpannSearch["SpannCentersSearch Operator"]
    SpannBfPl["SpannBfPl Operator"]
    SpannFetchPl["SpannFetchPl Operator"]
    MergeSpann["KnnMerge Operator"]

    SPANN --> SpannOrch
    SpannOrch --> SpannSearch
    SpannOrch --> SpannBfPl
    SpannOrch --> SpannFetchPl
    SpannSearch --> MergeSpann
    SpannBfPl --> MergeSpann
    SpannFetchPl --> MergeSpann

    SparseOrch["SparseKnnOrchestrator"]
    SparseIndexKnn["SparseIndexKnn Operator"]
    SparseLogKnn["SparseLogKnn Operator"]
    MergeSparse["KnnMerge Operator"]

    Sparse --> SparseOrch
    SparseOrch --> SparseIndexKnn
    SparseOrch --> SparseLogKnn
    SparseIndexKnn --> MergeSparse
    SparseLogKnn --> MergeSparse
```

### Index Implementations

| Index Type | Reader | Description |
| :--- | :--- | :--- |
| **HNSW** | `DistributedHNSWSegmentReader` | Distributed HNSW implementation [rust/worker/src/execution/orchestration/knn_filter.rs:8-10](). |
| **SPANN** | `SpannProvider` | Hierarchical search with centroids and posting lists [rust/segment/src/test.rs:87-96](). |
| **Sparse** | `SparseIndexReader` | Inverted index for sparse vectors using MaxScore or WAND [rust/segment/src/blockfile_metadata.rs:166-169](). |

Sources: [rust/worker/src/execution/orchestration/knn_filter.rs:8-10](), [rust/segment/src/test.rs:87-96](), [rust/segment/src/blockfile_metadata.rs:166-169]()

## Projection Phase

The `Projection` operator retrieves the requested fields (documents, embeddings, metadata) for specific offset IDs. It reconciles data between the record segment and the materialized logs.

### Execution Flow

1.  **Initialize Reader**: Creates a `RecordSegmentReaderShard` from the record segment [rust/worker/src/execution/operators/projection.rs:93-97]().
2.  **Prefetch**: Loads data from blockfiles. If content is needed, it calls `load_id_to_data`; otherwise, only `load_id_to_user_id` [rust/worker/src/execution/operators/projection.rs:117-128]().
3.  **Materialize Logs**: Calls `materialize_logs` to get the latest state of records in the WAL [rust/worker/src/execution/operators/projection.rs:136-139]().
4.  **Hydrate**: For each requested offset ID, it either takes the hydrated record from the logs or fetches it from the segment reader [rust/worker/src/execution/operators/projection.rs:152-178]().

The final output is a `ProjectionOutput` containing a list of `ProjectionRecord` [rust/worker/src/execution/operators/projection.rs:15-17]().

Sources: [rust/worker/src/execution/operators/projection.rs:76-180](), [rust/worker/src/execution/operators/projection.rs:15-17]()

## Result Merging and Ranking

The `KnnMerge` operator combines results from multiple sources (log and segment) while maintaining sorted order by distance.

### Advanced Ranking with RankOrchestrator

The `RankOrchestrator` handles complex ranking expressions defined in the `Query Expression System`. It uses the `Rank` operator [rust/worker/src/execution/operators/rank.rs:1-100]() to apply ranking logic.

#### Query Vector Types

| Type | Format | Source |
| :--- | :--- | :--- |
| **Dense** | `Vec<f32>` | Standard vector similarity |
| **Sparse** | `SparseVector` | Indices and values parallel arrays [rust/types/src/metadata.rs:37-46]() |

#### Combination Strategies
*   **Linear Combination**: Weighted sum of multiple KNN results.
*   **RRF (Reciprocal Rank Fusion)**: Rank-based combination.

Sources: [rust/types/src/metadata.rs:37-46](), [rust/worker/src/execution/operators/rank.rs:1-100]()

## Count Query Execution

Count queries follow a simplified pipeline using the `CountRecordsOperator`.

1.  **Log Tally**: It iterates through `log_records` to track additions and deletions [rust/worker/src/execution/operators/count_records.rs:105-117]().
2.  **Segment Reconcile**: It checks if IDs in the log exist in the `RecordSegmentReaderShard` to avoid double-counting or incorrectly subtracting [rust/worker/src/execution/operators/count_records.rs:158-173]().
3.  **Final Count**: Returns the total number of live records in the collection [rust/worker/src/execution/operators/count_records.rs:51-54]().

Sources: [rust/worker/src/execution/operators/count_records.rs:77-180]()

---

# Page: Compaction Workflow

# Compaction Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idl/chromadb/proto/compactor.proto](idl/chromadb/proto/compactor.proto)
- [rust/worker/src/compactor/compaction_client.rs](rust/worker/src/compactor/compaction_client.rs)
- [rust/worker/src/compactor/compaction_manager.rs](rust/worker/src/compactor/compaction_manager.rs)
- [rust/worker/src/compactor/compaction_server.rs](rust/worker/src/compactor/compaction_server.rs)
- [rust/worker/src/compactor/config.rs](rust/worker/src/compactor/config.rs)
- [rust/worker/src/compactor/scheduler.rs](rust/worker/src/compactor/scheduler.rs)
- [rust/worker/src/compactor/scheduler_policy.rs](rust/worker/src/compactor/scheduler_policy.rs)
- [rust/worker/src/compactor/types.rs](rust/worker/src/compactor/types.rs)
- [rust/worker/src/execution/functions/statistics.rs](rust/worker/src/execution/functions/statistics.rs)
- [rust/worker/src/execution/operators/knn_hnsw.rs](rust/worker/src/execution/operators/knn_hnsw.rs)
- [rust/worker/src/execution/operators/knn_merge.rs](rust/worker/src/execution/operators/knn_merge.rs)
- [rust/worker/src/execution/operators/mod.rs](rust/worker/src/execution/operators/mod.rs)
- [rust/worker/src/execution/operators/register.rs](rust/worker/src/execution/operators/register.rs)
- [rust/worker/src/execution/orchestration/attached_function_orchestrator.rs](rust/worker/src/execution/orchestration/attached_function_orchestrator.rs)
- [rust/worker/src/execution/orchestration/compact.rs](rust/worker/src/execution/orchestration/compact.rs)
- [rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs](rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs)
- [rust/worker/src/execution/orchestration/mod.rs](rust/worker/src/execution/orchestration/mod.rs)
- [rust/worker/src/utils/convert.rs](rust/worker/src/utils/convert.rs)

</details>





## Purpose and Scope

The compaction workflow is the background process that consolidates write-ahead log (WAL) entries into persistent segment files and rebuilds vector indexes. Compaction ensures that:

1. Log entries are durably applied to segment data structures (record, metadata, and vector segments).
2. Vector indexes (HNSW, SPANN, sparse) are rebuilt or updated with the latest data.
3. The log offset in SysDB is advanced to mark records as compacted.
4. Storage space is reclaimed by allowing old log fragments to be garbage collected.

This document covers the complete compaction orchestration from job scheduling through segment registration. For query execution that reads from both compacted segments and uncompacted logs, see [Query Execution Pipeline](#6.3). For log service internals, see [Log Service Architecture](#5.2). For segment structure and lifecycle, see [Segments and Record Management](#6.5).

---

## Architecture Overview

Compaction operates as a continuous background service with the following high-level flow:

```mermaid
graph TD
    Scheduler["Scheduler<br/>(scheduler.rs)"]
    LogService["Log Service<br/>(scout_logs)"]
    SysDB["SysDB<br/>(get_collections)"]
    CompactionManager["CompactionManager<br/>(compaction_manager.rs)"]
    
    LogFetch["LogFetchOrchestrator<br/>(log_fetch_orchestrator.rs)"]
    ApplyLogs["ApplyLogsOrchestrator<br/>(apply_logs_orchestrator.rs)"]
    Register["RegisterOrchestrator<br/>(register_orchestrator.rs)"]
    
    Scheduler -->|"schedule()"| LogService
    LogService -->|"CollectionInfo[]"| Scheduler
    Scheduler -->|"verify_and_enrich"| SysDB
    SysDB -->|"Collection[]"| Scheduler
    Scheduler -->|"CompactionJob"| CompactionManager
    
    CompactionManager -->|"run_get_logs()"| LogFetch
    LogFetch -->|"MaterializeLogOutput[]"| CompactionManager
    CompactionManager -->|"run_apply_logs()"| ApplyLogs
    ApplyLogs -->|"FlushResults"| CompactionManager
    CompactionManager -->|"run_register()"| Register
    Register -->|"Success"| CompactionManager
```

**Sources**: [rust/worker/src/compactor/scheduler.rs:72-131](), [rust/worker/src/compactor/compaction_manager.rs:115-170](), [rust/worker/src/execution/orchestration/compact.rs:30-52]()

---

## Compaction State Machine

Compaction follows a fixed state machine with well-defined transitions defined in the `ExecutionState` enum:

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Partition: LogFetchOrchestrator.run()
    Partition --> MaterializeApplyCommitFlush: partition complete
    MaterializeApplyCommitFlush --> MaterializeApplyCommitFlush: per partition
    MaterializeApplyCommitFlush --> Register: all partitions complete
    Register --> Finished: RegisterOrchestrator.run()
    Finished --> [*]
    
    Partition --> RequireCompactionOffsetRepair: offset mismatch detected
```

- **Pending**: Initial state, no work started. [rust/worker/src/execution/orchestration/compact.rs:94]()
- **Partition**: Log records fetched and partitioned for processing. [rust/worker/src/execution/orchestration/compact.rs:95]()
- **MaterializeApplyCommitFlush**: Applying log operations to segment writers, committing, and flushing to storage. [rust/worker/src/execution/orchestration/compact.rs:96]()
- **Register**: Final phase where metadata is updated in SysDB and log offsets are advanced. [rust/worker/src/execution/orchestration/compact.rs:97]()

**Sources**: [rust/worker/src/execution/orchestration/compact.rs:92-98]()

---

## Job Scheduling and Collection Selection

### Scheduler Initialization

The `Scheduler` manages the queue of collections that need compaction. It is initialized with configuration parameters that control concurrency and thresholds:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `max_concurrent_jobs` | Maximum parallel compaction jobs | 1000 |
| `min_compaction_size` | Minimum uncompacted records to trigger | 10 |
| `job_expiry_seconds` | Time before job is considered failed | 3600 |
| `max_failure_count` | Max failures before collection is skipped | 5 |

**Sources**: [rust/worker/src/compactor/scheduler.rs:98-131](), [rust/worker/src/compactor/config.rs:43-85]()

### Collection Selection Flow

The `Scheduler` periodically fetches candidates for compaction.

1.  **Fetch from Log Service**: It queries the log service for collections that have uncompacted data exceeding `min_compaction_size`. [rust/worker/src/compactor/scheduler.rs:106]()
2.  **Filter by Assignment**: It uses an `AssignmentPolicy` to ensure that only collections assigned to the current node are processed. [rust/worker/src/compactor/scheduler.rs:107]()
3.  **SysDB Enrichment**: It fetches the full `Collection` metadata from SysDB to verify existence and check for soft-deletion. [rust/worker/src/compactor/scheduler.rs:141-164]()
4.  **Policy Selection**: A `SchedulerPolicy` (like `LasCompactionTimeSchedulerPolicy`) determines the priority of collections in the `job_queue`. [rust/worker/src/compactor/scheduler.rs:118]()

**Sources**: [rust/worker/src/compactor/scheduler.rs:72-131](), [rust/worker/src/compactor/scheduler_policy.rs:1-20]()

---

## Compaction Execution Pipeline

The compaction process is orchestrated by the `compact` function in `rust/worker/src/execution/orchestration/compact.rs`.

### Phase 1: Log Fetch (LogFetchOrchestrator)

The `LogFetchOrchestrator` is responsible for pulling uncompacted log records. It supports two strategies:

1.  **gRPC Pull**: Uses `ScoutLogs` and chunked `PullLogs` calls. [rust/worker/src/execution/operators/fetch_log.rs:88-156]()
2.  **Pointer Fetch**: Uses `ScoutLogFragments` to get pointers, then reads parquet data directly from storage via `FragmentFetcher`. [rust/worker/src/execution/operators/fetch_log.rs:159-210]()

The fetched logs are then processed by the `PartitionOperator` to split them into manageable batches and the `MaterializeLogOperator` to convert them into structured records. [rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs:108-112]()

**Sources**: [rust/worker/src/execution/operators/fetch_log.rs:45-59](), [rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs:82-142]()

### Phase 2: Apply Logs (ApplyLogsOrchestrator)

The `ApplyLogsOrchestrator` applies the materialized log records to the collection's segments.

-   **Segment Writers**: It initializes `RecordSegmentWriter`, `MetadataSegmentWriter`, and `VectorSegmentWriter` (HNSW or SPANN). [rust/worker/src/execution/orchestration/compact.rs:121-126]()
-   **Apply Log Operator**: Iterates through log records (Add, Update, Delete, Upsert) and updates the segment writers. [rust/worker/src/execution/operators/apply_log_to_segment_writer.rs:1-50]()
-   **Commit and Flush**: Once all logs are applied, the writers are committed and flushed to storage, generating `SegmentFlushInfo`. [rust/worker/src/execution/operators/commit_segment_writer.rs:1-20](), [rust/worker/src/execution/operators/flush_segment_writer.rs:1-20]()

**Sources**: [rust/worker/src/execution/orchestration/apply_logs_orchestrator.rs:1-100](), [rust/worker/src/execution/orchestration/compact.rs:128-151]()

### Phase 3: Register (RegisterOrchestrator)

The final phase updates the system state to reflect the completed compaction.

1.  **SysDB Registration**: Calls `sysdb.flush_compaction()` to update the collection's log position, version, and segment file paths. [rust/worker/src/execution/operators/register.rs:135-146]()
2.  **Log Offset Update**: Calls `log.update_collection_log_offset()` to advance the compaction cursor in the log service. [rust/worker/src/execution/operators/register.rs:157-163]()

**Sources**: [rust/worker/src/execution/operators/register.rs:125-173]()

---

## Attached Functions and Statistics

During compaction, Chroma can execute "Attached Functions" such as the `StatisticsFunction`. These functions observe every record being inserted or deleted and update metadata accordingly (e.g., tracking token frequency).

-   **Incremental Execution**: Functions load existing state from the output reader and update it with new log records. [rust/worker/src/execution/functions/statistics.rs:6-7]()
-   **Observation**: `observe_insert` and `observe_delete` are called for each `HydratedMaterializedLogRecord`. [rust/worker/src/execution/functions/statistics.rs:30-34]()

**Sources**: [rust/worker/src/execution/functions/statistics.rs:1-39](), [rust/worker/src/execution/orchestration/attached_function_orchestrator.rs:78-103]()

---

## Recovery and Repair

### Offset Repair

If the `LogFetchOrchestrator` detects that the SysDB log position is behind the log service's first available offset (e.g., due to aggressive log truncation), it triggers an `RequireCompactionOffsetRepair`. [rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs:200-250]()

The `RepairLogOffsets` operator is used to synchronize these offsets by rolling back the collection log offset to a safe position. [rust/worker/src/execution/operators/repair_log_offsets.rs:1-50]()

**Sources**: [rust/worker/src/execution/orchestration/log_fetch_orchestrator.rs:83-142](), [rust/worker/src/compactor/compaction_manager.rs:115-170]()

### Dirty Log Purge

When collections are deleted, the `CompactionManager` identifies them via `drain_deleted_collections` and runs the `PurgeDirtyLog` operator to clean up any remaining dirty log markers in the log service. [rust/worker/src/compactor/compaction_manager.rs:253-287]()

**Sources**: [rust/worker/src/compactor/compaction_manager.rs:115-170](), [rust/worker/src/execution/operators/purge_dirty_log.rs:1-50]()

---

## Compaction Context and Writers

The `CompactionContext` holds all dependencies and state for a compaction task.

```mermaid
classDiagram
    class CompactionContext {
        +CollectionCompactInfo collection_info
        +Log log
        +SysDb sysdb
        +BlockfileProvider blockfile_provider
        +HnswIndexProvider hnsw_provider
        +SpannProvider spann_provider
        +Dispatcher dispatcher
    }
    class CollectionCompactInfo {
        +CollectionUuid collection_id
        +Collection collection
        +CompactWriters writers
        +i64 pulled_log_offset
    }
    class CompactWriters {
        +RecordSegmentReader record_reader
        +MetadataSegmentWriter metadata_writer
        +RecordSegmentWriter record_writer
        +VectorSegmentWriter vector_writer
    }
    CompactionContext --> CollectionCompactInfo
    CollectionCompactInfo --> CompactWriters
```

**Sources**: [rust/worker/src/execution/orchestration/compact.rs:121-126](), [rust/worker/src/execution/orchestration/compact.rs:154-164](), [rust/worker/src/execution/orchestration/compact.rs:174-187]()

---

# Page: Segments and Record Management

# Segments and Record Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/db/mixins/embeddings_queue.py](chromadb/db/mixins/embeddings_queue.py)
- [chromadb/ingest/__init__.py](chromadb/ingest/__init__.py)
- [chromadb/logservice/logservice.py](chromadb/logservice/logservice.py)
- [chromadb/segment/__init__.py](chromadb/segment/__init__.py)
- [chromadb/segment/impl/manager/distributed.py](chromadb/segment/impl/manager/distributed.py)
- [chromadb/segment/impl/manager/local.py](chromadb/segment/impl/manager/local.py)
- [chromadb/segment/impl/metadata/sqlite.py](chromadb/segment/impl/metadata/sqlite.py)
- [chromadb/segment/impl/vector/batch.py](chromadb/segment/impl/vector/batch.py)
- [chromadb/segment/impl/vector/brute_force_index.py](chromadb/segment/impl/vector/brute_force_index.py)
- [chromadb/segment/impl/vector/local_hnsw.py](chromadb/segment/impl/vector/local_hnsw.py)
- [chromadb/segment/impl/vector/local_persistent_hnsw.py](chromadb/segment/impl/vector/local_persistent_hnsw.py)
- [chromadb/test/property/test_filtering.py](chromadb/test/property/test_filtering.py)
- [rust/segment/src/blockfile_metadata.rs](rust/segment/src/blockfile_metadata.rs)
- [rust/segment/src/blockfile_record.rs](rust/segment/src/blockfile_record.rs)
- [rust/segment/src/bloom_filter.rs](rust/segment/src/bloom_filter.rs)
- [rust/segment/src/sqlite_metadata.rs](rust/segment/src/sqlite_metadata.rs)
- [rust/segment/src/test.rs](rust/segment/src/test.rs)
- [rust/segment/src/types.rs](rust/segment/src/types.rs)
- [rust/sqlite/migrations/metadb/00006-metadata-array-support.sqlite.sql](rust/sqlite/migrations/metadb/00006-metadata-array-support.sqlite.sql)
- [rust/sqlite/src/helpers.rs](rust/sqlite/src/helpers.rs)
- [rust/sqlite/src/lib.rs](rust/sqlite/src/lib.rs)
- [rust/sqlite/src/table.rs](rust/sqlite/src/table.rs)
- [rust/types/src/metadata.rs](rust/types/src/metadata.rs)
- [rust/types/src/record.rs](rust/types/src/record.rs)
- [rust/types/src/segment.rs](rust/types/src/segment.rs)
- [rust/types/src/segment_scope.rs](rust/types/src/segment_scope.rs)
- [rust/types/src/strategies.rs](rust/types/src/strategies.rs)
- [rust/worker/src/execution/operators/filter.rs](rust/worker/src/execution/operators/filter.rs)

</details>





## Purpose and Scope

This document describes ChromaDB's segment system, which provides persistent storage for collection data. Segments are the compacted, indexed representations of data that have been written to the log service. There are three primary types of segments: **record segments** (user IDs and internal offsets), **metadata segments** (documents, metadata, and sparse indexes), and **vector segments** (embeddings and indexes like HNSW or SPANN).

This page covers segment data structures, lifecycle management, persistence mechanisms using blockfiles, and how segments reconcile with the write-ahead log during queries.

---

## Segment Types Overview

ChromaDB maintains three distinct segment types for each collection, each serving a specific purpose in the data architecture:

| Segment Type | SegmentType Enum | SegmentScope | Storage Format | Primary Purpose |
|--------------|------------------|--------------|----------------|-----------------|
| **Record** | `BlockfileRecord` | `RECORD` | Blockfile (Arrow) | Maps user IDs to internal offsets; tracks record existence. |
| **Metadata** | `BlockfileMetadata` | `METADATA` | Blockfile (Arrow) | Stores documents, metadata, and sparse/full-text indexes. |
| **Vector** | `HnswDistributed` / `Spann` | `VECTOR` | HNSW/SPANN files | Stores embeddings and builds KNN search indexes. |

**Sources:** [rust/types/src/segment.rs:130-139](), [rust/types/src/segment.rs:142-159]()

### System Mapping: Natural Language to Code Entities

The following diagram bridges architectural concepts to specific code implementations within the Chroma codebase.

**Diagram: Segment Implementation Map**
```mermaid
graph TB
    subgraph "Natural Language Concepts"
        Rec["Record Management"]
        Meta["Metadata & Filtering"]
        Vec["Vector Search"]
    end

    subgraph "Code Entity Space (rust/segment/src/)"
        RSW["RecordSegmentWriterShard"]
        MSW["MetadataSegmentWriterShard"]
        VSW["DistributedHNSWSegmentWriter"]
        
        RSR["RecordSegmentReaderShard"]
        MSR["MetadataSegmentReaderShard"]
        
        Block["chroma_blockstore::Blockfile"]
    end

    Rec --> RSW
    Rec --> RSR
    Meta --> MSW
    Meta --> MSR
    Vec --> VSW

    RSW --> Block
    MSW --> Block
    MSR --> Block
    RSR --> Block
```
**Sources:** [rust/segment/src/blockfile_record.rs:182-204](), [rust/segment/src/blockfile_metadata.rs:269-271](), [rust/segment/src/distributed_hnsw.rs:100-102]()

---

## Segment Data Structure

All segments share a common base structure defined in `chroma_types::Segment`. This structure includes a `file_path` map which acts as a registry for the underlying storage files.

### File Path Keys
The `file_path` field is a `HashMap<String, Vec<String>>` that maps internal keys to storage URIs.

| Segment Type | Key Constants | Purpose |
|--------------|---------------|---------|
| **Record** | `USER_ID_TO_OFFSET_ID`, `OFFSET_ID_TO_USER_ID`, `OFFSET_ID_TO_DATA`, `MAX_OFFSET_ID` | Bi-directional ID mapping and record storage. |
| **Metadata** | `STRING_METADATA`, `BOOL_METADATA`, `F32_METADATA`, `U32_METADATA` | Typed metadata blockfiles. |
| **Full-Text** | `FULL_TEXT_PLS`, `FULL_TEXT_TOKEN` | Posting lists and tokens for document search. |
| **Sparse** | `SPARSE_POSTING`, `SPARSE_MAX`, `SPARSE_OFFSET_VALUE` | WAND or MaxScore sparse index files. |

**Sources:** [rust/types/src/segment.rs:14-29](), [rust/types/src/segment.rs:27-29]()

---

## Record Segment Management

Record segments provide the fundamental existence check: "Does this record ID exist in the collection?" and map user-provided IDs to internal `u32` offsets.

### RecordSegmentReaderShard
The reader provides high-performance lookups into the compacted record state.

- **`get_offset_id_for_user_id`**: Uses the `USER_ID_TO_OFFSET_ID` blockfile to resolve a user ID to an internal offset [rust/segment/src/blockfile_record.rs:520-534]().
- **`get_data_for_offset_id`**: Retrieves the full `DataRecord` (including metadata and embeddings) for a specific offset [rust/segment/src/blockfile_record.rs:604-616]().

### RecordSegmentWriterShard
During compaction, the writer applies changes from the log to the segment.
- **`apply_materialized_log_chunk`**: Iterates through `MaterializedLogRecord` entries, updating the `user_id_to_id` and `id_to_data` blockfile writers [rust/segment/src/blockfile_record.rs:340-358]().
- **Bloom Filters**: Optionally maintains a bloom filter of user IDs for fast negative existence checks [rust/segment/src/blockfile_record.rs:193-194]().

**Sources:** [rust/segment/src/blockfile_record.rs:182-204](), [rust/segment/src/blockfile_record.rs:334-360]()

---

## Metadata and Sparse Indexing

The `MetadataSegment` handles both structured metadata filtering and sparse vector indexing (e.g., for BM25 or SPLADE).

### Sparse Vector Representation
Sparse vectors are represented using parallel arrays of indices and values, optionally including tokens.
- **`SparseVector` struct**: Defined in [rust/types/src/metadata.rs:37-46]().
- **Validation**: Ensures indices are sorted and lengths match [rust/types/src/metadata.rs:186-207]().

### Sparse Index Variants
Chroma supports two sparse indexing algorithms, determined by the segment's file paths:
1. **WAND**: Uses `SPARSE_MAX` and `SPARSE_OFFSET_VALUE` keys [rust/types/src/segment.rs:27-28]().
2. **MaxScore**: Uses `SPARSE_POSTING` keys [rust/types/src/segment.rs:29]().

**Sources:** [rust/segment/src/blockfile_metadata.rs:59-82](), [rust/types/src/metadata.rs:31-46]()

---

## Segment-Log Reconciliation

During queries, Chroma must reconcile the compacted segment data with recent, uncompacted log entries. This is handled by the `Filter` operator.

**Diagram: Query Reconciliation Flow**
```mermaid
sequenceDiagram
    participant Op as FilterOperator
    participant LM as LogMaterializer
    participant MSR as MetadataSegmentReaderShard
    participant RSR as RecordSegmentReaderShard

    Op->>LM: materialize_logs(logs, RSR)
    LM-->>Op: MaterializeLogsResult
    
    Note over Op: Create MetadataLogReader
    Op->>Op: MetadataLogReader::create(materialized_logs, RSR)
    
    Note over Op: Intersect Segment + Log Results
    Op->>MSR: query(where_clause)
    MSR-->>Op: CompactOffsetIds (RoaringBitmap)
    
    Op->>Op: Apply log updates to bitmap
    Note right of Op: 1. Remove offsets touched by logs<br/>2. Add new log offsets matching criteria
```
**Sources:** [rust/worker/src/execution/operators/filter.rs:51-65](), [rust/worker/src/execution/operators/filter.rs:117-140](), [rust/segment/src/types.rs:106-121]()

### Log Materialization Logic
The `materialize_logs` function (in `rust/segment/src/types.rs`) resolves the final state of a record by looking at the sequence of operations in the log (e.g., `Insert` -> `Update` -> `Delete` results in a `Delete`) [rust/segment/src/types.rs:155-165]().

---

## Local vs. Distributed Segments

Chroma supports different segment implementations based on the deployment mode.

### SQLite Metadata Segment
In single-node/local modes, metadata can be managed via SQLite instead of blockfiles.
- **`SqliteMetadataWriter`**: Uses `sea-query` to generate SQL for record insertion and metadata updates [rust/segment/src/sqlite_metadata.rs:69-94]().
- **Table Structure**: Records are stored in the `embeddings` table, with metadata in `embedding_metadata` [chromadb/segment/impl/metadata/sqlite.py:124-126]().

### Local HNSW Segment
For local persistence, HNSW indexes are pickled and stored on disk.
- **`PersistentData`**: A pickleable container for dimensionality, label maps, and sequence IDs [chromadb/segment/impl/vector/local_persistent_hnsw.py:60-85]().
- **`PersistentLocalHnswSegment`**: Loads the HNSW index from a folder named after the segment UUID [chromadb/segment/impl/vector/local_persistent_hnsw.py:132-145]().

**Sources:** [rust/segment/src/sqlite_metadata.rs:61-63](), [chromadb/segment/impl/vector/local_persistent_hnsw.py:95-115]()

---

## Segment Lifecycle and Compaction

Segments are immutable once flushed. The compaction process creates new segments from the combination of an old segment and a log chunk.

1. **Initialization**: Writers are created for each shard (Record, Metadata, Vector) [rust/segment/src/test.rs:117-126]().
2. **Application**: Materialized log records are applied to the writers [rust/segment/src/test.rs:127-130]().
3. **Commit**: Writers are converted to Flushers [rust/segment/src/test.rs:136-138]().
4. **Flush**: Flushers write data to the `BlockfileProvider` and return new `file_path` maps [rust/segment/src/test.rs:139-142]().
5. **SysDB Update**: The new segment version is registered in the system database.

**Sources:** [rust/segment/src/test.rs:105-168](), [rust/segment/src/blockfile_record.rs:166-179]()

---

# Page: Version Management and Collection Forking

# Version Management and Collection Forking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/test/distributed/test_task_api.py](chromadb/test/distributed/test_task_api.py)
- [chromadb/test/property/test_fork.py](chromadb/test/property/test_fork.py)
- [go/pkg/sysdb/coordinator/create_task_test.go](go/pkg/sysdb/coordinator/create_task_test.go)
- [go/pkg/sysdb/coordinator/list_attached_functions_test.go](go/pkg/sysdb/coordinator/list_attached_functions_test.go)
- [go/pkg/sysdb/coordinator/task.go](go/pkg/sysdb/coordinator/task.go)
- [go/pkg/sysdb/grpc/task_service.go](go/pkg/sysdb/grpc/task_service.go)
- [go/pkg/sysdb/metastore/db/dao/attached_function_test.go](go/pkg/sysdb/metastore/db/dao/attached_function_test.go)
- [go/pkg/sysdb/metastore/db/dao/task.go](go/pkg/sysdb/metastore/db/dao/task.go)
- [go/pkg/sysdb/metastore/db/dbmodel/mocks/IAttachedFunctionDb.go](go/pkg/sysdb/metastore/db/dbmodel/mocks/IAttachedFunctionDb.go)
- [go/pkg/sysdb/metastore/db/dbmodel/task.go](go/pkg/sysdb/metastore/db/dbmodel/task.go)
- [idl/chromadb/proto/coordinator.proto](idl/chromadb/proto/coordinator.proto)
- [idl/chromadb/proto/logservice.proto](idl/chromadb/proto/logservice.proto)
- [rust/blockstore/src/test_utils/sparse_index_test_utils.rs](rust/blockstore/src/test_utils/sparse_index_test_utils.rs)
- [rust/blockstore/src/types/writer_options.rs](rust/blockstore/src/types/writer_options.rs)
- [rust/garbage_collector/src/operators/compute_unused_between_versions.rs](rust/garbage_collector/src/operators/compute_unused_between_versions.rs)
- [rust/garbage_collector/src/operators/compute_unused_files.rs](rust/garbage_collector/src/operators/compute_unused_files.rs)
- [rust/garbage_collector/src/operators/compute_versions_to_delete.rs](rust/garbage_collector/src/operators/compute_versions_to_delete.rs)
- [rust/garbage_collector/src/operators/delete_unused_files.rs](rust/garbage_collector/src/operators/delete_unused_files.rs)
- [rust/garbage_collector/src/operators/delete_versions_at_sysdb.rs](rust/garbage_collector/src/operators/delete_versions_at_sysdb.rs)
- [rust/garbage_collector/src/operators/fetch_sparse_index_files.rs](rust/garbage_collector/src/operators/fetch_sparse_index_files.rs)
- [rust/garbage_collector/src/operators/fetch_version_file.rs](rust/garbage_collector/src/operators/fetch_version_file.rs)
- [rust/garbage_collector/src/operators/list_files_at_version.rs](rust/garbage_collector/src/operators/list_files_at_version.rs)
- [rust/garbage_collector/src/types.rs](rust/garbage_collector/src/types.rs)
- [rust/log-service/proptest-regressions/lib.txt](rust/log-service/proptest-regressions/lib.txt)
- [rust/log-service/src/lib.rs](rust/log-service/src/lib.rs)
- [rust/log/src/grpc_log.rs](rust/log/src/grpc_log.rs)
- [rust/log/src/log.rs](rust/log/src/log.rs)
- [rust/sysdb/src/sysdb.rs](rust/sysdb/src/sysdb.rs)
- [rust/sysdb/src/test_sysdb.rs](rust/sysdb/src/test_sysdb.rs)
- [rust/wal3/src/bin/wal3-construct-garbage-from-manifest.rs](rust/wal3/src/bin/wal3-construct-garbage-from-manifest.rs)
- [rust/wal3/src/copy.rs](rust/wal3/src/copy.rs)
- [rust/wal3/src/gc.rs](rust/wal3/src/gc.rs)
- [rust/wal3/src/lib.rs](rust/wal3/src/lib.rs)
- [rust/wal3/src/manifest.rs](rust/wal3/src/manifest.rs)
- [rust/wal3/src/reader.rs](rust/wal3/src/reader.rs)
- [rust/wal3/src/writer.rs](rust/wal3/src/writer.rs)

</details>



## Purpose and Scope

This page documents ChromaDB's version management system and collection forking mechanism. It covers:

- Version tracking for collections through their lifecycle.
- Creating and storing version history in S3.
- Collection forking operations (creating independent copies).
- Lineage files that track fork relationships.
- Garbage collection of old versions and unused files.

For information about how compaction creates new versions, see **6.4 Compaction Workflow**. For segment storage details, see **6.5 Segments and Record Management**.

## Overview

ChromaDB maintains a version history for each collection. A new version is created whenever data compaction occurs. Each version captures:

- Segment file paths at that point in time.
- Collection metadata (log position, dimension, etc.).
- Creation timestamp and compaction details.

Collections can be **forked** to create an independent copy from a specific point in time. The fork operation copies the log and segments, allowing the new collection to evolve independently while maintaining a lineage relationship with the source.

## Version Storage Architecture

### Version Data Model

Collections store version information across the System Database (SysDB) and Object Storage (S3).

**Database Fields** [rust/types/src/collection.rs:101-139]():

| Field | Type | Description |
|-------|------|-------------|
| `version` | i32 | Current version number (increments with each compaction). |
| `version_file_path` | string | S3 path to the current version history file. |
| `log_position` | i64 | Log offset of compacted data. |
| `root_collection_id` | UUID | If forked, the ID of the root collection in the fork tree. |
| `lineage_file_path` | string | S3 path to the lineage file (only for roots). |

**S3 Storage Paths:**
- Version files: `sysdb/version_files/{UUID}.binpb` [rust/sysdb/src/sysdb.rs:44-44]()
- Lineage files: Tracked via the `lineage_file_path` field in the `Collection` struct.

Sources: [rust/types/src/collection.rs:101-139](), [rust/sysdb/src/sysdb.rs:44-44]()

### Version File Structure

The version history is stored as a serialized `CollectionVersionFile` protobuf.

```mermaid
classDiagram
    class CollectionVersionFile {
        +CollectionInfoImmutable collection_info_immutable
        +CollectionVersionHistory version_history
    }
    
    class CollectionInfoImmutable {
        +string tenant_id
        +string database_id
        +string collection_id
        +string database_name
        +string collection_name
        +int32 dimension
        +bool is_deleted
        +int64 collection_creation_secs
    }
    
    class CollectionVersionHistory {
        +CollectionVersionInfo[] versions
    }
    
    class CollectionVersionInfo {
        +int64 version
        +CollectionSegmentInfo segment_info
        +CollectionInfoMutable collection_info_mutable
        +int64 created_at_secs
        +VersionChangeReason version_change_reason
        +string version_file_name
        +bool marked_for_deletion
    }
    
    CollectionVersionFile --> CollectionInfoImmutable
    CollectionVersionFile --> CollectionVersionHistory
    CollectionVersionHistory --> CollectionVersionInfo
```

**CollectionVersionFile** - Root structure:
- `collection_info_immutable`: Fixed metadata set at creation (Tenant, DB, ID, Name).
- `version_history`: Array of all `CollectionVersionInfo` records.

**CollectionVersionInfo** - Per-version record:
- `version`: Monotonically increasing number.
- `segment_info`: List of segments with their respective file paths at that version.
- `marked_for_deletion`: Flag used by the Garbage Collector to identify candidates for removal.

Sources: [rust/sysdb/src/test_sysdb.rs:33-40](), [rust/types/src/collection.rs:101-139]()

## Collection Forking

### Fork Architecture

Collection forking creates a new collection initialized with data from a source collection at a specific point in time. The `ServiceBasedFrontend` handles the orchestration of forking via the `fork_collection` method [rust/frontend/src/impls/service_based_frontend.rs:660-705]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User requests a fork"]
    end

    subgraph "Code Entity Space"
        Frontend["Frontend::fork_collection"]
        SysDB["SysDb::fork_collection"]
        Log["Log::fork_logs"]
        S3["Storage (S3)"]
    end

    User --> Frontend
    Frontend --> SysDB
    Frontend --> Log
    Log --> S3
```

**Fork Relationships:**
- **Regular Collection**: No `root_collection_id`.
- **Root of Fork Tree**: Has `lineage_file_path`, tracks all descendants.
- **Forked Collection**: Has `root_collection_id` pointing to the tree root.

Sources: [rust/frontend/src/impls/service_based_frontend.rs:660-705](), [rust/types/src/collection.rs:128-130]()

### Fork Workflow Implementation

The fork operation involves three main steps:
1. **Log Forking**: The Log Service copies WAL fragments from the source to the target collection prefix [rust/frontend/src/impls/service_based_frontend.rs:677-681](). This is handled by the `Log::fork_logs` method [rust/log/src/log.rs:400-419](), which in turn calls the gRPC `ForkLogs` endpoint on the Log Service [rust/log/src/grpc_log.rs:300-319](). The Log Service's `ForkLogs` implementation [rust/log-service/src/lib.rs:38-38]() uses `wal3::copy` [rust/wal3/src/copy.rs:1-92]() to perform the actual fragment copying.
2. **Metadata Creation**: The SysDB creates a new collection entry, referencing the source's segments and setting the `root_collection_id` [rust/sysdb/src/sysdb.rs:255-270](). This is done via the `SysDb::fork_collection` method [rust/sysdb/src/sysdb.rs:255-270]().
3. **Lineage Update**: If the source is a root or a fork, the lineage file in S3 is updated to reflect the new dependency.

Sources: [rust/frontend/src/impls/service_based_frontend.rs:660-705](), [rust/sysdb/src/sysdb.rs:255-270](), [rust/log/src/log.rs:400-419](), [rust/log/src/grpc_log.rs:300-319](), [rust/log-service/src/lib.rs:38-38](), [rust/wal3/src/copy.rs:1-92]()

## Garbage Collection

The Garbage Collector (GC) service is responsible for cleaning up old versions and unused files to reclaim storage. It is implemented as a system component `GarbageCollector` [rust/garbage_collector/src/garbage_collector_component.rs:43-59]().

### GC Orchestration (V2)

The `GarbageCollectorOrchestrator` manages the lifecycle of a GC job for a specific collection [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs:60-93]().

```mermaid
sequenceDiagram
    participant GC as GarbageCollector
    participant Orch as GarbageCollectorOrchestrator
    participant SysDB as SysDb
    participant S3 as Storage
    participant Log as LogService

    GC->>SysDB: get_collections_to_gc()
    GC->>Orch: run(collection_id)
    Orch->>SysDB: list_collection_versions()
    Orch->>S3: list_files_at_version()
    Orch->>Orch: compute_versions_to_delete()
    Orch->>S3: delete_unused_files()
    Orch->>Log: delete_unused_logs()
    Orch->>SysDB: delete_versions_at_sysdb()
```

**Key GC Operations:**
- `ComputeVersionsToDeleteOperator`: Calculates which versions fall outside the retention policy (based on `min_versions_to_keep` and `version_cutoff_time`) [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs:4-7]().
- `DeleteUnusedFilesOperator`: Identifies and deletes segment files that are no longer referenced by any active version [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs:8-11]().
- `DeleteVersionsAtSysDbOperator`: Finalizes the process by removing version metadata from the SysDB [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs:15-18]().

Sources: [rust/garbage_collector/src/garbage_collector_component.rs:43-59](), [rust/garbage_collector/src/garbage_collector_orchestrator_v2.rs:60-93](), [rust/garbage_collector/src/config.rs:24-92]()

### GC Retention Policy

Retention is configured via `GarbageCollectorConfig` [rust/garbage_collector/src/config.rs:24-92]():
- `version_cutoff_time`: Duration after which a version is considered for GC.
- `min_versions_to_keep`: Minimum number of versions to preserve regardless of age.
- `collection_soft_delete_grace_period`: Delay before hard-deleting a collection marked as deleted.

Sources: [rust/garbage_collector/src/config.rs:30-55]()

## Implementation Details

### SysDB Implementations

Chroma supports multiple SysDB backends for version management:
- **SQLite**: Used in local/persistent modes. Stores metadata in local tables [rust/sysdb/src/sqlite.rs:50-54]().
- **gRPC (Postgres/Spanner)**: Used in distributed modes. Communicates with a coordinator service [rust/sysdb/src/sysdb.rs:103-108]().

### Python Bindings

The `Bindings` class in the Rust-to-Python bridge exposes collection and database management to the Python client [rust/python_bindings/src/bindings.rs:44-51](). This includes the `create_database`, `create_tenant`, and `list_collections` calls that interact with the versioning system [chromadb/api/rust.py:142-204]().

Sources: [rust/sysdb/src/sqlite.rs:50-54](), [rust/python_bindings/src/bindings.rs:44-51](), [chromadb/api/rust.py:142-204]()

---

# Page: Storage Layer

# Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/blockstore/Cargo.toml](rust/blockstore/Cargo.toml)
- [rust/blockstore/src/arrow/block/types.rs](rust/blockstore/src/arrow/block/types.rs)
- [rust/blockstore/src/arrow/blockfile.rs](rust/blockstore/src/arrow/blockfile.rs)
- [rust/blockstore/src/arrow/provider.rs](rust/blockstore/src/arrow/provider.rs)
- [rust/blockstore/src/arrow/root.rs](rust/blockstore/src/arrow/root.rs)
- [rust/blockstore/src/arrow/sparse_index.rs](rust/blockstore/src/arrow/sparse_index.rs)
- [rust/blockstore/src/memory/reader_writer.rs](rust/blockstore/src/memory/reader_writer.rs)
- [rust/blockstore/src/types/reader.rs](rust/blockstore/src/types/reader.rs)
- [rust/blockstore/tests/blockfile_writer_test.rs](rust/blockstore/tests/blockfile_writer_test.rs)
- [rust/index/src/fulltext/types.rs](rust/index/src/fulltext/types.rs)
- [rust/index/src/metadata/types.rs](rust/index/src/metadata/types.rs)
- [rust/index/tests/maxscore/ms_20_arrow_block_split.rs](rust/index/tests/maxscore/ms_20_arrow_block_split.rs)
- [rust/storage/Cargo.toml](rust/storage/Cargo.toml)
- [rust/storage/src/admissioncontrolleds3.rs](rust/storage/src/admissioncontrolleds3.rs)
- [rust/storage/src/config.rs](rust/storage/src/config.rs)
- [rust/storage/src/lib.rs](rust/storage/src/lib.rs)
- [rust/storage/src/local.rs](rust/storage/src/local.rs)
- [rust/storage/src/s3.rs](rust/storage/src/s3.rs)
- [rust/types/src/regex/hir.rs](rust/types/src/regex/hir.rs)
- [rust/types/src/regex/literal_expr.rs](rust/types/src/regex/literal_expr.rs)
- [rust/types/src/regex/mod.rs](rust/types/src/regex/mod.rs)
- [rust/types/src/where_parsing.rs](rust/types/src/where_parsing.rs)
- [rust/worker/benches/regex.rs](rust/worker/benches/regex.rs)

</details>



## Purpose and Scope

The Storage Layer provides a unified abstraction over different storage backends for persisting ChromaDB's data structures. This layer handles all interactions with durable storage, including blockfiles (Arrow-formatted data blocks), sparse indexes (roots), and HNSW index files. The storage layer supports multiple backend implementations (S3, GCS, local filesystem) and provides advanced features like request coalescing, rate limiting, and caching.

For information about how the storage layer integrates with the blockfile system, see [Blockstore and Arrow Provider](#7.3). For caching strategies that sit on top of storage, see [Caching Strategy](#7.4). For configuration details, see [Storage Abstraction](#7.1).

---

## Storage Abstraction and Interface

### The Storage Enum

The storage layer is unified under a single `Storage` enum that delegates to different backend implementations:

```mermaid
graph TB
    Storage["Storage enum<br/>(rust/storage/src/lib.rs)"]
    
    Storage --> S3["S3(S3Storage)<br/>AWS S3"]
    Storage --> Object["Object(ObjectStorage)<br/>GCS/Generic"]
    Storage --> Local["Local(LocalStorage)<br/>Filesystem"]
    Storage --> AC["AdmissionControlledS3<br/>S3 with advanced features"]
    
    S3 --> AWSSDK["aws-sdk-s3<br/>AWS Rust SDK"]
    Object --> ObjectStore["object_store crate<br/>Generic interface"]
    Local --> StdFS["std::fs<br/>File operations"]
    AC --> ACProvider["ACStorageProvider<br/>Wraps S3 or Object"]
```

**Unified Storage API**

The `Storage` enum provides a consistent interface across all backends defined in [rust/storage/src/lib.rs:238-469]():

| Method | Description | Returns |
|--------|-------------|---------|
| `get(key, options)` | Read object from storage | `Arc<Vec<u8>>` |
| `get_with_e_tag(key, options)` | Read with ETag for validation | `(Arc<Vec<u8>>, Option<ETag>)` |
| `fetch(key, options, fn)` | Read and transform in single operation | `(FetchReturn, Option<ETag>)` |
| `fetch_batch(keys, options, fn)` | Batch read with transformation | `(FetchReturn, Vec<Option<ETag>>)` |
| `put_bytes(key, bytes, options)` | Write bytes to storage | `Option<ETag>` |
| `put_file(key, path, options)` | Upload file to storage | `Option<ETag>` |
| `delete(key, options)` | Delete single object | `()` |
| `delete_many(keys)` | Batch delete objects | `DeletedObjects` |
| `rename(src, dst)` | Move object (copy + delete) | `()` |
| `copy(src, dst)` | Duplicate object | `()` |
| `list_prefix(prefix, options)` | List objects by prefix | `Vec<String>` |
| `confirm_same(key, etag)` | Verify object hasn't changed | `bool` |

**Options Structures**

The storage layer uses typed options for operation configuration defined in [rust/storage/src/lib.rs:506-582]():

- **`GetOptions`**: Includes priority (`P0`/`P1`), strong consistency flag, and request parallelism flag.
- **`PutOptions`**: Includes mode (`Upsert`, `IfNotExist`, `IfMatch(ETag)`), priority, and optional CMEK.
- **`DeleteOptions`**: Includes priority.

Sources: [rust/storage/src/lib.rs:209-469](), [rust/storage/src/lib.rs:506-582]()

---

## S3Storage Implementation

### Core S3 Client

The `S3Storage` struct wraps the AWS Rust SDK and provides basic S3 operations defined in [rust/storage/src/s3.rs:69-91]():

```mermaid
graph TB
    S3Storage["S3Storage<br/>(rust/storage/src/s3.rs:69)"]
    
    S3Storage --> Client["aws_sdk_s3::Client<br/>AWS SDK client"]
    S3Storage --> Config["S3StorageConfig<br/>bucket, timeouts, part sizes"]
    S3Storage --> Metrics["StorageMetrics<br/>s3_get_count, s3_put_latency_ms"]
    
    S3Storage --> Get["get(key, options)<br/>Single-part download"]
    S3Storage --> GetParallel["get_parallel(key)<br/>Multi-part range download"]
    S3Storage --> Put["put_bytes/put_file<br/>Oneshot or multipart upload"]
    S3Storage --> Delete["delete/delete_many<br/>Single or batch delete"]
    S3Storage --> Copy["copy/rename<br/>Server-side operations"]
    
    Get --> HeadObject["head_object()<br/>Get metadata"]
    GetParallel --> Ranges["get_key_ranges()<br/>Calculate byte ranges"]
    Put --> OneshotCheck["is_oneshot_upload()<br/>< upload_part_size_bytes"]
    
    OneshotCheck -->|Yes| Oneshot["oneshot_upload()<br/>Single PutObject"]
    OneshotCheck -->|No| Multipart["multipart_upload()<br/>CreateMultipartUpload + UploadPart + CompleteMultipartUpload"]
```

### Multipart Upload Strategy

For large objects (>= `upload_part_size_bytes`, default 5MB), S3Storage uses multipart uploads to improve reliability and enable resumption [rust/storage/src/s3.rs:198-230]():

1.  **Preparation**: Calculate part count and initialize upload ID via `prepare_multipart_upload()`.
2.  **Part Upload**: Upload parts via `upload_part()`.
3.  **Completion**: Finalize via `finish_multipart_upload()` with part ETags.

### Parallel Download Strategy

S3Storage supports parallel range requests to speed up large downloads [rust/storage/src/s3.rs:253-303]():

1.  **HEAD Request**: Determine object size and calculate byte ranges based on `download_part_size_bytes` (default 8MB).
2.  **Concurrent GETs**: Issue range requests concurrently using `buffer_unordered()`.
3.  **Buffer Assembly**: Write each range directly to pre-allocated buffer slice.

### Error Handling and Retry

The S3 client is configured with comprehensive error handling [rust/storage/src/s3.rs:133-186]():

-   **Retry Configuration**: Configurable retry count (default 3 attempts) with exponential backoff [rust/storage/src/config.rs:127-133]().
-   **Timeout Configuration**: Separate connect timeout (5s) and request timeout (60s) [rust/storage/src/config.rs:118-129]().
-   **Error Translation**: Converts AWS SDK errors to `StorageError` enum with context (e.g., mapping `NoSuchKey` to `StorageError::NotFound`) [rust/storage/src/s3.rs:142-147]().

Sources: [rust/storage/src/s3.rs:69-303](), [rust/storage/src/config.rs:80-162]()

---

## Admission Controlled S3 Storage

### Architecture Overview

`AdmissionControlledS3Storage` wraps either `S3Storage` or `ObjectStorage` with advanced proxy features for production workloads [rust/storage/src/admissioncontrolleds3.rs:332-343]():

```mermaid
graph TB
    subgraph "AdmissionControlledS3Storage"
        AC["AdmissionControlledS3Storage<br/>(admissioncontrolleds3.rs:332)"]
        
        AC --> Provider["ACStorageProvider<br/>S3 or Object backend"]
        AC --> Requests["outstanding_read_requests<br/>HashMap<String, InflightRequest>"]
        AC --> RateLimit["rate_limiter<br/>RateLimitPolicy"]
        AC --> Metrics["AdmissionControlledS3StorageMetrics<br/>Dedup, wait times"]
    end
    
    Provider --> S3Backend["S3Storage"]
    Provider --> ObjectBackend["ObjectStorage"]
    
    RateLimit --> CountPolicy["CountBasedPolicy<br/>Semaphore-based limiting"]
    
    Requests --> InflightReq["InflightRequest<br/>priority_holder, senders[]"]
    InflightReq --> PriorityHolder["PriorityHolder<br/>P0/P1 counters"]
```

### Request Coalescing (Deduplication)

The admission controller deduplicates concurrent read requests for the same key [rust/storage/src/admissioncontrolleds3.rs:826-1025]():

1.  **Lock and Check**: Acquire lock on `outstanding_read_requests` HashMap.
2.  **Existing Request**: If key exists, add a new sender channel to existing `InflightRequest` and await on receiver.
3.  **New Request**: Create new `InflightRequest` with first sender, spawn fetch task, and notify all waiters on completion.

### Priority Queue System

The storage layer implements a two-tier priority system for bandwidth allocation [rust/storage/src/admissioncontrolleds3.rs:607-622]():

| Priority | Use Case | Bandwidth Allocation |
|----------|----------|----------------------|
| `P0` | Synchronous user queries, critical operations | 70% (default) |
| `P1` | Background tasks (compaction, prefetch) | 30% (default) |

Sources: [rust/storage/src/admissioncontrolleds3.rs:1-1025](), [rust/storage/src/config.rs:179-204]()

---

## Blockstore and Arrow Provider

### BlockManager

The `BlockManager` handles all `Block` (data block) storage operations and caching [rust/blockstore/src/arrow/provider.rs:88-97]():

```mermaid
graph TB
    subgraph "BlockManager (provider.rs:88)"
        BM["BlockManager"]
        
        BM --> BlockCache["block_cache<br/>PersistentCache<Uuid, Block>"]
        BM --> Storage["storage: Storage<br/>Durable backend"]
    end
    
    BM --> Get["get(prefix_path, id, priority)<br/>Read block"]
    BM --> Prefetch["prefetch(prefix_path, id, priority)<br/>Disk-only cache"]
    BM --> Flush["flush(block, prefix_path, cmek)<br/>Write to storage"]
```

**Key Format** [rust/index/src/fulltext/types.rs:54-59]():
- Legacy collections: `hnsw/{uuid}/{file}`
- Modern collections: `{prefix_path}/hnsw/{uuid}/{file}`

### RootManager

The `RootManager` handles sparse index (root) storage and caching [rust/blockstore/src/arrow/provider.rs:95](). It is responsible for mapping keys to specific block IDs within a blockfile [rust/blockstore/src/arrow/sparse_index.rs:112-129]().

Sources: [rust/blockstore/src/arrow/provider.rs:58-127](), [rust/blockstore/src/arrow/sparse_index.rs:1-212]()

---

## Caching Strategy

ChromaDB employs a multi-tier caching strategy to minimize storage latency:

1.  **Memory Cache**: Uses `PersistentCache` to store deserialized `Block` and `RootReader` objects in memory [rust/blockstore/src/arrow/provider.rs:82-83]().
2.  **Disk Cache**: The `prefetch` mechanism writes blocks directly to the local disk cache to warm background tasks without polluting memory [rust/blockstore/src/arrow/provider.rs:143-153]().
3.  **HNSW Cache**: A specialized cache for HNSW index segments, restricted to one index per collection [rust/index/src/metadata/types.rs:54-59]().

For details, see [Caching Strategy](#7.4).

Sources: [rust/blockstore/src/arrow/provider.rs:80-176](), [rust/index/src/metadata/types.rs:54-59]()

---

## Configuration

The storage layer is configured via the `StorageConfig` enum, supporting `S3`, `Object`, `Local`, and `AdmissionControlledS3` [rust/storage/src/config.rs:14-24]().

**Example S3 Configuration Defaults** [rust/storage/src/config.rs:114-162]():
-   **Bucket**: `chroma-storage`
-   **Part Size**: 5MB (Upload), 8MB (Download)
-   **Retry Count**: 3

Sources: [rust/storage/src/config.rs:1-306]()

---

# Page: Storage Abstraction

# Storage Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/blockstore/src/arrow/provider.rs](rust/blockstore/src/arrow/provider.rs)
- [rust/storage/Cargo.toml](rust/storage/Cargo.toml)
- [rust/storage/src/admissioncontrolleds3.rs](rust/storage/src/admissioncontrolleds3.rs)
- [rust/storage/src/config.rs](rust/storage/src/config.rs)
- [rust/storage/src/lib.rs](rust/storage/src/lib.rs)
- [rust/storage/src/local.rs](rust/storage/src/local.rs)
- [rust/storage/src/s3.rs](rust/storage/src/s3.rs)

</details>



## Purpose and Scope

The Storage Abstraction provides a unified interface for persisting data to different storage backends including AWS S3, Google Cloud Storage (GCS), local filesystems, and admission-controlled variants. This abstraction allows ChromaDB components to interact with storage through a single `Storage` enum without needing to know which backend is in use.

This page covers the `Storage` enum and its variants, configuration, core operations, and options. For information about:
- Admission control features (rate limiting, request coalescing): see [Admission Controlled S3 Storage](#7.2)
- Blockfile storage: see [Blockstore and Arrow Provider](#7.3)
- Caching strategies: see [Caching Strategy](#7.4)

**Sources:** [rust/storage/src/lib.rs:1-51]()

---

## Storage Enum and Variants

The `Storage` enum is the central abstraction that unifies all storage backends. It provides a single interface for all storage operations while delegating to the appropriate backend implementation based on the variant.

Title: Storage Enum Architecture
```mermaid
graph TB
    Storage["Storage enum<br/>(rust/storage/src/config.rs)"]
    
    S3["S3(S3Storage)<br/>AWS S3 client<br/>rust/storage/src/s3.rs"]
    Object["Object(ObjectStorage)<br/>GCS via object_store crate<br/>rust/storage/src/object_storage.rs"]
    Local["Local(LocalStorage)<br/>Filesystem<br/>rust/storage/src/local.rs"]
    AC["AdmissionControlledS3<br/>(AdmissionControlledS3Storage)<br/>rust/storage/src/admissioncontrolleds3.rs"]
    
    Storage --> S3
    Storage --> Object
    Storage --> Local
    Storage --> AC
    
    AC --> ACProvider["ACStorageProvider enum<br/>(rust/storage/src/admissioncontrolleds3.rs)"]
    ACProvider --> ACS3["S3(Box<S3Storage>)"]
    ACProvider --> ACObj["Object(Box<ObjectStorage>)"]
```

The `Storage` enum has four primary variants defined in the configuration:

| Variant | Backend Implementation | Use Case | Configuration |
|---------|---------|------------------------------------------------|---------------|
| `S3` | `S3Storage` | Production AWS deployments | `StorageConfig::S3` |
| `Object` | `ObjectStorage` | Production GCS deployments (via `object_store` crate) | `StorageConfig::Object` |
| `Local` | `LocalStorage` | Development, testing, and ephemeral modes | `StorageConfig::Local` |
| `AdmissionControlledS3` | `AdmissionControlledS3Storage` | Production with rate limiting and coalescing | `StorageConfig::AdmissionControlledS3` |

**Sources:** [rust/storage/src/config.rs:14-24](), [rust/storage/src/admissioncontrolleds3.rs:38-42]()

---

## Storage Backend Implementations

### S3Storage

`S3Storage` provides direct access to AWS S3 using the `aws-sdk-s3` client. It supports multipart uploads and downloads with configurable part sizes.

**Key Features:**
- **Multipart Uploads**: Automatically splits large files based on `upload_part_size_bytes` [rust/storage/src/s3.rs:72]().
- **Parallel Downloads**: Utilizes range requests based on `download_part_size_bytes` [rust/storage/src/s3.rs:73]().
- **Configurable Retry**: Uses `RetryConfig` and `TokenBucket` for resilient communication [rust/storage/src/s3.rs:17-20]().
- **Testing Support**: Includes `create_bucket` for automated test environment setup [rust/storage/src/s3.rs:93-129]().

**Sources:** [rust/storage/src/s3.rs:69-91](), [rust/storage/src/config.rs:84-111]()

### LocalStorage

`LocalStorage` provides a filesystem-based storage implementation. It is primarily used for the `PersistentClient` and `EphemeralClient` modes in Python/Rust, or for local testing.

**Key Features:**
- **Simple File I/O**: Maps keys directly to file paths relative to a `root` directory [rust/storage/src/local.rs:22-24]().
- **ETag Emulation**: Generates ETags using `DefaultHasher` on the file content [rust/storage/src/local.rs:34-38]().
- **Directory Management**: Automatically creates parent directories during `put_bytes` [rust/storage/src/local.rs:83-89]().

**Sources:** [rust/storage/src/local.rs:21-32](), [rust/storage/src/config.rs:191-193]()

### ObjectStorage

The `ObjectStorage` implementation leverages the `object_store` crate, which provides a unified interface for various cloud object storage services, including Google Cloud Storage (GCS). This allows ChromaDB to support GCS without directly integrating the GCS SDK.

**Key Features:**
- **Generic Object Store**: Uses the `object_store` crate for backend-agnostic object storage operations.
- **GCS Support**: Configurable to connect to GCS buckets.
- **Multipart Uploads**: Supports multipart uploads for large objects.
- **Range Downloads**: Allows fetching specific byte ranges of an object.

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:41](), [rust/storage/src/admissioncontrolleds3.rs:48](), [rust/storage/src/admissioncontrolleds3.rs:55]()

### AdmissionControlledS3Storage

This variant acts as a high-performance wrapper. It manages a pool of permits via `tokio::sync::Semaphore` to prevent overwhelming the backend [rust/storage/src/admissioncontrolleds3.rs:31-35](). It can wrap either `S3Storage` or `ObjectStorage` via the `ACStorageProvider` enum [rust/storage/src/admissioncontrolleds3.rs:38-42]().

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:1-60]()

---

## Configuration System

The `StorageConfig` enum provides type-safe configuration for all storage backends.

Title: Storage Configuration to Entity Mapping
```mermaid
graph LR
    subgraph "Configuration Space"
        S3Cfg["S3StorageConfig<br/>(rust/storage/src/config.rs)"]
        ObjectCfg["ObjectStorageConfig<br/>(rust/storage/src/config.rs)"]
        LocalCfg["LocalStorageConfig<br/>(rust/storage/src/config.rs)"]
        ACCfg["AdmissionControlledS3StorageConfig<br/>(rust/storage/src/config.rs)"]
    end

    subgraph "Code Entity Space"
        S3Inst["S3Storage struct<br/>(rust/storage/src/s3.rs)"]
        ObjectInst["ObjectStorage struct<br/>(rust/storage/src/object_storage.rs)"]
        LocalInst["LocalStorage struct<br/>(rust/storage/src/local.rs)"]
        ACInst["AdmissionControlledS3Storage struct<br/>(rust/storage/src/admissioncontrolleds3.rs)"]
    end

    S3Cfg -.-> S3Inst
    ObjectCfg -.-> ObjectInst
    LocalCfg -.-> LocalInst
    ACCfg -.-> ACInst
```

### S3CredentialsConfig
Supports multiple authentication methods for S3:
- `Minio`: Hardcoded credentials for local MinIO [rust/storage/src/config.rs:35]().
- `Localhost`: For local development [rust/storage/src/config.rs:36]().
- `AWS`: Standard AWS SDK credential chain [rust/storage/src/config.rs:37]().
- `Explicit`: Manual provision of `access_key_id`, `secret_access_key`, and `region` [rust/storage/src/config.rs:41-50]().

**Sources:** [rust/storage/src/config.rs:32-51]()

---

## Core Operations API

The abstraction provides a unified set of asynchronous methods. All backends must handle these operations, though some (like `LocalStorage`) may return `StorageError::NotImplemented` for complex features like `confirm_same` [rust/storage/src/local.rs:72-74]().

### Key Methods

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `get` | Fetch object bytes | Supports range fetches in S3/Object [rust/storage/src/s3.rs:133-186]() |
| `get_with_e_tag` | Fetch bytes + version | Used for optimistic concurrency [rust/storage/src/local.rs:63-70]() |
| `put_bytes` | Write bytes to storage | Handles oneshot vs multipart logic [rust/storage/src/admissioncontrolleds3.rs:148-182]() |
| `delete_many` | Batch deletion | Optimized for S3 batch delete API [rust/storage/src/s3.rs:48-66]() |
| `list_prefix` | List keys by prefix | Useful for index file discovery [rust/storage/src/local.rs:215-216]() |

### Integration with HNSW Index
The `HnswIndexProvider` uses the storage abstraction to persist the 4 binary files required by the index (`header.bin`, `data_level0.bin`, `length.bin`, `link_lists.bin`).

Title: HNSW Index Persistence Flow
```mermaid
sequenceDiagram
    participant P as HnswIndexProvider
    participant S as Storage Enum
    participant B as S3Storage / LocalStorage

    P->>S: put_bytes(key, bytes, PutOptions)
    S->>B: Dispatch to variant implementation
    B-->>S: ETag / Success
    S-->>P: Result<Option<ETag>, StorageError>
```

**Sources:** [rust/blockstore/src/arrow/provider.rs:80](), [rust/blockstore/src/arrow/provider.rs:99]()

---

## Error Handling

The `StorageError` enum maps backend-specific errors (AWS SDK errors, IO errors) into a unified Chroma error space.

| Variant | Error Code | Description |
|---------|------------|-------------|
| `NotFound` | `NotFound` | Object does not exist at path [rust/storage/src/lib.rs:71-76]() |
| `AlreadyExists` | `AlreadyExists` | Conflict during `IfNotExist` put [rust/storage/src/lib.rs:97-103]() |
| `PermissionDenied` | `PermissionDenied` | ACL or IAM failure [rust/storage/src/lib.rs:130-135]() |
| `Backoff` | `ResourceExhausted` | 429 SlowDown or rate limit hit [rust/storage/src/lib.rs:163-164]() |

**Sources:** [rust/storage/src/lib.rs:54-187]()

---

# Page: Admission Controlled S3 Storage

# Admission Controlled S3 Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/blockstore/src/arrow/provider.rs](rust/blockstore/src/arrow/provider.rs)
- [rust/storage/Cargo.toml](rust/storage/Cargo.toml)
- [rust/storage/src/admissioncontrolleds3.rs](rust/storage/src/admissioncontrolleds3.rs)
- [rust/storage/src/config.rs](rust/storage/src/config.rs)
- [rust/storage/src/lib.rs](rust/storage/src/lib.rs)
- [rust/storage/src/local.rs](rust/storage/src/local.rs)
- [rust/storage/src/s3.rs](rust/storage/src/s3.rs)

</details>



## Purpose and Scope

The Admission Controlled S3 Storage system provides a proxy layer over S3 storage that implements request coalescing, rate limiting, and priority-based bandwidth allocation. This system prevents thundering herd problems by deduplicating concurrent requests for the same S3 key and manages S3 API rate limits through semaphore-based admission control.

For general storage abstraction concepts, see [Storage Abstraction Layer](7.1). For caching behavior built on top of this system, see [Caching Strategy](7.4).

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:38-50]()

## Architecture Overview

The `AdmissionControlledS3Storage` struct wraps an underlying storage provider (either `S3Storage` or `ObjectStorage`) via the `ACStorageProvider` enum and adds three main capabilities:

1. **Request Coalescing**: Deduplicates concurrent requests for identical keys.
2. **Rate Limiting**: Controls concurrent S3 requests via semaphore-based policies.
3. **Priority Management**: Allocates bandwidth based on request priority levels.

### Component Structure

```mermaid
graph TB
    Client1["Client Request 1<br/>key=abc, priority=P0"]
    Client2["Client Request 2<br/>key=abc, priority=P1"]
    Client3["Client Request 3<br/>key=def, priority=P0"]
    
    ACS["AdmissionControlledS3Storage"]
    OutstandingReqs["outstanding_read_requests<br/>Mutex<HashMap<String, InflightRequest>>"]
    RateLimiter["rate_limiter<br/>Arc<RateLimitPolicy>"]
    Provider["storage: ACStorageProvider"]
    
    Client1 --> ACS
    Client2 --> ACS
    Client3 --> ACS
    
    ACS --> OutstandingReqs
    ACS --> RateLimiter
    ACS --> Provider
    
    Provider -->|"S3(Box<S3Storage>)"| S3Storage["S3Storage<br/>AWS SDK client"]
    Provider -->|"Object(Box<ObjectStorage>)"| ObjectStorage["ObjectStorage<br/>object_store crate"]
    
    OutstandingReqs -.->|"Dedupe key='abc'"| InflightReq1["InflightRequest<br/>priority_holder<br/>senders: Vec<oneshot>"]
    OutstandingReqs -.->|"New key='def'"| InflightReq2["InflightRequest<br/>priority_holder<br/>senders: Vec<oneshot>"]
    
    RateLimiter --> CountPolicy["CountBasedPolicy<br/>semaphores per priority<br/>bandwidth_allocation"]
    
    InflightReq1 -.->|"Priority upgrade P1->P0"| PriorityUpgrade["priority_upgrade_channel<br/>broadcast::Sender"]
    
    S3Storage --> S3["AWS S3 SDK<br/>GetObject/PutObject"]
    ObjectStorage --> GCS["Google Cloud Storage<br/>via object_store crate"]
```

The `ACStorageProvider` enum allows admission control to work with multiple storage backends. The wrapper delegates all storage operations (get, put, delete, etc.) to the underlying provider while applying admission control policies uniformly.

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:38-50](), [rust/storage/src/admissioncontrolleds3.rs:332-343](), [rust/storage/src/admissioncontrolleds3.rs:411-433]()

## Request Deduplication (Coalescing)

When multiple clients concurrently request the same S3 key, the admission control system deduplicates these requests by maintaining a hashmap of inflight requests keyed by a composite key (for batch requests, the key is a pipe-separated concatenation of all keys).

### Cleanup Guard Mechanism

The system uses `InflightRequestCleanupGuard` to ensure proper cleanup in all scenarios (success, error, or cancellation):

| Cleanup Phase | Responsibility | When It Happens |
|---------------|----------------|-----------------|
| **Priority cleanup** | Remove priority from `PriorityHolder`, signal upgrade channel | On Drop if not completed |
| **Map entry removal** | Remove key from `outstanding_read_requests` | On Drop if inserted and not completed |
| **Counter decrement** | Decrement `outstanding_counter` | On `.complete()` or Drop |

The guard is created before inserting into the map and upgraded after insertion in `read_from_storage`.

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:406-512](), [rust/storage/src/admissioncontrolleds3.rs:540-560]()

### Deduplication Flow

```mermaid
sequenceDiagram
    participant C1 as "Client 1<br/>(Request key='hnsw/abc/header.bin')"
    participant C2 as "Client 2<br/>(Request same key)"
    participant Lock as "outstanding_read_requests<br/>Mutex"
    participant Inflight as "InflightRequest"
    participant S3Task as "Spawned S3 Task"
    participant S3 as "S3Storage"
    
    C1->>Lock: lock().await
    Lock->>C1: acquired
    C1->>Lock: Check if key exists
    Lock-->>C1: Not found
    C1->>Inflight: Create new InflightRequest<br/>senders=[tx1]
    C1->>Lock: Insert key->InflightRequest
    C1->>Lock: drop(lock)
    C1->>S3Task: spawn(fetch_from_s3)
    C1->>C1: await rx1
    
    C2->>Lock: lock().await
    Lock->>C2: acquired
    C2->>Lock: Check if key exists
    Lock-->>C2: Found existing request!
    C2->>Inflight: senders.push(tx2)
    C2->>Inflight: maybe_update_priority(P0)
    C2->>Lock: drop(lock)
    C2->>C2: await rx2
    
    S3Task->>S3: get_with_e_tag(key)
    S3-->>S3Task: (bytes, etag)
    S3Task->>Lock: lock().await and remove key
    S3Task->>Inflight: Send result to all senders
    S3Task->>C1: tx1.send((bytes, etag))
    S3Task->>C2: tx2.send((bytes, etag))
```

The `InflightRequest` structure tracks all clients waiting for the same key.

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:177-207](), [rust/storage/src/admissioncontrolleds3.rs:540-680]()

## Rate Limiting and Priority Management

### Priority Levels

The system supports two priority levels defined in `StorageRequestPriority`:

| Priority | Numeric Value | Use Case | Default Bandwidth |
|----------|---------------|----------|-------------------|
| `P0` | 0 | High priority (hot path, query serving) | 70% |
| `P1` | 1 | Low priority (prefetch, background) | 30% |

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:209-224]()

### CountBasedPolicy Rate Limiter

The `CountBasedPolicy` implements rate limiting using per-priority semaphores. When a request with priority `P` arrives, it attempts to acquire a permit from the corresponding semaphore based on the `bandwidth_allocation` configuration.

```mermaid
graph TB
    Policy["CountBasedPolicy"]
    MaxTokens["max_concurrent_requests: usize<br/>(e.g., 30 total)"]
    BandwidthAlloc["bandwidth_allocation: Vec<f32><br/>[0.7, 0.3] for [P0, P1]"]
    
    Policy --> MaxTokens
    Policy --> BandwidthAlloc
    
    Sem0["Semaphore for P0<br/>permits = 30 * 0.7 = 21"]
    Sem1["Semaphore for P1<br/>permits = 30 * 0.3 = 9"]
    
    BandwidthAlloc -.-> Sem0
    BandwidthAlloc -.-> Sem1
    
    Request["Incoming Request<br/>priority=P0"]
    Request -->|"acquire()"| Sem0
    Sem0 -->|"SemaphorePermit"| Proceed["Proceed to S3"]
    Sem0 -.->|"No permits"| Wait["Wait in queue"]
```

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:776-912](), [rust/storage/src/config.rs:241-252]()

### Priority Holder

The `PriorityHolder` tracks the highest active priority for an inflight request using atomic counters for each priority level (`p0`, `p1`). The `get_priority()` method returns the highest non-zero priority.

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:225-284]()

## Priority Upgrade Mechanism

When a high-priority request arrives for a key that's already being fetched at low priority, the system upgrades the priority to reduce latency using a `priority_upgrade_channel`.

```mermaid
sequenceDiagram
    participant LowReq as "Low Priority Request<br/>(P1, in semaphore queue)"
    participant HighReq as "High Priority Request<br/>(P0, arrives later)"
    participant Lock as "outstanding_read_requests"
    participant Context as "InflightRequestContext"
    participant Channel as "priority_upgrade_channel<br/>broadcast"
    participant Semaphore as "Semaphore P0/P1"
    
    Note over LowReq: Already waiting for token
    
    HighReq->>Lock: lock().await
    HighReq->>Context: maybe_update_priority(P0)
    Context->>Context: priority_holder.add_priority(P0)
    Context->>Context: Check: P0 < P1? (yes)
    Context->>Channel: send() upgrade signal
    Context->>HighReq: RollbackPriorityOnDrop guard
    HighReq->>Lock: drop(lock)
    
    Note over LowReq: In RateLimitPolicy::enter()
    LowReq->>Channel: subscribe to priority_upgrade_channel
    
    rect rgb(245, 245, 245)
        Note over LowReq,Semaphore: Priority upgrade detected
        LowReq->>Channel: recv() signal
        LowReq->>Context: Get new priority (P0)
        LowReq->>Semaphore: Cancel P1 acquire, start P0 acquire
    end
    
    Semaphore-->>LowReq: P0 permit acquired faster
    LowReq->>LowReq: Proceed with S3 fetch
```

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:113-175](), [rust/storage/src/admissioncontrolleds3.rs:914-1057]()

## Parallel Fetching for Large Objects

For objects larger than the `download_part_size_bytes` threshold (default 8MB), the system performs parallel range requests.

```mermaid
graph TB
    GetRequest["get_with_e_tag(key, options)"]
    CheckParallel{"options.request_parallelism<br/>enabled?"}
    
    GetRequest --> CheckParallel
    CheckParallel -->|"Yes"| ParallelFetch["parallel_fetch()"]
    CheckParallel -->|"No"| StandardFetch["read_from_storage()<br/>(single GetObject)"]
    
    ParallelFetch --> HeadObject["S3: HeadObject<br/>get content_length"]
    HeadObject --> CalcRanges["Calculate ranges<br/>chunk_size = 8MB<br/>num_parts = ceil(size/chunk_size)"]
    
    CalcRanges --> SpawnTasks["Spawn parallel tasks<br/>for each range"]
    
    SpawnTasks --> Task1["Task 1: bytes=0-8388607"]
    SpawnTasks --> Task2["Task 2: bytes=8388608-16777215"]
    SpawnTasks --> Task3["Task 3: bytes=16777216-..."]
    
    Task1 --> Acquire1["Acquire rate limit token"]
    Task2 --> Acquire2["Acquire rate limit token"]
    Task3 --> Acquire3["Acquire rate limit token"]
    
    Acquire1 --> Range1["S3: GetObject<br/>with Range header"]
    Acquire2 --> Range2["S3: GetObject<br/>with Range header"]
    Acquire3 --> Range3["S3: GetObject<br/>with Range header"]
    
    Range1 --> Write1["Write to output_buffer[0..8MB]"]
    Range2 --> Write2["Write to output_buffer[8MB..16MB]"]
    Range3 --> Write3["Write to output_buffer[16MB..]"]
    
    Write1 --> Assemble["Assemble complete buffer"]
    Write2 --> Assemble
    Write3 --> Assemble
```

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:326-409](), [rust/storage/src/s3.rs:150-180](), [rust/storage/src/config.rs:151-153]()

## Configuration

### AdmissionControlledS3StorageConfig Structure

The configuration encompasses S3 settings and the rate limiting policy.

```mermaid
classDiagram
    class AdmissionControlledS3StorageConfig {
        +S3StorageConfig s3_config
        +RateLimitingConfig rate_limiting_policy
    }
    
    class S3StorageConfig {
        +String bucket
        +S3CredentialsConfig credentials
        +u64 connect_timeout_ms
        +u64 request_timeout_ms
        +u32 request_retry_count
        +usize upload_part_size_bytes
        +usize download_part_size_bytes
    }
    
    class RateLimitingConfig {
        <<enumeration>>
        CountBasedPolicy(CountBasedPolicyConfig)
    }
    
    class CountBasedPolicyConfig {
        +usize max_concurrent_requests
        +Vec~f32~ bandwidth_allocation
    }
    
    AdmissionControlledS3StorageConfig --> S3StorageConfig
    AdmissionControlledS3StorageConfig --> RateLimitingConfig
    RateLimitingConfig --> CountBasedPolicyConfig
```

**Sources:** [rust/storage/src/config.rs:196-215](), [rust/storage/src/config.rs:241-252]()

### Default Configuration Values

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `max_concurrent_requests` | 30 | Total concurrent S3 requests allowed |
| `bandwidth_allocation` | `[0.7, 0.3]` | 70% for P0, 30% for P1 |
| `download_part_size_bytes` | 8MB | Chunk size for parallel downloads |
| `upload_part_size_bytes` | 5MB | Part size for multipart uploads |

**Sources:** [rust/storage/src/config.rs:147-153](), [rust/storage/src/config.rs:254-266]()

## Integration with Other Systems

### HNSW Index Provider Integration

The `HnswIndexProvider` uses `AdmissionControlledS3Storage` to load HNSW index files with high priority (`P0`) and parallelism enabled.

**Sources:** [rust/blockstore/src/arrow/provider.rs:128-152]()

### BlockManager Integration

The `BlockManager` in the Arrow blockfile provider uses admission controlled storage for reading blocks. Prefetch operations use low priority (`P1`) to avoid impacting query latency.

**Sources:** [rust/blockstore/src/arrow/provider.rs:148-152]()

## Metrics and Observability

The admission control system exposes OpenTelemetry metrics including `nac_dedup_count`, `nac_priority_increase_sent`, and histograms for lock wait durations and outstanding request counts.

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:52-109](), [rust/storage/src/admissioncontrolleds3.rs:551-556]()

## Storage Layer Abstraction

The `Storage` enum provides a unified interface, with `AdmissionControlledS3` being one of the supported variants.

**Sources:** [rust/storage/src/lib.rs:206-222]()

## Request Flow Summary

```mermaid
flowchart TB
    Start["Client Request<br/>get(key, priority)"]
    
    Start --> CheckCache{"Key in<br/>outstanding_read_requests?"}
    
    CheckCache -->|"Yes<br/>(deduped)"| AddSender["Add oneshot sender<br/>to existing InflightRequest"]
    CheckCache -->|"No"| CreateInflight["Create new InflightRequest<br/>spawn S3 fetch task"]
    
    AddSender --> MaybeUpgrade["maybe_update_priority()<br/>if higher priority"]
    MaybeUpgrade --> WaitResult["await oneshot receiver"]
    
    CreateInflight --> AcquireToken["RateLimitPolicy::enter()<br/>acquire semaphore permit"]
    AcquireToken --> WaitSemaphore{"Permit<br/>available?"}
    
    WaitSemaphore -->|"No"| QueueWait["Wait in semaphore queue<br/>with priority upgrade monitoring"]
    WaitSemaphore -->|"Yes"| FetchS3["Fetch from S3<br/>(parallel if large object)"]
    
    QueueWait -.->|"Priority upgrade signal"| SwitchSemaphore["Switch to higher<br/>priority semaphore"]
    SwitchSemaphore --> FetchS3
    
    FetchS3 --> Cleanup["Remove from outstanding_read_requests<br/>send result to all waiters"]
    Cleanup --> ReleaseToken["Drop permit (RAII)<br/>release semaphore"]
    
    WaitResult --> Done["Return (bytes, etag)"]
    ReleaseToken --> Done
```

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:435-491](), [rust/storage/src/admissioncontrolleds3.rs:540-680]()

---

# Page: Blockstore and Arrow Provider

# Blockstore and Arrow Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/blockstore/Cargo.toml](rust/blockstore/Cargo.toml)
- [rust/blockstore/src/arrow/block/delta/builder_storage.rs](rust/blockstore/src/arrow/block/delta/builder_storage.rs)
- [rust/blockstore/src/arrow/block/delta/data_record.rs](rust/blockstore/src/arrow/block/delta/data_record.rs)
- [rust/blockstore/src/arrow/block/delta/mod.rs](rust/blockstore/src/arrow/block/delta/mod.rs)
- [rust/blockstore/src/arrow/block/delta/ordered_block_delta.rs](rust/blockstore/src/arrow/block/delta/ordered_block_delta.rs)
- [rust/blockstore/src/arrow/block/delta/single_column_size_tracker.rs](rust/blockstore/src/arrow/block/delta/single_column_size_tracker.rs)
- [rust/blockstore/src/arrow/block/delta/single_column_storage.rs](rust/blockstore/src/arrow/block/delta/single_column_storage.rs)
- [rust/blockstore/src/arrow/block/delta/spann_posting_list_delta.rs](rust/blockstore/src/arrow/block/delta/spann_posting_list_delta.rs)
- [rust/blockstore/src/arrow/block/delta/storage.rs](rust/blockstore/src/arrow/block/delta/storage.rs)
- [rust/blockstore/src/arrow/block/delta/unordered_block_delta.rs](rust/blockstore/src/arrow/block/delta/unordered_block_delta.rs)
- [rust/blockstore/src/arrow/block/types.rs](rust/blockstore/src/arrow/block/types.rs)
- [rust/blockstore/src/arrow/block/value/data_record_value.rs](rust/blockstore/src/arrow/block/value/data_record_value.rs)
- [rust/blockstore/src/arrow/block/value/mod.rs](rust/blockstore/src/arrow/block/value/mod.rs)
- [rust/blockstore/src/arrow/block/value/roaring_bitmap_value.rs](rust/blockstore/src/arrow/block/value/roaring_bitmap_value.rs)
- [rust/blockstore/src/arrow/block/value/spann_posting_list_value.rs](rust/blockstore/src/arrow/block/value/spann_posting_list_value.rs)
- [rust/blockstore/src/arrow/block/value/str_value.rs](rust/blockstore/src/arrow/block/value/str_value.rs)
- [rust/blockstore/src/arrow/block/value/u32_value.rs](rust/blockstore/src/arrow/block/value/u32_value.rs)
- [rust/blockstore/src/arrow/block/value/uint32array_value.rs](rust/blockstore/src/arrow/block/value/uint32array_value.rs)
- [rust/blockstore/src/arrow/blockfile.rs](rust/blockstore/src/arrow/blockfile.rs)
- [rust/blockstore/src/arrow/concurrency_test.rs](rust/blockstore/src/arrow/concurrency_test.rs)
- [rust/blockstore/src/arrow/ordered_blockfile_writer.rs](rust/blockstore/src/arrow/ordered_blockfile_writer.rs)
- [rust/blockstore/src/arrow/root.rs](rust/blockstore/src/arrow/root.rs)
- [rust/blockstore/src/arrow/sparse_index.rs](rust/blockstore/src/arrow/sparse_index.rs)
- [rust/blockstore/src/arrow/types.rs](rust/blockstore/src/arrow/types.rs)
- [rust/blockstore/src/memory/reader_writer.rs](rust/blockstore/src/memory/reader_writer.rs)
- [rust/blockstore/src/memory/storage.rs](rust/blockstore/src/memory/storage.rs)
- [rust/blockstore/src/types/reader.rs](rust/blockstore/src/types/reader.rs)
- [rust/blockstore/src/types/value.rs](rust/blockstore/src/types/value.rs)
- [rust/blockstore/tests/blockfile_writer_test.proptest-regressions](rust/blockstore/tests/blockfile_writer_test.proptest-regressions)
- [rust/blockstore/tests/blockfile_writer_test.rs](rust/blockstore/tests/blockfile_writer_test.rs)
- [rust/index/src/fulltext/types.rs](rust/index/src/fulltext/types.rs)
- [rust/index/src/metadata/types.rs](rust/index/src/metadata/types.rs)
- [rust/index/tests/maxscore/ms_20_arrow_block_split.rs](rust/index/tests/maxscore/ms_20_arrow_block_split.rs)
- [rust/types/src/regex/hir.rs](rust/types/src/regex/hir.rs)
- [rust/types/src/regex/literal_expr.rs](rust/types/src/regex/literal_expr.rs)
- [rust/types/src/regex/mod.rs](rust/types/src/regex/mod.rs)
- [rust/types/src/spann_posting_list.rs](rust/types/src/spann_posting_list.rs)
- [rust/types/src/where_parsing.rs](rust/types/src/where_parsing.rs)
- [rust/worker/benches/regex.rs](rust/worker/benches/regex.rs)

</details>



This document describes ChromaDB's blockfile-based storage system, focusing on the Arrow-backed storage format, the `ArrowBlockfileProvider`, and the underlying storage management components (`BlockManager` and `RootManager`). Blockfiles provide the foundational storage abstraction for persisting structured data to S3/object storage. For information about how segments use blockfiles, see [6.5](). For details on the storage backends and caching infrastructure, see [7.1](), [7.2](), and [7.4]().

## Overview

ChromaDB's blockstore implements a two-layer architecture for persistent storage:

| Layer | Component | Description |
|-------|-----------|-------------|
| **Provider** | `ArrowBlockfileProvider` | Manages blockfile lifecycle, coordinates caching, provides factory methods for readers/writers [rust/blockstore/src/arrow/provider.rs:58-61]() |
| **Storage** | `BlockManager` + `RootManager` | Handle block-level operations (fetch, cache, commit) and root metadata management [rust/blockstore/src/arrow/provider.rs:88-95]() |

The system uses Apache Arrow as the underlying data format, providing:
- **Columnar storage**: Efficient serialization and deserialization [rust/blockstore/src/arrow/block/types.rs:80-97]()
- **Zero-copy reads**: Minimal memory overhead when reading from cache [rust/blockstore/src/arrow/block/types.rs:67-78]()
- **Schema flexibility**: Support for heterogeneous key-value data types via `ArrowWriteableKey` and `ArrowWriteableValue` [rust/blockstore/src/arrow/provider.rs:7-8]()

All blockfiles are immutable once flushed to S3, following a log-structured merge pattern where updates create new blockfiles rather than modifying existing ones.

**Sources:** [rust/blockstore/src/arrow/provider.rs:1-127](), [rust/blockstore/src/arrow/block/types.rs:80-97]()

## Blockfile Structure and Naming

### Physical Layout

A blockfile consists of two primary components stored separately in S3/object storage:

| Component | Purpose | Storage Pattern | Contents |
|-----------|---------|-----------------|----------|
| **Root** | Sparse index and metadata | `{prefix_path}/block/{blockfile_uuid}` | Block UUIDs, key ranges, record counts [rust/blockstore/src/arrow/root.rs:10-20]() |
| **Blocks** | Actual data in Arrow format | `{prefix_path}/block/{block_uuid}` | Arrow RecordBatches with key-value pairs [rust/blockstore/src/arrow/block/types.rs:92-97]() |

**Key Observations:**
- Each blockfile has a UUID identifier [rust/blockstore/src/arrow/blockfile.rs:35]()
- The `prefix_path` is typically `{tenant}/{database}/{collection}/` for namespacing.
- Blocks are stored as individual S3 objects for efficient parallel access.
- The root is stored using `BlockManager::format_key()` which produces `{prefix_path}/block/{uuid}`.

**Sources:** [rust/blockstore/src/arrow/blockfile.rs:27-38](), [rust/blockstore/src/arrow/root.rs:10-20](), [rust/blockstore/src/arrow/block/types.rs:92-97]()

### Arrow Format Details

Blocks store data as Arrow `RecordBatch` with the following structure:

```mermaid
graph TB
    RecordBatch["Arrow RecordBatch"]
    
    subgraph "Schema"
        PrefixField["prefix: Utf8Array"]
        KeyField["key: Union(Utf8, Binary, ...)"]
        ValueField["value: Union(Utf8, Binary, List, ...)"]
    end
    
    RecordBatch --> PrefixField
    RecordBatch --> KeyField
    RecordBatch --> ValueField
    
    PrefixField -.->|"e.g. 'metadata'"| Example1["Row: prefix='metadata'"]
    KeyField -.->|"e.g. 'city'"| Example1
    ValueField -.->|"e.g. RoaringBitmap"| Example1
```

**Diagram: Arrow RecordBatch schema used in blocks**

The key-value abstraction is mapped to Arrow types via the `ArrowWriteableKey` and `ArrowWriteableValue` traits, which define how Rust types serialize to Arrow schemas. The data is stored in sorted order by prefix and key for efficient lookups [rust/blockstore/src/arrow/block/types.rs:93-94]().

**Sources:** [rust/blockstore/src/arrow/block/types.rs:92-104](), [rust/blockstore/src/arrow/types.rs:1-85]()

## ArrowBlockfileProvider

The `ArrowBlockfileProvider` is the primary interface for creating, reading, and writing blockfiles. It coordinates between the `BlockManager` and `RootManager` to provide a high-level API.

### Component Architecture

```mermaid
graph TB
    subgraph "ArrowBlockfileProvider"
        Provider["ArrowBlockfileProvider<br/>{block_manager, root_manager}"]
    end
    
    subgraph "Block Management"
        BM["BlockManager<br/>{storage, block_cache, metrics}"]
        BlockCache["PersistentCache<Uuid, Block><br/>(Foyer disk+mem cache)"]
    end
    
    subgraph "Root Management"
        RM["RootManager<br/>{storage, cache, prefetched_roots}"]
        RootCache["PersistentCache<Uuid, RootReader><br/>(Foyer disk+mem cache)"]
    end
    
    subgraph "Storage Layer"
        Storage["Storage enum<br/>(S3, Object, Local, AdmissionControlledS3)"]
    end
    
    Provider --> BM
    Provider --> RM
    BM --> BlockCache
    BM --> Storage
    RM --> RootCache
    RM --> Storage
```

**Diagram: ArrowBlockfileProvider component structure**

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `read<K, V>(options)` | Open existing blockfile for reading | `BlockfileReader<K, V>` [rust/blockstore/src/types/reader.rs:17-20]() |
| `write<K, V>(options)` | Create new blockfile or fork existing | `BlockfileWriter` [rust/blockstore/src/arrow/provider.rs:178-230]() |
| `prefetch(id, prefix_path)` | Preload all blocks for a blockfile | `usize` (blocks fetched) [rust/blockstore/src/arrow/provider.rs:128-176]() |

**Sources:** [rust/blockstore/src/arrow/provider.rs:78-230](), [rust/blockstore/src/types/reader.rs:17-20]()

### BlockManager

The `BlockManager` handles block-level operations including fetching, caching, and committing blocks.

```mermaid
graph LR
    subgraph "BlockManager Responsibilities"
        Create["create()<br/>Generate new delta blocks"]
        Fork["fork()<br/>Copy existing block structure"]
        Commit["commit()<br/>Convert delta to immutable Block"]
        Get["get()<br/>Fetch block from cache or S3"]
    end
    
    subgraph "Block Lifecycle"
        Delta["Delta<K, V><br/>(mutable)"]
        Block["Block<br/>(immutable Arrow RecordBatch)"]
        Cached["Cached in memory/disk"]
        S3Obj["S3 Object"]
    end
    
    Create --> Delta
    Fork --> Delta
    Delta --> Commit
    Commit --> Block
    Block --> Cached
    Cached --> Get
    Block -.flush.-> S3Obj
    S3Obj -.fetch.-> Get
```

**Diagram: BlockManager operations and block lifecycle**

**Key Implementation Details:**
- Blocks are identified by `Uuid` and stored with pattern `BlockManager::format_key(prefix_path, id)` [rust/blockstore/src/arrow/provider.rs:463-469]().
- The `commit<K, V>()` method takes a `Delta` and produces an immutable `Block` by calling `delta.finish::<K, V>()` [rust/blockstore/src/arrow/provider.rs:408-417]().
- Fetching uses `storage.fetch()` with a callback that deserializes Arrow data via `Block::from_bytes()` [rust/blockstore/src/arrow/provider.rs:490-500]().

**Sources:** [rust/blockstore/src/arrow/provider.rs:386-530]()

### RootManager

The `RootManager` manages blockfile root metadata, which contains the sparse index of blocks and their key ranges.

```mermaid
graph TB
    subgraph "RootManager"
        RM["RootManager<br/>{storage, cache, prefetched_roots}"]
    end
    
    subgraph "Root Operations"
        Get["get(id, prefix_path, max_block_size)<br/>Fetch or deserialize root"]
        GetBlocks["get_all_block_ids(id, prefix_path)<br/>Extract block UUIDs"]
        Fork["fork(source_id, new_id, prefix_path)<br/>Create COW root"]
        Flush["flush(prefix_path, id, root)<br/>Serialize and upload"]
    end
    
    subgraph "Storage"
        Cache["PersistentCache<Uuid, RootReader>"]
        S3Root["S3: {prefix_path}/block/{root_uuid}"]
    end
    
    RM --> Get
    RM --> GetBlocks
    RM --> Fork
    RM --> Flush
    
    Get -.->|"cache miss"| S3Root
    Get -.->|"cache hit"| Cache
    Flush -.->|"serialize RootWriter"| S3Root
```

**Diagram: RootManager operations**

**Root Structure:**
The `RootWriter` contains the `version`, `id`, `sparse_index`, `prefix_path`, and `max_block_size_bytes` [rust/blockstore/src/arrow/root.rs:76-82](). The `RootReader` is the deserialized version of this.

**Prefetching:**
- `RootManager` tracks recently prefetched roots in a `Mutex<HashSet<Uuid>>` with TTL [rust/blockstore/src/arrow/provider.rs:30-31]().
- `should_prefetch()` checks if root was accessed within `PREFETCH_TTL_HOURS` (8 hours) [rust/blockstore/src/arrow/provider.rs:53]().

**Sources:** [rust/blockstore/src/arrow/root.rs:1-200](), [rust/blockstore/src/arrow/provider.rs:52-54]()

## Blockfile Readers and Writers

### Creating Writers

The provider creates writers via the `write<K, V>()` method, supporting ordered or unordered mutation ordering [rust/blockstore/src/arrow/provider.rs:203-228]().

```mermaid
graph TB
    Options["BlockfileWriterOptions"]
    
    Options -->|"fork_from: Some(uuid)"| Fork["Fork existing blockfile"]
    Options -->|"fork_from: None"| Create["Create new blockfile"]
    
    Fork --> Ordered1["ArrowOrderedBlockfileWriter<br/>(if mutation_ordering == Ordered)"]
    Fork --> Unordered1["ArrowUnorderedBlockfileWriter<br/>(if mutation_ordering == Unordered)"]
    
    Create --> Ordered2["ArrowOrderedBlockfileWriter::new()"]
    Create --> Unordered2["ArrowUnorderedBlockfileWriter::new()"]
    
    Ordered1 -.->|"uses"| RootManager["RootManager::fork()"]
    Unordered1 -.->|"uses"| RootManager
```

**Diagram: Writer creation flow based on options**

**Sources:** [rust/blockstore/src/arrow/provider.rs:178-230]()

### ArrowUnorderedBlockfileWriter

The unordered writer is used for data where keys don't need to be sorted (e.g., metadata segments).

**Write Path:**
- `set()` inserts data into an `UnorderedBlockDelta` [rust/blockstore/src/arrow/blockfile.rs:177-182]().
- `commit()` flushes all deltas, applies migrations, and returns an `ArrowBlockfileFlusher` [rust/blockstore/src/arrow/blockfile.rs:118-173]().

**Sources:** [rust/blockstore/src/arrow/blockfile.rs:61-200]()

### ArrowOrderedBlockfileWriter

The ordered writer is used for data where keys must be strictly sorted (e.g., full-text indexes, sparse indexes).

**Write Path:**
- `set()` inserts data into an `OrderedBlockDelta` [rust/blockstore/src/arrow/ordered_blockfile_writer.rs:230-235]().
- If a write exceeds the `max_block_size_bytes`, the current delta is split into multiple blocks [rust/blockstore/src/arrow/ordered_blockfile_writer.rs:199-201]().
- `commit()` flushes all deltas, applies migrations, and returns an `ArrowBlockfileFlusher` [rust/blockstore/src/arrow/ordered_blockfile_writer.rs:141-189]().

**Sources:** [rust/blockstore/src/arrow/ordered_blockfile_writer.rs:66-235]()

### Sparse Index

The blockstore uses a `SparseIndex` to map key ranges to block UUIDs. The `SparseIndexDelimiter` uses a `CompositeKey` to define boundaries [rust/blockstore/src/arrow/sparse_index.rs:22-26](). The `SparseIndexWriter` manages a `BTreeMap` of these delimiters to block UUIDs [rust/blockstore/src/arrow/sparse_index.rs:68-75]().

```mermaid
graph TD
    SparseIndexWriter["SparseIndexWriter"]
    SparseIndexWriterData["SparseIndexWriterData<br/>(Arc<Mutex<...>>)"]
    ForwardMap["forward: BTreeMap<SparseIndexDelimiter, Uuid>"]
    ReverseMap["reverse: HashMap<Uuid, SparseIndexDelimiter>"]
    CountsMap["counts: BTreeMap<SparseIndexDelimiter, u32>"]

    SparseIndexWriter --> SparseIndexWriterData
    SparseIndexWriterData --> ForwardMap
    SparseIndexWriterData --> ReverseMap
    SparseIndexWriterData --> CountsMap

    SparseIndexDelimiter["SparseIndexDelimiter"]
    SparseIndexDelimiter --> Start["Start"]
    SparseIndexDelimiter --> Key["Key(CompositeKey)"]

    CompositeKey["CompositeKey<br/>(prefix, key)"]
    Key --> CompositeKey
```

**Diagram: Sparse Index Structure**

**Sources:** [rust/blockstore/src/arrow/sparse_index.rs:1-128]()

## Storage Integration

The blockstore abstracts over multiple storage backends via the `Storage` enum [rust/storage/src/config.rs:14-24]().

### Admission Controlled S3

The `AdmissionControlledS3Storage` provides request coalescing and rate limiting [rust/storage/src/admissioncontrolleds3.rs:38-42](). It wraps `S3Storage` or `ObjectStorage` and uses a `Semaphore` to control concurrency [rust/storage/src/admissioncontrolleds3.rs:31-35]().

**Sources:** [rust/storage/src/admissioncontrolleds3.rs:1-192](), [rust/storage/src/s3.rs:68-91]()

## Caching Strategy

The blockstore uses `chroma_cache` for multi-tier caching [rust/blockstore/src/arrow/provider.rs:82-83]().
- **Block Cache**: Caches deserialized `Block` objects using `PersistentCache<Uuid, Block>` [rust/blockstore/src/arrow/provider.rs:82]().
- **Root Cache**: Caches `RootReader` metadata [rust/blockstore/src/arrow/provider.rs:83]().

**Sources:** [rust/blockstore/src/arrow/provider.rs:78-97](), [rust/blockstore/src/arrow/block/types.rs:110-125]()

## Full-Text Index Integration

The `FullTextIndexWriter` uses `BlockfileWriter` to persist posting lists [rust/index/src/fulltext/types.rs:58-59](). It tokenizes documents using an `NgramTokenizer` and encodes token instances into the blockstore [rust/index/src/fulltext/types.rs:88-102]().

**Sources:** [rust/index/src/fulltext/types.rs:53-102]()

## Metadata Index Integration

The `MetadataIndexWriter` uses `BlockfileWriter` to store metadata index data. It supports different types of metadata (string, u32, f32, bool) and uses `RoaringBitmap` to store document IDs associated with metadata values [rust/index/src/metadata/types.rs:50-85](). The `look_up_key_and_populate_uncommitted_rbms` function handles read-then-write semantics for updates by populating uncommitted bitmaps from the blockfile reader [rust/index/src/metadata/types.rs:137-160]().

**Sources:** [rust/index/src/metadata/types.rs:50-85](), [rust/index/src/metadata/types.rs:137-160]()

## HNSW Index Integration

The `HnswIndexProvider` manages HNSW vector indexes, using `Storage` to fetch the 4 binary files required by `hnswlib` (`header.bin`, `data_level0.bin`, `length.bin`, `link_lists.bin`) [rust/index/src/hnsw_provider.rs:29-34]().

**Sources:** [rust/index/src/hnsw_provider.rs:26-56]()

---

# Page: Caching Strategy

# Caching Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/cache/Cargo.toml](rust/cache/Cargo.toml)
- [rust/cache/src/bin/cops-disk-cache-config-writer.rs](rust/cache/src/bin/cops-disk-cache-config-writer.rs)
- [rust/cache/src/bin/cops-memory-cache-config-writer.rs](rust/cache/src/bin/cops-memory-cache-config-writer.rs)
- [rust/cache/src/foyer.rs](rust/cache/src/foyer.rs)
- [rust/cache/src/lib.rs](rust/cache/src/lib.rs)
- [rust/cache/src/nop.rs](rust/cache/src/nop.rs)
- [rust/cache/src/unbounded.rs](rust/cache/src/unbounded.rs)

</details>



## Purpose and Scope

This page documents ChromaDB's multi-tier caching architecture that optimizes data access performance across the storage layer. The caching strategy encompasses memory caches, persistent disk caches, and intelligent prefetching mechanisms that minimize latency for blockfiles, HNSW indices, and log data access.

The caching system operates at multiple levels:
- **Memory caches** for hot data requiring microsecond access.
- **Persistent disk caches** that survive process restarts (implemented via the `foyer` crate).
- **Request coalescing** to deduplicate concurrent reads at the storage layer.
- **Prefetching** to proactively warm caches before query execution.

Sources: []

## Multi-Tier Cache Architecture

ChromaDB employs a hierarchical caching strategy where data flows through multiple tiers before reaching object storage (S3/GCS). This architecture balances performance with resource constraints while providing cache persistence.

```mermaid
graph TB
    subgraph "Service Layer"
        QueryService["Query Service"]
        CompactionService["Compaction Service"]
    end
    
    subgraph "Cache Tier 1: Memory (Foyer/Unbounded)"
        MemHNSWCache["HNSW Index Cache<br/>Cache&lt;CollectionUuid, HnswIndexRef&gt;"]
        MemBlockCache["In-Memory Block Cache<br/>PersistentCache&lt;Uuid, Block&gt;"]
        MemRootCache["In-Memory Root Cache<br/>PersistentCache&lt;Uuid, RootReader&gt;"]
    end
    
    subgraph "Cache Tier 2: Local Disk (Foyer Hybrid)"
        DiskBlockCache["Disk Block Cache"]
        DiskRootCache["Disk Root Cache"]
    end
    
    subgraph "Admission Control Layer"
        RequestCoalescing["Request Coalescing<br/>outstanding_read_requests"]
        RateLimiter["Rate Limiter<br/>RateLimitPolicy"]
    end
    
    subgraph "Storage Layer"
        S3["S3/GCS Provider"]
        Local["Local Storage Provider"]
    end
    
    QueryService --> MemHNSWCache
    QueryService --> MemBlockCache
    QueryService --> MemRootCache
    
    MemBlockCache -->|"cache miss"| DiskBlockCache
    MemRootCache -->|"cache miss"| DiskRootCache
    
    DiskBlockCache -->|"cache miss"| RequestCoalescing
    DiskRootCache -->|"cache miss"| RequestCoalescing
    
    RequestCoalescing --> RateLimiter
    RateLimiter --> S3
    RateLimiter --> Local
```
Title: Multi-Tier Caching Architecture
Sources: [rust/cache/src/lib.rs:63-80](), [rust/cache/src/lib.rs:84-107]()

## Cache Types and Data Structures

### HNSW Index Cache
The `HnswIndexProvider` manages a cache of HNSW indices to avoid expensive reloads of index files from storage.

| Property | Value |
|----------|-------|
| **Key Type** | `CollectionUuid` |
| **Value Type** | `HnswIndexRef` (Arc-wrapped HNSW index) |
| **Interface** | `chroma_cache::Cache<CollectionUuid, HnswIndexRef>` |
| **Weighting** | Based on dimensionality and number of elements |

Sources: []

### Block and Root Cache
Used by the `ArrowBlockfileProvider` to store data blocks and sparse index roots.

- **Block Cache**: Stores `Block` objects (Arrow record batches). Keyed by `Uuid`.
- **Root Cache**: Stores `RootReader` objects for blockfile traversal. Keyed by `Uuid`.

Sources: []

### Foyer Implementation
ChromaDB uses `foyer` to provide both memory and hybrid (memory + disk) cache implementations.

- **`FoyerCacheConfig`**: Defines parameters like `capacity` (memory), `disk` (MiB), `file_size`, and `eviction` (LRU/LFU/S3FIFO). [rust/cache/src/foyer.rs:106-215]()
- **`PersistentCache` Trait**: Extends standard cache with `insert_to_disk` to allow prefetching directly to the disk tier without polluting memory. [rust/cache/src/lib.rs:84-107]()

Sources: [rust/cache/src/foyer.rs:106-215](), [rust/cache/src/lib.rs:84-107]()

## Prefetching Strategy

ChromaDB implements proactive prefetching to warm disk caches before query execution, significantly reducing cold-start latency.

### Prefetch Workflow
The `PersistentCache` trait defines an `insert_to_disk` method [rust/cache/src/lib.rs:89-99]() which allows inserting data directly into the disk cache tier, bypassing the memory cache. This is crucial for prefetching, as it prevents less urgent prefetched data from evicting hot data from the memory cache.

The `FoyerHybridCache` implementation of `PersistentCache` overrides `insert_to_disk` to leverage `foyer`'s disk-only insertion capabilities.

```mermaid
graph TD
    A[Prefetch Triggered] --> B{Is data already in cache?};
    B -- "No" --> C[Call PersistentCache::insert_to_disk(key, value)];
    C --> D[FoyerHybridCache::insert_to_disk];
    D --> E[Foyer Disk Cache];
    E --> F[Data available for future access];
    B -- "Yes" --> G[No-op];
```
Title: Prefetching Workflow
Sources: [rust/cache/src/lib.rs:89-99]()

Sources: [rust/cache/src/lib.rs:89-99]()

## Request Coalescing

The `AdmissionControlledS3Storage` implements request coalescing to prevent "thundering herd" problems when multiple threads request the same storage object simultaneously.

### Coalescing Mechanism
1. **Tracking**: The provider maintains `outstanding_read_requests`, a `HashMap` of in-flight requests keyed by object path.
2. **Joining**: If a request for `key_A` is already in progress, subsequent requests append a `oneshot::Sender` to the existing `InflightRequest` and await the result.
3. **Priority Escalation**: If a new high-priority request joins an existing low-priority fetch, the system signals a priority upgrade via `priority_upgrade_channel`.
4. **Completion**: When the driver task finishes the fetch, it broadcasts the `Arc<Vec<u8>>` result to all waiting senders.

Sources: []

## HNSW Caching and Forking

The `HnswIndexProvider` handles caching for vector indices, which are particularly large and expensive to load.

### Key Logic
- **`get()`**: Checks the cache by `CollectionUuid`. It verifies the cached `IndexUuid` matches the requested version to ensure consistency.
- **`fork()`**: When forking a collection, the provider fetches the HNSW segment files from storage and loads them into a new index. It checks the cache before and after the fetch to avoid redundant loads.
- **Weighting**: HNSW indices are weighted in the cache based on their memory footprint (dimensionality * length * size of f32).

Sources: []

## Cache Configuration

Caches are configured via the `CacheConfig` enum, which supports several modes:

| Mode | Implementation | Description |
|------|----------------|-------------|
| `Unbounded` | `UnboundedCache` | Grows without limit; used for testing or small metadata. [rust/cache/src/unbounded.rs:15]() |
| `Memory` | `Foyer` (Memory) | In-memory LRU/LFU cache. [rust/cache/src/foyer.rs:240]() |
| `Disk` | `Foyer` (Hybrid) | Multi-tier cache with local disk persistence. [rust/cache/src/foyer.rs:219]() |
| `Nop` | `NopCache` | No-op implementation that always returns `None`. [rust/cache/src/nop.rs:7]() |

```mermaid
graph TD
    CacheConfig["CacheConfig enum<br/>[rust/cache/src/lib.rs:46-61]()"]
    CacheConfig -- "Unbounded" --> UnboundedCache["UnboundedCache<br/>(No eviction)<br/>[rust/cache/src/unbounded.rs:15]()"]
    CacheConfig -- "Memory" --> FoyerMemoryCache["FoyerCacheConfig<br/>(In-memory LRU/LFU)<br/>[rust/cache/src/foyer.rs:240]()"]
    CacheConfig -- "Disk" --> FoyerHybridCache["FoyerCacheConfig<br/>(Hybrid Memory + Disk)<br/>[rust/cache/src/foyer.rs:219]()"]
    CacheConfig -- "Nop" --> NopCache["NopCache<br/>(No-op)<br/>[rust/cache/src/nop.rs:7]()"]

    subgraph "FoyerCacheConfig Details [rust/cache/src/foyer.rs:106-215]()"
        direction LR
        FoyerConfigParams["Parameters"]
        FoyerConfigParams -- "name: String"
        FoyerConfigParams -- "dir: Option<String>"
        FoyerConfigParams -- "capacity: usize (mem)"
        FoyerConfigParams -- "disk: usize (MiB)"
        FoyerConfigParams -- "file_size: usize (MiB)"
        FoyerConfigParams -- "eviction: String (lru, lfu, s3fifo)"
        FoyerConfigParams -- "flushers: usize"
        FoyerConfigParams -- "reclaimers: usize"
        FoyerConfigParams -- "admission_rate_limit: usize"
        FoyerConfigParams -- "shards: usize"
    end
```
Title: Cache Configuration Options
Sources: [rust/cache/src/lib.rs:46-61](), [rust/cache/src/unbounded.rs:15](), [rust/cache/src/foyer.rs:240](), [rust/cache/src/foyer.rs:219](), [rust/cache/src/nop.rs:7](), [rust/cache/src/foyer.rs:106-215]()

## Observability

Caching performance is tracked via `StorageMetrics` and `foyer`'s internal tracing.

- **Admission Control Metrics**: Tracks `nac_dedup_count` (coalescing hits) and `nac_outstanding_requests`.
- **Storage Metrics**: Tracks `s3_get_count`, `s3_get_latency`, and `s3_put_bytes`.
- **Cache Tracing**: Foyer integration provides thresholds for tracing `insert`, `get`, and `fetch` operations. [rust/cache/src/foyer.rs:192-215]()

Sources: [rust/cache/src/foyer.rs:192-215]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Tiltfile](Tiltfile)
- [bin/docker_entrypoint.sh](bin/docker_entrypoint.sh)
- [chromadb/__init__.py](chromadb/__init__.py)
- [clients/new-js/packages/chromadb/package.json](clients/new-js/packages/chromadb/package.json)
- [clients/python/integration-test.sh](clients/python/integration-test.sh)
- [deployments/aws/chroma.cf.json](deployments/aws/chroma.cf.json)
- [deployments/azure/chroma.tfvars.tf](deployments/azure/chroma.tfvars.tf)
- [deployments/azure/main.tf](deployments/azure/main.tf)
- [deployments/gcp/chroma.tfvars](deployments/gcp/chroma.tfvars)
- [deployments/gcp/main.tf](deployments/gcp/main.tf)
- [docker-compose.server.example.yml](docker-compose.server.example.yml)
- [docker-compose.test-auth.yml](docker-compose.test-auth.yml)
- [docker-compose.test.yml](docker-compose.test.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/advanced/hadrware-optimized-image.md](examples/advanced/hadrware-optimized-image.md)
- [go/Dockerfile](go/Dockerfile)
- [go/Dockerfile.migration](go/Dockerfile.migration)
- [k8s/distributed-chroma/Chart.yaml](k8s/distributed-chroma/Chart.yaml)
- [k8s/distributed-chroma/templates/compaction-service.yaml](k8s/distributed-chroma/templates/compaction-service.yaml)
- [k8s/distributed-chroma/templates/foundation-service.yaml](k8s/distributed-chroma/templates/foundation-service.yaml)
- [k8s/distributed-chroma/templates/garbage-collector.yaml](k8s/distributed-chroma/templates/garbage-collector.yaml)
- [k8s/distributed-chroma/templates/query-service.yaml](k8s/distributed-chroma/templates/query-service.yaml)
- [k8s/distributed-chroma/templates/rust-log-service.yaml](k8s/distributed-chroma/templates/rust-log-service.yaml)
- [k8s/distributed-chroma/templates/rust-sysdb-migration.yaml](k8s/distributed-chroma/templates/rust-sysdb-migration.yaml)
- [k8s/distributed-chroma/templates/sysdb-migration.yaml](k8s/distributed-chroma/templates/sysdb-migration.yaml)
- [k8s/distributed-chroma/templates/sysdb-service.yaml](k8s/distributed-chroma/templates/sysdb-service.yaml)
- [k8s/distributed-chroma/values.dev.yaml](k8s/distributed-chroma/values.dev.yaml)
- [k8s/distributed-chroma/values.yaml](k8s/distributed-chroma/values.yaml)
- [k8s/distributed-chroma/values2.dev.yaml](k8s/distributed-chroma/values2.dev.yaml)
- [k8s/distributed-chroma/values2.yaml](k8s/distributed-chroma/values2.yaml)
- [rust/wal3/tests/s3_82_copy_comprehensive.rs](rust/wal3/tests/s3_82_copy_comprehensive.rs)

</details>



ChromaDB supports multiple deployment modes ranging from single-process embedded execution to distributed Kubernetes clusters. This page provides an overview of deployment options and their technical characteristics. For configuration details, see [Configuration System](#8.1). For specific deployment modes, see [Embedded Mode Deployment](#8.2), [Single-Node Server Deployment](#8.3), [Kubernetes Distributed Deployment](#8.4), [Cloud Provider Deployments](#8.5), and [Local Development with Tilt](#8.6).

The deployment architecture is determined by the `Settings` object configuration, which selects component implementations and connection parameters. Client factory functions in [chromadb/__init__.py:172-411]() provide convenient constructors for common deployment patterns.

## Deployment Modes Overview

ChromaDB provides four primary deployment modes, each implemented through specific client factory functions and `Settings` configurations:

### Deployment Mode Mapping

```mermaid
graph TB
    subgraph "Client Constructors"
        EphemeralClient["EphemeralClient()<br/>chromadb/__init__.py:172-198"]
        PersistentClient["PersistentClient()<br/>chromadb/__init__.py:201-230"]
        RustClient["RustClient()<br/>chromadb/__init__.py:233-261"]
        HttpClient["HttpClient()<br/>chromadb/__init__.py:264-312"]
        AsyncHttpClient["AsyncHttpClient()<br/>chromadb/__init__.py:315-365"]
        CloudClient["CloudClient()<br/>chromadb/__init__.py:368-411"]
    end
    
    subgraph "API Implementations"
        RustAPI["chromadb.api.rust.RustBindingsAPI"]
        FastAPI["chromadb.api.fastapi.FastAPI"]
        AsyncFastAPI["chromadb.api.async_fastapi.AsyncFastAPI"]
    end
    
    subgraph "Storage Backends"
        InMemory["In-Memory<br/>is_persistent=False"]
        LocalFiles["Local Files<br/>persist_directory"]
        RemoteHTTP["Remote HTTP<br/>chroma_server_host"]
    end
    
    EphemeralClient -->|"chroma_api_impl"| RustAPI
    PersistentClient -->|"chroma_api_impl"| RustAPI
    RustClient -->|"chroma_api_impl"| RustAPI
    HttpClient -->|"chroma_api_impl"| FastAPI
    AsyncHttpClient -->|"chroma_api_impl"| AsyncFastAPI
    CloudClient -->|"chroma_api_impl"| FastAPI
    
    RustAPI --> InMemory
    RustAPI --> LocalFiles
    FastAPI --> RemoteHTTP
    AsyncFastAPI --> RemoteHTTP
```

**Sources:** [chromadb/__init__.py:172-411]()

## Client Factory Functions

Client factory functions in [chromadb/__init__.py]() set specific `Settings` parameters to configure deployment modes. All functions accept `tenant` and `database` parameters for multi-tenancy support.

| Factory Function | `chroma_api_impl` Setting | Key Settings | See Page |
|------------------|---------------------------|--------------|----------|
| `EphemeralClient()` | `chromadb.api.rust.RustBindingsAPI` | `is_persistent=False` | [Embedded Mode Deployment](#8.2) |
| `PersistentClient(path)` | `chromadb.api.rust.RustBindingsAPI` | `is_persistent=True`<br/>`persist_directory=path` | [Embedded Mode Deployment](#8.2) |
| `RustClient(path)` | `chromadb.api.rust.RustBindingsAPI` | `is_persistent=(path != None)`<br/>`persist_directory=path` | [Embedded Mode Deployment](#8.2) |
| `HttpClient(host, port)` | `chromadb.api.fastapi.FastAPI` | `chroma_server_host=host`<br/>`chroma_server_http_port=port` | [Single-Node Server Deployment](#8.3) or [Kubernetes Distributed Deployment](#8.4) |
| `AsyncHttpClient(host, port)` | `chromadb.api.async_fastapi.AsyncFastAPI` | `chroma_server_host=host`<br/>`chroma_server_http_port=port` | [Single-Node Server Deployment](#8.3) or [Kubernetes Distributed Deployment](#8.4) |
| `CloudClient(api_key)` | `chromadb.api.fastapi.FastAPI` | `chroma_server_host="api.trychroma.com"`<br/>`chroma_client_auth_provider=...` | [Cloud Provider Deployments](#8.5) |

**Sources:** [chromadb/__init__.py:172-411]()

## Deployment Architecture Components

### Core Service Images

Distributed deployment modes use Docker images built from multi-stage Dockerfiles. The `Tiltfile` orchestrates local Kubernetes development by mapping service names to build targets:

| Service Image | Source | Build Target | Port |
|---------------|--------|--------------|------|
| `rust-frontend-service` | [rust/Dockerfile]() | `cli` | 8000 |
| `rust-log-service` | [rust/Dockerfile]() | `log_service` | 50051 |
| `query-service` | [rust/Dockerfile]() | `query_service` | 50051 |
| `compaction-service` | [rust/Dockerfile]() | `compaction_service` | 50051 |
| `garbage-collector` | [rust/Dockerfile]() | `garbage_collector` | 50055 |
| `sysdb` | [go/Dockerfile]() | `sysdb` | 50051 |
| `sysdb-migration` | [go/Dockerfile.migration]() | `sysdb-migration` | - |
| `work-queue-service` | [rust/Dockerfile]() | `work_queue_service` | 50051 |
| `fn-consumer` | [rust/Dockerfile]() | `fn_consumer` | 50051 |
| `rust-sysdb-service` | [rust/Dockerfile]() | `sysdb_service` | 50051 |

**Sources:** [Tiltfile:27-197](), [k8s/distributed-chroma/values.yaml:4-143]()

## Kubernetes Distributed Deployment

The [distributed-chroma Helm chart](k8s/distributed-chroma/) orchestrates a full distributed ChromaDB cluster. For details, see [Kubernetes Distributed Deployment](#8.4).

### Helm Chart Structure

The chart deploys several core services with coordinated configuration defined in [k8s/distributed-chroma/values.yaml]():

| Service | Kubernetes Type | Template File | Purpose |
|---------|----------------|---------------|---------|
| `rustFrontendService` | Deployment | [k8s/distributed-chroma/templates/rust-frontend-service.yaml]() | HTTP API gateway (port 8000) |
| `sysdb` | Deployment | [k8s/distributed-chroma/templates/sysdb-service.yaml]() | Metadata management (PostgreSQL) |
| `rustLogService` | StatefulSet | [k8s/distributed-chroma/templates/rust-log-service.yaml]() | Write-ahead log (WAL3) |
| `queryService` | StatefulSet | [k8s/distributed-chroma/templates/query-service.yaml]() | Vector search execution |
| `compactionService` | StatefulSet | [k8s/distributed-chroma/templates/compaction-service.yaml]() | Background compaction |
| `garbageCollector` | StatefulSet | [k8s/distributed-chroma/templates/garbage-collector.yaml]() | Cleanup deleted data |
| `sysdbMigration` | Job | [k8s/distributed-chroma/templates/sysdb-migration.yaml]() | Database schema migration |
| `workQueueService` | Deployment | [k8s/distributed-chroma/templates/work-queue-service.yaml]() | Manages asynchronous tasks |
| `fnConsumer` | Deployment | [k8s/distributed-chroma/templates/fn-consumer.yaml]() | Consumes and executes attached functions |
| `rustSysdbService` | Deployment | [k8s/distributed-chroma/templates/sysdb-service.yaml]() | Rust-native SysDB implementation |

**Sources:** [k8s/distributed-chroma/Chart.yaml:15-17](), [k8s/distributed-chroma/values.yaml:1-143]()

### Service Interaction and Discovery

```mermaid
graph TB
    subgraph "Frontend Layer"
        RFE["rust-frontend-service<br/>(target: cli)"]
    end
    
    subgraph "Control Plane"
        SYSDB["sysdb<br/>(go/Dockerfile)"]
        SYSDB_MIG["sysdb-migration<br/>(go/Dockerfile.migration)"]
        RUST_SYSDB["rust-sysdb-service<br/>(target: sysdb_service)"]
    end
    
    subgraph "Data Plane (StatefulSets)"
        LOG["rust-log-service<br/>(target: log_service)"]
        QUERY["query-service<br/>(target: query_service)"]
        COMPACT["compaction-service<br/>(target: compaction_service)"]
        GC["garbage-collector<br/>(target: garbage_collector)"]
        WQ["work-queue-service<br/>(target: work_queue_service)"]
        FNC["fn-consumer<br/>(target: fn_consumer)"]
    end
    
    RFE --> SYSDB
    RFE --> LOG
    RFE --> QUERY
    LOG --> SYSDB
    QUERY --> SYSDB
    COMPACT --> LOG
    COMPACT --> SYSDB
    GC --> SYSDB
    WQ --> SYSDB
    FNC --> WQ
    FNC --> SYSDB
    RFE --> RUST_SYSDB
    LOG --> RUST_SYSDB
    QUERY --> RUST_SYSDB
    COMPACT --> RUST_SYSDB
    GC --> RUST_SYSDB
    WQ --> RUST_SYSDB
    FNC --> RUST_SYSDB
```

**Sources:** [Tiltfile:27-197](), [k8s/distributed-chroma/values.yaml:4-143]()

## Cloud Provider Deployments

ChromaDB provides Infrastructure as Code (IaC) templates for single-node VM deployments on AWS, GCP, and Azure. For details, see [Cloud Provider Deployments](#8.5).

### IaC Templates

| Provider | IaC Tool | Template File | Instance Type |
|----------|----------|---------------|---------------|
| AWS | CloudFormation | [deployments/aws/chroma.cf.json]() | t3.small |
| GCP | Terraform | [deployments/gcp/main.tf]() | e2-small |
| Azure | Terraform | [deployments/azure/main.tf]() | Standard_B1s |

**Sources:** [deployments/aws/chroma.cf.json:11-15](), [deployments/gcp/main.tf:19-22](), [deployments/azure/main.tf:14-16]()

### VM Initialization Process

All cloud templates execute similar startup scripts to pull the [docker-compose.yml]() and start the service:

```mermaid
graph TB
    subgraph "VM Startup Sequence"
        InstallDocker["Install Docker & Compose"]
        DownloadConfig["Download docker-compose.yml<br/>from S3 public bucket"]
        SetEnv["Generate .env<br/>(OTEL, Version)"]
        DockerUp["docker-compose up -d"]
    end
    
    InstallDocker --> DownloadConfig
    DownloadConfig --> SetEnv
    SetEnv --> DockerUp
```

**Sources:** [deployments/aws/chroma.cf.json:72-99](), [deployments/gcp/main.tf:102-127](), [deployments/azure/main.tf:178-204]()

## Local Development with Tilt

For developers working on the distributed architecture, a [Tiltfile]() is provided to automate the build and deployment to a local Kubernetes cluster (e.g., Kind or Minikube). For details, see [Local Development with Tilt](#8.6).

**Sources:** [Tiltfile:1-223]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/config.py](chromadb/config.py)
- [chromadb/test/property/test_add_mcmr.py](chromadb/test/property/test_add_mcmr.py)
- [chromadb/test/test_chroma.py](chromadb/test/test_chroma.py)
- [clients/python/pyproject.toml](clients/python/pyproject.toml)
- [clients/python/requirements.txt](clients/python/requirements.txt)
- [clients/python/requirements_dev.txt](clients/python/requirements_dev.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [rust/index/src/config.rs](rust/index/src/config.rs)
- [rust/segment/src/spann_provider.rs](rust/segment/src/spann_provider.rs)
- [rust/worker/chroma_config.yaml](rust/worker/chroma_config.yaml)
- [rust/worker/chroma_mcmr.yaml](rust/worker/chroma_mcmr.yaml)
- [rust/worker/chroma_mcmr2.yaml](rust/worker/chroma_mcmr2.yaml)
- [rust/worker/src/config.rs](rust/worker/src/config.rs)
- [rust/worker/src/lib.rs](rust/worker/src/lib.rs)
- [rust/worker/src/server.rs](rust/worker/src/server.rs)
- [rust/worker/tests/config_from_default_path.rs](rust/worker/tests/config_from_default_path.rs)
- [rust/worker/tests/config_from_specific_path.rs](rust/worker/tests/config_from_specific_path.rs)
- [rust/worker/tests/config_missing_default_field.rs](rust/worker/tests/config_missing_default_field.rs)
- [rust/worker/tests/config_with_env_override.rs](rust/worker/tests/config_with_env_override.rs)
- [rust/worker/tests/config_without_cache_directive.rs](rust/worker/tests/config_without_cache_directive.rs)

</details>





## Purpose and Scope

This document describes ChromaDB's configuration and dependency injection system. It covers how configuration parameters are defined, how they map to concrete component implementations, and how the system manages component lifecycle and dependencies across both Python and Rust components.

For information about deploying ChromaDB in different modes, see [Embedded Mode Deployment](#8.2), [Single-Node Server Deployment](#8.3), and [Kubernetes Distributed Deployment](#8.4).

---

## Overview

ChromaDB uses a centralized configuration system that enables:

1.  **Unified Configuration**: Settings are defined in a structured format (Pydantic `BaseSettings` in Python, `serde` structs in Rust) that can be configured via environment variables, YAML files, or constructor arguments.
2.  **Dependency Injection**: A `System` class (Python) or a configuration-driven instantiation pattern (Rust) that manages component instantiation and lifecycle.
3.  **Multiple Deployment Modes**: The same codebase supports embedded, single-node server, and distributed deployments through configuration alone.
4.  **Type-Safe Resolution**: Abstract interfaces are resolved to concrete implementations at runtime based on configuration keys.

The configuration system consists of three primary entities in Python:
- `Settings`: Pydantic BaseSettings containing all configuration parameters [chromadb/config.py:112-311]().
- `Component`: Abstract base class for all system components [chromadb/config.py:334-370]().
- `System`: Dependency injection container that manages component instantiation and lifecycle [chromadb/config.py:372-495]().

In Rust, configuration is primarily handled via the `RootConfig` and `figment` provider [rust/worker/src/config.rs:165-200]().

Sources: [chromadb/config.py:1-499](), [rust/worker/src/config.rs:1-181]()

---

## Python Settings Class

### Structure and Parameters

The `Settings` class extends Pydantic's `BaseSettings` and defines configuration parameters organized into logical groups [chromadb/config.py:112-311]().

```mermaid
graph TB
    Settings["Settings<br/>(BaseSettings)"]
    
    Settings --> Generic["Generic Config<br/>environment<br/>chroma_api_impl<br/>chroma_server_nofile<br/>chroma_server_thread_pool_size"]
    
    Settings --> ClientMode["Client Mode Config<br/>tenant_id<br/>topic_namespace<br/>chroma_server_host<br/>chroma_server_http_port<br/>chroma_server_ssl_enabled<br/>chroma_http_keepalive_secs"]
    
    Settings --> ServerMode["Server Config<br/>is_persistent<br/>persist_directory<br/>chroma_memory_limit_bytes<br/>chroma_segment_cache_policy<br/>allow_reset"]
    
    Settings --> Auth["Auth Config<br/>chroma_auth_token_transport_header<br/>chroma_client_auth_provider<br/>chroma_server_authn_provider<br/>chroma_server_authz_provider"]
    
    Settings --> Telemetry["Telemetry Config<br/>chroma_product_telemetry_impl<br/>anonymized_telemetry<br/>chroma_otel_collection_endpoint<br/>chroma_otel_service_name"]
    
    Settings --> Distributed["Distributed Config<br/>chroma_segment_directory_impl<br/>chroma_memberlist_provider_impl<br/>chroma_coordinator_host<br/>chroma_sysdb_impl<br/>chroma_producer_impl<br/>chroma_consumer_impl<br/>chroma_segment_manager_impl<br/>chroma_executor_impl"]
```

**Configuration Groups:**

| Group | Key Examples | Purpose |
|-------|--------------|---------|
| Generic | `chroma_api_impl`, `environment` | Top-level API implementation selection [chromadb/config.py:117-132]() |
| Client Mode | `chroma_server_host`, `chroma_server_http_port` | HTTP client connection settings [chromadb/config.py:138-154]() |
| Server Mode | `is_persistent`, `persist_directory`, `allow_reset` | Local storage and server behavior [chromadb/config.py:159-165]() |
| Auth | `chroma_client_auth_provider`, `chroma_server_authn_provider` | Authentication and authorization [chromadb/config.py:171-205]() |
| Telemetry | `chroma_product_telemetry_impl`, `anonymized_telemetry` | Observability configuration [chromadb/config.py:207-229]() |
| Distributed | `chroma_sysdb_impl`, `chroma_segment_manager_impl` | Backend service implementations [chromadb/config.py:231-271]() |

Sources: [chromadb/config.py:112-311]()

### Abstract Type Resolution

ChromaDB uses an abstract type mapping system to select concrete implementations at runtime. The `_abstract_type_keys` dictionary maps abstract interface fully-qualified names to configuration parameter names [chromadb/config.py:60-81]().

| Abstract Type FQN | Configuration Key |
|-------------------|-------------------|
| `chromadb.api.ServerAPI` | `chroma_api_impl` [chromadb/config.py:65]() |
| `chromadb.db.system.SysDB` | `chroma_sysdb_impl` [chromadb/config.py:70]() |
| `chromadb.ingest.Producer` | `chroma_producer_impl` [chromadb/config.py:73]() |
| `chromadb.segment.SegmentManager` | `chroma_segment_manager_impl` [chromadb/config.py:77]() |
| `chromadb.execution.executor.abstract.Executor` | `chroma_executor_impl` [chromadb/config.py:71]() |

Sources: [chromadb/config.py:60-81]()

---

## Rust Configuration System

The Rust components (Worker, Frontend) use a different but compatible configuration system based on YAML files and the `figment` library.

### RootConfig and Service Structs

The `RootConfig` struct in the worker crate wraps configurations for all major Rust services, allowing a single YAML file to define the entire distributed environment [rust/worker/src/config.rs:165-181]().

```rust
pub struct RootConfig {
    pub query_service: QueryServiceConfig,
    pub compaction_service: CompactionServiceConfig,
    pub work_queue_service: WorkQueueServiceConfig,
    pub fn_consumer_service: FnConsumerServiceConfig,
}
```

Sources: [rust/worker/src/config.rs:165-181]()

### Configuration Loading Flow

The Rust services load configuration from a path specified in the `CONFIG_PATH` environment variable, falling back to `./chroma_config.yaml` [rust/worker/src/lib.rs:25-38]().

```mermaid
graph TD
    ENV["Environment Variable<br/>CONFIG_PATH"] -->|Set| PATH["Custom Path"]
    ENV -->|Not Set| DEFAULT["./chroma_config.yaml"]
    PATH --> LOAD["RootConfig::load_from_path()"]
    DEFAULT --> LOAD
    LOAD --> FIGMENT["Figment Provider<br/>(Yaml + Env)"]
    FIGMENT --> SERVICE["Service-Specific Config<br/>(e.g., QueryServiceConfig)"]
```

Sources: [rust/worker/src/config.rs:165-200](), [rust/worker/src/lib.rs:25-40]()

### Configurable Trait Pattern

Many Rust components implement a `Configurable` trait (via `try_from_config`) to allow instantiation directly from their configuration structs [rust/worker/src/server.rs:88-93]().

| Component | Config Struct | Source |
|-----------|---------------|--------|
| `WorkerServer` | `QueryServiceConfig` | [rust/worker/src/server.rs:88-93]() |
| `CompactionManager` | `CompactionServiceConfig` | [rust/worker/src/lib.rs:133-144]() |
| `Dispatcher` | `DispatcherConfig` | [rust/worker/src/lib.rs:51-57]() |
| `CustomResourceMemberlistProvider` | `MemberlistProviderConfig` | [rust/worker/src/lib.rs:111-122]() |

Sources: [rust/worker/src/lib.rs:41-157](), [rust/worker/src/config.rs:20-48](), [rust/worker/src/server.rs:88-93]()

---

## Component System and Lifecycle

### Python Component Lifecycle

All Python components inherit from `Component` and participate in a managed lifecycle:
1.  **Instantiation**: Handled by `System.instance(type)` [chromadb/config.py:441-461]().
2.  **Dependency Registration**: Components call `self.require(type)` to declare dependencies [chromadb/config.py:344-349]().
3.  **Start**: The `System.start()` method initializes components in topological order [chromadb/config.py:471-474]().
4.  **Stop**: The `System.stop()` method shuts down components in reverse topological order [chromadb/config.py:476-479]().

Sources: [chromadb/config.py:334-495]()

### Rust Service Entrypoints

Rust services follow a similar pattern but use manual orchestration in their entrypoints:
- `query_service_entrypoint()`: Loads config, initializes tracing, starts the `System` and `Dispatcher`, and runs the `WorkerServer` [rust/worker/src/lib.rs:27-85]().
- `compaction_service_entrypoint()`: Orchestrates the `CompactionManager`, `MemberlistProvider`, and `CompactionServer` [rust/worker/src/lib.rs:87-188]().

```mermaid
graph TD
    A[query_service_entrypoint] --> B{Load RootConfig}
    B --> C{Initialize Tracing}
    C --> D[Create System]
    D --> E[Create Dispatcher]
    E --> F[Start Dispatcher]
    F --> G[Create WorkerServer]
    G --> H[Set WorkerServer Dispatcher]
    H --> I[Run WorkerServer]
    I --> J[Shutdown Sequence]

    K[compaction_service_entrypoint] --> L{Load RootConfig}
    L --> M{Initialize Tracing}
    M --> N[Create System]
    N --> O[Create MemberlistProvider]
    O --> P[Create Dispatcher]
    P --> Q[Start Dispatcher]
    Q --> R[Create CompactionManager]
    R --> S[Set CompactionManager Dispatcher]
    S --> T[Start CompactionManager]
    T --> U[Subscribe Memberlist to CompactionManager]
    U --> V[Start MemberlistProvider]
    V --> W[Create CompactionServer]
    W --> X[Run CompactionServer]
    X --> Y[Shutdown Sequence]
```

Sources: [rust/worker/src/lib.rs:27-188]()

---

## Configuration Hierarchy and Data Flow

ChromaDB supports multiple layers of configuration overrides.

### Python Precedence
1.  **Constructor Arguments**: Explicitly passed to `Settings()` [chromadb/config.py:326]().
2.  **Environment Variables**: Prefixed with `CHROMA_` (e.g., `CHROMA_API_IMPL`) [chromadb/config.py:326]().
3.  **.env file**: Loaded from the current working directory [chromadb/config.py:328]().
4.  **Defaults**: Defined in the `Settings` class fields [chromadb/config.py:117-271]().

Sources: [chromadb/config.py:117-271](), [chromadb/config.py:326-328]()

### Rust Precedence
1.  **Environment Variables**: Prefixed with `CHROMA_` and uppercase (e.g., `CHROMA_QUERY_SERVICE_MY_PORT`) [rust/worker/src/config.rs:162-164]().
2.  **YAML File**: Values defined in `chroma_config.yaml` [rust/worker/src/config.rs:195-200]().
3.  **Default Values**: Provided via `#[serde(default = "...")]` in config structs [rust/worker/src/config.rs:22-47]().

Sources: [rust/worker/src/config.rs:22-47](), [rust/worker/src/config.rs:162-164](), [rust/worker/src/config.rs:195-200]()

### Example YAML Configuration (Distributed)
The Rust `chroma_config.yaml` defines complex nested structures for storage, indexing, and networking:

```yaml
query_service:
  service_name: "query-service"
  my_port: 50051
  sysdb:
    grpc:
      host: "sysdb.chroma"
      port: 50051
  storage:
    admission_controlled_s3:
      s3_config:
        bucket: "chroma-storage"
  hnsw_provider:
    hnsw_temporary_path: "~/tmp"
    hnsw_cache_config:
      memory:
        capacity: 8589934592
```

Sources: [rust/worker/chroma_config.yaml:1-100](), [rust/worker/src/config.rs:15-181]()

---

## Platform and Environment Validation

The configuration system performs runtime validation to ensure compatibility:

- **Legacy Detection**: Checks for deprecated keys like `chroma_db_impl` and raises a `LEGACY_ERROR` [chromadb/config.py:27-54, 319-324]().
- **Thin Client Validation**: If `is_thin_client` is true, it restricts `chroma_api_impl` to HTTP-based implementations [chromadb/config.py:19-23, 377-386]().
- **Resource Limits**: On non-Windows platforms, it attempts to set the `RLIMIT_NOFILE` based on `chroma_server_nofile` [chromadb/config.py:405-436]().
- **Cache Policy**: Validates that `chroma_memory_limit_bytes` is set if a cache policy is enabled [chromadb/config.py:397-403]().

Sources: [chromadb/config.py:19-54](), [chromadb/config.py:377-436]()

---

# Page: Embedded Mode Deployment

# Embedded Mode Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/__init__.py](chromadb/__init__.py)
- [chromadb/chromadb_rust_bindings.pyi](chromadb/chromadb_rust_bindings.pyi)
- [clients/new-js/packages/chromadb/package.json](clients/new-js/packages/chromadb/package.json)
- [deployments/aws/chroma.cf.json](deployments/aws/chroma.cf.json)
- [deployments/azure/chroma.tfvars.tf](deployments/azure/chroma.tfvars.tf)
- [deployments/azure/main.tf](deployments/azure/main.tf)
- [deployments/gcp/chroma.tfvars](deployments/gcp/chroma.tfvars)
- [deployments/gcp/main.tf](deployments/gcp/main.tf)
- [rust/cli/src/main.rs](rust/cli/src/main.rs)
- [rust/frontend/src/bin/frontend_service.rs](rust/frontend/src/bin/frontend_service.rs)
- [rust/garbage_collector/src/bin/garbage_collector_service.rs](rust/garbage_collector/src/bin/garbage_collector_service.rs)
- [rust/python_bindings/Cargo.toml](rust/python_bindings/Cargo.toml)
- [rust/python_bindings/src/lib.rs](rust/python_bindings/src/lib.rs)

</details>



## Purpose and Scope

This document explains embedded mode deployment, where ChromaDB runs entirely within a single Python process without any external services or network communication. Embedded mode is ideal for development, testing, prototyping, and small-scale applications.

For server-based deployment with HTTP API, see [Single-Node Server Deployment](#8.3). For distributed production deployment, see [Kubernetes Distributed Deployment](#8.4). For configuration details, see [Configuration System](#8.1).

---

## Overview

Embedded mode runs all ChromaDB components in-process within the Python application. There is no client-server architecture, no HTTP communication, and no external dependencies like PostgreSQL or S3. All data is stored locally using SQLite for metadata and the filesystem for vector indexes and blockfiles.

ChromaDB provides three embedded client factory functions in the top-level `__init__.py`:

| Client Type | Persistence | Storage Location | Primary Use Case |
|-------------|-------------|------------------|------------------|
| `EphemeralClient()` | None (in-memory) | RAM only | Testing, temporary data |
| `PersistentClient()` | Disk-backed | `./chroma` (default) | Development, small apps |
| `RustClient()` | Optional | Configurable | Performance testing, Rust backend |

**Sources:** [chromadb/__init__.py:172-258]()

---

## Architecture

### Component Diagram

The following diagram bridges the Natural Language space to the Code Entity space, showing how high-level components map to specific classes and files.

```mermaid
graph TB
    subgraph "Python Process"
        App["Application Code"]
        ClientAPI["ClientAPI Interface<br/>(chromadb.api.ClientAPI)"]
        
        subgraph "API Implementation Layer"
            SegmentAPI["SegmentAPI<br/>(chromadb.api.segment.SegmentAPI)"]
            RustBindingsAPI["RustBindingsAPI<br/>(chromadb.api.rust.RustBindingsAPI)"]
        end
        
        subgraph "Core Components"
            SysDB["SqliteDB<br/>(chromadb.db.impl.sqlite.SqliteDB)"]
            SegmentManager["LocalSegmentManager<br/>(rust/segment/src/local_segment_manager.rs)"]
            Executor["LocalExecutor<br/>(rust/frontend/src/executor/local.rs)"]
            LogService["SqliteLog<br/>(rust/log/src/sqlite_log.rs)"]
        end
        
        subgraph "Storage Layer"
            SQLite[("SQLite Database<br/>chroma.sqlite3")]
            HNSW["LocalHnswIndex<br/>(rust/segment/src/local_hnsw.rs)"]
            Blockfiles["Blockstore<br/>(rust/sqlite/src/db.rs)"]
        end
    end
    
    App --> ClientAPI
    ClientAPI --> SegmentAPI
    ClientAPI --> RustBindingsAPI
    
    SegmentAPI --> SysDB
    SegmentAPI --> SegmentManager
    
    RustBindingsAPI --> SQLite
    RustBindingsAPI --> HNSW
    RustBindingsAPI --> Blockfiles
    
    SysDB --> SQLite
    LogService --> SQLite
    SegmentManager --> HNSW
    SegmentManager --> Blockfiles
    Executor --> HNSW
    Executor --> Blockfiles
```

**Sources:** [chromadb/__init__.py:172-258](), [chromadb/config.py:60-81](), [chromadb/config.py:120-120](), [rust/frontend/src/executor/local.rs:1-10](), [rust/log/src/sqlite_log.rs:1-10]()

---

## Client Types

### EphemeralClient

Creates an in-memory instance with no persistence. All data is lost when the process terminates.

```python
import chromadb

client = chromadb.EphemeralClient()
```

**Implementation Details:**

The `EphemeralClient()` factory function creates a `ClientAPI` instance with `is_persistent=False`:

[chromadb/__init__.py:172-198]()

Key settings:
- `settings.is_persistent = False` - Disables disk persistence [chromadb/__init__.py:192-192]()
- Data stored only in memory (SQLite's `:memory:` mode or temporary local storage).

**Configuration Flow:**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Factory as "EphemeralClient()"
    participant Settings as "Settings Object"
    participant Creator as "ClientCreator (chromadb.api.client.Client)"
    participant System as "System (chromadb.config.System)"
    participant API as "ClientAPI"

    App->>Factory: "EphemeralClient()"
    Factory->>Settings: "Create Settings()<br/>is_persistent=False"
    Factory->>Creator: "ClientCreator(settings, tenant, database)"
    Creator->>System: "System(settings)"
    System->>System: "Instantiate SqliteDB,<br/>LocalSegmentManager, etc."
    Creator->>API: "system.instance(ServerAPI)"
    API-->>App: "ClientAPI instance"
```

**Sources:** [chromadb/__init__.py:172-198](), [chromadb/config.py:159-159]()

---

### PersistentClient

Creates a disk-backed instance that persists data across process restarts.

```python
import chromadb

# Default persistence directory: ./chroma
client = chromadb.PersistentClient()

# Custom directory
client = chromadb.PersistentClient(path="/path/to/data")
```

**Implementation Details:**

[chromadb/__init__.py:201-230]()

Key settings:
- `settings.persist_directory = str(path)` - Directory for all persistent data [chromadb/__init__.py:223-223]()
- `settings.is_persistent = True` - Enables disk persistence [chromadb/__init__.py:224-224]()

**Directory Structure:**

When `PersistentClient(path="./chroma")` is used, the following structure is managed by `SqliteDB` and `LocalSegmentManager`:

```
./chroma/
├── chroma.sqlite3              # SQLite database (metadata, collections, segments)
└── <collection_id>/            # Per-collection directory
    ├── <segment_id>/           # Per-segment directory (HNSW or Blockfiles)
    │   ├── header.bin          # HNSW index header
    │   ├── data_level0.bin     # HNSW level 0 data
    │   └── *.arrow             # Blockfiles (metadata, records)
```

**Sources:** [chromadb/__init__.py:201-230](), [chromadb/config.py:159-160]()

---

### RustClient

Creates an instance backed by Rust-native implementations (`RustBindingsAPI`) for improved performance. Can be ephemeral or persistent.

```python
import chromadb

# Ephemeral Rust client
client = chromadb.RustClient()

# Persistent Rust client
client = chromadb.RustClient(path="/path/to/data")
```

**Implementation Details:**

[chromadb/__init__.py:233-258]()

Key settings:
- `settings.chroma_api_impl = "chromadb.api.rust.RustBindingsAPI"` - Uses Rust implementation [chromadb/__init__.py:251-251]()
- `settings.is_persistent = path is not None` - Persistence based on path parameter [chromadb/__init__.py:252-252]()

The `RustBindingsAPI` provides a Python interface to Rust-native components built with `maturin` and `pyo3` bindings:

[rust/python_bindings/Cargo.toml:1-32]()

**Sources:** [chromadb/__init__.py:233-258](), [rust/python_bindings/Cargo.toml:1-32]()

---

## Configuration System Integration

### Settings Resolution

All embedded clients use the `Settings` class to configure their behavior. The system supports multiple configuration sources with the following precedence:

1. Explicit arguments to client factory functions.
2. Environment variables (prefixed with `CHROMA_`).
3. `.env` file in the working directory.
4. Default values defined in `chromadb/config.py`.

**Example Environment Variable Configuration:**

```bash
# Set API implementation
export CHROMA_API_IMPL="chromadb.api.rust.RustBindingsAPI"

# Set persistence directory
export PERSIST_DIRECTORY="/var/lib/chroma"
```

[chromadb/config.py:120-160]()

---

### Component Resolution

The `System` class uses dependency injection to instantiate components based on `_abstract_type_keys`:

[chromadb/config.py:60-81]()

| Abstract Type | Setting Key | Default Embedded Implementation |
|--------------|-------------|--------------------------------|
| `chromadb.api.ServerAPI` | `chroma_api_impl` | `chromadb.api.rust.RustBindingsAPI` |
| `chromadb.db.system.SysDB` | `chroma_sysdb_impl` | `chromadb.db.impl.sqlite.SqliteDB` |
| `chromadb.ingest.Producer` | `chroma_producer_impl` | `chromadb.db.impl.sqlite.SqliteDB` |
| `chromadb.segment.SegmentManager` | `chroma_segment_manager_impl` | `chromadb.segment.impl.manager.local.LocalSegmentManager` |

**Sources:** [chromadb/config.py:60-81](), [chromadb/config.py:120-120]()

---

## Storage Backend

### SQLite Metadata and Log

In embedded mode, `SqliteDB` handles both metadata (SysDB) and the write-ahead log (WAL). The Rust implementation uses `rust/sqlite/src/db.rs` for blockstore operations and `rust/log/src/sqlite_log.rs` for the log service.

**Key Tables managed by `SqliteDB`:**
- `collections`: Stores collection names, IDs, and metadata.
- `segments`: Stores segment configuration and association to collections.
- `log`: Stores the sequence of write operations before compaction.

**Sources:** [rust/sqlite/src/db.rs:1-20](), [rust/log/src/sqlite_log.rs:1-20]()

### Local Filesystem Storage

Vector indexes and blockfiles are stored directly on the local filesystem.

**HNSW Index Files:**
Managed by `LocalHnswIndex` in Rust, typically consisting of:
- `header.bin`
- `data_level0.bin`
- `link_lists.bin`

**Sources:** [rust/segment/src/local_hnsw.rs:1-15]()

---

## Dependency Management

### Core Dependencies

Embedded mode requires a minimal set of dependencies for local execution:

[requirements.txt:1-27]()

| Package | Purpose |
|---------|---------|
| `numpy` | Vector operations and embedding handling [requirements.txt:9-9]() |
| `onnxruntime` | Default embedding model inference [requirements.txt:10-10]() |
| `pypika` | SQL query builder for SQLite [requirements.txt:19-19]() |
| `bcrypt` | Authentication (if enabled) [requirements.txt:1-1]() |
| `mmh3` | Consistent hashing for IDs [requirements.txt:8-8]() |

### SQLite Version Requirement

Embedded mode requires SQLite 3.35.0 or higher. ChromaDB includes a workaround for older environments (like Google Colab) to hotswap to `pysqlite3-binary`.

[chromadb/__init__.py:138-159]()

**Sources:** [chromadb/__init__.py:138-159](), [requirements.txt:1-27]()

---

## Thin Client vs Full Client

ChromaDB distinguishes between a "Full Client" (which supports embedded mode) and a "Thin Client" (HTTP only).

- **Full Client:** Includes Rust bindings and local storage implementations.
- **Thin Client:** Only includes the HTTP communication layer.

The `is_thin_client` flag is used to control which implementations are available:

[chromadb/config.py:19-23]()

**Sources:** [chromadb/config.py:19-23](), [rust/python_bindings/Cargo.toml:1-32]()

---

## Summary of Embedded Components

The following table maps system functions to the specific Rust/Python entities that handle them in embedded mode.

| Function | Code Entity | File Path |
|----------|-------------|-----------|
| **Metadata Storage** | `SqliteDB` | `chromadb/db/impl/sqlite.py` |
| **Log Service** | `SqliteLog` | `rust/log/src/sqlite_log.rs` |
| **Vector Index** | `LocalHnswIndex` | `rust/segment/src/local_hnsw.rs` |
| **Segment Mgmt** | `LocalSegmentManager` | `rust/segment/src/local_segment_manager.rs` |
| **Compaction** | `LocalCompactionManager` | `rust/log/src/local_compaction_manager.rs` |
| **Query Execution** | `LocalExecutor` | `rust/frontend/src/executor/local.rs` |

**Sources:** [rust/segment/src/local_segment_manager.rs:1-10](), [rust/log/src/local_compaction_manager.rs:1-10](), [rust/frontend/src/executor/local.rs:1-10]()

---

# Page: Single-Node Server Deployment

# Single-Node Server Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/actions/docker/action.yaml](.github/actions/docker/action.yaml)
- [.github/actions/preload-default-onnx-model/action.yaml](.github/actions/preload-default-onnx-model/action.yaml)
- [.github/workflows/_build_release_container.yml](.github/workflows/_build_release_container.yml)
- [.github/workflows/nightly-tests.yml](.github/workflows/nightly-tests.yml)
- [DEVELOP.md](DEVELOP.md)
- [Dockerfile](Dockerfile)
- [bin/ci/preload_default_onnx_model.py](bin/ci/preload_default_onnx_model.py)
- [bin/docker_entrypoint.sh](bin/docker_entrypoint.sh)
- [bin/test.py](bin/test.py)
- [clients/python/README.md](clients/python/README.md)
- [clients/python/integration-test.sh](clients/python/integration-test.sh)
- [docker-compose.server.example.yml](docker-compose.server.example.yml)
- [docker-compose.test-auth.yml](docker-compose.test-auth.yml)
- [docker-compose.test.yml](docker-compose.test.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/advanced/hadrware-optimized-image.md](examples/advanced/hadrware-optimized-image.md)
- [go/Dockerfile](go/Dockerfile)
- [go/Dockerfile.migration](go/Dockerfile.migration)
- [k8s/distributed-chroma/templates/sysdb-migration.yaml](k8s/distributed-chroma/templates/sysdb-migration.yaml)
- [k8s/distributed-chroma/templates/sysdb-service.yaml](k8s/distributed-chroma/templates/sysdb-service.yaml)
- [rust/Dockerfile](rust/Dockerfile)

</details>



## Purpose and Scope

This page documents deploying ChromaDB as a single-node server using Docker Compose. This deployment mode runs ChromaDB as a standalone service on a single machine, allowing multiple clients to connect remotely over HTTP.

Chroma supports two primary frontend implementations for single-node deployment:
1.  **Python FastAPI Server**: The default implementation, providing a RESTful API.
2.  **Rust Frontend Service**: A high-performance alternative (experimental/internal) designed for lower latency and better resource utilization.

**Single-node server deployment is recommended for:**
- Small to medium production workloads on a single machine.
- Development and testing environments requiring client-server separation.
- Scenarios requiring persistence without the complexity of distributed systems.

---

## Architecture Overview

### Single-Node Components

```mermaid
graph TB
    subgraph "Client Layer"
        PyClient["Python HttpClient"]
        JSClient["JavaScript Client"]
        RustClient["chroma-client (Rust)"]
    end
    
    subgraph "Single-Node Server (Docker Container)"
        subgraph "API Layer Options"
            FastAPIApp["Python FastAPI<br/>chromadb.app:app"]
            RustFrontend["Rust Frontend<br/>chroma-cli / FrontendServer"]
        end
        
        subgraph "Core Services"
            ServerAPI["SegmentAPI<br/>chromadb.api.segment.SegmentAPI"]
            SysDB["SysDB<br/>SqliteDB / rust-sysdb"]
            Storage["Storage Abstraction<br/>Local / S3"]
        end
        
        subgraph "Persistence"
            SQLite["SQLite DB<br/>System Metadata"]
            LocalFS["Local Filesystem<br/>/data volume"]
        end
    end
    
    PyClient -->|HTTP :8000| FastAPIApp
    JSClient -->|HTTP :8000| FastAPIApp
    RustClient -->|HTTP :8000| RustFrontend
    
    FastAPIApp --> ServerAPI
    RustFrontend --> ServerAPI
    
    ServerAPI --> SysDB
    ServerAPI --> Storage
    
    SysDB --> SQLite
    Storage --> LocalFS
    
    style FastAPIApp fill:#f9f9f9
    style RustFrontend fill:#f9f9f9
    style ServerAPI fill:#f9f9f9
    style SQLite fill:#f9f9f9
```

**Key Implementation Details:**
- **Entrypoint**: The Python server is typically started via `bin/docker_entrypoint.sh` which executes `uvicorn chromadb.app:app` [bin/docker_entrypoint.sh:13-15]().
- **Rust Build**: The Rust frontend is built using a multi-stage `rust/Dockerfile` with `cargo-chef` for dependency caching [rust/Dockerfile:10-61]().
- **Healthcheck**: The standard healthcheck endpoint is `/api/v2/heartbeat` [docker-compose.yml:30]().

**Sources:** [bin/docker_entrypoint.sh:1-15](), [rust/Dockerfile:1-143](), [docker-compose.yml:28-33]()

---

## Docker Compose Deployment

### Standard Docker Compose Configuration

The `docker-compose.yml` file defines a `server` service that builds from the Rust-based CLI by default in the current repository structure.

```mermaid
graph LR
    subgraph "Docker Host"
        subgraph "Docker Compose Stack"
            Container["server container"]
            Volume["chroma-data volume"]
        end
        Port["Host Port 8000"]
    end
    
    Client["HTTP Clients"] -->|TCP :8000| Port
    Port --> Container
    Container --> Volume
```

**Deployment Specification:**

| Component | Configuration | Source |
|-----------|--------------|--------|
| **Image/Build** | Context: `.`, Dockerfile: `rust/Dockerfile`, Target: `cli` | [docker-compose.yml:8-13]() |
| **Persistence** | `chroma-data:/data` (Local driver) | [docker-compose.yml:20,38-39]() |
| **Port** | `8000:8000` | [docker-compose.yml:27]() |
| **Healthcheck** | `curl -f http://localhost:8000/api/v2/heartbeat` | [docker-compose.yml:30]() |

### Deployment Steps

1.  **Build and Start**:
    ```bash
    docker-compose up --build -d
    ```
2.  **Environment Configuration**:
    The server respects OpenTelemetry environment variables for observability [docker-compose.yml:22-24]().

**Sources:** [docker-compose.yml:1-39]()

---

## Server Implementations

### Python FastAPI Server

The Python implementation is the primary interface for most users. It uses `uvicorn` as the ASGI server.

-   **Entrypoint Logic**: The `docker_entrypoint.sh` script automatically handles the `uvicorn` command if not explicitly provided [bin/docker_entrypoint.sh:8-15]().
-   **Persistence**: By default, `IS_PERSISTENT` is set to `1` in the Docker environment [bin/docker_entrypoint.sh:4]().
-   **Configuration**: Standard parameters include `--workers`, `--host`, and `--port` [Dockerfile:96]().

**Sources:** [bin/docker_entrypoint.sh:1-15](), [Dockerfile:87-96]()

### Rust Frontend (chroma-cli)

The Rust frontend is compiled into a binary named `chroma` [rust/Dockerfile:141]().

-   **Build Optimization**: The `rust/Dockerfile` supports `ENABLE_AVX512` build arguments to optimize HNSW performance for compatible CPUs [rust/Dockerfile:106-110]().
-   **Sanitizers**: Supports `ADDRESS_SANITIZER` for memory safety debugging during build [rust/Dockerfile:14-22]().
-   **Binary Components**: The Rust build produces several binaries, including `chroma` (the main CLI/server), `log_service`, `query_service`, and `compaction_service` [rust/Dockerfile:141-143]().

**Sources:** [rust/Dockerfile:80-143]()

---

## Testing and Validation

### Local Connectivity Check

A simple sanity check script `bin/test.py` is provided to verify the client can connect to a local instance.

```python
import chromadb
chroma_api = chromadb.Client()
print(chroma_api.heartbeat())
```
**Sources:** [bin/test.py:1-7]()

### Integration Testing with Docker Compose

The `docker-compose.test.yml` file is used for CI/CD and local integration tests. It configures the server with:
-   `ALLOW_RESET=True` to permit cleaning state between tests [docker-compose.test.yml:10]().
-   `CHROMA_API_IMPL=chromadb.api.segment.SegmentAPI` [docker-compose.test.yml:12]().
-   `ANONYMIZED_TELEMETRY=False` [docker-compose.test.yml:9]().

**Sources:** [docker-compose.test.yml:1-18]()

---

## Persistence and Data Management

### Volume Mounting

In a single-node deployment, data persistence is achieved by mounting a local directory or Docker volume to the container's data path.

-   **Default Path**: The server expects data at `/data` [docker-compose.yml:20]().
-   **File Descriptors**: The entrypoint script increases the open file limit to `65536` via `CHROMA_SERVER_NOFILE` to accommodate high-volume segment indexing [bin/docker_entrypoint.sh:5]().

### Metadata Migrations

For deployments using a separate System Database (SysDB), a migration job is often required. The `sysdb-migration` job applies schema changes to the underlying database (e.g., Postgres) [k8s/distributed-chroma/templates/sysdb-migration.yaml:18]().

**Sources:** [bin/docker_entrypoint.sh:4-5](), [docker-compose.yml:20](), [k8s/distributed-chroma/templates/sysdb-migration.yaml:1-27]()

---

## Observability

The single-node server integrates with OpenTelemetry. The following environment variables should be configured in the `docker-compose.yml` or a `.env` file:

| Variable | Description |
|----------|-------------|
| `CHROMA_OPEN_TELEMETRY__ENDPOINT` | The OTLP collector endpoint |
| `CHROMA_OPEN_TELEMETRY__SERVICE_NAME` | The name identifying this service in traces |
| `OTEL_EXPORTER_OTLP_HEADERS` | Authentication headers for the collector |

**Sources:** [docker-compose.yml:22-24]()

---

# Page: Kubernetes Distributed Deployment

# Kubernetes Distributed Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tiltfile](Tiltfile)
- [chromadb/execution/__init__.py](chromadb/execution/__init__.py)
- [chromadb/execution/executor/abstract.py](chromadb/execution/executor/abstract.py)
- [chromadb/execution/executor/distributed.py](chromadb/execution/executor/distributed.py)
- [chromadb/execution/executor/local.py](chromadb/execution/executor/local.py)
- [chromadb/segment/distributed/__init__.py](chromadb/segment/distributed/__init__.py)
- [chromadb/segment/impl/distributed/segment_directory.py](chromadb/segment/impl/distributed/segment_directory.py)
- [chromadb/test/segment/distributed/test_memberlist_provider.py](chromadb/test/segment/distributed/test_memberlist_provider.py)
- [go/pkg/leader/election.go](go/pkg/leader/election.go)
- [go/pkg/memberlist_manager/memberlist_manager.go](go/pkg/memberlist_manager/memberlist_manager.go)
- [go/pkg/memberlist_manager/memberlist_manager_test.go](go/pkg/memberlist_manager/memberlist_manager_test.go)
- [go/pkg/memberlist_manager/memberlist_store.go](go/pkg/memberlist_manager/memberlist_store.go)
- [go/pkg/memberlist_manager/node_watcher.go](go/pkg/memberlist_manager/node_watcher.go)
- [k8s/distributed-chroma/Chart.yaml](k8s/distributed-chroma/Chart.yaml)
- [k8s/distributed-chroma/crds/memberlist_crd.yaml](k8s/distributed-chroma/crds/memberlist_crd.yaml)
- [k8s/distributed-chroma/templates/compaction-service-memberlist-cr.yaml](k8s/distributed-chroma/templates/compaction-service-memberlist-cr.yaml)
- [k8s/distributed-chroma/templates/compaction-service.yaml](k8s/distributed-chroma/templates/compaction-service.yaml)
- [k8s/distributed-chroma/templates/foundation-service.yaml](k8s/distributed-chroma/templates/foundation-service.yaml)
- [k8s/distributed-chroma/templates/garbage-collection-service-memberlist-cr.yaml](k8s/distributed-chroma/templates/garbage-collection-service-memberlist-cr.yaml)
- [k8s/distributed-chroma/templates/garbage-collector.yaml](k8s/distributed-chroma/templates/garbage-collector.yaml)
- [k8s/distributed-chroma/templates/lease-watcher-role.yaml](k8s/distributed-chroma/templates/lease-watcher-role.yaml)
- [k8s/distributed-chroma/templates/namespace.yaml](k8s/distributed-chroma/templates/namespace.yaml)
- [k8s/distributed-chroma/templates/pod-watcher-role.yaml](k8s/distributed-chroma/templates/pod-watcher-role.yaml)
- [k8s/distributed-chroma/templates/query-service-memberlist-cr.yaml](k8s/distributed-chroma/templates/query-service-memberlist-cr.yaml)
- [k8s/distributed-chroma/templates/query-service.yaml](k8s/distributed-chroma/templates/query-service.yaml)
- [k8s/distributed-chroma/templates/rust-frontend-service.yaml](k8s/distributed-chroma/templates/rust-frontend-service.yaml)
- [k8s/distributed-chroma/templates/rust-log-service-memberlist-cr.yaml](k8s/distributed-chroma/templates/rust-log-service-memberlist-cr.yaml)
- [k8s/distributed-chroma/templates/rust-log-service.yaml](k8s/distributed-chroma/templates/rust-log-service.yaml)
- [k8s/distributed-chroma/templates/rust-sysdb-migration.yaml](k8s/distributed-chroma/templates/rust-sysdb-migration.yaml)
- [k8s/distributed-chroma/values.dev.yaml](k8s/distributed-chroma/values.dev.yaml)
- [k8s/distributed-chroma/values.yaml](k8s/distributed-chroma/values.yaml)
- [k8s/distributed-chroma/values2.dev.yaml](k8s/distributed-chroma/values2.dev.yaml)
- [k8s/distributed-chroma/values2.yaml](k8s/distributed-chroma/values2.yaml)
- [k8s/test/README.md](k8s/test/README.md)
- [k8s/test/test-memberlist-cr.yaml](k8s/test/test-memberlist-cr.yaml)
- [rust/config/src/assignment/assignment_policy.rs](rust/config/src/assignment/assignment_policy.rs)
- [rust/config/src/assignment/mod.rs](rust/config/src/assignment/mod.rs)
- [rust/config/src/assignment/rendezvous_hash.rs](rust/config/src/assignment/rendezvous_hash.rs)
- [rust/memberlist/Cargo.toml](rust/memberlist/Cargo.toml)
- [rust/memberlist/src/lib.rs](rust/memberlist/src/lib.rs)
- [rust/memberlist/src/memberlist_provider.rs](rust/memberlist/src/memberlist_provider.rs)
- [rust/wal3/tests/s3_82_copy_comprehensive.rs](rust/wal3/tests/s3_82_copy_comprehensive.rs)

</details>



## Purpose and Scope

This document describes how ChromaDB is deployed in a distributed Kubernetes environment using Helm charts and StatefulSets. It covers the Kubernetes resources, service discovery mechanisms, configuration management, and scaling patterns for production deployments.

For information about other deployment modes, see [Embedded Mode Deployment](#8.2) and [Single-Node Server Deployment](#8.3). For local development workflows, see [Local Development with Tilt](#8.6). For cloud-specific deployment configurations, see [Cloud Provider Deployments](#8.5).

## Helm Chart Overview

ChromaDB provides a Helm chart named `distributed-chroma` that orchestrates all distributed components. The chart is located at [k8s/distributed-chroma/Chart.yaml:15-30]() and defines metadata for the distributed deployment.

| Chart Property | Value |
|---------------|-------|
| Name | `distributed-chroma` |
| Type | `application` |
| Chart Version | `0.1.92` |
| App Version | `0.4.24` |

The chart uses a values-based configuration system with primary files:
- [k8s/distributed-chroma/values.yaml:1-143]() - Base production values
- [k8s/distributed-chroma/values.dev.yaml:1-129]() - Development overrides

Sources: [k8s/distributed-chroma/Chart.yaml:1-30](), [k8s/distributed-chroma/values.yaml:1-143]()

## Kubernetes Resource Architecture

```mermaid
graph TB
    subgraph "Namespace: chroma"
        subgraph "Stateless Services (Deployments)"
            FE["rust-frontend-service
            Deployment
            replicas: 1"]
            SysDB["sysdb
            Deployment
            replicas: 1"]
            RustSysDB["rust-sysdb-service
            Deployment
            replicas: 0"]
            Foundation["foundation-service
            Deployment
            enabled: false"]
        end
        
        subgraph "Stateful Services (StatefulSets)"
            Query["query-service
            StatefulSet
            replicas: 2
            serviceName: query-service"]
            Compact["compaction-service
            StatefulSet
            replicas: 2"]
            Log["rust-log-service
            StatefulSet
            replicas: 1+
            serviceName: rust-log-service"]
            GC["garbage-collector
            StatefulSet
            replicas: 1"]
            WQ["work-queue-service
            StatefulSet
            replicas: 1"]
            FNC["fn-consumer
            StatefulSet
            replicas: 1"]
        end
        
        subgraph "Service Discovery (CRDs)"
            QueryML["query-service-memberlist
            MemberList CRD"]
            CompactML["compaction-service-memberlist
            MemberList CRD"]
            LogML["rust-log-service-memberlist
            MemberList CRD"]
            GCML["garbage-collection-service-memberlist
            MemberList CRD"]
        end
        
        subgraph "RBAC & ServiceAccounts"
            SA1["query-service-serviceaccount"]
            SA2["compaction-service-serviceaccount"]
            SA3["rust-frontend-service-serviceaccount"]
            
            PodRole["pod-watcher
            Role"]
        end
        
        subgraph "Configuration"
            ConfigFE["rust-frontend-service-config
            ConfigMap"]
            ConfigQuery["query-service-config
            ConfigMap"]
            ConfigCompact["compaction-service-config
            ConfigMap"]
            ConfigLog["rust-log-service-config
            ConfigMap"]
        end
        
        subgraph "Jobs"
            Migration["sysdb-migration-latest
            Job"]
            RustMigration["rust-sysdb-migration-latest
            Job"]
        end
    end
    
    FE -->|"gRPC"| Query
    FE -->|"gRPC"| Log
    FE -->|"gRPC"| SysDB
    
    Query -->|"registers to"| QueryML
    Compact -->|"registers to"| CompactML
    Log -->|"registers to"| LogML
    
    SA1 -.->|"RoleBinding"| PodRole
    SA2 -.->|"RoleBinding"| PodRole
    SA3 -.->|"RoleBinding"| PodRole
    
    FE -->|"mounts"| ConfigFE
    Query -->|"mounts"| ConfigQuery
    Compact -->|"mounts"| ConfigCompact
    Log -->|"mounts"| ConfigLog
```

**Kubernetes Resource Topology**

The distributed deployment creates several types of Kubernetes resources organized by their lifecycle and state management requirements. StatefulSets are used for services that require stable network identities and persistent storage, while Deployments are used for stateless services.

Sources: [Tiltfile:200-224](), [k8s/distributed-chroma/templates/query-service.yaml:33-47](), [k8s/distributed-chroma/templates/compaction-service.yaml:15-25]()

## Service Types and Deployment Patterns

### Frontend Service (Deployment)

The `rust-frontend-service` is deployed as a standard Kubernetes Deployment because it is completely stateless. It acts as the API gateway and routes requests to backend services.

**Key Configuration:**
- Image: [k8s/distributed-chroma/values.yaml:5-7]()
- Replica Count: Configurable via `rustFrontendService.replicaCount` [k8s/distributed-chroma/values.yaml:8]()
- Resource Limits: [k8s/distributed-chroma/values.yaml:9-15]()
- Command Override: [k8s/distributed-chroma/values.dev.yaml:21]()

The frontend service configuration is injected via ConfigMap and environment variables. In development, the command is overridden to use `chroma run` with the config path [k8s/distributed-chroma/values.dev.yaml:21]().

Sources: [k8s/distributed-chroma/templates/rust-frontend-service.yaml:1-123](), [k8s/distributed-chroma/values.yaml:4-15](), [k8s/distributed-chroma/values.dev.yaml:18-34]()

### Query Service (StatefulSet)

The `query-service` is deployed as a StatefulSet to provide stable network identities for rendezvous hashing and to support persistent caching across pod restarts.

```mermaid
graph LR
    subgraph "query-service StatefulSet"
        Q0["query-service-0
        Pod"]
        Q1["query-service-1
        Pod"]
    end
    
    subgraph "Persistent Volumes"
        PVC0["query-service-cache
        hostPath volume
        /local/cache/chroma-query-service"]
    end
    
    subgraph "Service Discovery"
        HS["query-service
        Headless Service
        (clusterIP: None)"]
    end
    
    Q0 -->|"mounts"| PVC0
    Q1 -->|"mounts"| PVC0
    
    Q0 -.->|"DNS"| HS
    Q1 -.->|"DNS"| HS
    
    Q0 -->|"env: CHROMA_QUERY_SERVICE__MY_MEMBER_ID
    valueFrom: metadata.name"| Q0
```

**Query Service StatefulSet Configuration**

**Key Features:**
- Stable Pod Names: `query-service-0`, `query-service-1`, etc.
- Headless Service: [k8s/distributed-chroma/templates/query-service.yaml:16-30]() with `clusterIP: None`
- Update Strategy: [k8s/distributed-chroma/values.yaml:64-68]() supports `RollingUpdate`
- Pod Identity: Environment variable `CHROMA_QUERY_SERVICE__MY_MEMBER_ID` set from `metadata.name` [k8s/distributed-chroma/templates/query-service.yaml:115-118]()

**Caching Configuration:**
- Cache Mount Path: [k8s/distributed-chroma/values.yaml:73]()
- HostPath Volume: [k8s/distributed-chroma/templates/query-service.yaml:61-66]()
- Additional Volumes: [k8s/distributed-chroma/templates/query-service.yaml:67-72]() for multi-disk caching

**Topology Spread Constraints:**
The StatefulSet uses topology spread constraints [k8s/distributed-chroma/templates/query-service.yaml:140-147]() to distribute pods across nodes for high availability.

Sources: [k8s/distributed-chroma/templates/query-service.yaml:1-172](), [k8s/distributed-chroma/values.yaml:60-75]()

### Foundation Service (Deployment)

The `foundationService` is an optional hosted-only service by default, used for specialized API features.

**Key Configuration:**
- Enabled: [k8s/distributed-chroma/values.yaml:20]() (default `false`)
- Port: [k8s/distributed-chroma/values.yaml:25]() (default `8000`)
- Readiness Probe: [k8s/distributed-chroma/templates/foundation-service.yaml:51-56]() checks `/api/v2/healthcheck`

Sources: [k8s/distributed-chroma/templates/foundation-service.yaml:1-128](), [k8s/distributed-chroma/values.yaml:16-31]()

### Attached Function Workers (StatefulSet)

ChromaDB includes specialized workers for processing attached functions:
- `workQueueService`: Manages the queue for asynchronous function execution [k8s/distributed-chroma/values.yaml:87-92]().
- `fnConsumer`: Consumes and executes functions from the work queue [k8s/distributed-chroma/values.yaml:93-105]().

Sources: [k8s/distributed-chroma/values.yaml:87-105](), [Tiltfile:135-165]()

## Service Discovery with MemberLists

ChromaDB uses a custom Kubernetes Custom Resource Definition (CRD) called `MemberList` for dynamic service discovery.

```mermaid
graph TD
    subgraph "Memberlist Manager (Go/Rust)"
        MM["MemberlistManager
        go/pkg/memberlist_manager/memberlist_manager.go"]
        NW["NodeWatcher
        go/pkg/memberlist_manager/node_watcher.go"]
        MS["CRMemberlistStore
        go/pkg/memberlist_manager/memberlist_store.go"]
    end
    
    subgraph "Kubernetes API"
        Pods["K8s Pods
        (Filtered by labels)"]
        CR["MemberList CR
        chroma.cluster/v1"]
    end
    
    subgraph "Python Client Discovery"
        SD["SegmentDirectory
        chroma/segment/impl/distributed/segment_directory.py"]
        MP["CustomResourceMemberlistProvider"]
    end
    
    NW -->|"watches"| Pods
    MM -->|"reconciles"| NW
    MM -->|"updates"| MS
    MS -->|"writes to"| CR
    
    MP -->|"watches"| CR
    SD -->|"uses"| MP
```

**MemberList Service Discovery Implementation**

### MemberList CRD and Store

The CRD is defined at [k8s/distributed-chroma/crds/memberlist_crd.yaml](). The `CRMemberlistStore` in Go handles the interaction with this resource, marshalling the `Memberlist` type (a slice of `Member` objects containing `id`, `ip`, and `node`) to the CRD spec [go/pkg/memberlist_manager/memberlist_store.go:23-56]().

The store uses the Kubernetes dynamic client to `Get` and `Update` the resource [go/pkg/memberlist_manager/memberlist_store.go:98-152]().

### Node Watching and Reconciliation

The `NodeWatcher` (or `KubernetesWatcher`) monitors pods in a specific namespace with specific labels (e.g., `member-type: worker`) [go/pkg/memberlist_manager/memberlist_manager_test.go:25-36]().

The `MemberlistManager` reconciles the state by:
1. Fetching ready pods via the `NodeWatcher`.
2. Comparing the current pod list with the existing `MemberList` CR.
3. Updating the CR if discrepancies are found [go/pkg/memberlist_manager/memberlist_manager_test.go:178-220]().

### Python Discovery Implementation

On the Python side, `CustomResourceMemberlistProvider` implements the `MemberlistProvider` interface [chromadb/segment/impl/distributed/segment_directory.py:58-60](). It uses a background thread `_watch_worker_memberlist` to stream updates from the Kubernetes Custom Objects API [chromadb/segment/impl/distributed/segment_directory.py:155-178]().

When the MemberList changes, it notifies registered callbacks, allowing the `SegmentDirectory` to re-hash and route requests correctly [chromadb/segment/impl/distributed/segment_directory.py:178-183]().

Sources: [go/pkg/memberlist_manager/memberlist_store.go:1-183](), [go/pkg/memberlist_manager/memberlist_manager_test.go:1-224](), [chromadb/segment/impl/distributed/segment_directory.py:58-183]()

## Configuration Management

Configuration is managed through ConfigMaps and environment variables.

### ConfigMap Generation

The Tiltfile [Tiltfile:218-223]() shows how configuration files are injected into the Helm chart:
```python
helm template --set-file rustFrontendService.configuration=' + rfe_config_file + ',rustLogService.configuration=' + worker_config_file + ...
```

Each service template conditionally creates a ConfigMap if configuration is provided. For example, the Query Service [k8s/distributed-chroma/templates/query-service.yaml:1-12]():
```yaml
{{if .Values.queryService.configuration}}
apiVersion: v1
kind: ConfigMap
metadata:
  name: query-service-config
data:
  config.yaml: |
{{  .Values.queryService.configuration | indent 4 }}
{{ end }}
```

### Volume Mounting and Environment Variables

The ConfigMap is mounted as a volume at `/config/` [k8s/distributed-chroma/templates/query-service.yaml:83-87](), and the `CONFIG_PATH` environment variable is set to `/config/config.yaml` [k8s/distributed-chroma/templates/query-service.yaml:102-105]().

Sources: [Tiltfile:218-223](), [k8s/distributed-chroma/templates/query-service.yaml:1-105]()

## Storage and Caching

ChromaDB services use hostPath volumes for persistent caching across pod restarts.

### Cache Volume Configuration

Each StatefulSet service can configure cache volumes:

**Query Service Cache:**
[k8s/distributed-chroma/values.yaml:70-74]()
```yaml
cache:
  hostPath: '/local/cache/chroma-query-service'
  type: DirectoryOrCreate
  mountPath: '/cache/'
  additionalVolumes: []
```

The chart supports multiple cache volumes via `additionalVolumes` array [k8s/distributed-chroma/templates/query-service.yaml:67-72]().

### HostPath Volume Behavior

HostPath volumes in StatefulSets provide:
1. **Persistence**: Data survives pod restarts on the same node.
2. **Performance**: Direct disk access without network overhead.
3. **Identity**: The `CHROMA_QUERY_SERVICE__MY_MEMBER_ID` env var (derived from `metadata.name`) allows the service to identify its local cache state [k8s/distributed-chroma/templates/query-service.yaml:115-118]().

Sources: [k8s/distributed-chroma/values.yaml:70-74](), [k8s/distributed-chroma/templates/query-service.yaml:61-95]()

## Resource Allocation and Scaling

### Resource Configuration

| Service | CPU Request | CPU Limit | Memory Request | Memory Limit | Source |
|---------|-------------|-----------|----------------|--------------|--------|
| rust-frontend-service | 1000m | 2000m | 512Mi | 1Gi | [k8s/distributed-chroma/values.yaml:13-15]() |
| sysdb | 1000m | 2000m | 512Mi | 1Gi | [k8s/distributed-chroma/values.yaml:44-46]() |
| fn-consumer | 1000m | 2000m | 2Gi | 4Gi | [k8s/distributed-chroma/values.yaml:103-105]() |
| garbage-collector | 100m | 200m | 128Mi | 256Mi | [k8s/distributed-chroma/values.yaml:123-128]() |

### Scaling Strategies

**Horizontal Pod Autoscaler (HPA):**
The Log Service supports HPA for dynamic scaling based on CPU utilization [k8s/distributed-chroma/templates/rust-log-service.yaml:148-168]():
```yaml
minReplicas: {{ .Values.rustLogService.replicaCount }}
maxReplicas: {{ .Values.rustLogService.hpa.maxReplicaCount }}
metrics:
- type: Resource
  resource:
    name: cpu
    target:
      type: Utilization
      averageUtilization: {{ .Values.rustLogService.hpa.averageUtilization }}
```

**Update Strategy:**
Query services support `RollingUpdate` with optional partitions for staged rollouts [k8s/distributed-chroma/values.yaml:64-68]().

Sources: [k8s/distributed-chroma/values.yaml:1-143](), [k8s/distributed-chroma/templates/rust-log-service.yaml:148-168]()

## Local Development with Tilt

Tilt provides automated image building and deployment for local Kubernetes development.

### Image Building

The `Tiltfile` defines builds for all major components, using `docker_build` for local development and `custom_build` for CI environments [Tiltfile:20-197]().

Example for `rust-log-service` [Tiltfile:28-35]():
```python
docker_build(
  'rust-log-service',
  '.',
  only=["rust/", "idl/", "Cargo.toml", "Cargo.lock"],
  dockerfile='./rust/Dockerfile',
  target='log_service',
  build_args={'LOG_SERVICE_CARGO_FEATURES': 'faults'}
)
```

### Resource Dependencies and Startup

The Tiltfile manages the complex dependency chain of a distributed system:
1. **CRD Installation**: `memberlist_crd.yaml` is installed first [Tiltfile:200-203]().
2. **Template Rendering**: `helm template` is called with specific configuration files [Tiltfile:218-223]().
3. **Multi-Region Support**: If `MULTI_REGION` is true, Tilt deploys a second set of services in a separate namespace [Tiltfile:225-270]().

Sources: [Tiltfile:1-393]()

---

# Page: Cloud Provider Deployments

# Cloud Provider Deployments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/__init__.py](chromadb/__init__.py)
- [clients/new-js/packages/chromadb/package.json](clients/new-js/packages/chromadb/package.json)
- [deployments/aws/chroma.cf.json](deployments/aws/chroma.cf.json)
- [deployments/azure/chroma.tfvars.tf](deployments/azure/chroma.tfvars.tf)
- [deployments/azure/main.tf](deployments/azure/main.tf)
- [deployments/gcp/chroma.tfvars](deployments/gcp/chroma.tfvars)
- [deployments/gcp/main.tf](deployments/gcp/main.tf)

</details>



## Purpose and Scope

This document describes the Infrastructure-as-Code (IaC) templates provided for deploying single-node ChromaDB instances on major cloud providers. These templates automate the provisioning of virtual machines with Docker-based ChromaDB installations suitable for development, testing, and small-scale production workloads.

For embedded or local deployments, see [Embedded Mode Deployment](8.2). For production-grade distributed deployments, see [Kubernetes Distributed Deployment](8.4). For single-node Docker Compose deployments without cloud automation, see [Single-Node Server Deployment](8.3).

## Overview

ChromaDB provides three cloud deployment templates that automate infrastructure provisioning:

| Cloud Provider | Template Type | Configuration File | Variables File |
|---------------|--------------|-------------------|----------------|
| AWS | CloudFormation | [deployments/aws/chroma.cf.json]() | Parameters in template |
| GCP | Terraform | [deployments/gcp/main.tf]() | [deployments/gcp/chroma.tfvars]() |
| Azure | Terraform | [deployments/azure/main.tf]() | [deployments/azure/chroma.tfvars.tf]() |

All three templates deploy identical ChromaDB single-node architectures using Docker Compose, differing only in cloud-specific infrastructure resources.

**Sources:** [deployments/aws/chroma.cf.json:1-3](), [deployments/gcp/main.tf:1-13](), [deployments/azure/main.tf:1-13]()

## Common Deployment Architecture

### Infrastructure Pattern

```mermaid
graph TB
    subgraph "Cloud Provider Network"
        Internet["Internet"]
        
        subgraph "Security Layer"
            Firewall["Firewall/Security Group<br/>Ports: 22 SSH, 8000 HTTP"]
        end
        
        subgraph "Compute Instance"
            VM["Virtual Machine<br/>OS: Amazon Linux 2 / Debian 11<br/>Size: t3.small / e2-small / Standard_B1s<br/>Disk: 24GB"]
            
            subgraph "Docker Runtime"
                DockerEngine["Docker Engine"]
                
                subgraph "Docker Compose Stack"
                    ChromaContainer["Chroma Server Container<br/>ghcr.io/chroma-core/chroma:version"]
                    VolumeMount["Volume: index_data"]
                end
            end
        end
        
        PublicIP["Public IP Address"]
    end
    
    Internet --> Firewall
    Firewall --> PublicIP
    PublicIP --> VM
    VM --> DockerEngine
    DockerEngine --> ChromaContainer
    ChromaContainer --> VolumeMount
```

**Deployment Architecture**: All three cloud templates create a single virtual machine with Docker installed, running the ChromaDB server container via Docker Compose. The container exposes port 8000 for HTTP API access and mounts a persistent volume for data storage.

**Sources:** [deployments/aws/chroma.cf.json:67-102](), [deployments/gcp/main.tf:102-127](), [deployments/azure/main.tf:178-204]()

### Docker Compose Integration

The deployment scripts download a `docker-compose.yml` from a central S3 bucket and inject the specified `CHROMA_VERSION`.

```bash
# Example injection from GCP Terraform
curl -o /home/$USER/docker-compose.yml https://s3.amazonaws.com/public.trychroma.com/cloudformation/assets/docker-compose.yml
sed -i "s/CHROMA_VERSION/${var.chroma_version}/g" /home/$USER/docker-compose.yml
```

**Sources:** [deployments/gcp/main.tf:116-117](), [deployments/azure/main.tf:192-193](), [deployments/aws/chroma.cf.json:82-84]()

## AWS CloudFormation Deployment

### Template Structure

The AWS deployment uses CloudFormation to provision an EC2 instance with automated Docker installation.

```mermaid
graph TB
    subgraph "AWS CloudFormation"
        CF["chroma.cf.json"]
        
        subgraph "Parameters"
            P1["InstanceType: t3.small"]
            P2["ChromaVersion: 1.5.9"]
            P3["KeyName: SSH Key"]
        end
        
        subgraph "Resources"
            CI["ChromaInstance<br/>AWS::EC2::Instance"]
            SG["ChromaInstanceSecurityGroup<br/>AWS::EC2::SecurityGroup"]
        end
        
        subgraph "Mappings"
            R2A["Region2AMI<br/>Latest Amazon Linux 2 IDs"]
        end
    end
    
    CF --> P1 & P2 & P3
    CF --> CI & SG
    CI --> R2A
```

**CloudFormation Components**: The template defines parameters for customization, creates an EC2 instance with security group, maps region-specific AMIs, and outputs the server's public IP.

**Sources:** [deployments/aws/chroma.cf.json:1-242]()

### Instance Initialization Script

The UserData script in [deployments/aws/chroma.cf.json:67-102]() executes the following steps:

1.  **Install Docker**: `amazon-linux-extras install docker -y` [deployments/aws/chroma.cf.json:73]()
2.  **Install Docker Compose**: Download binary from GitHub [deployments/aws/chroma.cf.json:75]()
3.  **Configure User**: Add `ec2-user` to docker group [deployments/aws/chroma.cf.json:74]()
4.  **Enable Services**: `systemctl enable docker && systemctl start docker` [deployments/aws/chroma.cf.json:78-79]()
5.  **Download Template**: Fetch docker-compose.yml from S3 [deployments/aws/chroma.cf.json:82]()
6.  **Configure Environment**: Create `.env` file with OTEL settings [deployments/aws/chroma.cf.json:88-96]()
7.  **Start Chroma**: Execute `sudo -u ec2-user docker-compose up -d` [deployments/aws/chroma.cf.json:99]()

### Security Group Configuration

The `ChromaInstanceSecurityGroup` resource defines ingress rules:

| Protocol | Port | Source | Purpose |
|----------|------|--------|---------|
| TCP | 22 | 0.0.0.0/0 | SSH access |
| TCP | 8000 | 0.0.0.0/0 | HTTP API access |

**Sources:** [deployments/aws/chroma.cf.json:138-157]()

## GCP Terraform Deployment

### Terraform Resources

The GCP deployment defines provider configuration, firewall rules, compute instance with Debian 11 image, and outputs the public IP address.

**Sources:** [deployments/gcp/main.tf:65-143]()

### Firewall Configuration

The firewall rule at [deployments/gcp/main.tf:72-82]() allows:

```hcl
resource "google_compute_firewall" "default" {
  name    = "chroma-allow-ssh-http"
  network = "default"

  allow {
    protocol = "tcp"
    ports    = ["22", "8000"]
  }

  source_ranges = ["0.0.0.0/0"]
}
```

### Startup Script

The `metadata_startup_script` at [deployments/gcp/main.tf:102-127]() performs:

1.  **Create User**: `useradd -m -s /bin/bash chroma`
2.  **Install Docker**: `apt-get install -y docker.io`
3.  **Install Docker Compose**: Download from GitHub releases
4.  **Download Template**: Fetch docker-compose.yml from S3
5.  **Configure Environment**: Create `.env` file with OTEL settings.
6.  **Start Services**: `sudo -u chroma docker-compose up -d`

**Sources:** [deployments/gcp/main.tf:102-127]()

## Azure Terraform Deployment

### Resource Group and Networking

The Azure deployment creates a complete network stack including VNet, subnet, NSG, public IP, and network interface before provisioning the VM.

**Sources:** [deployments/azure/main.tf:68-146]()

### Network Security Group Rules

The NSG at [deployments/azure/main.tf:90-118]() defines:

| Rule Name | Priority | Direction | Protocol | Port | Source |
|-----------|----------|-----------|----------|------|--------|
| AllowSSH | 1001 | Inbound | TCP | 22 | * |
| AllowHTTP | 1002 | Inbound | TCP | 8000 | * |

### Virtual Machine Configuration

The `azurerm_linux_virtual_machine` resource at [deployments/azure/main.tf:149-205]() specifies:

-   **Admin User**: `azureuser`
-   **Authentication**: SSH key from `var.ssh_public_key_path` [deployments/azure/main.tf:162]()
-   **OS Image**: Debian 11 [deployments/azure/main.tf:172-174]()
-   **OS Disk**: 24GB Standard_LRS [deployments/azure/main.tf:165-169]()
-   **Custom Data**: Base64-encoded startup script [deployments/azure/main.tf:178-204]()

## Configuration Options

### Common Variables

All three deployment templates support the following configuration parameters:

| Parameter | AWS Name | GCP/Azure Name | Default | Description |
|-----------|----------|----------------|---------|-------------|
| Instance Type | `InstanceType` | `machine_type` | t3.small / e2-small / Standard_B1s | VM size |
| Chroma Version | `ChromaVersion` | `chroma_version` | 1.5.9 | Docker image tag |
| OTEL Endpoint | `ChromaOtelCollectionEndpoint` | `chroma_otel_collection_endpoint` | "" | OpenTelemetry collector endpoint |
| OTEL Service Name | `ChromaOtelServiceName` | `chroma_otel_service_name` | "" | Service identifier for traces |
| OTEL Headers | `ChromaOtelCollectionHeaders` | `chroma_otel_collection_headers` | {} | Additional OTEL headers |

**Sources:** [deployments/aws/chroma.cf.json:4-36](), [deployments/gcp/main.tf:1-63](), [deployments/azure/main.tf:1-56]()

### OpenTelemetry Configuration

The OTEL environment variables are written to a `.env` file that Docker Compose reads:

```bash
CHROMA_OPEN_TELEMETRY__ENDPOINT=${chroma_otel_collection_endpoint}
CHROMA_OPEN_TELEMETRY__SERVICE_NAME=${chroma_otel_service_name}
OTEL_EXPORTER_OTLP_HEADERS=${chroma_otel_collection_headers}
```

These settings are consumed by the Chroma server to initialize tracing and metrics.

**Sources:** [deployments/gcp/main.tf:120-122](), [deployments/azure/main.tf:196-198]()

## Client Connection

### Connecting to Deployed Instance

After deployment, connect to the ChromaDB instance using the `HttpClient`.

```mermaid
graph LR
    subgraph "Python Client"
        C["chromadb.HttpClient"]
        Settings["Settings Object"]
    end
    
    subgraph "Cloud Server"
        FastAPI["chromadb.api.fastapi.FastAPI"]
        Port["Port 8000"]
    end
    
    C -- "HTTP Request" --> Port
    Port --> FastAPI
```

The `HttpClient` function in `chromadb/__init__.py` creates a client configured to communicate with the remote FastAPI server.

```python
# Example connection
import chromadb
client = chromadb.HttpClient(host="<PUBLIC_IP>", port=8000)
```

**Sources:** [chromadb/__init__.py:258-309]()

### Authentication Configuration

The templates also support authentication variables:

| Variable | Purpose |
|----------|---------|
| `chroma_server_auth_credentials` | Authentication credentials |
| `chroma_server_auth_provider` | Authentication provider class (e.g., Token auth) |
| `chroma_auth_token_transport_header` | Custom header for token transport |

**Sources:** [deployments/gcp/main.tf:29-42](), [deployments/azure/main.tf:23-36]()

## Limitations and Considerations

### Single-Node Architecture

These templates deploy single-node ChromaDB instances. This means:
-   **No Redundancy**: If the VM fails, the service is unavailable.
-   **Vertical Scaling Only**: To handle more load, the instance size must be increased.
-   **Local Persistence**: Data is stored on the instance's attached disk (24GB by default).

For distributed production workloads, use the Helm charts for Kubernetes deployment.

**Sources:** [deployments/aws/chroma.cf.json:132](), [deployments/gcp/main.tf:93](), [deployments/azure/main.tf:168]()

### Security

The default templates expose port 8000 to the internet (`0.0.0.0/0`). In a production environment, you should:
1.  Restrict the source CIDR ranges in the security group/firewall.
2.  Enable authentication using the provided variables.
3.  Deploy behind a load balancer with SSL termination.

**Sources:** [deployments/aws/chroma.cf.json:147](), [deployments/gcp/main.tf:81](), [deployments/azure/main.tf:116]()

---

# Page: Local Development with Tilt

# Local Development with Tilt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build_service_images/action.yaml](.github/actions/build_service_images/action.yaml)
- [.github/actions/tilt-setup-prebuild/action.yaml](.github/actions/tilt-setup-prebuild/action.yaml)
- [.github/actions/tilt-setup-prebuild/docker-bake.hcl](.github/actions/tilt-setup-prebuild/docker-bake.hcl)
- [.github/workflows/_build_release_service_images.yml](.github/workflows/_build_release_service_images.yml)
- [Tiltfile](Tiltfile)
- [docker-bake.hcl](docker-bake.hcl)
- [k8s/distributed-chroma/Chart.yaml](k8s/distributed-chroma/Chart.yaml)
- [k8s/distributed-chroma/templates/compaction-service.yaml](k8s/distributed-chroma/templates/compaction-service.yaml)
- [k8s/distributed-chroma/templates/foundation-service.yaml](k8s/distributed-chroma/templates/foundation-service.yaml)
- [k8s/distributed-chroma/templates/garbage-collector.yaml](k8s/distributed-chroma/templates/garbage-collector.yaml)
- [k8s/distributed-chroma/templates/query-service.yaml](k8s/distributed-chroma/templates/query-service.yaml)
- [k8s/distributed-chroma/templates/rust-log-service.yaml](k8s/distributed-chroma/templates/rust-log-service.yaml)
- [k8s/distributed-chroma/templates/rust-sysdb-migration.yaml](k8s/distributed-chroma/templates/rust-sysdb-migration.yaml)
- [k8s/distributed-chroma/values.dev.yaml](k8s/distributed-chroma/values.dev.yaml)
- [k8s/distributed-chroma/values.yaml](k8s/distributed-chroma/values.yaml)
- [k8s/distributed-chroma/values2.dev.yaml](k8s/distributed-chroma/values2.dev.yaml)
- [k8s/distributed-chroma/values2.yaml](k8s/distributed-chroma/values2.yaml)
- [k8s/test/grafana-dashboards.yaml](k8s/test/grafana-dashboards.yaml)
- [k8s/test/grafana.yaml](k8s/test/grafana.yaml)
- [k8s/test/jaeger.yaml](k8s/test/jaeger.yaml)
- [k8s/test/minio.yaml](k8s/test/minio.yaml)
- [k8s/test/otel-collector.yaml](k8s/test/otel-collector.yaml)
- [k8s/test/postgres.yaml](k8s/test/postgres.yaml)
- [k8s/test/postgres2.yaml](k8s/test/postgres2.yaml)
- [k8s/test/prometheus.yaml](k8s/test/prometheus.yaml)
- [k8s/test/spanner.yaml](k8s/test/spanner.yaml)
- [rust/wal3/tests/s3_82_copy_comprehensive.rs](rust/wal3/tests/s3_82_copy_comprehensive.rs)

</details>



This document covers local Kubernetes development using Tilt, which provides a fast inner development loop for the distributed Chroma architecture. Tilt automates building Docker images, deploying to a local Kubernetes cluster, and managing service dependencies.

For production Kubernetes deployments, see [Kubernetes Distributed Deployment](#8.4). For configuration details, see [Configuration System](#8.1).

## Overview

Tilt orchestrates local Kubernetes development by automating Docker image builds, Kubernetes manifest generation, and service dependency management. The [Tiltfile]() defines the complete development environment for Chroma's distributed architecture.

### Tilt Architecture

**Tiltfile Execution Flow:**

```mermaid
graph TB
    TiltUp["tilt up command"] --> ConfigCheck["config.tilt_subcommand check"]
    ConfigCheck --> BuildMode{"CI mode or dev mode?"}
    
    BuildMode -->|"CI"| CustomBuild["custom_build() functions"]
    BuildMode -->|"Dev"| DockerBuild["docker_build() functions"]
    
    CustomBuild --> PrebuiltImages["Tag *:ci images"]
    DockerBuild --> BuildImages["Build from Dockerfiles"]
    
    PrebuiltImages --> ImageRegistry["Image tags"]
    BuildImages --> ImageRegistry
    
    TiltUp --> HelmTemplate["local('helm template ...')"]
    HelmTemplate --> SetFile["--set-file for configs"]
    SetFile --> ValuesFiles["--values values.yaml,values.dev.yaml"]
    ValuesFiles --> GeneratedYAML["Generated Kubernetes YAML"]
    
    TiltUp --> K8sYAML["k8s_yaml() calls"]
    K8sYAML --> CRDs["k8s/distributed-chroma/crds/memberlist_crd.yaml"]
    K8sYAML --> TestManifests["k8s/test/*.yaml"]
    
    GeneratedYAML --> K8sResources["k8s_resource() definitions"]
    CRDs --> K8sResources
    TestManifests --> K8sResources
    
    K8sResources --> Dependencies["resource_deps configuration"]
    K8sResources --> PortForwards["port_forwards configuration"]
    K8sResources --> Labels["labels configuration"]
    
    ImageRegistry --> K8sCluster["Local Kubernetes Cluster"]
    Dependencies --> K8sCluster
    PortForwards --> K8sCluster
    Labels --> K8sCluster
```

Sources: [Tiltfile:1-393]()

The [Tiltfile]() uses three primary Tilt functions:
- `docker_build()` / `custom_build()` - Define container image builds [[Tiltfile:14-197]()].
- `k8s_yaml()` - Load Kubernetes manifests [[Tiltfile:201-223]()].
- `k8s_resource()` - Configure resource dependencies, port forwards, and labels [[Tiltfile:228-337]()].

## Prerequisites

Before using Tilt for local development, ensure the following are installed:

| Tool | Purpose | Installation |
|------|---------|--------------|
| Docker | Container runtime | https://docs.docker.com/get-docker/ |
| Kubernetes | Local cluster (minikube recommended) | [action.yaml:68-72]() |
| Tilt | Development orchestration | [action.yaml:13-35]() |
| Helm | Kubernetes package manager | https://helm.sh/docs/intro/install/ |
| kubectl | Kubernetes CLI | https://kubernetes.io/docs/tasks/tools/ |

### Cluster Requirements

- Kubernetes 1.19+ recommended.
- At least 4GB memory allocated to the cluster.
- Node-local storage for cache mounts at `/local/cache/` [[k8s/distributed-chroma/values.yaml:52-54]()].

Sources: [Tiltfile:1-253](), [k8s/distributed-chroma/values.yaml:1-87]()

## Tiltfile Structure

The Tiltfile is organized into several sections that configure different aspects of the development environment.

### Docker Build Configuration

The [Tiltfile]() defines image builds using either `custom_build()` for CI mode or `docker_build()` for development mode, determined by `config.tilt_subcommand` [[Tiltfile:6]()].

**Build Mode Selection:**

```mermaid
graph TB
    ConfigCheck{"config.tilt_subcommand == 'ci'"}
    
    ConfigCheck -->|"True"| CIMode["CI Mode: custom_build()"]
    ConfigCheck -->|"False"| DevMode["Development Mode: docker_build()"]
    
    CIMode --> CustomBuildCmd["'docker image tag SERVICE:ci $EXPECTED_REF'"]
    CustomBuildCmd --> CIImages["Pre-built images from docker-bake.hcl"]
    CIImages --> DisablePush["disable_push=True"]
    
    DevMode --> DockerBuildCall["docker_build(image_name, context, ...)"]
    DevMode --> BuildContext["context='.' for most services"]
    DevMode --> OnlyPaths["only=['rust/', 'idl/', 'Cargo.*'] for Rust"]
    DevMode --> MultiStageTarget["target='log_service' | 'query_service' | ..."]
    
    CIImages --> Examples["rust-log-service:ci"]
    DisablePush --> Examples
    
    MultiStageTarget --> RustDockerfile["rust/Dockerfile with --target"]
    MultiStageTarget --> GoDockerfile["go/Dockerfile with --target"]
```

Sources: [Tiltfile:6-197]()

### Service Build Patterns

Each service follows a consistent build pattern with conditional logic:

| Service | Context | Dockerfile | Build Target | Watch Paths |
|---------|---------|------------|--------------|-------------|
| `rust-log-service` | `.` | `rust/Dockerfile` | `log_service` | `rust/`, `idl/`, `Cargo.*` |
| `rust-frontend-service` | `.` | `rust/Dockerfile` | `cli` | `rust/`, `idl/`, `Cargo.*` |
| `query-service` | `.` | `rust/Dockerfile` | `query_service` | `rust/`, `idl/`, `Cargo.*` |
| `compaction-service` | `.` | `rust/Dockerfile` | `compaction_service` | `rust/`, `idl/`, `Cargo.*` |
| `garbage-collector` | `.` | `rust/Dockerfile` | `garbage_collector` | `rust/`, `idl/`, `Cargo.*` |
| `sysdb` | `.` | `go/Dockerfile` | `sysdb` | `go/`, `idl/` |
| `sysdb-migration` | `.` | `go/Dockerfile.migration` | `sysdb-migration` | `go/` |
| `rust-sysdb-migration` | `.` | `rust/Dockerfile` | `rust-sysdb-migration` | `rust/`, `idl/`, `Cargo.*` |
| `work-queue-service` | `.` | `rust/Dockerfile` | `work_queue_service` | `rust/`, `idl/`, `Cargo.*` |
| `fn-consumer` | `.` | `rust/Dockerfile` | `fn_consumer` | `rust/`, `idl/`, `Cargo.*` |
| `rust-sysdb-service` | `.` | `rust/Dockerfile` | `sysdb_service` | `rust/`, `idl/`, `Cargo.*` |
| `chroma-postgres` | `k8s/test/postgres` | `k8s/test/postgres/Dockerfile` | N/A | `k8s/test/postgres/` |

Sources: [Tiltfile:14-197]()

### Kubernetes Manifest Generation

The [Tiltfile]() uses `local('helm template ...')` to generate Kubernetes manifests [[Tiltfile:221-223]()]. The `helm template` command is executed as a shell command and its output is passed to `k8s_yaml()`.

**Helm Template Invocation:**

```mermaid
graph TB
    LocalCall["local('helm template ...')"] --> SetFileFlags["--set-file flags"]
    
    SetFileFlags --> RFEConfig["rustFrontendService.configuration=distributed.yaml"]
    SetFileFlags --> LogConfig["rustLogService.configuration=chroma_mcmr.yaml or chroma_config.yaml"]
    SetFileFlags --> QueryConfig["queryService.configuration=chroma_mcmr.yaml or chroma_config.yaml"]
    SetFileFlags --> CompactionConfig["compactionService.configuration=chroma_mcmr.yaml or chroma_config.yaml"]
    SetFileFlags --> GCConfig["garbageCollector.configuration=chroma_mcmr.yaml or chroma_config.yaml"]
    SetFileFlags --> WorkQueueConfig["workQueueService.configuration=chroma_mcmr.yaml or chroma_config.yaml"]
    SetFileFlags --> FnConsumerConfig["fnConsumer.configuration=chroma_mcmr.yaml or chroma_config.yaml"]
    SetFileFlags --> RustSysdbConfig["rustSysdbService.configuration=chroma_mcmr.yaml or chroma_config.yaml"]
    SetFileFlags --> FoundationConfig["foundationService.configuration=foundation_config_file"]
    
    LocalCall --> ValuesFiles["--values values.yaml,values.dev.yaml"]
    ValuesFiles --> ValuesYAML["k8s/distributed-chroma/values.yaml"]
    ValuesFiles --> DevYAML["k8s/distributed-chroma/values.dev.yaml"]
    ValuesFiles --> AdditionalValues["ADDITIONAL_DISTRIBUTED_CHROMA_VALUES"]
    ValuesFiles --> FoundationLocalValues["k8s/distributed-chroma/values.foundation.local.yaml"]
    
    LocalCall --> ChartPath["k8s/distributed-chroma"]
    ChartPath --> Templates["k8s/distributed-chroma/templates/*.yaml"]
    
    RFEConfig --> ConfigMapData["ConfigMap data field"]
    LogConfig --> ConfigMapData
    QueryConfig --> ConfigMapData
    CompactionConfig --> ConfigMapData
    GCConfig --> ConfigMapData
    WorkQueueConfig --> ConfigMapData
    FnConsumerConfig --> ConfigMapData
    RustSysdbConfig --> ConfigMapData
    FoundationConfig --> ConfigMapData
    
    ValuesYAML --> HelmValues["Helm .Values object"]
    DevYAML --> HelmValues
    AdditionalValues --> HelmValues
    FoundationLocalValues --> HelmValues
    
    Templates --> Rendering["Template rendering"]
    ConfigMapData --> Rendering
    HelmValues --> Rendering
    
    Rendering --> K8sYAMLOutput["Generated YAML string"]
    K8sYAMLOutput --> K8sYAMLFunc["k8s_yaml() call"]
```

Sources: [Tiltfile:205-223]()

The `--set-file` mechanism allows injecting file contents as Helm values, which are then rendered into ConfigMap manifests in templates like [k8s/distributed-chroma/templates/query-service.yaml:1-12]().

## Service Resource Management

Tilt manages Kubernetes resources through the `k8s_resource()` function, which defines dependencies, labels, and port forwards.

### Resource Dependencies

The [Tiltfile]() defines a dependency graph to ensure services start in the correct order.

**k8s_resource() Dependency Graph (chroma namespace):**

```mermaid
graph TB
    K8sSetup["k8s_setup<br/>objects: CRDs, RBAC, ServiceAccounts"] --> Postgres["postgres:deployment:chroma<br/>port_forwards='5432:5432'"]
    Postgres --> Migration["sysdb-migration-latest:job:chroma<br/>resource_deps=['postgres:deployment:chroma']"]
    
    K8sSetup --> Minio["minio-deployment<br/>port_forwards=['9000:9000', '9005:9005']"]
    
    Migration --> SysDB["sysdb:deployment:chroma<br/>port_forwards='50051:50051'<br/>resource_deps=['sysdb-migration-latest:job:chroma']"]
    
    Minio --> LogService["rust-log-service:statefulset:chroma<br/>port_forwards=['50054:50051', '50052:50052']<br/>resource_deps=['minio-deployment']"]
    
    SysDB --> Frontend["rust-frontend-service:deployment:chroma<br/>port_forwards='8000:8000'<br/>resource_deps=['sysdb:deployment:chroma', 'rust-log-service:statefulset:chroma']"]
    LogService --> Frontend
    
    SysDB --> Query["query-service:statefulset:chroma<br/>port_forwards='50053:50051'<br/>resource_deps=['sysdb:deployment:chroma']"]
    
    SysDB --> Compaction["compaction-service:statefulset:chroma<br/>resource_deps=['sysdb:deployment:chroma']"]
    
    K8sSetup --> GC["garbage-collector:statefulset:chroma<br/>port_forwards='50055:50055'<br/>resource_deps=['k8s_setup', 'minio-deployment']"]
    Minio --> GC

    SysDB --> WorkQueue["work-queue-service:statefulset:chroma<br/>resource_deps=['sysdb:deployment:chroma']"]
    WorkQueue --> FnConsumer["fn-consumer:statefulset:chroma<br/>resource_deps=['work-queue-service:statefulset:chroma']"]

    SysDB --> RustSysDBService["rust-sysdb-service:statefulset:chroma<br/>resource_deps=['sysdb:deployment:chroma']"]
    RustSysDBService --> RustSysDBMigration["rust-sysdb-migration-latest:job:chroma<br/>resource_deps=['rust-sysdb-service:statefulset:chroma']"]
```

Sources: [Tiltfile:228-347]()

Each `k8s_resource()` call specifies:
- Resource name (matches Kubernetes object).
- `resource_deps` list (dependencies that must be ready first).
- `port_forwards` string (local:remote port mappings).
- `labels` list (for Tilt UI filtering).

### Resource Configuration Table

| Resource Name | Kubernetes Type | Dependencies | Port Forwards | Labels |
|---------------|-----------------|--------------|---------------|--------|
| `postgres:deployment:chroma` | Deployment | `k8s_setup` | 5432:5432 | infrastructure |
| `sysdb-migration-latest:job:chroma` | Job | `postgres:deployment:chroma` | None | infrastructure |
| `sysdb:deployment:chroma` | Deployment | `sysdb-migration-latest:job:chroma` | 50051:50051 | chroma |
| `rust-log-service:statefulset:chroma` | StatefulSet | `minio-deployment` | 50054:50051, 50052:50052 | chroma |
| `rust-frontend-service:deployment:chroma` | Deployment | `sysdb:deployment:chroma`, `rust-log-service:statefulset:chroma` | 8000:8000 | chroma |
| `query-service:statefulset:chroma` | StatefulSet | `sysdb:deployment:chroma` | 50053:50051 | chroma |
| `compaction-service:statefulset:chroma` | StatefulSet | `sysdb:deployment:chroma` | None | chroma |
| `garbage-collector:statefulset:chroma` | StatefulSet | `k8s_setup`, `minio-deployment` | 50055:50055 | chroma |
| `work-queue-service:statefulset:chroma` | StatefulSet | `sysdb:deployment:chroma` | None | chroma |
| `fn-consumer:statefulset:chroma` | StatefulSet | `work-queue-service:statefulset:chroma` | None | chroma |
| `rust-sysdb-service:statefulset:chroma` | StatefulSet | `sysdb:deployment:chroma` | None | chroma |
| `rust-sysdb-migration-latest:job:chroma` | Job | `rust-sysdb-service:statefulset:chroma` | None | infrastructure |

Sources: [Tiltfile:314-347]()

## Development Workflow

### Starting the Development Environment

1. **Start Tilt (Single Region):**
   ```bash
   tilt up
   ```

2. **Start Tilt (Multi-Region):**
   ```bash
   export MULTI_REGION=true
   tilt up
   ```

Sources: [Tiltfile:4-5]()

### Live Reload and File Watching

Tilt automatically rebuilds and redeploys services when source files change. 

**Watched Source Directories:**

| Service | Watched Paths | Dockerfile Target |
|---------|---------------|-------------------|
| `rust-log-service` | `rust/`, `idl/`, `Cargo.toml`, `Cargo.lock` | `log_service` |
| `rust-frontend-service` | `rust/`, `idl/`, `Cargo.toml`, `Cargo.lock` | `cli` |
| `query-service` | `rust/`, `idl/`, `Cargo.toml`, `Cargo.lock` | `query_service` |
| `compaction-service` | `rust/`, `idl/`, `Cargo.toml`, `Cargo.lock` | `compaction_service` |
| `garbage-collector` | `rust/`, `idl/`, `Cargo.toml`, `Cargo.lock` | `garbage_collector` |
| `sysdb` | `go/`, `idl/` | `sysdb` |
| `sysdb-migration` | `go/` | `sysdb-migration` |
| `rust-sysdb-migration` | `rust/`, `idl/`, `Cargo.toml`, `Cargo.lock` | `rust-sysdb-migration` |
| `work-queue-service` | `rust/`, `idl/`, `Cargo.toml`, `Cargo.lock` | `work_queue_service` |
| `fn-consumer` | `rust/`, `idl/`, `Cargo.toml`, `Cargo.lock` | `fn_consumer` |
| `rust-sysdb-service` | `rust/`, `idl/`, `Cargo.toml`, `Cargo.lock` | `sysdb_service` |

Sources: [Tiltfile:21-197]()

### Development Configuration

Tilt uses development overrides in `values.dev.yaml` to enable debugging features:

- **Reset API:** `CHROMA_ALLOW_RESET=true` [[k8s/distributed-chroma/values.dev.yaml:23-24]()].
- **Backtrace:** `RUST_BACKTRACE=1` [[k8s/distributed-chroma/values.dev.yaml:25-26]()].
- **Profiling:** `jemallocConfig: "prof:true,prof_active:true,lg_prof_sample:19"` [[k8s/distributed-chroma/values.dev.yaml:39]()].

### Cache Configuration

Services mount node-local `hostPath` volumes for L2 persistent caching. 

| Service | Host Path | Mount Path |
|---------|-----------|------------|
| `rustLogService` | `/local/cache/chroma-log-service` | `/cache/` |
| `queryService` | `/local/cache/chroma-query-service` | `/cache/` |
| `compactionService` | `/local/cache/chroma-compaction-service` | `/cache/` |
| `garbageCollector` | `/local/cache/chroma-garbage-collector` | `/cache/` |
| `workQueueService` | `/local/cache/chroma-work-queue-service` | `/cache/` |
| `fnConsumer` | `/local/cache/chroma-fn-consumer` | `/cache/` |

Sources: [k8s/distributed-chroma/values.yaml:51-54](), [k8s/distributed-chroma/values.yaml:71-73](), [k8s/distributed-chroma/values.yaml:82-84](), [k8s/distributed-chroma/values.yaml:129-131](), [k8s/distributed-chroma/values.dev.yaml:69-71](), [k8s/distributed-chroma/values.dev.yaml:90-92]()

## CI Mode vs Development Mode

The [Tiltfile]() checks `config.tilt_subcommand` to determine build mode [[Tiltfile:6]()].

### Development Mode (Default)
Uses `docker_build()` to build images from source. This mode watches local file changes and triggers automatic rebuilds and redeployments [[Tiltfile:28-35]()].

### CI Mode
Uses `custom_build()` to tag pre-built images. This mode is used in CI pipelines to speed up cluster bring-up by skipping local compilation [[Tiltfile:21-26]()]. CI images are defined in [docker-bake.hcl](). The `IMAGE_BUILD_PARALLELISM` environment variable can be used to control the number of images built in parallel during CI to improve reliability [action.yaml:40-60]().

Sources: [Tiltfile:6-164](), [docker-bake.hcl:1-127](), [action.yaml:40-60]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [.github/actions/tilt/action.yaml](.github/actions/tilt/action.yaml)
- [.github/workflows/_deploy.yml](.github/workflows/_deploy.yml)
- [.github/workflows/_go-tests.yml](.github/workflows/_go-tests.yml)
- [.github/workflows/_python-tests.yml](.github/workflows/_python-tests.yml)
- [.github/workflows/_rust-tests.yml](.github/workflows/_rust-tests.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/release-chromadb.yml](.github/workflows/release-chromadb.yml)
- [.github/workflows/release-dev-javascript-client.yml](.github/workflows/release-dev-javascript-client.yml)
- [.github/workflows/release-helm-chart.yml](.github/workflows/release-helm-chart.yml)
- [.github/workflows/release-javascript-client.yml](.github/workflows/release-javascript-client.yml)
- [RELEASE_PROCESS.md](RELEASE_PROCESS.md)
- [chromadb/test/conftest.py](chromadb/test/conftest.py)
- [chromadb/test/property/invariants.py](chromadb/test/property/invariants.py)
- [chromadb/test/property/strategies.py](chromadb/test/property/strategies.py)
- [chromadb/test/property/test_add.py](chromadb/test/property/test_add.py)
- [chromadb/test/property/test_add_gc.py](chromadb/test/property/test_add_gc.py)
- [chromadb/test/property/test_cross_version_persist.py](chromadb/test/property/test_cross_version_persist.py)
- [chromadb/test/property/test_embeddings.py](chromadb/test/property/test_embeddings.py)
- [chromadb/test/property/test_persist.py](chromadb/test/property/test_persist.py)
- [k8s/distributed-chroma/artifacthub-repo.yml](k8s/distributed-chroma/artifacthub-repo.yml)

</details>





This document covers ChromaDB's testing infrastructure, development workflows, and build system. It explains the property-based testing framework, CI/CD pipeline architecture, test fixtures, and processes for local development and releases.

For details on testing infrastructure and property-based testing, see [Testing Infrastructure](#9.1).
For details on the build system and package management, see [Build System and Dependencies](#9.2).
For details on the release workflow and versioning, see [Release Process](#9.3).

---

## Testing Philosophy and Architecture

ChromaDB employs a multi-layered testing strategy that combines property-based testing, integration tests, cluster tests, and cross-version compatibility verification. The testing framework is designed to validate correctness across thousands of randomly generated operation sequences while ensuring backward compatibility and distributed system behavior.

### Test Configuration System

The test suite uses environment variables and Hypothesis profiles to control test behavior. The `PROPERTY_TESTING_PRESET` environment variable selects between `fast` (50 examples), `normal` (100 examples), and `slow` (500 examples) profiles [chromadb/test/conftest.py:49-97]().

```mermaid
graph TB
    subgraph "Test Execution Contexts"
        RustOnly["CHROMA_RUST_BINDINGS_TEST_ONLY<br/>Direct Rust API Access"]
        Integration["CHROMA_INTEGRATION_TEST_ONLY<br/>Single Node Docker"]
        Cluster["CHROMA_CLUSTER_TEST_ONLY<br/>Distributed K8s/Tilt"]
    end
    
    subgraph "Test Harnesses"
        PyTest["pytest + chromadb.test.pytest_inventory"]
        Hypothesis["Hypothesis State Machines"]
        Tilt["Tilt CI Orchestration"]
    end

    RustOnly --> PyTest
    Integration --> PyTest
    Cluster --> Tilt
    Tilt --> PyTest
```
**Sources:** [chromadb/test/conftest.py:49-104](), [.github/workflows/_python-tests.yml:21-27]()

---

## Property-Based Testing

Property-based tests use Hypothesis state machines to generate random operation sequences (add, update, delete, upsert) and verify that invariants hold true.

### State Machine Architecture
The `EmbeddingStateMachineBase` [chromadb/test/property/test_embeddings.py:155-164]() defines the core logic for testing collection operations. It uses `strategies.recordsets` [chromadb/test/property/strategies.py:555-712]() to generate valid data and `invariants` to verify system state.

| Invariant Function | Role |
|:---|:---|
| `count()` | Verifies `collection.count()` matches expected records [chromadb/test/property/invariants.py:109-116]() |
| `ann_accuracy()` | Verifies KNN recall meets precision thresholds [chromadb/test/property/invariants.py:276-416]() |
| `ids_match()` | Verifies `collection.get()` returns correct IDs [chromadb/test/property/invariants.py:173-181]() |

For details, see [Testing Infrastructure](#9.1).

---

## CI/CD Pipeline

The CI pipeline is orchestrated via GitHub Actions, splitting tests across multiple environments to ensure stability.

### Pipeline Stages
1. **Change Detection**: Determines which tests to run based on file diffs (Rust, Python, Go, or Helm) [.github/workflows/pr.yml:18-121]().
2. **Build**: Compiles Rust bindings using `maturin` [.github/workflows/_python-tests.yml:29-56]() and builds the `chroma` CLI [.github/workflows/_python-tests.yml:57-74]().
3. **Test Sharding**: Python tests are sharded (e.g., `core-1` through `core-6`) to reduce total runtime [chromadb/test/conftest.py:200-201](), [.github/workflows/_python-tests.yml:82-176]().
4. **Integration**: Runs cluster tests using Tilt to spin up a full distributed environment including SysDB, Log Service, and Workers [.github/actions/tilt/action.yaml:1-41]().

```mermaid
graph LR
    subgraph "CI Pipeline: .github/workflows/release-chromadb.yml"
        CheckTag["check-tag"] --> GetVer["get-version"]
        GetVer --> TestLinux["python-tests-linux"]
        GetVer --> TestWin["python-tests-windows"]
        GetVer --> TestRust["rust-tests"]
        GetVer --> TestJS["javascript-client-tests"]
        
        TestLinux & TestWin & TestRust & TestJS --> ReleaseDocker["release-docker"]
        TestLinux & TestWin & TestRust & TestJS --> ReleasePyPI["release-pypi"]
    end
```
**Sources:** [.github/workflows/release-chromadb.yml:13-114](), [.github/workflows/pr.yml:18-121]()

---

## Development Workflows

### Local Rust & Python Development
Developers typically use a combination of `maturin` for Rust bindings and `pytest` for testing. The `maturin-action` is used in CI to build wheels for multiple Python versions [.github/workflows/_python-tests.yml:46-55]().

### Distributed System Development with Tilt
For testing distributed features (multi-tenancy, compaction, etc.), developers use **Tilt**. The Tilt configuration starts a local Kubernetes cluster (minikube) and deploys the full stack, including:
- **SysDB**: gRPC metadata store on port 50051 [.github/actions/tilt/action.yaml:34]().
- **Log Service**: Distributed WAL on port 50054 [.github/actions/tilt/action.yaml:35]().
- **Query Service**: Vector search workers on port 50053 [.github/actions/tilt/action.yaml:36]().

For details, see [Testing Infrastructure](#9.1).

---

## Build and Release

ChromaDB is distributed as a Python package, a JavaScript client, and Docker images.

### Build System
- **Python**: Uses `maturin` to bridge Rust core and Python API [pyproject.toml:40-60]().
- **Docker**: Builds specialized images for each microservice (log-service, query-service, compactor) [.github/actions/tilt-setup-prebuild/docker-bake.hcl:1-76]().

### Release Workflow
Releases are triggered by Git tags. The process includes publishing to PyPI, Test PyPI, and DockerHub [.github/workflows/release-chromadb.yml:81-114](). A specialized "thin client" is also built and published, which contains only the HTTP client logic without the heavy Rust dependencies [.github/workflows/release-chromadb.yml:115-152]().

For details, see [Build System and Dependencies](#9.2) and [Release Process](#9.3).

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/tilt/action.yaml](.github/actions/tilt/action.yaml)
- [.github/workflows/_python-tests.yml](.github/workflows/_python-tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [chromadb/test/conftest.py](chromadb/test/conftest.py)
- [chromadb/test/distributed/test_sanity.py](chromadb/test/distributed/test_sanity.py)
- [chromadb/test/property/invariants.py](chromadb/test/property/invariants.py)
- [chromadb/test/property/strategies.py](chromadb/test/property/strategies.py)
- [chromadb/test/property/test_add.py](chromadb/test/property/test_add.py)
- [chromadb/test/property/test_add_gc.py](chromadb/test/property/test_add_gc.py)
- [chromadb/test/property/test_collections.py](chromadb/test/property/test_collections.py)
- [chromadb/test/property/test_cross_version_persist.py](chromadb/test/property/test_cross_version_persist.py)
- [chromadb/test/property/test_embeddings.py](chromadb/test/property/test_embeddings.py)
- [chromadb/test/property/test_persist.py](chromadb/test/property/test_persist.py)
- [chromadb/test/stress/test_many_collections.py](chromadb/test/stress/test_many_collections.py)
- [chromadb/utils/embedding_functions/schemas/registry.py](chromadb/utils/embedding_functions/schemas/registry.py)
- [chromadb/utils/lru_cache.py](chromadb/utils/lru_cache.py)
- [requirements_dev.txt](requirements_dev.txt)
- [schemas/embedding_functions/README.md](schemas/embedding_functions/README.md)
- [schemas/embedding_functions/amazon_bedrock.json](schemas/embedding_functions/amazon_bedrock.json)
- [schemas/embedding_functions/base_schema.json](schemas/embedding_functions/base_schema.json)
- [schemas/embedding_functions/chroma_langchain.json](schemas/embedding_functions/chroma_langchain.json)
- [schemas/embedding_functions/cohere.json](schemas/embedding_functions/cohere.json)
- [schemas/embedding_functions/default.json](schemas/embedding_functions/default.json)
- [schemas/embedding_functions/google_palm.json](schemas/embedding_functions/google_palm.json)

</details>



## Purpose and Scope

This document describes ChromaDB's testing infrastructure, including property-based testing frameworks, test fixtures, cluster integration tests, cross-version compatibility testing, and CI/CD pipelines. The testing infrastructure validates correctness across multiple deployment modes (embedded, single-node server, distributed cluster) and ensures backward compatibility with previous versions.

---

## Property-Based Testing with Hypothesis

ChromaDB uses [Hypothesis](https://hypothesis.readthedocs.io/) for property-based testing, which automatically generates test cases to find edge cases and validate invariants across a wide range of inputs.

### Testing Presets

Three testing profiles control the depth and duration of property-based tests, configured via the `PROPERTY_TESTING_PRESET` environment variable:

| Preset | Max Examples | Stateful Steps | Use Case |
|--------|-------------|----------------|----------|
| `fast` | 50 | Default | Quick CI checks, local development |
| `normal` | 100 | Default | Standard PR validation |
| `slow` | 500 | 100 | Comprehensive nightly tests |

**Sources:** [chromadb/test/conftest.py:49-97]()

### Hypothesis Configuration

```python
base_hypothesis_settings: dict[str, Any] = {
    "deadline": 90000,
    "suppress_health_check": [
        hypothesis.HealthCheck.data_too_large,
        hypothesis.HealthCheck.large_base_example,
        hypothesis.HealthCheck.function_scoped_fixture,
    ],
    "verbosity": hypothesis.Verbosity.verbose,
}
```

The base profile suppresses health checks that commonly fail due to ChromaDB's large data structures and complex fixtures, while maintaining a 90-second deadline per test case. If `CHROMA_HYPOTHESIS_CI_REPRODUCE_ONLY` is set, shrinking is disabled to speed up CI runs.

**Sources:** [chromadb/test/conftest.py:58-81]()

### Strategy Generation

Hypothesis strategies generate valid test inputs for collections, embeddings, metadata, and documents. These strategies avoid triggering Hypothesis's `Unsatisfiable` error by carefully constructing valid data without excessive filtering.

#### Collection Strategy

```mermaid
graph TB
    CollectionStrategy["Collection Strategy"]
    CollectionStrategy --> Name["collection_name()<br/>Regex-based name generation"]
    CollectionStrategy --> Metadata["collection_metadata<br/>Dict[safe_text, safe_values]"]
    CollectionStrategy --> EmbeddingFn["embedding_function_strategy<br/>hashing_embedding_function"]
    CollectionStrategy --> Schema["schema_strategy<br/>VectorIndexConfig, InvertedIndexes"]
    
    Name --> Validation["Validates against:<br/>- IPv4 regex<br/>- Double periods<br/>- Length constraints"]
    
    Schema --> VectorIdx["VectorIndexConfig<br/>space, hnsw, spann"]
    Schema --> SparseIdx["SparseVectorIndexConfig<br/>embedding_function, bm25"]
```

**Sources:** [chromadb/test/property/strategies.py:192-203](), [chromadb/test/property/strategies.py:309-384](), [chromadb/test/property/strategies.py:407-476]()

#### RecordSet Strategy

The `recordsets()` strategy generates valid combinations of IDs, embeddings, metadata, and documents. RecordSets support multiple formats:
- **User Input Format**: `RecordSet` [chromadb/test/property/strategies.py:89-99]()
- **Normalized Format**: `NormalizedRecordSet` [chromadb/test/property/strategies.py:101-110]()
- **State Machine Format**: `StateMachineRecordSet` [chromadb/test/property/strategies.py:112-121]()

### State Machine Testing

State machines model complex multi-step interactions with collections, automatically exploring different operation sequences to find bugs.

```mermaid
stateDiagram-v2
    [*] --> Initialize: initialize(collection)
    Initialize --> AddEmbeddings: add_embeddings(record_set)
    AddEmbeddings --> AddEmbeddings: add more
    AddEmbeddings --> DeleteByIds: delete_by_ids(ids)
    AddEmbeddings --> UpdateEmbeddings: update_embeddings(record_set)
    AddEmbeddings --> UpsertEmbeddings: upsert_embeddings(record_set)
    
    DeleteByIds --> AddEmbeddings
    UpdateEmbeddings --> AddEmbeddings
    UpsertEmbeddings --> AddEmbeddings
    
    AddEmbeddings --> CheckInvariants: @invariant
    DeleteByIds --> CheckInvariants
    UpdateEmbeddings --> CheckInvariants
    UpsertEmbeddings --> CheckInvariants
    
    CheckInvariants --> count
    CheckInvariants --> ann_accuracy
    CheckInvariants --> fields_match
```

**EmbeddingStateMachine Class Structure:**
The `EmbeddingStateMachineBase` [chromadb/test/property/test_embeddings.py:155]() manages the transition between states and tracks the internal `record_set_state` [chromadb/test/property/test_embeddings.py:177]().

**Sources:** [chromadb/test/property/test_embeddings.py:155-240]()

---

## Distributed Cluster Testing

ChromaDB uses Tilt and Kubernetes to run integration tests against a full distributed environment.

### Cluster Setup and Service Discovery
Cluster tests connect to services exposed via port-forwarding or local cluster IPs. The CI environment uses a Tilt-based setup [ .github/actions/tilt/action.yaml:26-42]().

```mermaid
graph LR
    subgraph "Kubernetes (Tilt)"
        SysDB["svc/sysdb:50051"]
        Log["svc/rust-log-service:50054"]
        Query["svc/query-service:50053"]
        Frontend["svc/rust-frontend-service:8000"]
    end
    
    subgraph "Test Client"
        BasicClient["basic_http_client"]
    end
    
    BasicClient --> Frontend
    Frontend --> SysDB
    Frontend --> Log
    Frontend --> Query
```

**Sources:** [.github/actions/tilt/action.yaml:29-41](), [chromadb/test/conftest.py:160-165]()

### Sanity and Integration Tests
Distributed tests, such as `test_add` [chromadb/test/distributed/test_sanity.py:22](), validate that data written to the cluster is correctly indexed and searchable. These tests often use `wait_for_version_increase` [chromadb/test/distributed/test_sanity.py:88]() to account for the asynchronous nature of compaction in a distributed system.

**Sources:** [chromadb/test/distributed/test_sanity.py:20-105]()

---

## Cross-Version Compatibility Testing

ChromaDB maintains backward compatibility through cross-version persistence tests. These tests write data with an old version, then read it back with the current version.

### Version Discovery and Installation
The system fetches versions from PyPI [chromadb/test/property/test_cross_version_persist.py:44-58]() and installs them into isolated directories.

### Multiprocessing Isolation
To avoid library version conflicts (e.g., different `pydantic` or `numpy` versions), tests use a "spawn" multiprocessing context [chromadb/test/property/test_cross_version_persist.py:279-295]().

```mermaid
sequenceDiagram
    participant Main as Main Test Process
    participant Sub as Old Version Subprocess
    participant Disk as SQLite/HNSW Storage
    
    Main->>Sub: Start(old_version, settings)
    Sub->>Sub: switch_to_version(old_version)
    Sub->>Disk: Write data (Collection + Embeddings)
    Sub->>Main: Signal Success
    Main->>Main: Load Current Version
    Main->>Disk: Read and Verify Invariants
```

**Sources:** [chromadb/test/property/test_cross_version_persist.py:179-220](), [chromadb/test/utils/cross_version.py:1-71]()

---

## Invariants and Correctness Checks

Invariants are predicates that must hold true at all times. The `chromadb.test.property.invariants` module defines these checks.

| Invariant | Description |
|-----------|-------------|
| `count` | `collection.count()` must match the number of records sent. [chromadb/test/property/invariants.py:109]() |
| `ann_accuracy` | Recall of ANN search against brute-force exact distances must be >= 0.95. [chromadb/test/property/invariants.py:276]() |
| `ids_match` | The set of IDs retrieved must match the set of IDs added. [chromadb/test/property/invariants.py:173]() |
| `metadatas_match` | Metadata fields must be preserved exactly. [chromadb/test/property/invariants.py:184]() |

**Sources:** [chromadb/test/property/invariants.py:109-443]()

---

## CI Pipeline Configuration

The CI pipeline is defined in `.github/workflows/_python-tests.yml` and shards tests across multiple runners to minimize execution time.

### Job Sharding
The `test-rust-bindings` job shards core tests and property tests:
- **Core Shards**: 6 shards for standard functional tests [.github/workflows/_python-tests.yml:90-136]()
- **Property Shards**: 4 shards for Hypothesis state machine tests [.github/workflows/_python-tests.yml:137-164]()
- **Cross-Version Shards**: 3 shards for compatibility tests [.github/workflows/_python-tests.yml:165-176]()

### Environment Controls
- `CHROMA_HYPOTHESIS_CI_REPRODUCE_ONLY`: When set to "1", prevents Hypothesis from attempting to shrink examples, reducing CI noise [.github/workflows/_python-tests.yml:23]().
- `CHROMA_TEST_INVENTORY_RUNNER`: Specifies the runner type (e.g., `blacksmith-8vcpu-ubuntu-2404`) [.github/workflows/_python-tests.yml:26]().

**Sources:** [.github/workflows/_python-tests.yml:1-200]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build_service_images/action.yaml](.github/actions/build_service_images/action.yaml)
- [.github/actions/go/action.yaml](.github/actions/go/action.yaml)
- [.github/actions/python/action.yaml](.github/actions/python/action.yaml)
- [.github/actions/rust/action.yaml](.github/actions/rust/action.yaml)
- [.github/actions/rust/setup-rust.sh](.github/actions/rust/setup-rust.sh)
- [.github/actions/tilt-setup-prebuild/action.yaml](.github/actions/tilt-setup-prebuild/action.yaml)
- [.github/actions/tilt-setup-prebuild/docker-bake.hcl](.github/actions/tilt-setup-prebuild/docker-bake.hcl)
- [.github/workflows/_build_js_bindings.yml](.github/workflows/_build_js_bindings.yml)
- [.github/workflows/_build_release_pypi.yml](.github/workflows/_build_release_pypi.yml)
- [.github/workflows/_build_release_service_images.yml](.github/workflows/_build_release_service_images.yml)
- [.github/workflows/release-cli.yml](.github/workflows/release-cli.yml)
- [chromadb/config.py](chromadb/config.py)
- [chromadb/test/test_chroma.py](chromadb/test/test_chroma.py)
- [clients/python/pyproject.toml](clients/python/pyproject.toml)
- [clients/python/requirements.txt](clients/python/requirements.txt)
- [clients/python/requirements_dev.txt](clients/python/requirements_dev.txt)
- [docker-bake.hcl](docker-bake.hcl)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes ChromaDB's build system architecture, dependency management, and package structure across Python, Rust, and JavaScript components. It covers the build configuration files, dependency specifications, version management, and the integration of Rust native code with Python bindings.

For information about deployment configurations and how these packages are used, see [Configuration System](#8.1). For release workflows and publishing to package managers, see [Release Process](#9.3).

---

## Package Structure Overview

ChromaDB uses a multi-package architecture to support different deployment modes and dependency requirements:

### Python Packages

| Package | Purpose | Dependencies | Build System |
|---------|---------|--------------|--------------|
| `chromadb` | Full-featured package with embedded mode support | All dependencies bundled | maturin + setuptools_scm |
| `chromadb-client` | Thin HTTP-only client | Minimal dependencies (httpx, numpy, pydantic) | setuptools + setuptools_scm |

The split allows users to install a lightweight client for HTTP-only usage without pulling in heavier dependencies like ONNX runtime, tokenizers, or Rust bindings.

### JavaScript Packages

| Package | Purpose | Location |
|---------|---------|----------|
| `@chroma-core/chromadb` | Full package with bundled dependencies | `clients/js/packages/chromadb/` |
| `@chroma-core/chromadb-client` | Package with peer dependencies | `clients/js/packages/chromadb-client/` |

The JavaScript monorepo uses `pnpm` workspaces to manage these packages with shared tooling.

### Docker Images

ChromaDB provides a unified Docker image containing all backend services (SysDB, Log Service, Worker, etc.) compiled from the Rust workspace.

```mermaid
graph TB
    subgraph "Python Packages"
        ChromaDB["chromadb<br/>Full Package"]
        ChromaDBClient["chromadb-client<br/>Thin Client"]
    end
    
    subgraph "JavaScript Packages"
        JSFull["@chroma-core/chromadb"]
        JSClient["@chroma-core/chromadb-client"]
    end
    
    subgraph "Build Backends"
        Maturin["maturin<br/>Python-Rust Bridge"]
        Setuptools["setuptools<br/>Pure Python"]
        PNPM["pnpm<br/>Monorepo Manager"]
        Chef["cargo-chef<br/>Docker Layer Caching"]
    end
    
    ChromaDB --> Maturin
    ChromaDBClient --> Setuptools
    JSFull --> PNPM
    JSClient --> PNPM
    
    subgraph "Docker Images"
        ChromaImg["chromadb/chroma<br/>(Rust Binaries)"]
    end
    
    ChromaImg --> Chef
```

**Sources:** [pyproject.toml:1-60](), [clients/python/pyproject.toml:1-55]()

---

## Python Build Configuration

### Main Package (chromadb)

The primary `chromadb` package is configured in `pyproject.toml` with a hybrid build system using both maturin and setuptools.

#### Build Backend Declaration

```toml
[build-system]
requires = ["setuptools>=61.0", "setuptools_scm[toml]>=6.2", "maturin>=1.0,<2.0"]
build-backend = "maturin"
```

The build system specifies **maturin** as the backend, which enables building Python extensions written in Rust.
**Sources:** [pyproject.toml:40-43]()

#### Maturin Configuration

The maturin-specific configuration tells the build system how to integrate Rust code:

```toml
[tool.maturin]
strip = true
features = ["pyo3/extension-module"]
manifest-path = "rust/python_bindings/Cargo.toml"
python-packages = ["chromadb"]
include = ["chromadb/proto/**/*.py", "schemas/**/*"]
```

The `manifest-path` points to the Rust crate that gets compiled into a native Python extension module. This enables the `chromadb.api.rust.RustBindingsAPI` implementation.
**Sources:** [pyproject.toml:55-60]()

#### Version Management

Version numbers are automatically derived from git tags using `setuptools_scm`:

```toml
[tool.setuptools_scm]
local_scheme = "no-local-version"
tag_regex = '^(?P<version>[0-9]+\.[0-9]+\.[0-9]+)$'
```

**Sources:** [pyproject.toml:44-47]()

#### Python Dependencies

The `chromadb` package declares its dependencies in `pyproject.toml` under the `[project]` section. Key dependencies include `pydantic`, `uvicorn`, `numpy`, `onnxruntime`, `opentelemetry`, `tokenizers`, `grpcio`, `bcrypt`, `typer`, `kubernetes`, `tenacity`, `PyYAML`, `mmh3`, `orjson`, `httpx`, `rich`, and `jsonschema`. Optional development dependencies include `chroma-hnswlib`, `fastapi`, and `opentelemetry-instrumentation-fastapi`.

```toml
[project]
name = "chromadb"
dynamic = ["version"]
# ...
dependencies = [
    'build >= 1.0.3', 'pydantic >= 2.0', 'pydantic-settings >= 2.0', 'pybase64>=1.4.1',
    'uvicorn[standard] >= 0.18.3', 'numpy >= 1.22.5', 'typing_extensions >= 4.5.0',
    'onnxruntime >= 1.14.1', 'opentelemetry-api>=1.2.0', 'opentelemetry-exporter-otlp-proto-grpc>=1.2.0',
    'opentelemetry-sdk>=1.2.0', 'tokenizers >= 0.13.2', 'pypika >= 0.48.9', 'tqdm >= 4.65.0',
    'overrides >= 7.3.1', 'importlib-resources', 'graphlib_backport >= 1.0.3; python_version < "3.9"',
    'grpcio >= 1.58.0', 'bcrypt >= 4.0.1', 'typer >= 0.9.0', 'kubernetes>=28.1.0',
    'tenacity>=8.2.3', 'PyYAML>=6.0.0', 'mmh3>=4.0.1', 'orjson>=3.9.12', 'httpx>=0.27.0',
    'rich>=10.11.0', 'jsonschema>=4.19.0'
]

[project.optional-dependencies]
dev = ['chroma-hnswlib==0.7.6', 'fastapi>=0.115.9', 'opentelemetry-instrumentation-fastapi>=0.41b0']
```
**Sources:** [pyproject.toml:2-14]()

### Thin Client Package (chromadb-client)

The thin client is built via a specialized script `build_python_thin_client.sh`. It excludes heavy dependencies like `onnxruntime`, `tokenizers`, and `chroma-hnswlib`. Its `pyproject.toml` defines a more minimal set of dependencies.

```toml
[project]
name = "chromadb-client"
dynamic = ["version"]
# ...
dependencies = [
  'numpy >= 1.22.5',
  'opentelemetry-api>=1.2.0',
  'opentelemetry-exporter-otlp-proto-grpc>=1.2.0',
  'opentelemetry-sdk>=1.2.0',
  'overrides >= 7.3.1',
  'pydantic>=2.0',
  'pydantic-settings >= 2.0',
  'typing_extensions >= 4.5.0',
  'tenacity>=8.2.3',
  'PyYAML>=6.0.0',
  'orjson>=3.9.12',
  'httpx>=0.27.0',
  'jsonschema>=4.19.0',
  'pybase64>=1.4.1',
]
```
**Sources:** [clients/python/pyproject.toml:2-31]()

### Python Environment Setup

The `.github/actions/python/action.yaml` workflow defines how Python environments are set up in CI. This includes:
- Installing `uv` for dependency management.
- Setting up Python 3.9 for protobuf generation.
- Installing `grpcio` and `grpcio-tools` to generate Python protobuf files from `idl/`.
- Uninstalling protobuf tools after generation to avoid conflicts.
- Setting up the target Python version (e.g., 3.9).
- Installing dependencies from `requirements.txt` and `requirements_dev.txt` using `uv pip install --system`.
- Installing `protoc` (protobuf compiler) for Linux and Windows.
- Upgrading SQLite on Windows to work around older stdlib versions.

```mermaid
graph TD
    A[Start Python Setup] --> B{Install uv}
    B --> C{Setup Python 3.9 for Protos}
    C --> D{Install grpcio/grpcio-tools}
    D --> E[Generate Proto Files]
    E --> F{Uninstall grpcio/grpcio-tools}
    F --> G{Setup Target Python Version}
    G --> H{Install Dependencies (requirements.txt, requirements_dev.txt)}
    H --> I{Install protoc}
    I --> J{Upgrade SQLite (Windows only)}
    J --> K[End Python Setup]
```
**Sources:** [.github/actions/python/action.yaml:1-66]()

---

## Rust Docker Build System

ChromaDB uses a multi-stage `Dockerfile` optimized for Rust build times using `cargo-chef`.

### cargo-chef Optimization

To avoid redundant compilation of dependencies, the build is split into stages:
1.  **chef**: Installs `cargo-chef` and `protoc`.
2.  **planner**: Generates a `recipe.json` containing the dependency graph.
3.  **builder**: "Cooks" the dependencies into a durable image layer.

### Build Arguments and Features

The build supports several optimization flags:
-   `RELEASE_MODE`: Enables `--release` builds.
-   `ENABLE_AVX512`: Injects CXXFLAGS and RUSTFLAGS for AVX512 vector instruction support.
-   `ADDRESS_SANITIZER`: Switches to Rust nightly and adds `-Z sanitizer=address` for memory debugging.

### Compiled Binaries

The builder stage produces several binaries shipped in the final image. The `docker-bake.hcl` file defines the various Docker image targets for Rust services. Each target specifies the `Dockerfile` (`rust/Dockerfile`), the specific Rust binary `target`, and any `args` (e.g., `LOG_SERVICE_CARGO_FEATURES`).

```hcl
target "rust-log-service" {
  dockerfile = "rust/Dockerfile"
  target = "log_service"
  args = {
    LOG_SERVICE_CARGO_FEATURES = "faults"
  }
  tags = [ "rust-log-service:ci" ]
}

target "rust-sysdb-service" {
  dockerfile = "rust/Dockerfile"
  target = "sysdb_service"
  args = {
    LOG_SERVICE_CARGO_FEATURES = "faults"
  }
  tags = [ "rust-sysdb-service:ci" ]
}
# ... other targets
```
The `group "default"` combines all these individual service targets.

```hcl
group "default" {
  targets = [
    "rust-log-service",
    "rust-sysdb-service",
    "sysdb",
    "sysdb-migration",
    "rust-sysdb-migration",
    "rust-frontend-service",
    "query-service",
    "compactor-service",
    "garbage-collector",
    "load-service",
    "work-queue-service",
    "fn-consumer"
  ]
}
```
**Sources:** [.github/actions/tilt-setup-prebuild/docker-bake.hcl:10-127]()

### Rust Environment Setup

The `.github/actions/rust/action.yaml` workflow sets up the Rust toolchain in CI. This includes:
- Installing the specified Rust `toolchain` (default: `stable`).
- Installing `protoc`.
- Caching Rust build artifacts using `Swatinem/rust-cache`.
- Installing `cargo-nextest` for test execution.

```mermaid
graph TD
    A[Start Rust Setup] --> B{Set up Rust toolchain}
    B --> C{Install Protoc}
    C --> D{Set up cache (Swatinem/rust-cache)}
    D --> E{Setup Nextest}
    E --> F[End Rust Setup]
```
**Sources:** [.github/actions/rust/action.yaml:1-43]()

---

## JavaScript Build System

The JavaScript client uses `pnpm` workspaces to manage the monorepo located in `clients/js/`.

### Package Scoping

During release, packages are dynamically updated to use the `@chroma-core` organization scope for GitHub Packages:

```bash
# Update package.json with organization scope
ORG_NAME="@chroma-core"
PACKAGE_NAME=$(jq -r '.name' $CHROMADB_PKG)
jq --arg org "$ORG_NAME" --arg name "$PACKAGE_NAME" '.name = "\($org)/\($name)"' $CHROMADB_PKG
```

**Sources:** [.github/workflows/release-dev-javascript-client.yml:90-102]()

### Release Tags

The JS build system supports three release channels:
1.  **Release**: Triggered by `js_release_X.Y.Z` tags.
2.  **Alpha**: Triggered by `js_release_alpha_X.Y.Z` tags.
3.  **Dev**: Triggered on every push to `main`, generating versions like `BASE.PATCH-dev.SHORT_SHA-RUN_ID`.

### JS Bindings Build

The `.github/workflows/_build_js_bindings.yml` workflow handles building the JavaScript bindings for different platforms (macOS, Windows, Linux). This involves:
- Installing `pnpm` and `node`.
- Setting up Rust with specific targets (e.g., `x86_64-apple-darwin`, `aarch64-apple-darwin`).
- Caching cargo dependencies.
- Installing JS dependencies via `pnpm install`.
- Building the bindings for each target using `pnpm build --target <target>`.
- Uploading the resulting `.node` files as artifacts.
- For Linux ARM64 cross-compilation, specific linker and compiler environment variables are set (`CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER`, `CC_aarch64_unknown_linux_gnu`, `CXX_aarch64_unknown_linux_gnu`) and `RUSTFLAGS="--cfg no_asm"` is used to avoid assembly issues.

```mermaid
graph TD
    A[Start JS Bindings Build] --> B{Install pnpm & Node}
    B --> C{Setup Rust (with targets)}
    C --> D{Cache Cargo}
    D --> E{Install JS Dependencies}
    E --> F{Build ARM64 (macOS/Linux)}
    E --> G{Build x86_64 (macOS/Windows/Linux)}
    F --> H[Upload ARM64 Artifact]
    G --> I[Upload x86_64 Artifact]
    H & I --> J[End JS Bindings Build]
```
**Sources:** [.github/workflows/_build_js_bindings.yml:1-183]()

---

## CI/CD and Testing Infrastructure

ChromaDB uses a complex CI pipeline to ensure cross-platform compatibility and system integrity.

### Test Execution with Nextest

Rust tests are orchestrated using `cargo-nextest` with custom profiles defined in `.config/nextest.toml`.

| Profile | Filter / Purpose | Threads |
|---------|------------------|---------|
| `default` | Excludes integration and long-running tests | Default |
| `ci_k8s_integration` | Tests requiring a Tilt/K8s cluster | 1 (against-tilt) |
| `ci_k8s_integration_tilt_parallel` | Tests for `wal3` and `s3heap` | 16 (parallel) |
| `storage_gcs` | GCS-backed storage tests | Default |

**Sources:** [.config/nextest.toml:1-59](), [.github/workflows/_rust-tests.yml:35-38]()

### Change Detection

The `pr.yml` workflow uses `dorny/paths-filter` to determine which test suites to run based on modified files. For example, changes to `rust/**` or `idl/**` trigger both Rust and Python tests (due to bindings).

```mermaid
graph LR
    subgraph "Change Detection (pr.yml)"
        Diff["Git Diff"]
        Filter["paths-filter"]
        
        Filter -- "rust/" --> RunRust["Rust Tests"]
        Filter -- "rust/" --> RunPython["Python Tests (Bindings)"]
        Filter -- "clients/js/" --> RunJS["JS Tests"]
        Filter -- "go/" --> RunGo["Go Tests"]
        Filter -- "k8s/" --> RunHelm["Helm Checks"]
    end
```

**Sources:** [.github/workflows/pr.yml:32-99]()

### Release Pipeline

The release workflow `release-cli.yml` coordinates the publication of all artifacts after running comprehensive cross-platform tests.

```mermaid
sequenceDiagram
    participant Tag as Git Tag
    participant CI as GitHub Actions
    participant PyPI as PyPI
    participant DH as DockerHub
    participant GH as GitHub Releases

    Tag->>CI: Push tag X.Y.Z
    CI->>CI: Get Version (setuptools_scm)
    CI->>CI: Run Linux/Windows Python Tests
    CI->>CI: Run Rust & Go Tests
    CI->>CI: Run JS Client Tests
    
    par Publish Artifacts
        CI->>PyPI: release-pypi (Maturin Wheels)
        CI->>PyPI: release-thin-pypi (Source Dist)
        CI->>DH: release-docker (Multi-arch)
    end
    
    CI->>GH: Make GitHub Release (Attach Wheels)
```

**Sources:** [.github/workflows/release-cli.yml:1-154](), [.github/workflows/_build_release_pypi.yml:119-141]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [.github/actions/go/action.yaml](.github/actions/go/action.yaml)
- [.github/actions/python/action.yaml](.github/actions/python/action.yaml)
- [.github/actions/rust/action.yaml](.github/actions/rust/action.yaml)
- [.github/actions/rust/setup-rust.sh](.github/actions/rust/setup-rust.sh)
- [.github/workflows/_build_js_bindings.yml](.github/workflows/_build_js_bindings.yml)
- [.github/workflows/_build_release_pypi.yml](.github/workflows/_build_release_pypi.yml)
- [.github/workflows/_deploy.yml](.github/workflows/_deploy.yml)
- [.github/workflows/_go-tests.yml](.github/workflows/_go-tests.yml)
- [.github/workflows/_rust-tests.yml](.github/workflows/_rust-tests.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/release-chromadb.yml](.github/workflows/release-chromadb.yml)
- [.github/workflows/release-cli.yml](.github/workflows/release-cli.yml)
- [.github/workflows/release-dev-javascript-client.yml](.github/workflows/release-dev-javascript-client.yml)
- [.github/workflows/release-helm-chart.yml](.github/workflows/release-helm-chart.yml)
- [.github/workflows/release-javascript-client.yml](.github/workflows/release-javascript-client.yml)
- [RELEASE_PROCESS.md](RELEASE_PROCESS.md)
- [k8s/distributed-chroma/artifacthub-repo.yml](k8s/distributed-chroma/artifacthub-repo.yml)

</details>



## Purpose and Scope

This document describes the release workflow for publishing ChromaDB artifacts across multiple distribution channels: PyPI (Python packages), NPM (JavaScript packages), Docker Hub, and GitHub Container Registry (GHCR). The process covers version management, automated CI/CD pipelines, and the multi-platform build strategy for Rust-based components.

For information about the build system and dependency management, see [Build System and Dependencies](#9.2). For deployment configurations, see [Deployment](#8).

---

## Release Workflow Overview

The ChromaDB release process is centered around Git tags and GitHub Actions. There are two primary release tracks: the main ChromaDB server/Python client release and the JavaScript client release.

### Core Release Lifecycle
The core release (Python/Docker) is triggered by pushing a semantic version tag (e.g., `0.5.0`).

```mermaid
flowchart TB
    subgraph "Trigger Phase"
        Tag["Push Git Tag<br/>[0-9]+.[0-9]+.[0-9]+"]
        Main["Push to main branch"]
    end
    
    subgraph "Verification Phase"
        PythonTests["Python Tests<br/>(Linux/Windows)"]
        JSTests["JS Client Tests"]
        RustTests["Rust Tests<br/>(Nextest)"]
        GoTests["Go Tests"]
    end
    
    subgraph "Publishing Phase"
        Docker["Publish to DockerHub/GHCR<br/>(_build_release_container.yml)"]
        PyPI["Publish to PyPI<br/>(_build_release_pypi.yml)"]
        ThinPyPI["Publish thin-client<br/>(release-thin-pypi)"]
        GHRelease["Create GitHub Release<br/>(release-github)"]
    end
    
    Tag --> PythonTests & JSTests & RustTests & GoTests
    PythonTests & JSTests & RustTests & GoTests --> Docker & PyPI & ThinPyPI
    Docker & PyPI & ThinPyPI --> GHRelease
```

**Sources:** [.github/workflows/release-chromadb.yml:1-112](), [.github/workflows/pr.yml:1-121]()

---

## Versioning Strategy

ChromaDB utilizes `setuptools_scm` to derive version numbers dynamically from Git metadata. This ensures that the version string is always synchronized with the Git state without requiring manual updates to `pyproject.toml`.

### Python Versioning
The version is resolved in the CI pipeline using `python -m setuptools_scm`. For releases, the tag must match the pattern `^[0-9]+\.[0-9]+\.[0-9]+$`.

- **Release Version**: Derived directly from the tag.
- **Dev Version**: If on `main` without a tag, a development version (e.g., `0.5.1.dev...`) is generated for internal testing or staging deployments.

**Sources:** [.github/workflows/release-chromadb.yml:19-47](), [.github/workflows/_build_release_pypi.yml:45-62]()

### JavaScript Versioning
The JS client uses a manual version bump in `package.json` files within the `clients/js/packages/` directory.
- **Dev Releases**: Triggered on every push to `main`. Versions are updated with a `dev.[short-sha]-[run-id]` suffix using `jq`.
- **Production Releases**: Triggered by tags matching `js_release_[0-9]+\.[0-9]+\.[0-9]+`.

**Sources:** [.github/workflows/release-dev-javascript-client.yml:63-88](), [.github/workflows/release-javascript-client.yml:1-48]()

---

## Python Distribution (PyPI)

ChromaDB publishes two distinct packages to PyPI:
1. `chromadb`: The full package containing the server, the Python client, and the Rust-compiled binary components.
2. `chromadb-client`: A "thin" client containing only the HTTP communication layer, excluding the heavy Rust-based local index and server dependencies.

### Multi-Platform Wheel Building
The full `chromadb` package uses `maturin` to compile Rust bindings for multiple targets.

| Platform | Architecture | Runner |
|---|---|---|
| Linux | x86_64, aarch64 | blacksmith-4vcpu-ubuntu-2404 |
| Windows | x64, aarch64 | 8core-32gb-windows-latest |
| macOS | x86_64, aarch64 | macos-14 |

**Sources:** [.github/workflows/_build_release_pypi.yml:63-142]()

### Build and Publish Flow
The `_build_release_pypi.yml` workflow handles the compilation and distribution.

```mermaid
flowchart LR
    Checkout["Checkout Repo"]
    RustSetup["Setup Rust<br/>(.github/actions/rust)"]
    Maturin["Maturin Action<br/>(Build Wheels/Sdist)"]
    Attest["Attest Build<br/>Provenance"]
    PyPI["Publish to PyPI<br/>(MATURIN_PYPI_TOKEN)"]

    Checkout --> RustSetup --> Maturin --> Attest --> PyPI
```

**Sources:** [.github/workflows/_build_release_pypi.yml:78-212](), [.github/actions/rust/action.yaml:1-43]()

---

## Container Distribution (Docker)

Docker images are built and pushed to both **Docker Hub** and **GitHub Container Registry (GHCR)**.

### Release Image Tags
- `latest`: Points to the most recent stable release tag.
- `[VERSION]`: Points to the specific semantic version (e.g., `0.5.0`).
- `development`: Pushed on every merge to `main` for testing.

The container build process is handled by the `_build_release_container.yml` reusable workflow, which is called after all tests (Python, Rust, Go, JS) pass.

**Sources:** [.github/workflows/release-chromadb.yml:81-97](), [.github/workflows/release-chromadb.yml:190-211]()

---

## JavaScript Client Distribution (NPM)

The JS client release process manages packages in the `clients/js/` monorepo using `pnpm`.

### Release Channels
1. **GitHub Packages (GHCR)**: Used for `@chroma-core` scoped dev releases on every push to `main`.
2. **NPM Registry**: Used for official production releases via `js_release_*` tags.

### Release Implementation
The workflow updates the `package.json` for both `chromadb` and `chromadb-client` packages. For GitHub Packages, it injects the `@chroma-core` organization scope.

```mermaid
flowchart TD
    subgraph "JS Release Job"
        PnpmInstall["pnpm install<br/>--no-frozen-lockfile"]
        PnpmBuild["pnpm build"]
        ScopeUpdate["Update Org Scope<br/>(if GHCR)"]
        PnpmPublish["pnpm publish -r"]
    end

    PnpmInstall --> PnpmBuild --> ScopeUpdate --> PnpmPublish
```

**Sources:** [.github/workflows/release-javascript-client.yml:67-92](), [.github/workflows/release-dev-javascript-client.yml:39-106]()

---

## Helm Chart Release

The Helm chart for distributed Chroma is released independently when changes are detected in `k8s/distributed-chroma/Chart.yaml`.

### Automated Version Detection
The workflow compares the `version` field in `Chart.yaml` between `HEAD` and `HEAD^`. If changed, it triggers a publish.

### Chart Registries
- **Amazon ECR**: Published to the OCI registry at `oci://[ACCOUNT].dkr.ecr.us-east-1.amazonaws.com/charts`.
- **GHCR**: Published to `oci://ghcr.io/chroma-core/helm-charts`.

**Sources:** [.github/workflows/release-helm-chart.yml:15-75](), [.github/workflows/pr.yml:123-181]()

---

## Release Artifacts and Provenance

Every official release generates a GitHub Release containing:
1. **Source Code**: `.zip` and `.tar.gz`.
2. **Python Wheels**: Pre-compiled binaries for all supported platforms.
3. **Build Date and Git Ref**: Metadata for traceability.
4. **Attestations**: Build provenance is generated using `actions/attest-build-provenance` to ensure artifact integrity.

**Sources:** [.github/workflows/release-chromadb.yml:175-189](), [.github/workflows/_build_release_pypi.yml:203-207]()

---

# Page: Embedding Functions

# Embedding Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/api/collection_configuration.py](chromadb/api/collection_configuration.py)
- [chromadb/api/models/CollectionCommon.py](chromadb/api/models/CollectionCommon.py)
- [chromadb/base_types.py](chromadb/base_types.py)
- [chromadb/test/configurations/test_collection_configuration.py](chromadb/test/configurations/test_collection_configuration.py)
- [chromadb/test/ef/test_ef.py](chromadb/test/ef/test_ef.py)
- [chromadb/test/server/test_fastapi_security.py](chromadb/test/server/test_fastapi_security.py)
- [chromadb/test/utils/test_embedding_function_config_validation.py](chromadb/test/utils/test_embedding_function_config_validation.py)
- [chromadb/utils/embedding_functions/__init__.py](chromadb/utils/embedding_functions/__init__.py)
- [chromadb/utils/embedding_functions/bm25_embedding_function.py](chromadb/utils/embedding_functions/bm25_embedding_function.py)
- [chromadb/utils/embedding_functions/cohere_embedding_function.py](chromadb/utils/embedding_functions/cohere_embedding_function.py)
- [chromadb/utils/embedding_functions/config_validation.py](chromadb/utils/embedding_functions/config_validation.py)
- [chromadb/utils/embedding_functions/fastembed_sparse_embedding_function.py](chromadb/utils/embedding_functions/fastembed_sparse_embedding_function.py)
- [chromadb/utils/embedding_functions/google_embedding_function.py](chromadb/utils/embedding_functions/google_embedding_function.py)
- [chromadb/utils/embedding_functions/huggingface_embedding_function.py](chromadb/utils/embedding_functions/huggingface_embedding_function.py)
- [chromadb/utils/embedding_functions/huggingface_sparse_embedding_function.py](chromadb/utils/embedding_functions/huggingface_sparse_embedding_function.py)
- [chromadb/utils/embedding_functions/instructor_embedding_function.py](chromadb/utils/embedding_functions/instructor_embedding_function.py)
- [chromadb/utils/embedding_functions/jina_embedding_function.py](chromadb/utils/embedding_functions/jina_embedding_function.py)
- [chromadb/utils/embedding_functions/ollama_embedding_function.py](chromadb/utils/embedding_functions/ollama_embedding_function.py)
- [chromadb/utils/embedding_functions/onnx_mini_lm_l6_v2.py](chromadb/utils/embedding_functions/onnx_mini_lm_l6_v2.py)
- [chromadb/utils/embedding_functions/open_clip_embedding_function.py](chromadb/utils/embedding_functions/open_clip_embedding_function.py)
- [chromadb/utils/embedding_functions/openai_embedding_function.py](chromadb/utils/embedding_functions/openai_embedding_function.py)
- [chromadb/utils/embedding_functions/roboflow_embedding_function.py](chromadb/utils/embedding_functions/roboflow_embedding_function.py)
- [chromadb/utils/embedding_functions/sentence_transformer_embedding_function.py](chromadb/utils/embedding_functions/sentence_transformer_embedding_function.py)
- [chromadb/utils/embedding_functions/text2vec_embedding_function.py](chromadb/utils/embedding_functions/text2vec_embedding_function.py)
- [chromadb/utils/sparse_embedding_utils.py](chromadb/utils/sparse_embedding_utils.py)

</details>



Embedding functions are the core component responsible for transforming natural language (documents), images, or other data types into numerical vectors (embeddings). ChromaDB abstracts this process through the `EmbeddingFunction` protocol, allowing users to seamlessly integrate various providers or define custom logic.

### Embedding Function Architecture

The system distinguishes between **Dense** and **Sparse** embedding functions. Dense functions produce standard fixed-length vectors, while Sparse functions produce high-dimensional vectors where most values are zero, often used for traditional keyword-based search or hybrid retrieval.

#### Logic to Code Mapping
The following diagram bridges the high-level embedding concepts to their specific implementations in the `chromadb` codebase.

**Embedding Function Hierarchy**
```mermaid
graph TD
    subgraph "Python API Space"
        EF_PROTOCOL["EmbeddingFunction Protocol"]
        SEF_PROTOCOL["SparseEmbeddingFunction Protocol"]
    end

    subgraph "Core Implementation"
        EF_IMPL["chromadb.utils.embedding_functions"]
        REGISTRY["known_embedding_functions"]
        SPARSE_REGISTRY["sparse_known_embedding_functions"]
    end

    subgraph "Data Entities"
        DENSE_VEC["Vector (NDArray)"]
        SPARSE_VEC["SparseVector (indices, values)"]
    end

    EF_PROTOCOL --> EF_IMPL
    SEF_PROTOCOL --> EF_IMPL
    EF_IMPL --> REGISTRY
    EF_IMPL --> SPARSE_REGISTRY
    REGISTRY --> DENSE_VEC
    SPARSE_REGISTRY --> SPARSE_VEC
```
**Sources:** [chromadb/api/types.py:3-6](), [chromadb/utils/embedding_functions/__init__.py:147-185](), [chromadb/base_types.py:12-30]()

---

### Built-in Embedding Providers
ChromaDB includes a wide array of built-in integrations for popular embedding services and local models. These are managed via the `known_embedding_functions` registry [chromadb/utils/embedding_functions/__init__.py:147-177]().

*   **Cloud Providers**: OpenAI, Google (Gemini/Palm), Cohere, Mistral, VoyageAI, and Amazon Bedrock.
*   **Local Models**: ONNX (Default), SentenceTransformers, and Ollama.
*   **Multimodal**: OpenCLIP and Cohere (supporting both text and images).

For a complete list of supported providers and their configuration parameters, see **[Built-in Embedding Function Providers](#10.1)**.

**Sources:** [chromadb/utils/embedding_functions/__init__.py:11-100](), [chromadb/utils/embedding_functions/openai_embedding_function.py:9-22](), [chromadb/utils/embedding_functions/cohere_embedding_function.py:19-59]()

---

### Sparse and Hybrid Embeddings
In addition to dense vectors, Chroma supports sparse embeddings, which are represented by the `SparseVector` class containing parallel arrays of `indices` and `values` [chromadb/base_types.py:12-30](). These are typically generated by algorithms like BM25 or learned sparse models like SPLADE.

Sparse embeddings enable:
*   **Keyword-based search**: Using traditional information retrieval techniques.
*   **Hybrid search**: Combining dense semantic similarity with sparse keyword matching for improved accuracy.

For details on implementing and using sparse functions, see **[Sparse and Hybrid Embedding Functions](#10.2)**.

**Sources:** [chromadb/base_types.py:86-99](), [chromadb/utils/embedding_functions/__init__.py:179-185]()

---

### Configuration and Validation
Embedding functions are integrated into the `Collection` configuration. When a collection is created, the embedding function's name and its initialization parameters are serialized into JSON [chromadb/api/collection_configuration.py:122-181]().

**Validation Flow**
```mermaid
graph LR
    subgraph "Collection Setup"
        INIT["CollectionCommon.__init__"]
        VAL_EF["validate_embedding_function"]
    end

    subgraph "Persistence"
        TO_JSON["collection_configuration_to_json"]
        SAFE_VAL["validate_embedding_function_config_is_safe"]
    end

    INIT --> VAL_EF
    VAL_EF --> TO_JSON
    TO_JSON --> SAFE_VAL
```

*   **Protocol Validation**: `validate_embedding_function` ensures the provided object implements the `__call__` method correctly [chromadb/api/models/CollectionCommon.py:137-140]().
*   **Safety Checks**: `validate_embedding_function_config_is_safe` prevents the execution of unsafe code or unauthorized parameters during deserialization [chromadb/utils/embedding_functions/config_validation.py:7-9]().
*   **Schema Enforcement**: Providers like `OpenAIEmbeddingFunction` use JSON schemas to validate their input configurations [chromadb/utils/embedding_functions/openai_embedding_function.py:150-165]().

**Sources:** [chromadb/api/models/CollectionCommon.py:122-141](), [chromadb/api/collection_configuration.py:59-115](), [chromadb/utils/embedding_functions/config_validation.py:1-15]()

---

### Custom Embedding Functions
Users can define custom embedding functions by inheriting from `EmbeddingFunction` and implementing the `__call__` method. To enable persistence and reconstruction across client sessions, custom functions should be decorated with `@register_embedding_function` and implement `get_config()` and `build_from_config()` [chromadb/test/ef/test_ef.py:89-111]().

**Sources:** [chromadb/test/ef/test_ef.py:89-111](), [chromadb/test/configurations/test_collection_configuration.py:51-72]()

---

# Page: Built-in Embedding Function Providers

# Built-in Embedding Function Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/api/collection_configuration.py](chromadb/api/collection_configuration.py)
- [chromadb/api/models/CollectionCommon.py](chromadb/api/models/CollectionCommon.py)
- [chromadb/base_types.py](chromadb/base_types.py)
- [chromadb/test/configurations/test_collection_configuration.py](chromadb/test/configurations/test_collection_configuration.py)
- [chromadb/test/ef/test_ef.py](chromadb/test/ef/test_ef.py)
- [chromadb/test/server/test_fastapi_security.py](chromadb/test/server/test_fastapi_security.py)
- [chromadb/test/utils/test_embedding_function_config_validation.py](chromadb/test/utils/test_embedding_function_config_validation.py)
- [chromadb/utils/embedding_functions/__init__.py](chromadb/utils/embedding_functions/__init__.py)
- [chromadb/utils/embedding_functions/bm25_embedding_function.py](chromadb/utils/embedding_functions/bm25_embedding_function.py)
- [chromadb/utils/embedding_functions/cohere_embedding_function.py](chromadb/utils/embedding_functions/cohere_embedding_function.py)
- [chromadb/utils/embedding_functions/config_validation.py](chromadb/utils/embedding_functions/config_validation.py)
- [chromadb/utils/embedding_functions/fastembed_sparse_embedding_function.py](chromadb/utils/embedding_functions/fastembed_sparse_embedding_function.py)
- [chromadb/utils/embedding_functions/google_embedding_function.py](chromadb/utils/embedding_functions/google_embedding_function.py)
- [chromadb/utils/embedding_functions/huggingface_embedding_function.py](chromadb/utils/embedding_functions/huggingface_embedding_function.py)
- [chromadb/utils/embedding_functions/huggingface_sparse_embedding_function.py](chromadb/utils/embedding_functions/huggingface_sparse_embedding_function.py)
- [chromadb/utils/embedding_functions/instructor_embedding_function.py](chromadb/utils/embedding_functions/instructor_embedding_function.py)
- [chromadb/utils/embedding_functions/jina_embedding_function.py](chromadb/utils/embedding_functions/jina_embedding_function.py)
- [chromadb/utils/embedding_functions/ollama_embedding_function.py](chromadb/utils/embedding_functions/ollama_embedding_function.py)
- [chromadb/utils/embedding_functions/onnx_mini_lm_l6_v2.py](chromadb/utils/embedding_functions/onnx_mini_lm_l6_v2.py)
- [chromadb/utils/embedding_functions/open_clip_embedding_function.py](chromadb/utils/embedding_functions/open_clip_embedding_function.py)
- [chromadb/utils/embedding_functions/openai_embedding_function.py](chromadb/utils/embedding_functions/openai_embedding_function.py)
- [chromadb/utils/embedding_functions/roboflow_embedding_function.py](chromadb/utils/embedding_functions/roboflow_embedding_function.py)
- [chromadb/utils/embedding_functions/sentence_transformer_embedding_function.py](chromadb/utils/embedding_functions/sentence_transformer_embedding_function.py)
- [chromadb/utils/embedding_functions/text2vec_embedding_function.py](chromadb/utils/embedding_functions/text2vec_embedding_function.py)
- [chromadb/utils/sparse_embedding_utils.py](chromadb/utils/sparse_embedding_utils.py)
- [clients/new-js/packages/ai-embeddings/all/package.json](clients/new-js/packages/ai-embeddings/all/package.json)
- [clients/new-js/packages/ai-embeddings/all/src/index.ts](clients/new-js/packages/ai-embeddings/all/src/index.ts)
- [clients/new-js/packages/ai-embeddings/chroma-bm25/package.json](clients/new-js/packages/ai-embeddings/chroma-bm25/package.json)
- [clients/new-js/packages/ai-embeddings/chroma-cloud-qwen/package.json](clients/new-js/packages/ai-embeddings/chroma-cloud-qwen/package.json)
- [clients/new-js/packages/ai-embeddings/chroma-cloud-splade/package.json](clients/new-js/packages/ai-embeddings/chroma-cloud-splade/package.json)
- [clients/new-js/packages/ai-embeddings/chroma-cloud-splade/src/index.test.ts](clients/new-js/packages/ai-embeddings/chroma-cloud-splade/src/index.test.ts)
- [clients/new-js/packages/ai-embeddings/chroma-cloud-splade/src/index.ts](clients/new-js/packages/ai-embeddings/chroma-cloud-splade/src/index.ts)
- [clients/new-js/packages/ai-embeddings/common/package.json](clients/new-js/packages/ai-embeddings/common/package.json)
- [clients/new-js/packages/ai-embeddings/common/src/schema-utils.ts](clients/new-js/packages/ai-embeddings/common/src/schema-utils.ts)
- [clients/new-js/packages/ai-embeddings/default-embed/package.json](clients/new-js/packages/ai-embeddings/default-embed/package.json)
- [clients/new-js/packages/ai-embeddings/huggingface-server/package.json](clients/new-js/packages/ai-embeddings/huggingface-server/package.json)
- [clients/new-js/pnpm-lock.yaml](clients/new-js/pnpm-lock.yaml)

</details>



ChromaDB provides a robust set of built-in embedding functions that allow users to automatically convert documents, images, and other data types into vector representations. These functions are integrated directly into the collection lifecycle, enabling seamless "add" and "query" operations without requiring manual vectorization by the client.

## Overview and Architecture

Embedding functions in Chroma are implemented as classes that adhere to the `EmbeddingFunction` protocol [chromadb/api/types.py:3-6](). When a collection is created or retrieved, an embedding function can be associated with it [chromadb/api/models/CollectionCommon.py:122-130]().

### Data Flow
1. **Client Request**: The user calls `collection.add(documents=[...])` or `collection.query(query_texts=[...])`.
2. **Validation**: The `CollectionCommon` class validates the input [chromadb/api/models/CollectionCommon.py:209-232]().
3. **Transformation**: If documents are provided but embeddings are missing, the associated `EmbeddingFunction.__call__` is invoked [chromadb/api/models/CollectionCommon.py:119]().
4. **Storage/Search**: The generated vectors are passed to the backend for indexing or similarity search.

### Code Entity Space to Natural Language Space
The following diagram maps the high-level embedding provider concepts to the specific Python classes and registry keys used in the codebase.

**Diagram: Embedding Provider Registry Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        OpenAI["OpenAI Provider"]
        Google["Google Gemini/Palm"]
        Local["Local ONNX/Transformers"]
        Cloud["Chroma Cloud Providers"]
        Cohere["Cohere Provider"]
        Ollama["Ollama Provider"]
        HuggingFace["HuggingFace Provider"]
        SentenceTransformers["SentenceTransformers Provider"]
    end

    subgraph "Code Entity Space"
        EF_Registry["known_embedding_functions (Dict)"]
        Sparse_EF_Registry["sparse_known_embedding_functions (Dict)"]

        OpenAI_Class["OpenAIEmbeddingFunction"]
        Google_Class["GoogleGeminiEmbeddingFunction"]
        ONNX_Class["ONNXMiniLM_L6_V2"]
        Qwen_Class["ChromaCloudQwenEmbeddingFunction"]
        Cohere_Class["CohereEmbeddingFunction"]
        Ollama_Class["OllamaEmbeddingFunction"]
        HuggingFace_Class["HuggingFaceEmbeddingFunction"]
        SentenceTransformer_Class["SentenceTransformerEmbeddingFunction"]
        HuggingFaceSparse_Class["HuggingFaceSparseEmbeddingFunction"]
        FastembedSparse_Class["FastembedSparseEmbeddingFunction"]
        Bm25_Class["Bm25EmbeddingFunction"]
        ChromaCloudSplade_Class["ChromaCloudSpladeEmbeddingFunction"]
        ChromaBm25_Class["ChromaBm25EmbeddingFunction"]

        EF_Registry -->|"openai"| OpenAI_Class
        EF_Registry -->|"google_gemini"| Google_Class
        EF_Registry -->|"onnx_mini_lm_l6_v2"| ONNX_Class
        EF_Registry -->|"chroma-cloud-qwen"| Qwen_Class
        EF_Registry -->|"cohere"| Cohere_Class
        EF_Registry -->|"ollama"| Ollama_Class
        EF_Registry -->|"huggingface"| HuggingFace_Class
        EF_Registry -->|"sentence_transformer"| SentenceTransformer_Class

        Sparse_EF_Registry -->|"huggingface_sparse"| HuggingFaceSparse_Class
        Sparse_EF_Registry -->|"fastembed_sparse"| FastembedSparse_Class
        Sparse_EF_Registry -->|"bm25"| Bm25_Class
        Sparse_EF_Registry -->|"chroma-cloud-splade"| ChromaCloudSplade_Class
        Sparse_EF_Registry -->|"chroma_bm25"| ChromaBm25_Class
    end

    OpenAI -.-> OpenAI_Class
    Google -.-> Google_Class
    Local -.-> ONNX_Class
    Cloud -.-> Qwen_Class
    Cohere -.-> Cohere_Class
    Ollama -.-> Ollama_Class
    HuggingFace -.-> HuggingFace_Class
    SentenceTransformers -.-> SentenceTransformer_Class

    style EF_Registry stroke-dasharray: 5 5
    style Sparse_EF_Registry stroke-dasharray: 5 5
```
**Sources:** [chromadb/utils/embedding_functions/__init__.py:147-177](), [chromadb/utils/embedding_functions/__init__.py:179-185](), [chromadb/utils/embedding_functions/openai_embedding_function.py:9-10](), [chromadb/utils/embedding_functions/google_embedding_function.py:11-12]()

## Supported Providers

Chroma supports a wide variety of third-party APIs and local model runners. The registry `known_embedding_functions` maps string identifiers to their respective implementation classes [chromadb/utils/embedding_functions/__init__.py:147-177](). Sparse embedding functions are registered in `sparse_known_embedding_functions` [chromadb/utils/embedding_functions/__init__.py:179-185]().

### API-Based Providers

| Provider | Key | Class | Required Package |
| :--- | :--- | :--- | :--- |
| **OpenAI** | `openai` | `OpenAIEmbeddingFunction` | `openai` |
| **Cohere** | `cohere` | `CohereEmbeddingFunction` | `cohere`, `pillow` |
| **Google** | `google_gemini` | `GoogleGeminiEmbeddingFunction` | `google-genai` |
| **Mistral** | `mistral` | `MistralEmbeddingFunction` | `mistralai` |
| **Together AI** | `together_ai` | `TogetherAIEmbeddingFunction` | `requests` |
| **Jina AI** | `jina` | `JinaEmbeddingFunction` | `jinaai` |
| **Voyage AI** | `voyageai` | `VoyageAIEmbeddingFunction` | `voyageai` |
| **Amazon Bedrock** | `amazon_bedrock` | `AmazonBedrockEmbeddingFunction` | `boto3` |
| **Baseten** | `baseten` | `BasetenEmbeddingFunction` | `baseten` |
| **Cloudflare Workers AI** | `cloudflare_workers_ai` | `CloudflareWorkersAIEmbeddingFunction` | `requests` |
| **Perplexity AI** | `perplexity` | `PerplexityEmbeddingFunction` | `perplexityai` |
| **Roboflow** | `roboflow` | `RoboflowEmbeddingFunction` | `roboflow` |
| **Morph** | `morph` | `MorphEmbeddingFunction` | `morph-ai` |
| **Nomic** | `nomic` | `NomicEmbeddingFunction` | `nomic` |
| **Chroma Cloud Qwen** | `chroma-cloud-qwen` | `ChromaCloudQwenEmbeddingFunction` | `chromadb` |
| **Chroma Cloud SPLADE** | `chroma-cloud-splade` | `ChromaCloudSpladeEmbeddingFunction` | `chromadb` |

**Implementation Example: OpenAI**
The `OpenAIEmbeddingFunction` initializes an `openai.OpenAI` client and handles batching of text inputs [chromadb/utils/embedding_functions/openai_embedding_function.py:80-90](). It supports modern features like the `dimensions` parameter for `text-embedding-3` models [chromadb/utils/embedding_functions/openai_embedding_function.py:129-130]().

**Implementation Example: Google Gemini**
The `GoogleGeminiEmbeddingFunction` supports both standard API keys and Vertex AI integration [chromadb/utils/embedding_functions/google_embedding_function.py:58-65](). It requires `task_type` configuration for optimal retrieval performance [chromadb/utils/embedding_functions/google_embedding_function.py:98-101]().

**Sources:** [chromadb/utils/embedding_functions/openai_embedding_function.py:9-45](), [chromadb/utils/embedding_functions/google_embedding_function.py:14-42](), [chromadb/utils/embedding_functions/cohere_embedding_function.py:19-59](), [chromadb/utils/embedding_functions/__init__.py:12-99]()

### Local & Open Source Providers

| Provider | Key | Class | Description |
| :--- | :--- | :--- | :--- |
| **Default** | `default` | `DefaultEmbeddingFunction` | Built-in, zero-config local model. Currently `ONNXMiniLM_L6_V2`. |
| **ONNX MiniLM L6 V2** | `onnx_mini_lm_l6_v2` | `ONNXMiniLM_L6_V2` | Built-in, zero-config local model using ONNX runtime. |
| **HuggingFace** | `huggingface` | `HuggingFaceEmbeddingFunction` | Runs HF models locally. |
| **HuggingFace Server** | `huggingface_server` | `HuggingFaceEmbeddingServer` | Connects to a local HuggingFace embedding server. |
| **SentenceTransformers** | `sentence_transformer` | `SentenceTransformerEmbeddingFunction` | Standard local text embeddings. |
| **Ollama** | `ollama` | `OllamaEmbeddingFunction` | Integration with local Ollama server. |
| **Instructor** | `instructor` | `InstructorEmbeddingFunction` | Uses Instructor models for embeddings. |
| **OpenCLIP** | `open_clip` | `OpenCLIPEmbeddingFunction` | Multi-modal (Image/Text) embeddings. |
| **Text2Vec** | `text2vec` | `Text2VecEmbeddingFunction` | Uses Text2Vec models for embeddings. |
| **Chroma Langchain** | `chroma_langchain` | `ChromaLangchainEmbeddingFunction` | Wrapper for Langchain embedding functions. |
| **HuggingFace Sparse** | `huggingface_sparse` | `HuggingFaceSparseEmbeddingFunction` | Generates sparse embeddings using HuggingFace models. |
| **Fastembed Sparse** | `fastembed_sparse` | `FastembedSparseEmbeddingFunction` | Generates sparse embeddings using Fastembed models. |
| **BM25** | `bm25` | `Bm25EmbeddingFunction` | Generates sparse embeddings using BM25 algorithm. |
| **Chroma BM25** | `chroma_bm25` | `ChromaBm25EmbeddingFunction` | Chroma's optimized BM25 implementation. |

**The Default Function: ONNX MiniLM**
Chroma ships with `ONNXMiniLM_L6_V2` as the `DefaultEmbeddingFunction` [chromadb/utils/embedding_functions/__init__.py:172](). It automatically downloads the `all-MiniLM-L6-v2` model in ONNX format to a local cache directory [chromadb/utils/embedding_functions/onnx_mini_lm_l6_v2.py:38-44](). It uses `onnxruntime` for inference to avoid heavy dependencies like PyTorch [chromadb/utils/embedding_functions/onnx_mini_lm_l6_v2.py:32-36]().

**Sources:** [chromadb/utils/embedding_functions/onnx_mini_lm_l6_v2.py:37-90](), [chromadb/utils/embedding_functions/__init__.py:172](), [chromadb/utils/embedding_functions/__init__.py:147-185]()

## Configuration and Persistence

Embedding functions are persisted as part of the collection's metadata in the `SysDB`. When a collection is re-loaded, Chroma attempts to reconstruct the embedding function from its stored configuration [chromadb/api/collection_configuration.py:89-107]().

### Configuration Lifecycle
1. **Serialization**: `get_config()` returns a dictionary of non-sensitive parameters (e.g., `model_name`, `dimensions`) [chromadb/api/collection_configuration.py:162-166]().
2. **Registry**: The class must be registered via `@register_embedding_function` to be reconstructible [chromadb/api/collection_configuration.py:167]().
3. **Reconstruction**: `build_from_config(config)` is called during `get_collection` to instantiate the class [chromadb/api/collection_configuration.py:103]().

**Diagram: Configuration Persistence Flow**
```mermaid
sequenceDiagram
    participant Client
    participant CollectionCommon
    participant EF as EmbeddingFunction Class
    participant SysDB

    Client->>CollectionCommon: create_collection(name, configuration=...)
    CollectionCommon->>EF: get_config()
    EF-->>CollectionCommon: {"model_name": "text-embedding-3-small"}
    CollectionCommon->>SysDB: Store collection metadata + EF config
    
    Note over Client, SysDB: Later, in a new session...
    
    Client->>CollectionCommon: get_collection(name)
    CollectionCommon->>SysDB: Fetch configuration_json
    SysDB-->>CollectionCommon: JSON including EF name & config
    CollectionCommon->>EF: build_from_config(config)
    EF-->>CollectionCommon: Instantiated EF Object
```
**Sources:** [chromadb/api/collection_configuration.py:59-115](), [chromadb/api/models/CollectionCommon.py:154-160](), [chromadb/utils/embedding_functions/openai_embedding_function.py:150-170]()

### Security and Validation
To prevent execution of malicious code during configuration loading, Chroma implements `validate_embedding_function_config_is_safe` [chromadb/api/collection_configuration.py:102](). This ensures that only known, registered functions with valid schemas can be instantiated from the database [chromadb/utils/embedding_functions/config_validation.py:8-9]().

**Sources:** [chromadb/api/collection_configuration.py:13-15](), [chromadb/utils/embedding_functions/config_validation.py:1-20]()

## Multi-Modal Support

Several built-in providers support multi-modal embeddings (e.g., images and text).

*   **Cohere**: The `CohereEmbeddingFunction` detects if the input contains numpy arrays (images) or strings (documents) and routes to the appropriate Cohere API endpoint [chromadb/utils/embedding_functions/cohere_embedding_function.py:72-117]().
*   **OpenCLIP**: Specifically designed for cross-modal retrieval, allowing queries of images using text or vice-versa.

**Sources:** [chromadb/utils/embedding_functions/cohere_embedding_function.py:61-129](), [chromadb/utils/embedding_functions/open_clip_embedding_function.py:1-20]()

## JavaScript/TypeScript Support

The JavaScript client (`@chroma-core/chromadb`) provides a parallel ecosystem of embedding providers via the `@chroma-core/ai-embeddings` workspace [clients/new-js/packages/ai-embeddings/all/package.json:2-5](). These follow the same registry pattern, allowing interoperability between Python and JS environments for the same collection [clients/new-js/packages/ai-embeddings/all/package.json:37-56]().

**Diagram: JavaScript Embedding Provider Structure**
```mermaid
graph TD
    subgraph "JS Client"
        JS_Client["@chroma-core/chromadb"]
    end

    subgraph "JS Embedding Providers Workspace"
        All_Package["@chroma-core/ai-embeddings/all"]
        Common_Package["@chroma-core/ai-embeddings-common"]
        Cloudflare_Package["@chroma-core/cloudflare-worker-ai"]
        Cohere_Package["@chroma-core/cohere"]
        Default_Package["@chroma-core/default-embed"]
        Google_Package["@chroma-core/google-gemini"]
        HuggingFace_Server_Package["@chroma-core/huggingface-server"]
        Jina_Package["@chroma-core/jina"]
        Mistral_Package["@chroma-core/mistral"]
        Morph_Package["@chroma-core/morph"]
        Ollama_Package["@chroma-core/ollama"]
        OpenAI_Package["@chroma-core/openai"]
        Perplexity_Package["@chroma-core/perplexity"]
        Sentence_Transformer_Package["@chroma-core/sentence-transformer"]
        Together_AI_Package["@chroma-core/together-ai"]
        VoyageAI_Package["@chroma-core/voyageai"]
        Chroma_BM25_Package["@chroma-core/chroma-bm25"]
        Chroma_Cloud_Qwen_Package["@chroma-core/chroma-cloud-qwen"]
        Chroma_Cloud_Splade_Package["@chroma-core/chroma-cloud-splade"]
    end

    JS_Client --> All_Package
    All_Package --> Common_Package
    All_Package --> Cloudflare_Package
    All_Package --> Cohere_Package
    All_Package --> Default_Package
    All_Package --> Google_Package
    All_Package --> HuggingFace_Server_Package
    All_Package --> Jina_Package
    All_Package --> Mistral_Package
    All_Package --> Morph_Package
    All_Package --> Ollama_Package
    All_Package --> OpenAI_Package
    All_Package --> Perplexity_Package
    All_Package --> Sentence_Transformer_Package
    All_Package --> Together_AI_Package
    All_Package --> VoyageAI_Package
    All_Package --> Chroma_BM25_Package
    All_Package --> Chroma_Cloud_Qwen_Package
    All_Package --> Chroma_Cloud_Splade_Package
```
**Sources:** [clients/new-js/packages/ai-embeddings/all/package.json:1-63](), [clients/new-js/pnpm-lock.yaml:33-88]()

---

# Page: Sparse and Hybrid Embedding Functions

# Sparse and Hybrid Embedding Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/test/ef/test_chroma_bm25_embedding_function.py](chromadb/test/ef/test_chroma_bm25_embedding_function.py)
- [chromadb/test/utils/test_embedding_function_schemas.py](chromadb/test/utils/test_embedding_function_schemas.py)
- [chromadb/utils/embedding_functions/chroma_bm25_embedding_function.py](chromadb/utils/embedding_functions/chroma_bm25_embedding_function.py)
- [chromadb/utils/embedding_functions/chroma_cloud_qwen_embedding_function.py](chromadb/utils/embedding_functions/chroma_cloud_qwen_embedding_function.py)
- [chromadb/utils/embedding_functions/chroma_cloud_splade_embedding_function.py](chromadb/utils/embedding_functions/chroma_cloud_splade_embedding_function.py)
- [chromadb/utils/embedding_functions/schemas/bm25_tokenizer.py](chromadb/utils/embedding_functions/schemas/bm25_tokenizer.py)
- [clients/new-js/packages/ai-embeddings/all/package.json](clients/new-js/packages/ai-embeddings/all/package.json)
- [clients/new-js/packages/ai-embeddings/all/src/index.ts](clients/new-js/packages/ai-embeddings/all/src/index.ts)
- [clients/new-js/packages/ai-embeddings/chroma-bm25/package.json](clients/new-js/packages/ai-embeddings/chroma-bm25/package.json)
- [clients/new-js/packages/ai-embeddings/chroma-bm25/src/index.ts](clients/new-js/packages/ai-embeddings/chroma-bm25/src/index.ts)
- [clients/new-js/packages/ai-embeddings/chroma-cloud-qwen/package.json](clients/new-js/packages/ai-embeddings/chroma-cloud-qwen/package.json)
- [clients/new-js/packages/ai-embeddings/chroma-cloud-qwen/src/index.test.ts](clients/new-js/packages/ai-embeddings/chroma-cloud-qwen/src/index.test.ts)
- [clients/new-js/packages/ai-embeddings/chroma-cloud-qwen/src/index.ts](clients/new-js/packages/ai-embeddings/chroma-cloud-qwen/src/index.ts)
- [clients/new-js/packages/ai-embeddings/chroma-cloud-splade/package.json](clients/new-js/packages/ai-embeddings/chroma-cloud-splade/package.json)
- [clients/new-js/packages/ai-embeddings/chroma-cloud-splade/src/index.test.ts](clients/new-js/packages/ai-embeddings/chroma-cloud-splade/src/index.test.ts)
- [clients/new-js/packages/ai-embeddings/chroma-cloud-splade/src/index.ts](clients/new-js/packages/ai-embeddings/chroma-cloud-splade/src/index.ts)
- [clients/new-js/packages/ai-embeddings/common/package.json](clients/new-js/packages/ai-embeddings/common/package.json)
- [clients/new-js/packages/ai-embeddings/common/src/schema-utils.ts](clients/new-js/packages/ai-embeddings/common/src/schema-utils.ts)
- [clients/new-js/packages/ai-embeddings/default-embed/package.json](clients/new-js/packages/ai-embeddings/default-embed/package.json)
- [clients/new-js/packages/ai-embeddings/huggingface-server/package.json](clients/new-js/packages/ai-embeddings/huggingface-server/package.json)
- [clients/new-js/pnpm-lock.yaml](clients/new-js/pnpm-lock.yaml)
- [rust/chroma/src/embed/bm25.rs](rust/chroma/src/embed/bm25.rs)
- [schemas/embedding_functions/chroma-cloud-qwen.json](schemas/embedding_functions/chroma-cloud-qwen.json)
- [schemas/embedding_functions/chroma-cloud-splade.json](schemas/embedding_functions/chroma-cloud-splade.json)
- [schemas/embedding_functions/chroma_bm25.json](schemas/embedding_functions/chroma_bm25.json)
- [schemas/embedding_functions/fastembed_sparse.json](schemas/embedding_functions/fastembed_sparse.json)
- [schemas/embedding_functions/huggingface_sparse.json](schemas/embedding_functions/huggingface_sparse.json)

</details>



Sparse embedding functions represent documents as high-dimensional, sparse vectors where most dimensions are zero. Unlike dense embeddings that capture semantic meaning in a fixed-width vector, sparse embeddings often correspond to term importance or learned lexical features. ChromaDB supports several sparse embedding providers and integrates them into its hybrid search capabilities.

## Overview of Sparse Embedding Functions

Chroma distinguishes between `EmbeddingFunction` (dense) and `SparseEmbeddingFunction` (sparse) [chromadb/api/types.py:1-6](). Sparse functions return `SparseVectors`, which are structures containing lists of integer `indices` and floating-point `values` [chromadb/utils/embedding_functions/chroma_cloud_splade_embedding_function.py:1-6]().

### Data Flow and Transformation
The following diagram illustrates the transformation from natural language text to sparse vector space using the `ChromaBm25EmbeddingFunction` and `ChromaCloudSpladeEmbeddingFunction`.

**Text to Sparse Vector Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Doc["Document Text"]
        Query["Query Text"]
    end

    subgraph "Python/JS Client Space"
        BM25["ChromaBm25EmbeddingFunction"]
        Splade["ChromaCloudSpladeEmbeddingFunction"]
        Tokenizer["Bm25Tokenizer"]
        Hasher["Murmur3AbsHasher"]
    end

    subgraph "Sparse Vector Space"
        SV["SparseVector {indices: List[int], values: List[float]}"]
    end

    Doc --> BM25
    Query --> BM25
    BM25 --> Tokenizer
    Tokenizer --> Hasher
    Hasher --> SV

    Doc --> Splade
    Splade --> CloudAPI["Chroma Cloud API (/embed_sparse)"]
    CloudAPI --> SV
```
Sources: [chromadb/utils/embedding_functions/chroma_bm25_embedding_function.py:54-114](), [chromadb/utils/embedding_functions/chroma_cloud_splade_embedding_function.py:79-113](), [clients/new-js/packages/ai-embeddings/chroma-bm25/src/index.ts:155-227]()

## Supported Sparse Functions

### BM25 (Best Matching 25)
The `ChromaBm25EmbeddingFunction` implements a local, deterministic version of the BM25 algorithm. It uses a `Murmur3AbsHasher` to map stemmed tokens to a 32-bit integer space [chromadb/utils/embedding_functions/chroma_bm25_embedding_function.py:79-84]().

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `k` | 1.2 | Term frequency saturation parameter [chromadb/utils/embedding_functions/chroma_bm25_embedding_function.py:18]() |
| `b` | 0.75 | Length normalization parameter [chromadb/utils/embedding_functions/chroma_bm25_embedding_function.py:19]() |
| `avg_doc_length` | 256.0 | Average document length for normalization [chromadb/utils/embedding_functions/chroma_bm25_embedding_function.py:20]() |
| `include_tokens` | `False` | If true, stores the original token labels [chromadb/utils/embedding_functions/chroma_bm25_embedding_function.py:70]() |

Sources: [chromadb/utils/embedding_functions/chroma_bm25_embedding_function.py:16-23](), [chromadb/utils/embedding_functions/schemas/bm25_tokenizer.py:1-15]()

### Chroma Cloud SPLADE
`ChromaCloudSpladeEmbeddingFunction` offloads sparse vector generation to the Chroma Cloud API. It specifically supports the `SPLADE_PP_EN_V1` model [chromadb/utils/embedding_functions/chroma_cloud_splade_embedding_function.py:16-18]().

- **Endpoint**: `/embed_sparse` [chromadb/utils/embedding_functions/chroma_cloud_splade_embedding_function.py:55]()
- **Model**: `prithivida/Splade_PP_en_v1` [schemas/embedding_functions/chroma-cloud-splade.json:11]()
- **Authentication**: Uses `x-chroma-token` header [chromadb/utils/embedding_functions/chroma_cloud_splade_embedding_function.py:59]()

Sources: [chromadb/utils/embedding_functions/chroma_cloud_splade_embedding_function.py:16-18](), [chromadb/utils/embedding_functions/chroma_cloud_splade_embedding_function.py:55](), [chromadb/utils/embedding_functions/chroma_cloud_splade_embedding_function.py:59]()

### Chroma Cloud Qwen
While Qwen is primarily a dense model, the `ChromaCloudQwenEmbeddingFunction` is specialized for tasks like `nl_to_code` [chromadb/utils/embedding_functions/chroma_cloud_qwen_embedding_function.py:23-29](). It utilizes different instructions for `documents` vs `query` targets to optimize retrieval performance [chromadb/utils/embedding_functions/chroma_cloud_qwen_embedding_function.py:116-121]().

Sources: [chromadb/utils/embedding_functions/chroma_cloud_qwen_embedding_function.py:32-39](), [clients/new-js/packages/ai-embeddings/chroma-cloud-qwen/src/index.ts:65-107]()

## Schema Definitions and Validation

All embedding functions are validated against JSON schemas to ensure configuration consistency between Python and JavaScript clients.

- **Schema Location**: `schemas/embedding_functions/`
- **Validation Logic**: `validate_config_schema` function [chromadb/utils/embedding_functions/schemas/__init__.py]()

### Schema Requirements
Schemas enforce required fields and prohibit additional properties to prevent configuration drift. For example, the `chroma-cloud-splade` schema requires `api_key_env_var` and `model` [schemas/embedding_functions/chroma-cloud-splade.json:26-30]().

Sources: [chromadb/test/utils/test_embedding_function_schemas.py:89-112](), [schemas/embedding_functions/chroma-cloud-splade.json:1-31]()

## Hybrid Search Implementation

Hybrid search in Chroma combines dense vector similarity with sparse vector scoring (often using the WAND or MaxScore algorithms).

### Indexing and Retrieval Architecture
The Rust-based indexer handles sparse vectors using specialized `SparseWriter` and `SparseReader` components.

**Sparse Indexing and Search Architecture**
```mermaid
graph LR
    subgraph "Indexing Path"
        SW["SparseWriter"]
        BVW["BlockfileWriter (Offset/Value)"]
        BMW["BlockfileWriter (Maxes)"]
    end

    subgraph "Query Path"
        SR["SparseReader"]
        WAND["WAND / MaxScore Algorithm"]
        TH["TopKHeap"]
    end

    subgraph "Storage Layer"
        BF["Arrow Blockfiles"]
    end

    SW --> BVW
    SW --> BMW
    BVW --> BF
    BMW --> BF
    BF --> SR
    SR --> WAND
    WAND --> TH
```

### Key Components
1.  **SparseWriter**: Manages `delta` updates for dimensions and commits them to blockfiles [rust/index/src/sparse/writer.rs:54-62]().
2.  **SparseReader**: Implements the `wand` (Weak AND) algorithm for efficient top-k retrieval [rust/index/src/sparse/reader.rs:112-117]().
3.  **TopKHeap**: A specialized min-heap that maintains the highest scores while allowing ties to be broken by offset ID [rust/index/src/sparse/types.rs:74-77]().
4.  **Block-Max WAND**: Uses `block_maxes` to skip entire segments of the inverted index that cannot possibly beat the current `threshold` score [rust/index/src/sparse/reader.rs:186-212]().

Sources: [rust/index/src/sparse/writer.rs:98-120](), [rust/index/src/sparse/reader.rs:42-56](), [rust/index/src/sparse/types.rs:39-59](), [rust/index/examples/sparse_vector_benchmark.rs:60-65]()

---

# Page: Vector Indexing

# Vector Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/blockstore/src/key.rs](rust/blockstore/src/key.rs)
- [rust/blockstore/src/memory/provider.rs](rust/blockstore/src/memory/provider.rs)
- [rust/blockstore/src/provider.rs](rust/blockstore/src/provider.rs)
- [rust/index/Cargo.toml](rust/index/Cargo.toml)
- [rust/index/benches/dataset_utilities.rs](rust/index/benches/dataset_utilities.rs)
- [rust/index/benches/full_text.rs](rust/index/benches/full_text.rs)
- [rust/index/src/fulltext/README.md](rust/index/src/fulltext/README.md)
- [rust/index/src/fulltext/bitmap_index.rs](rust/index/src/fulltext/bitmap_index.rs)
- [rust/index/src/fulltext/mod.rs](rust/index/src/fulltext/mod.rs)
- [rust/index/src/fulltext/tokenizer.rs](rust/index/src/fulltext/tokenizer.rs)
- [rust/index/src/hnsw.rs](rust/index/src/hnsw.rs)
- [rust/index/src/hnsw_provider.rs](rust/index/src/hnsw_provider.rs)
- [rust/index/src/lib.rs](rust/index/src/lib.rs)
- [rust/index/src/spann/types.rs](rust/index/src/spann/types.rs)
- [rust/index/src/types.rs](rust/index/src/types.rs)
- [rust/segment/Cargo.toml](rust/segment/Cargo.toml)
- [rust/segment/src/distributed_hnsw.rs](rust/segment/src/distributed_hnsw.rs)
- [rust/segment/src/distributed_spann.rs](rust/segment/src/distributed_spann.rs)
- [rust/segment/src/lib.rs](rust/segment/src/lib.rs)
- [rust/segment/src/local_hnsw.rs](rust/segment/src/local_hnsw.rs)
- [rust/segment/src/local_segment_manager.rs](rust/segment/src/local_segment_manager.rs)
- [rust/worker/benches/spann.rs](rust/worker/benches/spann.rs)

</details>



Vector indexing in ChromaDB is responsible for organizing high-dimensional embeddings to enable efficient K-Nearest Neighbor (KNN) searches. The system supports multiple indexing strategies tailored for different performance and scale requirements, primarily centered around **HNSW** for low-latency in-memory search and **SPANN** for large-scale distributed search.

The indexing layer is integrated with the `chroma-blockstore` for persistence and uses the `chroma-storage` abstraction to interact with backends like S3 or local disk.

### Indexing Architecture

Indexing is managed through providers that handle the lifecycle of index instances, including creation, caching, and persistence. The system bridges the gap between raw vector operations and distributed segment management.

#### Code Entity Map: Indexing to Storage
The following diagram illustrates how vector index implementations interact with the underlying storage and blockfile layers.

```mermaid
graph TD
    subgraph "Indexing Layer [rust/index/src/lib.rs]"
        HNSW["HnswIndex [rust/index/src/hnsw.rs]"]
        SPANN["SpannIndexWriter [rust/index/src/spann/types.rs]"]
        FTS["BitmapIndex [rust/index/src/fulltext/bitmap_index.rs]"]
    end

    subgraph "Provider Layer"
        HNSW_P["HnswIndexProvider [rust/index/src/hnsw_provider.rs]"]
        SPANN_P["SpannSegmentWriterShard [rust/segment/src/distributed_spann.rs]"]
    end

    subgraph "Storage & Persistence"
        BF_P["ArrowBlockfileProvider [rust/blockstore/src/provider.rs]"]
        AC_S3["AdmissionControlledS3Storage [rust/storage/src/admissioncontrolleds3.rs]"]
        LOCAL["LocalStorage [rust/storage/src/local.rs]"]
    end

    HNSW_P --> HNSW
    HNSW_P --> AC_S3
    SPANN_P --> SPANN
    SPANN_P --> BF_P
    BF_P --> AC_S3
    BF_P --> LOCAL
```
**Sources:** [rust/index/src/hnsw_provider.rs:52-56](), [rust/segment/src/distributed_spann.rs:102-112](), [rust/blockstore/src/provider.rs:30-33](), [rust/index/src/lib.rs:1-11]()

---

## HNSW Index
The Hierarchical Navigable Small World (HNSW) index is the default dense vector index in Chroma. It is implemented as a wrapper around `hnswlib` [rust/index/src/hnsw.rs:81-81]() and provides extremely low-latency searches by maintaining a multi-layered graph of vectors.

- **Persistence**: HNSW indexes are persisted as a set of four binary files: `header.bin`, `data_level0.bin`, `length.bin`, and `link_lists.bin` [rust/index/src/hnsw_provider.rs:29-34]().
- **Caching**: The `HnswIndexProvider` maintains an LRU cache of `HnswIndexRef` objects to avoid redundant loads from storage [rust/index/src/hnsw_provider.rs:145-158]().
- **Forking**: Supports efficient collection forking by copying the underlying index files to a new `IndexUuid` [rust/index/src/hnsw_provider.rs:168-176]().
- **Local Segment**: In single-node deployments, `LocalHnswSegmentReader` manages the HNSW index alongside a SQLite database for sequence ID tracking [rust/segment/src/local_hnsw.rs:29-31](), [rust/segment/src/local_hnsw.rs:163-169]().

For details, see [HNSW Index](#11.1).

**Sources:** [rust/index/src/hnsw.rs:80-84](), [rust/index/src/hnsw_provider.rs:52-56](), [rust/segment/src/local_hnsw.rs:104-117]()

---

## SPANN Index
SPANN (Space-Partitioned ANN) is designed for large-scale datasets that exceed the memory capacity of a single node. It combines a centroid-based HNSW index (the "Head" index) with inverted posting lists stored in blockfiles.

- **Distributed Nature**: SPANN segments are partitioned into shards. The `SpannSegmentWriterShard` manages the interaction between the HNSW head index and the `BlockfileProvider` for posting lists [rust/segment/src/distributed_spann.rs:102-112]().
- **Garbage Collection**: Includes a `GarbageCollectionContext` to manage the removal of stale vectors from both the HNSW heads and the posting lists [rust/index/src/spann/types.rs:49-52]().
- **Posting Lists**: Posting lists are managed as `SpannPostingList` types and stored using the Arrow-backed blockstore [rust/index/src/spann/types.rs:9-13](), [rust/index/src/spann/types.rs:19-19]().

For details, see [SPANN Index](#11.2).

**Sources:** [rust/index/src/spann/types.rs:54-70](), [rust/segment/src/distributed_spann.rs:33-37](), [rust/segment/src/distributed_spann.rs:148-158]()

---

## Full-Text and Sparse Indexes
Beyond dense vectors, Chroma provides specialized indexing for keyword search and sparse embeddings.

- **Full-Text Search (FTS)**: Uses a `BitmapIndex` and tokenizers to support boolean and proximity queries on text documents [rust/index/src/fulltext/bitmap_index.rs:1-10](). It utilizes `tantivy` for certain text processing capabilities [rust/index/Cargo.toml:25-25]().
- **Sparse Vector Index**: Implements algorithms to handle high-dimensional sparse vectors (e.g., SPLADE). These indexes are integrated into the query pipeline to support hybrid search scenarios [rust/index/src/lib.rs:10-10]().

For details, see [Full-Text and Sparse Indexes](#11.3).

**Sources:** [rust/index/src/fulltext/mod.rs:1-4](), [rust/index/Cargo.toml:25-28](), [rust/index/src/lib.rs:4-4]()

---

## Integration with Storage Layer
Vector indexes do not talk to S3 or disk directly. Instead, they use the `Storage` abstraction, which provides a unified interface for data movement.

#### Code Entity Map: Storage Interface
```mermaid
graph LR
    subgraph "Index Implementation"
        WRITER["HnswIndexFlusher [rust/index/src/hnsw_provider.rs]"]
        SPANN_FLUSH["SpannIndexFlusher [rust/index/src/spann/types.rs]"]
    end

    subgraph "Storage Abstraction [rust/storage/src/lib.rs]"
        S_ENUM["Storage Enum"]
        AC_S3_IMPL["AdmissionControlledS3"]
        LOCAL_IMPL["LocalStorage"]
    end

    WRITER --> S_ENUM
    SPANN_FLUSH --> S_ENUM
    S_ENUM --> AC_S3_IMPL
    S_ENUM --> LOCAL_IMPL
```

The `HnswIndexProvider` interacts with `Storage` to fetch and persist index files [rust/index/src/hnsw_provider.rs:54-54](). Similarly, the `BlockfileProvider` used by SPANN and Sparse indexes wraps the `Storage` layer to manage block-level I/O [rust/blockstore/src/provider.rs:72-77]().

**Sources:** [rust/index/src/hnsw_provider.rs:58-64](), [rust/index/src/spann/types.rs:12-12](), [rust/blockstore/src/provider.rs:165-170]()

---

# Page: HNSW Index

# HNSW Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/index/src/config.rs](rust/index/src/config.rs)
- [rust/index/src/hnsw.rs](rust/index/src/hnsw.rs)
- [rust/index/src/hnsw_provider.rs](rust/index/src/hnsw_provider.rs)
- [rust/index/src/spann/types.rs](rust/index/src/spann/types.rs)
- [rust/index/src/types.rs](rust/index/src/types.rs)
- [rust/segment/Cargo.toml](rust/segment/Cargo.toml)
- [rust/segment/src/distributed_hnsw.rs](rust/segment/src/distributed_hnsw.rs)
- [rust/segment/src/distributed_spann.rs](rust/segment/src/distributed_spann.rs)
- [rust/segment/src/lib.rs](rust/segment/src/lib.rs)
- [rust/segment/src/local_hnsw.rs](rust/segment/src/local_hnsw.rs)
- [rust/segment/src/local_segment_manager.rs](rust/segment/src/local_segment_manager.rs)
- [rust/segment/src/spann_provider.rs](rust/segment/src/spann_provider.rs)
- [rust/worker/benches/spann.rs](rust/worker/benches/spann.rs)
- [rust/worker/tests/config_from_default_path.rs](rust/worker/tests/config_from_default_path.rs)
- [rust/worker/tests/config_from_specific_path.rs](rust/worker/tests/config_from_specific_path.rs)
- [rust/worker/tests/config_missing_default_field.rs](rust/worker/tests/config_missing_default_field.rs)
- [rust/worker/tests/config_with_env_override.rs](rust/worker/tests/config_with_env_override.rs)
- [rust/worker/tests/config_without_cache_directive.rs](rust/worker/tests/config_without_cache_directive.rs)

</details>



The Hierarchical Navigable Small World (HNSW) index is the primary vector indexing mechanism in ChromaDB for high-performance approximate nearest neighbor (ANN) search. It leverages a multi-layered graph structure to enable logarithmic search complexity. Chroma's implementation wraps `hnswlib` and provides a distributed-aware provider that handles persistence to object storage (e.g., S3), multi-tier caching, and collection forking.

## Architecture and Provider

The `HnswIndexProvider` is the central authority for managing HNSW indices. It acts as a factory and cache manager, ensuring that indices are loaded from storage when needed and cached in memory to optimize subsequent queries.

### Component Relationship

The following diagram illustrates how the `HnswIndexProvider` bridges the high-level collection concepts to the underlying `hnswlib` implementation and storage layer.

**HNSW Index Data Flow**
```mermaid
graph TD
    subgraph "Index Management"
        [HnswIndexProvider] --> [HnswIndexRef]
        [HnswIndexRef] --> [DistributedHnswInner]
        [DistributedHnswInner] --> [HnswIndex]
    end

    subgraph "Core Implementation"
        [HnswIndex] -- "wraps" --> [hnswlib::HnswIndex]
    end

    subgraph "Storage Layer"
        [HnswIndexProvider] -- "fetches/flushes" --> [Storage]
        [Storage] -- "impl" --> [AdmissionControlledS3Storage]
        [Storage] -- "impl" --> [LocalStorage]
    end

    [HnswIndexProvider] -- "manages" --> [Cache]
```
**Sources:** [rust/index/src/hnsw_provider.rs:52-74](), [rust/index/src/hnsw.rs:80-84](), [rust/index/src/hnsw_provider.rs:15-16]()

## Persistence Format

Chroma persists HNSW indices as a set of four binary files. When an index is saved or loaded from a remote `Storage` backend, these specific files are handled as a unit.

| File Name | Description |
| :--- | :--- |
| `header.bin` | Metadata about the index, including dimensionality and distance function. |
| `data_level0.bin` | The base layer (Level 0) of the HNSW graph where all elements reside. |
| `length.bin` | Metadata regarding the number of elements and offsets. |
| `link_lists.bin` | The adjacency lists for the graph nodes across all layers. |

The keys in storage are formatted using a prefix path and the index UUID:
`{prefix_path}/hnsw/{index_uuid}/{file_name}`.

**Sources:** [rust/index/src/hnsw_provider.rs:29-34](), [rust/index/src/hnsw_provider.rs:160-166]()

## Caching Strategy

The `HnswIndexProvider` uses a weighted cache where the key is the `CollectionUuid` and the value is a `HnswIndexRef`. 

*   **Weighting:** The cache weight is calculated based on the memory footprint of the index, specifically `len * sizeof(f32) * dimensionality`. [rust/index/src/hnsw_provider.rs:110-126]()
*   **Concurrency:** Access to the index for writing is guarded by an `AysncPartitionedMutex<IndexUuid>`, allowing parallel operations across different indices while preventing race conditions on a single index. [rust/index/src/hnsw_provider.rs:55-56]()
*   **Version Management:** Currently, the cache allows at most one index per collection. If a new version (e.g., after compaction) is loaded, it may evict the previous version. [rust/index/src/hnsw_provider.rs:38-50]()

## Configuration Parameters

HNSW behavior is governed by `HnswIndexConfig`, which defines the graph's structural constraints and search performance trade-offs.

| Parameter | Code Symbol | Description |
| :--- | :--- | :--- |
| **M** | `m` | The number of bi-directional links created for every new element during construction. |
| **Ef Construction** | `ef_construction` | The size of the dynamic list for the nearest neighbors used during index construction. |
| **Ef Search** | `ef_search` | The size of the dynamic list for the nearest neighbors used during search. |
| **Max Elements** | `max_elements` | The initial capacity of the index. Chroma defaults this to 100 to minimize S3 bloat during incremental updates. |

**Sources:** [rust/index/src/hnsw.rs:22-29](), [rust/index/src/hnsw.rs:13-13]()

## Collection Forking

Chroma supports forking collections, which involves creating a new HNSW index from an existing one. The `HnswIndexProvider::fork` function handles this by:
1.  Generating a new `IndexUuid`. [rust/index/src/hnsw_provider.rs:177-177]()
2.  Fetching the HNSW segment files (the four binary files) from the source index's storage path. [rust/index/src/hnsw_provider.rs:186-193]()
3.  Loading the data into a new `hnswlib` instance on a blocking thread to prevent stalling the async runtime. [rust/index/src/hnsw_provider.rs:203-205]()

**Sources:** [rust/index/src/hnsw_provider.rs:168-210]()

## Garbage Collection

For indices managed within the SPANN (Segmented Partitioned ANN) architecture, HNSW indices for cluster heads can undergo garbage collection. The `HnswGarbageCollectionContext` controls whether GC is enabled and which policy to use.

*   **FullRebuild:** A complete reconstruction of the HNSW index. [rust/index/src/spann/types.rs:166-166]()
*   **DeletePercentage:** Triggers GC once the percentage of deleted elements exceeds a specific `threshold`. [rust/index/src/spann/types.rs:167-168]()

**Sources:** [rust/index/src/spann/types.rs:100-117](), [rust/index/src/spann/types.rs:165-187]()

## Implementation Details

The `HnswIndex` struct in `rust/index/src/hnsw.rs` provides the Rust interface to the underlying C++ `hnswlib`.

**Key Methods:**
*   `init`: Initializes a new index with specific `IndexConfig` and `HnswIndexConfig`. [rust/index/src/hnsw.rs:148-176]()
*   `add`: Inserts a vector into the index. [rust/index/src/hnsw.rs:178-182]()
*   `query`: Performs a K-Nearest Neighbor search, supporting `allowed_ids` and `disallowed_ids` for filtering. [rust/index/src/hnsw.rs:190-200]()
*   `save`/`load`: Handles the interaction with the local filesystem before the provider pushes/pulls these files to/from `Storage`. [rust/index/src/hnsw.rs:218-230]()

**HNSW Implementation Entities**
```mermaid
classDiagram
    class HnswIndexProvider {
        +cache: Cache
        +storage: Storage
        +write_mutex: AysncPartitionedMutex
        +get(index_id, cache_key)
        +fork(source_id, cache_key, ...)
    }
    class HnswIndex {
        +index: hnswlib::HnswIndex
        +id: IndexUuid
        +add(id, vector)
        +query(vector, k, allowed, disallowed)
    }
    class HnswIndexConfig {
        +m: usize
        +ef_construction: usize
        +ef_search: usize
        +persist_path: Option~String~
    }
    class DistributedHNSWSegmentWriter {
        +index: HnswIndexRef
        +hnsw_index_provider: HnswIndexProvider
        +from_segment(collection, segment, ...)
    }
    HnswIndexProvider --> HnswIndex : manages
    HnswIndex --> HnswIndexConfig : configured by
    DistributedHNSWSegmentWriter --> HnswIndexProvider : uses
```
**Sources:** [rust/index/src/hnsw_provider.rs:52-56](), [rust/index/src/hnsw.rs:80-84](), [rust/index/src/hnsw.rs:22-29](), [rust/segment/src/distributed_hnsw.rs:28-33]()

---

# Page: SPANN Index

# SPANN Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/index/src/hnsw.rs](rust/index/src/hnsw.rs)
- [rust/index/src/hnsw_provider.rs](rust/index/src/hnsw_provider.rs)
- [rust/index/src/spann.rs](rust/index/src/spann.rs)
- [rust/index/src/spann/quantized_spann.rs](rust/index/src/spann/quantized_spann.rs)
- [rust/index/src/spann/types.rs](rust/index/src/spann/types.rs)
- [rust/index/src/spann/utils.rs](rust/index/src/spann/utils.rs)
- [rust/index/src/types.rs](rust/index/src/types.rs)
- [rust/segment/Cargo.toml](rust/segment/Cargo.toml)
- [rust/segment/src/distributed_hnsw.rs](rust/segment/src/distributed_hnsw.rs)
- [rust/segment/src/distributed_spann.rs](rust/segment/src/distributed_spann.rs)
- [rust/segment/src/lib.rs](rust/segment/src/lib.rs)
- [rust/segment/src/local_hnsw.rs](rust/segment/src/local_hnsw.rs)
- [rust/segment/src/local_segment_manager.rs](rust/segment/src/local_segment_manager.rs)
- [rust/segment/src/quantized_spann.rs](rust/segment/src/quantized_spann.rs)
- [rust/worker/benches/spann.rs](rust/worker/benches/spann.rs)
- [rust/worker/src/execution/operators/quantized_spann_bruteforce.rs](rust/worker/src/execution/operators/quantized_spann_bruteforce.rs)
- [rust/worker/src/execution/operators/quantized_spann_center_search.rs](rust/worker/src/execution/operators/quantized_spann_center_search.rs)
- [rust/worker/src/execution/operators/quantized_spann_load_center.rs](rust/worker/src/execution/operators/quantized_spann_load_center.rs)
- [rust/worker/src/execution/operators/quantized_spann_load_cluster.rs](rust/worker/src/execution/operators/quantized_spann_load_cluster.rs)
- [rust/worker/src/execution/operators/spann_centers_search.rs](rust/worker/src/execution/operators/spann_centers_search.rs)
- [rust/worker/src/execution/operators/spann_fetch_pl.rs](rust/worker/src/execution/operators/spann_fetch_pl.rs)
- [rust/worker/src/execution/orchestration/quantized_spann_knn.rs](rust/worker/src/execution/orchestration/quantized_spann_knn.rs)

</details>



The SPANN (SPANN: Surpassing Approximate Nearest Neighbors) index implementation in ChromaDB provides a scalable vector indexing strategy designed for large-scale datasets where indices may exceed available RAM. It employs a hybrid approach, combining a centroid-based HNSW index with disk-resident posting lists stored in Arrow blockfiles.

## Overview and Architecture

SPANN organizes vectors into clusters. The centroids of these clusters are indexed using HNSW for fast navigation, while the actual data points are stored in posting lists associated with each centroid. This allows the system to keep only the cluster heads in memory while fetching relevant data points from disk during query time.

### Key Components
- **Centroid Index**: An HNSW index (or USearch for quantized variants) that stores cluster centroids [rust/index/src/spann/types.rs:232-240]().
- **Posting Lists**: Blockfile-backed storage containing the mapping from centroid IDs to the actual vector IDs and embeddings [rust/index/src/spann/types.rs:245-255]().
- **Versions Map**: Tracks the version of each record to ensure consistency during concurrent updates and garbage collection [rust/index/src/spann/types.rs:43-46]().
- **Quantized Variant**: An optimized version that uses Product Quantization (PQ) and rotation matrices to reduce storage overhead [rust/index/src/spann/quantized_spann.rs:95-134]().

### Data Flow: Vector Search
1. **Centroid Search**: The query vector is searched against the HNSW centroid index to find the $k$ nearest cluster heads [rust/worker/src/execution/operators/spann_centers_search.rs:47-66]().
2. **Posting List Retrieval**: For the identified centroids, the system fetches the corresponding posting lists from the blockstore [rust/worker/src/execution/operators/spann_fetch_pl.rs:50-67]().
3. **Reranking**: The points within the fetched posting lists are reranked against the query vector to produce the final result set [rust/worker/benches/spann.rs:196-210]().

### System Architecture Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["Query Vector"]
    end

    subgraph "Code Entity Space (Distributed SPANN)"
        Writer["SpannSegmentWriterShard"]
        Reader["SpannIndexReader"]
        HNSW["HnswIndexProvider"]
        BlockProvider["BlockfileProvider"]
        
        subgraph "Storage Layer"
            HNSW_File[".hnsw binary"]
            PL_File["Posting List Blockfile"]
            VM_File["Version Map Blockfile"]
        end
    end

    Query --> Reader
    Reader --> HNSW
    Reader --> BlockProvider
    HNSW --> HNSW_File
    BlockProvider --> PL_File
    BlockProvider --> VM_File
    
    Writer --> HNSW
    Writer --> BlockProvider
```
**Sources:** [rust/segment/src/distributed_spann.rs:33-37](), [rust/index/src/spann/types.rs:220-260](), [rust/index/src/hnsw_provider.rs:52-56]()

---

## Distributed Segment Implementation

The `SpannSegmentWriterShard` manages the lifecycle of a SPANN index within a distributed segment. It coordinates between the `HnswIndexProvider` and the `BlockfileProvider` to persist index state.

### Segment File Structure
A SPANN segment consists of several distinct file types tracked in the segment metadata:
- `HNSW_PATH`: The HNSW graph for cluster heads [rust/segment/src/distributed_spann.rs:22]().
- `POSTING_LIST_PATH`: The Arrow blockfile containing vector data [rust/segment/src/distributed_spann.rs:24]().
- `VERSION_MAP_PATH`: Tracks record versions for MVCC-like semantics [rust/segment/src/distributed_spann.rs:25]().
- `MAX_HEAD_ID_BF_PATH`: Stores the high-water mark for cluster IDs [rust/segment/src/distributed_spann.rs:23]().

### Writer Initialization
The writer is instantiated via `from_segment`, which extracts prefix paths and UUIDs for all underlying storage components [rust/segment/src/distributed_spann.rs:102-170](). It requires a `GarbageCollectionContext` and `SpannMetrics` to monitor performance [rust/segment/src/distributed_spann.rs:108-110]().

**Sources:** [rust/segment/src/distributed_spann.rs:100-170](), [rust/index/src/spann/types.rs:1-79]()

---

## Quantized SPANN

The `QuantizedSpannIndexWriter` implements a variant of SPANN that applies quantization to reduce the memory and disk footprint. It utilizes a rotation matrix to decorrelate dimensions before quantization [rust/index/src/spann/quantized_spann.rs:113-115]().

### Quantization Logic
- **Rotation**: Vectors are multiplied by a rotation matrix generated during index construction [rust/index/src/spann/quantized_spann.rs:144]().
- **Centroid Search**: Uses two centroid indices—a `raw_centroid` index and a `quantized_centroid` index [rust/index/src/spann/quantized_spann.rs:107-110]().
- **Dynamic Balancing**: The index automatically balances clusters through `split` and `merge` operations when cluster sizes cross defined thresholds [rust/index/src/spann/quantized_spann.rs:179-205](). The recursion is limited by `MAX_BALANCE_DEPTH` [rust/index/src/spann/quantized_spann.rs:52]().

### Quantized SPANN Data Flow
```mermaid
graph LR
    subgraph "Ingestion Path"
        V["Input Vector"] --> R["rotate()"]
        R --> N["navigate()"]
        N --> Reg["register()"]
        Reg --> B["balance()"]
    end

    subgraph "Balancing Logic"
        B --> Scrub["scrub()"]
        Scrub --> Split["split()"]
        Scrub --> Merge["merge()"]
    end

    subgraph "Persistence"
        Split --> BW["BlockfileWriter"]
        Merge --> BW
    end
```
**Sources:** [rust/index/src/spann/quantized_spann.rs:136-205](), [rust/index/src/spann/quantized_spann.rs:52-62]()

---

## Posting List Management

Posting lists are the core of SPANN's disk-resident performance. They are implemented using the Chroma Blockstore system.

### Data Structures
- **SpannPosting**: Represents a single entry in a posting list, containing the record ID and its embedding [rust/index/src/spann/types.rs:2185-2190]().
- **WriteStats**: Tracks modifications to posting lists, including reassignments, splits, and head deletions [rust/index/src/spann/types.rs:214-222]().

### Garbage Collection
SPANN implements two levels of garbage collection managed via `GarbageCollectionContext` [rust/index/src/spann/types.rs:49-53]():
1. **Posting List GC**: Removes deleted records from the blockfile-backed posting lists based on a `PlGarbageCollectionPolicy` such as `RandomSample` [rust/index/src/spann/types.rs:120-142]().
2. **HNSW GC**: Rebuilds or cleans the centroid index when the percentage of deleted cluster heads exceeds a threshold defined in `HnswGarbageCollectionPolicy` [rust/index/src/spann/types.rs:165-187]().

### Configuration
Garbage collection behavior is controlled via `GarbageCollectionContext`, which allows enabling/disabling GC and setting specific policies for both HNSW and Posting Lists [rust/index/src/spann/types.rs:54-79]().

**Sources:** [rust/index/src/spann/types.rs:214-222](), [rust/index/src/spann/types.rs:49-187]()

---

## Execution Operators

Query execution in SPANN is decomposed into several `Operator` implementations within the worker service:

| Operator | Role |
| :--- | :--- |
| `SpannCentersSearchOperator` | Finds candidate centroids using HNSW [rust/worker/src/execution/operators/spann_centers_search.rs:39-43]() |
| `SpannFetchPlOperator` | Fetches the posting list for a specific head ID from the blockstore [rust/worker/src/execution/operators/spann_fetch_pl.rs:37-45]() |
| `KnnMerge` | Merges results from multiple posting lists and sorts them by distance [rust/worker/benches/spann.rs:28-36]() |

**Sources:** [rust/worker/src/execution/operators/spann_centers_search.rs:1-67](), [rust/worker/src/execution/operators/spann_fetch_pl.rs:1-72](), [rust/worker/benches/spann.rs:196-210]()

---

# Page: Full-Text and Sparse Indexes

# Full-Text and Sparse Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/benchmark/src/datasets/wikipedia_splade.rs](rust/benchmark/src/datasets/wikipedia_splade.rs)
- [rust/blockstore/Cargo.toml](rust/blockstore/Cargo.toml)
- [rust/blockstore/src/arrow/block/types.rs](rust/blockstore/src/arrow/block/types.rs)
- [rust/blockstore/src/arrow/blockfile.rs](rust/blockstore/src/arrow/blockfile.rs)
- [rust/blockstore/src/arrow/root.rs](rust/blockstore/src/arrow/root.rs)
- [rust/blockstore/src/arrow/sparse_index.rs](rust/blockstore/src/arrow/sparse_index.rs)
- [rust/blockstore/src/key.rs](rust/blockstore/src/key.rs)
- [rust/blockstore/src/memory/provider.rs](rust/blockstore/src/memory/provider.rs)
- [rust/blockstore/src/memory/reader_writer.rs](rust/blockstore/src/memory/reader_writer.rs)
- [rust/blockstore/src/provider.rs](rust/blockstore/src/provider.rs)
- [rust/blockstore/src/types/reader.rs](rust/blockstore/src/types/reader.rs)
- [rust/blockstore/tests/blockfile_writer_test.rs](rust/blockstore/tests/blockfile_writer_test.rs)
- [rust/index/Cargo.toml](rust/index/Cargo.toml)
- [rust/index/benches/dataset_utilities.rs](rust/index/benches/dataset_utilities.rs)
- [rust/index/benches/fts_regex.rs](rust/index/benches/fts_regex.rs)
- [rust/index/benches/full_text.rs](rust/index/benches/full_text.rs)
- [rust/index/examples/sparse_vector_benchmark.rs](rust/index/examples/sparse_vector_benchmark.rs)
- [rust/index/src/fulltext/README.md](rust/index/src/fulltext/README.md)
- [rust/index/src/fulltext/bitmap_index.rs](rust/index/src/fulltext/bitmap_index.rs)
- [rust/index/src/fulltext/mod.rs](rust/index/src/fulltext/mod.rs)
- [rust/index/src/fulltext/tokenizer.rs](rust/index/src/fulltext/tokenizer.rs)
- [rust/index/src/fulltext/types.rs](rust/index/src/fulltext/types.rs)
- [rust/index/src/lib.rs](rust/index/src/lib.rs)
- [rust/index/src/metadata/types.rs](rust/index/src/metadata/types.rs)
- [rust/index/src/sparse/maxscore.rs](rust/index/src/sparse/maxscore.rs)
- [rust/index/src/sparse/reader.rs](rust/index/src/sparse/reader.rs)
- [rust/index/src/sparse/types.rs](rust/index/src/sparse/types.rs)
- [rust/index/src/sparse/writer.rs](rust/index/src/sparse/writer.rs)
- [rust/index/tests/maxscore/main.rs](rust/index/tests/maxscore/main.rs)
- [rust/index/tests/maxscore/ms_17_exact_count.rs](rust/index/tests/maxscore/ms_17_exact_count.rs)
- [rust/index/tests/maxscore/ms_18_corrupt_directory.rs](rust/index/tests/maxscore/ms_18_corrupt_directory.rs)
- [rust/index/tests/maxscore/ms_19_proptest_invariants.rs](rust/index/tests/maxscore/ms_19_proptest_invariants.rs)
- [rust/index/tests/maxscore/ms_20_arrow_block_split.rs](rust/index/tests/maxscore/ms_20_arrow_block_split.rs)
- [rust/index/tests/maxscore/ms_21_fork_cases.rs](rust/index/tests/maxscore/ms_21_fork_cases.rs)
- [rust/index/tests/proptest-regressions/ms_19_proptest_invariants.txt](rust/index/tests/proptest-regressions/ms_19_proptest_invariants.txt)
- [rust/types/src/regex/hir.rs](rust/types/src/regex/hir.rs)
- [rust/types/src/regex/literal_expr.rs](rust/types/src/regex/literal_expr.rs)
- [rust/types/src/regex/mod.rs](rust/types/src/regex/mod.rs)
- [rust/types/src/sparse_posting_block.rs](rust/types/src/sparse_posting_block.rs)
- [rust/types/src/where_parsing.rs](rust/types/src/where_parsing.rs)
- [rust/worker/benches/regex.rs](rust/worker/benches/regex.rs)

</details>



ChromaDB implements specialized indexing structures for non-dense vector data, specifically targeting natural language search through Full-Text Search (FTS) and high-dimensional sparse vector search via the MaxScore algorithm. Both index types are built upon Chroma's `blockstore` architecture, utilizing Arrow-backed blockfiles for persistence and scalability.

## Full-Text Search Index

The Full-Text Search (FTS) index provides keyword-based retrieval capabilities. It is primarily used to satisfy `where_document` filters and keyword queries by tokenizing text into n-grams and mapping them to document identifiers.

### Architecture and Data Flow

The FTS implementation uses a `NgramTokenizer` (typically 3-grams) to process document text [rust/index/src/fulltext/types.rs:12-14](). These tokens are stored in a positional posting list format within `blockstore` blockfiles.

#### System to Code Entity Map: FTS Write Path
```mermaid
graph TD
    subgraph "Natural Language Space"
        Doc["Document Text: 'Chroma is fast'"]
    end

    subgraph "Code Entity Space: FullTextIndexWriter"
        TW["NgramTokenizer"]
        TI["TokenInstance::encode"]
        BW["BlockfileWriter"]
    end

    Doc --> TW
    TW -- "['Chr', 'hro', 'rom', ...]" --> TI
    TI -- "Encoded Trigrams" --> BW
    BW -- "Arrow RecordBatch" --> S3["Storage (S3/Local)"]
```
*Sources: [rust/index/src/fulltext/types.rs:54-68](), [rust/index/src/fulltext/types.rs:82-102]()*

### Key Components
- **`FullTextIndexWriter`**: Handles batch mutations (`Create`, `Update`, `Delete`). It tokenizes new text and generates `TokenInstance` objects that are committed to the underlying blockfile [rust/index/src/fulltext/types.rs:54-79]().
- **`NgramLiteralProvider`**: A trait that enables regex-like matching by loading n-grams and looking up document positions [rust/types/src/regex/literal_expr.rs:78-92]().
- **Bitmap Indexing**: For efficient filtering, Chroma uses `RoaringBitmap` to store sets of document offsets associated with specific tokens [rust/index/src/fulltext/types.rs:9]().

*Sources: [rust/index/src/fulltext/types.rs:54-79](), [rust/types/src/regex/literal_expr.rs:78-92]()*

---

## Sparse Vector Index (MaxScore)

The sparse index is designed for vectors where most dimensions are zero (e.g., BM25 or SPLADE embeddings). It implements the **MaxScore** algorithm to prune the search space during retrieval, ensuring that only documents capable of entering the top-K results are fully scored.

### Implementation Details
The index organizes data into two primary structures within the blockstore:
1.  **Posting Lists**: Sorted lists of `(doc_id, value)` pairs for each dimension, stored as `SparsePostingBlock` [rust/index/src/sparse/maxscore.rs:6-8]().
2.  **Directory**: A metadata layer (`DirectoryBlock`) that tracks the `max_score` for each dimension and pointers to the posting blocks [rust/index/src/sparse/maxscore.rs:7-8]().

#### System to Code Entity Map: MaxScore Query
```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["Sparse Query Vector"]
    end

    subgraph "Code Entity Space: MaxScoreReader"
        MQ["MaxScore Query Logic"]
        DIR["Directory Lookup"]
        CUR["Cursor (View/Lazy)"]
        HEAP["TopKHeap"]
    end

    Query --> MQ
    MQ --> DIR
    DIR -- "Get Max Scores" --> CUR
    CUR -- "Fetch Postings" --> HEAP
    HEAP -- "Top K Results" --> Output["Final Result Set"]
```
*Sources: [rust/index/src/sparse/maxscore.rs:91-106](), [rust/index/src/sparse/types.rs:15]()*

### The MaxScore Algorithm
The `MaxScoreWriter` calculates the maximum possible score contribution for every dimension during the `commit` phase [rust/index/src/sparse/maxscore.rs:138-160](). During a query:
- Dimensions are sorted by their maximum possible contribution.
- The algorithm maintains a threshold (the score of the current K-th best result in `TopKHeap`).
- It skips evaluating dimensions that cannot possibly push a document's score above the threshold.

### Storage Optimization: Suffix-Rewrite
To handle incremental updates efficiently, the `MaxScoreWriter` implements a **suffix-rewrite optimization**. When updating a dimension, it only rewrites posting blocks from the first affected offset onward, carrying over unchanged blocks via blockfile forking [rust/index/src/sparse/maxscore.rs:181-192]().

### Exact Count Support
The index supports attaching exact posting counts to directories to improve scoring accuracy. If a dimension's count fits within a `u32`, it is stored in the directory; otherwise, the system falls back to estimation to avoid IDF collapse [rust/index/src/sparse/maxscore.rs:73-86]().

*Sources: [rust/index/src/sparse/maxscore.rs:91-137](), [rust/index/src/sparse/maxscore.rs:181-192](), [rust/index/src/sparse/maxscore.rs:73-86]()*

---

## Blockfile-Backed Storage

Both indexes leverage the `chroma-blockstore` to manage persistence. This provides a unified interface for interacting with data stored in Apache Arrow format.

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Arrow Integration** | Data is stored in `RecordBatch` format for zero-copy reads. | [rust/blockstore/src/arrow/block/types.rs:92-97]() |
| **Sparse Indexing** | A `SparseIndex` (B-Tree based) maps key ranges to Block IDs. | [rust/blockstore/src/arrow/sparse_index.rs:64-75]() |
| **Immutability** | Blocks are immutable once committed; updates create new block deltas. | [rust/blockstore/src/arrow/block/types.rs:80-86]() |
| **Layered Access** | `BlockfileReader` provides abstraction over Memory and Arrow backends. | [rust/blockstore/src/types/reader.rs:13-20]() |

### Sparse Index Delimiters
The blockstore uses `SparseIndexDelimiter` to manage the boundaries between blocks. It uses a `Start` sentinel to represent the beginning of the key space, simplifying split operations and target block lookups [rust/blockstore/src/arrow/sparse_index.rs:23-26]().

### Metadata Indexing
Metadata is also indexed using blockfiles. The `MetadataIndexWriter` manages different types of metadata (String, U32, F32, Bool) by building up `RoaringBitmap` sets of document IDs that match specific metadata values before committing them to the blockstore [rust/index/src/metadata/types.rs:51-85]().

*Sources: [rust/blockstore/src/arrow/blockfile.rs:30-38](), [rust/blockstore/src/arrow/block/types.rs:92-97](), [rust/blockstore/src/arrow/sparse_index.rs:23-26](), [rust/index/src/metadata/types.rs:51-85]()*

---

# Page: Observability and Telemetry

# Observability and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/telemetry/opentelemetry/__init__.py](chromadb/telemetry/opentelemetry/__init__.py)
- [chromadb/telemetry/opentelemetry/fastapi.py](chromadb/telemetry/opentelemetry/fastapi.py)
- [rust/log/Cargo.toml](rust/log/Cargo.toml)
- [rust/log/src/lib.rs](rust/log/src/lib.rs)
- [rust/sysdb/Cargo.toml](rust/sysdb/Cargo.toml)
- [rust/tracing/Cargo.toml](rust/tracing/Cargo.toml)
- [rust/tracing/src/init_tracer.rs](rust/tracing/src/init_tracer.rs)
- [rust/tracing/src/lib.rs](rust/tracing/src/lib.rs)

</details>



Chroma utilizes a distributed observability stack to provide visibility into system performance, resource utilization, and request lifecycles across its polyglot architecture (Rust, Python, and Go). The system is built on two primary pillars: **OpenTelemetry** for distributed tracing and infrastructure metrics, and a custom **Metering** system for granular usage tracking and billing.

### Architecture Overview

The observability infrastructure is integrated into the core request paths of all services. Tracing headers are propagated across process boundaries via gRPC metadata and HTTP headers, allowing for end-to-end request reconstruction.

#### Observability Component Mapping
The following diagram bridges the conceptual observability roles to the specific code entities responsible for them:

```mermaid
graph TD
    subgraph "Python (FastAPI / Client)"
        A["otel_init()"] --> B["OpenTelemetryClient"]
        B --> C["trace_method decorator"]
        D["instrument_fastapi()"] --> E["chromadb.telemetry.opentelemetry"]
    end

    subgraph "Rust (Services)"
        F["init_otel_layer()"] --> G["chroma-tracing crate"]
        H["initialize_metering!"] --> I["chroma-metering crate"]
        G --> J["TokioMetricsInstruments"]
    end

    subgraph "Go (Coordinator)"
        K["InitTracing()"] --> L["ServerGrpcInterceptor"]
        L --> M["go/shared/otel"]
    end

    E -- "Propagation" --> G
    G -- "Propagation" --> M
```
**Sources:** [chromadb/telemetry/opentelemetry/__init__.py:47-60](), [rust/tracing/src/init_tracer.rs:130-140](), [chromadb/telemetry/opentelemetry/fastapi.py:6-10](), [rust/tracing/src/init_tracer.rs:27-39]()

---

### OpenTelemetry Integration

Chroma supports OpenTelemetry (OTel) for distributed tracing and metrics. The implementation is unified across Rust, Python, and Go components, typically exporting to an OTLP-compliant collector.

- **Rust Services:** Use the `chroma-tracing` crate, which configures `tracing-subscriber` with OTLP exporters [rust/tracing/Cargo.toml:2-22](). It includes specialized instrumentation for `tokio` runtime metrics such as `active_tasks_gauge`, `worker_busy_duration_gauge`, and queue depths [rust/tracing/src/init_tracer.rs:27-39](). It also integrates `fastrace` for high-performance span reporting [rust/tracing/src/init_tracer.rs:160-173]().
- **Python Components:** Utilize the `chromadb.telemetry.opentelemetry` module. It provides a `trace_method` decorator for manual instrumentation and supports different granularity levels (`NONE`, `OPERATION`, `OPERATION_AND_SEGMENT`, `ALL`) to control span volume [chromadb/telemetry/opentelemetry/__init__.py:19-44](). FastAPI applications are instrumented via `instrument_fastapi` [chromadb/telemetry/opentelemetry/fastapi.py:6-10]().
- **Go Services:** The coordinator and related Go utilities use `go/shared/otel` to initialize providers and intercept gRPC calls.

**Service Filtering:** In Rust, the `init_global_filter_layer` function defines a default set of filters for internal crates (e.g., `chroma_blockstore`, `chroma_segment`, `chroma_sysdb`) to ensure relevant logs and spans are captured at appropriate levels [rust/tracing/src/init_tracer.rs:69-128]().

For implementation details on OTLP setup and exporters, see **[OpenTelemetry Integration](#12.1)**.

**Sources:** [rust/tracing/src/init_tracer.rs:130-199](), [chromadb/telemetry/opentelemetry/__init__.py:106-161](), [rust/tracing/src/init_tracer.rs:75-106]()

---

### Metering and Usage Tracking

While OpenTelemetry focuses on system health, the **Metering** system (implemented in the `chroma-metering` crate) is designed for high-fidelity usage tracking. This system captures events relevant to billing, quotas, and product analytics.

The metering system defines specific **Capabilities** (traits) and **Contexts** (structs) to track different types of resource consumption:
- **Read/Write Actions:** Tracks operations like `Query`, `Get`, `Add`, and `Update`.
- **Data Volume:** Measures metrics such as log sizes and bytes returned to the user.
- **Query Complexity:** Captures full-text search query lengths and metadata predicate counts.

#### Data Flow for Telemetry & Metering
```mermaid
sequenceDiagram
    participant C as Client (Python/JS)
    participant F as FrontendServer (Rust)
    participant S as SysDB / Log (Go/Rust)
    
    C->>F: Request (Injects trace context)
    Note over F: StartRequest context initialized
    F->>S: gRPC Call (Propagates Context via grpc_client_trace_layer)
    S-->>F: Response + Metrics
    Note over F: FinishRequest context recorded
    F->>F: Emit MeterEvent (chroma-metering)
    F-->>C: Response
```
**Sources:** [rust/tracing/src/lib.rs:1-17](), [rust/tracing/src/init_tracer.rs:130-199](), [rust/sysdb/Cargo.toml:33-33](), [rust/log/Cargo.toml:23-23]()

For details on `MeterEvent` types, the `initialize_metering` macro, and how usage data is aggregated for multi-dimensional admission control (mdac), see **[Metering and Usage Tracking](#12.2)**.

**Sources:** [rust/tracing/src/init_tracer.rs:1-199](), [chromadb/telemetry/opentelemetry/__init__.py:47-59]()

---

# Page: OpenTelemetry Integration

# OpenTelemetry Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/telemetry/opentelemetry/__init__.py](chromadb/telemetry/opentelemetry/__init__.py)
- [chromadb/telemetry/opentelemetry/fastapi.py](chromadb/telemetry/opentelemetry/fastapi.py)
- [chromadb/telemetry/opentelemetry/grpc.py](chromadb/telemetry/opentelemetry/grpc.py)
- [go/cmd/coordinator/cmd.go](go/cmd/coordinator/cmd.go)
- [go/go.mod](go/go.mod)
- [go/go.sum](go/go.sum)
- [go/pkg/grpcutils/config.go](go/pkg/grpcutils/config.go)
- [go/pkg/grpcutils/service.go](go/pkg/grpcutils/service.go)
- [go/pkg/sysdb/coordinator/model/segment.go](go/pkg/sysdb/coordinator/model/segment.go)
- [go/pkg/sysdb/grpc/segment_service.go](go/pkg/sysdb/grpc/segment_service.go)
- [go/pkg/sysdb/grpc/server.go](go/pkg/sysdb/grpc/server.go)
- [go/pkg/sysdb/metastore/s3/impl.go](go/pkg/sysdb/metastore/s3/impl.go)
- [go/shared/otel/main.go](go/shared/otel/main.go)
- [idl/chromadb/proto/garbage_collector.proto](idl/chromadb/proto/garbage_collector.proto)
- [rust/log/Cargo.toml](rust/log/Cargo.toml)
- [rust/log/src/lib.rs](rust/log/src/lib.rs)
- [rust/sysdb/Cargo.toml](rust/sysdb/Cargo.toml)
- [rust/tracing/Cargo.toml](rust/tracing/Cargo.toml)
- [rust/tracing/src/init_tracer.rs](rust/tracing/src/init_tracer.rs)
- [rust/tracing/src/lib.rs](rust/tracing/src/lib.rs)

</details>



ChromaDB implements a comprehensive observability stack using OpenTelemetry (OTel) across its distributed architecture. This integration enables distributed tracing, performance metrics, and log aggregation across Rust services, Python components, and Go-based coordinators. The system is designed to provide visibility into the request lifecycle, from client API calls to low-level storage operations.

## Rust Implementation (`chroma-tracing`)

The `chroma-tracing` crate is the central hub for observability in Chroma's Rust services. It provides utilities for initializing tracing subscribers, exporting spans via OTLP, and collecting runtime metrics.

### Tracer Initialization
The core initialization logic resides in `init_otel_layer`, which configures both standard OpenTelemetry spans and `fastrace` for high-performance sub-span recording.

*   **Span Exporting**: Uses `opentelemetry_otlp::SpanExporter` with a Tonic (gRPC) connector to send spans to a configured OTel collector [rust/tracing/src/init_tracer.rs:150-154]().
*   **Fastrace Integration**: Integrates `fastrace` to capture high-frequency events with minimal overhead, reporting them through `fastrace_opentelemetry::OpenTelemetryReporter` [rust/tracing/src/init_tracer.rs:165-173]().
*   **Resource Tagging**: Every span is tagged with `service.name` and `service.pod_name` (derived from the `HOSTNAME` environment variable) [rust/tracing/src/init_tracer.rs:141-147]().
*   **TLS Support**: The crate explicitly installs an `aws-lc-rs` crypto provider for `rustls` to ensure secure OTLP exports across dependencies [rust/tracing/src/init_tracer.rs:20-24]().

### Metrics Collection
The Rust services export system and runtime metrics using the `SdkMeterProvider` [rust/tracing/src/init_tracer.rs:189-192](). A key feature is the automatic collection of Tokio runtime metrics via `register_runtime_metrics` [rust/tracing/src/init_tracer.rs:201-202](), including:
*   `active_tasks_gauge`: Number of currently active tasks [rust/tracing/src/init_tracer.rs:28]().
*   `worker_busy_duration_gauge`: Total time worker threads spend executing tasks [rust/tracing/src/init_tracer.rs:32]().
*   `global_queue_depth_gauge`: Depth of the Tokio global injection queue [rust/tracing/src/init_tracer.rs:29]().
*   `num_blocking_threads_gauge`: Number of threads currently in the blocking pool [rust/tracing/src/init_tracer.rs:35]().

### Global Filter Configuration
Chroma uses a hierarchical filtering system to manage log verbosity. The `init_global_filter_layer` function sets default trace levels for internal crates (e.g., `chroma_blockstore`, `chroma_index`, `chroma_storage`, `wal3`) while allowing overrides via the `RUST_LOG` environment variable [rust/tracing/src/init_tracer.rs:69-128]().

**Sources:**
- [rust/tracing/src/init_tracer.rs:18-39]() (Metric definitions)
- [rust/tracing/src/init_tracer.rs:69-128]() (Global filter)
- [rust/tracing/src/init_tracer.rs:130-199]() (`init_otel_layer` implementation)
- [rust/tracing/Cargo.toml:1-36]() (Dependencies)

---

## Python Implementation (`opentelemetry` module)

The Python telemetry module provides decorators and middleware to instrument the FastAPI server and the underlying component architecture.

### Granularity Control
Chroma defines four levels of OTel granularity via the `OpenTelemetryGranularity` Enum [chromadb/telemetry/opentelemetry/__init__.py:19-32]():
1.  `NONE`: No spans emitted.
2.  `OPERATION`: Spans for top-level API operations only.
3.  `OPERATION_AND_SEGMENT`: Adds spans for segment-level logic.
4.  `ALL`: Captures almost every internal method call.

### Decorator-based Tracing
The `trace_method` decorator is used throughout the Python codebase to wrap both synchronous and asynchronous functions. It checks the configured granularity before starting a span and automatically adds the `pod_name` attribute from environment variables [chromadb/telemetry/opentelemetry/__init__.py:106-161]().

### gRPC Propagation
For communication between Python and Rust/Go services, the `OtelInterceptor` ensures trace context is propagated across the wire. It injects `chroma-traceid` and `chroma-spanid` into gRPC metadata [chromadb/telemetry/opentelemetry/grpc.py:30-56]().

**Sources:**
- [chromadb/telemetry/opentelemetry/__init__.py:19-44]() (`OpenTelemetryGranularity`)
- [chromadb/telemetry/opentelemetry/__init__.py:106-161]() (`trace_method`)
- [chromadb/telemetry/opentelemetry/grpc.py:30-80]() (`OtelInterceptor`)

---

## Go Implementation (Coordinator Services)

The Go-based services (primarily the Coordinator/SysDB) utilize a custom gRPC interceptor to participate in distributed traces initiated by the Python frontend or Rust services.

### Server Interceptor
The `ServerGrpcInterceptor` in `go/shared/otel/main.go` extracts tracing metadata from incoming requests:
1.  It searches for `chroma-traceid` and `chroma-spanid` in the gRPC metadata [go/shared/otel/main.go:63-64]().
2.  If present, it reconstructs the `SpanContext` using `decodeTraceID` and `decodeSpanID` [go/shared/otel/main.go:31-51]() and links the new span as a child of the remote parent [go/shared/otel/main.go:67-78]().
3.  It records the RPC method name, status codes, and logs errors using `zap` via `handleError` [go/shared/otel/main.go:80-95](), [go/shared/otel/main.go:98-109]().

### Initialization
Go services initialize their OTel providers via `InitTracing`, which configures an OTLP exporter pointing to the collector endpoint and sets a `PeriodicReader` for metrics with a 5-second interval [go/shared/otel/main.go:125-165]().

### Cloud Storage Instrumentation
The Go S3 metastore implementation integrates `otelaws` to instrument AWS SDK calls, ensuring that interactions with S3 or GCS (via interoperability) are captured in traces [go/pkg/sysdb/metastore/s3/impl.go:127](), [go/pkg/sysdb/metastore/s3/impl.go:184]().

**Sources:**
- [go/shared/otel/main.go:54-96]() (`ServerGrpcInterceptor`)
- [go/shared/otel/main.go:125-165]() (`InitTracing`)
- [go/pkg/sysdb/metastore/s3/impl.go:127-184]() (S3 instrumentation)

---

## Data Flow and Entity Mapping

The following diagrams illustrate how OpenTelemetry concepts map to specific code entities and how data flows across service boundaries.

### Trace Context Propagation Map
This diagram shows how a single request propagates its trace ID across different language boundaries and specific code entities.

```mermaid
graph TD
    subgraph "Python Space (Frontend)"
        A["FastAPIInstrumentor"] -- "instruments" --> B["FastAPI App"]
        B -- "calls" --> C["trace_method decorator"]
        C -- "uses" --> D["OtelInterceptor (gRPC)"]
    end

    subgraph "Network Layer"
        D -- "Metadata: chroma-traceid" --> E["gRPC Request"]
    end

    subgraph "Go/Rust Space (Backend)"
        E -- "intercepted by" --> F["ServerGrpcInterceptor (Go)"]
        E -- "intercepted by" --> G["grpc_server_trace_layer (Rust)"]
        F -- "starts" --> H["Tracer.Start()"]
        G -- "starts" --> I["init_otel_layer()"]
    end

    style A stroke-dasharray: 5 5
    style E stroke-width:2px
```
**Sources:**
- [chromadb/telemetry/opentelemetry/grpc.py:48-56]()
- [go/shared/otel/main.go:63-78]()
- [rust/tracing/src/init_tracer.rs:130-159]()

### System-to-Code Telemetry Association
Mapping high-level observability requirements to the specific implementation classes in the codebase.

| Observability Requirement | Code Entity (Implementation) | File Path |
| :--- | :--- | :--- |
| **Trace Initialization** | `otel_init` (Python) | [chromadb/telemetry/opentelemetry/__init__.py:66]() |
| **Trace Initialization** | `init_otel_layer` (Rust) | [rust/tracing/src/init_tracer.rs:130]() |
| **Trace Initialization** | `InitTracing` (Go) | [go/shared/otel/main.go:125]() |
| **Context Injection** | `OtelInterceptor` | [chromadb/telemetry/opentelemetry/grpc.py:30]() |
| **Context Extraction** | `ServerGrpcInterceptor` | [go/shared/otel/main.go:54]() |
| **Metrics Export** | `SdkMeterProvider` | [rust/tracing/src/init_tracer.rs:189]() |
| **Runtime Monitoring** | `register_runtime_metrics` | [rust/tracing/src/init_tracer.rs:201]() |
| **AWS/S3 Tracing** | `otelaws.AppendMiddlewares` | [go/pkg/sysdb/metastore/s3/impl.go:127]() |

**Sources:**
- [rust/tracing/src/init_tracer.rs:1-205]()
- [chromadb/telemetry/opentelemetry/__init__.py:1-187]()
- [go/shared/otel/main.go:1-165]()
- [go/pkg/sysdb/metastore/s3/impl.go:127-184]()

## Configuration Summary

| Environment Variable | Description | Component |
| :--- | :--- | :--- |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | Default OTLP collector endpoint | All |
| `OTEL_EXPORTER_OTLP_METRICS_ENDPOINT` | Specific endpoint for metrics | Rust [rust/tracing/src/init_tracer.rs:179]() |
| `RUST_LOG` | Filter levels for Rust crates | Rust [rust/tracing/src/init_tracer.rs:127]() |
| `CHROMA_OTEL_GRANULARITY` | `none`, `operation`, `operation_and_segment`, `all` | Python [chromadb/telemetry/opentelemetry/__init__.py:54]() |
| `HOSTNAME` | Used as `service.pod_name` attribute | All [rust/tracing/src/init_tracer.rs:145]() |

**Sources:**
- [rust/tracing/src/init_tracer.rs:127-145]()
- [chromadb/telemetry/opentelemetry/__init__.py:52-59]()
- [go/shared/otel/main.go:125-133]()

---

# Page: Metering and Usage Tracking

# Metering and Usage Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/test/distributed/test_statistics_wrapper.py](chromadb/test/distributed/test_statistics_wrapper.py)
- [chromadb/utils/statistics.py](chromadb/utils/statistics.py)
- [rust/log/Cargo.toml](rust/log/Cargo.toml)
- [rust/log/src/lib.rs](rust/log/src/lib.rs)
- [rust/sysdb/Cargo.toml](rust/sysdb/Cargo.toml)
- [rust/tracing/Cargo.toml](rust/tracing/Cargo.toml)
- [rust/tracing/src/init_tracer.rs](rust/tracing/src/init_tracer.rs)
- [rust/tracing/src/lib.rs](rust/tracing/src/lib.rs)

</details>



The metering system in Chroma is responsible for tracking resource consumption and operational events across the distributed system. It provides the foundational data for billing integration, product telemetry, and capacity planning. The system is primarily implemented in the `chroma-metering` Rust crate, with complementary OpenTelemetry instrumentation in the Python FastAPI layers and Rust services.

## Metering Architecture

The metering system uses a "context-based" approach where usage metrics are collected within a specific execution scope (e.g., a single request) and then submitted as a `MeterEvent` to a centralized receiver.

### Data Flow and Entities

The following diagram illustrates how natural language operations map to code entities within the `chroma-metering` crate and how they flow through the system.

**Metering Event Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Client Request"]
        B["Vector Search"]
        C["Write Operation"]
    end

    subgraph "Code Entity Space (chroma-metering)"
        direction TB
        D["CollectionReadContext"]
        E["CollectionWriteContext"]
        F["MeterEvent (Enum)"]
        G["METER_EVENT_RECEIVER (Static)"]
        H["chroma_system::ReceiverForMessage"]
    end

    A --> D
    B --> D
    C --> E
    D --> F
    E --> F
    F -- "submit()" --> G
    G -- "send()" --> H
```
**Sources:** [rust/metering/src/core.rs:136-203](), [rust/metering/src/receiver.rs:7-33]()

### Key Components

1.  **Contexts**: Structures like `CollectionReadContext`, `CollectionWriteContext`, and `CollectionForkContext` hold the metrics for a specific operation. These contexts use `MeteringAtomicU64` to ensure thread-safe updates to counters during request execution [rust/metering/src/core.rs:99-105](), [rust/metering/src/core.rs:160-177]().
2.  **Capabilities**: Traits defined via the `initialize_metering!` macro (e.g., `LogSizeBytes`, `QueryEmbeddingCount`) define what can be measured [rust/metering/src/core.rs:30-87]().
3.  **MeterEvent**: A top-level enum that wraps various contexts for serialization and transmission [rust/metering/src/lib.rs:7-13]().
4.  **Receiver**: A global `OnceLock` named `METER_EVENT_RECEIVER` holds a boxed trait object capable of receiving `MeterEvent` messages, typically a `chroma_system` component [rust/metering/src/receiver.rs:7-19]().

## MeterEvent Types and Capabilities

The system tracks several dimensions of usage, categorized by the action type.

### Read Actions
Tracked via `ReadAction` enum: `Count`, `Get`, `GetForDelete`, `Query`, and `Search` [rust/metering/src/core.rs:13-19]().

| Capability | Context | Description |
| :--- | :--- | :--- |
| `FtsQueryLength` | `CollectionReadContext` | Number of trigram tokens in a full-text search [rust/metering/src/core.rs:45-47]() |
| `MetadataPredicateCount` | `CollectionReadContext` | Number of predicates in a `WHERE` clause [rust/metering/src/core.rs:51-53]() |
| `QueryEmbeddingCount` | `CollectionReadContext` | Length of the query vector [rust/metering/src/core.rs:57-59]() |
| `PulledLogSizeBytes` | `CollectionReadContext` | Bytes pulled from the log during a read [rust/metering/src/core.rs:63-65]() |
| `ReturnBytes` | `CollectionReadContext` | Total bytes returned to the client [rust/metering/src/core.rs:69-71]() |

### Write Actions
Tracked via `WriteAction` enum: `Add`, `Delete`, `Update`, and `Upsert` [rust/metering/src/core.rs:23-28]().

| Capability | Context | Description |
| :--- | :--- | :--- |
| `LogSizeBytes` | `CollectionWriteContext` | Size of data written to the WAL [rust/metering/src/core.rs:39-41]() |
| `LatestCollectionLogicalSizeBytes` | `CollectionForkContext` | Logical size of the collection in bytes [rust/metering/src/core.rs:33-35]() |

**Sources:** [rust/metering/src/core.rs:11-71](), [rust/metering/src/core.rs:89-203]()

## Implementation Details

### Metering Types
To handle asynchronous updates and serialization, the system uses specialized wrappers:
*   `MeteringAtomicU64`: A wrapper around `Arc<AtomicU64>` that implements `Serialize` and `Deserialize`, allowing counters to be shared across threads and then captured at the end of an operation [rust/metering/src/types.rs:15-58]().
*   `MeteringInstant`: A wrapper around `Arc<RwLock<Instant>>` used for tracking request start and finish times [rust/metering/src/types.rs:62-85]().

### Event Submission
The `MeterEvent::submit()` method is the primary entry point for sending data to the telemetry backend. It retrieves the global `METER_EVENT_RECEIVER` and sends the event as a message within the `chroma-system` actor framework [rust/metering/src/receiver.rs:21-33]().

## Product Telemetry and OpenTelemetry

In addition to granular metering, Chroma utilizes OpenTelemetry for broader system observability across Rust and Python components.

### Rust OpenTelemetry Initialization
The `chroma-tracing` crate provides `init_otel_layer` and `init_global_filter_layer` to configure tracing and metrics for Rust services [rust/tracing/src/init_tracer.rs:130-199](). It includes runtime metrics for the Tokio executor via `register_runtime_metrics` [rust/tracing/src/init_tracer.rs:201-203]().

**Rust Observability Setup**
```mermaid
graph TD
    subgraph "chroma-tracing (Rust)"
        IT["init_tracer.rs"]
        ITL["init_otel_layer()"]
        IGF["init_global_filter_layer()"]
        RM["register_runtime_metrics()"]
    end

    subgraph "External Providers"
        OTLP["OTLP Endpoint"]
        JAG["Jaeger / Collector"]
    end

    ITL -- "SpanExporter" --> OTLP
    ITL -- "MetricExporter" --> OTLP
    RM -- "Gauges" --> OTLP
```
**Sources:** [rust/tracing/src/init_tracer.rs:130-203](), [rust/tracing/Cargo.toml:9-31]()

### Python Layer Instrumentation
The Python FastAPI server uses `opentelemetry-python` to track request spans. The `OpenTelemetryClient` component initializes the tracer based on system settings [chromadb/telemetry/opentelemetry/__init__.py:47-59]().

**Telemetry Initialization Flow**
```mermaid
graph LR
    subgraph "chromadb.config"
        S["System Settings"]
    end

    subgraph "chromadb.telemetry.opentelemetry"
        C["OpenTelemetryClient"]
        I["otel_init()"]
        G["OpenTelemetryGranularity"]
        T["trace_method() Decorator"]
    end

    S --> C
    C -- "calls" --> I
    I -- "configures" --> G
    T -- "checks" --> G
```
**Sources:** [chromadb/telemetry/opentelemetry/__init__.py:19-101](), [chromadb/telemetry/opentelemetry/fastapi.py:6-10]()

### Granularity Levels
The system supports four levels of OpenTelemetry granularity, defined in `OpenTelemetryGranularity`:
*   `NONE`: No spans emitted.
*   `OPERATION`: Spans for high-level operations.
*   `OPERATION_AND_SEGMENT`: Includes internal segment-level operations.
*   `ALL`: Spans for almost every method call.

The `trace_method` decorator uses these levels to determine whether to wrap a function call in a span [chromadb/telemetry/opentelemetry/__init__.py:19-44](), [chromadb/telemetry/opentelemetry/__init__.py:106-161]().

## Collection Statistics
Chroma supports automatic metadata frequency tracking via the `attached_functions` system. The `statistics` function computes value counts for metadata keys during compaction [chromadb/utils/statistics.py:51-81]().

*   `attach_statistics_function`: Registers a `STATISTICS_FUNCTION` to a collection, outputting results to a separate collection [chromadb/utils/statistics.py:51-81]().
*   `get_statistics`: Retrieves the computed frequency counts and total record count [chromadb/utils/statistics.py:126-186]().

**Sources:** [chromadb/utils/statistics.py:1-202](), [chromadb/test/distributed/test_statistics_wrapper.py:29-110]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [chromadb/__init__.py](chromadb/__init__.py)
- [chromadb/test/api/test_schema.py](chromadb/test/api/test_schema.py)
- [chromadb/test/api/test_schema_e2e.py](chromadb/test/api/test_schema_e2e.py)
- [chromadb/test/property/test_fork.py](chromadb/test/property/test_fork.py)
- [clients/new-js/packages/chromadb/package.json](clients/new-js/packages/chromadb/package.json)
- [clients/new-js/packages/chromadb/src/api/sdk.gen.ts](clients/new-js/packages/chromadb/src/api/sdk.gen.ts)
- [clients/new-js/packages/chromadb/src/api/types.gen.ts](clients/new-js/packages/chromadb/src/api/types.gen.ts)
- [deployments/aws/chroma.cf.json](deployments/aws/chroma.cf.json)
- [deployments/azure/chroma.tfvars.tf](deployments/azure/chroma.tfvars.tf)
- [deployments/azure/main.tf](deployments/azure/main.tf)
- [deployments/gcp/chroma.tfvars](deployments/gcp/chroma.tfvars)
- [deployments/gcp/main.tf](deployments/gcp/main.tf)
- [idl/chromadb/proto/logservice.proto](idl/chromadb/proto/logservice.proto)
- [rust/api-types/Cargo.toml](rust/api-types/Cargo.toml)
- [rust/api-types/src/get.rs](rust/api-types/src/get.rs)
- [rust/api-types/src/lib.rs](rust/api-types/src/lib.rs)
- [rust/chroma/Cargo.toml](rust/chroma/Cargo.toml)
- [rust/error/Cargo.toml](rust/error/Cargo.toml)
- [rust/frontend/Cargo.toml](rust/frontend/Cargo.toml)
- [rust/frontend/src/lib.rs](rust/frontend/src/lib.rs)
- [rust/frontend/src/types/errors.rs](rust/frontend/src/types/errors.rs)
- [rust/index/src/hnsw.rs](rust/index/src/hnsw.rs)
- [rust/index/src/hnsw_provider.rs](rust/index/src/hnsw_provider.rs)
- [rust/index/src/spann/types.rs](rust/index/src/spann/types.rs)
- [rust/index/src/types.rs](rust/index/src/types.rs)
- [rust/log-service/proptest-regressions/lib.txt](rust/log-service/proptest-regressions/lib.txt)
- [rust/log-service/src/lib.rs](rust/log-service/src/lib.rs)
- [rust/log/src/grpc_log.rs](rust/log/src/grpc_log.rs)
- [rust/log/src/log.rs](rust/log/src/log.rs)
- [rust/segment/Cargo.toml](rust/segment/Cargo.toml)
- [rust/segment/src/distributed_hnsw.rs](rust/segment/src/distributed_hnsw.rs)
- [rust/segment/src/distributed_spann.rs](rust/segment/src/distributed_spann.rs)
- [rust/segment/src/lib.rs](rust/segment/src/lib.rs)
- [rust/segment/src/local_hnsw.rs](rust/segment/src/local_hnsw.rs)
- [rust/segment/src/local_segment_manager.rs](rust/segment/src/local_segment_manager.rs)
- [rust/types/Cargo.toml](rust/types/Cargo.toml)
- [rust/types/src/collection_schema.rs](rust/types/src/collection_schema.rs)
- [rust/types/src/lib.rs](rust/types/src/lib.rs)
- [rust/types/src/validators.rs](rust/types/src/validators.rs)
- [rust/wal3/src/bin/wal3-construct-garbage-from-manifest.rs](rust/wal3/src/bin/wal3-construct-garbage-from-manifest.rs)
- [rust/wal3/src/copy.rs](rust/wal3/src/copy.rs)
- [rust/wal3/src/gc.rs](rust/wal3/src/gc.rs)
- [rust/wal3/src/lib.rs](rust/wal3/src/lib.rs)
- [rust/wal3/src/manifest.rs](rust/wal3/src/manifest.rs)
- [rust/wal3/src/reader.rs](rust/wal3/src/reader.rs)
- [rust/wal3/src/writer.rs](rust/wal3/src/writer.rs)
- [rust/worker/Cargo.toml](rust/worker/Cargo.toml)
- [rust/worker/benches/spann.rs](rust/worker/benches/spann.rs)

</details>



This page provides a comprehensive glossary of codebase-specific terms, architectural concepts, and domain jargon used within the ChromaDB repository. It serves as a technical reference for onboarding engineers to understand how high-level concepts map to the Rust and Python implementation.

## Core Domain Entities

### Collection
The primary organizational unit in Chroma. A collection contains embeddings, metadata, and documents. In the code, it is represented by the `Collection` struct which includes a unique `id` (UUID), a `name`, and `metadata`.
*   **Implementation**: `Collection` struct in [rust/types/src/lib.rs:1-50]().
*   **Python API**: [chromadb/api/models/Collection.py:1-100]().
*   **Schema**: Collections can now be configured with a strict `Schema` defining index types for specific keys. [rust/types/src/collection_schema.rs:131-157]().

### Segment
A fundamental unit of storage and indexing. Chroma partitions collection data into different types of segments to optimize for specific access patterns.
*   **Vector Segment**: Stores and indexes dense embeddings (e.g., using HNSW).
*   **Metadata Segment**: Stores key-value metadata associated with records.
*   **Record Segment**: Stores the raw documents and original IDs.
*   **Code Pointer**: `Segment` struct in [rust/types/src/lib.rs:83]().

### Tenant & Database
Chroma supports multi-tenancy. A **Tenant** is the top-level container, which contains multiple **Databases**. Each database then contains multiple **Collections**.
*   **Code Pointer**: `Tenant` and `Database` types in [rust/types/src/lib.rs:83]().

---

## System Components

### SysDB (System Database)
The catalog service responsible for storing the ground truth of the system's state, including the existence of tenants, databases, collections, and the mapping of collections to segments.
*   **Implementations**:
    *   `SqliteSysDb`: Used for local/single-node deployments [rust/sysdb/src/sqlite.rs:1-100]().
    *   `GrpcSysDb`: A client that communicates with a remote SysDB service [rust/sysdb/src/sysdb.rs:104-108]().
    *   `RustSysDb`: A native Rust implementation using Google Spanner as a backend for multi-region deployments. [rust/log-service/src/lib.rs:15-16](), [rust/log-service/src/lib.rs:48-51]().

### Log Service (WAL3)
The Write-Ahead Log (WAL) service. All writes (inserts, updates, deletes) are first appended to the Log Service before being "compacted" into permanent storage.
*   **WAL3**: The third generation of Chroma's log implementation, utilizing S3/Object Storage for persistence and Parquet for log fragments.
*   **Code Pointer**: `LogWriter` and `LogReader` in [rust/wal3/src/writer.rs:71-85]() and [rust/wal3/src/reader.rs:1-50]().

### Compactor
A background service that pulls records from the **Log Service**, applies them to the existing **Segments**, and produces new versions of the segments.
*   **Logic**: Orchestrated by the `CompactionManager` [rust/worker/src/compactor/compaction_manager.rs:115-130]().
*   **Data Flow**: Pulls logs -> Materializes records -> Rebuilds Indexes -> Flushes to Blockstore.

### Blockstore
A storage abstraction that manages data in immutable "blocks" (typically Arrow-formatted). It is used by segments to store large-scale vector and metadata indices.
*   **Code Pointer**: `BlockfileProvider` in [rust/blockstore/src/arrow/provider.rs:1-50]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **HNSW** | Hierarchical Navigable Small World. The primary algorithm for approximate nearest neighbor search. | [rust/index/src/hnsw.rs:1-100]() |
| **SPANN** | A hybrid vector index designed for billion-scale datasets, combining IVF and HNSW. It manages "Posting Lists" (PL) for clusters. | [rust/index/src/spann/types.rs:49-79]() |
| **OCC** | Optimistic Concurrency Control. Used via `OccReadToken` to ensure consistency during distributed reads. | [rust/api-types/src/lib.rs:1-11]() |
| **CMEK** | Customer Managed Encryption Key. Used for encrypting data at rest in the storage layer. | [rust/types/src/api_types.rs:17-17]() |
| **FTS** | Full Text Search. Usually refers to the Tantivy-based or bitmap-based text indexing. | [rust/types/src/collection_schema.rs:145-145]() |
| **MDAC** | Multi-Dimensional Admission Control. A system for circuit-breaking and rate-limiting based on resource usage. | [rust/worker/Cargo.toml:48-48]() |

---

## Data Flow Diagrams

### Write Path: From Client to Log
This diagram bridges the Natural Language concept of "Upserting data" to the specific Code Entities involved in the write path.

```mermaid
graph TD
    subgraph "Python Client Space"
        A["Collection.upsert()"] -- "HTTP/gRPC" --> B["FastAPI / Rust Frontend"]
    end

    subgraph "Frontend Server Space"
        B -- "validate_name()" --> C["ServiceBasedFrontend"]
        C -- "push_logs()" --> D["Log (Client Wrapper)"]
    end

    subgraph "Log Service Space (WAL3)"
        D -- "gRPC: PushLogs" --> E["LogServiceServer"]
        E -- "append()" --> F["LogWriter"]
        F -- "upload_fragment()" --> G["S3/Object Storage (Parquet)"]
    end
```
**Sources**: [rust/frontend/src/lib.rs:1-50](), [rust/log-service/src/lib.rs:26-37](), [rust/wal3/src/writer.rs:71-85]().

### Compaction Workflow: Log to Blockstore
This diagram shows how the `Compactor` transforms transient log entries into permanent, indexed storage.

```mermaid
graph LR
    subgraph "Compaction Orchestration"
        H["CompactionManager"] -- "spawn" --> I["CompactionTask"]
        I -- "execute" --> J["ApplyLogsOrchestrator"]
    end

    subgraph "Data Transformation"
        J -- "PullLogs" --> K["LogReader (WAL3)"]
        K -- "records" --> L["RecordSegmentWriter"]
        L -- "build index" --> M["HnswIndexProvider"]
        M -- "flush blocks" --> N["BlockfileProvider"]
    end

    subgraph "Persistence"
        N -- "write" --> O["Storage (S3/Local)"]
    end
```
**Sources**: [rust/worker/src/compactor/compaction_manager.rs:115-120](), [rust/blockstore/src/arrow/provider.rs:1-20](), [rust/wal3/src/reader.rs:1-50](), [rust/index/src/hnsw_provider.rs:52-56]().

---

## Detailed Implementation Concepts

### Attached Functions
Functions that are triggered automatically during the compaction process. They can be used for generating statistics, revision history, or custom processing.
*   **Built-in types**: `statistics`, `revision_history`, `count_to_file_async`.
*   **Code Pointer**: `AttachedFunction` enum in [rust/types/src/api_types.rs:10-16]().

### Memberlist
A service discovery mechanism used in distributed deployments to keep track of healthy nodes in the cluster.
*   **Code Pointer**: `Memberlist` trait in [rust/memberlist/src/memberlist_provider.rs:1-50]().
*   **Client Manager**: Handles node assignment and tiering (e.g., `Tier::Log`). [rust/log/src/grpc_log.rs:10-16]().

### Metadata Expression System
Chroma uses a specific internal representation for filters (`where` and `where_document` clauses).
*   **Code Pointer**: `Where` and `WhereDocument` enums in [rust/types/src/api_types.py:30-33]() (Python) and [rust/types/src/metadata.rs:15-16]() (Rust).

### Sparse Vector Support
Chroma supports sparse embeddings (e.g., BM25, SPLADE) which are indexed using a specialized `SparseVectorIndex`.
*   **Implementation**: `SparseVector` type in [rust/api-types/src/lib.rs:11]().
*   **Indexing**: `SparseVectorIndexConfig` in [rust/types/src/collection_schema.py:43-43]().

**Sources**:
*   [rust/types/src/lib.rs]()
*   [rust/sysdb/src/sysdb.rs]()
*   [rust/wal3/src/lib.rs]()
*   [rust/wal3/src/writer.rs]()
*   [rust/log-service/src/lib.rs]()
*   [rust/worker/src/compactor/compaction_manager.rs]()
*   [rust/frontend/src/lib.rs]()
*   [rust/blockstore/src/arrow/provider.rs]()
*   [rust/index/src/hnsw_provider.rs]()
*   [rust/types/src/collection_schema.rs]()
*   [rust/log/src/grpc_log.rs]()