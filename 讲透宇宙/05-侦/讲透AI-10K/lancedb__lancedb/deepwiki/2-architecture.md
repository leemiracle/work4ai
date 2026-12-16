<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · page 2 Architecture · fetched 2026-11-19 -->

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

