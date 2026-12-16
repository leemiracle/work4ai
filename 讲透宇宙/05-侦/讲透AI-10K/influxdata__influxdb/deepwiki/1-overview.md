<!-- source: DeepWiki mcp.deepwiki.com · repo influxdata/influxdb · page 1 Overview · fetched 2026-11-19 -->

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

