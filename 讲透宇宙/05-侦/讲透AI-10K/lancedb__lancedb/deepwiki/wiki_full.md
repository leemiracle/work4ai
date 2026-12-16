# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/documentation.yml](.github/ISSUE_TEMPLATE/documentation.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [deny.toml](deny.toml)
- [docs/README.md](docs/README.md)
- [docs/src/js/README.md](docs/src/js/README.md)
- [docs/src/js/interfaces/ConnectionOptions.md](docs/src/js/interfaces/ConnectionOptions.md)
- [docs/src/js/interfaces/CreateTableOptions.md](docs/src/js/interfaces/CreateTableOptions.md)
- [docs/src/js/interfaces/OpenTableOptions.md](docs/src/js/interfaces/OpenTableOptions.md)
- [java/pom.xml](java/pom.xml)
- [nodejs/README.md](nodejs/README.md)
- [nodejs/package-lock.json](nodejs/package-lock.json)
- [nodejs/src/lib.rs](nodejs/src/lib.rs)
- [python/Cargo.toml](python/Cargo.toml)
- [python/python/lancedb/__init__.py](python/python/lancedb/__init__.py)
- [python/python/tests/test_blob.py](python/python/tests/test_blob.py)
- [rust/lancedb/src/blob.rs](rust/lancedb/src/blob.rs)
- [rust/lancedb/src/connection/create_table.rs](rust/lancedb/src/connection/create_table.rs)
- [rust/lancedb/src/lib.rs](rust/lancedb/src/lib.rs)
- [rust/lancedb/src/remote/table/blobs.rs](rust/lancedb/src/remote/table/blobs.rs)
- [rust/lancedb/tests/blob_integration.rs](rust/lancedb/tests/blob_integration.rs)

</details>



## Purpose and Scope

LanceDB is an open-source, serverless multimodal AI lakehouse designed for AI applications. It provides fast vector similarity search, full-text search (FTS), and SQL filtering capabilities through a multi-language SDK architecture built on a high-performance Rust core. The system is built on top of the Lance columnar format, allowing users to store, index, and search over petabytes of multimodal data (text, images, videos, point clouds) with ease. [README.md:16-23](), [rust/lancedb/src/lib.rs:4-14]()

**Key Capabilities:**
- **Fast Vector Search:** Production-ready vector search with state-of-the-art indexing (IVF-PQ, HNSW). [README.md:42-44]()
- **Comprehensive Search:** Native support for vector similarity, full-text search (BM25), and SQL filtering. [README.md:45-45]()
- **Multimodal Support:** Storage and querying for vectors alongside metadata and raw multimodal data via features like Blob v2 columns. [README.md:46-46](), [rust/lancedb/src/blob.rs:4-10]()
- **Advanced Data Management:** Zero-copy operations, automatic MVCC versioning (time-travel), and streaming updates. [README.md:47-47](), [rust/lancedb/src/lib.rs:12-12]()
- **Flexible Deployment:** 100% open-source local/in-process mode (like SQLite) or managed LanceDB Cloud. [README.md:49-51]()

**For Detailed Information:**
- Multi-language FFI architecture: see page 2.1
- Rust core components: see page 2.2
- Python/Node.js/Java SDKs: see pages 3.1, 3.2, 3.3
- Connection and database management: see page 4
- Table operations and schema: see page 5
- Query and search system: see page 6
- Indexing system: see page 7

## High-Level Architecture

LanceDB follows a "Core + Bindings" architecture. The performance-critical logic is implemented in Rust, while Python, Node.js, and Java provide idiomatic wrappers using Foreign Function Interface (FFI) layers.

**System Architecture: Multi-Language Core with Rust Implementation**

```mermaid
graph TB
    subgraph "Language Bindings (Code Entity Space)"
        PY["python/python/lancedb/__init__.py<br/>connect()"]
        NODE["nodejs/index.ts<br/>@lancedb/lancedb"]
        JAVA["java/lancedb-core/src/.../Database.java<br/>lancedb-core"]
    end
    
    subgraph "FFI Layer (Glue Code)"
        PyO3["python/src/lib.rs<br/>PyO3 #[pymodule]"]
        NAPI["nodejs/src/lib.rs<br/>napi-derive #[napi]"]
        JNI["java/lancedb-jni/src/lib.rs<br/>JNI bindings"]
    end
    
    subgraph "Rust Core (rust/lancedb/src/)"
        Conn["connection.rs<br/>ConnectBuilder<br/>Database trait"]
        DB["database.rs<br/>ListingDatabase<br/>RemoteDatabase"]
        Tbl["table.rs<br/>BaseTable trait<br/>NativeTable"]
        Qry["query.rs<br/>QueryBuilder<br/>VectorQuery"]
    end
    
    subgraph "Lance Ecosystem (External Crates)"
        LANCE["lance::dataset::Dataset<br/>lance-table"]
        LANCE_IO["lance-io::object_store<br/>ObjectStore trait"]
        LANCE_DF["lance-datafusion<br/>LanceScanExec"]
    end
    
    subgraph "Foundation"
        ARROW["arrow-array v58.0<br/>RecordBatch"]
        DF["datafusion v54.0<br/>SessionContext"]
        OBJ["object_store v0.13.2<br/>ObjectStore"]
    end
    
    PY --> PyO3
    NODE --> NAPI
    JAVA --> JNI
    
    PyO3 --> Conn
    NAPI --> Conn
    JNI --> Conn
    
    Conn --> DB
    DB --> Tbl
    Tbl --> Qry
    
    DB --> LANCE
    Qry --> LANCE_DF
    
    LANCE --> LANCE_IO
    LANCE_IO --> OBJ
    LANCE_DF --> DF
    LANCE --> ARROW
```

This architecture allows the SDKs to share a single, optimized implementation of the query engine and storage logic while providing native experiences in each language.

**Sources:** [Cargo.toml:1-60](), [rust/lancedb/src/lib.rs:175-186](), [python/Cargo.toml:13-15](), [nodejs/src/lib.rs:26-75]()

## Repository Structure

The repository is organized as a Cargo workspace, containing the core Rust crate and the binding projects. [Cargo.toml:1-3]()

| Component | Path | Build System | Entry Point |
|-----------|------|--------------|-------------|
| **Rust Core** | `rust/lancedb/` | Cargo | `src/lib.rs` |
| **Python Bindings** | `python/` | Maturin + PyO3 | `python/lancedb/__init__.py` |
| **Node.js Bindings** | `nodejs/` | NAPI-RS | `index.ts` |
| **Java Bindings** | `java/` | Maven + JNI | `pom.xml` |

**Workspace Organization Diagram**

```mermaid
graph TB
    ROOT["Root: Cargo.toml<br/>[workspace] members"]
    
    subgraph "rust/lancedb/"
        RS_LIB["src/lib.rs<br/>mod connection<br/>mod database"]
        RS_CONN["src/connection.rs<br/>pub fn connect()"]
        RS_DB["src/database.rs<br/>pub trait Database"]
        RS_TBL["src/table.rs<br/>pub trait BaseTable"]
    end
    
    subgraph "python/"
        PY_TOML["python/Cargo.toml<br/>module: lancedb._lancedb"]
        PY_SRC["python/src/lib.rs<br/>#[pymodule]"]
        PY_WRAP["python/python/lancedb/db.py<br/>class LanceDBConnection"]
    end
    
    subgraph "nodejs/"
        NODE_PKG["nodejs/package.json<br/>@lancedb/lancedb"]
        NODE_SRC["nodejs/src/lib.rs<br/>#[napi]"]
        NODE_TS["nodejs/index.ts<br/>export function connect()"]
    end
    
    ROOT --> RS_LIB
    ROOT --> PY_TOML
    ROOT --> NODE_PKG
    
    RS_LIB --> RS_CONN
    RS_LIB --> RS_DB
    RS_LIB --> RS_TBL
    
    PY_TOML --> PY_SRC
    PY_SRC --> PY_WRAP
    
    NODE_PKG --> NODE_SRC
    NODE_SRC --> NODE_TS
```

**Sources:** [Cargo.toml:1-5](), [python/Cargo.toml:13-15](), [nodejs/package-lock.json:1-9](), [java/pom.xml:1-12]()

## SDK and Language Bindings

### Python SDK (`lancedb` package)
The Python SDK uses **PyO3** to bridge Rust and Python. It is distributed as a wheel containing the compiled `_lancedb` extension module. [python/Cargo.toml:13-15](), [python/python/lancedb/__init__.py:13-13]()

- **FFI Layer:** Defined in `python/src/lib.rs` using the `#[pymodule]` macro.
- **Data Interop:** Uses `arrow` with `pyarrow` features for zero-copy data exchange. [python/Cargo.toml:18-18]()
- **Features:** Includes extensive support for cloud storage (AWS, GCS, Azure) and remote connections. [python/Cargo.toml:49-52]()

### Node.js SDK (`@lancedb/lancedb` package)
The Node.js SDK uses **NAPI-RS** to generate a native addon. [nodejs/package-lock.json:30-30]()

- **FFI Layer:** Defined in `nodejs/src/lib.rs` using the `#[napi]` macro.
- **Data Interop:** Integrates with `apache-arrow` for JavaScript. [nodejs/package-lock.json:36-39]()
- **Configuration:** Supports `ConnectionOptions` including consistency intervals and storage options. [nodejs/src/lib.rs:26-75]()

### Java SDK
The Java SDK provides a high-level API for the JVM ecosystem using JNI. [java/pom.xml:82-84]()

- **FFI Layer:** JNI bindings bridging Java to the Rust implementation.
- **Maven Structure:** Parent POM manages `lancedb-core` and `lancedb-jni` modules. [java/pom.xml:53-55]()

**Sources:** [python/Cargo.toml:29-34](), [nodejs/package-lock.json:53-60](), [java/pom.xml:63-96]()

## Core Dependencies

LanceDB leverages the Apache Arrow ecosystem for performance and interoperability. [Cargo.toml:31-40]()

| Crate | Version | Purpose |
|-------|---------|---------|
| `lance` | `11.0.0-beta.13` | The underlying columnar storage format. [Cargo.toml:16]() |
| `arrow` | `58.0.0` | In-memory representation and compute kernels. [Cargo.toml:32]() |
| `datafusion` | `54.0.0` | Query planning, optimization, and execution. [Cargo.toml:42]() |
| `object_store`| `0.13.2` | Abstraction for Local, S3, GCS, and Azure storage. [Cargo.toml:60]() |

**Sources:** [Cargo.toml:15-69]()

## Deployment Modes

LanceDB supports two primary backends through its unified API:

1.  **Local (OSS):** An in-process database that runs within your application. It persists data to the local filesystem or directly to cloud storage (S3, GCS, Azure) using the `object_store` crate. [rust/lancedb/src/lib.rs:52-56]()
2.  **Remote (Cloud):** Connects to LanceDB Cloud, a managed serverless service. This uses the `remote` feature flag and `db://` URI scheme. [rust/lancedb/src/lib.rs:33-33](), [python/python/lancedb/__init__.py:172-172]()

**Connection Logic Flow**

```mermaid
graph LR
    subgraph "API Call"
        CONN["lancedb::connect(uri)"]
    end

    subgraph "URI Parsing (rust/lancedb/src/connection.rs)"
        URI{"URI Scheme?"}
        LOCAL["Local Path / S3 / GCS / GS"]
        REMOTE["db:// (Cloud)"]
    end

    subgraph "Implementations (rust/lancedb/src/database/)"
        LIST["ListingDatabase<br/>(Local/OSS)"]
        REMODB["RemoteDatabase<br/>(Cloud)"]
    end

    CONN --> URI
    URI -- "file://, s3://, gs://" --> LOCAL
    URI -- "db://" --> REMOTE
    LOCAL --> LIST
    REMOTE --> REMODB
```

**Sources:** [rust/lancedb/src/lib.rs:52-69](), [python/python/lancedb/__init__.py:68-145](), [nodejs/src/lib.rs:26-75]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.toml](.bumpversion.toml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [java/pom.xml](java/pom.xml)
- [nodejs/Cargo.toml](nodejs/Cargo.toml)
- [nodejs/npm/darwin-arm64/package.json](nodejs/npm/darwin-arm64/package.json)
- [nodejs/npm/linux-arm64-gnu/package.json](nodejs/npm/linux-arm64-gnu/package.json)
- [nodejs/npm/linux-x64-gnu/package.json](nodejs/npm/linux-x64-gnu/package.json)
- [nodejs/npm/win32-arm64-msvc/package.json](nodejs/npm/win32-arm64-msvc/package.json)
- [nodejs/npm/win32-x64-msvc/package.json](nodejs/npm/win32-x64-msvc/package.json)
- [nodejs/package-lock.json](nodejs/package-lock.json)
- [nodejs/package.json](nodejs/package.json)
- [python/Cargo.toml](python/Cargo.toml)
- [rust/lancedb/Cargo.toml](rust/lancedb/Cargo.toml)

</details>



## Purpose and Scope

This page describes the high-level architecture of LanceDB, including how components interact across the system layers. LanceDB is designed as a serverless, low-latency vector database that functions both as an embedded database and as a cloud service, with language bindings for Python, Node.js, Java, and Rust. [rust/lancedb/src/lib.rs:4-14]()

The architecture follows a layered design where all language bindings share a common Rust core, which in turn builds on the Lance data format ecosystem and Apache Arrow. This page provides an overview of these layers and their interactions.

For detailed information about specific architectural components, see:
- Multi-language binding implementation: [Multi-Language Design](#2.1)
- Database trait and implementations: [Rust Core Components](#2.2)
- Storage layer and data formats: [Lance Format and Storage Layer](#2.3)
- Query execution engine: [Apache Arrow and DataFusion Integration](#2.4)

## Core Architectural Principles

LanceDB follows several key architectural principles:

1. **Rust-Centric Core**: All core database functionality is implemented in Rust at `rust/lancedb/`, providing performance, memory safety, and a single source of truth for behavior across all language bindings. [rust/lancedb/Cargo.toml:1-5]()
2. **Trait-Based Abstraction**: The `Database` trait and `Table` abstraction provide a unified interface that abstracts over different deployment modes (local filesystem, cloud object storage, LanceDB Cloud service). [rust/lancedb/src/lib.rs:168-175]()
3. **Apache Arrow Foundation**: All data operations use Apache Arrow (version 58.0) as the in-memory representation, enabling zero-copy data sharing across language boundaries and efficient columnar processing. [Cargo.toml:32-40]()
4. **Lance Columnar Format**: Tables are persisted in the Lance format (v11.0.0-beta.13), which provides automatic versioning, efficient vector storage, and native integration with Apache DataFusion. [Cargo.toml:16-29]()
5. **Modular Feature System**: The architecture uses Cargo features to enable optional functionality like AWS S3, GCS, Azure, and remote cloud connectivity. [rust/lancedb/Cargo.toml:120-153]()

Sources: [rust/lancedb/src/lib.rs:1-164](), [Cargo.toml:1-80](), [rust/lancedb/Cargo.toml:1-150]()

## System Overview

**LanceDB Multi-Language Architecture**

The LanceDB architecture consists of five primary layers:

```mermaid
graph TB
    subgraph LanguageBindings["Language Bindings"]
        PY["Python SDK<br/>python/"]
        NODE["Node.js SDK<br/>nodejs/"]
        JAVA["Java SDK<br/>java/"]
    end
    
    subgraph RustCore["Rust Core (rust/lancedb/src/)"]
        CONN["connection.rs<br/>connect()"]
        DB["database.rs<br/>Database trait"]
        TABLE["table.rs<br/>Table enum"]
        QUERY["query.rs<br/>Query builders"]
        INDEX["index.rs<br/>IndexBuilder"]
    end
    
    subgraph LanceEcosystem["Lance Format Ecosystem (v11.0.0-beta.13)"]
        LANCE["lance<br/>Dataset"]
        LANCECORE["lance-core"]
        LANCEIO["lance-io"]
        LANCEINDEX["lance-index"]
        LANCETABLE["lance-table"]
        LANCEDF["lance-datafusion"]
    end
    
    subgraph ApacheArrow["Apache Arrow Integration"]
        ARROW["arrow 58.0<br/>RecordBatch"]
        DATAFUSION["datafusion 54.0<br/>SessionContext"]
    end
    
    subgraph StorageBackends["Storage Backends"]
        LOCAL["Local Filesystem"]
        S3["AWS S3"]
        GCS["Google Cloud Storage"]
        AZURE["Azure Blob Storage"]
        CLOUD["LanceDB Cloud<br/>remote feature"]
    end
    
    PY -->|"PyO3 FFI"| CONN
    NODE -->|"NAPI-RS FFI"| CONN
    JAVA -->|"JNI"| CONN
    
    CONN --> DB
    DB --> TABLE
    TABLE --> QUERY
    TABLE --> INDEX
    
    TABLE --> LANCE
    QUERY --> LANCEDF
    INDEX --> LANCEINDEX
    DB --> LANCEIO
    
    LANCE --> LANCECORE
    LANCEIO --> LOCAL
    LANCEIO --> S3
    LANCEIO --> GCS
    LANCEIO --> AZURE
    
    LANCEDF --> DATAFUSION
    LANCECORE --> ARROW
    DATAFUSION --> ARROW
```

1. **Language Bindings Layer**: Language-specific packages that expose the Rust core through FFI:
   - **Python**: Uses PyO3 to generate the `_lancedb` extension module. [python/Cargo.toml:13-15]()
   - **Node.js**: Uses NAPI-RS to generate native addons for multiple platforms. [nodejs/package.json:23-34]()
   - **Java**: Uses JNI for native integration, distributed via Maven. [java/pom.xml:7-13]()

2. **Rust Core Layer**: Core database functionality with key modules:
   - `connection.rs`: `connect()` function and builders. [rust/lancedb/src/lib.rs:168]()
   - `database.rs`: `Database` trait and backend implementations. [rust/lancedb/src/lib.rs:172]()
   - `table.rs`: `Table` abstraction wrapping `lance::Dataset`. [rust/lancedb/src/lib.rs:175]()
   - `query.rs`: Vector, FTS, and Hybrid query builders. [rust/lancedb/src/lib.rs:178]()

3. **Lance Format Ecosystem**: (v11.0.0-beta.13 per [Cargo.toml:16-29]()) including `lance-core`, `lance-index`, and `lance-table`.

4. **Apache Arrow Integration**: `arrow` (v58.0) for in-memory data and `datafusion` (v54.0) for SQL execution. [Cargo.toml:32-50]()

5. **Storage Backends**: Supported via `object_store` and Lance features (AWS, GCS, Azure, OSS). [rust/lancedb/Cargo.toml:121-146]()

Sources: [Cargo.toml:1-69](), [rust/lancedb/Cargo.toml:1-175](), [rust/lancedb/src/lib.rs:165-195](), [python/Cargo.toml:1-52](), [nodejs/package.json:1-35]()

## Request Flow and Data Path

The following diagram illustrates how a search request flows from a language SDK down to the storage layer and back.

```mermaid
sequenceDiagram
    participant User as "User (Python/JS/Java)"
    participant SDK as "Language SDK"
    participant FFI as "FFI Layer (PyO3/NAPI/JNI)"
    participant Core as "Rust Core (Table/Query)"
    participant DF as "DataFusion / Lance-DF"
    participant Storage as "ObjectStore / Local FS"

    User->>SDK: table.search([1.0, 2.0]).limit(10)
    SDK->>FFI: call native_search(vector, limit)
    FFI->>Core: Table::query().nearest_to(vector)
    Core->>DF: Create ExecutionPlan (LanceScanExec)
    DF->>Storage: Read Arrow Fragments (lance-file)
    Storage-->>DF: RecordBatches
    DF-->>Core: Result Stream
    Core-->>FFI: RecordBatchStream
    FFI-->>SDK: Convert to Language Types
    SDK-->>User: Results (Arrow/Pandas/JS Array)
```

**Key Transitions**:
- **Connection**: `lancedb::connect()` returns a `Connection` which holds a `Database` implementation. [rust/lancedb/src/lib.rs:168]()
- **Table Access**: `db.open_table()` or `db.create_table()` returns a `Table` instance. [rust/lancedb/src/lib.rs:175]()
- **Querying**: The `QueryBase` and `ExecutableQuery` traits define the fluent API for building and running searches. [rust/lancedb/src/lib.rs:178-185]()

Sources: [rust/lancedb/src/lib.rs:165-195](), [rust/lancedb/Cargo.toml:13-50]()

## Multi-Language Support

LanceDB is distributed as a set of language-specific packages that wrap the same underlying Rust binary.

| Language | Binding Technology | Build System | Native Artifact |
|----------|-------------------|--------------|-----------------|
| **Python** | PyO3 | Maturin | `_lancedb` (cdylib) |
| **Node.js** | NAPI-RS | npm / napi-rs | `lancedb.{platform}.node` |
| **Java** | JNI | Maven | `lancedb-core` |

**Platform Matrix (Node.js Example)**:
LanceDB supports a wide array of platforms including `aarch64-apple-darwin`, `x86_64-unknown-linux-gnu`, and `x86_64-pc-windows-msvc`. [nodejs/package.json:25-33]()

For detailed information on the multi-language architecture, see [Multi-Language Design](#2.1).

Sources: [python/Cargo.toml:13-15](), [nodejs/package.json:23-34](), [nodejs/npm/darwin-arm64/package.json:1-16]()

## Build and Versioning

LanceDB uses a synchronized versioning strategy across all components. The `.bumpversion.toml` file manages version updates for:
- `rust/lancedb/Cargo.toml` [ .bumpversion.toml:68-71 ]()
- `nodejs/package.json` [ .bumpversion.toml:55-58 ]()
- `python/Cargo.toml` [ .bumpversion.toml:80-83 ]()
- Java Maven `pom.xml` files via pre-commit hooks. [ .bumpversion.toml:30-49 ]()

The workspace is managed by Cargo, with members for the Rust core, Node.js, and Python bindings. [Cargo.toml:1-5]()

Sources: [Cargo.toml:1-5](), [.bumpversion.toml:1-89]()

---

# Page: Multi-Language Design

# Multi-Language Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.toml](.bumpversion.toml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [java/pom.xml](java/pom.xml)
- [nodejs/Cargo.toml](nodejs/Cargo.toml)
- [nodejs/npm/darwin-arm64/package.json](nodejs/npm/darwin-arm64/package.json)
- [nodejs/npm/linux-arm64-gnu/package.json](nodejs/npm/linux-arm64-gnu/package.json)
- [nodejs/npm/linux-x64-gnu/package.json](nodejs/npm/linux-x64-gnu/package.json)
- [nodejs/npm/win32-arm64-msvc/package.json](nodejs/npm/win32-arm64-msvc/package.json)
- [nodejs/npm/win32-x64-msvc/package.json](nodejs/npm/win32-x64-msvc/package.json)
- [nodejs/package-lock.json](nodejs/package-lock.json)
- [nodejs/package.json](nodejs/package.json)
- [python/Cargo.toml](python/Cargo.toml)
- [python/src/lib.rs](python/src/lib.rs)
- [rust/lancedb/Cargo.toml](rust/lancedb/Cargo.toml)

</details>



## Purpose and Scope

This document explains how LanceDB implements a **multi-language architecture** with a central Rust core exposed to Python, Node.js, and Java through Foreign Function Interface (FFI) bindings. The Rust implementation in `rust/lancedb/` provides the core database functionality, while the SDKs wrap this core with idiomatic APIs.

For information about the overall system architecture and how components interact, see [Architecture](#2). For details on specific language binding implementations, see [Language Bindings](#3).

## Architectural Approach

LanceDB uses a shared-core architecture where high-performance logic is implemented once in Rust and exposed via specialized FFI crates.

```mermaid
graph TB
    subgraph "Language Runtimes"
        PyApp["Python Application<br/>import lancedb"]
        JSApp["Node.js Application<br/>import @lancedb/lancedb"]
        JavaApp["Java Application<br/>com.lancedb"]
    end
    
    subgraph "FFI Binding Layers"
        PyFFI["PyO3 Bindings<br/>crate: lancedb-python<br/>python/Cargo.toml"]
        NAPI["NAPI-RS Bindings<br/>crate: lancedb-nodejs<br/>nodejs/Cargo.toml"]
        JNI["JNI Bindings via arrow-c-data<br/>java/pom.xml"]
    end
    
    subgraph "Rust Core"
        RustCrate["lancedb crate<br/>rust/lancedb/"]
        Database["Database trait"]
        Table["Table/BaseTable"]
        
        RustCrate --> Database
        RustCrate --> Table
    end
    
    subgraph "Lance Ecosystem"
        Lance["lance crate"]
        LanceCore["lance-core"]
        LanceIndex["lance-index"]
        
        RustCrate --> Lance
        RustCrate --> LanceCore
        RustCrate --> LanceIndex
    end
    
    PyApp --> PyFFI
    JSApp --> NAPI
    JavaApp --> JNI
    
    PyFFI --> RustCrate
    NAPI --> RustCrate
    JNI --> RustCrate
```

**Diagram: Multi-Language Architecture - Unified Rust Core**

The FFI-based design provides several benefits:
- **Single implementation** of complex algorithms (vector indexing, query optimization) in Rust.
- **Consistent behavior** across Python, Node.js, and Java SDKs.
- **Performance** - core operations run at native speed regardless of language.

Sources: [Cargo.toml:1-3]() [rust/lancedb/Cargo.toml:1-50]() [python/Cargo.toml:1-15]() [nodejs/package.json:23-34]() [java/pom.xml:63-96]()

## Rust Core Implementation

The Rust core is defined as a workspace in the root `Cargo.toml`. The workspace manages dependencies for the core crate and the binding layers [Cargo.toml:1-5]().

The core `lancedb` crate provides:

| Component | Purpose | Key Sources |
|-----------|---------|-------------|
| **Database** | Unified interface for local/remote databases | [rust/lancedb/Cargo.toml:48-49]() |
| **Table** | CRUD and schema management | [rust/lancedb/Cargo.toml:44-45]() |
| **Indexing** | Vector and scalar index builders | [rust/lancedb/Cargo.toml:43-43]() |
| **Storage** | Object store integration (S3, GCS, Azure) | [rust/lancedb/Cargo.toml:121-146]() |

The crate is configured with feature flags to control optional dependencies like cloud providers and embedding providers [rust/lancedb/Cargo.toml:121-174]().

Sources: [rust/lancedb/Cargo.toml:1-174]() [Cargo.toml:1-69]()

## Python Bindings via PyO3

### FFI Layer Structure
Python bindings use **PyO3** to create a native extension module. The module is named `_lancedb` and is built as a `cdylib` [python/Cargo.toml:13-15](). The implementation bridges asynchronous Rust code using `pyo3-async-runtimes` with a multi-threaded Tokio runtime [python/Cargo.toml:31-34]() [python/Cargo.toml:40-40]().

### Build and Distribution
The Python package is built using the `pyo3-build-config` and supports the `abi3-py310` stable ABI for cross-version compatibility [python/Cargo.toml:44-47]().

### Data Marshaling
- **Apache Arrow**: Uses `arrow` with the `pyarrow` feature for zero-copy data transfer [python/Cargo.toml:18-18]().
- **Types**: Integrates `chrono` for time-series data and `serde_json` for metadata handling [python/Cargo.toml:30-30]() [python/Cargo.toml:38-38]().

Sources: [python/Cargo.toml:1-52]()

## Node.js Bindings via NAPI-RS

### FFI Layer Structure
Node.js bindings use **NAPI-RS** to generate native addons. The build process targets multiple platforms including Darwin, Linux (glibc/musl), and Windows [nodejs/package.json:23-34](). It utilizes `napi9` features and provides async support for non-blocking I/O [nodejs/Cargo.toml:26-31]().

### Distribution Model
LanceDB Node.js uses an optional dependencies pattern. The main `@lancedb/lancedb` package dynamically loads the correct native binary for the user's platform [nodejs/package.json:99-102]().

| Platform Package | Target Triple | Source |
|------------------|---------------|--------|
| `@lancedb/lancedb-darwin-arm64` | `aarch64-apple-darwin` | [nodejs/npm/darwin-arm64/package.json:2-6]() |
| `@lancedb/lancedb-linux-x64-gnu` | `x86_64-unknown-linux-gnu` | [nodejs/npm/linux-x64-gnu/package.json:2-6]() |
| `@lancedb/lancedb-linux-arm64-gnu` | `aarch64-unknown-linux-gnu` | [nodejs/npm/linux-arm64-gnu/package.json:2-6]() |

### Build System
The build uses `napi build` to produce `.node` files and `tsc` to generate TypeScript definitions [nodejs/package.json:77-83]().

Sources: [nodejs/package.json:1-112]() [nodejs/Cargo.toml:1-49]() [nodejs/npm/darwin-arm64/package.json:1-16]()

## Java SDK Integration

The Java SDK interfaces with the Lance ecosystem using a parent-child Maven project structure [java/pom.xml:7-10]().

### Direct Dependencies
The Java implementation relies on:
- `lance-core`: The underlying Rust-based engine [java/pom.xml:65-69]().
- `arrow-c-data`: Used for zero-copy memory sharing between the JVM and Rust core [java/pom.xml:81-85]().

### JNI and Arrow
Java utilizes Apache Arrow 15.0.0 for its in-memory representation, allowing it to share data buffers with the Rust core without expensive serialization [java/pom.xml:30-30]().

Sources: [java/pom.xml:1-100]()

## Version Synchronization

LanceDB maintains synchronized versions across all language bindings using `bumpversion`.

```mermaid
graph LR
    subgraph "Version Controller"
        Bump[".bumpversion.toml"]
    end
    
    subgraph "Target Files"
        Rust["rust/lancedb/Cargo.toml"]
        Node["nodejs/package.json"]
        NodeBin["nodejs/npm/*/package.json"]
        PyCargo["python/Cargo.toml"]
        Java["java/pom.xml"]
    end
    
    Bump --> Rust
    Bump --> Node
    Bump --> NodeBin
    Bump --> PyCargo
    Bump -->|Pre-commit Hook| Java
```

**Diagram: Cross-Language Version Synchronization**

The root `.bumpversion.toml` updates the version string in `rust/lancedb/Cargo.toml`, `nodejs/package.json`, and all Node.js platform-specific packages [.bumpversion.toml:55-77](). The Python version is synchronized via `python/Cargo.toml` [.bumpversion.toml:80-84](). Java versions are updated via a `mvn versions:set` hook during the bump process [.bumpversion.toml:30-37]().

Sources: [.bumpversion.toml:1-89]() [rust/lancedb/Cargo.toml:3]() [nodejs/package.json:14]() [java/pom.xml:9]() [python/Cargo.toml:3]()

---

# Page: Rust Core Components

# Rust Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deny.toml](deny.toml)
- [python/python/lancedb/expr.py](python/python/lancedb/expr.py)
- [python/python/tests/test_blob.py](python/python/tests/test_blob.py)
- [python/python/tests/test_expr.py](python/python/tests/test_expr.py)
- [python/src/expr.rs](python/src/expr.rs)
- [rust/lancedb/src/blob.rs](rust/lancedb/src/blob.rs)
- [rust/lancedb/src/connection/create_table.rs](rust/lancedb/src/connection/create_table.rs)
- [rust/lancedb/src/error.rs](rust/lancedb/src/error.rs)
- [rust/lancedb/src/expr.rs](rust/lancedb/src/expr.rs)
- [rust/lancedb/src/expr/sql.rs](rust/lancedb/src/expr/sql.rs)
- [rust/lancedb/src/lib.rs](rust/lancedb/src/lib.rs)
- [rust/lancedb/src/remote/table/blobs.rs](rust/lancedb/src/remote/table/blobs.rs)
- [rust/lancedb/src/utils/mod.rs](rust/lancedb/src/utils/mod.rs)
- [rust/lancedb/tests/blob_integration.rs](rust/lancedb/tests/blob_integration.rs)

</details>



The LanceDB Rust core (`rust/lancedb/`) provides the foundational implementation that powers all language bindings. The core is organized around several key abstractions that work together to provide a unified database interface:

- **Database trait** - Manages collections of tables and namespace operations [rust/lancedb/src/database.rs:104-267]().
- **BaseTable trait** - Provides uniform table operations across local and remote implementations [rust/lancedb/src/table.rs:514-624]().
- **Connection** - Factory for creating and managing database instances [rust/lancedb/src/connection.rs:586-634]().
- **Query System** - Executes vector search, full-text search, and SQL queries [rust/lancedb/src/query.rs:1-10]().
- **Index System** - Creates and manages vector, scalar, and full-text indices [rust/lancedb/src/index.rs:1-10]().
- **Storage Layer** - Integrates with Lance format and object stores via `ListingDatabase` [rust/lancedb/src/database/listing.rs:234-258]().
- **Expression System** - A type-safe API for building filters and projections using DataFusion [rust/lancedb/src/expr.rs:4-18]().

## Core Architecture Overview

The architecture follows a trait-based design where the `Connection` object holds an `Arc<dyn Database>`, allowing the same API to work against local files, cloud object storage, or the LanceDB Cloud service.

### System Entity Mapping
The following diagram maps high-level system components to their specific Rust code entities.

```mermaid
graph TB
    subgraph "Connection Layer"
        Connection["Connection Struct<br/>[connection.rs:586]"]
        ConnectBuilder["ConnectBuilder<br/>[connection.rs:858]"]
    end
    
    subgraph "Database Abstraction"
        Database["Database Trait<br/>[database.rs:104]"]
        ListingDB["ListingDatabase Struct<br/>[listing.rs:234]"]
        RemoteDB["RemoteDatabase Struct<br/>[remote/db.rs:191]"]
        NamespaceDB["LanceNamespaceDatabase Struct<br/>[namespace.rs:36]"]
    end
    
    subgraph "Table Abstraction"
        BaseTable["BaseTable Trait<br/>[table.rs:514]"]
        NativeTable["NativeTable Struct<br/>[table.rs:2071]"]
        RemoteTable["RemoteTable Struct<br/>[remote/table.rs:198]"]
        TableWrapper["Table Struct (Wrapper)<br/>[table.rs:629]"]
    end
    
    ConnectBuilder -- "builds" --> Connection
    Connection -- "contains" --> Database
    
    Database -. "implemented by" .-> ListingDB
    Database -. "implemented by" .-> RemoteDB
    Database -. "implemented by" .-> NamespaceDB
    
    ListingDB -- "returns" --> NativeTable
    RemoteDB -- "returns" --> RemoteTable
    NamespaceDB -- "returns" --> NativeTable
    
    NativeTable -. "implements" .-> BaseTable
    RemoteTable -. "implements" .-> BaseTable
    
    TableWrapper -- "wraps" --> BaseTable
```
Sources: [rust/lancedb/src/connection.rs:586-1044](), [rust/lancedb/src/database.rs:40-267](), [rust/lancedb/src/table.rs:514-634](), [rust/lancedb/src/remote/db.rs:191-222](), [rust/lancedb/src/database/namespace.rs:36-52]()

---

## Database Trait and Implementations

The `Database` trait [rust/lancedb/src/database.rs:104-267]() is the primary interface for table management. It abstracts away whether the tables are stored on a local disk, S3, or managed by a remote service.

### Database Trait Interface

| Method Category | Key Methods | Description |
|----------------|-------------|-------------|
| **Metadata** | `uri()`, `read_consistency()` | Returns the database URI and current consistency settings [rust/lancedb/src/database.rs:105-119](). |
| **Namespaces** | `list_namespaces()`, `create_namespace()` | Manages hierarchical organization of tables [rust/lancedb/src/database.rs:121-144](). |
| **Table Management**| `table_names()`, `create_table()`, `open_table()` | Primary CRUD operations for table entities [rust/lancedb/src/database.rs:146-216](). |
| **Advanced** | `clone_table()`, `rename_table()`, `drop_table()` | Table lifecycle and cloning operations [rust/lancedb/src/database.rs:218-266](). |

### Create Table Modes
The `CreateTableMode` enum [rust/lancedb/src/database.rs:94-102]() defines how the system handles existing tables:
- `Create`: Returns an error if the table already exists.
- `ExistOk`: Opens the existing table and ignores new data.
- `Overwrite`: Replaces the existing table with new data.

Sources: [rust/lancedb/src/database.rs:40-267]()

---

## Concrete Implementations

### ListingDatabase (OSS / Local / Cloud Storage)
The `ListingDatabase` [rust/lancedb/src/database/listing.rs:234-258]() is used for Open Source deployments. It treats subdirectories with the `.lance` extension as tables.

- **Storage Options**: Inherits storage configuration (e.g., S3 credentials) and passes them to opened tables [rust/lancedb/src/database/listing.rs:71-77]().
- **Consistency**: Implements `read_consistency_interval` to check for manifest updates from other processes [rust/lancedb/src/database/listing.rs:691-701]().
- **New Table Config**: Controls defaults for new tables, such as storage version and stable row IDs [rust/lancedb/src/database/listing.rs:48-64]().

### RemoteDatabase (LanceDB Cloud)
The `RemoteDatabase` [rust/lancedb/src/remote/db.rs:191-222]() acts as a proxy to LanceDB Cloud or Enterprise.
- **Client**: Uses `RestfulLanceDbClient` to communicate via HTTP/REST [rust/lancedb/src/remote/db.rs:192]().
- **Caching**: Maintains a `table_cache` using the `moka` crate to reduce metadata lookup latency [rust/lancedb/src/remote/db.rs:193]().

### LanceNamespaceDatabase
A specialized implementation [rust/lancedb/src/database/namespace.rs:36-52]() that delegates table management to the `lance-namespace` crate. It supports managed versioning where the namespace server handles commits instead of local file locking.

Sources: [rust/lancedb/src/database/listing.rs:234-258](), [rust/lancedb/src/remote/db.rs:191-222](), [rust/lancedb/src/database/namespace.rs:36-52]()

---

## Expression System

LanceDB provides a type-safe expression builder API [rust/lancedb/src/expr.rs:4-18]() that wraps DataFusion's expression system. This allows building filters and projections in Rust or via language bindings without manual SQL string concatenation.

### Expression Builder Entity Mapping
This diagram shows how user-facing expression calls map to the internal `DfExpr` (DataFusion Expression) structures.

```mermaid
graph LR
    subgraph "Expression API [expr.rs]"
        ColFn["col(name)"]
        LitFn["lit(value)"]
        FuncFn["func(name, args)"]
    end

    subgraph "Internal DataFusion Entities"
        DfExpr["DfExpr (datafusion_expr::Expr)"]
        ScalarUDF["ScalarUDF [expr.rs:64]"]
        Column["Column [expr.rs:38]"]
    end

    ColFn --> Column
    Column --> DfExpr
    LitFn --> DfExpr
    FuncFn --> ScalarUDF
    ScalarUDF --> DfExpr
```

### Key Features
- **Case Sensitivity**: The `col` function [rust/lancedb/src/expr.rs:37-40]() preserves identifier casing, unlike DataFusion's default which normalizes to lowercase.
- **Function Registry**: Supports common string functions like `lower`, `upper`, `contains`, and `concat` [rust/lancedb/src/expr.rs:64-82]().
- **Type Casting**: Support for explicit type casting via `expr_cast` [rust/lancedb/src/expr.rs:56-58]().

Sources: [rust/lancedb/src/expr.rs:1-94](), [python/src/expr.rs:20-143]()

---

## Blob V2 Subsystem

The Rust core includes specialized support for "Blob V2" columns [rust/lancedb/src/blob.rs:4-10](), which store large binary payloads out-of-line from the main columnar data.

### Blob Implementation Details
- **Descriptor Layout**: Queries return small descriptors (structs) rather than full bytes [rust/lancedb/src/blob.rs:6-8]().
- **BlobFile Handle**: Provides a seekable handle [rust/lancedb/src/blob.rs:29-31]() for reading blob data, with specific implementations for:
    - `Native`: Local or object store files [rust/lancedb/src/blob.rs:35]().
    - `Remote`: Seekable handles over HTTP Range requests for Cloud tables [rust/lancedb/src/remote/table/blobs.rs:93-98]().
- **Constraints**: Requires Lance file format >= 2.2 and stable row IDs [rust/lancedb/src/blob.rs:10]().

Sources: [rust/lancedb/src/blob.rs:1-93](), [rust/lancedb/src/remote/table/blobs.rs:1-108](), [rust/lancedb/tests/blob_integration.rs:112-123]()

---

## Connection Management

Connections are established using the `ConnectBuilder` [rust/lancedb/src/connection.rs:858-1044](). This builder handles URI parsing and implementation selection.

### Connection Routing Logic
The system determines the implementation based on the URI scheme [rust/lancedb/src/connection.rs:1046-1134]():

```mermaid
graph LR
    subgraph "URI Input"
        LocalPath["/tmp/my_db"]
        S3Path["s3://my-bucket/db"]
        CloudURI["db://my-cloud-db"]
    end

    subgraph "Routing Engine [connection.rs:1046]"
        Router{"Scheme Parser"}
    end

    subgraph "Core Implementation"
        Listing["ListingDatabase"]
        Remote["RemoteDatabase"]
    end

    LocalPath --> Router
    S3Path --> Router
    CloudURI --> Router

    Router -- "file:// or s3://" --> Listing
    Router -- "db://" --> Remote
```

### Connection Options
Connection configuration is handled via `DatabaseOptions` and merged storage parameters:
- **Storage Options**: Key-value pairs for object store backends (AWS, GCS, Azure) [rust/lancedb/src/connection.rs:43-61]().
- **Read Consistency**: A `Duration` interval for eventual consistency checks [rust/lancedb/src/connection.rs:839-848]().

Sources: [rust/lancedb/src/connection.rs:858-1134](), [rust/lancedb/src/database/listing.rs:66-78]()

---

# Page: Lance Format and Storage Layer

# Lance Format and Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.toml](.bumpversion.toml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [java/pom.xml](java/pom.xml)
- [nodejs/Cargo.toml](nodejs/Cargo.toml)
- [nodejs/npm/darwin-arm64/package.json](nodejs/npm/darwin-arm64/package.json)
- [nodejs/npm/linux-arm64-gnu/package.json](nodejs/npm/linux-arm64-gnu/package.json)
- [nodejs/npm/linux-x64-gnu/package.json](nodejs/npm/linux-x64-gnu/package.json)
- [nodejs/npm/win32-arm64-msvc/package.json](nodejs/npm/win32-arm64-msvc/package.json)
- [nodejs/npm/win32-x64-msvc/package.json](nodejs/npm/win32-x64-msvc/package.json)
- [nodejs/package-lock.json](nodejs/package-lock.json)
- [nodejs/package.json](nodejs/package.json)
- [python/Cargo.toml](python/Cargo.toml)
- [rust/lancedb/Cargo.toml](rust/lancedb/Cargo.toml)
- [rust/lancedb/src/io/object_store.rs](rust/lancedb/src/io/object_store.rs)
- [rust/lancedb/src/io/object_store/io_tracking.rs](rust/lancedb/src/io/object_store/io_tracking.rs)

</details>



## Purpose and Scope

This page describes the Lance columnar data format and how LanceDB uses it as its underlying storage layer. It covers the `lance-*` crate ecosystem, storage abstractions, file formats, and the manifest system. For information about how tables are organized and managed at the database level, see [Rust Core Components (2.2)](2.2). For details on Apache Arrow integration, see [Apache Arrow and DataFusion Integration (2.4)](2.4).

## Lance Format Overview

LanceDB is built on top of the **Lance format**, a modern columnar data format designed for AI/ML workloads. The Lance format provides:
- **Columnar storage** optimized for analytical queries and vector operations.
- **Zero-copy data access** through Apache Arrow integration.
- **Versioning and time-travel** through a manifest-based system.
- **Cloud-native design** with first-class support for object stores.

LanceDB consumes Lance as a set of Rust crates. The following diagram illustrates the relationship between the LanceDB core and the underlying Lance ecosystem:

### Lance Ecosystem Integration
```mermaid
graph TB
    subgraph "LanceDB Layer"
        LANCEDB["lancedb crate<br/>rust/lancedb/"]
    end
    
    subgraph "Lance Format Ecosystem"
        LANCE["lance<br/>Core dataset API"]
        LANCE_CORE["lance-core<br/>Core data structures"]
        LANCE_IO["lance-io<br/>Storage I/O"]
        LANCE_TABLE["lance-table<br/>Table management"]
        LANCE_INDEX["lance-index<br/>Vector indices"]
        LANCE_FILE["lance-file<br/>File format"]
        LANCE_ENCODING["lance-encoding<br/>Encoding/Versioning"]
    end
    
    subgraph "Foundation"
        ARROW["Apache Arrow"]
        DATAFUSION["DataFusion"]
        OBJ_STORE["object_store crate"]
    end
    
    LANCEDB --> LANCE
    LANCEDB --> LANCE_CORE
    LANCEDB --> LANCE_IO
    LANCEDB --> LANCE_TABLE
    LANCEDB --> LANCE_INDEX
    LANCEDB --> LANCE_FILE
    
    LANCE --> LANCE_CORE
    LANCE_IO --> OBJ_STORE
    LANCE_FILE --> LANCE_ENCODING
    LANCE_CORE --> ARROW
    LANCE_TABLE --> DATAFUSION
```

**Sources:** [Cargo.toml:16-29](), [rust/lancedb/Cargo.toml:37-49]()

## Storage Architecture

### ObjectStore Abstraction

Lance uses the `object_store` crate to provide a unified interface across different storage backends, including AWS S3, GCS, Azure Blob Storage, and local filesystems. LanceDB extends this with specialized wrappers for monitoring and performance.

#### Mirroring Object Store
LanceDB provides a `MirroringObjectStore` that mirrors writes to a secondary (usually low-latency) store while committing to a primary (durable) store. This is useful for mirroring writes to a local cache while maintaining the source of truth in S3 or GCS.

- **Primary Store**: Durable but potentially slow (e.g., S3). [rust/lancedb/src/io/object_store.rs:22]()
- **Secondary Store**: Fast but less durable (e.g., local NVMe). [rust/lancedb/src/io/object_store.rs:23]()
- **Logic**: Reads are routed to the primary only [rust/lancedb/src/io/object_store.rs:91-94](). Writes (except for `_latest.manifest`) go to both [rust/lancedb/src/io/object_store.rs:57-71]().

#### I/O Tracking
For observability, LanceDB includes an `IoTrackingStore` that wraps any `ObjectStore` to record metrics such as `read_iops`, `read_bytes`, `write_iops`, and `write_bytes`.

**Sources:** [rust/lancedb/src/io/object_store.rs:21-35](), [rust/lancedb/src/io/object_store/io_tracking.rs:18-36]()

### Write Progress Tracking

When data is inserted into the storage layer, LanceDB uses a `WriteProgressTracker` to monitor the flow of data. This is particularly important for remote writes where network latency and IPC overhead are factors.

### Progress Tracking Flow
```mermaid
graph LR
    subgraph "Execution Layer"
        EXEC["InsertExec / RemoteInsertExec"]
    end
    
    subgraph "Monitoring"
        TRACKER["WriteProgressTracker"]
        CB["ProgressCallback"]
    end
    
    subgraph "Storage"
        LANCE_DS["lance::Dataset"]
        REMOTE_API["Remote API"]
    end
    
    EXEC -->|"record_batch / record_bytes"| TRACKER
    TRACKER -->|"snapshot"| CB
    EXEC -->|"commit"| LANCE_DS
    EXEC -->|"stream IPC"| REMOTE_API
```

- **In-Memory Tracking**: Tracks Arrow `RecordBatch` sizes using `get_array_memory_size()`. [rust/lancedb/src/table/datafusion/insert.rs:190-191]()
- **Wire Tracking**: Tracks actual bytes sent over the wire (e.g., compressed IPC) for remote tables. [rust/lancedb/src/table/write_progress.rs:148-150]()

**Sources:** [rust/lancedb/src/table/write_progress.rs:92-116](), [rust/lancedb/src/remote/table/insert.rs:40-51]()

## Remote Storage and IPC

For remote LanceDB instances, data is streamed to the storage layer using Arrow IPC. The system uses LZ4 compression for HTTP bodies to optimize network throughput.

| Component | Role | File Reference |
|-----------|------|----------------|
| `RemoteInsertExec` | DataFusion plan for remote insertion | [rust/lancedb/src/remote/table/insert.rs:40]() |
| `stream_as_http_body` | Converts Arrow stream to HTTP Body with LZ4 compression | [rust/lancedb/src/remote/table/insert.rs:144-155]() |
| `RestfulLanceDbClient` | Handles HTTP communication with the remote storage | [rust/lancedb/src/remote/table/insert.rs:25]() |

**Sources:** [rust/lancedb/src/remote/table/insert.rs:144-185](), [rust/lancedb/Cargo.toml:70-82]()

## Data Shuffling and Temporary Storage

LanceDB includes a `Shuffler` for reorganizing data before it hits final storage, which is critical for training and indexing operations.

1. **In-Memory Shuffle**: If data fits within `max_rows_per_file`, it is shuffled using `rand::seq::SliceRandom`. [rust/lancedb/src/dataloader/permutation/shuffle.rs:107-121]()
2. **Disk-Based Shuffle**: For larger datasets, it uses `TemporaryDirectory` to write intermediate `.lance` files. [rust/lancedb/src/dataloader/permutation/shuffle.rs:131-158]()
3. **Clumping**: To improve I/O performance on cloud storage, rows can be shuffled in "clumps" rather than individually. [rust/lancedb/src/dataloader/permutation/shuffle.rs:46-50]()

**Sources:** [rust/lancedb/src/dataloader/permutation/shuffle.rs:29-62](), [rust/lancedb/src/dataloader/permutation/shuffle.rs:78-105]()

## Manifest and Transaction System

Lance uses a manifest-based system to ensure atomicity and consistency.

### Native Insert Execution
In the `InsertExec` plan (for local/native storage), the following flow occurs:
1. **Uncommitted Write**: Data is written to fragments via `InsertBuilder::execute_uncommitted_stream`. [rust/lancedb/src/table/datafusion/insert.rs:198-201]()
2. **Transaction Collection**: Each partition produces a `Transaction` containing metadata about the new fragments. [rust/lancedb/src/table/datafusion/insert.rs:111]()
3. **Atomic Commit**: The final partition merges all partial transactions and commits them to the manifest. [rust/lancedb/src/table/datafusion/insert.rs:60-70](), [rust/lancedb/src/table/datafusion/insert.rs:218-230]()

### Background Caching
To optimize metadata access (like manifest lookups) in high-latency environments, LanceDB employs a `BackgroundCache`. This cache refreshes values (like auth tokens or metadata) before they expire to avoid blocking the critical path.

- **TTL**: Total time to live. [rust/lancedb/src/utils/background_cache.rs:77]()
- **Refresh Window**: Period before expiry where a background fetch is triggered. [rust/lancedb/src/utils/background_cache.rs:78]()
- **States**: `Empty`, `Current`, or `Refreshing`. [rust/lancedb/src/utils/background_cache.rs:17-24]()

**Sources:** [rust/lancedb/src/table/datafusion/insert.rs:79-115](), [rust/lancedb/src/utils/background_cache.rs:64-80]()

## Build and Feature Configuration

LanceDB manages storage backend support through Cargo features. This allows users to include only the necessary drivers for their target environment.

| Feature | Backend Support | Dependencies |
|---------|-----------------|--------------|
| `aws` | AWS S3, DynamoDB | `lance/aws`, `object_store/aws` |
| `gcs` | Google Cloud Storage | `lance/gcp` |
| `azure` | Azure Blob Storage | `lance/azure` |
| `remote` | LanceDB Cloud / Remote | `reqwest`, `urlencoding` |

**Sources:** [rust/lancedb/Cargo.toml:121-153](), [python/Cargo.toml:50-52]()

---

# Page: Apache Arrow and DataFusion Integration

# Apache Arrow and DataFusion Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/__test__/arrow.test.ts](nodejs/__test__/arrow.test.ts)
- [nodejs/__test__/sanitize.test.ts](nodejs/__test__/sanitize.test.ts)
- [nodejs/lancedb/arrow.ts](nodejs/lancedb/arrow.ts)
- [nodejs/lancedb/sanitize.ts](nodejs/lancedb/sanitize.ts)
- [python/python/lancedb/expr.py](python/python/lancedb/expr.py)
- [python/python/tests/test_expr.py](python/python/tests/test_expr.py)
- [python/src/expr.rs](python/src/expr.rs)
- [rust/lancedb/src/expr.rs](rust/lancedb/src/expr.rs)
- [rust/lancedb/src/expr/sql.rs](rust/lancedb/src/expr/sql.rs)
- [rust/lancedb/src/remote/table/insert.rs](rust/lancedb/src/remote/table/insert.rs)
- [rust/lancedb/src/table/datafusion.rs](rust/lancedb/src/table/datafusion.rs)
- [rust/lancedb/src/table/datafusion/insert.rs](rust/lancedb/src/table/datafusion/insert.rs)
- [rust/lancedb/src/table/datafusion/scannable_exec.rs](rust/lancedb/src/table/datafusion/scannable_exec.rs)
- [rust/lancedb/src/table/datafusion/udtf/fts.rs](rust/lancedb/src/table/datafusion/udtf/fts.rs)
- [rust/lancedb/src/table/schema_evolution.rs](rust/lancedb/src/table/schema_evolution.rs)
- [rust/lancedb/src/table/update.rs](rust/lancedb/src/table/update.rs)
- [rust/lancedb/src/table/write_progress.rs](rust/lancedb/src/table/write_progress.rs)
- [rust/lancedb/src/utils/mod.rs](rust/lancedb/src/utils/mod.rs)

</details>



## Purpose and Scope

This document explains how LanceDB leverages Apache Arrow as its foundational in-memory columnar data format and DataFusion as its query execution engine. Arrow provides zero-copy data representation and interchange between components and languages, while DataFusion enables efficient SQL-like query processing, expression evaluation, and physical plan optimization.

The integration covers three primary areas:
1.  **In-Memory Representation**: Using Arrow `RecordBatch` and `Schema` for all data movement.
2.  **Expression Building**: A type-safe API for constructing filters and projections that maps directly to DataFusion `Expr` nodes.
3.  **Query Execution**: Adapting LanceDB tables into DataFusion `TableProvider` implementations for execution, including specialized nodes for writes and Full-Text Search (FTS).

---

## Apache Arrow: The In-Memory Foundation

Apache Arrow serves as the universal in-memory data representation in LanceDB. All data ingested into or retrieved from a table is handled as Arrow batches.

### RecordBatch and Stream Abstractions
LanceDB defines several core traits and types to wrap Arrow's native structures for asynchronous streaming:

*   **`RecordBatchReader`**: A synchronous iterator of Arrow batches with a fixed schema.
*   **`RecordBatchStream`**: An asynchronous stream of Arrow batches.
*   **`SendableRecordBatchStream`**: A pinned, boxed stream that is thread-safe, used throughout the query pipeline [rust/lancedb/src/utils/mod.rs:20-20]().

### Node.js Sanitization Layer
In Node.js, LanceDB implements a sanitization layer to handle multiple versions of the `apache-arrow` library. Since `arrow-js` uses `instanceof` checks, the `sanitize.ts` module ensures that input data (Tables, RecordBatches, and Fields) is converted into the specific library instance expected by the LanceDB native layer [nodejs/lancedb/sanitize.ts:4-10]().

*   **`sanitizeTable`**: Recursively recreates an Arrow Table using the target library's constructors [nodejs/lancedb/sanitize.ts:550-558]().
*   **`extractVectorBuffer`**: Extracts underlying byte buffers from typed arrays (Float32Array, etc.) to pass to Rust NAPI without precision loss [nodejs/lancedb/arrow.ts:151-170]().

**Sources:** [rust/lancedb/src/utils/mod.rs:1-20](), [nodejs/lancedb/arrow.ts:1-170](), [nodejs/lancedb/sanitize.ts:1-122]()

---

## Expression Builder API

LanceDB provides a fluent, type-safe API for building expressions. This avoids raw SQL string manipulation while maintaining the power of DataFusion's expression engine.

### Core Expression Entities
The API revolves around the `DfExpr` (an alias for `datafusion_expr::Expr`).

| Function | Role | Code Entity |
| :--- | :--- | :--- |
| `col(name)` | Creates a column reference. Preserves case-sensitivity. | `expr_col` |
| `lit(value)` | Creates a literal value expression (int, float, string, bool, Decimal) [python/src/expr.rs:161-184](). | `expr_lit` |
| `func(name, args)` | Invokes a registered scalar function (e.g., `lower`, `contains`). | `expr_func` |
| `isin(list)` | Maps to SQL `IN` operator [python/src/expr.rs:115-118](). | `isin` |

### Python Binding Implementation
The `PyExpr` class in the Rust FFI layer exposes DataFusion expressions to Python [python/src/expr.rs:26-28](). It handles complex type conversions, such as parsing Python `Decimal` objects into Arrow `Decimal128` scalars to preserve precision [python/src/expr.rs:172-181]().

### Natural Language to Code Entity Space: Expressions
The following diagram bridges user-facing Python concepts to the underlying DataFusion and Arrow entities.

```mermaid
graph TD
    subgraph "Python SDK (lancedb.expr)"
        U_COL["col('myField')"]
        U_LIT["lit(Decimal('1.5'))"]
        U_OP["expr_a & expr_b"]
    end

    subgraph "Rust FFI (python/src/expr.rs)"
        L_PYEXPR["PyExpr(DfExpr)"]
        L_LIT_FN["expr_lit()"]
        L_PARSE_DEC["parse_decimal()"]
    end

    subgraph "DataFusion / Arrow"
        DF_EXPR["datafusion_expr::Expr"]
        DF_SCALAR["ScalarValue::Decimal128"]
        A_TYPE["arrow_schema::DataType"]
    end

    U_COL -->|calls| L_PYEXPR
    U_LIT -->|calls| L_LIT_FN
    L_LIT_FN -->|uses| L_PARSE_DEC
    L_PARSE_DEC -->|creates| DF_SCALAR
    U_OP -->|maps to| DF_EXPR
    L_PYEXPR -->|wraps| DF_EXPR
    DF_EXPR -->|uses| A_TYPE
```
**Sources:** [python/src/expr.rs:26-143](), [python/src/expr.rs:161-205](), [python/python/lancedb/expr.py:71-203]()

---

## DataFusion Query Execution

LanceDB integrates with DataFusion by adapting its tables into `TableProvider` objects, allowing DataFusion to "scan" Lance data as part of a larger query plan.

### `BaseTableAdapter`
The `BaseTableAdapter` is the primary bridge. It implements `TableProvider`, enabling DataFusion to perform scans, filter pushdowns, and limit pushdowns on LanceDB tables [rust/lancedb/src/table/datafusion.rs:152-156]().

*   **Scan Request**: DataFusion calls `scan()` on the adapter. The adapter converts DataFusion `Expr` filters into LanceDB `QueryRequest` objects [rust/lancedb/src/table/datafusion.rs:200-228]().
*   **FTS Integration**: The adapter can be extended with `with_fts_query` to inject Full-Text Search scores (`_score`) into the schema [rust/lancedb/src/table/datafusion.rs:175-187]().

### Specialized Execution Plans
LanceDB implements custom physical operators for specialized operations:
*   **`InsertExec`**: Handles atomic writes to native LanceDB tables. It coordinates multiple partitions, writing uncommitted streams and performing a final commit on the last partition [rust/lancedb/src/table/datafusion/insert.rs:80-89]().
*   **`RemoteWriteExec`**: Used for streaming Arrow IPC data to remote LanceDB endpoints via HTTP [rust/lancedb/src/remote/table/insert.rs:70-92]().
*   **`MetadataEraserExec`**: DataFusion sometimes triggers bugs by maintaining batch metadata; this operator erases metadata from batches during execution [rust/lancedb/src/table/datafusion.rs:40-45]().

### Data Flow: Query Execution and Write
This diagram illustrates the flow from a high-level request down to the Arrow data stream and storage.

```mermaid
graph TD
    subgraph "Planning Layer"
        SQL["SQL Query / TableProvider"]
        ADAPTER["BaseTableAdapter"]
        UDTF["FtsTableFunction"]
    end

    subgraph "Physical Execution"
        EXEC_PLAN["ExecutionPlan"]
        INSERT_NODE["InsertExec"]
        REMOTE_NODE["RemoteWriteExec"]
    end

    subgraph "Arrow Stream"
        S_STREAM["SendableRecordBatchStream"]
        BATCH["RecordBatch"]
    end

    SQL --> ADAPTER
    UDTF -->|resolves| ADAPTER
    ADAPTER -->|creates| EXEC_PLAN
    EXEC_PLAN --> INSERT_NODE
    EXEC_PLAN --> REMOTE_NODE
    INSERT_NODE -->|produces| S_STREAM
    REMOTE_NODE -->|produces| S_STREAM
    S_STREAM -->|yields| BATCH
```
**Sources:** [rust/lancedb/src/table/datafusion.rs:39-156](), [rust/lancedb/src/table/datafusion/insert.rs:73-127](), [rust/lancedb/src/table/datafusion/udtf/fts.rs:28-51](), [rust/lancedb/src/remote/table/insert.rs:32-92]()

---

## Schema Evolution and Updates

DataFusion expressions are also used for schema modifications and data updates.

*   **`execute_add_columns`**: Uses SQL expressions to define new columns [rust/lancedb/src/table/schema_evolution.rs:99-115]().
*   **`UpdateBuilder`**: Allows users to specify a `SET` clause using SQL expressions (e.g., `column("score", "raw_score * 1.5")`) which are then evaluated by DataFusion against the existing data [rust/lancedb/src/table/update.rs:25-29]().
*   **Computed Columns**: Ensures that computed column declarations do not conflict with existing schema bindings or retyped columns [rust/lancedb/src/table/schema_evolution.rs:157-178]().

**Sources:** [rust/lancedb/src/table/schema_evolution.rs:1-187](), [rust/lancedb/src/table/update.rs:25-114]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.toml](.bumpversion.toml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [java/pom.xml](java/pom.xml)
- [nodejs/Cargo.toml](nodejs/Cargo.toml)
- [nodejs/npm/darwin-arm64/package.json](nodejs/npm/darwin-arm64/package.json)
- [nodejs/npm/linux-arm64-gnu/package.json](nodejs/npm/linux-arm64-gnu/package.json)
- [nodejs/npm/linux-x64-gnu/package.json](nodejs/npm/linux-x64-gnu/package.json)
- [nodejs/npm/win32-arm64-msvc/package.json](nodejs/npm/win32-arm64-msvc/package.json)
- [nodejs/npm/win32-x64-msvc/package.json](nodejs/npm/win32-x64-msvc/package.json)
- [nodejs/package-lock.json](nodejs/package-lock.json)
- [nodejs/package.json](nodejs/package.json)
- [python/Cargo.toml](python/Cargo.toml)
- [rust/lancedb/Cargo.toml](rust/lancedb/Cargo.toml)

</details>



## Overview

LanceDB implements a single Rust core library at [rust/lancedb/]() and exposes it to Python, Node.js, and Java through Foreign Function Interface (FFI) bindings. This architecture provides:

- **Single source of truth**: Core logic resides in Rust, preventing implementation divergence.
- **Native performance**: Critical paths execute in compiled Rust code with zero-copy data access.
- **Idiomatic APIs**: Each language wraps the Rust core with language-specific patterns and conventions.
- **Unified versioning**: Coordinated releases across SDKs ensure compatibility.

This page provides an overview of the binding architecture, FFI technologies, and cross-language patterns. For implementation details, see:
- [Python SDK](#3.1) — PyO3 FFI layer and Maturin build system.
- [Node.js SDK](#3.2) — NAPI-RS integration and platform packages.
- [Java SDK](#3.3) — JNI bindings and Maven integration.

## Binding Architecture

**Hub-and-Spoke Design**

```mermaid
graph TB
    subgraph LanguageSDKs["Language SDKs"]
        PySDK["lancedb-python<br/>Python package<br/>python/"]
        JSSDK["@lancedb/lancedb<br/>Node.js package<br/>nodejs/"]
        JavaSDK["lancedb-parent<br/>Maven artifact<br/>java/"]
    end
    
    subgraph FFILayers["FFI Binding Layers"]
        PyO3["PyO3 FFI<br/>_lancedb module<br/>python/src/"]
        NAPI["NAPI-RS FFI<br/>*.node binaries<br/>nodejs/src/"]
        JNI["JNI<br/>lancedb-jni<br/>java/lancedb-core/"]
    end
    
    subgraph RustCore["Rust Core Library"]
        CoreCrate["lancedb crate<br/>rust/lancedb/"]
        CoreAPI["Connection<br/>Database<br/>Table<br/>Query"]
    end
    
    subgraph DataLayer["Data Layer"]
        Arrow["Arrow C ABI<br/>Zero-copy interchange"]
        Lance["Lance Format<br/>lance crate"]
    end
    
    PySDK --> PyO3
    JSSDK --> NAPI
    JavaSDK --> JNI
    
    PyO3 --> CoreCrate
    NAPI --> CoreCrate
    JNI --> CoreCrate
    
    CoreCrate --> CoreAPI
    CoreCrate --> Lance
    
    PyO3 --> Arrow
    NAPI --> Arrow
    JNI --> Arrow
    CoreCrate --> Arrow
```

The three binding layers share the same Rust implementation but use different FFI technologies appropriate for their ecosystems. All data exchange occurs through Apache Arrow's C Data Interface for zero-copy performance.

**Sources:** [rust/lancedb/Cargo.toml:1-212](), [python/Cargo.toml:1-52](), [nodejs/package.json:1-112](), [java/pom.xml:1-200]()

## FFI Technologies

Each binding uses a mature FFI framework suited to its language ecosystem:

| Language | FFI Framework | Module Type | Build Tool |
|----------|---------------|-------------|------------|
| Python | PyO3 | C extension (cdylib) | Maturin |
| Node.js | NAPI-RS | Native addon (.node) | NAPI-RS CLI |
| Java | JNI | Shared library | Maven |

### Technology Comparison

**PyO3** ([python/Cargo.toml:29-34]()):
- Automatic type conversions between Rust and Python types.
- Python object lifetime management.
- Stable ABI support (`abi3-py310`) via Maturin.
- Procedural macros for ergonomic binding definitions.

**NAPI-RS** ([nodejs/package.json:23-34](), [nodejs/Cargo.toml:26-31]()):
- N-API bindings providing ABI stability across Node.js versions.
- Automatic Promise generation from Rust async functions.
- TypeScript type generation from Rust signatures.
- Cross-platform compilation targets via `napi-rs/cli`.

**JNI** ([java/pom.xml:81-85]()):
- Standard Java Native Interface for C/C++/Rust interop.
- Maven lifecycle integration for build automation.
- Native libraries embedded in JAR with platform detection.
- Manual memory management between Java and Rust heaps using `arrow-c-data`.

**Sources:** [python/Cargo.toml:29-34](), [nodejs/package.json:23-34](), [nodejs/Cargo.toml:26-31](), [java/pom.xml:81-85]()

## Data Interchange via Arrow C ABI

All language bindings use Apache Arrow's C Data Interface for zero-copy data exchange between Rust and host languages. This avoids expensive serialization and enables direct buffer sharing.

```mermaid
graph LR
    subgraph "Python Process"
        PyArrow["PyArrow<br/>RecordBatch"]
        PyO3Layer["PyO3 FFI<br/>_lancedb"]
    end
    
    subgraph "Arrow C ABI"
        ArrowArray["FFI_ArrowArray"]
        ArrowSchema["FFI_ArrowSchema"]
    end
    
    subgraph "Rust Process"
        ArrowRS["arrow-rs<br/>RecordBatch"]
        LanceDB["lancedb::Table"]
    end
    
    PyArrow -->|"export_to_c"| PyO3Layer
    PyO3Layer --> ArrowArray
    PyO3Layer --> ArrowSchema
    ArrowArray -->|"from_ffi"| ArrowRS
    ArrowSchema -->|"from_ffi"| ArrowRS
    ArrowRS --> LanceDB
    
    LanceDB --> ArrowRS
    ArrowRS -->|"to_ffi"| ArrowArray
    ArrowRS -->|"to_ffi"| ArrowSchema
    ArrowArray --> PyO3Layer
    ArrowSchema --> PyO3Layer
    PyO3Layer -->|"import_from_c"| PyArrow
```

### Arrow FFI Flow

All bindings follow the same data interchange pattern using Arrow C Data Interface:

1. **Export**: Host language converts data to `FFI_ArrowArray` and `FFI_ArrowSchema` structs.
2. **Transfer**: Raw pointers passed across FFI boundary (zero-copy).
3. **Import**: Rust reconstructs `arrow-rs` types from C structs.
4. **Process**: Rust core operates on native Arrow types.
5. **Return**: Reverse flow to return results to host language.

**Sources:** [rust/lancedb/Cargo.toml:15-22](), [python/Cargo.toml:18](), [nodejs/Cargo.toml:17-21](), [java/pom.xml:81-85]()

## Feature Parity and Configuration

The Rust core defines optional features that bindings can selectively enable based on target platform and use case requirements.

### Core Rust Features

Defined at [rust/lancedb/Cargo.toml:119-175]():

| Feature | Purpose |
|---------|---------|
| `aws` | AWS S3 and DynamoDB support. |
| `gcs` | Google Cloud Storage support. |
| `azure` | Azure Blob Storage support. |
| `remote` | LanceDB Cloud HTTP client (via `reqwest`). |
| `openai` | OpenAI embedding integration. |
| `polars` | Polars DataFrame support. |

**Sources:** [rust/lancedb/Cargo.toml:119-175]()

## Cross-Language Version Coordination

LanceDB maintains synchronized versions across all SDKs using `bumpversion` configuration. The root configuration at [.bumpversion.toml:1-89]() updates multiple files simultaneously.

```mermaid
graph TD
    BumpVersion[".bumpversion.toml<br/>Version: 0.38.0-beta.0"]
    
    RustCargo["rust/lancedb/Cargo.toml<br/>version = 0.38.0-beta.0"]
    NodeCargo["nodejs/Cargo.toml<br/>version = 0.38.0-beta.0"]
    NodePkg["nodejs/package.json<br/>version: 0.38.0-beta.0"]
    NodeBinPkgs["nodejs/npm/*/package.json<br/>glob pattern"]
    JavaPOM["java/pom.xml<br/>version: 0.38.0-beta.0"]
    
    BumpVersion -->|"[[tool.bumpversion.files]]"| RustCargo
    BumpVersion -->|"[[tool.bumpversion.files]]"| NodeCargo
    BumpVersion -->|"[[tool.bumpversion.files]]"| NodePkg
    BumpVersion -->|"glob pattern"| NodeBinPkgs
    BumpVersion -->|"pre_commit_hooks<br/>mvn versions:set"| JavaPOM
```

### Version File Updates

The root bumpversion updates Rust and Node.js at [.bumpversion.toml:55-83]():
```toml
[[tool.bumpversion.files]]
filename = "nodejs/package.json"
replace = "\"version\": \"{new_version}\","

[[tool.bumpversion.files]]
filename = "rust/lancedb/Cargo.toml"
replace = "\nversion = \"{new_version}\""
```

### Maven Version Updates

Java versions are updated via a Maven command in the pre-commit hooks at [.bumpversion.toml:30-49]():
```bash
NEW_VERSION="${BVHOOK_NEW_MAJOR}.${BVHOOK_NEW_MINOR}.${BVHOOK_NEW_PATCH}"
cd java && mvn versions:set -DnewVersion=$NEW_VERSION && mvn versions:commit
```

**Sources:** [.bumpversion.toml:1-89](), [nodejs/package.json:14](), [rust/lancedb/Cargo.toml:3](), [java/pom.xml:9]()

## Platform Support Matrix

All bindings target multiple platform combinations to ensure consistent deployment options. Node.js specifically uses a platform-package pattern.

| Platform | Architecture | Node.js Specific Package |
|----------|-------------|-------------------------|
| macOS | arm64 | `@lancedb/lancedb-darwin-arm64` |
| Linux (glibc) | x86_64 | `@lancedb/lancedb-linux-x64-gnu` |
| Linux (glibc) | arm64 | `@lancedb/lancedb-linux-arm64-gnu` |
| Windows | x86_64 | `@lancedb/lancedb-win32-x64-msvc` |

**Sources:** [nodejs/package.json:23-33](), [nodejs/npm/darwin-arm64/package.json:1-16](), [nodejs/npm/linux-x64-gnu/package.json:1-17](), [nodejs/npm/win32-x64-msvc/package.json:1-16]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nodejs.yml](.github/workflows/nodejs.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/src/lib.rs](python/src/lib.rs)

</details>



## Purpose and Scope

This document describes the Python SDK for LanceDB, which provides Python bindings to the Rust core implementation. The Python SDK offers both synchronous and asynchronous APIs for connecting to LanceDB databases, managing tables, and executing queries. This page covers the overall SDK architecture, FFI layer, connection types, and integration patterns. For specific topics, see:

- FFI Layer details: [Python FFI Layer](#3.1.1)
- Connection and database operations: [Python Connection and Database API](#3.1.2)  
- Query builders and search: [Python Query API](#3.1.3)

## Installation

The Python SDK is distributed as a binary wheel package via PyPI. The package is built as a PyO3 extension module that embeds the Rust core, providing native performance with a Python-friendly interface. The project configuration specifies dependencies such as `pyarrow`, `pydantic`, and `numpy` [python/pyproject.toml:5-14]().

```bash
pip install lancedb
```

**Sources:** [python/pyproject.toml:1-41](), [python/src/lib.rs:1-40]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Python User Code [python/lancedb/]"
        USER["User Application"]
    end
    
    subgraph "Python SDK Layer [python/lancedb/]"
        CONNECT["lancedb.connect()"]
        CONNECT_ASYNC["lancedb.connect_async()"]
        DBCONN["DBConnection interface"]
        LANCEDB_CONN["LanceDBConnection (Sync)"]
        REMOTE_CONN["RemoteDBConnection (Cloud)"]
        ASYNC_CONN["AsyncConnection"]
        LANCE_TABLE["LanceTable"]
        REMOTE_TABLE["RemoteTable"]
    end
    
    subgraph "FFI Layer (PyO3) [python/src/lib.rs]"
        PY_MODULE["#[pymodule] _lancedb"]
        PY_CONNECTION["class Connection"]
        PY_TABLE["class Table"]
        ARROW_FFI["RecordBatchStream"]
    end
    
    subgraph "Rust Core [rust/lancedb/]"
        RS_CONNECT["lancedb::connect()"]
        RS_CONNECTION["lancedb::connection::Connection"]
        RS_TABLE["lancedb::table::Table"]
    end
    
    subgraph "Background Event Loop [python/lancedb/background_loop.py]"
        LOOP["background_loop.py"]
    end
    
    USER --> CONNECT
    USER --> CONNECT_ASYNC
    
    CONNECT --> LANCEDB_CONN
    CONNECT --> REMOTE_CONN
    CONNECT_ASYNC --> ASYNC_CONN
    
    LANCEDB_CONN --> LOOP
    REMOTE_CONN --> LOOP
    
    LOOP --> PY_CONNECTION
    PY_CONNECTION --> RS_CONNECTION
    
    LANCE_TABLE --> PY_TABLE
    REMOTE_TABLE --> PY_TABLE
    PY_TABLE --> RS_TABLE
    
    ARROW_FFI -.-> PY_TABLE
    ARROW_FFI -.-> RS_TABLE
```

**Diagram: Python SDK Architecture and Component Flow**

The Python SDK uses a layered architecture:

1.  **Python API Layer**: User-facing classes and functions defined in the `lancedb` package.
2.  **FFI Bridge**: PyO3-based bindings in the `_lancedb` extension module defined in `python/src/lib.rs` [python/src/lib.rs:41-95]().
3.  **Rust Core**: The underlying Rust implementation providing database functionality.
4.  **Background Loop**: Event loop for synchronous API's async operations, ensuring non-blocking behavior for IO-heavy tasks [python/lancedb/background_loop.py:1-140]().

**Sources:** [python/src/lib.rs:41-95](), [python/pyproject.toml:101-103](), [python/lancedb/background_loop.py:1-140]()

## Entry Points and Connection Factory

The primary entry points for connecting to LanceDB are the `connect()` and `connect_async()` functions. The SDK logic determines the appropriate backend (Local vs. Remote) based on the provided URI.

```mermaid
graph LR
    CONNECT["lancedb.connect(uri)"]
    CONNECT_ASYNC["lancedb.connect_async(uri)"]
    
    subgraph "Connection Decision Logic [python/src/connection.rs]"
        DB_PROTO{"uri starts with 'db://'?"}
        NS_CLIENT{"connect_namespace_client()"}
    end
    
    REMOTE["RemoteDBConnection"]
    LOCAL["LanceDBConnection"]
    ASYNC["AsyncConnection"]
    
    CONNECT --> DB_PROTO
    DB_PROTO -->|Yes| REMOTE
    DB_PROTO -->|No| LOCAL
    
    CONNECT_ASYNC --> ASYNC
    
    LOCAL --> RS_CONNECT["_lancedb.connect()"]
    REMOTE --> RS_CONNECT
    ASYNC --> RS_CONNECT
```

**Diagram: Connection Factory Logic**

The Python module exports several connection functions from the Rust layer, including `connect`, `connect_namespace`, and `connect_namespace_client` [python/src/lib.rs:83-85](). These handle URI parsing and initialization of the underlying Rust `Connection` object [python/src/connection.rs:5-6]().

**Sources:** [python/src/lib.rs:83-85](), [python/src/connection.rs:1-10]()

## Connection Types

### DBConnection Abstract Interface

All connection types implement a standard interface for database operations. For details, see [Python Connection and Database API](#3.1.2). The `_lancedb` module exposes the core `Connection` class to Python [python/src/lib.rs:46]().

### Local/OSS vs. Remote

-   **Local Mode**: Connects to local filesystem or cloud object stores (S3, GCS, Azure). The SDK includes optional dependencies for cloud backends like `adlfs` for Azure [python/pyproject.toml:99]().
-   **Cloud Mode**: Connects to LanceDB Cloud. The FFI layer includes specialized error handling for HTTP and retry logic [python/src/error.rs:25]().

**Sources:** [python/src/lib.rs:46](), [python/pyproject.toml:99](), [python/src/error.rs:25]()

## PyO3 FFI Layer

The FFI layer bridges Python and Rust using PyO3. It exposes Rust structures as Python classes and handles the conversion of complex types like Arrow `RecordBatch` streams.

```mermaid
graph LR
    subgraph "Python Types"
        PY_OBJ["Pydantic/Pandas/Polars"]
        PY_ARROW["PyArrow RecordBatch"]
    end
    
    subgraph "PyO3 Bridge [python/src/lib.rs]"
        PY_MODULE["_lancedb module"]
        RB_STREAM["RecordBatchStream"]
        PY_EXPR["PyExpr"]
    end
    
    subgraph "Rust Types [rust/lancedb/]"
        RS_STREAM["arrow::RecordBatchStream"]
        RS_EXPR["expr::PyExpr"]
    end
    
    PY_ARROW --> RB_STREAM
    RB_STREAM --> RS_STREAM
    PY_OBJ --> PY_MODULE
    PY_EXPR --> RS_EXPR
```

**Diagram: PyO3 Type Conversion Bridge**

### Data Conversion Flow

The SDK leverages the Arrow C Data Interface for zero-copy data transfer.
-   **Streaming**: The `RecordBatchStream` class in the FFI layer allows streaming results from Rust to Python [python/src/lib.rs:59]().
-   **Expressions**: The SDK provides `expr_col`, `expr_lit`, and `expr_func` to bridge Python expressions to the Rust query engine [python/src/lib.rs:90-92]().

**Sources:** [python/src/lib.rs:59-92](), [python/src/arrow.rs:4-5](), [python/src/expr.rs:7]()

## Query API Overview

The Python SDK provides a fluent builder API for various search types. For details, see [Python Query API](#3.1.3). The FFI layer exposes several query types to Python:

-   `Query`: Base query class [python/src/lib.rs:55]().
-   `VectorQuery`: For similarity searches [python/src/lib.rs:58]().
-   `FTSQuery`: For full-text search [python/src/lib.rs:56]().
-   `HybridQuery`: For combined search strategies [python/src/lib.rs:57]().

**Sources:** [python/src/lib.rs:55-58](), [python/src/query.rs:15]()

## Build and Distribution

The build process is managed by `maturin` [python/pyproject.toml:101-107]().
-   **CI/CD**: Workflows in `.github/workflows/python.yml` handle linting (Ruff), type checking (Pyright), and testing across Linux, Mac, and Windows [python/.github/workflows/python.yml:35-231]().
-   **Wheels**: The `pypi-publish.yml` workflow builds manylinux wheels for x86_64 and aarch64, including a `lancedb-compat` variant for older CPUs [python/.github/workflows/pypi-publish.yml:30-61]().

**Sources:** [python/pyproject.toml:101-107](), [.github/workflows/python.yml:1-231](), [.github/workflows/pypi-publish.yml:1-161]()

---

# Page: Python FFI Layer

# Python FFI Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/src/arrow.rs](python/src/arrow.rs)
- [python/src/error.rs](python/src/error.rs)
- [python/src/header.rs](python/src/header.rs)
- [python/src/lib.rs](python/src/lib.rs)
- [python/src/permutation.rs](python/src/permutation.rs)
- [python/src/util.rs](python/src/util.rs)

</details>



## Purpose and Scope

This page documents the Foreign Function Interface (FFI) layer that connects Python code to the Rust core implementation of LanceDB. The FFI layer uses PyO3 to expose Rust functionality as native Python objects, handles type conversions between Python and Rust, and enables zero-copy data transfer through Apache Arrow's C FFI.

The FFI layer is implemented primarily in the `python/` directory as the `lancedb-python` crate, which compiles into the `_lancedb` extension module.

## PyO3 Framework and Build Configuration

The Python FFI layer is built using PyO3, a Rust framework for creating Python extensions. PyO3 provides proc macros for exposing Rust types and functions to Python, automatic type conversion, and error handling that maps Rust `Result` types to Python exceptions.

### Build Configuration

The Python bindings are compiled as a native extension module named `_lancedb` with the following key characteristics:

```toml
[lib]
name = "_lancedb"
crate-type = ["cdylib"]
```
[python/Cargo.toml:12-14]()

**ABI3 Compatibility**: The bindings target Python's stable ABI (ABI3) for Python 3.9+, allowing a single wheel to work across multiple Python versions:

```toml
pyo3 = { version = "0.23", features = ["extension-module", "abi3-py39"] }
```
[python/Cargo.toml:34]()

**Key Dependencies**:
- `pyo3` (0.23): Core FFI framework with extension module and ABI3 support. [python/Cargo.toml:34]()
- `pyo3-async-runtimes`: Bridges Rust's tokio runtime with Python's asyncio. [python/Cargo.toml:35-38]()
- `arrow` (53.0): Apache Arrow with PyArrow integration (`pyarrow` feature). [python/Cargo.toml:18]()
- `lancedb`: The Rust core implementation referenced via path. [python/Cargo.toml:24]()

### Build Process Flow

```mermaid
graph TB
    subgraph "Build_Time"
        CARGO["Cargo.toml<br/>Build Configuration"]
        PYO3_BUILD["pyo3-build-config<br/>Python ABI Detection"]
        RUSTC["Rust Compiler"]
        MATURIN["Maturin<br/>Build Tool"]
    end
    
    subgraph "Compilation_Artifacts"
        CDYLIB["cdylib<br/>_lancedb.so/.pyd"]
        WHEEL["Python Wheel<br/>.whl file"]
    end
    
    subgraph "Runtime"
        PYIMPORT["Python import _lancedb"]
        DLOPEN["dlopen()<br/>Load Native Module"]
        INIT["PyInit__lancedb<br/>Module Initialization"]
    end
    
    CARGO --> PYO3_BUILD
    PYO3_BUILD --> RUSTC
    RUSTC --> MATURIN
    MATURIN --> CDYLIB
    MATURIN --> WHEEL
    
    WHEEL --> PYIMPORT
    PYIMPORT --> DLOPEN
    DLOPEN --> INIT
```

The build uses `pyo3-build-config` at build time to detect the target Python ABI and generate appropriate bindings. The resulting `cdylib` (shared library) is packaged into a wheel by maturin.

Sources: [python/Cargo.toml:12-14](), [python/Cargo.toml:34-38]()

## Type Conversion Architecture

PyO3 provides bidirectional type conversion between Python and Rust through the `FromPyObject` and `IntoPy` traits. The FFI layer implements conversions for LanceDB-specific types and leverages the `arrow` crate for data structures.

### Type Conversion Diagram

```mermaid
graph LR
    subgraph "Python_Types"
        PY_NONE["None"]
        PY_STR["str"]
        PY_LIST["list"]
        PY_DICT["dict"]
        PY_ARROW["pyarrow.RecordBatch<br/>pyarrow.Schema"]
    end
    
    subgraph "FFI_Boundary"
        CONVERT["PyO3 Conversion<br/>FromPyObject/IntoPy"]
    end
    
    subgraph "Rust_Types"
        RUST_OPT["Option<T>"]
        RUST_STR["String"]
        RUST_VEC["Vec<T>"]
        RUST_MAP["HashMap<String, String>"]
        RUST_ARROW["arrow::RecordBatch"]
    end
    
    PY_NONE -->|"extract()"| CONVERT
    PY_STR -->|"extract()"| CONVERT
    PY_LIST -->|"extract()"| CONVERT
    PY_DICT -->|"extract()"| CONVERT
    PY_ARROW -->|"IntoPyArrow"| CONVERT
    
    CONVERT -->|"ToPyArrow"| PY_ARROW
    CONVERT --> RUST_OPT
    CONVERT --> RUST_STR
    CONVERT --> RUST_VEC
    CONVERT --> RUST_MAP
    CONVERT --> RUST_ARROW
```

### Arrow FFI Integration

The `RecordBatchStream` class in the Python FFI layer provides the bridge for streaming Arrow data. It wraps a Rust `SendableRecordBatchStream` and exposes it as an asynchronous iterator in Python.

**Key Components**:
- `RecordBatchStream`: A `#[pyclass]` that holds a `SchemaRef` and a `tokio::sync::Mutex` wrapping the Rust stream. [python/src/arrow.rs:18-22]()
- `__anext__`: Implements the Python async next protocol using `future_into_py`. It locks the inner Rust stream, awaits the next batch, and converts the resulting `RecordBatch` to a PyArrow object using `to_pyarrow(py)`. [python/src/arrow.rs:48-64]()

Sources: [python/src/arrow.rs:18-65](), [python/Cargo.toml:18]()

## Async Runtime Bridge

LanceDB's Rust core uses tokio for async operations, while Python uses asyncio. The `pyo3-async-runtimes` crate bridges these two runtimes.

### Async Integration Architecture

```mermaid
graph TB
    subgraph "Python_Asyncio_Runtime"
        ASYNC_CALL["await python_function()"]
        EVENT_LOOP["asyncio Event Loop"]
    end
    
    subgraph "FFI_Boundary"
        PYO3_FUTURE["crate::runtime::future_into_py"]
    end
    
    subgraph "Tokio_Runtime"
        TOKIO_SPAWN["tokio::spawn()"]
        RUST_ASYNC["async fn rust_function()"]
    end
    
    ASYNC_CALL --> EVENT_LOOP
    EVENT_LOOP --> PYO3_FUTURE
    PYO3_FUTURE --> TOKIO_SPAWN
    TOKIO_SPAWN --> RUST_ASYNC
    
    RUST_ASYNC -.->|"result"| PYO3_FUTURE
    PYO3_FUTURE -.->|"Python future"| EVENT_LOOP
```

### Implementation Patterns

The bridge is used extensively for operations like fetching the next batch from a stream or executing queries. For example, `RecordBatchStream::__anext__` uses `future_into_py` to return a Python-awaitable future that executes the Rust `next()` call on a tokio-managed stream. [python/src/arrow.rs:50-56]()

Sources: [python/Cargo.toml:35-38](), [python/src/arrow.rs:48-64]()

## Error Handling and Propagation

The `PythonErrorExt` trait is implemented to provide a consistent way to map `lancedb::error::Error` (Rust) to Python exceptions.

### Error Mapping Table

| Rust Error (`LanceError`) | Python Exception |
|---------------------------|------------------|
| `InvalidInput`, `InvalidTableName`, `TableNotFound`, `Schema`, `TableAlreadyExists` | `PyValueError` |
| `CreateDir` | `PyOSError` |
| `ObjectStore` | `PyIOError` |
| `NotSupported` | `PyNotImplementedError` |
| `Http`, `Retry` | Custom `HttpError` / `RetryError` from `lancedb.remote.errors` |
| `JobFailed`, `JobCancelled` | Custom `JobFailedError` / `JobCancelledError` from `lancedb.exceptions` |
| Default / Other | `PyRuntimeError` |

[python/src/error.rs:24-118]()

### Remote Error Handling
For remote connections, errors are imported from `lancedb.remote.errors` and instantiated with metadata like `request_id` and `status_code`. [python/src/error.rs:39-52]() If a source error exists, it is attached to the Python exception's `__cause__` attribute using the `http_from_rust_error` helper. [python/src/error.rs:54-64]()

Sources: [python/src/error.rs:1-154]()

## Module Structure and Exports

The `_lancedb` module acts as the entry point for the Python extension. It initializes logging via `env_logger` and registers all native classes and functions. [python/src/lib.rs:41-45]()

### Code-to-Entity Mapping: Module Exports

```mermaid
classDiagram
    class _lancedb {
        <<module>>
        +connect()
        +connect_namespace()
        +validate_table_name()
        +expr_col()
    }
    class Connection {
        <<pyclass>>
    }
    class Table {
        <<pyclass>>
    }
    class RecordBatchStream {
        <<pyclass>>
    }
    class Query {
        <<pyclass>>
    }
    class PyExpr {
        <<pyclass>>
    }
    class AsyncPermutationBuilder {
        <<pyclass>>
    }

    _lancedb ..> Connection : adds class
    _lancedb ..> Table : adds class
    _lancedb ..> RecordBatchStream : adds class
    _lancedb ..> PyExpr : adds class
    _lancedb ..> AsyncPermutationBuilder : adds class
```

### Key Native Classes
- **`Connection`**: Manages the lifecycle of a database connection. [python/src/lib.rs:46]()
- **`Table`**: Represents a LanceDB table and its operations. [python/src/lib.rs:48]()
- **`RecordBatchStream`**: Handles streaming results from queries. [python/src/lib.rs:59]()
- **`PyExpr`**: Represents expressions for filtering and projection. [python/src/lib.rs:73]()
- **`AsyncPermutationBuilder`**: Builder for data permutation and splitting. [python/src/lib.rs:71]()

Sources: [python/src/lib.rs:41-95]()

## Utility and Helper Layers

### Builder Wrapper
Rust's builder pattern (which often consumes `self`) is adapted for Python using `BuilderWrapper<T>`. It uses a `Mutex<Option<T>>` to store the builder and provides a `consume` method that ensures a builder is only used once, raising a `PyRuntimeError` otherwise. [python/src/util.rs:22-43]()

### Header Provider
To support dynamic authentication headers in remote connections, `PyHeaderProvider` wraps a Python object that implements a `get_headers` method. [python/src/header.rs:9-12]() It translates the Python dictionary returned by the provider into a Rust `HashMap<String, String>`. [python/src/header.rs:27-55]()

### Permutation and Splitting
The `permutation` module provides an interface for the `LancePermutationBuilder`. It allows Python users to configure data splits (random, hash-based, sequential, or calculated) and shuffling strategies before executing the build. [python/src/permutation.rs:81-217]()

Sources: [python/src/util.rs:13-43](), [python/src/header.rs:1-71](), [python/src/permutation.rs:41-217]()

## Build Artifacts and Versioning

The Python package versioning is managed via `.bumpversion.toml`, which synchronizes the version across `Cargo.toml` and other metadata files. The package version is also exposed directly in the `_lancedb` module via the `__version__` attribute, which is populated from the `CARGO_PKG_VERSION` environment variable at compile time. [python/src/lib.rs:93]()

Sources: [python/src/lib.rs:93]()

---

# Page: Python Connection and Database API

# Python Connection and Database API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/python/lancedb/background_loop.py](python/python/lancedb/background_loop.py)
- [python/python/lancedb/common.py](python/python/lancedb/common.py)
- [python/python/lancedb/db.py](python/python/lancedb/db.py)
- [python/python/lancedb/namespace.py](python/python/lancedb/namespace.py)
- [python/python/lancedb/remote/db.py](python/python/lancedb/remote/db.py)
- [python/python/tests/test_db.py](python/python/tests/test_db.py)
- [python/python/tests/test_namespace.py](python/python/tests/test_namespace.py)
- [python/python/tests/test_remote_db.py](python/python/tests/test_remote_db.py)
- [python/src/connection.rs](python/src/connection.rs)

</details>



This document covers the Python API for establishing connections to LanceDB databases and performing database-level operations. It describes the `connect()` factory function, the `DBConnection` interface, and its various implementations for local, remote, and namespace-based databases.

For information about table-level operations after establishing a connection, see [Table Operations](#5). For details on the PyO3 FFI layer that bridges Python to Rust, see [Python FFI Layer](#3.1.1).

## Overview

The Python SDK provides a unified connection interface that supports multiple deployment modes:

- **Local/OSS**: Direct filesystem or object storage access via `LanceDBConnection`.
- **Remote Cloud**: LanceDB Cloud API access via `RemoteDBConnection`.
- **Namespace-based**: Custom namespace implementations via `LanceNamespaceDBConnection`.

All connection types implement the `DBConnection` abstract interface, providing consistent methods for table management, namespace operations, and database administration.

Sources: [python/python/lancedb/db.py:79-80](), [python/python/lancedb/db.py:514-515](), [python/python/lancedb/remote/db.py:102-103](), [python/python/lancedb/namespace.py:212-213]()

## Connection Factory Functions

### Synchronous Connection

The `connect()` function is the primary entry point for establishing database connections. It automatically selects the appropriate connection implementation based on the URI scheme or the presence of namespace parameters:

Title: Connection Factory Flow
```mermaid
graph TB
    User["User Application"]
    ConnectFn["lancedb.connect()"]
    NamespaceCheck{"Namespace Parameters?"}
    URICheck{"URI Scheme?"}
    
    LocalConn["LanceDBConnection"]
    RemoteConn["RemoteDBConnection"]
    NSConn["LanceNamespaceDBConnection"]
    
    RustConnect["_lancedb.connect<br/>(Rust FFI)"]
    RemoteAPI["Remote REST API"]
    
    ListingDB["ListingDatabase<br/>(Rust)"]
    RemoteDB["RemoteDatabase<br/>(Rust)"]
    
    User -->|"connect(uri, ...)"| ConnectFn
    ConnectFn --> NamespaceCheck
    NamespaceCheck -->|"namespace_client_impl"| NSConn
    NamespaceCheck -->|"None"| URICheck
    
    URICheck -->|"db://"| RemoteConn
    URICheck -->|"file://, s3://, etc."| LocalConn
    
    LocalConn --> RustConnect
    RustConnect --> ListingDB
    
    RemoteConn --> RemoteAPI
    RemoteAPI --> RemoteDB
    
    ListingDB -.->|"returns"| LocalConn
    RemoteDB -.->|"returns"| RemoteConn
    
    LocalConn -.->|"DBConnection"| User
    RemoteConn -.->|"DBConnection"| User
    NSConn -.->|"DBConnection"| User
```

The `connect()` function performs routing to select the appropriate connection type. If `namespace_client_impl` is provided, it delegates to `connect_namespace()`. Otherwise, local URIs result in `LanceDBConnection` instances, while `db://` URIs create `RemoteDBConnection` instances.

Sources: [python/python/lancedb/db.py:514-611](), [python/python/lancedb/remote/db.py:105-180](), [python/python/lancedb/namespace.py:212-250]()

### Async Connection

The `connect_async()` function provides an asynchronous interface that returns an `AsyncConnection` wrapping the Rust connection:

| Function | Return Type | Use Case |
|----------|-------------|----------|
| `connect()` | `DBConnection` | Synchronous operations with automatic async bridging |
| `connect_async()` | `AsyncConnection` | Native async/await operations |

Both functions accept the same parameters but `connect_async()` returns a coroutine that must be awaited.

Sources: [python/python/lancedb/db.py:1061-1095]()

## Connection Parameters

### URI Schemes

The connection URI determines the storage backend and connection type:

| URI Pattern | Connection Type | Storage Backend |
|-------------|----------------|-----------------|
| `/local/path` or `file:///path` | `LanceDBConnection` | Local filesystem |
| `s3://bucket/path` | `LanceDBConnection` | AWS S3 |
| `gs://bucket/path` | `LanceDBConnection` | Google Cloud Storage |
| `az://container/path` | `LanceDBConnection` | Azure Blob Storage |
| `db://database_name` | `RemoteDBConnection` | LanceDB Cloud |

Sources: [python/python/lancedb/db.py:554-611](), [python/python/lancedb/remote/db.py:155-164]()

### Configuration Options

The `connect()` function accepts various parameters to configure the connection:

- **`read_consistency_interval`**: Controls how frequently the system checks for updates from other processes. `None` (default) means no consistency checks; `timedelta(seconds=0)` provides strong consistency. [python/python/lancedb/db.py:532-536]()
- **`storage_options`**: Dictionary of backend-specific configuration options. These are inherited by all tables but can be overridden per-table. [python/python/lancedb/db.py:541-543]()
- **`client_config`**: Used primarily for `RemoteDBConnection` to configure HTTP retries, timeouts, and headers. [python/python/lancedb/remote/db.py:112-122]()

Sources: [python/python/lancedb/db.py:514-552](), [python/python/lancedb/remote/db.py:105-165]()

## Connection Implementations

### Class Hierarchy

Title: Connection Class Relationships
```mermaid
classDiagram
    class DBConnection {
        <<abstract>>
        +table_names() Iterable~str~
        +list_tables() ListTablesResponse
        +create_table() Table
        +open_table() Table
        +drop_table()
        +list_namespaces() ListNamespacesResponse
        +create_namespace() CreateNamespaceResponse
        +drop_namespace() DropNamespaceResponse
        +describe_namespace() DescribeNamespaceResponse
    }
    
    class LanceDBConnection {
        -_conn: AsyncConnection
        -storage_options: Dict
        +__init__(uri, read_consistency_interval, storage_options, session)
        +uri: str
        +drop_database()
    }
    
    class RemoteDBConnection {
        -_conn: AsyncConnection
        -db_name: str
        -client_config: ClientConfig
        +__init__(db_url, api_key, region, host_override, ...)
    }
    
    class LanceNamespaceDBConnection {
        -_ns: LanceNamespace
        -storage_options: Dict
        +__init__(namespace, read_consistency_interval, storage_options, session)
    }
    
    class AsyncConnection {
        -_inner: Connection~Rust~
        +is_open() bool
        +close()
        +table_names() List~str~
        +create_table() NativeTable
        +open_table() NativeTable
        +drop_table()
    }
    
    DBConnection <|-- LanceDBConnection
    DBConnection <|-- RemoteDBConnection
    DBConnection <|-- LanceNamespaceDBConnection
    
    LanceDBConnection --> AsyncConnection
    RemoteDBConnection --> AsyncConnection
```

The abstract `DBConnection` class defines the standard interface. `LanceDBConnection` handles local and object storage connections, `RemoteDBConnection` manages LanceDB Cloud connections, and `LanceNamespaceDBConnection` delegates to custom namespace implementations. All synchronous implementations wrap `AsyncConnection` which bridges to Rust.

Sources: [python/python/lancedb/db.py:79-1058](), [python/python/lancedb/remote/db.py:102-560](), [python/python/lancedb/namespace.py:212-615]()

### LanceDBConnection

The `LanceDBConnection` class provides local and object storage database access:

**Initialization Flow:**
1. URI normalization and local path resolution. [python/python/lancedb/db.py:567-586]()
2. Directory creation for local paths. [python/python/lancedb/db.py:586]()
3. Async connection via `lancedb_connect()` Rust FFI. [python/python/lancedb/db.py:593-603]()
4. Wrapping in `AsyncConnection` with background event loop bridging. [python/python/lancedb/db.py:611]()

Sources: [python/python/lancedb/db.py:514-1058]()

### RemoteDBConnection

The `RemoteDBConnection` class provides LanceDB Cloud access:

**Initialization:**
- Validates `db://` URI scheme. [python/python/lancedb/remote/db.py:156-157]()
- Configures HTTP client with retry/timeout settings via `ClientConfig`. [python/python/lancedb/remote/db.py:119-153]()
- Establishes async connection to cloud API using `LOOP.run`. [python/python/lancedb/remote/db.py:170-180]()

Sources: [python/python/lancedb/remote/db.py:105-180]()

### LanceNamespaceDBConnection

The `LanceNamespaceDBConnection` class delegates to custom `LanceNamespace` implementations:

Title: Namespace Connection Flow
```mermaid
graph TB
    LanceNSConn["LanceNamespaceDBConnection"]
    NSImpl["LanceNamespace<br/>(DirectoryNamespace,<br/>RestNamespace, Custom)"]
    
    DescTable["describe_table()"]
    CreateEmpty["create_empty_table()"]
    
    TempConn["Temporary<br/>LanceDBConnection"]
    LanceTable["LanceTable"]
    
    StorageProvider["LanceNamespaceStorageOptionsProvider"]
    
    LanceNSConn -->|"delegates to"| NSImpl
    
    LanceNSConn -->|"1. get location"| DescTable
    DescTable -->|"location + storage_options"| LanceNSConn
    
    LanceNSConn -->|"or reserve new"| CreateEmpty
    CreateEmpty -->|"location + storage_options"| LanceNSConn
    
    LanceNSConn -->|"2. create with location"| TempConn
    TempConn -->|"3. create table"| LanceTable
    
    LanceNSConn -->|"4. attach"| StorageProvider
    StorageProvider -.->|"credential refresh"| NSImpl
```

The namespace connection resolves table locations through the namespace service, creates temporary `LanceDBConnection` instances for table operations, and attaches storage options providers for automatic credential refresh.

Sources: [python/python/lancedb/namespace.py:212-615](), [python/python/lancedb/namespace.py:46-49]()

## Database Operations

### Table Management

Core table operations delegate to Rust implementations through the FFI layer. 

#### create_table

Creates a new table with data or schema. It supports various data formats including pandas DataFrames, Arrow Tables, and Pydantic models.

**Modes:**
- `"create"`: Fails if table exists. [python/src/connection.rs:77]()
- `"overwrite"`: Replaces existing table. [python/src/connection.rs:78]()
- `"exist_ok"`: Opens existing table if present. [python/src/connection.rs:79]()

Sources: [python/python/lancedb/db.py:226-397](), [python/src/connection.rs:144-188]()

#### list_tables

Provides paginated table listing with proper response objects:

**Response Structure:**
- `tables`: List of table names.
- `page_token`: Token for retrieving next page.

Sources: [python/python/lancedb/db.py:228-256](), [python/src/connection.rs:124-140]()

### Namespace Operations

Namespaces provide hierarchical organization. Support varies by connection type (Local OSS vs. Cloud/Remote).

**Namespace Methods:**

- `list_namespaces`: List immediate child namespaces. [python/python/lancedb/db.py:82-108]()
- `create_namespace`: Create a new namespace. [python/python/lancedb/db.py:110-135]()
- `drop_namespace`: Drop an existing namespace. [python/python/lancedb/db.py:137-162]()

Sources: [python/python/lancedb/db.py:82-162](), [python/python/lancedb/remote/db.py:200-264]()

## Rust FFI Bridge

### Background Event Loop

LanceDB uses a background event loop to bridge synchronous Python calls with the asynchronous Rust core.

- **`BackgroundEventLoop` [python/python/lancedb/background_loop.py:11-38]()**: Initializes a new `asyncio` loop in a daemon thread.
- **`LOOP.run()` [python/python/lancedb/background_loop.py:30-36]()**: Schedules a coroutine on the background loop and waits for the result using `asyncio.run_coroutine_threadsafe`.

### Connection FFI

The connection creation flows from Python through the FFI layer into Rust:

- **`lancedb_connect()` [python/src/connection.rs:452-490]()**: PyO3 function that bridges Python parameters to the Rust `ConnectBuilder`.
- **`Connection` struct [python/src/connection.rs:35-49]()**: PyO3 class that holds the underlying Rust `LanceConnection`.

Sources: [python/src/connection.rs:35-490](), [python/python/lancedb/background_loop.py:11-39]()

## Code Entity Map

Title: Python to Rust Code Entity Mapping
```mermaid
graph TB
    subgraph "Python Module: lancedb"
        ConnectFn["connect()<br/>lancedb/db.py:514"]
        ConnectAsync["connect_async()<br/>lancedb/db.py:1061"]
    end
    
    subgraph "Python Classes: lancedb.db"
        DBConn["DBConnection<br/>db.py:79"]
        LanceConn["LanceDBConnection<br/>db.py:514"]
        AsyncConn["AsyncConnection<br/>db.py:1061"]
    end
    
    subgraph "Python Classes: lancedb.remote.db"
        RemoteConn["RemoteDBConnection<br/>remote/db.py:102"]
    end
    
    subgraph "Rust FFI: python/src/connection.rs"
        RustConnect["connect()<br/>connection.rs:452"]
        RustConnection["Connection struct<br/>connection.rs:35"]
        CreateTableFFI["Connection.create_table()<br/>connection.rs:144"]
    end
    
    subgraph "Rust Core: lancedb crate"
        RustConnCore["Connection<br/>lancedb::connection::Connection"]
        Database["Database trait<br/>lancedb::database::Database"]
    end
    
    ConnectFn -.->|"creates"| LanceConn
    ConnectFn -.->|"or creates"| RemoteConn
    ConnectAsync -.->|"creates"| AsyncConn
    
    LanceConn -->|"wraps"| AsyncConn
    RemoteConn -->|"wraps"| AsyncConn
    AsyncConn -->|"delegates to"| RustConnection
    
    RustConnection -->|"contains"| RustConnCore
    CreateTableFFI -->|"calls"| Database
```

This diagram maps the user-facing Python functions and classes to their underlying FFI and Rust implementations. The `connect()` function routes to different connection types, all of which delegate through the PyO3 FFI layer to the Rust core.

Sources: [python/python/lancedb/db.py:79-1095](), [python/python/lancedb/remote/db.py:102-180](), [python/src/connection.rs:35-490]()

---

# Page: Python Query API

# Python Query API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/lancedb/query.ts](nodejs/lancedb/query.ts)
- [nodejs/src/query.rs](nodejs/src/query.rs)
- [python/python/lancedb/pydantic.py](python/python/lancedb/pydantic.py)
- [python/python/lancedb/query.py](python/python/lancedb/query.py)
- [python/python/tests/test_fts.py](python/python/tests/test_fts.py)
- [python/python/tests/test_hybrid_query.py](python/python/tests/test_hybrid_query.py)
- [python/python/tests/test_pydantic.py](python/python/tests/test_pydantic.py)
- [python/python/tests/test_query.py](python/python/tests/test_query.py)
- [python/src/query.rs](python/src/query.rs)
- [rust/lancedb/src/query.rs](rust/lancedb/src/query.rs)

</details>



This document describes the Python query API for LanceDB, including query builders, search methods, and result handling. The query API provides a fluent interface for constructing and executing vector searches, full-text searches, hybrid searches, and plain SQL filtering operations.

For information about establishing database connections and opening tables, see [Python Connection and Database API](). For details about the underlying Rust implementation and query execution pipeline, see [Query and Search System]().

## Query Builder Architecture

LanceDB Python provides a builder pattern for constructing queries. All queries start from a `Table` object and are built up using method chaining. The query is not executed until a terminal method like `to_arrow()` or `to_pandas()` is called.

**Query Builder Class Hierarchy**

```mermaid
classDiagram
    class LanceQueryBuilder {
        <<abstract>>
        +limit(limit: int)
        +offset(offset: int)
        +select(columns)
        +where(filter: str, prefilter: bool)
        +with_row_id(with_row_id: bool)
        +to_arrow() pa.Table
        +to_pandas() pd.DataFrame
        +to_polars() pl.DataFrame
        +to_list() List[dict]
        +to_pydantic(model) List[LanceModel]
        +to_batches() pa.RecordBatchReader
        +explain_plan(verbose: bool) str
        +analyze_plan() str
    }
    
    class LanceVectorQueryBuilder {
        +distance_type(metric: str)
        +nprobes(nprobes: int)
        +minimum_nprobes(n: int)
        +maximum_nprobes(n: int)
        +distance_range(lower: float, upper: float)
        +refine_factor(factor: int)
        +ef(ef: int)
        +bypass_vector_index()
        +rerank(reranker: Reranker)
    }
    
    class LanceFtsQueryBuilder {
        +rerank(reranker: Reranker)
    }
    
    class LanceHybridQueryBuilder {
        +rerank(reranker: Reranker)
        +vector(vector)
        +text(text: str)
    }
    
    class LanceEmptyQueryBuilder {
    }
    
    LanceQueryBuilder <|-- LanceVectorQueryBuilder
    LanceQueryBuilder <|-- LanceFtsQueryBuilder
    LanceQueryBuilder <|-- LanceHybridQueryBuilder
    LanceQueryBuilder <|-- LanceEmptyQueryBuilder
```

Sources: [python/python/lancedb/query.py:544-1045]()

The abstract `LanceQueryBuilder` class defines common query operations that apply to all query types. Specialized subclasses add methods specific to vector search, full-text search, hybrid search, or plain filtering.

## Creating Queries from Tables

Queries are created through methods on the `Table` object. The `Table.search()` method is the primary entry point and automatically determines the appropriate query type based on the input.

**Query Creation Flow**

```mermaid
flowchart TD
    Table["Table"]
    search["Table.search(query, query_type)"]
    
    Table --> search
    
    search --> create["LanceQueryBuilder.create()"]
    
    create --> checkType{"query_type?"}
    
    checkType -->|"hybrid"| LanceHybridQueryBuilder
    checkType -->|"query is None"| LanceEmptyQueryBuilder
    
    checkType --> resolve["_resolve_query()"]
    
    resolve --> checkResolved{"resolved type?"}
    
    checkResolved -->|"hybrid"| LanceHybridQueryBuilder
    checkResolved -->|"str or FullTextQuery"| LanceFtsQueryBuilder
    checkResolved -->|"list or np.ndarray"| LanceVectorQueryBuilder
    
    LanceVectorQueryBuilder["LanceVectorQueryBuilder<br/>(vector search)"]
    LanceFtsQueryBuilder["LanceFtsQueryBuilder<br/>(full-text search)"]
    LanceHybridQueryBuilder["LanceHybridQueryBuilder<br/>(hybrid search)"]
    LanceEmptyQueryBuilder["LanceEmptyQueryBuilder<br/>(plain SQL)"]
```

Sources: [python/python/lancedb/query.py:544-660]()

The `query_type` parameter can be:
- `"vector"` - force vector search
- `"fts"` - force full-text search
- `"hybrid"` - force hybrid search
- `"auto"` (default) - automatically determine based on query and available embedding functions

## Common Query Builder Methods

All query builder classes inherit common methods from `LanceQueryBuilder` for controlling query parameters and executing queries.

### Query Parameters

| Method | Parameters | Description |
|--------|-----------|-------------|
| `limit()` | `limit: int` | Maximum number of results to return. Required for vector search. |
| `offset()` | `offset: int` | Number of rows to skip. Not used for vector/FTS search. |
| `select()` | `columns: List[str] \| Dict[str, str]` | Columns to return. Can be list of names or dict mapping names to SQL expressions. |
| `where()` | `where: str, prefilter: bool=True` | SQL filter clause. If `prefilter=False`, applies filter after search. |
| `with_row_id()` | `with_row_id: bool` | Include `_rowid` column in results. |

Sources: [python/python/lancedb/query.py:809-917]()

### Result Execution Methods

Queries are not executed until one of the following terminal methods is called:

| Method | Returns | Description |
|--------|---------|-------------|
| `to_arrow()` | `pa.Table` | Execute and return results as Arrow Table |
| `to_pandas()` | `pd.DataFrame` | Execute and return results as pandas DataFrame |
| `to_polars()` | `pl.DataFrame` | Execute and return results as Polars DataFrame |
| `to_list()` | `List[dict]` | Execute and return results as list of dictionaries |
| `to_pydantic()` | `List[LanceModel]` | Execute and return results as list of Pydantic models |
| `to_batches()` | `pa.RecordBatchReader` | Execute and return streaming iterator of batches |

Sources: [python/python/lancedb/query.py:691-807]()

The `to_batches()` method is useful for processing large result sets without loading everything into memory at once.

## Vector Search Queries

Vector search queries are created by passing a vector (list, numpy array, or PIL image) to `Table.search()`. The `LanceVectorQueryBuilder` class provides methods to control vector search behavior.

**Vector Search Parameters**

| Method | Parameters | Description |
|--------|-----------|-------------|
| `distance_type()` | `metric: "l2" \| "cosine" \| "dot"` | Distance metric for similarity calculation |
| `nprobes()` | `nprobes: int` | Number of IVF partitions to search (sets both min and max) |
| `minimum_nprobes()` | `n: int` | Minimum number of partitions to search |
| `maximum_nprobes()` | `n: int` | Maximum number of partitions to search with narrow filters |
| `distance_range()` | `lower: float, upper: float` | Only return results within distance bounds |
| `refine_factor()` | `factor: int` | Multiplier for refining results (fetch `limit * factor`, then refine) |
| `ef()` | `ef: int` | HNSW search list size (for HNSW indices) |
| `bypass_vector_index()` | - | Skip vector index and do brute force search |
| `rerank()` | `reranker: Reranker` | Apply reranking to results |

Sources: [python/python/lancedb/query.py:1091-1231]()

**Vector Search Execution Example**

```mermaid
sequenceDiagram
    participant User
    participant LanceVectorQueryBuilder
    participant FFI as "Rust FFI<br/>(VectorQuery)"
    participant Core as "Rust Core<br/>(LanceDbVectorQuery)"
    participant Storage
    
    User->>LanceVectorQueryBuilder: search([1.0, 2.0])
    User->>LanceVectorQueryBuilder: .distance_type("cosine")
    User->>LanceVectorQueryBuilder: .limit(10)
    User->>LanceVectorQueryBuilder: .to_arrow()
    
    LanceVectorQueryBuilder->>LanceVectorQueryBuilder: _to_rust_query()
    LanceVectorQueryBuilder->>FFI: VectorQuery.execute()
    FFI->>Core: execute_with_options()
    Core->>Storage: Read data + vector index
    Storage-->>Core: RecordBatches
    Core->>Core: Apply distance metric
    Core->>Core: Sort by distance
    Core-->>FFI: SendableRecordBatchStream
    FFI-->>LanceVectorQueryBuilder: RecordBatchStream
    LanceVectorQueryBuilder->>LanceVectorQueryBuilder: Collect batches
    LanceVectorQueryBuilder-->>User: pa.Table
```

Sources: [python/python/lancedb/query.py:1233-1305](), [python/src/query.rs:505-700]()

## Full-Text Search Queries

Full-text search queries are created by passing a string to `Table.search()` when FTS indices exist, or by explicitly using `query_type="fts"`. LanceDB supports several full-text query types with BM25 ranking.

**Full-Text Query Type Hierarchy**

```mermaid
classDiagram
    class FullTextQuery {
        <<abstract>>
        +query_type() FullTextQueryType
        +to_json() str
        +__and__(other) FullTextQuery
        +__or__(other) FullTextQuery
    }
    
    class MatchQuery {
        +query: str
        +column: str
        +boost: float
        +fuzziness: int
        +max_expansions: int
        +operator: FullTextOperator
        +prefix_length: int
    }
    
    class PhraseQuery {
        +query: str
        +column: str
        +slop: int
    }
    
    class BoostQuery {
        +positive: FullTextQuery
        +negative: FullTextQuery
        +negative_boost: float
    }
    
    class MultiMatchQuery {
        +query: str
        +columns: List[str]
        +boosts: Optional[List[float]]
        +operator: FullTextOperator
    }
    
    class BooleanQuery {
        +queries: List[Tuple[Occur, FullTextQuery]]
    }
    
    FullTextQuery <|-- MatchQuery
    FullTextQuery <|-- PhraseQuery
    FullTextQuery <|-- BoostQuery
    FullTextQuery <|-- MultiMatchQuery
    FullTextQuery <|-- BooleanQuery
    
    BoostQuery --> "2" FullTextQuery : contains
    BooleanQuery --> "*" FullTextQuery : contains
```

Sources: [python/python/lancedb/query.py:95-318]()

### Full-Text Query Types

**MatchQuery** - Basic text matching with fuzzy search support:
- `fuzziness` - edit distance for fuzzy matching (0=exact, 1-2 for fuzzy) [python/python/lancedb/query.py:217]()
- `operator` - `AND` requires all terms, `OR` requires any term [python/python/lancedb/query.py:219]()
- `boost` - multiplier for relevance scores [python/python/lancedb/query.py:216]()

**PhraseQuery** - Match exact phrases:
- `slop` - maximum number of positions terms can be apart [python/python/lancedb/query.py:241]()

**MultiMatchQuery** - Search across multiple columns:
- `boosts` - per-column relevance boosts [python/python/lancedb/query.py:270]()
- `operator` - applied to each column individually [python/python/lancedb/query.py:271]()

**BooleanQuery** - Combine queries with boolean logic:
- Uses `Occur.MUST`, `Occur.SHOULD`, `Occur.MUST_NOT` for each sub-query [python/python/lancedb/query.py:109-112]()
- Supports combining with `&` (AND) and `|` (OR) operators [python/python/lancedb/query.py:147-178]()

**BoostQuery** - Boost/demote based on secondary query:
- `positive` query provides base results [python/python/lancedb/query.py:253]()
- `negative` query reduces scores by `negative_boost` factor [python/python/lancedb/query.py:254-255]()

Sources: [python/python/lancedb/query.py:179-318]()

### FTS Query Execution

```mermaid
flowchart LR
    User["User"] --> create["LanceFtsQueryBuilder.create()"]
    
    create --> buildFTS["Build FullTextQuery"]
    
    buildFTS --> execute["to_arrow()"]
    
    execute --> toRust["_to_rust_fts_query()"]
    
    toRust --> ffi["FFI: FTSQuery.execute()"]
    
    ffi --> core["Rust: full_text_search()"]
    
    core --> tantivy["Tantivy FTS Engine"]
    
    tantivy --> score["BM25 Scoring"]
    
    score --> results["Sorted Results"]
    
    results --> stream["RecordBatchStream"]
    
    stream --> collect["Collect to Arrow"]
    
    collect --> User
```

Sources: [python/python/lancedb/query.py:1307-1428](), [python/src/query.rs:701-899]()

## Hybrid Search Queries

Hybrid search combines vector similarity search with full-text search, allowing queries like "find documents similar to this vector AND containing this text". Results from both searches are merged and optionally reranked.

**Hybrid Query Architecture**

```mermaid
flowchart TB
    Input["Hybrid Query Input"]
    
    Input --> vecPath["Vector Search Path"]
    Input --> ftsPath["FTS Search Path"]
    
    vecPath --> vecIndex["Vector Index<br/>(IVF-PQ/HNSW)"]
    ftsPath --> ftsIndex["FTS Index<br/>(Tantivy)"]
    
    vecIndex --> vecResults["Vector Results<br/>(with _distance)"]
    ftsIndex --> ftsResults["FTS Results<br/>(with _score)"]
    
    vecResults --> merge["Merge Results"]
    ftsResults --> merge
    
    merge --> norm["Normalize Scores<br/>(Rank or Score)"]
    
    norm --> rerank{"Reranker?"}
    
    rerank -->|Yes| rerankerNode["Reranker<br/>(RRF/Linear/CrossEncoder)"]
    rerank -->|No| final["Final Results"]
    
    rerankerNode --> final
```

Sources: [python/python/lancedb/query.py:1430-1552](), [rust/lancedb/src/query.rs:1-671]()

### Creating Hybrid Queries

Hybrid queries can be created in several ways:

1. **Automatic**: Pass string to `Table.search()` when both embedding function and FTS index exist
2. **Explicit**: Use `query_type="hybrid"`
3. **Builder methods**: Use `vector()` and `text()` methods on hybrid builder [python/python/lancedb/query.py:1463-1490]()

The `LanceHybridQueryBuilder` provides:
- `vector()` - set or update query vector [python/python/lancedb/query.py:1463]()
- `text()` - set or update query text [python/python/lancedb/query.py:1477]()
- `rerank()` - apply reranking strategy [python/python/lancedb/query.py:1505]()

Sources: [python/python/lancedb/query.py:1430-1552]()

### Score Normalization

Hybrid search requires normalizing scores from different sources. Two methods are available:

| Method | Description |
|--------|-------------|
| `"rank"` | Convert scores to ranks (1st place, 2nd place, etc.), then normalize |
| `"score"` | Normalize raw scores directly using min-max normalization |

The default reranker is `RRFReranker` (Reciprocal Rank Fusion) which works well without tuning [python/python/lancedb/rerankers/rrf.py:1-48]().

Sources: [python/python/lancedb/query.py:1505-1552](), [python/python/lancedb/rerankers/rrf.py]()

## FFI Layer Integration

The Python query API is implemented using PyO3 FFI bindings to the Rust core. The mapping between Python and Rust types is handled by wrapper classes.

**Python to Rust Query Mapping**

```mermaid
flowchart TB
    subgraph Python["Python Layer"]
        PyQuery["Query<br/>(pydantic model)"]
        PyLanceQueryBuilder["LanceQueryBuilder"]
        PyVectorQueryBuilder["LanceVectorQueryBuilder"]
        PyFtsQueryBuilder["LanceFtsQueryBuilder"]
        PyHybridQueryBuilder["LanceHybridQueryBuilder"]
    end
    
    subgraph FFI["FFI Layer<br/>(python/src/query.rs)"]
        RustQuery["Query<br/>(PyClass)"]
        RustVectorQuery["VectorQuery<br/>(PyClass)"]
        RustFTSQuery["FTSQuery<br/>(PyClass)"]
        RustHybridQuery["HybridQuery<br/>(PyClass)"]
        PyQueryRequest["PyQueryRequest<br/>(serialized)"]
    end
    
    subgraph RustCore["Rust Core<br/>(rust/lancedb/src/query.rs)"]
        LanceDbQuery["LanceDbQuery"]
        LanceDbVectorQuery["LanceDbVectorQuery"]
        FTSQueryCore["FullTextSearchQuery"]
        HybridQueryCore["HybridQuery"]
        QueryRequest["QueryRequest"]
    end
    
    PyLanceQueryBuilder --> RustQuery
    PyVectorQueryBuilder --> RustVectorQuery
    PyFtsQueryBuilder --> RustFTSQuery
    PyHybridQueryBuilder --> RustHybridQuery
    
    PyQuery --> PyQueryRequest
    
    RustQuery --> LanceDbQuery
    RustVectorQuery --> LanceDbVectorQuery
    RustFTSQuery --> FTSQueryCore
    RustHybridQuery --> HybridQueryCore
    PyQueryRequest --> QueryRequest
```

Sources: [python/src/query.rs:1-900](), [python/python/lancedb/query.py:225-542]()

### Key FFI Conversions

**Query Vectors**: Python lists/numpy arrays are converted to Arrow arrays at the FFI boundary [python/python/lancedb/query.py:68-93]():
- Python: `List[float]`, `np.ndarray`, `pa.Array`
- Rust: `Arc<dyn Array>` (Arrow array) [python/src/query.rs:164-180]()

**Full-Text Queries**: Python pydantic dataclasses are converted to Rust enums [python/src/query.rs:46-127]():
- Python: `MatchQuery`, `PhraseQuery`, etc. (dataclasses)
- Rust: `FtsQuery` enum with variants

**Query Results**: Rust streams are converted to Python iterators:
- Rust: `SendableRecordBatchStream` [rust/lancedb/src/query.rs:28]()
- Python: `RecordBatchStream` (AsyncRecordBatchReader) [python/python/lancedb/arrow.py:35]()

Sources: [python/src/query.rs:48-204](), [python/python/lancedb/query.py:68-93]()

### Async FFI Execution

Query execution is asynchronous in Rust but exposed synchronously in Python through the background event loop:

```mermaid
sequenceDiagram
    participant Python as "Python<br/>(sync)"
    participant FFI as "FFI<br/>(query.rs)"
    participant Loop as "Background<br/>Event Loop"
    participant Rust as "Rust Core<br/>(async)"
    
    Python->>FFI: to_arrow()
    FFI->>FFI: _to_rust_query()
    FFI->>Loop: run_on_background_loop()
    Loop->>Rust: execute_with_options()
    Rust->>Rust: Async query execution
    Rust-->>Loop: SendableRecordBatchStream
    Loop->>Loop: Collect batches
    Loop-->>FFI: Vec<RecordBatch>
    FFI->>FFI: Concatenate batches
    FFI-->>Python: pa.Table
```

Sources: [python/python/lancedb/query.py:1233-1305](), [python/src/query.rs:460-557](), [python/python/lancedb/background_loop.py]()

The `background_loop` module provides a global Tokio runtime that handles async operations from the sync Python API [python/python/lancedb/background_loop.py:32]().

## Query Introspection

LanceDB provides methods to inspect and debug query execution without running the full query.

### Explain Plan

The `explain_plan()` method returns a string representation of the DataFusion physical execution plan [python/python/lancedb/query.py:919-946]():

```python
plan = table.search([1.0, 2.0]).limit(10).explain_plan(verbose=True)
# Returns:
# ProjectionExec: expr=[vector@0 as vector, _distance@2 as _distance]
#   GlobalLimitExec: skip=0, fetch=10
#     FilterExec: _distance@2 IS NOT NULL
#       SortExec: TopK(fetch=10), expr=[_distance@2 ASC NULLS LAST]
#         KNNVectorDistance: metric=l2
#           LanceRead: uri=..., projection=[vector], ...
```

Sources: [python/python/lancedb/query.py:919-946](), [python/src/query.rs:480-498]()

### Analyze Plan

The `analyze_plan()` method executes the query and returns the plan annotated with runtime metrics [python/python/lancedb/query.py:948-986]():

```python
plan = table.search([1.0, 2.0]).limit(10).analyze_plan()
# Returns plan with metrics like:
# - output_rows=10
# - elapsed_compute=1.23ms
# - bytes_read=4096
# - iops=5
```

This is useful for identifying performance bottlenecks and verifying index usage [python/src/query.rs:490-498]().

Sources: [python/python/lancedb/query.py:948-986](), [python/src/query.rs:490-498]()

## Query Object Serialization

The `Query` pydantic model provides a serializable representation of queries [python/python/lancedb/query.py:338-542](). This is useful for logging queries and passing them between services.

The `to_query_object()` method converts a builder to a `Query` object [python/python/lancedb/query.py:1036-1044]():

```python
builder = table.search([1.0, 2.0]).limit(10).where("age > 18")
query_obj = builder.to_query_object()
# Query object contains:
# - vector: List[float]
# - vector_column: str
# - filter: str
# - limit: int
# - distance_type: str
# - etc.
```

Sources: [python/python/lancedb/query.py:338-542](), [python/python/lancedb/query.py:1036-1044]()

The `Query` class uses Pydantic for validation and serialization, with custom validators for query vectors to support multiple input types (lists, numpy arrays, Arrow arrays) [python/python/lancedb/query.py:68-93]().

---

# Page: Node.js SDK

# Node.js SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.toml](.bumpversion.toml)
- [docs/src/js/globals.md](docs/src/js/globals.md)
- [nodejs/Cargo.toml](nodejs/Cargo.toml)
- [nodejs/lancedb/index.ts](nodejs/lancedb/index.ts)
- [nodejs/npm/darwin-arm64/package.json](nodejs/npm/darwin-arm64/package.json)
- [nodejs/npm/linux-arm64-gnu/package.json](nodejs/npm/linux-arm64-gnu/package.json)
- [nodejs/npm/linux-x64-gnu/package.json](nodejs/npm/linux-x64-gnu/package.json)
- [nodejs/npm/win32-arm64-msvc/package.json](nodejs/npm/win32-arm64-msvc/package.json)
- [nodejs/npm/win32-x64-msvc/package.json](nodejs/npm/win32-x64-msvc/package.json)
- [nodejs/package.json](nodejs/package.json)
- [rust/lancedb/Cargo.toml](rust/lancedb/Cargo.toml)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the Node.js SDK for LanceDB, which exposes the Rust core functionality through N-API FFI bindings to provide a native TypeScript/JavaScript API. The SDK is distributed as `@lancedb/lancedb` on NPM with platform-specific native addons.

For details on the FFI layer and native module compilation, see [Node.js FFI and Native Modules](#3.2.1). For Arrow data conversion and sanitization utilities, see [Node.js Arrow Data Handling](#3.2.2). For general multi-language architecture concepts, see [Multi-Language Design](#2.1).

## Architecture Overview

The Node.js SDK consists of three main layers: the TypeScript API layer, the N-API FFI bridge, and the underlying Rust core. The TypeScript code provides an idiomatic JavaScript interface while delegating all heavy operations to native Rust code.

Title: Node.js SDK Architecture
```mermaid
graph TB
    subgraph "User Application"
        APP["JavaScript/TypeScript<br/>Application Code"]
    end
    
    subgraph "TypeScript API Layer"
        CONNECT["connect()"]
        CONN["Connection"]
        TABLE["Table"]
        QUERY["Query/VectorQuery"]
        ARROW_UTILS["Arrow Utilities<br/>makeArrowTable()"]
        EMB["Embedding Functions<br/>embedding namespace"]
    end
    
    subgraph "N-API FFI Bridge"
        NATIVE["lancedb-nodejs crate<br/>cdylib"]
    end
    
    subgraph "Rust Core"
        LANCEDB["lancedb crate<br/>Database/Table/Query"]
    end
    
    APP --> CONNECT
    APP --> ARROW_UTILS
    CONNECT --> CONN
    CONN --> TABLE
    TABLE --> QUERY
    ARROW_UTILS --> EMB
    
    CONNECT --> NATIVE
    CONN --> NATIVE
    TABLE --> NATIVE
    QUERY --> NATIVE
    
    NATIVE --> LANCEDB
```

Sources: [nodejs/package.json:1-112](), [nodejs/Cargo.toml:1-49](), [rust/lancedb/Cargo.toml:1-212]()

## Package Structure and Distribution

The SDK is distributed as a main package (`@lancedb/lancedb`) with optional platform-specific packages that contain native binaries. The build system uses `napi-rs` to compile native addons for each supported platform.

Title: Package Distribution and Native Targets
```mermaid
graph TB
    subgraph "NPM Registry"
        MAIN["@lancedb/lancedb<br/>Main Package"]
        DARWIN_ARM["@lancedb/lancedb-darwin-arm64"]
        LINUX_X64_GNU["@lancedb/lancedb-linux-x64-gnu"]
        LINUX_ARM_GNU["@lancedb/lancedb-linux-arm64-gnu"]
        WIN_X64["@lancedb/lancedb-win32-x64-msvc"]
        WIN_ARM["@lancedb/lancedb-win32-arm64-msvc"]
    end
    
    MAIN -.->|optionalDependencies| DARWIN_ARM
    MAIN -.->|optionalDependencies| LINUX_X64_GNU
    MAIN -.->|optionalDependencies| LINUX_ARM_GNU
    MAIN -.->|optionalDependencies| WIN_X64
    MAIN -.->|optionalDependencies| WIN_ARM
    
    DARWIN_ARM --> N_DARWIN_ARM["lancedb.darwin-arm64.node"]
    LINUX_X64_GNU --> N_LINUX_X64_GNU["lancedb.linux-x64-gnu.node"]
    LINUX_ARM_GNU --> N_LINUX_ARM_GNU["lancedb.linux-arm64-gnu.node"]
    WIN_X64 --> N_WIN_X64["lancedb.win32-x64-msvc.node"]
    WIN_ARM --> N_WIN_ARM["lancedb.win32-arm64-msvc.node"]
```

| Package | Platforms | Contents |
|---------|-----------|----------|
| `@lancedb/lancedb` | All | TypeScript source, type definitions, main entry point [nodejs/package.json:2-22]() |
| `@lancedb/lancedb-darwin-arm64` | macOS ARM64 | Native binary for Apple Silicon [nodejs/npm/darwin-arm64/package.json:2-7]() |
| `@lancedb/lancedb-linux-x64-gnu` | Linux x64 (glibc) | Native binary for x64 Linux [nodejs/npm/linux-x64-gnu/package.json:2-7]() |
| `@lancedb/lancedb-linux-arm64-gnu` | Linux ARM64 (glibc) | Native binary for ARM64 Linux [nodejs/npm/linux-arm64-gnu/package.json:2-7]() |
| `@lancedb/lancedb-win32-x64-msvc` | Windows x64 | Native binary for Windows x64 [nodejs/npm/win32-x64-msvc/package.json:2-7]() |
| `@lancedb/lancedb-win32-arm64-msvc` | Windows ARM64 | Native binary for Windows ARM64 [nodejs/npm/win32-arm64-msvc/package.json:2-12]() |

Sources: [nodejs/package.json:23-34](), [nodejs/npm/darwin-arm64/package.json:1-16](), [nodejs/npm/linux-x64-gnu/package.json:1-17](), [nodejs/npm/win32-x64-msvc/package.json:1-16](), [nodejs/npm/win32-arm64-msvc/package.json:1-22]()

## Core API Components

The SDK provides several key classes and functions that form the primary user-facing API, wrapping the native `_NativeTable` and connection logic.

Title: Node.js API Entity Map
```mermaid
graph LR
    subgraph "TypeScript Space"
        TS_CONN["Connection<br/>class"]
        TS_TABLE["Table<br/>class"]
        TS_QUERY["Query<br/>class"]
    end

    subgraph "Native FFI Space"
        N_CONN["Connection<br/>from ./native.js"]
        N_TABLE["Table<br/>from ./native.js"]
        N_SESSION["Session<br/>from ./native.js"]
    end

    TS_CONN --> N_CONN
    TS_TABLE --> N_TABLE
    TS_CONN --> N_SESSION
```

### Connection and Table Operations

The SDK entry point `connect` establishes a connection to a local or remote database [nodejs/lancedb/index.ts:289-300](). 

- **Connection**: Managed via the `Connection` class, which handles table creation, opening, and namespace management [nodejs/lancedb/index.ts:74-87]().
- **Table**: Represents a collection of records. Supports `add`, `update`, `delete`, `query`, and `mergeInsert` [nodejs/lancedb/index.ts:132-152]().
- **Querying**: Supports vector search, full-text search (FTS), and SQL filtering through the `Query` and `VectorQuery` builders [nodejs/lancedb/index.ts:98-117]().

Sources: [nodejs/lancedb/index.ts:1-251](), [docs/src/js/globals.md:1-156]()

## Arrow Integration and Data Handling

The SDK heavily leverages Apache Arrow for efficient columnar data representation. It includes utilities to convert JavaScript objects to Arrow tables and vice versa.

### makeArrowTable Function

The `makeArrowTable()` function converts JavaScript objects or iterables into Arrow tables with intelligent type inference [nodejs/lancedb/index.ts:68-72](). It supports peer dependencies for `apache-arrow` versions 15 through 18 [nodejs/package.json:52-55](), [nodejs/package.json:105]().

### Sanitization and Utilities

The SDK provides utilities for SQL string generation (`IntoSql`) and bit packing (`packBits`) for boolean masks [nodejs/lancedb/index.ts:178]().

For details on Arrow handling, see [Node.js Arrow Data Handling](#3.2.2).

Sources: [nodejs/lancedb/index.ts:67-72](), [nodejs/package.json:103-106]()

## Embedding and Reranking

The SDK includes a dedicated namespace for embedding functions and rerankers to support multimodal AI workflows.

- **Embedding Functions**: Available under the `embedding` namespace, with specific support for OpenAI and Transformers [nodejs/package.json:18-20](), [nodejs/lancedb/index.ts:165]().
- **Rerankers**: Available under the `rerankers` namespace for hybrid search result optimization [nodejs/lancedb/index.ts:168]().

Sources: [nodejs/lancedb/index.ts:165-168](), [nodejs/package.json:18-21]()

## Build and Compilation

The SDK uses a two-stage build process:

1. **Native Module Compilation**: Uses `napi build` to compile the `lancedb-nodejs` Rust crate into a `.node` binary [nodejs/package.json:77-79](). The crate is defined as a `cdylib` to be consumed by the Node.js runtime [nodejs/Cargo.toml:13]().
2. **TypeScript Compilation**: Uses `tsc` to compile source files and generates type definitions [nodejs/package.json:80-82]().

**Build Scripts:**
- `pnpm build`: Compiles both native and TypeScript code [nodejs/package.json:80]().
- `pnpm build:release`: Generates optimized release binaries for distribution [nodejs/package.json:79]().
- `pnpm artifacts`: Collects N-API artifacts for multi-platform distribution [nodejs/package.json:76]().

Sources: [nodejs/package.json:75-94](), [nodejs/Cargo.toml:1-15]()

---

# Page: Node.js FFI and Native Modules

# Node.js FFI and Native Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.toml](.bumpversion.toml)
- [nodejs/Cargo.toml](nodejs/Cargo.toml)
- [nodejs/npm/darwin-arm64/package.json](nodejs/npm/darwin-arm64/package.json)
- [nodejs/npm/linux-arm64-gnu/package.json](nodejs/npm/linux-arm64-gnu/package.json)
- [nodejs/npm/linux-arm64-musl/package.json](nodejs/npm/linux-arm64-musl/package.json)
- [nodejs/npm/linux-x64-gnu/package.json](nodejs/npm/linux-x64-gnu/package.json)
- [nodejs/npm/linux-x64-musl/package.json](nodejs/npm/linux-x64-musl/package.json)
- [nodejs/npm/win32-arm64-msvc/package.json](nodejs/npm/win32-arm64-msvc/package.json)
- [nodejs/npm/win32-x64-msvc/package.json](nodejs/npm/win32-x64-msvc/package.json)
- [nodejs/package.json](nodejs/package.json)
- [rust/lancedb/Cargo.toml](rust/lancedb/Cargo.toml)

</details>



## Purpose and Scope

This document explains the Foreign Function Interface (FFI) layer and native module architecture that connects the Node.js/TypeScript SDK to the Rust core implementation. It covers the N-API binding system, native addon compilation process, platform-specific binary packaging, and the build infrastructure that produces distributable Node.js packages.

For information about the higher-level Node.js API design and Arrow data handling, see [Node.js Arrow Data Handling](3.2.2). For the Rust core components that these bindings expose, see [Rust Core Components](2.2).

## FFI Architecture Overview

The Node.js bindings use N-API (Node API) through the `napi-rs` framework to create native addons that interface with the Rust core. This provides a stable ABI across Node.js versions and enables efficient data transfer between the V8 engine and Rust.

### N-API Bridge Layer

The following diagram illustrates the data flow and component relationships between the JavaScript runtime and the Rust implementation.

```mermaid
graph TB
    subgraph "Node.js Runtime"
        JS["JavaScript/TypeScript Code<br/>lancedb/connection.ts"]
        NAPI_JS["napi-rs JS Stubs<br/>native.js"]
        NODE_ADDON["Native Addon<br/>lancedb.node"]
    end
    
    subgraph "napi-rs Framework"
        NAPI_MACRO["#[napi] Macros<br/>napi-derive"]
        NAPI_RT["NAPI Runtime<br/>Type Conversion"]
        NAPI_ASYNC["Async Runtime<br/>Tokio Integration"]
    end
    
    subgraph "Rust Implementation"
        NODEJS_CRATE["lancedb-nodejs crate<br/>nodejs/Cargo.toml"]
        CORE["lancedb crate<br/>rust/lancedb/Cargo.toml"]
        ARROW_FFI["Arrow IPC/FFI<br/>arrow-ipc"]
    end
    
    JS -->|"Calls"| NAPI_JS
    NAPI_JS -->|"Loads"| NODE_ADDON
    NODE_ADDON -->|"Exposes"| NAPI_MACRO
    NAPI_MACRO -->|"Binds"| NAPI_RT
    NAPI_RT -->|"Invokes"| NODEJS_CRATE
    NAPI_ASYNC -->|"Polls"| NODEJS_CRATE
    NODEJS_CRATE -->|"Wraps"| CORE
    NODEJS_CRATE -->|"Serializes"| ARROW_FFI
```

**Sources:** [nodejs/Cargo.toml:24-31](), [nodejs/package.json:23-34](), [nodejs/package.json:76-79]()

## Native Module Structure

### Cargo Configuration

The Node.js bindings are defined in the `lancedb-nodejs` Rust crate, configured as a `cdylib` to produce the shared library required by Node.js.

**Sources:** [nodejs/Cargo.toml:1-13]()

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `crate-type` | `["cdylib"]` | Produces a dynamic library (`.node` file) |
| `napi` version | `3.8.3` | N-API binding framework |
| `napi` features | `["napi9", "async", "chrono_date", "serde-json"]` | Support for N-API v9, Promise-based async, and serialization |
| `napi-build` | `2.3.1` | Build-time script for generating N-API headers |

**Sources:** [nodejs/Cargo.toml:12-34](), [nodejs/Cargo.toml:43-44]()

### Native Dependencies

The `lancedb-nodejs` crate relies on specific native library configurations to ensure compatibility across environments, such as static linking for `lzma-sys` to avoid runtime dynamic linking issues common in DataFusion integrations.

**Sources:** [nodejs/Cargo.toml:35-36](), [nodejs/Cargo.toml:39-41]()

### Feature Flags

The `lancedb-nodejs` crate exposes features that correspond to the underlying `lancedb` core capabilities, such as cloud storage backends and remote client support.

**Sources:** [nodejs/Cargo.toml:46-49]()

| Feature | Enables |
|---------|---------|
| `default` | `remote`, `aws`, `gcs`, `azure`, `dynamodb`, `oss`, `huggingface`, `goosefs`, `metrics-otel` |
| `remote` | Enables the `RemoteDatabase` client via `lancedb/remote` |
| `fp16kernels` | Accelerated kernels for half-precision float operations |

## Native Entity Mapping

The following diagram bridges the JavaScript API names to their corresponding Rust N-API implementation entities and the underlying Rust Core components.

```mermaid
graph LR
    subgraph "JavaScript (@lancedb/lancedb)"
        JS_CONN["class Connection"]
        JS_CREATE["createTable()"]
        JS_SESS["class Session"]
    end

    subgraph "Rust N-API (lancedb-nodejs)"
        R_CONN["struct Connection"]
        R_CREATE["fn create_table()"]
        R_SESS["struct Session"]
        R_OPTS["struct ConnectionOptions"]
    end

    subgraph "Rust Core (lancedb)"
        C_CONN["trait Connection"]
        C_DB["trait Database"]
        C_SESS["struct Session"]
    end

    JS_CONN -.->|"Binds to"| R_CONN
    JS_SESS -.->|"Binds to"| R_SESS
    JS_CREATE -.->|"Invokes"| R_CREATE
    
    R_CONN -->|"Wraps"| C_CONN
    R_SESS -->|"Wraps"| C_SESS
    R_CREATE -->|"Calls"| C_DB
    R_OPTS -->|"Configures"| C_CONN
```

**Sources:** [nodejs/Cargo.toml:24-26](), [rust/lancedb/Cargo.toml:1-5](), [nodejs/package.json:16-21]()

## Platform-Specific Packaging

LanceDB uses a distribution model where the main `@lancedb/lancedb` package acts as a wrapper that lazily loads platform-specific native binaries. The supported targets are defined in the `napi` configuration of the primary `package.json`.

**Sources:** [nodejs/package.json:23-34]()

### Multi-Platform Binary Distribution

Native binaries are compiled for various OS/CPU combinations and published as separate NPM packages. These packages include the `.node` binary and metadata specifying the target environment.

| Package Name | OS | CPU | LibC | Binary File |
|--------------|----|-----|------|-------------|
| `@lancedb/lancedb-darwin-arm64` | `darwin` | `arm64` | - | `lancedb.darwin-arm64.node` |
| `@lancedb/lancedb-linux-x64-gnu` | `linux` | `x64` | `glibc` | `lancedb.linux-x64-gnu.node` |
| `@lancedb/lancedb-linux-x64-musl` | `linux` | `x64` | `musl` | `lancedb.linux-x64-musl.node` |
| `@lancedb/lancedb-win32-x64-msvc` | `win32` | `x64` | - | `lancedb.win32-x64-msvc.node` |
| `@lancedb/lancedb-win32-arm64-msvc` | `win32` | `arm64` | - | `lancedb.win32-arm64-msvc.node` |

**Sources:** [nodejs/npm/darwin-arm64/package.json:1-16](), [nodejs/npm/linux-x64-gnu/package.json:1-17](), [nodejs/npm/linux-x64-musl/package.json:1-17](), [nodejs/npm/win32-x64-msvc/package.json:1-16](), [nodejs/npm/win32-arm64-msvc/package.json:1-22]()

## Build System and Compilation

The build process involves `napi-rs` CLI tools that orchestrate the Rust compilation and the generation of TypeScript definitions.

### Compilation Workflow

The build scripts in `package.json` define the workflow for producing both debug and release artifacts:

1. **Native Build**: `napi build` compiles the Rust code into a platform-specific `.node` binary and generates `native.d.ts` and `native.js` stubs. [nodejs/package.json:77-79]()
2. **TypeScript Compilation**: `tsc -b` compiles the TypeScript wrapper code. [nodejs/package.json:80-82]()
3. **Artifact Preparation**: The `postbuild` and `posttsc` scripts organize the binaries and type definitions into the `dist/` folder for distribution. [nodejs/package.json:78-83]()
4. **Universal Packaging**: `napi universalize` is used to create universal binaries where applicable. [nodejs/package.json:92]()

**Sources:** [nodejs/package.json:75-94]()

### Version Synchronization

Versions are synchronized across the workspace using `bumpversion`. This ensures that `nodejs/package.json`, the platform-specific packages in `nodejs/npm/*/package.json`, and the Rust `Cargo.toml` files all share the same version string.

**Sources:** [.bumpversion.toml:55-84]()

---

# Page: Node.js Arrow Data Handling

# Node.js Arrow Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/js/classes/Connection.md](docs/src/js/classes/Connection.md)
- [nodejs/__test__/arrow.test.ts](nodejs/__test__/arrow.test.ts)
- [nodejs/__test__/connection.test.ts](nodejs/__test__/connection.test.ts)
- [nodejs/__test__/sanitize.test.ts](nodejs/__test__/sanitize.test.ts)
- [nodejs/lancedb/arrow.ts](nodejs/lancedb/arrow.ts)
- [nodejs/lancedb/connection.ts](nodejs/lancedb/connection.ts)
- [nodejs/lancedb/sanitize.ts](nodejs/lancedb/sanitize.ts)
- [nodejs/src/connection.rs](nodejs/src/connection.rs)

</details>



## Purpose and Scope

This document covers Arrow data handling in the Node.js SDK, including conversion between JavaScript objects and Apache Arrow tables, schema inference, type sanitization, and embedding function integration. The system provides utilities to transform row-major JavaScript data into columnar Arrow format while handling type compatibility across different Apache Arrow library versions.

For information about the native FFI layer and module compilation, see [Node.js FFI and Native Modules](3.2.1). For embedding function architecture and registry, see [Embedding Functions](8.3).

## Overview

The Node.js SDK's Arrow handling layer serves three primary functions:

1.  **Data Conversion**: Transform JavaScript objects into Arrow tables with automatic type inference.
2.  **Sanitization**: Ensure compatibility across multiple Apache Arrow library versions using `instanceof` workarounds.
3.  **Embedding Integration**: Apply embedding functions to generate vector columns from source data.

**Sources**: [nodejs/lancedb/arrow.ts:4-57](), [nodejs/lancedb/sanitize.ts:4-10]()

## Data Conversion Pipeline

The conversion pipeline moves data from the "Natural Language Space" (JavaScript Records) to the "Code Entity Space" (Arrow IPC Buffers) used by the Rust core.

### Natural Language to Code Entity Space Mapping

```mermaid
graph TB
    subgraph "Input Data (JS Space)"
        JS_RECORDS["JavaScript Records<br/>Record&lt;string, any&gt;[]"]
        ARROW_TABLE_IN["Arrow Table<br/>(from user's Arrow lib)"]
    end
    
    subgraph "Conversion Logic (nodejs/lancedb/arrow.ts)"
        MAKE_ARROW["makeArrowTable()<br/>Line 373"]
        CONVERT_TABLE["convertToTable()<br/>Line 1059"]
        INFER_SCHEMA["inferSchema()<br/>Line 419"]
        TRANSPOSE["transposeData()<br/>Line 671"]
    end
    
    subgraph "Sanitization Logic (nodejs/lancedb/sanitize.ts)"
        SANITIZE_SCHEMA["sanitizeSchema()<br/>Line 504"]
        SANITIZE_TYPE["sanitizeType()<br/>Line 328"]
        SANITIZE_FIELD["sanitizeField()<br/>Line 457"]
        SANITIZE_TABLE["sanitizeTable()<br/>Line 531"]
    end
    
    subgraph "Embedding Processing"
        APPLY_EMBED["applyEmbeddings()<br/>nodejs/lancedb/arrow.ts:916"]
        APPLY_EMBED_META["applyEmbeddingsFromMetadata()<br/>nodejs/lancedb/arrow.ts:837"]
        COMPUTE_EMBED["EmbeddingFunction.computeSourceEmbeddings()"]
    end
    
    subgraph "Native Output (Rust Space)"
        ARROW_TABLE_OUT["Arrow Table<br/>(LanceDB's Arrow lib)"]
        BUFFER["Buffer<br/>(IPC serialized for NAPI)"]
    end
    
    JS_RECORDS --> MAKE_ARROW
    ARROW_TABLE_IN --> SANITIZE_TABLE
    
    MAKE_ARROW --> INFER_SCHEMA
    INFER_SCHEMA --> TRANSPOSE
    TRANSPOSE --> ARROW_TABLE_OUT
    
    SANITIZE_TABLE --> SANITIZE_SCHEMA
    SANITIZE_SCHEMA --> SANITIZE_FIELD
    SANITIZE_FIELD --> SANITIZE_TYPE
    
    JS_RECORDS --> CONVERT_TABLE
    CONVERT_TABLE --> MAKE_ARROW
    CONVERT_TABLE --> APPLY_EMBED
    
    APPLY_EMBED --> APPLY_EMBED_META
    APPLY_EMBED_META --> COMPUTE_EMBED
    COMPUTE_EMBED --> ARROW_TABLE_OUT
    
    ARROW_TABLE_OUT --> BUFFER
```

**Sources**: [nodejs/lancedb/arrow.ts:373-417](), [nodejs/lancedb/arrow.ts:916-1039](), [nodejs/lancedb/sanitize.ts:504-529]()

## makeArrowTable Function

The `makeArrowTable` function is the core utility for converting JavaScript records to Arrow tables. It supports schema inference, explicit schemas, and special handling for vector columns.

### Basic Usage

```mermaid
graph LR
    INPUT["JavaScript Records"] --> OPTIONS["MakeArrowTableOptions"]
    OPTIONS --> SCHEMA_CHECK{"Schema<br/>Provided?"}
    SCHEMA_CHECK -->|Yes| VALIDATE["Validate & Sanitize Schema"]
    SCHEMA_CHECK -->|No| INFER["Infer Schema from Data"]
    VALIDATE --> TRANSPOSE["Transpose to Columnar"]
    INFER --> TRANSPOSE
    TRANSPOSE --> TABLE["Arrow Table"]
```

The function accepts `MakeArrowTableOptions` which includes:

| Option | Type | Purpose |
| :--- | :--- | :--- |
| `schema` | `SchemaLike` | Explicit schema to use instead of inference |
| `vectorColumns` | `Record<string, VectorColumnOptions>` | Specify vector column types (default: `{vector: Float32}`) |
| `embeddings` | `EmbeddingFunction` | (Deprecated) Embedding function to apply |
| `embeddingFunction` | `EmbeddingFunctionConfig` | Embedding function configuration |
| `dictionaryEncodeStrings` | `boolean` | Use dictionary encoding for strings (default: `false`) |

**Sources**: [nodejs/lancedb/arrow.ts:227-278](), [nodejs/lancedb/arrow.ts:373-417]()

### Type Inference Rules

When no schema is provided, `makeArrowTable` infers types from JavaScript values using the following rules:

| JavaScript Type | Arrow Type | Notes |
| :--- | :--- | :--- |
| `boolean` | `Bool` | Nullable by default |
| `number` | `Float64` | Always float, even for integers |
| `bigint` | `Int64` | Explicit integer type |
| `string` | `Utf8` or `Dictionary<Utf8, Int32>` | Based on `dictionaryEncodeStrings` |
| `Buffer` | `Binary` | Binary data |
| `Array<T>` | `List<T>` or `FixedSizeList<T>` | List for general arrays, FSL for vectors |
| `Record<string, unknown>` | `Struct` | Nested structures |

**Vector Column Detection**: Arrays are converted to `FixedSizeList` if:
1.  Column name is explicitly in `vectorColumns` option, OR
2.  Column name contains "vector" or "embedding" (case-insensitive) [nodejs/lancedb/arrow.ts:62-65]().

For detected vector columns:
*   `Float32Array`, `Float64Array`, or decimal `number[]` → `FixedSizeList<Float32>`
*   `Uint8Array` → `FixedSizeList<Uint8>` (integer vectors)

**Sources**: [nodejs/lancedb/arrow.ts:570-626](), [nodejs/lancedb/arrow.ts:62-65](), [nodejs/lancedb/arrow.ts:151-170]()

### Schema Inference Implementation

The `PathTree` data structure handles nested fields in JavaScript objects. Each path (e.g., `["metadata", "author"]`) is stored with its inferred Arrow type.

**Sources**: [nodejs/lancedb/arrow.ts:419-504](), [nodejs/lancedb/arrow.ts:506-521](), [nodejs/lancedb/arrow.ts:628-669]()

## Sanitization System

The sanitization layer solves a critical Node.js ecosystem problem: multiple versions of `apache-arrow` may be installed simultaneously, causing `instanceof` checks to fail. The sanitization utilities reconstruct Arrow types using LanceDB's own Arrow library instance.

### Why Sanitization is Needed

```mermaid
graph TB
    subgraph "User's Dependencies"
        USER_APP["User Application"]
        ARROW_V15["apache-arrow@15.0.0"]
        USER_LIB["Other Library<br/>uses arrow@16.0.0"]
    end
    
    subgraph "LanceDB Internal (@lancedb/lancedb)"
        LANCEDB["Table Class<br/>nodejs/lancedb/table.ts"]
        ARROW_INTERNAL["apache-arrow<br/>(bundled version)"]
    end
    
    USER_APP --> ARROW_V15
    USER_APP --> USER_LIB
    USER_LIB --> |"creates Schema"| ARROW_V16["Arrow Schema<br/>from v16"]
    
    USER_APP --> |"passes Schema to Table.add()"| LANCEDB
    LANCEDB --> ARROW_INTERNAL
    
    ARROW_V16 -.->|"instanceof fails"| CHECK["Type Check<br/>schema instanceof Schema"]
    CHECK -.->|"FAILS"| ERROR["❌ Type Error"]
    
    ARROW_V16 --> SANITIZE["sanitizeSchema()"]
    LANCEDB --> SANITIZE
    SANITIZE --> NEW_SCHEMA["New Schema<br/>using internal lib"]
    NEW_SCHEMA --> CHECK2["Type Check"]
    CHECK2 --> SUCCESS["✓ Success"]
```

**Sources**: [nodejs/lancedb/sanitize.ts:4-11]()

### Sanitization Functions

The sanitization layer provides type-specific functions that extract properties from user-provided objects and reconstruct them using LanceDB's Arrow library:

| Function | Purpose | Key Logic |
| :--- | :--- | :--- |
| `sanitizeType()` | Convert any type-like object to Arrow DataType | Inspects `typeId`, dispatches to specific sanitizer [nodejs/lancedb/sanitize.ts:328-455]() |
| `sanitizeField()` | Convert field-like object to Arrow Field | Extracts `name`, `type`, `nullable`, `metadata` [nodejs/lancedb/sanitize.ts:457-495]() |
| `sanitizeSchema()` | Convert schema-like object to Arrow Schema | Sanitizes all fields, preserves metadata [nodejs/lancedb/sanitize.ts:504-529]() |
| `sanitizeTable()` | Convert table-like object to Arrow Table | Sanitizes schema and all record batches [nodejs/lancedb/sanitize.ts:531-558]() |

**Sources**: [nodejs/lancedb/sanitize.ts:328-455](), [nodejs/lancedb/sanitize.ts:457-495](), [nodejs/lancedb/sanitize.ts:504-529](), [nodejs/lancedb/sanitize.ts:531-558]()

### Type Sanitization by Category

The system provides specific sanitizers for various Arrow types:
*   **Integers**: `sanitizeInt` extracts `bitWidth` and `isSigned` [nodejs/lancedb/sanitize.ts:110-122]().
*   **Floats**: `sanitizeFloat` extracts `precision` [nodejs/lancedb/sanitize.ts:124-129]().
*   **Decimals**: `sanitizeDecimal` handles `scale`, `precision`, and `bitWidth` [nodejs/lancedb/sanitize.ts:131-145]().
*   **Lists/Structs**: `sanitizeList` and `sanitizeStruct` recursively sanitize child fields [nodejs/lancedb/sanitize.ts:202-219](), [nodejs/lancedb/sanitize.ts:221-237]().

**Sources**: [nodejs/lancedb/sanitize.ts:110-145](), [nodejs/lancedb/sanitize.ts:202-237]()

### String Type Name Support

The sanitizer also supports string type names (e.g., `"int32"`, `"float64"`), enabling simplified schema definitions. The `dataTypeFromName()` function maps lowercase type names to constructors.

**Sources**: [nodejs/lancedb/sanitize.ts:596-637](), [nodejs/lancedb/sanitize.ts:781]()

## Embedding Function Integration

The Node.js SDK integrates embedding functions directly into the data conversion pipeline, automatically generating vector columns from source data.

### Embedding Application Flow

Embedding function configurations are stored in the Arrow schema metadata as JSON under the key `"embedding_functions"`. The `applyEmbeddings` function orchestrates the transformation by iterating over configured functions and calling `computeSourceEmbeddings`.

**Sources**: [nodejs/lancedb/arrow.ts:916-1039](), [nodejs/lancedb/arrow.ts:837-913]()

### Handling Missing and Null Values

The embedding system has specific logic for handling missing or null vector columns. This allows pre-computed vectors to be provided (skipping embedding) or null/undefined vector fields to be filled by embeddings.

**Sources**: [nodejs/lancedb/arrow.ts:861-868](), [nodejs/lancedb/arrow.ts:988-1003]()

## Vector Column Handling

Vector columns require special handling because they represent fixed-size tensors, which must be stored as `FixedSizeList` arrays in Arrow format.

### Vector Type Construction

The `newVectorType()` helper creates `FixedSizeList` types with nullable elements (required for Lance compatibility). The `nullable=true` flag on the `"item"` field is critical for avoiding schema mismatches with stored data.

**Sources**: [nodejs/lancedb/arrow.ts:1083-1091]()

### Vector Column Options

The `VectorColumnOptions` class configures vector column type. The default is `Float32`.

**Sources**: [nodejs/lancedb/arrow.ts:203-210]()

## Buffer Serialization

The SDK provides utilities for serializing Arrow tables to IPC (Inter-Process Communication) format buffers.

### Serialization Functions

| Function | Format | Use Case |
| :--- | :--- | :--- |
| `fromTableToBuffer()` | IPC File | Standard table serialization [nodejs/lancedb/arrow.ts:1100-1107]() |
| `fromRecordsToBuffer()` | IPC File | Direct from JS records with embeddings [nodejs/lancedb/arrow.ts:1164-1178]() |
| `fromDataToBuffer()` | IPC File | From Arrow table with schema override [nodejs/lancedb/arrow.ts:1115-1126]() |
| `fromRecordBatchToBuffer()` | IPC File | Single record batch [nodejs/lancedb/arrow.ts:1134-1142]() |
| `fromBufferToRecordBatch()` | IPC File | Deserialize single batch [nodejs/lancedb/arrow.ts:1151-1156]() |

**Sources**: [nodejs/lancedb/arrow.ts:1100-1178]()

## Schema Alignment

The `alignTable()` function reorders table columns to match a target schema and handles missing columns. This ensures:
1.  Columns appear in schema order.
2.  Missing columns are filled with null values.
3.  Extra columns are omitted.

**Sources**: [nodejs/lancedb/arrow.ts:1192-1216]()

## Error Handling

The Arrow handling layer provides specific error messages for common issues:

| Error Condition | Error Message |
| :--- | :--- |
| Empty data without schema | `"At least one record or a schema needs to be provided"` [nodejs/lancedb/arrow.ts:398-406]() |
| Field not in schema | `"Found field not in schema: {path} at row {rowI}"` [nodejs/lancedb/arrow.ts:434-447]() |
| Missing source column | `"Cannot apply embedding function because the source column '{name}' was not present"` [nodejs/lancedb/arrow.ts:851-857]() |

**Sources**: [nodejs/lancedb/arrow.ts:398-406](), [nodejs/lancedb/arrow.ts:434-447](), [nodejs/lancedb/arrow.ts:851-857]()

## Test Coverage

The Arrow handling system has comprehensive test coverage across multiple Apache Arrow versions.

### Multi-Version Testing

Tests run against Apache Arrow versions 15, 16, 17, and 18 simultaneously to ensure sanitization works across all supported versions using `describe.each([arrow15, arrow16, arrow17, arrow18])`.

**Sources**: [nodejs/__test__/arrow.test.ts:39-48](), [nodejs/__test__/sanitize.test.ts:7-32]()

---

# Page: Java SDK

# Java SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/java/java.md](docs/src/java/java.md)
- [java/.mvn/wrapper/maven-wrapper.properties](java/.mvn/wrapper/maven-wrapper.properties)
- [java/README.md](java/README.md)
- [java/lancedb-core/pom.xml](java/lancedb-core/pom.xml)
- [java/lancedb-core/src/main/java/com/lancedb/LanceDbNamespaceClientBuilder.java](java/lancedb-core/src/main/java/com/lancedb/LanceDbNamespaceClientBuilder.java)
- [java/lancedb-core/src/test/java/com/lancedb/LanceDbNamespaceClientBuilderTest.java](java/lancedb-core/src/test/java/com/lancedb/LanceDbNamespaceClientBuilderTest.java)
- [java/mvnw](java/mvnw)
- [python/README.md](python/README.md)
- [rust/lancedb/README.md](rust/lancedb/README.md)

</details>



## Purpose and Scope

The LanceDB Java SDK provides a Java-native interface for interacting with LanceDB. Currently, the SDK is optimized for **LanceDB Cloud** and **Enterprise** deployments, utilizing the Lance REST Namespace API to manage tables and metadata [docs/src/java/java.md:3-7](). Support for local database operations is currently under development [docs/src/java/java.md:7-8]().

The SDK leverages the **Apache Arrow C Data Interface** to enable high-performance, zero-copy data transfer between the Java Virtual Machine (JVM) and the underlying Rust core. It is distributed as Maven artifacts under the `com.lancedb` group ID [java/lancedb-core/pom.xml:9-15]().

**Sources:** [docs/src/java/java.md:1-8](), [java/lancedb-core/pom.xml:1-18]()

---

## Architecture and JNI Integration

The Java SDK acts as a high-level wrapper around the LanceDB Rust core. It uses JNI (Java Native Interface) to bridge the gap between Java's object model and Rust's performance-critical implementation.

### Data Flow and Component Relationship

```mermaid
graph TD
    subgraph "Java_Application"
        App["User Application"]
        Builder["LanceDbNamespaceClientBuilder"]
        Namespace["LanceNamespace (Interface)"]
    end

    subgraph "Lancedb_Java_SDK_JNI_Layer"
        Core["lancedb-core.jar"]
        JNI["Native JNI Bindings"]
        ArrowJava["Arrow Java Vectors"]
    end

    subgraph "Lance_Ecosystem_Rust_Native"
        RustCore["lancedb (Rust Crate)"]
        LanceNamespace["lance-namespace (Rust)"]
        ArrowCData["Arrow C Data Interface"]
    end

    App --> Builder
    Builder --> Namespace
    Namespace --> JNI
    JNI --> ArrowCData
    ArrowCData <--> RustCore
    Namespace -.->|REST API| Cloud["LanceDB Cloud / Enterprise"]
```
**Diagram: Java SDK Architecture and Data Flow**

### Arrow C Data Interface
To avoid the high overhead of serializing large datasets when passing them from Java to Rust, the SDK utilizes the Arrow C Data interface. This allows Java `VectorSchemaRoot` objects [docs/src/java/java.md:188]() to be shared with the Rust runtime by passing memory pointers rather than copying buffers, leveraging `arrow-vector` and `arrow-memory-netty` dependencies [java/lancedb-core/pom.xml:27-34]().

**Sources:** [java/lancedb-core/pom.xml:20-35](), [docs/src/java/java.md:184-211]()

---

## Connection and Client Configuration

The primary entry point for the Java SDK is the `LanceDbNamespaceClientBuilder` [java/lancedb-core/src/main/java/com/lancedb/LanceDbNamespaceClientBuilder.java:47](). This class follows the builder pattern to configure a `LanceNamespace` client for either Cloud or Enterprise environments.

### LanceDbNamespaceClientBuilder Logic

The builder manages the construction of the base URI and the inclusion of required security headers.

| Method | Description | Implementation Detail |
| :--- | :--- | :--- |
| `apiKey(String)` | Sets the `x-api-key` header | Required; throws `IllegalStateException` if missing [java/lancedb-core/src/main/java/com/lancedb/LanceDbNamespaceClientBuilder.java:74-80, 140-142]() |
| `database(String)` | Sets the `x-lancedb-database` header | Required; throws `IllegalStateException` if missing [java/lancedb-core/src/main/java/com/lancedb/LanceDbNamespaceClientBuilder.java:88-94, 143-145]() |
| `endpoint(String)` | Overrides default Cloud URL | Used for Enterprise deployments [java/lancedb-core/src/main/java/com/lancedb/LanceDbNamespaceClientBuilder.java:103-106, 154-156]() |
| `region(String)` | Sets AWS region for Cloud | Defaults to `us-east-1` [java/lancedb-core/src/main/java/com/lancedb/LanceDbNamespaceClientBuilder.java:48, 115-118, 157-158]() |

```mermaid
graph LR
    subgraph "LanceDbNamespaceClientBuilder_build"
        Check["Validate apiKey & database"]
        URI_Check{"Is endpoint set?"}
        Default["Format: https://{db}.{region}.api.lancedb.com"]
        Custom["Use provided endpoint"]
        Map["Map config: headers + URI"]
        Connect["LanceNamespace.connect('rest', config, null)"]
    end

    Check --> URI_Check
    URI_Check -- "No" --> Default
    URI_Check -- "Yes" --> Custom
    Default --> Map
    Custom --> Map
    Map --> Connect
```
**Diagram: Client Construction Logic**

**Sources:** [java/lancedb-core/src/main/java/com/lancedb/LanceDbNamespaceClientBuilder.java:47-164](), [docs/src/java/java.md:23-57]()

---

## Project Structure and Build System

The Java SDK is managed as a Maven project.

### Maven Modules
1.  **`lancedb-parent`**: The root POM defining shared project configurations [java/lancedb-core/pom.xml:8-13]().
2.  **`lancedb-core`**: The main artifact containing the Java API, including the builder and client logic [java/lancedb-core/pom.xml:15-18]().

### Build Dependencies
The SDK relies on several key libraries for its operation:
*   **`org.lance:lance-core`**: The Java interface for the Lance metadata and namespace system [java/lancedb-core/pom.xml:21-24]().
*   **`org.apache.arrow:arrow-vector`**: Provides the in-memory columnar format [java/lancedb-core/pom.xml:27-30]().
*   **`org.apache.arrow:arrow-memory-netty`**: Allocator for Arrow buffers [java/lancedb-core/pom.xml:32-35]().

The project includes a Maven Wrapper (`mvnw`) to ensure consistent builds across different environments [java/mvnw:1-30]().

**Sources:** [java/lancedb-core/pom.xml:1-76](), [java/mvnw:1-30]()

---

## Operations and Data Handling

The Java SDK provides a comprehensive API for managing namespaces and tables in a hierarchical structure via the `LanceNamespace` interface [docs/src/java/java.md:26-34]().

### Metadata Operations
The `LanceNamespace` client supports various operations defined in `org.lance.namespace.model`:
*   **Namespace Management**: `createNamespace`, `describeNamespace`, `listNamespaces`, and `dropNamespace` [docs/src/java/java.md:60-146]().
*   **Table Management**: `listTables`, `describeTable`, and `dropTable` [docs/src/java/java.md:120-172]().

### Writing Data
To create a table, users provide data in the Apache Arrow IPC format. The SDK facilitates this by using `VectorSchemaRoot` [docs/src/java/java.md:188]() and `ArrowStreamWriter` [docs/src/java/java.md:191]() to serialize data into a `ByteArrayOutputStream` before sending it via the `CreateTableRequest` [docs/src/java/java.md:180-211]().

```java
// Logic derived from Quick Start documentation
Schema schema = new Schema(Arrays.asList(...));
try (VectorSchemaRoot root = VectorSchemaRoot.create(schema, allocator)) {
    // Fill vectors...
    ByteArrayOutputStream out = new ByteArrayOutputStream();
    try (ArrowStreamWriter writer = new ArrowStreamWriter(root, null, Channels.newChannel(out))) {
        writer.start();
        writer.writeBatch();
        writer.end();
    }
    CreateTableRequest request = new CreateTableRequest();
    request.setData(out.toByteArray());
    namespaceClient.createTable(request);
}
```
*Note: This code snippet summarizes the pattern found in [docs/src/java/java.md:180-211]().*

**Sources:** [docs/src/java/java.md:60-211]()

---

# Page: Connection and Database Management

# Connection and Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/python/lancedb/db.py](python/python/lancedb/db.py)
- [python/python/lancedb/namespace.py](python/python/lancedb/namespace.py)
- [python/python/lancedb/remote/db.py](python/python/lancedb/remote/db.py)
- [python/python/tests/test_db.py](python/python/tests/test_db.py)
- [python/python/tests/test_namespace.py](python/python/tests/test_namespace.py)
- [python/python/tests/test_remote_db.py](python/python/tests/test_remote_db.py)
- [python/src/connection.rs](python/src/connection.rs)
- [rust/lancedb/src/connection.rs](rust/lancedb/src/connection.rs)
- [rust/lancedb/src/database.rs](rust/lancedb/src/database.rs)
- [rust/lancedb/src/database/listing.rs](rust/lancedb/src/database/listing.rs)
- [rust/lancedb/src/database/namespace.rs](rust/lancedb/src/database/namespace.rs)
- [rust/lancedb/src/remote.rs](rust/lancedb/src/remote.rs)
- [rust/lancedb/src/remote/db.rs](rust/lancedb/src/remote/db.rs)

</details>



This page documents how to establish connections to LanceDB and manage database instances across different deployment modes. LanceDB provides three primary database implementations to support various use cases: local filesystem databases (`ListingDatabase`), cloud-hosted databases (`RemoteDatabase`), and namespace-managed databases (`LanceNamespaceDatabase`). Each implementation provides the same table management interface while optimizing for different deployment scenarios.

## Page Organization

This page covers the connection and database layer. For information on working with tables once connected, see:

- **[Table Operations (5)](#)** - Creating, opening, and managing individual tables
- **[Query and Search (6)](#)** - Vector search, full-text search, and hybrid queries
- **[Indexing System (7)](#)** - Index types, creation, and optimization strategies

## Connection Architecture

LanceDB uses a factory pattern for connection establishment. The `connect()` function (or `connect_async()` in Python) analyzes the provided URI and creates the appropriate database implementation. All language bindings expose the same connection API surface.

**Diagram: Connection Factory Pattern**
```mermaid
graph TB
    subgraph "Connection Entry Points"
        PyConnect["lancedb.connect(uri)"]
        PyAsyncConnect["lancedb.connect_async(uri)"]
        JsConnect["connect(uri)"]
        RustConnect["lancedb::connect(uri)"]
    end
    
    subgraph "Connection Builder"
        ConnectBuilder["ConnectBuilder<br/>[connection.rs]"]
        ConnectRequest["ConnectRequest<br/>[connection.rs]"]
    end
    
    subgraph "Database Implementations"
        ListingDB["ListingDatabase<br/>[database/listing.rs]"]
        RemoteDB["RemoteDatabase<br/>[remote/db.rs]"]
        NamespaceDB["LanceNamespaceDatabase<br/>[database/namespace.rs]"]
    end
    
    subgraph "URI Patterns"
        LocalURI["/path/to/db<br/>file:///path/to/db"]
        CloudURI["s3://bucket/path<br/>gs://bucket/path<br/>az://container/path"]
        RemoteURI["db://dbname"]
        NamespaceURI["namespace://impl"]
    end
    
    PyConnect --> ConnectBuilder
    PyAsyncConnect --> ConnectBuilder
    JsConnect --> ConnectBuilder
    RustConnect --> ConnectBuilder
    
    ConnectBuilder --> ConnectRequest
    
    LocalURI --> ListingDB
    CloudURI --> ListingDB
    RemoteURI --> RemoteDB
    NamespaceURI --> NamespaceDB
    
    ConnectRequest --> ListingDB
    ConnectRequest --> RemoteDB
    ConnectRequest --> NamespaceDB
```

The connection establishment logic is primarily handled in `rust/lancedb/src/connection.rs`. In Python, the `connect` function serves as the primary entry point, delegating to either `lancedb_connect` (local/cloud) or `connect_namespace` [python/python/lancedb/db.py:47-51]().

| Parameter | Purpose | Applies To |
|-----------|---------|------------|
| `api_key` | Set LanceDB Cloud API key | Remote only |
| `region` | Set LanceDB Cloud region | Remote only |
| `host_override` | Override LanceDB Cloud host | Remote only |
| `storage_options` | Set object store options (S3, GCS, etc.) | Listing, Namespace |
| `read_consistency_interval` | Set consistency checking interval | Listing, Namespace |
| `client_config` | Configure HTTP client (timeouts, retries) | Remote only |

Sources: [rust/lancedb/src/connection.rs:21-35](), [python/python/lancedb/db.py:47-51](), [rust/lancedb/src/remote/db.rs:98-115]()

## Database Trait and Implementations

All database implementations in LanceDB implement the `Database` trait, providing a consistent interface for table management regardless of deployment mode.

**Diagram: Database Trait Implementation**
```mermaid
graph TB
    subgraph "Core Trait"
        DatabaseTrait["Database trait<br/>[database.rs]"]
    end
    
    subgraph "Implementations"
        ListingDatabase["ListingDatabase<br/>[database/listing.rs]"]
        RemoteDatabase["RemoteDatabase<br/>[remote/db.rs]"]
        NamespaceDatabase["LanceNamespaceDatabase<br/>[database/namespace.rs]"]
    end
    
    subgraph "Core Operations"
        table_names["table_names(request)"]
        create_table["create_table(request)"]
        open_table["open_table(request)"]
        drop_table["drop_table(name)"]
        list_namespaces["list_namespaces(request)"]
    end
    
    DatabaseTrait --> ListingDatabase
    DatabaseTrait --> RemoteDatabase
    DatabaseTrait --> NamespaceDatabase
    
    DatabaseTrait --> table_names
    DatabaseTrait --> create_table
    DatabaseTrait --> open_table
    DatabaseTrait --> drop_table
    DatabaseTrait --> list_namespaces
```

Sources: [rust/lancedb/src/database.rs:39-41](), [rust/lancedb/src/database/listing.rs:24-27](), [rust/lancedb/src/remote/db.rs:201-210](), [rust/lancedb/src/database/namespace.rs:63-85]()

## Database Implementations

### ListingDatabase

`ListingDatabase` is the default implementation for local and object storage deployments. It stores tables as folders in a directory and identifies them by the presence of Lance data [rust/lancedb/src/database/listing.rs:4-9]().

**Key Features:**
- **Direct Storage Access**: Tables are accessed directly from storage without intermediary services.
- **New Table Config**: Controls default behavior for newly created tables via `NewTableConfig` [rust/lancedb/src/database/listing.rs:49-66](), including `data_storage_version`, `enable_v2_manifest_paths`, and `enable_stable_row_ids`.
- **Read Consistency**: Supports different consistency levels via `ReadConsistency` [rust/lancedb/src/database/listing.rs:23]().

**Configuration Options** ([rust/lancedb/src/database/listing.rs:69-80]()):

| Option | Type | Purpose |
|--------|------|---------|
| `data_storage_version` | `LanceFileVersion` | Lance file format version for new tables |
| `enable_v2_manifest_paths` | `bool` | Use efficient manifest paths for object stores |
| `enable_stable_row_ids` | `bool` | Enable stable row IDs across compaction |
| `storage_options` | `HashMap` | Object store credentials and configuration |

Sources: [rust/lancedb/src/database/listing.rs:49-80](), [rust/lancedb/src/database/listing.rs:86-128]()

### RemoteDatabase

`RemoteDatabase` connects to LanceDB Cloud or LanceDB Enterprise via REST API. All operations are proxied through the remote service.

**Key Features:**
- **Client Configuration**: Control over timeouts and retries via `ClientConfig` [rust/lancedb/src/remote/db.rs:32-34]().
- **Table Caching**: Uses a `moka::future::Cache` to cache `RemoteTable` instances [rust/lancedb/src/remote/db.rs:203]().
- **Server Version Detection**: Supports feature flags like `support_multivector` or `support_blobs` based on server version [rust/lancedb/src/remote/db.rs:54-89]().

**Authentication:**
- API key, region, and optional host override are required for connection [rust/lancedb/src/remote/db.rs:98-115]().

Sources: [rust/lancedb/src/remote/db.rs:54-115](), [rust/lancedb/src/remote/db.rs:201-210]()

### LanceNamespaceDatabase

`LanceNamespaceDatabase` delegates table management to a pluggable namespace implementation from the `lance-namespace` crate [rust/lancedb/src/database/namespace.rs:4-10]().

**Key Features:**
- **Pluggable Backends**: Can connect to different namespace implementations (e.g., "dir", "rest") [rust/lancedb/src/database/namespace.rs:75-76]().
- **Managed Versioning**: Supports namespace-managed commits [rust/lancedb/src/database.rs:72-75]().
- **Server-Side Pushdown**: Can push down operations like `QueryTable` or `CreateTable` to the namespace server [rust/lancedb/src/database/namespace.rs:27-27]().

Sources: [rust/lancedb/src/database/namespace.rs:63-85](), [rust/lancedb/src/database.rs:60-75]()

## Namespace System

Namespaces provide hierarchical organization for tables. In the Python SDK, `DBConnection` provides the interface for namespace management [python/python/lancedb/db.py:79-196]().

**Namespace Operations:**

| Operation | Python Method | Purpose |
|-----------|---------------|---------|
| **List Namespaces** | `list_namespaces()` | List immediate child namespaces |
| **Create Namespace** | `create_namespace()` | Create a new namespace path |
| **Drop Namespace** | `drop_namespace()` | Delete a namespace |
| **Describe Namespace** | `describe_namespace()` | Get namespace properties |

**Namespace Identifier Format:**
Namespaces are represented as a list of strings (e.g., `["org", "project"]`). An empty list `[]` represents the root namespace [python/python/lancedb/db.py:107-108]().

Sources: [python/python/lancedb/db.py:79-196](), [rust/lancedb/src/database/namespace.rs:12-21]()

## Storage Configuration

Storage configuration controls how LanceDB accesses backends like S3, GCS, or Azure. These are passed as `storage_options` maps.

**Common Storage Options:**
- `aws_access_key_id` / `aws_secret_access_key`
- `azure_storage_account_name`
- `gcs_service_account_path`

**Storage Options Provider:**
For dynamic credential management (e.g., from a namespace service), LanceDB uses `StorageOptionsProvider` [rust/lancedb/src/connection.rs:64-73](). This allows injecting short-lived credentials into table operations dynamically.

Sources: [rust/lancedb/src/connection.rs:44-62](), [rust/lancedb/src/connection.rs:64-73](), [rust/lancedb/src/database/listing.rs:73-80]()

## Connection Configuration Examples

### Local and Object Storage
```python
import lancedb

# Local path
db = lancedb.connect("./data")

# S3 with options
db = lancedb.connect(
    "s3://my-bucket/db",
    storage_options={"aws_region": "us-west-2"}
)
```

### Remote (Cloud/Enterprise)
```python
db = lancedb.connect(
    "db://my_database",
    api_key="sk_...",
    region="us-east-1"
)
```

### Namespace-backed
```python
db = lancedb.connect_namespace(
    "dir", 
    {"root": "/tmp/ns"}
)
```

Sources: [python/python/lancedb/db.py:252-273](), [python/python/lancedb/remote/db.py:105-117](), [python/python/lancedb/namespace.py:46-49]()

---

# Page: Connection Types and Factory

# Connection Types and Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/js/classes/Connection.md](docs/src/js/classes/Connection.md)
- [nodejs/__test__/connection.test.ts](nodejs/__test__/connection.test.ts)
- [nodejs/lancedb/connection.ts](nodejs/lancedb/connection.ts)
- [nodejs/src/connection.rs](nodejs/src/connection.rs)
- [rust/lancedb/src/connection.rs](rust/lancedb/src/connection.rs)
- [rust/lancedb/src/database.rs](rust/lancedb/src/database.rs)
- [rust/lancedb/src/database/listing.rs](rust/lancedb/src/database/listing.rs)
- [rust/lancedb/src/database/namespace.rs](rust/lancedb/src/database/namespace.rs)
- [rust/lancedb/src/remote.rs](rust/lancedb/src/remote.rs)
- [rust/lancedb/src/remote/db.rs](rust/lancedb/src/remote/db.rs)

</details>



## Purpose and Scope

This document describes the connection factory system in LanceDB, which provides a unified interface for establishing database connections across different deployment modes (local filesystem, cloud object stores, and LanceDB Cloud). It covers the `connect()` factory function, the `ConnectBuilder` pattern, the three database implementation types, and the builder patterns for table operations.

For information about the specific database implementations themselves, see [Local, Remote, and Namespace Databases](#4.2). For namespace-specific operations, see [Namespace System](#4.3). For storage configuration details, see [Storage Configuration](#4.4).

## Connection Factory Overview

LanceDB provides a single entry point for all connection types through the `connect()` function. This factory function analyzes the provided URI to determine which database implementation to instantiate.

Title: Connection Factory Flow
```mermaid
graph TD
    User["User Application"] --> ConnectFunc["connect(uri)"]
    ConnectFunc --> ConnectBuilder["ConnectBuilder"]
    ConnectBuilder --> Execute["execute()"]
    
    Execute --> URICheck{"URI Analysis"}
    
    URICheck -->|"db://*"| Remote["RemoteDatabase<br/>(LanceDB Cloud)"]
    URICheck -->|"namespace://*"| Namespace["LanceNamespaceDatabase<br/>(Namespace-backed)"]
    URICheck -->|"s3://, gs://, file://, etc"| Listing["ListingDatabase<br/>(Direct Storage)"]
    
    Remote --> Connection["Connection"]
    Namespace --> Connection
    Listing --> Connection
    
    Connection --> Database["Arc<dyn Database>"]
```

Sources: [rust/lancedb/src/connection.rs:1096-1152](), [rust/lancedb/src/lib.rs:43-66]()

The factory logic determines database type based on URI scheme:

| URI Pattern | Database Type | Use Case |
|-------------|---------------|----------|
| `db://dbname` | `RemoteDatabase` | LanceDB Cloud / Enterprise |
| `namespace://impl` | `LanceNamespaceDatabase` | Custom namespace implementations |
| `s3://bucket/path`, `gs://bucket/path` | `ListingDatabase` | Cloud object stores |
| `/path/to/dir`, `file:///path` | `ListingDatabase` | Local filesystem |

Sources: [rust/lancedb/src/connection.rs:1096-1152](), [rust/lancedb/src/lib.rs:47-53]()

## ConnectBuilder Pattern

The connection process uses a builder pattern to configure options before establishing the connection. The `ConnectBuilder` struct accumulates configuration and then creates the appropriate database instance.

Title: ConnectBuilder and Connection Structure
```mermaid
classDiagram
    class ConnectBuilder {
        -ConnectRequest request
        -Option~EmbeddingRegistry~ embedding_registry
        +new(uri: str) ConnectBuilder
        +api_key(key: str) ConnectBuilder
        +region(region: str) ConnectBuilder
        +storage_option(k: str, v: str) ConnectBuilder
        +storage_options(pairs) ConnectBuilder
        +database_options(opts) ConnectBuilder
        +client_config(config) ConnectBuilder
        +read_consistency_interval(duration) ConnectBuilder
        +session(session) ConnectBuilder
        +embedding_registry(registry) ConnectBuilder
        +execute() Result~Connection~
    }
    
    class ConnectRequest {
        +String uri
        +ClientConfig client_config
        +HashMap options
        +Option~Duration~ read_consistency_interval
        +Option~Session~ session
    }
    
    class Connection {
        -Arc~Database~ internal
        -Arc~EmbeddingRegistry~ embedding_registry
        +uri() str
        +database() Arc~Database~
        +table_names() TableNamesBuilder
        +create_table() CreateTableBuilder
        +open_table() OpenTableBuilder
    }
    
    ConnectBuilder --> ConnectRequest : "accumulates"
    ConnectBuilder --> Connection : "creates via execute()"
    Connection --> Database : "wraps"
```

Sources: [rust/lancedb/src/connection.rs:865-1095](), [rust/lancedb/src/connection.rs:587-826]()

### Key ConnectBuilder Methods

The builder provides methods for configuring different aspects of the connection:

- **Cloud API Configuration**: `api_key()`, `region()`, `host_override()` - Used for LanceDB Cloud connections [rust/lancedb/src/connection.rs:961-987]().
- **Storage Configuration**: `storage_option()`, `storage_options()` - Configure object store backends [rust/lancedb/src/connection.rs:904-930]().
- **Database Options**: `database_options()` - Pass database-specific options (e.g., `ListingDatabaseOptions`, `RemoteDatabaseOptions`) [rust/lancedb/src/connection.rs:932-938]().
- **Client Behavior**: `client_config()`, `read_consistency_interval()` - Control HTTP client and consistency settings [rust/lancedb/src/connection.rs:940-959]().
- **Resource Management**: `session()`, `embedding_registry()` - Share sessions and embedding functions [rust/lancedb/src/connection.rs:989-1003]().

## Database Implementation Selection

The `execute()` method on `ConnectBuilder` contains the routing logic that selects the appropriate database implementation.

Title: Database Type Selection Logic
```mermaid
graph TB
    Execute["ConnectBuilder::execute()"]
    
    Execute --> ParseURI["Parse URI Scheme"]
    
    ParseURI --> CheckDB{"scheme == 'db'?"}
    ParseURI --> CheckNS{"scheme == 'namespace'?"}
    ParseURI --> DefaultListing["Default: ListingDatabase"]
    
    CheckDB -->|Yes| ValidateRemote["Validate:<br/>- api_key required<br/>- region required"]
    ValidateRemote --> BuildRemote["RemoteDatabase::try_new()"]
    BuildRemote --> RemoteDB["RemoteDatabase~Sender~"]
    
    CheckNS -->|Yes| ParseNSProps["Parse namespace<br/>implementation<br/>and properties"]
    ParseNSProps --> BuildNS["LanceNamespaceDatabase::connect()"]
    BuildNS --> NamespaceDB["LanceNamespaceDatabase"]
    
    DefaultListing --> ParseStorageURI["Parse storage URI:<br/>s3://, gs://, file://"]
    ParseStorageURI --> CreateSession["Create/use Session<br/>for object store registry"]
    CreateSession --> ParseOptions["Parse ListingDatabaseOptions"]
    ParseOptions --> BuildListing["ListingDatabase::connect_with_options()"]
    BuildListing --> ListingDB["ListingDatabase"]
    
    RemoteDB --> WrapConnection["Create Connection"]
    NamespaceDB --> WrapConnection
    ListingDB --> WrapConnection
    
    WrapConnection --> Return["Return Connection"]
```

Sources: [rust/lancedb/src/connection.rs:1096-1152](), [rust/lancedb/src/connection.rs:1054-1095]()

### Remote Database Path

For URIs starting with `db://`:

1. Extract database name from URI (e.g., `db://mydb` → `mydb`).
2. Validate required parameters: `api_key` and `region` [rust/lancedb/src/connection.rs:1062-1081]().
3. Build `ClientConfig` with timeouts, retries, headers.
4. Create `RemoteDatabase` with HTTP client for REST API communication [rust/lancedb/src/remote/db.rs:202-210]().

### Namespace Database Path

For URIs starting with `namespace://`:

1. Parse namespace implementation type from URI [rust/lancedb/src/connection.rs:1123-1127]().
2. Extract namespace properties from connection options.
3. Connect to namespace service using `lance-namespace` integration [rust/lancedb/src/database/namespace.rs:127-176]().
4. Create `LanceNamespaceDatabase` wrapping the namespace client [rust/lancedb/src/database/namespace.rs:177-187]().

### Listing Database Path

For all other URIs (local paths, S3, GCS, Azure, etc.):

1. Parse `ListingDatabaseOptions` from connection options [rust/lancedb/src/database/listing.rs:88-129]().
2. Create or use provided `Session` for object store registry [rust/lancedb/src/connection.rs:1134-1142]().
3. Initialize object store from URI.
4. Create local directory if filesystem path doesn't exist [rust/lancedb/src/database/listing.rs:326-330]().
5. Instantiate `ListingDatabase` with object store and options [rust/lancedb/src/database/listing.rs:289-406]().

## Connection Struct

The `Connection` struct is the primary user-facing interface. It wraps a `Database` trait object and provides high-level operations.

Title: Connection and Database Trait Hierarchy
```mermaid
classDiagram
    class Connection {
        -Arc~Database~ internal
        -Arc~EmbeddingRegistry~ embedding_registry
        +uri() str
        +database() Arc~Database~
        +table_names() TableNamesBuilder
        +create_table(name, data) CreateTableBuilder
        +create_empty_table(name, schema) CreateTableBuilder
        +open_table(name) OpenTableBuilder
        +clone_table(target, source) CloneTableBuilder
        +rename_table(old, new)
        +drop_table(name, namespace)
        +list_namespaces(request)
        +create_namespace(request)
        +describe_namespace(request)
    }
    
    class Database {
        <<trait>>
        +uri() str
        +table_names(request) Vec~String~
        +create_table(request) Arc~BaseTable~
        +open_table(request) Arc~BaseTable~
        +clone_table(request) Arc~BaseTable~
        +drop_table(name, namespace)
        +list_namespaces(request)
    }
    
    class BaseTable {
        <<trait>>
        +name() str
        +schema() SchemaRef
        +count_rows() usize
    }
    
    Connection --> Database : "delegates to"
    Database --> BaseTable : "manages"
```

Sources: [rust/lancedb/src/connection.rs:587-826](), [rust/lancedb/src/database.rs:36-172]()

### Delegation Pattern

The `Connection` struct acts as a facade, delegating operations to the underlying `Database` trait implementation while providing:

1. **Builder Patterns**: Returns builder objects like `CreateTableBuilder` [rust/lancedb/src/connection.rs:658-671]() or `OpenTableBuilder` [rust/lancedb/src/connection.rs:711-718]().
2. **Embedding Registry**: Manages embedding functions via `MemoryRegistry` or custom `EmbeddingRegistry` [rust/lancedb/src/connection.rs:596-597]().
3. **Type Safety**: Wraps raw database operations with type-safe builders.

## Table Operation Builders

LanceDB uses the builder pattern extensively for table operations. Each builder accumulates parameters before executing the operation.

Title: Table Operation Builders
```mermaid
graph LR
    subgraph "Table Listing"
        TN1["connection.table_names()"] --> TNB["TableNamesBuilder"]
        TNB --> TNB_methods["- start_after(str)<br/>- limit(u32)<br/>- namespace(Vec)"]
        TNB_methods --> TNB_exec["execute()"]
        TNB_exec --> TNB_result["Vec<String>"]
    end
    
    subgraph "Table Creation"
        CT1["connection.create_table(name, data)"] --> CTB["CreateTableBuilder"]
        CT2["connection.create_empty_table(name, schema)"] --> CTB
        CTB --> CTB_methods["- mode(CreateTableMode)<br/>- write_options(WriteOptions)<br/>- storage_option(k, v)<br/>- add_embedding(def)<br/>- namespace(Vec)<br/>- location(str)"]
        CTB_methods --> CTB_exec["execute()"]
        CTB_exec --> CTB_result["Table"]
    end
    
    subgraph "Table Opening"
        OT1["connection.open_table(name)"] --> OTB["OpenTableBuilder"]
        OTB --> OTB_methods["- index_cache_size(u32)<br/>- lance_read_params(ReadParams)<br/>- storage_option(k, v)<br/>- namespace(Vec)"]
        OTB_methods --> OTB_exec["execute()"]
        OTB_exec --> OTB_result["Table"]
    end
```

Sources: [rust/lancedb/src/connection.rs:75-115](), [rust/lancedb/src/connection/create_table.rs:17-165](), [rust/lancedb/src/connection.rs:118-232]()

### TableNamesBuilder

Simple builder for listing tables with pagination:

- `start_after(String)` - Start listing after this table name [rust/lancedb/src/connection.rs:93-96]().
- `limit(u32)` - Maximum number of table names to return [rust/lancedb/src/connection.rs:99-102]().
- `namespace(Vec<String>)` - Namespace path to list tables from [rust/lancedb/src/connection.rs:105-108]().

### CreateTableBuilder

Accumulates parameters for creating a new table:

- `mode(CreateTableMode)` - Control behavior when table exists: `Create`, `Overwrite`, or `ExistOk` [rust/lancedb/src/connection/create_table.rs:42-45]().
- `write_options(WriteOptions)` - Configure write behavior [rust/lancedb/src/connection/create_table.rs:48-51]().
- `storage_option(key, value)` - Set storage backend options [rust/lancedb/src/connection/create_table.rs:59-68]().
- `add_embedding(EmbeddingDefinition)` - Add embedding function to generate vectors [rust/lancedb/src/connection/create_table.rs:99-112]().
- `namespace(Vec<String>)` - Target namespace path for the table [rust/lancedb/src/connection/create_table.rs:115-118]().
- `location(String)` - Custom table location [rust/lancedb/src/connection/create_table.rs:124-127]().

### OpenTableBuilder

Configures how a table is opened:

- `index_cache_size(u32)` - Set size of index cache [rust/lancedb/src/connection.rs:156-159]().
- `lance_read_params(ReadParams)` - Advanced Lance dataset read parameters [rust/lancedb/src/connection.rs:164-167]().
- `storage_option(key, value)` - Override storage options for this table [rust/lancedb/src/connection.rs:175-184]().
- `namespace(Vec<String>)` - Namespace containing the table [rust/lancedb/src/connection.rs:215-218]().

## Node.js Implementation

Title: Node.js Connection Flow
```mermaid
graph TD
    JsUser["JavaScript User"] --> JsConnect["connect(uri, options)"]
    JsConnect --> JsConnClass["Connection.new()"]
    
    JsConnClass --> NapiCall["NAPI Bridge"]
    NapiCall --> RustConnBuilder["ConnectBuilder::new(uri)"]
    
    RustConnBuilder --> ApplyOpts["Apply options:<br/>- storage_options<br/>- client_config<br/>- api_key/region<br/>- session"]
    ApplyOpts --> RustExec["builder.execute()"]
    
    RustExec --> RustConn["LanceDBConnection"]
    RustConn --> JsWrap["Connection (JS wrapper)"]
    JsWrap --> JsReturn["Return Connection"]
```

Sources: [nodejs/lancedb/connection.ts:132-210](), [nodejs/src/connection.rs:82-140]()

The Node.js implementation uses N-API to bridge JavaScript to Rust:

1. JavaScript calls `connect()` which calls the static factory `Connection.new()` [nodejs/src/connection.rs:82-86]().
2. The Rust NAPI binding creates a `ConnectBuilder` [nodejs/src/connection.rs:87]().
3. It maps `ConnectionOptions` (read consistency, storage options, cloud credentials) to the builder [nodejs/src/connection.rs:88-138]().
4. `builder.execute().await` returns a Rust `Connection`, which is then wrapped in a NAPI class [nodejs/src/connection.rs:139]().

## Database-Specific Options

Each database type has its own options structure that can be passed via `database_options()`:

### ListingDatabaseOptions

Controls behavior of filesystem/object-store databases:

- `new_table_config` - Configuration for `LanceFileVersion`, V2 manifest paths, and stable row IDs [rust/lancedb/src/database/listing.rs:47-64]().
- `storage_options` - Key-value pairs for object store backends [rust/lancedb/src/database/listing.rs:71-77]().

### RemoteDatabaseOptions

Configuration for LanceDB Cloud connections:

- `api_key` - Authentication key [rust/lancedb/src/remote/db.rs:99]().
- `region` - Cloud region (default: "us-east-1") [rust/lancedb/src/remote/db.rs:102]().
- `host_override` - Custom endpoint for Enterprise/on-prem [rust/lancedb/src/remote/db.rs:107]().
- `storage_options` - Subset of storage options supported by Enterprise [rust/lancedb/src/remote/db.rs:114]().

Sources: [rust/lancedb/src/database/listing.rs:67-78](), [rust/lancedb/src/remote/db.rs:98-115]()

---

# Page: Local, Remote, and Namespace Databases

# Local, Remote, and Namespace Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/python/lancedb/db.py](python/python/lancedb/db.py)
- [python/python/lancedb/namespace.py](python/python/lancedb/namespace.py)
- [python/python/lancedb/remote/db.py](python/python/lancedb/remote/db.py)
- [python/python/tests/test_db.py](python/python/tests/test_db.py)
- [python/python/tests/test_namespace.py](python/python/tests/test_namespace.py)
- [python/python/tests/test_remote_db.py](python/python/tests/test_remote_db.py)
- [python/src/connection.rs](python/src/connection.rs)
- [rust/lancedb/src/connection.rs](rust/lancedb/src/connection.rs)
- [rust/lancedb/src/database.rs](rust/lancedb/src/database.rs)
- [rust/lancedb/src/database/listing.rs](rust/lancedb/src/database/listing.rs)
- [rust/lancedb/src/database/namespace.rs](rust/lancedb/src/database/namespace.rs)
- [rust/lancedb/src/remote.rs](rust/lancedb/src/remote.rs)
- [rust/lancedb/src/remote/db.rs](rust/lancedb/src/remote/db.rs)

</details>



## Purpose and Scope

This document describes the three `Database` trait implementations in LanceDB and how they support different deployment scenarios. Each implementation provides table management capabilities but differs in storage architecture, network topology, and feature support.

- **ListingDatabase**: Direct filesystem/object store access for local or self-hosted deployments.
- **RemoteDatabase**: REST API client for LanceDB Cloud and Enterprise.
- **LanceNamespaceDatabase**: Pluggable namespace abstraction for custom table management systems and catalog integration.

For information about the `Database` trait interface and table operations, see [Connection and Database Management](#4). For namespace operations specifically, see [Namespace System](#4.3).

## Database Trait Architecture

All database implementations satisfy the `Database` trait, which defines a consistent interface for table management operations regardless of the underlying storage or network topology.

### Code Entity Mapping: Database Implementations

The following diagram maps the high-level database concepts to the specific Rust structs and traits in the codebase.

```mermaid
classDiagram
    class Database {
        <<trait>>
        +uri() String
        +table_names(request) Vec~String~
        +create_table(request) Arc~BaseTable~
        +open_table(request) Arc~BaseTable~
        +drop_table(name, namespace)
        +list_namespaces(request) ListNamespacesResponse
        +create_namespace(request) CreateNamespaceResponse
        +read_consistency() ReadConsistency
    }
    
    class ListingDatabase {
        -object_store: Arc~ObjectStore~
        -base_path: Path
        -storage_options: HashMap
        -new_table_config: NewTableConfig
        -session: Arc~Session~
        +table_uri(name) String
    }
    
    class RemoteDatabase {
        -client: RestfulLanceDbClient
        -table_cache: Cache
        -namespace_headers: HashMap
        -tls_config: Option~TlsConfig~
    }
    
    class LanceNamespaceDatabase {
        -namespace: Arc~LanceNamespace~
        -storage_options: HashMap
        -uri: String
        -pushdown_operations: HashSet~PushdownOperation~
    }
    
    Database <|.. ListingDatabase
    Database <|.. RemoteDatabase
    Database <|.. LanceNamespaceDatabase
```

**Sources:** [rust/lancedb/src/database.rs:39-173](), [rust/lancedb/src/database/listing.rs:233-258](), [rust/lancedb/src/remote/db.rs:201-210](), [rust/lancedb/src/database/namespace.rs:63-85]()

## ListingDatabase: Local and Cloud Object Store Access

`ListingDatabase` is the default database implementation for direct storage access. It treats tables as directories with the `.lance` extension in a base directory, discovering tables through filesystem listing operations.

### Architecture and Components

```mermaid
graph TB
    subgraph "ListingDatabase Structure"
        LD["ListingDatabase"]
        OS["ObjectStore<br/>(lance_io)"]
        BP["base_path"]
        SO["storage_options<br/>HashMap"]
        NTC["NewTableConfig"]
    end
    
    subgraph "Supported Storage Backends"
        LOCAL["LocalFileSystem"]
        S3["S3"]
        GCS["Google Cloud Storage"]
        AZURE["Azure Blob Storage"]
    end
    
    subgraph "Table Discovery"
        TU["table_uri(name)"]
        DIR["Directory Listing"]
        VALID["validate_table_name()"]
    end
    
    LD --> OS
    LD --> BP
    LD --> SO
    LD --> NTC
    
    OS -.-> LOCAL
    OS -.-> S3
    OS -.-> GCS
    OS -.-> AZURE
    
    LD --> TU
    TU --> VALID
    LD --> DIR
```

**Sources:** [rust/lancedb/src/database/listing.rs:233-257](), [rust/lancedb/src/database/listing.rs:282-406](), [rust/lancedb/src/database/listing.rs:461-480](), [rust/lancedb/src/utils.rs:28-28]()

### New Table Configuration

`ListingDatabase` supports global configuration for newly created tables via `NewTableConfig`. This allows setting format defaults at the connection level.

| Configuration | Type | Default | Description |
|--------------|------|---------|-------------|
| `data_storage_version` | `LanceFileVersion` | Stable | Lance file format version (e.g., V1, V2) |
| `enable_v2_manifest_paths` | `bool` | false | Use V2 manifest path structure for efficiency |
| `enable_stable_row_ids` | `bool` | false | Enable stable row IDs across compaction and updates |

**Sources:** [rust/lancedb/src/database/listing.rs:49-66](), [rust/lancedb/src/database/listing.rs:89-113]()

## RemoteDatabase: LanceDB Cloud Client

`RemoteDatabase` implements the `Database` trait as a REST API client. It communicates with remote servers (Cloud or Enterprise) over HTTPS and caches table metadata locally using the `moka` cache.

### Client Architecture

```mermaid
graph TB
    subgraph "RemoteDatabase Core"
        RD["RemoteDatabase"]
        CLIENT["RestfulLanceDbClient"]
        CACHE["table_cache<br/>moka::future::Cache"]
        TLS["TlsConfig"]
    end
    
    subgraph "HTTP Stack (rust/lancedb/src/remote/client.rs)"
        SENDER["Sender<br/>(reqwest)"]
        RETRY["RetryConfig"]
        TIMEOUT["TimeoutConfig"]
        HP["HeaderProvider"]
    end
    
    subgraph "Remote Server"
        API["LanceDB Cloud API"]
        VERS["ServerVersion"]
    end
    
    RD --> CLIENT
    RD --> CACHE
    CLIENT --> SENDER
    SENDER --> API
    CLIENT --> RETRY
    CLIENT --> TIMEOUT
    CLIENT --> HP
    RD --> TLS
```

**Sources:** [rust/lancedb/src/remote/db.rs:201-210](), [rust/lancedb/src/remote/client.rs:33-62](), [rust/lancedb/src/remote/client.rs:128-161]()

### Server Version Negotiation

`RemoteDatabase` tracks the `ServerVersion` to enable/disable features based on API compatibility. This allows the SDK to remain backward compatible while supporting new server features.

| Feature Method | Server Version Required | Description |
|---------------|-------------------------|-------------|
| `support_multivector` | `>= 0.2.0` | Support for multiple vector columns per table |
| `support_structural_fts` | `>= 0.3.0` | Support for advanced full-text search structures |
| `support_multipart_write` | `>= 0.4.0` | Support for multipart upload/write operations |
| `support_blobs` | `>= 0.5.0` | Support for Lance blob columns |

**Sources:** [rust/lancedb/src/remote/db.rs:54-89]()

## LanceNamespaceDatabase: Pluggable Namespace Backend

`LanceNamespaceDatabase` delegates table management to a `LanceNamespace` implementation. This is used when the catalog (the mapping of names to storage locations) is managed by an external service or custom logic.

### Architecture Overview

```mermaid
graph TB
    subgraph "LanceNamespaceDatabase (rust/lancedb/src/database/namespace.rs)"
        LND["LanceNamespaceDatabase"]
        NS["namespace<br/>Arc~dyn LanceNamespace~"]
        PO["pushdown_operations<br/>HashSet~NamespaceClientPushdownOperation~"]
    end
    
    subgraph "External Integration"
        LNI["ConnectBuilder<br/>(lance_namespace_impls)"]
        REST["RestNamespace"]
        DIR["DirectoryNamespace"]
    end
    
    LND --> NS
    NS -.->|connected via| LNI
    LNI -.-> REST
    LNI -.-> DIR
```

**Sources:** [rust/lancedb/src/database/namespace.rs:63-85](), [rust/lancedb/src/database/namespace.rs:156-173]()

### Table Creation and Location Resolution

When `create_table` is called on a `LanceNamespaceDatabase`, it follows a multi-step resolution process:
1. **Check Existing**: It checks if the table exists via `namespace.describe_table` [rust/lancedb/src/database/namespace.rs:16-17]().
2. **Namespace Declaration**: If the table is new, it requests a table declaration from the namespace via `DeclareTableRequest` [rust/lancedb/src/database/namespace.rs:16-17]().
3. **Location Resolution**: The namespace returns a storage location and optional storage options.
4. **Native Creation**: The database then creates a `NativeTable` at that resolved location [rust/lancedb/src/database/namespace.rs:27-27]().

## Connection and URI Routing

The `connect` function serves as a factory, routing to the correct implementation based on the provided URI and options.

### URI Scheme Routing Logic

| URI Scheme | Database Implementation | Implementation File |
|------------|-------------------------|---------------------|
| `db://` | `RemoteDatabase` | [rust/lancedb/src/remote/db.rs]() |
| `s3://`, `gs://`, `az://` | `ListingDatabase` | [rust/lancedb/src/database/listing.rs]() |
| `file://` or Path | `ListingDatabase` | [rust/lancedb/src/database/listing.rs]() |
| `namespace://` | `LanceNamespaceDatabase` | [rust/lancedb/src/database/namespace.rs]() |

**Sources:** [rust/lancedb/src/connection.rs:1054-1137](), [python/python/lancedb/db.py:35-43]()

### Python Connection Handling

In Python, the `connect` function can return either a local `LanceDBConnection`, a `RemoteDBConnection`, or a `LanceNamespaceDBConnection`.

```mermaid
graph LR
    subgraph "Python connect() routing"
        C["lancedb.connect()"]
        COND{"api_key set?"}
        NS_COND{"namespace_client set?"}
    end
    
    subgraph "Implementations"
        RDC["RemoteDBConnection"]
        LDC["LanceDBConnection"]
        NSC["LanceNamespaceDBConnection"]
    end
    
    C --> NS_COND
    NS_COND -- "Yes" --> NSC
    NS_COND -- "No" --> COND
    COND -- "Yes" --> RDC
    COND -- "No" --> LDC
```

**Sources:** [python/python/lancedb/db.py:79-108](), [python/python/lancedb/remote/db.py:102-180](), [python/python/lancedb/namespace.py:46-49]()

## Feature Comparison Matrix

| Feature | ListingDatabase | RemoteDatabase | LanceNamespaceDatabase |
|---------|----------------|----------------|----------------------|
| **Storage Access** | Direct (OSS) | Via API | Direct (Delegated) |
| **Caching** | No | Table metadata (moka) | No |
| **Authentication** | Storage-level | API Key / Bearer | Namespace-level |
| **Pushdown** | No | All operations | Configurable (`QueryTable`, `CreateTable`) |
| **Consistency** | Configurable Interval | Managed by Cloud | `FreshnessBaselines` provider |
| **Versioning** | Local | Cloud-managed | Managed by Namespace |

**Sources:** [rust/lancedb/src/database/listing.rs:71-77](), [rust/lancedb/src/remote/db.rs:201-210](), [rust/lancedb/src/database/namespace.rs:63-85](), [rust/lancedb/src/connection.rs:51-72]()

Sources: [rust/lancedb/src/database.rs:39-173](), [rust/lancedb/src/database/listing.rs:49-113](), [rust/lancedb/src/remote/db.rs:54-210](), [rust/lancedb/src/database/namespace.rs:63-173](), [python/python/lancedb/db.py:79-108](), [python/python/lancedb/remote/db.py:102-180](), [python/python/lancedb/namespace.py:46-49]()

---

# Page: Namespace System

# Namespace System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/python/lancedb/db.py](python/python/lancedb/db.py)
- [python/python/lancedb/namespace.py](python/python/lancedb/namespace.py)
- [python/python/lancedb/remote/db.py](python/python/lancedb/remote/db.py)
- [python/python/tests/test_db.py](python/python/tests/test_db.py)
- [python/python/tests/test_namespace.py](python/python/tests/test_namespace.py)
- [python/python/tests/test_namespace_integration.py](python/python/tests/test_namespace_integration.py)
- [python/python/tests/test_remote_db.py](python/python/tests/test_remote_db.py)
- [python/src/connection.rs](python/src/connection.rs)
- [python/uv.lock](python/uv.lock)
- [rust/lancedb/src/table/query.rs](rust/lancedb/src/table/query.rs)

</details>



## Purpose and Scope

The namespace system provides hierarchical organization and multi-tenancy support for LanceDB tables. Namespaces enable logical grouping of tables, isolated table management across different tenants or projects, and dynamic resolution of table locations and credentials. This document covers namespace operations, the database implementation types and their namespace capabilities, storage options inheritance, and integration with the `lance-namespace` crate.

## Namespace Concepts

### Hierarchical Organization

Namespaces in LanceDB are represented as a `Vec<String>` (or `List[str]` in Python), forming a hierarchical path. An empty vector `[]` represents the root namespace. Child namespaces are expressed as paths like `["project_a"]` or `["project_a", "team_1"]`.

```mermaid
graph TD
    Root["Root Namespace<br/>[]"]
    ProjA["project_a<br/>['project_a']"]
    ProjB["project_b<br/>['project_b']"]
    Team1["team_1<br/>['project_a', 'team_1']"]
    Team2["team_2<br/>['project_a', 'team_2']"]
    
    Root --> ProjA
    Root --> ProjB
    ProjA --> Team1
    ProjA --> Team2
    
    Table1["table1"]
    Table2["table2"]
    Table3["table3"]
    
    Team1 --> Table1
    Team1 --> Table2
    Team2 --> Table3
```

**Diagram: Hierarchical Namespace Structure**

Sources: [python/python/lancedb/db.py:82-105](), [python/python/lancedb/db.py:205-226]()

### Namespace Identifiers

Throughout the codebase, namespace identifiers are consistently represented:

| Language | Type | Root Namespace | Example Child |
|----------|------|----------------|---------------|
| Rust | `Vec<String>` | `vec![]` | `vec!["ns1".to_string(), "ns2".to_string()]` |
| Python | `List[str]` | `[]` | `["ns1", "ns2"]` |

Sources: [python/src/connection.rs:132-132](), [python/python/lancedb/db.py:112-115]()

## Database Implementations and Namespace Support

LanceDB provides three database implementations with varying levels of namespace support:

```mermaid
graph TB
    subgraph "Database Implementations"
        ListingDB["ListingDatabase"]
        RemoteDB["RemoteDatabase"]
        NsDB["LanceNamespaceDatabase"]
    end
    
    subgraph "Namespace Integration"
        LocalFs["Local Filesystem<br/>Flat Structure"]
        RestAPI["REST API<br/>Cloud/Enterprise"]
        NsCrate["lance-namespace crate<br/>Pluggable Backends"]
    end
    
    ListingDB --> LocalFs
    RemoteDB --> RestAPI
    NsDB --> NsCrate
```

**Diagram: Database Implementation Mapping**

Sources: [python/python/lancedb/remote/db.py:102-117](), [python/python/lancedb/namespace.py:53-63](), [python/src/connection.rs:24-26]()

### ListingDatabase

The `ListingDatabase` is a filesystem-based implementation where tables are folders. It has **limited namespace support**:

- Tables are typically stored in a flat directory structure.
- Namespace operations like `create_namespace` or `list_namespaces` are implemented to return empty results or errors as they do not support nested folder structures by default.

Sources: [python/python/lancedb/db.py:133-135]()

### RemoteDatabase

The `RemoteDatabase` connects to LanceDB Cloud or Enterprise and provides **full namespace support** via REST API:

- Implements all namespace operations (`list_namespaces`, `create_namespace`, `drop_namespace`, `describe_namespace`).
- Uses `RemoteDBConnection` to communicate with the remote service via the background event loop.
- Provides headers and authentication context to the remote namespace manager.

Sources: [python/python/lancedb/remote/db.py:200-230](), [python/python/lancedb/remote/db.py:170-180]()

### LanceNamespaceDatabase

The `LanceNamespaceDatabase` delegates table management to the `lance-namespace` crate. This allows for pluggable namespace implementations (e.g., directory-based, REST-based).

In Rust, this is implemented as a wrapper around the `LanceNamespace` trait.

Sources: [python/src/connection.rs:24-24](), [python/python/lancedb/namespace.py:53-63]()

## Namespace Operations

The `DBConnection` interface in Python defines the following core namespace operations:

| Operation | Parameters | Description |
|-----------|----------------|-------------|
| `list_namespaces` | `namespace_path`, `page_token`, `limit` | List immediate child namespace names. |
| `create_namespace` | `namespace_path`, `mode`, `properties` | Create a new namespace identifier. |
| `drop_namespace` | `namespace_path`, `mode`, `behavior` | Drop a namespace (restrict or cascade). |
| `describe_namespace` | `namespace_path` | Get the namespace properties. |
| `list_tables` | `namespace_path`, `page_token`, `limit` | List all tables in a specific namespace. |

Sources: [python/python/lancedb/db.py:82-166](), [python/python/lancedb/db.py:228-233]()

### Creation Modes

When creating a namespace, several modes are supported:
- **create**: Fail if the namespace already exists.
- **exist_ok**: Do nothing if the namespace already exists.
- **overwrite**: Replace the existing namespace.

Sources: [python/python/lancedb/namespace_utils.py:11-28]()

## Table Operations with Namespaces

All table operations (`create_table`, `open_table`, `drop_table`) accept an optional `namespace_path`.

### Creating Tables

When creating a table through a connection, the `namespace_path` is passed to the underlying storage layer.

**Python:**
```python
db.create_table("my_table", data=data, namespace_path=["my_ns"])
```

**Rust FFI Layer:**
The `create_table` function in `connection.rs` extracts the `namespace_path` and applies it to the builder.

Sources: [python/python/lancedb/db.py:288-305](), [python/src/connection.rs:162-165]()

### Opening Tables

The table opening logic handles namespace-aware table resolution. If a `namespace_client` is provided, it can be used for server-side query execution.

Sources: [python/src/connection.rs:171-179](), [python/python/lancedb/db.py:408-412]()

## Python Namespace Integration

The Python SDK provides specialized connection classes for namespace-backed databases.

```mermaid
graph TD
    Connect["lancedb.connect()"]
    NsConnect["lancedb.connect_namespace()"]
    
    LanceNsDB["LanceNamespaceDBConnection"]
    AsyncLanceNsDB["AsyncLanceNamespaceDBConnection"]
    
    Connect -->|"if namespace_client_impl"| NsConnect
    NsConnect --> LanceNsDB
    NsConnect --> AsyncLanceNsDB
```

**Diagram: Python Namespace Connection Flow**

Sources: [python/python/lancedb/namespace.py:46-49](), [python/python/lancedb/namespace.py:53-63]()

### Server-Side Query Pushdown

In namespace-backed connections, LanceDB can push queries down to the namespace server. The `_query_to_namespace_request` function converts a local `Query` object into a `QueryTableRequest` for the server, handling vector parameters, filters, and limits.

```mermaid
graph LR
    UserQuery["Query Object"]
    Converter["_query_to_namespace_request"]
    NsReq["QueryTableRequest"]
    Client["LanceNamespace Client"]
    Server["Namespace Server"]

    UserQuery --> Converter
    Converter --> NsReq
    NsReq --> Client
    Client --> Server
```

**Diagram: Query Pushdown Transformation**

Sources: [python/python/lancedb/namespace.py:75-198](), [rust/lancedb/src/table/query.rs:51-65]()

## Java SDK: Namespace Client Builder

The Java SDK utilizes the `LanceDbNamespaceClientBuilder` to configure connections to namespace-aware backends. This builder allows setting properties and implementations for the underlying namespace management.

## Storage Options Inheritance

Namespaces play a key role in managing storage configurations. Storage options defined at the database level are inherited by tables opened within that namespace.

- `RemoteDBConnection` passes storage options to the async connection.
- `LanceNamespaceDatabase` can use a `storage_options_provider` that fetches credentials dynamically from the namespace service (e.g., temporary S3 tokens).

Sources: [python/python/lancedb/remote/db.py:177-179](), [python/src/connection.rs:171-179]()

## Implementation Details

### Pushdown Gate

The `execute_query` function in the Rust core checks `can_execute_namespace_query` to decide between local DataFusion execution or server-side pushdown. Pushdown is typically only routed when on the default branch and when the table has the `QueryTable` operation enabled.

Sources: [rust/lancedb/src/table/query.rs:51-65](), [rust/lancedb/src/table/query.rs:67-86]()

### Table Name Validation

Table names within namespaces must follow specific validation rules. The `validate_table_name` utility ensures names do not conflict with system requirements.

Sources: [python/python/lancedb/util.py:41-58](), [python/python/lancedb/db.py:57-58]()

---

# Page: Storage Configuration

# Storage Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/__test__/s3_integration.test.ts](nodejs/__test__/s3_integration.test.ts)
- [python/CONTRIBUTING.md](python/CONTRIBUTING.md)
- [python/Makefile](python/Makefile)
- [python/python/tests/test_s3.py](python/python/tests/test_s3.py)
- [rust/lancedb/src/io/object_store.rs](rust/lancedb/src/io/object_store.rs)
- [rust/lancedb/src/io/object_store/io_tracking.rs](rust/lancedb/src/io/object_store/io_tracking.rs)

</details>



Storage configuration in LanceDB controls how data is stored and accessed across different storage backends. This includes configuring cloud object stores (S3, GCS, Azure), local filesystem settings, credential management, and storage-specific performance tuning.

## Overview

LanceDB uses the `object_store` crate to provide a unified interface to multiple storage backends. Storage options can be configured at three levels:

1.  **Connection Level** - Options set when connecting to a database that are inherited by all tables.
2.  **Table Creation** - Options that override connection-level settings when creating a table.
3.  **Table Open** - Options that override connection-level settings when opening an existing table.

Sources: [rust/lancedb/src/io/object_store.rs:9-13](), [rust/lancedb/src/database/listing.rs:66-77]()

## Storage Options Flow

```mermaid
graph TB
    subgraph "Configuration Sources"
        ConnOpts["Connection<br/>storage_options"]
        CreateOpts["CreateTableBuilder<br/>storage_option()"]
        OpenOpts["OpenTableBuilder<br/>storage_option()"]
    end
    
    subgraph "Database Implementations"
        ListingDB["ListingDatabase<br/>storage_options: HashMap"]
        RemoteDB["RemoteDatabase<br/>RemoteDatabaseOptions"]
    end
    
    subgraph "Storage Layer"
        ObjectStoreParams["ObjectStoreParams<br/>storage_options"]
        ObjectStore["ObjectStore<br/>from_uri_and_params()"]
        Mirroring["MirroringObjectStore<br/>primary + secondary"]
    end
    
    subgraph "Table Operations"
        NativeTable["NativeTable<br/>lance::Dataset"]
        InsertExec["InsertExec<br/>WriteParams"]
        RemoteInsert["RemoteInsertExec<br/>HttpSend"]
    end
    
    ConnOpts -->|"inherited"| ListingDB
    ConnOpts -->|"inherited"| RemoteDB
    
    CreateOpts -->|"override"| NativeTable
    OpenOpts -->|"override"| NativeTable
    
    ListingDB --> ObjectStoreParams
    ObjectStoreParams --> ObjectStore
    ObjectStore --> Mirroring
    
    NativeTable --> InsertExec
    RemoteDB --> RemoteInsert
```

Sources: [rust/lancedb/src/io/object_store.rs:21-24](), [rust/lancedb/src/table/datafusion/insert.rs:79-87](), [rust/lancedb/src/remote/table/insert.rs:40-51]()

## Mirroring and IO Tracking

LanceDB provides specialized `ObjectStore` wrappers to optimize performance and monitor activity.

### MirroringObjectStore
The `MirroringObjectStore` mirrors writes to a secondary (typically low-latency, less durable) store before committing to a primary (durable, high-latency) store. This is useful for hybrid cloud/local setups.

*   **Implementation**: It wraps two `ObjectStore` instances: `primary` and `secondary` [rust/lancedb/src/io/object_store.rs:22-25]().
*   **Write Behavior**: Data is written to the `secondary` store first, then the `primary` [rust/lancedb/src/io/object_store.rs:66-71](). For multipart uploads, it uses `MirroringUpload` to sequence parts [rust/lancedb/src/io/object_store.rs:89-90](), [rust/lancedb/src/io/object_store.rs:154-160]().
*   **Manifest Exception**: Files named `_latest.manifest` are identified via the `PrimaryOnly` trait and are only written to the primary store to ensure consistency [rust/lancedb/src/io/object_store.rs:42-46](), [rust/lancedb/src/io/object_store.rs:64-65]().
*   **Read Behavior**: Reads (`get_opts`, `list`) are always routed to the `primary` store only [rust/lancedb/src/io/object_store.rs:92-99]().

### IoTrackingStore
The `IoTrackingStore` provides telemetry for storage operations. It records IOPS and byte counts for both reads and writes [rust/lancedb/src/io/object_store/io_tracking.rs:33-36]().

*   **Metrics**: Tracks `read_iops`, `read_bytes`, `write_iops`, and `write_bytes` in an `IoStats` struct [rust/lancedb/src/io/object_store/io_tracking.rs:18-24]().
*   **Usage**: Integrated via `IoStatsHolder`, which implements `WrappingObjectStore` to inject the tracking layer into the storage stack [rust/lancedb/src/io/object_store/io_tracking.rs:53-60]().
*   **Implementation Details**: It uses an `Arc<Mutex<IoStats>>` to safely record metrics across async tasks [rust/lancedb/src/io/object_store/io_tracking.rs:35-35](). Methods like `record_read` and `record_write` handle potential mutex poisoning [rust/lancedb/src/io/object_store/io_tracking.rs:68-79]().

Sources: [rust/lancedb/src/io/object_store.rs:21-71](), [rust/lancedb/src/io/object_store/io_tracking.rs:18-60]()

## Cloud Storage Configuration

### AWS S3 and DynamoDB
LanceDB supports S3 as a storage backend and can use DynamoDB for commit coordination to enable concurrent writers on S3.

**S3 Configuration Keys:**
Accepted in `storage_options` (or `storageOptions` in Node.js) [python/python/tests/test_s3.py:16-23](), [nodejs/__test__/s3_integration.test.ts:30-37]():
*   `aws_access_key_id` / `awsAccessKeyId`: AWS access key.
*   `aws_secret_access_key` / `awsSecretAccessKey`: AWS secret key.
*   `aws_endpoint` / `awsEndpoint`: Custom S3 endpoint (e.g., LocalStack, MinIO).
*   `aws_region` / `awsRegion`: AWS region.
*   `allow_http` / `allowHttp`: Set to "true" for non-HTTPS endpoints.

**Server-Side Encryption (SSE):**
Encryption can be configured at the connection or table level using `aws_server_side_encryption` and `aws_sse_kms_key_id` [python/python/tests/test_s3.py:124-127](). In Node.js, these are passed as `awsServerSideEncryption` and `awsSseKmsKeyId` [nodejs/__test__/s3_integration.test.ts:187-190]().

**DynamoDB Integration:**
To use DynamoDB for multi-writer consistency, use the `s3+ddb://` scheme and specify `ddbTableName` in the URI [python/python/tests/test_s3.py:183-183](). The DynamoDB table must have a partition key `base_uri` (String) and a sort key `version` (Number) [python/python/tests/test_s3.py:163-174](), [nodejs/__test__/s3_integration.test.ts:241-253]().

Sources: [python/python/tests/test_s3.py:16-23](), [python/python/tests/test_s3.py:111-152](), [python/python/tests/test_s3.py:180-208](), [nodejs/__test__/s3_integration.test.ts:30-37](), [nodejs/__test__/s3_integration.test.ts:237-258]()

## Storage Performance Tuning

### Write Progress Tracking
During write operations, LanceDB tracks progress including row counts and byte throughput.

*   **WriteProgress**: A snapshot containing `elapsed` time, `output_rows`, `output_bytes`, and `active_tasks` [rust/lancedb/src/table/write_progress.rs:15-25]().
*   **Wire Bytes**: For remote writes, `WriteProgressTracker` captures IPC-encoded "wire bytes" which take precedence over in-memory Arrow sizes for accuracy [rust/lancedb/src/table/write_progress.rs:168-174]().

### Background Cache
The `BackgroundCache` is used to manage storage-related metadata (like credentials or manifests) that expire. It refreshes values in the background when they enter a `refresh_window` before the TTL expires, preventing blocking calls on the critical path [rust/lancedb/src/utils/background_cache.rs:64-75]().

Sources: [rust/lancedb/src/table/write_progress.rs:15-25](), [rust/lancedb/src/table/write_progress.rs:168-174](), [rust/lancedb/src/utils/background_cache.rs:64-80]()

## Implementation of Data Insertion

Data insertion logic differs between local (Native) and Remote backends:

| Feature | Native Table (`InsertExec`) | Remote Table (`RemoteInsertExec`) |
| :--- | :--- | :--- |
| **Data Format** | Native Lance fragments [rust/lancedb/src/table/datafusion/insert.rs:37-43]() | Arrow IPC Stream [rust/lancedb/src/remote/table/insert.rs:33-33]() |
| **Commit Logic** | Last partition commits atomically [rust/lancedb/src/table/datafusion/insert.rs:75-76]() | Server-side commit after upload [rust/lancedb/src/remote/table/insert.rs:37-38]() |
| **Parallelism** | Parallel `InsertBuilder` tasks [rust/lancedb/src/table/datafusion/insert.rs:75-75]() | Multipart upload via `upload_id` [rust/lancedb/src/remote/table/insert.rs:35-36]() |

### Insert Execution Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Exec as InsertExec / RemoteInsertExec
    participant Store as ObjectStore / HTTP Client
    
    App->>Exec: execute(partition)
    alt Native Table
        Exec->>Store: execute_uncommitted_stream()
        Store-->>Exec: Transaction Fragments
        Exec->>Exec: merge_transactions()
        Exec->>Store: commit()
    else Remote Table
        Exec->>Exec: stream_as_http_body()
        Exec->>Store: POST /v1/table/{id}/insert/
        Store-->>Exec: HTTP 200 OK
    end
    Exec-->>App: RecordBatch (count)
```

Sources: [rust/lancedb/src/table/datafusion/insert.rs:72-77](), [rust/lancedb/src/table/datafusion/insert.rs:197-201](), [rust/lancedb/src/remote/table/insert.rs:31-38](), [rust/lancedb/src/remote/table/insert.rs:144-155]()

---

# Page: Table Operations

# Table Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/js/classes/Table.md](docs/src/js/classes/Table.md)
- [nodejs/__test__/table.test.ts](nodejs/__test__/table.test.ts)
- [nodejs/lancedb/table.ts](nodejs/lancedb/table.ts)
- [nodejs/src/table.rs](nodejs/src/table.rs)
- [python/python/lancedb/_lancedb.pyi](python/python/lancedb/_lancedb.pyi)
- [python/python/lancedb/remote/table.py](python/python/lancedb/remote/table.py)
- [python/python/lancedb/table.py](python/python/lancedb/table.py)
- [python/python/tests/test_table.py](python/python/tests/test_table.py)
- [python/src/table.rs](python/src/table.rs)
- [rust/lancedb/src/remote/table.rs](rust/lancedb/src/remote/table.rs)
- [rust/lancedb/src/table.rs](rust/lancedb/src/table.rs)

</details>



## Purpose and Scope

This document covers the comprehensive set of operations available for working with LanceDB tables. Table operations include creating and opening tables, modifying data (add, update, delete, merge), managing schemas, version control, and optimization. This page focuses on the core table abstractions and operations available across all language bindings.

For specific implementation details of the query and search system, see [Query and Search System](#6). For indexing operations, see [Indexing System](#7). For information about establishing database connections, see [Connection and Database Management](#4).

---

## Table Architecture

LanceDB provides a unified table abstraction that works consistently across local datasets, remote cloud tables, and namespace-managed tables. The architecture centers on the `BaseTable` trait (Rust) or abstract class (Python/Node.js) with concrete implementations for different deployment modes.

### Core Abstraction Layer

```mermaid
graph TB
    subgraph "Table API Layer"
        Table["Table<br/>(User-Facing Wrapper)"]
        BaseTable["BaseTable Trait<br/>(Core Interface)"]
    end
    
    subgraph "Implementations"
        NativeTable["NativeTable<br/>(Lance Dataset)"]
        RemoteTable["RemoteTable<br/>(LanceDB Cloud)"]
        NamespaceTable["Table via<br/>LanceNamespaceDatabase"]
    end
    
    subgraph "Supporting Components"
        DatasetWrapper["DatasetConsistencyWrapper<br/>(lance::Dataset wrapper)"]
        EmbeddingRegistry["EmbeddingRegistry<br/>(Vector generation)"]
        Database["Database trait<br/>(Connection context)"]
    end
    
    Table --> BaseTable
    Table --> EmbeddingRegistry
    Table --> Database
    
    BaseTable --> NativeTable
    BaseTable --> RemoteTable
    BaseTable --> NamespaceTable
    
    NativeTable --> DatasetWrapper
    RemoteTable --> RestClient["RestfulLanceDbClient"]
    NamespaceTable --> LanceNamespace["LanceNamespace trait"]
    
    DatasetWrapper --> LanceDataset["lance::Dataset"]
```

**Sources:** [rust/lancedb/src/table.rs:510-624](), [rust/lancedb/src/table.rs:626-734](), [python/python/lancedb/table.py:557-807]()

### BaseTable Trait Definition

The `BaseTable` trait defines the core operations that all table implementations must support. It is the primary interface for polymorphism between local and remote storage backends.

| Method Category | Key Methods | Purpose |
|----------------|-------------|---------|
| **Metadata** | `name()`, `namespace()`, `id()`, `schema()` | Table identification and schema access |
| **Query Operations** | `create_plan()`, `query()`, `count_rows()` | Data retrieval and query execution |
| **Data Modification** | `add()`, `update()`, `delete()`, `merge_insert()` | Data manipulation operations |
| **Schema Management** | `add_columns()`, `alter_columns()`, `drop_columns()` | Schema evolution |
| **Index Operations** | `create_index()`, `list_indices()`, `drop_index()` | Index management |
| **Version Control** | `version()`, `checkout()`, `restore()`, `list_versions()` | Time travel and versioning |
| **Optimization** | `optimize()`, `tags()` | Table maintenance |

**Sources:** [rust/lancedb/src/table.rs:514-624](), [python/python/lancedb/_lancedb.pyi:158-214]()

### Table Wrapper Struct

The `Table` struct wraps a `BaseTable` implementation and provides additional functionality like embedding management. In Python, this is surfaced as `LanceTable`.

```mermaid
graph LR
    subgraph "Table Composition"
        Table["Table"]
        inner["inner: Arc&lt;dyn BaseTable&gt;"]
        database["database: Arc&lt;dyn Database&gt;"]
        embedding_registry["embedding_registry: Arc&lt;EmbeddingRegistry&gt;"]
    end
    
    Table --> inner
    Table --> database
    Table --> embedding_registry
    
    inner --> NativeOrRemote["NativeTable or RemoteTable"]
    database --> ConnContext["Connection context"]
    embedding_registry --> VectorGen["Automatic vector generation"]
```

**Sources:** [rust/lancedb/src/table.rs:626-634](), [rust/lancedb/src/table.rs:702-733](), [python/python/lancedb/table.py:23-24]()

---

## Table Lifecycle Operations

### Creating Tables

Tables are created through the database connection using `create_table()` or `create_empty_table()`. The process involves `TableDefinition` which tracks column kinds (Physical vs Embedding).

**Creation Modes (`CreateTableMode`):**

| Mode | Behavior | Use Case |
|------|----------|----------|
| `Create` | Fails if table exists | Default, prevents accidental overwrites |
| `Overwrite` | Replaces existing table | Full table replacement |
| `ExistOk` | Opens existing or creates new | Idempotent table creation |

```mermaid
sequenceDiagram
    participant User
    participant Connection
    participant Database
    participant TableImpl as "NativeTable/RemoteTable"
    participant Storage
    
    User->>Connection: create_table(name, data, schema, mode)
    Connection->>Connection: sanitize_data(data, schema)
    Connection->>Connection: validate_schema()
    Connection->>Database: create_table_with_mode()
    
    alt mode == Create
        Database->>Storage: check_exists()
        alt exists
            Storage-->>Database: exists
            Database-->>User: Error: TableAlreadyExists
        else
            Storage-->>Database: not exists
        end
    else mode == Overwrite
        Database->>Storage: drop_table_if_exists()
    end
    
    Database->>Storage: write_initial_data()
    Database->>Storage: write_manifest()
    Database->>TableImpl: construct table instance
    TableImpl-->>User: Table
```

For details, see [Creating and Opening Tables](#5.2).

**Sources:** [rust/lancedb/src/table.rs:97-117](), [python/python/lancedb/table.py:161-196](), [python/python/lancedb/_lancedb.pyi:106-123]()

### Opening Tables

Opening an existing table loads metadata and establishes access. LanceDB supports `open_from_namespace` which uses `DescribeTableRequest` to resolve table locations.

**Key parameters:**
- `index_cache_size`: Size of in-memory index cache.
- `storage_options`: Backend-specific configuration (S3, Azure, etc.).

**Sources:** [rust/lancedb/src/table.rs:34-40](), [python/python/lancedb/_lancedb.pyi:124-131]()

### Closing Tables

Tables can be explicitly closed. In the Python FFI layer, `Table.close()` invalidates the internal `LanceDbTable` reference. In Node.js, `Table.close()` performs a similar operation by taking the inner table reference.

**Sources:** [python/src/table.rs:264-274](), [python/python/lancedb/table.py:126-130](), [nodejs/src/table.rs:63-65]()

---

## Data Operations

### Add Operation

The add operation appends data using the `AddDataBuilder`. It handles `NaNVectorBehavior` and `AddDataMode`.

```mermaid
graph TB
    AddStart["table.add(data)"]
    
    AddStart --> Builder["Create AddDataBuilder"]
    Builder --> Options["Set options<br/>- mode: append/overwrite<br/>- NaN handling"]
    
    Options --> Convert["Convert data to Arrow"]
    Convert --> EmbedCheck["Check for embedding columns"]
    
    EmbedCheck -->|Has embeddings| GenEmbeddings["Generate embeddings"]
    EmbedCheck -->|No embeddings| ValidateSchema["Validate schema"]
    
    GenEmbeddings --> ValidateSchema
    ValidateSchema --> SanitizeVectors["Handle bad vectors<br/>(error/drop/fill)"]
    
    SanitizeVectors --> WriteData["Write data to storage"]
    WriteData --> UpdateManifest["Atomic manifest update"]
    UpdateManifest --> Result["Return AddResult<br/>(version number)"]
```

For details, see [Data Operations](#5.3).

**Sources:** [rust/lancedb/src/table.rs:83-84](), [rust/lancedb/src/table.rs:170-184](), [python/src/table.rs:93-110]()

### Update Operation

The update operation modifies existing rows using SQL expressions through the `UpdateBuilder`.

**UpdateResult structure:**
```rust
pub struct UpdateResult {
    pub rows_updated: u64,
    pub version: u64,
}
```

**Sources:** [rust/lancedb/src/table.rs:95](), [python/src/table.rs:65-89]()

### Delete Operation

The delete operation removes rows matching a predicate. It returns a `DeleteResult` containing the number of rows deleted and the new version.

**Sources:** [rust/lancedb/src/table.rs:85](), [python/src/table.rs:112-136]()

### Merge Insert Operation

Merge insert provides UPSERT functionality through the `MergeInsertBuilder`. It supports complex clauses like `when_matched_update_all` and `when_not_matched_insert_all`. For LSM-style writes, `LsmWriteSpec` can be used to configure sharding and MemWAL behavior.

**Sources:** [rust/lancedb/src/table.rs:68](), [python/src/table.rs:138-172](), [python/python/lancedb/merge.py:62-63](), [nodejs/lancedb/table.ts:184-209]()

---

## Schema Operations

### Schema Evolution

LanceDB supports evolving the table schema through `add_columns`, `alter_columns`, and `drop_columns`. These operations return results indicating the new table version.

| Operation | Result Type |
|-----------|-------------|
| Add Columns | `AddColumnsResult` |
| Alter Columns | `AlterColumnsResult` |
| Drop Columns | `DropColumnsResult` |

For details, see [Schema Management](#5.4).

**Sources:** [rust/lancedb/src/table.rs:93](), [python/src/table.rs:174-235]()

---

## Version Control and Tags

### Time Travel and Tags

LanceDB implements a versioning system where every write creates a new `Version`. Users can `checkout` historical versions or `restore` the table to a previous state.

```mermaid
graph LR
    subgraph "Version Timeline"
        V1["Version 1"]
        V2["Version 2"]
        V3["Version 3"]
        Latest["Latest"]
    end
    
    V1 --> V2
    V2 --> V3
    V3 --> Latest
    
    Tag1["Tag: 'prod'"] -.->|Reference| V2
    Tag2["Tag: 'test'"] -.->|Reference| V3
```

The `Tags` subsystem allows managing named references to versions. The `RemoteTable` implementation uses `RemoteTags` to interact with the cloud backend, ensuring consistency across distributed clients using freshness headers like `x-lancedb-min-version`.

For details, see [Version Control and Tags](#5.5).

**Sources:** [rust/lancedb/src/table.rs:18](), [rust/lancedb/src/table.rs:87](), [rust/lancedb/src/remote/table.rs:72-110](), [python/python/lancedb/_lancedb.pyi:194-198]()

---

## Optimization

The `optimize` operation performs maintenance tasks like compaction and pruning old versions.

**Optimization Actions:**
- `Compact`: Consolidates small files into larger ones.
- `Prune`: Removes old versions and unreferenced data files.
- `Cleanup`: Removes unverified data files.

**Sources:** [rust/lancedb/src/table.rs:91-92](), [python/src/table.rs:31-63](), [python/python/lancedb/_lancedb.pyi:208-213]()

---

# Page: Table Abstraction and API

# Table Abstraction and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/python/lancedb/_lancedb.pyi](python/python/lancedb/_lancedb.pyi)
- [python/python/lancedb/remote/table.py](python/python/lancedb/remote/table.py)
- [python/python/lancedb/table.py](python/python/lancedb/table.py)
- [python/python/tests/test_table.py](python/python/tests/test_table.py)
- [python/src/table.rs](python/src/table.rs)
- [rust/lancedb/src/remote/table.rs](rust/lancedb/src/remote/table.rs)
- [rust/lancedb/src/table.rs](rust/lancedb/src/table.rs)
- [rust/lancedb/src/table/dataset.rs](rust/lancedb/src/table/dataset.rs)
- [rust/lancedb/src/utils/background_cache.rs](rust/lancedb/src/utils/background_cache.rs)

</details>



## Purpose and Scope

This document covers the table abstraction layer in LanceDB, including the `BaseTable` trait, its implementations (`NativeTable` and `RemoteTable`), and the core API operations available on table objects. It explains how tables serve as the primary interface for data access and manipulation, abstracting over both local storage and remote cloud deployments.

The table API is designed to be multimodal, supporting physical data columns alongside embedding columns populated by an `EmbeddingRegistry` [rust/lancedb/src/table.rs:160-174]().

---

## BaseTable Trait

The `BaseTable` trait defines the core interface for all table operations in LanceDB. It is implemented by both `NativeTable` (for local storage) and `RemoteTable` (for LanceDB Cloud), providing a unified API regardless of deployment mode.

**BaseTable Trait Architecture**

```mermaid
graph TB
    BaseTable["BaseTable trait<br/>(table.rs)"] --> CoreOps["Core Operations"]
    BaseTable --> Impl["Implementations"]
    
    CoreOps --> Metadata["Metadata Ops:<br/>- name()<br/>- schema()<br/>- version()"]
    CoreOps --> Query["Query Ops:<br/>- query()<br/>- count_rows()"]
    CoreOps --> Mutate["Mutation Ops:<br/>- add()<br/>- update()<br/>- delete()<br/>- merge_insert()"]
    CoreOps --> Index["Index Ops:<br/>- create_index()<br/>- list_indices()"]
    CoreOps --> Version["Version Ops:<br/>- checkout()<br/>- restore()<br/>- list_versions()<br/>- tags()"]
    
    Impl --> NativeTable["NativeTable<br/>(table.rs)"]
    Impl --> RemoteTable["RemoteTable<br/>(remote/table.rs)"]
    
    NativeTable --> Dataset["DatasetConsistencyWrapper<br/>Lance Dataset"]
    RemoteTable --> RestClient["RestfulLanceDbClient<br/>HTTP API"]
```

The trait is defined with `#[async_trait]` to support asynchronous operations across all implementations. Key method signatures include:

| Method Category | Key Methods | Return Types |
|----------------|-------------|--------------|
| Metadata | `name()`, `schema()`, `version()` | `&str`, `Result<SchemaRef>`, `Result<u64>` |
| Querying | `query()`, `count_rows()` | `Query`, `Result<usize>` |
| Data Modification | `add()`, `update()`, `delete()` | `Result<AddResult>`, `Result<UpdateResult>`, `Result<DeleteResult>` |
| Index Management | `create_index()`, `list_indices()` | `IndexBuilder`, `Result<Vec<IndexConfig>>` |
| Version Control | `checkout()`, `restore()`, `tags()` | `Result<()>`, `Result<()>`, `Tags` |

**Sources:** [rust/lancedb/src/table.rs:514-632](), [rust/lancedb/src/table.rs:633-720]()

---

## Table Implementations

### NativeTable

`NativeTable` provides direct access to tables stored on local filesystem or object storage (S3, Azure, GCS). It wraps a `DatasetConsistencyWrapper` which manages a Lance `Dataset` [rust/lancedb/src/table.rs:1186-1191]().

**NativeTable Architecture**

```mermaid
graph TB
    NativeTable["NativeTable<br/>(table.rs)"] --> Components["Components"]
    
    Components --> Dataset["dataset:<br/>DatasetConsistencyWrapper"]
    Components --> Name["name: String"]
    Components --> EmbeddingReg["embedding_registry"]
    
    Dataset --> LanceDataset["Arc<lance::Dataset>"]
    Dataset --> ReadConsistency["ConsistencyMode"]
    
    LanceDataset --> Storage["Storage Layer"]
    Storage --> LocalFS["Local Filesystem"]
    Storage --> S3["S3/GCS/Azure<br/>via object_store"]
```

The `DatasetConsistencyWrapper` provides read consistency guarantees by periodically refreshing the dataset manifest [rust/lancedb/src/table/dataset.rs:19-26](). It supports three modes:
- **Lazy**: Only updates when explicitly asked [rust/lancedb/src/table/dataset.rs:40]().
- **Strong**: Always checks for a new version on every read [rust/lancedb/src/table/dataset.rs:42]().
- **Eventual**: Periodically checks in the background using a `BackgroundCache` [rust/lancedb/src/table/dataset.rs:43-52]().

**Sources:** [rust/lancedb/src/table.rs:1186-1210](), [rust/lancedb/src/table/dataset.rs:19-53]()

### RemoteTable

`RemoteTable` provides access to tables hosted on LanceDB Cloud through a REST API. It implements the same `BaseTable` trait but translates operations into HTTP requests [rust/lancedb/src/remote/table.rs:49-53]().

**RemoteTable Architecture**

```mermaid
graph TB
    RemoteTable["RemoteTable<br/>(remote/table.rs)"] --> Components["Components"]
    
    Components --> Client["client:<br/>RestfulLanceDbClient"]
    Components --> Identity["name, identifier"]
    Components --> Freshness["freshness:<br/>FreshnessState"]
    
    Client --> HTTPClient["reqwest::Client"]
    
    RemoteTable --> Operations["HTTP Operations"]
    Operations --> Query["/v1/table/{id}/query/"]
    Operations --> Insert["/v1/table/{id}/insert/"]
    Operations --> Update["/v1/table/{id}/update/"]
```

**Key Features:**
- **Freshness Headers**: Sends `x-lancedb-min-version` and `x-lancedb-min-read-version` to ensure monotonic reads [rust/lancedb/src/remote/table.rs:93-119]().
- **Background Refresh**: Uses `BackgroundCache` for schema metadata to reduce latency [rust/lancedb/src/remote/table.rs:87-88]().
- **Arrow IPC Streaming**: Result sets are handled as `SendableRecordBatchStream` derived from Arrow IPC readers [rust/lancedb/src/remote/table.rs:60-62]().

**Sources:** [rust/lancedb/src/remote/table.rs:49-143](), [rust/lancedb/src/remote/table.rs:93-119]()

---

## Table Wrapper Classes

### Python Table Classes

The Python SDK provides both a synchronous `Table` and an asynchronous `AsyncTable`. `RemoteTable` in Python wraps an `AsyncTable` handle and manages connection state for pickling/multiprocessing [python/python/lancedb/remote/table.py:71-85]().

**Python Table Structure**

```mermaid
graph TB
    PyTable["Table<br/>(table.py)"] --> Inner["_table: AsyncTable<br/>(Rust binding)"]
    PyTable --> Database["database:<br/>LanceDBConnection"]
    
    PyTable --> Methods["Method Categories"]
    Methods --> Query["Query Methods:<br/>- search()<br/>- query()"]
    Methods --> Mutate["Mutation Methods:<br/>- add()<br/>- update()<br/>- delete()"]
    
    Inner --> LOOP["LOOP.run()<br/>Sync-to-Async Bridge"]
    LOOP --> RustTable["rust/src/table.rs"]
```

**Sources:** [python/python/lancedb/table.py:10-92](), [python/python/lancedb/remote/table.py:71-112]()

---

## Core Table API

### Metadata and Schema Operations

**Schema Access**
The `schema()` method returns the table's Arrow schema. In the Rust core, `TableDefinition` stores the schema alongside column metadata [rust/lancedb/src/table.rs:177-181]().

**Multimodal Definitions**
`ColumnKind` allows columns to be defined as either `Physical` (user data) or `Embedding` (populated via embedding functions) [rust/lancedb/src/table.rs:162-167]().

**Sources:** [rust/lancedb/src/table.rs:162-181](), [python/python/lancedb/table.py:165-170]()

### Query Operations

**Row Counting**
The `count_rows()` method allows for counting rows with an optional SQL filter [rust/lancedb/src/table.rs:645-648]().

**Query Builders**
LanceDB uses a builder pattern for queries. The `query()` method returns a `Query` builder (Rust) or `LanceQueryBuilder` (Python) which allows chaining filters, projections, and limits [python/python/lancedb/table.py:85-90]().

**Sources:** [rust/lancedb/src/table.rs:645-648](), [python/python/lancedb/table.py:85-90]()

### Data Modification Operations

**Add Operation**
The `add()` method supports different `AddDataMode` variants: `Append` and `Overwrite` [rust/lancedb/src/table.rs:89](). In Python, it handles various input types (Pandas, Polars, Arrow) via `to_scannable` [python/python/lancedb/table.py:30-31]().

**Update and Delete**
Update operations use an `UpdateBuilder` to specify which rows to modify and what the new values should be [rust/lancedb/src/table.rs:111](). Delete operations accept a SQL predicate to identify rows for removal [rust/lancedb/src/table.rs:98]().

**Sources:** [rust/lancedb/src/table.rs:89-111](), [python/python/lancedb/table.py:224-240]()

### Index Operations

**Index Creation**
Indices are created using an `IndexBuilder`. Supported types include `IvfPq`, `HnswPq`, `BTree`, and `FTS` (Full-Text Search) [python/python/lancedb/table.py:60-73](). The core Rust API provides `create_index` which takes an `IndexBuilder` [rust/lancedb/src/table.rs:57]().

**Sources:** [rust/lancedb/src/table.rs:57-58](), [python/python/lancedb/table.py:60-73]()

### Version Control and Maintenance

**Time Travel**
The `DatasetConsistencyWrapper` handles "Time Travel" by pinning the dataset to a specific version via `new_time_travel` [rust/lancedb/src/table/dataset.rs:85-94]().

**Optimization**
Optimization involves actions like compaction and pruning old versions. The `optimize` method takes `OptimizeAction` and returns `OptimizeStats` [rust/lancedb/src/table.rs:104]().

**Sources:** [rust/lancedb/src/table/dataset.rs:85-94](), [rust/lancedb/src/table.rs:104]()

---

# Page: Creating and Opening Tables

# Creating and Opening Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deny.toml](deny.toml)
- [python/python/tests/test_blob.py](python/python/tests/test_blob.py)
- [rust/lancedb/src/blob.rs](rust/lancedb/src/blob.rs)
- [rust/lancedb/src/connection.rs](rust/lancedb/src/connection.rs)
- [rust/lancedb/src/connection/create_table.rs](rust/lancedb/src/connection/create_table.rs)
- [rust/lancedb/src/database.rs](rust/lancedb/src/database.rs)
- [rust/lancedb/src/database/listing.rs](rust/lancedb/src/database/listing.rs)
- [rust/lancedb/src/database/namespace.rs](rust/lancedb/src/database/namespace.rs)
- [rust/lancedb/src/lib.rs](rust/lancedb/src/lib.rs)
- [rust/lancedb/src/remote.rs](rust/lancedb/src/remote.rs)
- [rust/lancedb/src/remote/db.rs](rust/lancedb/src/remote/db.rs)
- [rust/lancedb/src/remote/table/blobs.rs](rust/lancedb/src/remote/table/blobs.rs)
- [rust/lancedb/tests/blob_integration.rs](rust/lancedb/tests/blob_integration.rs)

</details>



This document describes how to create new tables and open existing tables in LanceDB. It covers table creation modes, schema definition, builder patterns, and configuration options across the Rust core and language bindings.

For general table operations like adding, updating, and querying data, see [Data Operations](5.3). For schema modifications on existing tables, see [Schema Management](5.4).

## Overview

Tables in LanceDB are created and opened through builder patterns that provide flexible configuration. The core workflow involves:

1.  **Creating tables**: Initialize a new table with optional data and schema.
2.  **Opening tables**: Access existing tables with optional configuration.
3.  **Configuration**: Set storage options, index cache, namespaces, and other parameters.

All table creation and opening operations are initiated through connection objects and return `Table` instances that implement the `BaseTable` trait.

**Table Creation Flow**

```mermaid
graph TB
    User["User Code"]
    ConnBuilder["CreateTableBuilder"]
    Request["CreateTableRequest"]
    Database["Database trait"]
    NativeTable["NativeTable"]
    RemoteTable["RemoteTable"]
    TableWrapper["Table wrapper"]
    
    User -->|"create_table(name, data)"| ConnBuilder
    User -->|"create_empty_table(name, schema)"| ConnBuilder
    
    ConnBuilder -->|".mode()"| ConnBuilder
    ConnBuilder -->|".storage_option()"| ConnBuilder
    ConnBuilder -->|".namespace()"| ConnBuilder
    ConnBuilder -->|".execute()"| Request
    
    Request -->|"ListingDatabase"| Database
    Request -->|"RemoteDatabase"| Database
    Request -->|"LanceNamespaceDatabase"| Database
    
    Database -->|"Local/S3/GCS"| NativeTable
    Database -->|"LanceDB Cloud"| RemoteTable
    
    NativeTable --> TableWrapper
    RemoteTable --> TableWrapper
    TableWrapper --> User
```

Sources: [rust/lancedb/src/connection/create_table.rs:17-165](), [rust/lancedb/src/database.rs:118-135]()

## Creating Tables

### CreateTableBuilder Pattern

Table creation uses a type-safe builder pattern `CreateTableBuilder`. It handles both tables initialized with data and empty tables defined by a schema.

**CreateTableBuilder Architecture**

```mermaid
graph TB
    subgraph "CreateTableBuilder"
        Init["new(parent, registry, name, data)"]
        DataMethods["mode(CreateTableMode)<br/>storage_option(key, value)<br/>add_embedding(definition)"]
        Execute["execute() -> Table"]
    end
    
    subgraph "CreateTableRequest"
        Name["name: String"]
        Mode["mode: CreateTableMode"]
        Data["data: Box&lt;dyn Scannable&gt;"]
        WriteOpts["write_options: WriteOptions"]
        Namespace["namespace_path: Vec&lt;String&gt;"]
        Location["location: Option&lt;String&gt;"]
    end
    
    Init --> DataMethods
    DataMethods --> Execute
    Execute --> CreateTableRequest
    
    CreateTableRequest --> Name
    CreateTableRequest --> Mode
    CreateTableRequest --> Data
    CreateTableRequest --> WriteOpts
    CreateTableRequest --> Namespace
    CreateTableRequest --> Location
```

Sources: [rust/lancedb/src/connection/create_table.rs:17-165](), [rust/lancedb/src/database.rs:118-135]()

### Creation Modes

The `CreateTableMode` enum controls behavior when a table with the same name already exists:

| Mode | Behavior | Use Case |
| :--- | :--- | :--- |
| `Create` | Return error if table exists | Ensure new table creation |
| `ExistOk(callback)` | Open existing table, ignore data | Idempotent operations |
| `Overwrite` | Replace existing table | Data refresh workflows |

The `ExistOk` variant accepts a callback function that receives an `OpenTableRequest` and returns a modified version, allowing customization of how the existing table is opened.

Sources: [rust/lancedb/src/database.rs:97-115]()

### Creating Tables with Data

When creating tables with initial data, the builder accepts types implementing `Scannable` (Rust) or various data formats (Python/Node.js):

*   **Rust**: [rust/lancedb/src/connection/create_table.rs:29-37]() accepts `Box<dyn Scannable>`.
*   **Arrow Types**: LanceDB treats `FixedSizeList<Float16/Float32>` columns as vector columns [rust/lancedb/src/lib.rs:73-77]().
*   **Blob Support**: When creating tables with `blob` columns, LanceDB automatically bumps the file format version (>= 2.2) and enables stable row IDs [rust/lancedb/src/blob.rs:4-10]().

Sources: [rust/lancedb/src/connection/create_table.rs:29-37](), [rust/lancedb/src/lib.rs:73-77](), [rust/lancedb/src/blob.rs:4-10]()

### Creating Empty Tables

Empty tables are created with only a schema definition. In the Rust core, this is still handled by providing a `Scannable` that represents an empty dataset with a fixed schema.

```rust
// Rust example: Creating an empty table via Connection
let schema = Arc::new(Schema::new(vec![
    Field::new("id", DataType::Int64, false),
    Field::new("value", DataType::Float64, false),
]));
db.create_empty_table("name", schema).execute().await?;
```

Sources: [rust/lancedb/src/connection/create_table.rs:190-200]()

### Data Flow for Table Creation

```mermaid
sequenceDiagram
    participant User
    participant Builder as CreateTableBuilder
    participant Request as CreateTableRequest
    participant DB as Database Implementation
    participant Store as Storage Layer
    participant Table as Table Instance
    
    User->>Builder: create_table(name, data)
    User->>Builder: .mode(Overwrite)
    User->>Builder: .storage_option(k, v)
    User->>Builder: .execute()
    
    Builder->>Builder: Convert data to Scannable
    Builder->>Builder: Apply embeddings if configured
    Builder->>Request: Build CreateTableRequest
    
    Request->>DB: create_table(request)
    
    alt ListingDatabase
        DB->>Store: Write to filesystem/S3
        Store->>DB: Confirm write
    else RemoteDatabase
        DB->>Store: POST /v1/table/{name}/create/
        Store->>DB: Return table info
    else LanceNamespaceDatabase
        DB->>Store: Create via namespace
        Store->>DB: Return table location
    end
    
    DB->>Table: Construct Table instance
    Table->>User: Return Table
```

Sources: [rust/lancedb/src/connection/create_table.rs:146-165](), [rust/lancedb/src/database/listing.rs:260-310]()

## Opening Tables

### OpenTableBuilder

Opening existing tables uses the `OpenTableBuilder` which provides configuration options for how the table is accessed.

**OpenTableBuilder Configuration Options**

| Method | Parameter | Purpose |
| :--- | :--- | :--- |
| `index_cache_size()` | `u32` | Number of index entries to cache [rust/lancedb/src/connection.rs:161-164]() |
| `lance_read_params()` | `ReadParams` | Advanced read configuration [rust/lancedb/src/connection.rs:169-172]() |
| `storage_option()` | `(key, value)` | Object store configuration [rust/lancedb/src/connection.rs:180-189]() |
| `namespace()` | `Vec<String>` | Namespace hierarchy [rust/lancedb/src/connection.rs:219-222]() |

Sources: [rust/lancedb/src/connection.rs:119-245]()

### OpenTableRequest Structure

The `OpenTableRequest` encapsulates all configuration for opening a table:

```rust
pub struct OpenTableRequest {
    pub name: String,
    pub namespace_path: Vec<String>,
    pub index_cache_size: Option<u32>,
    pub lance_read_params: Option<ReadParams>,
    pub location: Option<String>,
    pub namespace_client: Option<Arc<dyn LanceNamespace>>,
    pub managed_versioning: Option<bool>,
}
```

Sources: [rust/lancedb/src/database.rs:60-76]()

## Schema Definition and Table Configuration

### New Table Configuration (ListingDatabase)

When using `ListingDatabase`, the `NewTableConfig` struct allows setting defaults for all tables created by that connection, including storage version and stable row IDs [rust/lancedb/src/database/listing.rs:49-66]().

### Blob Columns

Special care is taken for blob columns. Declaring a column as a blob using `lancedb::blob::blob` triggers specific requirements:
*   Lance file format >= 2.2 [rust/lancedb/src/blob.rs:10]().
*   Stable row IDs must be enabled [rust/lancedb/src/blob.rs:10]().
*   On write, raw binary data is coerced into a blob struct layout [rust/lancedb/src/blob.rs:6-8]().

Sources: [rust/lancedb/src/database/listing.rs:49-66](), [rust/lancedb/src/blob.rs:4-11](), [rust/lancedb/tests/blob_integration.rs:112-123]()

## Embedding Definitions

When creating a table, users can define embedding functions that automatically transform physical columns into vector columns.

*   **Builder Integration**: `CreateTableBuilder::add_embedding(definition)` validates the embedding name against the connection's `EmbeddingRegistry` [rust/lancedb/src/connection/create_table.rs:99-112]().
*   **Data Wrapping**: If embeddings are configured, the input data is wrapped in a `WithEmbeddingsScannable` during execution [rust/lancedb/src/connection/create_table.rs:151-157]().

Sources: [rust/lancedb/src/connection/create_table.rs:99-157]()

## Implementation Differences

### Local vs. Remote vs. Namespace

*   **ListingDatabase**: Tables are folders in a directory [rust/lancedb/src/database/listing.rs:4](). It handles table names by scanning for directories with the `.lance` extension [rust/lancedb/src/database/listing.rs:42]().
*   **RemoteDatabase**: Connects to LanceDB Cloud/Enterprise [rust/lancedb/src/remote.rs:4-7](). It uses RESTful APIs for creation and management [rust/lancedb/src/remote/db.rs:201-210]().
*   **LanceNamespaceDatabase**: Delegates table management to `lance-namespace` [rust/lancedb/src/database/namespace.rs:4](). It supports managed versioning and freshness baselines [rust/lancedb/src/database/namespace.rs:63-85]().

Sources: [rust/lancedb/src/database/listing.rs:4-42](), [rust/lancedb/src/remote/db.rs:201-210](), [rust/lancedb/src/database/namespace.rs:4-85]()

## Storage Options and Configuration

### Write Options

The `WriteOptions` struct controls how data is written during table creation, including `WriteParams` from the underlying Lance library.

```rust
pub struct WriteOptions {
    pub lance_write_params: Option<WriteParams>,
}
```

Sources: [rust/lancedb/src/table.rs:33-33]() (Trait reference), [rust/lancedb/src/connection/create_table.rs:48-51]()

### Storage Options Provider

For long-running operations requiring credential refresh (e.g., S3 pre-signed URLs or temporary tokens), the `storage_options_provider` can be set on the builder.

```rust
pub fn storage_options_provider(mut self, provider: Arc<dyn StorageOptionsProvider>) -> Self {
    let store_params = self
        .request
        .write_options
        .lance_write_params
        .get_or_insert(Default::default())
        .store_params
        .get_or_insert(Default::default());
    set_storage_options_provider(store_params, provider);
    self
}
```

Sources: [rust/lancedb/src/connection/create_table.rs:133-143]()

---

# Page: Data Operations

# Data Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/js/classes/MergeInsertBuilder.md](docs/src/js/classes/MergeInsertBuilder.md)
- [nodejs/lancedb/merge.ts](nodejs/lancedb/merge.ts)
- [nodejs/src/merge.rs](nodejs/src/merge.rs)
- [python/python/lancedb/merge.py](python/python/lancedb/merge.py)
- [python/python/lancedb/scannable.py](python/python/lancedb/scannable.py)
- [python/python/tests/test_scannable.py](python/python/tests/test_scannable.py)
- [rust/lancedb/examples/polars.rs](rust/lancedb/examples/polars.rs)
- [rust/lancedb/src/arrow.rs](rust/lancedb/src/arrow.rs)
- [rust/lancedb/src/data/scannable.rs](rust/lancedb/src/data/scannable.rs)
- [rust/lancedb/src/table/add_data.rs](rust/lancedb/src/table/add_data.rs)
- [rust/lancedb/src/table/datafusion/blob_coerce.rs](rust/lancedb/src/table/datafusion/blob_coerce.rs)
- [rust/lancedb/src/table/datafusion/cast.rs](rust/lancedb/src/table/datafusion/cast.rs)
- [rust/lancedb/src/table/delete.rs](rust/lancedb/src/table/delete.rs)
- [rust/lancedb/src/table/merge.rs](rust/lancedb/src/table/merge.rs)
- [rust/lancedb/src/test_utils.rs](rust/lancedb/src/test_utils.rs)

</details>



This document describes data manipulation operations in LanceDB: adding, updating, deleting, and merge-inserting data within tables. For table creation and management, see [5.2 Creating and Opening Tables](). For schema modifications, see [5.4 Schema Management]().

Data operations in LanceDB are implemented through builder patterns that provide a fluent API across all language bindings (Rust, Python, Node.js). All operations are versioned and create new table versions on commit, enabling time travel and version control.

## Core Operation Types

LanceDB provides four primary data operations:

| Operation | Purpose | Builder/Method | Result Type | Key Trait Method |
|-----------|---------|----------------|-------------|------------------|
| Add | Insert new records or overwrite table | `AddDataBuilder` | `AddResult` | `BaseTable::add()` |
| Update | Modify existing records in-place | `UpdateBuilder` | `UpdateResult` | `BaseTable::update()` |
| Delete | Remove records by predicate | Direct async method | `DeleteResult` | `BaseTable::delete()` |
| Merge Insert | Upsert with conditional logic | `MergeInsertBuilder` | `MergeResult` | `BaseTable::merge_insert()` |

All operations are exposed through the `BaseTable` trait, which is implemented by both `NativeTable` (for local storage) and `RemoteTable` (for LanceDB Cloud).

**Sources:** [rust/lancedb/src/table/add_data.rs:54-63](), [rust/lancedb/src/table/delete.rs:27-31](), [rust/lancedb/src/table/merge.rs:66-78]()

## Add Operations

### AddDataBuilder Pattern

The `AddDataBuilder` struct provides a fluent interface for adding data to tables. It accepts data through the `Scannable` abstraction, which generalizes various data sources (Arrow, Polars, streaming readers) into a format the engine can process.

#### AddDataBuilder Structure and Flow

```mermaid
graph TB
    UserData["User Data<br/>(List/DF/Arrow)"]
    CreateBuilder["Table::add(data)"]
    Builder["AddDataBuilder"]
    
    subgraph "Configuration Methods"
        Mode["mode(AddDataMode)"]
        WriteOpts["write_options(WriteOptions)"]
        NaNBehavior["on_nan_vectors(NaNVectorBehavior)"]
        Parallelism["write_parallelism(usize)"]
        Progress["progress(callback)"]
    end
    
    subgraph "Execution Pipeline"
        Execute["execute()"]
        IntoPlan["into_plan()"]
        ScannableExec["ScannableExec<br/>(Physical Plan)"]
        Cast["cast_to_table_schema()"]
        RejectNaN["reject_nan_vectors()"]
    end
    
    subgraph "Native Implementation"
        NativeAdd["NativeTable::add()"]
        LanceWrite["lance::dataset::Dataset::write"]
        NewVersion["Increment table version"]
    end
    
    UserData --> CreateBuilder
    CreateBuilder --> Builder
    Builder --> Mode
    Builder --> WriteOpts
    Builder --> NaNBehavior
    Builder --> Parallelism
    Builder --> Progress
    
    Mode --> Execute
    Execute --> IntoPlan
    IntoPlan --> ScannableExec
    ScannableExec --> Cast
    Cast --> RejectNaN
    RejectNaN --> NativeAdd
    NativeAdd --> LanceWrite
    LanceWrite --> NewVersion
```

The builder holds references to:
- `parent: Arc<dyn BaseTable>`: The table to add data to [rust/lancedb/src/table/add_data.rs:55]().
- `data: Box<dyn Scannable>`: The data source to be written [rust/lancedb/src/table/add_data.rs:56]().
- `mode: AddDataMode`: Whether to `Append` (default) or `Overwrite` [rust/lancedb/src/table/add_data.rs:24-33]().
- `on_nan_vectors: NaNVectorBehavior`: Controls rejection of NaNs in vectors [rust/lancedb/src/table/add_data.rs:45-51]().
- `write_parallelism: Option<usize>`: Configures the number of parallel write streams [rust/lancedb/src/table/add_data.rs:62]().

**Sources:** [rust/lancedb/src/table/add_data.rs:54-63](), [rust/lancedb/src/table/add_data.rs:159-200]()

### Bad Vector and NaN Handling

LanceDB provides specific handling for "bad" vectors (NaNs or incorrect dimensions) during ingestion.
- **NaN Handling**: Configured via `NaNVectorBehavior`. `Error` (default) rejects the write if NaNs are found via `reject_nan_vectors`; `Keep` allows them but they are excluded from vector indices [rust/lancedb/src/table/add_data.rs:45-51](), [rust/lancedb/src/table/add_data.rs:190-193]().
- **SDK-side Sanitization**: Language bindings like Python provide `on_bad_vectors` options (`"error"`, `"drop"`, `"fill"`) to preprocess data before it reaches the Rust core [python/python/lancedb/merge.py:176-180]().

**Sources:** [rust/lancedb/src/table/add_data.rs:109-112](), [rust/lancedb/src/table/add_data.rs:190-193]()

### Write Parallelism and Progress

The `write_parallelism` option allows users to set the number of parallel write streams [rust/lancedb/src/table/add_data.rs:139-142](). By default, the system estimates the parallelism from the data size. Setting this to `1` disables parallel writes. Additionally, `progress` allows attaching a callback to monitor write status per batch [rust/lancedb/src/table/add_data.rs:130-133]().

**Sources:** [rust/lancedb/src/table/add_data.rs:130-142]()

## Update Operations

Update operations modify existing records using SQL-like expressions. The `UpdateBuilder` (internal to `BaseTable` implementations) requires at least one column to be specified.
- `only_if(filter)`: Limits the update to rows matching a SQL predicate.
- `column(name, expr)`: Defines a column to update. The expression is an SQL string evaluated against the row's current values.

## Delete Operations

Delete operations remove rows matching a predicate. In the Rust core, this is handled by `execute_delete` [rust/lancedb/src/table/delete.rs:27]().

1. **Mutable Check**: Ensures the dataset is in a mutable state [rust/lancedb/src/table/delete.rs:31]().
2. **Predicate Handling**: Supports both SQL strings and DataFusion expressions (`Predicate::String` or `Predicate::Expr`) [rust/lancedb/src/table/delete.rs:32-44]().
3. **Execution**: Calls `dataset.delete()` or `DeleteBuilder::from_expr().execute()` [rust/lancedb/src/table/delete.rs:35,46]().
4. **State Update**: Updates the table's internal dataset reference to the new version [rust/lancedb/src/table/delete.rs:38,51]().

**Sources:** [rust/lancedb/src/table/delete.rs:27-60]()

## Merge Insert Operations

Merge insert (upsert) is a complex operation that joins a source data stream with the target table and applies actions based on match status.

### MergeInsertBuilder Configuration

```mermaid
graph LR
    Builder["MergeInsertBuilder"]
    Matched["when_matched_update_all"]
    NotMatched["when_not_matched_insert_all"]
    NotBySource["when_not_matched_by_source_delete"]
    
    Builder --> Matched
    Builder --> NotMatched
    Builder --> NotBySource
    
    Matched -.->|"SQL/Expr Filter"| Filter1["MergeFilter"]
    NotBySource -.->|"SQL/Expr Filter"| Filter2["MergeFilter"]
```

| Method | Description |
|--------|-------------|
| `when_matched_update_all(condition)` | Updates matched rows, optionally filtered by a SQL condition [rust/lancedb/src/table/merge.rs:117-121](). |
| `when_not_matched_insert_all()` | Inserts rows present in source but not target [rust/lancedb/src/table/merge.rs:132-135](). |
| `when_not_matched_by_source_delete(filter)` | Deletes rows present in target but not source, optionally filtered [rust/lancedb/src/table/merge.rs:146-150](). |
| `use_index(bool)` | Controls whether to use indices for the join (default: true) [rust/lancedb/src/table/merge.rs:177](). |
| `use_lsm(bool)` | Control MemWAL routing for the write [rust/lancedb/src/table/merge.rs:194](). |

### Execution and Retries
The merge operation includes a default timeout for conflict resolution [rust/lancedb/src/table/merge.rs:172-175](). If a write conflict occurs, the operation retries. The `num_attempts` field in `MergeResult` tracks these retries [rust/lancedb/src/table/merge.rs:39-43]().

**Sources:** [rust/lancedb/src/table/merge.rs:22-54](), [rust/lancedb/src/table/merge.rs:66-200]()

## The Scannable Abstraction

LanceDB uses the `Scannable` trait to abstract over different data input types [rust/lancedb/src/data/scannable.rs:28](). This allows the ingestion pipeline to handle:
- In-memory Arrow `RecordBatch` [rust/lancedb/src/data/scannable.rs:70]().
- `Vec<RecordBatch>` [rust/lancedb/src/data/scannable.rs:93]().
- `RecordBatchReader` (boxed) [rust/lancedb/src/data/scannable.rs:129]().
- Polars `DataFrame` [rust/lancedb/src/data/scannable.rs:189]().

The `into_plan()` method in `AddDataBuilder` converts a `Scannable` into a DataFusion `ExecutionPlan` (`ScannableExec`) to enable streaming ingestion with transformations like `cast_to_table_schema` [rust/lancedb/src/table/add_data.rs:182-188]().

**Sources:** [rust/lancedb/src/data/scannable.rs:28-58](), [rust/lancedb/src/table/add_data.rs:159-200]()

## Result Structures

All operations return results that include the new table `version`.

| Result Type | Key Fields |
|-------------|------------|
| `AddResult` | `version` [rust/lancedb/src/table/add_data.rs:36-42]() |
| `DeleteResult` | `version`, `num_deleted_rows` [rust/lancedb/src/table/delete.rs:12-22]() |
| `MergeResult` | `version`, `num_inserted_rows`, `num_updated_rows`, `num_deleted_rows`, `num_attempts`, `num_rows` [rust/lancedb/src/table/merge.rs:22-54]() |

**Sources:** [rust/lancedb/src/table/add_data.rs:36-42](), [rust/lancedb/src/table/delete.rs:12-22](), [rust/lancedb/src/table/merge.rs:22-54]()

---

# Page: Schema Management

# Schema Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/lancedb/src/remote/table/insert.rs](rust/lancedb/src/remote/table/insert.rs)
- [rust/lancedb/src/table/add_columns.rs](rust/lancedb/src/table/add_columns.rs)
- [rust/lancedb/src/table/computed_columns.rs](rust/lancedb/src/table/computed_columns.rs)
- [rust/lancedb/src/table/datafusion.rs](rust/lancedb/src/table/datafusion.rs)
- [rust/lancedb/src/table/datafusion/insert.rs](rust/lancedb/src/table/datafusion/insert.rs)
- [rust/lancedb/src/table/datafusion/scannable_exec.rs](rust/lancedb/src/table/datafusion/scannable_exec.rs)
- [rust/lancedb/src/table/datafusion/udtf/fts.rs](rust/lancedb/src/table/datafusion/udtf/fts.rs)
- [rust/lancedb/src/table/schema_evolution.rs](rust/lancedb/src/table/schema_evolution.rs)
- [rust/lancedb/src/table/update.rs](rust/lancedb/src/table/update.rs)
- [rust/lancedb/src/table/write_progress.rs](rust/lancedb/src/table/write_progress.rs)

</details>



## Purpose and Scope

Schema Management in LanceDB encompasses operations that modify the structure of existing tables: adding new columns, altering column properties (name, nullability, data type), and removing columns. These operations are atomic and versioned, creating a new table version with each modification while maintaining data consistency through MVCC (Multi-Version Concurrency Control).

LanceDB supports **Schema Evolution**, allowing tables to grow and change over time without requiring full rewrites. A key feature is **Computed Columns**, which are defined by SQL expressions and filled lazily via a refresh process.

## Schema Operations Overview

LanceDB provides schema modification operations through the `BaseTable` trait. The core logic for these operations is encapsulated in the `schema_evolution` module.

```mermaid
graph TB
    Table["NativeTable<br/>rust/lancedb/src/table/mod.rs"]
    
    AddCols["execute_add_columns()<br/>rust/lancedb/src/table/schema_evolution.rs:99"]
    AlterCols["execute_alter_columns()<br/>rust/lancedb/src/table/schema_evolution.rs:157"]
    DropCols["execute_drop_columns()<br/>rust/lancedb/src/table/schema_evolution.rs:187"]
    Declare["execute_declare()<br/>rust/lancedb/src/table/schema_evolution.rs:119"]
    
    AddTransform["NewColumnTransform"]
    ColAlteration["ColumnAlteration"]
    
    AddResult["AddColumnsResult<br/>rust/lancedb/src/table/schema_evolution.rs:22"]
    AlterResult["AlterColumnsResult<br/>rust/lancedb/src/table/schema_evolution.rs:32"]
    DropResult["DropColumnsResult<br/>rust/lancedb/src/table/schema_evolution.rs:42"]
    
    Table --> AddCols
    Table --> AlterCols
    Table --> DropCols
    Table --> Declare
    
    AddCols --> AddTransform
    AlterCols --> ColAlteration
    
    AddCols --> AddResult
    AlterCols --> AlterResult
    DropCols --> DropResult
    Declare --> AddResult
```

**Sources:** [rust/lancedb/src/table/schema_evolution.rs:1-190](), [rust/lancedb/src/table/mod.rs:1-100]()

## Adding and Declaring Columns

Adding columns can be done in two ways: immediate value transformation or deferred computation (declaration).

### AddColumnsBuilder
The `AddColumnsBuilder` provides a fluent API for adding columns. It supports:
- **Transforms:** Using `NewColumnTransform` (e.g., `SqlExpressions`, `BatchUDF`) to populate data immediately [rust/lancedb/src/table/add_columns.rs:44-47]().
- **Computed Columns:** Declaring a column that will be filled later via `refresh_column` [rust/lancedb/src/table/add_columns.rs:81-84]().

### Implementation Flow
When adding columns, the system validates that computed columns do not mix with immediate transforms in a single atomic call [rust/lancedb/src/table/add_columns.rs:110-114]().

```mermaid
sequenceDiagram
    participant User
    participant Builder["AddColumnsBuilder"]
    participant SchemaEvolution["schema_evolution.rs"]
    participant NativeTable
    participant LanceDataset["lance::dataset::Dataset"]
    
    User->>Builder: computed("doubled", "x * 2")
    User->>Builder: execute()
    Builder->>SchemaEvolution: execute_declare(table, columns)
    SchemaEvolution->>NativeTable: checkout_latest()
    SchemaEvolution->>LanceDataset: add_columns(transform)
    LanceDataset-->>SchemaEvolution: updated dataset
    SchemaEvolution->>NativeTable: update(new_dataset)
    SchemaEvolution-->>User: AddColumnsResult { version }
```

**Sources:** [rust/lancedb/src/table/add_columns.rs:96-137](), [rust/lancedb/src/table/schema_evolution.rs:99-152]()

## Computed Columns

A computed column is defined by a rule rather than values supplied at write time. Declaring one commits the rule in field metadata but no data, making the declaration cost independent of table size [rust/lancedb/src/table/computed_columns.rs:6-9]().

### Metadata Storage
Computed columns are identified by specific keys in the Arrow Field metadata:
- `computed_column`: Set to `"true"` [rust/lancedb/src/table/computed_columns.rs:33]().
- `computed_column.kind`: Usually `"sql"` [rust/lancedb/src/table/computed_columns.rs:36]().
- `computed_column.expression`: The SQL string defining the column [rust/lancedb/src/table/computed_columns.rs:39]().
- `computed_column.inputs`: A JSON array of column names the expression depends on [rust/lancedb/src/table/computed_columns.rs:42]().

### Safety Checks
The system prevents schema changes that would break computed column expressions. `ensure_not_an_input` rejects renaming or dropping columns that are referenced by existing computed column declarations [rust/lancedb/src/table/computed_columns.rs:153-171]().

**Sources:** [rust/lancedb/src/table/computed_columns.rs:1-171]()

## Altering and Dropping Columns

### Altering Columns
The `execute_alter_columns` function handles renames, type changes, and nullability modifications. It performs safety checks to ensure that altered columns are not inputs to computed columns [rust/lancedb/src/table/schema_evolution.rs:166-177]().

| Alteration | Check |
|------------|-------|
| **Rename** | Rejected if the column is a computed column input [rust/lancedb/src/table/schema_evolution.rs:171](). |
| **Retype** | Rejected if the column is a computed column input [rust/lancedb/src/table/schema_evolution.rs:177](). |

### Dropping Columns
Dropping columns removes them from the table metadata. Similar to alterations, a column cannot be dropped if a computed column depends on it [rust/lancedb/src/table/schema_evolution.rs:194-197]().

**Sources:** [rust/lancedb/src/table/schema_evolution.rs:157-202]()

## Data Casting and Type Safety

When performing operations like `update`, LanceDB ensures data consistency by casting input expressions to the target table schema.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserUpdate["'Update column x to 10.5'"]
    end

    subgraph "Code Entity Space"
        UpdateBuilder["UpdateBuilder::column('x', '10.5')<br/>rust/lancedb/src/table/update.rs:55"]
        LanceUpdate["LanceUpdateBuilder<br/>rust/lancedb/src/table/update.rs:91"]
        CastUtil["cast_to_table_schema()<br/>rust/lancedb/src/table/datafusion/cast.rs:19"]
    end

    UserUpdate --> UpdateBuilder
    UpdateBuilder --> LanceUpdate
    LanceUpdate --> CastUtil
```

### Update Logic
1. **Validation:** Ensures the columns being updated are not computed columns (which must be updated via `refresh`) [rust/lancedb/src/table/update.rs:85-88]().
2. **Execution:** Uses the `LanceUpdateBuilder` from the core crate to generate a new dataset version [rust/lancedb/src/table/update.rs:91-105]().

**Sources:** [rust/lancedb/src/table/update.rs:77-114](), [rust/lancedb/src/table/datafusion/cast.rs:19-30]()

## Versioning and Results

Every schema operation is a transaction that results in a new table version.

| Result Type | Fields | File Reference |
|-------------|--------|----------------|
| `AddColumnsResult` | `version: u64` | [rust/lancedb/src/table/schema_evolution.rs:22]() |
| `AlterColumnsResult` | `version: u64` | [rust/lancedb/src/table/schema_evolution.rs:32]() |
| `DropColumnsResult` | `version: u64` | [rust/lancedb/src/table/schema_evolution.rs:42]() |
| `UpdateResult` | `rows_updated: u64`, `version: u64` | [rust/lancedb/src/table/update.rs:15]() |

**Sources:** [rust/lancedb/src/table/schema_evolution.rs:20-48](), [rust/lancedb/src/table/update.rs:14-21]()

---

# Page: Version Control and Tags

# Version Control and Tags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/js/classes/Table.md](docs/src/js/classes/Table.md)
- [nodejs/__test__/table.test.ts](nodejs/__test__/table.test.ts)
- [nodejs/lancedb/table.ts](nodejs/lancedb/table.ts)
- [nodejs/src/table.rs](nodejs/src/table.rs)
- [python/python/lancedb/_lancedb.pyi](python/python/lancedb/_lancedb.pyi)
- [python/python/lancedb/remote/table.py](python/python/lancedb/remote/table.py)
- [python/python/lancedb/table.py](python/python/lancedb/table.py)
- [python/python/tests/test_table.py](python/python/tests/test_table.py)
- [python/src/table.rs](python/src/table.rs)
- [rust/lancedb/src/remote/table.rs](rust/lancedb/src/remote/table.rs)
- [rust/lancedb/src/table.rs](rust/lancedb/src/table.rs)
- [rust/lancedb/src/table/optimize.rs](rust/lancedb/src/table/optimize.rs)

</details>



This document describes LanceDB's version control system and read consistency mechanisms. Version control enables time-travel queries, rollback capabilities, and isolation between concurrent operations. Read consistency settings determine when table readers see the latest committed data.

## Overview

Every mutation operation in LanceDB (add, delete, update, merge_insert, schema changes) creates a new version of the table. Versions are immutable snapshots that enable time-travel, rollback, and concurrency without blocking.

### Natural Language to Code Entity Space: Versioning Lifecycle

The following diagram maps high-level versioning concepts to the specific Rust and Python entities that implement them.

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        Snapshot["Table Snapshot"]
        TimeTravel["Time Travel"]
        Mutable["Live Table"]
        Branching["Branching"]
    end

    subgraph "Code Entity Space (Rust/Python)"
        DatasetRef["enum DatasetRef<br/>(rust/lancedb/src/table/dataset.rs)"]
        Latest["DatasetRef::Latest"]
        TT["DatasetRef::TimeTravel"]
        DCW["DatasetConsistencyWrapper<br/>(rust/lancedb/src/table/dataset.rs)"]
        NativeTable["struct NativeTable<br/>(rust/lancedb/src/table.rs)"]
        Branches["struct Branches<br/>(python/python/lancedb/table.py)"]
    end

    Snapshot --> DatasetRef
    TimeTravel --> TT
    Mutable --> Latest
    DCW --> DatasetRef
    NativeTable --> DCW
    Branching --> Branches
```

**Sources:** [rust/lancedb/src/table/dataset.rs:74-83](), [rust/lancedb/src/table/dataset.rs:64-72](), [rust/lancedb/src/table.rs:1104-1110](), [python/python/lancedb/table.py:182-188]()

## Table Versioning

### Version Structure
A version represents a snapshot of the table at a point in time. In the Rust core, this is represented by the `Version` struct re-exported from the underlying `lance` crate.

| Property | Description | Source |
|----------|-------------|--------|
| `version` | Numeric version identifier (monotonically increasing) | [rust/lancedb/src/table.rs:19]() |
| `timestamp` | When the version was created | [nodejs/lancedb/table.ts:159-160]() |

### Operations That Create Versions
Every data modification operation returns a result containing the new version number. The Python and Node.js SDKs wrap these Rust results to provide idiomatic access.

| Operation | Rust Result Type | Python/Node Wrapper |
|-----------|------------------|----------------|
| `add()` | `AddResult` | `AddResult` |
| `delete()` | `DeleteResult` | `DeleteResult` |
| `update()` | `UpdateResult` | `UpdateResult` |
| `merge_insert()` | `MergeResult` | `MergeResult` |
| `add_columns()` | `AddColumnsResult` | `AddColumnsResult` |

**Sources:** [rust/lancedb/src/table.rs:89-111](), [python/src/table.rs:139-233](), [nodejs/src/table.rs:78-122]()

## Checkout and Restore

### Implementation Architecture
The core logic for version switching resides in the `DatasetConsistencyWrapper`. It manages a `RwLock<DatasetRef>` to coordinate access between multiple readers and potential reloads.

```mermaid
graph TD
    subgraph "rust/lancedb/src/table/dataset.rs"
        Wrapper["DatasetConsistencyWrapper"]
        DRef["enum DatasetRef"]
        Latest["Latest { dataset, interval, last_check }"]
        TT["TimeTravel { dataset, version }"]
    end

    subgraph "rust/lancedb/src/table.rs"
        BaseTable["trait BaseTable"]
        Checkout["checkout(version)"]
        Restore["restore(version)"]
    end

    Wrapper --> DRef
    DRef --> Latest
    DRef --> TT
    BaseTable --> Checkout
    BaseTable --> Restore
    Checkout --> TT
    Restore --> Latest
```

**Sources:** [rust/lancedb/src/table/dataset.rs:64-83](), [rust/lancedb/src/table.rs:590-597]()

### checkout(version)
Switches the table to a specific version number. The table enters a "Detached Head" state where it becomes read-only.
- **Native Implementation**: Updates the internal `DatasetRef` to `TimeTravel` mode [rust/lancedb/src/table/dataset.rs:125-135]().
- **Remote Implementation**: Sends a `describe` request to the server to validate the version exists before updating the local version state [rust/lancedb/src/remote/table.rs:694-711]().

### restore(version)
Reverts the table to a specific version by creating a *new* commit that contains the data from the target version.
- **Native Implementation**: Calls `dataset.restore()` and then updates the wrapper back to `Latest` mode [rust/lancedb/src/table/dataset.rs:152-161]().
- **Remote Implementation**: Executes a `POST` request to `/v1/table/{id}/restore/` [rust/lancedb/src/remote/table.rs:717-740]().

## Tags Subsystem

Tags provide human-readable aliases for version numbers. The `Tags` trait defines the interface for managing these aliases.

### Tags Interface and Implementations

```mermaid
graph BT
    subgraph "Interface (rust/lancedb/src/table.rs)"
        TagsTrait["trait Tags"]
    end

    subgraph "Native (rust/lancedb/src/table.rs)"
        NativeTags["struct NativeTags"]
    end

    subgraph "Remote (rust/lancedb/src/remote/table.rs)"
        RemoteTags["struct RemoteTags"]
    end

    NativeTags -- implements --> TagsTrait
    RemoteTags -- implements --> TagsTrait
```

**Sources:** [rust/lancedb/src/table.rs:408-423](), [rust/lancedb/src/remote/table.rs:30]()

### Tag Operations
| Method | Description | Native Implementation | Remote Implementation |
|--------|-------------|-----------------------|-----------------------|
| `list()` | Returns all tags | Reads Lance manifest refs [rust/lancedb/src/table.rs:1174]() | `POST .../tags/list/` [rust/lancedb/src/remote/table.rs:78]() |
| `create()` | Creates a new tag | Commits to Lance refs [rust/lancedb/src/table.rs:1203]() | `POST .../tags/create/` [rust/lancedb/src/remote/table.rs:157]() |
| `delete()` | Removes a tag | Deletes from Lance refs [rust/lancedb/src/table.rs:1219]() | `POST .../tags/delete/` [rust/lancedb/src/remote/table.rs:174]() |

## Branch Management

LanceDB supports isolated, writable lines of history called branches.

- **Branch Creation**: Creates a new branch from a specific version or the current HEAD. Writes to this branch do not affect `main` [nodejs/lancedb/table.ts:148-149]().
- **Checkout Branch**: Scopes a table handle to a specific branch. All subsequent reads and writes on that handle are directed to that branch's history [python/python/lancedb/remote/table.py:199-207]().
- **Implementation**: Managed by the `Branches` class in SDKs, which interacts with the `NativeBranches` or remote endpoints [nodejs/lancedb/table.ts:34]().

**Sources:** [python/python/lancedb/table.py:182-188](), [nodejs/__test__/table.test.ts:127-141]()

## Optimization and Cleanup

### cleanup_old_versions
This operation prunes old, unreferenced versions to reclaim storage space.
- **Native Implementation**: Invokes `dataset.cleanup_old_versions()` with a `older_than` duration [rust/lancedb/src/table/optimize.rs:129-140]().
- **Tag Protection**: By default, the `error_if_tagged_old_versions` flag prevents the deletion of versions that are currently aliased by a tag [rust/lancedb/src/table/optimize.rs:133]().

### OptimizeAction
The `OptimizeAction` enum in Rust defines the specific strategy for maintenance:
- `Compact`: Merges small files created by frequent appends [rust/lancedb/src/table/optimize.rs:45-48]().
- `Prune`: Removes old versions [rust/lancedb/src/table/optimize.rs:62-73]().
- `Index`: Optimizes indices to include unindexed data [rust/lancedb/src/table/optimize.rs:89]().

**Sources:** [rust/lancedb/src/table/optimize.rs:30-90](), [rust/lancedb/src/table/optimize.rs:129-140]()

## Read Freshness and Consistency

Read consistency is managed via the `TableFreshness` logic and `read_consistency_interval`.

| Mode | Behavior |
|------|----------|
| `Strong` | Reloads the dataset before every read operation to ensure the absolute latest data is visible. |
| `Interval` | Reloads only if the specified `Duration` has elapsed since the last check [rust/lancedb/src/table/dataset.rs:60-71](). |

### Remote Freshness Headers
Remote connections use specific HTTP headers to coordinate consistency across load-balanced query nodes:
- `x-lancedb-min-version`: Ensures read-your-writes by forcing the server to at least the version returned by the last write [rust/lancedb/src/remote/table.rs:97]().
- `x-lancedb-min-read-version`: Ensures monotonic reads by tracking the highest version observed during any read [rust/lancedb/src/remote/table.rs:98-105]().
- `x-lancedb-min-timestamp`: Forces the server to skip cache entries older than a specific `checkout_latest` call [rust/lancedb/src/remote/table.rs:106-118]().

**Sources:** [rust/lancedb/src/remote/table.rs:80-143](), [rust/lancedb/src/table/dataset.rs:60-71]()

---

# Page: Query and Search System

# Query and Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/lancedb/query.ts](nodejs/lancedb/query.ts)
- [nodejs/src/query.rs](nodejs/src/query.rs)
- [python/python/lancedb/query.py](python/python/lancedb/query.py)
- [python/python/tests/test_fts.py](python/python/tests/test_fts.py)
- [python/python/tests/test_hybrid_query.py](python/python/tests/test_hybrid_query.py)
- [python/python/tests/test_namespace_integration.py](python/python/tests/test_namespace_integration.py)
- [python/python/tests/test_query.py](python/python/tests/test_query.py)
- [python/src/query.rs](python/src/query.rs)
- [python/uv.lock](python/uv.lock)
- [rust/lancedb/src/query.rs](rust/lancedb/src/query.rs)
- [rust/lancedb/src/table/query.rs](rust/lancedb/src/table/query.rs)

</details>



## Purpose and Scope

The Query and Search System provides the primary interface for retrieving data from LanceDB tables. This document covers query construction, execution, and result handling across all query types: vector similarity search, full-text search (FTS), hybrid search, and SQL filtering. It details the transition from high-level language SDKs (Python, Node.js) to the underlying Rust core execution engine powered by DataFusion and the Lance format.

For information about table operations (add, update, delete), see [Table Operations](#5). For details on index creation and management, see [Indexing System](#7).

## Query Types and Architecture

LanceDB supports four fundamental query types, each optimized for different retrieval patterns. The system uses a shared internal representation (`AnyQuery`) in the Rust core to dispatch to the appropriate execution path [rust/lancedb/src/table/query.rs:36-48]().

### Code Entity Space Mapping

The following diagram maps high-level user actions to the specific code entities in the Rust core and Python/Node.js FFI layers.

```mermaid
graph TB
    subgraph "Language SDK (Python/Node.js)"
        User["table.search()"]
        PB["python/python/lancedb/query.py: LanceVectorQueryBuilder"]
        NB["nodejs/lancedb/query.ts: QueryBase"]
    end
    
    subgraph "FFI Layer (PyO3 / NAPI)"
        PyQ["python/src/query.rs: PyLanceDB<FtsQuery>"]
        NodeQ["nodejs/src/query.rs: Query"]
    end
    
    subgraph "Rust Core (lancedb crate)"
        RQ["rust/lancedb/src/query.rs: VectorQueryRequest"]
        RB["rust/lancedb/src/query.rs: QueryRequest"]
        Exec["rust/lancedb/src/table/query.rs: execute_query()"]
    end
    
    subgraph "Execution Engine"
        Plan["rust/lancedb/src/table/query.rs: create_plan()"]
        DF["datafusion_physical_plan::ExecutionPlan"]
        Scan["lance::dataset::scanner::Scanner"]
    end

    User --> PB
    User --> NB
    PB --> PyQ
    NB --> NodeQ
    PyQ --> RQ
    NodeQ --> RQ
    RQ --> Exec
    Exec --> Plan
    Plan --> Scan
    Plan --> DF
```
Sources: [python/python/lancedb/query.py:622-660](), [rust/lancedb/src/query.rs:38-73](), [rust/lancedb/src/table/query.rs:36-65](), [nodejs/src/query.rs:101-109](), [python/src/query.rs:65-149]()

### Query Type Selection Logic

| Input Type | Query Type | Python Builder | Node.js Class |
|------------|------------|---------------|---------------|
| `None` (filter only) | SQL filtering | `LanceEmptyQueryBuilder` | `Query` |
| Vector (list/ndarray) | Vector search | `LanceVectorQueryBuilder` | `VectorQuery` |
| String (w/ embedding) | Vector search | `LanceVectorQueryBuilder` | `VectorQuery` |
| String (no embedding) | Full-text search | `LanceFtsQueryBuilder` | `Query` |
| `FullTextQuery` object| Full-text search | `LanceFtsQueryBuilder` | `Query` |
| `query_type="hybrid"` | Hybrid search | `LanceHybridQueryBuilder` | N/A (Method-based) |

Sources: [python/python/lancedb/query.py:622-660](), [rust/lancedb/src/query.rs:36-39](), [nodejs/lancedb/query.ts:110-112](), [python/src/query.rs:65-149]()

## Query Builder API

All queries are constructed using a fluent builder pattern. This pattern is consistent across languages, wrapping the Rust `QueryBase` and `ExecutableQuery` traits [rust/lancedb/src/query.rs:23-29]().

- **Query Configuration**: Methods like `.where()` (or `.only_if()` in Node.js), `.select()`, and `.limit()` configure the `QueryRequest` or `VectorQueryRequest` [rust/lancedb/src/query.rs:38-71](), [nodejs/src/query.rs:113-142]().
- **Execution**: Terminal methods like `.to_arrow()` or `.execute()` trigger the underlying Rust `execute_query` function [rust/lancedb/src/table/query.rs:51-65]().
- **Introspection**: `.explain_plan()` and `.analyze_plan()` provide access to the DataFusion query plan for debugging [rust/lancedb/src/table/query.rs:105-112]().

For details, see [Query Builder API](#6.1).

## Vector Search

Vector similarity search finds the nearest neighbors to a query vector using distance metrics like L2, Cosine, or Dot Product.

- **ANN/KNN**: Supports both exact search and Approximate Nearest Neighbor (ANN) via indices like IVF-PQ or HNSW.
- **Parameters**: Users can tune `nprobes` for IVF indices, `ef` for HNSW, and `refine_factor` for post-search reranking [rust/lancedb/src/query.rs:27-28]().
- **Multi-Vector**: Supports querying with multiple vectors, which are concatenated into `FixedSizeList` structures in the query plan [rust/lancedb/src/table/query.rs:169-188]().

For details, see [Vector Search](#6.2).

## Full-Text Search (FTS)

Full-text search enables keyword-based retrieval using inverted indices, powered by native Lance FTS.

- **Query Types**: Supports complex structured queries including `MatchQuery`, `PhraseQuery`, `BoostQuery`, `MultiMatchQuery`, and `BooleanQuery` [python/src/query.rs:18-21](), [python/python/lancedb/query.py:33-33]().
- **Ranking**: Results are ranked using BM25, with scores returned in the `_score` column [rust/lancedb/src/query.rs:20-20]().
- **Integration**: Complex FTS queries are parsed from language-specific objects (like `JsFullTextQuery` in Node.js) into Rust `FtsQuery` structures [nodejs/src/query.rs:15-21](), [python/src/query.rs:65-149]().

For details, see [Full-Text Search](#6.3).

## Hybrid Search

Hybrid search combines the semantic power of vector search with the keyword precision of FTS.

- **Result Merging**: Results from vector and FTS paths are merged using algorithms like Reciprocal Rank Fusion (RRF) via `RRFReranker` [rust/lancedb/src/query.rs:24-25](), [python/python/lancedb/query.py:41-42]().
- **Rerankers**: The system supports pluggable rerankers via the `Reranker` trait, allowing for custom logic or cross-encoder models to refine final results [rust/lancedb/src/rerankers/mod.rs:25-25](), [python/python/lancedb/rerankers/base.py:41-41]().
- **Normalization**: Scores from different search types are normalized before combination using methods like `NormalizeMethod` [rust/lancedb/src/rerankers/mod.rs:25-25]().

For details, see [Hybrid Search](#6.4).

## Query Execution Pipeline

The execution pipeline transforms the logical query into a physical execution plan.

```mermaid
graph LR
    subgraph "Rust Query Dispatch"
        Dispatch["rust/lancedb/src/table/query.rs: execute_query()"]
    end
    
    subgraph "Execution Paths"
        Local["rust/lancedb/src/table/query.rs: execute_generic_query()"]
        Remote["rust/lancedb/src/table/query.rs: execute_namespace_query()"]
    end
    
    subgraph "Local Components"
        Plan["rust/lancedb/src/table/query.rs: create_plan()"]
        Exec["lance_datafusion::exec::execute_plan()"]
        Stream["lance::dataset::scanner::DatasetRecordBatchStream"]
    end
    
    Dispatch --> Local
    Dispatch --> Remote
    Local --> Plan
    Plan --> Exec
    Exec --> Stream
```
Sources: [rust/lancedb/src/table/query.rs:51-129](), [rust/lancedb/src/query.rs:16-18]()

- **DataFusion Integration**: LanceDB uses Apache DataFusion to optimize and execute query plans [rust/lancedb/src/table/query.rs:28-28]().
- **Streaming**: Results are returned as a `RecordBatchStream`, providing an asynchronous, backpressure-aware iterator over Arrow data [rust/lancedb/src/query.rs:30-30](), [nodejs/lancedb/query.ts:24-42]().
- **LSM Integration**: The pipeline can route queries through the LSM scanner to include in-flight `merge_insert` data [rust/lancedb/src/table/query.rs:144-164]().

For details, see [Query Execution Pipeline](#6.5).

## Filtering and Projections

LanceDB allows fine-grained control over which rows and columns are retrieved.

- **SQL Filtering**: Supports standard SQL WHERE clauses, which are handled via `QueryFilter` in the Rust core [rust/lancedb/src/query.rs:25-25]().
- **Projections**: The `Select` enum defines whether to retrieve all columns, specific columns, or dynamic expressions using `datafusion_expr::Expr` [rust/lancedb/src/query.rs:38-73]().
- **Type-Safe Expressions**: The Rust API provides `expr_projection` for building projections using the DataFusion expression API [rust/lancedb/src/query.rs:110-117]().

For details, see [Filtering and Projections](#6.6).

---

**Sources**:
- [rust/lancedb/src/query.rs:1-118]()
- [rust/lancedb/src/table/query.rs:36-188]()
- [python/python/lancedb/query.py:119-170]()
- [python/src/query.rs:65-149]()
- [nodejs/lancedb/query.ts:110-220]()
- [nodejs/src/query.rs:101-209]()

---

# Page: Query Builder API

# Query Builder API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/js/classes/Query.md](docs/src/js/classes/Query.md)
- [docs/src/js/classes/QueryBase.md](docs/src/js/classes/QueryBase.md)
- [docs/src/js/classes/TakeQuery.md](docs/src/js/classes/TakeQuery.md)
- [docs/src/js/classes/VectorQuery.md](docs/src/js/classes/VectorQuery.md)
- [nodejs/__test__/query.test.ts](nodejs/__test__/query.test.ts)
- [nodejs/lancedb/query.ts](nodejs/lancedb/query.ts)
- [nodejs/src/query.rs](nodejs/src/query.rs)
- [python/python/lancedb/query.py](python/python/lancedb/query.py)
- [python/python/tests/test_fts.py](python/python/tests/test_fts.py)
- [python/python/tests/test_hybrid_query.py](python/python/tests/test_hybrid_query.py)
- [python/python/tests/test_query.py](python/python/tests/test_query.py)
- [python/src/query.rs](python/src/query.rs)
- [rust/lancedb/src/query.rs](rust/lancedb/src/query.rs)

</details>



The Query Builder API provides a unified, fluent interface for constructing and executing queries across LanceDB's language bindings. It abstracts the complexity of vector search, scalar filtering, and full-text search into a consistent method-chaining pattern.

## Query System Architecture

The architecture bridges high-level language SDKs (Python, Node.js) with the underlying Rust core and DataFusion execution engine. The API is designed around a "Builder" that accumulates state before transforming into an executable plan.

### Multi-Language Query Flow

The following diagram illustrates how natural language-like method calls in different SDKs map to the core Rust entities and the `DataFusion` execution environment.

**Diagram: Language Space to Code Entity Space**
```mermaid
graph TB
    subgraph "Language SDK Space"
        PyBuilder["LanceQueryBuilder (Python)"]
        JsBuilder["QueryBase (Node.js)"]
    end

    subgraph "Native Bridge (FFI)"
        PyRust["python/src/query.rs"]
        NodeRust["nodejs/src/query.rs"]
    end

    subgraph "Rust Core Entity Space"
        QueryBase["trait QueryBase"]
        ExecQuery["trait ExecutableQuery"]
        AnyQuery["enum AnyQuery"]
        LanceDbQuery["struct Query (Rust)"]
        VectorReq["struct VectorQueryRequest"]
    end

    subgraph "Execution Space"
        DF_Plan["ExecutionPlan (DataFusion)"]
        BatchStream["DatasetRecordBatchStream"]
    end

    PyBuilder -- "calls" --> PyRust
    JsBuilder -- "calls" --> NodeRust
    PyRust -- "instantiates" --> LanceDbQuery
    NodeRust -- "instantiates" --> LanceDbQuery
    
    LanceDbQuery -- "impl" --> QueryBase
    LanceDbQuery -- "converts to" --> AnyQuery
    AnyQuery -- "processed by" --> ExecQuery
    
    ExecQuery -- "create_plan()" --> DF_Plan
    DF_Plan -- "execute_plan()" --> BatchStream
```
Sources: [python/python/lancedb/query.py:519-550](), [nodejs/lancedb/query.ts:110-113](), [rust/lancedb/src/query.rs:17-23](), [python/src/query.rs:20-23]()

## Query Builder Pattern

The API follows a fluent builder pattern where each method returns a new or modified version of the builder. This allows for incremental query construction.

### Core Traits and Classes

| Entity | Language | Role |
|--------|----------|------|
| `QueryBase` | Rust / Node.js | Defines common operations like `select`, `limit`, and `where`. |
| `ExecutableQuery` | Rust | Provides the `execute` and `explain_plan` functionality. |
| `LanceQueryBuilder` | Python | The primary entry point for Python users, managing query state via Pydantic. |
| `Select` | Rust | Enum representing column projection types (All, Columns, Dynamic, Expr). |

### Common Fluent Methods

All builders across languages support these foundational methods:

*   **`select()`**: Defines column projection. Supports simple column lists, dynamic SQL expressions, or type-safe DataFusion expressions.
    *   Rust: [rust/lancedb/src/query.rs:40-73]()
    *   Node.js: [nodejs/lancedb/query.ts:168-193]()
    *   Python: [python/python/lancedb/query.py:585-610]()
*   **`where()` / `only_if()`**: Applies a scalar filter string.
    *   Python: [python/python/lancedb/query.py:569-583]()
    *   Node.js: [nodejs/src/query.rs:113-115]()
*   **`limit()` / `offset()`**: Controls pagination and result set size.
    *   Rust: [rust/lancedb/src/query.rs:250-264]()
    *   Node.js: [nodejs/lancedb/query.ts:229-239]()
*   **`with_row_id()`**: Instructs the engine to include the internal `_rowid` in results.
    *   Node.js: [nodejs/lancedb/query.ts:202-205]()
    *   Rust: [rust/lancedb/src/query.rs:279-282]()

Sources: [rust/lancedb/src/query.rs:40-73](), [python/python/lancedb/query.py:519-635](), [nodejs/lancedb/query.ts:168-193]()

## Query Configuration and Data Flow

The configuration accumulated in the builder is eventually transformed into a `QueryRequest` or `VectorQueryRequest`.

**Diagram: Data Transformation Pipeline**
```mermaid
graph LR
    subgraph "Input"
        Vec["Query Vector (IntoQueryVector)"]
        FTS["FullTextSearchQuery (JSON/Struct)"]
        Filter["SQL Filter String"]
    end

    subgraph "Intermediate Representation"
        QR["QueryRequest"]
        VQR["VectorQueryRequest"]
    end

    subgraph "Physical Planning"
        Scanner["lance::dataset::scanner::Scanner"]
        Plan["DataFusion ExecutionPlan"]
    end

    Vec --> VQR
    FTS --> QR
    Filter --> QR
    
    QR --> Scanner
    VQR --> Scanner
    Scanner -- "builds" --> Plan
```
Sources: [rust/lancedb/src/query.rs:131-163](), [python/python/lancedb/query.py:172-191]()

### Vector Query Conversion
In Rust, the `IntoQueryVector` trait allows various types (like `Vec<f32>` or Arrow arrays) to be converted into a format suitable for the search engine.
Sources: [rust/lancedb/src/query.rs:131-163]()

## Plan Inspection: Explain and Analyze

The Query API provides tools to inspect how a query will be (or was) executed.

### `explain_plan`
Generates a text representation of the logical and physical query plan without executing it. This is essential for verifying if indices are being used.
*   Rust: [rust/lancedb/src/query.rs:309-312]()
*   Node.js: [nodejs/lancedb/query.ts:261-265]()
*   Python: [python/python/lancedb/query.py:996-1008]()

### `analyze_plan`
Executes the query and returns the physical plan annotated with runtime metrics (e.g., execution time per node, rows processed).
*   Rust: [rust/lancedb/src/query.rs:314-320]()
*   Python: [python/python/lancedb/query.py:1010-1021]()
*   Node.js: [nodejs/lancedb/query.ts:267-272]()

Sources: [rust/lancedb/src/query.rs:309-320](), [python/python/lancedb/query.py:996-1021](), [nodejs/lancedb/query.ts:261-272]()

## Cross-Language Consistency

While implementations differ (Pydantic in Python, NAPI classes in Node.js), the behavior is synchronized via the Rust core.

### Result Handling
Results are typically returned as an `AsyncIterator` of Arrow `RecordBatch`es or materialized into language-specific structures.

| Feature | Python | Node.js | Rust |
|---------|--------|---------|------|
| Streaming | `AsyncRecordBatchReader` | `RecordBatchIterator` | `SendableRecordBatchStream` |
| Materialized | `to_pandas()`, `to_arrow()` | `toArray()`, `toArrow()` | `concat_batches()` |
| Plan Metrics | `analyze_plan()` | `analyzePlan()` | `analyze_plan()` |

Sources: [python/python/lancedb/query.py:666-785](), [nodejs/lancedb/query.ts:24-42](), [rust/lancedb/src/query.rs:30-32]()

## Full-Text Search Integration

The query builder supports advanced FTS via structured queries. In Python and Node.js, this is exposed through `MatchQuery`, `PhraseQuery`, and `BooleanQuery`.

*   **`MatchQuery`**: Standard term matching with optional fuzziness and operator control. [python/src/query.rs:71-92]()
*   **`PhraseQuery`**: Matches exact phrases with a configurable "slop" (distance between terms). [python/src/query.rs:93-104]()
*   **`BooleanQuery`**: Combines multiple FTS queries using `Occur` (Must, Should, MustNot). [python/src/query.rs:133-142]()

Sources: [python/src/query.rs:71-142](), [rust/lancedb/src/query.rs:19-20]()

---

# Page: Vector Search

# Vector Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/lancedb/query.ts](nodejs/lancedb/query.ts)
- [nodejs/src/query.rs](nodejs/src/query.rs)
- [python/python/lancedb/query.py](python/python/lancedb/query.py)
- [python/python/tests/test_fts.py](python/python/tests/test_fts.py)
- [python/python/tests/test_hybrid_query.py](python/python/tests/test_hybrid_query.py)
- [python/python/tests/test_query.py](python/python/tests/test_query.py)
- [python/src/query.rs](python/src/query.rs)
- [rust/lancedb/src/index/scalar.rs](rust/lancedb/src/index/scalar.rs)
- [rust/lancedb/src/query.rs](rust/lancedb/src/query.rs)

</details>



## Purpose and Scope

This page describes vector similarity search in LanceDB, including approximate nearest neighbor (ANN) and k-nearest neighbor (KNN) queries. It covers distance metrics, vector index parameters, and query configuration options.

For information on building queries, see [Query Builder API](#6.1). For combining vector search with full-text search, see [Hybrid Search](#6.4). For general query execution details, see [Query Execution Pipeline](#6.5).

## Vector Search Overview

Vector search finds rows in a table whose vector columns are most similar to a query vector. This is fundamental for semantic search, recommendation systems, and other AI applications where data is represented as embeddings.

```mermaid
graph TB
    subgraph "Vector Search Types"
        FLAT["Flat Search<br/>(Exact KNN)"]
        ANN["ANN Search<br/>(Approximate)"]
    end
    
    subgraph "Query Entry Points"
        PY_SEARCH["LanceTable.search(vector)"]
        PY_NEAREST["LanceQueryBuilder.nearest_to(vector)"]
        NODE_NEAREST["QueryBase.nearestTo(vector)"]
    end
    
    subgraph "Query Builders"
        PY_VEC["LanceVectorQueryBuilder"]
        RUST_VEC["VectorQuery"]
        NODE_VEC["NativeVectorQuery"]
    end
    
    subgraph "Core Implementation"
        RUST_REQ["LanceDbVectorQuery"]
        EXEC["ExecutableQuery"]
    end
    
    PY_SEARCH --> PY_VEC
    PY_NEAREST --> PY_VEC
    NODE_NEAREST --> NODE_VEC
    
    PY_VEC --> RUST_VEC
    NODE_VEC --> RUST_VEC
    
    RUST_VEC --> RUST_REQ
    RUST_REQ --> EXEC
    
    EXEC --> FLAT
    EXEC --> ANN
```

Sources: [python/python/lancedb/query.py:1047-1089](), [rust/lancedb/src/query.rs:817-865](), [nodejs/lancedb/query.ts:447-705](), [python/src/query.rs:26-29]()

LanceDB automatically chooses between flat search and ANN search:
- **Flat Search**: Compares the query vector against every vector in the table. Accurate but slow for large datasets.
- **ANN Search**: Uses a vector index (IVF-PQ, IVF-SQ, HNSW) to find approximate nearest neighbors. Much faster but less accurate.

## Creating a Vector Query

### Python

The Python SDK provides two primary ways to initiate a vector search. The `search` method on `LanceTable` is a shorthand for creating a query builder and calling `nearest_to`.

```python
# Direct search on table
results = table.search([0.1, 0.2, 0.3]).limit(10).to_pandas()

# Via query builder
results = table.query().nearest_to([0.1, 0.2, 0.3]).limit(10).to_pandas()
```

Sources: [python/python/lancedb/query.py:544-660](), [python/python/lancedb/table.py:1440-1460]()

### Node.js

In Node.js, search is initiated via the `query()` builder pattern.

```typescript
// Via query builder
const results = await table.query().nearestTo([0.1, 0.2, 0.3]).limit(10).toArrow();
```

Sources: [nodejs/lancedb/query.ts:724-802]()

## Query Vector Input Formats

The query vector can be provided in multiple formats, which are converted to Arrow arrays internally via the `IntoQueryVector` trait in the Rust core.

```mermaid
graph LR
    subgraph "Supported Input Types"
        VEC_LIST["Vec&lt;f32&gt;"]
        SLICE["&[f32]"]
        ARRAY["[f32; N]"]
        NP["numpy.ndarray"]
        ARROW["Arrow Array"]
    end
    
    subgraph "Conversion Layer (rust/lancedb/src/query.rs)"
        INTO["IntoQueryVector"]
    end
    
    subgraph "Internal Representation"
        ARC_ARR["Arc&lt;dyn Array&gt;"]
    end
    
    VEC_LIST --> INTO
    SLICE --> INTO
    ARRAY --> INTO
    NP --> INTO
    ARROW --> INTO
    
    INTO --> ARC_ARR
```

Sources: [rust/lancedb/src/query.rs:131-163]()

The Rust implementation supports conversion from various float types:

| Input Type | Rust Implementation | Notes |
|------------|---------------------|-------|
| `&[f16]` | [rust/lancedb/src/query.rs:175-203]() | Half-precision floats |
| `&[f32]` | [rust/lancedb/src/query.rs:205-233]() | Single-precision (most common) |
| `&[f64]` | [rust/lancedb/src/query.rs:235-263]() | Double-precision |
| `Vec<T>` | [rust/lancedb/src/query.rs:298-329]() | Owned vectors |
| `Arc<dyn Array>` | [rust/lancedb/src/query.rs:166-173]() | Arrow arrays |

The conversion layer handles type casting between float precisions when possible [rust/lancedb/src/query.rs:171-174]().

## Distance Metrics

Distance metrics define how similarity is measured between vectors. The metric must match the one used to train any vector index [rust/lancedb/src/index/vector.rs:57-58]().

```mermaid
graph TB
    subgraph "Distance Metrics"
        L2["L2 (Euclidean)<br/>Default metric"]
        COSINE["Cosine<br/>Normalized similarity"]
        DOT["Dot Product<br/>Inner product"]
    end
    
    subgraph "Configuration Methods"
        PY_METHOD["distance_type(metric)"]
        NODE_METHOD["distanceType(metric)"]
        RUST_METHOD["distance_type(metric)"]
    end
    
    subgraph "DistanceType Enum"
        DT_L2["L2"]
        DT_COS["Cosine"]
        DT_DOT["Dot"]
    end
    
    L2 --> PY_METHOD
    COSINE --> PY_METHOD
    DOT --> PY_METHOD
    
    PY_METHOD --> RUST_METHOD
    NODE_METHOD --> RUST_METHOD
    
    RUST_METHOD --> DT_L2
    RUST_METHOD --> DT_COS
    RUST_METHOD --> DT_DOT
```

Sources: [python/python/lancedb/query.py:1091-1145](), [nodejs/lancedb/query.ts:556-574](), [rust/lancedb/src/query.rs:842-865](), [python/src/query.rs:9]()

### L2 (Euclidean) Distance

L2 distance measures the straight-line distance between two points. Smaller values indicate more similar vectors. Default metric for most indices [rust/lancedb/src/index/vector.rs:51]().

```python
results = table.search([0.1, 0.2]).distance_type("l2").to_pandas()
```

### Cosine Distance

Cosine distance measures the angle between vectors, ignoring magnitude. Values range from 0 (identical direction) to 2 (opposite direction).

```python
results = table.search([0.1, 0.2]).distance_type("cosine").to_pandas()
```

### Dot Product

Dot product measures both angle and magnitude. If vectors are normalized, it is equivalent to cosine distance.

```python
results = table.search([0.1, 0.2]).distance_type("dot").to_pandas()
```

Sources: [python/python/tests/test_query.py:521-543](), [rust/lancedb/src/query.rs:21]()

## Vector Index Parameters

Vector search performance depends heavily on index parameters. Different index types expose different tuning parameters.

### IVF Index Parameters (nprobes)

IVF (Inverted File) indices partition vectors into clusters. The `nprobes` parameter controls how many partitions are searched during a query.

```mermaid
graph TB
    subgraph "IVF Index Structure"
        CENTROIDS["IVF Centroids<br/>Cluster centers"]
        P1["Partition 1"]
        P2["Partition 2"]
        P3["Partition 3"]
        PN["Partition N"]
    end
    
    subgraph "nprobes Configuration"
        NPROBES["nprobes(n)"]
        MIN_NPROBES["minimum_nprobes(min)"]
        MAX_NPROBES["maximum_nprobes(max)"]
    end
    
    subgraph "Query Processing"
        QUERY["Query Vector"]
        FIND_NEAREST["Find nearest centroids"]
        SEARCH_PARTS["Search top nprobes partitions"]
    end
    
    CENTROIDS --> P1
    CENTROIDS --> P2
    CENTROIDS --> P3
    CENTROIDS --> PN
    
    NPROBES --> SEARCH_PARTS
    MIN_NPROBES --> SEARCH_PARTS
    MAX_NPROBES --> SEARCH_PARTS
    
    QUERY --> FIND_NEAREST
    FIND_NEAREST --> SEARCH_PARTS
    SEARCH_PARTS --> P1
    SEARCH_PARTS --> P2
```

Sources: [python/python/lancedb/query.py:1147-1209](), [rust/lancedb/src/query.rs:819-831]()

#### Simple nprobes

Sets both minimum and maximum nprobes to the same value:

```python
# Python
results = table.search(query).nprobes(30).to_pandas()

# Node.js
const results = await table.query().nearestTo(query).nprobes(30).toArrow();
```

**Default:** 20 partitions. Higher nprobes → better recall but slower search [python/python/lancedb/query.py:1158-1160]().

Sources: [python/python/lancedb/query.py:1147-1176](), [nodejs/lancedb/query.ts:481-485]()

#### Minimum and Maximum nprobes

For queries with narrow filters, you can set separate minimum and maximum values. If the minimum partitions don't yield enough results, LanceDB searches additional partitions up to the maximum [python/python/lancedb/query.py:1182-1185]().

```python
results = (table.search(query)
    .minimum_nprobes(10)
    .maximum_nprobes(50)
    .where("category = 'books'")
    .to_pandas())
```

Sources: [python/python/lancedb/query.py:1178-1209](), [nodejs/lancedb/query.ts:487-512]()

### HNSW Index Parameters (ef)

HNSW (Hierarchical Navigable Small World) indices use a graph structure. The `ef` parameter (search candidate list size) controls the tradeoff between search speed and accuracy.

```python
# Python
results = table.search(query).ef(100).to_pandas()

# Node.js
const results = await table.query().nearestTo(query).ef(100).toArrow();
```

**Default:** 1.5 × limit [python/python/lancedb/query.py:1223]().

Sources: [python/python/lancedb/query.py:1211-1231](), [nodejs/lancedb/query.ts:527-539](), [rust/lancedb/src/query.rs:838-839]()

### Refinement (refine_factor)

IVF-PQ indices store compressed vectors. The `refine_factor` controls how many candidates are retrieved for re-ranking with uncompressed vectors from disk [python/python/lancedb/query.py:1242-1246]().

```mermaid
graph LR
    subgraph "IVF-PQ Search Process"
        ANN["ANN Search<br/>PQ-compressed vectors"]
        SELECT["Select<br/>limit × refine_factor<br/>candidates"]
        REFINE["Refine<br/>Fetch uncompressed<br/>Re-rank"]
        TOPK["Return<br/>Top limit results"]
    end
    
    ANN --> SELECT
    SELECT --> REFINE
    REFINE --> TOPK
```

Sources: [nodejs/lancedb/query.ts:576-608]()

```python
# Search with refinement
results = table.search(query).refine_factor(10).limit(20).to_pandas()
# This fetches 200 candidates, refines them, and returns top 20
```

Sources: [python/python/lancedb/query.py:1233-1267](), [nodejs/lancedb/query.ts:576-608]()

## Distance Range Filtering

Distance range filtering limits results to vectors within a specified distance range from the query vector [python/python/lancedb/query.py:1269-1271]().

```python
# Only return results with distance in [0.1, 0.5)
results = (table.search(query)
    .distance_range(lower_bound=0.1, upper_bound=0.5)
    .to_pandas())
```

Sources: [python/python/lancedb/query.py:1269-1305](), [nodejs/lancedb/query.ts:514-525](), [python/python/tests/test_query.py:183-204]()

## Flat Search (Bypass Vector Index)

Flat search (brute-force) compares the query vector against every vector in the table. It is forced via the `fast_search()` or `bypass_vector_index()` methods.

```python
# Python - bypass any vector index
results = table.search(query).bypass_vector_index().to_pandas()

# Node.js
const results = await table.query()
    .nearestTo(query)
    .bypassVectorIndex()
    .toArrow();
```

Sources: [python/python/lancedb/query.py:1307-1335](), [nodejs/lancedb/query.ts:635-647](), [rust/lancedb/src/query.rs:162-164]()

## Multi-Vector Queries

Multi-vector queries search for multiple query vectors in parallel. The results include a `query_index` column to indicate which query vector produced each row.

```python
# Python
results = (table.search([[1.0, 2.0], [3.0, 4.0]])
    .limit(10)
    .to_pandas())
```

Sources: [python/python/tests/test_query.py:322-349](), [nodejs/lancedb/query.ts:649-683]()

## Pre-filtering vs Post-filtering

By default, filters are applied *before* vector search (pre-filtering). Post-filtering applies filters *after* vector search, which can be faster for complex filters but may return fewer than `limit` results [python/python/lancedb/query.py:882-885]().

```python
# Post-filtering in Python
results = (table.search(query)
    .where("price < 100", prefilter=False)
    .to_pandas())
```

Sources: [python/python/lancedb/query.py:879-901](), [nodejs/lancedb/query.ts:610-633](), [python/python/tests/test_query.py:492-519]()

## Vector Column Selection

If a table has multiple vector columns, you must specify which column to search using `vector_column()` (Python) or `column()` (Node.js).

```python
# Python
results = table.search(query).vector_column("embeddings").to_pandas()
```

Sources: [python/python/lancedb/query.py:1337-1356](), [nodejs/lancedb/query.ts:541-553]()

## Query Execution Flow

The `LanceDbVectorQuery` structure in the Rust core contains all search parameters and is used to build the execution plan.

| Field | Type | Description |
|-------|------|-------------|
| `column` | `Option<String>` | Vector column to search [rust/lancedb/src/query.rs:825]() |
| `query_vector` | `Vec<Arc<dyn Array>>` | Query vector(s) [rust/lancedb/src/query.rs:826]() |
| `minimum_nprobes` | `usize` | Minimum IVF partitions to search [rust/lancedb/src/query.rs:827]() |
| `maximum_nprobes` | `Option<usize>` | Maximum IVF partitions to search [rust/lancedb/src/query.rs:828]() |
| `ef` | `Option<usize>` | HNSW candidate list size [rust/lancedb/src/query.rs:838]() |
| `refine_factor` | `Option<u32>` | PQ refinement multiplier [rust/lancedb/src/query.rs:832]() |
| `distance_type` | `Option<DistanceType>` | Distance metric [rust/lancedb/src/query.rs:842]() |

Sources: [rust/lancedb/src/query.rs:817-865](), [python/src/query.rs:26-29]()

---

# Page: Full-Text Search

# Full-Text Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package-lock.json](docs/package-lock.json)
- [docs/src/js/classes/BooleanQuery.md](docs/src/js/classes/BooleanQuery.md)
- [docs/src/js/classes/BoostQuery.md](docs/src/js/classes/BoostQuery.md)
- [docs/src/js/classes/MatchQuery.md](docs/src/js/classes/MatchQuery.md)
- [docs/src/js/classes/MultiMatchQuery.md](docs/src/js/classes/MultiMatchQuery.md)
- [docs/src/js/classes/PhraseQuery.md](docs/src/js/classes/PhraseQuery.md)
- [docs/src/js/enumerations/FullTextQueryType.md](docs/src/js/enumerations/FullTextQueryType.md)
- [docs/src/js/enumerations/Occur.md](docs/src/js/enumerations/Occur.md)
- [docs/src/js/enumerations/Operator.md](docs/src/js/enumerations/Operator.md)
- [docs/src/js/interfaces/FtsOptions.md](docs/src/js/interfaces/FtsOptions.md)
- [docs/src/js/interfaces/FullTextQuery.md](docs/src/js/interfaces/FullTextQuery.md)
- [nodejs/lancedb/query.ts](nodejs/lancedb/query.ts)
- [nodejs/src/query.rs](nodejs/src/query.rs)
- [python/python/lancedb/query.py](python/python/lancedb/query.py)
- [python/python/tests/test_fts.py](python/python/tests/test_fts.py)
- [python/python/tests/test_hybrid_query.py](python/python/tests/test_hybrid_query.py)
- [python/python/tests/test_query.py](python/python/tests/test_query.py)
- [python/src/query.rs](python/src/query.rs)
- [rust/lancedb/src/query.rs](rust/lancedb/src/query.rs)

</details>



Full-Text Search (FTS) in LanceDB provides BM25-based text search capabilities over indexed text columns. This system allows users to perform sophisticated text searches including fuzzy matching, phrase queries, and boolean combinations. For vector-based similarity search, see [Vector Search](6.2). For combining FTS with vector search, see [Hybrid Search](6.4).

## Overview

Full-Text Search in LanceDB uses inverted indices powered by the **Lance Inverted Index** (previously Tantivy-based, now natively integrated into the Lance format) to enable efficient text retrieval. FTS queries return results ranked by BM25 scores, with support for multiple query types, fuzzy matching, and boolean logic. An FTS index must be created on text columns before they can be searched.

The FTS system consists of:
- **Query Types**: Multiple query types (`Match`, `Phrase`, `Boost`, `MultiMatch`, `Boolean`) that support different search patterns.
- **Query Operators**: AND/OR operators and occur clauses (`MUST`, `SHOULD`, `MUST_NOT`) for combining terms.
- **Query Parameters**: Configurable fuzzy matching, boost factors, and term expansion.
- **Score Column**: Results include a `_score` column (aliased as `SCORE_COL`) with BM25 relevance scores.

Sources: [python/python/lancedb/query.py:10-24](), [rust/lancedb/src/query.rs:19-20](), [nodejs/lancedb/query.ts:93-101]()

## FTS Query Type Hierarchy

```mermaid
classDiagram
    class FullTextQuery {
        <<abstract>>
        +query_type() FullTextQueryType
        +to_json() str
    }
    
    class MatchQuery {
        +query: str
        +column: str
        +boost: float
        +fuzziness: int
        +max_expansions: int
        +operator: Operator
        +prefix_length: int
    }
    
    class PhraseQuery {
        +query: str
        +column: str
        +slop: int
    }
    
    class BoostQuery {
        +positive: FullTextQuery
        +negative: FullTextQuery
        +negative_boost: float
    }
    
    class MultiMatchQuery {
        +query: str
        +columns: list[str]
        +boosts: list[float]
        +operator: Operator
    }
    
    class BooleanQuery {
        +queries: list[tuple[Occur, FullTextQuery]]
    }
    
    FullTextQuery <|-- MatchQuery
    FullTextQuery <|-- PhraseQuery
    FullTextQuery <|-- BoostQuery
    FullTextQuery <|-- MultiMatchQuery
    FullTextQuery <|-- BooleanQuery
```

This diagram shows the hierarchy of FTS query types. All query types inherit from `FullTextQuery` in the SDKs and map to the `FtsQuery` enum in the Rust core.

Sources: [python/src/query.rs:18-21](), [python/python/lancedb/query.py:31-35](), [docs/src/js/classes/MatchQuery.md:7-15]()

## Query Types and Parameters

### MatchQuery
`MatchQuery` performs term-based matching with support for fuzzy search and operators.

**Parameters:**
- `query` (str): The search text to match.
- `column` (str): The column to search in.
- `boost` (float): Score multiplier (default 1.0).
- `fuzziness` (int): Maximum edit distance for fuzzy matching (default 0).
- `max_expansions` (int): Maximum fuzzy match candidates to consider (default 50).
- `operator` (Operator): Term combination logic (`AND` or `OR`).
- `prefix_length` (int): Number of prefix characters unchanged during fuzzy matching.

Sources: [python/src/query.rs:71-92](), [docs/src/js/classes/MatchQuery.md:22-58]()

### PhraseQuery
`PhraseQuery` matches exact phrase sequences with configurable slop.

**Parameters:**
- `query` (str): The phrase to match.
- `column` (str): The column to search in.
- `slop` (int): Maximum number of intervening unmatched positions allowed (default 0).

Sources: [python/src/query.rs:93-103](), [docs/src/js/classes/PhraseQuery.md:21-47]()

### BoostQuery
`BoostQuery` combines positive and negative queries to boost or demote results.

**Parameters:**
- `positive` (FtsQuery): Query that boosts matching documents.
- `negative` (FtsQuery): Query that demotes matching documents.
- `negative_boost` (float): Score multiplier for negative matches.

Sources: [python/src/query.rs:105-112]()

### MultiMatchQuery
`MultiMatchQuery` searches across multiple columns with individual boosts.

**Parameters:**
- `query` (str): The search text.
- `columns` (list[str]): Columns to search.
- `boosts` (list[float], optional): Per-column boost factors.
- `operator` (Operator): Logical operator for combining terms.

Sources: [python/src/query.rs:113-132](), [docs/src/js/classes/MultiMatchQuery.md:19-50]()

### BooleanQuery
`BooleanQuery` combines multiple queries with boolean logic using occur clauses.

**Occur Types:**
- `MUST`: Term must be present.
- `SHOULD`: Term should be present.
- `MUST_NOT`: Term must not be present.

Sources: [python/src/query.rs:133-142](), [python/python/lancedb/query.py:301-318]()

## FTS Query Operators and Enums

```mermaid
graph TD
    subgraph "Enums (lancedb::index::scalar)"
        FTQueryType["FullTextQueryType"]
        FTOperator["Operator"]
        OccurEnum["Occur"]
    end
    
    subgraph "FullTextQueryType Values"
        MATCH["MATCH"]
        MATCH_PHRASE["MATCH_PHRASE"]
        BOOST["BOOST"]
        MULTI_MATCH["MULTI_MATCH"]
        BOOLEAN["BOOLEAN"]
    end
    
    subgraph "Operator Values"
        AND["AND"]
        OR["OR"]
    end
    
    subgraph "Occur Values"
        MUST["MUST"]
        SHOULD["SHOULD"]
        MUST_NOT["MUST_NOT"]
    end
    
    FTQueryType --> MATCH
    FTQueryType --> MATCH_PHRASE
    FTQueryType --> BOOST
    FTQueryType --> MULTI_MATCH
    FTQueryType --> BOOLEAN
    
    FTOperator --> AND
    FTOperator --> OR
    
    OccurEnum --> MUST
    OccurEnum --> SHOULD
    OccurEnum --> MUST_NOT
```

Sources: [python/src/query.rs:18-21](), [docs/src/js/enumerations/FullTextQueryType.md:11-54]()

## FTS Query Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant QueryBuilder["LanceFtsQueryBuilder (python/lancedb/query.py)"]
    participant PyQueryRS["PyLanceDB<FtsQuery> (python/src/query.rs)"]
    participant RustQuery["Query (rust/lancedb/src/query.rs)"]
    participant LanceIndex["Lance Inverted Index"]
    
    User->>QueryBuilder: search("text")
    QueryBuilder->>PyQueryRS: extract()
    PyQueryRS->>RustQuery: full_text_search(FtsQuery)
    
    Note over RustQuery: BM25 ranking triggered
    
    User->>QueryBuilder: to_arrow()
    QueryBuilder->>RustQuery: execute_with_options()
    RustQuery->>LanceIndex: execute_plan()
    LanceIndex-->>User: RecordBatchStream with _score
```

Sources: [python/python/lancedb/query.py:33](), [python/src/query.rs:65-149](), [rust/lancedb/src/query.rs:18-20](), [rust/lancedb/src/query.rs:207-210]()

## Language Binding Architecture for FTS

```mermaid
graph TB
    subgraph "Python Layer (python/lancedb/query.py)"
        PyMatchQuery["MatchQuery"]
        PyPhraseQuery["PhraseQuery"]
        PyBooleanQuery["BooleanQuery"]
    end
    
    subgraph "Python FFI (python/src/query.rs)"
        PyFTSConvert["FromPyObject<PyLanceDB<FtsQuery>>"]
        PyIntoPy["IntoPyObject<PyLanceDB<FtsQuery>>"]
    end
    
    subgraph "Node.js Layer (nodejs/lancedb/query.ts)"
        JsMatchQuery["MatchQuery"]
        JsPhraseQuery["PhraseQuery"]
    end
    
    subgraph "Node.js FFI (nodejs/src/query.rs)"
        NapiFTSConvert["parse_fts_query"]
    end
    
    subgraph "Rust Core (rust/lancedb/src/query.rs)"
        RustFtsQuery["FtsQuery (Enum)"]
        RustFullTextSearchQuery["FullTextSearchQuery"]
    end
    
    PyMatchQuery --> PyFTSConvert
    PyPhraseQuery --> PyFTSConvert
    PyBooleanQuery --> PyFTSConvert
    
    PyFTSConvert --> RustFtsQuery
    
    JsMatchQuery --> NapiFTSConvert
    JsPhraseQuery --> NapiFTSConvert
    
    NapiFTSConvert --> RustFtsQuery
    
    RustFtsQuery --> RustFullTextSearchQuery
```

Sources: [python/src/query.rs:65-149](), [nodejs/src/query.rs:18-21](), [rust/lancedb/src/query.rs:19-20]()

## Indexing and Search Configuration

### Creating an FTS Index
LanceDB supports creating FTS indices via the `create_index` method with `FTS` configuration. Note that legacy Tantivy-based parameters like `use_tantivy` or `writer_heap_size` are now rejected in favor of the native implementation.

**Python Example:**
```python
from lancedb.index import FTS
table.create_index("text_column", config=FTS(with_position=True))
```

Sources: [python/python/tests/test_fts.py:183-202](), [python/python/tests/test_fts.py:217-224]()

### Tokenization and Configuration
Tokenization behavior is controlled via `FtsOptions` (Node.js) or `FTS` config (Python). Available options include:
- `baseTokenizer`: "simple", "whitespace", "raw", "icu".
- `language`: Stemming and stop word support for specific languages.
- `withPosition`: Enables phrase queries (defaults to true).
- `removeStopWords`: Whether to filter out common words.

Sources: [docs/src/js/interfaces/FtsOptions.md:23-43](), [docs/src/js/interfaces/FtsOptions.md:136-165]()

### BM25 Ranking
FTS results are ranked using the BM25 algorithm. The score is returned in the `_score` column, which is defined by the constant `SCORE_COL` in the Rust core.

Sources: [rust/lancedb/src/query.rs:20](), [python/python/tests/test_fts.py:225-230]()

## Implementation Details

### Rust FtsQuery Conversion
The `FromPyObject` implementation in `python/src/query.rs` uses the `class_name` utility to distinguish between query types and extract their respective fields (boost, fuzziness, operator, etc.) before converting them into the core Rust `FtsQuery` enum.

Sources: [python/src/query.rs:70-147]()

### Node.js Query Execution
In the Node.js SDK, FTS queries are configured on the `NativeQuery` via the `full_text_search` method. The execution is handled by `RecordBatchIterator`, which streams buffers from the native layer and converts them back to Arrow batches.

Sources: [nodejs/lancedb/query.ts:24-42](), [nodejs/src/query.rs:118-122]()

---

# Page: Hybrid Search

# Hybrid Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/lancedb/query.ts](nodejs/lancedb/query.ts)
- [nodejs/src/query.rs](nodejs/src/query.rs)
- [python/python/lancedb/embeddings/sentence_transformers.py](python/python/lancedb/embeddings/sentence_transformers.py)
- [python/python/lancedb/query.py](python/python/lancedb/query.py)
- [python/python/lancedb/rerankers/__init__.py](python/python/lancedb/rerankers/__init__.py)
- [python/python/lancedb/rerankers/answerdotai.py](python/python/lancedb/rerankers/answerdotai.py)
- [python/python/lancedb/rerankers/base.py](python/python/lancedb/rerankers/base.py)
- [python/python/lancedb/rerankers/cohere.py](python/python/lancedb/rerankers/cohere.py)
- [python/python/lancedb/rerankers/colbert.py](python/python/lancedb/rerankers/colbert.py)
- [python/python/lancedb/rerankers/cross_encoder.py](python/python/lancedb/rerankers/cross_encoder.py)
- [python/python/lancedb/rerankers/jinaai.py](python/python/lancedb/rerankers/jinaai.py)
- [python/python/lancedb/rerankers/linear_combination.py](python/python/lancedb/rerankers/linear_combination.py)
- [python/python/lancedb/rerankers/mrr.py](python/python/lancedb/rerankers/mrr.py)
- [python/python/lancedb/rerankers/openai.py](python/python/lancedb/rerankers/openai.py)
- [python/python/lancedb/rerankers/rrf.py](python/python/lancedb/rerankers/rrf.py)
- [python/python/lancedb/rerankers/voyageai.py](python/python/lancedb/rerankers/voyageai.py)
- [python/python/tests/test_fts.py](python/python/tests/test_fts.py)
- [python/python/tests/test_hybrid_query.py](python/python/tests/test_hybrid_query.py)
- [python/python/tests/test_query.py](python/python/tests/test_query.py)
- [python/python/tests/test_rerankers.py](python/python/tests/test_rerankers.py)
- [python/src/query.rs](python/src/query.rs)
- [rust/lancedb/src/query.rs](rust/lancedb/src/query.rs)

</details>



Hybrid search combines vector similarity search with full-text search (FTS) to retrieve results using both semantic similarity and lexical matching. This approach leverages the strengths of both search methods: vector search excels at capturing semantic meaning, while full-text search provides precise keyword matching and boolean logic capabilities.

## Overview

Hybrid search executes both a vector query and a full-text search query, then merges and ranks the results. The merged results can be reranked using various algorithms to produce a final ordered list.

### Hybrid Search Data Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User Query String"]
    end

    subgraph "Code Entity Space"
        Builder["LanceHybridQueryBuilder"]
        VecExec["LanceVectorQueryBuilder"]
        FTSExec["LanceFtsQueryBuilder"]
        RerankerTrait["Reranker (Trait/ABC)"]
    end

    subgraph "Data Space"
        VecResults["RecordBatch<br/>(_distance)"]
        FTSResults["RecordBatch<br/>(_score)"]
        Final["RecordBatch<br/>(_relevance_score)"]
    end
    
    User --> Builder
    Builder --> VecExec
    Builder --> FTSExec
    VecExec --> VecResults
    FTSExec --> FTSResults
    VecResults --> RerankerTrait
    FTSResults --> RerankerTrait
    RerankerTrait --> Final
```

**Sources:** [python/python/lancedb/query.py:1380-1533](), [python/python/lancedb/rerankers/base.py:107-132]()

## Query Builder Architecture

Hybrid queries are managed by specialized builder classes that coordinate the underlying vector and FTS components.

| Language | Class Name | File Path |
|----------|------------|-----------|
| Python (Sync) | `LanceHybridQueryBuilder` | [python/python/lancedb/query.py:1380]() |
| Python (Async) | `AsyncHybridQuery` | [python/python/lancedb/query.py:1535]() |
| Rust Core | `LanceDbQuery` | [rust/lancedb/src/query.rs:240]() |
| Node.js | `Query` | [nodejs/lancedb/query.ts:101]() |

### Transitioning to Hybrid Search
In the Python SDK, a hybrid query is typically initiated by adding a text component to a vector search or vice versa:

*   **From Vector:** `table.search(vec).text("query")` calls `.text()` which transitions a `LanceVectorQueryBuilder` into a `LanceHybridQueryBuilder` [python/python/lancedb/query.py:1227-1242]().
*   **From FTS:** `table.search("query", query_type="fts").vector(vec)` transitions a `LanceFtsQueryBuilder` into a hybrid builder [python/python/lancedb/query.py:1324-1336]().

**Sources:** [python/python/lancedb/query.py:1380-1667](), [python/src/query.rs:867-1018]()

## Reranking System

Reranking is the process of taking the combined results from vector and FTS search and producing a final relevance score.

### The Reranker Interface
All rerankers implement a base interface (the `Reranker` ABC in Python or `Reranker` trait in Rust). The core method is `rerank_hybrid`, which receives the query string and the two sets of results as Arrow tables.

```mermaid
classDiagram
    class Reranker {
        <<interface>>
        +rerank_hybrid(query, vector_results, fts_results)
        +rerank_vector(query, vector_results)
        +rerank_fts(query, fts_results)
    }
    class RRFReranker {
        +k: int
        +rerank_hybrid()
    }
    class LinearCombinationReranker {
        +weight: float
        +fill: float
        +rerank_hybrid()
    }
    class CrossEncoderReranker {
        +model_name: str
        +rerank_hybrid()
    }
    class AnswerdotaiRerankers {
        +model_type: str
        +rerank_hybrid()
    }
    
    Reranker <|-- RRFReranker
    Reranker <|-- LinearCombinationReranker
    Reranker <|-- CrossEncoderReranker
    Reranker <|-- AnswerdotaiRerankers
```

**Sources:** [python/python/lancedb/rerankers/base.py:18-40](), [python/python/lancedb/rerankers/rrf.py:15-31](), [rust/lancedb/src/rerankers/mod.rs:27-41]()

### Reciprocal Rank Fusion (RRF)
RRF is a robust merging algorithm that does not require score normalization. It calculates a score based on the rank of a document in both search results:
`Score = 1 / (k + rank_vector) + 1 / (k + rank_fts)`.
*   **k parameter:** A constant (default 60) that controls how much weight is given to lower-ranked items [python/python/lancedb/rerankers/rrf.py:21-25]().
*   **Implementation:** It iterates through `_rowid` values to map ranks and aggregate scores into a `_relevance_score` column [python/python/lancedb/rerankers/rrf.py:48-60]().

### Linear Combination
The `LinearCombinationReranker` combines scores using a weighted sum:
`Score = (weight * vector_score) + ((1 - weight) * fts_score)`.
*   **Score Inversion:** Since vector search uses distance (lower is better) and FTS uses BM25 (higher is better), the reranker inverts distances via `1 - distance` to ensure consistent polarity [python/python/lancedb/rerankers/linear_combination.py:104-108](), [python/python/lancedb/rerankers/linear_combination.py:140-142]().

### Supported Rerankers
LanceDB provides built-in integrations for several hosted and local reranking models:
*   **Cohere:** Uses the Cohere Rerank API (requires `cohere` >= 0.5.0) [python/python/lancedb/rerankers/cohere.py:16-31]().
*   **Cross-Encoder:** Uses local models via `sentence-transformers` [python/python/lancedb/rerankers/cross_encoder.py:14-34]().
*   **AnswerDotAI:** Supports multiple model types including ColBERT via the `rerankers` library [python/python/lancedb/rerankers/answerdotai.py:10-30]().
*   **Jina AI:** Uses the Jina Rerank API [python/python/lancedb/rerankers/jinaai.py:16-32]().
*   **Voyage AI:** Uses the Voyage Rerank API [python/python/lancedb/rerankers/voyageai.py:15-37]().
*   **Watsonx:** IBM Watsonx.ai reranking integration [python/python/lancedb/rerankers/watsonx.py:16-30]().

**Sources:** [python/python/lancedb/rerankers/linear_combination.py:12-30](), [python/python/lancedb/rerankers/base.py:107-132]()

## Execution Pipeline

The execution of a hybrid query involves parallelizing sub-queries and merging their outputs based on `_rowid`.

```mermaid
sequenceDiagram
    participant B as LanceHybridQueryBuilder
    participant V as VectorSearch (Lance)
    participant F as FTSSearch (Tantivy/Lance)
    participant R as Reranker Implementation
    
    B->>V: Execute Vector Search
    B->>F: Execute FTS Search
    V-->>B: RecordBatch (with _distance)
    F-->>B: RecordBatch (with _score)
    B->>R: rerank_hybrid(query, vec_results, fts_results)
    Note over R: Merge by _rowid
    Note over R: Apply Algorithm (RRF/Linear/Model)
    R-->>B: Final RecordBatch (with _relevance_score)
```

### Normalization
When merging scores (rather than ranks), LanceDB supports normalization to bring `_distance` and `_score` into a comparable range. This is configured via the `rerank(normalize=...)` parameter which supports methods like `score` or `rank` [python/python/lancedb/query.py:1442-1457]().

### Multi-Vector Reranking
Rerankers also support `rerank_multivector`, which allows combining results from multiple different vector columns (e.g., a text embedding and an image embedding) [python/python/lancedb/rerankers/base.py:160-188](). This is useful for late fusion across different modalities [python/python/tests/test_rerankers.py:192-207]().

**Sources:** [python/python/lancedb/query.py:1459-1533](), [python/python/lancedb/rerankers/base.py:134-158](), [python/python/tests/test_rerankers.py:194-209]()

## Special Columns and Data Flow

Hybrid search relies on specific metadata columns to perform its operations:

| Column | Type | Purpose |
|--------|------|---------|
| `_rowid` | `uint64` | Unique identifier used to join vector and FTS results [python/python/lancedb/rerankers/rrf.py:48-50](). |
| `_distance` | `float32` | Output of vector search (L2/Cosine/Dot). Lower is better [python/python/lancedb/rerankers/linear_combination.py:105](). |
| `_score` | `float32` | Output of FTS search (BM25). Higher is better [python/python/lancedb/rerankers/linear_combination.py:99](). |
| `_relevance_score` | `float32` | The final computed score after reranking. Higher is better [python/python/lancedb/rerankers/base.py:77-79](). |

### Node.js Reranking and IPC
In the Node.js implementation, the `Reranker` wrapper serializes `RecordBatch` data into Arrow IPC buffers to pass them to the JavaScript environment for custom reranking logic [nodejs/src/rerankers.rs:48-52](). The `RerankHybridCallbackArgs` struct encapsulates the query and buffers for cross-language search [nodejs/src/rerankers.rs:9-11]().

**Sources:** [nodejs/src/rerankers.rs:42-70](), [python/python/lancedb/rerankers/base.py:151-158]()

---

# Page: Query Execution Pipeline

# Query Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/python/tests/test_namespace_integration.py](python/python/tests/test_namespace_integration.py)
- [python/uv.lock](python/uv.lock)
- [rust/lancedb/src/remote/table/insert.rs](rust/lancedb/src/remote/table/insert.rs)
- [rust/lancedb/src/table/datafusion.rs](rust/lancedb/src/table/datafusion.rs)
- [rust/lancedb/src/table/datafusion/insert.rs](rust/lancedb/src/table/datafusion/insert.rs)
- [rust/lancedb/src/table/datafusion/scannable_exec.rs](rust/lancedb/src/table/datafusion/scannable_exec.rs)
- [rust/lancedb/src/table/datafusion/udtf/fts.rs](rust/lancedb/src/table/datafusion/udtf/fts.rs)
- [rust/lancedb/src/table/query.rs](rust/lancedb/src/table/query.rs)
- [rust/lancedb/src/table/schema_evolution.rs](rust/lancedb/src/table/schema_evolution.rs)
- [rust/lancedb/src/table/update.rs](rust/lancedb/src/table/update.rs)
- [rust/lancedb/src/table/write_progress.rs](rust/lancedb/src/table/write_progress.rs)

</details>



## Purpose and Scope

This page details the query execution flow in LanceDB, from query objects to streaming results. It covers how queries are converted into DataFusion physical plans, optimized, and executed against the Lance storage layer. This includes the integration with DataFusion's query engine, plan optimization techniques, and result streaming mechanisms.

For information about constructing queries using the builder API, see **6.1 Query Builder API**. For details on specific query types (vector, FTS, hybrid), see **6.2 Vector Search**, **6.3 Full-Text Search**, and **6.4 Hybrid Search**.

## Query Types and Representation

### AnyQuery Enum

All queries in LanceDB are represented internally by the `AnyQuery` enum, which distinguishes between standard SQL-like queries and vector similarity queries. This abstraction allows the table implementation to handle different search modalities through a unified interface.

```mermaid
graph TB
    subgraph "Query Types [rust/lancedb/src/table/query.rs]"
        AnyQuery["AnyQuery (Enum)"]
        QueryRequest["QueryRequest<br/>(Full-text search, filters, projections)"]
        VectorQueryRequest["VectorQueryRequest<br/>(Vector search + filters)"]
    end
    
    subgraph "Query Components [rust/lancedb/src/query.rs]"
        Select["Select<br/>(Column selection)"]
        QueryFilter["QueryFilter<br/>(WHERE clauses)"]
        FTSQuery["FullTextSearchQuery<br/>(FTS queries)"]
        VectorSpec["Vector + distance_type<br/>(ANN parameters)"]
    end
    
    AnyQuery --> QueryRequest
    AnyQuery --> VectorQueryRequest
    
    QueryRequest --> Select
    QueryRequest --> QueryFilter
    QueryRequest --> FTSQuery
    
    VectorQueryRequest --> Select
    VectorQueryRequest --> QueryFilter
    VectorQueryRequest --> VectorSpec
```

Sources: [rust/lancedb/src/table/query.rs:36-48](), [rust/lancedb/src/query.rs:200-245]()

### Query Request Structure

The `QueryRequest` and `VectorQueryRequest` structures contain all parameters needed for execution.

| Component | Type | Purpose |
|-----------|------|---------|
| `filter` | `Option<QueryFilter>` | SQL WHERE clause or DataFusion expression [rust/lancedb/src/query.rs:225]() |
| `select` | `Select` | Column selection (All, Columns, or Dynamic) [rust/lancedb/src/query.rs:38-71]() |
| `limit` | `Option<usize>` | Result limit [rust/lancedb/src/query.rs:228]() |
| `full_text_search` | `Option<FullTextSearchQuery>` | Full-text search specification [rust/lancedb/src/query.rs:208]() |
| `use_lsm` | `Option<bool>` | Whether to include un-compacted data from MemWAL [rust/lancedb/src/query.rs:242]() |

Sources: [rust/lancedb/src/query.rs:200-245](), [rust/lancedb/src/table/query.rs:144-161]()

## Physical Plan Creation

### Execution Path Dispatch

LanceDB supports two primary execution paths: **Local Execution** (using DataFusion) and **Remote/Namespace Execution** (pushing queries to a remote server). The `execute_query` function acts as the dispatcher.

```mermaid
graph TD
    subgraph "Dispatch [rust/lancedb/src/table/query.rs]"
        Start["execute_query()"]
        CanNS["can_execute_namespace_query()"]
        NSPath["execute_namespace_query()"]
        LocalPath["execute_generic_query()"]
    end

    subgraph "Local Execution Logic"
        CreatePlan["create_plan()"]
        LSMPlan["lsm::create_lsm_plan()"]
        ExecPlan["execute_plan()"]
    end

    Start --> CanNS
    CanNS -- "True (Remote Table)" --> NSPath
    CanNS -- "False (Local Table/Branch)" --> LocalPath
    LocalPath --> CreatePlan
    CreatePlan -- "use_lsm=true" --> LSMPlan
    CreatePlan -- "use_lsm=false" --> ExecPlan
```

Sources: [rust/lancedb/src/table/query.rs:51-65](), [rust/lancedb/src/table/query.rs:131-164]()

### BaseTableAdapter and Metadata Erasure

LanceDB implements `TableProvider` via `BaseTableAdapter` to integrate with DataFusion. A unique component in the pipeline is the `MetadataEraserExec`. DataFusion attempts to maintain batch metadata, which can trigger bugs or performance issues; this operator erases metadata from the batches during execution.

Sources: [rust/lancedb/src/table/datafusion.rs:40-79](), [rust/lancedb/src/table/datafusion.rs:152-188]()

## Physical Plan Types

LanceDB utilizes several specialized execution nodes within the DataFusion ecosystem:

| Plan Node | Purpose | Implementation File |
|-----------|---------|---------------------|
| `InsertExec` | Handles `INSERT INTO` operations for native tables, managing multi-partition commits. | [rust/lancedb/src/table/datafusion/insert.rs:80-128]() |
| `RemoteWriteExec` | Streams `add` or `merge_insert` operations to remote LanceDB tables via Arrow IPC. | [rust/lancedb/src/remote/table/insert.rs:69-92]() |
| `ScannableExec` | Adapts the `Scannable` trait (e.g., in-memory Arrow data) to a DataFusion `ExecutionPlan`. | [rust/lancedb/src/table/datafusion/scannable_exec.rs:19-56]() |
| `MetadataEraserExec` | Erases batch metadata to avoid DataFusion internal bugs. | [rust/lancedb/src/table/datafusion.rs:40-79]() |

## Query Execution and Streaming

### RecordBatchStream Pipeline

Query results are never fully materialized in memory unless explicitly requested. Instead, they are returned as a `DatasetRecordBatchStream`, which wraps a DataFusion `SendableRecordBatchStream`.

```mermaid
graph LR
    subgraph "Stream Processing [rust/lancedb/src/table/query.rs]"
        Plan["ExecutionPlan"]
        Execute["execute_plan()"]
        MaxBatch["MaxBatchLengthStream"]
        Timeout["TimeoutStream"]
        Result["DatasetRecordBatchStream"]
    end
    
    Plan --> Execute
    Execute --> MaxBatch
    MaxBatch --> Timeout
    Timeout --> Result
```

Sources: [rust/lancedb/src/table/query.rs:115-129](), [rust/lancedb/src/utils.rs:15]()

### User-Defined Table Functions (UDTF)

LanceDB integrates with DataFusion's SQL engine by providing UDTFs like `fts()`. This allows users to perform full-text searches directly within SQL queries. The `FtsTableFunction` uses a `TableResolver` to look up the table and apply the FTS query before returning a `TableProvider`.

Sources: [rust/lancedb/src/table/datafusion/udtf/fts.rs:28-51]()

## Write Execution Pipeline

### InsertExec Logic

The `InsertExec` plan handles native table writes by:
1. Writing data independently across multiple partitions using `InsertBuilder`.
2. Collecting `Transaction` objects from each partition.
3. The final partition to complete merges these transactions and commits them atomically to the dataset.

Sources: [rust/lancedb/src/table/datafusion/insert.rs:73-89](), [rust/lancedb/src/table/datafusion/insert.rs:182-203]()

### Progress Monitoring

Write operations can be monitored via the `WriteProgressTracker`. This tracker is injected into `InsertExec`, `RemoteWriteExec`, and `ScannableExec`. It records row counts and byte sizes (either in-memory Arrow size or IPC wire size) and invokes a user-provided callback.

Sources: [rust/lancedb/src/table/write_progress.rs:92-103](), [rust/lancedb/src/table/datafusion/scannable_exec.rs:106-112]()

## Summary of Execution Options

The `QueryExecutionOptions` struct controls the runtime behavior of the pipeline:

| Option | Type | Description |
|--------|------|-------------|
| `max_batch_length` | `u32` | Limits the number of rows per `RecordBatch` produced by the stream. |
| `timeout` | `Option<Duration>` | Maximum time allowed for the stream to produce a batch before erroring. |

Sources: [rust/lancedb/src/query.rs:185-195](), [rust/lancedb/src/table/query.rs:122-127]()

---

# Page: Filtering and Projections

# Filtering and Projections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/lancedb/query.ts](nodejs/lancedb/query.ts)
- [nodejs/src/query.rs](nodejs/src/query.rs)
- [python/python/lancedb/expr.py](python/python/lancedb/expr.py)
- [python/python/lancedb/query.py](python/python/lancedb/query.py)
- [python/python/tests/test_expr.py](python/python/tests/test_expr.py)
- [python/python/tests/test_fts.py](python/python/tests/test_fts.py)
- [python/python/tests/test_hybrid_query.py](python/python/tests/test_hybrid_query.py)
- [python/python/tests/test_query.py](python/python/tests/test_query.py)
- [python/src/expr.rs](python/src/expr.rs)
- [python/src/query.rs](python/src/query.rs)
- [rust/lancedb/src/expr.rs](rust/lancedb/src/expr.rs)
- [rust/lancedb/src/expr/sql.rs](rust/lancedb/src/expr/sql.rs)
- [rust/lancedb/src/query.rs](rust/lancedb/src/query.rs)
- [rust/lancedb/src/utils/mod.rs](rust/lancedb/src/utils/mod.rs)

</details>



This page documents SQL-like filtering capabilities, column projection (selection), and the type-safe expression builder in LanceDB. Filtering narrows down query results based on scalar predicates, while projections control which columns are returned and how they are computed.

## Query Filtering Architecture

LanceDB supports SQL-like predicates for filtering data through the `where()` method (Python sync) or `only_if()` method (Rust/Node.js/Python async). Filters can be applied at different stages of query execution, with important performance implications.

### Pre-filtering vs Post-filtering

```mermaid
graph TB
    Query["Query Request"]
    PreFilter{Pre-filter?}
    VectorSearch["Vector/FTS Search"]
    PostFilter["Post-filter<br/>(refine stage)"]
    ScalarIndex["Scalar Index Scan"]
    FullScan["Full Table Scan"]
    Results["Results"]
    
    Query --> PreFilter
    PreFilter -->|prefilter=True| ScalarIndex
    PreFilter -->|prefilter=True| FullScan
    ScalarIndex --> VectorSearch
    FullScan --> VectorSearch
    PreFilter -->|prefilter=False| VectorSearch
    VectorSearch --> PostFilter
    PostFilter --> Results
    VectorSearch -->|no filter| Results
```

**Pre-filtering** applies the filter before executing vector or full-text search, narrowing the search space. This is critical for performance when the filter is highly selective.

**Post-filtering** applies the filter to the results after vector/FTS search during the refine stage. This is useful when the filter is not selective enough to benefit from an index or when searching for the top-K neighbors that *also* satisfy a predicate.

Sources: [python/python/lancedb/query.py:110-116](), [rust/lancedb/src/query.rs:419-435]()

### Filter Implementation

```mermaid
graph LR
    subgraph "Python (Sync)"
        PyWhere["LanceQueryBuilder.where()"]
        PyFilter["_where: str | Expr"]
        PyCombine["_combine_where"]
    end
    
    subgraph "Python (Async)"
        AsyncOnlyIf["Query.only_if()"]
        AsyncPostfilter["Query.postfilter()"]
    end
    
    subgraph "Rust Core"
        QueryFilter["QueryFilter enum"]
        Sql["QueryFilter::Sql"]
        Datafusion["QueryFilter::Datafusion"]
    end
    
    subgraph "Node.js"
        JsWhere["Query.only_if()"]
    end
    
    PyWhere --> PyCombine
    PyCombine --> PyFilter
    AsyncOnlyIf --> QueryFilter
    JsWhere --> QueryFilter
    QueryFilter --> Sql
    QueryFilter --> Datafusion
```

In the Python sync API, multiple calls to `where()` are combined using a logical `AND` via the `_combine_where` utility [python/python/lancedb/query.py:127-145](). This function handles both raw SQL strings and type-safe `Expr` objects. The Rust implementation uses a `QueryFilter` enum to distinguish between SQL strings and DataFusion expressions.

Sources: [python/python/lancedb/query.py:119-145](), [rust/lancedb/src/query.rs:23-29](), [nodejs/src/query.rs:112-115]()

## Type-Safe Expression Builder

LanceDB provides a fluent API for building expressions in Python and Rust, allowing for type-safe query construction without writing raw SQL strings. This system wraps DataFusion's expression engine.

### Expression API Components

| Function | Description | Source |
|----------|-------------|--------|
| `col(name)` | References a column by name. Preserves case sensitivity. | [rust/lancedb/src/expr.rs:37](), [python/python/lancedb/expr.py:236]() |
| `lit(value)` | Creates a literal value. Supports standard types, binary data, and Decimals. | [rust/lancedb/src/expr.rs:30](), [python/python/lancedb/expr.py:245](), [python/src/expr.rs:161-201]() |
| `func(name, args)` | Calls a built-in scalar function (e.g., `lower`, `btrim`, `concat`). | [rust/lancedb/src/expr.rs:84](), [python/python/lancedb/expr.py:254]() |
| `expr.cast(type)` | Casts an expression to a different Arrow data type. | [rust/lancedb/src/expr.rs:56](), [python/python/lancedb/expr.py:194]() |

### Operator Overloading
The `Expr` class in Python [python/python/lancedb/expr.py:71]() and `DfExpr` in Rust [rust/lancedb/src/expr.rs:42]() support standard operators:
- **Comparison**: `==`, `!=`, `<`, `<=`, `>`, `>=` [python/python/lancedb/expr.py:93-115]()
- **Logical**: `&` (AND), `|` (OR), `~` (NOT) [python/python/lancedb/expr.py:119-137]()
- **Arithmetic**: `+`, `-`, `*`, `/` [python/python/lancedb/expr.py:141-171]()

### SQL Serialization
Expressions are serialized to SQL strings using `expr_to_sql_string` [rust/lancedb/src/expr/sql.rs:31](). This is used to bridge the type-safe API with the underlying SQL engine, particularly for remote queries. Binary literals are correctly serialized using the `X'...'` hex format [rust/lancedb/src/expr/sql.rs:115]().

Sources: [rust/lancedb/src/expr.rs:1-94](), [python/python/lancedb/expr.py:1-260](), [python/src/expr.rs:31-143]()

## Column Selection (Projections)

The `select()` method controls which columns are returned. This is critical for performance as LanceDB uses columnar storage and can avoid reading unnecessary columns.

### Select Variants

The `Select` enum is defined at [rust/lancedb/src/query.rs:40-73]() with four variants:

1. **`Select::All`**: Returns all non-system columns.
2. **`Select::Columns`**: Returns specific columns by name.
3. **`Select::Dynamic`**: Returns computed columns using SQL strings (e.g., `("alias", "col1 + col2")`).
4. **`Select::Expr`**: Returns computed columns using type-safe `datafusion_expr::Expr`.

```rust
// rust/lancedb/src/query.rs:40-73
pub enum Select {
    All,
    Columns(Vec<String>),
    Dynamic(Vec<(String, String)>),
    Expr(Vec<(String, datafusion_expr::Expr)>),
}
```

### Implementation Details

In Python, the `_projection_to_scanner_kwargs` helper [python/python/lancedb/query.py:148-170]() handles the conversion of various input types (lists, dictionaries, or `Expr` mappings) into the format expected by the Lance scanner. Node.js bindings utilize `Select::dynamic` for aliased projections [nodejs/src/query.rs:125-127]().

Sources: [rust/lancedb/src/query.rs:40-73](), [nodejs/src/query.rs:125-132](), [python/python/lancedb/query.py:148-170]()

## Result Formatting and Output

LanceDB queries can be converted to multiple output formats, including specialized handling for blob columns.

### Format Support Table

| Format | Method | Implementation Detail |
|--------|--------|-----------------------|
| **Arrow** | `to_arrow()` | Returns `pa.Table`. [python/python/lancedb/query.py:717]() |
| **Pandas** | `to_pandas()` | Handles `BlobMode` (e.g., "lazy" or "load") for binary data. [python/python/lancedb/query.py:690]() |
| **Polars** | `to_polars()` | Zero-copy conversion via `pl.from_arrow`. [python/python/lancedb/query.py:794]() |
| **Pydantic** | `to_pydantic(Model)` | Validates rows against a `LanceModel`. [python/python/lancedb/query.py:772]() |
| **List** | `to_list()` | Returns a list of dictionaries. [python/python/lancedb/query.py:756]() |

### Limit and Offset
Pagination is handled via `limit()` and `offset()` methods, which map to `LanceDbQuery` fields in the Rust core.
- **Python**: `limit(n)`, `offset(m)` [python/python/lancedb/query.py:840-858]()
- **Node.js**: `limit(n)`, `offset(m)` [nodejs/src/query.rs:135-142]()
- **Rust**: `limit(n)`, `offset(m)` [rust/lancedb/src/query.rs:445-455]()

Sources: [python/python/lancedb/query.py:690-858](), [nodejs/lancedb/query.ts:168-193](), [rust/lancedb/src/query.rs:445-455]()

## Query Analysis

To debug performance or verify index usage, LanceDB provides inspection tools:

1. **`explain_plan(verbose)`**: Returns the logical and physical execution plan from DataFusion [rust/lancedb/src/query.rs:488]().
2. **`analyze_plan()`**: Executes the query and returns the plan with runtime statistics (CPU time, rows processed) [rust/lancedb/src/query.rs:498]().

Sources: [rust/lancedb/src/query.rs:483-504](), [python/python/lancedb/query.py:921-988](), [nodejs/src/query.rs:164-181]()

---

# Page: Indexing System

# Indexing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/lancedb/indices.ts](nodejs/lancedb/indices.ts)
- [nodejs/src/index.rs](nodejs/src/index.rs)
- [python/python/lancedb/index.py](python/python/lancedb/index.py)
- [python/python/lancedb/types.py](python/python/lancedb/types.py)
- [python/python/tests/test_index.py](python/python/tests/test_index.py)
- [python/src/index.rs](python/src/index.rs)
- [rust/lancedb/src/index.rs](rust/lancedb/src/index.rs)
- [rust/lancedb/src/index/vector.rs](rust/lancedb/src/index/vector.rs)
- [rust/lancedb/src/table/create_index.rs](rust/lancedb/src/table/create_index.rs)

</details>



## Purpose and Scope

This document describes the indexing system in LanceDB, including index types, creation mechanisms, configuration, and management. The indexing system provides accelerated data access for vector similarity search, scalar filtering, and full-text search operations.

For information about using indices in queries, see [Query and Search System](#6). For details on specific index types and their parameters, see [Index Types and Architecture](#7.1), [Vector Indexes](#7.2), [Scalar Indexes](#7.3), and [Index Creation and Management](#7.4).

Sources: [rust/lancedb/src/index.rs:1-208]()

---

## Architecture Overview

The indexing system is organized around three primary index categories: **vector indices** for approximate nearest neighbor (ANN) search, **scalar indices** for filtering operations, and **full-text search (FTS) indices** for text queries. All indices are managed through a unified builder pattern and configuration system.

### Index System Components

```mermaid
graph TB
    subgraph "Index API Layer"
        IndexBuilder["IndexBuilder"]
        IndexEnum["Index enum"]
        IndexConfig["IndexConfig"]
    end
    
    subgraph "Vector Index Types"
        IvfFlat["IvfFlatIndexBuilder"]
        IvfPq["IvfPqIndexBuilder"]
        IvfSq["IvfSqIndexBuilder"]
        IvfRq["IvfRqIndexBuilder"]
        IvfHnswPq["IvfHnswPqIndexBuilder"]
        IvfHnswSq["IvfHnswSqIndexBuilder"]
        IvfHnswFlat["IvfHnswFlatIndexBuilder"]
    end
    
    subgraph "Scalar Index Types"
        BTree["BTreeIndexBuilder"]
        Bitmap["BitmapIndexBuilder"]
        LabelList["LabelListIndexBuilder"]
        Fm["FmIndexBuilder"]
    end
    
    subgraph "Text Index Types"
        FTS["FtsIndexBuilder"]
    end
    
    subgraph "Table Interface"
        BaseTable["BaseTable trait"]
        NativeTable["NativeTable"]
        CreateIndex["create_index()"]
    end
    
    IndexEnum --> IvfFlat
    IndexEnum --> IvfPq
    IndexEnum --> IvfSq
    IndexEnum --> IvfRq
    IndexEnum --> IvfHnswPq
    IndexEnum --> IvfHnswSq
    IndexEnum --> IvfHnswFlat
    IndexEnum --> BTree
    IndexEnum --> Bitmap
    IndexEnum --> LabelList
    IndexEnum --> Fm
    IndexEnum --> FTS
    
    IndexBuilder --> IndexEnum
    IndexBuilder --> BaseTable
    BaseTable --> CreateIndex
    NativeTable --"implements"--> BaseTable
    
    CreateIndex -.->|resolves| PreparedIndex["PreparedIndex (Tuple)"]
```

Sources: [rust/lancedb/src/index.rs:27-102](), [rust/lancedb/src/index.rs:187-195](), [rust/lancedb/src/table/create_index.rs:25-32](), [rust/lancedb/src/index/vector.rs:169-230]()

---

## Index Enum and Type System

The `Index` enum in [rust/lancedb/src/index.rs:29-102]() defines all supported index types. This enum wraps the specific builder types for each index variant:

| Index Variant | Builder Type | Use Case |
|--------------|--------------|----------|
| `Auto` | N/A | Automatic index type selection based on data type |
| `BTree` | `BTreeIndexBuilder` | Sorted scalar columns with high cardinality [rust/lancedb/src/index.rs:39]() |
| `Bitmap` | `BitmapIndexBuilder` | Low-cardinality scalar columns [rust/lancedb/src/index.rs:45]() |
| `LabelList` | `LabelListIndexBuilder` | List columns with array containment queries [rust/lancedb/src/index.rs:50]() |
| `Fm` | `FmIndexBuilder` | Substring search on raw bytes [rust/lancedb/src/index.rs:55]() |
| `FTS` | `FtsIndexBuilder` | Full-text search (BM25) on string columns [rust/lancedb/src/index.rs:77]() |
| `IvfFlat` | `IvfFlatIndexBuilder` | Uncompressed vector partitioning [rust/lancedb/src/index.rs:80]() |
| `IvfPq` | `IvfPqIndexBuilder` | Product quantization vector compression [rust/lancedb/src/index.rs:83]() |
| `IvfSq` | `IvfSqIndexBuilder` | Scalar quantization vector compression [rust/lancedb/src/index.rs:86]() |
| `IvfRq` | `IvfRqIndexBuilder` | Residual quantization vector compression [rust/lancedb/src/index.rs:89]() |
| `IvfHnswPq` | `IvfHnswPqIndexBuilder` | HNSW graph with product quantization [rust/lancedb/src/index.rs:93]() |
| `IvfHnswSq` | `IvfHnswSqIndexBuilder` | HNSW graph with scalar quantization [rust/lancedb/src/index.rs:97]() |
| `IvfHnswFlat` | `IvfHnswFlatIndexBuilder`| HNSW graph with raw vectors (high recall) [rust/lancedb/src/index.rs:101]() |

Sources: [rust/lancedb/src/index.rs:29-102]()

---

## IndexBuilder Pattern

The `IndexBuilder` struct in [rust/lancedb/src/index.rs:187-208]() implements a fluent builder pattern for index creation. It accumulates configuration options before executing the operation via the `BaseTable` trait.

```mermaid
graph LR
    User["User Code"] --> CreateIndex["table.create_index(cols, index)"]
    CreateIndex --> IndexBuilder["IndexBuilder::new()"]
    IndexBuilder --> Replace["replace(bool)"]
    Replace --> Name["name(String)"]
    Name --> Train["train(bool)"]
    Train --> Execute["execute()"]
    Execute --> Prepare["NativeTable::prepare_index()"]
    Prepare --> Build["NativeTable::build_index()"]
    Build --> LanceDataset["lance::Dataset::create_index()"]
```

**IndexBuilder Configuration Options:**

- **`columns: Vec<String>`**: The columns to index. Currently, multi-column indices are not supported [rust/lancedb/src/table/create_index.rs:117-121]().
- **`index: Index`**: The index variant and its builder configuration [rust/lancedb/src/index.rs:189]().
- **`replace: bool`**: Whether to replace an existing index (default: `true`) [rust/lancedb/src/index.rs:191]().
- **`train: bool`**: Whether to train with existing data (default: `true`) [rust/lancedb/src/index.rs:193]().
- **`name: Option<String>`**: Custom index name [rust/lancedb/src/index.rs:194]().

Example usage from [rust/lancedb/src/index.rs:119-124]():

```rust
table
    .create_index(&["vector"], Index::IvfPq(IvfPqIndexBuilder::default()))
    .execute()
    .await?;
```

Sources: [rust/lancedb/src/index.rs:187-208](), [rust/lancedb/src/table/create_index.rs:113-150]()

---

## Vector Index Infrastructure

Vector indices use a shared infrastructure of parameters defined in [rust/lancedb/src/index/vector.rs]():

### Distance Type Configuration
All vector indices support distance type configuration (e.g., `L2`, `Cosine`, `Dot`) via shared setters [rust/lancedb/src/index/vector.rs:42-59]().

### IVF Parameters
Indices using Inverted File (IVF) partitioning share common parameters [rust/lancedb/src/index/vector.rs:61-119]():
- **`num_partitions`**: Number of IVF clusters (default: `sqrt(num_rows)`).
- **`sample_rate`**: Training vectors per partition (default: 256).
- **`max_iterations`**: K-means convergence limit (default: 50).

### Quantization and HNSW
- **Quantization**: `PQ` (Product) and `RQ` (Residual) use `num_sub_vectors` and `num_bits` to control compression [rust/lancedb/src/index/vector.rs:121-144]().
- **HNSW**: Configures graph connectivity via `num_edges` (m) and `ef_construction` [rust/lancedb/src/index/vector.rs:146-167]().

Sources: [rust/lancedb/src/index/vector.rs:42-167]()

---

## Language Bindings

### Python Index Bindings
Python exposes index configuration through dataclasses like `BTree`, `IvfPq`, and `FTS` in [python/python/lancedb/index.py:34-210](). The Rust FFI layer in [python/src/index.rs:36-167]() extracts these Python objects and maps them to the core `LanceDbIndex` enum.

### Node.js Index Bindings
Node.js uses TypeScript interfaces (e.g., `IvfPqOptions`) in [nodejs/lancedb/indices.ts:9-113](). The NAPI bridge in [nodejs/src/index.rs:98-273]() provides factory methods that construct the corresponding Rust index builders.

Sources: [python/python/lancedb/index.py:1-210](), [python/src/index.rs:36-167](), [nodejs/lancedb/indices.ts:1-113](), [nodejs/src/index.rs:98-273]()

---

## Index Operations Flow

The internal implementation for `NativeTable` involves a two-step process: `prepare_index` and `build_index`.

```mermaid
sequenceDiagram
    participant User
    participant Table as "NativeTable"
    participant Prep as "prepare_index"
    participant Build as "build_index"
    participant Lance as "lance-index"
    
    User->>Table: create_index().execute()
    Table->>Prep: resolve field & params
    Prep->>Table: PreparedIndex (Column, Params, Type)
    Table->>Build: invoke lance builder
    Build->>Lance: create_index_builder()
    Lance->>Lance: Training & Quantization
    Lance-->>Build: new Dataset version
    Build-->>User: Success
```

Sources: [rust/lancedb/src/table/create_index.rs:113-150](), [python/python/tests/test_index.py:87-118]()

---

# Page: Index Types and Architecture

# Index Types and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/js/classes/Index.md](docs/src/js/classes/Index.md)
- [nodejs/lancedb/indices.ts](nodejs/lancedb/indices.ts)
- [nodejs/src/index.rs](nodejs/src/index.rs)
- [python/python/lancedb/index.py](python/python/lancedb/index.py)
- [python/python/lancedb/types.py](python/python/lancedb/types.py)
- [python/python/tests/test_index.py](python/python/tests/test_index.py)
- [python/src/index.rs](python/src/index.rs)
- [rust/lancedb/src/index.rs](rust/lancedb/src/index.rs)
- [rust/lancedb/src/index/vector.rs](rust/lancedb/src/index/vector.rs)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the indexing system in LanceDB, covering all available index types, their internal architecture, data type compatibility, and when to use each type. LanceDB supports three main categories of indices: **vector indices** for approximate nearest neighbor (ANN) search, **scalar indices** for filtering on non-vector columns, and **full-text search (FTS) indices** for text search with BM25 ranking.

For information about creating and managing indices through the API, see [Index Creation and Management](7.4). For details on how indices are used during query execution, see [Query Execution Pipeline](6.5).

## Index Type Hierarchy

LanceDB's index system is organized into three main categories, each optimized for different data types and query patterns. The core definition resides in the `Index` enum in the Rust core.

### Code Entity Space: Index Enum
The following diagram maps the logical index types to their specific implementation builders in the Rust core.

```mermaid
graph TB
    Index["Index Enum<br/>(rust/lancedb/src/index.rs)"]
    
    Vector["Vector Indices<br/>For ANN Search"]
    Scalar["Scalar Indices<br/>For Filtering"]
    FTS["Full-Text Search<br/>For Text Queries"]
    
    Index --> Vector
    Index --> Scalar
    Index --> FTS
    Index --> Auto["Auto<br/>(Automatic Selection)"]
    
    Vector --> IvfFlat["IvfFlat<br/>(IvfFlatIndexBuilder)"]
    Vector --> IvfPq["IvfPq<br/>(IvfPqIndexBuilder)"]
    Vector --> IvfSq["IvfSq<br/>(IvfSqIndexBuilder)"]
    Vector --> IvfRq["IvfRq<br/>(IvfRqIndexBuilder)"]
    Vector --> IvfHnswPq["IvfHnswPq<br/>(IvfHnswPqIndexBuilder)"]
    Vector --> IvfHnswSq["IvfHnswSq<br/>(IvfHnswSqIndexBuilder)"]
    Vector --> IvfHnswFlat["IvfHnswFlat<br/>(IvfHnswFlatIndexBuilder)"]
    
    Scalar --> BTree["BTree<br/>(BTreeIndexBuilder)"]
    Scalar --> Bitmap["Bitmap<br/>(BitmapIndexBuilder)"]
    Scalar --> LabelList["LabelList<br/>(LabelListIndexBuilder)"]
    Scalar --> Fm["FM-Index<br/>(FmIndexBuilder)"]
    
    FTS --> FtsIndex["FTS<br/>(FtsIndexBuilder)"]
```

**Sources:** [rust/lancedb/src/index.rs:27-102](), [rust/lancedb/src/index/scalar.rs:30-52]()

## Index Type Enumeration and Builders

The core index type system is defined in the Rust codebase, with each index type having a corresponding builder that allows for fine-tuned configuration.

| Index Category | Enum Variant | Builder Class | Key Parameters |
|:---|:---|:---|:---|
| **Vector** | `IvfFlat` | `IvfFlatIndexBuilder` | `distance_type`, `num_partitions`, `sample_rate` |
| **Vector** | `IvfPq` | `IvfPqIndexBuilder` | `num_sub_vectors`, `num_bits` |
| **Vector** | `IvfSq` | `IvfSqIndexBuilder` | `distance_type`, `num_partitions` |
| **Vector** | `IvfRq` | `IvfRqIndexBuilder` | `num_bits` (Residual Quantization) |
| **Vector** | `IvfHnswPq` | `IvfHnswPqIndexBuilder` | `m` (edges), `ef_construction` |
| **Vector** | `IvfHnswSq` | `IvfHnswSqIndexBuilder` | `m`, `ef_construction`, `sample_rate` |
| **Vector** | `IvfHnswFlat` | `IvfHnswFlatIndexBuilder` | `m`, `ef_construction` (Raw vectors) |
| **Scalar** | `BTree` | `BTreeIndexBuilder` | None (Fixed block size 4096) |
| **Scalar** | `Bitmap` | `BitmapIndexBuilder` | None |
| **Scalar** | `LabelList` | `LabelListIndexBuilder` | None |
| **Scalar** | `Fm` | `FmIndexBuilder` | None (Substring search) |
| **FTS** | `FTS` | `FtsIndexBuilder` | `tokenizer`, `language`, `block_size` |

**Sources:** [rust/lancedb/src/index.rs:27-102](), [rust/lancedb/src/index/vector.rs:169-452](), [rust/lancedb/src/index/scalar.rs:30-52]()

## Vector Index Architecture

Vector indices in LanceDB are designed for approximate nearest neighbor (ANN) search. They primarily use an IVF (Inverted File Index) partitioning strategy combined with various quantization methods.

### IVF Partitioning Strategy

The IVF strategy divides the vector space into Voronoi cells based on centroids calculated via k-means.

```mermaid
graph TB
    subgraph "IVF Partitioning (rust/lancedb/src/index/vector.rs)"
        Vectors["Vector Dataset"]
        Training["K-means Training<br/>(sample_rate * num_partitions)"]
        Centroids["IVF Centroids"]
        
        Vectors --> Training
        Training --> Centroids
    end
    
    subgraph "Search Path"
        QueryVec["Query Vector"]
        CompCentroids["Compare to Centroids"]
        SelectParts["Select Top-k Partitions<br/>(nprobe)"]
        SearchWithin["Search Within Partitions"]
        
        QueryVec --> CompCentroids
        CompCentroids --> SelectParts
        SelectParts --> SearchWithin
    end
```

**Key IVF Parameters (Implemented via macros):**
- `num_partitions`: Number of clusters. Defaults to square root of row count [rust/lancedb/src/index/vector.rs:63-74]().
- `sample_rate`: Multiplier for training vectors per partition. Default is 256 [rust/lancedb/src/index/vector.rs:76-92]().
- `max_iterations`: K-means convergence limit. Default is 50 [rust/lancedb/src/index/vector.rs:94-108]().
- `target_partition_size`: Controls tradeoff between performance and accuracy [rust/lancedb/src/index/vector.rs:110-117]().

### Quantization Methods

1.  **Product Quantization (PQ):** Splits vectors into `num_sub_vectors` and quantizes each to `num_bits` (typically 8) [rust/lancedb/src/index/vector.rs:121-143]().
2.  **Scalar Quantization (SQ):** Quantizes each dimension to a lower-precision integer (8-bit) [rust/lancedb/src/index/vector.rs:213-220]().
3.  **Residual Quantization (RQ):** Used in `IvfRq`, it iteratively quantizes the residual error of the previous step [rust/lancedb/src/index/vector.rs:250-257]().

### HNSW Graph Architecture

HNSW indices (e.g., `IvfHnswPq`) build a multi-layered graph to navigate the vector space efficiently.

**Key HNSW Parameters:**
- `m` (`num_edges`): Max neighbors per node. Default 20 [rust/lancedb/src/index/vector.rs:148-155]().
- `ef_construction`: Size of the dynamic candidate list during construction. Default 300 [rust/lancedb/src/index/vector.rs:157-166]().

**Sources:** [rust/lancedb/src/index/vector.rs:61-167](), [python/python/lancedb/index.py:191-280]()

## Scalar Index Architecture

Scalar indices accelerate filtering operations. They are currently supported on numeric, string, boolean, and temporal columns.

### BTree Index
A `BTree` index stores a sorted copy of the column. It uses a header entry for each block of 4096 rows to determine which blocks to read from disk [python/python/lancedb/index.py:38-46](). It is the default index for scalar columns [rust/lancedb/src/index.rs:38]().

### Bitmap Index
The `Bitmap` index stores a bitmap for each distinct value. It is optimized for low-cardinality columns (less than a few hundred unique values) [rust/lancedb/src/index.rs:41-45]().

### LabelList Index
Specialized for `List<T>` columns to support `array_contains_all` and `array_contains_any` queries using underlying bitmaps [rust/lancedb/src/index.rs:47-50]().

### FM-Index
Accelerates substring search (`contains(col, 'needle')`) by matching arbitrary substrings of raw bytes [rust/lancedb/src/index.rs:52-55]().

**Sources:** [rust/lancedb/src/index.rs:31-55](), [python/python/lancedb/index.py:35-107]()

## Full-Text Search (FTS) Index

The FTS index uses an inverted index based on the Tantivy engine. It supports BM25 ranking and complex text analysis.

### FTS Configuration (FtsIndexBuilder)
| Attribute | Description | Default |
|:---|:---|:---|
| `with_position` | Stores token positions for phrase queries | `false` |
| `base_tokenizer` | "simple", "raw", "whitespace", "ngram", "icu" | "simple" |
| `language` | Language for stemming/stop words | "English" |
| `stem` | Reduces words to root form | `true` |
| `remove_stop_words` | Filters common words | `true` |
| `block_size` | Posting block size (128 or 256 for FTS V3) | 128 |

**Sources:** [python/python/lancedb/index.py:111-188](), [rust/lancedb/src/index.rs:57-77]()

## Index Management and Statistics

Indices are managed through the `IndexBuilder` in the Rust core, which coordinates the creation process with the underlying table [rust/lancedb/src/index.rs:187-208]().

### Index Statistics
The `IndexStatistics` class provides insight into index health and coverage.

```mermaid
graph LR
    subgraph "IndexStatistics (python/python/lancedb/table.py)"
        Stats["IndexStatistics Object"]
        Stats --> Type["index_type: str"]
        Stats --> Rows["num_indexed_rows: int"]
        Stats --> Unindexed["num_unindexed_rows: int"]
    end
```

**Sources:** [python/python/tests/test_index.py:29-30](), [python/python/tests/test_index.py:131-138]()

## Cross-Language Architecture

The indexing system bridges the Rust core to Python and Node.js through specialized FFI layers that translate language-specific configuration objects into the Rust `Index` enum.

### Python FFI Mapping
In Python, index configurations are defined as dataclasses (e.g., `IvfPq`) which are extracted into Rust builders in the `_lancedb` extension using `extract_index_params`.

```mermaid
graph LR
    subgraph "Python (python/python/lancedb/index.py)"
        PyIvfPq["@dataclass IvfPq"]
        PyBTree["@dataclass BTree"]
    end
    
    subgraph "Rust FFI (python/src/index.rs)"
        Extract["extract_index_params()"]
        MapPq["Map to LanceDbIndex::IvfPq"]
        MapBTree["Map to LanceDbIndex::BTree"]
    end
    
    PyIvfPq --> Extract
    PyBTree --> Extract
    Extract --> MapPq
    Extract --> MapBTree
```

**Sources:** [python/python/lancedb/index.py:34-254](), [python/src/index.rs:36-180]()

### Node.js FFI Mapping
In Node.js, indices are created via static factory methods on the `Index` class which wrap the Rust `LanceDbIndex`.

```mermaid
graph LR
    subgraph "TypeScript (nodejs/lancedb/indices.ts)"
        TsIvfPq["IvfPqOptions"]
        TsFts["FtsOptions"]
    end
    
    subgraph "Rust FFI (nodejs/src/index.rs)"
        NapiIvfPq["Index::ivf_pq()"]
        NapiFts["Index::fts()"]
    end
    
    TsIvfPq --> NapiIvfPq
    TsFts --> NapiFts
```

**Sources:** [nodejs/lancedb/indices.ts:9-113](), [nodejs/src/index.rs:98-250]()

---

# Page: Vector Indexes

# Vector Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/lancedb/indices.ts](nodejs/lancedb/indices.ts)
- [nodejs/src/index.rs](nodejs/src/index.rs)
- [python/python/lancedb/index.py](python/python/lancedb/index.py)
- [python/python/lancedb/types.py](python/python/lancedb/types.py)
- [python/python/tests/test_index.py](python/python/tests/test_index.py)
- [python/src/index.rs](python/src/index.rs)
- [rust/lancedb/src/index.rs](rust/lancedb/src/index.rs)
- [rust/lancedb/src/index/scalar.rs](rust/lancedb/src/index/scalar.rs)
- [rust/lancedb/src/index/vector.rs](rust/lancedb/src/index/vector.rs)

</details>



## Purpose and Scope

This document describes vector indexes in LanceDB, which are approximate nearest neighbor (ANN) indices used to accelerate similarity search queries on vector embeddings. Vector indexes enable efficient querying of high-dimensional vector data by trading a small amount of accuracy for significant speed improvements.

For scalar indexes (BTree, Bitmap, LabelList, FM), see [Scalar Indexes](7.3). For general index management operations, see [Index Creation and Management](7.4). For using vector indexes in queries, see [Vector Search](6.2).

Sources: [rust/lancedb/src/index/vector.rs:1-10]()

## Overview

Vector indexes in LanceDB are **approximate indices** that organize vector embeddings to enable fast similarity search. Without an index, finding the nearest neighbors to a query vector requires computing the distance to every vector in the table (a full scan). Vector indexes precompute data structures that allow the search to examine only a subset of vectors while still returning highly accurate results.

All vector indexes in LanceDB are only supported on **fixed-size-list (tensor) columns of floating point values** [rust/lancedb/src/index/vector.rs:7-8](). The indexes use various techniques including partitioning (IVF), compression (quantization), and graph-based navigation (HNSW) to achieve performance gains.

Sources: [rust/lancedb/src/index/vector.rs:4-10]()

## Index Type Taxonomy

LanceDB supports several vector index types, each with different trade-offs between accuracy, speed, memory usage, and build time:

```mermaid
graph TB
    ["VectorIndexTypes"] --> ["IVFBased"]
    ["VectorIndexTypes"] --> ["HNSWBased"]
    
    ["IVFBased"] --> ["IvfFlat"]
    ["IVFBased"] --> ["IvfPq"]
    ["IVFBased"] --> ["IvfSq"]
    ["IVFBased"] --> ["IvfRq"]
    
    ["HNSWBased"] --> ["HnswPq"]
    ["HNSWBased"] --> ["HnswSq"]
    ["HNSWBased"] --> ["HnswFlat"]

    subgraph "Inverted File (IVF)"
        ["IvfFlat"]
        ["IvfPq"]
        ["IvfSq"]
        ["IvfRq"]
    end

    subgraph "Graph Based (HNSW)"
        ["HnswPq"]
        ["HnswSq"]
        ["HnswFlat"]
    end
```

**Index Type Selection Guide**

| Index Type | Compression | Speed | Accuracy | Memory Usage | Best For |
|------------|-------------|-------|----------|--------------|----------|
| `IVF_FLAT` | None | Fast | High | High | Small to medium datasets where memory is available |
| `IVF_PQ` | High (PQ) | Very Fast | Medium | Low | Large datasets, memory-constrained environments |
| `IVF_SQ` | Medium (SQ) | Fast | Good | Medium | Balance between IVF_FLAT and IVF_PQ |
| `IVF_RQ` | Very High (RQ) | Very Fast | Medium | Very Low | Extreme memory constraints |
| `IVF_HNSW_PQ` | High (PQ) | Fastest | High | Medium | High-throughput search, larger datasets |
| `IVF_HNSW_SQ` | Medium (SQ) | Fastest | High | Medium-High | High-throughput search with good accuracy |
| `IVF_HNSW_FLAT`| None | Fastest | Highest | Highest | Maximum recall for graph-based search |

Sources: [rust/lancedb/src/index.rs:79-102](), [python/python/lancedb/index.py:191-768]()

## Index Types

### IVF_FLAT

`IVF_FLAT` stores **raw, uncompressed vectors** organized into partitions. Each partition has a centroid (the average vector of all vectors in that partition). During search, the query vector is compared to centroids to find the closest partitions, then the raw vectors within those partitions are searched.

**Key Characteristics:**
- No compression, highest accuracy.
- Moderate memory usage (stores all vectors).
- Good for datasets up to millions of vectors.

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `distance_type` | `DistanceType` | `L2` | Distance metric: `L2`, `Cosine`, or `Dot` |
| `num_partitions` | `Option<u32>` | `sqrt(num_rows)` | Number of IVF partitions |
| `max_iterations` | `u32` | `50` | Max iterations for kmeans training |
| `sample_rate` | `u32` | `256` | Vectors per partition to sample during training |

**Implementation Classes:**
- Rust: `IvfFlatIndexBuilder` [rust/lancedb/src/index/vector.rs:169-210]()
- Python: `IvfFlat` [python/python/lancedb/index.py:446-543]()
- Node.js: `Index.ivfFlat()` [nodejs/src/index.rs:164-187]()

Sources: [rust/lancedb/src/index/vector.rs:169-210](), [python/python/lancedb/index.py:446-543](), [nodejs/src/index.rs:164-187]()

### IVF_PQ

`IVF_PQ` combines IVF partitioning with **Product Quantization (PQ)** compression. Each vector is divided into sub-vectors, and each sub-vector is quantized to a small number of bits (typically 4 or 8). This dramatically reduces memory usage while maintaining good search quality.

**Key Characteristics:**
- High compression ratio (8x-32x).
- Very fast search due to reduced memory bandwidth.
- Requires training on representative data.

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `distance_type` | `DistanceType` | `L2` | Distance metric: `L2`, `Cosine`, or `Dot` |
| `num_partitions` | `Option<u32>` | `sqrt(num_rows)` | Number of IVF partitions |
| `num_sub_vectors` | `Option<u32>` | `dim/16` or `dim/8` | Number of PQ sub-vectors |
| `num_bits` | `u32` | `8` | Bits per sub-vector (4 or 8) |
| `max_iterations` | `u32` | `50` | Max iterations for kmeans training |
| `sample_rate` | `u32` | `256` | Vectors per partition to sample during training |

**Sub-vector Selection:** The default `num_sub_vectors` value is chosen to enable SIMD optimizations. If dimension is divisible by 16, use `dim/16`. If divisible by 8, use `dim/8`. Otherwise, use 1 (which has poor performance). [rust/lancedb/src/index/vector.rs:125-134]()

**Implementation Classes:**
- Rust: `IvfPqIndexBuilder` [rust/lancedb/src/index/vector.rs:244-297]()
- Python: `IvfPq` [python/python/lancedb/index.py:576-703]()
- Node.js: `Index.ivfPq()` [nodejs/src/index.rs:100-131]()

Sources: [rust/lancedb/src/index/vector.rs:244-297](), [python/python/lancedb/index.py:576-703](), [nodejs/lancedb/indices.ts:9-113]()

### IVF_SQ

`IVF_SQ` uses **Scalar Quantization (SQ)** to compress vectors. Each vector component is mapped to an 8-bit integer, providing approximately 4x compression for float32 vectors.

**Key Characteristics:**
- 4x compression for float32 vectors.
- Faster to train than IVF_PQ.
- Good accuracy, better than PQ in some cases.

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `distance_type` | `DistanceType` | `L2` | Distance metric: `L2`, `Cosine`, or `Dot` |
| `num_partitions` | `Option<u32>` | `sqrt(num_rows)` | Number of IVF partitions |
| `max_iterations` | `u32` | `50` | Max iterations for kmeans training |
| `sample_rate` | `u32` | `256` | Vectors per partition to sample during training |

**Implementation Classes:**
- Rust: `IvfSqIndexBuilder` [rust/lancedb/src/index/vector.rs:212-242]()
- Python: `IvfSq` [python/python/lancedb/index.py:546-573]()

Sources: [rust/lancedb/src/index/vector.rs:212-242](), [python/python/lancedb/index.py:546-573]()

### IVF_RQ

`IVF_RQ` uses **Residual Quantization**, which quantizes the residual vectors across multiple stages.

**Key Characteristics:**
- High accuracy at high compression ratios.
- Very low memory usage.
- Good for memory-constrained environments.

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `distance_type` | `DistanceType` | `L2` | Distance metric: `L2`, `Cosine`, or `Dot` |
| `num_partitions` | `Option<u32>` | `sqrt(num_rows)` | Number of IVF partitions |
| `num_bits` | `u32` | `8` | Bits per dimension |
| `max_iterations` | `u32` | `50` | Max iterations for kmeans training |
| `sample_rate` | `u32` | `256` | Vectors per partition to sample during training |

**Implementation Classes:**
- Rust: `IvfRqIndexBuilder` [rust/lancedb/src/index/vector.rs:314-358]()
- Python: `IvfRq` [python/python/lancedb/index.py:705-756]()
- Node.js: `Index.ivfRq()` [nodejs/src/index.rs:134-161]()

Sources: [rust/lancedb/src/index/vector.rs:314-358](), [python/python/lancedb/index.py:705-756](), [nodejs/lancedb/indices.ts:115-184]()

### IVF_HNSW_PQ (HNSW-PQ)

`IVF_HNSW_PQ` combines IVF partitioning with **Hierarchical Navigable Small World (HNSW)** graphs and Product Quantization. Each partition contains an HNSW graph instead of a simple list, enabling very fast graph-based navigation.

**Key Characteristics:**
- Highest search performance.
- Good accuracy even with compression.
- Recommended for large datasets with high query throughput.

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `distance_type` | `DistanceType` | `L2` | Distance metric: `L2`, `Cosine`, or `Dot` |
| `num_partitions` | `Option<u32>` | `1` (recommended) | Number of IVF partitions |
| `num_sub_vectors` | `Option<u32>` | `dim/16` or `dim/8` | Number of PQ sub-vectors |
| `m` | `u32` | `20` | Number of neighbors per vector in HNSW graph |
| `ef_construction` | `u32` | `300` | Candidates evaluated during graph construction |

**Implementation Classes:**
- Rust: `IvfHnswPqIndexBuilder` [rust/lancedb/src/index/vector.rs:360-407]()
- Python: `HnswPq` [python/python/lancedb/index.py:191-317]()
- Node.js: `Index.hnswPq()` [nodejs/src/index.rs:247-282]()

Sources: [rust/lancedb/src/index/vector.rs:360-407](), [python/python/lancedb/index.py:191-317](), [nodejs/lancedb/indices.ts:189-300]()

### IVF_HNSW_SQ (HNSW-SQ)

`IVF_HNSW_SQ` combines IVF, HNSW graphs, and Scalar Quantization. Similar to HNSW-PQ but uses scalar quantization for compression.

**Key Characteristics:**
- Very fast search performance.
- Good accuracy with simpler compression than PQ.
- Faster to build than HNSW-PQ.

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `distance_type` | `DistanceType` | `L2` | Distance metric: `L2`, `Cosine`, or `Dot` |
| `num_partitions` | `Option<u32>` | `1` (recommended) | Number of IVF partitions |
| `m` | `u32` | `20` | Number of neighbors per vector in HNSW graph |
| `ef_construction` | `u32` | `300` | Candidates evaluated during graph construction |

**Implementation Classes:**
- Rust: `IvfHnswSqIndexBuilder` [rust/lancedb/src/index/vector.rs:409-452]()
- Python: `HnswSq` [python/python/lancedb/index.py:319-422]()
- Node.js: `Index.hnswSq()` [nodejs/src/index.rs:285-316]()

Sources: [rust/lancedb/src/index/vector.rs:409-452](), [python/python/lancedb/index.py:319-422](), [nodejs/lancedb/indices.ts:305-399]()

### IVF_HNSW_FLAT (HNSW-FLAT)

`IVF_HNSW_FLAT` stores raw vectors within HNSW graphs. It provides the highest recall at the cost of more memory and disk space compared to PQ/SQ variants.

**Implementation Classes:**
- Rust: `IvfHnswFlatIndexBuilder` [rust/lancedb/src/index/vector.rs:454-497]()
- Python: `HnswFlat` [python/python/lancedb/index.py:425-443]()
- Node.js: `Index.hnswFlat()` [nodejs/src/index.rs:319-347]()

Sources: [rust/lancedb/src/index.rs:99-101](), [python/python/lancedb/index.py:425-443]()

## Configuration Parameters

### Distance Types

All vector indexes must be trained and searched with the same distance metric. The available distance types are defined in `DistanceType`:

| Distance Type | Description |
|---------------|-------------|
| `L2` | Euclidean distance. Accounts for both magnitude and direction. |
| `Cosine` | Cosine distance. Calculated from the angle between vectors. |
| `Dot` | Dot product. Equivalent to cosine for normalized vectors. |

**Important:** The distance type used to **train** an index MUST match the distance type used to **search** the index. Failure to do so will yield inaccurate results [rust/lancedb/src/index/vector.rs:52-53]().

Sources: [rust/lancedb/src/index/vector.rs:42-59](), [python/python/lancedb/types.py:23-24]()

### IVF Parameters

All IVF-based indices share common training parameters:

```mermaid
graph TB
    ["IVFParameters"] --> ["num_partitions"]
    ["IVFParameters"] --> ["sample_rate"]
    ["IVFParameters"] --> ["max_iterations"]
    ["IVFParameters"] --> ["target_partition_size"]
    
    ["num_partitions"] --> ["Effect1"]
    ["Effect1"] -- "Too large" --> ["SlowPartitionSelection"]
    ["Effect1"] -- "Too small" --> ["SlowInPartitionSearch"]
    
    ["sample_rate"] --> ["Effect2"]
    ["Effect2"] -- "TrainingVectors" --> ["sample_rate_x_num_partitions"]
```

**Implementation:** These parameters are set using macros defined in [rust/lancedb/src/index/vector.rs:61-119]().

Sources: [rust/lancedb/src/index/vector.rs:61-119](), [python/python/lancedb/index.py:466-501]()

## Creating Vector Indexes

### Index Creation Flow

```mermaid
graph TB
    ["UserCode"] -- "create_index()" --> ["TableAPI"]
    ["TableAPI"] --> ["IndexBuilder"]
    ["IndexBuilder"] -- "config" --> ["IndexEnum"]
    
    subgraph "RustCore"
        ["IndexEnum"] -- "IvfPqIndexBuilder" --> ["LanceDataset"]
        ["IndexBuilder"] -- "execute()" --> ["BaseTable"]
    end
```

### IndexBuilder Pattern

The `IndexBuilder` struct provides a builder pattern for configuring and creating indexes:

**Core Methods:**
- `replace(bool)`: Whether to replace existing index (default: `true`) [rust/lancedb/src/index.rs:210-213]().
- `name(String)`: Custom index name [rust/lancedb/src/index.rs:236-239]().
- `train(bool)`: Whether to train with existing data (default: `true`) [rust/lancedb/src/index.rs:242-245]().
- `execute()`: Create the index.

Sources: [rust/lancedb/src/index.rs:187-276]()

### Language Examples

#### Python Example

```python
from lancedb.index import IvfPq

# Create IVF-PQ index
await table.create_index(
    "vector",
    config=IvfPq(
        distance_type="cosine",
        num_partitions=256,
        num_sub_vectors=32
    )
)
```

**Python FFI Layer:** `extract_index_params` in [python/src/index.rs:36-167]() converts Python configuration objects to Rust `LanceDbIndex` variants.

#### Node.js Example

```typescript
import { Index } from "@lancedb/lancedb";

// Create IVF-PQ index
await table.createIndex("vector", {
  config: Index.ivfPq({
    distanceType: "cosine",
    numPartitions: 256,
    numSubVectors: 32
  })
});
```

**Node.js FFI Layer:** `Index` factory methods in [nodejs/src/index.rs:98-131]() implement NAPI bindings for index creation.

## Code Entity Mapping

### Core Rust Types

```mermaid
graph TB
    subgraph "IndexTypeSystem"
        ["IndexEnum"] -- "rust/lancedb/src/index.rs:29-102" --> ["IvfFlat"]
        ["IndexEnum"] --> ["IvfPq"]
        ["IndexEnum"] --> ["IvfSq"]
        ["IndexEnum"] --> ["IvfRq"]
        ["IndexEnum"] --> ["IvfHnswPq"]
        ["IndexEnum"] --> ["IvfHnswSq"]
        ["IndexEnum"] --> ["IvfHnswFlat"]
    end
    
    subgraph "Builders"
        ["IvfPqIndexBuilder"] -- "rust/lancedb/src/index/vector.rs:244" --> ["PQLogic"]
        ["IvfHnswPqIndexBuilder"] -- "rust/lancedb/src/index/vector.rs:360" --> ["HNSWLogic"]
    end
```

Sources: [rust/lancedb/src/index.rs:29-102](), [rust/lancedb/src/index/vector.rs:14-497]()

### Language Bindings

```mermaid
graph LR
    subgraph "Python"
        ["lancedb.index"] -- "python/python/lancedb/index.py" --> ["extract_index_params"]
        ["extract_index_params"] -- "python/src/index.rs" --> ["RustIndexEnum"]
    end
    
    subgraph "NodeJS"
        ["indices.ts"] -- "nodejs/lancedb/indices.ts" --> ["IndexFactory"]
        ["IndexFactory"] -- "nodejs/src/index.rs" --> ["RustIndexEnum"]
    end
```

Sources: [python/src/index.rs:36-167](), [nodejs/src/index.rs:98-347]()

---

# Page: Scalar Indexes

# Scalar Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/lancedb/indices.ts](nodejs/lancedb/indices.ts)
- [nodejs/src/index.rs](nodejs/src/index.rs)
- [python/python/lancedb/index.py](python/python/lancedb/index.py)
- [python/python/lancedb/types.py](python/python/lancedb/types.py)
- [python/python/tests/test_index.py](python/python/tests/test_index.py)
- [python/src/index.rs](python/src/index.rs)
- [rust/lancedb/src/index.rs](rust/lancedb/src/index.rs)
- [rust/lancedb/src/index/scalar.rs](rust/lancedb/src/index/scalar.rs)
- [rust/lancedb/src/index/vector.rs](rust/lancedb/src/index/vector.rs)

</details>



## Purpose and Scope

This page documents scalar indexes in LanceDB, which are indexes designed to accelerate filtering and equality queries on non-vector columns. Scalar indexes complement vector search by enabling efficient `WHERE` clause evaluation and range queries on metadata columns.

For vector similarity search indexes, see [Vector Indexes](7.2). For full-text search capabilities, see [Full-Text Search](6.3). For information on creating and managing indexes, see [Index Creation and Management](7.4).

## Overview

Scalar indexes in LanceDB accelerate queries on scalar columns (non-vector data) such as integers, strings, timestamps, and boolean values. Unlike vector indexes that enable approximate nearest neighbor search, scalar indexes support exact filtering operations including equality tests, range queries, and set membership checks.

LanceDB provides several types of scalar indexes, each optimized for different data characteristics:

| Index Type | Best For | Query Operations | Cardinality |
|------------|----------|------------------|-------------|
| **BTree** | High-cardinality columns with distinct values | `=`, `>`, `>=`, `<`, `<=`, range queries | High (thousands to millions of unique values) |
| **Bitmap** | Low-cardinality columns | `=`, `IN`, `BETWEEN`, `IS NULL`, `<`, `>` | Low (< few hundred unique values) |
| **LabelList** | List columns with set operations | `array_contains_all`, `array_contains_any` | Variable (uses underlying bitmap) |
| **Fm** | String/Binary columns | Substring search (`contains(col, 'needle')`) | N/A (matches raw bytes) |
| **FTS** | Text columns | Full-text search (BM25 ranking) | N/A (tokenized) |

Sources: [rust/lancedb/src/index.rs:27-77](), [python/python/lancedb/index.py:34-188](), [rust/lancedb/src/index/scalar.rs:4-61]()

## Index Types and Architecture

### Index Type Hierarchy

```mermaid
graph TB
    Index["Index enum<br/>(rust/lancedb/src/index.rs:29)"]
    
    subgraph "Scalar Indexes"
        BTree["BTree(BTreeIndexBuilder)"]
        Bitmap["Bitmap(BitmapIndexBuilder)"]
        LabelList["LabelList(LabelListIndexBuilder)"]
        Fm["Fm(FmIndexBuilder)"]
        FTS["FTS(FtsIndexBuilder)"]
    end
    
    subgraph "Vector Indexes"
        IvfPq["IvfPq(IvfPqIndexBuilder)"]
        IvfSq["IvfSq(IvfSqIndexBuilder)"]
        Hnsw["IvfHnswPq / IvfHnswSq / IvfHnswFlat"]
    end
    
    Index --> BTree
    Index --> Bitmap
    Index --> LabelList
    Index --> Fm
    Index --> FTS
    Index --> IvfPq
    Index --> IvfSq
    Index --> Hnsw
    
    BTree --> BTBuilder["BTreeIndexBuilder<br/>(rust/lancedb/src/index/scalar.rs:31)"]
    Bitmap --> BMBuilder["BitmapIndexBuilder<br/>(rust/lancedb/src/index/scalar.rs:43)"]
    LabelList --> LLBuilder["LabelListIndexBuilder<br/>(rust/lancedb/src/index/scalar.rs:52)"]
    Fm --> FmBuilder["FmIndexBuilder<br/>(rust/lancedb/src/index/scalar.rs:61)"]
    
    IndexBuilder["IndexBuilder<br/>(rust/lancedb/src/index.rs:187)<br/>Common Options:<br/>- name<br/>- replace<br/>- train<br/>- wait_timeout"]
    
    IndexBuilder -.creates.-> Index
```

Sources: [rust/lancedb/src/index.rs:27-102](), [rust/lancedb/src/index.rs:187-208](), [rust/lancedb/src/index/scalar.rs:30-61]()

### BTree Index

A **BTree** index stores a sorted copy of the column data with a header structure that enables binary search. The index is organized into fixed-size blocks (currently 4096 rows per block), with each block having a header entry stored in a separate cacheable B-tree structure.

**Architecture:**
- Stores `sizeof(Scalar) * 256Ki` bytes of memory for a table with 1 billion rows.
- Requires reading approximately `sizeof(Scalar) * 4096` bytes to locate matching row IDs.
- Header entries enable quick block identification without reading all data.

**Use Cases:**
- Numeric columns (integers, floats).
- Temporal data (timestamps, dates, times).
- String columns and fixed-size binary data.
- High-selectivity queries (returning small percentage of rows).

**Supported Operations:**
- Equality: `column = value`.
- Inequality: `column > value`, `column >= value`, `column < value`, `column <= value`.
- Range queries: `column BETWEEN value1 AND value2`.

Sources: [rust/lancedb/src/index.rs:31-39](), [python/python/lancedb/index.py:34-55](), [rust/lancedb/src/index/scalar.rs:13-31]()

### Bitmap Index

A **Bitmap** index stores one bitmap per distinct value in the column, with each bit representing whether that row contains the value. This is extremely efficient for low-cardinality columns where the number of unique values is small.

**Storage Characteristics:**
- For 1 billion rows with 128 distinct values: `128 / 8 * 1Bi = 16GB` on disk.
- Becomes inefficient when cardinality exceeds a few hundred unique values.

**Use Cases:**
- Status flags, category columns, and boolean columns.
- Enum-like columns with limited distinct values.
- Columns used in `IN` clauses frequently.

**Supported Operations:**
- Equality: `column = value`.
- Set membership: `column IN (value1, value2, ...)`.
- Range operations: `column BETWEEN value1 AND value2`.
- Null checks: `column IS NULL`.
- Inequality: `<`, `<=`, `>`, `>=`.

Sources: [rust/lancedb/src/index.rs:41-45](), [python/python/lancedb/index.py:60-79](), [rust/lancedb/src/index/scalar.rs:35-43]()

### LabelList Index

A **LabelList** index is designed specifically for `List<T>` columns where each row contains a list of values (e.g., tags, categories, keywords). It uses an underlying bitmap index to efficiently evaluate set containment operations.

**Architecture:**
- Built on top of bitmap index infrastructure.
- Each unique value in any list gets its own bitmap.
- Enables fast intersection (`contains_all`) and union (`contains_any`) operations.

**Use Cases:**
- Tag columns (e.g., `["tag1", "tag2"]`).
- Multi-category classification.
- Any column where rows contain arrays of values.

**Supported Operations:**
- `array_contains_all(column, [value1, value2])`: Row contains all specified values.
- `array_contains_any(column, [value1, value2])`: Row contains at least one specified value.

Sources: [rust/lancedb/src/index.rs:47-50](), [python/python/lancedb/index.py:82-92](), [rust/lancedb/src/index/scalar.rs:45-52]()

### FM-Index

An **FM-Index** (Ferragina–Manzini) is a compressed suffix array-based index for string or binary columns. Unlike the tokenized FTS index, it matches arbitrary substrings of the raw bytes.

**Architecture:**
- Operates on raw bytes without tokenization.
- Highly efficient for "needle in haystack" substring searches.

**Use Cases:**
- URL paths, file system paths, or raw binary content.
- Searching for substrings that are not space-separated (e.g., code snippets).

**Supported Operations:**
- Substring match: `contains(column, 'needle')`.

Sources: [rust/lancedb/src/index.rs:52-55](), [python/python/lancedb/index.py:97-107](), [rust/lancedb/src/index/scalar.rs:54-61]()

## Supported Data Types

### Data Type Compatibility Matrix

```mermaid
graph LR
    subgraph "BTree Index"
        BTreeTypes["Supported Types"]
        BTreeInt["Integer Types:<br/>Int8-64, UInt8-64"]
        BTreeFloat["Float Types:<br/>Float32, Float64"]
        BTreeTemporal["Temporal Types:<br/>Date32, Date64<br/>Time32, Time64<br/>Timestamp"]
        BTreeOther["Other Types:<br/>Boolean<br/>Utf8<br/>FixedSizeBinary"]
        
        BTreeTypes --> BTreeInt
        BTreeTypes --> BTreeFloat
        BTreeTypes --> BTreeTemporal
        BTreeTypes --> BTreeOther
    end
    
    subgraph "Bitmap Index"
        BitmapTypes["Supported Types"]
        BitmapInt2["Integer Types:<br/>Int8-64, UInt8-64"]
        BitmapStr["String Types:<br/>Utf8, LargeUtf8"]
        BitmapBin["Binary Types:<br/>Binary, LargeBinary"]
        BitmapBool["Boolean"]
        
        BitmapTypes --> BitmapInt2
        BitmapTypes --> BitmapStr
        BitmapTypes --> BitmapBin
        BitmapTypes --> BitmapBool
    end
    
    subgraph "LabelList Index"
        LabelListTypes["List<T> where T is:<br/>Bitmap-supported type"]
        LabelListTypes --> LLExample["Examples:<br/>List<Utf8><br/>List<Int32><br/>FixedSizeList<Utf8>"]
    end
```

Sources: [rust/lancedb/src/index/scalar.rs:7-11](), [python/python/lancedb/index.py:48-50](), [python/python/lancedb/index.py:65-67]()

## Creating Scalar Indexes

### Index Creation Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Table as "BaseTable (rust/lancedb/src/table.rs)"
    participant Builder as "IndexBuilder (rust/lancedb/src/index.rs)"
    participant Index as "Index enum (rust/lancedb/src/index.rs)"
    participant Lance as "Lance Dataset"
    
    User->>Table: create_index(columns, Index)
    Table->>Builder: new(parent, columns, index)
    
    User->>Builder: .name("my_index")
    User->>Builder: .train(true)
    User->>Builder: .replace(true)
    
    User->>Builder: execute()
    
    Builder->>Lance: create_index()
    
    alt train = true
        Lance->>Lance: Train index with existing data
    else train = false
        Lance->>Lance: Create empty index
    end
    
    Lance->>Lance: Write index metadata
    Lance->>Builder: Result<()>
    Builder->>User: Result<()>
```

Sources: [rust/lancedb/src/index.rs:187-321](), [python/python/tests/test_index.py:97-118]()

### IndexBuilder Configuration

The `IndexBuilder` provides a fluent API for configuring index creation with options common to all index types:

| Method | Type | Default | Description |
|--------|------|---------|-------------|
| `name(String)` | Option | Auto-generated | Custom name for the index. |
| `replace(bool)` | bool | `true` | Whether to replace existing index with same name. |
| `train(bool)` | bool | `true` | Whether to train index with existing data (scalar only). |
| `wait_timeout(Duration)` | Option | None | Time to wait for async indexing to complete. |

Sources: [rust/lancedb/src/index.rs:187-234]()

### Python Examples

#### Creating a BTree Index
```python
# Basic BTree index with auto-generated name
await table.create_index("id")

# BTree index with custom name
from lancedb.index import BTree
await table.create_index("id", config=BTree(), name="id_idx")
```

#### Creating a Bitmap Index
```python
from lancedb.index import Bitmap
await table.create_index("is_active", config=Bitmap())
```

Sources: [python/python/tests/test_index.py:97-114](), [rust/lancedb/src/index.rs:150-165]()

## Index Management

### Listing and Inspecting Indexes
After creating indexes, you can query information about them using the table API:

```python
indices = await some_table.list_indices()
# Output: [IndexConfig(name="id_idx", index_type="BTree", columns=["id"]...)]
assert indices[0].index_type == "BTree"
assert indices[0].columns == ["id"]
```

Sources: [python/python/tests/test_index.py:102-108]()

### Index Statistics
The `IndexStatistics` returned by `list_indices()` includes metadata such as the number of indexed rows and creation time.

```python
indices = await table.list_indices()
idx = indices[0]
print(f"Index {idx.name} has {idx.num_indexed_rows} rows.")
```

Sources: [python/python/tests/test_index.py:128-139]()

## FFI Layer Integration

### Python FFI Layer
The Python bindings translate between Python dataclass configuration objects and Rust index builders using `extract_index_params`.

```mermaid
graph LR
    PyConfig["Python Index Config<br/>(BTree/Bitmap/LabelList/Fm/FTS)"]
    
    PyConfig --> ExtractClass["class_name(ob)<br/>(python/src/index.rs:24)"]
    
    ExtractClass --> Match["extract_index_params<br/>(python/src/index.rs:36)"]
    
    Match --> BTreeCase["'BTree'"]
    Match --> BitmapCase["'Bitmap'"]
    Match --> LabelCase["'LabelList'"]
    Match --> FmCase["'Fm'"]
    
    BTreeCase --> RustBTree["LanceDbIndex::BTree"]
    BitmapCase --> RustBitmap["LanceDbIndex::Bitmap"]
    LabelCase --> RustLabel["LanceDbIndex::LabelList"]
    FmCase --> RustFm["LanceDbIndex::Fm"]
```

Sources: [python/src/index.rs:24-68](), [python/python/lancedb/index.py:34-107]()

### Node.js FFI Layer
The Node.js bindings use factory methods on the `Index` class to construct configurations that are then passed to the Rust core.

| JS Factory | Rust Implementation |
|------------|---------------------|
| `Index.btree()` | `Index::btree()` [nodejs/src/index.rs:189]() |
| `Index.bitmap()` | `Index::bitmap()` [nodejs/src/index.rs:196]() |
| `Index.labelList()` | `Index::label_list()` [nodejs/src/index.rs:203]() |
| `Index.fm()` | `Index::fm()` [nodejs/src/index.rs:210]() |

Sources: [nodejs/src/index.rs:189-215](), [nodejs/lancedb/indices.ts:708-735]()

## Best Practices

- **Use BTree** for columns with mostly distinct values (high cardinality) where queries are highly selective (e.g., primary IDs, timestamps). [rust/lancedb/src/index.rs:32-33]()
- **Use Bitmap** for low-cardinality columns (less than a few hundred unique values) like status flags or category codes. [rust/lancedb/src/index.rs:43-44]()
- **Use LabelList** for `List<T>` columns to support set-based filtering like `array_contains_all`. [rust/lancedb/src/index.rs:47-49]()
- **Pre-filtering**: Scalar indexes are critical for speeding up vector searches when combined with metadata filters. A query can use both a scalar index for filtering and a vector index for similarity search simultaneously. [rust/lancedb/src/index/scalar.rs:9-11]()

Sources: [rust/lancedb/src/index.rs:27-56](), [rust/lancedb/src/index/scalar.rs:4-26]()

---

# Page: Index Creation and Management

# Index Creation and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/lancedb/src/table/create_index.rs](rust/lancedb/src/table/create_index.rs)
- [rust/lancedb/src/table/optimize.rs](rust/lancedb/src/table/optimize.rs)

</details>



This page documents the operations and lifecycle management of indices in LanceDB, including creation, optimization, statistics, and maintenance. For information about specific index types and their configurations, see [Vector Indexes](#7.2) and [Scalar Indexes](#7.3). For general indexing system architecture, see [Index Types and Architecture](#7.1).

Index management operations are available through the `Table` interface and include creating, dropping, listing, optimizing, and monitoring indices. These operations are consistent across Python, Node.js, and Rust implementations.

## Index Creation Workflow

Index creation in LanceDB uses a builder pattern that provides a consistent interface across all index types. The workflow involves constructing an `IndexBuilder` instance, configuring it with various options, and executing the operation.

### Index Creation Logic Flow
Title: Index Creation Execution Path
```mermaid
graph TB
    subgraph "Client Layer"
        CreateCall["table.create_index()"]
    end
    
    subgraph "IndexBuilder Construction"
        Builder["IndexBuilder::new()"]
        ConfigOpts["IndexBuilder Configuration:<br/>- replace: bool<br/>- name: Option&lt;String&gt;<br/>- train: bool<br/>- wait_timeout: Option&lt;Duration&gt;"]
    end
    
    subgraph "Index Type Selection"
        IndexEnum["Index Enum (rust/lancedb/src/index.rs):<br/>Auto, BTree, Bitmap,<br/>IvfPq, IvfHnswPq, FTS, etc."]
    end
    
    subgraph "Execution Layer"
        Execute["IndexBuilder::execute()"]
        BaseTableOp["BaseTable::create_index()"]
    end
    
    subgraph "Implementation Split"
        NativeImpl["NativeTable::build_index()"]
        RemoteImpl["RemoteTable::create_index()"]
    end
    
    CreateCall --> Builder
    Builder --> IndexEnum
    Builder --> ConfigOpts
    ConfigOpts --> Execute
    Execute --> BaseTableOp
    BaseTableOp --> NativeImpl
    BaseTableOp --> RemoteImpl
```
Sources: [rust/lancedb/src/index.rs:152-176](), [rust/lancedb/src/index.rs:25-70](), [rust/lancedb/src/index.rs:260-272](), [rust/lancedb/src/table/create_index.rs:131-150]()

### IndexBuilder Configuration

The `IndexBuilder` provides primary configuration options that control index creation behavior:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `replace` | `bool` | `true` | If `false`, fails if index already exists on same columns/name. |
| `name` | `Option<String>` | `{column}_idx` | Custom name for the index. Auto-generated if not specified. |
| `train` | `bool` | `true` | If `false`, creates an empty index (scalar indices only). |
| `wait_timeout` | `Option<Duration>` | `None` | For remote tables, waits for async indexing to complete within timeout. |

Sources: [rust/lancedb/src/index.rs:155-163](), [rust/lancedb/src/index.rs:178-258]()

## Index Preparation and Validation

Before building an index, `NativeTable` performs validation and parameter resolution through `prepare_index`. This ensures that the target column exists and that the index type is compatible with the column's data type.

*   **Field Resolution**: `resolve_index_field` maps a column name to a canonical path and `arrow_schema::Field`. [rust/lancedb/src/table/create_index.rs:152-177]()
*   **Type Validation**: `validate_index_type` checks if the column data type is supported for the requested index (e.g., ensuring a BTree index isn't placed on a complex list type). [rust/lancedb/src/table/create_index.rs:48-64]()
*   **Dimension Inference**: For vector indices, the dimension is extracted from the `FixedSizeList` field or inferred from the data. [rust/lancedb/src/table/create_index.rs:104-109]()

Sources: [rust/lancedb/src/table/create_index.rs:113-128](), [rust/lancedb/src/table/create_index.rs:27-32]()

## Index Types and Parameters

LanceDB supports several vector and scalar index types, each with specific training parameters.

### Vector Index Parameters
Vector indices like `IVF_PQ` or `IVF_HNSW_PQ` use parameters to balance search speed, accuracy, and memory usage.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `distance_type` | `DistanceType` | `L2` | Metric used for partitioning and quantization (`L2`, `Cosine`, `Dot`). |
| `num_partitions` | `u32` | `sqrt(rows)` | Number of IVF clusters. [rust/lancedb/src/table/create_index.rs:67-83]() |
| `sample_rate` | `u32` | `256` | Vectors sampled per partition for K-Means training. |
| `max_iterations` | `u32` | `50` | Maximum K-Means iterations during training. |
| `num_sub_vectors` | `u32` | `dim/16` | PQ compression factor. [rust/lancedb/src/table/create_index.rs:86-101]() |

Sources: [rust/lancedb/src/index/vector.rs:47-124](), [rust/lancedb/src/index/vector.rs:126-149](), [rust/lancedb/src/table/create_index.rs:185-200]()

### Natural Language to Code Entity Mapping
Title: Index Parameter Mapping (Python to Rust Core)
```mermaid
graph LR
    subgraph "Python API (python/python/lancedb/index.py)"
        PyIvfPq["class IvfPq"]
        PyFTS["class FTS"]
        PyBTree["class BTree"]
    end

    subgraph "FFI Layer (python/src/index.rs)"
        ExtractParams["extract_index_params()"]
    end

    subgraph "Rust Core (rust/lancedb/src/table/create_index.rs)"
        MakeParams["NativeTable::make_index_params()"]
        PrepIndex["NativeTable::prepare_index()"]
    end

    PyIvfPq --> ExtractParams
    PyFTS --> ExtractParams
    PyBTree --> ExtractParams
    
    ExtractParams --> PrepIndex
    PrepIndex --> MakeParams
```
Sources: [python/python/lancedb/index.py:33-146](), [python/src/index.rs:33-60](), [rust/lancedb/src/table/create_index.rs:113-128](), [rust/lancedb/src/table/create_index.rs:180-185]()

## Index Statistics and Discovery

The `index_stats()` and `list_indices()` methods allow monitoring index health and discovering existing structures.

### Index Statistics
The `IndexStatistics` structure provides metadata and coverage metrics:
*   **num_indexed_rows**: Number of rows currently covered by the index.
*   **num_unindexed_rows**: Rows added to the table after index creation (not yet in index).
*   **loss**: A quality metric for vector indices (quantization error).

Sources: [rust/lancedb/src/index.rs:291-328]()

## Index Optimization

Index optimization (via `table.optimize()`) updates existing indices to include newly added data without a full retraining of the model. This is implemented in `rust/lancedb/src/table/optimize.rs`.

### Optimization Actions
Title: Table Optimization Strategy
```mermaid
graph TB
    subgraph "OptimizeAction (rust/lancedb/src/table/optimize.rs)"
        All["OptimizeAction::All"]
        Compact["OptimizeAction::Compact"]
        Prune["OptimizeAction::Prune"]
        IndexOpt["OptimizeAction::Index(OptimizeOptions)"]
    end

    subgraph "Core Functions"
        FnCompact["compact_files_impl()"]
        FnPrune["cleanup_old_versions()"]
        FnIndex["optimize_indices()"]
    end

    All --> FnCompact
    All --> FnPrune
    All --> FnIndex

    Compact --> FnCompact
    Prune --> FnPrune
    IndexOpt --> FnIndex
```
Sources: [rust/lancedb/src/table/optimize.rs:29-90](), [rust/lancedb/src/table/optimize.rs:105-112](), [rust/lancedb/src/table/optimize.rs:129-140](), [rust/lancedb/src/table/optimize.rs:148-158]()

### Index Optimization vs. Retraining
*   **Optimization**: Faster. Assigns new data to existing IVF clusters. Does not move cluster centers. Use when `num_unindexed_rows` is high but data distribution is stable. [rust/lancedb/src/table/optimize.rs:74-89]()
*   **Retraining**: Slower. Re-runs K-Means and builds a fresh index. Use after significant changes in data distribution to restore search accuracy.

## Index Lifecycle Management

### Dropping and Prewarming
*   **Drop Index**: Removes the index from the manifest. Reclaiming disk space requires a subsequent `compact` optimization.
*   **Prewarm Index**: Loads index metadata and data into memory caches to reduce cold-start latency for the first query.

Sources: [rust/lancedb/src/table.rs:561-564]()

### Index Waiter
For asynchronous environments (especially remote connections), the `IndexWaiter` utility polls the table until specific indices reach a desired state or a timeout occurs.

Sources: [rust/lancedb/src/index/waiter.rs:1-89](), [rust/lancedb/src/index.rs:160]()

---

# Page: Data Integration and Processing

# Data Integration and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/__test__/arrow.test.ts](nodejs/__test__/arrow.test.ts)
- [nodejs/__test__/sanitize.test.ts](nodejs/__test__/sanitize.test.ts)
- [nodejs/lancedb/arrow.ts](nodejs/lancedb/arrow.ts)
- [nodejs/lancedb/sanitize.ts](nodejs/lancedb/sanitize.ts)
- [python/python/lancedb/embeddings/gte_mlx_model.py](python/python/lancedb/embeddings/gte_mlx_model.py)
- [python/python/lancedb/embeddings/instructor.py](python/python/lancedb/embeddings/instructor.py)
- [python/python/lancedb/embeddings/ollama.py](python/python/lancedb/embeddings/ollama.py)
- [python/python/lancedb/embeddings/openai.py](python/python/lancedb/embeddings/openai.py)
- [python/python/lancedb/embeddings/registry.py](python/python/lancedb/embeddings/registry.py)
- [python/python/lancedb/embeddings/utils.py](python/python/lancedb/embeddings/utils.py)
- [python/python/lancedb/util.py](python/python/lancedb/util.py)
- [python/python/tests/conftest.py](python/python/tests/conftest.py)
- [python/python/tests/test_embeddings.py](python/python/tests/test_embeddings.py)
- [python/python/tests/test_util.py](python/python/tests/test_util.py)

</details>



This section covers how LanceDB ingests, transforms, and processes data for storage and querying. The system uses Apache Arrow as its foundational in-memory data format, providing a unified representation across all language bindings. This page documents the data transformation pipeline, embedding generation, type validation, and serialization mechanisms.

**Related pages:**
- [Apache Arrow Integration](#8.1) — Detailed look at the in-memory format and zero-copy operations. Covers pyarrow interop, arrow-c-data interface for Java, and the RecordBatch pipeline.
- [Data Transformation and Serialization](#8.2) — Documenting format conversion, Arrow table creation, IPC serialization, and the Scannable abstraction.
- [Embedding Functions](#8.3) — Registry, providers, and vector generation. Covers Python and Node.js embedding registries and providers like OpenAI, Cohere, and HuggingFace.
- [Data Validation and Type Safety](#8.4) — Schema validation, type checking, sanitization utilities, and Pydantic model integration.

## Arrow-First Architecture

LanceDB's data processing pipeline is built around Apache Arrow, which provides a standardized columnar memory format with zero-copy capabilities and rich type support.

### Arrow Data Model

The following diagram illustrates how diverse input formats are unified into the Arrow memory format before serialization.

**Data Flow: Input to Arrow Memory**
```mermaid
graph TB
    subgraph "Input Data Sources"
        JS["JavaScript Objects<br/>(Record&lt;string, unknown&gt;[])"]
        PD["Pandas DataFrames"]
        PL["Polars DataFrames"]
        AR["Arrow Tables/RecordBatches"]
        PY["Python Dicts/Lists"]
        HF["HuggingFace Datasets"]
    end
    
    subgraph "Transformation Layer"
        INF["Schema Inference<br/>_into_pyarrow_reader()"]
        CONV["Type Conversion<br/>_sanitize_data()"]
        VALID["Type Validation<br/>sanitizeTable()"]
        BATCH["RecordBatch Creation"]
    end
    
    subgraph "Arrow Memory Format"
        SCHEMA["Arrow Schema<br/>(Field metadata)"]
        RECS["RecordBatch Stream<br/>(Columnar buffers)"]
        TABLE["Arrow Table<br/>(Schema + Batches)"]
    end
    
    subgraph "Serialization"
        IPC["Arrow IPC Format<br/>(File/Stream)"]
        BUFFER["Binary Buffers"]
    end
    
    JS --> INF
    PD --> INF
    PL --> INF
    AR --> VALID
    PY --> INF
    HF --> INF
    
    INF --> SCHEMA
    CONV --> RECS
    VALID --> SCHEMA
    
    SCHEMA --> TABLE
    RECS --> TABLE
    
    TABLE --> IPC
    IPC --> BUFFER
    
    BATCH --> RECS
```
**Sources:** [python/python/lancedb/table.py:121-195](), [nodejs/lancedb/arrow.ts:373-417](), [python/python/lancedb/table.py:222-227]()

### Schema Inference and Validation

LanceDB performs automatic type inference when a schema is not explicitly provided. In Python, `_into_pyarrow_reader` handles the conversion of various types (Pandas, Polars, Lists of Dicts) into a `pa.RecordBatchReader` [python/python/lancedb/table.py:121-176](). In Node.js, the `makeArrowTable` and `convertToTable` utilities handle the transformation of JS records into Arrow format [nodejs/lancedb/arrow.ts:373-417]().

**Type Inference Rules (Python/Node.js):**

| Input Type | Inferred Arrow Type | Reference |
|------------|---------------------|-----------|
| `list` of `int` | `pa.list_(pa.float32())` (if vector) | [python/python/lancedb/table.py:57-61]() |
| `dict` / `object` | `pa.struct()` / `Struct` | [python/python/lancedb/table.py:158](), [nodejs/lancedb/arrow.ts:222-224]() |
| `string` | `pa.string()` / `Utf8` | [nodejs/lancedb/arrow.ts:192-194]() |
| `float` | `pa.float64()` / `Float64` | [nodejs/lancedb/arrow.ts:21-21]() |

## Data Transformation Pipeline

### _into_pyarrow_reader (Python)
The Python transformation pipeline relies on `_into_pyarrow_reader` to normalize data into Arrow format. It supports:
- **HuggingFace Datasets**: Detects and converts using `data.features.arrow_schema` [python/python/lancedb/table.py:126-129]().
- **Pydantic Models**: Converts `LanceModel` lists to dictionaries and applies the class schema [python/python/lancedb/table.py:151-154]().
- **DataFrames**: Converts Pandas and Polars frames directly to Arrow tables [python/python/lancedb/table.py:159-186]().

### Vector Column Detection
LanceDB automatically identifies vector columns to optimize them for similarity search. In Node.js, the `nameSuggestsVectorColumn` utility checks for strings like "vector" or "embedding" [nodejs/lancedb/arrow.ts:62-65](). In Python, `is_vector_column` and `inf_vector_column_query` perform similar logic based on the Arrow type and field names [python/python/lancedb/util.py:204-221]().

## Type Sanitization System

### Cross-Library Compatibility (Node.js)
The Node.js SDK includes a dedicated `sanitize.ts` module to handle `instanceof` failures when multiple versions of the `apache-arrow` library are present in the dependency tree [nodejs/lancedb/sanitize.ts:4-10](). This ensures that objects from different Arrow versions are correctly mapped to the internal `apache-arrow` instance used by the SDK.

**Sanitization Mapping**
```mermaid
graph LR
    subgraph "Input Objects"
        RAW["Raw JS Object<br/>with .typeId"]
    end
    
    subgraph "Sanitize Functions"
        S_TYPE["sanitizeType()"]
        S_FIELD["sanitizeField()"]
        S_SCHEMA["sanitizeSchema()"]
    end
    
    subgraph "Native Arrow Entities"
        N_TYPE["arrow.DataType"]
        N_FIELD["arrow.Field"]
        N_SCHEMA["arrow.Schema"]
    end
    
    RAW --> S_TYPE
    S_TYPE --> N_TYPE
    S_TYPE --"used by"--> S_FIELD
    S_FIELD --> N_FIELD
    S_FIELD --"used by"--> S_SCHEMA
    S_SCHEMA --> N_SCHEMA
```
**Sources:** [nodejs/lancedb/sanitize.ts:328-455](), [nodejs/lancedb/sanitize.ts:507-535](), [nodejs/lancedb/sanitize.ts:541-558]()

## Embedding Function System

LanceDB integrates embedding generation directly into the data ingestion pipeline. This is managed via an `EmbeddingFunctionRegistry` [python/python/lancedb/embeddings/registry.py:10-36]().

### Architecture
The registry maintains a mapping of vector columns to their respective functions. When data is added, the system can automatically generate vectors for source columns using registered functions.

**Natural Language to Code Entity Mapping: Embeddings**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Text Data"]
        Query["Search Query"]
    end

    subgraph "Code Entity Space"
        REG["EmbeddingFunctionRegistry"]
        OPENAI["OpenAIEmbeddings"]
        OLLAMA["OllamaEmbeddings"]
        INST["InstructorEmbeddingFunction"]
        
        REG -- "manages" --> OPENAI
        REG -- "manages" --> OLLAMA
        REG -- "manages" --> INST
        
        Input -- "processed by" --> INST
        Query -- "embedded by" --> OPENAI
    end
```
**Sources:** [python/python/lancedb/embeddings/registry.py:10-45](), [python/python/lancedb/embeddings/openai.py:17-52](), [python/python/lancedb/embeddings/ollama.py:18-30](), [python/python/lancedb/embeddings/instructor.py:16-57]()

## Serialization and IPC

LanceDB utilizes Arrow IPC for high-performance data transfer between language bindings and the Rust core. 

- **Python**: Uses `pyarrow.RecordBatchReader` to stream data into the Rust FFI layer [python/python/lancedb/table.py:121-176]().
- **Node.js**: Uses `RecordBatchStreamWriter` and `RecordBatchFileWriter` for binary serialization [nodejs/lancedb/arrow.ts:31-34]().
- **Java**: Leverages the Arrow C Data Interface for zero-copy sharing of memory buffers.

**Sources:** [python/python/lancedb/table.py:121-176](), [nodejs/lancedb/arrow.ts:31-34]()

## Data Validation and Type Safety

Validation occurs at multiple stages:
1. **Pydantic Validation**: In Python, `LanceModel` ensures data conforms to the schema before Arrow conversion [python/python/lancedb/pydantic.py:23-23]().
2. **Schema Alignment**: `_sanitize_data` in Python checks that input data matches the target schema [python/python/lancedb/table.py:222-224]().
3. **Bad Vector Handling**: Parameters like `on_bad_vectors` define behavior (error, drop, or fill) when vector generation produces `NaN` or `None` [python/python/tests/test_embeddings.py:179-214]().

**Sources:** [python/python/lancedb/pydantic.py:23-23](), [python/python/tests/test_embeddings.py:179-214](), [python/python/lancedb/table.py:222-224]()

---

# Page: Apache Arrow Integration

# Apache Arrow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/__test__/arrow.test.ts](nodejs/__test__/arrow.test.ts)
- [nodejs/__test__/sanitize.test.ts](nodejs/__test__/sanitize.test.ts)
- [nodejs/lancedb/arrow.ts](nodejs/lancedb/arrow.ts)
- [nodejs/lancedb/sanitize.ts](nodejs/lancedb/sanitize.ts)
- [rust/lancedb/examples/polars.rs](rust/lancedb/examples/polars.rs)
- [rust/lancedb/src/arrow.rs](rust/lancedb/src/arrow.rs)
- [rust/lancedb/src/data/scannable.rs](rust/lancedb/src/data/scannable.rs)
- [rust/lancedb/src/table/add_data.rs](rust/lancedb/src/table/add_data.rs)
- [rust/lancedb/src/table/datafusion/blob_coerce.rs](rust/lancedb/src/table/datafusion/blob_coerce.rs)
- [rust/lancedb/src/table/datafusion/cast.rs](rust/lancedb/src/table/datafusion/cast.rs)
- [rust/lancedb/src/table/delete.rs](rust/lancedb/src/table/delete.rs)
- [rust/lancedb/src/test_utils.rs](rust/lancedb/src/test_utils.rs)

</details>



LanceDB uses Apache Arrow as its fundamental in-memory columnar data representation, enabling efficient data processing, zero-copy operations, and seamless integration with DataFusion for query execution. This page documents how Arrow is integrated throughout the system, the type system mapping, data conversion utilities, and cross-version compatibility mechanisms.

## Overview: Arrow in LanceDB Architecture

Apache Arrow serves as the universal in-memory data representation across all LanceDB components. All data flowing through the system—whether from user input, disk storage, or query results—is converted to and from Arrow's columnar format. In the Rust core, the `RecordBatchStream` and `RecordBatchReader` traits define the standard interfaces for data movement [rust/lancedb/src/arrow.rs:30-67]().

**Arrow Data Flow Through LanceDB**

```mermaid
graph TB
    subgraph "Data Sources"
        JS["JavaScript Objects<br/>(Record&lt;string,unknown&gt;[])"]
        PYDATA["Python Data<br/>(pandas/polars/dicts)"]
        POLARS["Polars DataFrame"]
        DISK["Lance Files<br/>(On Disk)"]
    end
    
    subgraph "Arrow In-Memory Layer"
        SCHEMA["arrow_schema::Schema<br/>(Field definitions)"]
        RECORDBATCH["arrow_array::RecordBatch<br/>(Columnar data)"]
        TABLE["Arrow Table<br/>(Collection of batches)"]
    end
    
    subgraph "Processing Layer"
        DATAFUSION["DataFusion Engine<br/>(Query execution)"]
        LANCE_SCANNER["Lance Scanner<br/>(Data access)"]
        SCANNABLE["Scannable Trait<br/>(Abstraction layer)"]
    end
    
    subgraph "Output"
        RESULTS["Query Results<br/>(RecordBatchStream)"]
        IPC["IPC Serialization<br/>(Binary format)"]
    end
    
    JS -->|"makeArrowTable()"| TABLE
    PYDATA -->|"PyArrow conversion"| TABLE
    POLARS -->|"PolarsDataFrameRecordBatchReader"| RECORDBATCH
    DISK -->|"Lance Reader"| RECORDBATCH
    
    TABLE --> SCHEMA
    TABLE --> RECORDBATCH
    
    RECORDBATCH --> SCANNABLE
    SCANNABLE --> DATAFUSION
    RECORDBATCH --> LANCE_SCANNER
    
    DATAFUSION --> RESULTS
    LANCE_SCANNER --> RESULTS
    
    RESULTS --> IPC
    TABLE --> IPC
```

**Sources:** [nodejs/lancedb/arrow.ts:4-48](), [rust/lancedb/src/arrow.rs:30-67](), [rust/lancedb/src/data/scannable.rs:28-58](), [rust/lancedb/src/arrow.rs:157-180]()

## Arrow Type System

LanceDB maps data types from various sources to Arrow's rich type system. The type system supports scalars, nested structures, and specialized types like fixed-size lists (used for vectors).

### Core Type Mappings

| Source Type | Arrow Type | Use Case |
|-------------|-----------|----------|
| JavaScript number | `Float64` | General numeric data [nodejs/lancedb/arrow.ts:21]() |
| JavaScript bigint | `Int64` | Large integers [nodejs/lancedb/arrow.ts:26]() |
| JavaScript string | `Utf8` | Text data [nodejs/lancedb/arrow.ts:42]() |
| JavaScript boolean | `Bool` | Boolean values [nodejs/lancedb/arrow.ts:8]() |
| JavaScript Buffer | `Binary` | Binary data [nodejs/lancedb/arrow.ts:7]() |
| JavaScript Array | `List` or `FixedSizeList` | Lists, vectors [nodejs/lancedb/arrow.ts:18-28]() |
| JavaScript Object | `Struct` | Nested structures [nodejs/lancedb/arrow.ts:36]() |

**Vector Column Type Mapping**

```mermaid
graph LR
    subgraph "Input Formats"
        JSARRAY["JavaScript Array<br/>[1.0, 2.0, 3.0]"]
        F32["Float32Array"]
        F64["Float64Array"]
        U8["Uint8Array"]
    end
    
    subgraph "Arrow Vector Types"
        FSL["FixedSizeList<br/>(listSize=N)"]
        ITEM["Field('item',<br/>Float16/32/64 or UInt8)"]
    end
    
    subgraph "Usage"
        VECTOR["Vector Column<br/>in Table"]
        INDEX["Vector Index<br/>(IVF-PQ, HNSW)"]
    end
    
    JSARRAY --> FSL
    F32 --> FSL
    F64 --> FSL
    U8 --> FSL
    
    FSL --> ITEM
    ITEM --> VECTOR
    VECTOR --> INDEX
```

**Sources:** [nodejs/lancedb/arrow.ts:117-145](), [nodejs/lancedb/arrow.ts:151-170](), [nodejs/__test__/arrow.test.ts:175-214]()

### Type Sanitization and Compatibility

LanceDB must handle multiple versions of the `apache-arrow` JavaScript library (15.x through 18.x) simultaneously installed in user environments. The sanitization layer ensures type compatibility across versions by reconstructing objects using LanceDB's specific Arrow instance [nodejs/lancedb/sanitize.ts:4-10]().

**Type Sanitization Pipeline**

```mermaid
graph TB
    INPUT["User Schema/Type<br/>(Any Arrow version)"]
    
    subgraph "Sanitization Layer"
        DETECT["Type Detection<br/>sanitizeType()"]
        INT["Integer Types<br/>sanitizeInt()"]
        FLOAT["Float Types<br/>sanitizeFloat()"]
        COMPLEX["Complex Types<br/>sanitizeStruct()<br/>sanitizeList()"]
        RECONSTRUCT["Reconstruct Using<br/>LanceDB's Arrow Version"]
    end
    
    OUTPUT["Sanitized Type<br/>(LanceDB Arrow version)"]
    
    INPUT --> DETECT
    DETECT --> INT
    DETECT --> FLOAT
    DETECT --> COMPLEX
    INT --> RECONSTRUCT
    FLOAT --> RECONSTRUCT
    COMPLEX --> RECONSTRUCT
    RECONSTRUCT --> OUTPUT
```

The sanitization functions extract type information from duck-typed objects:

- **`sanitizeInt()`**: Reconstructs `Int` types with specific `bitWidth` and `isSigned` properties [nodejs/lancedb/sanitize.ts:110-122]().
- **`sanitizeFloat()`**: Handles precision for floating point types [nodejs/lancedb/sanitize.ts:124-129]().
- **`sanitizeField()`**: Reconstructs `Field` instances ensuring `nullable` is boolean and metadata is a valid Map [nodejs/lancedb/sanitize.ts:457-495]().
- **`sanitizeSchema()`**: Iterates through fields to produce a consistent `Schema` [nodejs/lancedb/sanitize.ts:504-529]().

**Sources:** [nodejs/lancedb/sanitize.ts:1-637](), [nodejs/__test__/sanitize.test.ts:8-184]()

## Data Conversion and The Scannable Trait

The `Scannable` trait is the core abstraction for data ingestion in the Rust core. It allows different data sources to be treated as streams of `RecordBatch` while providing metadata like `num_rows` and `rescannable` status [rust/lancedb/src/data/scannable.rs:28-58]().

### Scannable Implementations
- **`RecordBatch`**: In-memory single batch, rescannable [rust/lancedb/src/data/scannable.rs:70-91]().
- **`Vec<RecordBatch>`**: Collection of batches, rescannable [rust/lancedb/src/data/scannable.rs:93-127]().
- **`Box<dyn RecordBatchReader>`**: Streaming source, non-rescannable (consumed on first scan) [rust/lancedb/src/data/scannable.rs:129-165]().
- **`DataFrame` (Polars)**: Direct ingestion of Polars dataframes [rust/lancedb/src/data/scannable.rs:189-204](), [rust/lancedb/examples/polars.rs:24-28]().

### Preprocessing and Casting
When data is added to a table via `AddDataBuilder`, it passes through a `cast_to_table_schema` pipeline. This uses DataFusion to project and cast input fields to match the table's defined schema [rust/lancedb/src/table/add_data.rs:159-194]().

- **`cast_to_table_schema`**: Builds a `ProjectionExec` to perform type conversions [rust/lancedb/src/table/datafusion/cast.rs:22-44]().
- **`coerce_blob_expr`**: Special handling for "blob v2" columns, allowing raw binary input to be coerced into the required struct format [rust/lancedb/src/table/datafusion/blob_coerce.rs:22-64]().
- **`reject_nan_vectors`**: Optional step to ensure vector columns do not contain NaN values, which are incompatible with indexing [rust/lancedb/src/table/add_data.rs:190-193]().

**Sources:** [rust/lancedb/src/data/scannable.rs:28-204](), [rust/lancedb/src/table/add_data.rs:159-194](), [rust/lancedb/src/table/datafusion/cast.rs:22-172](), [rust/lancedb/src/table/datafusion/blob_coerce.rs:22-121]()

## IPC Serialization

LanceDB uses Arrow's IPC (Inter-Process Communication) format for efficient data serialization between language bindings and the Rust core.

- **`fromTableToBuffer()`**: Serializes an Arrow Table into a `Uint8Array` buffer using `RecordBatchFileWriter` [nodejs/lancedb/arrow.ts:850-858]().
- **`fromRecordBatchToBuffer()`**: Serializes a single `RecordBatch` [nodejs/lancedb/arrow.ts:863-871]().
- **`fromBufferToRecordBatch()`**: Reconstructs a `RecordBatch` from a buffer using `RecordBatchFileReader` [nodejs/lancedb/arrow.ts:891-896]().

**Sources:** [nodejs/lancedb/arrow.ts:850-896](), [nodejs/__test__/arrow.test.ts:163-168]()

## Summary: Arrow's Central Role

Apache Arrow serves as the universal data interchange format in LanceDB:

1. **Type System**: Maps common data types to columnar representations including specialized vector and blob types.
2. **Scannable Abstraction**: The `Scannable` trait provides a unified way to ingest data from diverse sources (Arrow, Polars, Streams).
3. **Compatibility**: Sanitization layers in Node.js ensure cross-version stability for the JavaScript ecosystem.
4. **Execution**: The `cast_to_table_schema` pipeline uses DataFusion to ensure data added to tables conforms to the schema using Arrow-native operations.
5. **Efficiency**: Zero-copy operations and columnar layout enable high performance across language boundaries.

**Sources:** [rust/lancedb/src/arrow.rs:30-67](), [rust/lancedb/src/data/scannable.rs:28-58](), [nodejs/lancedb/arrow.ts:1-901](), [rust/lancedb/src/table/datafusion/cast.rs:22-44]()

---

# Page: Data Transformation and Serialization

# Data Transformation and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/js/interfaces/SplitRandomOptions.md](docs/src/js/interfaces/SplitRandomOptions.md)
- [nodejs/src/permutation.rs](nodejs/src/permutation.rs)
- [python/benchmarks/bench_streaming_dataloader.py](python/benchmarks/bench_streaming_dataloader.py)
- [python/python/lancedb/scannable.py](python/python/lancedb/scannable.py)
- [python/python/lancedb/streaming.py](python/python/lancedb/streaming.py)
- [python/python/tests/test_elastic_dataloader.py](python/python/tests/test_elastic_dataloader.py)
- [python/python/tests/test_scannable.py](python/python/tests/test_scannable.py)
- [rust/lancedb/examples/bench_streaming_dataloader.rs](rust/lancedb/examples/bench_streaming_dataloader.rs)
- [rust/lancedb/examples/polars.rs](rust/lancedb/examples/polars.rs)
- [rust/lancedb/src/arrow.rs](rust/lancedb/src/arrow.rs)
- [rust/lancedb/src/data/scannable.rs](rust/lancedb/src/data/scannable.rs)
- [rust/lancedb/src/dataloader/permutation/builder.rs](rust/lancedb/src/dataloader/permutation/builder.rs)
- [rust/lancedb/src/table/add_data.rs](rust/lancedb/src/table/add_data.rs)
- [rust/lancedb/src/table/datafusion/blob_coerce.rs](rust/lancedb/src/table/datafusion/blob_coerce.rs)
- [rust/lancedb/src/table/datafusion/cast.rs](rust/lancedb/src/table/datafusion/cast.rs)
- [rust/lancedb/src/table/delete.rs](rust/lancedb/src/table/delete.rs)
- [rust/lancedb/src/test_utils.rs](rust/lancedb/src/test_utils.rs)

</details>



## Purpose and Scope

This document describes how LanceDB transforms user data from various formats (Python dictionaries, pandas/polars DataFrames, HuggingFace datasets, and JavaScript objects) into Apache Arrow's columnar format, and how it serializes Arrow data for storage and transmission. The transformation pipeline handles schema inference, type detection, and row-to-column layout conversion. It also covers the `Scannable` abstraction in Rust and Python, which provides a unified ingestion interface across different source types, and the elastic streaming dataloader for ML training.

---

## Data Ingestion Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        PY_DATA["Python Data<br/>(list[dict], list[LanceModel])"]
        PD_DF["pandas DataFrame"]
        PL_DF["polars DataFrame/LazyFrame"]
        HF_DS["HuggingFace Dataset/DatasetDict"]
        PA_DATA["pyarrow Table/RecordBatch/Scanner"]
    end
    
    subgraph "Python Transformation Layer"
        INTO_READER["_into_pyarrow_reader()<br/>lancedb/table.py"]
        TO_SCAN["to_scannable()<br/>lancedb/scannable.py"]
        BOUNDED_SCAN["_bounded_scanner_kwargs()<br/>Memory Management"]
    end
    
    subgraph "Rust Core (via FFI)"
        SCANNABLE_RS["Scannable Trait<br/>rust/lancedb/src/data/scannable.rs"]
        ADD_BUILDER["AddDataBuilder<br/>rust/lancedb/src/table/add_data.rs"]
        CAST_EXEC["cast_to_table_schema()<br/>rust/lancedb/src/table/datafusion/cast.rs"]
    end
    
    PY_DATA --> INTO_READER
    PD_DF --> INTO_READER
    PL_DF --> INTO_READER
    HF_DS --> INTO_READER
    PA_DATA --> INTO_READER
    
    INTO_READER --> TO_SCAN
    TO_SCAN --> BOUNDED_SCAN
    BOUNDED_SCAN --> ADD_BUILDER
    ADD_BUILDER --> SCANNABLE_RS
    SCANNABLE_RS --> CAST_EXEC
    
    style INTO_READER fill:#f9f9f9
    style SCANNABLE_RS fill:#f9f9f9
    style ADD_BUILDER fill:#f9f9f9
```

**Sources:** [python/python/lancedb/table.py:121-195](), [rust/lancedb/src/data/scannable.rs:28-58](), [rust/lancedb/src/table/add_data.rs:54-63](), [python/python/lancedb/scannable.py:175-180]()

---

## The Scannable Abstraction

LanceDB uses the `Scannable` trait in Rust to provide a unified interface for any data source that can be viewed as a stream of Arrow record batches.

### Rust Implementation
The `Scannable` trait allows input sources to express capabilities such as row count and rescannability, which informs the write pipeline's parallelism and retry strategies [rust/lancedb/src/data/scannable.rs:28-58]().

| Implementation Type | Rescannable | Description |
| :--- | :--- | :--- |
| `RecordBatch` | `true` | Single in-memory batch [rust/lancedb/src/data/scannable.rs:70-91](). |
| `Vec<RecordBatch>` | `true` | Collection of in-memory batches [rust/lancedb/src/data/scannable.rs:93-127](). |
| `Box<dyn RecordBatchReader>` | `false` | Synchronous Arrow reader, consumed once [rust/lancedb/src/data/scannable.rs:129-165](). |
| `SendableRecordBatchStream` | `false` | Async stream of batches [rust/lancedb/src/data/scannable.rs:167-186](). |
| `polars::DataFrame` | `true` | Polars integration (requires `polars` feature) [rust/lancedb/src/data/scannable.rs:189-206](). |

### Python Bounded Scanning
To prevent Out-of-Memory (OOM) errors during ingestion of "wide" rows (e.g., high-dimensional embeddings), the Python `Scannable` implementation dynamically adjusts `pyarrow` scanner settings [python/python/lancedb/scannable.py:117-161]().

- **Memory Budget**: Targets ~1 GiB in-flight memory [python/python/lancedb/scannable.py:20]().
- **Wide Row Detection**: If the estimated bytes per row exceed the budget for default pyarrow readahead, it caps `batch_size` and reduces `batch_readahead` to 2 [python/python/lancedb/scannable.py:152-160]().
- **Sampling**: For variable-length lists (where schema doesn't specify dimension), it peeks at `_SAMPLE_ROWS` (10 rows) to refine the width estimate [python/python/lancedb/scannable.py:97-114]().

**Sources:** [rust/lancedb/src/data/scannable.rs:1-206](), [python/python/lancedb/scannable.py:20-161]()

---

## Add Data Pipeline

The `AddDataBuilder` manages the flow of data into a table, including schema alignment and validation.

### Preprocessing and Casting
Before data is written, it passes through a DataFusion execution plan built by `into_plan` [rust/lancedb/src/table/add_data.rs:159-200]():
1. **Embedding Application**: If the table has embedding functions, they are applied via `scannable_with_embeddings` [rust/lancedb/src/table/add_data.rs:175-176]().
2. **Schema Casting**: The `cast_to_table_schema` function uses `ProjectionExec` to align input fields with the table schema, handling struct recursion and casting types where `can_cast_types` is true [rust/lancedb/src/table/datafusion/cast.rs:22-44]().
3. **NaN Rejection**: If `NaNVectorBehavior::Error` is set, the plan includes a `reject_nan_vectors` node [rust/lancedb/src/table/add_data.rs:190-193]().

### Write Parallelism
The builder allows configuring `write_parallelism`. If not specified, LanceDB estimates the number of parallel streams based on the data size [rust/lancedb/src/table/add_data.rs:135-142]().

**Sources:** [rust/lancedb/src/table/add_data.rs:144-200](), [rust/lancedb/src/table/datafusion/cast.rs:22-172]()

---

## Elastic Streaming Dataloader (PyTorch)

For machine learning workloads, LanceDB provides a `StreamingDataset` that bridges Lance tables to PyTorch `IterableDataset`.

### Key Guarantees
- **Elastic Determinism**: For a fixed seed and epoch, the global batch at any step is identical regardless of the number of GPUs (`world_size`) or workers [python/python/lancedb/streaming.py:8-10]().
- **Resumability**: Captures per-split consumption counts in `state_dict`, allowing training to resume mid-epoch even if the cluster topology changes [python/python/lancedb/streaming.py:11-13]().

### Data Flow for Training
1. **Permutation Building**: A `PermutationBuilder` creates a lightweight table mapping `row_id` to `split_id` and a shuffled order [rust/lancedb/src/dataloader/permutation/builder.rs:87-92]().
2. **Two-Stage Pipeline**:
    - **Stage 1 (I/O)**: Fetches `RecordBatch` objects across splits into a raw-batch queue [python/python/lancedb/streaming.py:64-66]().
    - **Stage 2 (Transform)**: Applies user-defined transforms in parallel using a thread pool [python/python/lancedb/streaming.py:67-70]().

**Sources:** [python/python/lancedb/streaming.py:53-153](), [rust/lancedb/src/dataloader/permutation/builder.rs:85-162](), [python/python/tests/test_elastic_dataloader.py:8-18]()

---

## Serialization Formats

### Arrow IPC
LanceDB relies heavily on Arrow IPC for serialization, especially in the Rust core for communicating with storage and FFI layers.

| Function | Description |
| :--- | :--- |
| `ipc_file_to_batches` | Deserializes an IPC file buffer to `RecordBatchReader` [rust/lancedb/src/arrow.rs:127]() |
| `SimpleRecordBatchReader` | Wraps an iterator of batches and a schema for IPC-compatible reading [rust/lancedb/src/arrow.rs:39-42]() |
| `SimpleRecordBatchStream` | An async version of the reader for streaming IPC data [rust/lancedb/src/arrow.rs:99-103]() |

### Result Serialization
Operation results (Add, Delete, Update) are serialized using `serde` for cross-language compatibility. For example, `DeleteResult` returns the `num_deleted_rows` and the new table `version` [rust/lancedb/src/table/delete.rs:12-22]().

**Sources:** [rust/lancedb/src/arrow.rs:30-133](), [rust/lancedb/src/table/delete.rs:12-22]()

---

## Language-Specific FFI Bridges

### Node.js Permutation Builder
The Node.js SDK exposes the Rust `PermutationBuilder` through NAPI-RS, supporting various split strategies:
- `split_random`: Partitioning by ratios, counts, or fixed sizes with optional clumping [nodejs/src/permutation.rs:101-141]().
- `split_hash`: Deterministic partitioning based on column values [nodejs/src/permutation.rs:145-163]().
- `split_sequential`: Partitioning in storage order [nodejs/src/permutation.rs:167-197]().

### Python Dispatch
The Python `to_scannable` function uses `@singledispatch` to handle diverse inputs like `pandas.DataFrame`, `polars.DataFrame`, and `pyarrow.dataset.Dataset` [python/python/lancedb/scannable.py:175-180]().

**Sources:** [nodejs/src/permutation.rs:88-230](), [python/python/lancedb/scannable.py:175-200]()

---

# Page: Embedding Functions

# Embedding Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/embeddings/available_embedding_models/multimodal_embedding_functions/voyageai_multimodal_embedding.md](docs/src/embeddings/available_embedding_models/multimodal_embedding_functions/voyageai_multimodal_embedding.md)
- [docs/src/embeddings/available_embedding_models/text_embedding_functions/voyageai_embedding.md](docs/src/embeddings/available_embedding_models/text_embedding_functions/voyageai_embedding.md)
- [nodejs/__test__/registry.test.ts](nodejs/__test__/registry.test.ts)
- [nodejs/lancedb/embedding/embedding_function.ts](nodejs/lancedb/embedding/embedding_function.ts)
- [nodejs/lancedb/embedding/index.ts](nodejs/lancedb/embedding/index.ts)
- [nodejs/lancedb/embedding/openai.ts](nodejs/lancedb/embedding/openai.ts)
- [nodejs/lancedb/embedding/registry.ts](nodejs/lancedb/embedding/registry.ts)
- [python/python/lancedb/arrow.py](python/python/lancedb/arrow.py)
- [python/python/lancedb/embeddings/__init__.py](python/python/lancedb/embeddings/__init__.py)
- [python/python/lancedb/embeddings/base.py](python/python/lancedb/embeddings/base.py)
- [python/python/lancedb/embeddings/bedrock.py](python/python/lancedb/embeddings/bedrock.py)
- [python/python/lancedb/embeddings/cohere.py](python/python/lancedb/embeddings/cohere.py)
- [python/python/lancedb/embeddings/colpali.py](python/python/lancedb/embeddings/colpali.py)
- [python/python/lancedb/embeddings/gemini_text.py](python/python/lancedb/embeddings/gemini_text.py)
- [python/python/lancedb/embeddings/gte.py](python/python/lancedb/embeddings/gte.py)
- [python/python/lancedb/embeddings/gte_mlx_model.py](python/python/lancedb/embeddings/gte_mlx_model.py)
- [python/python/lancedb/embeddings/imagebind.py](python/python/lancedb/embeddings/imagebind.py)
- [python/python/lancedb/embeddings/instructor.py](python/python/lancedb/embeddings/instructor.py)
- [python/python/lancedb/embeddings/jinaai.py](python/python/lancedb/embeddings/jinaai.py)
- [python/python/lancedb/embeddings/ollama.py](python/python/lancedb/embeddings/ollama.py)
- [python/python/lancedb/embeddings/open_clip.py](python/python/lancedb/embeddings/open_clip.py)
- [python/python/lancedb/embeddings/openai.py](python/python/lancedb/embeddings/openai.py)
- [python/python/lancedb/embeddings/registry.py](python/python/lancedb/embeddings/registry.py)
- [python/python/lancedb/embeddings/siglip.py](python/python/lancedb/embeddings/siglip.py)
- [python/python/lancedb/embeddings/transformers.py](python/python/lancedb/embeddings/transformers.py)
- [python/python/lancedb/embeddings/utils.py](python/python/lancedb/embeddings/utils.py)
- [python/python/lancedb/embeddings/voyageai.py](python/python/lancedb/embeddings/voyageai.py)
- [python/python/lancedb/util.py](python/python/lancedb/util.py)
- [python/python/tests/conftest.py](python/python/tests/conftest.py)
- [python/python/tests/test_embeddings.py](python/python/tests/test_embeddings.py)
- [python/python/tests/test_embeddings_slow.py](python/python/tests/test_embeddings_slow.py)
- [python/python/tests/test_gemini.py](python/python/tests/test_gemini.py)
- [python/python/tests/test_util.py](python/python/tests/test_util.py)
- [python/python/tests/test_voyageai_embeddings.py](python/python/tests/test_voyageai_embeddings.py)
- [rust-toolchain.toml](rust-toolchain.toml)
- [rust/lancedb/examples/bedrock.rs](rust/lancedb/examples/bedrock.rs)
- [rust/lancedb/examples/full_text_search.rs](rust/lancedb/examples/full_text_search.rs)
- [rust/lancedb/examples/hybrid_search.rs](rust/lancedb/examples/hybrid_search.rs)
- [rust/lancedb/examples/openai.rs](rust/lancedb/examples/openai.rs)
- [rust/lancedb/examples/sentence_transformers.rs](rust/lancedb/examples/sentence_transformers.rs)
- [rust/lancedb/src/embeddings.rs](rust/lancedb/src/embeddings.rs)
- [rust/lancedb/src/embeddings/bedrock.rs](rust/lancedb/src/embeddings/bedrock.rs)
- [rust/lancedb/src/embeddings/openai.rs](rust/lancedb/src/embeddings/openai.rs)
- [rust/lancedb/src/embeddings/sentence_transformers.rs](rust/lancedb/src/embeddings/sentence_transformers.rs)
- [rust/lancedb/src/polars_arrow_convertors.rs](rust/lancedb/src/polars_arrow_convertors.rs)
- [rust/lancedb/tests/embedding_registry_test.rs](rust/lancedb/tests/embedding_registry_test.rs)

</details>



## Purpose and Scope

Embedding functions in LanceDB provide automatic vector generation from source data during table operations. Rather than requiring users to manually compute embeddings before inserting data, embedding functions allow you to define how embeddings should be generated, and LanceDB will automatically apply them when data is added to the table.

This document covers the embedding function registry, configuration storage in table schemas, and the execution pipeline that generates vectors during data ingestion. It details the implementation across Python, Node.js, and the Rust core.

Sources: [rust/lancedb/src/embeddings.rs:31-40](), [python/python/lancedb/embeddings/base.py:16-27]()

## System Architecture

The embedding system bridges high-level user data (Natural Language Space) to machine-readable vectors (Code Entity Space) through a structured registry and execution pipeline.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["User Input (Text/Images)"]
        Query["Search Query"]
    end

    subgraph "Code Entity Space (Python/Node.js)"
        Registry["EmbeddingFunctionRegistry"]
        Base["EmbeddingFunction (Base Class)"]
        Config["EmbeddingFunctionConfig"]
        
        subgraph "Providers"
            OpenAI["OpenAIEmbeddings"]
            HF["SentenceTransformerEmbeddings"]
            Ollama["OllamaEmbeddings"]
            Bedrock["BedRockText"]
            Voyage["VoyageAIEmbeddingFunction"]
        end
    end

    subgraph "LanceDB Core (Rust)"
        RustRegistry["EmbeddingRegistry (Trait)"]
        MemReg["MemoryRegistry"]
        WithEmbed["WithEmbeddings (RecordBatchReader)"]
        EmbedDef["EmbeddingDefinition"]
    end

    Input --> Base
    Query --> Base
    Base --> Registry
    Registry --> Config
    Config --> EmbedDef
    EmbedDef --> RustRegistry
    RustRegistry --> MemReg
    MemReg --> WithEmbed
    OpenAI -.-> Base
    HF -.-> Base
    Voyage -.-> Base
```

**Diagram: Embedding Function System Architecture**

The system architecture is divided into language-specific registries that interface with the Rust core:
- **Registry Layer**: Manages available embedding function providers and handles variable resolution for sensitive keys like API tokens [python/python/lancedb/embeddings/registry.py:14-20](), [nodejs/lancedb/embedding/registry.ts:7-17]().
- **Provider Layer**: Concrete implementations for OpenAI, HuggingFace, Bedrock, VoyageAI, etc. [python/python/lancedb/embeddings/openai.py:17](), [python/python/lancedb/embeddings/voyageai.py:162](), [rust/lancedb/src/embeddings/openai.rs:5]().
- **Execution Layer**: Applies embedding functions during data ingestion via wrappers like `WithEmbeddings` in Rust [rust/lancedb/src/embeddings.rs:130-133]() or `_append_vector_columns` in Python [python/python/lancedb/table.py:482-490]().

Sources: [rust/lancedb/src/embeddings.rs:45-56](), [python/python/lancedb/embeddings/base.py:16-27](), [python/python/lancedb/table.py:482-535]()

## Implementation Details

### Rust Core Registry and Trait

In the Rust core, the `EmbeddingFunction` trait defines the interface for all embedding logic.

| Method | Description |
|--------|-------------|
| `compute_source_embeddings` | Applied to a column of input data to produce embeddings [rust/lancedb/src/embeddings.rs:53](). |
| `compute_query_embeddings` | Specifically for user queries during search [rust/lancedb/src/embeddings.rs:55](). |
| `source_type` / `dest_type` | Returns Arrow `DataType` for input and output [rust/lancedb/src/embeddings.rs:48-51](). |

The `MemoryRegistry` provides an in-memory implementation of the `EmbeddingRegistry` trait, using an `Arc<RwLock<HashMap<...>>>` to store functions [rust/lancedb/src/embeddings.rs:93-95]().

Sources: [rust/lancedb/src/embeddings.rs:45-56](), [rust/lancedb/src/embeddings.rs:93-113]()

### Python Registry and Pydantic Integration

The Python implementation leverages Pydantic for schema definition and validation.

```mermaid
graph LR
    subgraph "Python Entities"
        PydanticModel["LanceModel"]
        SourceField["EmbeddingFunction.SourceField()"]
        VectorField["EmbeddingFunction.VectorField()"]
    end

    subgraph "Processing"
        Registry["EmbeddingFunctionRegistry"]
        Parse["parse_functions()"]
        Metadata["Schema Metadata"]
    end

    PydanticModel --> SourceField
    PydanticModel --> VectorField
    SourceField --> Metadata
    VectorField --> Metadata
    Metadata --> Parse
    Parse --> Registry
```

**Diagram: Pydantic to Schema Metadata Mapping**

- **`EmbeddingFunction.SourceField()`**: Creates a Pydantic Field that annotates the source column [python/python/lancedb/embeddings/base.py:176-181]().
- **`EmbeddingFunction.VectorField()`**: Annotates the target vector column [python/python/lancedb/embeddings/base.py:183-188]().
- **`EmbeddingFunctionRegistry.get_table_metadata()`**: Converts a list of `EmbeddingFunctionConfig` into Arrow schema metadata [python/python/lancedb/embeddings/registry.py:148-155]().

Sources: [python/python/lancedb/embeddings/base.py:176-188](), [python/python/lancedb/embeddings/registry.py:148-173]()

### Node.js Embedding API

The Node.js SDK provides a `LanceSchema` helper to define embedding functions declaratively.

- **`LanceSchema()`**: Accepts a record of fields where values can be results of `func.sourceField()` or `func.vectorField()` [nodejs/lancedb/embedding/index.ts:41-43]().
- **`resolveVariables()`**: Handles `$var:` syntax to prevent hardcoding sensitive API keys in the serialized schema [nodejs/lancedb/embedding/embedding_function.ts:91-123]().

Sources: [nodejs/lancedb/embedding/index.ts:41-68](), [nodejs/lancedb/embedding/embedding_function.ts:91-123]()

## Supported Providers

LanceDB supports a wide range of embedding providers through specialized classes:

| Provider | Python Class | Rust Module |
|----------|--------------|-------------|
| **OpenAI** | `OpenAIEmbeddings` [python/python/lancedb/embeddings/openai.py:17]() | `lancedb::embeddings::openai` [rust/lancedb/src/embeddings/openai.rs]() |
| **Cohere** | `CohereEmbeddingFunction` [python/python/lancedb/embeddings/cohere.py:16]() | - |
| **HuggingFace** | `SentenceTransformerEmbeddings` [python/python/lancedb/embeddings/sentence_transformers.py:16]() | `lancedb::embeddings::sentence_transformers` [rust/lancedb/src/embeddings/sentence_transformers.rs]() |
| **AWS Bedrock** | `BedRockText` [python/python/lancedb/embeddings/bedrock.py:16]() | `lancedb::embeddings::bedrock` [rust/lancedb/src/embeddings/bedrock.rs]() |
| **Ollama** | `OllamaEmbeddings` [python/python/lancedb/embeddings/ollama.py:16]() | - |
| **VoyageAI** | `VoyageAIEmbeddingFunction` [python/python/lancedb/embeddings/voyageai.py:162]() | - |
| **Jina AI** | `JinaEmbeddings` [python/python/lancedb/embeddings/jinaai.py:16]() | - |

Sources: [python/python/lancedb/embeddings/__init__.py:6-23](), [rust/lancedb/src/embeddings.rs:4-11]()

## Execution Pipeline

### Data Ingestion Flow

When data is added via `Table.add()`, the system checks for missing vectors.

1. **`_append_vector_columns`**: In Python, this function iterates through batches. If a vector column is missing or contains nulls, it triggers the embedding function [python/python/lancedb/table.py:482-535]().
2. **`compute_source_embeddings_with_retry`**: Executes the actual embedding logic with exponential backoff [python/python/lancedb/embeddings/base.py:136-148]().
3. **`WithEmbeddings`**: In Rust, this wrapper around a `RecordBatchReader` applies embeddings in parallel using scoped threads if multiple functions are defined [rust/lancedb/src/embeddings.rs:130-133](), [rust/lancedb/src/embeddings.rs:200-210]().

Sources: [python/python/lancedb/table.py:482-535](), [rust/lancedb/src/embeddings.rs:130-142](), [python/python/lancedb/embeddings/base.py:136-148]()

### Sensitive Key Handling

To ensure security, sensitive keys (like `api_key`) cannot be hardcoded in the configuration.

- **`sensitive_keys()`**: Embedding functions define which keys are sensitive [python/python/lancedb/embeddings/base.py:88-94](), [python/python/lancedb/embeddings/openai.py:58-59]().
- **Variable Resolution**: Users must use the `$var:NAME` syntax. The registry resolves these at runtime using `registry.set_var("NAME", "VALUE")` [python/python/lancedb/embeddings/base.py:47-86](), [nodejs/lancedb/embedding/embedding_function.ts:91-123]().

Sources: [python/python/lancedb/embeddings/base.py:47-94](), [nodejs/lancedb/embedding/embedding_function.ts:91-123](), [python/python/tests/test_embeddings.py:84-134]()

## Error Handling

LanceDB provides configurable behavior for "bad" vectors (e.g., when an embedding API returns `NaN` or `None`):

- **`on_bad_vectors`**: Options include `"error"` (default), `"drop"`, `"fill"`, or `"null"` [python/python/lancedb/table.py:539-543]().
- **`_handle_bad_vectors`**: Internal utility that implements the dropping or filling logic for jagged or invalid arrays [python/python/lancedb/table.py:539-600]().

Sources: [python/python/lancedb/table.py:539-600](), [python/python/tests/test_embeddings.py:179-220]()

---

# Page: Data Validation and Type Safety

# Data Validation and Type Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/__test__/arrow.test.ts](nodejs/__test__/arrow.test.ts)
- [nodejs/__test__/sanitize.test.ts](nodejs/__test__/sanitize.test.ts)
- [nodejs/lancedb/arrow.ts](nodejs/lancedb/arrow.ts)
- [nodejs/lancedb/sanitize.ts](nodejs/lancedb/sanitize.ts)
- [python/python/lancedb/pydantic.py](python/python/lancedb/pydantic.py)
- [python/python/tests/test_pydantic.py](python/python/tests/test_pydantic.py)

</details>



## Purpose and Scope

This document describes the type validation and safety mechanisms in LanceDB, focusing on how the system ensures data integrity across language boundaries and storage operations. The type system is built on Apache Arrow's columnar type system and includes validation, inference, and sanitization layers to handle data from multiple languages (Python, Node.js, Java) while maintaining consistency with the Lance storage format.

LanceDB leverages Pydantic in Python and a custom sanitization pipeline in Node.js to bridge high-level language types with the underlying Arrow-based storage engine.

## Type System Foundation

LanceDB's type safety is built on Apache Arrow's comprehensive type system, which provides a language-agnostic representation of columnar data. The type system enforces consistency across the entire data pipeline, from ingestion through storage to query results.

### Arrow Type Hierarchy

```mermaid
graph TB
    DataType["DataType<br/>(Base Type)"]
    
    Primitive["Primitive Types"]
    Nested["Nested Types"]
    Temporal["Temporal Types"]
    Special["Special Types"]
    
    DataType --> Primitive
    DataType --> Nested
    DataType --> Temporal
    DataType --> Special
    
    Primitive --> Int["Int<br/>(Int8, Int16, Int32, Int64)"]
    Primitive --> Uint["Uint<br/>(Uint8, Uint16, Uint32, Uint64)"]
    Primitive --> Float["Float<br/>(Float16, Float32, Float64)"]
    Primitive --> Bool["Bool"]
    Primitive --> Binary["Binary/LargeBinary"]
    Primitive --> Utf8["Utf8/LargeUtf8"]
    
    Nested --> List["List<br/>(Variable-size list)"]
    Nested --> FixedSizeList["FixedSizeList<br/>(Vector columns)"]
    Nested --> Struct["Struct<br/>(Nested objects)"]
    Nested --> Map["Map_"]
    Nested --> Union["Union<br/>(Dense/Sparse)"]
    
    Temporal --> Date["Date_<br/>(Day, Millisecond)"]
    Temporal --> Time["Time<br/>(Second, Milli, Micro, Nano)"]
    Temporal --> Timestamp["Timestamp<br/>(Second, Milli, Micro, Nano)"]
    Temporal --> Duration["Duration"]
    Temporal --> Interval["Interval"]
    
    Special --> Null["Null"]
    Special --> Dictionary["Dictionary<br/>(Dictionary encoding)"]
    Special --> FixedSizeBinary["FixedSizeBinary"]
    Special --> Decimal["Decimal"]
```

**Sources:** [nodejs/lancedb/arrow.ts:4-48](), [nodejs/lancedb/sanitize.ts:14-75]()

### Type System Integration Points

```mermaid
graph LR
    UserData["User Data<br/>(JS objects, Arrow tables)"]
    TypeInference["Type Inference<br/>inferType()"]
    TypeValidation["Type Validation<br/>sanitizeType()"]
    SchemaValidation["Schema Validation<br/>sanitizeSchema()"]
    ArrowData["Arrow RecordBatch<br/>(Validated data)"]
    
    UserData --> TypeInference
    TypeInference --> TypeValidation
    TypeValidation --> SchemaValidation
    SchemaValidation --> ArrowData
    
    ExplicitSchema["Explicit Schema<br/>(User-provided)"]
    ExplicitSchema --> SchemaValidation
```

**Sources:** [nodejs/lancedb/arrow.ts:419-504](), [nodejs/lancedb/sanitize.ts:504-529]()

## Pydantic Integration (Python)

In Python, LanceDB uses Pydantic to provide a developer-friendly interface for schema definition and data validation. The `LanceModel` class (extending `pydantic.BaseModel`) allows users to define schemas using standard Python type hints.

### Vector Type Extensions

LanceDB provides specialized Pydantic types to represent vector data, which are mapped to Arrow `FixedSizeList` types.

*   **`Vector(dim, value_type, nullable)`**: Represents a single vector of fixed dimension [python/python/lancedb/pydantic.py:69-153]().
*   **`MultiVector(dim, value_type, nullable)`**: Represents a list of vectors (e.g., for ColPali), mapped to a nested list structure [python/python/lancedb/pydantic.py:166-240]().

### Python Schema Mapping

The `pydantic_to_schema` function converts Pydantic models into `pyarrow.Schema` objects [python/python/lancedb/pydantic.py:16-28]().

| Python/Pydantic Type | Arrow Type | Nullable |
| :--- | :--- | :--- |
| `int` | `pa.int64()` | No |
| `str` | `pa.utf8()` | No |
| `Optional[str]` | `pa.utf8()` | Yes |
| `list[float]` | `pa.list_(pa.float64())` | No |
| `datetime.date` | `pa.date32()` | No |
| `datetime.datetime` | `pa.timestamp("us")` | No |
| `Vector(dim)` | `pa.list_(pa.float32(), dim)` | Yes (default) |

**Sources:** [python/python/lancedb/pydantic.py:4-240](), [python/python/tests/test_pydantic.py:23-80]()

## Bad Vector Handling

When ingesting vector data, LanceDB provides configurable modes for handling "bad" vectors (e.g., vectors with wrong dimensions, containing NaNs, or nulls when not allowed).

The `OnBadVectorsType` literal defines the supported behaviors [python/python/lancedb/types.py:14-14]():
*   **`error`**: Raise an exception and abort the operation.
*   **`drop`**: Silently remove the row containing the bad vector.
*   **`fill`**: Replace the bad vector with a default fill value.
*   **`null`**: Replace the bad vector with a null value (requires nullable column).

**Sources:** [python/python/lancedb/types.py:14-14]()

## Node.js Sanitization Pipeline

The Node.js SDK implements a robust sanitization layer in `sanitize.ts`. This is necessary because `arrow-js` uses `instanceof` checks which fail if the user's Arrow library instance differs from the one bundled with LanceDB [nodejs/lancedb/sanitize.ts:4-10]().

### Type Sanitization Architecture

```mermaid
graph TB
    ExternalArrow["External Arrow Type<br/>(User's version)"]
    
    ExtractTypeId["Extract typeId"]
    SwitchType["Switch on typeId"]
    
    SimpleTypes["Simple Types<br/>(Null, Binary, Utf8, Bool)"]
    ParameterizedTypes["Parameterized Types<br/>(Int, Float, Decimal)"]
    TemporalTypes["Temporal Types<br/>(Date, Time, Timestamp)"]
    ContainerTypes["Container Types<br/>(List, Struct, Union)"]
    
    SimpleCtor["Direct constructor"]
    ExtractParams["Extract parameters"]
    RecurseSanitize["Recursively sanitize"]
    
    InternalArrow["Internal Arrow Type<br/>(LanceDB's version)"]
    
    ExternalArrow --> ExtractTypeId
    ExtractTypeId --> SwitchType
    
    SwitchType --> SimpleTypes
    SwitchType --> ParameterizedTypes
    SwitchType --> TemporalTypes
    SwitchType --> ContainerTypes
    
    SimpleCtor --> InternalArrow
    ExtractParams --> InternalArrow
    RecurseSanitize --> InternalArrow
```

**Sources:** [nodejs/lancedb/sanitize.ts:328-455]()

### Schema and Metadata Sanitization

The pipeline ensures that schemas and metadata are converted to standard internal formats:
*   **`sanitizeSchema()`**: Validates the presence of fields and recurses into each field [nodejs/lancedb/sanitize.ts:504-529]().
*   **`sanitizeField()`**: Checks for `name`, `type`, and `nullable` properties, then sanitizes the type [nodejs/lancedb/sanitize.ts:457-495]().
*   **`sanitizeMetadata()`**: Ensures metadata is a `Map<string, string>` [nodejs/lancedb/sanitize.ts:91-108]().

**Sources:** [nodejs/lancedb/sanitize.ts:91-529]()

## Type Inference System

When no explicit schema is provided, LanceDB automatically infers types from JavaScript values.

### Type Inference Rules

```mermaid
graph TB
    Value["Input Value"]
    
    CheckBigInt["bigint?"]
    CheckNumber["number?"]
    CheckString["string?"]
    CheckBoolean["boolean?"]
    CheckBuffer["Buffer?"]
    CheckArray["Array?"]
    CheckObject["Object?"]
    
    Value --> CheckBigInt
    CheckBigInt -->|yes| Int64["Int64"]
    CheckBigInt -->|no| CheckNumber
    CheckNumber -->|yes| Float64["Float64"]
    CheckNumber -->|no| CheckString
    CheckString -->|yes| DictCheck["dictionaryEncodeStrings?"]
    DictCheck -->|yes| Dictionary["Dictionary<Utf8, Int32>"]
    DictCheck -->|no| Utf8["Utf8"]
    CheckString -->|no| CheckBoolean
    CheckBoolean -->|yes| Bool["Bool"]
    CheckBoolean -->|no| CheckBuffer
    CheckBuffer -->|yes| Binary["Binary"]
    CheckBuffer -->|no| CheckArray
    CheckArray -->|yes| VectorCheck["Vector column?"]
    VectorCheck -->|yes| FixedSizeList["FixedSizeList<Float32>"]
    VectorCheck -->|no| ListCheck["Infer element type"]
    ListCheck --> List["List<T>"]
    CheckArray -->|no| CheckObject
    CheckObject -->|yes| Struct["Struct"]
    CheckObject -->|no| Undefined["undefined"]
```

**Sources:** [nodejs/lancedb/arrow.ts:569-626]()

### Vector Column Detection

LanceDB automatically detects vector columns by examining field names. Columns with names containing "vector" or "embedding" (case-insensitive) are treated as fixed-size list arrays [nodejs/lancedb/arrow.ts:62-65]().

| Column Name Pattern | Detected Type | Element Type |
| :--- | :--- | :--- |
| `*vector*` | `FixedSizeList` | `Float32` (default) or `Uint8` (for `Uint8Array`) |
| `*embedding*` | `FixedSizeList` | `Float32` (default) or `Uint8` (for `Uint8Array`) |

**Sources:** [nodejs/lancedb/arrow.ts:62-65](), [nodejs/lancedb/arrow.ts:607-621]()

## Data Validation Pipeline

The complete data validation pipeline ensures that data is properly validated and typed before persistence.

### End-to-End Validation Flow

```mermaid
sequenceDiagram
    participant User as User Code
    participant Make as makeArrowTable()
    participant Infer as inferSchema()
    participant Sanitize as Sanitization Layer
    participant Transpose as transposeData()
    participant Validate as makeVector()
    participant Arrow as Arrow Table
    
    User->>Make: Records + Options
    
    alt Schema provided
        Make->>Sanitize: Sanitize schema
        Sanitize->>Make: Validated schema
    else No schema
        Make->>Infer: Infer from data
        Infer->>Sanitize: Sanitize inferred types
        Sanitize->>Infer: Validated types
        Infer->>Make: Inferred schema
    end
    
    Make->>Transpose: For each field
    Transpose->>Validate: Extract column values
    
    alt Type specified
        Validate->>Validate: Validate against type
    else No type
        Validate->>Validate: Infer from values
    end
    
    Validate->>Transpose: Validated Vector
    Transpose->>Make: All columns
    Make->>Arrow: Create Table
    Arrow->>User: Validated table
```

**Sources:** [nodejs/lancedb/arrow.ts:373-417](), [nodejs/lancedb/arrow.ts:419-504](), [nodejs/lancedb/arrow.ts:671-709]()

### Validation Error Handling

The validation pipeline provides detailed error messages at each stage:

| Validation Stage | Error Conditions | Error Message |
| :--- | :--- | :--- |
| Schema parsing | Missing fields | "Expected a Schema but object was null/undefined" |
| Field validation | Invalid field | "The field passed in is missing a `type`/`name`/`nullable` property" |
| Type inference | Ambiguous type | "Failed to infer data type for field {path}" |
| Type mismatch | Inconsistent types | "Previously inferred type {A} but found {B}" |

**Sources:** [nodejs/lancedb/arrow.ts:432-458](), [nodejs/lancedb/sanitize.ts:462-495]()

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nodejs.yml](.github/workflows/nodejs.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [java/pom.xml](java/pom.xml)
- [nodejs/package-lock.json](nodejs/package-lock.json)
- [python/Cargo.toml](python/Cargo.toml)
- [python/pyproject.toml](python/pyproject.toml)

</details>



This document describes the complete build, packaging, and distribution system for LanceDB across all supported platforms and languages. LanceDB maintains a complex multi-language architecture where Python and Node.js bindings wrap a shared Rust core, requiring coordinated builds and synchronized versioning across multiple package managers and platforms.

For information about the multi-language FFI architecture, see [Multi-Language Design](#2.1). For details on individual language SDK implementations, see [Language Bindings](#3).

## Build System Architecture

LanceDB uses a Cargo workspace-based build system that produces native packages for three language ecosystems: Rust (via crates.io), Python (via PyPI), and Node.js (via NPM).

### Workspace Structure

The workspace manages the relationship between the core Rust library and the language-specific FFI crates.

```mermaid
graph TB
    ROOT["Cargo workspace root<br/>(Cargo.toml)"]
    RUST["rust/lancedb/Cargo.toml<br/>Core Rust crate"]
    PYTHON["python/Cargo.toml<br/>lancedb-python<br/>(Part of workspace)"]
    NODEJS["nodejs/Cargo.toml<br/>NAPI bindings<br/>(Part of workspace)"]
    
    LANCE["lance-* crates<br/>(v11.0.0-beta.13)"]
    
    ROOT -->|"members"| RUST
    ROOT -->|"members"| NODEJS
    ROOT -->|"members"| PYTHON
    
    RUST --> LANCE
    PYTHON --> RUST
    NODEJS --> RUST
    
    style ROOT stroke-dasharray: 5 5
```

**Sources:** [Cargo.toml:1-3](), [python/Cargo.toml:1-2](), [python/Cargo.toml:21](), [nodejs/package-lock.json:2-3]()

The workspace defines shared dependencies and configurations:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `edition` | "2024" | Rust edition for all crates [Cargo.toml:6]() |
| `rust-version` | "1.91.0" | Minimum Rust version [Cargo.toml:13]() |
| `resolver` | "2" | Cargo feature resolver version [Cargo.toml:3]() |

Key workspace features:
- **Shared dependencies**: Arrow (v58.0.0), DataFusion (v54.0.0), and `lance-*` crates (v11.0.0-beta.13) use workspace versions [Cargo.toml:16-50]().
- **Profile inheritance**: `[profile.ci]` used across all CI builds to optimize binary size and cache reuse [Cargo.toml:70-82]().

### Dependency Management

Language bindings depend on the core `lancedb` crate and specialized FFI libraries.

```mermaid
graph TB
    subgraph "Language Binding Crates"
        PY_CRATE["python/Cargo.toml<br/>lancedb-python"]
        NODE_CRATE["nodejs/Cargo.toml<br/>@lancedb/lancedb"]
    end
    
    subgraph "Core Dependencies"
        LANCEDB["lancedb (Core)<br/>rust/lancedb"]
        LANCE_CORE["lance-core"]
        LANCE_NS["lance-namespace"]
    end
    
    subgraph "FFI Frameworks"
        PYO3["pyo3<br/>abi3-py310"]
        NAPI["@napi-rs/cli"]
    end
    
    PY_CRATE --> LANCEDB
    PY_CRATE --> PYO3
    NODE_CRATE --> LANCEDB
    NODE_CRATE --> NAPI
    LANCEDB --> LANCE_CORE
    LANCEDB --> LANCE_NS
```

**Sources:** [python/Cargo.toml:21-29](), [Cargo.toml:16-25](), [nodejs/package-lock.json:30]()

## Python Package Distribution

Python wheels are built using `maturin`, which handles `pyo3` compilation and metadata generation. The package `lancedb` contains a native extension named `_lancedb`.

### Build System: Maturin
The Python build is configured in `python/pyproject.toml` and `python/Cargo.toml`.
- **Module Name**: `lancedb._lancedb` [python/pyproject.toml:103]()
- **Python Source**: Located in `python` directory [python/pyproject.toml:102]()
- **Build Backend**: `maturin>=1.4` [python/pyproject.toml:106-107]()

### Compatibility and Standards
- **Python Version**: Requires `python >= 3.10` [python/pyproject.toml:19]().
- **ABI**: Uses PyO3's `abi3-py310` feature for stable ABI compatibility [python/Cargo.toml:29]().
- **Dependencies**: Includes `pyarrow>=16`, `numpy>=1.24.0`, and `pydantic>=1.10` [python/pyproject.toml:5-14]().

For details, see [Python Package Distribution](#9.2).

## Node.js Package Distribution

Node.js native addons are built using `napi-rs`, producing platform-specific `.node` binaries.

### NAPI-RS Configuration
- **Binary Name**: `@lancedb/lancedb` [nodejs/package-lock.json:2]()
- **Targets**: Supports multiple platforms including `aarch64-apple-darwin`, `x86_64-unknown-linux-gnu`, and `x86_64-pc-windows-msvc` [.github/workflows/npm-publish.yml:40-123]().
- **Node Version**: Requires `node >= 18` [nodejs/package-lock.json:51]().

### Package Structure
The Node.js distribution uses a main package (`@lancedb/lancedb`) and optional dependencies for specific runtimes.
- **Package Name**: `@lancedb/lancedb` [nodejs/package-lock.json:8]()
- **Peer Dependencies**: Requires `apache-arrow` between v15.0.0 and v18.1.0 [nodejs/package-lock.json:59]().

For details, see [Node.js Package Distribution](#9.3).

## Platform-Specific Packaging

LanceDB maintains a multi-platform build matrix to ensure performance across diverse environments.

| Platform | Target Triple | Architecture |
|----------|---------------|--------------|
| macOS | `aarch64-apple-darwin` | Apple Silicon [.github/workflows/npm-publish.yml:40]() |
| Linux | `x86_64-unknown-linux-gnu` | Intel/AMD Glibc [.github/workflows/npm-publish.yml:77]() |
| Linux (musl) | `x86_64-unknown-linux-musl` | Alpine/Static [.github/workflows/npm-publish.yml:91]() |
| Windows | `x86_64-pc-windows-msvc` | Intel/AMD MSVC [.github/workflows/npm-publish.yml:53]() |

For details, see [Platform-Specific Packaging](#9.4).

## Version Management System

LanceDB synchronizes version numbers across Rust, Python, Node.js, and Java.

### Synchronization
- **Rust/Python**: Version `0.38.0-beta.0` [python/Cargo.toml:3]().
- **Java**: Parent POM version `0.38.0-beta.0` [java/pom.xml:9]().
- **Node.js**: Version `0.38.0-beta.0` [nodejs/package-lock.json:9]().

For details, see [Version Management](#9.6).

## CI/CD Workflows

GitHub Actions automate the build, test, and release pipeline.

- **Rust Workflow**: Lints, dependency checks (`cargo-deny`), and cross-platform testing [ .github/workflows/rust.yml:1-210]().
- **Python Workflow**: Ruff formatting, pyright type checking, and wheel building for Linux, Mac, and Windows [.github/workflows/python.yml:1-231]().
- **Node.js Workflow**: NAPI-RS build and testing across Node 18/20 [.github/workflows/nodejs.yml:1-212]().
- **Publishing**: Automated publishing to PyPI [.github/workflows/pypi-publish.yml:1-197]() and NPM [.github/workflows/npm-publish.yml:1-167]().

For details, see [CI/CD Workflows](#9.5).

**Sources:** [Cargo.toml:1-82](), [python/Cargo.toml:1-52](), [python/pyproject.toml:1-146](), [java/pom.xml:1-174](), [nodejs/package-lock.json:1-66](), [.github/workflows/npm-publish.yml:1-125]()

---

# Page: Workspace Architecture

# Workspace Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [java/pom.xml](java/pom.xml)
- [nodejs/package-lock.json](nodejs/package-lock.json)
- [python/Cargo.toml](python/Cargo.toml)

</details>



This document describes the Cargo workspace structure, dependency management strategy, and multi-language build system that coordinates the Rust, Python, Node.js, and Java implementations of LanceDB.

## Workspace Overview

LanceDB uses a monorepo structure with a Cargo workspace at its root that coordinates language implementations while maintaining synchronized versioning and shared dependencies.

### Repository Structure

The following diagram illustrates the relationship between the root workspace and its constituent components.

**Workspace Component Map**
```mermaid
graph TB
    subgraph "Repository Root"
        ROOT["Cargo.toml<br/>Workspace Root"]
        CONFIG[".cargo/config.toml<br/>Linker/Flags"]
        LOCK["Cargo.lock<br/>Unified Lock File"]
    end
    
    subgraph "Workspace Members"
        LANCEDB["rust/lancedb/<br/>Core Library"]
        NODEJS_NATIVE["nodejs/<br/>NAPI Native Addon"]
        PYTHON_NATIVE["python/<br/>PyO3 Native Module"]
    end
    
    subgraph "Independent Build Systems"
        JAVA["java/<br/>Maven Project"]
    end
    
    ROOT --> LANCEDB
    ROOT --> NODEJS_NATIVE
    ROOT --> PYTHON_NATIVE
    
    LANCEDB -->|"git dependency"| LANCE_REPO["lance-format/lance"]
    NODEJS_NATIVE --> LANCEDB
    PYTHON_NATIVE --> LANCEDB
```

**Sources:** [Cargo.toml:1-5](), [python/Cargo.toml:21-21](), [nodejs/package-lock.json:2-9]()

## Cargo Workspace Configuration

The root workspace is defined in `Cargo.toml` and manages members including `rust/lancedb` (the core library), `python` (the PyO3 module), and `nodejs` (the NAPI native addon). All members share a common resolver version.

### Workspace Members

| Member | Path | Type | Purpose |
|--------|------|------|---------|
| `lancedb` | `rust/lancedb/` | Library crate | Core Rust implementation |
| `lancedb-python` | `python/` | CDylib crate | Python bindings via PyO3/Maturin |
| `lancedb-nodejs` | `nodejs/` | CDylib crate | Node.js native addon via NAPI |

**Sources:** [Cargo.toml:1-3](), [python/Cargo.toml:1-15]()

### Shared Metadata

The workspace defines common package metadata inherited by all member crates to ensure consistency in authorship, licensing, and Rust version requirements.

```toml
[workspace.package]
edition = "2024"
authors = ["LanceDB Devs <dev@lancedb.com>"]
license = "Apache-2.0"
repository = "https://github.com/lancedb/lancedb"
rust-version = "1.91.0"
```

**Sources:** [Cargo.toml:5-13]()

## Dependency Management

### Lance Ecosystem Integration

The workspace depends heavily on the `lance` ecosystem. These dependencies are pinned to specific versions (currently `11.0.0-beta.13`) and sourced directly from the `lance-format/lance` Git repository to ensure tight integration with the underlying storage format.

**Lance Dependency Tree**
```mermaid
graph LR
    subgraph "LanceDB Workspace"
        LANCEDB_CRATE["rust/lancedb"]
    end
    
    subgraph "Lance Git Dependencies (v11.0.0-beta.13)"
        LANCE["lance"]
        LANCE_CORE["lance-core"]
        LANCE_INDEX["lance-index"]
        LANCE_TABLE["lance-table"]
        LANCE_DF["lance-datafusion"]
        LANCE_NS["lance-namespace"]
        LANCE_ENC["lance-encoding"]
    end
    
    LANCEDB_CRATE --> LANCE
    LANCEDB_CRATE --> LANCE_CORE
    LANCEDB_CRATE --> LANCE_INDEX
    LANCEDB_CRATE --> LANCE_TABLE
    LANCEDB_CRATE --> LANCE_DF
    LANCEDB_CRATE --> LANCE_NS
    LANCEDB_CRATE --> LANCE_ENC
```

**Sources:** [Cargo.toml:15-29]()

### Core External Dependencies

The workspace centralizes versions for critical shared dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `arrow` | 58.0.0 | In-memory columnar format |
| `datafusion` | 54.0.0 | Query execution engine |
| `object_store` | 0.13.2 | Storage abstraction layer |
| `moka` | 0.12 | Caching layer with async support |
| `snafu` | 0.8 | Error handling and context |

**Sources:** [Cargo.toml:32-64]()

## Build Profiles and Linker Settings

### Linker and Target Optimization

The `.cargo/config.toml` file defines specific `rustflags` and linker settings for different architectures to optimize performance and ensure compatibility.

*   **Linux x86_64**: Enables `target-cpu=haswell` with `avx2`, `fma`, and `f16c` for vectorized operations [ .cargo/config.toml:31-32]().
*   **macOS Apple Silicon**: Optimizes for `apple-m1` with `neon`, `fp16`, `fhm`, and `dotprod` features [ .cargo/config.toml:41-42]().
*   **Windows MSVC**: Enforces `+crt-static` to avoid library-not-found errors on systems missing the C runtime [ .cargo/config.toml:46-47]().
*   **Linux AArch64 Musl**: Specifies the `aarch64-linux-musl-gcc` linker [ .cargo/config.toml:37-38]().

### Profile Configurations

The workspace uses distinct profiles for development, release, and CI:

*   **Release**: Uses `lto = "fat"` and `codegen-units = 1` for maximum runtime performance [ .cargo/config.toml:1-3]().
*   **CI**: Inherits from `dev` but disables debug info and incremental compilation for dependencies to improve cache reuse and reduce binary size [ Cargo.toml:70-83]().

**Sources:** [ .cargo/config.toml:1-52](), [Cargo.toml:70-82]()

## Multi-Language Build Coordination

### Node.js Native Addon

The Node.js implementation uses `napi-rs` to create bindings. The `nodejs/package-lock.json` defines supported CPUs (`x64`, `arm64`) and OSs (`darwin`, `linux`, `win32`) for the native modules. It maintains peer dependencies for `apache-arrow` versions 15 through 18.

**Sources:** [nodejs/package-lock.json:2-19](), [nodejs/package-lock.json:57-59]()

### Python Package Distribution

Python bindings are managed via `maturin` and `pyo3`. The `python/Cargo.toml` defines the `_lancedb` extension module as a `cdylib`. It enables `abi3-py310` for stable ABI compatibility across Python versions.

**Sources:** [python/Cargo.toml:13-15](), [python/Cargo.toml:29-29]()

### Java Maven Project

The Java SDK is managed as a Maven project independent of the Cargo workspace. It uses a parent POM to manage dependencies like `arrow-vector`, `arrow-c-data`, and `lance-core`.

**Sources:** [java/pom.xml:1-12](), [java/pom.xml:63-96]()

### Dependency Resolution

The `Cargo.lock` file serves as the source of truth for all Rust dependencies across the workspace, ensuring that the `lancedb` core, the `python` bindings, and the `nodejs` bindings use identical versions of shared crates like `arrow` and `datafusion`.

**Sources:** [Cargo.lock:1-235]()

## Workspace Best Practices

### Clippy and Linting

The workspace enforces a strict set of Clippy lints via `.cargo/config.toml` to maintain code quality. This includes denying `dbg_macro` and requiring explicit `use_self` while allowing `multiple-crate-versions` which is often unavoidable in large workspaces.

**Sources:** [ .cargo/config.toml:12-29]()

---

# Page: Python Package Distribution

# Python Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_linux_wheel/action.yml](.github/workflows/build_linux_wheel/action.yml)
- [.github/workflows/build_mac_wheel/action.yml](.github/workflows/build_mac_wheel/action.yml)
- [.github/workflows/build_windows_wheel/action.yml](.github/workflows/build_windows_wheel/action.yml)
- [.github/workflows/nodejs.yml](.github/workflows/nodejs.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/run_tests/action.yml](.github/workflows/run_tests/action.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [python/pyproject.toml](python/pyproject.toml)

</details>



This document describes the Python package distribution system for LanceDB, including the build configuration, dependency management, versioning strategy, and publishing workflow. This covers the specific build tools and processes used to create Python wheels from the Rust codebase and distribute them to PyPI.

For information about the overall build system architecture across all languages, see [Workspace Architecture](#9.1). For Node.js distribution, see [Node.js Package Distribution](#9.3). For platform-specific binary details, see [Platform-Specific Packaging](#9.4). For CI/CD workflows, see [CI/CD Workflows](#9.5).

## Package Configuration

The Python package is configured through `python/pyproject.toml` using the PEP 517/518 build system standards with Maturin as the build backend.

### Project Metadata

The package is published to PyPI as `lancedb`. Key project metadata includes:

| Property | Value | Source |
|----------|-------|--------|
| Package Name | `lancedb` | [python/pyproject.toml:2]() |
| Build Backend | `maturin` | [python/pyproject.toml:107]() |
| Min Python | `>=3.10` | [python/pyproject.toml:19]() |
| License | Apache-2.0 (LICENSE file) | [python/pyproject.toml:17]() |
| Repository | https://github.com/lancedb/lancedb | [python/pyproject.toml:44]() |

**Sources:** [python/pyproject.toml:1-44](), [python/pyproject.toml:105-107]()

### Python-Rust Module Mapping

```mermaid
graph TB
    subgraph "Python Package Structure"
        PyPackage["lancedb (Python Package)"]
        PyModules["python/lancedb/*.py"]
        RustModule["_lancedb (Native Extension)"]
    end
    
    subgraph "Maturin Build Configuration"
        MaturinConfig["maturin (pyproject.toml)"]
        SourceDir["python-source = 'python'"]
        ModuleName["module-name = 'lancedb._lancedb'"]
    end
    
    subgraph "Rust Crate"
        RustCrate["lancedb-python (python/Cargo.toml)"]
        LibDef["[lib] name = '_lancedb'"]
        CrateType["crate-type = ['cdylib']"]
    end
    
    PyPackage --> PyModules
    PyPackage --> RustModule
    
    MaturinConfig --> SourceDir
    MaturinConfig --> ModuleName
    
    RustCrate --> LibDef
    RustCrate --> CrateType
    
    LibDef --> RustModule
    
    style RustModule fill:#ffffff,stroke:#000000
    style PyModules fill:#ffffff,stroke:#000000
```

**Diagram: Python Package Structure and Native Module Configuration**

The native Rust extension is defined in `python/Cargo.toml` as a `cdylib` named `_lancedb`. Maturin maps this into the Python namespace as `lancedb._lancedb`.

**Sources:** [python/pyproject.toml:101-107](), [python/Cargo.toml:12-14]()

## Build System: Maturin and PyO3

### PyO3 ABI Stability

LanceDB uses PyO3's stable ABI (`abi3-py39`) to produce wheels compatible with Python 3.9+.

```mermaid
graph LR
    subgraph "PyO3 Configuration"
        PyO3Dep["pyo3 = '0.26'"]
        Features["features = ['extension-module', 'abi3-py39']"]
        BuildConfig["pyo3-build-config = '0.26'"]
    end
    
    subgraph "Build Outcome"
        SingleWheel["Single wheel per platform"]
        Compatibility["Supports Python 3.9 through 3.13+"]
    end
    
    PyO3Dep --> Features
    Features --> SingleWheel
    SingleWheel --> Compatibility
    BuildConfig --> Features
```

**Diagram: PyO3 Stable ABI Configuration**

The `abi3-py39` feature enables building a single wheel that works across multiple Python versions, significantly reducing the maintenance burden of the release matrix.

**Sources:** [python/Cargo.toml:27-31](), [python/Cargo.toml:40-43]()

## Dependencies

### Python Dependencies

The `pyproject.toml` defines mandatory and optional dependencies for the Python package:

- **Core**: `numpy`, `pyarrow>=16`, `pydantic>=1.10`, `tqdm`, `lance-namespace`. [python/pyproject.toml:5-14]()
- **Embeddings**: Optional support for `openai`, `sentence-transformers`, `torch`, `cohere`, `ollama`, etc. [python/pyproject.toml:80-98]()
- **Tests**: `pytest`, `pandas`, `polars`, `duckdb`, `datafusion`. [python/pyproject.toml:54-70]()

### Rust Dependencies

The native extension links against the workspace core:
- `lancedb`: Core Rust implementation. [python/Cargo.toml:19]()
- `arrow`: C-Data interface support via `pyarrow` feature. [python/Cargo.toml:16-17]()
- `pyo3-async-runtimes`: Bridging Python's `asyncio` with Rust's `tokio`. [python/Cargo.toml:33-37]()

**Sources:** [python/pyproject.toml:5-100](), [python/Cargo.toml:16-37]()

## Distribution Workflow

### Manylinux Standards and Variants

For Linux, LanceDB builds several wheel variants to balance performance and compatibility:

1.  **Standard `lancedb`**: Targets `manylinux_2_28` with `fp16kernels` enabled. [.github/workflows/pypi-publish.yml:36-40]()
2.  **`lancedb-compat`**: A variant for older x86_64 CPUs lacking AVX2 (compiled at `x86-64-v2` baseline). [.github/workflows/pypi-publish.yml:56-61]()
3.  **Arm64**: Native aarch64 builds on large Arm runners to handle memory-intensive Link-Time Optimization (LTO). [.github/workflows/pypi-publish.yml:43-48]()

### Build Matrix and CI

The CI environment utilizes a multi-platform matrix to ensure compatibility:

| Platform | Runner | Build Tool | Notes |
|----------|--------|------------|-------|
| Linux | `ubuntu-22.04` / `ubuntu-24.04-8x-arm64` | `maturin-action` | Uses Docker for Manylinux |
| macOS | `warp-macos-14-arm64-6x` | `maturin-action` | Targets `10.15` deployment |
| Windows | `windows-latest` | `maturin-action` | Uses `rust-lld` linker |

**Sources:** [.github/workflows/pypi-publish.yml:30-111](), [.github/workflows/build_linux_wheel/action.yml:50-84]()

### Publishing Process

The `pypi-publish` workflow is triggered by tags matching `v*`.

1.  **Build**: Wheels are generated for all matrix targets.
2.  **Artifact Upload**: Wheels are uploaded as GitHub artifacts. [.github/workflows/pypi-publish.yml:90-95]()
3.  **Repo Selection**: Based on the tag, the workflow chooses between PyPI (stable) or Cloudsmith/Fury (beta). [.github/workflows/pypi-publish.yml:176-183]()
4.  **Upload**: The final step uses `pypa/gh-action-pypi-publish` for the official PyPI release. [.github/workflows/pypi-publish.yml:211-215]()

**Sources:** [.github/workflows/pypi-publish.yml:1-215]()

## Version Management

Version alignment between the Python package and Rust crates is handled via `.bumpversion.toml`.

- **Source of Truth**: The version is managed in `python/Cargo.toml`. [.python/.bumpversion.toml:44-48]()
- **Dynamic PyPI Version**: `pyproject.toml` uses `dynamic = ["version"]` to read from the Cargo metadata. [python/pyproject.toml:4]()
- **Synchronization**: The `bump_version.sh` script (referenced in related workflows) ensures that when the core version changes, all language bindings are updated in lockstep.

**Sources:** [python/pyproject.toml:3-4](), [python/Cargo.toml:3](), [.bumpversion.toml:1-48]()

---

# Page: Node.js Package Distribution

# Node.js Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.toml](.bumpversion.toml)
- [nodejs/.npmignore](nodejs/.npmignore)
- [nodejs/Cargo.toml](nodejs/Cargo.toml)
- [nodejs/npm/darwin-arm64/package.json](nodejs/npm/darwin-arm64/package.json)
- [nodejs/npm/linux-arm64-gnu/package.json](nodejs/npm/linux-arm64-gnu/package.json)
- [nodejs/npm/linux-arm64-musl/package.json](nodejs/npm/linux-arm64-musl/package.json)
- [nodejs/npm/linux-x64-gnu/package.json](nodejs/npm/linux-x64-gnu/package.json)
- [nodejs/npm/linux-x64-musl/package.json](nodejs/npm/linux-x64-musl/package.json)
- [nodejs/npm/win32-arm64-msvc/package.json](nodejs/npm/win32-arm64-msvc/package.json)
- [nodejs/npm/win32-x64-msvc/package.json](nodejs/npm/win32-x64-msvc/package.json)
- [nodejs/package.json](nodejs/package.json)
- [rust/lancedb/Cargo.toml](rust/lancedb/Cargo.toml)

</details>



This document describes the build, packaging, and distribution system for the Node.js SDK (`@lancedb/lancedb`). It covers the multi-platform native module compilation using `napi-rs`, the platform-specific package architecture, and the CI/CD pipeline that builds and publishes binaries for 7 different platform targets.

For information about the Node.js FFI layer and native bindings implementation, see [Node.js FFI and Native Modules](3.2.1). For the overall build and release system across all languages, see [Build and Distribution](9).

## Package Structure

The Node.js distribution consists of a main wrapper package and 7 platform-specific packages, each containing a compiled `.node` native binary.

### Main Package

The primary package `@lancedb/lancedb` is defined in [nodejs/package.json:1-112]() and serves as the entry point for all platforms. Key characteristics:

```json
{
  "name": "@lancedb/lancedb",
  "version": "0.38.0-beta.0",
  "main": "dist/index.js",
  "types": "dist/index.d.ts"
}
```

The package declares the supported targets through the `napi` configuration [nodejs/package.json:23-34]():

```json
"napi": {
  "binaryName": "lancedb",
  "targets": [
    "aarch64-apple-darwin",
    "x86_64-unknown-linux-gnu",
    "aarch64-unknown-linux-gnu",
    "x86_64-unknown-linux-musl",
    "aarch64-unknown-linux-musl",
    "x86_64-pc-windows-msvc",
    "aarch64-pc-windows-msvc"
  ]
}
```

The package exports multiple entry points for different functionalities [nodejs/package.json:16-21]():
- Main API: `./dist/index.js`
- Embeddings: `./dist/embedding/index.js`
- OpenAI embeddings: `./dist/embedding/openai.js`
- Transformers embeddings: `./dist/embedding/transformers.js`

**Sources:** [nodejs/package.json:1-112]()

### Platform-Specific Packages

Each platform target has a dedicated package under `nodejs/npm/` that contains only the compiled `.node` binary for that platform. These packages use OS and CPU constraints to ensure correct platform selection by the NPM package manager.

#### Platform Packages Overview

| Package Name | OS | CPU | libc | Binary File |
|-------------|-----|-----|------|-------------|
| `@lancedb/lancedb-darwin-arm64` | darwin | arm64 | - | `lancedb.darwin-arm64.node` |
| `@lancedb/lancedb-linux-x64-gnu` | linux | x64 | glibc | `lancedb.linux-x64-gnu.node` |
| `@lancedb/lancedb-linux-arm64-gnu` | linux | arm64 | glibc | `lancedb.linux-arm64-gnu.node` |
| `@lancedb/lancedb-linux-x64-musl` | linux | x64 | musl | `lancedb.linux-x64-musl.node` |
| `@lancedb/lancedb-linux-arm64-musl` | linux | arm64 | musl | `lancedb.linux-arm64-musl.node` |
| `@lancedb/lancedb-win32-x64-msvc` | win32 | x64 | - | `lancedb.win32-x64-msvc.node` |
| `@lancedb/lancedb-win32-arm64-msvc` | win32 | arm64 | - | `lancedb.win32-arm64-msvc.node` |

Example package configuration for Windows ARM64 [nodejs/npm/win32-arm64-msvc/package.json:1-22]():

```json
{
  "name": "@lancedb/lancedb-win32-arm64-msvc",
  "version": "0.38.0-beta.0",
  "os": ["win32"],
  "cpu": ["arm64"],
  "main": "lancedb.win32-arm64-msvc.node",
  "files": ["lancedb.win32-arm64-msvc.node"]
}
```

**Sources:** [nodejs/npm/darwin-arm64/package.json:1-16](), [nodejs/npm/linux-x64-gnu/package.json:1-17](), [nodejs/npm/linux-arm64-gnu/package.json:1-17](), [nodejs/npm/linux-x64-musl/package.json:1-17](), [nodejs/npm/linux-arm64-musl/package.json:1-17](), [nodejs/npm/win32-x64-msvc/package.json:1-16](), [nodejs/npm/win32-arm64-msvc/package.json:1-22]()

## Native Module Build System

The Node.js package uses `napi-rs` to compile the Rust core into native `.node` addons. The Rust crate `lancedb-nodejs` is configured as a `cdylib` to facilitate this [nodejs/Cargo.toml:12-13]().

### Build Scripts

Build scripts in [nodejs/package.json:75-94]() define the compilation lifecycle:

```json
{
  "artifacts": "napi artifacts",
  "build:debug": "napi build --platform --dts ../lancedb/native.d.ts --js ../lancedb/native.js --output-dir lancedb",
  "build:release": "napi build --platform --release --dts ../lancedb/native.d.ts --js ../lancedb/native.js --output-dir dist",
  "prepublishOnly": "napi prepublish -t npm"
}
```

The `napi build` command:
- Compiles the Rust code to a `.node` binary.
- Generates TypeScript definitions (`native.d.ts`).
- Creates a JavaScript loader (`native.js`).
- `--platform` builds for the current host platform.
- `--release` enables optimizations and strips symbols.

**Sources:** [nodejs/package.json:75-94](), [nodejs/Cargo.toml:12-13]()

### Features and Dependencies

The Node.js build relies on the core `lancedb` Rust crate [rust/lancedb/Cargo.toml:1-94](). The `lancedb-nodejs` crate enables several default features including `remote`, `aws`, `gcs`, `azure`, and `metrics-otel` [nodejs/Cargo.toml:47-49]().

Optional Node.js dependencies include `openai` and `@huggingface/transformers` [nodejs/package.json:99-102](), while `apache-arrow` is a required peer dependency [nodejs/package.json:103-106]().

## Multi-Platform Build Pipeline

The build process maps Node.js package entities to specific Rust targets and platform configurations.

### Build Entity Mapping

```mermaid
graph LR
    subgraph "Node.js Package Space"
        NP["@lancedb/lancedb"]
        N_DARWIN["@lancedb/lancedb-darwin-arm64"]
        N_LINUX["@lancedb/lancedb-linux-x64-gnu"]
        N_WIN["@lancedb/lancedb-win32-x64-msvc"]
    end

    subgraph "Rust Code Entity Space"
        R_CORE["lancedb-nodejs (crate)"]
        R_TARGET_DARWIN["aarch64-apple-darwin"]
        R_TARGET_LINUX["x86_64-unknown-linux-gnu"]
        R_TARGET_WIN["x86_64-pc-windows-msvc"]
    end

    NP -- "optionalDependencies" --> N_DARWIN
    NP -- "optionalDependencies" --> N_LINUX
    NP -- "optionalDependencies" --> N_WIN

    N_DARWIN -- "wraps" --> R_TARGET_DARWIN
    N_LINUX -- "wraps" --> R_TARGET_LINUX
    N_WIN -- "wraps" --> R_TARGET_WIN

    R_TARGET_DARWIN -- "compiles" --> R_CORE
    R_TARGET_LINUX -- "compiles" --> R_CORE
    R_TARGET_WIN -- "compiles" --> R_CORE
```

**Sources:** [nodejs/package.json:23-34](), [nodejs/Cargo.toml:1-5]()

### Distribution Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant NAPI as napi-rs CLI
    participant Cargo as Cargo (Rust)
    participant FS as Filesystem (dist/)
    
    Dev->>NAPI: pnpm build-release
    NAPI->>Cargo: cargo build --release (cdylib)
    Cargo-->>NAPI: lancedb.node (native binary)
    NAPI->>FS: Generate native.d.ts
    NAPI->>FS: Generate native.js
    Dev->>NAPI: napi prepublish -t npm
    Note right of NAPI: Prepares platform-specific packages in npm/
```

**Sources:** [nodejs/package.json:75-94](), [nodejs/Cargo.toml:12-13]()

## Version Synchronization

Versions are synchronized across the entire workspace using `bumpversion` [.bumpversion.toml:1-27](). This is critical for ensuring that the main wrapper package and all its platform-specific dependencies share the exact same version string.

The `bumpversion` configuration updates the following files:
- `nodejs/package.json` [.bumpversion.toml:55-59]()
- `nodejs/npm/*/package.json` (all platform packages) [.bumpversion.toml:61-65]()
- `rust/lancedb/Cargo.toml` [.bumpversion.toml:68-72]()
- `nodejs/Cargo.toml` [.bumpversion.toml:73-77]()
- `python/Cargo.toml` [.bumpversion.toml:80-84]()

A `pre_commit_hook` is also used to update Java Maven versions via `mvn versions:set` [.bumpversion.toml:30-49]().

**Sources:** [.bumpversion.toml:1-89]()

---

# Page: Platform-Specific Packaging

# Platform-Specific Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nodejs.yml](.github/workflows/nodejs.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [ci/sysroot-aarch64-pc-windows-msvc.sh](ci/sysroot-aarch64-pc-windows-msvc.sh)
- [ci/sysroot-x86_64-pc-windows-msvc.sh](ci/sysroot-x86_64-pc-windows-msvc.sh)
- [python/pyproject.toml](python/pyproject.toml)

</details>



This page details LanceDB's strategy for multi-platform binary distribution. To ensure high performance across diverse environments without requiring users to have a Rust toolchain, LanceDB pre-compiles its core into platform-specific artifacts. This involves a complex build matrix covering various operating systems (Linux, macOS, Windows), CPU architectures (x86_64, ARM64), and C standard library implementations (glibc, musl).

## Package Architecture Overview

LanceDB utilizes a "wrapper" distribution model. A primary language-specific package (e.g., `lancedb` for Node.js or `lancedb` for Python) acts as a coordinator that pulls in or contains a native binary tailored to the host system.

### Build and Distribution Pipeline
The following diagram illustrates the flow from Rust source code to platform-specific artifacts distributed via NPM and PyPI.

```mermaid
graph TB
    subgraph "Source_Code_Space"
        RustCore["rust/lancedb/ (Rust Core)"]
        NodeFFI["nodejs/ (NAPI-RS Bindings)"]
        PyFFI["python/ (PyO3 Bindings)"]
    end
    
    subgraph "Build_Engine"
        NPM_Pub["npm-publish.yml"]
        Py_Pub["pypi-publish.yml"]
        Maturin["maturin (Python Build Backend)"]
    end
    
    subgraph "Binary_Artifacts"
        subgraph "Node_NAPI_Packages"
            MuslX64["@lancedb/lancedb-linux-x64-musl"]
            GnuArm64["@lancedb/lancedb-linux-arm64-gnu"]
            WinX64["@lancedb/lancedb-win32-x64-msvc"]
        end
        subgraph "Python_Wheels"
            ManyLinux["lancedb-manylinux_2_28_x86_64.whl"]
            MacArm["lancedb-macosx_11_0_arm64.whl"]
            CompatWheel["lancedb-compat (x86-64-v2)"]
        end
    end

    RustCore --> NodeFFI
    RustCore --> PyFFI
    NodeFFI --> NPM_Pub
    PyFFI --> Py_Pub
    
    NPM_Pub --> MuslX64
    NPM_Pub --> GnuArm64
    NPM_Pub --> WinX64
    
    PyFFI --> Maturin
    Maturin --> Py_Pub
    Py_Pub --> ManyLinux
    Py_Pub --> MacArm
    Py_Pub --> CompatWheel
```

Sources: [.github/workflows/npm-publish.yml:35-123](), [.github/workflows/pypi-publish.yml:30-157](), [python/pyproject.toml:101-107]()

## Multi-Platform Build Matrix

The build matrix is designed to maximize compatibility while optimizing for modern hardware features like `fp16kernels` (half-precision floating point kernels for vector operations).

| Target Triple | OS | Arch | Libc | Features | Build Environment |
|---------------|----|------|------|----------|-------------------|
| `x86_64-unknown-linux-gnu` | Linux | x64 | glibc | `fp16kernels` | `lts-debian` Docker |
| `x86_64-unknown-linux-musl`| Linux | x64 | musl | `fp16kernels` | `ubuntu-2404-8x-x64` |
| `aarch64-unknown-linux-gnu`| Linux | ARM64| glibc | `fp16kernels` | `lts-debian-aarch64` Docker |
| `aarch64-unknown-linux-musl`| Linux | ARM64| musl | - | `ubuntu-2404-8x-x64` |
| `aarch64-apple-darwin` | macOS | ARM64| - | `fp16kernels` | `macos-latest` |
| `x86_64-pc-windows-msvc` | Windows | x64 | MSVC | - | `windows-2025` |
| `aarch64-pc-windows-msvc` | Windows | ARM64| MSVC | - | `windows-2025` |

### Linux: glibc vs. musl
For Linux, LanceDB provides both `gnu` (glibc) and `musl` targets. The `musl` targets are essential for Alpine Linux environments. These builds often require larger runners (e.g., `ubuntu-2404-8x-x64`) to handle the memory intensity of static linking [.github/workflows/npm-publish.yml:91-100]().

### Windows: MSVC and Linker Optimization
Windows builds utilize the MSVC toolchain. To improve build times and reliability, LanceDB uses `rust-lld` (lld-link) as the linker for x86_64 Windows builds [.github/workflows/pypi-publish.yml:128-131](). For ARM64 Windows, `rustup target add aarch64-pc-windows-msvc` is used to enable cross-compilation from standard Windows runners [.github/workflows/npm-publish.yml:68-76]().

Sources: [.github/workflows/npm-publish.yml:38-123](), [.github/workflows/pypi-publish.yml:35-61]()

## Cross-Compilation Strategy

LanceDB employs specialized techniques to handle cross-platform compilation, particularly for Windows targets and optimized Linux wheels.

### LTO and Memory Management
For Apple Silicon and Windows builds, LanceDB uses `ThinLTO` (Link Time Optimization) and increased `codegen-units` to parallelize the linking process. This reduces the peak memory usage of `rustc-LLVM`, preventing Out-Of-Memory (OOM) errors on standard GitHub runners [.github/workflows/npm-publish.yml:45-52](), [.github/workflows/npm-publish.yml:62-67]().

### Windows Sysroot Scripts
To enable cross-compilation for Windows without a full Visual Studio installation on the build agent, LanceDB uses scripts to fetch and organize the necessary Windows SDK components.

**Windows Sysroot Construction Flow**
```mermaid
graph TD
    subgraph "External_Resources"
        VSDK["Visual Studio CRT Headers"]
        WinSDK["Win11 SDK 10.0.26100"]
    end

    subgraph "ci/sysroot-x86_64-pc-windows-msvc.sh"
        Fetch["curl MSI/CAB payloads"]
        Extract["msiextract / unzip"]
        FixCase["Lowercase headers/includes"]
        MapLib["Map .lib to /usr/x86_64-pc-windows-msvc/"]
    end

    subgraph "Compilation_Phase"
        Clang["clang-18 --target=x86_64-pc-windows-msvc"]
        Linker["lld-link"]
    end

    VSDK --> Fetch
    WinSDK --> Fetch
    Fetch --> Extract
    Extract --> FixCase
    FixCase --> MapLib
    MapLib --> Clang
    Clang --> Linker
```

These scripts (e.g., `ci/sysroot-x86_64-pc-windows-msvc.sh`) perform critical tasks:
1.  **Header Normalization**: Windows is case-insensitive, but Linux build hosts are not. The script recursively lowercases all header files and `#include` directives to prevent compilation failures [ci/sysroot-x86_64-pc-windows-msvc.sh:78-86]().
2.  **Intrinsics Mapping**: Standard headers like `emmintrin.h` or `intrin.h` are mapped from the host's Clang installation into the target sysroot [ci/sysroot-x86_64-pc-windows-msvc.sh:88-98]().
3.  **Library Assembly**: Crucial libraries like `libucrt.lib`, `kernel32.lib`, and `libvcruntime.lib` are extracted from MSI installers and placed in the linker search path [ci/sysroot-x86_64-pc-windows-msvc.sh:100-105]().

Sources: [ci/sysroot-x86_64-pc-windows-msvc.sh:1-105](), [ci/sysroot-aarch64-pc-windows-msvc.sh:1-105]()

## Python Wheel Distribution

Python distribution relies on `maturin` to build and package wheels.

### Manylinux and Compatibility
LanceDB targets `manylinux_2_28` for modern Linux distributions. Additionally, a specialized `lancedb-compat` package is produced for older x86_64 hardware lacking AVX2 support.
-   **Standard Wheel**: Compiled with `fp16kernels` for modern CPUs [.github/workflows/pypi-publish.yml:36-41]().
-   **Compat Wheel**: Compiled at the `x86-64-v2` baseline to support older Intel (Sandy Bridge) and AMD (Bulldozer) architectures [.github/workflows/pypi-publish.yml:56-61]().

### Apple Silicon and Mac Wheels
macOS builds target `aarch64-apple-darwin` with a deployment target of `10.15` [.github/workflows/pypi-publish.yml:102-105](). These builds utilize dedicated ARM64 runners to ensure native performance [.github/workflows/pypi-publish.yml:103]().

Sources: [.github/workflows/pypi-publish.yml:30-124](), [python/pyproject.toml:101-107]()

## Node.js Native Distribution

For Node.js, LanceDB uses the `napi-rs` distribution model. The core logic is compiled into a native artifact, which is then managed via platform-specific metadata.

### Build and Cache Management
Node.js builds utilize `pnpm` and `rust-cache` to optimize CI performance. The build process uses `napi build` (via `pnpm build:debug`) to generate the native modules [.github/workflows/nodejs.yml:120-125](). To prevent cache bloat, artifacts like wheels are explicitly deleted before saving the Rust cache [.github/workflows/python.yml:161-162]().

Sources: [.github/workflows/nodejs.yml:120-126](), [.github/workflows/npm-publish.yml:159-166](), [.github/workflows/python.yml:182-187]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cargo-publish.yml](.github/workflows/cargo-publish.yml)
- [.github/workflows/codex-fix-ci.yml](.github/workflows/codex-fix-ci.yml)
- [.github/workflows/codex-update-lance-dependency.yml](.github/workflows/codex-update-lance-dependency.yml)
- [.github/workflows/dev.yml](.github/workflows/dev.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/java-publish.yml](.github/workflows/java-publish.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/license-header-check.yml](.github/workflows/license-header-check.yml)
- [.github/workflows/make-release-commit.yml](.github/workflows/make-release-commit.yml)
- [.github/workflows/nodejs.yml](.github/workflows/nodejs.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.github/workflows/update_package_lock_run.yml](.github/workflows/update_package_lock_run.yml)
- [.github/workflows/update_package_lock_run_nodejs.yml](.github/workflows/update_package_lock_run_nodejs.yml)
- [ci/check_lance_release.py](ci/check_lance_release.py)
- [ci/create_lancedb_test_connection.sh](ci/create_lancedb_test_connection.sh)
- [ci/run_with_docker_compose.sh](ci/run_with_docker_compose.sh)
- [ci/run_with_test_connection.sh](ci/run_with_test_connection.sh)
- [ci/set_lance_version.py](ci/set_lance_version.py)
- [ci/update_lockfiles.sh](ci/update_lockfiles.sh)
- [python/pyproject.toml](python/pyproject.toml)
- [rust/lancedb/src/dataloader/permutation/util.rs](rust/lancedb/src/dataloader/permutation/util.rs)
- [rust/lancedb/src/test_utils/connection.rs](rust/lancedb/src/test_utils/connection.rs)

</details>



## Purpose and Scope

This document describes the GitHub Actions CI/CD workflows that automate testing, building, and releasing LanceDB across all supported languages and platforms. These workflows ensure code quality, validate multi-platform compatibility, and coordinate synchronized releases for Rust, Python, Node.js, and Java packages.

The CI/CD system handles complex cross-language dependencies, native module compilation for 7+ platforms, and automated versioning through a series of coordinated GitHub Actions.

## Workflow Architecture

The CI/CD system consists of several primary GitHub Actions workflows that operate independently but coordinate through Git tags and artifact dependencies.

**Workflow Architecture Overview**

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main"]
        PR["Pull Request"]
        TAG["Tag push (v*)"]
        MANUAL["Workflow Dispatch"]
    end
    
    subgraph "Testing Workflows"
        RUST_WF["rust.yml"]
        PYTHON_WF["python.yml"]
        NODE_WF["nodejs.yml"]
        JAVA_WF["java.yml"]
    end
    
    subgraph "Release & Automation"
        NPM_PUB["npm-publish.yml"]
        PYPI_PUB["pypi-publish.yml"]
        CARGO_PUB["cargo-publish.yml"]
        JAVA_PUB["java-publish.yml"]
        REL_COMMIT["make-release-commit.yml"]
    end
    
    subgraph "Jobs & Actions"
        RUST_TEST["Rust: linux/macos/windows"]
        PY_TEST["Python: linux/macos/windows"]
        NODE_TEST["Node.js: linux/macos"]
        
        BUILD_NAPI["Build NAPI (7 targets)"]
        BUILD_WHEEL["Build Wheels (Maturin)"]
    end
    
    PUSH --> RUST_WF
    PUSH --> PYTHON_WF
    PUSH --> NODE_WF
    
    TAG --> NPM_PUB
    TAG --> PYPI_PUB
    TAG --> CARGO_PUB
    TAG --> JAVA_PUB
    
    MANUAL --> REL_COMMIT
    REL_COMMIT --> TAG
    
    RUST_WF --> RUST_TEST
    PYTHON_WF --> PY_TEST
    NODE_WF --> NODE_TEST
    
    NPM_PUB --> BUILD_NAPI
    PYPI_PUB --> BUILD_WHEEL
```

Sources: [.github/workflows/rust.yml:3-17](), [.github/workflows/python.yml:3-19](), [.github/workflows/nodejs.yml:3-17](), [.github/workflows/npm-publish.yml:11-29](), [.github/workflows/pypi-publish.yml:3-16](), [.github/workflows/make-release-commit.yml:12-33](), [.github/workflows/java-publish.yml:14-21]()

## Rust Testing Workflow

**Workflow: `rust.yml`**

The Rust workflow provides comprehensive testing of the core library and validates dependency management.

### Job Structure
- **`lint`**: Runs `cargo fmt --all -- --check` and `cargo clippy` with all features enabled. It utilizes `clang-18` for specialized kernel compilation [[.github/workflows/rust.yml:32-66]]().
- **`build-no-lock`**: Forces a fresh build by removing `Cargo.lock` to ensure the project remains compatible with the latest versions of upstream dependencies [[.github/workflows/rust.yml:78-109]]().
- **`linux`**: Runs on high-performance runners (`ubuntu-2404-4x-x64`) with 16GB of manually allocated swap space to handle memory-intensive builds [[.github/workflows/rust.yml:110-163]](). It executes `feature-tests` and `remote-tests` via `make` [[.github/workflows/rust.yml:165-173]]().
- **`macos`**: Tests on `macos-14` and `macos-15`. It dynamically generates a feature list excluding `s3-tests` as Docker is not available on these runners [[.github/workflows/rust.yml:175-210]]().

Sources: [.github/workflows/rust.yml:32-210]()

## Python Testing and Distribution

**Workflows: `python.yml`, `pypi-publish.yml`**

### Testing (`python.yml`)
The Python CI validates PyO3 bindings across multiple environments:
- **`linux`**: Tests Python 3.10 and 3.13. It includes a specific check for core functionality by uninstalling `pylance` and `pandas` before running tests [[.github/workflows/python.yml:126-162]]().
- **`doctest`**: Runs `pytest --doctest-modules` to validate examples embedded in docstrings [[.github/workflows/python.yml:89-125]]().
- **`type-check`**: Uses `pyright` to ensure static type safety across the Python SDK [[.github/workflows/python.yml:60-87]]().

### Distribution (`pypi-publish.yml`)
This workflow builds and uploads wheels to PyPI or Fury when a `v*` tag is pushed.
- **Matrix Build**: Builds for `x86_64` and `aarch64` (ARM) using high-memory runners (`ubuntu-2404-8x-arm64`) to avoid OOM errors during Fat LTO linking [[.github/workflows/pypi-publish.yml:30-61]]().
- **Variants**: Produces `lancedb-compat` wheels for older x86_64 CPUs without AVX2 support by targeting the `x86-64-v2` baseline [[.github/workflows/pypi-publish.yml:49-61]]().
- **Tooling**: Uses `maturin` to build the extension module defined in `python/pyproject.toml` [[python/pyproject.toml:101-107]]().

Sources: [.github/workflows/python.yml:60-162](), [.github/workflows/pypi-publish.yml:30-161](), [python/pyproject.toml:101-107]()

## Node.js Testing and NPM Release

**Workflows: `nodejs.yml`, `npm-publish.yml`**

### Testing (`nodejs.yml`)
- **Multi-version Support**: Tests across Node.js 18 and 20 [[.github/workflows/nodejs.yml:82-87]]().
- **Mocking Services**: Uses `ci/mock_openai.py` to simulate OpenAI API responses for embedding function testing [[.github/workflows/nodejs.yml:158-167]]().
- **Integration**: Sets up LocalStack via Docker Compose for S3 storage backend testing [[.github/workflows/nodejs.yml:147-157]]().

### NPM Release (`npm-publish.yml`)
- **Targets**: Builds native modules for 7 targets, including `musl` for Alpine Linux and `msvc` for Windows [[.github/workflows/npm-publish.yml:35-124]]().
- **Optimization**: Uses `ThinLTO` (via `CARGO_PROFILE_RELEASE_LTO=thin`) to parallelize the link step and reduce build times on multi-core runners [[.github/workflows/npm-publish.yml:45-52]]().
- **Dockerized Builds**: Cross-compiles for Linux GNU/ARM targets using `napi-rs` provided Docker images [[.github/workflows/npm-publish.yml:81-114]]().

Sources: [.github/workflows/nodejs.yml:82-167](), [.github/workflows/npm-publish.yml:35-124]()

## Java Distribution

**Workflow: `java-publish.yml`**

- **Environment**: Builds using Java 8 and Maven (`temurin` distribution) [[.github/workflows/java-publish.yml:36-40]]().
- **Release**: Deploys to Sonatype OSSRH using GPG signing for artifact verification [[.github/workflows/java-publish.yml:55-65]]().

Sources: [.github/workflows/java-publish.yml:36-65]()

## Automation and Helper Scripts

### Lance Dependency Management
The `codex-update-lance-dependency.yml` workflow automates bumping the underlying `lance` crate.

**Dependency Update Flow**

```mermaid
graph LR
    subgraph "ci/set_lance_version.py"
        PARSE["Parse Cargo.toml"]
        GET_VER["Get Latest Version<br/>(Stable or Preview)"]
        UPDATE["Update TOML Lines"]
    end
    
    subgraph "GitHub Action"
        CODEX["Codex AI CLI"]
        GH_PR["Create Pull Request"]
    end
    
    GET_VER --> PARSE
    PARSE --> UPDATE
    UPDATE --> CODEX
    CODEX --> GH_PR
```

- **`ci/set_lance_version.py`**: Resolves the latest `lance` version (stable or beta) and modifies `Cargo.toml` dependency lines [[ci/set_lance_version.py:22-46]]().
- **AI-Driven PRs**: Uses OpenAI Codex to diagnose build failures and automate the PR creation process [[.github/workflows/codex-update-lance-dependency.yml:78-93]]().

### Synchronized Releases
- **`make-release-commit.yml`**: Manually triggered to bump versions across the workspace. It validates that `lance` dependencies are stable before a stable LanceDB release [[.github/workflows/make-release-commit.yml:51-53]]().
- **`ci/bump_version.sh`**: Coordinates version increments in `Cargo.toml`, `package.json`, and `pyproject.toml` to ensure all SDKs remain in sync [[.github/workflows/make-release-commit.yml:59-65]]().

Sources: [ci/set_lance_version.py:22-46](), [.github/workflows/codex-update-lance-dependency.yml:78-93](), [.github/workflows/make-release-commit.yml:51-65]()

## Summary of Build Environments

| Language | Toolchain | Distribution | Key CI Targets |
| :--- | :--- | :--- | :--- |
| **Rust** | `cargo` | Crates.io | `x86_64-linux`, `macos-15`, `windows-msvc` |
| **Python** | `maturin` | PyPI | `manylinux2_28`, `macos-arm64`, `windows-x86_64` |
| **Node.js** | `napi-rs` | NPM | `linux-gnu`, `linux-musl`, `darwin-arm64` |
| **Java** | `maven` | OSSRH | `lancedb-core` (Java 8) |

Sources: [.github/workflows/rust.yml:32-210](), [.github/workflows/pypi-publish.yml:30-156](), [.github/workflows/npm-publish.yml:35-124](), [.github/workflows/java-publish.yml:26-65]()

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.toml](.bumpversion.toml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/dev.yml](.github/workflows/dev.yml)
- [.github/workflows/java-publish.yml](.github/workflows/java-publish.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/license-header-check.yml](.github/workflows/license-header-check.yml)
- [.github/workflows/update_package_lock_run.yml](.github/workflows/update_package_lock_run.yml)
- [.github/workflows/update_package_lock_run_nodejs.yml](.github/workflows/update_package_lock_run_nodejs.yml)
- [nodejs/Cargo.toml](nodejs/Cargo.toml)
- [nodejs/npm/darwin-arm64/package.json](nodejs/npm/darwin-arm64/package.json)
- [nodejs/npm/linux-arm64-gnu/package.json](nodejs/npm/linux-arm64-gnu/package.json)
- [nodejs/npm/linux-x64-gnu/package.json](nodejs/npm/linux-x64-gnu/package.json)
- [nodejs/npm/win32-arm64-msvc/package.json](nodejs/npm/win32-arm64-msvc/package.json)
- [nodejs/npm/win32-x64-msvc/package.json](nodejs/npm/win32-x64-msvc/package.json)
- [nodejs/package.json](nodejs/package.json)
- [release_process.md](release_process.md)
- [rust/lancedb/Cargo.toml](rust/lancedb/Cargo.toml)

</details>



## Purpose and Scope

This document explains the version management system used across LanceDB's multi-language codebase. It covers the versioning scheme, the automated version synchronization mechanism using `bump-my-version`, and the release process. LanceDB maintains synchronized versioning for its Rust core, Node.js, and Java SDKs, while the Python SDK is versioned and released separately [release_process.md:7-9]().

## Version Numbering Scheme

LanceDB uses semantic versioning with optional pre-release labels. The version format follows the pattern:

```
{major}.{minor}.{patch}[-{pre_label}.{pre_number}]
```

**Version Components:**
- `major`: Major version number (e.g., 0)
- `minor`: Minor version number (e.g., 38)
- `patch`: Patch version number (e.g., 0)
- `pre_l`: Pre-release label (`beta` or `final`) [.bumpversion.toml:51-53]().
- `pre_n`: Pre-release number (e.g., 0)

**Examples:**
- `0.38.0-beta.0` - Current beta pre-release [.bumpversion.toml:2]().
- `0.38.0` - Stable release (when `pre_l` is `final`, it is omitted in serialization) [.bumpversion.toml:9-12]().

Sources: [.bumpversion.toml:2-12](), [.bumpversion.toml:51-53]()

## Synchronized Versioning Architecture

LanceDB utilizes a central configuration to keep multiple language bindings in sync. The root `.bumpversion.toml` manages the version string across Rust, Node.js, and Java components.

### Version Configuration Mapping

```mermaid
graph TD
    subgraph "Version Controller"
        BUMP[".bumpversion.toml"]
        HOOK["pre_commit_hooks"]
    end

    subgraph "Rust Entities"
        R_CORE["rust/lancedb/Cargo.toml"]
        R_NODE["nodejs/Cargo.toml"]
        R_PY["python/Cargo.toml"]
    end

    subgraph "Node.js Entities"
        N_MAIN["nodejs/package.json"]
        N_BIN["nodejs/npm/*/package.json"]
    end

    subgraph "Java Entities"
        J_MVN["java/pom.xml (via mvn versions:set)"]
        J_DOC["docs/src/java/java.md"]
    end

    BUMP -->|Updates version| R_CORE
    BUMP -->|Updates version| R_NODE
    BUMP -->|Updates version| R_PY
    BUMP -->|Updates version| N_MAIN
    BUMP -->|Glob Update| N_BIN
    BUMP -->|Update Tag| J_DOC
    HOOK -->|Constructs NEW_VERSION| J_MVN
```

**Key Files and Their Roles:**
- **`rust/lancedb/Cargo.toml`**: The primary Rust crate version [rust/lancedb/Cargo.toml:3]().
- **`nodejs/package.json`**: The main Node.js SDK package version [nodejs/package.json:14]().
- **`nodejs/npm/*/package.json`**: Platform-specific binary packages (e.g., `darwin-arm64`, `linux-x64-gnu`) that must match the main SDK version [.bumpversion.toml:61-64]().
- **`python/Cargo.toml`**: The manifest from which `maturin` reads the Python package version [.bumpversion.toml:80-83]().
- **`java/pom.xml`**: Managed via a `pre_commit_hook` that invokes Maven to ensure all sub-modules are updated [.bumpversion.toml:30-48]().

Sources: [.bumpversion.toml:55-89](), [rust/lancedb/Cargo.toml:1-3](), [nodejs/package.json:1-14](), [nodejs/Cargo.toml:1-4]()

## Release Process and Automation

The release process is automated via GitHub Actions and the `bump-my-version` tool.

### Release Workflow Logic

The configuration in `.bumpversion.toml` defines how versions are parsed and serialized. It specifically handles the transition between `beta` and `final` labels.

```mermaid
flowchart TD
    START["Trigger bump-my-version"] --> PARSE["Parse current_version via regex"]
    PARSE --> HOOK["Execute pre_commit_hooks"]
    HOOK --> JAVA["mvn versions:set -DnewVersion=..."]
    JAVA --> STAGE["git add modified pom.xml files"]
    STAGE --> UPDATE["Update version strings in configured files"]
    UPDATE --> TAG["Create git tag v{new_version}"]
    TAG --> COMMIT["Commit changes with message"]
```

**Hook Execution Details:**
- **`NEW_VERSION` Construction**: The hook reconstructs the version string using environment variables like `BVHOOK_NEW_MAJOR`, `BVHOOK_NEW_MINOR`, and `BVHOOK_NEW_PATCH` [.bumpversion.toml:32-35]().
- **Maven Integration**: It changes directory to `java` and runs `mvn versions:set` to synchronize the Java ecosystem [.bumpversion.toml:37]().
- **Git Staging**: It explicitly searches for modified `pom.xml` files and adds them to the commit index [.bumpversion.toml:40-47]().

Sources: [.bumpversion.toml:1-49](), [release_process.md:26-44]()

### Breaking Changes Policy
LanceDB follows a strict policy for breaking changes while in `0.x` versions:
- Upgrading core dependencies like `lance`, `DataFusion`, or `Arrow` are considered breaking [release_process.md:79-83]().
- Changing public function signatures or removing methods are breaking [release_process.md:85-86]().
- Breaking changes require a **minor** version increment [release_process.md:61-63]().
- CI detects breaking changes via conventional commit markers (e.g., `feat!:`) or `BREAKING CHANGE` in the PR body [release_process.md:65-68]().

Sources: [release_process.md:59-91](), [.github/workflows/dev.yml:24-51]()

## Distribution Workflows

Once a version is bumped and tagged, language-specific workflows handle publication.

### Java Publish
The `Build and publish Java packages` workflow triggers on tags starting with `v*` [.github/workflows/java-publish.yml:14-17]().
- **Environment**: Java 8 with Temurin distribution [.github/workflows/java-publish.yml:36-40]().
- **Command**: `./mvnw --batch-mode -DskipTests -DpushChanges=false deploy -pl lancedb-core -am -P deploy-to-ossrh` [.github/workflows/java-publish.yml:61]().
- **Security**: Uses GPG signing with a private key and passphrase provided via GitHub Secrets [.github/workflows/java-publish.yml:45-46]().

### Node.js Distribution
Node.js uses `napi-rs` for building native binaries across a matrix of platforms (e.g., `aarch64-apple-darwin`, `x86_64-unknown-linux-gnu`) [nodejs/package.json:23-33]().
- **Pre-publish**: Runs `napi prepublish -t npm` to prepare the package for distribution [nodejs/package.json:89]().
- **Artifacts**: Native `.node` files are moved into the `dist/` directory during the build process [nodejs/package.json:77-79]().

### Python Distribution
The Python package is built using `maturin`. It dynamically reads its version from `python/Cargo.toml` [.bumpversion.toml:80-83]().

Sources: [.github/workflows/java-publish.yml:1-66](), [nodejs/package.json:75-94](), [.bumpversion.toml:80-83]()

## Java Maven Integration Detail

The Java versioning is integrated into the root bump process using a `pre_commit_hook`. This ensures that when the Rust core version is updated, the Java SDK follows immediately without manual intervention.

| Action | Command / Logic |
| :--- | :--- |
| **Version Construction** | `${BVHOOK_NEW_MAJOR}.${BVHOOK_NEW_MINOR}.${BVHOOK_NEW_PATCH}` [.bumpversion.toml:32]() |
| **Maven Update** | `mvn versions:set -DnewVersion=$NEW_VERSION` [.bumpversion.toml:37]() |
| **Staging** | `git add "$file"` for all modified `pom.xml` files [.bumpversion.toml:44]() |

Sources: [.bumpversion.toml:30-49]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mkdocs.yml](docs/mkdocs.yml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/src/index.md](docs/src/index.md)
- [docs/src/python/python.md](docs/src/python/python.md)

</details>



## Purpose and Scope

The Documentation System provides comprehensive API reference documentation and guides for LanceDB across multiple language SDKs (Python, JavaScript/TypeScript, Java, and Rust). This system manages the generation of static documentation from source code docstrings, the rendering of OpenAPI specifications for cloud services, and the infrastructure for testing documentation examples.

For detailed guides on the site configuration and AI integration, see:
- [MkDocs Documentation Site](#10.1) — Detailed configuration for `mkdocs.yml`, `mkdocstrings` handlers, and the Docker development environment.
- [AI Agent Skills and Plugins](#10.2) — Documentation for AI coding assistant skill definitions and the `check_materialization.py` script.

---

## Documentation System Architecture

The documentation system bridges the gap between the "Code Entity Space" (source files, docstrings, and specifications) and the "Natural Language Space" (rendered HTML guides and searchable references).

### Documentation Data Flow

```mermaid
graph TB
    subgraph "Source Content [Code Entity Space]"
        PySource["python/python/lancedb/<br/>Python Source Code"]
        TSSource["nodejs/src/<br/>TypeScript Source"]
        MarkdownSrc["docs/src/*.md<br/>Manual Guides"]
    end
    
    subgraph "Documentation Tools"
        MkDocs["MkDocs (mkdocs.yml)<br/>Static Site Generator"]
        MkDocstrings["mkdocstrings-python<br/>Handler"]
        TypeDoc["TypeDoc CLI<br/>(nodejs/package.json)"]
        SwaggerPlugin["mkdocs-render-swagger-plugin"]
    end
    
    subgraph "Generated Output [Natural Language Space]"
        SiteDir["docs/site/<br/>Static HTML"]
        PyAPIDocs["Python API Reference"]
        JSAPIDocs["JS/TS API Reference"]
        RustAPIDocs["Rust API (docs.rs)"]
    end
    
    PySource --> MkDocstrings
    MkDocstrings --> MkDocs
    
    TSSource --> TypeDoc
    TypeDoc --> JSAPIDocs
    
    MarkdownSrc --> MkDocs
    MkDocs --> SiteDir
    
    SiteDir --> PyAPIDocs
    SiteDir --> JSAPIDocs
    
    linkStyle 0,1,2,3,4,5,6,7 stroke-width:2px;
```

**Sources:** [docs/mkdocs.yml:1-51](), [docs/src/index.md:1-12](), [docs/src/python/python.md:1-13]()

---

## MkDocs and API Reference Generation

The documentation site is built using **MkDocs** with the **Material** theme [docs/mkdocs.yml:11-12](). It serves as the primary portal for SDK references.

### Python API Reference
The Python documentation is dynamically generated using the `mkdocstrings` plugin, which parses source code at `../python/python` [docs/mkdocs.yml:46-51](). It covers both synchronous and asynchronous interfaces:
*   **Connections:** Documents `lancedb.connect` and `lancedb.connect_async` [docs/src/python/python.md:25-227]().
*   **Tables:** Documents `lancedb.table.Table` and `lancedb.table.AsyncTable` [docs/src/python/python.md:43-241]().
*   **Search:** Includes specialized builders like `LanceVectorQueryBuilder` and `AsyncHybridQuery` [docs/src/python/python.md:75-283]().

### Cross-Language Support
The system maintains a unified navigation structure for all supported languages:
*   **JavaScript/TypeScript:** Integrated via the `js/globals.md` path [docs/mkdocs.yml:136-136]().
*   **Java:** Documented under `java/java.md` [docs/mkdocs.yml:137-137]().
*   **Rust:** Links directly to the official `docs.rs/lancedb` site [docs/mkdocs.yml:138-138]().

For configuration details, see [MkDocs Documentation Site](#10.1).

**Sources:** [docs/mkdocs.yml:132-139](), [docs/src/python/python.md:1-289]()

---

## AI Agent Integration

LanceDB includes specialized definitions for AI coding assistants to facilitate automated pipeline authoring. These "skills" define how an agent should interact with LanceDB entities like tables, indices, and remote connections.

### AI Skill Components

```mermaid
graph LR
    subgraph "AI Assistant [Natural Language Space]"
        Agent["Coding Assistant"]
    end

    subgraph "LanceDB Plugins [Code Entity Space]"
        SkillDef["plugins/lancedb/<br/>Skill Definitions"]
        CheckMat["check_materialization.py<br/>Validation Script"]
    end

    Agent -- "Consults Rules" --> SkillDef
    SkillDef -- "Validates Schema" --> CheckMat
```

These plugins ensure that AI-generated code follows portability rules between local and remote tables and adheres to column metadata conventions.

For details on implementation, see [AI Agent Skills and Plugins](#10.2).

---

## Build and Quality Control

The documentation pipeline relies on a specific set of dependencies defined in `docs/requirements.txt` to ensure reproducible builds across environments [docs/requirements.txt:1-9]().

### Core Dependencies
| Tool | Version/Range | Role |
| :--- | :--- | :--- |
| `mkdocs-material` | 9.6.23 | Theme and UI components [docs/requirements.txt:3-3]() |
| `mkdocstrings[python]` | >=0.24, <1.0 | Python docstring extraction [docs/requirements.txt:5-5]() |
| `griffe` | >=0.40, <1.0 | Static analysis for Python signatures [docs/requirements.txt:6-6]() |
| `mkdocs-jupyter` | 0.24.1 | Rendering notebook-based tutorials [docs/requirements.txt:2-2]() |

**Sources:** [docs/requirements.txt:1-9](), [docs/mkdocs.yml:43-81]()

---

# Page: MkDocs Documentation Site

# MkDocs Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-link-check.yml](.github/workflows/docs-link-check.yml)
- [docs/mkdocs.yml](docs/mkdocs.yml)
- [docs/openapi.yml](docs/openapi.yml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/src/index.md](docs/src/index.md)
- [docs/src/python/python.md](docs/src/python/python.md)

</details>



The LanceDB documentation system is a centralized infrastructure for generating, hosting, and testing technical documentation for the LanceDB ecosystem. It utilizes **MkDocs** with the **Material** theme to provide a unified interface for the Rust core, Python, Node.js, and Java SDKs.

## System Configuration

The documentation site is configured primarily through `docs/mkdocs.yml`, which defines the site structure, theme, and plugin integrations.

### Key Configuration Parameters
*   **Documentation Source**: The Markdown source files are located in the `src` directory relative to the configuration file [docs/mkdocs.yml:6-6]().
*   **Theme**: The site uses the `material` theme with a custom color palette for light and dark modes [docs/mkdocs.yml:11-27]().
*   **Navigation**: The top-level navigation organizes the SDK references for Python, JavaScript/TypeScript, Java, and Rust [docs/mkdocs.yml:132-139]().

### Plugin Architecture
The system relies on several critical MkDocs plugins to handle dynamic content:
1.  **mkdocstrings**: Used for Python API reference generation [docs/mkdocs.yml:46-75]().
2.  **render_swagger**: Renders the LanceDB Cloud OpenAPI specification [docs/mkdocs.yml:80-81]().
3.  **autorefs**: Enables cross-referencing between different sections of the documentation [docs/mkdocs.yml:45-45]().
4.  **pymdownx.snippets**: Allows embedding code snippets from the actual source tree into the documentation [docs/mkdocs.yml:114-117]().

**Sources:**
*   [docs/mkdocs.yml:1-157]()

---

## API Reference Generation

The documentation site serves as the primary reference for all LanceDB SDKs. It bridges the gap between the Rust core implementation and the high-level language bindings.

### Python API (mkdocstrings)
The Python API reference is generated by `mkdocstrings` using the `griffe` handler. It is configured to look for the source code in `../python/python` [docs/mkdocs.yml:51-51](). 

The generation follows these rules:
*   **Style**: Uses the `numpy` docstring style [docs/mkdocs.yml:53-53]().
*   **Filtering**: Members starting with an underscore (`_`) are generally excluded from the documentation [docs/mkdocs.yml:73-74]().
*   **Cross-references**: The system imports inventory files for `arrow`, `pandas`, and `pydantic` to enable external linking [docs/mkdocs.yml:77-79]().

The structure of the Python reference is defined in `docs/src/python/python.md`, which uses the `::: <identifier>` syntax to inject documentation for specific classes and functions such as `lancedb.connect`, `lancedb.table.Table`, and `lancedb.query.LanceQueryBuilder` [docs/src/python/python.md:25-75]().

### Cloud API (OpenAPI)
The LanceDB Cloud REST API is documented using an OpenAPI 3.1.0 specification [docs/openapi.yml:1-1]() and rendered via the `render_swagger` plugin. It covers operations for:
*   **Tables**: Listing (`/v1/table/`) and creating (`/v1/table/{name}/create/`) tables [docs/openapi.yml:78-138]().
*   **Data Operations**: Vector queries (`/v1/table/{name}/query/`) using JSON payloads containing query vectors and distance types [docs/openapi.yml:139-205]().

### Documentation Data Flow

The following diagram illustrates how source code and configurations flow into the final MkDocs site.

**Documentation Build Pipeline**
```mermaid
graph TD
    subgraph "Source Space"
        PY_SRC["python/python/lancedb/"]
        JS_SRC["nodejs/src/"]
        JAVA_SRC["java/src/"]
        RUST_SRC["rust/lancedb/src/"]
        MD_SRC["docs/src/*.md"]
        OPENAPI["docs/openapi.yml"]
    end

    subgraph "Processing Space"
        MKDOCS_CFG["docs/mkdocs.yml"]
        MKDOCSTRINGS["mkdocstrings (Python)"]
        SWAGGER["render_swagger (Cloud API)"]
        SNIPPETS["pymdownx.snippets"]
    end

    subgraph "Output Space"
        SITE["HTML Documentation Site"]
    end

    PY_SRC --> MKDOCSTRINGS
    MKDOCSTRINGS --> MKDOCS_CFG
    OPENAPI --> SWAGGER
    SWAGGER --> MKDOCS_CFG
    MD_SRC --> SNIPPETS
    SNIPPETS --> MKDOCS_CFG
    MKDOCS_CFG --> SITE
    
    style SITE stroke-width:4px
```

**Sources:**
*   [docs/mkdocs.yml:46-81]()
*   [docs/src/python/python.md:1-289]()
*   [docs/openapi.yml:1-233]()

---

## Documentation Testing and Quality

To ensure documentation reliability, the repository includes automated link checking and dependency management.

### Link Validation
The `docs-link-check.yml` workflow runs on a schedule to verify all external and internal links [.github/workflows/docs-link-check.yml:8-10]().
*   **Tooling**: Uses `lycheeverse/lychee-action` to scan Markdown files [.github/workflows/docs-link-check.yml:56-56]().
*   **Scope**: Specifically targets `docs/src/**/*.md` and checks `http`/`https` schemes [.github/workflows/docs-link-check.yml:64-70]().
*   **Reporting**: Findings are reported in a repository-global GitHub issue titled "Docs link checker report" [.github/workflows/docs-link-check.yml:25-25]().

### Build Environment
The documentation build requirements are pinned in `docs/requirements.txt` to ensure reproducible builds across CI and local environments. Key dependencies include `mkdocs-material`, `mkdocstrings[python]`, and `pydantic` [docs/requirements.txt:1-9]().

### Code-to-Docs Entity Mapping

This diagram maps specific codebase entities to their corresponding documentation entry points.

**Entity Mapping**
```mermaid
classDiagram
    class PythonAPI {
        +lancedb.connect()
        +lancedb.table.Table
        +lancedb.query.LanceQueryBuilder
    }
    class CloudAPI {
        +/v1/table/
        +/v1/table/{name}/query/
    }
    class DocsConfig {
        +mkdocs.yml
        +requirements.txt
        +openapi.yml
    }

    PythonAPI --> "docs/src/python/python.md" : "Documented via mkdocstrings"
    CloudAPI --> "docs/openapi.yml" : "Defined as OpenAPI"
    DocsConfig --> "MkDocs Build" : "Orchestrates site generation"
```

**Sources:**
*   [.github/workflows/docs-link-check.yml:1-77]()
*   [docs/requirements.txt:1-9]()
*   [docs/mkdocs.yml:132-139]()

---

# Page: AI Agent Skills and Plugins

# AI Agent Skills and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [nodejs/CLAUDE.md](nodejs/CLAUDE.md)
- [plugins/lancedb/skills/lancedb/SKILL.md](plugins/lancedb/skills/lancedb/SKILL.md)
- [plugins/lancedb/skills/lancedb/references/branch_ops.md](plugins/lancedb/skills/lancedb/references/branch_ops.md)
- [plugins/lancedb/skills/lancedb/references/python/api_reference.md](plugins/lancedb/skills/lancedb/references/python/api_reference.md)
- [plugins/lancedb/skills/lancedb/references/remote_connect.md](plugins/lancedb/skills/lancedb/references/remote_connect.md)
- [plugins/lancedb/skills/lancedb/references/remote_jobs.md](plugins/lancedb/skills/lancedb/references/remote_jobs.md)
- [python/AGENTS.md](python/AGENTS.md)
- [python/CLAUDE.md](python/CLAUDE.md)

</details>



This page documents the AI coding assistant skill definitions located in `plugins/lancedb/`. These skills provide the necessary context and rules for AI agents to author, review, and debug LanceDB pipelines across Python and TypeScript SDKs, ensuring portability between local OSS and remote Enterprise/Cloud environments.

## Overview of the LanceDB Skill

The LanceDB skill is designed to guide AI agents in producing idiomatic code that adheres to performance defaults for ingestion, indexing, and filtering. It specifically addresses the architectural differences between local (in-process) and remote (LanceDB Cloud/Enterprise) backends [plugins/lancedb/skills/lancedb/SKILL.md:1-18]().

### Core Portability Rules

A critical constraint for AI agents is the **Core Portability Rule**: agents must not assume that local table APIs (which allow full materialization) are available or safe on remote tables [plugins/lancedb/skills/lancedb/SKILL.md:43-46]().

| Feature | Local (OSS) | Remote (Cloud/Enterprise) | Portability Guidance |
| :--- | :--- | :--- | :--- |
| **Materialization** | `to_pandas()`, `to_arrow()` | **Unsafe/Unavailable** | Use `limit()` and `select()` before converting [plugins/lancedb/skills/lancedb/SKILL.md:47-56](). |
| **Optimization** | `table.optimize()` required | **Automatic** | Do not call `optimize()` for remote tables [plugins/lancedb/skills/lancedb/SKILL.md:38-39](). |
| **Write Mode** | `mode="overwrite"` is safe | **Unsafe (Cache Race)** | Never drop-then-reuse names within 5 minutes on Enterprise [plugins/lancedb/skills/lancedb/SKILL.md:57-64](). |

**Sources:** [plugins/lancedb/skills/lancedb/SKILL.md:1-74](), [plugins/lancedb/skills/lancedb/references/python/api_reference.md:61-71]()

---

## Natural Language to Code Entity Mapping

The following diagrams bridge natural language requirements to specific code entities and file locations within the LanceDB project.

### Diagram 1: Pipeline Authoring Workflow
This diagram maps the high-level workflow described in the skill definition to the underlying SDK abstractions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Create a portable pipeline'"]
        NL2["'Perform a vector search'"]
        NL3["'Manage table versions'"]
    end

    subgraph "Code Entity Space"
        CE1["lancedb.connect() / connect_async()"]
        CE2["table.search(vec).limit(k)"]
        CE3["table.branches.create(name)"]
        
        PY_PAT["python/lancedb/table.py"]
        TS_PAT["nodejs/src/table.ts"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    
    CE1 -.-> PY_PAT
    CE2 -.-> PY_PAT
    CE3 -.-> TS_PAT
```
**Sources:** [plugins/lancedb/skills/lancedb/SKILL.md:19-34](), [plugins/lancedb/skills/lancedb/references/branch_ops.md:23-54](), [plugins/lancedb/skills/lancedb/references/python/api_reference.md:5-29]()

### Diagram 2: Remote Job Execution
This diagram maps requests for background work (jobs) to the REST API and the `geneva` internal manager.

```mermaid
graph LR
    subgraph "Natural Language Space"
        REQ1["'List background index builds'"]
        REQ2["'Cancel a backfill'"]
        REQ3["'Check UDF job status'"]
    end

    subgraph "Code Entity Space"
        REST1["POST /v1/jobs/list"]
        REST2["POST /v1/jobs/cancel"]
        GENEVA["geneva.jobs.JobStateManager"]
        
        FILE1["references/remote_jobs.md"]
        FILE2["references/remote_connect.md"]
    end

    REQ1 --> REST1
    REQ2 --> REST2
    REQ3 --> GENEVA
    
    REST1 --> FILE1
    REST2 --> FILE1
    GENEVA --> FILE1
    FILE1 -.-> FILE2
```
**Sources:** [plugins/lancedb/skills/lancedb/references/remote_jobs.md:1-137](), [plugins/lancedb/skills/lancedb/references/remote_connect.md:1-10]()

---

## Branch Operations and Isolation

LanceDB supports isolated, writable lines of history. There is no global "switch branch" state; instead, operations are scoped to the `Table` handle returned by the branch manager [plugins/lancedb/skills/lancedb/references/branch_ops.md:7-18]().

### Python Branching Pattern
```python
table = db.open_table("my_table")
# Create returns a new handle scoped to the branch
branch_handle = table.branches.create("new-feature")
# Operations on branch_handle do not affect 'table' (main)
branch_handle.add(new_data) 
```
[plugins/lancedb/skills/lancedb/references/branch_ops.md:23-51]()

### TypeScript Branching Pattern
```typescript
const table = await db.openTable("my_table");
const branches = await table.branches();
const branchHandle = await branches.create("new-feature");
await branchHandle.add(newData);
```
[plugins/lancedb/skills/lancedb/references/branch_ops.md:55-88]()

**Sources:** [plugins/lancedb/skills/lancedb/references/branch_ops.md:1-103]()

---

## Column Metadata Conventions

AI agents use the `update_field_metadata` API to manage column-level documentation and logical grouping. The skill enforces specific key conventions for metadata [plugins/lancedb/skills/lancedb/references/python/api_reference.md:106-117]().

| Key Convention | Purpose |
| :--- | :--- |
| `lancedb:description` | Human-readable field description. |
| `lancedb:tag:<name>` | Categorization tags (e.g., `lancedb:tag:field_type`). |
| `lancedb:logical-column` | Logical column family grouping. |

**Sources:** [plugins/lancedb/skills/lancedb/references/python/api_reference.md:106-118]()

---

## Remote Server Connections and Jobs

For Enterprise-only operations such as Job management, agents must resolve a remote connection using the `lance-namespace` OpenAPI specification [plugins/lancedb/skills/lancedb/references/remote_connect.md:1-10]().

### Connection Resolution
Agents are instructed to look for `LANCEDB_API_KEY` and `LANCEDB_HOST` environment variables before asking the user for credentials [plugins/lancedb/skills/lancedb/references/remote_connect.md:17-24]().

### Job Management (REST API)
Remote jobs (index builds, backfills) are managed via `POST` requests to `{base_url}/v1/jobs/` [plugins/lancedb/skills/lancedb/references/remote_jobs.md:1-12]().
* **List:** `/v1/jobs/list` [plugins/lancedb/skills/lancedb/references/remote_jobs.md:14-18]().
* **Describe:** `/v1/jobs/describe` (returns `job_state`: `IN_PROGRESS`, `DONE`, etc.) [plugins/lancedb/skills/lancedb/references/remote_jobs.md:58-74]().
* **Query Events:** `/v1/jobs/query_events` (returns Arrow IPC stream) [plugins/lancedb/skills/lancedb/references/remote_jobs.md:86-96]().

**Sources:** [plugins/lancedb/skills/lancedb/references/remote_connect.md:1-45](), [plugins/lancedb/skills/lancedb/references/remote_jobs.md:1-151]()

---

## Diagnostics and Validation

### `check_materialization.py`
Agents should run the `scripts/check_materialization.py` script when reviewing existing codebases to identify unsafe table-level materialization calls (e.g., `to_pandas()` without a `limit()`) that would break remote portability [plugins/lancedb/skills/lancedb/SKILL.md:40]().

### Performance Diagnostics
Agents are encouraged to use diagnostic methods to tune queries before recommending index changes:
* `table.search().analyze_plan()`: Returns the execution plan [plugins/lancedb/skills/lancedb/references/python/api_reference.md:99-100]().
* `table.index_stats(index_name)`: Returns statistics for a specific index [plugins/lancedb/skills/lancedb/references/python/api_reference.md:101]().

**Sources:** [plugins/lancedb/skills/lancedb/SKILL.md:40-41](), [plugins/lancedb/skills/lancedb/references/python/api_reference.md:97-104]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [java/pom.xml](java/pom.xml)
- [nodejs/lancedb/indices.ts](nodejs/lancedb/indices.ts)
- [nodejs/lancedb/query.ts](nodejs/lancedb/query.ts)
- [nodejs/package-lock.json](nodejs/package-lock.json)
- [nodejs/src/index.rs](nodejs/src/index.rs)
- [nodejs/src/query.rs](nodejs/src/query.rs)
- [python/Cargo.toml](python/Cargo.toml)
- [python/python/lancedb/_lancedb.pyi](python/python/lancedb/_lancedb.pyi)
- [python/python/lancedb/index.py](python/python/lancedb/index.py)
- [python/python/lancedb/query.py](python/python/lancedb/query.py)
- [python/python/lancedb/remote/table.py](python/python/lancedb/remote/table.py)
- [python/python/lancedb/table.py](python/python/lancedb/table.py)
- [python/python/lancedb/types.py](python/python/lancedb/types.py)
- [python/python/tests/test_fts.py](python/python/tests/test_fts.py)
- [python/python/tests/test_hybrid_query.py](python/python/tests/test_hybrid_query.py)
- [python/python/tests/test_index.py](python/python/tests/test_index.py)
- [python/python/tests/test_query.py](python/python/tests/test_query.py)
- [python/python/tests/test_table.py](python/python/tests/test_table.py)
- [python/src/index.rs](python/src/index.rs)
- [python/src/query.rs](python/src/query.rs)
- [python/src/table.rs](python/src/table.rs)
- [rust/lancedb/src/connection.rs](rust/lancedb/src/connection.rs)
- [rust/lancedb/src/database.rs](rust/lancedb/src/database.rs)
- [rust/lancedb/src/database/listing.rs](rust/lancedb/src/database/listing.rs)
- [rust/lancedb/src/database/namespace.rs](rust/lancedb/src/database/namespace.rs)
- [rust/lancedb/src/index.rs](rust/lancedb/src/index.rs)
- [rust/lancedb/src/index/vector.rs](rust/lancedb/src/index/vector.rs)
- [rust/lancedb/src/query.rs](rust/lancedb/src/query.rs)
- [rust/lancedb/src/remote.rs](rust/lancedb/src/remote.rs)
- [rust/lancedb/src/remote/db.rs](rust/lancedb/src/remote/db.rs)
- [rust/lancedb/src/remote/table.rs](rust/lancedb/src/remote/table.rs)
- [rust/lancedb/src/table.rs](rust/lancedb/src/table.rs)

</details>



This glossary defines technical terms, domain-specific jargon, and codebase-specific abstractions used within the LanceDB project. It serves as a reference for onboarding engineers to understand the underlying implementation of the multimodal AI lakehouse.

## Core Concepts & Data Structures

### Lance Format
The underlying columnar data format designed for high-performance machine learning workloads and random access. It is the storage foundation for LanceDB, managed via the `lance` and `lance-file` crates.
*   **Implementation**: Defined in the external `lance` repository, integrated via `workspace.dependencies` [Cargo.toml:16-29]().
*   **Data Flow**: Data is written to disk using `lance::dataset::WriteParams` [rust/lancedb/src/table.rs:22-22]().

### RecordBatch
An Apache Arrow structure representing a horizontal slice of a table (a chunk of rows). It is the primary unit of data movement between Rust core and the language SDKs.
*   **Implementation**: `arrow_array::RecordBatch` [rust/lancedb/src/table.rs:7-7]().
*   **FFI Usage**: Passed through the C Data Interface in Java [java/pom.xml:81-84]() or converted via PyO3 in Python [python/Cargo.toml:29-29]().

### Table Abstraction
The logical representation of a collection of data. In the Rust core, this is managed via traits and implementations that distinguish between local and remote storage.
*   **NativeTable**: A table stored on a local filesystem or object store (S3/GCS/Azure). Managed by `lance::dataset::Dataset` via `DatasetConsistencyWrapper` [rust/lancedb/src/table/dataset.rs:26-30]().
*   **RemoteTable**: A table hosted on a managed LanceDB service, accessed via REST API [rust/lancedb/src/remote/table.rs:71-80]().
*   **Implementation**: `rust/lancedb/src/table.rs` [rust/lancedb/src/table.rs:177-181]().

---

## Natural Language to Code Mapping

### Search Execution Flow
The following diagram maps high-level search concepts to the specific classes and traits that handle them in the Rust core and Python bindings.

Title: Search Logic Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Find similar vectors'"]
        B["'Filter by metadata'"]
        C["'Full Text Search'"]
    end

    subgraph "Code Entity Space (Rust & Python)"
        A --> VQ["VectorQuery (rust/lancedb/src/query.rs)"]
        B --> EX["datafusion_expr::Expr"]
        C --> FTS["MatchQuery (rust/lancedb/src/table/query.rs)"]
        
        VQ --> PVQ["LanceVectorQueryBuilder (python/python/lancedb/query.py)"]
        FTS --> PFTS["LanceFtsQueryBuilder (python/python/lancedb/query.py)"]
        EX --> PEX["Expr (python/python/lancedb/expr.py)"]
    end

    subgraph "Execution Layer"
        PVQ --> DF["DataFusion ExecutionPlan"]
        PFTS --> DF
        DF --> RB["RecordBatchStream (rust/lancedb/src/table.rs)"]
    end
```
Sources: [rust/lancedb/src/query.rs:60-60](), [rust/lancedb/src/table/query.rs:29-29](), [python/python/lancedb/query.py:89-89](), [python/python/lancedb/expr.py:1-50]()

### Table Management Mapping
Mapping of user actions to the internal Table and Database management entities.

Title: Table Management Entities
```mermaid
graph LR
    subgraph "User API"
        U["db.create_table()"]
        T["table.add()"]
    end

    subgraph "Rust Core Entities"
        U --> DB["Database Trait (rust/lancedb/src/database.rs)"]
        DB --> LDB["ListingDatabase (rust/lancedb/src/database/listing.rs)"]
        DB --> RDB["RemoteDatabase (rust/lancedb/src/remote/db.rs)"]
        
        T --> ATB["AddDataBuilder (rust/lancedb/src/table.rs)"]
        ATB --> DCW["DatasetConsistencyWrapper (rust/lancedb/src/table/dataset.rs)"]
    end

    subgraph "Storage Layer"
        LDB --> OS["object_store::ObjectStore"]
        DCW --> LDT["lance::dataset::Dataset"]
    end
```
Sources: [rust/lancedb/src/database.rs:25-28](), [rust/lancedb/src/table.rs:89-89](), [rust/lancedb/src/table/dataset.rs:26-26]()

---

## Indexing Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **IVF-PQ** | Inverted File Index with Product Quantization. Clusters vectors and compresses them. | `IvfPq` [python/python/lancedb/index.py:63-63]() |
| **HNSW** | Hierarchical Navigable Small Worlds. A graph-based index for fast vector similarity search. | `HnswPq` [python/python/lancedb/index.py:69-69]() |
| **Refine Factor** | An optional step in ANN search where more results are fetched and re-ranked using full-precision vectors. | `Query` [rust/lancedb/src/query.rs:60-60]() |
| **Scalar Index** | Indexes for non-vector data types (B-Tree, Bitmap, LabelList) used to speed up `WHERE` clauses. | `BTree`, `Bitmap`, `LabelList` [python/python/lancedb/index.py:61-67]() |

---

## System Abbreviations

*   **FFI (Foreign Function Interface)**: The mechanism used to expose Rust functionality to Python (via `PyO3`) and Node.js (via `NAPI-RS`).
    *   Python: `lancedb-python` crate [python/Cargo.toml:2-2]()
    *   Node.js: `@lancedb/lancedb` package [nodejs/package-lock.json:2-2]()
*   **ANN (Approximate Nearest Neighbor)**: The category of algorithms (like IVF-PQ) used to search high-dimensional vector spaces.
*   **FTS (Full-Text Search)**: Keyword-based search implemented using the Tantivy engine integrated into Lance.
    *   Implementation: `LanceFtsQueryBuilder` [python/python/lancedb/query.py:86-86]()
*   **RRF (Reciprocal Rank Fusion)**: An algorithm used in Hybrid Search to merge rankings from vector search and FTS.
    *   Implementation: `RRFReranker` [python/python/lancedb/rerankers/rrf.py:42-42]()

## Domain Concepts

### Embedding Function
A function that transforms unstructured data (text, images) into a vector (embedding). LanceDB provides a registry to manage these automatically during ingestion and query.
*   **Registry**: `EmbeddingFunctionRegistry` [python/python/lancedb/embeddings.py:59-59]().
*   **Config**: `EmbeddingDefinition` [rust/lancedb/src/table.rs:54-54]().

### Reranker
A secondary model or algorithm applied to the results of a search to improve precision.
*   **Base Class**: `Reranker` [python/python/lancedb/rerankers/base.py:41-41]().
*   **Implementation**: `RRFReranker` [python/python/lancedb/rerankers/rrf.py:42-42]().

### Compaction
The process of merging small data files into larger ones to optimize read performance and clean up deleted fragments.
*   **Options**: `CompactionOptions` [rust/lancedb/src/table.rs:104-104]().
*   **Stats**: `CompactionStats` [python/python/lancedb/table.py:176-176]().

Sources: [rust/lancedb/src/table.rs:1-111](), [python/python/lancedb/table.py:1-200](), [python/python/lancedb/query.py:1-100](), [Cargo.toml:1-60]()