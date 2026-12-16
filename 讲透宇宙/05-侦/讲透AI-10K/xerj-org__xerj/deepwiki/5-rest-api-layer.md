<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 5 REST API Layer · fetched 2026-11-19 -->

# REST API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-api/src/error.rs](engine/crates/xerj-api/src/error.rs)
- [engine/crates/xerj-api/src/es_compat.rs](engine/crates/xerj-api/src/es_compat.rs)
- [engine/crates/xerj-api/src/native.rs](engine/crates/xerj-api/src/native.rs)
- [engine/crates/xerj-api/src/router.rs](engine/crates/xerj-api/src/router.rs)
- [engine/crates/xerj-api/src/state.rs](engine/crates/xerj-api/src/state.rs)
- [engine/crates/xerj-common/src/error.rs](engine/crates/xerj-common/src/error.rs)
- [engine/crates/xerj-engine/src/aggs.rs](engine/crates/xerj-engine/src/aggs.rs)
- [engine/crates/xerj-engine/src/engine.rs](engine/crates/xerj-engine/src/engine.rs)
- [engine/crates/xerj-engine/src/fast_aggs.rs](engine/crates/xerj-engine/src/fast_aggs.rs)
- [engine/crates/xerj-engine/src/index.rs](engine/crates/xerj-engine/src/index.rs)
- [engine/crates/xerj-engine/src/memtable.rs](engine/crates/xerj-engine/src/memtable.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap.rs](engine/crates/xerj-engine/tests/agg_bucket_cap.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs](engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs)
- [engine/crates/xerj-engine/tests/agg_memory_budget.rs](engine/crates/xerj-engine/tests/agg_memory_budget.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs](engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs](engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs)
- [engine/crates/xerj-engine/tests/integration.rs](engine/crates/xerj-engine/tests/integration.rs)

</details>



XERJ exposes its functionality through two primary HTTP API surfaces, built using the Axum web framework. These APIs share a common middleware stack and a unified `AppState` for managing configuration, engine access, and metrics. This page provides a high-level overview of these API layers and their components, with links to dedicated child pages for in-depth details.

The two main HTTP routers are:
- **Native REST API**: Listens on port `:8080` and provides a clean, XERJ-specific API.
- **Elasticsearch-Compatible API**: Listens on port `:9200` and aims for drop-in compatibility with Elasticsearch 8.x.

Additionally, a gRPC service is available on port `:8081` for high-performance, structured interactions.

## Architecture Overview

The `xerj-api` crate is responsible for constructing and managing these API layers. Both HTTP routers share a single `AppState` instance, which is wrapped in an `Arc` for efficient sharing across asynchronous tasks. This `AppState` holds references to the global `Config`, the `Engine` instance, and `Metrics` collectors.

