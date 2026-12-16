<!-- source: DeepWiki mcp.deepwiki.com · repo influxdata/influxdb · page 6 Development Guide · fetched 2026-11-19 -->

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

