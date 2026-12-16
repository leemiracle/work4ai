<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 4 API Layer · fetched 2026-11-19 -->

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