```mermaid
graph TD
    subgraph "xerj-server (main.rs)"
        A[TCP Listener :8080] --> R1(Native Router)
        B[TCP Listener :9200] --> R2(ES-Compat Router)
        C[TCP Listener :8081] --> R3(gRPC Service)
    end

    subgraph "xerj-api (lib.rs)"
        R1 -- "build_native_router()" --> AppState
        R2 -- "build_es_compat_router()" --> AppState
        R3 -- "GrpcService::new()" --> AppState
    end

    subgraph "Shared State"
        AppState["AppState (Arc-shared)"]
        AppState -- "Config" --> Config[Config]
        AppState -- "Engine" --> Engine[Engine]
        AppState -- "Metrics" --> Metrics[Metrics]
    end

    subgraph "xerj-engine"
        Engine
    end

    style AppState fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [engine/crates/xerj-server/src/main.rs:7-9](), [engine/crates/xerj-api/src/router.rs:3-9]()

The `xerj-server` binary orchestrates the startup of these listeners. It parses CLI arguments, loads configuration, and initializes the `Engine` and `AppState` before launching the Axum servers and the Tonic gRPC server concurrently [engine/crates/xerj-server/src/main.rs:7-9](). Graceful shutdown is handled for `SIGTERM` and `SIGINT` signals [engine/crates/xerj-server/src/main.rs:11]().

Sources: [engine/crates/xerj-server/src/main.rs:7-11]()

## Native REST API

The native REST API, exposed on port `:8080`, offers a streamlined interface for XERJ's core functionalities. It is built using `build_native_router` [engine/crates/xerj-api/src/router.rs:39](). This API surface is designed to be clean and XERJ-specific, avoiding the complexities and historical baggage of Elasticsearch's API.

Key functionalities include:
- **Index Management**: Creating, retrieving, and deleting indices [engine/crates/xerj-api/src/native.rs:149-237]().
- **Document Ingest**: Single document, batch, logs, OTLP, and syslog ingest [engine/crates/xerj-api/src/native.rs:44-48]().
- **Turbo-Ingest**: An optimized path for high-throughput batched parallel ingest [engine/crates/xerj-api/src/router.rs:90]().
- **Search**: Using the `NativeSearchRequest` for querying [engine/crates/xerj-api/src/native.rs:51-64]().
- **Schema Management**: Retrieving and evolving index schemas [engine/crates/xerj-api/src/native.rs:138-141]().
- **Administrative Endpoints**: Flushing indices, performing backups, and managing slow query logs [engine/crates/xerj-api/src/router.rs:128-138]().
- **Observability**: Health checks, readiness probes, cluster health, and Prometheus metrics [engine/crates/xerj-api/src/router.rs:107-126]().

For a detailed breakdown of all endpoints and their usage, see [Native REST API](#5.2).

Sources: [engine/crates/xerj-api/src/router.rs:39-64](), [engine/crates/xerj-api/src/native.rs:1-28](), [engine/crates/xerj-api/src/native.rs:44-64](), [engine/crates/xerj-api/src/native.rs:138-237]()

## Elasticsearch-Compatible API

The Elasticsearch-compatible API, listening on port `:9200`, aims to provide a near-complete drop-in replacement for Elasticsearch 8.x. It is constructed via `build_es_compat_router` [engine/crates/xerj-api/src/router.rs:200](). This API surface is crucial for integrating XERJ with existing tools and ecosystems that expect an Elasticsearch-like interface, such as Kibana or Beats.

It supports a wide range of Elasticsearch APIs, including:
- Cluster health and `_cat` APIs [engine/crates/xerj-api/src/es_compat.rs:146-151]().
- Document CRUD operations [engine/crates/xerj-api/src/es_compat.rs:190-195]().
- Search (`_search`, `_msearch`, `_scroll`) [engine/crates/xerj-api/src/es_compat.rs:200-205]().
- Bulk operations (`_bulk`) [engine/crates/xerj-api/src/es_compat.rs:210-215]().
- Security APIs (`_security/api_key`) [engine/crates/xerj-api/src/es_compat.rs:220-225]().
- Index Lifecycle Management (ILM) and Index State Management (ISM) [engine/crates/xerj-api/src/router.rs:230-235]().
- Machine Learning (ML) APIs [engine/crates/xerj-api/src/router.rs:240-245]().
- Compatibility resolution for OpenSearch vs. Elasticsearch identity, handled by `resolve_compat_version` [engine/crates/xerj-api/src/es_compat.rs:78-116]().

XERJ maintains high conformance with the Elasticsearch YAML test harness, passing 1,366 out of 1,369 cases [engine/crates/xerj-engine/tests/es-compat-yaml/README.md](). For a comprehensive list of supported endpoints and their behavior, see [Elasticsearch-Compatible API](#5.1).

Sources: [engine/crates/xerj-api/src/router.rs:200-225](), [engine/crates/xerj-api/src/es_compat.rs:1-30](), [engine/crates/xerj-api/src/es_compat.rs:78-116](), [engine/crates/xerj-engine/tests/es-compat-yaml/README.md]()

## Middleware Stack

Both HTTP routers share a common middleware stack to handle cross-cutting concerns such as request tracing, CORS, and body limits.

```mermaid
graph TD
    A[Incoming Request] --> B{Request ID Injection}
    B --> C{Per-Request Tracing}
    C --> D{CORS Layer}
    D --> E{Request Decompression}
    E --> F{Body Limit}
    F --> G{Auth Middleware}
    G --> H{Authz Middleware}
    H --> I[Router (Native or ES-Compat)]
    I --> J[Handler]
```
Sources: [engine/crates/xerj-api/src/router.rs:19-25](), [engine/crates/xerj-api/src/router.rs:66-70]()

The middleware stack includes:
- **Request ID Injection**: Assigns a unique `Uuid` to each request for tracing [engine/crates/xerj-api/src/router.rs:25]().
- **Per-Request Tracing**: Utilizes `tower_http::trace::TraceLayer` for logging request and response details [engine/crates/xerj-api/src/router.rs:23-24]().
- **CORS Layer**: Configurable Cross-Origin Resource Sharing policies, built by `cors_layer` [engine/crates/xerj-api/src/router.rs:69]().
- **Request Decompression**: Handles compressed request bodies via `RequestDecompressionLayer` [engine/crates/xerj-api/src/router.rs:21]().
- **Body Limit**: Enforces `limits.max_body_bytes` to prevent excessively large request bodies via `DefaultBodyLimit` and `RequestBodyLimitLayer` [engine/crates/xerj-api/src/router.rs:20]().
- **Authentication Middleware (`auth_middleware`)**: Resolves the `Principal` (Superuser, Scoped, Unscoped, or Denied) based on API keys in the `Authorization` header [engine/crates/xerj-api/src/auth.rs:17-27](). This middleware is skipped for Kubernetes liveness and readiness probes [engine/crates/xerj-api/src/auth.rs:31-43]().
- **Authorization Middleware (`authz_middleware`)**: Determines what resources an authenticated `Principal` may access. It classifies the request path, identifies required privileges, extracts index targets from request bodies, and resolves aliases. This middleware is critical for enforcing security boundaries, especially for the reserved `.xerj-memory-*` namespace [engine/crates/xerj-api/src/authz.rs:1-110]().

For a deep dive into the security model, including `Principal` resolution, RBAC, and audit logging, see [Authentication, Authorization, and Audit](#5.3).

Sources: [engine/crates/xerj-api/src/router.rs:19-25](), [engine/crates/xerj-api/src/router.rs:69](), [engine/crates/xerj-api/src/auth.rs:17-43](), [engine/crates/xerj-api/src/authz.rs:1-110]()

## Shared AppState

The `AppState` struct [engine/crates/xerj-api/src/state.rs]() is central to the API layer, providing shared access to core components across all handlers. It is wrapped in an `Arc` to allow multiple asynchronous tasks to access it concurrently.

```mermaid
graph TD
    AppState["AppState"]
    AppState -- "Config" --> Config[Config]
    AppState -- "Engine" --> Engine[Engine]
    AppState -- "Metrics" --> Metrics[Metrics]
    AppState -- "ConsoleState" --> ConsoleState[ConsoleState]
    AppState -- "ClusterNode" --> ClusterNode[ClusterNode]
