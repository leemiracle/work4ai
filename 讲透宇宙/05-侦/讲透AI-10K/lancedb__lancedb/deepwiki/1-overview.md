<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · page 1 Overview · fetched 2026-11-19 -->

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

