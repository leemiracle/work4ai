<!-- source: DeepWiki mcp.deepwiki.com · repo influxdata/influxdb · page 5 APIs and Interfaces · fetched 2026-11-19 -->

# APIs and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [influxdb3/src/commands/create.rs](influxdb3/src/commands/create.rs)
- [influxdb3/src/commands/serve.rs](influxdb3/src/commands/serve.rs)
- [influxdb3/src/commands/update.rs](influxdb3/src/commands/update.rs)
- [influxdb3/tests/cli/api.rs](influxdb3/tests/cli/api.rs)
- [influxdb3/tests/cli/mod.rs](influxdb3/tests/cli/mod.rs)
- [influxdb3/tests/server/mod.rs](influxdb3/tests/server/mod.rs)
- [influxdb3_catalog/Cargo.toml](influxdb3_catalog/Cargo.toml)
- [influxdb3_catalog/src/catalog.rs](influxdb3_catalog/src/catalog.rs)
- [influxdb3_client/src/lib.rs](influxdb3_client/src/lib.rs)
- [influxdb3_processing_engine/Cargo.toml](influxdb3_processing_engine/Cargo.toml)
- [influxdb3_processing_engine/src/lib.rs](influxdb3_processing_engine/src/lib.rs)
- [influxdb3_processing_engine/src/manager.rs](influxdb3_processing_engine/src/manager.rs)
- [influxdb3_processing_engine/src/plugins.rs](influxdb3_processing_engine/src/plugins.rs)
- [influxdb3_py_api/Cargo.toml](influxdb3_py_api/Cargo.toml)
- [influxdb3_py_api/src/lib.rs](influxdb3_py_api/src/lib.rs)
- [influxdb3_py_api/src/system_py.rs](influxdb3_py_api/src/system_py.rs)
- [influxdb3_server/src/all_paths.rs](influxdb3_server/src/all_paths.rs)
- [influxdb3_server/src/http.rs](influxdb3_server/src/http.rs)
- [influxdb3_server/src/lib.rs](influxdb3_server/src/lib.rs)
- [influxdb3_server/tests/lib.rs](influxdb3_server/tests/lib.rs)
- [influxdb3_types/Cargo.toml](influxdb3_types/Cargo.toml)
- [influxdb3_types/src/http.rs](influxdb3_types/src/http.rs)
- [influxdb3_wal/Cargo.toml](influxdb3_wal/Cargo.toml)
- [influxdb3_wal/src/lib.rs](influxdb3_wal/src/lib.rs)
- [influxdb3_wal/src/object_store.rs](influxdb3_wal/src/object_store.rs)
- [influxdb3_write/src/lib.rs](influxdb3_write/src/lib.rs)
- [influxdb3_write/src/paths.rs](influxdb3_write/src/paths.rs)
- [influxdb3_write/src/persister.rs](influxdb3_write/src/persister.rs)
- [influxdb3_write/src/write_buffer/mod.rs](influxdb3_write/src/write_buffer/mod.rs)
- [influxdb3_write/src/write_buffer/persisted_files.rs](influxdb3_write/src/write_buffer/persisted_files.rs)
- [influxdb3_write/src/write_buffer/queryable_buffer.rs](influxdb3_write/src/write_buffer/queryable_buffer.rs)
- [influxdb3_write/src/write_buffer/validator.rs](influxdb3_write/src/write_buffer/validator.rs)

</details>



This document covers the external APIs and interfaces provided by InfluxDB 3 Core for client interaction, including HTTP REST APIs, gRPC/FlightSQL services, and Python plugin integration.

## Overview of API Layers

InfluxDB 3 Core provides multiple interface layers to accommodate different use cases and performance requirements. The system is designed to handle high-throughput writes via Line Protocol and high-performance queries via Arrow Flight SQL.

### System Interface Mapping

The following diagram bridges the high-level interface names with the core code entities that implement them.

```mermaid
graph TB
    subgraph "External Clients"
        CLI["influxdb3 CLI"]
        HTTP_CLIENT["HTTP Clients"]
        FLIGHT_CLIENT["FlightSQL Clients"]
    end
    
    subgraph "Server Entry Points [influxdb3_server]"
        HTTP_API["HttpApi (src/http.rs)"]
        GRPC_API["FlightSqlService (src/grpc.rs)"]
        UNIFIED["UnifiedService (src/unified_service.rs)"]
    end
    
    subgraph "Core Logic [influxdb3_write / influxdb3_query_executor]"
        WRITE_BUFFER["WriteBufferImpl (src/write_buffer/mod.rs)"]
        QUERY_EXEC["QueryExecutorImpl (src/lib.rs)"]
        PY_ENGINE["ProcessingEngineManagerImpl (src/lib.rs)"]
    end
    
    UNIFIED --> HTTP_API
    UNIFIED --> GRPC_API
    HTTP_API --> WRITE_BUFFER
    HTTP_API --> QUERY_EXEC
    GRPC_API --> QUERY_EXEC
    PY_ENGINE --> WRITE_BUFFER
```
**Sources:** [influxdb3_server/src/lib.rs:148-180](), [influxdb3_server/src/http.rs:158-174](), [influxdb3_processing_engine/src/lib.rs:109-124]()

