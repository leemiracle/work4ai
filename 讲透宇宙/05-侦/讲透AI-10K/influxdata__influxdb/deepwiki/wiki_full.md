# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [influxdb3/Cargo.toml](influxdb3/Cargo.toml)
- [influxdb3/src/main.rs](influxdb3/src/main.rs)
- [influxdb3_server/Cargo.toml](influxdb3_server/Cargo.toml)
- [influxdb3_write/Cargo.toml](influxdb3_write/Cargo.toml)

</details>



## Purpose and Scope

This wiki documents the InfluxDB 3 Core codebase, a high-performance time-series database designed for real-time data collection, processing, transformation, and storage. InfluxDB 3 Core is built in Rust and optimized for scenarios requiring sub-10ms query response times and real-time monitoring capabilities [README.md:10-22]().

This overview provides a foundational understanding of the system's architecture, key components, and organizational structure. For detailed information about specific subsystems, see [System Architecture](#2), [Core Components](#3), and [Development Guide](#6).

## System Purpose and Use Cases

InfluxDB 3 Core serves as a modern time-series database optimized for:

| Use Case Category | Examples |
|------------------|----------|
| Infrastructure Monitoring | Server monitoring, network monitoring |
| Application Performance | APM, behavioral analytics |
| IoT and Sensor Data | Sensor data collection and analysis |
| Financial Analytics | Market data, trading analytics |
| Real-time Dashboards | Interactive user interfaces, automation solutions |

The system is specifically designed for workloads that require near real-time data ingestion with fast query response times to support interactive user experiences [README.md:12-22]().

**Sources:** [README.md:10-22]()

## Key Technical Features

InfluxDB 3 Core implements several distinctive architectural features:

```mermaid
graph LR
    subgraph "Core Features"
        DISKLESS["Diskless Architecture<br/>Object Storage Support"]
        FAST_QUERY["Fast Queries<br/>&lt;10ms last-value<br/>&lt;30ms distinct metadata"]
        PYTHON_VM["Embedded Python VM<br/>Plugins & Triggers"]
        PARQUET["Parquet Persistence<br/>Columnar Storage"]
    end
    
    subgraph "API Compatibility"
        V1_WRITE["InfluxDB 1.x Write API"]
        V2_WRITE["InfluxDB 2.x Write API"]
        INFLUXQL["InfluxQL Query Support"]
        SQL_ENGINE["SQL Query Engine<br/>FlightSQL & HTTP"]
    end
    
    DISKLESS --> PARQUET
    PYTHON_VM --> SQL_ENGINE
    FAST_QUERY --> SQL_ENGINE
    V1_WRITE --> DISKLESS
    V2_WRITE --> DISKLESS
```

**Sources:** [README.md:24-32]()

## Workspace Architecture

InfluxDB 3 Core is organized as a Rust workspace containing multiple specialized crates [Cargo.toml:1-89](). The entry point for the server is located in the `influxdb3` crate [influxdb3/Cargo.toml:12-14]().

```mermaid
graph TB
    subgraph "Root Workspace [Cargo.toml]"
        ROOT["influxdb3 [src/main.rs]<br/>(Binary Entrypoint)"]
        
        subgraph "Service Layer"
            SERVER["influxdb3_server<br/>HTTP/gRPC APIs"]
            ENGINE["influxdb3_processing_engine<br/>Plugin System"]
            CATALOG["influxdb3_catalog<br/>Metadata Management"]
        end
        
        subgraph "Data Processing"
            WRITE["influxdb3_write<br/>WriteBufferImpl"]
            WAL["influxdb3_wal<br/>Write-Ahead Log"]
            CACHE["influxdb3_cache<br/>Multi-layer Caching"]
        end
        
        subgraph "Client Libraries"
            CLIENT["influxdb3_client<br/>Native Client"]
            PY_API["influxdb3_py_api<br/>Python Bindings"]
            INTERNAL_API["influxdb3_internal_api<br/>Internal APIs"]
        end
        
        subgraph "Infrastructure"
            AUTHZ["influxdb3_authz<br/>Authorization"]
            TELEMETRY["influxdb3_telemetry<br/>Observability"]
            TYPES["influxdb3_types<br/>Common Types"]
            SHUTDOWN["influxdb3_shutdown<br/>Graceful Shutdown"]
        end
    end
    
    ROOT --> SERVER
    SERVER --> WRITE
    SERVER --> CATALOG
    WRITE --> WAL
    WRITE --> CACHE
    ENGINE --> WRITE
    ENGINE --> SERVER
```

