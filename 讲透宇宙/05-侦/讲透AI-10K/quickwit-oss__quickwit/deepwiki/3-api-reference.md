<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/quickwit · page 3 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/reference/rest-api.md](docs/reference/rest-api.md)
- [quickwit/quickwit-cli/src/cli.rs](quickwit/quickwit-cli/src/cli.rs)
- [quickwit/quickwit-cli/src/cli_doc_ext.toml](quickwit/quickwit-cli/src/cli_doc_ext.toml)
- [quickwit/quickwit-cli/src/generate_markdown.rs](quickwit/quickwit-cli/src/generate_markdown.rs)
- [quickwit/quickwit-cli/src/index.rs](quickwit/quickwit-cli/src/index.rs)
- [quickwit/quickwit-cli/src/lib.rs](quickwit/quickwit-cli/src/lib.rs)
- [quickwit/quickwit-cli/src/main.rs](quickwit/quickwit-cli/src/main.rs)
- [quickwit/quickwit-cli/src/service.rs](quickwit/quickwit-cli/src/service.rs)
- [quickwit/quickwit-cli/src/source.rs](quickwit/quickwit-cli/src/source.rs)
- [quickwit/quickwit-cli/src/split.rs](quickwit/quickwit-cli/src/split.rs)
- [quickwit/quickwit-cli/src/tool.rs](quickwit/quickwit-cli/src/tool.rs)
- [quickwit/quickwit-cli/tests/cli.rs](quickwit/quickwit-cli/tests/cli.rs)
- [quickwit/quickwit-cli/tests/helpers.rs](quickwit/quickwit-cli/tests/helpers.rs)
- [quickwit/quickwit-integration-tests/src/test_utils/cluster_sandbox.rs](quickwit/quickwit-integration-tests/src/test_utils/cluster_sandbox.rs)
- [quickwit/quickwit-rest-client/Cargo.toml](quickwit/quickwit-rest-client/Cargo.toml)
- [quickwit/quickwit-rest-client/src/models.rs](quickwit/quickwit-rest-client/src/models.rs)
- [quickwit/quickwit-rest-client/src/rest_client.rs](quickwit/quickwit-rest-client/src/rest_client.rs)
- [quickwit/quickwit-serve/src/build_info.rs](quickwit/quickwit-serve/src/build_info.rs)
- [quickwit/quickwit-serve/src/cluster_api/rest_handler.rs](quickwit/quickwit-serve/src/cluster_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/format.rs](quickwit/quickwit-serve/src/format.rs)
- [quickwit/quickwit-serve/src/index_api/rest_handler.rs](quickwit/quickwit-serve/src/index_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/indexing_api/rest_handler.rs](quickwit/quickwit-serve/src/indexing_api/rest_handler.rs)
- [quickwit/quickwit-serve/src/node_info_handler.rs](quickwit/quickwit-serve/src/node_info_handler.rs)

</details>