| Interface | Primary Use Case | Protocol | Detail Page |
|-----------|------------------|----------|-------------|
| **HTTP API** | General purpose, web integration, v1/v2 compatibility | REST / HTTP | [HTTP API](#5.1) |
| **gRPC / Flight** | High-performance analytics, bulk data transfer | gRPC / Arrow Flight | [gRPC and Flight API](#5.2) |
| **Python Integration**| Real-time processing, custom triggers, ETL | Embedded PyO3 | [Python Integration](#5.3) |

## HTTP API

The HTTP API is the primary management and data ingestion interface. It is implemented via the `HttpApi` struct in `influxdb3_server`.

### Key Service Components
*   **Write Handling**: Ingestion is managed through `api_v3_write_lp`, which validates Line Protocol using a `WriteValidator` before passing data to the `WriteBuffer`.
*   **Query Handling**: Supports SQL via `/api/v3/query_sql` and InfluxQL via `/api/v1/query`.
*   **Compatibility**: Includes a v1 compatibility layer for legacy InfluxDB 1.x applications.

For details, see [HTTP API](#5.1).

**Sources:** [influxdb3_server/src/http.rs:625-700](), [influxdb3_write/src/write_buffer/validator.rs:1-20]()

## gRPC and Flight API

InfluxDB 3 Core utilizes **Apache Arrow Flight** for high-performance query execution. This interface bypasses the overhead of text-based formats like JSON or CSV by streaming Arrow RecordBatches directly over gRPC.

### High-Performance Query Flow

```mermaid
graph LR
    subgraph "Client Space"
        C["influxdb3_client::Client"]
    end

    subgraph "Code Entity Space"
        EXEC["QueryExecutorImpl"]
        FLIGHT["FlightSqlService (src/grpc.rs)"]
        STREAM["SendableRecordBatchStream"]
    end

    C -- "FlightSQL Request" --> FLIGHT
    FLIGHT -- "execute_query()" --> EXEC
    EXEC -- "returns" --> STREAM
    STREAM -- "Arrow Batches" --> C
```
**Sources:** [influxdb3_server/src/grpc.rs:1-50](), [influxdb3_server/src/lib.rs:19-30](), [influxdb3_client/src/lib.rs:98-151]()

The `influxdb3_client` crate provides a programmatic Rust interface to these services, abstracting the complexity of FlightSQL and gRPC metadata handling.

For details, see [gRPC and Flight API](#5.2).

## Python Integration

The `ProcessingEngineManagerImpl` manages an embedded Python VM using `pyo3`. This allows users to write "plugins" that respond to system events.

### Event Triggers
Plugins can be registered to trigger on specific events defined in the `TriggerSpecificationDefinition`:
*   **WAL Events**: `SingleTableWalWrite` or `AllTablesWalWrite` triggers fire when data is persisted to the Write-Ahead Log.
*   **Schedule Events**: Cron-style scheduling for periodic tasks.
*   **Request Events**: Custom HTTP endpoints mapped to Python functions via `RequestPath`.

The `PyPluginCallApi` provides the bridge for Python code to write data back into the `WriteBuffer` or query the system using SQL.

For details, see [Python Integration](#5.3).

**Sources:** [influxdb3_processing_engine/src/lib.rs:127-180](), [influxdb3_catalog/src/log.rs:1-100]() (Trigger definitions), [influxdb3_py_api/src/lib.rs:1-50]()

## Client Libraries

The workspace includes a dedicated client crate, `influxdb3_client`, which serves as the official Rust SDK.

### Client Capabilities
*   **Authentication**: Supports token-based authentication via `Bearer` tokens.
*   **Write API**: Fluent builder for Line Protocol writes with precision and partial-accept settings.
*   **Query API**: Support for SQL queries with automatic response parsing.
*   **TLS Support**: Built-in support for native-certs and custom CA bundles.

**Sources:** [influxdb3_client/src/lib.rs:111-170](), [influxdb3_client/src/lib.rs:192-203]()

---