For detailed workspace structure and crate relationships, see [Workspace Structure](#1.1).

**Sources:** [Cargo.toml:1-89](), [influxdb3/Cargo.toml:1-54](), [influxdb3/src/main.rs:1-6]()

## Core Component Interactions

The system implements a layered architecture with clear separation of concerns, moving data from ingestion to persistent storage.

```mermaid
graph LR
    subgraph "API Layer [influxdb3_server]"
        HTTP_API["HttpApi [src/http.rs]<br/>Write/Query Endpoints"]
        GRPC_API["FlightService [core/service_grpc_flight]<br/>gRPC FlightSQL"]
    end
    
    subgraph "Processing Core"
        WRITE_BUFFER["WriteBufferImpl [influxdb3_write]<br/>write_lp()"]
        QUERY_EXECUTOR["QueryExecutorImpl [influxdb3_query_executor]<br/>query_sql()"]
        CATALOG_IMPL["Catalog [influxdb3_catalog]<br/>schema_provider()"]
    end
    
    subgraph "Storage Backend"
        WAL_STORE["WalObjectStore [influxdb3_wal]<br/>write_to_wal()"]
        PARQUET_FILES["Parquet Files [core/parquet_file]<br/>Object Store"]
        CACHE_SYSTEM["Cache [influxdb3_cache]<br/>last_cache / distinct_cache"]
    end
    
    HTTP_API --> WRITE_BUFFER
    HTTP_API --> QUERY_EXECUTOR
    GRPC_API --> QUERY_EXECUTOR
    
    WRITE_BUFFER --> WAL_STORE
    WRITE_BUFFER --> CACHE_SYSTEM
    QUERY_EXECUTOR --> PARQUET_FILES
    QUERY_EXECUTOR --> CACHE_SYSTEM
    QUERY_EXECUTOR --> CATALOG_IMPL
```

For detailed component interactions, see [Component Relationships](#2.1) and [Data Flow](#2.2).

**Sources:** [influxdb3_server/Cargo.toml:15-47](), [influxdb3_write/Cargo.toml:15-40](), [influxdb3/Cargo.toml:20-54]()

## External Dependencies

InfluxDB 3 Core leverages several key external libraries defined in the workspace:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `arrow` | 57.1.0 | Columnar data representation and processing [Cargo.toml:134]() |
| `datafusion` | 51.0.0 | SQL query engine and execution planning [Cargo.toml:165]() |
| `tokio` | 1.43 | Async runtime and concurrency [Cargo.toml:225]() |
| `object_store` | 0.12.4 | Cloud storage abstraction (S3, Azure, GCP) [Cargo.toml:193]() |
| `pyo3` | 0.27.2 | Python VM embedding and bindings [Cargo.toml:206]() |

These dependencies enable high-performance columnar data processing, cloud-native storage, and extensible plugin architecture.

**Sources:** [Cargo.toml:132-230]()

## Deployment Options

InfluxDB 3 Core supports multiple deployment methods, including Docker images and system packages [README.md:50-51]().

```mermaid
graph TB
    subgraph "Distribution Formats"
        DOCKER["Docker Images<br/>Multi-architecture"]
        PACKAGES["System Packages<br/>DEB, RPM, TAR.GZ"]
        BINARY["Direct Binary<br/>Cross-compiled"]
    end
    
    subgraph "Deployment Targets"
        CLOUD["InfluxDB Cloud<br/>Managed Service"]
        ON_PREM["On-Premises<br/>Self-hosted"]
        EMBEDDED["Embedded<br/>Application Integration"]
    end
    
    DOCKER --> CLOUD
    DOCKER --> ON_PREM
    PACKAGES --> ON_PREM
    BINARY --> EMBEDDED
    BINARY --> ON_PREM
```

For detailed deployment instructions, see [Deployment Options](#7), [Docker Deployment](#7.1), and [Package-based Deployment](#7.2).

**Sources:** [README.md:50-60]()

## Project Status

InfluxDB 3 Core reached General Availability (GA) status as of April 15, 2025. The project follows a structured release schedule with monthly point releases initially, transitioning to quarterly releases over time [README.md:34-36]().

The codebase is actively maintained with comprehensive CI/CD pipelines supporting cross-compilation, automated testing, and multi-platform package generation.

**Sources:** [README.md:34-42]()

---

# Page: Workspace Structure

# Workspace Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/packages/config.yaml](.circleci/packages/config.yaml)
- [.circleci/packages/influxdb3/control/post-install](.circleci/packages/influxdb3/control/post-install)
- [.circleci/packages/influxdb3/control/post-uninstall](.circleci/packages/influxdb3/control/post-uninstall)
- [.circleci/packages/influxdb3/control/pre-install](.circleci/packages/influxdb3/control/pre-install)
- [.circleci/packages/influxdb3/control/pre-uninstall](.circleci/packages/influxdb3/control/pre-uninstall)
- [.circleci/packages/influxdb3/fs/etc/influxdb3/.keepdir](.circleci/packages/influxdb3/fs/etc/influxdb3/.keepdir)
- [.circleci/packages/influxdb3/fs/lib/systemd/system/influxdb3-core.service](.circleci/packages/influxdb3/fs/lib/systemd/system/influxdb3-core.service)
- [.circleci/packages/influxdb3/fs/usr/lib/influxdb3/influxdb3-launcher](.circleci/packages/influxdb3/fs/usr/lib/influxdb3/influxdb3-launcher)
- [.circleci/packages/influxdb3/fs/usr/lib/influxdb3/sysv-init.sh](.circleci/packages/influxdb3/fs/usr/lib/influxdb3/sysv-init.sh)
- [.circleci/packages/influxdb3/fs/usr/share/influxdb3/influxdb3-core.conf](.circleci/packages/influxdb3/fs/usr/share/influxdb3/influxdb3-core.conf)
- [.circleci/packages/test_influxdb3-launcher.py](.circleci/packages/test_influxdb3-launcher.py)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [clippy.toml](clippy.toml)
- [influxdb3/Cargo.toml](influxdb3/Cargo.toml)
- [influxdb3/src/commands/serve/cli_params.rs](influxdb3/src/commands/serve/cli_params.rs)
- [influxdb3/src/help/influxdb3.txt](influxdb3/src/help/influxdb3.txt)
- [influxdb3/src/help/influxdb3_all.txt](influxdb3/src/help/influxdb3_all.txt)
- [influxdb3/src/help/serve.txt](influxdb3/src/help/serve.txt)
- [influxdb3/src/help/serve_all.txt](influxdb3/src/help/serve_all.txt)
- [influxdb3/src/lib.rs](influxdb3/src/lib.rs)
- [influxdb3/src/main.rs](influxdb3/src/main.rs)
- [influxdb3_clap_blocks/Cargo.toml](influxdb3_clap_blocks/Cargo.toml)
- [influxdb3_clap_blocks/src/lib.rs](influxdb3_clap_blocks/src/lib.rs)
- [influxdb3_clap_blocks/src/object_store.rs](influxdb3_clap_blocks/src/object_store.rs)
- [influxdb3_clap_blocks/src/plugins.rs](influxdb3_clap_blocks/src/plugins.rs)
- [influxdb3_clap_blocks/src/tokio.rs](influxdb3_clap_blocks/src/tokio.rs)
- [influxdb3_server/Cargo.toml](influxdb3_server/Cargo.toml)
- [influxdb3_write/Cargo.toml](influxdb3_write/Cargo.toml)

</details>



This page explains the organization of the InfluxDB 3 Core Rust workspace, including the structure of internal crates, the `core/` shared utility directory, and dependency management.

## Overview

InfluxDB 3 Core is organized as a large Rust workspace containing over 80 members. The workspace is divided into two primary categories: `influxdb3_*` crates (the high-level application logic) and `core/` crates (shared utilities and low-level engine components). This modularity allows for independent testing of the storage engine, query planner, and networking layers.

Sources: [Cargo.toml:1-89]()

## Workspace Configuration

The workspace uses Cargo's "resolver 2" and is standardized on the Rust 2024 edition. Versioning is centralized in the root `Cargo.toml`.

### Core Workspace Settings

| Setting | Value | Purpose |
|---------|--------|---------|
| `resolver` | `"2"` | Modern dependency resolution [Cargo.toml:92]() |
| `edition` | `"2024"` | Latest Rust features and idioms [Cargo.toml:129]() |
| `version` | `"3.10.0-nightly"` | Unified versioning for all workspace members [Cargo.toml:127]() |
| `default-members` | `["influxdb3"]` | The primary server binary [Cargo.toml:90]() |

Sources: [Cargo.toml:90-130]()

## Crate Organization

The workspace members are categorized by their role in the system. The `influxdb3` crate serves as the entry point, orchestrating the various sub-systems.

### Workspace Architecture Diagram
The following diagram bridges the high-level system components to their specific crate implementations.

```mermaid
graph TB
    subgraph "Application Entry"
        MAIN["influxdb3 (Bin)"]
        CLAP["influxdb3_clap_blocks"]
    end

    subgraph "High-Level Services"
        SERVER["influxdb3_server"]
        ENGINE["influxdb3_processing_engine"]
        CMD["influxdb3_commands"]
    end

    subgraph "Data & Persistence"
        WRITE["influxdb3_write"]
        WAL["influxdb3_wal"]
        CATALOG["influxdb3_catalog"]
        CACHE["influxdb3_cache"]
    end

    subgraph "Shared Core Utilities (core/*)"
        IOX_QUERY["core/iox_query"]
        LP_PARSER["core/influxdb_line_protocol"]
        SCHEMA["core/schema"]
        OBJ_STORE["core/object_store_mem_cache"]
    end

    MAIN --> CLAP
    MAIN --> SERVER
    MAIN --> ENGINE
    SERVER --> WRITE
    SERVER --> CATALOG
    WRITE --> WAL
    WRITE --> LP_PARSER
    SERVER --> IOX_QUERY
    CATALOG --> SCHEMA
```
Sources: [Cargo.toml:3-89](), [influxdb3/Cargo.toml:20-54]()

### InfluxDB 3 Logic Crates
These crates contain the specific implementation of the InfluxDB 3 server.

| Crate | Purpose | Key Responsibilities |
|-------|---------|---------------------|
| `influxdb3` | Main CLI/Binary | Entry point, environment setup, and `startup()` [influxdb3/src/lib.rs:146]() |
| `influxdb3_server` | Server Core | HTTP/gRPC routing, `HttpApi` implementation [influxdb3_server/Cargo.toml:20-31]() |
| `influxdb3_write` | Write Path | In-memory buffering, `WriteBufferImpl`, and persistence [influxdb3_write/Cargo.toml:15-40]() |
| `influxdb3_catalog` | Metadata | Database and table schema management [Cargo.toml:8]() |
| `influxdb3_wal` | Durability | `WalObjectStore` for write-ahead logging [Cargo.toml:25]() |
| `influxdb3_clap_blocks` | Config | CLI argument parsing for Object Stores and Tokio [influxdb3_clap_blocks/src/lib.rs:1-20]() |

### Core Shared Crates
Located in the `core/` directory, these are lower-level utilities often shared with other InfluxData projects.

| Crate Path | Role |
|------------|------|
| `core/iox_query` | Query execution abstractions for DataFusion [Cargo.toml:48]() |
| `core/influxdb_line_protocol` | Line Protocol parsing and validation [Cargo.toml:43]() |
| `core/parquet_file` | Logic for managing Parquet files in Object Storage [Cargo.toml:70]() |
| `core/schema` | InfluxDB-specific schema definitions (Tags, Fields, Time) [Cargo.toml:74]() |

Sources: [Cargo.toml:28-89]()

## Dependency Management

The workspace uses a centralized `[workspace.dependencies]` section in the root `Cargo.toml`. This ensures that all crates use the same version of major libraries like `arrow`, `datafusion`, and `tokio`.

### Major External Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `arrow` | `57.1.0` | Columnar memory format [Cargo.toml:134]() |
| `datafusion` | `51.0.0` | Query execution engine [Cargo.toml:165]() |
| `object_store` | `0.12.4` | Abstraction for S3, GCS, Azure, and Local Files [Cargo.toml:193]() |
| `tokio` | `1.43` | Async runtime [Cargo.toml:225]() |
| `pyo3` | `0.27.2` | Python VM integration for the processing engine [Cargo.toml:206]() |

Sources: [Cargo.toml:132-230]()

## Internal Crate Relationships

The relationship between crates is strictly hierarchical to prevent circular dependencies. The `influxdb3` binary crate sits at the top, depending on nearly all other crates.

### Write Path Entity Mapping
This diagram shows how code entities across different crates interact during a write operation.

```mermaid
graph LR
    subgraph "influxdb3_server"
        HTTP["http.rs: write()"]
    end

    subgraph "influxdb3_write"
        WBI["write_buffer.rs: WriteBufferImpl"]
        PERSIST["persist.rs: Persister"]
    end

    subgraph "influxdb3_wal"
        WAL["wal.rs: WalObjectStore"]
    end

    subgraph "core/influxdb_line_protocol"
        PARSER["parse.rs: parse_lines()"]
    end

    HTTP --> PARSER
    HTTP --> WBI
    WBI --> WAL
    WBI --> PERSIST
```
Sources: [influxdb3_server/Cargo.toml:47](), [influxdb3_write/Cargo.toml:19](), [influxdb3_write/Cargo.toml:39]()

## Build Features

The workspace uses features to conditionally compile support for different cloud providers and performance optimizations.

*   **Cloud Storage**: `aws`, `azure`, `gcp` features enable specific backends in `object_store` [influxdb3/Cargo.toml:103-105]().
*   **Memory Allocator**: `jemalloc_replacing_malloc` enables `tikv-jemallocator` for better performance on Linux [influxdb3/Cargo.toml:113]().
*   **Observability**: `tokio_console` enables integration with the Tokio console for debugging async tasks [influxdb3/Cargo.toml:110]().

Sources: [influxdb3/Cargo.toml:98-118]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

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



This page defines the core domain concepts, data structures, and architectural components used throughout the InfluxDB 3 Core codebase. Understanding these terms is essential for navigating the write path, query execution, and storage persistence layers.

## Purpose and Scope
InfluxDB 3 Core is a time-series database optimized for real-time ingestion and fast query response times [README.md:10-22](). It utilizes a "diskless" architecture where object storage (S3, GCS, Azure, or local disk) serves as the primary persistence layer [README.md:26-29](). This page bridges the gap between high-level time-series concepts and their specific implementations in the Rust crates.

---

## Data Ingestion and Buffering

### Line Protocol (LP)
The standard InfluxDB text-based format for writing data (Measurement, Tags, Fields, Timestamp). In the codebase, LP is validated by the `WriteValidator` [influxdb3_write/src/write_buffer/mod.rs:21-21]() and parsed into internal operations.
*   **Code Entity:** `WriteValidator` in `influxdb3_write/src/write_buffer/validator.rs`.

### Write-Ahead Log (WAL)
The WAL provides durability for incoming writes before they are compacted into Parquet files [influxdb3_wal/src/lib.rs:1-4]().
*   **Implementation:** `WalObjectStore` persists `WalOp` batches to the configured object store [influxdb3_wal/src/lib.rs:44-47]().
*   **Flow:** Writes are buffered in memory and periodically flushed to the WAL based on `WalConfig::flush_interval` [influxdb3_wal/src/lib.rs:141-142]().

### Write Buffer
An in-memory, queryable buffer that holds data recently written to the WAL but not yet persisted to Parquet [influxdb3_write/src/write_buffer/mod.rs:1-6]().
*   **Key Class:** `WriteBufferImpl` coordinates the WAL, Catalog, and the `QueryableBuffer` [influxdb3_write/src/write_buffer/mod.rs:158-174]().

### Gen1 Duration
A partitioning concept used to group data by time ranges for persistence [influxdb3_wal/src/lib.rs:174-175]().
*   **Logic:** Data is partitioned into chunks based on its timestamp (e.g., 5-minute windows). This allows the system to create separate Parquet files for different time ranges [influxdb3_wal/src/lib.rs:152-185]().

---

## Storage and Persistence

### Parquet Persistence
Data is eventually serialized into Apache Parquet format for long-term storage [influxdb3_write/src/lib.rs:1-5]().
*   **Entity:** `Persister` handles the conversion of buffered record batches into Parquet files [influxdb3_write/src/persister.rs]().
*   **Storage:** Files are stored in the object store using paths defined in `influxdb3_write/src/paths.rs`.

### Snapshot
The process of converting in-memory buffered data into Parquet files [influxdb3_write/src/lib.rs:3-5]().
*   **SnapshotSequenceNumber:** A unique identifier for each snapshot operation [influxdb3_wal/src/lib.rs:55-58]().
*   **PersistedSnapshot:** A metadata file (JSON/Msgpack) that lists all Parquet files created during a specific snapshot [influxdb3_write/src/lib.rs:189-195]().

### Checkpoint
A mechanism to track the state of persisted data and WAL progress.
*   **Function:** It ensures that during recovery, the system knows which WAL files have already been successfully converted to Parquet and can be skipped [influxdb3_write/src/write_buffer/checkpoint.rs]().

---

## Metadata and Querying

### Catalog
The central repository for database metadata, including schemas, table definitions, and token information [influxdb3_catalog/src/catalog.rs:1-10]().
*   **Implementation:** Uses `BiHashMap` to map between IDs (DbId, TableId) and human-readable names [influxdb3_catalog/src/catalog.rs:8-9]().
*   **Sequence Number:** `CatalogSequenceNumber` tracks the version of the catalog to ensure consistency during updates [influxdb3_catalog/src/catalog.rs:55-58]().

### FlightSQL
The primary high-performance query interface.
*   **Implementation:** Located in `influxdb3_server/src/grpc.rs`, utilizing the Arrow Flight protocol for streaming query results.

### System Tables
Internal tables (prefixed with `system.*`) that provide observability into the database state, such as `system.parquet_files`, `system.queries`, and `system.tokens` [influxdb3/tests/cli/mod.rs:6-6]().

---

## Conceptual Diagrams

### Write Path: From LP to Persistence
This diagram maps the natural language flow of data to the specific code entities responsible for each stage.

Title: Data Ingestion and Persistence Flow
```mermaid
graph TD
    subgraph "Ingestion Layer"
        A["HTTP Write API"] -- "LP String" --> B["WriteValidator"]
    end

    subgraph "Durability Layer (WAL)"
        B -- "WalOp" --> C["WalObjectStore"]
        C -- "Flush" --> D["Object Store (.wal files)"]
    end

    subgraph "Memory Layer"
        B -- "Buffer" --> E["QueryableBuffer"]
        E -- "Update" --> F["LastCacheProvider"]
    end

    subgraph "Persistence Layer"
        E -- "Snapshot" --> G["Persister"]
        G -- "Serialize" --> H["ParquetChunk"]
        H -- "Write" --> I["Object Store (.parquet)"]
        G -- "Metadata" --> J["PersistedSnapshot"]
    end

    [influxdb3_server/src/http.rs:46-50] --> A
    [influxdb3_write/src/write_buffer/validator.rs] --> B
    [influxdb3_wal/src/object_store.rs] --> C
    [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54] --> E
    [influxdb3_write/src/persister.rs] --> G
```
Sources: [influxdb3_server/src/http.rs:46-50](), [influxdb3_write/src/write_buffer/mod.rs:1-23](), [influxdb3_wal/src/lib.rs:1-10](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54]()

### Catalog and Schema Relationships
This diagram shows how internal IDs are mapped to user-facing names within the Catalog system.

Title: Catalog Metadata Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        DB["Database Name"]
        TBL["Table Name"]
        COL["Column Name"]
    end

    subgraph "Code Entity Space (influxdb3_catalog)"
        REPO["Repository<I, R>"]
        BIMAP["BiHashMap<I, Arc<str>>"]
        DBID["DbId (u32)"]
        TID["TableId (u32)"]
    end

    DB <--> BIMAP
    TBL <--> BIMAP
    BIMAP --> DBID
    BIMAP --> TID
    DBID --> REPO
    TID --> REPO

    [influxdb3_catalog/src/catalog.rs:95-102] --> REPO
    [influxdb3_catalog/src/catalog.rs:8-9] --> BIMAP
    [influxdb3_id/src/lib.rs] --> DBID
```
Sources: [influxdb3_catalog/src/catalog.rs:8-9](), [influxdb3_catalog/src/catalog.rs:95-102](), [influxdb3_catalog/src/catalog.rs:127-140]()

---

## Terminology Reference Table

| Term | Definition | Primary Code Location |
| :--- | :--- | :--- |
| **Soft Delete** | Marking a database/table for deletion without removing data from disk immediately. | `influxdb3_catalog/src/catalog.rs:45-47` |
| **Hard Delete** | Permanent removal of data and metadata from the system. | `influxdb3_catalog/src/catalog.rs:48-49` |
| **Processing Engine** | The subsystem responsible for executing Python plugins and triggers. | `influxdb3_processing_engine/src/lib.rs` |
| **WalOp** | A single operation (Write, Delete, etc.) recorded in the WAL. | `influxdb3_wal/src/lib.rs:19-24` |
| **ChunkOrder** | A value used to determine the precedence of data chunks during query merging. | `influxdb3_catalog/src/catalog.rs:36-36` |
| **Internal DB** | A reserved database (`_internal`) used for storing system metrics and events. | `influxdb3_catalog/src/catalog.rs:32-34` |

Sources: [influxdb3_catalog/src/catalog.rs:32-49](), [influxdb3_processing_engine/src/lib.rs:109-124](), [influxdb3_wal/src/lib.rs:19-24]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [influxdb3/Cargo.toml](influxdb3/Cargo.toml)
- [influxdb3/src/commands/create.rs](influxdb3/src/commands/create.rs)
- [influxdb3/src/commands/serve.rs](influxdb3/src/commands/serve.rs)
- [influxdb3/src/commands/update.rs](influxdb3/src/commands/update.rs)
- [influxdb3/src/main.rs](influxdb3/src/main.rs)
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
- [influxdb3_server/Cargo.toml](influxdb3_server/Cargo.toml)
- [influxdb3_server/src/all_paths.rs](influxdb3_server/src/all_paths.rs)
- [influxdb3_server/src/http.rs](influxdb3_server/src/http.rs)
- [influxdb3_server/src/lib.rs](influxdb3_server/src/lib.rs)
- [influxdb3_server/tests/lib.rs](influxdb3_server/tests/lib.rs)
- [influxdb3_types/Cargo.toml](influxdb3_types/Cargo.toml)
- [influxdb3_types/src/http.rs](influxdb3_types/src/http.rs)
- [influxdb3_wal/Cargo.toml](influxdb3_wal/Cargo.toml)
- [influxdb3_wal/src/lib.rs](influxdb3_wal/src/lib.rs)
- [influxdb3_wal/src/object_store.rs](influxdb3_wal/src/object_store.rs)
- [influxdb3_write/Cargo.toml](influxdb3_write/Cargo.toml)
- [influxdb3_write/src/lib.rs](influxdb3_write/src/lib.rs)
- [influxdb3_write/src/paths.rs](influxdb3_write/src/paths.rs)
- [influxdb3_write/src/persister.rs](influxdb3_write/src/persister.rs)
- [influxdb3_write/src/write_buffer/mod.rs](influxdb3_write/src/write_buffer/mod.rs)
- [influxdb3_write/src/write_buffer/persisted_files.rs](influxdb3_write/src/write_buffer/persisted_files.rs)
- [influxdb3_write/src/write_buffer/queryable_buffer.rs](influxdb3_write/src/write_buffer/queryable_buffer.rs)
- [influxdb3_write/src/write_buffer/validator.rs](influxdb3_write/src/write_buffer/validator.rs)

</details>



## Purpose and Scope

This document provides a high-level overview of InfluxDB 3.x Core's modular Rust-based architecture and design principles. It covers the major functional components, their relationships, and the overall data flow through the system. 

For detailed information about specific component implementations, see [Core Components](#3). For data ingestion and query processing flows, see [Data Flow](#2.2). For development and deployment guidance, see [Development Guide](#6) and [Deployment Options](#7).

## Architecture Overview

InfluxDB 3.x Core is built as a modular, cloud-native time-series database with a Rust-based architecture. The system is organized into specialized Rust crates within a Cargo workspace, each handling specific responsibilities from data ingestion to query processing.

### Workspace Structure

The InfluxDB 3 Core system is implemented as a Rust workspace containing 20+ specialized crates and a set of shared core utilities:

```mermaid
graph TB
    subgraph "Main Binary"
        influxdb3["influxdb3<br/>Main application binary"]
    end
    
    subgraph "Core Service Layer"
        server["influxdb3_server<br/>HttpApi, QueryExecutorImpl"]
        write["influxdb3_write<br/>WriteBufferImpl, Persister"]
        catalog["influxdb3_catalog<br/>Catalog, Repository"]
        wal["influxdb3_wal<br/>WalObjectStore"]
    end
    
    subgraph "Cache & Processing"
        cache["influxdb3_cache<br/>LastCacheProvider, DistinctCacheProvider"]
        processing["influxdb3_processing_engine<br/>ProcessingEngineManagerImpl"]
        pyapi["influxdb3_py_api<br/>Python VM integration"]
    end
    
    subgraph "Infrastructure"
        authz["influxdb3_authz<br/>TokenAuthenticator"]
        telemetry["influxdb3_telemetry<br/>TelemetryStore"]
        shutdown["influxdb3_shutdown<br/>ShutdownManager"]
        client["influxdb3_client<br/>Client library"]
    end
    
    subgraph "Type System"
        types["influxdb3_types<br/>HTTP types"]
        id["influxdb3_id<br/>DbId, TableId, ParquetFileId"]
        internal_api["influxdb3_internal_api<br/>QueryExecutor trait"]
    end
    
    influxdb3 --> server
    server --> write
    server --> processing
    write --> catalog
    write --> wal
    write --> cache
    processing --> pyapi
    server --> authz
    server --> telemetry
```

Sources: [Cargo.toml:3-89](), [influxdb3/Cargo.toml:37-54](), [influxdb3_write/Cargo.toml:26-34](), [influxdb3_server/Cargo.toml:36-52]()

### Design Principles

The architecture follows several key design principles for technical robustness:

| Principle | Implementation | Benefits |
|-----------|----------------|----------|
| **Modularity** | 20+ separate local crates with clear interfaces | Independent development, testing, and dependency management |
| **Async-First** | Tokio-based runtime and `async-trait` usage | High concurrency for I/O bound tasks |
| **Type Safety** | Strong typing with custom ID types like `DbId` and `TableId` | Compile-time correctness guarantees across crate boundaries |
| **Cloud-Native** | `object_store` abstraction layer | Native support for S3, GCS, Azure, and local storage |
| **Extensibility** | Plugin system with embedded Python VM via `pyo3` | Custom processing logic without core Rust changes |

Sources: [Cargo.toml:92](), [influxdb3_id/src/lib.rs:1-50](), [influxdb3_processing_engine/src/lib.rs:1-104](), [influxdb3_write/src/lib.rs:66-103]()

## Component Relationships

### Core Component Architecture

The following diagram bridges the natural language concepts to the actual Rust structs and traits used in the codebase:

```mermaid
graph TB
    subgraph "External Interfaces"
        HTTP["HttpApi<br/>influxdb3_server::http::HttpApi"]
        gRPC["FlightServer<br/>service_grpc_flight"]
        CLI["influxdb3 CLI binary"]
    end
    
    subgraph "Core Components"
        WriteBuffer["WriteBufferImpl<br/>write_buffer::WriteBufferImpl"]
        QueryExecutor["QueryExecutorImpl<br/>query_executor::QueryExecutorImpl"]
        Catalog["Catalog<br/>catalog::Catalog"]
        QueryableBuffer["QueryableBuffer<br/>queryable_buffer::QueryableBuffer"]
    end
    
    subgraph "Persistence Layer"
        WAL["WalObjectStore<br/>wal::object_store::WalObjectStore"]
        Persister["Persister<br/>persister::Persister"]
        PersistedFiles["PersistedFiles<br/>persisted_files::PersistedFiles"]
    end
    
    subgraph "Cache Providers"
        LastCache["LastCacheProvider<br/>last_cache::LastCacheProvider"]
        DistinctCache["DistinctCacheProvider<br/>distinct_cache::DistinctCacheProvider"]
        ParquetCache["ParquetCacheOracle<br/>parquet_cache::ParquetCacheOracle"]
    end
    
    subgraph "Object Storage"
        ObjectStore["Arc<dyn ObjectStore><br/>S3/GCS/Azure/Local"]
    end
    
    HTTP --> WriteBuffer
    HTTP --> QueryExecutor
    gRPC --> QueryExecutor
    CLI --> HTTP
    
    WriteBuffer --> QueryableBuffer
    WriteBuffer --> WAL
    WriteBuffer --> Catalog
    WriteBuffer --> LastCache
    WriteBuffer --> DistinctCache
    WriteBuffer --> PersistedFiles
    
    QueryExecutor --> WriteBuffer
    QueryExecutor --> Catalog
    QueryableBuffer --> Persister
    
    WAL --> ObjectStore
    Persister --> ObjectStore
    ParquetCache --> ObjectStore
```

Sources: [influxdb3_server/src/http.rs:195-250](), [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3/src/commands/serve.rs:28-50](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54]()

For a detailed view of interface contracts and dependency graphs between these crates, see [Component Relationships](#2.1).

## Data Flow

### Write Path Data Flow

The write path traces data from HTTP ingestion through the Write-Ahead Log (WAL) to in-memory buffers:

```mermaid
sequenceDiagram
    participant Client
    participant HttpApi as "HttpApi::write_lp"
    participant Validator as "WriteValidator"
    participant WriteBuffer as "WriteBufferImpl::write_lp"
    participant WAL as "WalObjectStore::write_ops"
    participant QueryableBuffer as "QueryableBuffer::buffer_wal_contents"
    participant ObjectStore as "Arc<dyn ObjectStore>"
    
    Client->>HttpApi: "POST /api/v3/write_lp"
    HttpApi->>Validator: "validate_and_parse"
    Validator->>WriteBuffer: "write_lp(db, lp, time)"
    
    WriteBuffer->>WAL: "write_ops(vec![WalOp::Write])"
    WAL->>ObjectStore: "put(wal_path, data)"
    WAL->>QueryableBuffer: "buffer_wal_contents(Arc<WalContents>)"
    QueryableBuffer->>QueryableBuffer: "buffer_write_ops()"
    
    WriteBuffer-->>HttpApi: "BufferedWriteRequest"
    HttpApi-->>Client: "204 No Content"
```

Sources: [influxdb3_server/src/http.rs:625-650](), [influxdb3_write/src/write_buffer/mod.rs:280-350](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:155-160](), [influxdb3_wal/src/object_store.rs:100-150]()

### Query Execution Data Flow

Queries leverage both the in-memory `TableBuffer` and persisted Parquet files:

```mermaid
sequenceDiagram
    participant Client
    participant HttpApi as "HttpApi::query_sql"
    participant QueryExecutor as "QueryExecutorImpl::execute_query"
    participant WriteBuffer as "WriteBufferImpl::get_table_chunks"
    participant QueryableBuffer as "QueryableBuffer::get_table_chunks"
    participant PersistedFiles as "PersistedFiles::get_files_filtered"
    participant DataFusion as "DataFusion Executor"
    
    Client->>HttpApi: "POST /api/v3/query_sql"
    HttpApi->>QueryExecutor: "execute_query(db, query)"
    QueryExecutor->>WriteBuffer: "get_table_chunks(db, table, filter)"
    
    par Memory Chunks
        WriteBuffer->>QueryableBuffer: "get_table_chunks() -> BufferChunk"
    and Persistent Chunks  
        WriteBuffer->>PersistedFiles: "get_files_filtered() -> ParquetFile"
    end
    
    WriteBuffer-->>QueryExecutor: "Vec<Arc<dyn QueryChunk>>"
    QueryExecutor->>DataFusion: "execute_stream()"
    DataFusion-->>HttpApi: "SendableRecordBatchStream"
    HttpApi-->>Client: "Arrow Results"
```

Sources: [influxdb3_server/src/http.rs:450-500](), [influxdb3_write/src/write_buffer/mod.rs:355-448](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:99-144](), [influxdb3_write/src/write_buffer/persisted_files.rs:1-100]()

For a deep dive into the write path lifecycle, snapshot process, and startup recovery, see [Data Flow](#2.2).

## Storage and Persistence

The system uses a tiered storage architecture centered around the `object_store` crate. Data is first written to a `WalObjectStore` for durability and then periodically snapshotted into Parquet files by the `Persister`.

| Component | Responsibility | Code Entity |
|-----------|----------------|-------------|
| **WAL** | Sequential write durability | `influxdb3_wal::object_store::WalObjectStore` |
| **Buffer** | In-memory queryable state | `influxdb3_write::write_buffer::queryable_buffer::QueryableBuffer` |
| **Persistence** | Background Parquet serialization | `influxdb3_write::persister::Persister` |
| **Catalog** | Metadata and schema management | `influxdb3_catalog::catalog::Catalog` |

Sources: [influxdb3_wal/src/object_store.rs:35-47](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54](), [influxdb3_write/src/persister.rs:80-100](), [influxdb3_catalog/src/catalog.rs:95-102]()

## Extension and Processing

InfluxDB 3 Core includes a `ProcessingEngineManagerImpl` that manages plugins written in Python. These plugins can be triggered by WAL events, schedules, or specific HTTP request paths.

```mermaid
graph LR
    subgraph "Triggers"
        W[WalEvent]
        S[ScheduleEvent]
        R[RequestEvent]
    end
    
    subgraph "Engine"
        PEM[ProcessingEngineManagerImpl]
        PChannels[PluginChannels]
    end
    
    subgraph "Python VM"
        Py[PyO3 Runtime]
        Plugin[User Plugin]
    end
    
    W --> PChannels
    S --> PChannels
    R --> PChannels
    PChannels --> PEM
    PEM --> Py
    Py --> Plugin
```

Sources: [influxdb3_processing_engine/src/lib.rs:109-124](), [influxdb3_processing_engine/src/lib.rs:127-134](), [influxdb3_processing_engine/src/lib.rs:140-180]()

---

# Page: Component Relationships

# Component Relationships

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [influxdb3_write/src/write_buffer/table_buffer.rs](influxdb3_write/src/write_buffer/table_buffer.rs)
- [influxdb3_write/src/write_buffer/validator.rs](influxdb3_write/src/write_buffer/validator.rs)

</details>



This page details how the core crates in the InfluxDB 3.x workspace interact and depend on each other. It covers the dependency graph, interface contracts, and the relationship between high-level system components and their underlying code entities.

## Workspace Structure

InfluxDB 3.x consists of a Cargo workspace where the main entry point is the `influxdb3` binary crate, which orchestrates several specialized service crates.

```mermaid
graph TB
    subgraph "Main Binary [influxdb3]"
        cmd_serve["commands::serve::serve"]
    end
    
    subgraph "Core Services"
        influxdb3_server["influxdb3_server<br/>HttpApi / Server"]
        influxdb3_processing_engine["influxdb3_processing_engine<br/>ProcessingEngineManagerImpl"]
        influxdb3_write["influxdb3_write<br/>WriteBufferImpl / Persister"]
        influxdb3_wal["influxdb3_wal<br/>WalObjectStore"]
        influxdb3_cache["influxdb3_cache<br/>LastCacheProvider / ParquetCache"]
        influxdb3_catalog["influxdb3_catalog<br/>Catalog / Repository"]
    end
    
    subgraph "API & Types"
        influxdb3_client["influxdb3_client<br/>Client"]
        influxdb3_types["influxdb3_types<br/>Precision / WriteParams"]
        influxdb3_id["influxdb3_id<br/>DbId / TableId"]
    end
    
    cmd_serve --> influxdb3_server
    cmd_serve --> influxdb3_write
    influxdb3_server --> influxdb3_write
    influxdb3_server --> influxdb3_processing_engine
    influxdb3_write --> influxdb3_wal
    influxdb3_write --> influxdb3_catalog
    influxdb3_write --> influxdb3_cache
    influxdb3_processing_engine --> influxdb3_catalog
    influxdb3_processing_engine --> influxdb3_write
```

**Sources:** [influxdb3/src/commands/serve.rs:28-50](), [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_server/src/http.rs:39-50]()

## Core Component Interactions

The system is built around a central `Catalog` and a `WriteBuffer` that manages the lifecycle of data from ingestion to persistence.

### Write System and Storage
The `WriteBufferImpl` acts as the primary coordinator for incoming data. It validates writes against the `Catalog`, logs them to the `Wal`, and updates in-memory caches.

```mermaid
graph TD
    subgraph "Ingestion Path"
        HttpApi["HttpApi::write_lp_v3"]
        WriteBuffer["WriteBufferImpl"]
        Validator["WriteValidator"]
        WAL["WalObjectStore"]
    end

    subgraph "State & Cache"
        Catalog["Catalog"]
        LastCache["LastCacheProvider"]
        QueryBuffer["QueryableBuffer"]
    end

    subgraph "Persistence"
        Persister["Persister"]
        ObjStore["ObjectStore"]
    end

    HttpApi -- "BufferedWriteRequest" --> WriteBuffer
    WriteBuffer -- "validate" --> Validator
    Validator -- "lookup/update" --> Catalog
    WriteBuffer -- "write_ops" --> WAL
    WriteBuffer -- "buffer_wal_contents" --> QueryBuffer
    QueryBuffer -- "update" --> LastCache
    WriteBuffer -- "persist" --> Persister
    Persister -- "put" --> ObjStore
```

**Sources:** [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54](), [influxdb3_server/src/http.rs:1400-1420](), [influxdb3_write/src/persister.rs:114-132]()

### Component Interface Contracts

| Provider Crate | Component | Consumer Crate | Contract / Trait |
|:---|:---|:---|:---|
| `influxdb3_write` | `WriteBufferImpl` | `influxdb3_server` | `WriteBuffer` trait (Bufferer + ChunkContainer) [influxdb3_write/src/lib.rs:63-63]() |
| `influxdb3_wal` | `WalObjectStore` | `influxdb3_write` | `Wal` trait (write_ops, flush_buffer) [influxdb3_wal/src/lib.rs:60-114]() |
| `influxdb3_catalog` | `Catalog` | `influxdb3_write` | Schema validation and ID mapping [influxdb3_catalog/src/catalog.rs:95-102]() |
| `influxdb3_cache` | `LastCacheProvider` | `influxdb3_write` | `write_wal_contents_to_cache` [influxdb3_write/src/write_buffer/queryable_buffer.rs:147-151]() |
| `influxdb3_processing_engine` | `ProcessingEngineManagerImpl` | `influxdb3_server` | Plugin execution and trigger handling [influxdb3_processing_engine/src/lib.rs:109-124]() |

## Data Flow Entities

This diagram bridges the natural language system names to specific code entities (structs and functions) used during the write and query lifecycle.

```mermaid
graph LR
    subgraph "Natural Language: Ingestion"
        direction LR
        LP["Line Protocol"] -- "HttpApi::write_lp_v3" --> WB["Write Buffer"]
        WB -- "WalObjectStore::write_ops" --> WalFile["WAL File"]
    end

    subgraph "Code Entity Space"
        direction TB
        struct_WB["WriteBufferImpl [influxdb3_write]"]
        struct_Catalog["Catalog [influxdb3_catalog]"]
        struct_Wal["WalObjectStore [influxdb3_wal]"]
        fn_write["write_lp() [influxdb3_write/src/lib.rs:70]"]
        fn_notify["WalFileNotifier::notify() [influxdb3_wal/src/lib.rs:120]"]
    end

    LP -.-> fn_write
    WB -.-> struct_WB
    struct_WB -- "uses" --> struct_Catalog
    struct_WB -- "calls" --> struct_Wal
    WalFile -.-> fn_notify
```

**Sources:** [influxdb3_write/src/lib.rs:67-78](), [influxdb3_wal/src/lib.rs:119-132](), [influxdb3_server/src/http.rs:1405-1415]()

## Detailed Relationship: WriteBuffer and Persister

The `WriteBufferImpl` holds an `Arc<Persister>` and an `Arc<QueryableBuffer>`. When the WAL triggers a snapshot, the `QueryableBuffer` orchestrates the conversion of in-memory `TableBuffer` data into Parquet files via the `Persister`.

1.  **Ingestion**: `WriteBufferImpl::write_lp` receives data [influxdb3_write/src/write_buffer/mod.rs:260-270]().
2.  **Buffering**: Data is moved into `QueryableBuffer` which maintains a `BufferState` containing `TableBuffer` instances [influxdb3_write/src/write_buffer/queryable_buffer.rs:81-96]().
3.  **Snapshotting**: The `QueryableBuffer` identifies chunks to persist and calls `Persister::persist_table_batches` [influxdb3_write/src/write_buffer/queryable_buffer.rs:163-185]().
4.  **Persistence**: The `Persister` serializes `RecordBatch` streams to Parquet and uploads to the `ObjectStore` [influxdb3_write/src/persister.rs:166-171]().
5.  **Catalog Update**: Once persisted, the `PersistedSnapshot` metadata is saved, and the `Catalog` is updated with new file references [influxdb3_write/src/persister.rs:182-190]().

```mermaid
graph TD
    subgraph "influxdb3_write::write_buffer"
        WBI["WriteBufferImpl"]
        QB["QueryableBuffer"]
        TB["TableBuffer"]
    end

    subgraph "influxdb3_write::persister"
        P["Persister"]
        MW["TrackedMemoryArrowWriter"]
    end

    WBI --> QB
    QB --> TB
    QB -- "batches" --> P
    P -- "uses" --> MW
    P -- "writes" --> Obj["ObjectStore"]
```

**Sources:** [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54](), [influxdb3_write/src/persister.rs:114-132](), [influxdb3_server/src/http.rs:49-50]()

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [influxdb3_write/src/write_buffer/table_buffer.rs](influxdb3_write/src/write_buffer/table_buffer.rs)
- [influxdb3_write/src/write_buffer/validator.rs](influxdb3_write/src/write_buffer/validator.rs)

</details>



## Purpose and Scope

This document traces how data flows through InfluxDB 3 Core from initial ingestion through persistence and eventual querying. It covers the complete journey of data from HTTP/gRPC API endpoints, through validation and buffering, to Write-Ahead Log (WAL) persistence, in-memory storage, and final Parquet file persistence. The document also explains how queries access this data from multiple sources and how the system coordinates between different storage layers.

For information about the individual components and their architectural relationships, see [Component Relationships](2.1). For details about specific storage implementations, see [Storage System](4).

## Write Data Flow Overview

The write path in InfluxDB 3 Core follows a multi-stage pipeline designed for both durability and immediate queryability:

```mermaid
graph TD
    Client["HTTP/gRPC Client"] --> API["HttpApi::write_lp"]
    API --> Validator["WriteValidator"]
    Validator --> Catalog["Catalog Updates"]
    Validator --> WriteBuffer["WriteBufferImpl::write_lp"]
    WriteBuffer --> WAL["WalObjectStore"]
    WriteBuffer --> Buffer["QueryableBuffer"]
    WAL --> ObjectStore["Object Storage"]
    WAL --> Notifier["WalFileNotifier::notify"]
    Notifier --> Cache["Cache Updates"]
    Notifier --> QueryableData["Queryable In-Memory Data"]
    
    Buffer --> Snapshot["Periodic Snapshots"]
    Snapshot --> Parquet["Parquet Files"]
    Parquet --> ObjectStore
```

**Write Path Data Flow**

The write process begins when clients send line protocol data to HTTP endpoints like `/api/v3/write_lp`. The `HttpApi` receives this data and delegates to `WriteBufferImpl::write_lp`, which orchestrates the entire write pipeline to ensure both durability and immediate queryability.

Sources: [influxdb3_server/src/http.rs:625-655](), [influxdb3_write/src/write_buffer/mod.rs:289-353]()

### Validation and Catalog Updates

```mermaid
graph LR
    LP["Line Protocol"] --> WV["WriteValidator::initialize"]
    WV --> Parse["v1_parse_lines_and_catalog_updates"]
    Parse --> Catalog["commit_catalog_changes"]
    Catalog --> Success["convert_lines_to_buffer"]
    Catalog --> Retry["Prompt::Retry"]
    Retry --> WV
    Success --> WalOps["Vec<WalOp>"]
```

**Validation and Schema Evolution**

Before data can be written, it must be validated against the current schema and potentially trigger schema evolution. The `WriteValidator` handles line protocol parsing and ensures all writes are schema-compatible before proceeding to durability guarantees.

Sources: [influxdb3_write/src/write_buffer/mod.rs:304-315](), [influxdb3_write/src/write_buffer/validator.rs:1-50]()

### WAL and Durability

```mermaid
graph TD
    WalOps["Vec<WalOp::Write>"] --> WriteOps["wal.write_ops"]
    WriteOps --> Buffer["In-Memory WAL Buffer"]
    Buffer --> Flush["Periodic Flush"]
    Flush --> ObjStore["Object Store WAL File"]
    ObjStore --> Notify["notify WalFileNotifier"]
    Notify --> QueryableBuffer["QueryableBuffer::notify"]
    Notify --> CacheUpdate["Cache Updates"]
    
    QueryableBuffer --> InMemory["In-Memory Query Data"]
    CacheUpdate --> LastCache["LastCacheProvider"]
    CacheUpdate --> DistinctCache["DistinctCacheProvider"]
```

**WAL Persistence and Notification**

The WAL system provides durability guarantees by buffering writes in memory and periodically flushing them to object storage. Once persisted, the `WalFileNotifier` interface ensures that all downstream components (caches, queryable buffers) are updated with the new data.

Sources: [influxdb3_write/src/write_buffer/mod.rs:318-331](), [influxdb3_wal/src/object_store.rs:100-200](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:147-160]()

## Query Data Flow Overview

The query path must coordinate data access across multiple sources to provide a unified view:

```mermaid
graph TD
    Client["Query Client"] --> API["HttpApi / gRPC"]
    API --> QE["QueryExecutorImpl"]
    QE --> Plan["Query Planning"]
    Plan --> Sources["Multi-Source Data Access"]
    
    Sources --> BufferChunks["QueryableBuffer::get_table_chunks"]
    Sources --> ParquetChunks["PersistedFiles::get_files_filtered"]
    Sources --> CacheData["Cache Providers"]
    
    BufferChunks --> InMemoryData["In-Memory RecordBatch"]
    ParquetChunks --> ParquetFiles["Parquet File Chunks"]
    CacheData --> LastCache["Last Value Cache"]
    CacheData --> DistinctCache["Distinct Value Cache"]
    
    InMemoryData --> DF["DataFusion Execution"]
    ParquetFiles --> DF
    LastCache --> DF
    DistinctCache --> DF
    
    DF --> Results["Query Results"]
```

**Multi-Source Query Execution**

Queries must seamlessly access data from multiple sources: in-memory buffers containing recent writes, persisted Parquet files for historical data, and various cache layers for optimized access patterns. The `QueryExecutorImpl` coordinates this through DataFusion's query engine.

Sources: [influxdb3_server/src/http.rs:1145-1250](), [influxdb3_write/src/write_buffer/mod.rs:355-448]()

### Chunk Assembly and Filtering

```mermaid
graph LR
    Filter["ChunkFilter"] --> BufferFilter["buffer.get_table_chunks"]
    Filter --> FileFilter["persisted_files.get_files_filtered"]
    
    BufferFilter --> BufferChunks["Vec<BufferChunk>"]
    FileFilter --> ParquetPaths["Vec<ParquetFile>"]
    
    ParquetPaths --> Cache["parquet_cache.register"]
    ParquetPaths --> ParquetChunks["Vec<ParquetChunk>"]
    
    BufferChunks --> Combine["Combined Chunk List"]
    ParquetChunks --> Combine
    Combine --> DataFusion["DataFusion QueryChunk"]
```

**Chunk Assembly for Query Execution**

The system assembles query chunks from multiple sources, applying time-based and other filters to minimize data scanning. Parquet files are also registered with the cache system to optimize future access patterns.

Sources: [influxdb3_write/src/write_buffer/mod.rs:366-448](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:96-144]()

## Storage and Persistence Flow

Data persistence follows a structured approach that balances write performance with query optimization:

```mermaid
graph TD
    InMemory["In-Memory Buffer Data"] --> SnapshotTrigger["Snapshot Trigger"]
    SnapshotTrigger --> TableBuffers["Table Buffer Snapshots"]
    TableBuffers --> PersistJobs["Vec<PersistJob>"]
    
    PersistJobs --> ParallelPersist["Parallel Persistence Tasks"]
    ParallelPersist --> ParquetWrite["Parquet File Writing"]
    ParquetWrite --> ObjectStore["Object Store"]
    
    ParquetWrite --> SnapshotInfo["PersistedSnapshot"]
    SnapshotInfo --> SnapshotFile["Snapshot Info File"]
    SnapshotFile --> ObjectStore
    
    SnapshotInfo --> PersistedFiles["PersistedFiles Index"]
    PersistedFiles --> QueryAccess["Query-Time Access"]
```

**Snapshot-Based Persistence**

The system periodically creates snapshots of in-memory data, converting it to optimized Parquet files. This process is coordinated through the WAL's snapshot mechanism and results in both the Parquet data files and metadata files that track what was persisted.

Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:161-232](), [influxdb3_write/src/persister.rs:85-150]()

### Persistence Job Execution

```mermaid
graph LR
    SnapshotDetails["SnapshotDetails"] --> Jobs["PersistJob Creation"]
    Jobs --> Path["ParquetFilePath"]
    Jobs --> Batch["RecordBatch"]
    Jobs --> Schema["Schema Info"]
    
    Path --> Persister["Persister::persist_file"]
    Batch --> Persister
    Schema --> Persister
    
    Persister --> ArrowWriter["TrackedMemoryArrowWriter"]
    ArrowWriter --> Compression["Parquet Compression"]
    Compression --> Upload["Object Store Upload"]
    
    Upload --> Metadata["ParquetFile Metadata"]
    Metadata --> SnapshotUpdate["Update PersistedSnapshot"]
```

**Individual File Persistence**

Each persistence job handles writing a single table's data for a specific time chunk. The process uses Arrow's Parquet writer with memory tracking and compression, generating metadata that becomes part of the overall snapshot record.

Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:300-350](), [influxdb3_write/src/persister.rs:166-172](), [influxdb3_write/src/persister.rs:200-300]()

## Cache System Coordination

The cache system operates as an integrated layer that accelerates common query patterns:

```mermaid
graph TD
    WalNotify["WAL File Notification"] --> CacheWrite["write_wal_contents_to_cache"]
    CacheWrite --> LastCache["LastCacheProvider::write_wal_contents_to_cache"]
    CacheWrite --> DistinctCache["DistinctCacheProvider::write_wal_contents_to_cache"]
    
    Query["Query Execution"] --> CacheRead["Cache Access"]
    CacheRead --> LastCacheRead["Last Value Queries"]
    CacheRead --> DistinctCacheRead["Distinct Value Queries"]
    CacheRead --> ParquetCache["Parquet File Cache"]
    
    ParquetCache --> FileRequests["cache_parquet_files"]
    FileRequests --> CacheRequests["CacheRequest::create_eventual_mode_cache_request"]
    CacheRequests --> Oracle["ParquetCacheOracle::register"]
```

**Integrated Cache Updates**

All cache layers are updated synchronously when new WAL data becomes available. This ensures that cached data remains consistent with the latest writes while providing optimized access for common query patterns like "last value" and "distinct values".

Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:147-151](), [influxdb3_write/src/write_buffer/mod.rs:467-492]()

## Recovery and Replay Flow

System startup involves carefully reconstructing state from persistent storage:

```mermaid
graph TD
    Startup["System Startup"] --> LoadSnapshots["persister.load_snapshots"]
    LoadSnapshots --> PersistedFiles["PersistedFiles::new_from_persisted_snapshots"]
    LoadSnapshots --> SequenceNumbers["Extract Sequence Numbers"]
    
    SequenceNumbers --> WalCreate["WalObjectStore::new"]
    WalCreate --> WalReplay["wal.replay"]
    WalReplay --> LoadWalFiles["load_all_wal_file_paths"]
    WalReplay --> ConcurrentReplay["Concurrent WAL Replay"]
    
    ConcurrentReplay --> NotifyBuffer["notify QueryableBuffer"]
    NotifyBuffer --> CacheReplay["Rebuild Caches"]
    NotifyBuffer --> BufferReplay["Rebuild In-Memory Buffer"]
    
    CacheReplay --> LastCacheReplay["LastCacheProvider Rebuild"]
    CacheReplay --> DistinctCacheReplay["DistinctCacheProvider Rebuild"]
```

**Startup Recovery Process**

The system reconstructs its complete state by first loading the most recent snapshots to establish the baseline persisted state, then replaying any WAL files created since those snapshots. This process rebuilds both the queryable in-memory buffers and all cache layers.

Sources: [influxdb3_write/src/write_buffer/mod.rs:196-279](), [influxdb3_wal/src/object_store.rs:52-94]()

### WAL Replay Mechanics

```mermaid
graph LR
    WalFiles["WAL File List"] --> Filter["Filter by Sequence Number"]
    Filter --> ConcurrencyLimit["wal_replay_concurrency_limit"]
    ConcurrencyLimit --> ParallelReplay["Parallel File Processing"]
    
    ParallelReplay --> Deserialize["verify_file_type_and_deserialize"]
    Deserialize --> WalContents["WalContents"]
    WalContents --> Notify["file_notifier.notify"]
    
    Notify --> BufferOps["buffer_write_ops"]
    Notify --> CacheOps["Cache Updates"]
    BufferOps --> QueryReady["Query-Ready State"]
```

**Concurrent WAL Replay**

WAL replay processes multiple files concurrently (controlled by `wal_replay_concurrency_limit`) to minimize startup time. Each file is deserialized and its contents are fed through the same notification pipeline used during normal operation, ensuring consistency between recovery and runtime behavior.

Sources: [influxdb3_wal/src/object_store.rs:400-500](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:155-160]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [influxdb3/Cargo.toml](influxdb3/Cargo.toml)
- [influxdb3/src/commands/create.rs](influxdb3/src/commands/create.rs)
- [influxdb3/src/commands/serve.rs](influxdb3/src/commands/serve.rs)
- [influxdb3/src/commands/update.rs](influxdb3/src/commands/update.rs)
- [influxdb3/src/main.rs](influxdb3/src/main.rs)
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
- [influxdb3_server/Cargo.toml](influxdb3_server/Cargo.toml)
- [influxdb3_server/src/all_paths.rs](influxdb3_server/src/all_paths.rs)
- [influxdb3_server/src/http.rs](influxdb3_server/src/http.rs)
- [influxdb3_server/src/lib.rs](influxdb3_server/src/lib.rs)
- [influxdb3_server/tests/lib.rs](influxdb3_server/tests/lib.rs)
- [influxdb3_types/Cargo.toml](influxdb3_types/Cargo.toml)
- [influxdb3_types/src/http.rs](influxdb3_types/src/http.rs)
- [influxdb3_wal/Cargo.toml](influxdb3_wal/Cargo.toml)
- [influxdb3_wal/src/lib.rs](influxdb3_wal/src/lib.rs)
- [influxdb3_wal/src/object_store.rs](influxdb3_wal/src/object_store.rs)
- [influxdb3_write/Cargo.toml](influxdb3_write/Cargo.toml)
- [influxdb3_write/src/lib.rs](influxdb3_write/src/lib.rs)
- [influxdb3_write/src/paths.rs](influxdb3_write/src/paths.rs)
- [influxdb3_write/src/persister.rs](influxdb3_write/src/persister.rs)
- [influxdb3_write/src/write_buffer/mod.rs](influxdb3_write/src/write_buffer/mod.rs)
- [influxdb3_write/src/write_buffer/persisted_files.rs](influxdb3_write/src/write_buffer/persisted_files.rs)
- [influxdb3_write/src/write_buffer/queryable_buffer.rs](influxdb3_write/src/write_buffer/queryable_buffer.rs)
- [influxdb3_write/src/write_buffer/validator.rs](influxdb3_write/src/write_buffer/validator.rs)

</details>



This document provides an overview of the main system components that make up InfluxDB 3 Core, describing their responsibilities and interactions through specific code entities. Understanding these components is essential for developers working on the codebase.

## System Component Overview

InfluxDB 3 Core is built around several major components implemented as specific Rust structs and traits. The following diagram shows the primary code entities and their relationships:

```mermaid
graph TD
    HttpApi["HttpApi"] -->|"write_lp()"| WriteBufferImpl["WriteBufferImpl"]
    HttpApi -->|"execute_sql()"| QueryExecutorImpl["QueryExecutorImpl"]
    HttpApi -->|"plugin requests"| ProcessingEngineManagerImpl["ProcessingEngineManagerImpl"]
    
    subgraph "Write Path Components"
        WriteBufferImpl -->|"validate"| WriteValidator["WriteValidator"]
        WriteBufferImpl -->|"write_ops()"| WalObjectStore["WalObjectStore"]
        WriteBufferImpl -->|"update_schema()"| Catalog["Catalog"]
        WriteBufferImpl -->|"get_table_chunks()"| QueryableBuffer["QueryableBuffer"]
        WriteBufferImpl -->|"persist"| Persister["Persister"]
        
        WalObjectStore -->|"notify()"| QueryableBuffer
        QueryableBuffer -->|"buffer_write_ops()"| TableBuffer["TableBuffer"]
    end
    
    subgraph "Query Path Components"
        QueryExecutorImpl -->|"db_schema()"| Catalog
        QueryExecutorImpl -->|"get_table_chunks()"| WriteBufferImpl
        QueryExecutorImpl -->|"last_cache_provider()"| LastCacheProvider["LastCacheProvider"]
        QueryExecutorImpl -->|"distinct_cache_provider()"| DistinctCacheProvider["DistinctCacheProvider"]
    end
    
    subgraph "Storage Layer"
        Persister -->|"put()"| ObjectStore["Arc<dyn ObjectStore>"]
        WalObjectStore -->|"put()"| ObjectStore
        Catalog -->|"persist_catalog()"| ObjectStore
    end
```

Sources:
- [influxdb3_server/src/http.rs:568-577]()
- [influxdb3_write/src/write_buffer/mod.rs:156-172]()
- [influxdb3_server/src/http.rs:1040-1070]()
- [influxdb3_processing_engine/src/lib.rs:109-124]()

## Write System

The write system is implemented through the `WriteBufferImpl` struct and associated components that handle data ingestion, validation, and persistence. For details, see [Write System](#3.1).

### WriteBufferImpl Class Hierarchy

```mermaid
graph TD
    WriteBufferImpl["WriteBufferImpl"] -.->|"implements"| Bufferer["trait Bufferer"]
    WriteBufferImpl -.->|"implements"| ChunkContainer["trait ChunkContainer"] 
    WriteBufferImpl -.->|"implements"| DistinctCacheManager["trait DistinctCacheManager"]
    WriteBufferImpl -.->|"implements"| LastCacheManager["trait LastCacheManager"]
    WriteBufferImpl -.->|"implements"| WriteBuffer["trait WriteBuffer"]
    
    subgraph "WriteBufferImpl Fields"
        WriteBufferImplFields["catalog: Arc<Catalog><br/>persister: Arc<Persister><br/>wal: Arc<dyn Wal><br/>buffer: Arc<QueryableBuffer><br/>last_cache: Arc<LastCacheProvider><br/>distinct_cache: Arc<DistinctCacheProvider>"]
    end
    
    WriteBufferImpl --> WriteBufferImplFields
```

### Key WriteBufferImpl Methods

The `WriteBufferImpl` orchestrates the write path through these key methods:

| Method | Purpose | Key Implementation Details |
|--------|---------|---------------------------|
| `write_lp()` | Main entry point for writes | Calls `WriteValidator::initialize()` then `write_ops()` |
| `get_table_chunks()` | Provides data for queries | Combines buffer chunks with persisted Parquet files |
| `wal()` | Returns the WAL instance | Access to the `Wal` trait implementation |

Sources:
- [influxdb3_write/src/write_buffer/mod.rs:156-172]()
- [influxdb3_write/src/lib.rs:67-103]()
- [influxdb3_write/src/write_buffer/mod.rs:218-280]()

### WriteValidator Component

The `WriteValidator` validates line protocol against the catalog schema. It ensures that incoming data matches existing column types and updates the catalog for new tables or columns.

Sources:
- [influxdb3_write/src/write_buffer/validator.rs:1-50]()
- [influxdb3_write/src/write_buffer/mod.rs:11-23]()

## Write-Ahead Log (WAL)

The WAL provides durability guarantees by logging operations before they are acknowledged. For details, see [Write-Ahead Log (WAL)](#3.2).

### WalObjectStore Implementation

The `WalObjectStore` struct implements the `Wal` trait and provides durability using object storage.

| Component | Responsibility |
|-----------|---------------|
| `WalConfig` | Configures flush intervals and segment sizes |
| `WalFileNotifier` | Notifies the system when WAL segments are persisted |
| `WalOp` | Represents a single operation (Write, Delete, etc.) |

Sources:
- [influxdb3_wal/src/lib.rs:1-115]()
- [influxdb3_write/src/write_buffer/mod.rs:44-47]()

## Query System

The query system processes SQL and InfluxQL queries using DataFusion. For details, see [Query System](#3.3).

### QueryExecutorImpl Structure

The `QueryExecutorImpl` is the primary entry point for query execution, managing planning and execution against both the `WriteBuffer` and persisted storage.

Sources:
- [influxdb3/src/commands/serve.rs:28-28]()
- [influxdb3_server/src/http.rs:39-41]()

## Catalog and Schema Management

The catalog manages the metadata for databases, tables, and columns. For details, see [Catalog and Schema Management](#3.4).

### Catalog Component Structure

```mermaid
graph TD
    Catalog["Catalog"] --> InnerCatalog["InnerCatalog"]
    InnerCatalog --> Repository["Repository<DbId, DatabaseSchema>"]
    DatabaseSchema --> TableRepository["Repository<TableId, TableDefinition>"]
    TableDefinition --> Schema["Schema"]
```

Sources:
- [influxdb3_catalog/src/catalog.rs:94-102]()
- [influxdb3_catalog/src/catalog.rs:201-216]()
- [influxdb3_write/src/lib.rs:31-32]()

## Cache System

The cache system provides high-performance access to specific data patterns, such as last-values or distinct values. For details, see [Cache System](#3.5).

### Cache Provider Implementations

| Provider | Purpose |
|----------|---------|
| `LastCacheProvider` | Stores the most recent value for specific tags/fields. |
| `DistinctCacheProvider` | Stores unique values for specific columns. |
| `ParquetCache` | Caches Parquet file metadata and data. |

Sources:
- [influxdb3_cache/src/lib.rs:1-50]()
- [influxdb3_write/src/write_buffer/mod.rs:31-38]()

## Processing Engine

The processing engine runs Python-based plugins in response to system events. For details, see [Processing Engine](#3.6).

### ProcessingEngineManagerImpl Structure

The `ProcessingEngineManagerImpl` coordinates the lifecycle of plugins and dispatches events like `WalEvent` or `ScheduleEvent` to the embedded Python VM.

Sources:
- [influxdb3_processing_engine/src/lib.rs:109-124]()
- [influxdb3_processing_engine/src/lib.rs:138-180]()

## System Tables and Observability

The system provides internal visibility through the `system.*` schema and event tracking. For details, see [System Tables and Observability](#3.7).

### Observability Components

| Component | Responsibility |
|-----------|---------------|
| `SysEventStore` | Tracks internal system events (snapshots, errors, etc.). |
| `TelemetryStore` | Manages usage metrics and telemetry reporting. |

Sources:
- [influxdb3/src/commands/serve.rs:34-38]()
- [influxdb3_server/src/lib.rs:33-33]()

## Data Flow

### Write Path Data Flow

```mermaid
sequenceDiagram
    participant Client
    participant HttpApi
    participant WriteBufferImpl
    participant WriteValidator
    participant WalObjectStore
    participant QueryableBuffer
    
    Client->>HttpApi: POST /api/v3/write
    HttpApi->>WriteBufferImpl: write_lp()
    WriteBufferImpl->>WriteValidator: validate schema
    WriteBufferImpl->>WalObjectStore: write_ops()
    WalObjectStore-->>WriteBufferImpl: ack
    WriteBufferImpl->>QueryableBuffer: buffer_wal_contents()
    HttpApi-->>Client: 204 No Content
```

Sources:
- [influxdb3_server/src/http.rs:1040-1070]()
- [influxdb3_write/src/write_buffer/mod.rs:289-353]()
- [influxdb3_write/src/write_buffer/queryable_buffer.rs:153-159]()

---

# Page: Write System

# Write System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [influxdb3_write/src/write_buffer/table_buffer.rs](influxdb3_write/src/write_buffer/table_buffer.rs)
- [influxdb3_write/src/write_buffer/validator.rs](influxdb3_write/src/write_buffer/validator.rs)

</details>



The Write System is responsible for ingesting, validating, buffering, and persisting time-series data in InfluxDB 3 Core. It handles incoming line protocol data through HTTP APIs, validates it against the catalog schema, provides durability through a Write-Ahead Log (WAL), and maintains queryable in-memory buffers. For information about the query system that reads from these buffers, see [Query System](3.3). For details about storage persistence, see [Storage System](4).

## Architecture Overview

The Write System is built around several key components that work together to provide a robust data ingestion pipeline:

```mermaid
graph TB
    subgraph "HTTP Layer"
        HTTP_API["HttpApi::write_lp()"]
        WRITE_PARAMS["WriteParams"]
    end
    
    subgraph "Write Buffer Layer"
        WRITE_BUFFER_IMPL["WriteBufferImpl"]
        WRITE_VALIDATOR["WriteValidator"]
        BUFFERED_WRITE_REQ["BufferedWriteRequest"]
    end
    
    subgraph "Storage Layer"
        WAL["WalObjectStore"]
        QUERYABLE_BUFFER["QueryableBuffer"]
        PERSISTER["Persister"]
    end
    
    subgraph "Catalog Layer"
        CATALOG["Catalog"]
        DB_SCHEMA["DatabaseSchema"]
        TABLE_DEF["TableDefinition"]
    end
    
    HTTP_API --> WRITE_BUFFER_IMPL
    WRITE_BUFFER_IMPL --> WRITE_VALIDATOR
    WRITE_VALIDATOR --> CATALOG
    WRITE_VALIDATOR --> BUFFERED_WRITE_REQ
    WRITE_BUFFER_IMPL --> WAL
    WRITE_BUFFER_IMPL --> QUERYABLE_BUFFER
    QUERYABLE_BUFFER --> PERSISTER
    CATALOG --> DB_SCHEMA
    DB_SCHEMA --> TABLE_DEF
```

Sources: [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_server/src/http.rs:568-577](), [influxdb3_write/src/lib.rs:70-78](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54]()

## Write Data Flow

The following diagram shows the complete flow of data from HTTP request to persistent storage, mapping natural language steps to code entities:

```mermaid
sequenceDiagram
    participant Client
    participant HttpApi as "HttpApi (influxdb3_server/src/http.rs)"
    participant WriteBufferImpl as "WriteBufferImpl (influxdb3_write/src/write_buffer/mod.rs)"
    participant WriteValidator as "WriteValidator (influxdb3_write/src/write_buffer/validator.rs)"
    participant Catalog as "Catalog (influxdb3_catalog/src/catalog.rs)"
    participant Wal as "WalObjectStore (influxdb3_wal/src/object_store.rs)"
    participant QueryableBuffer as "QueryableBuffer (influxdb3_write/src/write_buffer/queryable_buffer.rs)"
    participant Persister as "Persister (influxdb3_write/src/persister.rs)"
    
    Client->>HttpApi: POST /api/v3/write_lp
    HttpApi->>WriteBufferImpl: write_lp()
    WriteBufferImpl->>WriteValidator: v1_parse_lines_and_catalog_updates()
    WriteValidator->>Catalog: validate_and_update_schema()
    Catalog-->>WriteValidator: schema_updates
    WriteValidator-->>WriteBufferImpl: validated_data (BufferedWriteRequest)
    WriteBufferImpl->>Wal: write_ops()
    WriteBufferImpl->>QueryableBuffer: buffer_wal_contents()
    QueryableBuffer->>Persister: persist_to_parquet()
    HttpApi-->>Client: HTTP 204 No Content
```

Sources: [influxdb3_server/src/http.rs:625-656](), [influxdb3_write/src/write_buffer/mod.rs:289-353](), [influxdb3_write/src/write_buffer/validator.rs:38-89](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:163-185]()

## Core Components

### WriteBufferImpl

The `WriteBufferImpl` is the central coordinator for all write operations. It implements the `Bufferer` trait and manages the interaction between validation, WAL persistence, and buffering.

| Field | Type | Purpose |
|-------|------|---------|
| `catalog` | `Arc<Catalog>` | Schema management and metadata [influxdb3_write/src/write_buffer/mod.rs:159]() |
| `persister` | `Arc<Persister>` | Object storage interface [influxdb3_write/src/write_buffer/mod.rs:160]() |
| `buffer` | `Arc<QueryableBuffer>` | In-memory queryable data [influxdb3_write/src/write_buffer/mod.rs:166]() |
| `wal` | `Arc<dyn Wal>` | Write-ahead log for durability [influxdb3_write/src/write_buffer/mod.rs:168]() |
| `metrics` | `WriteMetrics` | Operational metrics [influxdb3_write/src/write_buffer/mod.rs:169]() |

The main entry point is the `write_lp` method which processes line protocol strings:

```rust
async fn write_lp(
    &self,
    database: NamespaceName<'static>,
    lp: &str,
    ingest_time: Time,
    accept_partial: bool,
    precision: Precision,
    no_sync: bool,
) -> Result<BufferedWriteRequest>
```

Sources: [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_write/src/write_buffer/mod.rs:289-353]()

### WriteValidator

The `WriteValidator` ensures incoming data conforms to the catalog schema and handles schema evolution. It parses line protocol and validates field types, creating new tables and columns as needed.

Key methods:
- `v1_parse_lines_and_catalog_updates()`: Parses and validates line protocol, identifying necessary catalog changes [influxdb3_write/src/write_buffer/validator.rs:91-185]().
- `commit_catalog_changes()`: Applies schema changes to the catalog using a `CatalogWritePermit` [influxdb3_write/src/write_buffer/validator.rs:38-89]().

Sources: [influxdb3_write/src/write_buffer/validator.rs:38-185]()

### QueryableBuffer

The `QueryableBuffer` maintains in-memory data structures (`BufferState`) that allow recently written data to be immediately queryable. It implements the `WalFileNotifier` trait to receive notifications when WAL files are persisted.

Key responsibilities:
- **Immediate Querying**: Provides `QueryChunk` instances for the query engine via `get_table_chunks()` [influxdb3_write/src/write_buffer/queryable_buffer.rs:99-144]().
- **WAL Integration**: Buffers new WAL data in memory via `buffer_wal_contents()` [influxdb3_write/src/write_buffer/queryable_buffer.rs:155-159]().
- **Snapshot Triggering**: Orchestrates background persistence to Parquet files via `buffer_wal_contents_and_persist_snapshotted_data()` [influxdb3_write/src/write_buffer/queryable_buffer.rs:163-185]().

Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-185]()

## Data Validation and Schema Evolution

The write system performs comprehensive validation of incoming line protocol data:

```mermaid
graph TD
    LINE_PROTOCOL["Line Protocol Input"]
    PARSE["WriteValidator::v1_parse_lines_and_catalog_updates()"]
    VALIDATE_DB["Database Validation"]
    VALIDATE_TABLES["Table Validation"]
    VALIDATE_FIELDS["Field Type Validation"]
    SCHEMA_UPDATE["CatalogBatch Construction"]
    CATALOG_COMMIT["WriteValidator::commit_catalog_changes()"]
    
    LINE_PROTOCOL --> PARSE
    PARSE --> VALIDATE_DB
    VALIDATE_DB --> VALIDATE_TABLES
    VALIDATE_TABLES --> VALIDATE_FIELDS
    VALIDATE_FIELDS --> SCHEMA_UPDATE
    SCHEMA_UPDATE --> CATALOG_COMMIT
```

The validation process handles:
- **Database creation**: Automatically creates databases if they don't exist [influxdb3_write/src/write_buffer/validator.rs:114-125]().
- **Table creation**: Creates new tables from first write [influxdb3_write/src/write_buffer/validator.rs:242-260]().
- **Schema evolution**: Adds new columns with compatible types [influxdb3_write/src/write_buffer/validator.rs:303-315]().
- **Type validation**: Ensures field types match existing schema, returning `ColumnTypeMismatch` on conflict [influxdb3_write/src/write_buffer/mod.rs:77-82]().

Sources: [influxdb3_write/src/write_buffer/validator.rs:91-185](), [influxdb3_write/src/write_buffer/mod.rs:69-146]()

## Write-Ahead Log Integration

The WAL provides durability guarantees for incoming writes. The `Wal` trait defines how operations are persisted before being acknowledged to the client.

```mermaid
graph LR
    subgraph "WAL Persistence"
        WRITE_OPS["Wal::write_ops()"]
        WAL_FILE["WAL File (.wal)"]
        OBJECT_STORE["ObjectStore"]
    end
    
    subgraph "Notification Flow"
        WAL_NOTIFIER["WalFileNotifier"]
        QUERYABLE_BUFFER_NOTIFY["QueryableBuffer::notify()"]
        SNAPSHOT["Snapshot Trigger"]
    end
    
    WRITE_OPS --> WAL_FILE
    WAL_FILE --> OBJECT_STORE
    WAL_FILE --> WAL_NOTIFIER
    WAL_NOTIFIER --> QUERYABLE_BUFFER_NOTIFY
    QUERYABLE_BUFFER_NOTIFY --> SNAPSHOT
```

The `WalConfig` controls:
- `flush_interval`: How often to persist buffered writes (default 1s) [influxdb3_wal/src/lib.rs:161-171]().
- `max_write_buffer_size`: Maximum operations before forced flush [influxdb3_wal/src/lib.rs:140]().
- `snapshot_size`: Number of WAL files to include in snapshots [influxdb3_wal/src/lib.rs:144]().

Sources: [influxdb3_wal/src/lib.rs:59-114](), [influxdb3_wal/src/lib.rs:136-172](), [influxdb3_write/src/write_buffer/mod.rs:318-331]()

## Persister and Checkpointing

The `Persister` handles the conversion of buffered data into permanent Parquet files in object storage.

| Feature | Description |
|---------|-------------|
| **Parquet Serialization** | Uses `ArrowWriter` to convert record batches to Parquet format [influxdb3_write/src/persister.rs:166-171](). |
| **Checkpointing** | Periodically creates `PersistedSnapshotCheckpoint` files to speed up startup by indexing existing Parquet files [influxdb3_write/src/persister.rs:126-132](). |
| **Path Management** | Organizes files using a `node_identifier_prefix` and structured paths (e.g., `ParquetFilePath`) [influxdb3_write/src/persister.rs:121-122](). |

Sources: [influxdb3_write/src/persister.rs:114-165](), [influxdb3_write/src/persister.rs:16-20]()

## Error Handling and Metrics

The write system provides comprehensive observability and robust error handling.

**Error Types (Error Enum)**:
- `ParseError`: Invalid line protocol syntax [influxdb3_write/src/write_buffer/mod.rs:71]().
- `ColumnTypeMismatch`: Field type conflicts with existing schema [influxdb3_write/src/write_buffer/mod.rs:77]().
- `DatabaseDeleted`: Attempt to write to a soft-deleted database [influxdb3_write/src/write_buffer/mod.rs:115]().
- `WalError`: Failures during WAL persistence [influxdb3_write/src/write_buffer/mod.rs:136]().

**Partial Write Support**:
The system can accept partial writes when `accept_partial=true`. It returns a `BufferedWriteRequest` containing a list of `WriteLineError` objects for any failed lines while successfully buffering the valid ones [influxdb3_write/src/lib.rs:135-170]().

Sources: [influxdb3_write/src/write_buffer/mod.rs:69-146](), [influxdb3_write/src/lib.rs:135-170]()

---

# Page: Write-Ahead Log (WAL)

# Write-Ahead Log (WAL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [influxdb3_write/src/write_buffer/table_buffer.rs](influxdb3_write/src/write_buffer/table_buffer.rs)
- [influxdb3_write/src/write_buffer/validator.rs](influxdb3_write/src/write_buffer/validator.rs)

</details>



The Write-Ahead Log (WAL) provides durability guarantees for incoming writes to InfluxDB 3 Core by persisting operations to object storage before they are acknowledged to clients. The WAL serves as a buffer between incoming writes and the eventual persistence as Parquet files, ensuring data is not lost even if the server crashes before a snapshot is taken.

For information about the write buffer that works with the WAL, see [Write System](#3.1). For details about the query system that reads from WAL-buffered data, see [Query System](#3.3).

## Architecture Overview

The WAL implementation consists of several key components that work together to provide durability and efficient batching of write operations.

Title: WAL System Components and Data Flow
```mermaid
graph TB
    subgraph "WAL Components"
        WalTrait["Wal (Trait)"]
        WalObjectStore["WalObjectStore"]
        WalConfig["WalConfig"]
        FlushBuffer["FlushBuffer"]
        SnapshotTracker["SnapshotTracker"]
    end
    
    subgraph "Storage"
        ObjectStore["ObjectStore"]
        WalFiles["WAL Files"]
        SnapshotFiles["Snapshot Files"]
    end
    
    subgraph "Notifiers"
        WalFileNotifier["WalFileNotifier (Trait)"]
        QueryableBuffer["QueryableBuffer"]
        ProcessingEngine["ProcessingEngine"]
    end
    
    subgraph "Write Buffer Integration"
        WriteBufferImpl["WriteBufferImpl"]
        BufferedWriteRequest["BufferedWriteRequest"]
    end
    
    WalTrait --> WalObjectStore
    WalObjectStore --> FlushBuffer
    WalObjectStore --> SnapshotTracker
    WalObjectStore --> ObjectStore
    ObjectStore --> WalFiles
    ObjectStore --> SnapshotFiles
    
    WalObjectStore --> WalFileNotifier
    WalFileNotifier --> QueryableBuffer
    WalFileNotifier --> ProcessingEngine
    
    WriteBufferImpl --> WalTrait
    WriteBufferImpl --> BufferedWriteRequest
```
Sources: [influxdb3_wal/src/lib.rs:60-114](), [influxdb3_wal/src/object_store.rs:35-47](), [influxdb3_write/src/write_buffer/mod.rs:158-174]()

## Core WAL Components

### Wal Trait

The `Wal` trait defines the primary interface for WAL operations, providing both confirmed and unconfirmed write methods along with buffer management.

Title: Wal Trait Interface
```mermaid
graph TB
    subgraph "Wal Trait Methods"
        WriteOpsUnconfirmed["write_ops_unconfirmed()"]
        WriteOps["write_ops()"]
        FlushBuffer["flush_buffer()"]
        ForceFlushBuffer["force_flush_buffer()"]
        CleanupSnapshot["cleanup_snapshot()"]
        Shutdown["shutdown()"]
    end
    
    subgraph "Operation Types"
        WalOp["WalOp"]
        WalOpWrite["WalOp::Write"]
        WalOpNoop["WalOp::Noop"]
    end
    
    subgraph "Return Types"
        SnapshotDetails["SnapshotDetails"]
        SemaphorePermit["OwnedSemaphorePermit"]
        Receiver["oneshot::Receiver"]
    end
    
    WriteOpsUnconfirmed --> WalOp
    WriteOps --> WalOp
    WalOp --> WalOpWrite
    WalOp --> WalOpNoop
    
    FlushBuffer --> SnapshotDetails
    FlushBuffer --> SemaphorePermit
    FlushBuffer --> Receiver
```
Sources: [influxdb3_wal/src/lib.rs:60-114]()

### WalObjectStore Implementation

The `WalObjectStore` struct implements the `Wal` trait and provides the concrete functionality for managing WAL files in object storage.

| Component | Purpose | Key Entity |
|-----------|---------|------------|
| `object_store` | Persistence backend | `Arc<dyn ObjectStore>` |
| `flush_buffer` | In-memory operation buffer | `Mutex<FlushBuffer>` |
| `file_notifier` | Primary notification handler | `Arc<dyn WalFileNotifier>` |
| `added_file_notifiers` | Additional listeners | `parking_lot::Mutex<Vec<Arc<dyn WalFileNotifier>>>` |
| `wal_remover` | Cleanup management | `WalFileRemover` |

Sources: [influxdb3_wal/src/object_store.rs:35-47]()

### WalConfig Structure

The WAL behavior is controlled through `WalConfig` which defines timing, batching, and durability parameters.

Title: WalConfig Parameter Mapping
```mermaid
graph LR
    subgraph "WalConfig Fields"
        Gen1Duration["gen1_duration: Gen1Duration"]
        MaxWriteBuffer["max_write_buffer_size: usize"]
        FlushInterval["flush_interval: Duration"]
        SnapshotSize["snapshot_size: usize"]
        FailOnError["wal_replay_fail_on_error: bool"]
    end
    
    subgraph "Gen1Duration Options"
        OneMin["1m (60s)"]
        FiveMin["5m (300s)"]
        TenMin["10m (600s)"]
    end
    
    Gen1Duration --> OneMin
    Gen1Duration --> FiveMin
    Gen1Duration --> TenMin
```
Sources: [influxdb3_wal/src/lib.rs:136-171](), [influxdb3/src/commands/serve.rs:189-300]()

## Write Operation Flow

The WAL processes write operations through a multi-stage pipeline that ensures durability while maintaining performance.

Title: Write Ingestion Path to WAL
```mermaid
sequenceDiagram
    participant Client
    participant WriteBufferImpl
    participant WalObjectStore
    participant FlushBuffer
    participant ObjectStore
    participant WalFileNotifier
    participant QueryableBuffer
    
    Client->>WriteBufferImpl: write_lp()
    WriteBufferImpl->>WriteBufferImpl: validate_lp()
    WriteBufferImpl->>WalObjectStore: write_ops()
    WalObjectStore->>FlushBuffer: buffer_ops()
    
    Note over FlushBuffer: Check buffer size/timeout
    
    alt Buffer full or timeout
        WalObjectStore->>ObjectStore: persist_wal_file()
        ObjectStore-->>WalObjectStore: confirmation
        WalObjectStore->>WalFileNotifier: notify()
        WalFileNotifier->>QueryableBuffer: buffer_wal_contents()
    end
    
    WalObjectStore-->>WriteBufferImpl: success
    WriteBufferImpl-->>Client: BufferedWriteRequest
```
Sources: [influxdb3_write/src/write_buffer/mod.rs:289-353](), [influxdb3_wal/src/object_store.rs:35-100](), [influxdb3_write/src/lib.rs:70-78]()

### Write Operations Buffer

The WAL maintains an internal buffer (`FlushBuffer`) that accumulates operations before persistence. This provides efficient batching while respecting configured limits.

| Buffer Trigger | Configuration | Default Value |
|----------------|---------------|---------------|
| Max Operations | `max_write_buffer_size` | 100,000 |
| Time Interval | `flush_interval` | 1 second |
| Force Flush | `force_flush_buffer()` | N/A |

Sources: [influxdb3_wal/src/lib.rs:161-171](), [influxdb3/src/commands/serve.rs:189-300]()

## Snapshot and Persistence Process

The WAL coordinates with the write buffer to create periodic snapshots that convert buffered data into Parquet files for long-term storage.

Title: Snapshot Lifecycle and WAL Cleanup
```mermaid
graph TB
    subgraph "Snapshot Trigger Conditions"
        WalFileCount["WAL file count >= snapshot_size"]
        ForceSnapshot["Manual force_flush_buffer()"]
        MemoryPressure["check_mem_and_force_snapshot_loop()"]
    end
    
    subgraph "Snapshot Process"
        SnapshotDetails["Create SnapshotDetails"]
        NotifyAndSnapshot["notify_and_snapshot()"]
        PersistJobs["Generate PersistJob tasks"]
        ParquetWrite["Write Parquet files"]
        SnapshotInfo["Write snapshot info"]
        WalCleanup["Cleanup old WAL files"]
    end
    
    subgraph "Cleanup Process"
        SnapshotComplete["Await snapshot completion"]
        RemoveWalFiles["Remove snapshotted WAL files"]
        UpdateIndexes["Update file indexes"]
    end
    
    WalFileCount --> SnapshotDetails
    ForceSnapshot --> SnapshotDetails
    MemoryPressure --> SnapshotDetails
    
    SnapshotDetails --> NotifyAndSnapshot
    NotifyAndSnapshot --> PersistJobs
    PersistJobs --> ParquetWrite
    ParquetWrite --> SnapshotInfo
    SnapshotInfo --> WalCleanup
    
    WalCleanup --> SnapshotComplete
    SnapshotComplete --> RemoveWalFiles
    RemoveWalFiles --> UpdateIndexes
```
Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:163-233](), [influxdb3_wal/src/lib.rs:73-98](), [influxdb3_write/src/write_buffer/mod.rs:46-50]()

### Snapshot Coordination

The snapshot process involves coordination between multiple components to ensure data consistency and durability.

Title: Component Interaction during Snapshot
```mermaid
sequenceDiagram
    participant WalObjectStore
    participant SnapshotTracker
    participant QueryableBuffer
    participant Persister
    participant ObjectStore
    
    WalObjectStore->>SnapshotTracker: check_should_snapshot()
    SnapshotTracker-->>WalObjectStore: SnapshotDetails
    
    WalObjectStore->>QueryableBuffer: notify_and_snapshot()
    QueryableBuffer->>QueryableBuffer: buffer_wal_contents_and_persist_snapshotted_data()
    
    par Parallel Persistence
        QueryableBuffer->>Persister: persist_parquet_file()
        Persister->>ObjectStore: write_parquet()
    and
        QueryableBuffer->>Persister: persist_parquet_file()
        Persister->>ObjectStore: write_parquet()
    end
    
    QueryableBuffer->>Persister: write_snapshot_info()
    Persister->>ObjectStore: write_snapshot()
    
    QueryableBuffer-->>WalObjectStore: SnapshotDetails
    WalObjectStore->>WalObjectStore: cleanup_snapshot()
```
Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:163-233](), [influxdb3_wal/src/lib.rs:85-98](), [influxdb3_write/src/persister.rs:134-160]()

## Recovery and Replay

During startup, the WAL system performs recovery by replaying all WAL files that haven't been incorporated into snapshots.

Title: Startup Recovery Sequence
```mermaid
graph TB
    subgraph "Recovery Process"
        LoadWalPaths["load_all_wal_file_paths()"]
        DetermineReplayStart["Find last snapshot sequence"]
        ConcurrentReplay["Concurrent WAL file replay"]
        NotifyContents["Send to WalFileNotifier"]
        RebuildBuffer["Rebuild in-memory state"]
    end
    
    subgraph "Replay Controls"
        ConcurrencyLimit["wal_replay_concurrency_limit"]
        FailOnError["wal_replay_fail_on_error"]
        SequenceOrdering["Maintain sequence order"]
    end
    
    LoadWalPaths --> DetermineReplayStart
    DetermineReplayStart --> ConcurrentReplay
    ConcurrentReplay --> NotifyContents
    NotifyContents --> RebuildBuffer
    
    ConcurrencyLimit --> ConcurrentReplay
    FailOnError --> ConcurrentReplay
    SequenceOrdering --> NotifyContents
```
Sources: [influxdb3_write/src/write_buffer/mod.rs:218-250](), [influxdb3/src/commands/serve.rs:175-185](), [influxdb3_wal/src/lib.rs:145-147]()

### Replay Configuration

The replay process can be tuned for performance and reliability through configuration parameters.

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `wal_replay_concurrency_limit` | `max(num_cpus, 10)` | Parallel replay workers |
| `wal_replay_fail_on_error` | `false` | Error handling strategy for corrupt WAL files |
| `snapshotted_wal_files_to_keep` | User Config | Retention after snapshot for safety |

Sources: [influxdb3/src/commands/serve.rs:175-179](), [influxdb3_wal/src/lib.rs:145-147](), [influxdb3_write/src/write_buffer/mod.rs:180-196]()

## Configuration and Tuning

The WAL provides several configuration options that can be tuned based on workload characteristics and durability requirements.

### Key Configuration Parameters

| Setting | CLI Flag | Default | Description |
|---------|----------|---------|-------------|
| Gen1 Duration | `--gen1-duration` | 10m | Parquet file time grouping |
| Flush Interval | `--wal-flush-interval` | 1s | Buffer flush frequency |
| Snapshot Size | `--wal-snapshot-size` | 600 | WAL files per snapshot |
| Max Buffer Size | `--wal-max-write-buffer-size` | 100,000 | Operations before forced flush |

Sources: [influxdb3/src/commands/serve.rs:189-300](), [influxdb3_wal/src/lib.rs:161-171]()

The WAL system provides the foundation for InfluxDB 3 Core's durability guarantees while maintaining high write throughput through efficient batching and asynchronous persistence to object storage.

---

# Page: Query System

# Query System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The Query System is responsible for executing SQL and InfluxQL queries against InfluxDB 3 Core's time-series data. It provides a unified interface for querying both in-memory buffered data and persisted Parquet files, leveraging Apache DataFusion as the underlying query engine.

For information about data ingestion and buffering, see [Write System](3.1). For details about data persistence and storage, see [Storage System](4).

## Architecture Overview

The query system is built around the `QueryExecutorImpl` component, which orchestrates query planning and execution across multiple data sources through Apache DataFusion integration.

### Core Query System Components

```mermaid
graph TB
    subgraph "API Layer"
        HTTP_API["HttpApi (influxdb3_server/src/http.rs)"]
        GRPC_API["FlightSQL gRPC (influxdb3_server/src/grpc.rs)"]
    end
    
    subgraph "Query Execution"
        QUERY_EXECUTOR["QueryExecutorImpl (influxdb3_query_executor/src/lib.rs)"]
        DATAFUSION["DataFusion Engine (iox_query/src/exec.rs)"]
        PLANNER["Planner (iox_query/src/frontend/sql.rs)"]
    end
    
    subgraph "Data Sources"
        WRITE_BUFFER["WriteBufferImpl (influxdb3_write/src/write_buffer/mod.rs)"]
        PERSISTED_FILES["PersistedFiles (influxdb3_write/src/write_buffer/persisted_files.rs)"]
        LAST_CACHE["LastCacheProvider (influxdb3_cache/src/last_cache.rs)"]
        DISTINCT_CACHE["DistinctCacheProvider (influxdb3_cache/src/distinct_cache.rs)"]
    end
    
    subgraph "Schema & Metadata"
        CATALOG["Catalog (influxdb3_catalog/src/catalog.rs)"]
        SYSTEM_TABLES["SystemSchemaProvider (influxdb3_system_tables/src/lib.rs)"]
    end
    
    HTTP_API --> QUERY_EXECUTOR
    GRPC_API --> QUERY_EXECUTOR
    QUERY_EXECUTOR --> DATAFUSION
    QUERY_EXECUTOR --> PLANNER
    DATAFUSION --> WRITE_BUFFER
    DATAFUSION --> PERSISTED_FILES
    QUERY_EXECUTOR --> LAST_CACHE
    QUERY_EXECUTOR --> DISTINCT_CACHE
    QUERY_EXECUTOR --> CATALOG
    QUERY_EXECUTOR --> SYSTEM_TABLES
```

Sources: [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_server/src/http.rs:39-41](), [influxdb3/src/commands/serve.rs:28-29]()

## Query Executor Implementation

The `QueryExecutorImpl` serves as the central component coordinating all query operations. It implements the `QueryExecutor` trait and manages connections to various data sources.

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `catalog` | Schema and metadata management | `Arc<Catalog>` [influxdb3_write/src/write_buffer/mod.rs:159]() |
| `write_buffer` | Access to in-memory buffered data | `Arc<dyn WriteBuffer>` [influxdb3_write/src/lib.rs:63]() |
| `executor` | Apache DataFusion query engine | `Arc<iox_query::exec::Executor>` [influxdb3_write/src/write_buffer/mod.rs:186]() |
| `last_cache` | Latest value caching | `Arc<LastCacheProvider>` [influxdb3_write/src/write_buffer/mod.rs:171]() |
| `distinct_cache`| Unique value caching | `Arc<DistinctCacheProvider>` [influxdb3_write/src/write_buffer/mod.rs:170]() |

### Query Execution Flow

```mermaid
sequenceDiagram
    participant Client
    participant HttpApi
    participant QueryExecutorImpl
    participant DataFusion
    participant WriteBuffer
    participant PersistedFiles
    
    Client->>HttpApi: SQL/InfluxQL Query
    HttpApi->>QueryExecutorImpl: query()
    QueryExecutorImpl->>QueryExecutorImpl: validate_database()
    QueryExecutorImpl->>DataFusion: create_logical_plan()
    QueryExecutorImpl->>DataFusion: create_physical_plan()
    
    par Query Both Sources
        DataFusion->>WriteBuffer: get_table_chunks()
        and
        DataFusion->>PersistedFiles: get_parquet_files()
    end
    
    DataFusion->>DataFusion: execute_plan()
    DataFusion-->>QueryExecutorImpl: RecordBatchStream
    QueryExecutorImpl-->>HttpApi: SendableRecordBatchStream
    HttpApi-->>Client: Formatted Response (CSV/JSON/Pretty)
```

Sources: [influxdb3_server/src/http.rs:12-16](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:99-144](), [influxdb3_write/src/write_buffer/mod.rs:86-97]()

## Data Source Integration

The query system accesses data from multiple sources through the `ChunkContainer` trait, which provides a unified interface for retrieving queryable data chunks.

### Write Buffer Integration

The `WriteBufferImpl` implements `ChunkContainer` to provide access to in-memory buffered data via the `QueryableBuffer`.

```mermaid
graph LR
    subgraph "Write Buffer Query Path"
        WB["WriteBufferImpl (influxdb3_write/src/write_buffer/mod.rs)"]
        QB["QueryableBuffer (influxdb3_write/src/write_buffer/queryable_buffer.rs)"]
        BC["BufferChunk (influxdb3_write/src/chunk.rs)"]
        TB["TableBuffer (influxdb3_write/src/write_buffer/table_buffer.rs)"]
    end
    
    WB -->|"get_table_chunks()"| QB
    QB -->|"partitioned_record_batches()"| TB
    TB -->|"create chunks"| BC
    BC -->|"Arrow RecordBatch"| DATAFUSION["DataFusion (iox_query)"]
```

The `get_table_chunks` method filters buffered data using `ChunkFilter` to optimize query performance by pruning irrelevant data based on time ranges and other predicates.

Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:99-144](), [influxdb3_write/src/write_buffer/mod.rs:107-116]()

### Parquet File Integration

Persisted Parquet files are managed by the `Persister` and `PersistedFiles`. When a query is executed, the system retrieves relevant `ParquetFile` entries that match the query criteria.

```mermaid
graph LR
    subgraph "Parquet Query Path"
        PF["ParquetFile (influxdb3_write/src/lib.rs)"]
        PC["ParquetChunk (influxdb3_write/src/chunk.rs)"]
        OS["ObjectStore (object_store)"]
        CS["ChunkStatistics (iox_query)"]
    end
    
    PF -->|"conversion"| PC
    PC -->|"DataSourceExecInput"| OS
    PC -->|"statistics"| CS
    CS -->|"time bounds"| FILTER["ChunkFilter (influxdb3_write/src/lib.rs)"]
```

The system applies `ChunkFilter` constraints to limit the number of files accessed, with a configurable `query_file_limit` (defaulting to a system limit) to prevent performance degradation from querying too many files.

Sources: [influxdb3_write/src/write_buffer/mod.rs:173-174](), [influxdb3_write/src/write_buffer/mod.rs:86-97]()

## Query Language Support

### SQL Query Processing

SQL queries are processed through Apache DataFusion's standard SQL parser and planner. The system supports standard SQL including `SELECT`, `SHOW DATABASES`, and system table queries.

### InfluxQL Query Processing

InfluxQL queries undergo additional preprocessing through the `iox_query_influxql_rewrite` crate before DataFusion execution.

```mermaid
graph TB
    INFLUXQL_QUERY["InfluxQL Query"] --> INFLUXQL_PARSER["InfluxQL Parser (influxdb_influxql_parser)"]
    INFLUXQL_PARSER --> INFLUXQL_REWRITER["Query Rewriter (iox_query_influxql_rewrite)"]
    INFLUXQL_REWRITER --> SQL_EQUIVALENT["SQL Equivalent"]
    SQL_EQUIVALENT --> DATAFUSION_EXEC["DataFusion Execution"]
```

The rewriting process handles InfluxQL-specific constructs like `GROUP BY time()` and measurement-based queries, converting them to equivalent SQL operations that DataFusion can execute.

Sources: [influxdb3_server/src/http.rs:27-28](), [influxdb3_server/src/http.rs:58-59]()

## API Endpoints and Interfaces

### HTTP API Endpoints

The `HttpApi` provides several query-related endpoints:

| Endpoint | Purpose | Implementation |
|----------|---------|----------------|
| `/api/v3/query_sql` | Execute SQL queries | `HttpApi::api_v3_query_sql` |
| `/api/v3/query_influxql` | Execute InfluxQL queries | `HttpApi::api_v3_query_influxql` |
| `/api/v2/query` | V2 compatibility endpoint | `V1HttpHandler` integration |

Sources: [influxdb3_server/src/http.rs:61](), [influxdb3_client/src/lib.rs:205-221]()

### gRPC FlightSQL Interface

The system provides high-performance query access through Apache Arrow Flight SQL via the `make_flight_server` function. This bypasses HTTP overhead and provides direct access to Arrow-formatted results, optimizing for analytical workloads.

Sources: [influxdb3_server/src/lib.rs:19](), [influxdb3_server/src/lib.rs:210-212]()

## Performance Optimizations

### Chunk Filtering

The `ChunkFilter` component analyzes query predicates to derive time bounds and other constraints, enabling efficient data pruning.

```rust
pub struct ChunkFilter<'a> {
    pub time_lower_bound_ns: Option<i64>,
    pub time_upper_bound_ns: Option<i64>,
    pub filters: &'a [Expr],
}
```

This filtering occurs at multiple levels:
- Buffer chunks are filtered before materialization in `QueryableBuffer::get_table_chunks`.
- Parquet files are pruned based on metadata in `Bufferer::parquet_files_filtered`.

Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:103](), [influxdb3_write/src/lib.rs:92-97]()

### Cache Integration

The query system integrates with specialized caches for common access patterns:

| Cache Type | Use Case | Implementation |
|------------|----------|----------------|
| **Last Cache** | Latest values per series | `LastCacheProvider` [influxdb3_cache/src/last_cache.rs]() |
| **Distinct Cache** | Unique tag values | `DistinctCacheProvider` [influxdb3_cache/src/distinct_cache.rs]() |
| **Parquet Cache** | Hot Parquet file data | `ParquetCacheOracle` [influxdb3_cache/src/parquet_cache.rs]() |

Sources: [influxdb3_write/src/write_buffer/mod.rs:31-38](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:147-151]()

---

# Page: Catalog and Schema Management

# Catalog and Schema Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [influxdb3_write/src/write_buffer/table_buffer.rs](influxdb3_write/src/write_buffer/table_buffer.rs)
- [influxdb3_write/src/write_buffer/validator.rs](influxdb3_write/src/write_buffer/validator.rs)

</details>



This document covers the catalog and schema management system in InfluxDB 3 Core, which provides in-memory metadata management for databases, tables, columns, and authentication tokens. The catalog serves as the authoritative source of schema information and integrates with the write buffer, query executor, and WAL system to maintain consistency across the entire system.

For information about data persistence and storage, see [Storage System](#4). For details about the write path validation and buffering, see [Write System](#3.1).

## Core Architecture

The catalog system is built around a central `Catalog` struct that maintains all metadata in memory using a repository pattern. The catalog coordinates with other core components to ensure schema consistency during writes and queries.

### Catalog Architecture

The `Catalog` acts as the root of the metadata hierarchy, managing `DatabaseSchema` and `TokenInfo`. It is frequently accessed by the `WriteBufferImpl` during ingestion and `QueryExecutorImpl` during planning.

```mermaid
graph TB
    subgraph "Catalog Core [influxdb3_catalog/src/catalog.rs]"
        CAT["Catalog"]
        REPO_DB["Repository&lt;DbId, DatabaseSchema&gt;"]
        REPO_TOKEN["Repository&lt;TokenId, TokenInfo&gt;"]
        SEQ["CatalogSequenceNumber"]
    end
    
    subgraph "Schema Entities"
        DB_SCHEMA["DatabaseSchema"]
        TABLE_DEF["TableDefinition"]
        COL_DEF["ColumnDefinition"]
        TOKEN_INFO["TokenInfo"]
    end
    
    subgraph "Persistence Layers"
        OBJSTORE["ObjectStore"]
        WAL["WalObjectStore [influxdb3_wal/src/object_store.rs]"] 
        CAT_LOG["CatalogBatch [influxdb3_catalog/src/log.rs]"]
    end
    
    subgraph "Consumer Entities"
        WRITE_BUFFER["WriteBufferImpl [influxdb3_write/src/write_buffer/mod.rs]"]
        QUERY_EXEC["QueryExecutorImpl [influxdb3_query_executor/src/lib.rs]"]
        HTTP_API["HttpApi [influxdb3_server/src/http.rs]"]
    end
    
    CAT --> REPO_DB
    CAT --> REPO_TOKEN
    CAT --> SEQ
    
    REPO_DB --> DB_SCHEMA
    DB_SCHEMA --> TABLE_DEF
    TABLE_DEF --> COL_DEF
    REPO_TOKEN --> TOKEN_INFO
    
    CAT --> OBJSTORE
    CAT --> CAT_LOG
    CAT_LOG --> WAL
    
    WRITE_BUFFER --> CAT
    QUERY_EXEC --> CAT
    HTTP_API --> CAT
```

Sources: [influxdb3_catalog/src/catalog.rs:1-118](), [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_server/src/http.rs:35-41]()

### Repository Pattern and BiHashMap

The catalog uses a generic `Repository<I, R>` pattern to manage collections of catalog objects. It leverages `BiHashMap` from the `bimap` crate to provide $O(1)$ bidirectional lookups between unique internal identifiers (e.g., `DbId`, `TableId`) and human-readable names.

```mermaid
graph LR
    subgraph "Repository&lt;I, R&gt; [influxdb3_catalog/src/catalog.rs]"
        REPO_MAP["repo: SerdeVecMap&lt;I, Arc&lt;R&gt;&gt;"]
        ID_NAME["id_name_map: BiHashMap&lt;I, Arc&lt;str&gt;&gt;"]
        NEXT_ID["next_id: I"]
    end
    
    subgraph "Key Functions"
        GET_ID["name_to_id()"]
        GET_NAME["id_to_name()"]
        INSERT["insert()"]
        GET_BY_NAME["get_by_name()"]
    end
    
    REPO_MAP --> INSERT
    ID_NAME --> GET_ID
    ID_NAME --> GET_NAME
    ID_NAME --> GET_BY_NAME
```

Sources: [influxdb3_catalog/src/catalog.rs:94-133](), [influxdb3_catalog/src/catalog.rs:201-216]()

## Schema Management and Evolution

The catalog manages a hierarchical schema structure: `Catalog` -> `DatabaseSchema` -> `TableDefinition`. Schema evolution occurs primarily during the write path when new columns or tables are detected in Line Protocol.

### Database and Table Lifecycle

- **Creation**: Databases are created via `create_database`. Internal databases like `_internal` are automatically provisioned [influxdb3_catalog/src/catalog.rs:32-34]().
- **Validation**: Names are validated against reserved keywords like `time` and `__chunk_order` [influxdb3_catalog/src/catalog.rs:35-39]().
- **Limits**: The system enforces constraints on the number of databases, tables, and columns to prevent resource exhaustion.

### Write Path Schema Validation

The `WriteValidator` coordinates with the `Catalog` to ensure incoming data matches existing types or evolves the schema safely.

```mermaid
sequenceDiagram
    participant WV as WriteValidator [influxdb3_write/src/write_buffer/validator.rs]
    participant CAT as Catalog [influxdb3_catalog/src/catalog.rs]
    participant WAL as WalObjectStore [influxdb3_wal/src/object_store.rs]
    
    WV->>CAT: get_database_schema(db_name)
    alt Database Missing
        WV->>CAT: create_database(db_name)
    end
    WV->>WV: validate_lp_types(table_data)
    alt New Columns/Tables
        WV->>CAT: update_table_schema(db_id, table_def)
        CAT->>CAT: increment_sequence_number()
    end
    WV->>WAL: write_ops(CatalogBatch)
```

Sources: [influxdb3_write/src/write_buffer/validator.rs:11-23](), [influxdb3_catalog/src/catalog.rs:55-87](), [influxdb3_write/src/write_buffer/mod.rs:280-310]()

## Token Management

The catalog includes a specialized `TokenRepository` for managing authentication tokens. It stores a SHA512 hash of the token for verification, while the raw token is never stored.

- **Token Format**: Tokens are prefixed with `apiv3_` and encoded using URL-safe Base64 [influxdb3_catalog/src/catalog.rs:6-16]().
- **Verification**: The `hash_lookup_map` in `TokenRepository` allows for rapid lookup of `TokenInfo` given a hashed token value.

Sources: [influxdb3_catalog/src/catalog.rs:318-340]()

## Persistence and Catalog Sequence Numbers

Consistency is maintained through `CatalogSequenceNumber`, a monotonically increasing $u64$ that tracks the version of the catalog state.

### CatalogSequenceNumber

Every change to the catalog (creating a DB, adding a column) increments the sequence number. This number is included in `WalOp::CatalogBatch` operations to ensure that during WAL replay, catalog changes are applied in the correct order.

- `CatalogSequenceNumber::new(id)`: Initializes the sequence [influxdb3_catalog/src/catalog.rs:60-63]().
- `CatalogWritePermit`: A `MutexGuard` that must be acquired before modifying the catalog, ensuring serializable updates [influxdb3_catalog/src/catalog.rs:80-87]().

Sources: [influxdb3_catalog/src/catalog.rs:55-87](), [influxdb3_wal/src/lib.rs:60-70]()

## Soft and Hard Delete Semantics

InfluxDB 3 Core uses a two-stage deletion process to allow for graceful cleanup of resources and to prevent accidental data loss.

### Deletion Lifecycle

1. **Soft Delete**: The resource (Database or Table) is marked with a deletion timestamp. It becomes invisible to standard queries and writes but remains in the catalog.
2. **Hard Delete**: After a configurable duration (defaulting to the retention period), the resource and its associated data (Parquet files in object storage) are permanently removed.

```mermaid
graph TB
    subgraph "States [influxdb3_catalog/src/catalog.rs]"
        ACTIVE["Active"]
        SOFT["Soft Deleted"]
        HARD["Hard Deleted (Expired)"]
    end
    
    subgraph "Triggers"
        OP_SOFT["soft_delete_database()"]
        OP_HARD["hard_delete_expired()"]
    end
    
    ACTIVE -->|"User Command"| OP_SOFT
    OP_SOFT --> SOFT
    SOFT -->|"Retention Period Elapsed"| OP_HARD
    OP_HARD --> HARD
```

Sources: [influxdb3_catalog/src/catalog.rs:43-52](), [influxdb3_catalog/src/catalog.rs:330-350](), [influxdb3/src/commands/serve.rs:42-50]()

## Catalog Serialization

The catalog is serialized into `CatalogBatch` objects for persistence in the WAL. This allows the system to reconstruct the entire in-memory catalog state upon restart by replaying the WAL segments.

- **Format**: Serialization uses `serde` with `SerdeVecMap` for efficient storage of ID-indexed maps [influxdb3_id/src/lib.rs]().
- **WAL Integration**: The `WalObjectStore` receives these batches via `write_ops` and persists them to the underlying `ObjectStore` [influxdb3_wal/src/object_store.rs]().

Sources: [influxdb3_catalog/src/catalog.rs:56-58](), [influxdb3_wal/src/lib.rs:1-8](), [influxdb3_write/src/lib.rs:3-5]()

---

# Page: Cache System

# Cache System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [influxdb3/src/commands/create.rs](influxdb3/src/commands/create.rs)
- [influxdb3/src/commands/serve.rs](influxdb3/src/commands/serve.rs)
- [influxdb3/src/commands/update.rs](influxdb3/src/commands/update.rs)
- [influxdb3/tests/cli/api.rs](influxdb3/tests/cli/api.rs)
- [influxdb3/tests/cli/mod.rs](influxdb3/tests/cli/mod.rs)
- [influxdb3/tests/server/auth.rs](influxdb3/tests/server/auth.rs)
- [influxdb3/tests/server/flight.rs](influxdb3/tests/server/flight.rs)
- [influxdb3/tests/server/mod.rs](influxdb3/tests/server/mod.rs)
- [influxdb3/tests/server/system_tables.rs](influxdb3/tests/server/system_tables.rs)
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



This document describes the multi-layered caching architecture in InfluxDB 3 Core, detailing the three primary cache implementations in `influxdb3_cache`: the last-value cache (`LastCacheProvider`), the distinct value cache (`DistinctCacheProvider`), and the Parquet file cache (`ParquetCache`). It also covers the table index cache and how these systems integrate with the write buffer and query engine.

## Cache System Architecture

InfluxDB 3 Core implements a multi-tier caching strategy. These caches are managed by the `WriteBufferImpl` and utilized by the `QueryableBuffer` to optimize both write-path metadata updates and read-path query performance.

### Code Entity Relationship: Cache Providers

The following diagram associates the logical cache components with their specific implementation structs and traits in the codebase.

```mermaid
graph TB
    subgraph "Cache Implementation Space"
        WBI["WriteBufferImpl (influxdb3_write)"]
        
        subgraph "Cache Providers (influxdb3_cache)"
            LCP["LastCacheProvider"]
            DCP["DistinctCacheProvider"] 
            PCO["ParquetCacheOracle (Trait)"]
        end
        
        subgraph "Buffer Integration"
            QB["QueryableBuffer"]
            TIC["TableIndexCache (influxdb3_write)"]
        end
    end
    
    WBI -->|"holds Arc"| LCP
    WBI -->|"holds Arc"| DCP
    WBI -->|"holds Option<Arc>"| PCO
    WBI -->|"holds Arc"| TIC
    
    QB -->|"updates"| LCP
    QB -->|"updates"| DCP
    
    Sources["Sources: [influxdb3_write/src/write_buffer/mod.rs:158-174], [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54]"]
```

Sources: [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54]()

## Last Cache System (`LastCacheProvider`)

The Last Cache System provides fast access to the most recent values for time-series data. It is primarily updated during the WAL notification process.

### Data Flow: WAL to Last Cache

When the Write-Ahead Log (WAL) persists a file, the `QueryableBuffer` receives a notification and updates the caches.

```mermaid
sequenceDiagram
    participant WAL as Wal (Trait)
    participant QB as QueryableBuffer
    participant LCP as LastCacheProvider
    
    WAL->>QB: notify(Arc<WalContents>)
    Note over QB: buffer_wal_contents()
    QB->>QB: write_wal_contents_to_caches()
    QB->>LCP: write_wal_contents_to_cache(write)
    LCP->>LCP: Update internal Map with latest values
```

Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:147-151](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:155-159]()

### Implementation Details
- **Registration**: Last caches are registered via the catalog. The `WriteBufferImpl` handles the lifecycle of these caches, including creation (`create_last_cache`) and deletion (`delete_last_cache`) [influxdb3_write/src/write_buffer/mod.rs:607-635]().
- **UDTF Integration**: The cache is exposed to the query engine as a User Defined Table Function (UDTF) named via `LAST_CACHE_UDTF_NAME`.

## Distinct Cache System (`DistinctCacheProvider`)

The Distinct Cache System maintains sets of unique values for specific columns (typically tags), enabling high-performance cardinality estimation and unique value retrieval.

### Key Functions
- `write_wal_contents_to_cache`: Scans incoming `WalContents` for new unique values to add to the cache [influxdb3_write/src/write_buffer/queryable_buffer.rs:149-150]().
- `create_distinct_cache`: Initializes a new distinct value tracker for a specific table/column pair [influxdb3_write/src/write_buffer/mod.rs:600-605]().

Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:147-151](), [influxdb3_write/src/write_buffer/mod.rs:600-605]()

## Parquet Cache System (`ParquetCache`)

The Parquet file cache reduces S3/Object Store latency by keeping frequently accessed Parquet data in memory. It uses a `ParquetCacheOracle` to determine which files should be cached based on access patterns.

### Parquet Cache Interaction

```mermaid
graph LR
    subgraph "Query Execution"
        QE["QueryExecutor"] -->|"requests chunks"| QB["QueryableBuffer"]
    end
    
    subgraph "Cache Logic"
        QB -->|"CacheRequest"| PCO["ParquetCacheOracle"]
        PCO -->|"manages"| PCM["ParquetMemCache"]
    end
    
    subgraph "Storage"
        PCO -->|"fetches if missing"| OS["ObjectStore"]
    end
    
    Sources["Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:15-18], [influxdb3_write/src/write_buffer/mod.rs:161-164]"]
```

Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:15-18](), [influxdb3_write/src/write_buffer/mod.rs:161-164]()

### Configuration
The Parquet cache is configured during server startup in `influxdb3/src/commands/serve.rs`. Key parameters include:
- `parquet_mem_cache_size`: Total memory allocated to the cache [influxdb3/src/commands/serve.rs:400-405]().
- `parquet_mem_cache_prune_interval`: How often the cache is cleaned [influxdb3/src/commands/serve.rs:414-419]().

## Table Index Cache

The `TableIndexCache` is a specialized cache within the write system that stores table metadata to speed up write validation and query planning.

### TableIndexCache Configuration
The cache is initialized with a `TableIndexCacheConfig` which defines limits on entries and concurrency [influxdb3_write/src/commands/serve.rs:824-832]().

| Setting | Purpose |
|---------|---------|
| `max_entries` | Limits the number of table indices held in memory |
| `concurrency_limit` | Limits simultaneous fetches from object storage |

Sources: [influxdb3/src/commands/serve.rs:352-373](), [influxdb3_write/src/table_index_cache.rs:40-45]()

## Cache Integration and Configuration

The caches are integrated into the `WriteBufferImpl` via the `WriteBufferImplArgs` struct during initialization.

```rust
pub struct WriteBufferImplArgs {
    pub last_cache: Arc<LastCacheProvider>,
    pub distinct_cache: Arc<DistinctCacheProvider>,
    pub parquet_cache: Option<Arc<dyn ParquetCacheOracle>>,
    // ...
}
```
Sources: [influxdb3_write/src/write_buffer/mod.rs:180-196]()

### Initialization Flow
1. **Server Startup**: `influxdb3/src/commands/serve.rs` parses CLI arguments and environment variables.
2. **Provider Creation**: Providers like `LastCacheProvider` and `DistinctCacheProvider` are instantiated [influxdb3/src/commands/serve.rs:7-11]().
3. **Buffer Injection**: These providers are passed into `WriteBufferImpl::new()` [influxdb3_write/src/write_buffer/mod.rs:217-230]().
4. **Query Integration**: Providers are wrapped in `QueryableBuffer` to be accessible during the query lifecycle [influxdb3_write/src/write_buffer/queryable_buffer.rs:69-80]().

Sources: [influxdb3/src/commands/serve.rs:7-11](), [influxdb3_write/src/write_buffer/mod.rs:217-230](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:69-80]()

---

# Page: Processing Engine

# Processing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/scripts/docker_build_release.bash](.circleci/scripts/docker_build_release.bash)
- [.circleci/scripts/fetch-python-standalone.bash](.circleci/scripts/fetch-python-standalone.bash)
- [.circleci/scripts/publish.bash](.circleci/scripts/publish.bash)
- [.circleci/scripts/validate](.circleci/scripts/validate)
- [Dockerfile](Dockerfile)
- [Dockerfile.dockerignore](Dockerfile.dockerignore)
- [README_processing_engine.md](README_processing_engine.md)
- [RELEASE.md](RELEASE.md)
- [docker/Dockerfile.ci](docker/Dockerfile.ci)
- [docker/Dockerfile.ci.dockerignore](docker/Dockerfile.ci.dockerignore)
- [docker/entrypoint.sh](docker/entrypoint.sh)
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
- [influxdb3_processing_engine/src/environment.rs](influxdb3_processing_engine/src/environment.rs)
- [influxdb3_processing_engine/src/lib.rs](influxdb3_processing_engine/src/lib.rs)
- [influxdb3_processing_engine/src/manager.rs](influxdb3_processing_engine/src/manager.rs)
- [influxdb3_processing_engine/src/plugins.rs](influxdb3_processing_engine/src/plugins.rs)
- [influxdb3_processing_engine/src/virtualenv.rs](influxdb3_processing_engine/src/virtualenv.rs)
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
- [install_influxdb.sh](install_influxdb.sh)
- [rust-toolchain.toml](rust-toolchain.toml)
- [rustfmt.toml](rustfmt.toml)

</details>



The Processing Engine is InfluxDB 3 Core's extensibility system that enables custom data processing through Python plugins. It provides trigger-based automation that can respond to data writes, scheduled events, and HTTP requests, allowing users to implement custom business logic, data transformations, and integrations via an embedded Python VM.

## Architecture Overview

The Processing Engine operates by integrating a Python environment into the Rust server using `pyo3`. It manages the lifecycle of plugins, routes events from the database core to specific Python handlers, and provides a bridge API (`PyPluginCallApi`) for plugins to interact back with the database.

### System Component Relationships

The following diagram illustrates how the `ProcessingEngineManagerImpl` bridges the core database entities (WAL, WriteBuffer, Catalog) with the Python execution space.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Ingestion["Data Ingestion"]
        Storage["WAL Storage"]
        Logic["Custom Python Logic"]
    end

    subgraph "Code Entity Space: influxdb3_processing_engine"
        PEM["ProcessingEngineManagerImpl"]
        PC["PluginChannels"]
        ENV["ProcessingEngineEnvironmentManager"]
        
        subgraph "Triggers"
            WE["WalEvent"]
            SE["ScheduleEvent"] 
            RE["RequestEvent"]
        end
    end

    subgraph "Code Entity Space: Core"
        WAL["influxdb3_wal::Wal"]
        WB["influxdb3_write::WriteBuffer"]
        CAT["influxdb3_catalog::Catalog"]
    end

    WAL -- "notifies (WalContents)" --> PEM
    PEM -- "dispatches to" --> PC
    PC -- "mpsc::Sender" --> WE
    PC -- "mpsc::Sender" --> SE
    PC -- "mpsc::Sender" --> RE
    
    PEM -- "manages" --> ENV
    ENV -- "initializes" --> PYO3["pyo3 VM"]
    
    PEM -- "queries/writes" --> WB
    PEM -- "updates" --> CAT
```

**Sources:** [influxdb3_processing_engine/src/lib.rs:109-124](), [influxdb3_processing_engine/src/lib.rs:127-134](), [influxdb3_wal/src/lib.rs:119-133]()

## Core Components

### ProcessingEngineManagerImpl
The `ProcessingEngineManagerImpl` is the central orchestrator. It holds references to the `Catalog`, `Bufferer` (Write Buffer), and `QueryExecutor` to allow plugins to perform database operations. It also manages a `CacheStore` for plugin state persistence.

**Key Fields:**
- `environment_manager`: Handles the Python virtual environment and `pyo3` setup [influxdb3_processing_engine/src/lib.rs:110-110]().
- `plugin_event_tx`: A `RwLock<PluginChannels>` containing MPSC senders for routing events to active plugin tasks [influxdb3_processing_engine/src/lib.rs:118-118]().
- `soft_deleted_trigger_info`: Tracks trigger metadata for databases marked for deletion [influxdb3_processing_engine/src/lib.rs:123-123]().

### PluginChannels
`PluginChannels` maintains the routing table for all active triggers. It maps database names and trigger names to their respective event consumers.

| Trigger Category | Event Type | Registry Structure |
| :--- | :--- | :--- |
| **WAL** | `WalEvent` | `HashMap<String, HashMap<String, mpsc::Sender<WalEvent>>>` |
| **Schedule** | `ScheduleEvent` | `HashMap<String, HashMap<String, mpsc::Sender<ScheduleEvent>>>` |
| **Request** | `RequestEvent` | `HashMap<String, mpsc::Sender<RequestEvent>>` |

**Sources:** [influxdb3_processing_engine/src/lib.rs:127-134]()

## Trigger Mechanisms

The engine responds to three primary event types, defined in `influxdb3_processing_engine/src/plugins.rs`.

### 1. WalEvent (Write-Ahead Log)
Triggered when data is written to the WAL. The engine receives `WalContents` and dispatches it to plugins configured for specific tables or all tables.
- `WriteWalContents(Arc<WalContents>)`: Contains the batch of operations (writes/deletes) [influxdb3_processing_engine/src/plugins.rs:604-604]().
- `Shutdown(oneshot::Sender<()>)`: Graceful termination signal [influxdb3_processing_engine/src/plugins.rs:605-605]().

### 2. ScheduleEvent
Used for time-based execution (Cron or Intervals).
- `Execute`: Signals the plugin to run its scheduled task [influxdb3_processing_engine/src/plugins.rs:612-612]().
- `Shutdown(oneshot::Sender<()>)`: Graceful termination signal [influxdb3_processing_engine/src/plugins.rs:613-613]().

### 3. RequestEvent
Enables custom HTTP endpoints. When the `HttpApi` receives a request on a registered plugin path, it wraps the request in a `RequestEvent`.
- `Request(Request)`: Contains the raw HTTP request data [influxdb3_processing_engine/src/plugins.rs:620-620]().

**Sources:** [influxdb3_processing_engine/src/plugins.rs:600-623](), [influxdb3_server/src/http.rs:43-44]()

## Python VM Integration via PyO3

The Processing Engine utilizes `pyo3` to embed a Python interpreter. The lifecycle and environment are managed by the `ProcessingEngineEnvironmentManager`.

### Environment Management
The system supports different package managers to prepare the Python environment:
- **UVManager**: Uses the `uv` tool for high-performance dependency resolution [influxdb3_processing_engine/src/environment.rs:24-24]().
- **PipManager**: Uses standard `pip` [influxdb3_processing_engine/src/environment.rs:24-24]().
- **DisabledManager**: Used when plugin support is turned off [influxdb3_processing_engine/src/environment.rs:24-24]().

### Plugin Lifecycle Flow

```mermaid
sequenceDiagram
    participant Catalog as influxdb3_catalog
    participant PEM as ProcessingEngineManager
    participant Env as EnvironmentManager
    participant Py as Python Interpreter (pyo3)

    Catalog->>PEM: CatalogUpdate (New Trigger)
    PEM->>Env: Load Plugin Code
    Env->>Py: Initialize VirtualEnv
    PEM->>PEM: Create mpsc channel
    PEM->>PEM: Spawn tokio task (Plugin Runtime)
    PEM->>PC: Register Sender in PluginChannels
    loop Event Loop
        PEM->>PC: Dispatch Event
        PC->>Py: Call Python function (e.g., process_writes)
    end
```

**Sources:** [influxdb3_processing_engine/src/lib.rs:109-118](), [influxdb3_processing_engine/src/environment.rs:23-25](), [influxdb3_processing_engine/src/plugins.rs:1-40]()

## PyPluginCallApi

To allow Python plugins to interact with the host InfluxDB process, the engine provides a `PyPluginCallApi`. This API is exposed to the Python side as an object (often named `influxdb3_local` in plugin scripts).

**Key Capabilities:**
- **Write**: Plugins can write new data back to the database using `write_lp`.
- **Query**: Plugins can execute SQL queries against the database via the `QueryExecutor`.
- **Cache Access**: Plugins can get/set values in the `CacheStore` to maintain state across invocations.

**Sources:** [influxdb3_py_api/src/lib.rs:1-30](), [influxdb3_processing_engine/src/lib.rs:113-114](), [influxdb3/tests/cli/mod.rs:23-40]()

## Data Flow: WAL Trigger Example

1.  **Write Request**: A user sends Line Protocol to the HTTP API [influxdb3_server/src/http.rs:192-204]().
2.  **WAL Persistence**: The `WriteBuffer` writes the data to the WAL [influxdb3_write/src/write_buffer/mod.rs:70-78]().
3.  **Notification**: The WAL implementation calls `notify()` on all registered `WalFileNotifier` implementations [influxdb3_wal/src/lib.rs:45-45]().
4.  **Processing Engine Receipt**: `ProcessingEngineManagerImpl` receives the `WalContents` [influxdb3_processing_engine/src/lib.rs:109-124]().
5.  **Routing**: The manager looks up the `mpsc::Sender` in `PluginChannels` and sends a `WalEvent::WriteWalContents` [influxdb3_processing_engine/src/lib.rs:127-134]().
6.  **Python Execution**: The background tokio task for that plugin receives the event, converts the `WalContents` to Python-friendly structures (like Arrow batches), and calls the plugin's Python function [influxdb3/tests/cli/mod.rs:23-40]().

**Sources:** [influxdb3_wal/src/lib.rs:119-133](), [influxdb3_processing_engine/src/lib.rs:109-134](), [influxdb3_write/src/write_buffer/mod.rs:158-174]()

---

# Page: System Tables and Observability

# System Tables and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [influxdb3/src/commands/create.rs](influxdb3/src/commands/create.rs)
- [influxdb3/src/commands/serve.rs](influxdb3/src/commands/serve.rs)
- [influxdb3/src/commands/update.rs](influxdb3/src/commands/update.rs)
- [influxdb3/tests/cli/api.rs](influxdb3/tests/cli/api.rs)
- [influxdb3/tests/cli/mod.rs](influxdb3/tests/cli/mod.rs)
- [influxdb3/tests/server/auth.rs](influxdb3/tests/server/auth.rs)
- [influxdb3/tests/server/flight.rs](influxdb3/tests/server/flight.rs)
- [influxdb3/tests/server/mod.rs](influxdb3/tests/server/mod.rs)
- [influxdb3/tests/server/system_tables.rs](influxdb3/tests/server/system_tables.rs)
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



The `influxdb3_system_tables` crate provides the `system.*` schema, enabling users to query internal engine state using standard SQL. This observability layer exposes critical metadata regarding active queries, stored files, caches, security tokens, and the status of the processing engine.

## Overview of System Tables

System tables are virtual tables implemented as DataFusion `TableProvider`s. They allow real-time inspection of the server's memory and persistence state.

### Available System Tables
The following tables are typically exposed under the `system` namespace:

| Table Name | Description | Source Code Reference |
| :--- | :--- | :--- |
| `queries` | Currently executing queries and their metadata. | [influxdb3_server/src/http.rs:39-41]() |
| `parquet_files` | Metadata about all Parquet files currently in object storage. | [influxdb3_write/src/lib.rs:86-88]() |
| `last_caches` | State of the "last-value" cache for time-series. | [influxdb3_cache/src/last_cache/mod.rs]() |
| `distinct_caches` | State of the "distinct-value" cache. | [influxdb3_cache/src/distinct_cache/mod.rs]() |
| `tokens` | Active authentication tokens and permissions. | [influxdb3_catalog/src/catalog.rs:9-10]() |
| `nodes` | Information about the current node identifier. | [influxdb3/src/commands/serve.rs:155-157]() |
| `databases` | List of databases and their retention policies. | [influxdb3_catalog/src/catalog.rs:181-186]() |
| `tables` | Table definitions and schemas across all databases. | [influxdb3_catalog/src/catalog.rs:31-32]() |
| `processing_engine_triggers` | Registered Python plugin triggers and their status. | [influxdb3_processing_engine/src/lib.rs:127-134]() |

**Sources:** [influxdb3_server/src/http.rs:39-45](), [influxdb3_write/src/lib.rs:63-103](), [influxdb3_catalog/src/catalog.rs:31-41]()

---

## Data Flow: Catalog to System Tables

System tables act as a bridge between the internal `Catalog` and the `QueryExecutor`. When a user executes `SELECT * FROM system.databases`, the `QueryExecutor` retrieves the data from the `Catalog`'s in-memory `Repository`.

### System Table Resolution Diagram

The following diagram shows how a system query is routed through the server components to the underlying data stores.

**System Query Execution Path**
```mermaid
graph TD
    User["User (SQL/FlightSQL)"] --> HTTP["HttpApi /api/v3/query_sql"]
    HTTP --> QE["QueryExecutorImpl"]
    QE --> DF["DataFusion SessionContext"]
    
    subgraph "System Table Providers"
        DF --> DB_T["system.databases"]
        DF --> FL_T["system.parquet_files"]
        DF --> PE_T["system.processing_engine_triggers"]
    end
    
    DB_T --> CAT["Catalog (Arc<Catalog>)"]
    FL_T --> PF["PersistedFiles (Arc<PersistedFiles>)"]
    PE_T --> PEM["ProcessingEngineManagerImpl"]
    
    CAT --> REPO["Repository<DbId, DatabaseSchema>"]
    PF --> C_SNAP["PersistedSnapshot (In-Memory)"]
    PEM --> CHANS["PluginChannels"]
```
**Sources:** [influxdb3_server/src/http.rs:195-210](), [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_catalog/src/catalog.rs:94-102](), [influxdb3_processing_engine/src/lib.rs:109-124]()

---

## Internal Event Tracking: SysEventStore

The `SysEventStore` is responsible for tracking internal system events that are not part of the primary time-series data path but are essential for auditing and debugging.

- **Purpose**: Tracks lifecycle events such as plugin crashes, WAL rotations, and catalog migrations.
- **Integration**: It is injected into the `ProcessingEngineManagerImpl` and `HttpApi` to log events as they occur.
- **Queryability**: Events captured by the `SysEventStore` can be exposed through specific system tables or internal logs.

**Sources:** [influxdb3_processing_engine/src/lib.rs:116-116](), [influxdb3/src/commands/serve.rs:34-34]()

---

## Usage Metrics: TelemetryStore

The `TelemetryStore` collects and aggregates usage metrics for reporting to InfluxData (if enabled). It operates independently of the query path to ensure observability does not impact performance.

### Key Functions
- **Initialization**: Created during server startup via `TelemetryStore::new`. [influxdb3_telemetry/src/store.rs]()
- **Aggregation**: Tracks metrics like `line_count`, `field_count`, and `query_count`. [influxdb3_write/src/lib.rs:164-170]()
- **Upload**: Periodically sends batches to the telemetry endpoint defined by `DEFAULT_TELEMETRY_ENDPOINT`. [influxdb3/src/commands/serve.rs:93-93]()

**Telemetry Component Association**
```mermaid
graph LR
    subgraph "Ingestion Path"
        WB["WriteBufferImpl"] -- "updates" --> MET["WriteMetrics"]
    end
    
    subgraph "Observability Path"
        MET -- "scraped by" --> TS["TelemetryStore"]
        TS -- "periodic POST" --> END["telemetry.v3.influxdata.com"]
    end
    
    subgraph "CLI / Config"
        CMD["serve.rs"] -- "configures" --> TS
        CMD -- "--disable-telemetry-upload" --> TS
    end
```
**Sources:** [influxdb3/src/commands/serve.rs:35-38](), [influxdb3/src/commands/serve.rs:74-93](), [influxdb3_write/src/write_buffer/mod.rs:169-169]()

---

## Implementation Details

### Persisted Files Tracking
The `system.parquet_files` table is backed by the `PersistedFiles` struct. It maintains a view of the `PersistedSnapshot`, which contains metadata for every Parquet file stored in the object store.

- **File Metadata**: Includes `db_id`, `table_id`, `partition_hash_id`, and `min_max_timestamp`. [influxdb3_write/src/lib.rs:189-200]()
- **Updates**: When a WAL snapshot completes, the `Persister` updates the `PersistedFiles` registry. [influxdb3_write/src/write_buffer/queryable_buffer.rs:47-53]()

### Processing Engine Observability
The `system.processing_engine_triggers` table provides visibility into the Python runtime.
- **Trigger State**: Tracks which triggers are active (WAL, Schedule, or Request). [influxdb3_processing_engine/src/lib.rs:127-134]()
- **Error Reporting**: If a plugin fails, the error is captured and can be viewed via system queries. [influxdb3_processing_engine/src/manager.rs]()

**Sources:** [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54](), [influxdb3_write/src/persister.rs:114-132](), [influxdb3_processing_engine/src/lib.rs:109-124]()

---

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



## Purpose and Scope

This document details the InfluxDB 3 Core storage architecture, covering Parquet file persistence, object store integration, the Write-Ahead Log (WAL), and the `object_store_utils` crate. The storage system provides durability guarantees by combining immediate WAL persistence with long-term optimized Parquet storage.

For detailed information on specific sub-systems, see the following child pages:
- **[Parquet Persistence](#4.1)** — Serialization details, `Persister` implementation, snapshot/checkpoint lifecycles, and `Gen1 Duration` partitioning.
- **[Object Store Integration](#4.2)** — Supported backends (S3/GCS/Azure/Local), the `object_store_utils` retry logic, and memory caching.

## Storage Architecture Overview

The storage system implements a tiered architecture that bridges high-speed ingestion with cost-effective long-term storage:

```mermaid
graph TB
    subgraph "Ingestion & Durability"
        LP["Line Protocol"] --> WB["WriteBufferImpl"]
        WB --> WAL["WalObjectStore"]
        WAL --> OS_WAL["WAL Files<br/>(Object Store)"]
    end
    
    subgraph "In-Memory Buffer"
        WB --> QB["QueryableBuffer"]
        WAL -.->|Notify| QB
        QB --> TBUF["TableBuffer"]
    end
    
    subgraph "Persistence Engine"
        QB --> PERS["Persister"]
        PERS --> PARQ["Parquet Files<br/>(Object Store)"]
        PERS --> SNAP["Snapshot Metadata<br/>(Object Store)"]
    end

    subgraph "Abstraction Layer"
        OS_WAL --> OSU["object_store_utils"]
        PARQ --> OSU
        SNAP --> OSU
        OSU --> BACKENDS["S3 / GCS / Azure / Local / Mem"]
    end
```

**Storage Architecture Diagram**

The system coordinates data across three primary states:
1.  **Unpersisted (WAL)**: Data is written to `WalObjectStore` for durability before acknowledgment [influxdb3_wal/src/lib.rs:64-67]().
2.  **Buffered (Memory)**: Data is held in `QueryableBuffer` for immediate query access [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54]().
3.  **Persisted (Parquet)**: Data is periodically snapshotted into compressed Parquet files in object storage [influxdb3_write/src/persister.rs:113-132]().

Sources: [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_wal/src/lib.rs:1-4](), [influxdb3_write/src/persister.rs:113-132]()

## Storage Components

### Write-Ahead Log (WAL)
The WAL ensures data durability. The `WalConfig` defines how often data is flushed to the object store and the size of snapshots [influxdb3_wal/src/lib.rs:136-147](). When a WAL file is persisted, the `WalFileNotifier` (implemented by `QueryableBuffer`) is triggered to update in-memory structures [influxdb3_wal/src/lib.rs:118-132]().

### Queryable Buffer
The `QueryableBuffer` manages the `TableBuffer` instances that store `RecordBatch` data in memory [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54](). It serves as the bridge between the WAL and the persistence layer, coordinating when data is ready to be turned into Parquet files.

### Persister
The `Persister` is the primary interface for writing Parquet data and catalog metadata to object storage [influxdb3_write/src/persister.rs:113-132](). It handles:
- Serializing Arrow `RecordBatch` streams to Parquet bytes [influxdb3_write/src/persister.rs:166-171]().
- Managing `PersistedSnapshot` and `PersistedSnapshotCheckpoint` files to track which Parquet files belong to the current database state [influxdb3_write/src/persister.rs:105-109]().

Sources: [influxdb3_wal/src/lib.rs:136-147](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54](), [influxdb3_write/src/persister.rs:113-132]()

## Data Persistence Lifecycle

Persistence follows a structured lifecycle from ingestion to long-term storage:

| Phase | Component | Action |
| :--- | :--- | :--- |
| **Ingest** | `WriteBufferImpl` | Validates LP and initiates WAL write [influxdb3_write/src/write_buffer/mod.rs:218-230](). |
| **Durability** | `WalObjectStore` | Persists `WalOp` to object storage [influxdb3_wal/src/lib.rs:64-67](). |
| **Buffer** | `QueryableBuffer` | Loads WAL contents into `TableBuffer` for queries [influxdb3_write/src/write_buffer/queryable_buffer.rs:155-159](). |
| **Snapshot** | `Persister` | Converts memory batches to Parquet and updates `snapshot_info.json` [influxdb3_write/src/persister.rs:182-190](). |
| **Checkpoint** | `Persister` | Periodically creates checkpoints to speed up catalog recovery [influxdb3_write/src/persister.rs:126-132](). |

Sources: [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_wal/src/lib.rs:64-67](), [influxdb3_write/src/persister.rs:113-132]()

## Object Store and Utilities

The system abstracts storage backends using the `object_store` crate. The `object_store_utils` crate (integrated via `influxdb3_wal` and `influxdb3_write`) provides critical production features:
- **Retry Logic**: Handles transient network failures when communicating with cloud providers.
- **Path Management**: Structured path generation for databases, tables, and WAL segments [influxdb3_write/src/paths.rs]().
- **Caching**: Integration with `influxdb3_cache` for Parquet metadata and data caching to reduce object store latency.

For details on configuration and backend support, see **[Object Store Integration](#4.2)**.

Sources: [influxdb3_write/src/paths.rs:1-15](), [influxdb3_wal/src/object_store.rs:7-15]()

## File Organization and Formats

Data is organized in the object store under a `node_identifier_prefix` to allow multi-node deployments to share buckets safely [influxdb3_write/src/persister.rs:121-122]().

| File Type | Path Pattern | Content |
| :--- | :--- | :--- |
| **WAL** | `wal/{sequence}.wal` | Serialized `WalOp` batches [influxdb3_wal/src/lib.rs:1-4](). |
| **Parquet** | `data/{chunk_time}/{sequence}.parquet` | Compressed Arrow data [influxdb3_write/src/persister.rs:166-171](). |
| **Snapshot** | `snapshots/{sequence}_snapshot_info.json` | Metadata for a set of Parquet files [influxdb3_write/src/persister.rs:182-190](). |
| **Checkpoint** | `checkpoints/{year_month}/{sequence}.json` | Compacted catalog and file state [influxdb3_write/src/persister.rs:105-109](). |

Sources: [influxdb3_write/src/persister.rs:113-132](), [influxdb3_write/src/paths.rs]()

---

# Page: Parquet Persistence

# Parquet Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [influxdb3_write/src/write_buffer/table_buffer.rs](influxdb3_write/src/write_buffer/table_buffer.rs)
- [influxdb3_write/src/write_buffer/validator.rs](influxdb3_write/src/write_buffer/validator.rs)

</details>



The persistence system in InfluxDB 3 Core is responsible for transforming in-memory buffered data and Write-Ahead Log (WAL) entries into durable, optimized Parquet files stored in object storage. This process ensures data durability beyond the WAL retention period and enables high-performance analytical querying using Apache Arrow and DataFusion.

## Overview

Data lifecycle moves from the `WriteBuffer` to the `Persister` through a process called snapshotting. The `Persister` implementation handles the serialization of RecordBatches into Parquet format, organization of these files in object storage, and the maintenance of checkpoints to track the state of persisted data.

## Persister Implementation

The `Persister` struct is the primary interface for interacting with object storage. It manages the lifecycle of Parquet files, snapshot metadata, and checkpoints [influxdb3_write/src/persister.rs:114-132]().

### Key Components
- **ObjectStore**: An abstraction layer (S3, GCS, Azure, or local) where files are stored [influxdb3_write/src/persister.rs:120-120]().
- **MemoryPool**: Tracks memory usage during the serialization process to prevent OOM errors [influxdb3_write/src/persister.rs:125-125]().
- **Checkpoint Manager**: Maintains a `CachedCheckpoint` to avoid expensive re-scans of object storage [influxdb3_write/src/persister.rs:131-131]().

### Serialization Flow
Data is serialized using the `TrackedMemoryArrowWriter`, which wraps the standard Parquet `ArrowWriter` to monitor memory reservations [influxdb3_server/src/http.rs:49-49]().

1. **Input**: A `SendableRecordBatchStream` containing sorted time-series data [influxdb3_write/src/persister.rs:168-168]().
2. **Buffer**: Data is written into an in-memory buffer before being pushed to object storage [influxdb3_write/src/persister.rs:166-171]().
3. **Compression**: The system uses standard Parquet compression (typically Zstd or Snappy) configured via `WriterProperties` [influxdb3_write/src/persister.rs:44-44]().

**Sources:** [influxdb3_write/src/persister.rs:114-171](), [influxdb3_server/src/http.rs:49-49]()

## Snapshot and Checkpoint Lifecycle

The persistence process is driven by the `QueryableBuffer` during a WAL flush.

### The Snapshot Process
When the WAL reaches a size or time threshold, a snapshot is triggered:
1. **Freeze**: The `QueryableBuffer` identifies chunks of data ready for persistence [influxdb3_write/src/write_buffer/queryable_buffer.rs:174-182]().
2. **Persist**: Chunks are sent to the `Persister` to be written as Parquet files [influxdb3_write/src/write_buffer/queryable_buffer.rs:163-167]().
3. **Metadata**: A `PersistedSnapshot` is created, containing the IDs and paths of all Parquet files generated in that batch [influxdb3_write/src/lib.rs:189-190]().
4. **Notify**: Once complete, the system updates the `PersistedFiles` registry and notifies watchers via a `watch::Sender` [influxdb3_write/src/write_buffer/queryable_buffer.rs:52-53]().

### Checkpointing
To prevent the catalog from growing indefinitely and to speed up startup, the system creates checkpoints.
- **Interval**: Checkpoints are created based on the `checkpoint_interval` [influxdb3_write/src/persister.rs:126-127]().
- **Structure**: A `PersistedSnapshotCheckpoint` aggregates multiple snapshots into a single view of the current state [influxdb3_write/src/persister.rs:107-108]().
- **Incremental Updates**: The `FileIndex` is updated incrementally as new files are added or old ones are removed (e.g., during retention cleanup) [influxdb3_write/src/persister.rs:101-104]().

### Persistence Data Flow
The following diagram illustrates the transition from WAL operations to Parquet files.

**Persistence Flow: WAL to Parquet**
```mermaid
graph TD
    subgraph "Memory Space"
        A["WriteBufferImpl"] -- "triggers" --> B["QueryableBuffer"]
        B -- "extracts" --> C["RecordBatches"]
    end

    subgraph "Code Entities"
        D["Persister::serialize_to_parquet"]
        E["PersistedSnapshot"]
        F["PersistedSnapshotCheckpoint"]
    end

    subgraph "Storage Space"
        G[(".parquet files")]
        H[(".json snapshot info")]
        I[(".json checkpoint")]
    end

    C --> D
    D --> G
    G -- "metadata" --> E
    E --> H
    E -- "aggregated into" --> F
    F --> I
```
**Sources:** [influxdb3_write/src/write_buffer/queryable_buffer.rs:163-182](), [influxdb3_write/src/persister.rs:166-171](), [influxdb3_write/src/lib.rs:172-190]()

## Gen1 Duration Partitioning

InfluxDB 3 uses a partitioning strategy called **Gen1 Duration**. This defines how data is grouped into Parquet files based on the timestamp of the data.

- **Definition**: Data is partitioned into time windows (e.g., 5 minutes, 1 hour) [influxdb3_wal/src/lib.rs:138-142]().
- **Function**: The `chunk_time_for_timestamp` function determines which partition a row belongs to by rounding the timestamp down to the nearest `Gen1Duration` boundary [influxdb3_wal/src/lib.rs:183-185]().
- **Persistence**: When a snapshot occurs, the `QueryableBuffer` groups batches by their `partition_id` (derived from the chunk time) to ensure that each Parquet file contains data from exactly one time window [influxdb3_write/src/write_buffer/queryable_buffer.rs:134-137]().

**Sources:** [influxdb3_wal/src/lib.rs:138-185](), [influxdb3_write/src/write_buffer/queryable_buffer.rs:130-143]()

## Object Storage Organization

Files are organized in the object store using a hierarchical path structure defined in `influxdb3_write::paths`.

### Path Templates
The `Persister` uses a `node_identifier_prefix` to isolate data for different nodes or clusters [influxdb3_write/src/persister.rs:122-122]().

| File Type | Path Pattern | Purpose |
| :--- | :--- | :--- |
| **Parquet Data** | `{prefix}/{db_id}/{table_id}/{year}/{month}/{file_id}.parquet` | Actual time-series data batches. |
| **Snapshot Info** | `{prefix}/snapshots/{sequence_number}.json` | Metadata about which files were created in a specific snapshot. |
| **Checkpoint** | `{prefix}/checkpoints/{year}/{month}/{sequence_number}.json` | Aggregated state for faster recovery. |

### Implementation Mapping
The relationship between code structures and storage paths is managed by specific path builders.

**Code Entity to Storage Path Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        P["ParquetFilePath"]
        S["SnapshotInfoFilePath"]
        C["SnapshotCheckpointPath"]
    end

    subgraph "Object Store Paths"
        P_Path[".../{db}/{table}/{yyyy}/{mm}/{uuid}.parquet"]
        S_Path[".../snapshots/{seq}.json"]
        C_Path[".../checkpoints/{yyyy}/{mm}/{seq}.json"]
    end

    P -- "builds" --> P_Path
    S -- "builds" --> S_Path
    C -- "builds" --> C_Path

    subgraph "Logic Providers"
        LP_P["persister.rs"]
        LP_W["write_buffer/checkpoint.rs"]
    end

    LP_P -- "uses" --> P
    LP_W -- "uses" --> C
```

**Sources:** [influxdb3_write/src/persister.rs:13-19](), [influxdb3_write/src/paths.rs:1-30](), [influxdb3_write/src/write_buffer/checkpoint.rs:16-21]()

---

# Page: Object Store Integration

# Object Store Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/packages/config.yaml](.circleci/packages/config.yaml)
- [.circleci/packages/influxdb3/control/post-install](.circleci/packages/influxdb3/control/post-install)
- [.circleci/packages/influxdb3/control/post-uninstall](.circleci/packages/influxdb3/control/post-uninstall)
- [.circleci/packages/influxdb3/control/pre-install](.circleci/packages/influxdb3/control/pre-install)
- [.circleci/packages/influxdb3/control/pre-uninstall](.circleci/packages/influxdb3/control/pre-uninstall)
- [.circleci/packages/influxdb3/fs/etc/influxdb3/.keepdir](.circleci/packages/influxdb3/fs/etc/influxdb3/.keepdir)
- [.circleci/packages/influxdb3/fs/lib/systemd/system/influxdb3-core.service](.circleci/packages/influxdb3/fs/lib/systemd/system/influxdb3-core.service)
- [.circleci/packages/influxdb3/fs/usr/lib/influxdb3/influxdb3-launcher](.circleci/packages/influxdb3/fs/usr/lib/influxdb3/influxdb3-launcher)
- [.circleci/packages/influxdb3/fs/usr/lib/influxdb3/sysv-init.sh](.circleci/packages/influxdb3/fs/usr/lib/influxdb3/sysv-init.sh)
- [.circleci/packages/influxdb3/fs/usr/share/influxdb3/influxdb3-core.conf](.circleci/packages/influxdb3/fs/usr/share/influxdb3/influxdb3-core.conf)
- [.circleci/packages/test_influxdb3-launcher.py](.circleci/packages/test_influxdb3-launcher.py)
- [clippy.toml](clippy.toml)
- [influxdb3/src/commands/serve/cli_params.rs](influxdb3/src/commands/serve/cli_params.rs)
- [influxdb3/src/help/influxdb3.txt](influxdb3/src/help/influxdb3.txt)
- [influxdb3/src/help/influxdb3_all.txt](influxdb3/src/help/influxdb3_all.txt)
- [influxdb3/src/help/serve.txt](influxdb3/src/help/serve.txt)
- [influxdb3/src/help/serve_all.txt](influxdb3/src/help/serve_all.txt)
- [influxdb3/src/lib.rs](influxdb3/src/lib.rs)
- [influxdb3_clap_blocks/Cargo.toml](influxdb3_clap_blocks/Cargo.toml)
- [influxdb3_clap_blocks/src/lib.rs](influxdb3_clap_blocks/src/lib.rs)
- [influxdb3_clap_blocks/src/object_store.rs](influxdb3_clap_blocks/src/object_store.rs)
- [influxdb3_clap_blocks/src/plugins.rs](influxdb3_clap_blocks/src/plugins.rs)
- [influxdb3_clap_blocks/src/tokio.rs](influxdb3_clap_blocks/src/tokio.rs)

</details>



The Object Store Integration layer provides a unified abstraction for InfluxDB 3 to interact with various storage backends. It leverages the `object_store` crate to support local filesystems, in-memory storage, and cloud providers (S3, GCS, Azure). This integration is central to the database's persistence strategy, as it is used for storing both the Write-Ahead Log (WAL) and the final Parquet data files.

## Object Store Abstraction

InfluxDB 3 utilizes a generic `DynObjectStore` trait to interact with storage, allowing the system to be agnostic of the underlying provider. The selection and configuration of the store are primarily handled via CLI arguments and environment variables parsed in the `influxdb3_clap_blocks` crate.

### Supported Backends

The system supports several backends, which can be selected using the `--object-store` flag:

| Backend | CLI Value | Description |
| :--- | :--- | :--- |
| **Local Disk** | `file` | Stores data on the local filesystem. Requires `--data-dir`. |
| **Amazon S3** | `s3` | Stores data in AWS S3 or S3-compatible APIs. |
| **Google Cloud** | `google` | Stores data in Google Cloud Storage. |
| **Azure Blob** | `azure` | Stores data in Microsoft Azure Blob Storage. |
| **Memory** | `memory` | Volatile in-memory storage, typically used for testing. |
| **Throttled** | `memory-throttled` | In-memory storage with artificial latency/bandwidth limits for testing. |

**Sources:**
- `influxdb3/src/help/serve_all.txt:28-29`
- `influxdb3_clap_blocks/src/object_store.rs:8-16`
- `influxdb3/src/help/serve.txt:21-23`

## Configuration and Initialization

Configuration is managed through the `influxdb3_clap_blocks` crate, which defines the parameters for each storage provider. The server requires a `--node-id` which acts as a prefix for all paths within the object store to ensure isolation in multi-node deployments.

### Connection and Security
For cloud providers, the integration supports extensive security and connectivity options:
- **AWS S3:** Supports access keys, session tokens, custom endpoints, and credential files that are automatically refreshed [influxdb3/src/help/serve_all.txt:74-108]().
- **Azure:** Supports storage accounts and access keys [influxdb3/src/help/serve_all.txt:111-114]().
- **GCS:** Supports service account JSON files [influxdb3/src/help/serve.txt:63]().
- **General:** Global settings for connection limits, HTTP2 enforcement, and custom CA certificates [influxdb3/src/commands/serve/cli_params.rs:100-107]().

### Local File System Implementation
The local storage implementation uses `LocalFileSystemWithSortedListOp`, a wrapper around the standard `LocalFileSystem` that ensures intermediate directories are cleaned up automatically [influxdb3_clap_blocks/src/object_store.rs:138-161]().

**Sources:**
- `influxdb3_clap_blocks/src/object_store.rs:31-85`
- `influxdb3/src/commands/serve/cli_params.rs:6-23`

## Object Store Integration Flow

The following diagram illustrates how the CLI configuration is transformed into a functional object store used by the system.

### Configuration to Entity Mapping
Title: Object Store Configuration and Construction
```mermaid
graph TD
    subgraph "CLI / Environment Space"
        ARGS["--object-store & --data-dir"]
        ENV["AWS_ACCESS_KEY_ID / AZURE_STORAGE_ACCOUNT"]
    end

    subgraph "influxdb3_clap_blocks"
        PARSE["Config Parser"]
        OS_TYPE["ObjectStoreType Enum"]
    end

    subgraph "Code Entities"
        LFS["LocalFileSystemWithSortedListOp"]
        S3S["AmazonS3"]
        AZS["MicrosoftAzure"]
        GCS["GoogleCloudStorage"]
        MEM["InMemory"]
    end

    ARGS --> PARSE
    ENV --> PARSE
    PARSE --> OS_TYPE
    
    OS_TYPE -- "file" --> LFS
    OS_TYPE -- "s3" --> S3S
    OS_TYPE -- "azure" --> AZS
    OS_TYPE -- "google" --> GCS
    OS_TYPE -- "memory" --> MEM
```
**Sources:**
- `influxdb3_clap_blocks/src/object_store.rs:33-85`
- `influxdb3/src/help/serve_all.txt:11-23`

## Retry and Cache Utilities

The integration includes utilities to improve reliability and performance over high-latency or unreliable network connections.

### Retryable Store
The system utilizes a retry mechanism for object store operations. If a request fails due to transient network issues or expired credentials (particularly for AWS), the store can attempt to refresh credentials from a file and retry the operation [influxdb3/src/help/serve_all.txt:106-108](). Configurable parameters include `object-store-max-retries`, `object-store-request-timeout`, and `object-store-retry-timeout` [influxdb3/src/commands/serve/cli_params.rs:103-105]().

### In-Memory Caching
To reduce the overhead of repeated fetches from cloud storage, InfluxDB 3 implements an in-memory Parquet cache (`parquet-mem-cache`). 

| Parameter | Description |
| :--- | :--- |
| `parquet-mem-cache-size` | Total size of the in-memory cache for Parquet files. |
| `parquet-mem-cache-prune-interval` | How often the cache is evaluated for eviction. |
| `disable-parquet-mem-cache` | Toggle to bypass the in-memory cache layer. |

**Sources:**
- `influxdb3/src/commands/serve/cli_params.rs:54-58`
- `influxdb3/src/help/serve_all.txt:106-108`

## Data Persistence Flow

This diagram shows how different components interact with the `ObjectStore` abstraction during the lifecycle of data.

Title: Data Persistence via Object Store
```mermaid
sequenceDiagram
    participant W as Write System
    participant WAL as WalObjectStore
    participant OS as DynObjectStore
    participant S as Remote Storage (S3/GCS/Azure)

    Note over W, S: WAL Persistence Path
    W->>WAL: append_event(WalEvent)
    WAL->>OS: put(path, bytes)
    OS->>S: Upload WAL Segment

    Note over W, S: Parquet Persistence Path
    W->>OS: put(parquet_path, payload)
    OS->>S: Upload Parquet File
    
    Note over OS, S: Retry Logic
    S-->>OS: Error (Expired Credentials)
    OS->>OS: Refresh Credentials from File
    OS->>S: Retry Upload
```
**Sources:**
- `influxdb3/src/help/serve_all.txt:106-108`
- `influxdb3_clap_blocks/src/object_store.rs:164-167`
- `influxdb3/src/commands/serve/cli_params.rs:45-52`

---

# Page: APIs and Interfaces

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

# Page: HTTP API

# HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [influxdb3/src/commands/create.rs](influxdb3/src/commands/create.rs)
- [influxdb3/src/commands/create/token.rs](influxdb3/src/commands/create/token.rs)
- [influxdb3/src/commands/delete.rs](influxdb3/src/commands/delete.rs)
- [influxdb3/src/commands/plugin_test/wal.rs](influxdb3/src/commands/plugin_test/wal.rs)
- [influxdb3/src/commands/serve.rs](influxdb3/src/commands/serve.rs)
- [influxdb3/src/commands/show.rs](influxdb3/src/commands/show.rs)
- [influxdb3/src/commands/show/system.rs](influxdb3/src/commands/show/system.rs)
- [influxdb3/src/commands/update.rs](influxdb3/src/commands/update.rs)
- [influxdb3/tests/cli/api.rs](influxdb3/tests/cli/api.rs)
- [influxdb3/tests/cli/mod.rs](influxdb3/tests/cli/mod.rs)
- [influxdb3/tests/server/client.rs](influxdb3/tests/server/client.rs)
- [influxdb3/tests/server/configure.rs](influxdb3/tests/server/configure.rs)
- [influxdb3/tests/server/mod.rs](influxdb3/tests/server/mod.rs)
- [influxdb3/tests/server/query.rs](influxdb3/tests/server/query.rs)
- [influxdb3_catalog/Cargo.toml](influxdb3_catalog/Cargo.toml)
- [influxdb3_catalog/src/catalog.rs](influxdb3_catalog/src/catalog.rs)
- [influxdb3_client/src/lib.rs](influxdb3_client/src/lib.rs)
- [influxdb3_load_generator/Cargo.toml](influxdb3_load_generator/Cargo.toml)
- [influxdb3_load_generator/src/commands/common.rs](influxdb3_load_generator/src/commands/common.rs)
- [influxdb3_load_generator/src/commands/full.rs](influxdb3_load_generator/src/commands/full.rs)
- [influxdb3_load_generator/src/commands/query.rs](influxdb3_load_generator/src/commands/query.rs)
- [influxdb3_load_generator/src/commands/write.rs](influxdb3_load_generator/src/commands/write.rs)
- [influxdb3_load_generator/src/commands/write_fixed.rs](influxdb3_load_generator/src/commands/write_fixed.rs)
- [influxdb3_load_generator/src/lib.rs](influxdb3_load_generator/src/lib.rs)
- [influxdb3_load_generator/src/line_protocol_generator.rs](influxdb3_load_generator/src/line_protocol_generator.rs)
- [influxdb3_load_generator/src/main.rs](influxdb3_load_generator/src/main.rs)
- [influxdb3_load_generator/src/query_generator.rs](influxdb3_load_generator/src/query_generator.rs)
- [influxdb3_load_generator/src/report.rs](influxdb3_load_generator/src/report.rs)
- [influxdb3_load_generator/src/specification.rs](influxdb3_load_generator/src/specification.rs)
- [influxdb3_load_generator/src/specs/example.rs](influxdb3_load_generator/src/specs/example.rs)
- [influxdb3_load_generator/src/specs/mod.rs](influxdb3_load_generator/src/specs/mod.rs)
- [influxdb3_load_generator/src/specs/one_mil.rs](influxdb3_load_generator/src/specs/one_mil.rs)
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



The HTTP API provides programmatic access to InfluxDB 3 Core's functionality through RESTful endpoints. This document covers the HTTP API implementation, request handling, endpoint structure, and integration with core system components.

For information about gRPC and Flight API interfaces, see [gRPC and Flight API](5.2). For details about Python integration and plugin APIs, see [Python Integration](5.3).

## Architecture Overview

The HTTP API is implemented through a layered architecture that handles authentication, routing, request processing, and response formatting. The system supports both modern v3 APIs and legacy v1 compatibility.

### Request Flow Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        [HTTP_Client] --> [TcpListener]
        [influxdb3_client::Client] --> [TcpListener]
    end
    
    subgraph "Server Layer"
        [TcpListener] --> [UnifiedService]
        [UnifiedService] --> [HttpApi]
    end
    
    subgraph "Authentication & Authorization"
        [HttpApi] --> [AuthProvider]
        [AuthProvider] --> [TokenAuthenticator]
    end
    
    subgraph "Request Handlers"
        [HttpApi] --> [write_lp]
        [HttpApi] --> [query_sql]
        [HttpApi] --> [query_influxql]
        [HttpApi] --> [Database_Management]
        [HttpApi] --> [Cache_Management]
    end
    
    subgraph "Core Components"
        [write_lp] --> [WriteBufferImpl]
        [query_sql] --> [QueryExecutorImpl]
        [query_influxql] --> [QueryExecutorImpl]
        [Database_Management] --> [Catalog]
        [Cache_Management] --> [WriteBufferImpl]
    end
    
    subgraph "Processing"
        [WriteBufferImpl] --> [ProcessingEngineManagerImpl]
    end
```
Sources: [influxdb3_server/src/lib.rs:19-52](), [influxdb3_server/src/http.rs:567-622](), [influxdb3_server/src/lib.rs:215-225]()

### HTTP API Component Structure

The `HttpApi` struct serves as the central router and handler for all HTTP requests. It maintains references to core system components via `Arc` pointers.

```mermaid
graph TB
    subgraph "HttpApi_Struct"
        [HttpApi]
        [HttpApi] --> [CommonServerState]
        [HttpApi] --> [Arc_WriteBuffer]
        [HttpApi] --> [Arc_QueryExecutor]
        [HttpApi] --> [Arc_ProcessingEngineManagerImpl]
        [HttpApi] --> [Arc_AuthProvider]
        [HttpApi] --> [Arc_TimeProvider]
        [HttpApi] --> [SingleTenantRequestUnifier]
    end
    
    subgraph "Request_Processing_Logic"
        [HttpApi] --> [read_body]
        [HttpApi] --> [validate_auth]
        [HttpApi] --> [RoutingError_IntoResponse]
    end
    
    subgraph "API_Endpoints"
        [HttpApi] --> [api_v3_write_lp]
        [HttpApi] --> [api_v3_query_sql]
        [HttpApi] --> [api_v3_query_influxql]
        [HttpApi] --> [api_v3_configure_database]
        [HttpApi] --> [api_v3_configure_last_cache]
        [HttpApi] --> [v1_compatibility_endpoints]
    end
```
Sources: [influxdb3_server/src/http.rs:568-622](), [influxdb3_server/src/http.rs:92-162]()

## API Endpoints

### Core Data Operations

#### Write Line Protocol - `/api/v3/write_lp`

The primary endpoint for ingesting time-series data using InfluxDB line protocol format.

**Implementation**: `write_lp()` method in `HttpApi` [influxdb3_server/src/http.rs:625-669]().

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `db` | String | Yes | Database name |
| `precision` | `Precision` | No | Timestamp precision (ns, us, ms, s, auto) |
| `accept_partial` | Boolean | No | Accept partial writes on validation errors |
| `no_sync` | Boolean | No | Skip WAL synchronization |

**Request Flow**:
1. Parse query parameters into `WriteParams` struct [influxdb3_server/src/http.rs:631-656]().
2. Read request body using `read_body()` [influxdb3_server/src/http.rs:2199-2228]().
3. Call `WriteBuffer::write_lp()` with parameters [influxdb3_write/src/lib.rs:70-78]().
4. Return `BufferedWriteRequest` statistics or partial write errors [influxdb3_write/src/lib.rs:164-170]().

Sources: [influxdb3_server/src/http.rs:625-669](), [influxdb3_write/src/lib.rs:70-78]()

#### Query SQL - `/api/v3/query_sql`

Execute SQL queries against time-series data with support for parameters and multiple output formats.

**Implementation**: `query_sql()` method in `HttpApi` [influxdb3_server/src/http.rs:1114-1179]().

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `db` | String | Yes | Database name |
| `q` | String | Yes | SQL query string |
| `format` | String | No | Response format (pretty, json, csv, jsonl, parquet) |
| `params` | JSON | No | Query parameters for prepared statements |

**Query Parameter Conversion**:
The system converts JSON parameters to `StatementParam` enum variants [influxdb3_server/src/http.rs:1140-1177]().

Sources: [influxdb3_server/src/http.rs:1114-1179](), [influxdb3_client/src/lib.rs:205-221]()

#### Query InfluxQL - `/api/v3/query_influxql`

Execute InfluxQL queries with automatic rewriting to SQL for compatibility.

**Implementation**: `query_influxql()` method in `HttpApi` [influxdb3_server/src/http.rs:1181-1245]().

**Query Processing**:
1. Parse InfluxQL statement using `influxdb_influxql_parser` [influxdb3_server/src/http.rs:1210-1215]().
2. Rewrite InfluxQL to SQL using `iox_query_influxql_rewrite` [influxdb3_server/src/http.rs:1231-1240]().
3. Execute via `QueryExecutor::query()` [influxdb3_server/src/http.rs:1243]().

Sources: [influxdb3_server/src/http.rs:1181-1245]()

### Database Management

#### Create Database - `/api/v3/configure/database`

Create a new database with optional retention period configuration.

**Request Body**: `CreateDatabaseRequest` [influxdb3_types/src/http.rs]().
**Implementation**: Calls `Catalog::create_database()` [influxdb3_server/src/http.rs:1540-1564]().

Sources: [influxdb3_server/src/http.rs:1540-1564](), [influxdb3_catalog/src/catalog.rs:201-216]()

#### Delete Database - `/api/v3/configure/database/{name}`

Soft-delete a database, marking it for eventual removal.

**Implementation**: 
1. Call `Catalog::soft_delete_database()` with `HardDeletionTime::Never` [influxdb3_server/src/http.rs:1573-1574]().

Sources: [influxdb3_server/src/http.rs:1566-1578](), [influxdb3_catalog/src/catalog.rs:43-52]()

### Cache Management

#### Last Cache Configuration

Configure last-n-value caches for fast retrieval of recent data points.

**Endpoints**:
- `POST /api/v3/configure/last_cache` - Create cache [influxdb3_server/src/http.rs:1617-1647]().
- `DELETE /api/v3/configure/last_cache/{cache}` - Delete cache [influxdb3_server/src/http.rs:1708-1721]().
- `GET /api/v3/configure/last_cache` - List caches [influxdb3_server/src/http.rs:1723-1733]().

Sources: [influxdb3_server/src/http.rs:1617-1733](), [influxdb3_cache/src/last_cache/mod.rs]()

## Request Processing Pipeline

### Authentication and Authorization

The HTTP API implements a multi-layered authentication system.

```mermaid
graph TB
    subgraph "Request Authentication Flow"
        [Incoming_Request] --> [Extract_Token]
        [Extract_Token] --> [Bearer_Scheme]
        [Extract_Token] --> [Token_Scheme]
        [Extract_Token] --> [Basic_Scheme]
        
        [Bearer_Scheme] --> [AuthProvider_authenticate]
        [Token_Scheme] --> [AuthProvider_authenticate]
        [Basic_Scheme] --> [AuthProvider_authenticate]
        
        [AuthProvider_authenticate] --> [TokenAuthenticator]
        [AuthProvider_authenticate] --> [NoAuthAuthenticator]
        
        [TokenAuthenticator] --> [Authenticated_Request]
        [NoAuthAuthenticator] --> [Authenticated_Request]
    end
```

**Authentication Implementation**:
1. Extract `Authorization` header [influxdb3_server/src/http.rs:2059-2116]().
2. Validate token through `AuthProvider::authenticate()` [influxdb3_server/src/http.rs:2118-2136]().

Sources: [influxdb3_server/src/http.rs:2059-2116](), [influxdb3_server/src/http.rs:2118-2136](), [influxdb3/src/commands/serve.rs:230-236]()

### Request Body Processing

The `read_body()` method handles request body processing:

1. **Size Validation**: Enforces `max_http_request_size` limit [influxdb3_server/src/http.rs:2202-2210]().
2. **Content-Encoding**: Supports `gzip` decompression [influxdb3_server/src/http.rs:2212-2225]().
3. **UTF-8 Validation**: Ensures text data is valid UTF-8 [influxdb3_server/src/http.rs:2227]().

Sources: [influxdb3_server/src/http.rs:2199-2228]()

### Error Handling

The HTTP API implements comprehensive error handling through the `IntoResponse` trait for `RoutingError` [influxdb3_server/src/http.rs:131-162]() and `Error` [influxdb3_server/src/http.rs:292-563]().

**Partial Write Handling**:
For line protocol writes, the system returns `BufferedWriteRequest` containing `invalid_lines` [influxdb3_write/src/lib.rs:164-170]().

Sources: [influxdb3_server/src/http.rs:131-162](), [influxdb3_write/src/lib.rs:135-159]()

## Response Formatting

### Output Formats

The HTTP API supports multiple response formats for query results, implemented in `write_query_results_as()` [influxdb3_server/src/http.rs:2291-2459]().

| Format | Content-Type | Use Case |
|--------|-------------|-----------|
| `pretty` | `text/plain` | Human-readable table format |
| `json` | `application/json` | Array of row objects |
| `jsonl` | `application/x-ndjson` | Newline-delimited JSON |
| `csv` | `text/csv` | Comma-separated values |
| `parquet` | `application/octet-stream` | Binary columnar format |

Sources: [influxdb3_server/src/http.rs:2291-2459](), [influxdb3_server/src/http.rs:2342-2457]()

### Streaming Responses

For large query results, the HTTP API uses streaming responses via `stream_results_to_response_body` [influxdb3_server/src/http.rs:56]().

Sources: [influxdb3_server/src/http.rs:2291-2340]()

## Legacy v1 API Compatibility

The system provides compatibility with InfluxDB 1.x APIs through a dedicated compatibility layer in `HttpApi`.

### v1 Endpoints

| Endpoint | Purpose | Implementation |
|----------|---------|----------------|
| `/write` | Line protocol writes | `v1_write()` [influxdb3_server/src/http.rs:1984-2019]() |
| `/query` | InfluxQL queries | `v1_query()` [influxdb3_server/src/http.rs:2021-2057]() |

Sources: [influxdb3_server/src/http.rs:1984-2057]()

## Integration with Core Components

### Write Buffer Integration

The HTTP API integrates with the write buffer through the `WriteBuffer` trait.

1. **Line Protocol Ingestion**: `HttpApi::write_lp` calls `WriteBuffer::write_lp` [influxdb3_server/src/http.rs:664]().
2. **Schema Evolution**: Handled internally by `WriteBufferImpl` during ingestion [influxdb3_write/src/write_buffer/mod.rs:289-353]().

Sources: [influxdb3_server/src/http.rs:625-669](), [influxdb3_write/src/write_buffer/mod.rs:289-353]()

### Query Executor Integration

The HTTP API delegates query execution to the `QueryExecutor` trait.

1. **SQL Execution**: `HttpApi::query_sql` calls `QueryExecutor::query` [influxdb3_server/src/http.rs:1178]().
2. **InfluxQL Translation**: Translates InfluxQL to SQL before calling the executor [influxdb3_server/src/http.rs:1243]().

Sources: [influxdb3_server/src/http.rs:1114-1179](), [influxdb3_server/src/http.rs:1181-1245]()

### Processing Engine Integration

The HTTP API supports Python plugin management through processing engine endpoints [influxdb3_server/src/http.rs:1831-1983]().

Sources: [influxdb3_server/src/http.rs:1831-1983](), [influxdb3_processing_engine/src/lib.rs:109-124]()

---

# Page: gRPC and Flight API

# gRPC and Flight API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [influxdb3/src/commands/create.rs](influxdb3/src/commands/create.rs)
- [influxdb3/src/commands/serve.rs](influxdb3/src/commands/serve.rs)
- [influxdb3/src/commands/update.rs](influxdb3/src/commands/update.rs)
- [influxdb3/tests/cli/api.rs](influxdb3/tests/cli/api.rs)
- [influxdb3/tests/cli/mod.rs](influxdb3/tests/cli/mod.rs)
- [influxdb3/tests/server/auth.rs](influxdb3/tests/server/auth.rs)
- [influxdb3/tests/server/flight.rs](influxdb3/tests/server/flight.rs)
- [influxdb3/tests/server/mod.rs](influxdb3/tests/server/mod.rs)
- [influxdb3/tests/server/system_tables.rs](influxdb3/tests/server/system_tables.rs)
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



This document covers the gRPC and Apache Arrow Flight API implementation in InfluxDB 3 Core. The Flight API provides high-performance columnar data transfer for query results using the Apache Arrow format, complementing the HTTP API for scenarios requiring optimal query performance and large result sets.

## Architecture Overview

InfluxDB 3 Core implements a unified server architecture that handles both HTTP and gRPC protocols. The server is responsible for handling the API requests and routing them to the appropriate internal services.

### Unified Protocol Architecture

The server utilizes a `UnifiedService` to manage incoming requests, applying shared middleware before routing to either the `HttpApi` or the gRPC Flight server.

```mermaid
graph TB
    subgraph "Client Layer"
        HTTP_CLIENT["HTTP Clients"]
        FLIGHT_CLIENT["Flight/gRPC Clients"]
    end
    
    subgraph "Server Port :8181"
        LISTENER["tokio::net::TcpListener"]
        UNIFIED_SERVICE["UnifiedService"]
        CONN_BUILDER["hyper_util::server::conn::auto::Builder"]
    end
    
    subgraph "Protocol Handlers"
        HTTP_API["HttpApi"]
        FLIGHT_SERVER["grpc::make_flight_server"]
    end
    
    subgraph "Shared Components"
        QUERY_EXECUTOR["QueryExecutorImpl"]
        AUTHORIZER["AuthProvider"]
        WRITE_BUFFER["WriteBufferImpl"]
    end
    
    HTTP_CLIENT --> LISTENER
    FLIGHT_CLIENT --> LISTENER
    
    LISTENER --> CONN_BUILDER
    CONN_BUILDER --> UNIFIED_SERVICE
    
    UNIFIED_SERVICE --> HTTP_API
    UNIFIED_SERVICE --> FLIGHT_SERVER
    
    HTTP_API --> QUERY_EXECUTOR
    FLIGHT_SERVER --> QUERY_EXECUTOR
    
    HTTP_API --> AUTHORIZER
    FLIGHT_SERVER --> AUTHORIZER
    
    QUERY_EXECUTOR --> WRITE_BUFFER
```

Sources: [influxdb3_server/src/lib.rs:137-157](), [influxdb3_server/src/lib.rs:19-21](), [influxdb3_server/src/lib.rs:52-52](), [influxdb3/src/commands/serve.rs:28-32]()

## Flight Server Implementation

The Flight server provides Apache Arrow-based data transport for high-performance query execution, implementing the FlightSQL protocol for SQL query support. It is integrated into the main server lifecycle during the `serve` command execution.

### Flight Service Creation

The `make_flight_server()` function (referenced in `influxdb3_server/src/lib.rs`) initializes the gRPC service. The server is built upon `tonic` and utilizes the `QueryExecutor` for actual data retrieval.

```mermaid
graph LR
    subgraph "Flight Server Components"
        FLIGHT_SERVER["make_flight_server()"]
        QUERY_EXECUTOR["QueryExecutorImpl"]
        AUTHORIZER["AuthProvider"]
        FLIGHT_SERVICE["FlightSQL Service"]
    end
    
    subgraph "gRPC Infrastructure"
        TONIC_SERVER["Tonic gRPC Server"]
        TOWER_SERVICE["Tower Service Stack"]
    end
    
    QUERY_EXECUTOR --> FLIGHT_SERVER
    AUTHORIZER --> FLIGHT_SERVER
    FLIGHT_SERVER --> FLIGHT_SERVICE
    FLIGHT_SERVICE --> TOWER_SERVICE
    TOWER_SERVICE --> TONIC_SERVER
```

Sources: [influxdb3_server/src/lib.rs:19-19](), [influxdb3_server/src/lib.rs:201-212](), [influxdb3/src/commands/serve.rs:28-32]()

### Query Execution Flow

FlightSQL queries follow the standard Arrow Flight pattern. The `QueryExecutorImpl` interacts with the `WriteBufferImpl` and `Catalog` to resolve queries into Arrow `RecordBatch` streams.

```mermaid
sequenceDiagram
    participant C as Flight Client
    participant FS as Flight Server
    participant QE as QueryExecutorImpl
    participant WB as WriteBufferImpl
    
    C->>FS: GetFlightInfo(SQL Query)
    FS->>QE: execute_query()
    QE->>WB: get_table_chunks()
    WB-->>QE: Vec<Arc<dyn QueryChunk>>
    QE-->>FS: FlightInfo
    FS-->>C: FlightDescriptor + Endpoints
    
    C->>FS: DoGet(Ticket)
    FS->>QE: Stream RecordBatches
    QE-->>FS: SendableRecordBatchStream
    FS-->>C: Arrow Flight Data
```

Sources: [influxdb3_write/src/write_buffer/queryable_buffer.rs:99-115](), [influxdb3_query_executor/src/lib.rs:28-28](), [influxdb3_server/src/lib.rs:19-21]()

## InfluxDB 3 Client Crate

The `influxdb3_client` crate provides programmatic access to InfluxDB 3 Core, wrapping HTTP and gRPC interactions for Rust developers.

### Key Client Features
- **Authentication**: Supports `Bearer` tokens via `with_auth_token`. [influxdb3_client/src/lib.rs:167-170]()
- **Write API**: Wraps the `/api/v3/write_lp` endpoint. [influxdb3_client/src/lib.rs:192-203]()
- **Query API**: Provides `api_v3_query_sql` for executing SQL queries. [influxdb3_client/src/lib.rs:205-221]()
- **TLS Support**: Configurable CA certificates and `tls_no_verify` options. [influxdb3_client/src/lib.rs:118-151]()

### Client Data Flow

```mermaid
graph TD
    subgraph "influxdb3_client::Client"
        WRITE_REQ["api_v3_write_lp()"]
        QUERY_REQ["api_v3_query_sql()"]
        HTTP_CLIENT["reqwest::Client"]
    end

    subgraph "InfluxDB 3 Server"
        HTTP_API["HttpApi::route_v3_write_lp"]
        QUERY_EXEC["QueryExecutorImpl"]
    end

    WRITE_REQ --> HTTP_CLIENT
    QUERY_REQ --> HTTP_CLIENT
    HTTP_CLIENT -- "POST /api/v3/write_lp" --> HTTP_API
    HTTP_CLIENT -- "POST /api/v3/query_sql" --> QUERY_EXEC
```

Sources: [influxdb3_client/src/lib.rs:102-109](), [influxdb3_client/src/lib.rs:192-192](), [influxdb3_client/src/lib.rs:205-205]()

## Authentication and Authorization

The gRPC and Flight API share the same authentication infrastructure as the HTTP API. The `AuthProvider` is used to validate tokens and enforce resource-level permissions.

### Integration with AuthProvider

The `Server` struct holds an `Arc<dyn AuthProvider>`, which is passed to the Flight server factory.

| Component | Role | File Reference |
|-----------|------|----------------|
| `TokenAuthenticator` | Validates tokens against the catalog | [influxdb3/src/commands/serve.rs:6-6]() |
| `AuthProvider` | Trait for authentication logic | [influxdb3_server/src/lib.rs:30-30]() |
| `Authorizer` | Trait for permission checks | [influxdb3_server/src/lib.rs:22-22]() |

Sources: [influxdb3_server/src/lib.rs:137-146](), [influxdb3_server/src/lib.rs:182-184](), [influxdb3/src/commands/serve.rs:30-32]()

## Testing and Observability

The Flight API is tested extensively using integration tests that simulate client behavior.

- **Flight Integration Tests**: Located in `influxdb3/tests/server/flight.rs`, these tests verify query execution and Arrow data integrity. [influxdb3/tests/server/flight.rs:path]()
- **Tracing**: gRPC requests are wrapped in a `TraceLayer` specific to gRPC, providing metrics and spans for observability. [influxdb3_server/src/lib.rs:201-212]()

### gRPC Trace Layer

The `create_grpc_trace_layer` function initializes the observability stack for Flight:

```mermaid
graph LR
    subgraph "Tracing Stack"
        HEADER_PARSER["TraceHeaderParser"]
        METRICS["RequestMetrics (GrpcServer)"]
        COLLECTOR["TraceCollector"]
    end
    LAYER["TraceLayer (influxdb3_server_grpc)"]

    HEADER_PARSER --> LAYER
    METRICS --> LAYER
    COLLECTOR --> LAYER
```

Sources: [influxdb3_server/src/lib.rs:201-212](), [influxdb3_server/src/lib.rs:93-99]()

---

# Page: Python Integration

# Python Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/scripts/docker_build_release.bash](.circleci/scripts/docker_build_release.bash)
- [.circleci/scripts/fetch-python-standalone.bash](.circleci/scripts/fetch-python-standalone.bash)
- [.circleci/scripts/publish.bash](.circleci/scripts/publish.bash)
- [.circleci/scripts/validate](.circleci/scripts/validate)
- [Dockerfile](Dockerfile)
- [Dockerfile.dockerignore](Dockerfile.dockerignore)
- [README_processing_engine.md](README_processing_engine.md)
- [RELEASE.md](RELEASE.md)
- [docker/Dockerfile.ci](docker/Dockerfile.ci)
- [docker/Dockerfile.ci.dockerignore](docker/Dockerfile.ci.dockerignore)
- [docker/entrypoint.sh](docker/entrypoint.sh)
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
- [influxdb3_processing_engine/src/environment.rs](influxdb3_processing_engine/src/environment.rs)
- [influxdb3_processing_engine/src/lib.rs](influxdb3_processing_engine/src/lib.rs)
- [influxdb3_processing_engine/src/manager.rs](influxdb3_processing_engine/src/manager.rs)
- [influxdb3_processing_engine/src/plugins.rs](influxdb3_processing_engine/src/plugins.rs)
- [influxdb3_processing_engine/src/virtualenv.rs](influxdb3_processing_engine/src/virtualenv.rs)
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
- [install_influxdb.sh](install_influxdb.sh)
- [rust-toolchain.toml](rust-toolchain.toml)
- [rustfmt.toml](rustfmt.toml)

</details>



This document covers InfluxDB 3 Core's embedded Python integration, including the processing engine that executes Python plugins, the plugin system for data transformation and automation, and the Python APIs available for plugin development. For information about the HTTP API endpoints that manage plugins, see the HTTP API documentation.

## Overview

InfluxDB 3 Core includes an embedded Python virtual machine that enables custom data processing, automation, and extensibility through Python plugins. The Python integration provides three main capabilities:

- **Data Processing Plugins**: Transform incoming data as it flows through the write path via WAL events.
- **Scheduled Automation**: Execute Python code on time-based schedules (cron or intervals).
- **Request Handling**: Create custom HTTP endpoints that execute Python code.

The Python integration is built around a `ProcessingEngineManagerImpl` [influxdb3_processing_engine/src/lib.rs:109-124]() that manages plugin lifecycle, execution environments, and communication channels between the database and Python code.

## Architecture Overview

The following diagram illustrates how the Processing Engine bridges the Rust core with the embedded Python runtime.

### System to Code Entity Mapping: Processing Path
```mermaid
graph TB
    subgraph "Natural Language Space"
        WRITE["Write Request"]
        PROC["Data Processing"]
        STOR["Storage"]
    end

    subgraph "Code Entity Space (Rust)"
        HTTP["HttpApi<br/>influxdb3_server/src/http.rs"]
        PEM["ProcessingEngineManagerImpl<br/>influxdb3_processing_engine/src/lib.rs"]
        WB["WriteBufferImpl<br/>influxdb3_write/src/write_buffer/mod.rs"]
        WAL["WalObjectStore<br/>influxdb3_wal/src/object_store.rs"]
    end

    subgraph "Code Entity Space (Python)"
        PY_API["influxdb3_py_api<br/>influxdb3_py_api/src/lib.rs"]
        PLUGIN["process_writes()<br/>User Plugin"]
    end

    WRITE --> HTTP
    HTTP --> WB
    WB --> WAL
    WAL -- "WalEvent" --> PEM
    PEM -- "PyO3" --> PY_API
    PY_API --> PLUGIN
    PLUGIN -- "write_lp()" --> WB
```
Sources: [influxdb3_processing_engine/src/lib.rs:109-124](), [influxdb3_server/src/http.rs:43-51](), [influxdb3_write/src/write_buffer/mod.rs:158-174](), [influxdb3_py_api/src/lib.rs:1-10]()

## Processing Engine Components

The processing engine consists of several key components that manage Python plugin execution:

```mermaid
graph TB
    subgraph "ProcessingEngineManagerImpl"
        ENV["environment_manager<br/>ProcessingEngineEnvironmentManager"]
        CATALOG["catalog<br/>Arc<Catalog>"]
        WRITE_BUF["write_buffer<br/>Arc<dyn Bufferer>"]
        QUERY_EXEC["query_executor<br/>Arc<dyn QueryExecutor>"]
        CACHE["cache<br/>Arc<Mutex<CacheStore>>"]
        CHANNELS["plugin_event_tx<br/>RwLock<PluginChannels>"]
    end
    
    subgraph "PluginChannels"
        WAL_TRIGGERS["wal_triggers<br/>HashMap<String, HashMap<String, mpsc::Sender<WalEvent>>>"]
        SCHEDULE_TRIGGERS["schedule_triggers<br/>HashMap<String, HashMap<String, mpsc::Sender<ScheduleEvent>>>"]
        REQUEST_TRIGGERS["request_triggers<br/>HashMap<String, mpsc::Sender<RequestEvent>>"]
    end
    
    subgraph "Environment Management"
        VENV["Virtual Environment<br/>virtualenv.rs"]
        PKG_MGR["Package Manager<br/>PipManager / UVManager"]
        PLUGIN_DIR["Plugin Directory<br/>PathBuf"]
    end
    
    ENV --> VENV
    ENV --> PKG_MGR
    ENV --> PLUGIN_DIR
    
    CHANNELS --> WAL_TRIGGERS
    CHANNELS --> SCHEDULE_TRIGGERS
    CHANNELS --> REQUEST_TRIGGERS
```

The `ProcessingEngineManagerImpl` serves as the central coordinator, managing:

- **Environment Setup**: Python virtual environment and package management via `ProcessingEngineEnvironmentManager` [influxdb3_processing_engine/src/environment.rs:1-30]().
- **Plugin Communication**: Multi-producer channels for different trigger types via `PluginChannels` [influxdb3_processing_engine/src/lib.rs:127-134]().
- **Resource Access**: Shared access to `Catalog`, `Bufferer` (write path), and `QueryExecutor`.
- **Cache Management**: Thread-safe `CacheStore` for plugin data persistence across executions [influxdb3_py_api/src/system_py.rs:18-40]().

Sources: [influxdb3_processing_engine/src/lib.rs:109-134](), [influxdb3_processing_engine/src/environment.rs:1-30](), [influxdb3_py_api/src/system_py.rs:18-40]()

## Plugin System

The plugin system supports three types of triggers that execute Python code in response to different events. Triggers are defined in the catalog using `TriggerSpecificationDefinition` [influxdb3_catalog/src/log.rs:TriggerSpecificationDefinition]().

### Trigger Types and Purpose

| Trigger Type | Specification | Purpose |
|--------------|---------------|---------|
| `SingleTableWalWrite` | Monitor specific table writes | Process data for individual tables |
| `AllTablesWalWrite` | Monitor all table writes | Global data processing / auditing |
| `Schedule` | Cron expression | Time-based automation (e.g., daily reports) |
| `Every` | Interval duration | Periodic operations (e.g., cleanup) |
| `RequestPath` | HTTP path pattern | Custom API endpoints (e.g., `/api/v3/custom/my-tool`) |

### Plugin Execution Flow
When a WAL event occurs, the `WalFileNotifier` triggers the `ProcessingEngineManagerImpl`, which dispatches a `WalEvent` to the appropriate Python worker thread [influxdb3_processing_engine/src/lib.rs:140-161]().

Sources: [influxdb3_processing_engine/src/lib.rs:140-185](), [influxdb3_catalog/src/log.rs:1-50]()

## Python API Surface

The `influxdb3_py_api` crate provides the binding layer between Rust and Python using `pyo3`.

### Key Python API Components

- **`InfluxDb3Local`**: The primary interface for plugins to interact with the database. It provides methods like `write()` for line protocol ingestion and `query_sql()` for data retrieval [influxdb3_py_api/src/system_py.rs:200-250]().
- **`PyCache`**: A persistent key-value store that allows plugins to maintain state between invocations [influxdb3_py_api/src/system_py.rs:18-40]().
- **`LineBuilder`**: A helper class for constructing InfluxDB Line Protocol strings programmatically within Python [influxdb3/tests/cli/mod.rs:36-39]().
- **`ProcessingEngineLogger`**: Integrates Python `print()` and logging calls into the InfluxDB structured logging system.

### Data structures: TableBatch
Data is passed to Python `process_writes` functions as a list of `TableBatch` objects, containing:
- `table_name`: The name of the table being written.
- `rows`: A list of dictionaries representing individual rows.

Sources: [influxdb3_py_api/src/system_py.rs:1-50](), [influxdb3/tests/cli/mod.rs:23-40]()

## Environment Management

InfluxDB 3 Core manages an isolated Python environment to ensure dependency stability.

### Python Runtime Mapping
```mermaid
graph LR
    subgraph "Rust Environment"
        CMD["serve --python-plugin-dir"]
        VENV_MGR["PythonEnvironmentManager"]
    end

    subgraph "Python Artifacts"
        PBS["python-build-standalone"]
        PYO3_CFG["pyo3_config_file.txt"]
    end

    subgraph "Filesystem"
        VENV_DIR[".influxdb3/venv"]
        PLUGINS_DIR["/plugins/*.py"]
    end

    CMD --> VENV_MGR
    VENV_MGR --> PBS
    VENV_MGR --> PYO3_CFG
    PYO3_CFG --> VENV_DIR
    VENV_DIR --> PLUGINS_DIR
```

### Setup Sequence
1. **Binary Search**: The system searches for a Python interpreter using `find_python()` [influxdb3_processing_engine/src/virtualenv.rs:1-20]().
2. **Virtualenv Creation**: A virtual environment is initialized in the configured location (defaulting to `.influxdb3/venv`).
3. **Package Installation**: If `uv` or `pip` is configured, dependencies are installed automatically via `PipManager` or `UVManager` [influxdb3_processing_engine/src/environment.rs:20-50]().
4. **PyO3 Init**: The embedded VM is initialized using the `pyo3_config_file.txt` generated during the build process [Dockerfile:32-39]().

Sources: [influxdb3_processing_engine/src/virtualenv.rs:1-20](), [influxdb3_processing_engine/src/environment.rs:20-50](), [Dockerfile:32-39]()

## Configuration and Deployment

The Python integration is highly configurable via CLI flags in the `serve` command [influxdb3/src/commands/serve.rs:188-210]().

| Parameter | CLI Flag | Env Var |
|-----------|----------|---------|
| Plugin Directory | `--python-plugin-dir` | `INFLUXDB3_PYTHON_PLUGIN_DIR` |
| Venv Location | `--python-venv-location` | `INFLUXDB3_PYTHON_VENV_LOCATION` |
| Package Manager | `--python-package-manager` | `INFLUXDB3_PYTHON_PACKAGE_MANAGER` |

### Docker Integration
The official Docker image bundles a standalone Python distribution and configures `RPATH` so the `influxdb3` binary can find the embedded Python libraries [Dockerfile:55-61]().

Sources: [influxdb3/src/commands/serve.rs:188-210](), [Dockerfile:55-61]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [influxdb3/Cargo.toml](influxdb3/Cargo.toml)
- [influxdb3/src/main.rs](influxdb3/src/main.rs)
- [influxdb3_server/Cargo.toml](influxdb3_server/Cargo.toml)
- [influxdb3_write/Cargo.toml](influxdb3_write/Cargo.toml)

</details>



This guide provides comprehensive information for developers working on the InfluxDB 3 Core project. It covers development setup, workflow practices, build system usage, and code organization principles needed to effectively contribute to the codebase.

For specific build system configuration details, see [Build System](#6.1). For CI/CD pipeline information, see [CI/CD Pipeline](#6.2). For testing practices and frameworks, see [Testing Framework](#6.3). For contribution guidelines and external contributor workflow, see [Contributing Guide](#6.4).

## Development Environment Setup

### Prerequisites

InfluxDB 3 Core requires several system dependencies for development:

- **Rust toolchain**: Uses edition 2024 [Cargo.toml:129](). Install via [rustup](https://rustup.rs/).
- **Python 3**: Required for the embedded processing engine and plugin system [Cargo.toml:206]().
- **Protocol Buffers compiler (`protoc`)**: Needed for gRPC and serialization code generation via `prost-build` [Cargo.toml:203]().
- **cargo-nextest**: Recommended testing framework for workspace-wide execution.

### Repository Structure

The project follows a Rust workspace architecture [Cargo.toml:1-89]() with specialized crates organized by functionality:

```mermaid
graph TB
    subgraph "Core Service Crates"
        influxdb3["influxdb3<br/>Main Binary"]
        server["influxdb3_server<br/>HTTP/gRPC APIs"]
        engine["influxdb3_processing_engine<br/>Plugin System"]
        catalog["influxdb3_catalog<br/>Metadata Management"]
    end
    
    subgraph "Data Path Crates"
        write["influxdb3_write<br/>Write Buffer & Persistence"]
        wal["influxdb3_wal<br/>Write-Ahead Logging"]
        cache["influxdb3_cache<br/>Caching Layer"]
    end
    
    subgraph "Client & API Crates"
        client["influxdb3_client<br/>Client Library"]
        py_api["influxdb3_py_api<br/>Python Bindings"]
        internal_api["influxdb3_internal_api<br/>Internal APIs"]
    end
    
    subgraph "Infrastructure & Core Crates"
        authz["influxdb3_authz<br/>Authorization"]
        telemetry["influxdb3_telemetry<br/>Observability"]
        types["influxdb3_types<br/>Common Types"]
        core["core/*<br/>Shared IOx Utilities"]
    end
    
    influxdb3 --> server
    influxdb3 --> engine
    server --> write
    server --> catalog
    write --> wal
    write --> cache
    server --> core
```

**Workspace Members Overview**

| Crate | Purpose | Key Components |
|-------|---------|----------------|
| `influxdb3` | Main binary and CLI | `main.rs` entry point [influxdb3/src/main.rs:1-6](), configuration |
| `influxdb3_server` | API layer | HTTP/gRPC endpoints, routing [influxdb3_server/Cargo.toml:1-87]() |
| `influxdb3_write` | Write path | `WriteBufferImpl`, data validation [influxdb3_write/Cargo.toml:1-74]() |
| `influxdb3_wal` | Durability | Write-ahead logging, replay [Cargo.toml:25]() |
| `influxdb3_catalog` | Metadata | Schema management, database definitions [Cargo.toml:8]() |
| `influxdb3_processing_engine` | Extensibility | Python plugin system, triggers [Cargo.toml:15]() |

Sources: [Cargo.toml:1-89](), [influxdb3/src/main.rs:1-6]()

## Development Workflow

### Building the Project

The workspace supports multiple build profiles optimized for different development scenarios. CI uses `quick-release` by default for PRs [.circleci/config.yml:145]().

```bash
# Development build (fast compile, unoptimized)
cargo build

# Quick release build (balanced for CI/PRs)
cargo build --profile quick-release

# Full release build (optimized for production)
cargo build --release
```

**Build Features**
The project uses conditional compilation for cloud providers and performance tuning:
- `aws`, `gcp`, `azure`: Object store backends [influxdb3/Cargo.toml:103-105]().
- `large-strings`: Optimization for string-heavy workloads [influxdb3/Cargo.toml:101]().
- `tokio_console`: Integration with `console-subscriber` for async debugging [influxdb3/Cargo.toml:110]().

Sources: [influxdb3/Cargo.toml:98-113](), [.circleci/config.yml:143-145]()

### Code Quality and Formatting

The project enforces strict code quality standards through automated tooling in CircleCI [.circleci/config.yml:168-185]():

```bash
# Format code
cargo fmt --all

# Run linting checks
cargo clippy --all-targets --workspace -- -D warnings

# Run all tests
cargo nextest run --workspace
```

Sources: [.circleci/config.yml:168-185]()

### Testing Strategy

The project uses `cargo-nextest` as the primary test runner. Tests are organized across unit tests in `src/`, integration tests in `tests/`, and specialized helper crates like `influxdb3_test_helpers` [Cargo.toml:23]().

**Test Categories**

| Test Type | Location | Purpose |
|-----------|----------|---------|
| Unit tests | Crate `src/` | Low-level logic validation |
| Integration tests | `influxdb3_server/tests/` | API and server behavior |
| End-to-end tests | `influxdb3/tests/` | Full system integration |
| Load tests | `influxdb3_load_generator` | Performance and stress testing [Cargo.toml:13]() |

Sources: [Cargo.toml:13-23](), [influxdb3_server/Cargo.toml:88-107]()

## Core Development Components

### Write Path Architecture

The write system follows a structured pipeline from Line Protocol ingestion to Parquet persistence:

```mermaid
graph TB
    subgraph "Write Pipeline [Code Entities]"
        lp["Line Protocol<br/>core/influxdb_line_protocol"]
        buffer["WriteBufferImpl<br/>influxdb3_write"]
        wal["WalObjectStore<br/>influxdb3_wal"]
        catalog["Catalog<br/>influxdb3_catalog"]
        persister["Persister<br/>influxdb3_write"]
    end
    
    lp --> buffer
    buffer --> wal
    buffer --> catalog
    buffer --> persister
    
    subgraph "Storage [Code Entities]"
        obj_store["ObjectStore<br/>object_store crate"]
        parquet["Parquet File<br/>core/parquet_file"]
    end
    
    wal --> obj_store
    persister --> parquet
    parquet --> obj_store
```

Sources: [influxdb3_write/Cargo.toml:1-41](), [influxdb3/Cargo.toml:53-54]()

### Query Processing Architecture

Query execution leverages Apache DataFusion with the `iox_query` abstraction layer:

```mermaid
graph LR
    subgraph "Query Flow [Code Entities]"
        input["SQL / InfluxQL"]
        executor["QueryExecutorImpl<br/>influxdb3_query_executor"]
        df["SessionContext<br/>datafusion crate"]
        iox["iox_query<br/>core/iox_query"]
        cache["ParquetCache<br/>influxdb3_cache"]
    end
    
    input --> executor
    executor --> df
    df --> iox
    iox --> cache
```

Sources: [Cargo.toml:17](), [Cargo.toml:48](), [influxdb3_server/Cargo.toml:22]()

### Dependency Management

The workspace defines shared dependencies in the root `Cargo.toml` to ensure version consistency [Cargo.toml:132-216]().

**Core Infrastructure Dependencies**

| Dependency | Version | Purpose |
|------------|---------|---------|
| `arrow` | 57.1.0 | Columnar data format [Cargo.toml:134]() |
| `datafusion` | 51.0.0 | Query engine [Cargo.toml:165]() |
| `tokio` | 1.43 | Async runtime [Cargo.toml:215]() |
| `object_store` | 0.12.4 | Cloud storage abstraction [Cargo.toml:193]() |
| `pyo3` | 0.27.2 | Python VM integration [Cargo.toml:206]() |

Sources: [Cargo.toml:132-216]()

## Development Best Practices

### Error Handling
The codebase uses `thiserror` for defining structured errors in library crates [influxdb3/Cargo.toml:82]() and `anyhow` for high-level application logic [Cargo.toml:133]().

### Async Programming
The project uses the Tokio runtime. CI configuration sets `CARGO_BUILD_JOBS` to 12 to manage resource constraints on large runners [.circleci/config.yml:165]().

### Memory Management
`jemalloc` is used as the default allocator on non-MSVC platforms to improve performance and provide memory profiling via `tikv-jemallocator` [influxdb3/Cargo.toml:94-96, 113]().

Sources: [influxdb3/Cargo.toml:94-113](), [.circleci/config.yml:165]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/packages/config.yaml](.circleci/packages/config.yaml)
- [.circleci/packages/influxdb3/control/post-install](.circleci/packages/influxdb3/control/post-install)
- [.circleci/packages/influxdb3/control/post-uninstall](.circleci/packages/influxdb3/control/post-uninstall)
- [.circleci/packages/influxdb3/control/pre-install](.circleci/packages/influxdb3/control/pre-install)
- [.circleci/packages/influxdb3/control/pre-uninstall](.circleci/packages/influxdb3/control/pre-uninstall)
- [.circleci/packages/influxdb3/fs/etc/influxdb3/.keepdir](.circleci/packages/influxdb3/fs/etc/influxdb3/.keepdir)
- [.circleci/packages/influxdb3/fs/lib/systemd/system/influxdb3-core.service](.circleci/packages/influxdb3/fs/lib/systemd/system/influxdb3-core.service)
- [.circleci/packages/influxdb3/fs/usr/lib/influxdb3/influxdb3-launcher](.circleci/packages/influxdb3/fs/usr/lib/influxdb3/influxdb3-launcher)
- [.circleci/packages/influxdb3/fs/usr/lib/influxdb3/sysv-init.sh](.circleci/packages/influxdb3/fs/usr/lib/influxdb3/sysv-init.sh)
- [.circleci/packages/influxdb3/fs/usr/share/influxdb3/influxdb3-core.conf](.circleci/packages/influxdb3/fs/usr/share/influxdb3/influxdb3-core.conf)
- [.circleci/packages/test_influxdb3-launcher.py](.circleci/packages/test_influxdb3-launcher.py)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [clippy.toml](clippy.toml)
- [influxdb3/Cargo.toml](influxdb3/Cargo.toml)
- [influxdb3/src/commands/serve/cli_params.rs](influxdb3/src/commands/serve/cli_params.rs)
- [influxdb3/src/help/influxdb3.txt](influxdb3/src/help/influxdb3.txt)
- [influxdb3/src/help/influxdb3_all.txt](influxdb3/src/help/influxdb3_all.txt)
- [influxdb3/src/help/serve.txt](influxdb3/src/help/serve.txt)
- [influxdb3/src/help/serve_all.txt](influxdb3/src/help/serve_all.txt)
- [influxdb3/src/lib.rs](influxdb3/src/lib.rs)
- [influxdb3/src/main.rs](influxdb3/src/main.rs)
- [influxdb3_clap_blocks/Cargo.toml](influxdb3_clap_blocks/Cargo.toml)
- [influxdb3_clap_blocks/src/lib.rs](influxdb3_clap_blocks/src/lib.rs)
- [influxdb3_clap_blocks/src/object_store.rs](influxdb3_clap_blocks/src/object_store.rs)
- [influxdb3_clap_blocks/src/plugins.rs](influxdb3_clap_blocks/src/plugins.rs)
- [influxdb3_clap_blocks/src/tokio.rs](influxdb3_clap_blocks/src/tokio.rs)
- [influxdb3_server/Cargo.toml](influxdb3_server/Cargo.toml)
- [influxdb3_write/Cargo.toml](influxdb3_write/Cargo.toml)

</details>



This page explains the InfluxDB 3 Core build system, focusing on Cargo workspace configuration, dependency management via `workspace-hack`, build profiles, and conditional compilation features.

## Workspace Structure

InfluxDB 3 Core is organized as a large Cargo workspace consisting of over 80 member crates. This structure separates high-level server logic from low-level core utilities.

```mermaid
graph TD
    subgraph "Top-Level Workspace"
        MAIN["influxdb3 (Binary)"]
        CLAP["influxdb3_clap_blocks"]
        SERVER["influxdb3_server"]
        WRITE["influxdb3_write"]
        CATALOG["influxdb3_catalog"]
    end

    subgraph "Core Utilities (./core/*)"
        IOX_QUERY["core/iox_query"]
        SCHEMA["core/schema"]
        AUTHZ["core/authz"]
        PARQUET["core/parquet_file"]
    end

    MAIN --> SERVER
    MAIN --> CLAP
    SERVER --> WRITE
    SERVER --> CATALOG
    WRITE --> IOX_QUERY
    WRITE --> SCHEMA
    CATALOG --> AUTHZ
    SERVER --> PARQUET
```
**Sources:** [Cargo.toml:1-89](), [influxdb3/Cargo.toml:19-54]()

The workspace uses Rust edition 2024 and resolver version 2 [Cargo.toml:92-129](). The versioning follows a `-nightly` suffix on the main branch to distinguish development builds from release branch artifacts [Cargo.toml:110-127]().

## Dependency Management

To ensure version consistency across the large number of crates, dependencies are managed primarily in the `[workspace.dependencies]` section of the root `Cargo.toml`.

### Key Dependencies and Versions
| Dependency | Version | Features / Notes |
| :--- | :--- | :--- |
| `arrow` | `57.1.0` | Columnar memory format [Cargo.toml:134]() |
| `datafusion` | `51.0.0` | Query execution engine [Cargo.toml:165]() |
| `object_store` | `0.12.4` | Cloud storage abstraction (`aws`, `azure`, `gcp`) [Cargo.toml:193]() |
| `pyo3` | `0.27.2` | Python VM integration [Cargo.toml:206]() |
| `tokio` | `1.43` | Async runtime [Cargo.toml:220]() |

**Sources:** [Cargo.toml:132-230]()

### Workspace-Hack and Deduplication
While the provided file list does not show the `workspace-hack` crate content directly, the workspace pattern in InfluxDB 3 typically utilizes a "hack" crate to ensure that common dependencies (like `syn` or `quote`) are compiled with a unified set of features, preventing multiple recompilations of the same crate during a full workspace build.

## Build Profiles

The system defines several profiles to balance compilation speed and runtime performance.

| Profile | Inheritance | Key Optimizations | Use Case |
| :--- | :--- | :--- | :--- |
| `release` | N/A | `lto = "fat"`, `codegen-units = 1` | Production artifacts |
| `quick-release` | `release` | `lto = false`, `codegen-units = 16`, `incremental = true` | Fast CI/CD and dev testing |
| `bench` | `release` | `debug = true` | Performance benchmarking |
| `quick-bench` | `quick-release`| `debug = 1` | Fast profiling |

**Sources:** [Cargo.toml:232-258]()

## Conditional Compilation Features

The primary binary `influxdb3` and its supporting crates use feature flags to include or exclude heavy dependencies like cloud SDKs or debugging tools.

### Storage Features
- `aws`: Enables S3 support via `influxdb3_clap_blocks/aws` [influxdb3/Cargo.toml:105]().
- `gcp`: Enables Google Cloud Storage support [influxdb3/Cargo.toml:104]().
- `azure`: Enables Azure Blob Storage support [influxdb3/Cargo.toml:103]().

### Performance and Debugging
- `large-strings`: Propagates to `influxdb3_server`, `influxdb3_write`, and `influxdb3_wal` to enable support for string values exceeding standard limits [influxdb3/Cargo.toml:101]().
- `tokio_console`: Enables the `console-subscriber` for real-time async runtime profiling [influxdb3/Cargo.toml:110]().
- `jemalloc_replacing_malloc`: Configures `tikv-jemallocator` as the global memory allocator for Linux/macOS [influxdb3/Cargo.toml:113]().

**Sources:** [influxdb3/Cargo.toml:98-118](), [influxdb3_server/Cargo.toml:8-9]()

## Configuration via `influxdb3_clap_blocks`

The `influxdb3_clap_blocks` crate provides a unified way to define CLI arguments and environment variables across different commands (e.g., `serve`, `write`, `query`).

### Object Store Configuration
The `object_store.rs` module handles the complex logic of parsing cloud credentials and initializing the `DynObjectStore`.

```mermaid
sequenceDiagram
    participant CLI as Clap CLI
    participant CB as influxdb3_clap_blocks::object_store
    participant OS as object_store Crate
    
    CLI->>CB: Parse --object-store s3
    CB->>CB: Check for AWS_ACCESS_KEY_ID
    CB->>OS: AmazonS3Builder::new()
    OS-->>CB: Arc<DynObjectStore>
    CB-->>CLI: Configured Store
```

**Sources:** [influxdb3_clap_blocks/src/object_store.rs:1-85](), [influxdb3/src/help/serve.txt:54-68]()

### Sensitive Parameter Redaction
To prevent leaking credentials in logs or telemetry, `capture_cli_params` redacts sensitive fields like `aws-secret-access-key` or `tls-key` using the `SENSITIVE_PARAMS` list [influxdb3/src/commands/serve/cli_params.rs:6-23]().

**Sources:** [influxdb3/src/commands/serve/cli_params.rs:131-150]()

## Code Quality Enforcement

The build system denies several categories of lints to maintain code health:
- **Clippy**: Denies `disallowed_methods`, `clone_on_ref_ptr`, and `todo` [Cargo.toml:207-215]().
- **Rustdoc**: Denies `broken_intra_doc_links` and `bare_urls` [influxdb3/src/lib.rs:3-11]().
- **Runtime**: Denies `clippy::future_not_send` to ensure async safety [influxdb3/src/lib.rs:10]().

**Sources:** [Cargo.toml:197-230](), [influxdb3/src/lib.rs:1-12]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/scripts/docker_build_release.bash](.circleci/scripts/docker_build_release.bash)
- [.circleci/scripts/fetch-python-standalone.bash](.circleci/scripts/fetch-python-standalone.bash)
- [.circleci/scripts/publish.bash](.circleci/scripts/publish.bash)
- [.circleci/scripts/validate](.circleci/scripts/validate)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.dockerignore](Dockerfile.dockerignore)
- [README_processing_engine.md](README_processing_engine.md)
- [RELEASE.md](RELEASE.md)
- [docker/Dockerfile.ci](docker/Dockerfile.ci)
- [docker/Dockerfile.ci.dockerignore](docker/Dockerfile.ci.dockerignore)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [influxdb3_processing_engine/src/environment.rs](influxdb3_processing_engine/src/environment.rs)
- [influxdb3_processing_engine/src/virtualenv.rs](influxdb3_processing_engine/src/virtualenv.rs)
- [install_influxdb.sh](install_influxdb.sh)
- [rust-toolchain.toml](rust-toolchain.toml)
- [rustfmt.toml](rustfmt.toml)

</details>



This document covers the automated build, test, packaging, and deployment system for InfluxDB 3 Core. The CI/CD pipeline handles cross-platform compilation, multi-format packaging, cryptographic signing, and distribution across multiple channels including container registries and package repositories.

For information about the build system configuration and Cargo workspace setup, see [Build System](). For testing framework details, see [Testing Framework]().

## Pipeline Overview

The CI/CD system is built on CircleCI and consists of three main workflows that respond to different triggers:

```mermaid
graph TB
    subgraph "Triggers"
        PUSH["Git Push (Any Branch)"]
        MAIN["Push to Main Branch"]
        TAG["Git Tag (Release)"]
    end
    
    subgraph "Workflows"
        CI["ci workflow<br/>Code quality & testing"]
        SNAPSHOT["snapshot workflow<br/>Automated snapshots"]
        RELEASE["release workflow<br/>Official releases"]
    end
    
    subgraph "Outputs"
        ARTIFACTS["Build Artifacts"]
        PACKAGES["Signed Packages<br/>DEB, RPM, TAR.GZ"]
        DOCKER["Docker Images<br/>quay.io/influxdb/influxdb3"]
        S3_SNAP["S3: snapshots/"]
        S3_REL["S3: releases/"]
    end
    
    PUSH --> CI
    MAIN --> CI
    MAIN --> SNAPSHOT
    TAG --> CI
    TAG --> RELEASE
    
    CI --> ARTIFACTS
    SNAPSHOT --> PACKAGES
    SNAPSHOT --> S3_SNAP
    RELEASE --> PACKAGES
    RELEASE --> S3_REL
    CI --> DOCKER
```

**Pipeline Architecture**
- **ci workflow**: Runs on every push/PR with code quality checks, testing, and development builds [.circleci/config.yml:5-7]().
- **snapshot workflow**: Creates automated snapshot builds from main branch [.circleci/config.yml:9-10]().
- **release workflow**: Handles official tagged releases with full packaging and distribution [.circleci/config.yml:77-96]().

Sources: [.circleci/config.yml:1-121]()

## Core Jobs and Stages

### Code Quality and Validation

The pipeline begins with comprehensive code quality checks that run in parallel:

| Job | Purpose | Runtime Environment |
|-----|---------|-------------------|
| `fmt` | Rust code formatting validation | `quay.io/influxdb/rust:ci` |
| `lint` | Clippy linting and YAML validation | `quay.io/influxdb/rust:ci` |
| `inclusivity` | Language inclusivity checking | `cimg/go:1.23` |
| `cargo-audit` | Security vulnerability scanning | `quay.io/influxdb/rust:ci` |
| `doc` | Documentation generation | `quay.io/influxdb/rust:ci` (large) |

```mermaid
graph LR
    subgraph "Code Quality Stage"
        FMT["fmt<br/>cargo fmt --check"]
        LINT["lint<br/>cargo clippy + yamllint"]
        INCL["inclusivity<br/>language-checker"]
        AUDIT["cargo-audit<br/>cargo deny check"]
        DOC["doc<br/>cargo doc"]
    end
    
    subgraph "Quality Gates"
        FMT --> PASS["All Quality Checks Pass"]
        LINT --> PASS
        INCL --> PASS
        AUDIT --> PASS
        DOC --> PASS
    end
    
    PASS --> BUILD["Proceed to Build Stage"]
```

Sources: [.circleci/config.yml:168-185](), [rust-toolchain.toml:1-4]()

### Python Environment Setup

The `fetch-python` job downloads and caches Python Build Standalone (PBS) distributions for cross-compilation. This is critical because InfluxDB 3 embeds a Python VM via `pyo3` [.circleci/scripts/fetch-python-standalone.bash:28-32]().

```mermaid
graph TB
    subgraph "Python Fetch Process"
        CACHE_CHECK["Check Cache<br/>python-artifacts-${PBS_VERSION}-${PBS_DATE}"]
        DOWNLOAD["Download PBS<br/>fetch-python-standalone.bash"]
        EXTRACT["Extract for Targets<br/>x86_64, aarch64, darwin, windows"]
        STORE["Store Artifacts<br/>persist_to_workspace"]
    end
    
    CACHE_CHECK -->|Cache Miss| DOWNLOAD
    CACHE_CHECK -->|Cache Hit| EXTRACT
    DOWNLOAD --> EXTRACT
    EXTRACT --> STORE
    
    subgraph "Target Outputs"
        AMD64["x86_64-unknown-linux-gnu"]
        ARM64["aarch64-unknown-linux-gnu"] 
        DARWIN["aarch64-apple-darwin"]
        WINDOWS["x86_64-pc-windows-msvc"]
    end
    
    STORE --> AMD64
    STORE --> ARM64
    STORE --> DARWIN
    STORE --> WINDOWS
```

**Python Build Standalone Configuration**
- **Version**: `3.13.12` (configurable via `PBS_VERSION` parameter) [.circleci/config.yml:150-152]().
- **Date**: `20260211` (configurable via `PBS_DATE` parameter) [.circleci/config.yml:147-149]().
- **Config Generation**: The script generates `pyo3_config_file.txt` to point `pyo3` to the standalone headers and libraries during the Rust build [.circleci/scripts/fetch-python-standalone.bash:113-142]().

Sources: [.circleci/scripts/fetch-python-standalone.bash:1-183](), [.circleci/config.yml:146-153]()

### Build Matrix and Cross-Compilation

The pipeline supports cross-compilation across four target platforms. Official builds use `python-build-standalone` to ensure a consistent runtime environment [README_processing_engine.md:48-54]().

```mermaid
graph TB
    subgraph "Build Targets"
        LINUX_AMD["x86_64-unknown-linux-gnu<br/>Linux AMD64"]
        LINUX_ARM["aarch64-unknown-linux-gnu<br/>Linux ARM64"]
        DARWIN["aarch64-apple-darwin<br/>macOS ARM64"]
        WINDOWS["x86_64-pc-windows-msvc<br/>Windows AMD64"]
    end
    
    subgraph "Build Profiles"
        DEV["build-dev<br/>Debug profile"]
        RELEASE["build-release<br/>Release profile"]
    end
    
    subgraph "Build Environment"
        PYO3_CFG["PYO3_CONFIG_FILE<br/>Points to standalone python"]
        CARGO_ENV["Cargo Configuration<br/>CARGO_BUILD_JOBS=12"]
        PATCHELF["patchelf<br/>Sets RPATH for libpython"]
    end
    
    DEV --> LINUX_AMD
    DEV --> LINUX_ARM
    DEV --> DARWIN
    DEV --> WINDOWS
    
    RELEASE --> LINUX_AMD
    RELEASE --> LINUX_ARM
    RELEASE --> DARWIN
    RELEASE --> WINDOWS
    
    PYO3_CFG --> RELEASE
    CARGO_ENV --> RELEASE
    PATCHELF --> LINUX_AMD
```

**Post-Processing Steps**
- **RPATH Adjustment**: On Linux, `patchelf` is used to set the relative search path for `libpython`: `$ORIGIN/python/lib:$ORIGIN/../lib/influxdb3/python/lib` [Dockerfile:59-59](), [README_processing_engine.md:127-128]().
- **macOS Code Signing**: macOS binaries are processed using `rcodesign` after build [README_processing_engine.md:72-86]().
- **Windows DLLs**: Required DLLs from the standalone Python distribution are bundled alongside the executable [README_processing_engine.md:134-135]().

Sources: [Dockerfile:50-61](), [README_processing_engine.md:97-135](), [.circleci/config.yml:155-166]()

## Testing Integration

The `test` job integrates with the testing framework using `cargo nextest`. It requires a correctly initialized Python environment to run tests that exercise the processing engine.

```mermaid
graph LR
    subgraph "Test Execution"
        VENV["initialize_venv<br/>Sets VIRTUAL_ENV"]
        LDPATH["LD_LIBRARY_PATH Setup<br/>Python shared library"]
        NEXTEST["cargo nextest run<br/>--workspace"]
    end
    
    subgraph "Code Entities"
        ENV_MGR["PythonEnvironmentManager<br/>UVManager / PipManager"]
        INIT_PYO3["init_pyo3()<br/>Initializes Python VM"]
    end
    
    VENV --> LDPATH
    LDPATH --> NEXTEST
    ENV_MGR --> VENV
    INIT_PYO3 --> NEXTEST
```

**Test Environment**
- **Resource Class**: Uses `2xlarge` (16 CPUs) with `CARGO_BUILD_JOBS` restricted to 12 to manage memory overhead [.circleci/config.yml:163-165]().
- **Python Discovery**: The `find_python_install` function in `influxdb3_processing_engine` searches for the PBS artifacts provided by the CI workspace [influxdb3_processing_engine/src/virtualenv.rs:22-58]().

Sources: [influxdb3_processing_engine/src/virtualenv.rs:113-185](), [influxdb3_processing_engine/src/environment.rs:55-92]()

## Packaging and Distribution

### Package Creation and Validation

Official builds are packaged into multiple formats. The `install_influxdb.sh` script provides a user-friendly way to download these artifacts [install_influxdb.sh:111-117]().

```mermaid
graph TB
    subgraph "Package Formats"
        DEB["Debian Packages<br/>.deb"]
        RPM["Red Hat Packages<br/>.rpm"] 
        TAR["Tar Archives<br/>.tar.gz"]
        ZIP["Windows Archives<br/>.zip"]
    end
    
    subgraph "Code Entities"
        INSTALL_SH["install_influxdb.sh<br/>Automatic Installer"]
        ENTRYPOINT["entrypoint.sh<br/>Docker Entrypoint"]
    end
    
    DEB --> INSTALL_SH
    RPM --> INSTALL_SH
    TAR --> INSTALL_SH
    ZIP --> INSTALL_SH
    ENTRYPOINT --> DOCKER["Docker Image"]
```

**Validation**
- **Architecture Check**: The installer script detects the host architecture (`uname -m`) to pull the correct binary [install_influxdb.sh:160-165]().
- **Checksum Verification**: Downloads `.sha256` files and verifies them before extraction [install_influxdb.sh:114-115]().

Sources: [install_influxdb.sh:1-134](), [Dockerfile:64-100]()

### Container Pipeline

InfluxDB 3 uses a multi-stage Docker build process. The CI pipeline produces images for both `amd64` and `arm64`.

**Docker Image Features**
- **Base Image**: `debian:bookworm-slim` [Dockerfile:64]().
- **Python Bundling**: The standalone Python runtime is copied into `/usr/lib/influxdb3/python` [Dockerfile:75-77]().
- **Entrypoint**: Uses `entrypoint.sh` which supports environment variable substitution in arguments [docker/entrypoint.sh:1-11]().

Sources: [Dockerfile:1-100](), [docker/Dockerfile.ci:1-74]()

## Release Channels

### Distribution Strategy

The pipeline supports official releases and automated snapshots.

| Channel | Trigger | Destination |
|-----|-----|-----|
| **Snapshots** | Push to `main` | `s3://dl.influxdata.com/influxdb/snapshots/` |
| **Official Releases** | Git Tag (`vX.Y.Z`) | `s3://dl.influxdata.com/influxdb/releases/` |

**Release Tag Pattern**
- Official tags must conform to specific semver regex: `/^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9]+(\.(alpha|beta|rc)\.[0-9]+(\.[0-9]+)?)?)?$/` [.circleci/config.yml:96-96]().
- Release process involves updating `Cargo.toml` versions and cherry-picking commits to release branches (e.g., `3.5`) [RELEASE.md:7-37]().

Sources: [.circleci/config.yml:77-108](), [RELEASE.md:1-100]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [influxdb3/src/commands/create/token.rs](influxdb3/src/commands/create/token.rs)
- [influxdb3/src/commands/delete.rs](influxdb3/src/commands/delete.rs)
- [influxdb3/src/commands/plugin_test/wal.rs](influxdb3/src/commands/plugin_test/wal.rs)
- [influxdb3/src/commands/show.rs](influxdb3/src/commands/show.rs)
- [influxdb3/src/commands/show/system.rs](influxdb3/src/commands/show/system.rs)
- [influxdb3/tests/server/auth.rs](influxdb3/tests/server/auth.rs)
- [influxdb3/tests/server/client.rs](influxdb3/tests/server/client.rs)
- [influxdb3/tests/server/configure.rs](influxdb3/tests/server/configure.rs)
- [influxdb3/tests/server/flight.rs](influxdb3/tests/server/flight.rs)
- [influxdb3/tests/server/query.rs](influxdb3/tests/server/query.rs)
- [influxdb3/tests/server/system_tables.rs](influxdb3/tests/server/system_tables.rs)
- [influxdb3_load_generator/Cargo.toml](influxdb3_load_generator/Cargo.toml)
- [influxdb3_load_generator/src/commands/common.rs](influxdb3_load_generator/src/commands/common.rs)
- [influxdb3_load_generator/src/commands/full.rs](influxdb3_load_generator/src/commands/full.rs)
- [influxdb3_load_generator/src/commands/query.rs](influxdb3_load_generator/src/commands/query.rs)
- [influxdb3_load_generator/src/commands/write.rs](influxdb3_load_generator/src/commands/write.rs)
- [influxdb3_load_generator/src/commands/write_fixed.rs](influxdb3_load_generator/src/commands/write_fixed.rs)
- [influxdb3_load_generator/src/lib.rs](influxdb3_load_generator/src/lib.rs)
- [influxdb3_load_generator/src/line_protocol_generator.rs](influxdb3_load_generator/src/line_protocol_generator.rs)
- [influxdb3_load_generator/src/main.rs](influxdb3_load_generator/src/main.rs)
- [influxdb3_load_generator/src/query_generator.rs](influxdb3_load_generator/src/query_generator.rs)
- [influxdb3_load_generator/src/report.rs](influxdb3_load_generator/src/report.rs)
- [influxdb3_load_generator/src/specification.rs](influxdb3_load_generator/src/specification.rs)
- [influxdb3_load_generator/src/specs/example.rs](influxdb3_load_generator/src/specs/example.rs)
- [influxdb3_load_generator/src/specs/mod.rs](influxdb3_load_generator/src/specs/mod.rs)
- [influxdb3_load_generator/src/specs/one_mil.rs](influxdb3_load_generator/src/specs/one_mil.rs)

</details>



## Purpose and Scope

This document covers the testing framework used in InfluxDB 3 Core, including test organization, execution tools, end-to-end (E2E) server validation, CLI testing, and the performance load generator. The framework ensures code quality through a combination of unit tests, integration tests, and full system simulations across multiple protocols (HTTP, gRPC/FlightSQL).

## Test Organization and Structure

The InfluxDB 3 testing framework is organized around Rust's workspace structure, with tests distributed across individual crates and centralized end-to-end tests.

### Test Types and Location

```mermaid
graph TB
    subgraph "Workspace Root"
        ROOT["influxdb3 workspace"]
        
        subgraph "Unit & Crate Integration"
            UNIT_SERVER["influxdb3_server/src/"]
            UNIT_HELPERS["influxdb3_test_helpers/src/"]
        end
        
        subgraph "End-to-End Tests"
            E2E_SERVER["influxdb3/tests/server/"]
            E2E_SCENARIOS["- query.rs<br/>- flight.rs<br/>- auth.rs<br/>- system_tables.rs"]
        end
        
        subgraph "Performance & Load"
            LOAD_GEN["influxdb3_load_generator/src/"]
            LOAD_CMDS["- write.rs<br/>- query.rs<br/>- full.rs"]
        end
    end
    
    subgraph "Test Execution Engine"
        NEXTEST["cargo-nextest<br/>- parallel execution<br/>- advanced filtering"]
    end
    
    ROOT --> UNIT_SERVER
    ROOT --> UNIT_HELPERS
    ROOT --> E2E_SERVER
    ROOT --> LOAD_GEN
    
    NEXTEST --> ROOT
```

**Sources:** [influxdb3/tests/server/query.rs:1-15](), [influxdb3_load_generator/src/main.rs:65-78]()

## End-to-End Server Tests

The core of the system validation resides in `influxdb3/tests/server/`. These tests utilize a `TestServer` abstraction to spawn isolated instances of the InfluxDB 3 engine.

### TestServer Abstraction
The `TestServer` (defined in the `server` module of the test suite) provides a high-level API for orchestrating server state:
*   **Spawn**: `TestServer::spawn().await` initializes a server with a random port and isolated data directory [influxdb3/tests/server/query.rs:16]().
*   **Write LP**: `write_lp_to_db` allows injecting Line Protocol directly into a target database for setup [influxdb3/tests/server/query.rs:19-27]().
*   **Client Provisioning**: Methods like `http_client()` [influxdb3/tests/server/query.rs:96]() and `flight_sql_client()` [influxdb3/tests/server/flight.rs:25]() return pre-configured clients pointing to the test instance.

### Key Test Scenarios

| Test File | Coverage | Key Code Entities |
|-----------|----------|-------------------|
| `query.rs` | V3 API SQL and InfluxQL query endpoints | `api_v3_query_sql`, `api_v3_query_influxql` |
| `flight.rs` | Arrow FlightSQL protocol and metadata | `flight`, `test_percentage_table_flight` |
| `auth.rs` | Token-based authentication (Bearer/Basic) | `auth_http`, `auth_grpc`, `http_write_basic_auth` |
| `configure.rs` | Dynamic cache and system configuration | `api_v3_configure_distinct_cache_create` |
| `system_tables.rs` | Observability via `system.*` virtual tables | `queries_table`, `last_caches_table` |

**Sources:** [influxdb3/tests/server/query.rs:15-16](), [influxdb3/tests/server/flight.rs:11-25](), [influxdb3/tests/server/auth.rs:12-14](), [influxdb3/tests/server/system_tables.rs:8-10]()

### Data Flow in E2E Tests

```mermaid
sequenceDiagram
    participant T as Test Function
    participant S as TestServer
    participant C as InfluxDB Client
    participant E as Query Engine
    
    T->>S: spawn()
    S-->>T: Server Instance (Port/Addr)
    T->>S: write_lp_to_db("foo", "cpu usage=0.9")
    T->>C: flight_sql_client("foo")
    T->>C: query("SELECT * FROM cpu")
    C->>S: gRPC Flight/SQL Request
    S->>E: Execute Plan
    E-->>S: RecordBatches
    S-->>C: Flight Stream
    C-->>T: batches
    T->>T: assert_batches_sorted_eq!()
```

**Sources:** [influxdb3/tests/server/flight.rs:12-47](), [influxdb3/tests/server/query.rs:15-61]()

## CLI and Command Testing

The framework includes tests for the `influxdb3` CLI tool, specifically covering administrative actions like token management and system inspection.

*   **Token Management**: Tests in `influxdb3/src/commands/create/token.rs` validate the creation of admin tokens, including "offline" mode which generates hashes without a running server [influxdb3/src/commands/create/token.rs:44-50]().
*   **System Inspection**: Commands like `show system` are tested to ensure they correctly query the `information_schema` and `system` tables via SQL [influxdb3/src/commands/show/system.rs:109-141]().
*   **Deletion Logic**: Subcommands for deleting databases, tables, and caches are validated for correct parameter parsing and confirmation prompt handling [influxdb3/src/commands/delete.rs:87-103]().

**Sources:** [influxdb3/src/commands/create/token.rs:48-50](), [influxdb3/src/commands/show/system.rs:109-135](), [influxdb3/src/commands/delete.rs:17-85]()

## Load Generator (`influxdb3_load_generator`)

For performance and stress testing, the `influxdb3_load_generator` crate provides a standalone binary to drive high-volume workloads.

### Architecture

The load generator is built around a subcommand architecture [influxdb3_load_generator/src/main.rs:65-78]():
1.  **Write**: Generates Line Protocol based on a `DataSpec` and sends it to the server [influxdb3_load_generator/src/commands/write.rs:140-154]().
2.  **Query**: Executes SQL queries based on a `QuerierSpec`.
3.  **Full**: Runs both write and query loads simultaneously [influxdb3_load_generator/src/main.rs:108-113]().

### Key Components

| Struct/Module | Role |
|---------------|------|
| `GeneratorRunner` | Manages the lifecycle of a single worker thread [influxdb3_load_generator/src/commands/write.rs:191-197](). |
| `DataSpec` | JSON-based specification for generating realistic time-series data [influxdb3_load_generator/src/commands/write.rs:141](). |
| `WriteReporter` | Collects metrics (latency, throughput) and writes them to CSV [influxdb3_load_generator/src/commands/write.rs:114-129](). |
| `SystemStatsReporter` | Optionally records local system resource usage during the test [influxdb3_load_generator/src/commands/write.rs:132-135](). |

### Execution Flow

```mermaid
graph LR
    subgraph "Load Generator Process"
        MAIN["main.rs"]
        CONFIG["LoadConfig"]
        RUNNER["GeneratorRunner<br/>(N Workers)"]
        REPORTER["WriteReporter"]
    end
    
    subgraph "External"
        SRV["InfluxDB 3 Server"]
        CSV["results/*.csv"]
    end
    
    MAIN --> CONFIG
    CONFIG --> RUNNER
    RUNNER -->|HTTP Write| SRV
    RUNNER -->|Metrics| REPORTER
    REPORTER --> CSV
```

**Sources:** [influxdb3_load_generator/src/main.rs:80-118](), [influxdb3_load_generator/src/commands/write.rs:186-212](), [influxdb3_load_generator/src/commands/common.rs:131-149]()

## Testing Tools and Utilities

### `influxdb3_test_helpers`
A shared crate providing common assertions and setup logic used across the workspace. It includes macros like `assert_contains!` [influxdb3/tests/server/query.rs:191]() and Arrow-specific helpers like `assert_batches_sorted_eq!` [influxdb3/tests/server/flight.rs:35]().

### Logging and Tracing
Tests utilize the `test-log` crate to capture server output. Developers can enable verbose logging for a specific test by setting environment variables:
```bash
RUST_LOG=debug cargo nextest run --test server query
```
**Sources:** [influxdb3/tests/server/flight.rs:11](), [influxdb3/tests/server/configure.rs:1-5]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/yamllint.yml](.circleci/yamllint.yml)
- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/developer_experience.md](.github/ISSUE_TEMPLATE/developer_experience.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/semantic.yml](.github/workflows/semantic.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides comprehensive guidelines for contributing to InfluxDB 3 Core, including issue submission, code contribution workflows, testing requirements, and build procedures. It covers the technical requirements and processes that external contributors must follow when working on the codebase.

For information about the CI/CD pipeline and automated build processes, see [6.2 CI/CD Pipeline](). For details about the testing framework and test organization, see [6.3 Testing Framework]().

## Legal Requirements

Before contributing code or documentation, contributors must sign InfluxData's Individual Contributor License Agreement (CLA). This legal requirement applies to all code and documentation contributions, though anyone with a GitHub account can file issues without signing the CLA.

**Sources:** [CONTRIBUTING.md:7-9]()

## Issue Submission Process

The issue submission process follows structured templates and guidelines to ensure maintainers receive sufficient information for triage and resolution.

### Issue Types and Templates

```mermaid
graph TB
    subgraph "Issue_Creation_Flow"
        CONTRIBUTOR["External Contributor"]
        SEARCH["Search Existing Issues"]
        TEMPLATES["GitHub Issue Templates"]
        
        subgraph "Issue_Types"
            BUG_REPORT["bug_report.md"]
            FEATURE_REQUEST["feature_request.md"]
            DEV_EXP["developer_experience.md"]
        end
        
        TRIAGE["Maintainer Triage"]
        COMMUNITY_LABELS["Community Labels"]
        
        subgraph "Community_Contribution_Labels"
            GOOD_FIRST["good-first-issue"]
            HELP_WANTED["help-wanted"]
        end
    end
    
    CONTRIBUTOR --> SEARCH
    SEARCH --> TEMPLATES
    TEMPLATES --> BUG_REPORT
    TEMPLATES --> FEATURE_REQUEST
    TEMPLATES --> DEV_EXP
    BUG_REPORT --> TRIAGE
    FEATURE_REQUEST --> TRIAGE
    DEV_EXP --> TRIAGE
    TRIAGE --> COMMUNITY_LABELS
    COMMUNITY_LABELS --> GOOD_FIRST
    COMMUNITY_LABELS --> HELP_WANTED
```

**Issue Submission Guidelines:**

| Requirement | Description |
|-------------|-------------|
| Search First | Check existing and closed issues before creating new ones. |
| Use Templates | Fill out `bug_report.md`, `feature_request.md`, or `developer_experience.md` completely. |
| Provide Context | Include environment details (`uname -srm`), reproduction steps, and logs (`RUST_BACKTRACE=full`). |
| Avoid Noise | Use GitHub emoji reactions instead of "+1" or "me too" comments. |

**Sources:** [CONTRIBUTING.md:11-33](), [.github/ISSUE_TEMPLATE/bug_report.md:1-51](), [.github/ISSUE_TEMPLATE/feature_request.md:1-32](), [.github/ISSUE_TEMPLATE/developer_experience.md:1-100]()

## Code Contribution Workflow

The code contribution process enforces specific technical standards and follows a structured review workflow, including semantic versioning and commit message checks.

### Contribution Process Flow

```mermaid
graph TB
    subgraph "Pre-Contribution"
        DISCUSSION["Discuss Significant Changes"]
        FORK["Fork Repository"]
        BRANCH["Create Feature Branch"]
    end
    
    subgraph "Development"
        CODE["Write Code"]
        
        subgraph "Code_Standards"
            RUSTFMT["cargo fmt --all"]
            CLIPPY["cargo clippy --all-targets --workspace"]
            NEXTEST["cargo nextest run --workspace"]
        end
        
        COMMITS["Conventional Commits"]
    end
    
    subgraph "Pull_Request"
        CREATE_PR["PULL_REQUEST_TEMPLATE.md"]
        CI_CHECKS["semantic.yml Workflow"]
        
        subgraph "CI_Pipeline_Validation"
            FMT_CHECK["Format Check"]
            LINT_CHECK["Clippy Linting"]
            TEST_CHECK["Test Execution"]
            SEMANTIC_CHECK["Semantic PR Check"]
        end
        
        REVIEW["Maintainer Review"]
        MERGE["Merge"]
    end
    
    DISCUSSION --> FORK
    FORK --> BRANCH
    BRANCH --> CODE
    CODE --> RUSTFMT
    CODE --> CLIPPY
    CODE --> NEXTEST
    RUSTFMT --> COMMITS
    CLIPPY --> COMMITS
    NEXTEST --> COMMITS
    COMMITS --> CREATE_PR
    CREATE_PR --> CI_CHECKS
    CI_CHECKS --> FMT_CHECK
    CI_CHECKS --> LINT_CHECK
    CI_CHECKS --> TEST_CHECK
    CI_CHECKS --> SEMANTIC_CHECK
    FMT_CHECK --> REVIEW
    LINT_CHECK --> REVIEW
    TEST_CHECK --> REVIEW
    SEMANTIC_CHECK --> REVIEW
    REVIEW --> MERGE
```

### Significant Change Requirements

Changes requiring upfront discussion include:

| Change Type | Examples |
|-------------|----------|
| New Features | InfluxDB 3 feature additions. |
| Architecture Changes | Significant refactors moving code between modules/crates. |
| Performance Changes | Concurrency patterns or use of `unsafe` code. |
| Breaking Changes | API-breaking changes or changes requiring data migration. |
| Data Integrity | Any changes risking durability or correctness of data. |

**Sources:** [CONTRIBUTING.md:51-66](), [.github/PULL_REQUEST_TEMPLATE.md:1-7](), [.github/workflows/semantic.yml:1-11]()

## Code Standards and Quality

InfluxDB 3 Core enforces strict code quality standards using automated tooling and specific configuration files like `.editorconfig`.

### Code Quality Enforcement

```mermaid
graph LR
    subgraph "Local_Development"
        RUSTFMT_LOCAL["rustfmt"]
        CLIPPY_LOCAL["clippy"]
        EDITOR_CONFIG[".editorconfig"]
    end
    
    subgraph "CI_Enforcement"
        FMT_CI["fmt job"]
        LINT_CI["lint job"]
        YAML_LINT["yamllint.yml"]
    end
    
    subgraph "Quality_Standards"
        RUST_API_GUIDELINES["Rust API Guidelines"]
        CONVENTIONAL_COMMITS["Conventional Commits"]
        SEMANTIC_PR["Semantic PR Titles"]
    end
    
    RUSTFMT_LOCAL --> FMT_CI
    CLIPPY_LOCAL --> LINT_CI
    EDITOR_CONFIG --> FMT_CI
    
    FMT_CI --> RUST_API_GUIDELINES
    LINT_CI --> RUST_API_GUIDELINES
    YAML_LINT --> RUST_API_GUIDELINES
    
    RUST_API_GUIDELINES --> CONVENTIONAL_COMMITS
    CONVENTIONAL_COMMITS --> SEMANTIC_PR
```

### Required Tool Commands and Configs

| Tool | Command / Config | Purpose |
|------|-----------------|---------|
| `rustfmt` | `cargo fmt --all` | Code formatting. |
| `clippy` | `cargo clippy --all-targets --workspace` | Linting and best practices. |
| `.editorconfig` | `indent_size = 4` | Standardizes indentation for `.rs`, `.toml`, `.sh`. |
| `yamllint` | `.circleci/yamllint.yml` | Validates CircleCI configuration files. |
| Semantic Check | `semantic.yml` | Ensures PR titles follow Conventional Commits. |

**Sources:** [CONTRIBUTING.md:37-40](), [CONTRIBUTING.md:77-82](), [.editorconfig:1-14](), [.circleci/yamllint.yml:1-4](), [.github/workflows/semantic.yml:1-11]()

## Testing Infrastructure

The project uses `cargo-nextest` as the primary test runner with extensive logging and debugging capabilities.

### Testing Architecture

```mermaid
graph TB
    subgraph "Test_Framework"
        NEXTEST["cargo-nextest"]
        TEST_LOG_CRATE["test-log crate"]
        ENV_FILTER["EnvFilter"]
    end
    
    subgraph "Test_Categories"
        UNIT_TESTS["Unit Tests"]
        INTEGRATION_TESTS["Integration Tests"]
        E2E_TESTS["End-to-End Tests"]
    end
    
    subgraph "E2E_Test_Infrastructure"
        SERVER_SPAWN["Test Server Spawn"]
        CLIENT_LIB["Client Library Tests"]
        API_TESTS["API Request Tests"]
    end
    
    subgraph "Logging_Configuration"
        RUST_LOG["RUST_LOG"]
        RUST_LOG_SPAN["RUST_LOG_SPAN_EVENTS"]
        TEST_LOG_VAR["TEST_LOG"]
    end
    
    NEXTEST --> UNIT_TESTS
    NEXTEST --> INTEGRATION_TESTS
    NEXTEST --> E2E_TESTS
    
    E2E_TESTS --> SERVER_SPAWN
    E2E_TESTS --> CLIENT_LIB
    E2E_TESTS --> API_TESTS
    
    TEST_LOG_CRATE --> TEST_LOG_VAR
    ENV_FILTER --> RUST_LOG
    ENV_FILTER --> RUST_LOG_SPAN
```

### Test Execution Commands

| Test Type | Command | Location |
|-----------|---------|----------|
| All Tests | `cargo nextest run --workspace` | Workspace root |
| E2E Tests | `cargo nextest run -p influxdb3 --nocapture` | `influxdb3/tests/` |
| With Logging | `TEST_LOG= RUST_LOG=info RUST_LOG_SPAN_EVENTS=full cargo nextest run --workspace --nocapture` | Any location |

**Sources:** [CONTRIBUTING.md:94-142]()

## Build System and Dependencies

The build system supports multiple profiles and requires specific system dependencies for successful compilation.

### Build Dependencies and Profiles

```mermaid
graph TB
    subgraph "System_Dependencies"
        RUST_TOOLCHAIN["Rust Toolchain (rustup)"]
        PYTHON3["Python 3 Installation"]
        PROTOC["Protocol Buffers Compiler"]
    end
    
    subgraph "Build_Profiles"
        DEFAULT["default (debug)"]
        RELEASE["release"]
        QUICK_RELEASE["quick-release"]
        QUICK_BENCH["quick-bench"]
    end
    
    subgraph "Profile_Characteristics"
        FAST_BUILD["Fast Build Time"]
        SMALL_BINARY["Small Binary Size"]
        RUNTIME_PERF["Runtime Performance"]
        DEBUG_INFO["Debug Information"]
    end
    
    RUST_TOOLCHAIN --> DEFAULT
    PYTHON3 --> DEFAULT
    PROTOC --> DEFAULT
    
    DEFAULT --> FAST_BUILD
    RELEASE --> SMALL_BINARY
    RELEASE --> RUNTIME_PERF
    QUICK_RELEASE --> FAST_BUILD
    QUICK_BENCH --> DEBUG_INFO
```

### Build Profile Comparison

| Profile | Build Time | Binary Size | Runtime Performance | Debug Info | Use Case |
|---------|------------|-------------|-------------------|------------|----------|
| `default` | Fast | Large | Slow | Yes | Development |
| `release` | Slow | Small | Fast | No | Production |
| `quick-release` | Fast | Large | Medium | No | Development iterations |
| `quick-bench` | Medium | Large | Medium | Yes | Profiling |

### System Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python 3 | Working installation | Processing engine functionality and plugin support. |
| Protocol Buffers | `protoc` compiler | gRPC service and message compilation. |
| Rust Toolchain | Recent version via `rustup` | Core system compilation. |

**Sources:** [CONTRIBUTING.md:175-216]()

## Community Contribution Labels

The project uses GitHub labels to identify issues suitable for community contributions, with specific categories for different experience levels.

### Label-Based Issue Discovery

| Label | Purpose | Target Audience |
|-------|---------|----------------|
| `good first issue` | Simple, well-defined tasks. | First-time contributors. |
| `help wanted` | Tasks where community help is welcomed. | All community contributors. |

These labels indicate issues where independent community contributions are encouraged, with `good first issue` representing a subset particularly suitable for newcomers to the codebase.

**Sources:** [CONTRIBUTING.md:42-49]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/scripts/docker_build_release.bash](.circleci/scripts/docker_build_release.bash)
- [.circleci/scripts/fetch-python-standalone.bash](.circleci/scripts/fetch-python-standalone.bash)
- [.circleci/scripts/publish.bash](.circleci/scripts/publish.bash)
- [.circleci/scripts/validate](.circleci/scripts/validate)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.dockerignore](Dockerfile.dockerignore)
- [README_processing_engine.md](README_processing_engine.md)
- [RELEASE.md](RELEASE.md)
- [docker/Dockerfile.ci](docker/Dockerfile.ci)
- [docker/Dockerfile.ci.dockerignore](docker/Dockerfile.ci.dockerignore)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [influxdb3_processing_engine/src/environment.rs](influxdb3_processing_engine/src/environment.rs)
- [influxdb3_processing_engine/src/virtualenv.rs](influxdb3_processing_engine/src/virtualenv.rs)
- [install_influxdb.sh](install_influxdb.sh)
- [rust-toolchain.toml](rust-toolchain.toml)
- [rustfmt.toml](rustfmt.toml)

</details>



This document provides an overview of the available deployment methods for InfluxDB 3 Core, including containerized deployment, package-based installation, and cloud-native patterns. It covers the build artifacts, distribution channels, and platform-specific considerations for each deployment option.

For detailed information about the build system that creates these deployment artifacts, see [Build System](#6.1). For specific CI/CD pipeline details, see [CI/CD Pipeline](#6.2).

## Available Deployment Methods

InfluxDB 3 Core supports multiple deployment methods to accommodate different infrastructure requirements. The deployment options are built through a comprehensive CI/CD pipeline that produces cross-platform artifacts.

### Deployment Options Overview

```mermaid
graph TB
    subgraph "Source Code"
        REPO["influxdb Repository<br/>Rust Workspace"]
    end
    
    subgraph "Build Pipeline"
        CI_BUILD["CI Build Pipeline<br/>.circleci/config.yml"]
        FETCH_PYTHON["fetch-python.bash<br/>Python Build Standalone"]
        BUILD_DOCKER["Dockerfile<br/>Multi-arch containers"]
        BUILD_PACKAGES["build-packages Job<br/>DEB/RPM/TAR creation"]
    end
    
    subgraph "Distribution Channels"
        S3_RELEASES["S3: dl.influxdata.com<br/>releases/"]
        QUAY_REGISTRY["Quay.io Registry<br/>quay.io/influxdb/influxdb3"]
        INSTALL_SCRIPT["install_influxdb.sh<br/>Automated installer"]
    end
    
    subgraph "Deployment Targets"
        DOCKER_DEPLOY["Docker Deployment<br/>7.1 Docker Deployment"]
        PACKAGE_DEPLOY["Package Deployment<br/>7.2 Package-based Deployment"]
        CLOUD_DEPLOY["Cloud Deployment<br/>7.3 Cloud Deployment"]
    end
    
    REPO --> CI_BUILD
    CI_BUILD --> FETCH_PYTHON
    CI_BUILD --> BUILD_DOCKER
    CI_BUILD --> BUILD_PACKAGES
    
    BUILD_PACKAGES --> S3_RELEASES
    BUILD_DOCKER --> QUAY_REGISTRY
    S3_RELEASES --> INSTALL_SCRIPT
    
    QUAY_REGISTRY --> DOCKER_DEPLOY
    S3_RELEASES --> PACKAGE_DEPLOY
    INSTALL_SCRIPT --> PACKAGE_DEPLOY
    S3_RELEASES --> CLOUD_DEPLOY
```

Sources: [.circleci/config.yml:1-11](), [Dockerfile:1-41](), [install_influxdb.sh:12-24]()

### Platform Support Matrix

InfluxDB 3 Core provides cross-platform deployment artifacts for multiple architectures:

| Platform | Architecture | Docker | DEB | RPM | TAR | 
|----------|-------------|--------|-----|-----|-----|
| Linux | x86_64 | ✓ | ✓ | ✓ | ✓ |
| Linux | ARM64 | ✓ | ✓ | ✓ | ✓ |
| macOS | ARM64 | - | - | - | ✓ |
| Windows | x86_64 | - | - | - | ✓ |

Sources: [.circleci/scripts/fetch-python-standalone.bash:34-40](), [install_influxdb.sh:55-58]()

## Docker Deployment

Docker containers provide the most flexible deployment option, supporting both development and production environments. The official images are based on `debian:bookworm-slim` and include an embedded Python runtime for the processing engine.

For details, see [Docker Deployment](#7.1).

### Container Entity Mapping

```mermaid
graph LR
    subgraph "Code Entities"
        DOCKERFILE["Dockerfile"]
        ENTRYPOINT["docker/entrypoint.sh"]
        PBS["python-build-standalone"]
    end
    
    subgraph "Runtime Entities"
        IMAGE["quay.io/influxdb/influxdb3"]
        BIN["/usr/bin/influxdb3"]
        PY_LIB["/usr/lib/influxdb3/python"]
    end
    
    DOCKERFILE -- "builds" --> IMAGE
    ENTRYPOINT -- "wraps" --> BIN
    PBS -- "provides" --> PY_LIB
    BIN -- "links RPATH to" --> PY_LIB
```

Sources: [Dockerfile:64-97](), [Dockerfile:59-60](), [docker/entrypoint.sh:1-10]()

## Package-Based Deployment

System packages (DEB and RPM) provide native integration with Linux package managers. InfluxDB also provides an automated installation script, `install_influxdb.sh`, which can handle binary downloads or Docker Compose setups.

For details, see [Package-based Deployment](#7.2).

### Installation Script Logic

The `install_influxdb.sh` script provides two primary paths:
1.  **Docker Compose**: Deploys a complete stack including the InfluxDB 3 binary and the Explorer UI.
2.  **Binary Installation**: Downloads precompiled binaries directly to `~/.influxdb/`.

Sources: [install_influxdb.sh:12-24](), [install_influxdb.sh:160-165]()

## Cloud Deployment

Cloud deployment involves running InfluxDB 3 in managed environments, often utilizing object storage backends like AWS S3, Google Cloud Storage (GCS), or Azure Blob Storage for long-term data persistence.

For details, see [Cloud Deployment](#7.3).

### Object Store Configuration

Cloud-native deployments are configured using the `influxdb3_clap_blocks` crate, which provides standardized CLI options for storage backends.

```mermaid
graph TD
    subgraph "Storage Configuration"
        S3["AWS S3 Backend"]
        GCS["GCS Backend"]
        AZURE["Azure Backend"]
        FILE["Local File Backend"]
    end
    
    subgraph "Application Logic"
        SERVER["influxdb3 server"]
        PERSISTER["Persister"]
    end
    
    SERVER --> PERSISTER
    PERSISTER -- "writes Parquet to" --> S3
    PERSISTER -- "writes Parquet to" --> GCS
    PERSISTER -- "writes Parquet to" --> AZURE
    PERSISTER -- "writes Parquet to" --> FILE
```

Sources: [install_influxdb.sh:82-83](), [Dockerfile:18-18]()

## Release Management

The release process is governed by git tags and CircleCI workflows. Official releases are triggered by semver-compliant tags (e.g., `v3.8.3`), which initiate the full build, package signing, and publication to S3 and Quay.io.

Sources: [.circleci/config.yml:94-96](), [RELEASE.md:31-37](), [RELEASE.md:72-74]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/scripts/docker_build_release.bash](.circleci/scripts/docker_build_release.bash)
- [.circleci/scripts/fetch-python-standalone.bash](.circleci/scripts/fetch-python-standalone.bash)
- [.circleci/scripts/publish.bash](.circleci/scripts/publish.bash)
- [.circleci/scripts/validate](.circleci/scripts/validate)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.dockerignore](Dockerfile.dockerignore)
- [README_processing_engine.md](README_processing_engine.md)
- [RELEASE.md](RELEASE.md)
- [docker/Dockerfile.ci](docker/Dockerfile.ci)
- [docker/Dockerfile.ci.dockerignore](docker/Dockerfile.ci.dockerignore)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [influxdb3_processing_engine/src/environment.rs](influxdb3_processing_engine/src/environment.rs)
- [influxdb3_processing_engine/src/virtualenv.rs](influxdb3_processing_engine/src/virtualenv.rs)
- [install_influxdb.sh](install_influxdb.sh)
- [rust-toolchain.toml](rust-toolchain.toml)
- [rustfmt.toml](rustfmt.toml)

</details>



This document details the Docker-based deployment of InfluxDB 3 Core. It covers the multi-architecture build process, the integration of the Python runtime via Python Build Standalone (PBS), and the configuration of the final production container images.

## Docker Image Architecture

InfluxDB 3 Core provides official Docker images for `AMD64` and `ARM64` architectures. The build process uses a multi-stage `Dockerfile` to produce optimized, production-ready images based on `debian:bookworm-slim` [[Dockerfile:64-70]]().

### Multi-Platform Support

The build pipeline targets two primary architectures, utilizing specific CircleCI self-hosted runners to ensure native performance during compilation and testing.

| Platform | Architecture | Resource Class | Base Image |
|----------|-------------|----------------|------------|
| `AMD64` | `x86_64-unknown-linux-gnu` | `runner-ns/clustered-linux-vm` [[.circleci/config.yml:54-57]]() | `rust:1.92-slim-bookworm` [[Dockerfile:2-3]]() |
| `ARM64` | `aarch64-unknown-linux-gnu` | `runner-ns/clustered-linux-vm-arm` [[.circleci/config.yml:58-61]]() | `rust:1.92-slim-bookworm` [[Dockerfile:2-3]]() |

### CI/CD Integration Logic

The relationship between the CI environment and the Docker build entities is illustrated below:

**Docker Build Entity Map**
```mermaid
graph TD
    subgraph "CircleCI Workflow"
        CI_AMD["self-hosted-amd"] 
        CI_ARM["self-hosted-arm"]
    end

    subgraph "Docker Build Stages"
        Stage1["build stage (rust:slim)"]
        Stage2["final stage (debian:slim)"]
    end

    subgraph "Code Entities"
        DF["Dockerfile"]
        DFCI["docker/Dockerfile.ci"]
        EP["docker/entrypoint.sh"]
    end

    CI_AMD -- "runs" --> DF
    CI_ARM -- "runs" --> DF
    DF -- "uses" --> Stage1
    Stage1 -- "copies to" --> Stage2
    Stage2 -- "ENTRYPOINT" --> EP
    DFCI -- "used for" --> CI_Tests["Integration Tests"]
```
Sources: [[Dockerfile:3]](), [[Dockerfile:64]](), [[Dockerfile:97]](), [[.circleci/config.yml:54-61]](), [[docker/Dockerfile.ci:14]]()

## Build Implementation Detail

### Multi-Stage Dockerfile

The `Dockerfile` is split into two main stages to minimize the final image size while providing a full build environment.

1.  **Build Stage**: Installs toolchains (`clang`, `lld`, `protobuf-compiler`) and build dependencies [[Dockerfile:8-10]](). It fetches the Python standalone artifacts [[Dockerfile:34-39]]() and compiles the `influxdb3` binary with specific feature flags.
2.  **Final Stage**: A clean Debian environment containing only the binary, the bundled Python runtime, and minimal system libraries (`libssl3`, `ca-certificates`) [[Dockerfile:64-67]]().

### Feature Flags and Profiles
The Docker image is typically built with a robust set of features enabled:
- `aws`, `gcp`, `azure`: Object store backend support [[Dockerfile:18]]().
- `jemalloc_replacing_malloc`: High-performance memory allocator [[Dockerfile:18]]().

The build profile defaults to `release` but can be overridden via build arguments [[Dockerfile:17]]().

Sources: [[Dockerfile:1-30]](), [[Dockerfile:64-70]]()

## Python Integration (RPATH and PBS)

A unique aspect of the InfluxDB 3 Docker image is the bundling of a standalone Python interpreter to power the Processing Engine.

### Python Build Standalone (PBS)
The build process uses `fetch-python-standalone.bash` to retrieve a pre-compiled, redistributable CPython distribution [[.circleci/scripts/fetch-python-standalone.bash:28-32]](). 
- **Configuration**: `PYO3_CONFIG_FILE` is generated to point the Rust compiler to the standalone Python headers and libraries during the build [[.circleci/scripts/fetch-python-standalone.bash:113-142]]() [[Dockerfile:56]]().
- **Bundling**: The Python runtime is copied into `/usr/lib/influxdb3/python` within the container [[Dockerfile:76]]().

### RPATH and Library Discovery
To ensure the `influxdb3` binary can find the bundled `libpython` at runtime without requiring global system modifications, the build uses `patchelf` to set the `RPATH`.

```bash
patchelf --set-rpath '$ORIGIN/python/lib:$ORIGIN/../lib/influxdb3/python/lib' "/root/$PACKAGE"
```
Sources: [[Dockerfile:59]](), [[README_processing_engine.md:127-135]]()

## Entrypoint and Runtime Configuration

### Entrypoint Script
The container uses `docker/entrypoint.sh` as its entrypoint. This script performs environment variable substitution on the command-line arguments using `envsubst` before executing the binary [[docker/entrypoint.sh:5-10]]().

### Environment Variables
Key environment variables used within the Docker environment:
- `INFLUXDB3_PLUGIN_DIR`: Set to `/plugins` [[Dockerfile:88]]().
- `INFLUXDB3_LOG_FILTER`: Defaults to `info` [[Dockerfile:95]]().
- `PACKAGE`: Defaults to `influxdb3` [[Dockerfile:87]]().

### Container Filesystem Layout
- `/usr/bin/influxdb3`: The main server binary [[Dockerfile:90]]().
- `/usr/lib/influxdb3/python`: The bundled Python 3.13 runtime [[Dockerfile:76]]().
- `/var/lib/influxdb3`: Default data directory, owned by the `influxdb3` user [[Dockerfile:72-73]]().
- `/plugins`: Directory for Python plugins [[Dockerfile:79-80]]().

**Data Flow: Build to Runtime**
```mermaid
graph LR
    subgraph "Build Environment"
        Cargo["cargo build"]
        Patchelf["patchelf (set RPATH)"]
        PBS["Python Standalone"]
    end

    subgraph "Docker Image Layout"
        Bin["/usr/bin/influxdb3"]
        PyLib["/usr/lib/influxdb3/python"]
    end

    subgraph "Runtime Execution"
        EP["entrypoint.sh"]
        EnvSubst["envsubst"]
        Serve["influxdb3 serve"]
    end

    Cargo --> Bin
    Patchelf --> Bin
    PBS --> PyLib
    Bin -. "looks for libpython in" .-> PyLib
    EP --> EnvSubst
    EnvSubst --> Serve
```
Sources: [[Dockerfile:56-61]](), [[Dockerfile:76-91]](), [[docker/entrypoint.sh:7-10]]()

## CI Docker Image (`Dockerfile.ci`)

A separate Dockerfile, `docker/Dockerfile.ci`, is maintained for the CI pipeline. Unlike the production image, this image includes:
- Development tools: `git`, `jq`, `shellcheck`, `yamllint`, `protobuf-compiler` [[docker/Dockerfile.ci:27-31]]().
- Cloud CLI: `google-cloud-cli` [[docker/Dockerfile.ci:36]]().
- Testing dependencies: A legacy InfluxDB 2.0 instance for integration testing of the `influxdb2_client` crate [[docker/Dockerfile.ci:44-52]]().
- Rust utilities: `cargo-hakari` and `cargo-deny` [[docker/Dockerfile.ci:66-67]]().

Sources: [[docker/Dockerfile.ci:1-74]]()

---

# Page: Package-based Deployment

# Package-based Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)

</details>



This document covers the creation, validation, signing, and distribution of DEB and RPM packages for InfluxDB 3 Core. Package-based deployment provides native installation options for Linux distributions using their standard package managers.

For container-based deployment using Docker images, see [Docker Deployment](7.1). For cloud-native deployment patterns, see [Cloud Deployment](7.3).

## Package Types and Architectures

InfluxDB 3 Core packages are built for multiple Linux distributions and processor architectures. The CI pipeline handles cross-compilation and packaging for the following targets:

| Package Format | Architecture | Target Distribution |
|----------------|--------------|-------------------|
| `.deb` | `amd64` | Debian, Ubuntu |
| `.deb` | `arm64` | Debian, Ubuntu (ARM) |
| `.rpm` | `x86_64` | RHEL, CentOS, Fedora |
| `.rpm` | `aarch64` | RHEL, CentOS, Fedora (ARM) |

Additional binary distributions are provided as compressed archives:

| Format | Architecture | Platform |
|--------|--------------|----------|
| `.tar.gz` | `x86_64` | Linux |
| `.tar.gz` | `aarch64` | Linux (ARM) |
| `.tar.gz` | `x86_64` | macOS |
| `.tar.gz` | `aarch64` | macOS (Apple Silicon) |
| `.zip` | `x86_64` | Windows |

**Sources:** [.circleci/config.yml:731-804]()

## Package Build Pipeline

The package build pipeline executes in sequence, ensuring each stage completes successfully before proceeding. All validation jobs must pass before packages are signed and published.

```mermaid
flowchart TD
    subgraph "Build Artifacts"
        FP["fetch-python"]
        BR1["build-release<br/>aarch64-apple-darwin"]
        BR2["build-release<br/>aarch64-unknown-linux-gnu"]
        BR3["build-release<br/>x86_64-pc-windows-gnu"]
        BR4["build-release<br/>x86_64-unknown-linux-gnu"]
    end
    
    subgraph "Package Creation"
        BP["build-packages<br/>ci-packager-next<br/>config.yaml"]
    end
    
    subgraph "Package Validation"
        VD1["check_package_deb_amd64<br/>Ubuntu container"]
        VD2["check_package_deb_arm64<br/>Ubuntu container"]
        VR1["check_package_rpm_amd64<br/>RedHat UBI10"]
        VR2["check_package_rpm_arm64<br/>RedHat UBI10"]
    end
    
    subgraph "Package Signing"
        SP["sign-packages<br/>rsign + checksums"]
    end
    
    subgraph "Package Publishing"
        PP["publish-packages<br/>S3: dl.influxdata.com"]
    end

    FP --> BR1
    FP --> BR2  
    FP --> BR3
    FP --> BR4
    
    BR1 --> BP
    BR2 --> BP
    BR3 --> BP
    BR4 --> BP
    
    BP --> VD1
    BP --> VD2
    BP --> VR1
    BP --> VR2
    
    VD1 --> SP
    VD2 --> SP
    VR1 --> SP
    VR2 --> SP
    
    SP --> PP
```

**Sources:** [.circleci/config.yml:806-846]()

## Package Creation Process

Package creation is handled by the `build-packages` job using a specialized container image. This job is triggered by release tags or manually via the `build_and_persist_packages` parameter [[.circleci/config.yml:140-142]()].

```mermaid
graph LR
    subgraph "Input Artifacts"
        A1["influxdb3-core_aarch64-apple-darwin.tar.gz"]
        A2["influxdb3-core_aarch64-unknown-linux-gnu.tar.gz"] 
        A3["influxdb3-core_x86_64-pc-windows-gnu.tar.gz"]
        A4["influxdb3-core_x86_64-unknown-linux-gnu.tar.gz"]
    end
    
    subgraph "Packager Container"
        PC["ci-packager-next<br/>Docker Image"]
        CONFIG[".circleci/packages/config.yaml"]
    end
    
    subgraph "Output Packages"
        DEB1["influxdb3_amd64.deb"]
        DEB2["influxdb3_arm64.deb"]
        RPM1["influxdb3.x86_64.rpm"]
        RPM2["influxdb3.aarch64.rpm"]
        TAR1["influxdb3-linux-amd64.tar.gz"]
        TAR2["influxdb3-linux-arm64.tar.gz"]
        TAR3["influxdb3-darwin-amd64.tar.gz"]
        TAR4["influxdb3-darwin-arm64.tar.gz"]
        ZIP1["influxdb3-windows-amd64.zip"]
    end

    A1 --> PC
    A2 --> PC
    A3 --> PC
    A4 --> PC
    CONFIG --> PC
    
    PC --> DEB1
    PC --> DEB2
    PC --> RPM1
    PC --> RPM2
    PC --> TAR1
    PC --> TAR2
    PC --> TAR3
    PC --> TAR4
    PC --> ZIP1
```

The `packager` command processes the configuration file `.circleci/packages/config.yaml` and input artifacts to generate packages for all supported platforms and architectures [[.circleci/config.yml:513-530]()].

**Sources:** [.circleci/config.yml:513-530](), [.circleci/config.yml:140-142]()

## Package Validation

Each package type undergoes validation using containerized environments that match the target operating systems. The validation script ensures that the package can be installed and that the binary executes correctly.

### DEB Package Validation
DEB packages are validated using Ubuntu containers [[.circleci/config.yml:531-552]()]:

```bash
# AMD64 validation
docker run --rm --platform linux/amd64 \
  -v /tmp/workspace/$CIRCLE_PIPELINE_ID:/tmp/workspace \
  -v $(pwd):/repo -w /repo ubuntu:latest \
  .circleci/scripts/validate amd64 deb /tmp/workspace/artifacts
```

### RPM Package Validation
RPM packages are validated using Red Hat Universal Base Image containers [[.circleci/config.yml:553-574]()]:

```bash
# x86_64 validation
docker run --rm --platform linux/amd64 \
  -v /tmp/workspace/$CIRCLE_PIPELINE_ID:/tmp/workspace \
  -v $(pwd):/repo -w /repo redhat/ubi10 \
  .circleci/scripts/validate x86_64 rpm /tmp/workspace/artifacts
```

The validation process verifies package integrity, dependency resolution, and installation procedures within clean container environments.

**Sources:** [.circleci/config.yml:531-574]()

## Package Signing

The `sign-packages` job provides cryptographic signatures and checksums for all package artifacts [[.circleci/config.yml:575-622]()].

```mermaid
graph TD
    subgraph "Signing Process"
        INPUT["Package Artifacts<br/>*.deb, *.rpm, *.tar.gz, *.zip"]
        RSIGN["rsign<br/>Cryptographic Signing"]
        CHECKSUMS["Checksum Generation<br/>MD5 + SHA256"]
    end
    
    subgraph "Output Files"
        SIG["*.deb.sig<br/>*.rpm.sig<br/>*.tar.gz.sig<br/>*.zip.sig"]
        MD5["*.md5<br/>Individual MD5 checksums"]
        SHA256["*.sha256<br/>Individual SHA256 checksums"]
        DIGEST["influxdb3-core.${CIRCLE_TAG}.digests<br/>Combined SHA256 checksums"]
    end

    INPUT --> RSIGN
    INPUT --> CHECKSUMS
    RSIGN --> SIG
    CHECKSUMS --> MD5
    CHECKSUMS --> SHA256
    CHECKSUMS --> DIGEST
```

The signing process uses `rsign` for cryptographic signatures and generates both individual and combined checksum files. This ensures package authenticity and integrity verification.

**Sources:** [.circleci/config.yml:575-622]()

## Package Publishing

Packages are published to AWS S3 with different destinations based on the release type. Official releases are triggered by tags matching the `release_tag_filter` regex [[.circleci/config.yml:94-96]()].

| Destination | Purpose | Trigger |
|-------------|---------|---------|
| `releases` | Official releases | Git tags matching semver pattern |
| `snapshots` | Development builds | Main branch commits |
| `nightlies` | Scheduled builds | Nightly automation |

### Publishing Configuration

```mermaid
graph LR
    subgraph "Package Storage"
        S3["AWS S3<br/>dl.influxdata.com"]
        CF["CloudFront CDN<br/>Cache Invalidation"]
    end
    
    subgraph "Access Control"
        ACL["public-read ACL"]
        CREDS["Release AWS Credentials<br/>RELEASE_AWS_ACCESS_KEY_ID<br/>RELEASE_AWS_SECRET_ACCESS_KEY"]
    end
    
    subgraph "Distribution Paths"
        REL["/influxdb/releases/"]
        SNAP["/influxdb/snapshots/"]
        NIGHT["/influxdb/nightlies/"]
    end

    S3 --> REL
    S3 --> SNAP
    S3 --> NIGHT
    S3 --> CF
    ACL --> S3
    CREDS --> S3
```

The publishing process uploads signed packages to S3 with public read access and invalidates the CloudFront cache to ensure immediate availability [[.circleci/config.yml:623-649]()].

**Sources:** [.circleci/config.yml:623-649](), [.circleci/config.yml:94-96]()

## Installation and Scripts

### install_influxdb.sh
The repository provides an `install_influxdb.sh` script to automate the detection of the host environment and the installation of the correct package or binary.

### influxdb3-launcher and systemd
The DEB and RPM packages include a `systemd` service configuration and an `influxdb3-launcher` script.
*   **influxdb3-launcher**: Manages the lifecycle of the InfluxDB 3 process, ensuring proper environment variables and data directory setup.
*   **systemd**: The service is typically configured to run under a dedicated `influxdb` user, with logs directed to `journald`.

### Manual Installation

#### DEB Package Installation
For Debian/Ubuntu systems:
```bash
sudo dpkg -i influxdb3_<version>_amd64.deb
```

#### RPM Package Installation
For RHEL/CentOS/Fedora systems:
```bash
sudo rpm -i influxdb3-<version>.x86_64.rpm
```

#### Binary Archive Installation
For manual installation using compressed archives:
```bash
tar -xzf influxdb3-linux-amd64-<version>.tar.gz
sudo mv influxdb3 /usr/local/bin/
```

The binary includes an embedded Python runtime (configured via `PBS_VERSION` and `PBS_DATE` in CI [[.circleci/config.yml:147-152]()]) and all required dependencies, requiring no additional system packages for core functionality.

**Sources:** [.circleci/config.yml:455-502](), [.circleci/config.yml:147-152]()

---

# Page: Cloud Deployment

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/packages/config.yaml](.circleci/packages/config.yaml)
- [.circleci/packages/influxdb3/control/post-install](.circleci/packages/influxdb3/control/post-install)
- [.circleci/packages/influxdb3/control/post-uninstall](.circleci/packages/influxdb3/control/post-uninstall)
- [.circleci/packages/influxdb3/control/pre-install](.circleci/packages/influxdb3/control/pre-install)
- [.circleci/packages/influxdb3/control/pre-uninstall](.circleci/packages/influxdb3/control/pre-uninstall)
- [.circleci/packages/influxdb3/fs/etc/influxdb3/.keepdir](.circleci/packages/influxdb3/fs/etc/influxdb3/.keepdir)
- [.circleci/packages/influxdb3/fs/lib/systemd/system/influxdb3-core.service](.circleci/packages/influxdb3/fs/lib/systemd/system/influxdb3-core.service)
- [.circleci/packages/influxdb3/fs/usr/lib/influxdb3/influxdb3-launcher](.circleci/packages/influxdb3/fs/usr/lib/influxdb3/influxdb3-launcher)
- [.circleci/packages/influxdb3/fs/usr/lib/influxdb3/sysv-init.sh](.circleci/packages/influxdb3/fs/usr/lib/influxdb3/sysv-init.sh)
- [.circleci/packages/influxdb3/fs/usr/share/influxdb3/influxdb3-core.conf](.circleci/packages/influxdb3/fs/usr/share/influxdb3/influxdb3-core.conf)
- [.circleci/packages/test_influxdb3-launcher.py](.circleci/packages/test_influxdb3-launcher.py)
- [clippy.toml](clippy.toml)
- [influxdb3/src/commands/serve/cli_params.rs](influxdb3/src/commands/serve/cli_params.rs)
- [influxdb3/src/help/influxdb3.txt](influxdb3/src/help/influxdb3.txt)
- [influxdb3/src/help/influxdb3_all.txt](influxdb3/src/help/influxdb3_all.txt)
- [influxdb3/src/help/serve.txt](influxdb3/src/help/serve.txt)
- [influxdb3/src/help/serve_all.txt](influxdb3/src/help/serve_all.txt)
- [influxdb3/src/lib.rs](influxdb3/src/lib.rs)
- [influxdb3_clap_blocks/Cargo.toml](influxdb3_clap_blocks/Cargo.toml)
- [influxdb3_clap_blocks/src/lib.rs](influxdb3_clap_blocks/src/lib.rs)
- [influxdb3_clap_blocks/src/object_store.rs](influxdb3_clap_blocks/src/object_store.rs)
- [influxdb3_clap_blocks/src/plugins.rs](influxdb3_clap_blocks/src/plugins.rs)
- [influxdb3_clap_blocks/src/tokio.rs](influxdb3_clap_blocks/src/tokio.rs)

</details>



## Purpose and Scope

This document covers cloud deployment options for InfluxDB 3.x Core, including managed service integration and self-hosted deployments leveraging cloud storage backends. It details the technical implementation of object store integration via the `object_store` crate and the configuration blocks provided by `influxdb3_clap_blocks`.

For containerized deployment methods, see [7.1 Docker Deployment](). For traditional package-based installations, see [7.2 Package-based Deployment]().

## Cloud Deployment Overview

InfluxDB 3.x Core is designed with a cloud-native architecture that separates compute from storage. This enables flexible deployment models ranging from fully managed cloud services to self-hosted installations leveraging cloud object storage (S3, GCS, Azure) for persistence.

```mermaid
graph TB
    subgraph "Deployment Entrypoints"
        ServeCmd["influxdb3::commands::serve::Config"]
        Launcher["influxdb3-launcher (Python)"]
    end
    
    subgraph "Configuration Layer"
        ClapBlocks["influxdb3_clap_blocks::object_store::ObjectStoreConfig"]
        EnvMapping["TOML_KEY_ENVVAR (launcher)"]
    end
    
    subgraph "Object Store Abstraction"
        OSBuilder["ObjectStoreConfig::make_object_store()"]
        ThrottledStore["object_store::throttle::ThrottledStore"]
    end
    
    subgraph "Cloud Backends"
        S3["object_store::aws::AmazonS3"]
        GCS["object_store::gcp::GoogleCloudStorage"]
        Azure["object_store::azure::MicrosoftAzure"]
    end

    ServeCmd --> ClapBlocks
    Launcher --> EnvMapping
    EnvMapping --> ServeCmd
    ClapBlocks --> OSBuilder
    OSBuilder --> ThrottledStore
    ThrottledStore --> S3
    ThrottledStore --> GCS
    ThrottledStore --> Azure
```

**Sources:** [influxdb3/src/lib.rs:121-121](), [influxdb3_clap_blocks/src/object_store.rs:254-256](), [.circleci/packages/influxdb3/fs/usr/lib/influxdb3/influxdb3-launcher:39-40]()

## Object Store Configuration via `clap_blocks`

The `influxdb3_clap_blocks` crate provides a standardized way to configure cloud storage through CLI arguments and environment variables. The primary structure is `ObjectStoreConfig` [influxdb3_clap_blocks/src/object_store.rs:254-256]().

### Supported Storage Types
The `--object-store` flag (or `INFLUXDB3_OBJECT_STORE` env var) supports the following values:
- `memory`: In-memory storage for testing.
- `file`: Local file system storage via `LocalFileSystem` [influxdb3_clap_blocks/src/object_store.rs:148-150]().
- `s3`: Amazon S3 or S3-compatible storage.
- `google`: Google Cloud Storage.
- `azure`: Microsoft Azure Blob Storage.

**Sources:** [influxdb3/src/help/serve.txt:21-23](), [influxdb3_clap_blocks/src/object_store.rs:215-224]()

### Amazon S3 Configuration
S3 integration uses `aws-sdk-s3` logic wrapped by the `object_store` crate. Key parameters include:

| CLI Flag | Env Var | Description |
|----------|---------|-------------|
| `--bucket` | `INFLUXDB3_BUCKET` | S3 bucket name [influxdb3/src/help/serve.txt:52-52]() |
| `--aws-access-key-id` | `AWS_ACCESS_KEY_ID` | S3 Access Key [influxdb3/src/help/serve.txt:55-55]() |
| `--aws-secret-access-key` | `AWS_SECRET_ACCESS_KEY` | S3 Secret Key [influxdb3/src/help/serve.txt:56-56]() |
| `--aws-default-region` | `AWS_DEFAULT_REGION` | AWS Region (default: `us-east-1`) [influxdb3_clap_blocks/src/object_store.rs:89-89]() |
| `--aws-credentials-file` | `AWS_CREDENTIALS_FILE` | JSON file for rotating credentials [influxdb3/src/help/serve_all.txt:88-90]() |

**Sources:** [influxdb3_clap_blocks/src/object_store.rs:269-285](), [influxdb3/src/help/serve_all.txt:74-82]()

### Google Cloud and Azure Configuration
- **GCS**: Configured via `--google-service-account` (env: `GOOGLE_SERVICE_ACCOUNT`), pointing to a JSON credentials file [influxdb3/src/help/serve.txt:63-63]().
- **Azure**: Configured via `--azure-storage-account` and `--azure-storage-access-key` [influxdb3/src/help/serve.txt:66-67]().

## Cloud-Native Deployment Patterns

### The Launcher and TOML Configuration
While the core binary primarily uses CLI/Env vars, the `influxdb3-launcher` Python script provides a bridge for TOML-based configuration often used in cloud automation [ .circleci/packages/influxdb3/fs/usr/lib/influxdb3/influxdb3-launcher:36-38]().

The launcher maps TOML keys to the internal environment variables required by the Rust binary:
- `http-bind` -> `INFLUXDB3_HTTP_BIND_ADDR` [ .circleci/packages/influxdb3/fs/usr/lib/influxdb3/influxdb3-launcher:42-42]()
- `node-id` -> `INFLUXDB3_NODE_IDENTIFIER_PREFIX` [ .circleci/packages/influxdb3/fs/usr/lib/influxdb3/influxdb3-launcher:43-43]()

### Sensitive Parameter Redaction
For cloud security, the server implements `capture_cli_params` to ensure sensitive credentials (like `aws-secret-access-key` or `azure-storage-access-key`) are redacted in logs and telemetry [influxdb3/src/commands/serve/cli_params.rs:136-136]().

```mermaid
sequenceDiagram
    participant User
    participant CLI as influxdb3 serve
    participant Redactor as cli_params::capture_cli_params
    participant Logs as Telemetry/Logs
    
    User->>CLI: --aws-secret-access-key "super-secret"
    CLI->>Redactor: Pass HashMap of args
    Note over Redactor: matches SENSITIVE_PARAMS
    Redactor->>Logs: {"aws-secret-access-key": "*******"}
```

**Sources:** [influxdb3/src/commands/serve/cli_params.rs:6-23](), [influxdb3/src/commands/serve/cli_params.rs:136-150]()

## Object Store Implementation Details

The `ObjectStoreConfig::make_object_store` function in `influxdb3_clap_blocks` is the central factory for cloud storage [influxdb3_clap_blocks/src/object_store.rs:608-608]().

1.  **Selection**: It evaluates the `ObjectStoreType` enum [influxdb3_clap_blocks/src/object_store.rs:215-224]().
2.  **Builder Pattern**: For S3, it uses `AmazonS3Builder` [influxdb3_clap_blocks/src/object_store.rs:661-661]().
3.  **Throttling**: If `memory-throttled` is selected, it wraps the store in a `ThrottledStore` to simulate cloud latency [influxdb3_clap_blocks/src/object_store.rs:636-641]().
4.  **Path Prefixing**: Every node is assigned a `--node-id` which acts as a prefix in the object store to prevent path collisions between nodes in a cluster [influxdb3/src/help/serve.txt:19-20]().

### Connection Limits and Timeouts
Cloud deployments can be tuned using advanced `object-store-*` flags:
- `--object-store-connection-limit`: Limits concurrent connections to the cloud provider [influxdb3/src/commands/serve/cli_params.rs:100-100]().
- `--object-store-max-retries`: Configures retry logic for transient cloud failures [influxdb3/src/commands/serve/cli_params.rs:103-103]().
- `--object-store-tls-ca`: Allows providing custom CA certificates for private cloud endpoints [influxdb3/src/commands/serve/cli_params.rs:107-107]().

**Sources:** [influxdb3_clap_blocks/src/object_store.rs:254-410](), [influxdb3/src/commands/serve/cli_params.rs:98-108]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [influxdb3/Cargo.toml](influxdb3/Cargo.toml)
- [influxdb3/src/commands/create.rs](influxdb3/src/commands/create.rs)
- [influxdb3/src/commands/serve.rs](influxdb3/src/commands/serve.rs)
- [influxdb3/src/commands/update.rs](influxdb3/src/commands/update.rs)
- [influxdb3/src/main.rs](influxdb3/src/main.rs)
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
- [influxdb3_server/Cargo.toml](influxdb3_server/Cargo.toml)
- [influxdb3_server/src/all_paths.rs](influxdb3_server/src/all_paths.rs)
- [influxdb3_server/src/http.rs](influxdb3_server/src/http.rs)
- [influxdb3_server/src/lib.rs](influxdb3_server/src/lib.rs)
- [influxdb3_server/tests/lib.rs](influxdb3_server/tests/lib.rs)
- [influxdb3_types/Cargo.toml](influxdb3_types/Cargo.toml)
- [influxdb3_types/src/http.rs](influxdb3_types/src/http.rs)
- [influxdb3_wal/Cargo.toml](influxdb3_wal/Cargo.toml)
- [influxdb3_wal/src/lib.rs](influxdb3_wal/src/lib.rs)
- [influxdb3_wal/src/object_store.rs](influxdb3_wal/src/object_store.rs)
- [influxdb3_write/Cargo.toml](influxdb3_write/Cargo.toml)
- [influxdb3_write/src/lib.rs](influxdb3_write/src/lib.rs)
- [influxdb3_write/src/paths.rs](influxdb3_write/src/paths.rs)
- [influxdb3_write/src/persister.rs](influxdb3_write/src/persister.rs)
- [influxdb3_write/src/write_buffer/mod.rs](influxdb3_write/src/write_buffer/mod.rs)
- [influxdb3_write/src/write_buffer/persisted_files.rs](influxdb3_write/src/write_buffer/persisted_files.rs)
- [influxdb3_write/src/write_buffer/queryable_buffer.rs](influxdb3_write/src/write_buffer/queryable_buffer.rs)
- [influxdb3_write/src/write_buffer/validator.rs](influxdb3_write/src/write_buffer/validator.rs)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the InfluxDB 3 Core repository. It serves as a technical reference for onboarding engineers to understand the implementation details and data structures associated with these terms.

## Core Concepts

### Catalog
The **Catalog** is the central metadata repository that manages the hierarchy of databases (namespaces), tables, and columns. It is primarily implemented as an in-memory structure that can be serialized and recovered. It tracks schema evolution and provides unique identifiers (`DbId`, `TableId`) for resources.

*   **Implementation**: The `Catalog` struct uses `Repository` objects to store metadata with bi-directional mapping between names and IDs using `BiHashMap`.
*   **Key Entities**: `DatabaseSchema`, `TableDefinition`, `ColumnType`.
*   **Soft vs Hard Delete**: Supports marking resources for deletion (`Soft`) before they are permanently purged (`Hard`) after a retention period.

**Code Pointers:**
*   `influxdb3_catalog/src/catalog.rs:94-102` (Repository definition)
*   `influxdb3_catalog/src/catalog.rs:43-52` (DeletionStatus)
*   `influxdb3_catalog/src/catalog.rs:32-41` (Reserved names and internal DB)

### Catalog Sequence Number
A monotonically increasing `u64` that tracks the version or "tick" of the catalog state. Every modification to the catalog (adding a table, updating a schema) increments this number. It is used to ensure consistency during WAL replay and persistence.

**Code Pointers:**
*   `influxdb3_catalog/src/catalog.rs:55-72` (`CatalogSequenceNumber` struct)
*   `influxdb3_catalog/src/catalog.rs:80-87` (`CatalogWritePermit` mutex)

### Gen1 Duration
A partitioning concept used during the snapshot process. Data is partitioned by time intervals (e.g., Year/Month) to organize Parquet files in object storage efficiently.

**Code Pointers:**
*   `influxdb3/src/commands/serve.rs:39-39` (Import of Gen1Duration)
*   `influxdb3_write/src/write_buffer/mod.rs:20-20` (Year/Month partitioning utility)

### Line Protocol (LP)
The standard text-based format for InfluxDB writes. The `WriteBuffer` validates incoming LP against the `Catalog` schema before buffering it.

**Code Pointers:**
*   `influxdb3_write/src/write_buffer/mod.rs:151-155` (`WriteRequest` struct)
*   `influxdb3_write/src/lib.rs:70-78` (`write_lp` trait method)

### Parquet Persistence
The process of serializing in-memory buffered data into Apache Parquet files and uploading them to an `ObjectStore`. This occurs during a **Snapshot**.

**Code Pointers:**
*   `influxdb3_write/src/lib.rs:1-5` (Persistence overview)
*   `influxdb3_write/src/write_buffer/queryable_buffer.rs:163-173` (Triggering persistence)

### WAL (Write-Ahead Log)
A durable record of all incoming write operations. Before data is acknowledged to the client, it is appended to the WAL to ensure it can be recovered if the process crashes before the data is snapshotted to Parquet.

*   **WAL Object Store**: The WAL is typically stored as a sequence of files in an object store or local disk.
*   **Replay**: On startup, the system reads the WAL to rebuild the in-memory `WriteBuffer`.

**Code Pointers:**
*   `influxdb3_wal/src/lib.rs` (Crate root)
*   `influxdb3_write/src/write_buffer/mod.rs:44-47` (WAL integration in WriteBuffer)

---

## System Components

### WriteBuffer
The `WriteBuffer` (specifically `WriteBufferImpl`) is the primary ingestion component. It coordinates between the `WriteValidator`, the `Wal`, and the `QueryableBuffer`.

**Data Flow in WriteBuffer:**
1.  **Validate**: Check LP against `Catalog`.
2.  **Log**: Write to `Wal`.
3.  **Buffer**: Insert into `QueryableBuffer` for immediate querying.
4.  **Snapshot**: Periodically flush to Parquet.

**Code Pointers:**
*   `influxdb3_write/src/write_buffer/mod.rs:158-174` (`WriteBufferImpl` struct)
*   `influxdb3_write/src/write_buffer/mod.rs:199-217` (`WriteBufferImpl::new`)

### QueryableBuffer
An in-memory, queryable storage for data that has been written but not yet persisted to Parquet. It implements the `ChunkContainer` trait, allowing the query engine to treat in-memory data as `QueryChunk`s.

**Code Pointers:**
*   `influxdb3_write/src/write_buffer/queryable_buffer.rs:41-54` (`QueryableBuffer` struct)
*   `influxdb3_write/src/write_buffer/queryable_buffer.rs:99-116` (`get_table_chunks` implementation)

### Persister
The component responsible for taking a `Snapshot` of the in-memory buffer and writing it to Parquet files in the configured `ObjectStore`.

**Code Pointers:**
*   `influxdb3_write/src/persister.rs` (Implementation)
*   `influxdb3_write/src/write_buffer/mod.rs:18-18` (Import in WriteBuffer)

---

## Diagrams

### Mapping Natural Language to Code Entities (Write Path)

The following diagram bridges the domain concepts of "Writing Data" to the specific Rust structs and traits that handle them.

**Write Path Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LP["Line Protocol"]
        Validation["Schema Validation"]
        Durability["Durability (WAL)"]
        Memory["In-Memory Buffering"]
    end

    subgraph "Code Entity Space"
        WR["WriteRequest (influxdb3_write/src/write_buffer/mod.rs)"]
        WV["WriteValidator (influxdb3_write/src/write_buffer/validator.rs)"]
        WAL["Wal trait (influxdb3_wal/src/lib.rs)"]
        QB["QueryableBuffer (influxdb3_write/src/write_buffer/queryable_buffer.rs)"]
        CAT["Catalog (influxdb3_catalog/src/catalog.rs)"]
    end

    LP -.-> WR
    Validation -.-> WV
    WV --> CAT
    Durability -.-> WAL
    Memory -.-> QB
```
**Sources:** `[influxdb3_write/src/write_buffer/mod.rs:151-155]()`, `[influxdb3_write/src/write_buffer/validator.rs:1-20]()`, `[influxdb3_catalog/src/catalog.rs:1-10]()`.

### System Hierarchy and Data Lifecycle

This diagram shows how data moves from a raw HTTP request through the internal system entities.

**Data Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant H as HttpApi (influxdb3_server/src/http.rs)
    participant WB as WriteBufferImpl (influxdb3_write/src/write_buffer/mod.rs)
    participant WAL as WalObjectStore (influxdb3_wal/src/object_store.rs)
    participant QB as QueryableBuffer (influxdb3_write/src/write_buffer/queryable_buffer.rs)
    participant P as Persister (influxdb3_write/src/persister.rs)
    participant OS as ObjectStore (object_store crate)

    H->>WB: write_lp()
    WB->>WAL: write_op()
    WB->>QB: buffer_write_ops()
    Note over QB: Data is now Queryable
    QB->>P: snapshot()
    P->>OS: put(parquet_file)
```
**Sources:** `[influxdb3_server/src/http.rs:45-50]()`, `[influxdb3_write/src/write_buffer/mod.rs:158-174]()`, `[influxdb3_write/src/write_buffer/queryable_buffer.rs:153-159]()`, `[influxdb3_write/src/persister.rs:1-10]()`.

---

## Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **LP** | Line Protocol (InfluxDB Ingest Format) | `[core/influxdb_line_protocol/src/lib.rs]()` |
| **WAL** | Write-Ahead Log | `[influxdb3_wal/src/lib.rs]()` |
| **OSS** | Open Source Software (specifically InfluxDB 3 Core) | `[influxdb3_server/src/lib.rs:55-55]()` |
| **RP** | Retention Policy (mapped to Database/Namespace) | `[influxdb3_catalog/src/catalog.rs:33-33]()` |
| **UDTF** | User Defined Table Function (used in query engine) | `[core/iox_query_udf/src/lib.rs]()` |
| **PBS** | Python Build Standalone (used for plugin environment) | `[.circleci/config.yml:147-152]()` |
| **G1D** | Gen1 Duration (Partitioning strategy) | `[influxdb3_wal/src/lib.rs:39-39]()` |

**Sources:** `[influxdb3_catalog/src/catalog.rs:1-100]()`, `[influxdb3_write/src/lib.rs:1-100]()`, `[influxdb3_server/src/lib.rs:1-60]()`, `[.circleci/config.yml:140-160]()`.