This page documents Quickwit's external and internal API surface: REST endpoints for client applications, gRPC services for inter-node communication, CLI commands for operations, and observability integrations. For details on individual services' internal architecture, see [Core Services](#2). For configuration of API-related settings, see [Configuration](#4).

---

## API Architecture Overview

Quickwit exposes three primary API interfaces:

1. **REST API** (`/api/v1/*`): HTTP/JSON endpoints for external clients (search, ingest, index management).
2. **gRPC Services**: Internal service-to-service communication with load balancing and retries.
3. **CLI**: Command-line interface for operational tasks and local development.

The `quickwit-serve` crate acts as the unified API gateway, routing requests to appropriate backend services. The REST API is built using the `warp` framework, while gRPC services utilize `tonic`.

```mermaid
graph TB
    subgraph "External Clients"
        HTTPClient["HTTP/REST Clients"]
        CLIClient["CLI Tool (quickwit-cli)"]
        ESClient["Elasticsearch Clients"]
    end
    
    subgraph "API Gateway - quickwit-serve"
        RestServer["Warp REST Server"]
        GrpcServer["Tonic gRPC Server"]
        RestRoutes["rest_handler.rs"]
    end
    
    subgraph "REST API Handlers"
        SearchAPI["search_api"]
        IngestAPI["ingest_api"]
        IndexAPI["index_api/rest_handler.rs"]
        ClusterAPI["cluster_api"]
    end
    
    subgraph "gRPC Service Adapters"
        SearchGrpc["SearchServiceServer"]
        MetastoreGrpc["MetastoreServiceServer"]
        IndexingGrpc["IndexingServiceServer"]
        IngesterGrpc["IngesterServiceServer"]
    end
    
    subgraph "Backend Services"
        SearchService["SearchService"]
        MetastoreService["MetastoreService"]
        IndexingService["IndexingService"]
        IngesterService["IngesterPool"]
    end
    
    HTTPClient --> RestServer
    ESClient --> RestServer
    CLIClient --> RestServer
    
    RestServer --> RestRoutes
    
    RestRoutes --> SearchAPI
    RestRoutes --> IngestAPI
    RestRoutes --> IndexAPI
    RestRoutes --> ClusterAPI
    
    IndexAPI --> MetastoreService
    IngestAPI --> IngesterService
    
    GrpcServer --> SearchGrpc
    GrpcServer --> MetastoreGrpc
    GrpcServer --> IndexingGrpc
    GrpcServer --> IngesterGrpc
    
    SearchGrpc --> SearchService
    MetastoreGrpc --> MetastoreService
    IndexingGrpc --> IndexingService
```

**Sources:** [quickwit/quickwit-serve/src/index_api/rest_handler.rs:85-120](), [quickwit/quickwit-cli/src/lib.rs:123-141]()

---

## REST API

The REST API is the primary interface for external integrations. All endpoints are versioned and prefixed with `api/v1/` [docs/reference/rest-api.md:6-10]().

### OpenAPI and Documentation
Quickwit provides an OpenAPI 3.0 specification available at `/openapi.json` and an interactive Swagger UI at `/ui/api-playground` [docs/reference/rest-api.md:11-13](). The API documentation is generated using `utoipa` [quickwit/quickwit-serve/src/index_api/rest_handler.rs:48-67]().

### Core Endpoints

| Category | Endpoint | Method | Description |
|----------|----------|--------|-------------|
| **Search** | `/api/v1/{index_id}/search` | GET/POST | Search documents in an index [docs/reference/rest-api.md:37-51]() |
| **Ingest** | `/api/v1/{index_id}/ingest` | POST | Ingest NDJSON documents [docs/reference/rest-api.md:120-128]() |
| **Index** | `/api/v1/indexes` | POST | Create a new index [quickwit/quickwit-serve/src/index_api/rest_handler.rs:51]() |
| **Index** | `/api/v1/indexes/{index_id}` | DELETE | Delete an index [quickwit/quickwit-serve/src/index_api/rest_handler.rs:54]() |
| **Source** | `/api/v1/indexes/{index_id}/sources` | POST | Add a source to an index [quickwit/quickwit-serve/src/index_api/rest_handler.rs:59]() |

For detailed documentation, see [REST API](#3.1).

---

## Elasticsearch API Compatibility

Quickwit provides a compatibility layer for Elasticsearch clients, allowing them to interact with Quickwit without significant code changes. This includes support for the `_search` and `_bulk` endpoints [docs/reference/rest-api.md:127-132]().

For details, see [Elasticsearch API Compatibility](#3.2).

---

## CLI Reference

The `quickwit` binary serves as a multi-purpose tool for starting services and performing administrative tasks.

### Command Structure
The CLI is organized into several high-level commands [docs/reference/cli.md:56-61]():
- `run`: Starts a Quickwit node with specified services (indexer, searcher, metastore, etc.) [quickwit/quickwit-cli/src/service.rs:36-46]().
- `index`: Manages index lifecycles (create, update, delete, clear, describe) [quickwit/quickwit-cli/src/index.rs:50-126]().
- `source`: Manages data sources (Kafka, S3, etc.) [quickwit/quickwit-cli/src/source.rs:33-152]().
- `split`: Inspects and manages index splits [quickwit/quickwit-cli/src/index.rs:111-120]().
- `tool`: Utility commands like `local-ingest`, `local-search`, and `gc` (garbage collection) [quickwit/quickwit-cli/src/tool.rs:66-145]().

### Global Options
Common options across CLI commands include `--endpoint` (default: `http://127.0.0.1:7280`), `--timeout`, and `--config` (default: `config/quickwit.yaml`) [quickwit/quickwit-cli/src/lib.rs:78-109]().

For details, see [CLI Reference](#3.3).

---

## gRPC Services

Internal communication between nodes is handled via gRPC. This provides high-performance, typed interfaces for distributed operations.

### Key Services and Methods

| Service | Role | Key Methods |
|---------|------|-------------|
| `SearchService` | Distributed Search | `Search`, `FetchDocs` |
| `MetastoreService` | Metadata Management | `GetIndexMetadata`, `ListSplits`, `StageSplits` [quickwit/quickwit-cli/tests/cli.rs:38-45]() |
| `IndexingService` | Pipeline Control | `SpawnPipeline`, `DetachIndexingPipeline` [quickwit/quickwit-cli/src/tool.rs:40-44]() |
| `ControlPlaneService` | Orchestration | Task assignment and shard management |

The gRPC server typically listens on the REST port + 1 (default `7281`) [docs/reference/cli.md:99]().

For details, see [gRPC Services](#3.4).

---

## Observability Integration

Quickwit is built with observability as a first-class citizen, integrating with standard tools for monitoring and debugging.

### Metrics, Tracing, and Logging
- **Prometheus Metrics**: Exposed via the `/metrics` endpoint on the REST server [quickwit/quickwit-cli/src/main.rs:77]().
- **OpenTelemetry (OTLP)**: Support for exporting traces and logs to OTLP-compatible collectors [quickwit/quickwit-cli/src/main.rs:119-126]().
- **Jaeger**: Integration for distributed tracing visualization [quickwit/quickwit-integration-tests/src/test_utils/cluster_sandbox.rs:33]().
- **Tokio Console**: Support for runtime debugging via `QW_ENABLE_TOKIO_CONSOLE` [quickwit/quickwit-cli/src/lib.rs:63]().

### Bridge: Natural Language to Code Entity Space

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Search["Search Request"]
        Ingest["Data Ingestion"]
        Metadata["Index Metadata"]
        Maintenance["Garbage Collection"]
    end

    subgraph "Code Entities (API Reference)"
        SearchAPI["SearchIndexArgs<br/>quickwit-cli/src/index.rs"]
        IngestAPI["LocalIngestDocsArgs<br/>quickwit-cli/src/tool.rs"]
        MetastoreAPI["MetastoreServiceClient<br/>quickwit-proto/src/metastore.rs"]
        GCAPI["GarbageCollectIndexArgs<br/>quickwit-cli/src/tool.rs"]
        
        SearchRoute["api/v1/{index}/search<br/>rest-api.md"]
        IngestRoute["api/v1/{index}/ingest<br/>rest-api.md"]
    end

    Search --> SearchAPI
    Search --> SearchRoute
    Ingest --> IngestAPI
    Ingest --> IngestRoute
    Metadata --> MetastoreAPI
    Maintenance --> GCAPI
```

**Sources:** [quickwit/quickwit-cli/src/index.rs:152](), [quickwit/quickwit-cli/src/tool.rs:71](), [quickwit/quickwit-cli/src/tool.rs:140](), [docs/reference/rest-api.md:37-120]()

For details, see [Observability Integration](#3.5).

---