```
Sources: [engine/crates/xerj-api/src/state.rs:1-17]()

The `AppState` contains:
- `Config`: The global configuration settings for the XERJ instance [engine/crates/xerj-api/src/state.rs:15]().
- `Engine`: The core search engine instance, providing access to index management, search, and ingest functionalities [engine/crates/xerj-api/src/state.rs:16]().
- `Metrics`: A collection of Prometheus-compatible metrics for observability [engine/crates/xerj-api/src/state.rs:15]().
- `ConsoleState`: State related to the built-in web console [engine/crates/xerj-api/src/state.rs:17]().
- `ClusterNode`: Information and functionality related to the cluster [engine/crates/xerj-api/src/state.rs:17]().

This shared state ensures consistency and efficient resource utilization across the different API surfaces.

Sources: [engine/crates/xerj-api/src/state.rs:1-17]()

## gRPC Service

In addition to the HTTP REST APIs, XERJ offers a gRPC service on port `:8081` (h2c plaintext HTTP/2) [engine/crates/xerj-server/src/main.rs:9](). This service, `XerjSearch`, provides a high-performance, strongly-typed interface for interacting with the XERJ engine.

The `GrpcService` struct [engine/crates/xerj-server/src/grpc.rs:49]() acts as an adapter over the `Engine` methods, ensuring that gRPC clients receive identical semantics to the HTTP APIs. It includes RPCs for:
- `search`: Executing search queries [engine/crates/xerj-server/src/grpc.rs:100-105]().
- `index`: Ingesting single documents [engine/crates/xerj-server/src/grpc.rs:110-115]().
- `bulk_index`: Streaming bulk document ingest [engine/crates/xerj-server/src/grpc.rs:120-125]().
- `get_document`: Retrieving documents by ID [engine/crates/xerj-server/src/grpc.rs:130-135]().
- `delete_document`: Deleting documents by ID [engine/crates/xerj-server/src/grpc.rs:140-145]().
- `health`: Health checks [engine/crates/xerj-server/src/grpc.rs:150-155]().

The gRPC service also incorporates an authorization interceptor (`GrpcAuth`) to enforce the same security model as the HTTP APIs, ensuring that `Principal` permissions are respected [engine/crates/xerj-server/src/grpc.rs:60-67](). For more details on the gRPC service, its proto definitions, and authorization, see [gRPC Service](#5.4).

Sources: [engine/crates/xerj-server/src/main.rs:9](), [engine/crates/xerj-server/src/grpc.rs:1-15](), [engine/crates/xerj-server/src/grpc.rs:49-57](), [engine/crates/xerj-server/src/grpc.rs:60-67](), [engine/crates/xerj-server/src/grpc.rs:100-155]()

## WAL Tap and Index Lifecycle (ILM/ISM)

The API layer also exposes endpoints related to the Write-Ahead Log (WAL) Tap mechanism and Index Lifecycle Management (ILM/ISM). The WAL Tap allows for near-real-time push of filtered index subsets to external ES-compatible targets. The lifecycle engine manages indices through various phases (Hot/Warm/Cold/Delete) using an ISM state machine.

This functionality includes:
- **WAL Tap**: Configuring and managing external data pushes [engine/crates/xerj-api/src/wal_tap_api.rs]().
- **ILM/ISM**: Translating ILM policies into ISM states and managing index transitions [engine/crates/xerj-api/src/ism_api.rs]().
- **Delete Rails**: Safeguards to prevent accidental deletion of system indices.

For a detailed explanation of these features, refer to [WAL Tap and Index Lifecycle (ILM/ISM)](#5.5).

Sources: [engine/crates/xerj-api/src/ism_api.rs](), [engine/crates/xerj-api/src/wal_tap_api.rs]()

---

