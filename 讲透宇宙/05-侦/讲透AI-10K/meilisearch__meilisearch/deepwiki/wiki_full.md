# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [crates/build-info/Cargo.toml](crates/build-info/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/file-store/Cargo.toml](crates/file-store/Cargo.toml)
- [crates/flatten-serde-json/Cargo.toml](crates/flatten-serde-json/Cargo.toml)
- [crates/index-scheduler/Cargo.toml](crates/index-scheduler/Cargo.toml)
- [crates/json-depth-checker/Cargo.toml](crates/json-depth-checker/Cargo.toml)
- [crates/meilisearch-auth/Cargo.toml](crates/meilisearch-auth/Cargo.toml)
- [crates/meilisearch-types/Cargo.toml](crates/meilisearch-types/Cargo.toml)
- [crates/meilisearch/Cargo.toml](crates/meilisearch/Cargo.toml)
- [crates/meilitool/Cargo.toml](crates/meilitool/Cargo.toml)
- [crates/milli/Cargo.toml](crates/milli/Cargo.toml)
- [crates/openapi-generator/Cargo.toml](crates/openapi-generator/Cargo.toml)
- [crates/tracing-trace/Cargo.toml](crates/tracing-trace/Cargo.toml)
- [crates/xtask/Cargo.toml](crates/xtask/Cargo.toml)
- [download-latest.sh](download-latest.sh)

</details>



Meilisearch is a fast search engine written in Rust that provides full-text search, semantic search via vector embeddings, and hybrid search capabilities through a RESTful HTTP API. The system is designed for sub-50-millisecond search responses with built-in typo tolerance, filtering, faceted search, and geosearch.

The codebase is organized as a Rust workspace containing multiple crates that provide distinct functionality layers. The primary user-facing application is the `meilisearch` HTTP server crate, which depends on the `index-scheduler` for task orchestration and `milli` for the core search engine implementation.

This page provides an overview of Meilisearch's purpose, key features, high-level architecture, and technology stack. For detailed information about specific subsystems, refer to other pages in this wiki.

## What is Meilisearch

Meilisearch processes documents in JSON, CSV, or NDJSON formats and builds optimized LMDB-backed search indexes. Documents are indexed through a parallel extraction pipeline in the `milli` crate, which creates inverted indexes for keyword search and vector indexes for semantic search using the `arroy` library.

The system exposes a RESTful API built on `actix-web` that handles document ingestion, search queries, and administrative operations. All write operations (document additions, index creation, settings changes) are enqueued as tasks in the `IndexScheduler`, which processes them asynchronously with automatic batching for efficiency.

**Sources:** [README.md:26-28](), [README.md:52-62](), [Cargo.toml:1-27]()

## Key Features

### Search Capabilities

| Feature | Implementation | Description |
|---------|----------------|-------------|
| **Keyword Search** | `milli` inverted indexes | Full-text search with word-level matching using inverted indexes. |
| **Semantic Search** | `arroy` vector store | Vector similarity search using embeddings from OpenAI, HuggingFace, or Ollama. |
| **Hybrid Search** | Weighted fusion | Combines keyword and semantic search with configurable semantic ratios. |
| **Typo Tolerance** | `charabia` tokenization | Automatic handling of typos and misspellings with configurable distance thresholds. |
| **Filtering** | `filter-parser` AST | Complex filter expressions parsed into an abstract syntax tree. |
| **Faceted Search** | `milli` facet databases | Pre-computed facet distributions for fast faceted navigation. |
| **Geosearch** | `_geo` attribute | Location-based filtering and sorting using latitude/longitude coordinates. |

### Architecture Features

| Feature | Implementation | Description |
|---------|----------------|-------------|
| **Asynchronous Processing** | `IndexScheduler` task queue | Background task execution with auto-batching and priority handling. |
| **Multi-tenancy** | Tenant tokens (JWT) | Document-level access control using API keys and tenant tokens. |
| **Ranking Customization** | Ranking rules pipeline | Configurable rules: `words`, `typo`, `proximity`, `attribute`, `sort`, `exactness`. |
| **Language Support** | `charabia` library | Tokenization and normalization for multiple languages including CJK support. |
| **Webhooks** | NDJSON notifications | HTTP callbacks on task completion events. |

### Platform Features

| Feature | Implementation | Description |
|---------|----------------|-------------|
| **HTTP API** | `actix-web` routes | RESTful API with OpenAPI specification generated via `utoipa` annotations. |
| **Authentication** | `meilisearch-auth` crate | API key management with fine-grained permission scopes. |
| **CLI Tools** | `meilitool` crate | Command-line administration utilities for database operations. |

**Sources:** [README.md:52-62](), [Cargo.toml:4-27](), [crates/milli/Cargo.toml:21-95]()

## System Architecture

### High-Level Component Overview

Meilisearch follows a layered architecture organized into distinct functional layers:

**Layered Architecture Diagram**

```mermaid
graph TB
    subgraph InterfaceLayer ["Interface Layer"]
        HTTP["HTTP API<br/>actix-web server<br/>meilisearch crate"]
        CLI["CLI Tools<br/>meilitool crate"]
    end
    
    subgraph ApplicationLayer ["Application Layer"]
        Routes["API Routes<br/>crates/routes"]
        Auth["Authentication<br/>meilisearch-auth crate"]
    end
    
    subgraph OrchestrationLayer ["Orchestration Layer"]
        Scheduler["IndexScheduler<br/>index-scheduler crate"]
    end
    
    subgraph CoreEngineLayer ["Core Engine Layer"]
        Milli["Search Engine<br/>milli crate"]
        VectorStore["Vector Store<br/>arroy/hannoy"]
    end
    
    subgraph StorageLayer ["Storage Layer"]
        LMDB["LMDB Databases<br/>heed wrapper"]
        FileStore["File Store<br/>file-store crate"]
    end
    
    HTTP --> Routes
    CLI --> Scheduler
    Routes --> Auth
    Routes --> Scheduler
    Scheduler --> Milli
    Milli --> VectorStore
    Scheduler --> LMDB
    Auth --> LMDB
    Milli --> LMDB
    Scheduler --> FileStore
```

**Sources:** [Cargo.toml:4-27](), [crates/meilisearch/Cargo.toml:16-112]()

### Workspace Crate Organization

The Meilisearch repository is organized as a Cargo workspace with the following crate structure. For details, see [Workspace Structure](#1.2).

**Workspace Dependency Graph**

```mermaid
graph TB
    subgraph AppCrates ["Application Crates"]
        MS["meilisearch binary"]
        MT["meilitool CLI"]
    end
    
    subgraph CoreCrates ["Core Crates"]
        IS["index-scheduler"]
        MILLI["milli core"]
    end
    
    subgraph SharedLibs ["Shared Libraries"]
        MST["meilisearch-types"]
        AUTH["meilisearch-auth"]
        DUMP["dump crate"]
        FS["file-store"]
    end
    
    subgraph ParsingUtils ["Parsing & Utilities"]
        FP["filter-parser"]
        FSJ["flatten-serde-json"]
        JDC["json-depth-checker"]
        PJP["permissive-json-pointer"]
    end
    
    MS --> IS
    MS --> AUTH
    MS --> MST
    
    MT --> IS
    MT --> MST
    
    IS --> MILLI
    IS --> MST
    IS --> AUTH
    IS --> DUMP
    IS --> FS
    
    MILLI --> MST
    MILLI --> FP
    MILLI --> FSJ
    MILLI --> JDC
    MILLI --> PJP
```

**Sources:** [Cargo.toml:4-27]()

### Entry Points and Data Flow

The system has multiple entry points that converge on the `IndexScheduler` for coordination:

**Entry Points and Task Flow**

```mermaid
graph LR
    subgraph EntryPoints ["Entry Points"]
        HTTPAPI["HTTP API"]
        CLITOOL["meilitool CLI"]
    end
    
    subgraph RequestHandlers ["Request Handlers"]
        DocRoute["crates/routes/src/lib.rs"]
    end
    
    subgraph TaskManagement ["Task Management"]
        Register["IndexScheduler::register()"]
        Tick["IndexScheduler::tick() loop"]
    end
    
    subgraph Execution ["Execution"]
        ProcessBatch["process_batch()"]
        MilliIndex["milli::Index"]
    end
    
    HTTPAPI --> DocRoute
    CLITOOL --> Register
    
    DocRoute --> Register
    Register --> Tick
    Tick --> ProcessBatch
    ProcessBatch --> MilliIndex
```

**Sources:** [crates/meilisearch/Cargo.toml:43-52](), [crates/index-scheduler/Cargo.toml:1-49]()

## Editions and Licensing

Meilisearch is distributed in two editions controlled by Cargo feature flags. For details, see [Enterprise Edition](#1.3).

### Community Edition (CE)

The default build configuration compiles only the MIT-licensed Community Edition code. This includes:

- Full-text, semantic, and hybrid search via the `milli` crate.
- HTTP API server using `actix-web`.
- Task scheduling and batching via `index-scheduler`.
- Authentication and authorization via `meilisearch-auth`.

**License:** MIT License
**Build Command:** `cargo build --release`

### Enterprise Edition (EE)

The Enterprise Edition is compiled by enabling the `enterprise` Cargo feature flag. This adds functionality in `enterprise` modules:

| Feature | Description |
|---------|-------------|
| **Document Sharding** | Distribute documents across multiple Meilisearch instances. |
| **S3 Snapshots** | Stream snapshots directly to S3 storage. |
| **Remote Instance Coordination** | Coordination for federated search and network topology. |

**License:** Business Source License 1.1 (converts to MIT after 4 years).
**Build Command:** `cargo build --release --features enterprise`

**Sources:** [Cargo.toml:1-41](), [crates/meilisearch/Cargo.toml:156]()

## Technology Stack

Meilisearch is built on carefully selected dependencies from the Rust ecosystem. For details, see [Technology Stack](#1.1).

### Key Technology Choices

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Storage Engine** | `heed` (LMDB) | Persistent, ACID-compliant storage with zero-copy reads. |
| **HTTP Framework** | `actix-web` | High-performance asynchronous HTTP server. |
| **Async Runtime** | `tokio` | Underlying event loop and multi-threading management. |
| **Tokenization** | `charabia` | Language-aware text segmentation and normalization. |
| **Vector Search** | `arroy` / `hannoy` | HNSW-based vector similarity search integrated with LMDB. |
| **Parallelism** | `rayon` | Multi-threaded indexing and data extraction. |

**Sources:** [crates/milli/Cargo.toml:21-95](), [crates/meilisearch/Cargo.toml:16-82]()

## Next Steps

For detailed information about specific aspects of Meilisearch:

- **Technology Stack**: See [Technology Stack](#1.1) for an overview of external dependencies and core libraries.
- **Workspace Structure**: See [Workspace Structure](#1.2) for crate organization and inter-crate dependencies.
- **Enterprise Edition**: See [Enterprise Edition](#1.3) for enterprise-specific features.

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/build-info/Cargo.toml](crates/build-info/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/file-store/Cargo.toml](crates/file-store/Cargo.toml)
- [crates/flatten-serde-json/Cargo.toml](crates/flatten-serde-json/Cargo.toml)
- [crates/http-client/Cargo.toml](crates/http-client/Cargo.toml)
- [crates/http-client/src/lib.rs](crates/http-client/src/lib.rs)
- [crates/http-client/src/policy.rs](crates/http-client/src/policy.rs)
- [crates/http-client/src/reqwest/mod.rs](crates/http-client/src/reqwest/mod.rs)
- [crates/http-client/src/reqwest/request.rs](crates/http-client/src/reqwest/request.rs)
- [crates/http-client/src/reqwest/resolver.rs](crates/http-client/src/reqwest/resolver.rs)
- [crates/http-client/src/ureq/config.rs](crates/http-client/src/ureq/config.rs)
- [crates/http-client/src/ureq/mod.rs](crates/http-client/src/ureq/mod.rs)
- [crates/http-client/src/ureq/resolver.rs](crates/http-client/src/ureq/resolver.rs)
- [crates/index-scheduler/Cargo.toml](crates/index-scheduler/Cargo.toml)
- [crates/json-depth-checker/Cargo.toml](crates/json-depth-checker/Cargo.toml)
- [crates/meilisearch-auth/Cargo.toml](crates/meilisearch-auth/Cargo.toml)
- [crates/meilisearch-types/Cargo.toml](crates/meilisearch-types/Cargo.toml)
- [crates/meilisearch/Cargo.toml](crates/meilisearch/Cargo.toml)
- [crates/meilitool/Cargo.toml](crates/meilitool/Cargo.toml)
- [crates/milli/Cargo.toml](crates/milli/Cargo.toml)
- [crates/openapi-generator/Cargo.toml](crates/openapi-generator/Cargo.toml)
- [crates/tracing-trace/Cargo.toml](crates/tracing-trace/Cargo.toml)
- [crates/xtask/Cargo.toml](crates/xtask/Cargo.toml)
- [external-crates/async-openai/Cargo.toml](external-crates/async-openai/Cargo.toml)
- [external-crates/reqwest-eventsource/Cargo.toml](external-crates/reqwest-eventsource/Cargo.toml)

</details>



## Purpose and Scope

This document details the core technologies, frameworks, and dependencies that form the foundation of Meilisearch. It covers the Rust ecosystem libraries used across different system layers, from the HTTP server framework to the underlying storage engines.

For information about how these technologies integrate into the overall system architecture, see [Architecture](2. Architecture) and [Workspace Structure](1.2. Workspace Structure).

## Core Technology Layers

Meilisearch is built using a stack of Rust crates organized into distinct technological layers. The workspace uses resolver version "2" and manages 26 members including internal crates like `milli` and `index-scheduler` [Cargo.toml:1-27]().

```mermaid
graph TB
    subgraph presentation["Presentation Layer"]
        actix_web["actix-web"]
        actix_cors["actix-cors"]
        actix_http["actix-http"]
    end

    subgraph business["Business Logic Layer"]
        milli["milli"]
        index_scheduler["index-scheduler"]
        meilisearch_auth["meilisearch-auth"]
    end

    subgraph processing["Processing Layer"]
        charabia["charabia"]
        arroy["arroy"]
        hannoy["hannoy"]
        candle_core["candle-core"]
    end

    subgraph storage["Storage Layer"]
        heed["heed"]
        grenad["grenad"]
        roaring["roaring"]
        file_store["file-store"]
    end

    subgraph runtime["Runtime Layer"]
        tokio["tokio"]
        rayon["rayon"]
        crossbeam["crossbeam-channel"]
    end

    subgraph observability["Observability Layer"]
        tracing["tracing"]
        prometheus["prometheus"]
        serde_json["serde-json"]
    end

    actix_web --> milli
    milli --> charabia
    milli --> arroy
    milli --> hannoy
    milli --> heed
    index_scheduler --> milli
    index_scheduler --> file_store
    milli --> grenad
    heed --> tokio
    rayon --> tokio
```

Sources: [Cargo.toml:1-27](), [crates/meilisearch/Cargo.toml:16-114](), [crates/milli/Cargo.toml:14-125]()

## Web Framework Stack

The HTTP server layer is built on the Actix Web ecosystem, providing high-performance asynchronous request handling.

| Component | Purpose | Key Features |
|-----------|---------|-------------|
| `actix-web` | Core HTTP framework | Async handlers, macros, and cookies [crates/meilisearch/Cargo.toml:22-28]() |
| `actix-cors` | Cross-origin resource sharing | CORS policy enforcement [crates/meilisearch/Cargo.toml:16]() |
| `actix-http` | Low-level HTTP | Brotli/Gzip compression, rustls integration [crates/meilisearch/Cargo.toml:17-21]() |
| `utoipa` | OpenAPI generation | Compile-time OpenAPI spec generation [crates/meilisearch/Cargo.toml:95-103]() |

Sources: [crates/meilisearch/Cargo.toml:16-28](), [crates/meilisearch/Cargo.toml:95-103]()

## Search Engine Core Stack (milli)

The search functionality is powered by `milli`, a library designed for high-performance text processing and retrieval [crates/milli/Cargo.toml:2]().

### Text Processing and Tokenization
Meilisearch uses `charabia` for text analysis, supporting multiple specialized tokenizations (Chinese, Japanese, Hebrew, etc.) via feature flags [crates/milli/Cargo.toml:21, 142-178]().

### Vector and Semantic Search
Meilisearch implements hybrid search by combining traditional keyword search with vector embeddings.

| Component | Purpose | Details |
|-----------|---------|---------|
| `arroy` | Vector Database | HNSW-based ANN search on top of LMDB [crates/milli/Cargo.toml:94]() |
| `hannoy` | Vector Database | Alternative backend with `arroy` integration [crates/milli/Cargo.toml:95]() |
| `candle-core` | ML Framework | Tensor operations for local embeddings [crates/milli/Cargo.toml:77]() |
| `async-openai` | API Client | External embedding service integration [crates/meilisearch/Cargo.toml:105]() |

```mermaid
graph TB
    subgraph input["Document Ingestion"]
        json["serde_json::Value"]
    end

    subgraph processing["milli::update"]
        tokenizer["charabia::Tokenizer"]
        vector_points["milli::vector::extract_vector_points"]
    end

    subgraph storage["Vector Storage"]
        arroy_writer["arroy::Writer"]
        hannoy_writer["hannoy::Writer"]
    end

    subgraph backends["Embedder Implementations"]
        openai["async_openai::Client"]
        candle["candle_core::Tensor"]
        ollama["Ollama (experimental)"]
    end

    json --> tokenizer
    tokenizer --> vector_points
    vector_points --> backends
    backends --> arroy_writer
    backends --> hannoy_writer
```

Sources: [crates/milli/Cargo.toml:21, 77-95](), [crates/meilisearch/Cargo.toml:105, 143]()

## Data Storage Stack

Meilisearch uses a multi-layered storage approach optimized for both performance and data integrity.

### Primary Storage Engine
`heed` serves as the primary LMDB wrapper, providing ACID transactions and zero-copy reads [crates/milli/Cargo.toml:38-41](). It is configured with `debug-assertions` in release mode to detect disk corruption [Cargo.toml:54-55]().

### Specialized Data Structures
- **Roaring Bitmaps**: Used for document ID sets and facet filtering via the `roaring` crate [crates/milli/Cargo.toml:53]().
- **Grenad**: Facilitates external sorting of immutable key-value pairs during indexing [crates/milli/Cargo.toml:34-37]().
- **FST**: Finite State Transducers for prefix search and typo tolerance [crates/milli/Cargo.toml:30]().
- **OBKV**: Ordered Key-Value pairs for document field storage [crates/milli/Cargo.toml:48]().

```mermaid
graph LR
    subgraph core["milli::Index"]
        main_db["heed::Database"]
        fields_ids_map["FieldsIdsMap"]
    end

    subgraph structures["Data Structures"]
        bitmap["roaring::RoaringBitmap"]
        kv_reader["obkv::KvReader"]
        fst_set["fst::Set"]
    end

    subgraph disk["Persistence"]
        lmdb["data.mdb"]
        updates["update_files/ (file-store)"]
    end

    main_db --> bitmap
    main_db --> kv_reader
    main_db --> fst_set
    main_db --> lmdb
    core --> updates
```

Sources: [crates/milli/Cargo.toml:30-53](), [Cargo.toml:54-55](), [.gitignore:7-8]()

## Asynchronous Runtime and Concurrency

The system leverages `tokio` for its main asynchronous runtime [crates/meilisearch/Cargo.toml:82]().

### Parallelism
- **Rayon**: Used for data-parallel operations like document indexing and batch processing [crates/milli/Cargo.toml:52]().
- **BBQueue**: A lock-free SPSC (Single Producer Single Consumer) queue used for efficient inter-thread communication during extraction [crates/milli/Cargo.toml:107]().
- **Flume**: Multi-producer multi-consumer channels for data transfer [crates/milli/Cargo.toml:108]().

Sources: [crates/meilisearch/Cargo.toml:82](), [crates/milli/Cargo.toml:52, 107, 108]()

## Observability and Security

### Security
- **JWT**: `jsonwebtoken` is used for managing API keys and tenant tokens [crates/meilisearch/Cargo.toml:48]().
- **Auth**: The `meilisearch-auth` crate handles internal permission logic [crates/meilisearch/Cargo.toml:51]().

### Observability
- **Tracing**: Structured logging via `tracing` and `tracing-subscriber` [crates/meilisearch/Cargo.toml:88-91]().
- **Metrics**: `prometheus` for exporting system and search metrics [crates/meilisearch/Cargo.toml:62]().
- **System Info**: `sysinfo` for monitoring disk and memory usage [crates/meilisearch/Cargo.toml:73]().

Sources: [crates/meilisearch/Cargo.toml:48-91]()

## Enterprise Edition

The Enterprise Edition (EE) is activated via the `enterprise` feature flag across multiple crates [crates/meilisearch/Cargo.toml:156](). It enables advanced capabilities such as:
- Distributed instance coordination.
- S3 integration for snapshots via `rusty-s3` [crates/index-scheduler/Cargo.toml:47]().
- Remote document sharding and instance coordination logic.

Sources: [crates/meilisearch/Cargo.toml:156](), [crates/milli/Cargo.toml:146](), [crates/index-scheduler/Cargo.toml:47, 59]()

---

# Page: Workspace Structure

# Workspace Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/build-info/Cargo.toml](crates/build-info/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/file-store/Cargo.toml](crates/file-store/Cargo.toml)
- [crates/flatten-serde-json/Cargo.toml](crates/flatten-serde-json/Cargo.toml)
- [crates/index-scheduler/Cargo.toml](crates/index-scheduler/Cargo.toml)
- [crates/json-depth-checker/Cargo.toml](crates/json-depth-checker/Cargo.toml)
- [crates/meilisearch-auth/Cargo.toml](crates/meilisearch-auth/Cargo.toml)
- [crates/meilisearch-types/Cargo.toml](crates/meilisearch-types/Cargo.toml)
- [crates/meilisearch/Cargo.toml](crates/meilisearch/Cargo.toml)
- [crates/meilitool/Cargo.toml](crates/meilitool/Cargo.toml)
- [crates/milli/Cargo.toml](crates/milli/Cargo.toml)
- [crates/openapi-generator/Cargo.toml](crates/openapi-generator/Cargo.toml)
- [crates/routes-macros/src/lib.rs](crates/routes-macros/src/lib.rs)
- [crates/routes-macros/src/path.rs](crates/routes-macros/src/path.rs)
- [crates/routes-macros/src/request.rs](crates/routes-macros/src/request.rs)
- [crates/routes-macros/src/routes.rs](crates/routes-macros/src/routes.rs)
- [crates/routes/Cargo.toml](crates/routes/Cargo.toml)
- [crates/routes/src/lib.rs](crates/routes/src/lib.rs)
- [crates/tracing-trace/Cargo.toml](crates/tracing-trace/Cargo.toml)
- [crates/xtask/Cargo.toml](crates/xtask/Cargo.toml)

</details>



## Purpose and Scope

This document describes the organization of the Meilisearch Rust workspace, including all workspace member crates, their responsibilities, and dependencies between them. The workspace contains 24 internal crates plus 2 external forked crates, organized into distinct layers based on their function.

For information about external library dependencies (tokio, actix-web, heed, etc.), see [Technology Stack](#1.1). For details about the CI/CD build system that operates on this workspace, see [CI/CD Pipeline](#9.2).

**Sources:** [Cargo.toml:1-27]()

## Workspace Configuration

The workspace is defined in the root `Cargo.toml` using Cargo's resolver version 2. All member crates share a common version number (1.51.0 at the time of documentation) and metadata including authors, license (MIT), and edition (2021).

```toml
[workspace]
resolver = "2"
members = [
    "crates/meilisearch",
    "crates/meilitool",
    # ... 24 additional members
]

[workspace.package]
version = "1.51.0"
edition = "2021"
license = "MIT"
```

The workspace configuration also includes shared profile settings for release and development builds, with specific optimizations for performance-critical dependencies like `heed` (LMDB wrapper), `flate2`, `grenad`, `roaring`, and `gemm-f16`.

**Sources:** [Cargo.toml:1-66]()

## Crate Organization by Layer

The workspace members are organized into functional layers:

| Layer | Crates | Purpose |
|-------|--------|---------|
| **Application** | `meilisearch`, `meilitool` | User-facing HTTP server and CLI tools |
| **Orchestration** | `index-scheduler` | Task queue, batch processing, background jobs |
| **Core Engine** | `milli` | Search indexing, query execution, vector operations |
| **Shared Types** | `meilisearch-types`, `meilisearch-auth`, `dump`, `file-store`, `routes` | Common data structures, authentication, serialization, API routes |
| **Data Processing** | `filter-parser`, `flatten-serde-json`, `json-depth-checker`, `permissive-json-pointer` | JSON processing, filter parsing |
| **Development** | `fuzzers`, `xtask`, `meili-snap`, `tracing-trace`, `openapi-generator`, `build-info`, `routes-macros` | Testing, benchmarking, build automation, procedural macros |
| **HTTP Client** | `http-client` | Shared HTTP client utilities |
| **External Forks** | `async-openai`, `async-openai-macros` | Forked OpenAI SDK with customizations |

**Sources:** [Cargo.toml:3-27]()

## Workspace Member Details

### Application Crates

#### meilisearch
The main HTTP server binary. Implements the `actix-web` application, routing, and serves as the primary entry point. It depends on `index-scheduler` for task management and `milli` (via `meilisearch-types`) for search logic.

**Location:** `crates/meilisearch/`
**Sources:** [crates/meilisearch/Cargo.toml:1-114]()

#### meilitool
Command-line administration tool for database maintenance. It can interact directly with the database files or dumps.

**Location:** `crates/meilitool/`
**Sources:** [crates/meilitool/Cargo.toml:1-23]()

### Orchestration Layer

#### index-scheduler
Central task orchestration system. Manages the task queue stored in LMDB, implements autobatching logic, and dispatches processing to `milli`. It is the coordination layer between the HTTP API and the core engine.

**Location:** `crates/index-scheduler/`
**Sources:** [crates/index-scheduler/Cargo.toml:1-48]()

### Core Engine

#### milli
The core search engine library. Implements document indexing, keyword search, vector search (using `arroy` and `hannoy`), and filter evaluation. It is independent of the HTTP server.

**Location:** `crates/milli/`
**Sources:** [crates/milli/Cargo.toml:1-124]()

### Shared Types and Utilities

#### meilisearch-types
Shared type definitions used across the workspace. It acts as the common vocabulary, defining `Task`, `Settings`, and `ErrorCode`.

**Location:** `crates/meilisearch-types/`
**Sources:** [crates/meilisearch-types/Cargo.toml:1-55]()

#### routes and routes-macros
`routes` defines the API structure, while `routes-macros` provides procedural macros like `#[routes::path]` and `#[routes::request]` to wrap `utoipa` and `deserr` for API documentation and validation.

**Location:** `crates/routes/`, `crates/routes-macros/`
**Sources:** [crates/routes-macros/src/lib.rs:53-211](), [crates/routes-macros/src/request.rs:8-38]()

## Dependency Graph

The following diagram shows the primary dependencies between workspace crates:

```mermaid
graph TD
    meilisearch["meilisearch<br/>(HTTP Server)"]
    meilitool["meilitool<br/>(CLI)"]
    
    index_scheduler["index-scheduler<br/>(Task Orchestration)"]
    milli["milli<br/>(Search Core)"]
    
    meilisearch_types["meilisearch-types<br/>(Shared Types)"]
    meilisearch_auth["meilisearch-auth<br/>(Auth)"]
    dump["dump<br/>(Export/Import)"]
    file_store["file-store<br/>(Storage)"]
    routes["routes<br/>(API Definitions)"]
    routes_macros["routes-macros<br/>(Proc Macros)"]
    
    meilisearch --> index_scheduler
    meilisearch --> meilisearch_types
    meilisearch --> meilisearch_auth
    meilisearch --> dump
    meilisearch --> routes
    
    meilitool --> dump
    meilitool --> meilisearch_types
    
    index_scheduler --> milli
    index_scheduler --> meilisearch_types
    index_scheduler --> dump
    
    milli --> meilisearch_types
    milli --> routes
    
    meilisearch_types --> milli
    meilisearch_types --> file_store
    meilisearch_types --> routes
    
    routes --> routes_macros
```

**Key Observations:**
1. **meilisearch** is the top-level application.
2. **index-scheduler** coordinates between the API and **milli**.
3. **meilisearch-types** is the foundational crate for data exchange.
4. **routes-macros** powers the API layer through procedural generation.

**Sources:** [crates/meilisearch/Cargo.toml:37-112](), [crates/index-scheduler/Cargo.toml:19-27](), [crates/milli/Cargo.toml:71-100](), [crates/meilisearch-types/Cargo.toml:24-32]()

## Dependency Isolation by Layer

Meilisearch enforces a layered architecture to maintain separation of concerns:

```mermaid
graph TD
    subgraph Layer1["Application Layer (Actix-web)"]
        L1A["meilisearch"]
        L1B["meilitool"]
    end
    
    subgraph Layer2["Orchestration Layer (Task Queue)"]
        L2A["index-scheduler"]
    end
    
    subgraph Layer3["Core Engine Layer (Search/Indexing)"]
        L3A["milli"]
    end
    
    subgraph Layer4["Shared Utilities"]
        L4A["meilisearch-types"]
        L4B["routes"]
        L4C["meilisearch-auth"]
    end

    L1A -- "dispatches tasks" --> L2A
    L2A -- "executes batch" --> L3A
    L1A -- "uses types" --> L4A
    L3A -- "uses types" --> L4A
    L4B -- "defines" --> L4A
```

- **Application Layer**: Handles HTTP protocols and CLI parsing.
- **Orchestration Layer**: Manages persistence of asynchronous tasks.
- **Core Engine**: Performs the heavy lifting of indexing and searching data.
- **Shared Utilities**: Provide common types and authentication logic.

**Sources:** [Cargo.toml:3-27](), [crates/meilisearch/Cargo.toml:15-114]()

## Workspace-Level Build Configuration

### Release Profile Optimization
The workspace maximizes performance in release builds by setting `codegen-units = 1`, which allows for more aggressive cross-module optimizations.

**Sources:** [Cargo.toml:44-45]()

### Development Profile Overrides
To keep the development feedback loop fast, CPU-intensive crates like `roaring` (bitmaps) and `grenad` (immutable sorted maps) are compiled with `opt-level = 3` even in debug mode.

**Sources:** [Cargo.toml:60-66]()

### Dependency-Specific Safety
`heed` (the LMDB wrapper) is compiled with `debug-assertions = true` in release mode to provide better detection of disk corruption or invalid database states in production.

**Sources:** [Cargo.toml:51-55]()

## Inter-Crate Communication Patterns

### The `routes` and `routes-macros` Pattern
Meilisearch uses a custom routing system defined in `crates/routes` and implemented via procedural macros in `crates/routes-macros`. 

1. **`#[routes::routes]`**: Configures the API structure and implements `utoipa::OpenApi`. [crates/routes-macros/src/lib.rs:10-24]()
2. **`#[routes::path]`**: Configures individual route handlers, wrapping `utoipa::path`. [crates/routes-macros/src/lib.rs:61-74]()
3. **`#[routes::request]`**: Implements `routes::RequestBody` for structs/enums, integrating `deserr` for validation and `serde` for serialization. [crates/routes-macros/src/lib.rs:112-114]()

### Shared Error Handling
Error codes are defined in `meilisearch-types` and shared across crates to ensure that an error occurring in `milli` is correctly mapped to a standardized HTTP response in `meilisearch`.

**Sources:** [crates/meilisearch-types/Cargo.toml:39](), [crates/meilisearch/Cargo.toml:75]()

---

# Page: Enterprise Edition

# Enterprise Edition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [LICENSE-EE](LICENSE-EE)
- [LICENSE-MIT](LICENSE-MIT)
- [crates/index-scheduler/src/scheduler/community_edition.rs](crates/index-scheduler/src/scheduler/community_edition.rs)
- [crates/index-scheduler/src/scheduler/enterprise_edition/mod.rs](crates/index-scheduler/src/scheduler/enterprise_edition/mod.rs)
- [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs](crates/index-scheduler/src/scheduler/enterprise_edition/network.rs)
- [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs](crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs)
- [crates/index-scheduler/src/scheduler/process_export.rs](crates/index-scheduler/src/scheduler/process_export.rs)
- [crates/meilisearch-types/src/enterprise_edition/mod.rs](crates/meilisearch-types/src/enterprise_edition/mod.rs)
- [crates/meilisearch-types/src/enterprise_edition/network.rs](crates/meilisearch-types/src/enterprise_edition/network.rs)
- [crates/meilisearch-types/src/network.rs](crates/meilisearch-types/src/network.rs)
- [crates/meilisearch-types/src/tasks/network.rs](crates/meilisearch-types/src/tasks/network.rs)
- [crates/meilisearch-types/src/tasks/network/community_edition.rs](crates/meilisearch-types/src/tasks/network/community_edition.rs)
- [crates/meilisearch-types/src/tasks/network/enterprise_edition.rs](crates/meilisearch-types/src/tasks/network/enterprise_edition.rs)
- [crates/meilisearch/src/proxy/body.rs](crates/meilisearch/src/proxy/body.rs)
- [crates/meilisearch/src/proxy/community_edition.rs](crates/meilisearch/src/proxy/community_edition.rs)
- [crates/meilisearch/src/proxy/enterprise_edition.rs](crates/meilisearch/src/proxy/enterprise_edition.rs)
- [crates/meilisearch/src/proxy/mod.rs](crates/meilisearch/src/proxy/mod.rs)
- [crates/meilisearch/src/routes/export.rs](crates/meilisearch/src/routes/export.rs)
- [crates/meilisearch/src/routes/network/community_edition.rs](crates/meilisearch/src/routes/network/community_edition.rs)
- [crates/meilisearch/src/routes/network/enterprise_edition.rs](crates/meilisearch/src/routes/network/enterprise_edition.rs)
- [crates/meilisearch/src/routes/network/mod.rs](crates/meilisearch/src/routes/network/mod.rs)
- [crates/meilisearch/src/search/federated/proxy.rs](crates/meilisearch/src/search/federated/proxy.rs)
- [crates/milli/src/sharding/community_edition.rs](crates/milli/src/sharding/community_edition.rs)
- [crates/milli/src/sharding/enterprise_edition.rs](crates/milli/src/sharding/enterprise_edition.rs)
- [crates/milli/src/sharding/mod.rs](crates/milli/src/sharding/mod.rs)

</details>



## Overview

This document describes Meilisearch's Enterprise Edition features and their implementation. Enterprise Edition extends the Community Edition with capabilities for distributed deployments, advanced backup options, and cross-instance data operations.

The Enterprise Edition is differentiated from Community Edition through conditional compilation using the `enterprise` feature flag. When this feature is enabled, additional modules and functionality become available that support multi-instance deployments and cloud-native operations.

Sources: [LICENSE:1-9](), [crates/index-scheduler/src/scheduler/enterprise_edition/mod.rs:1-5]()

## Enterprise-Specific Features

Enterprise Edition provides the following key capabilities:

| Feature | Description | Task Kind |
|---------|-------------|-----------|
| **Network Topology Management** | Coordinate multiple Meilisearch instances with document sharding | `NetworkTopologyChange` |
| **Document Balancing** | Redistribute documents across instances based on sharding rules | Part of `NetworkTopologyChange` |
| **Remote Export** | Stream indexes and documents to remote Meilisearch instances | `Export` |
| **S3 Snapshots** | Store snapshots directly to S3-compatible object storage | `SnapshotCreation` with S3 options |

Sources: [crates/index-scheduler/src/scheduler/enterprise_edition/mod.rs:1-9](), [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs:23-25](), [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:98-103]()

## Conditional Compilation and Feature Detection

```mermaid
graph TB
    subgraph "Build Time"
        CargoFeature["Cargo feature: 'enterprise'"]
        ConditionalMod["#[cfg(feature = 'enterprise')]<br/>enterprise_edition module"]
        CommunityMod["#[cfg(not(feature = 'enterprise'))]<br/>community_edition module"]
    end
    
    subgraph "Runtime Detection"
        InstanceFeatures["InstanceTogglableFeatures<br/>in IndexSchedulerOptions"]
        FeatureCheck["RoFeatures::check_*<br/>methods"]
        ErrorOrProceed{"Feature enabled?"}
    end
    
    subgraph "Code Paths"
        EnterpriseCode["process_network_index_batch<br/>balance_documents<br/>export_no_index"]
        CommunityCode["Error: FeatureNotEnabled"]
    end
    
    CargoFeature --> ConditionalMod
    CargoFeature --> CommunityMod
    
    InstanceFeatures --> FeatureCheck
    FeatureCheck --> ErrorOrProceed
    ErrorOrProceed -->|Yes| EnterpriseCode
    ErrorOrProceed -->|No| CommunityCode
    
    ConditionalMod -.->|Compiled in| EnterpriseCode
    CommunityMod -.->|Compiled in| CommunityCode
```

The enterprise functionality is conditionally compiled based on the `enterprise` Cargo feature. At runtime, `InstanceTogglableFeatures` stored in `IndexSchedulerOptions` control whether enterprise features can be used. The `RoFeatures` type provides check methods that return `FeatureNotEnabledError` if a feature is not available.

Sources: [crates/meilisearch/src/routes/network/mod.rs:27-35](), [crates/meilisearch-types/src/tasks/network.rs:15-18](), [crates/index-scheduler/src/scheduler/enterprise_edition/mod.rs:1-9]()

## Network Topology Management

### Architecture Overview

```mermaid
graph TD
    subgraph "Task Registration"
        NetworkTask["KindWithContent::NetworkTopologyChange"]
        DbTaskNetwork["DbTaskNetwork enum"]
        Origin["Origin struct"]
        ImportData["ImportData struct"]
        RemoteTask["RemoteTask struct"]
    end

    subgraph "Network State Machine (NetworkTopologyState)"
        WaitingForOlderTasks["WaitingForOlderTasks"]
        ExportingDocuments["ExportingDocuments"]
        ImportingDocuments["ImportingDocuments"]
        WaitingForOthers["WaitingForOthers"]
        DeletingDocuments["DeletingDocuments"]
        Finished["Finished"]
    end

    subgraph "Batch Processing"
        BatchCreator["IndexScheduler::create_next_batch()"]
        NetworkIndexBatch["Batch::NetworkIndexBatch"]
        NetworkReadyBatch["Batch::NetworkReady"]
    end

    subgraph "Document Operations"
        BalanceDocuments["IndexScheduler::balance_documents()"]
        ExportShard["ExportShard struct"]
        NotifyImportFinished["IndexScheduler::notify_import_finished()"]
        DeleteRemovedShards["IndexScheduler::delete_removed_shards()"]
    end

    NetworkTask --> DbTaskNetwork
    DbTaskNetwork --> Origin
    DbTaskNetwork --> ImportData
    DbTaskNetwork --> RemoteTask

    NetworkTask --> WaitingForOlderTasks
    WaitingForOlderTasks --> ExportingDocuments
    ExportingDocuments --> ImportingDocuments
    ImportingDocuments --> WaitingForOthers
    WaitingForOthers --> DeletingDocuments
    DeletingDocuments --> Finished

    BatchCreator --> NetworkIndexBatch
    BatchCreator --> NetworkReadyBatch

    NetworkIndexBatch --> BalanceDocuments
    NetworkReadyBatch --> BalanceDocuments
    BalanceDocuments --> ExportShard
    NetworkReadyBatch --> NotifyImportFinished
    NetworkReadyBatch --> DeleteRemovedShards
```

Network topology changes allow coordinating multiple Meilisearch instances in a distributed deployment. The system uses a state machine, represented by `NetworkTopologyState`, to track progress through document distribution phases. The `IndexScheduler` handles the processing of `NetworkTopologyChange` tasks, which can involve `process_network_index_batch` for processing inner tasks and `process_network_ready` for finalization steps like document balancing.

Sources: [crates/meilisearch-types/src/tasks/network.rs:23-37](), [crates/meilisearch-types/src/tasks/network/enterprise_edition.rs:139-171](), [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs:34-40](), [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs:78-82]()

### Network Task Components

The `NetworkTopologyChange` task contains:

| Field | Type | Purpose |
|-------|------|---------|
| `new_network` | `Network` | Complete target network topology definition |
| `old_network` | `Network` | Previous network topology for diffing |
| `state` | `NetworkTopologyState` | Current state of the transition |
| `in_remotes` | `BTreeMap<String, InRemote>` | Tracks incoming document imports |
| `out_remotes` | `BTreeMap<String, OutRemote>` | Tracks outgoing document exports |

Sources: [crates/meilisearch-types/src/tasks/network.rs:172-188](), [crates/meilisearch-types/src/tasks/network/enterprise_edition.rs:173-181]()

### Task Network Metadata

When tasks are part of a network topology change, they include a `DbTaskNetwork` structure, which tracks the origin and status across the cluster.

```mermaid
graph TD
    DbTaskNetwork["DbTaskNetwork enum"] --> OriginInfo["Origin { origin: Origin }"]
    DbTaskNetwork --> RemotesInfo["Remotes { remote_tasks: BTreeMap, network_version: Uuid }"]
    DbTaskNetwork --> ImportInfo["Import { import_from: ImportData, network_change: Origin }"]

    OriginInfo --> OriginStruct["Origin struct"]
    RemotesInfo --> RemoteTaskStruct["RemoteTask struct"]
    ImportInfo --> ImportDataStruct["ImportData struct"]
    ImportInfo --> OriginStruct

    OriginStruct["remote_name: String, task_uid: u32, network_version: Uuid"]
    ImportDataStruct["remote_name: String, index_name: Option, document_count: u64"]
    RemoteTaskStruct["task_uid: Option, error: Option"]

    TaskNetwork["TaskNetwork enum"] --> TaskNetworkOrigin["Origin { origin: Origin }"]
    TaskNetwork --> TaskNetworkRemotes["Remotes { remote_tasks: BTreeMap, network_version: Uuid }"]
    TaskNetwork --> TaskNetworkImport["Import { import_from: ImportData, network_change: Origin, metadata: ImportMetadata }"]

    TaskNetworkImport --> ImportMetadataStruct["ImportMetadata struct"]
    ImportMetadataStruct["index_count: u64, task_key: Option, total_index_documents: u64"]
```

Sources: [crates/meilisearch-types/src/tasks/network.rs:23-37](), [crates/meilisearch-types/src/tasks/network.rs:66-74](), [crates/meilisearch-types/src/tasks/network.rs:105-118](), [crates/meilisearch-types/src/tasks/network.rs:121-130](), [crates/meilisearch-types/src/tasks/network.rs:134-144](), [crates/meilisearch-types/src/tasks/network.rs:149-161]()

## Document Balancing

### Sharding Strategy

The `balance_documents` function distributes documents across remote instances based on sharding rules. It determines which documents belong to which shard using a rendezvous hashing mechanism and exports them to the appropriate remote instance.

```mermaid
graph TD
    subgraph "Document Sharding"
        DocId["DocumentId"]
        HashFunction["Shards::hash_rendezvous"]
        ShardsConfig["Shards configuration"]
        ShardAssignment["Shard assignment logic"]
        TargetShard["Target Shard Name"]
    end

    subgraph "Network Topology"
        NetworkConfig["Network configuration"]
        RemoteMapping["Shard Name -> Remote Instance"]
        TargetRemote["Target Remote Instance"]
    end

    subgraph "Export Process"
        ExportContext["ExportContext"]
        ExportOptions["ExportOptions"]
        HttpRequest["HTTP POST to remote /indexes/{uid}/documents"]
    end

    DocId --> HashFunction
    HashFunction --> ShardAssignment
    ShardsConfig --> ShardAssignment
    ShardAssignment --> TargetShard

    TargetShard --> RemoteMapping
    NetworkConfig --> RemoteMapping
    RemoteMapping --> TargetRemote

    TargetRemote --> HttpRequest
    ExportContext --> HttpRequest
    ExportOptions --> HttpRequest
```

Sources: [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs:114-124](), [crates/meilisearch-types/src/tasks/network/enterprise_edition.rs:75-87](), [crates/meilisearch-types/src/network.rs:38-42]()

### Balance Documents Implementation

The document balancing process, implemented in `IndexScheduler::balance_documents` [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs:161-174](), follows these steps:

1.  **Iterate Remotes**: Iterates through the target remotes defined in the new network topology.
2.  **Determine Export Mode**: For each shard, it decides between `FullShard` (if the remote is a new owner) or `ReshardedOnly` (if the remote was already an owner but documents were redistributed) [crates/meilisearch-types/src/tasks/network/enterprise_edition.rs:29-34]().
3.  **Coordinate with Target**: Uses `export_one_index` to push documents to the remote instance [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs:129-142]().
4.  **Notification**: Calls `notify_import_finished` once the leader confirms all documents for a remote are sent [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs:126-128]().

Sources: [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs:161-174](), [crates/meilisearch-types/src/tasks/network/enterprise_edition.rs:67-87]()

## Remote Export System

### Export Flow

The export system allows streaming indexes and documents to a remote Meilisearch instance. This is triggered by an `Export` task [crates/meilisearch/src/routes/export.rs:84-89]().

```mermaid
graph TD
    subgraph "Export Task Definition"
        ExportTask["KindWithContent::Export"]
        ExportRequest["Export struct (API)"]
    end

    subgraph "IndexScheduler Processing"
        ProcessExport["IndexScheduler::process_export()"]
        TargetInstance["TargetInstance struct"]
        ExportContext["ExportContext struct"]
        ExportOptions["ExportOptions struct"]
    end

    subgraph "Per-Index Export Logic"
        ExportOneIndex["IndexScheduler::export_one_index()"]
        CreateIndex["POST /indexes"]
        SendSettings["PATCH /indexes/{uid}/settings"]
        StreamDocuments["Stream documents in batches"]
    end

    ExportTask --> ExportRequest
    ExportRequest --> ProcessExport
    ProcessExport --> TargetInstance
    ProcessExport --> ExportContext
    ProcessExport --> ExportOptions
    ExportOneIndex --> StreamDocuments
```

Sources: [crates/index-scheduler/src/scheduler/process_export.rs:38-45](), [crates/meilisearch/src/routes/export.rs:101-115](), [crates/index-scheduler/src/scheduler/process_export.rs:137-142]()

### Export Implementation Details

- **Batching**: Documents are exported in batches, with the size controlled by `payload_size` [crates/index-scheduler/src/scheduler/process_export.rs:42]().
- **Filtering**: Exports can be filtered using a document filter expression [crates/meilisearch/src/routes/export.rs:155-158]().
- **Settings**: Index settings are optionally overridden on the target instance [crates/meilisearch/src/routes/export.rs:159-161]().
- **Retries**: Network operations use an `ExponentialBackoff` retry mechanism to handle transient failures [crates/index-scheduler/src/scheduler/process_export.rs:7-10](), [crates/index-scheduler/src/scheduler/process_export.rs:153-160]().

Sources: [crates/index-scheduler/src/scheduler/process_export.rs:86-98](), [crates/index-scheduler/src/scheduler/process_export.rs:117-122]()

## S3 Snapshot Support

### S3 Configuration and Processing

Enterprise Edition supports streaming snapshots directly to S3-compatible storage. This is handled by `process_snapshot_to_s3` [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:98-103]().

```mermaid
graph TD
    subgraph "S3 Processing"
        ProcessS3["process_snapshot_to_s3"]
        Auth["extract_credentials_from_options"]
        STS["assume_role_with_web_identity"]
        Pipe["std::io::pipe()"]
    end

    subgraph "Concurrent Tasks"
        Uploader["multipart_stream_to_s3 (tokio::spawn)"]
        Builder["stream_tarball_into_pipe (spawn_blocking)"]
    end

    ProcessS3 --> Auth
    Auth --> STS
    ProcessS3 --> Pipe
    Pipe --> Uploader
    Pipe --> Builder
```

Sources: [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:15-19](), [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:78-84](), [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:131-162]()

### Features:
- **Streaming**: Uses a pipe to stream the tarball directly to S3 without intermediate disk storage [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:131-132]().
- **IAM Integration**: Supports AWS IAM Roles via Web Identity Tokens (OIDC) [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:15-19]().
- **Multipart Upload**: Utilizes S3 multipart uploads for large snapshots [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:120-121]().

Sources: [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:108-121]()

## Network Coordination API

The `/network` route allows describing the topology of Meilisearch instances.

| Method | Path | Description |
|--------|------|-------------|
| GET | `/network` | Get the current network topology [crates/meilisearch/src/routes/network/mod.rs:77-85]() |
| PATCH | `/network` | Update the network topology (triggers redistribution) [crates/meilisearch/src/routes/network/enterprise_edition.rs:37-42]() |
| POST | `/network/control` | Internal route for inter-node coordination [crates/meilisearch/src/routes/network/mod.rs:40]() |

Sources: [crates/meilisearch/src/routes/network/mod.rs:37-50](), [crates/meilisearch-types/src/network.rs:142-145]()

### Remote Availability
The system tracks the health of remotes using `RemoteAvailability`. If a remote fails, it is marked as unavailable with an increasing timeout (exponential backoff) [crates/meilisearch-types/src/network.rs:44-46](), [crates/meilisearch-types/src/network.rs:77-83]().

Sources: [crates/meilisearch-types/src/network.rs:8-9](), [crates/meilisearch-types/src/network.rs:93-98]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/build-info/Cargo.toml](crates/build-info/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/file-store/Cargo.toml](crates/file-store/Cargo.toml)
- [crates/flatten-serde-json/Cargo.toml](crates/flatten-serde-json/Cargo.toml)
- [crates/index-scheduler/Cargo.toml](crates/index-scheduler/Cargo.toml)
- [crates/index-scheduler/src/insta_snapshot.rs](crates/index-scheduler/src/insta_snapshot.rs)
- [crates/index-scheduler/src/lib.rs](crates/index-scheduler/src/lib.rs)
- [crates/index-scheduler/src/scheduler/mod.rs](crates/index-scheduler/src/scheduler/mod.rs)
- [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs](crates/index-scheduler/src/scheduler/process_snapshot_creation.rs)
- [crates/index-scheduler/src/test_utils.rs](crates/index-scheduler/src/test_utils.rs)
- [crates/json-depth-checker/Cargo.toml](crates/json-depth-checker/Cargo.toml)
- [crates/meilisearch-auth/Cargo.toml](crates/meilisearch-auth/Cargo.toml)
- [crates/meilisearch-types/Cargo.toml](crates/meilisearch-types/Cargo.toml)
- [crates/meilisearch/Cargo.toml](crates/meilisearch/Cargo.toml)
- [crates/meilisearch/src/lib.rs](crates/meilisearch/src/lib.rs)
- [crates/meilitool/Cargo.toml](crates/meilitool/Cargo.toml)
- [crates/milli/Cargo.toml](crates/milli/Cargo.toml)
- [crates/openapi-generator/Cargo.toml](crates/openapi-generator/Cargo.toml)
- [crates/tracing-trace/Cargo.toml](crates/tracing-trace/Cargo.toml)
- [crates/xtask/Cargo.toml](crates/xtask/Cargo.toml)

</details>



## Purpose and Scope

This document provides a system-level overview of Meilisearch's architecture, describing the layered design from the HTTP API layer through orchestration to the core search engine and persistent storage. It identifies the major architectural components, their responsibilities, and how they interact.

For detailed information about specific layers, see:
- HTTP Server implementation: [HTTP Server Layer](#2.1)
- Task queue and background processing: [Index Scheduler](#2.2)
- Core search engine internals: [Search Engine Core (milli)](#2.3)
- Persistent storage architecture: [Data Storage](#2.4)

For workspace organization and crate dependencies, see [Workspace Structure](#1.2). For technology stack details, see [Technology Stack](#1.1).

---

## Layered Architecture

Meilisearch follows a layered architecture pattern that separates concerns across five primary layers:

```mermaid
graph TB
    subgraph "Layer 1: Interface Layer"
        HTTP["HTTP Server<br/>(actix-web)<br/>meilisearch crate"]
        CLI["CLI Tools<br/>meilitool crate"]
    end
    
    subgraph "Layer 2: Application Layer"
        Routes["API Routes<br/>routes module"]
        Auth["Authentication<br/>meilisearch-auth"]
        Analytics["Analytics<br/>analytics module"]
    end
    
    subgraph "Layer 3: Orchestration Layer"
        Scheduler["IndexScheduler<br/>index-scheduler crate"]
        Features["Feature Flags<br/>InstanceFeatures<br/>RuntimeFeatures"]
        FileStore["File Management<br/>file-store crate"]
    end
    
    subgraph "Layer 4: Engine Layer"
        Milli["Search Engine<br/>milli crate<br/>Index struct"]
        Embedders["Vector Embeddings<br/>RuntimeEmbedders"]
        Settings["Settings Management<br/>IndexSettings"]
    end
    
    subgraph "Layer 5: Storage Layer"
        LMDB["LMDB Databases<br/>heed wrapper<br/>tasks, indexes, auth"]
        FileSystem["File Store<br/>Update files<br/>Documents"]
        S3["S3 Storage<br/>Enterprise"]
    end
    
    HTTP --> Routes
    CLI --> Scheduler
    Routes --> Auth
    Routes --> Analytics
    Routes --> Scheduler
    
    Scheduler --> Features
    Scheduler --> FileStore
    Scheduler --> Milli
    
    Milli --> Embedders
    Milli --> Settings
    
    Scheduler --> LMDB
    Auth --> LMDB
    Milli --> LMDB
    FileStore --> FileSystem
    Scheduler --> S3
```

**Sources:** [Cargo.toml:3-26](), [crates/meilisearch/src/lib.rs:149-174](), [crates/index-scheduler/src/lib.rs:5-22](), [crates/milli/Cargo.toml:1-12]()

### Layer Responsibilities

| Layer | Primary Components | Responsibilities |
|-------|-------------------|------------------|
| **Interface Layer** | `meilisearch` crate, `meilitool` crate | Accept HTTP requests, parse CLI commands, route to appropriate handlers |
| **Application Layer** | Route handlers, `meilisearch-auth`, Analytics | Request validation, authentication/authorization, telemetry, business logic |
| **Orchestration Layer** | `index-scheduler`, `file-store`, Feature flags | Task queue management, batch processing, file lifecycle, feature gating |
| **Engine Layer** | `milli`, Embedders, Settings | Document indexing, search execution, vector operations, configuration |
| **Storage Layer** | LMDB (via `heed`), File system, S3 | Data persistence, transactional consistency, file storage |

**Sources:** [Cargo.toml:3-26](), [crates/meilisearch/Cargo.toml:15-114](), [crates/index-scheduler/Cargo.toml:13-49](), [crates/milli/Cargo.toml:14-125]()

---

## Core Components

### Interface Layer Components

The interface layer provides entry points into the system:

#### HTTP Server (`meilisearch` crate)

The primary interface is an HTTP API server built with `actix-web`. The server is initialized in the `meilisearch` crate and exposes RESTful endpoints.

**Key Code Entities:**
- Main server setup: [crates/meilisearch/src/lib.rs:136-174]()
- Route registration: [crates/meilisearch/src/lib.rs:151-152]()
- Server configuration: `Opt` struct in [crates/meilisearch/src/option.rs]()

The server supports configuration via command-line arguments, environment variables, and configuration files.

#### CLI Tools (`meilitool` crate)

Administrative command-line tools for maintenance operations.

**Key Code Entities:**
- Tool entry point: [crates/meilitool/Cargo.toml:1-12]()

**Sources:** [crates/meilisearch/Cargo.toml:22-28](), [crates/meilitool/Cargo.toml:1-12]()

### Application Layer Components

#### Route Handlers

Route handlers are organized by resource type and registered using the `Routes` trait.

**Key Code Entities:**
- Route registration: [crates/meilisearch/src/lib.rs:151]() (`<routes::MeilisearchApi as Routes>::configure`)
- Middleware (Metrics, CORS, Compression): [crates/meilisearch/src/lib.rs:162-173]()

#### Authentication (`meilisearch-auth` crate)

The authentication system manages API keys and tenant tokens, providing an `AuthController` used by the API routes.

**Key Code Entities:**
- `AuthController` initialization: [crates/meilisearch/src/lib.rs:44]()
- Auth Environment: [crates/meilisearch/src/lib.rs:44]() (`open_auth_store_env`)

**Sources:** [crates/meilisearch/src/lib.rs:44](), [crates/meilisearch/src/lib.rs:151-173]()

### Orchestration Layer Components

#### IndexScheduler

The `IndexScheduler` is the central orchestrator for all asynchronous operations, managing the task queue and batch processing.

```mermaid
graph TB
    subgraph "IndexScheduler Structure"
        Env["env: Env<br/>LMDB environment"]
        ProcessingTasks["processing_tasks: Arc<RwLock<ProcessingTasks>>"]
        Queue["queue: Queue<br/>TaskQueue & BatchQueue"]
        Mapper["index_mapper: IndexMapper<br/>Index management"]
    end
    
    subgraph "Core Methods"
        Tick["tick()<br/>Main scheduler loop"]
        CreateBatch["create_next_batch()<br/>Autobatching logic"]
        ProcessBatch["process_batch()<br/>Execute batch"]
    end
    
    Tick --> CreateBatch
    CreateBatch --> ProcessBatch
    ProcessBatch --> ProcessingTasks
```

**Key Code Entities:**
- `IndexScheduler` struct: [crates/index-scheduler/src/lib.rs:174-213]()
- `tick()` method: [crates/index-scheduler/src/scheduler/mod.rs:168-208]()
- `IndexSchedulerOptions`: [crates/index-scheduler/src/lib.rs:115-170]()

The scheduler maintains several LMDB databases for tasks, batches, and index mapping.

**Sources:** [crates/index-scheduler/src/lib.rs:174-213](), [crates/index-scheduler/src/scheduler/mod.rs:168-208]()

### Engine Layer Components

#### Milli (`milli` crate)

The core search engine providing indexing and search capabilities. It utilizes LMDB for low-level storage.

**Key Code Entities:**
- `Index` struct: [crates/index-scheduler/src/lib.rs:74]()
- Indexer Configuration: [crates/index-scheduler/src/lib.rs:69]() (`IndexerConfig`)
- Vector Search: Integration with `arroy` and `hannoy` [crates/milli/Cargo.toml:94-95]()

#### Vector Subsystem

Vector search capabilities are provided through multiple embedder implementations.

**Key Code Entities:**
- `Embedder` and `RuntimeEmbedders`: [crates/index-scheduler/src/lib.rs:71-73]()
- Vector Storage: `arroy` [crates/milli/Cargo.toml:94]()

**Sources:** [crates/index-scheduler/src/lib.rs:69-74](), [crates/milli/Cargo.toml:94-95]()

---

## Data Persistence and Storage

Meilisearch uses a multi-faceted storage approach:

| Storage Type | Purpose | Component |
|--------------|---------|-----------|
| **LMDB (heed)** | Tasks, Batches, Index Metadata, Inverted Index | `IndexScheduler`, `milli` |
| **File Store** | Update payloads, export files | `file-store` crate |
| **S3** | Snapshot persistence (Enterprise) | `IndexScheduler` |

### LMDB Environment Layout

```mermaid
graph LR
    subgraph "IndexScheduler Env"
        TDB["tasks<br/>Database"]
        BDB["batches<br/>Database"]
        IMDB["index-mapper<br/>Database"]
    end
    
    subgraph "Index Env (Milli)"
        Docs["documents<br/>Database"]
        Words["word_docids<br/>Database"]
        Vectors["vector_arroy<br/>Database"]
    end
```

**Key Code Entities:**
- Task Database names: [crates/index-scheduler/src/lib.rs:105-112]()
- Snapshot to S3: [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:88-102]()

**Sources:** [crates/index-scheduler/src/lib.rs:105-112](), [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:81-103]()

---

## Architectural Patterns

### Asynchronous Task Processing

Meilisearch processes all destructive operations (document addition, settings updates) asynchronously via a `tick` loop in the `IndexScheduler`.

**Pattern:**
1. API handler enqueues a `Task`.
2. `IndexScheduler::tick()` wakes up.
3. `create_next_batch()` groups compatible tasks.
4. `process_batch()` executes the operations against `milli`.

**Sources:** [crates/index-scheduler/src/lib.rs:10-21](), [crates/index-scheduler/src/scheduler/mod.rs:168-191]()

### Shared Type System

The `meilisearch-types` crate provides a unified type system for tasks, errors, and indexing structures, ensuring consistency between the HTTP layer and the core engine.

**Key Code Entities:**
- `Task` definition: [crates/index-scheduler/src/lib.rs:81]()
- `Batch` definition: [crates/index-scheduler/src/lib.rs:59]()

**Sources:** [crates/index-scheduler/src/lib.rs:59-81]()

---

# Page: HTTP Server Layer

# HTTP Server Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/meilisearch-auth/src/error.rs](crates/meilisearch-auth/src/error.rs)
- [crates/meilisearch-auth/src/lib.rs](crates/meilisearch-auth/src/lib.rs)
- [crates/meilisearch-auth/src/store.rs](crates/meilisearch-auth/src/store.rs)
- [crates/meilisearch-types/src/deserr/mod.rs](crates/meilisearch-types/src/deserr/mod.rs)
- [crates/meilisearch-types/src/keys.rs](crates/meilisearch-types/src/keys.rs)
- [crates/meilisearch/src/analytics/mock_analytics.rs](crates/meilisearch/src/analytics/mock_analytics.rs)
- [crates/meilisearch/src/analytics/mod.rs](crates/meilisearch/src/analytics/mod.rs)
- [crates/meilisearch/src/extractors/authentication/mod.rs](crates/meilisearch/src/extractors/authentication/mod.rs)
- [crates/meilisearch/src/main.rs](crates/meilisearch/src/main.rs)
- [crates/meilisearch/src/routes/api_key.rs](crates/meilisearch/src/routes/api_key.rs)
- [crates/meilisearch/src/routes/batches.rs](crates/meilisearch/src/routes/batches.rs)
- [crates/meilisearch/src/routes/dump.rs](crates/meilisearch/src/routes/dump.rs)
- [crates/meilisearch/src/routes/indexes/compact.rs](crates/meilisearch/src/routes/indexes/compact.rs)
- [crates/meilisearch/src/routes/indexes/documents.rs](crates/meilisearch/src/routes/indexes/documents.rs)
- [crates/meilisearch/src/routes/indexes/mod.rs](crates/meilisearch/src/routes/indexes/mod.rs)
- [crates/meilisearch/src/routes/indexes/settings.rs](crates/meilisearch/src/routes/indexes/settings.rs)
- [crates/meilisearch/src/routes/indexes/similar.rs](crates/meilisearch/src/routes/indexes/similar.rs)
- [crates/meilisearch/src/routes/logs.rs](crates/meilisearch/src/routes/logs.rs)
- [crates/meilisearch/src/routes/mod.rs](crates/meilisearch/src/routes/mod.rs)
- [crates/meilisearch/src/routes/snapshot.rs](crates/meilisearch/src/routes/snapshot.rs)
- [crates/meilisearch/src/routes/swap_indexes.rs](crates/meilisearch/src/routes/swap_indexes.rs)
- [crates/meilisearch/src/routes/tasks.rs](crates/meilisearch/src/routes/tasks.rs)
- [crates/meilisearch/tests/common/service.rs](crates/meilisearch/tests/common/service.rs)
- [crates/meilisearch/tests/documents/render_documents.rs](crates/meilisearch/tests/documents/render_documents.rs)
- [crates/meilisearch/tests/logs/error.rs](crates/meilisearch/tests/logs/error.rs)
- [crates/meilisearch/tests/logs/mod.rs](crates/meilisearch/tests/logs/mod.rs)
- [crates/milli/src/prompt/context.rs](crates/milli/src/prompt/context.rs)
- [crates/milli/src/vector/json_template/injectable_value.rs](crates/milli/src/vector/json_template/injectable_value.rs)
- [crates/milli/src/vector/json_template/mod.rs](crates/milli/src/vector/json_template/mod.rs)
- [crates/routes-macros/src/lib.rs](crates/routes-macros/src/lib.rs)
- [crates/routes-macros/src/path.rs](crates/routes-macros/src/path.rs)
- [crates/routes-macros/src/request.rs](crates/routes-macros/src/request.rs)
- [crates/routes-macros/src/routes.rs](crates/routes-macros/src/routes.rs)
- [crates/routes/Cargo.toml](crates/routes/Cargo.toml)
- [crates/routes/src/lib.rs](crates/routes/src/lib.rs)

</details>



## Purpose and Scope

The HTTP Server Layer implements Meilisearch's REST API using `actix-web` 4.x. The server binary (`meilisearch`) initializes an `HttpServer` that binds to the configured address, applies middleware for CORS, authentication, and logging, and routes incoming HTTP requests to handler functions organized by resource type (documents, search, indexes, tasks, settings). This layer is stateless—all state management is delegated to `IndexScheduler` and `AuthController`.

Related pages:
- [Index Scheduler](#2.2) - Task queue and background processing
- [Search Engine Core (milli)](#2.3) - Core search functionality
- [Task Management](#5) - Task lifecycle and status management

## Server Initialization

The `main()` function in [crates/meilisearch/src/main.rs:78-144]() performs the following initialization sequence:

1. Parse CLI arguments and load configuration from `config.toml`, environment variables, and flags [crates/meilisearch/src/main.rs:96]().
2. Initialize `IndexScheduler` with database path and processing threads [crates/meilisearch/src/main.rs:129]().
3. Initialize `AuthController` with LMDB-backed key store [crates/meilisearch/src/main.rs:129]().
4. Configure `Analytics` (Segment integration, optional) [crates/meilisearch/src/main.rs:131-132]().
5. Build `actix_web::HttpServer` with middleware stack and route configuration [crates/meilisearch/src/main.rs:192-195]().
6. Bind to `http_addr` and start HTTP listener [crates/meilisearch/src/main.rs:192-195]().

### Server Architecture

**Diagram: HTTP Server Component Structure**

```mermaid
graph TB
    main["main()"]

    subgraph "actix-web Server"
        HttpServer["actix_web::HttpServer"]
        App["actix_web::App factory"]
        Data["web::Data shared state"]
    end

    subgraph "Shared Application State"
        IndexSchedulerData["web::Data<IndexScheduler>"]
        AuthControllerData["web::Data<AuthController>"]
        AnalyticsData["web::Data<Analytics>"]
        OptionsData["web::Data<Opt>"]
        SearchQueueData["web::Data<SearchQueue>"]
        PersonalizationServiceData["web::Data<PersonalizationService>"]
        LogsRouteHandleData["web::Data<LogRouteHandle>"]
        LogsStderrHandleData["web::Data<LogStderrHandle>"]
    end

    subgraph "Middleware Chain"
        LoggerMiddleware["Logger::new()"]
        CorsMiddleware["Cors::permissive()"]
        PayloadSizeMiddleware["PayloadConfig"]
    end

    subgraph "Route Configuration"
        create_app["create_app()"]
        MeilisearchApi["MeilisearchApi (routes::routes macro)"]
        IndexesApi["IndexesApi (routes::routes macro)"]
        DocumentsApi["DocumentsApi (routes::routes macro)"]
        SettingsApi["SettingsApi (routes::routes macro)"]
        SimilarApi["SimilarApi (routes::routes macro)"]
        ApiKeyApi["api_key::ApiKeyApi"]
    end

    main --> IndexSchedulerData
    main --> AuthControllerData
    main --> AnalyticsData
    main --> HttpServer
    main --> SearchQueueData
    main --> PersonalizationServiceData
    main --> LogsRouteHandleData
    main --> LogsStderrHandleData

    HttpServer --> App
    App --> create_app
    create_app --> Data
    Data --> IndexSchedulerData
    Data --> AuthControllerData
    Data --> AnalyticsData
    Data --> OptionsData
    Data --> SearchQueueData
    Data --> PersonalizationServiceData
    Data --> LogsRouteHandleData
    Data --> LogsStderrHandleData

    create_app --> LoggerMiddleware
    create_app --> CorsMiddleware
    create_app --> PayloadSizeMiddleware

    create_app --> MeilisearchApi
    MeilisearchApi --> IndexesApi
    IndexesApi --> DocumentsApi
    IndexesApi --> SettingsApi
    IndexesApi --> SimilarApi
    MeilisearchApi --> ApiKeyApi
```

Sources: [crates/meilisearch/src/main.rs:146-191](), [crates/meilisearch/src/routes/mod.rs:87-127](), [crates/meilisearch/src/routes/indexes/mod.rs:42-63](), [crates/meilisearch/src/routes/indexes/documents.rs:98-115](), [crates/meilisearch/src/routes/indexes/settings.rs:41-54](), [crates/meilisearch/src/routes/indexes/similar.rs:27-39]()

### Request Processing Flow

**Diagram: HTTP Request Processing Pipeline**

```mermaid
sequenceDiagram
    participant Client
    participant actix_web_HttpServer
    participant Logger_middleware
    participant GuardedData_extractor
    participant AuthController
    participant route_handler
    participant IndexScheduler
    participant HttpResponse_builder

    Client->>actix_web_HttpServer: "HTTP Request"
    actix_web_HttpServer->>Logger_middleware: "Process Request"
    Logger_middleware->>GuardedData_extractor: "Forward"

    GuardedData_extractor->>AuthController: "is_key_authorized()"

    alt "Authentication Success"
        AuthController-->>GuardedData_extractor: "AuthFilter"
        GuardedData_extractor->>route_handler: "Handler with GuardedData<T>"
        route_handler->>IndexScheduler: "register() or read()"
        IndexScheduler-->>route_handler: "Task or Index data"
        route_handler->>HttpResponse_builder: "Build JSON response"
        HttpResponse_builder-->>actix_web_HttpServer: "HttpResponse (200/202)"
    else "Authentication Failure"
        AuthController-->>GuardedData_extractor: "AuthenticationError"
        GuardedData_extractor->>HttpResponse_builder: "Build error response"
        HttpResponse_builder-->>actix_web_HttpServer: "HttpResponse (401/403)"
    end

    actix_web_HttpServer-->>Client: "HTTP Response"
```

Sources: [crates/meilisearch/src/extractors/authentication/mod.rs](), [crates/meilisearch-auth/src/lib.rs:144-183](), [crates/meilisearch/src/routes/mod.rs:145-165]()

## Authentication System

Authentication is implemented via `GuardedData<A, T>`, an `actix-web` extractor that wraps request data `T` with an authentication policy `A`. The `AuthController` manages API key validation and action authorization using an LMDB store [crates/meilisearch-auth/src/store.rs:30-34]().

### Authentication Flow

**Diagram: Authentication and Authorization Chain**

```mermaid
graph TB
    subgraph "Extractors"
        GuardedData["GuardedData<A, T>"]
        AuthenticationError["AuthenticationError"]
    end

    subgraph "Auth Controller (meilisearch-auth)"
        AuthController["AuthController"]
        is_key_authorized["is_key_authorized(uid, action, index)"]
        HeedAuthStore["HeedAuthStore (LMDB)"]
    end

    subgraph "Policies (meilisearch)"
        ActionPolicy["ActionPolicy<A>"]
        SETTINGS_UPDATE["actions::SETTINGS_UPDATE"]
        SEARCH["actions::SEARCH"]
        INDEXES_GET["actions::INDEXES_GET"]
    end

    subgraph "Entities"
        Key["Key (crates/meilisearch-types/src/keys.rs)"]
        Action["Action (enum)"]
    end

    GuardedData --> ActionPolicy
    ActionPolicy --> AuthController
    AuthController --> is_key_authorized
    is_key_authorized --> HeedAuthStore
    HeedAuthStore --> Key
    is_key_authorized --> Action
```

Sources: [crates/meilisearch/src/extractors/authentication/mod.rs](), [crates/meilisearch-auth/src/lib.rs:20-23](), [crates/meilisearch-auth/src/lib.rs:144-183](), [crates/meilisearch-types/src/keys.rs:148-163]()

### API Key Extraction

The `AuthController` retrieves API keys from its internal store using a UUID. The `HeedAuthStore` maintains a mapping between `KeyId` and the `Key` object [crates/meilisearch-auth/src/store.rs:32-33]().

### Policy System

Each protected endpoint declares an `ActionPolicy<P>` where `P` defines the required actions from the `actions` module.

| Policy Constant | Applied To |
|--------------|------------|
| `actions::SEARCH` | `/indexes/{uid}/search`, `/indexes/{uid}/similar` [crates/meilisearch/src/routes/indexes/similar.rs:97]() |
| `actions::SETTINGS_UPDATE` | `/indexes/{uid}/settings/*` [crates/meilisearch/src/routes/indexes/settings.rs:116]() |
| `actions::INDEXES_GET` | `/indexes` [crates/meilisearch/src/routes/indexes/mod.rs:150]() |
| `actions::TASKS_GET` | `/tasks`, `/batches` [crates/meilisearch/src/routes/batches.rs:93]() |

Sources: [crates/meilisearch/src/routes/indexes/similar.rs:97](), [crates/meilisearch/src/routes/indexes/settings.rs:116](), [crates/meilisearch/src/routes/indexes/mod.rs:150](), [crates/meilisearch/src/routes/batches.rs:93]()

## Route Organization

Routes are organized into modules under `crates/meilisearch/src/routes/`, each implementing a `routes::routes` macro that registers handlers.

### Route Module Mapping

| Module | File Path | Description |
|--------|-----------|-------------|
| `indexes` | [crates/meilisearch/src/routes/indexes/mod.rs]() | Index CRUD operations and sub-route registration |
| `documents` | [crates/meilisearch/src/routes/indexes/documents.rs]() | Document addition, retrieval, and batch deletion |
| `tasks` | [crates/meilisearch/src/routes/tasks.rs]() | Asynchronous task status and management |
| `batches` | [crates/meilisearch/src/routes/batches.rs]() | Batch monitoring and retrieval |
| `settings` | [crates/meilisearch/src/routes/indexes/settings.rs]() | Index-specific settings management |
| `similar` | [crates/meilisearch/src/routes/indexes/similar.rs]() | AI-powered similar document retrieval |

### Handler Pattern

Handlers use the `GuardedData` extractor to ensure authorization before execution.

```rust
pub async fn list_indexes(
    index_scheduler: GuardedData<ActionPolicy<{ actions::INDEXES_GET }>, Data<IndexScheduler>>,
    paginate: AwebQueryParameter<ListIndexes, DeserrQueryParamError>,
) -> Result<HttpResponse, ResponseError> {
    // Handler logic...
}
```

**Return Types:**
- Mutations: Usually return `202 Accepted` with a `SummarizedTaskView` [crates/meilisearch/src/routes/indexes/settings.rs:129]().
- Queries: Return `200 OK` with the requested data [crates/meilisearch/src/routes/indexes/mod.rs:169]().
- Errors: Use `ResponseError` which implements `actix_web::ResponseError` to map to appropriate HTTP status codes [crates/meilisearch/src/routes/mod.rs:14]().

Sources: [crates/meilisearch/src/routes/indexes/mod.rs:149-170](), [crates/meilisearch/src/routes/indexes/settings.rs:114-130](), [crates/meilisearch/src/routes/mod.rs:145-165]()

## Analytics and Telemetry

The `Analytics` service collects usage metrics. Route handlers often use an "aggregator" pattern to collect data during request processing before publishing to the analytics service [crates/meilisearch/src/routes/indexes/similar.rs:107-116]().

### Prometheus Metrics

The `MetricApi` (registered in [crates/meilisearch/src/routes/mod.rs:100]()) exposes instance-level metrics. The `index_scheduler` provides statistics such as index counts and task counts used by these endpoints [crates/meilisearch/src/routes/indexes/mod.rs:155-156]().

Sources: [crates/meilisearch/src/routes/mod.rs:100](), [crates/meilisearch/src/routes/indexes/mod.rs:154-156](), [crates/meilisearch/src/routes/indexes/similar.rs:107-116]()

---

# Page: Index Scheduler

# Index Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dump/src/lib.rs](crates/dump/src/lib.rs)
- [crates/index-scheduler/src/dump.rs](crates/index-scheduler/src/dump.rs)
- [crates/index-scheduler/src/features.rs](crates/index-scheduler/src/features.rs)
- [crates/index-scheduler/src/insta_snapshot.rs](crates/index-scheduler/src/insta_snapshot.rs)
- [crates/index-scheduler/src/lib.rs](crates/index-scheduler/src/lib.rs)
- [crates/index-scheduler/src/scheduler/autobatcher.rs](crates/index-scheduler/src/scheduler/autobatcher.rs)
- [crates/index-scheduler/src/scheduler/autobatcher_test.rs](crates/index-scheduler/src/scheduler/autobatcher_test.rs)
- [crates/index-scheduler/src/scheduler/create_batch.rs](crates/index-scheduler/src/scheduler/create_batch.rs)
- [crates/index-scheduler/src/scheduler/mod.rs](crates/index-scheduler/src/scheduler/mod.rs)
- [crates/index-scheduler/src/scheduler/process_batch.rs](crates/index-scheduler/src/scheduler/process_batch.rs)
- [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs](crates/index-scheduler/src/scheduler/process_snapshot_creation.rs)
- [crates/index-scheduler/src/test_utils.rs](crates/index-scheduler/src/test_utils.rs)
- [crates/index-scheduler/src/utils.rs](crates/index-scheduler/src/utils.rs)
- [crates/meilisearch-types/src/features.rs](crates/meilisearch-types/src/features.rs)
- [crates/meilisearch-types/src/task_view.rs](crates/meilisearch-types/src/task_view.rs)
- [crates/meilisearch/src/analytics/segment_analytics.rs](crates/meilisearch/src/analytics/segment_analytics.rs)
- [crates/meilisearch/src/lib.rs](crates/meilisearch/src/lib.rs)
- [crates/meilisearch/src/option.rs](crates/meilisearch/src/option.rs)
- [crates/meilisearch/src/routes/features.rs](crates/meilisearch/src/routes/features.rs)

</details>



## Purpose and Scope

The Index Scheduler is the central orchestration component in Meilisearch responsible for managing asynchronous task execution. It maintains a persistent task queue, schedules tasks for execution, combines related tasks into batches for efficiency (autobatching), tracks task progress, and notifies external systems via webhooks when tasks complete. The scheduler also manages runtime feature flags that control experimental functionality across the application.

For information about the HTTP API endpoints that create tasks, see [HTTP Server Layer](). For details about the core indexing engine that executes document operations, see [Search Engine Core (milli)](). For storage architecture including task databases, see [Data Storage]().

## High-Level Architecture

The Index Scheduler operates as a background thread that continuously processes tasks in a run loop. It decouples the HTTP API's synchronous request handling from long-running operations like document indexing, settings updates, and index creation.

```mermaid
graph TB
    subgraph "Application Layer"
        Routes["HTTP Routes<br/>POST /documents<br/>PATCH /settings"]
    end
    
    subgraph "IndexScheduler Structure"
        Register["register()<br/>method"]
        Env["env: Env&lt;WithoutTls&gt;<br/>LMDB environment"]
        Queue["queue: Queue<br/>Task persistence"]
        Scheduler["scheduler: Scheduler<br/>Execution logic"]
        ProcessingTasks["processing_tasks<br/>Arc&lt;RwLock&lt;ProcessingTasks&gt;&gt;"]
        IndexMapper["index_mapper: IndexMapper<br/>Index management"]
        Features["features: FeatureData<br/>Runtime flags"]
        Webhooks["webhooks: Arc&lt;Webhooks&gt;<br/>Notification config"]
    end
    
    subgraph "Background Thread"
        RunLoop["run() loop<br/>Continuous execution"]
        Tick["tick() method<br/>Process one batch"]
        WakeUp["wake_up: Receiver&lt;ModifiedTasks&gt;<br/>Notification signal"]
    end
    
    subgraph "Storage"
        TaskDB["LMDB: tasks.mdb<br/>all_tasks, status, kind"]
        FileStore["File Store<br/>Document payloads"]
    end
    
    Routes -->|"register(kind)"| Register
    Register --> Queue
    Queue --> TaskDB
    Register -->|"waker.send()"| WakeUp
    
    WakeUp --> RunLoop
    RunLoop --> Tick
    Tick --> Queue
    Tick --> Scheduler
    Tick --> ProcessingTasks
    Tick --> IndexMapper
    Tick --> FileStore
    
    Queue --> Env
    Scheduler --> Env
```

Sources:
- [crates/index-scheduler/src/lib.rs:174-233]()
- [crates/index-scheduler/src/scheduler/mod.rs:42-83]()
- [crates/index-scheduler/src/scheduler/mod.rs:168-194]()

## Core Data Structures

### IndexScheduler

The `IndexScheduler` struct is the main entry point for task management. It holds references to all subsystems and provides public methods for registering tasks and querying task status.

| Field | Type | Purpose |
|-------|------|---------|
| `env` | `Env<WithoutTls>` | LMDB environment for task database |
| `processing_tasks` | `Arc<RwLock<ProcessingTasks>>` | Tracks currently executing tasks |
| `version` | `Versioning` | Database version management |
| `queue` | `Queue` | Task queue and batch management |
| `index_mapper` | `IndexMapper` | Index lifecycle management |
| `features` | `RoFeatures` | Runtime feature flag storage |
| `scheduler` | `Scheduler` | Execution configuration and paths |
| `webhooks` | `Arc<Webhooks>` | Webhook endpoint configuration |
| `embedders` | `Arc<RwLock<HashMap>>` | Cached embedder instances |

The scheduler is constructed via `IndexScheduler::new()` which:
1. Opens or creates the LMDB environment at the configured `tasks_path` [crates/index-scheduler/src/lib.rs:273-372]()
2. Initializes all subsystem components (Queue, IndexMapper, RoFeatures) [crates/index-scheduler/src/lib.rs:326-364]()
3. Spawns the background `run()` thread that continuously calls `tick()` [crates/index-scheduler/src/lib.rs:477-513]()

Sources:
- [crates/index-scheduler/src/lib.rs:174-233]()
- [crates/index-scheduler/src/lib.rs:273-372]()

### Queue

The `Queue` component manages task persistence and retrieval. It maintains multiple LMDB databases that index tasks by different criteria for efficient filtering.

```mermaid
graph LR
    subgraph "Queue Structure"
        AllTasks["all_tasks<br/>Database&lt;BEU32, SerdeJson&lt;Task&gt;&gt;<br/>Primary task storage"]
        Status["status<br/>Database&lt;Status, RoaringBitmap&gt;<br/>Index by status"]
        Kind["kind<br/>Database&lt;Kind, RoaringBitmap&gt;<br/>Index by task type"]
        IndexTasks["index_tasks<br/>Database&lt;Str, RoaringBitmap&gt;<br/>Index by index UID"]
        EnqueuedAt["enqueued_at<br/>Database&lt;BEI128, RoaringBitmap&gt;<br/>Index by timestamp"]
        FileStore["file_store: FileStore<br/>Document file storage"]
    end
    
    AllTasks --> Status
    AllTasks --> Kind
    AllTasks --> IndexTasks
    AllTasks --> EnqueuedAt
```

The Queue provides methods like:
- `register()` - Persists a new task with auto-incrementing task ID [crates/index-scheduler/src/queue.rs:95-115]()
- `get_task()` - Retrieves a task by ID [crates/index-scheduler/src/queue.rs:260-262]()
- `cleanup_task_queue()` - Deletes old tasks based on `max_number_of_tasks` [crates/index-scheduler/src/queue.rs:117-130]()

Sources:
- [crates/index-scheduler/src/queue.rs:1-150]()
- [crates/index-scheduler/src/lib.rs:185-186]()

### Scheduler

The `Scheduler` struct contains configuration and state for task execution. It is created once during `IndexScheduler` initialization and cloned for the background thread.

| Field | Type | Purpose |
|-------|------|---------|
| `must_stop_processing` | `MustStopProcessing` | Cancellation signal |
| `wake_up` | `broadcast::Receiver<ModifiedTasks>` | Signal to trigger tick |
| `waker` | `broadcast::Sender<ModifiedTasks>` | Signal sender |
| `autobatching_enabled` | `bool` | Enable batch combining |
| `max_number_of_batched_tasks` | `usize` | Max tasks per batch |
| `batched_tasks_size_limit` | `u64` | Max batch size in bytes |
| `dumps_path` | `PathBuf` | Dump output directory |
| `snapshots_path` | `PathBuf` | Snapshot output directory |

Sources:
- [crates/index-scheduler/src/scheduler/mod.rs:42-83]()
- [crates/index-scheduler/src/scheduler/mod.rs:104-152]()

## Task Lifecycle

Tasks progress through a state machine with five possible statuses. The transitions are managed by the scheduler's `tick()` method and batch processing logic.

```mermaid
stateDiagram-v2
    [*] --> Enqueued: register()
    Enqueued --> Processing: tick() starts batch
    Enqueued --> Canceled: cancelation task
    Processing --> Succeeded: batch succeeds
    Processing --> Failed: batch fails
    Processing --> Canceled: cancelation during processing
    Processing --> Enqueued: abort (e.g. index full)
    Succeeded --> [*]
    Failed --> [*]
    Canceled --> [*]
    
    note right of Enqueued
        Task registered via API
        Waiting in queue
    end note
    
    note right of Processing
        Task executing in batch
        progress tracked
    end note
    
    note right of Succeeded
        Task completed successfully
        results persisted
    end note
    
    note right of Failed
        Task failed with error
        error details stored
    end note
```

### Task Structure

A `Task` contains:
- `uid`: Unique task identifier (auto-incremented `TaskId`)
- `status`: Current status (Enqueued/Processing/Succeeded/Failed/Canceled)
- `kind`: `KindWithContent` enum specifying the operation type
- `enqueued_at`, `started_at`, `finished_at`: Timestamps
- `error`: Optional `ResponseError` if failed
- `details`: Operation-specific `Details` result
- `canceled_by`: Optional task ID that canceled this task

Sources:
- [crates/meilisearch-types/src/tasks.rs:1-250]()
- [crates/index-scheduler/src/lib.rs:44]()

## The Tick Loop

The scheduler's background thread runs a continuous loop that processes one batch of tasks per iteration.

```mermaid
sequenceDiagram
    participant Thread as Background Thread
    participant IS as IndexScheduler
    participant Queue as queue: Queue
    participant Sched as scheduler: Scheduler
    participant Proc as processing_tasks
    
    Note over Thread: run() loop starts
    
    loop Continuous Execution
        Thread->>IS: tick()
        
        IS->>Proc: stop_processing()
        Note over Proc: Clear old processing state
        
        IS->>Queue: cleanup_task_queue(wtxn)
        
        IS->>IS: create_next_batch(rtxn)
        Note over IS: Apply autobatching rules
        IS-->>IS: Some(batch) or None
        
        alt No batch available
            IS-->>Thread: WaitForSignal
            Thread->>Sched: wake_up.recv()
            Note over Thread: Sleep until signaled
        else Batch created
            IS->>Proc: start_processing(batch)
            
            IS->>IS: process_batch(batch)
            Note over IS: Execute batch in spawned thread
            
            IS->>IS: Update task statuses
            IS->>Queue: persist results to LMDB
            
            opt Webhooks configured
                IS->>IS: send_webhook_notifications()
            end
            
            IS-->>Thread: TickAgain(count)
        end
    end
```

### Tick Implementation

The `tick()` method performs these steps:

1.  **Clear previous state**: Stop tracking previously processing tasks [crates/index-scheduler/src/scheduler/mod.rs:175]()
2.  **Cleanup**: Delete old completed tasks if the queue is full [crates/index-scheduler/src/scheduler/mod.rs:177-179]()
3.  **Create batch**: Call `create_next_batch()` to select tasks using autobatching logic [crates/index-scheduler/src/scheduler/mod.rs:182-185]()
4.  **Return early** if no batch: Return `WaitForSignal` to sleep thread [crates/index-scheduler/src/scheduler/mod.rs:187-190]()
5.  **Process batch**: Call `process_batch()` which dispatches to specific handlers [crates/index-scheduler/src/scheduler/mod.rs:205-210]()
6.  **Handle result**:
    -   On success: Update tasks to Succeeded/Failed with results [crates/index-scheduler/src/scheduler/mod.rs:214-222]()
    -   On index full: Resize index and return `TickAgain` [crates/index-scheduler/src/scheduler/mod.rs:225-231]()
7.  **Persist**: Write updated tasks to LMDB [crates/index-scheduler/src/scheduler/mod.rs:236-237]()
8.  **Notify webhooks**: Send task completion notifications [crates/index-scheduler/src/scheduler/mod.rs:239-242]()

Sources:
- [crates/index-scheduler/src/scheduler/mod.rs:168-450]()
- [crates/index-scheduler/src/lib.rs:477-513]()

## Autobatching

Autobatching combines multiple related tasks into a single batch for efficiency. The logic is implemented in `autobatcher.rs`.

### Batching Rules

The `autobatch()` function determines which tasks can be combined:

| Task Types | Can Batch Together | Conditions |
|------------|-------------------|------------|
| Multiple DocumentAddition | ✅ Yes | Same index, all Replace or all Update [crates/index-scheduler/src/scheduler/autobatcher.rs:30-50]() |
| Multiple DocumentDeletion | ✅ Yes | Same index [crates/index-scheduler/src/scheduler/autobatcher.rs:52-60]() |
| Multiple SettingsUpdate | ✅ Yes | Same index [crates/index-scheduler/src/scheduler/autobatcher.rs:65-80]() |
| Multiple IndexDeletion | ✅ Yes | Different indexes [crates/index-scheduler/src/scheduler/autobatcher.rs:100-110]() |
| SnapshotCreation | ❌ No | Always alone [crates/index-scheduler/src/scheduler/autobatcher.rs:150]() |

The batch size is limited by `max_number_of_batched_tasks` and `batched_tasks_size_limit` [crates/index-scheduler/src/scheduler/mod.rs:55-59]().

Sources:
- [crates/index-scheduler/src/scheduler/autobatcher.rs:1-200]()
- [crates/index-scheduler/src/scheduler/create_batch.rs:1-100]()

## Batch Processing

Once a batch is created, `process_batch()` dispatches it to type-specific handlers based on the `Batch` enum.

```mermaid
graph TD
    ProcessBatch["process_batch(batch)"]
    
    Match{"batch type?"}
    
    Doc["DocumentOperation<br/>process_index_operation"]
    Settings["Settings<br/>process_index_operation"]
    Dump["Dump<br/>process_dump_creation"]
    Snapshot["SnapshotCreation<br/>process_snapshot"]
    Export["Export<br/>process_export"]
    Upgrade["UpgradeDatabase<br/>process_upgrade"]
    TaskCancelation["TaskCancelation<br/>cancel_matched_tasks"]
    TaskDeletions["TaskDeletions<br/>delete_matched_tasks"]
    
    UpdateIndex["Update Index<br/>via milli"]
    
    Persist["Persist results<br/>Update task statuses"]
    
    ProcessBatch --> Match
    Match -->|DocumentOperation| Doc
    Match -->|Settings| Settings
    Match -->|Dump| Dump
    Match -->|SnapshotCreation| Snapshot
    Match -->|Export| Export
    Match -->|UpgradeDatabase| Upgrade
    Match -->|TaskCancelation| TaskCancelation
    Match -->|TaskDeletions| TaskDeletions
    
    Doc --> UpdateIndex
    Settings --> UpdateIndex
    
    UpdateIndex --> Persist
    Dump --> Persist
    Snapshot --> Persist
    Export --> Persist
    Upgrade --> Persist
    TaskCancelation --> Persist
    TaskDeletions --> Persist
```

### Snapshot Creation

Snapshots are created by copying the LMDB environment and associated update files to a temporary directory before archiving.

1.  **Version file**: Copy `VERSION` file [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:114-115]()
2.  **Tasks database**: Copy `tasks/data.mdb` with compaction [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:131-133]()
3.  **Update files**: Copy document payloads for enqueued tasks [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:155-168]()
4.  **Indexes**: Iterate through all indexes and create milli snapshots [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:171-180]()

Sources:
- [crates/index-scheduler/src/scheduler/process_batch.rs:53-150]()
- [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:80-200]()

## Feature Flag Management

The Index Scheduler manages runtime feature flags through the `RoFeatures` component. These control experimental functionality.

### Available Features

| Feature | Purpose |
|---------|---------|
| `metrics` | Enable Prometheus `/metrics` endpoint [crates/meilisearch-types/src/features.rs:14]() |
| `logs_route` | Enable runtime log configuration [crates/meilisearch-types/src/features.rs:15]() |
| `edit_documents_by_function` | JS-based document editing [crates/meilisearch-types/src/features.rs:17]() |
| `contains_filter` | Enable `CONTAINS` filter operator [crates/meilisearch-types/src/features.rs:18]() |
| `chat_completions` | Enable LLM chat capabilities [crates/meilisearch-types/src/features.rs:24]() |
| `tasks_streaming_route` | Enable SSE task updates [crates/meilisearch-types/src/features.rs:16]() |

Feature flags are persisted in the `persisted` database under the `experimental-features` key [crates/index-scheduler/src/features.rs:12-21]().

Sources:
- [crates/index-scheduler/src/features.rs:1-100]()
- [crates/meilisearch-types/src/features.rs:1-150]()
- [crates/meilisearch/src/routes/features.rs:77-129]()

## Webhooks

Webhooks notify external systems when tasks complete. They are configured via CLI flags or the `/webhooks` API.

### Notification Flow

1.  **Trigger**: `tick()` completes a batch [crates/index-scheduler/src/scheduler/mod.rs:239]()
2.  **Payload**: Tasks are serialized into NDJSON format [crates/index-scheduler/src/lib.rs:198-201]()
3.  **Transport**: Payloads are compressed with `gzip` and sent via HTTP POST [crates/index-scheduler/src/lib.rs:200]()
4.  **Auth**: Supports Bearer token authorization if configured [crates/index-scheduler/src/lib.rs:132-133]()

Sources:
- [crates/index-scheduler/src/lib.rs:130-133]()
- [crates/meilisearch-types/src/webhooks.rs:1-83]()
- [crates/meilisearch/src/routes/webhooks.rs:1-100]()

## Database Organization

The Index Scheduler uses multiple LMDB databases for persistence:

| Database | Key Type | Value Type | Purpose |
|----------|----------|------------|---------|
| `all_tasks` | `BEU32` | `SerdeJson<Task>` | Primary task storage [crates/index-scheduler/src/queue.rs:34]() |
| `status` | `Status` | `RoaringBitmap` | Index by status [crates/index-scheduler/src/queue.rs:35]() |
| `kind` | `Kind` | `RoaringBitmap` | Index by task type [crates/index-scheduler/src/queue.rs:36]() |
| `index_tasks` | `Str` | `RoaringBitmap` | Index by index UID [crates/index-scheduler/src/queue.rs:37]() |
| `enqueued_at` | `BEI128` | `RoaringBitmap` | Index by timestamp [crates/index-scheduler/src/queue.rs:39]() |
| `persisted` | `Str` | Various | Key-value store for features/webhooks [crates/index-scheduler/src/lib.rs:107]() |
| `chat-settings` | `Str` | `SerdeJson` | LLM settings [crates/index-scheduler/src/lib.rs:106]() |

Sources:
- [crates/index-scheduler/src/queue.rs:33-42]()
- [crates/index-scheduler/src/lib.rs:105-112]()
- [crates/index-scheduler/src/insta_snapshot.rs:169-200]()

---

# Page: Search Engine Core (milli)

# Search Engine Core (milli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/build-info/Cargo.toml](crates/build-info/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/file-store/Cargo.toml](crates/file-store/Cargo.toml)
- [crates/flatten-serde-json/Cargo.toml](crates/flatten-serde-json/Cargo.toml)
- [crates/index-scheduler/Cargo.toml](crates/index-scheduler/Cargo.toml)
- [crates/json-depth-checker/Cargo.toml](crates/json-depth-checker/Cargo.toml)
- [crates/meilisearch-auth/Cargo.toml](crates/meilisearch-auth/Cargo.toml)
- [crates/meilisearch-types/Cargo.toml](crates/meilisearch-types/Cargo.toml)
- [crates/meilisearch/Cargo.toml](crates/meilisearch/Cargo.toml)
- [crates/meilitool/Cargo.toml](crates/meilitool/Cargo.toml)
- [crates/milli/Cargo.toml](crates/milli/Cargo.toml)
- [crates/milli/src/dynamic_search_rules.rs](crates/milli/src/dynamic_search_rules.rs)
- [crates/milli/src/index.rs](crates/milli/src/index.rs)
- [crates/milli/src/lib.rs](crates/milli/src/lib.rs)
- [crates/milli/src/search/hybrid.rs](crates/milli/src/search/hybrid.rs)
- [crates/milli/src/search/mod.rs](crates/milli/src/search/mod.rs)
- [crates/milli/src/search/new/matches/mod_test.rs](crates/milli/src/search/new/matches/mod_test.rs)
- [crates/milli/src/search/new/vector_sort.rs](crates/milli/src/search/new/vector_sort.rs)
- [crates/milli/src/search/similar.rs](crates/milli/src/search/similar.rs)
- [crates/milli/src/update/index_documents/mod.rs](crates/milli/src/update/index_documents/mod.rs)
- [crates/milli/src/update/index_documents/mod_test.rs](crates/milli/src/update/index_documents/mod_test.rs)
- [crates/milli/src/update/index_documents/transform.rs](crates/milli/src/update/index_documents/transform.rs)
- [crates/milli/src/update/index_documents/typed_chunk.rs](crates/milli/src/update/index_documents/typed_chunk.rs)
- [crates/milli/src/update/settings.rs](crates/milli/src/update/settings.rs)
- [crates/tracing-trace/Cargo.toml](crates/tracing-trace/Cargo.toml)
- [crates/xtask/Cargo.toml](crates/xtask/Cargo.toml)

</details>



## Purpose and Scope

The `milli` crate is the core search engine library that powers Meilisearch. It provides the low-level indexing, search, and storage capabilities that enable fast full-text search, vector similarity search, faceted filtering, and geospatial queries. This document covers the internal architecture of milli, its database organization, and how it integrates with the orchestration layer.

For information about how tasks are scheduled and processed, see [Index Scheduler](#2.2). For details about persistent storage mechanisms, see [Data Storage](#2.4). For the complete indexing pipeline from document ingestion to database writes, see [Indexing System](#3).

## The Index Structure

The `Index` struct is the primary entry point for all operations in milli. It encapsulates a single search index and provides methods for both read and write operations.

```mermaid
graph TB
    Index["Index struct<br/>(index.rs)"]
    Env["heed::Env<br/>LMDB Environment"]
    
    subgraph "Core Databases"
        Main["main<br/>Metadata & Config"]
        ExtDocs["external_documents_ids<br/>External ID → Internal ID"]
        Docs["documents<br/>Document Store (obkv)"]
    end
    
    subgraph "Word Databases"
        WordDocids["word_docids<br/>Word → DocIDs"]
        WordFidDocids["word_fid_docids<br/>Word+Field → DocIDs"]
        WordPosDocids["word_position_docids<br/>Word+Position → DocIDs"]
        WordPairProx["word_pair_proximity_docids<br/>Word Pairs → DocIDs"]
    end
    
    subgraph "Facet Databases"
        FacetF64["facet_id_f64_docids<br/>Number Facets"]
        FacetString["facet_id_string_docids<br/>String Facets"]
        FacetExists["facet_id_exists_docids<br/>Field Existence"]
    end
    
    subgraph "Vector & Geo Databases"
        VectorStore["vector_store<br/>arroy/hannoy Database"]
        Cellulite["cellulite<br/>Geo Database"]
    end
    
    Index --> Env
    Index --> Main
    Index --> ExtDocs
    Index --> Docs
    Index --> WordDocids
    Index --> WordFidDocids
    Index --> WordPosDocids
    Index --> WordPairProx
    Index --> FacetF64
    Index --> FacetString
    Index --> FacetExists
    Index --> VectorStore
    Index --> Cellulite
```

**Sources:** [crates/milli/src/index.rs:127-194]()

The `Index` struct contains references to all LMDB databases and provides transaction management through heed wrappers:

| Method | Purpose |
|--------|---------|
| `Index::new()` | Creates or opens an index at a given path |
| `Index::read_txn()` | Creates a read-only transaction |
| `Index::write_txn()` | Creates a read-write transaction |
| `Index::documents_ids()` | Returns all indexed document IDs |
| `Index::fields_ids_map()` | Returns the field ID mapping |

**Sources:** [crates/milli/src/index.rs:196-400]()

## Database Organization

Milli uses LMDB (via the `heed` wrapper) to store all index data. The database organization follows a key principle: **data is denormalized and stored in multiple specialized databases** to optimize different query patterns.

### Core Metadata Databases

```mermaid
graph LR
    subgraph "main database"
        PK["primary-key"]
        FieldsMap["fields-ids-map"]
        Criteria["criteria"]
        DocsIds["documents-ids"]
        Settings["settings<br/>(searchable, filterable, etc.)"]
    end
    
    subgraph "external_documents_ids"
        ExtID["External String ID<br/>↓<br/>Internal u32 ID"]
    end
    
    subgraph "documents"
        DocStore["Document ID (u32)<br/>↓<br/>obkv encoded document"]
    end
```

**Sources:** [crates/milli/src/index.rs:48-93](), [crates/milli/src/index.rs:130-132]()

The `main` database stores configuration and metadata as untyped key-value pairs. Each setting has a constant key defined in the `main_key` module [crates/milli/src/index.rs:49-94](). The `fields_ids_map` maps field names to compact field IDs (`FieldId`, a `u16`), enabling efficient field-based operations [crates/milli/src/lib.rs:118]().

### Word-Based Inverted Indices

The word databases power full-text search by maintaining inverted indices from words to document IDs:

| Database | Key Structure | Value | Purpose |
|----------|--------------|-------|---------|
| `word_docids` | `str` (word) | `CboRoaringBitmapCodec` | All documents containing this word |
| `exact_word_docids` | `str` (word) | `CboRoaringBitmapCodec` | Documents with exact match (no typo tolerance) |
| `word_prefix_docids` | `str` (prefix) | `CboRoaringBitmapCodec` | Documents with words starting with prefix |
| `word_fid_docids` | `str + u16` (word + field_id) | `CboRoaringBitmapCodec` | Documents where word appears in specific field |
| `word_position_docids` | `str + u16` (word + position) | `CboRoaringBitmapCodec` | Documents where word appears at position |
| `word_pair_proximity_docids` | `u8 + str + str` (proximity + word1 + word2) | `CboRoaringBitmapCodec` | Documents where word pairs appear at distance |

**Sources:** [crates/milli/src/index.rs:136-161](), [crates/milli/src/index.rs:98-110]()

The use of RoaringBitmaps (often compressed via `CboRoaringBitmapCodec`) for document IDs enables efficient set operations (union, intersection) during search query execution [crates/milli/src/lib.rs:89]().

### Facet Databases

Facets enable filtering and aggregation on structured fields:

```mermaid
graph TB
    subgraph "Facet Indices"
        FacetF64["facet_id_f64_docids<br/>FacetGroupKey → FacetGroupValue<br/>Hierarchical number ranges"]
        FacetString["facet_id_string_docids<br/>FacetGroupKey → FacetGroupValue<br/>Hierarchical string ranges"]
        FacetNorm["facet_id_normalized_string_strings<br/>Normalized → Original strings"]
        FacetFst["facet_id_string_fst<br/>FST for fast prefix search"]
    end
    
    subgraph "Facet Markers"
        FacetExists["facet_id_exists_docids<br/>Field has any value"]
        FacetNull["facet_id_is_null_docids<br/>Field is null"]
        FacetEmpty["facet_id_is_empty_docids<br/>Field is empty array/object"]
    end
    
    subgraph "Document-Centric"
        DocFacetF64["field_id_docid_facet_f64s<br/>DocID+Field → Number values"]
        DocFacetStr["field_id_docid_facet_strings<br/>DocID+Field → String values"]
    end
```

**Sources:** [crates/milli/src/index.rs:163-182](), [crates/milli/src/index.rs:111-119]()

Facet databases use a **hierarchical structure** for range queries. The `FacetGroupKey` contains levels, enabling logarithmic-time range scans.

### Vector and Geo Databases

```mermaid
graph LR
    subgraph "Vector Storage"
        VectorStore["vector_store<br/>arroy/hannoy"]
        EmbedderCat["vector-embedder-category-id<br/>Embedder name → ID mapping"]
    end
    
    subgraph "Geo Storage"
        Cellulite["cellulite<br/>Spatial index for _geo"]
        GeoRtree["geo-rtree<br/>(in main db)<br/>R*-tree for bbox queries"]
        GeoFaceted["geo-faceted-documents-ids<br/>(in main db)"]
    end
    
    VectorStore -.-> EmbedderCat
    Cellulite -.-> GeoRtree
```

**Sources:** [crates/milli/src/index.rs:185-190](), [crates/milli/src/index.rs:120-123]()

The `vector_store` uses either the Arroy or Hannoy backend (configured via `vector_store_backend` in `main` DB) for approximate nearest neighbor search [crates/milli/src/index.rs:93](). Each embedder is assigned a unique ID stored in `vector-embedder-category-id` [crates/milli/src/index.rs:120]().

## Indexing Architecture

The indexing pipeline in milli is designed for **high throughput** and **parallelism**. It utilizes the `IndexDocuments` struct to orchestrate the ingestion of new documents.

### High-Level Indexing Flow

```mermaid
graph TB
    IndexDocs["IndexDocuments::new()<br/>(update/index_documents/mod.rs:112)"]
    
    subgraph "Document Transformation"
        AddDocs["add_documents()<br/>(mod.rs:153)"]
        Enrich["enrich_documents_batch()<br/>(enrich.rs)"]
        Transform["Transform::read_documents()<br/>(transform.rs)"]
    end
    
    subgraph "Parallel Extraction"
        Execute["execute()<br/>(mod.rs:199)"]
        Extract["extract_typed_chunks()<br/>(extract.rs)"]
    end
    
    subgraph "Persistence"
        Write["write_typed_chunk_into_index()<br/>(typed_chunk.rs)"]
        LMDB["LMDB Databases"]
    end
    
    IndexDocs --> AddDocs
    AddDocs --> Enrich
    Enrich --> Transform
    Transform --> Execute
    Execute --> Extract
    Extract --> Write
    Write --> LMDB
```

**Sources:** [crates/milli/src/update/index_documents/mod.rs:85-202](), [crates/milli/src/update/index_documents/typed_chunk.rs:25]()

### Parallel Extraction Architecture

Milli leverages `grenad` for external sorting and `rayon` for parallelizing the extraction of searchable tokens, facets, and vectors.

1.  **Extraction**: Multiple threads process documents to extract different searchable components (words, facets, vectors).
2.  **Sorting**: Extracted entries are sorted using `grenad::Merger` to ensure efficient batch writes into LMDB [crates/milli/src/update/index_documents/mod.rs:16-17]().
3.  **Writing**: The `write_typed_chunk_into_index` function iterates through sorted chunks and performs the final writes to the underlying LMDB databases [crates/milli/src/update/index_documents/typed_chunk.rs:25]().

**Sources:** [crates/milli/src/update/index_documents/mod.rs:15-25](), [crates/milli/src/update/index_documents/extract.rs:15]()

## Search System

The search system in milli handles keyword, semantic (vector), and hybrid search modes.

### Search Execution Pipeline

```mermaid
graph TB
    SearchNew["Search::new()<br/>(search/mod.rs:163)"]
    
    subgraph "Query Preparation"
        SetQuery["query()"]
        SetSemantic["semantic()"]
        SetFilter["filter()"]
    end
    
    subgraph "Execution"
        Execute["execute()<br/>(search/new/mod.rs)"]
        KeywordSearch["Keyword Search Path"]
        VectorSearch["execute_vector_search()<br/>(search/new/mod.rs:15)"]
    end
    
    subgraph "Ranking & Scoring"
        RankingRules["Ranking Rules Application"]
        VectorSort["VectorSort<br/>(search/new/vector_sort.rs)"]
        Hybrid["Hybrid Merge<br/>(search/hybrid.rs)"]
    end
    
    SearchNew --> SetQuery
    SearchNew --> SetSemantic
    SearchNew --> SetFilter
    SetQuery --> Execute
    Execute --> KeywordSearch
    Execute --> VectorSearch
    VectorSearch --> VectorSort
    KeywordSearch --> RankingRules
    RankingRules --> Hybrid
    VectorSort --> Hybrid
```

**Sources:** [crates/milli/src/search/mod.rs:132-216](), [crates/milli/src/search/new/mod.rs:15-63](), [crates/milli/src/search/new/vector_sort.rs:15-102]()

### Hybrid Search and Ranking

Hybrid search merges results from keyword and semantic search paths. The `ScoreWithRatioResult::merge` function handles the fusion of these results, applying distinct rules and re-injecting pinned documents [crates/milli/src/search/hybrid.rs:102-176]().

Ranking rules are applied sequentially to order the document candidates. For vector search, `VectorSort` implements the `RankingRule` trait to sort candidates by their cosine similarity or L2 distance to the query vector [crates/milli/src/search/new/vector_sort.rs:102-168]().

## Dynamic Search Rules (DSR)

Milli supports dynamic rules that can modify search behavior (e.g., pinning documents) based on query conditions.

```mermaid
graph LR
    DSR["DynamicSearchRulesView<br/>(dynamic_search_rules.rs)"]
    
    subgraph "Resolution"
        ActiveRules["active_rules_for_query()"]
        ResolvePins["resolve_pins()"]
    end
    
    subgraph "Application"
        PinDoc["PinDoc struct"]
        Universe["Update Universe Bitmap"]
    end
    
    DSR --> ActiveRules
    ActiveRules --> ResolvePins
    ResolvePins --> PinDoc
    PinDoc --> Universe
```

**Sources:** [crates/milli/src/dynamic_search_rules.rs:37-95]()

The `DynamicSearchRulesView` resolves which rules are active for a given query and identifies documents that should be pinned to specific positions [crates/milli/src/dynamic_search_rules.rs:73-95](). These pins carry a `Precedence` value to resolve conflicts between multiple matching rules [crates/milli/src/search/mod.rs:108-130]().

## Settings and Configuration

The `Settings` struct manages the index configuration, including searchable attributes, ranking rules, and vector embedder settings.

**Sources:** [crates/milli/src/update/settings.rs:167-203]()

Applying settings often triggers a reindexing process if core structures like the `FieldsIdsMap` or `word_docids` need to be rebuilt [crates/milli/src/update/settings.rs:36-37](). Settings are managed using the `Setting<T>` enum, which distinguishes between `Set(T)`, `Reset`, and `NotSet` states [crates/milli/src/update/settings.rs:54-60]().

---

**Document Sources:**
- [crates/milli/Cargo.toml:1-182]()
- [crates/milli/src/lib.rs:1-200]()
- [crates/milli/src/index.rs:1-126]()
- [crates/milli/src/update/index_documents/mod.rs:1-202]()
- [crates/milli/src/update/index_documents/typed_chunk.rs:1-50]()
- [crates/milli/src/search/mod.rs:1-236]()
- [crates/milli/src/search/hybrid.rs:1-176]()
- [crates/milli/src/search/new/vector_sort.rs:1-200]()
- [crates/milli/src/dynamic_search_rules.rs:1-100]()
- [crates/milli/src/update/settings.rs:1-203]()

---

# Page: Data Storage

# Data Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/file-store/src/lib.rs](crates/file-store/src/lib.rs)
- [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs](crates/index-scheduler/src/scheduler/enterprise_edition/network.rs)
- [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs](crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs)
- [crates/index-scheduler/src/scheduler/process_export.rs](crates/index-scheduler/src/scheduler/process_export.rs)
- [crates/meilisearch-types/src/document_formats.rs](crates/meilisearch-types/src/document_formats.rs)
- [crates/meilisearch/src/routes/export.rs](crates/meilisearch/src/routes/export.rs)
- [crates/milli/src/database_stats.rs](crates/milli/src/database_stats.rs)
- [crates/milli/src/index.rs](crates/milli/src/index.rs)
- [crates/milli/src/search/new/vector_sort.rs](crates/milli/src/search/new/vector_sort.rs)
- [crates/milli/src/search/similar.rs](crates/milli/src/search/similar.rs)
- [crates/milli/src/update/index_documents/mod.rs](crates/milli/src/update/index_documents/mod.rs)
- [crates/milli/src/update/index_documents/transform.rs](crates/milli/src/update/index_documents/transform.rs)
- [crates/milli/src/update/index_documents/typed_chunk.rs](crates/milli/src/update/index_documents/typed_chunk.rs)
- [crates/milli/src/update/settings.rs](crates/milli/src/update/settings.rs)

</details>



This document describes Meilisearch's persistent storage architecture, including LMDB databases, file storage, and vector data structures. It covers the storage layer that underlies the index scheduler, search engine, and authentication systems.

For information about how data flows into these storage systems during indexing, see [Indexing System](#3). For the task management that orchestrates database writes, see [Index Scheduler](#2.2). For the core search engine that queries these databases, see [Search Engine Core (milli)](#2.3).

## Storage Architecture Overview

Meilisearch uses a multi-layered storage approach combining LMDB key-value databases, filesystem-based file storage, and optional S3 integration for Enterprise features. All persistent data is stored in a configurable database directory.

```mermaid
graph TB
    subgraph "Application Components"
        Scheduler["IndexScheduler"]
        Milli["milli (Search Engine)"]
        Auth["meilisearch-auth"]
        FileOps["File Operations"]
    end
    
    subgraph "Storage Layer"
        subgraph "LMDB Databases (via heed)"
            TaskDB["tasks.mdb<br/>Tasks & Batches<br/>Task Queue"]
            IndexDB["index-{uuid}.mdb<br/>Per-Index Databases<br/>Documents, Settings"]
            AuthDB["auth.mdb<br/>API Keys<br/>Tenant Tokens"]
        end
        
        subgraph "File Store"
            UpdateFiles["update_files/<br/>Document Payloads<br/>Temporary Storage"]
        end
        
        subgraph "Enterprise S3 (Optional)"
            S3["S3 Buckets<br/>Snapshot Streaming<br/>Remote Storage"]
        end
    end
    
    Scheduler --> TaskDB
    Scheduler --> UpdateFiles
    
    Milli --> IndexDB
    
    Auth --> AuthDB
    
    FileOps --> UpdateFiles
    FileOps --> S3
    
    Scheduler --> S3
```

**Sources:** [crates/milli/src/index.rs:130-144](), [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:98-103]()

## LMDB Foundation

### Why LMDB

Meilisearch uses LMDB (Lightning Memory-Mapped Database) as its primary storage engine. LMDB is a memory-mapped B+tree database that provides:

- **ACID transactions** with full serializability.
- **Zero-copy reads** through memory mapping.
- **Crash resilience** with copy-on-write semantics.
- **Multi-reader, single-writer** concurrency model.

LMDB is accessed through the `heed` wrapper library, which provides a type-safe Rust interface with codec support for serialization [crates/milli/src/index.rs:10-11]().

### The heed Wrapper

The `heed` crate provides:

- Type-safe database handles with generic key/value codecs [crates/milli/src/index.rs:23-28]().
- Transaction management (`RoTxn` for read-only, `RwTxn` for read-write) [crates/milli/src/index.rs:11]().
- Support for multiple named databases within a single environment [crates/milli/src/index.rs:125-126]().

```mermaid
graph LR
    subgraph "Application Layer"
        Index["Index (milli)"]
    end
    
    subgraph "heed Abstraction"
        Env["heed::Env<br/>LMDB Environment"]
        DB["heed::Database<K, V><br/>Typed Database Handle"]
        RoTxn["RoTxn<br/>Read Transaction"]
        RwTxn["RwTxn<br/>Write Transaction"]
    end
    
    subgraph "LMDB Layer"
        MDB["LMDB mdb_env<br/>Memory-Mapped File"]
    end
    
    Index --> Env
    Env --> DB
    DB --> RoTxn
    DB --> RwTxn
    RoTxn --> MDB
    RwTxn --> MDB
```

**Sources:** [crates/milli/src/index.rs:129-135]()

## Search Engine Storage (milli)

The `milli` crate maintains per-index LMDB databases containing all indexed documents and search data structures.

### Core Databases

Within an `Index`, `milli` manages several named databases [crates/milli/src/index.rs:96-125]():

| Database Constant | Name | Purpose |
|--------------|---------|----------|
| `MAIN` | `main` | Index metadata and settings [crates/milli/src/index.rs:97]() |
| `DOCUMENTS` | `documents` | Document storage [crates/milli/src/index.rs:124]() |
| `EXTERNAL_DOCUMENTS_IDS` | `external-documents-ids` | Primary key mapping [crates/milli/src/index.rs:103]() |
| `WORD_DOCIDS` | `word-docids` | Inverted index (word -> documents) [crates/milli/src/index.rs:98]() |
| `SYNONYMS` | `synonyms` | Synonym mapping [crates/milli/src/index.rs:100]() |
| `VECTOR_STORE` | `vector-arroy` | Vector embeddings [crates/milli/src/index.rs:122]() |

### Metadata and Settings

The `main` database stores index configuration using specific keys defined in `main_key` [crates/milli/src/index.rs:49-94]():
- `PRIMARY_KEY_KEY`: The attribute used as a unique identifier [crates/milli/src/index.rs:64]().
- `CREATED_AT_KEY` / `UPDATED_AT_KEY`: Timestamps [crates/milli/src/index.rs:74-75]().
- `SEARCHABLE_FIELDS_KEY`: List of searchable attributes [crates/milli/src/index.rs:65]().

**Sources:** [crates/milli/src/index.rs:49-126]()

## Document Storage and Transformation

Documents are ingested in various formats (JSON, NDJSON, CSV) and transformed into an internal format before being stored in LMDB.

### Ingestion Formats
The system supports multiple payload types [crates/meilisearch-types/src/document_formats.rs:23-27]():
- `Json`
- `Ndjson`
- `Csv` (with configurable delimiters)

### Document Transformation
The `Transform` struct handles the conversion of raw documents into internal `obkv` (Ordered Binary Key-Value) documents [crates/milli/src/update/index_documents/transform.rs:55-75](). This process involves:
1. Mapping external primary keys to internal `DocumentId` (u32) [crates/milli/src/update/index_documents/transform.rs:49-54]().
2. Flattening nested objects.
3. Writing to a `grenad::Sorter` for efficient batch processing [crates/milli/src/update/index_documents/transform.rs:67-68]().

**Sources:** [crates/meilisearch-types/src/document_formats.rs:23-27](), [crates/milli/src/update/index_documents/transform.rs:55-166]()

## Vector Storage

Vector embeddings are stored in specialized databases to support semantic search.

### VectorStore and Backends
Meilisearch manages vectors via the `VectorStore` abstraction [crates/milli/src/vector/store.rs:68-73]().
- **Arroy**: The default backend using an Annoy-like structure in LMDB [crates/milli/src/index.rs:122]().
- **Quantization**: Supports binary quantization to reduce memory footprint [crates/milli/src/search/new/vector_sort.rs:27]().

### Organization
Vectors are associated with an `embedder_index` [crates/milli/src/search/new/vector_sort.rs:40-44](). During search, the `VectorSort` ranking rule retrieves candidates using `nns_by_vector` [crates/milli/src/search/new/vector_sort.rs:71]().

```mermaid
graph TD
    subgraph "Vector Search Components"
        VS["VectorStore"]
        Arroy["Arroy Backend"]
        NNS["nns_by_vector()"]
    end
    
    subgraph "LMDB Storage"
        VDB["vector-arroy DB"]
        QuantDB["Quantized Store"]
    end
    
    VS --> Arroy
    Arroy --> NNS
    NNS --> VDB
    NNS --> QuantDB
```

**Sources:** [crates/milli/src/search/new/vector_sort.rs:15-71](), [crates/milli/src/index.rs:122]()

## Task Persistence and Export

The storage layer also manages the lifecycle of asynchronous tasks.

### Task Registration
When a user triggers an operation (e.g., `/export`), a `KindWithContent` is registered in the `IndexScheduler` [crates/meilisearch/src/routes/export.rs:84-91]().

### Export and Remote Storage
The `process_export` logic allows moving data between instances [crates/index-scheduler/src/scheduler/process_export.rs:38-45]().
- **Filtering**: Exports can be filtered using `parse_local_index_filter` [crates/index-scheduler/src/scheduler/process_export.rs:95]().
- **S3 Integration (Enterprise)**: Snapshots and tarballs can be streamed directly to S3 [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:98-103]().

### S3 Multipart Upload
The system supports multipart streaming to S3 [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:144-162]().
- **Credentials**: Supports static keys or AWS STS `AssumeRoleWithWebIdentity` [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:15-19]().
- **Streaming**: Uses a pipe to stream a tarball directly from the database into the S3 uploader [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:131-167]().

**Sources:** [crates/index-scheduler/src/scheduler/process_export.rs:38-135](), [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs:98-182]()

---

# Page: Indexing System

# Indexing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/milli/src/index.rs](crates/milli/src/index.rs)
- [crates/milli/src/search/new/vector_sort.rs](crates/milli/src/search/new/vector_sort.rs)
- [crates/milli/src/search/similar.rs](crates/milli/src/search/similar.rs)
- [crates/milli/src/update/index_documents/extract/extract_geo_points.rs](crates/milli/src/update/index_documents/extract/extract_geo_points.rs)
- [crates/milli/src/update/index_documents/mod.rs](crates/milli/src/update/index_documents/mod.rs)
- [crates/milli/src/update/index_documents/transform.rs](crates/milli/src/update/index_documents/transform.rs)
- [crates/milli/src/update/index_documents/typed_chunk.rs](crates/milli/src/update/index_documents/typed_chunk.rs)
- [crates/milli/src/update/new/channel.rs](crates/milli/src/update/new/channel.rs)
- [crates/milli/src/update/new/extract/geo/cellulite.rs](crates/milli/src/update/new/extract/geo/cellulite.rs)
- [crates/milli/src/update/new/indexer/extract.rs](crates/milli/src/update/new/indexer/extract.rs)
- [crates/milli/src/update/new/indexer/mod.rs](crates/milli/src/update/new/indexer/mod.rs)
- [crates/milli/src/update/new/indexer/post_processing/mod.rs](crates/milli/src/update/new/indexer/post_processing/mod.rs)
- [crates/milli/src/update/new/indexer/write.rs](crates/milli/src/update/new/indexer/write.rs)
- [crates/milli/src/update/new/merger.rs](crates/milli/src/update/new/merger.rs)
- [crates/milli/src/update/new/steps.rs](crates/milli/src/update/new/steps.rs)
- [crates/milli/src/update/new/words_prefix_docids.rs](crates/milli/src/update/new/words_prefix_docids.rs)
- [crates/milli/src/update/settings.rs](crates/milli/src/update/settings.rs)

</details>



The indexing system in Meilisearch is responsible for processing raw documents and transforming them into an optimized format for fast search and retrieval. This involves several stages, from initial ingestion and parsing to parallel extraction of various data types and their eventual persistence in the database. The system is designed for efficiency, leveraging multi-threading and specialized data structures to handle large volumes of data.

The core of the indexing process is orchestrated within the `milli` crate, specifically in the `milli::update::new::indexer` module [crates/milli/src/update/new/indexer/mod.rs:1-60](). It takes `DocumentChanges` [crates/milli/src/update/new/indexer/document_changes.rs:33-59]() as input, which represent the modifications to be applied to the index, and processes them through a series of parallel extraction and merging steps before writing the final data to the LMDB database.

## Document Processing Pipeline

The document processing pipeline begins with the ingestion of raw document data. This data is then parsed, and a primary key is either extracted from the document or inferred. The `DocumentChanges` trait [crates/milli/src/update/new/indexer/document_changes.rs:33-59]() defines the interface for handling document modifications, including additions, updates, and deletions.

The `IndexOperations` struct [crates/milli/src/update/new/indexer/document_operation.rs:40-43]() in `milli` aggregates these changes, allowing for batch processing of multiple document operations. Each operation, such as `replace_documents` or `update_documents` [crates/milli/src/update/new/indexer/document_operation.rs:53-76](), takes a memory-mapped file (`Mmap`) containing the document payload. The system then determines the primary key for each document, either by retrieving an existing one or guessing it from the document content [crates/milli/src/update/new/indexer/document_operation.rs:106-145]().

For details, see [Document Processing Pipeline](#3.1).

Sources:
- [crates/milli/src/update/new/indexer/mod.rs:48-60]()
- [crates/milli/src/update/new/indexer/document_changes.rs:33-59]()
- [crates/milli/src/update/new/indexer/document_operation.rs:40-145]()

## Parallel Extraction Architecture

Meilisearch employs a multi-threaded architecture for document extraction to maximize throughput. The `index` function [crates/milli/src/update/new/indexer/mod.rs:68-82]() is the entry point for this process, utilizing a `ThreadPoolNoAbort` for parallel execution.

The communication between extractor threads and the writer thread is managed by `BBQueue` lock-free channels [crates/milli/src/update/new/channel.rs:54-95](). The `extractor_writer_bbqueue` function sets up these channels, distributing buffer capacity among threads. Extractor implementations, such as `DocumentsExtractor`, `FacetedDocidsExtractor`, and `WordDocidsExtractors`, are responsible for processing different aspects of the document (e.g., raw document data, faceted attributes, searchable words) [crates/milli/src/update/new/indexer/extract.rs:59-138]().

Each extractor operates on `DocumentChange` items within its own `IndexingContext` [crates/milli/src/update/new/indexer/document_changes.rs:61-74](), leveraging thread-local allocators (`Bump`) and caches to minimize contention and memory allocations. The extracted data is then sent to the writer thread via the `ExtractorBbqueueSender` [crates/milli/src/update/new/channel.rs:97-114]().

The writer thread, represented by `WriterBbqueueReceiver` [crates/milli/src/update/new/channel.rs:116-132](), continuously receives `ReceiverAction` messages [crates/milli/src/update/new/channel.rs:135-143]() from the extractors. These actions can include `WakeUp` signals or `LargeEntry` messages for data that exceeds the BBQueue's capacity and is memory-mapped to disk [crates/milli/src/update/new/channel.rs:145-159](). The `write_to_db` function [crates/milli/src/update/new/indexer/write.rs:22-98]() processes these actions, persisting the extracted data into the LMDB databases.

For details, see [Parallel Extraction Architecture](#3.2).

### Indexing System Data Flow
```mermaid
graph TD
    subgraph "Milli Crate (milli)"
        subgraph "Indexer Initialization"
            E["indexer::index()"]
            E -- "IndexingContext, ThreadPoolNoAbort" --> F["extractor_writer_bbqueue()"]
            F -- "ExtractorBbqueueSender" --> G["Extractor Threads"]
            F -- "WriterBbqueueReceiver" --> H["Writer Thread"]
        end

        subgraph "Extractor Threads"
            G -- "extract_all()" --> I["DocumentsExtractor"]
            G --> J["FacetedDocidsExtractor"]
            G --> K["WordDocidsExtractors"]
            I -- "Document Data" --> M["ExtractorBbqueueSender::documents()"]
            J -- "Facet Data" --> N["ExtractorBbqueueSender::field_id_docid_facet_sender()"]
            K -- "Word Data" --> O["ExtractorBbqueueSender::docids()"]
            M --> Q["BBQueue Channels"]
            N --> Q
            O --> Q
        end

        subgraph "Writer Thread"
            H --> R["write_to_db()"]
            Q --> R
            R -- "Persist" --> S["Index::main"]
            R -- "Persist" --> T["Index::word_docids"]
            R -- "Persist" --> U["Index::documents"]
            R -- "Build Vectors" --> X["build_vectors()"]
            X -- "Persist" --> Y["VectorStore::build_and_quantize()"]
        end
    end
```
Sources:
- [crates/milli/src/update/new/indexer/mod.rs:68-148]()
- [crates/milli/src/update/new/indexer/extract.rs:34-88]()
- [crates/milli/src/update/new/indexer/write.rs:22-98]()
- [crates/milli/src/update/new/channel.rs:54-132]()

### Extractor Implementations
```mermaid
graph TD
    subgraph "Document Processing Pipeline"
        A["DocumentChanges"] --> B["IndexingContext"]
        B --> C["extract()"]
    end

    subgraph "Extractor Implementations"
        C --> D["DocumentsExtractor"]
        C --> E["FacetedDocidsExtractor"]
        C --> F["WordDocidsExtractors"]
        C --> H["EmbeddingExtractor"]
        C --> I["GeoJsonExtractor"]
    end

    subgraph "Communication"
        D --> P["ExtractorBbqueueSender"]
        E --> P
        F --> P
        H --> P
        I --> P
        P --> Q["BBQueue Buffers"]
    end
```
Sources:
- [crates/milli/src/update/new/indexer/extract.rs:59-138]()
- [crates/milli/src/update/new/channel.rs:97-114]()
- [crates/milli/src/update/new/indexer/document_changes.rs:61-74]()

## Settings and Reindexing

The indexing system also handles changes to index settings, which can trigger reindexing operations. Settings are managed through the `SettingsDelta` struct [crates/milli/src/update/settings.rs:38](), which represents modifications to the index configuration.

When settings that affect document processing (e.g., `searchableAttributes`, `filterableAttributes`, `embedders`) are changed, the system may need to re-extract and reindex documents to apply these new configurations. The `settings_change_extract` function [crates/milli/src/update/new/indexer/mod.rs:20]() is responsible for determining which documents are affected by a settings change and initiating the necessary reindexing. Post-processing steps such as `compute_word_fst` and `compute_prefix_database` [crates/milli/src/update/new/indexer/post_processing/mod.rs:37-61]() are then run to update internal search structures like the FST.

For details, see [Settings and Reindexing](#3.3).

Sources:
- [crates/milli/src/update/settings.rs:167-203]()
- [crates/milli/src/update/new/indexer/post_processing/mod.rs:37-110]()
- [crates/milli/src/update/new/indexer/mod.rs:20-22]()

---

# Page: Document Processing Pipeline

# Document Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/index-scheduler/src/scheduler/process_index_operation.rs](crates/index-scheduler/src/scheduler/process_index_operation.rs)
- [crates/milli/src/documents/geo_sort.rs](crates/milli/src/documents/geo_sort.rs)
- [crates/milli/src/documents/mod.rs](crates/milli/src/documents/mod.rs)
- [crates/milli/src/facet/mod.rs](crates/milli/src/facet/mod.rs)
- [crates/milli/src/search/new/distinct.rs](crates/milli/src/search/new/distinct.rs)
- [crates/milli/src/update/clear_documents.rs](crates/milli/src/update/clear_documents.rs)
- [crates/milli/src/update/facet/bulk.rs](crates/milli/src/update/facet/bulk.rs)
- [crates/milli/src/update/new/document.rs](crates/milli/src/update/new/document.rs)
- [crates/milli/src/update/new/extract/documents.rs](crates/milli/src/update/new/extract/documents.rs)
- [crates/milli/src/update/new/extract/geo/mod.rs](crates/milli/src/update/new/extract/geo/mod.rs)
- [crates/milli/src/update/new/indexer/document_changes.rs](crates/milli/src/update/new/indexer/document_changes.rs)
- [crates/milli/src/update/new/indexer/document_deletion.rs](crates/milli/src/update/new/indexer/document_deletion.rs)
- [crates/milli/src/update/new/indexer/document_operation.rs](crates/milli/src/update/new/indexer/document_operation.rs)
- [crates/milli/src/update/new/indexer/partial_dump.rs](crates/milli/src/update/new/indexer/partial_dump.rs)
- [crates/milli/src/update/new/indexer/update_by_function.rs](crates/milli/src/update/new/indexer/update_by_function.rs)
- [crates/milli/src/update/new/vector_document.rs](crates/milli/src/update/new/vector_document.rs)

</details>



## Purpose and Scope

This document describes the **document processing pipeline** in Meilisearch, which transforms raw document payloads (JSON, NDJSON, CSV) into internal data structures that can be indexed. This covers document ingestion, primary key extraction, payload validation, and the creation of `DocumentChanges` that feed into the parallel extraction system.

For information about the parallel extraction architecture and how documents are processed by multiple extractors, see [Parallel Extraction Architecture](#3.2). For information about how settings changes trigger reindexing, see [Settings and Reindexing](#3.3).

## Overview

The document processing pipeline handles three types of operations on documents:
- **Document addition/replacement**: New documents or full replacements of existing documents.
- **Document updates**: Partial updates to existing documents or updates via Rhai scripts.
- **Document deletion**: Removal of documents by external IDs, internal IDs, or filters.

Documents flow through several stages before being indexed:

```mermaid
graph TB
    Payload["Payload<br/>(NDJSON bytes)"]
    IndexOps["IndexOperations<br/>collection"]
    PrimaryKey["Primary Key<br/>Extraction"]
    DocOps["DocumentOperations<br/>per external ID"]
    PayloadOps["PayloadOperations<br/>per docid"]
    DocChanges["DocumentChanges<br/>trait"]
    Extractors["Parallel Extractors"]
    
    Payload --> IndexOps
    IndexOps --> PrimaryKey
    PrimaryKey --> DocOps
    DocOps --> PayloadOps
    PayloadOps --> DocChanges
    DocChanges --> Extractors
    
    style IndexOps fill:#f9f9f9
    style DocChanges fill:#f9f9f9
```

**Sources:** [crates/milli/src/update/new/indexer/document_operation.rs:41-43](), [crates/milli/src/update/new/indexer/document_operation.rs:94-104](), [crates/milli/src/update/new/indexer/document_changes.rs:32-59]()

## IndexOperations and Payload Types

### IndexOperations Structure

The `IndexOperations` struct collects multiple document operations that will be processed together in a batch. It provides methods for adding different types of operations:

```mermaid
classDiagram
    class IndexOperations {
        -operations: Vec~Payload~
        +new()
        +replace_documents(payload, policy)
        +update_documents(payload, policy)
        +delete_documents_by_external_ids(ids)
        +delete_documents_by_internal_ids(ids)
        +into_changes()
    }
    
    class Payload {
        <<enumeration>>
        Replace
        Update
        DeletionByExternalIds
        DeletionByInternalIds
        UpdateByFunction
    }
    
    class MissingDocumentPolicy {
        <<enumeration>>
        Create
        Skip
    }
    
    IndexOperations --> Payload
    Payload --> MissingDocumentPolicy
```

Each operation type is represented by the `Payload` enum. In addition to standard CRUD, `UpdateByFunction` allows programmatic document modification using Rhai scripts.

| Payload Variant | Purpose |
|----------------|---------|
| `Replace` | Full document replacement from NDJSON bytes [crates/milli/src/update/new/indexer/document_operation.rs:57-66](). |
| `Update` | Partial document update from NDJSON bytes [crates/milli/src/update/new/indexer/document_operation.rs:71-80](). |
| `DeletionByExternalIds` | Document deletion by external string IDs [crates/milli/src/update/new/indexer/document_operation.rs:83-85](). |
| `DeletionByInternalIds` | Document deletion by internal `u32` IDs (RoaringBitmap) [crates/milli/src/update/new/indexer/document_operation.rs:88-90](). |
| `UpdateByFunction` | Programmatic updates using the Rhai scripting engine [crates/milli/src/update/new/indexer/update_by_function.rs:18-22](). |

**Sources:** [crates/milli/src/update/new/indexer/document_operation.rs:39-90](), [crates/index-scheduler/src/scheduler/process_index_operation.rs:107-134]()

## Primary Key Extraction and Validation

Before processing documents, the pipeline must determine or validate the primary key field.

```mermaid
graph TB
    Start["IndexOperations.into_changes()"]
    HasPK{"Primary key<br/>in index?"}
    FetchFromIndex["retrieve_or_guess_primary_key()<br/>(from index)"]
    GuessFromOps["fetch_primary_and_ignore_payloads()<br/>(from first payload)"]
    Validate["Validate against<br/>payload data"]
    Success["Primary key<br/>established"]
    Error["User error:<br/>missing primary key"]
    
    Start --> HasPK
    HasPK -->|Yes| FetchFromIndex
    HasPK -->|No| GuessFromOps
    FetchFromIndex --> Validate
    GuessFromOps -->|Found| Validate
    GuessFromOps -->|Not found| Error
    Validate -->|Valid| Success
    Validate -->|Invalid| Error
    
    style Success fill:#e8f5e9
    style Error fill:#ffebee
```

The system first attempts to fetch the primary key from the index metadata [crates/milli/src/update/new/indexer/document_operation.rs:111-118](). If not present, it calls `fetch_primary_and_ignore_payloads` to inspect the first operation in the batch to infer the primary key [crates/milli/src/update/new/indexer/document_operation.rs:125-133](). If no primary key can be found or guessed, the indexing operation returns an empty change set or an error [crates/milli/src/update/new/indexer/document_operation.rs:137-147]().

**Sources:** [crates/milli/src/update/new/indexer/document_operation.rs:108-149](), [crates/milli/src/update/new/indexer/document_operation.rs:215-279]()

## Document Operations Consolidation

### From Payloads to DocumentOperations

Each payload is parsed in parallel, extracting external document IDs and building a map of operations per document.

```mermaid
graph LR
    Payload1["Payload 1"]
    Payload2["Payload 2"]
    PayloadN["Payload N"]
    
    Parse1["IndexedPayloadOperations::from_payload()"]
    Parse2["IndexedPayloadOperations::from_payload()"]
    ParseN["IndexedPayloadOperations::from_payload()"]
    
    Merge["IndexedPayloadOperations::try_reduce()<br/>(BitOr operator)"]
    
    IndexedOps["IndexedPayloadOperations<br/>document_operations: IndexMap<br/>fields_ids_map: FieldsIdsMap<br/>payload_stats: Vec"]
    
    Payload1 --> Parse1
    Payload2 --> Parse2
    PayloadN --> ParseN
    
    Parse1 --> Merge
    Parse2 --> Merge
    ParseN --> Merge
    
    Merge --> IndexedOps
    
    style Merge fill:#f9f9f9
```

The `IndexedPayloadOperations` struct consolidates operations across multiple payloads using Rayon's `try_reduce` [crates/milli/src/update/new/indexer/document_operation.rs:155-171](). This results in an `IndexMap` where keys are external IDs and values are a sequence of operations to apply to that specific document.

**Sources:** [crates/milli/src/update/new/indexer/document_operation.rs:285-303](), [crates/milli/src/update/new/indexer/document_operation.rs:416-454]()

### Assigning Internal Document IDs

After consolidation, the pipeline maps external IDs to internal `DocumentId` (u32).

```mermaid
graph TB
    ExtOps["document_operations<br/>IndexMap&lt;String, DocumentOperations&gt;"]
    ReadDB["Read LMDB in parallel<br/>via ThreadLocal&lt;RoTxn&gt;"]
    Exists{"Document<br/>exists?"}
    UseExisting["Use existing docid"]
    Allocate["Allocate new docid<br/>from AvailableIds"]
    FilterOps["Filter operations<br/>based on existence"]
    PayloadOps["PayloadOperations<br/>docid + operations"]
    
    ExtOps --> ReadDB
    ReadDB --> Exists
    Exists -->|Yes| UseExisting
    Exists -->|No| Allocate
    UseExisting --> FilterOps
    Allocate --> FilterOps
    FilterOps --> PayloadOps
    
    style ReadDB fill:#f9f9f9
    style FilterOps fill:#f9f9f9
```

Mapping is performed in parallel by querying the `external_documents_ids` database [crates/milli/src/update/new/indexer/document_operation.rs:177-186](). To avoid transaction contention, `ThreadLocal` read transactions are used [crates/milli/src/update/new/indexer/document_operation.rs:182](). New IDs are allocated from the `AvailableIds` pool [crates/milli/src/update/new/indexer/document_operation.rs:191-193]().

**Sources:** [crates/milli/src/update/new/indexer/document_operation.rs:176-196](), [crates/milli/src/update/new/indexer/document_operation.rs:456-483]()

## DocumentChanges Trait and Abstraction

### The DocumentChanges Trait

The `DocumentChanges` trait provides a unified interface for the extraction phase, abstracting away the source of the changes (payloads, deletions, or dumps).

```mermaid
classDiagram
    class DocumentChanges~pl~ {
        <<trait>>
        +iter(chunk_size) IndexedParallelIterator
        +len() usize
        +item_to_document_change(context, item) DocumentChange
        +shard_docids(shard, docids) bool
    }
    
    class DocumentOperationChanges~pl~ {
        -docids_version_offsets: &[(&str, PayloadOperations)]
    }
    
    class PartialDumpChanges~index, Iter~ {
        -iter: Iter
        -concurrent_available_ids: &ConcurrentAvailableIds
    }
    
    class DocumentDeletionChanges~indexer~ {
        -to_delete: &[DocumentId]
        -to_delete_roaring: RoaringBitmap
    }
    
    class UpdateByFunctionChanges~'doc~ {
        -engine: Engine
        -ast: AST
        -documents: Vec~u32~
    }
    
    DocumentChanges <|.. DocumentOperationChanges
    DocumentChanges <|.. PartialDumpChanges
    DocumentChanges <|.. DocumentDeletionChanges
    DocumentChanges <|.. UpdateByFunctionChanges
```

| Implementation | Purpose |
|----------------|---------|
| `DocumentOperationChanges` | Standard document addition/update/deletion from payloads [crates/milli/src/update/new/indexer/document_operation.rs:595-620](). |
| `PartialDumpChanges` | Ingestion of documents from a Meilisearch dump [crates/milli/src/update/new/indexer/partial_dump.rs:43-62](). |
| `DocumentDeletionChanges` | Efficient bulk deletion by internal IDs [crates/milli/src/update/new/indexer/document_deletion.rs:48-68](). |
| `UpdateByFunctionChanges` | Script-based updates where documents are iterated and transformed [crates/milli/src/update/new/indexer/update_by_function.rs:76-90](). |

**Sources:** [crates/milli/src/update/new/indexer/document_changes.rs:32-59](), [crates/milli/src/update/new/indexer/document_operation.rs:595-620](), [crates/milli/src/update/new/indexer/partial_dump.rs:43-96](), [crates/milli/src/update/new/indexer/document_deletion.rs:48-93](), [crates/milli/src/update/new/indexer/update_by_function.rs:76-90]()

### DocumentChange Enum

The `DocumentChange` enum represents the specific modification to a document. It provides methods to access the `DocumentId`, `external_docid`, and document content (current, inserted, or merged).

**Sources:** [crates/milli/src/update/new/document_change.rs:16-234]()

## Programmatic Updates (Rhai)

The `UpdateByFunction` operation allows users to provide a Rhai script to modify documents.

1. **Compilation**: The script is compiled into an `AST` using a restricted `rhai::Engine` [crates/milli/src/update/new/indexer/update_by_function.rs:46-58]().
2. **Execution**: For each document, the pipeline converts the internal `obkv` to a Rhai map, executes the script, and captures the modified "doc" variable [crates/milli/src/update/new/indexer/update_by_function.rs:108-126]().
3. **Change Detection**: If the script sets the document to `()`, it is treated as a `Deletion`. Otherwise, it compares the new state with the old state to determine if an `Update` is required [crates/milli/src/update/new/indexer/update_by_function.rs:130-148]().

**Sources:** [crates/milli/src/update/new/indexer/update_by_function.rs:34-74](), [crates/milli/src/update/new/indexer/update_by_function.rs:86-176]()

## Data Views: Document, VectorDocument, and GeoDocument

During processing, documents are accessed via traits that provide a view into their data, whether it comes from the database or the new payload.

| Trait | Implementation | Purpose |
|-------|----------------|---------|
| `Document` | `DocumentFromDb`, `DocumentFromVersions` | Accesses top-level fields, `_vectors`, and `_geo` data [crates/milli/src/update/new/document.rs:31-63](). |
| `VectorDocument` | `VectorDocumentFromDb`, `VectorDocumentFromVersions` | Accesses vector embeddings and embedder configurations [crates/milli/src/update/new/vector_document.rs:77-81](). |

### Internal Field Mapping
The `FieldsIdsMap` and `GlobalFieldsIdsMap` track the relationship between human-readable field names and internal `FieldId`s. During indexing, the `DocumentContext` provides a shared `new_fields_ids_map` to allow dynamic discovery of new fields [crates/milli/src/update/new/indexer/document_changes.rs:68]().

**Sources:** [crates/milli/src/update/new/document.rs:31-167](), [crates/milli/src/update/new/vector_document.rs:77-183]()

## Sorting and Optimization

### Sequential Access Optimization
After assigning document IDs, `DocumentOperationChanges` reorders operations to optimize sequential file access. It sorts the `docids_version_offsets` by the file pointer of the first update [crates/milli/src/update/new/indexer/document_operation.rs:197-200](). This ensures that as Rayon threads process chunks of documents, they read from the memory-mapped payload files in a cache-friendly, sequential manner [crates/milli/src/update/new/indexer/document_operation.rs:755-780]().

**Sources:** [crates/milli/src/update/new/indexer/document_operation.rs:197-200](), [crates/milli/src/update/new/indexer/document_operation.rs:755-780]()

## Clear Documents Operation

The `ClearDocuments` operation is a specialized, highly efficient pipeline that bypasses standard document iteration. It directly clears the following databases:
- `documents` (LMDB)
- `external_documents_ids`
- All index-related docid bitmaps (word_docids, facet_docids, etc.)
- `vector_store` and `cellulite` (geo)

**Sources:** [crates/milli/src/update/clear_documents.rs:24-108](), [crates/index-scheduler/src/scheduler/process_index_operation.rs:59-80]()

---

# Page: Parallel Extraction Architecture

# Parallel Extraction Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/milli/src/heed_codec/facet/mod.rs](crates/milli/src/heed_codec/facet/mod.rs)
- [crates/milli/src/heed_codec/roaring_bitmap/cbo_roaring_bitmap_codec.rs](crates/milli/src/heed_codec/roaring_bitmap/cbo_roaring_bitmap_codec.rs)
- [crates/milli/src/search/new/tests/typo.rs](crates/milli/src/search/new/tests/typo.rs)
- [crates/milli/src/update/index_documents/extract/extract_geo_points.rs](crates/milli/src/update/index_documents/extract/extract_geo_points.rs)
- [crates/milli/src/update/new/channel.rs](crates/milli/src/update/new/channel.rs)
- [crates/milli/src/update/new/extract/cache.rs](crates/milli/src/update/new/extract/cache.rs)
- [crates/milli/src/update/new/extract/faceted/extract_facets.rs](crates/milli/src/update/new/extract/faceted/extract_facets.rs)
- [crates/milli/src/update/new/extract/faceted/facet_document.rs](crates/milli/src/update/new/extract/faceted/facet_document.rs)
- [crates/milli/src/update/new/extract/faceted/mod.rs](crates/milli/src/update/new/extract/faceted/mod.rs)
- [crates/milli/src/update/new/extract/geo/cellulite.rs](crates/milli/src/update/new/extract/geo/cellulite.rs)
- [crates/milli/src/update/new/extract/mod.rs](crates/milli/src/update/new/extract/mod.rs)
- [crates/milli/src/update/new/extract/searchable/extract_word_docids.rs](crates/milli/src/update/new/extract/searchable/extract_word_docids.rs)
- [crates/milli/src/update/new/extract/searchable/extract_word_pair_proximity_docids.rs](crates/milli/src/update/new/extract/searchable/extract_word_pair_proximity_docids.rs)
- [crates/milli/src/update/new/extract/searchable/mod.rs](crates/milli/src/update/new/extract/searchable/mod.rs)
- [crates/milli/src/update/new/extract/searchable/tokenize_document.rs](crates/milli/src/update/new/extract/searchable/tokenize_document.rs)
- [crates/milli/src/update/new/facet_search_builder.rs](crates/milli/src/update/new/facet_search_builder.rs)
- [crates/milli/src/update/new/fst_merger_builder.rs](crates/milli/src/update/new/fst_merger_builder.rs)
- [crates/milli/src/update/new/indexer/de.rs](crates/milli/src/update/new/indexer/de.rs)
- [crates/milli/src/update/new/indexer/extract.rs](crates/milli/src/update/new/indexer/extract.rs)
- [crates/milli/src/update/new/indexer/mod.rs](crates/milli/src/update/new/indexer/mod.rs)
- [crates/milli/src/update/new/indexer/post_processing/mod.rs](crates/milli/src/update/new/indexer/post_processing/mod.rs)
- [crates/milli/src/update/new/indexer/word_delta.rs](crates/milli/src/update/new/indexer/word_delta.rs)
- [crates/milli/src/update/new/indexer/write.rs](crates/milli/src/update/new/indexer/write.rs)
- [crates/milli/src/update/new/merger.rs](crates/milli/src/update/new/merger.rs)
- [crates/milli/src/update/new/steps.rs](crates/milli/src/update/new/steps.rs)
- [crates/milli/src/update/new/word_fst_builder.rs](crates/milli/src/update/new/word_fst_builder.rs)
- [crates/milli/src/update/new/words_prefix_docids.rs](crates/milli/src/update/new/words_prefix_docids.rs)

</details>



## Purpose and Scope

This page describes the multi-threaded extraction system used during document indexing. The parallel extraction architecture processes documents concurrently across multiple worker threads, extracts various types of data (searchable words, facets, vectors, geo data), and coordinates writes to LMDB databases through a single writer thread using lock-free communication channels.

For information about the document processing pipeline that feeds into extraction, see [Document Processing Pipeline](#3.1). For post-extraction operations like facet building and prefix computation, see [Settings and Reindexing](#3.3).

## Architecture Overview

The extraction system follows a producer-consumer pattern with multiple extractor threads feeding data to a single writer thread. This design avoids LMDB write conflicts while maximizing CPU utilization during the compute-intensive extraction phase.

### Thread Model

```mermaid
graph TD
    subgraph "Main Thread"
        Orchestrator["index() function<br/>mod.rs:68-241"]
    end
    
    subgraph "Rayon Thread Pool"
        ExtractorThread["Extractor Thread<br/>extract_all()<br/>extract.rs:30-232"]
        Extractor1["Worker 1<br/>Documents"]
        Extractor2["Worker 2<br/>Facets"]
        Extractor3["Worker 3<br/>Words"]
        ExtractorN["Worker N<br/>Vectors"]
    end
    
    subgraph "Communication Layer"
        BBQueue1["BBQueue Buffer 1<br/>thread-local"]
        BBQueue2["BBQueue Buffer 2<br/>thread-local"]
        BBQueueN["BBQueue Buffer N<br/>thread-local"]
        FlumeChannel["Flume Channel<br/>for large entries"]
    end
    
    subgraph "Writer Thread"
        WriterLoop["Writer Loop<br/>write_to_db()<br/>write.rs:22-103"]
        LMDB["LMDB Databases<br/>word_docids<br/>facet_id_*_docids<br/>documents"]
    end
    
    Orchestrator --> ExtractorThread
    ExtractorThread --> Extractor1
    ExtractorThread --> Extractor2
    ExtractorThread --> Extractor3
    ExtractorThread --> ExtractorN
    
    Extractor1 --> BBQueue1
    Extractor2 --> BBQueue2
    ExtractorN --> BBQueueN
    Extractor1 -.->|large entries| FlumeChannel
    
    BBQueue1 --> WriterLoop
    BBQueue2 --> WriterLoop
    BBQueueN --> WriterLoop
    FlumeChannel --> WriterLoop
    
    WriterLoop --> LMDB
```

**Sources:** [crates/milli/src/update/new/indexer/mod.rs:68-241](), [crates/milli/src/update/new/indexer/extract.rs:34-47](), [crates/milli/src/update/new/indexer/write.rs:22-103]()

The main thread spawns two key threads:
1. **Extractor Thread**: Runs in the Rayon thread pool and coordinates parallel extraction across worker threads.
2. **Writer Thread**: Single thread that reads from channels and writes to LMDB.

## BBQueue Communication Layer

The system uses a two-tier communication architecture to handle both small and large data entries efficiently.

### BBQueue Buffers (Small Entries)

BBQueue (Bounded Buffer Queue) is a lock-free, wait-free SPSC (single-producer, single-consumer) queue. Each worker thread gets its own BBQueue buffer to eliminate contention.

```mermaid
graph LR
    subgraph "Per-Thread Architecture"
        Worker["Worker Thread"]
        FrameProducer["FrameProducer<br/>channel.rs:103"]
        BBBuffer["BBBuffer<br/>Lock-free FIFO<br/>~50-100MB per thread"]
        FrameConsumer["FrameConsumer<br/>channel.rs:125"]
        Writer["Writer Thread"]
    end
    
    Worker -->|"grant()"| FrameProducer
    FrameProducer -->|"write frame"| BBBuffer
    BBBuffer -->|"read()"| FrameConsumer
    FrameConsumer --> Writer
```

**Sources:** [crates/milli/src/update/new/channel.rs:54-95]()

Key implementation details:
- **Buffer creation**: `extractor_writer_bbqueue()` at [crates/milli/src/update/new/channel.rs:54-95]() creates one buffer per thread.
- **Capacity calculation**: Total memory divided by thread count at [crates/milli/src/update/new/indexer/mod.rs:91-92]().
- **Max frame size**: `capacity / 2 - MAX_FRAME_HEADER_SIZE` to avoid fragmentation at [crates/milli/src/update/new/channel.rs:66]().
- **Thread-local storage**: `ThreadLocal<FullySend<RefCell<FrameProducer>>>` at [crates/milli/src/update/new/channel.rs:103]() holds the producers.

### Flume Channel (Large Entries)

When entries exceed BBQueue capacity, they are serialized to temporary files, memory-mapped, and sent through a flume channel.

```mermaid
graph TD
    Extractor["Extractor"] -->|"size check"| Decision{"Entry size<br/>> max_grant?"}
    Decision -->|"small"| BBQueue["BBQueue Buffer"]
    Decision -->|"large"| TempFile["Temporary File<br/>memory-mapped"]
    TempFile --> Flume["Flume Channel<br/>bounded capacity"]
    Flume --> Writer["Writer Thread"]
    BBQueue --> Writer
```

**Sources:** [crates/milli/src/update/new/channel.rs:136-203]()

Large entry types defined in `ReceiverAction` enum:
- `LargeEntry`: Database key-value pairs [crates/milli/src/update/new/channel.rs:149-159]().
- `LargeVectors`: Bulk embedding data [crates/milli/src/update/new/channel.rs:164-171]().
- `LargeVector`: Single embedding update [crates/milli/src/update/new/channel.rs:180-195]().
- `LargeGeoJson`: Geospatial data [crates/milli/src/update/new/channel.rs:197-203]().

### Entry Headers

Each BBQueue frame begins with an `EntryHeader` indicating the operation type:

| Variant | Purpose |
|---------|---------|
| `DbOperation` | Standard database put/delete operations [crates/milli/src/update/new/channel.rs:266]() |
| `DeleteVector` | Remove vector embeddings [crates/milli/src/update/new/channel.rs:271]() |
| `SetVectors` | Bulk vector insertion [crates/milli/src/update/new/channel.rs:275]() |
| `SetVector` | Single vector update [crates/milli/src/update/new/channel.rs:279]() |
| `CelluliteItem` | GeoJSON addition [crates/milli/src/update/new/channel.rs:283]() |
| `CelluliteRemove` | GeoJSON deletion [crates/milli/src/update/new/channel.rs:286]() |

**Sources:** [crates/milli/src/update/new/channel.rs:264-386]()

## Extractor System

### Extractor Trait

All extractors implement the `Extractor` trait which defines the parallel processing contract:

```mermaid
graph TD
    Trait["Extractor&lt;'extractor&gt; trait<br/>document_changes.rs:19-29"]
    
    subgraph "Required Methods"
        InitData["init_data()<br/>Initialize per-thread data"]
        Process["process()<br/>Process document changes"]
    end
    
    subgraph "Associated Types"
        Data["Data: MostlySend<br/>Thread-local state"]
    end
    
    Trait --> InitData
    Trait --> Process
    Trait --> Data
    
    Process -->|"receives"| Changes["Iterator&lt;DocumentChange&gt;"]
    Process -->|"accesses"| Context["DocumentContext<br/>with Index, FieldsIdsMap,<br/>allocators"]
```

**Sources:** [crates/milli/src/update/new/indexer/document_changes.rs:19-29]()

The `Data` associated type holds thread-local state initialized via `init_data()` [crates/milli/src/update/new/indexer/document_changes.rs:21]().

### Extraction Orchestration

The `extract_all()` function coordinates all extraction phases:

```mermaid
graph TD
    Start["extract_all()<br/>extract.rs:34"] --> Phase1["Phase 1: Documents<br/>DocumentsExtractor"]
    Phase1 --> Merge1["Merge field distribution<br/>& document IDs"]
    Merge1 --> Phase2["Phase 2: Facets<br/>FacetedDocidsExtractor"]
    Phase2 --> Merge2["merge_and_send_facet_docids()"]
    Merge2 --> Phase3["Phase 3: Words<br/>WordDocidsExtractors"]
    Phase3 --> Merge3["merge_scan_and_send_docids()<br/>for each word database"]
    Merge3 --> Phase4["Phase 4: Proximity<br/>WordPairProximityDocidsExtractor"]
    Phase4 --> Merge4["merge_and_send_docids()<br/>word_pair_proximity_docids"]
    Merge4 --> Phase5["Phase 5: Vectors<br/>EmbeddingExtractor"]
    Phase5 --> Phase6["Phase 6: Geo<br/>GeoExtractor + GeoJsonExtractor"]
    Phase6 --> Complete["Extraction Complete<br/>finished_extraction.store(true)"]
```

**Sources:** [crates/milli/src/update/new/indexer/extract.rs:34-232]()

### Key Extractor Implementations

#### FacetedDocidsExtractor

Extracts facet values for filterable and sortable fields. It uses `BalancedCaches` to store intermediate results before merging.

**Key code:**
- Main extractor: [crates/milli/src/update/new/extract/faceted/extract_facets.rs:50-81]()
- Facet extraction logic: [crates/milli/src/update/new/extract/faceted/facet_document.rs]()
- Cache management: [crates/milli/src/update/new/extract/cache.rs:90-155]()

#### WordDocidsExtractors

Extracts searchable words with tokenization and position tracking. It manages multiple caches for different searchable databases (fid, position, exact, count).

**Key code:**
- Extractor initialization: [crates/milli/src/update/new/extract/searchable/extract_word_docids.rs:52-63]()
- Cache insertion: [crates/milli/src/update/new/extract/searchable/extract_word_docids.rs:66-115]()
- Tokenization logic: [crates/milli/src/update/new/extract/searchable/tokenize_document.rs]()

## Writer Thread

The writer thread consumes entries from channels and writes to LMDB.

### Write Loop Structure

```mermaid
graph TD
    Start["write_to_db()<br/>write.rs:22"] --> Wait["recv_action()<br/>100ms timeout"]
    Wait --> Check{"Action type?"}
    Check -->|"WakeUp"| ReadFrames["write_from_bbqueue()<br/>read all available frames"]
    Check -->|"LargeEntry"| WriteLarge["Write large entry<br/>directly to LMDB"]
    Check -->|"LargeVectors"| WriteVectors["Write vector embeddings"]
    Check -->|"LargeVector"| WriteVector["Write single vector"]
    Check -->|"LargeGeoJson"| WriteGeo["Write GeoJSON"]
    Check -->|"Disconnected"| Done["Return congestion stats"]
    
    ReadFrames --> ProcessFrame["Process frame header"]
    
    ProcessFrame --> FrameType{"Frame type?"}
    FrameType -->|"DbOperation"| DBWrite["database.put()<br/>or database.delete()"]
    FrameType -->|"DeleteVector"| VecDel["writer.del_items()"]
    FrameType -->|"SetVectors"| VecSet["writer.add_items()"]
    FrameType -->|"SetVector"| VecSetOne["writer.add_item_in_store()"]
```

**Sources:** [crates/milli/src/update/new/indexer/write.rs:22-103](), [crates/milli/src/update/new/indexer/write.rs:191-290]()

## Memory Management

### Thread-Local Arenas

Each worker thread has access to thread-local `Bump` allocators to avoid global heap contention.

- **`doc_allocs`**: Reset after each document chunk, used for parsing [crates/milli/src/update/new/indexer/mod.rs:103]().
- **`extractor_allocs`**: Persist throughout extraction to hold accumulated data [crates/milli/src/update/new/indexer/mod.rs:102]().

### BBQueue Memory Budget

The total BBQueue memory is calculated based on the number of threads and available memory settings.

**Sources:** [crates/milli/src/update/new/indexer/mod.rs:91-92](), [crates/milli/src/update/new/channel.rs:59-66]()

## Congestion Monitoring

The system tracks channel congestion to detect backpressure.

```mermaid
graph LR
    Extractor["Extractor"] -->|"send attempt"| BBQueue["BBQueue"]
    BBQueue -->|"success"| Inc1["attempts++"]
    BBQueue -->|"full, retry"| Inc2["attempts++<br/>blocking_attempts++"]
    Inc1 --> Ratio["Congestion Ratio<br/>blocking / attempts"]
    Inc2 --> Ratio
    Ratio --> Stats["ChannelCongestion<br/>write.rs:106-118"]
```

**Sources:** [crates/milli/src/update/new/indexer/write.rs:106-118]()

## Post-Processing

After extraction and merging, the system performs post-processing tasks like building the Word FST and computing prefix databases.

```mermaid
graph TD
    Post["post_process()<br/>post_processing/mod.rs:37"] --> FacetLevel["compute_facet_level_database()"]
    Post --> WordFST["compute_word_fst()"]
    Post --> Prefix["compute_prefix_database()"]
    Prefix --> PrefixDocids["compute_word_prefix_docids()"]
```

**Sources:** [crates/milli/src/update/new/indexer/post_processing/mod.rs:37-61](), [crates/milli/src/update/new/words_prefix_docids.rs:16-37]()

---

**Complete system sources:** [crates/milli/src/update/new/indexer/mod.rs](), [crates/milli/src/update/new/channel.rs](), [crates/milli/src/update/new/indexer/extract.rs](), [crates/milli/src/update/new/indexer/write.rs](), [crates/milli/src/update/new/indexer/post_processing/mod.rs]()

---

# Page: Settings and Reindexing

# Settings and Reindexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/meilisearch-types/src/settings.rs](crates/meilisearch-types/src/settings.rs)
- [crates/meilisearch/src/routes/indexes/fields.rs](crates/meilisearch/src/routes/indexes/fields.rs)
- [crates/meilisearch/tests/settings/prefix_search_settings.rs](crates/meilisearch/tests/settings/prefix_search_settings.rs)
- [crates/meilisearch/tests/snapshot/mod.rs](crates/meilisearch/tests/snapshot/mod.rs)
- [crates/milli/src/attribute_patterns.rs](crates/milli/src/attribute_patterns.rs)
- [crates/milli/src/fields_ids_map/metadata.rs](crates/milli/src/fields_ids_map/metadata.rs)
- [crates/milli/src/filterable_attributes_rules.rs](crates/milli/src/filterable_attributes_rules.rs)
- [crates/milli/src/index.rs](crates/milli/src/index.rs)
- [crates/milli/src/prompt/fields.rs](crates/milli/src/prompt/fields.rs)
- [crates/milli/src/search/new/matches/best_match_interval.rs](crates/milli/src/search/new/matches/best_match_interval.rs)
- [crates/milli/src/search/new/vector_sort.rs](crates/milli/src/search/new/vector_sort.rs)
- [crates/milli/src/search/similar.rs](crates/milli/src/search/similar.rs)
- [crates/milli/src/update/chat.rs](crates/milli/src/update/chat.rs)
- [crates/milli/src/update/del_add.rs](crates/milli/src/update/del_add.rs)
- [crates/milli/src/update/facet/incremental.rs](crates/milli/src/update/facet/incremental.rs)
- [crates/milli/src/update/facet/mod.rs](crates/milli/src/update/facet/mod.rs)
- [crates/milli/src/update/facet/new_incremental.rs](crates/milli/src/update/facet/new_incremental.rs)
- [crates/milli/src/update/index_documents/enrich.rs](crates/milli/src/update/index_documents/enrich.rs)
- [crates/milli/src/update/index_documents/extract/extract_docid_word_positions.rs](crates/milli/src/update/index_documents/extract/extract_docid_word_positions.rs)
- [crates/milli/src/update/index_documents/extract/extract_facet_string_docids.rs](crates/milli/src/update/index_documents/extract/extract_facet_string_docids.rs)
- [crates/milli/src/update/index_documents/extract/extract_fid_docid_facet_values.rs](crates/milli/src/update/index_documents/extract/extract_fid_docid_facet_values.rs)
- [crates/milli/src/update/index_documents/helpers/mod.rs](crates/milli/src/update/index_documents/helpers/mod.rs)
- [crates/milli/src/update/index_documents/mod.rs](crates/milli/src/update/index_documents/mod.rs)
- [crates/milli/src/update/index_documents/transform.rs](crates/milli/src/update/index_documents/transform.rs)
- [crates/milli/src/update/index_documents/typed_chunk.rs](crates/milli/src/update/index_documents/typed_chunk.rs)
- [crates/milli/src/update/new/indexer/post_processing/facet_bulk.rs](crates/milli/src/update/new/indexer/post_processing/facet_bulk.rs)
- [crates/milli/src/update/settings.rs](crates/milli/src/update/settings.rs)
- [crates/milli/src/update/upgrade/v1_32.rs](crates/milli/src/update/upgrade/v1_32.rs)
- [crates/milli/src/vector/distribution.rs](crates/milli/src/vector/distribution.rs)
- [crates/milli/src/vector/settings.rs](crates/milli/src/vector/settings.rs)

</details>



## Purpose and Scope

This document explains how Meilisearch manages per-index settings and determines when to reindex documents in response to configuration changes. Settings control search behavior including searchable attributes, ranking rules, typo tolerance, embedders, and filtering capabilities. When settings are modified, the system must intelligently determine which parts of the index need to be rebuilt.

For information about task scheduling and execution, see [Task Queue and Batching](#5.1). For details on the document indexing pipeline itself, see [Document Processing Pipeline](#3.1) and [Parallel Extraction Architecture](#3.2).

---

## The Setting Type

Meilisearch uses a tri-state `Setting<T>` enum to represent setting values that can be explicitly set, reset to default, or left unchanged during partial updates.

```mermaid
graph LR
    Setting["Setting&lt;T&gt;<br/>enum"]
    Set["Set(T)<br/>Explicit value"]
    Reset["Reset<br/>Return to default"]
    NotSet["NotSet<br/>No change"]
    
    Setting --> Set
    Setting --> Reset
    Setting --> NotSet
    
    API["PATCH /settings<br/>{field: value}"] --> Set
    API2["PATCH /settings<br/>{field: null}"] --> Reset
    API3["PATCH /settings<br/>{other: value}"] --> NotSet
```

**Setting State Machine**

The `Setting<T>` enum provides three variants:

- **`Set(T)`**: Contains an explicit value to be applied.
- **`Reset`**: Signals that the setting should return to its default value.
- **`NotSet`**: Indicates no change should be made (used for partial updates).

Key methods on `Setting<T>`:

| Method | Purpose |
|--------|---------|
| `set()` | Extracts the value if `Set`, returns `None` otherwise |
| `is_not_set()` | Returns `true` if variant is `NotSet` |
| `is_reset()` | Returns `true` if variant is `Reset` |
| `apply(&mut self, new: Self)` | Applies a new setting, returns `true` if changed |

When deserializing from JSON, `null` values become `Reset`, actual values become `Set`, and missing fields remain `NotSet`.

Sources:
- [crates/milli/src/update/settings.rs:54-139]()
- [crates/milli/src/update/settings.rs:141-165]()

---

## Settings Structure and Configuration

The `Settings` struct contains all configurable index-level parameters. It exists in different type states throughout the application, from the HTTP API representation to the internal `milli` implementation.

```mermaid
graph TB
    subgraph "Settings&lt;Unchecked&gt;"
        U_API["HTTP API<br/>PATCH /indexes/{uid}/settings"]
        U_Fields["displayed_attributes: Setting&lt;Vec&lt;String&gt;&gt;<br/>searchable_attributes: Setting&lt;Vec&lt;String&gt;&gt;<br/>filterable_attributes: Setting&lt;Vec&lt;FilterableAttributesRule&gt;&gt;<br/>sortable_attributes: Setting&lt;HashSet&lt;String&gt;&gt;<br/>ranking_rules: Setting&lt;Vec&lt;Criterion&gt;&gt;<br/>stop_words: Setting&lt;BTreeSet&lt;String&gt;&gt;<br/>synonyms: Setting&lt;BTreeMap&lt;String, Vec&lt;String&gt;&gt;&gt;<br/>distinct_attribute: Setting&lt;String&gt;<br/>typo_tolerance: Setting&lt;TypoSettings&gt;<br/>embedder_settings: Setting&lt;BTreeMap&lt;String, Setting&lt;EmbeddingSettings&gt;&gt;&gt;<br/>...and more"]
    end
    
    subgraph "Settings&lt;Checked&gt;"
        C_Fields["Validated settings<br/>Wildcards resolved<br/>Ready for application"]
    end
    
    U_API --> U_Fields
    U_Fields -->|".check()"| C_Fields
    C_Fields -->|"Settings::execute()"| Application["Apply to Index"]
```

**Settings Type States**

### Available Settings

The complete list of configurable settings defined in the `milli` core includes:

| Setting | Type | Purpose |
|---------|------|---------|
| `displayed_fields` | `Vec<String>` | Fields returned in search results |
| `searchable_fields` | `Vec<String>` | Fields searched for query matches |
| `filterable_fields` | `Vec<FilterableAttributesRule>` | Fields available for filtering |
| `sortable_fields` | `HashSet<String>` | Fields available for sorting |
| `criteria` | `Vec<Criterion>` | Rules determining result order |
| `stop_words` | `BTreeSet<String>` | Words ignored during search |
| `synonyms` | `BTreeMap<String, Vec<String>>` | Synonym mappings |
| `distinct_field` | `String` | Field for deduplication |
| `authorize_typos` | `bool` | Master switch for typo tolerance |
| `min_word_len_one_typo` | `u8` | Word length for 1 typo |
| `min_word_len_two_typos` | `u8` | Word length for 2 typos |
| `exact_words` | `BTreeSet<String>` | Words requiring exact match |
| `exact_attributes` | `HashSet<String>` | Attributes where typos are disabled |
| `proximity_precision` | `ProximityPrecision` | Word proximity calculation mode |
| `embedder_settings` | `BTreeMap<String, EmbeddingSettings>` | Vector embedding configuration |
| `chat` | `ChatSettings` | AI chat configuration |

Sources:
- [crates/milli/src/update/settings.rs:167-203]()
- [crates/meilisearch-types/src/settings.rs:49-160]()

---

## Settings Update Flow

When settings are updated via the API, the system follows a multi-stage process from HTTP request to index modification.

```mermaid
sequenceDiagram
    participant Client
    participant API["HTTP API<br/>meilisearch/src/routes/indexes/settings.rs"]
    participant Scheduler["IndexScheduler"]
    participant Task["SettingsUpdate Task"]
    participant Settings["Settings struct<br/>milli/src/update/settings.rs"]
    participant Index["Index<br/>LMDB databases"]
    
    Client->>API: PATCH /indexes/{uid}/settings
    API->>Scheduler: register(KindWithContent::SettingsUpdate)
    Scheduler-->>API: Return task summary
    API-->>Client: HTTP 202 Accepted
    
    Note over Scheduler,Task: Asynchronous execution
    
    Scheduler->>Task: Process batch
    Task->>Settings: Settings::new(wtxn, index, config)
    Task->>Settings: Apply setting variants
    Task->>Settings: execute(progress_callback)
    
    Settings->>Settings: update_displayed()
    Settings->>Settings: update_searchable()
    Settings->>Settings: update_filterable()
    
    alt Reindexing Required
        Settings->>Settings: reindex(settings_diff)
        Settings->>Index: Clear affected databases
        Settings->>Index: Re-extract documents
    end
    
    Settings->>Index: Commit transaction
    Task-->>Scheduler: Task succeeded
```

**Settings Update Sequence**

### Task Execution

When the `IndexScheduler` processes the task, it calls into the `milli` `Settings` struct:

1. **Initialization**: `Settings::new(wtxn, index, indexer_config)` creates a settings updater [crates/milli/src/update/settings.rs:205-210]().
2. **Setting Application**: Individual `set_*` or `reset_*` methods are called for each changed setting.
3. **Execution**: `Settings::execute()` applies all changes and determines if reindexing is needed [crates/milli/src/update/settings.rs:199-203]().

---

## Determining Reindexing Requirements

Not all setting changes require reindexing. The system uses an internal comparison to determine which parts of the index need to be rebuilt.

```mermaid
graph TB
    OldSettings["Old Settings"]
    NewSettings["New Settings"]
    
    OldSettings --> Diff["Settings Diff"]
    NewSettings --> Diff
    
    Diff --> NoReindex["No Reindex Required<br/>- displayed_fields<br/>- distinct_field<br/>- criteria<br/>- search_cutoff"]
    
    Diff --> PartialReindex["Selective Reindex<br/>- stop_words<br/>- synonyms<br/>- exact_words<br/>- exact_attributes"]
    
    Diff --> FullReindex["Full Reindex<br/>- searchable_fields<br/>- filterable_fields<br/>- sortable_fields<br/>- proximity_precision<br/>- embedder_settings"]
    
    NoReindex --> UpdateDB["Update DB metadata only"]
    FullReindex --> ReindexAll["Clear & reindex everything"]
```

**Reindexing Decision Tree**

### Settings Classification

| Category | Settings | Reindexing Required |
|----------|----------|---------------------|
| **Metadata Only** | `displayed_fields`, `distinct_field`, `criteria`, `pagination_max_total_hits`, `search_cutoff` | No |
| **Tokenization Changes** | `stop_words`, `synonyms`, `non_separator_tokens`, `separator_tokens`, `dictionary` | Yes - affects word extraction |
| **Searchable Changes** | `searchable_fields` | Yes - changes which fields are indexed |
| **Filterable/Sortable** | `filterable_fields`, `sortable_fields` | Yes - rebuilds facet databases |
| **Typo Settings** | `authorize_typos`, `min_word_len_one_typo`, `min_word_len_two_typos`, `exact_words`, `exact_attributes` | Yes - affects word/exact_word split |
| **Embeddings** | `embedder_settings` | Yes - regenerates vectors |

Sources:
- [crates/milli/src/update/settings.rs:491-537]()
- [crates/milli/src/update/settings.rs:1357-1363]()

---

## Individual Setting Updates

Each setting has a dedicated update method that modifies the index state. These methods return a boolean indicating whether changes were made.

### Examples of Update Methods

**Searchable Attributes** (`update_user_defined_searchable_attributes`):
- Updates `USER_DEFINED_SEARCHABLE_FIELDS_KEY` [crates/milli/src/index.rs:66]().
- Triggers reindexing if changed, as it determines which fields are processed during word extraction.

**Filterable Attributes** (`update_filterable`):
- Updates `FILTERABLE_FIELDS_KEY` [crates/milli/src/index.rs:56]().
- Rebuilds facet databases during reindexing.

**Stop Words** (`update_stop_words`):
- Normalizes words and converts them to an FST (Finite State Transducer).
- Updates `STOP_WORDS_KEY` [crates/milli/src/index.rs:67]().

**Embedder Settings** (`update_embedder_settings`):
- Validates configuration (e.g., `url` for REST [crates/milli/src/vector/settings.rs:144](), `dimensions` for user-provided [crates/milli/src/vector/settings.rs:104]()).
- Determines if embeddings need regeneration (`ReindexAction`).

**Chat Settings** (`update_chat`):
- Validates `document_template_max_bytes` [crates/milli/src/update/settings.rs:24]().
- Updates `CHAT` database key [crates/milli/src/index.rs:92]().

Sources:
- [crates/milli/src/update/settings.rs:212-489]()
- [crates/milli/src/index.rs:49-94]()

---

## The Reindexing Process

When settings changes require reindexing, the system uses the `reindex` function to rebuild affected index components while preserving documents.

```mermaid
graph TB
    Execute["Settings::execute()"]
    NeedReindex{"Reindexing<br/>needed?"}
    
    Execute --> NeedReindex
    
    NeedReindex -->|No| Done["Commit transaction"]
    NeedReindex -->|Yes| PrepareReindex["prepare_for_documents_reindexing()"]
    
    PrepareReindex --> ClearDBs["Clear affected databases:<br/>- word_docids<br/>- exact_word_docids<br/>- facet databases<br/>- vector stores"]
    
    ClearDBs --> ExtractAgain["IndexDocuments::execute()"]
    
    ExtractAgain --> ParallelExtract["Parallel extraction threads"]
    ParallelExtract --> WordExtract["Extract words"]
    ParallelExtract --> FacetExtract["Extract facets"]
    ParallelExtract --> VectorExtract["Generate embeddings"]
    
    WordExtract --> WriteDB["Write to databases"]
    WriteDB --> Done
```

**Reindexing Flow Diagram**

### Reindex Orchestration

The `reindex` method at [crates/milli/src/update/settings.rs:491-537]() orchestrates the process:

1. **Early Exit**: If the index is empty, no reindexing is performed [crates/milli/src/update/settings.rs:493-494]().
2. **Database Clearing**: Affected databases like `word_docids` [crates/milli/src/index.rs:140]() or `facet_id_f64_docids` [crates/milli/src/index.rs:111]() are cleared based on the settings diff.
3. **Extraction**: `IndexDocuments` is used to re-process all documents through the extraction pipeline [crates/milli/src/update/index_documents/mod.rs:199-205]().
4. **Fid Cleanup**: In certain upgrades (like v1.32), a specific `CleanupFidBasedDatabases` step removes old field-ID based databases for non-searchable fields [crates/milli/src/update/upgrade/v1_32.rs:21-46]().

Sources:
- [crates/milli/src/update/settings.rs:491-537]()
- [crates/milli/src/update/index_documents/mod.rs:199-205]()
- [crates/milli/src/update/upgrade/v1_32.rs:21-46]()

---

## Settings and the Extraction Pipeline

During document indexing, the extraction pipeline consults the `Metadata` of each field to determine processing logic.

```mermaid
graph LR
    Doc["Document"]
    Check["Metadata Check"]
    
    Doc --> Check
    
    Check --> Searchable{"searchable?"}
    Check --> Filterable{"filterable?"}
    Check --> Exact{"exact?"}
    
    Searchable -->|Yes| ExtractWords["word_docids"]
    Filterable -->|Yes| ExtractFacets["facet_id_*_docids"]
    Exact -->|Yes| ExactWords["exact_word_docids"]
```

**Metadata Consultation During Extraction**

### Metadata and Field Mapping

The `FieldIdMapWithMetadata` maintains the mapping between field names, internal IDs, and their settings-derived metadata [crates/milli/src/fields_ids_map/metadata.rs:62-66]().

Key metadata properties [crates/milli/src/fields_ids_map/metadata.rs:21-44]():
- **`searchable`**: Pattern match status and weight.
- **`exact`**: Whether the field is part of `exact_attributes`.
- **`filterable_attributes_rule_id`**: Reference to the filtering rule for the field.
- **`localized_attributes_rule_id`**: Reference to language-specific rules.

This tight integration means settings changes require reindexing because the extraction logic produces different outputs (e.g., routing a word to `word_docids` vs `exact_word_docids`) based on the active metadata.

Sources:
- [crates/milli/src/fields_ids_map/metadata.rs:21-44]()
- [crates/milli/src/fields_ids_map/metadata.rs:62-66]()
- [crates/milli/src/attribute_patterns.rs:132-143]() (match_field_legacy)

---

## Performance Considerations

Reindexing is an expensive operation. The system optimizes by:
- **Metadata-only updates**: Avoiding reindexing for changes to `displayed_fields` or `criteria` [crates/milli/src/update/settings.rs:539-552]().
- **Parallelism**: Using `rayon` and `ThreadPool` for large-scale deletions or extractions [crates/milli/src/update/upgrade/v1_32.rs:87-88]().
- **Selective Extraction**: Only regenerating embeddings if the `EmbedderAction` indicates it is necessary [crates/milli/src/vector/settings.rs:34-39]().

Sources:
- [crates/milli/src/update/settings.rs:539-552]()
- [crates/milli/src/update/upgrade/v1_32.rs:87-88]()
- [crates/milli/src/vector/settings.rs:34-39]()

---

# Page: Search System

# Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/meilisearch/src/documents_retrieval/mod.rs](crates/meilisearch/src/documents_retrieval/mod.rs)
- [crates/meilisearch/src/personalization/mod.rs](crates/meilisearch/src/personalization/mod.rs)
- [crates/meilisearch/src/routes/indexes/facet_search.rs](crates/meilisearch/src/routes/indexes/facet_search.rs)
- [crates/meilisearch/src/routes/indexes/search.rs](crates/meilisearch/src/routes/indexes/search.rs)
- [crates/meilisearch/src/routes/multi_search.rs](crates/meilisearch/src/routes/multi_search.rs)
- [crates/meilisearch/src/search/federated/perform.rs](crates/meilisearch/src/search/federated/perform.rs)
- [crates/meilisearch/src/search/federated/types.rs](crates/meilisearch/src/search/federated/types.rs)
- [crates/meilisearch/src/search/mod.rs](crates/meilisearch/src/search/mod.rs)
- [crates/milli/src/dynamic_search_rules.rs](crates/milli/src/dynamic_search_rules.rs)
- [crates/milli/src/lib.rs](crates/milli/src/lib.rs)
- [crates/milli/src/search/facet/search.rs](crates/milli/src/search/facet/search.rs)
- [crates/milli/src/search/hybrid.rs](crates/milli/src/search/hybrid.rs)
- [crates/milli/src/search/mod.rs](crates/milli/src/search/mod.rs)
- [crates/milli/src/search/new/matches/mod_test.rs](crates/milli/src/search/new/matches/mod_test.rs)
- [crates/milli/src/update/index_documents/mod_test.rs](crates/milli/src/update/index_documents/mod_test.rs)

</details>



## Purpose and Scope

The Search System implements Meilisearch's core search functionality, handling query processing, execution, ranking, and result formatting. This system supports multiple search modalities including keyword search, semantic (vector) search, and hybrid search that combines both approaches. It also includes federated search capabilities for querying multiple indexes simultaneously, personalization features for reranking results, and specialized search endpoints for facets and similar documents.

For information about the indexing pipeline that prepares documents for search, see [Indexing System](#3). For details about vector embeddings generation and storage, see [Vector Search](#4.3).

## Search Query Structure

The search system uses `SearchQuery` as its primary data structure for representing search requests. This structure contains all parameters that control search behavior.

### Core Query Parameters

**`SearchQuery` Structure:**

```mermaid
graph TB
    SearchQuery["SearchQuery struct<br/>[crates/meilisearch/src/search/mod.rs:89-217]"]
    
    subgraph "Query Input"
        Q["q: Option&lt;String&gt;<br/>Text query"]
        Vector["vector: Option&lt;Vec&lt;f32&gt;&gt;<br/>Vector for semantic search"]
        Media["media: Option&lt;Value&gt;<br/>Multimodal content"]
        Hybrid["hybrid: Option&lt;HybridQuery&gt;<br/>Hybrid configuration"]
    end
    
    subgraph "Pagination"
        Offset["offset: usize<br/>Documents to skip"]
        Limit["limit: usize<br/>Max documents"]
        Page["page/hits_per_page<br/>Page-based pagination"]
    end
    
    subgraph "Filtering & Sorting"
        Filter["filter: Option&lt;Value&gt;<br/>Filter expression"]
        Sort["sort: Option&lt;Vec&lt;String&gt;&gt;<br/>Sort criteria"]
        Distinct["distinct: Option&lt;String&gt;<br/>Deduplication field"]
    end
    
    subgraph "Result Formatting"
        AttrsRetrieve["attributes_to_retrieve<br/>Fields to return"]
        AttrsCrop["attributes_to_crop<br/>Fields to truncate"]
        AttrsHighlight["attributes_to_highlight<br/>Fields to highlight"]
        ShowScore["show_ranking_score<br/>Include scores"]
    end
    
    subgraph "Advanced Features"
        MatchStrategy["matching_strategy<br/>Term matching mode"]
        AttrsSearchOn["attributes_to_search_on<br/>Restrict search fields"]
        RankThreshold["ranking_score_threshold<br/>Minimum score filter"]
        Locales["locales<br/>Language-specific processing"]
        Personalize["personalize<br/>Personalization context"]
        UseNetwork["use_network<br/>Network-wide search"]
    end
    
    SearchQuery --> Q
    SearchQuery --> Vector
    SearchQuery --> Media
    SearchQuery --> Hybrid
    SearchQuery --> Offset
    SearchQuery --> Limit
    SearchQuery --> Page
    SearchQuery --> Filter
    SearchQuery --> Sort
    SearchQuery --> Distinct
    SearchQuery --> AttrsRetrieve
    SearchQuery --> AttrsCrop
    SearchQuery --> AttrsHighlight
    SearchQuery --> ShowScore
    SearchQuery --> MatchStrategy
    SearchQuery --> AttrsSearchOn
    SearchQuery --> RankThreshold
    SearchQuery --> Locales
    SearchQuery --> Personalize
    SearchQuery --> UseNetwork
```

**Sources:** [crates/meilisearch/src/search/mod.rs:89-217]()

### Hybrid Query Configuration

The `HybridQuery` structure configures the balance between keyword and semantic search:

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `semantic_ratio` | `SemanticRatio` (f32) | Weight for semantic vs keyword (0.0-1.0) | 0.5 |
| `embedder` | `String` | Name of embedder to use | Required |

**Sources:** [crates/meilisearch/src/search/mod.rs:456-468]()

## Search Execution Paths

The search system determines the execution path based on query parameters, choosing between keyword-only, semantic-only, or hybrid search.

### SearchKind Determination

**Search Mode Selection Flow:**

```mermaid
graph TD
    Start["search() entry point<br/>[crates/meilisearch/src/routes/indexes/search.rs:475-523]"]
    CheckVector{"query.vector<br/>present?"}
    CheckQ{"query.q<br/>present?"}
    CheckHybrid{"query.hybrid<br/>present?"}
    
    KeywordPath["SearchKind::KeywordOnly<br/>prepare_search()<br/>[crates/meilisearch/src/search/mod.rs:1495-1674]"]
    SemanticPath["SearchKind::SemanticOnly<br/>SearchKind::semantic()"]
    HybridPath["SearchKind::Hybrid<br/>SearchKind::hybrid()"]
    
    GetEmbedder["SearchKind::embedder()<br/>Retrieve embedder from index<br/>[crates/meilisearch/src/search/mod.rs:515-553]"]
    
    Execute["perform_search()<br/>[crates/meilisearch/src/search/mod.rs:1677-1823]"]
    
    Start --> CheckHybrid
    CheckHybrid -->|Yes| GetEmbedder
    CheckHybrid -->|No| CheckVector
    CheckVector -->|Yes| GetEmbedder
    CheckVector -->|No| CheckQ
    CheckQ -->|Yes| KeywordPath
    CheckQ -->|No| KeywordPath
    
    GetEmbedder --> CheckQ
    CheckQ -->|Yes & Hybrid| HybridPath
    CheckQ -->|No & Vector| SemanticPath
    
    KeywordPath --> Execute
    SemanticPath --> Execute
    HybridPath --> Execute
```

**Sources:** [crates/meilisearch/src/routes/indexes/search.rs:475-523](), [crates/meilisearch/src/search/mod.rs:471-554]()

### Search Execution in Milli

The `perform_search()` function delegates to the milli crate for actual search execution. For details, see [Search Query Processing](#4.1).

```mermaid
graph TB
    PerformSearch["perform_search()<br/>[crates/meilisearch/src/search/mod.rs:1677-1823]"]
    
    subgraph "Search Preparation"
        ParseFilter["Parse filter expression<br/>Filter::from_json()"]
        ParseSort["Parse sort parameters<br/>AscDesc::from_str()"]
        BuildSearch["Build milli::Search<br/>with query parameters"]
    end
    
    subgraph "Milli Execution"
        MilliSearch["milli::Search::execute()<br/>Returns documents + scores"]
        ApplyRanking["Apply ranking rules<br/>words, typo, proximity, etc."]
        ComputeScores["Compute ranking scores<br/>ScoreDetails for each hit"]
    end
    
    subgraph "Result Processing"
        MakeHits["HitMaker::make_hits()<br/>Format documents<br/>[crates/meilisearch/src/search/mod.rs:1150-1287]"]
        ApplyHighlight["Apply highlighting<br/>MatcherBuilder"]
        ApplyCrop["Apply cropping<br/>FormatOptions"]
        BuildResponse["Build SearchResult<br/>with hits, stats, metadata"]
    end
    
    PerformSearch --> ParseFilter
    ParseFilter --> ParseSort
    ParseSort --> BuildSearch
    BuildSearch --> MilliSearch
    MilliSearch --> ApplyRanking
    ApplyRanking --> ComputeScores
    ComputeScores --> MakeHits
    MakeHits --> ApplyHighlight
    ApplyHighlight --> ApplyCrop
    ApplyCrop --> BuildResponse
```

**Sources:** [crates/meilisearch/src/search/mod.rs:1677-1823](), [crates/meilisearch/src/search/mod.rs:1150-1287]()

### Keyword Search Path

Keyword search uses inverted indexes built during document ingestion. For details, see [Search Query Processing](#4.1).

| Database | Purpose |
|----------|---------|
| `word_docids` | Maps terms to document IDs |
| `word_pair_proximity_docids` | Maps term pairs to documents (proximity ranking) |
| `word_prefix_docids` | Maps term prefixes to documents (prefix search) |
| `exact_word_docids` | Maps exact terms to documents (exactness ranking) |

**Sources:** [crates/meilisearch/src/search/mod.rs:1495-1674]()

### Semantic Search Path

Semantic search uses vector similarity to find relevant documents. For details, see [Vector Search](#4.3).

```mermaid
graph LR
    Query["Query vector<br/>or q + embedder"]
    Embed["Generate embedding<br/>RuntimeEmbedders"]
    VectorStore["VectorStore::nns_by_vector()<br/>Arroy or Hannoy backend<br/>[crates/milli/src/vector/store.rs:300-309]"]
    Results["Document IDs + distances"]
    
    Query --> Embed
    Embed --> VectorStore
    VectorStore --> Results
```

**Sources:** [crates/meilisearch/src/search/mod.rs:484-494](), [crates/milli/src/vector/store.rs:300-309]()

### Hybrid Search Path

Hybrid search combines keyword and semantic approaches. For details, see [Search Query Processing](#4.1).

1. Execute keyword search to get keyword candidates and scores
2. Execute semantic search to get vector candidates and scores
3. Merge results using weighted fusion based on `semantic_ratio`
4. Apply final ranking rules to merged results

The `semantic_ratio` parameter controls the balance:
- `0.0` = Pure keyword search
- `1.0` = Pure semantic search
- `0.5` = Equal weighting (default)

**Sources:** [crates/meilisearch/src/search/mod.rs:496-513](), [crates/milli/src/search/hybrid.rs:102-181]()

## Ranking and Scoring

Meilisearch applies a configurable sequence of ranking rules to determine document order. For details, see [Search Query Processing](#4.1).

### Ranking Rules

Default ranking rules (in order):
1. **words** - Matches on more query terms rank higher
2. **typo** - Fewer typos rank higher
3. **proximity** - Closer term proximity ranks higher
4. **attribute** - Matches in earlier attributes rank higher
5. **sort** - Sort by attribute values (if specified)
6. **exactness** - Exact matches rank higher

### Score Calculation

**Ranking Score Computation:**

```mermaid
graph TB
    Documents["Candidate documents<br/>from search execution"]
    
    subgraph "Score Components"
        WordsScore["Words rule score<br/>Term match count"]
        TypoScore["Typo rule score<br/>Edit distance"]
        ProximityScore["Proximity score<br/>Term distances"]
        AttributeScore["Attribute score<br/>Field position"]
        ExactnessScore["Exactness score<br/>Exact vs prefix"]
    end
    
    subgraph "Score Details"
        GlobalScore["ScoreDetails::global_score()<br/>Single 0.0-1.0 value<br/>[crates/milli/src/score_details.rs]"]
        DetailedScore["ScoreDetails per rule<br/>Breakdown by rule"]
    end
    
    subgraph "Threshold Filtering"
        Threshold["ranking_score_threshold<br/>Filter low-scoring docs"]
        FilteredDocs["Documents above threshold"]
    end
    
    Documents --> WordsScore
    Documents --> TypoScore
    Documents --> ProximityScore
    Documents --> AttributeScore
    Documents --> ExactnessScore
    
    WordsScore --> GlobalScore
    TypoScore --> GlobalScore
    ProximityScore --> GlobalScore
    AttributeScore --> GlobalScore
    ExactnessScore --> GlobalScore
    
    WordsScore --> DetailedScore
    TypoScore --> DetailedScore
    ProximityScore --> DetailedScore
    AttributeScore --> DetailedScore
    ExactnessScore --> DetailedScore
    
    GlobalScore --> Threshold
    Threshold --> FilteredDocs
```

When `show_ranking_score` is enabled, each hit includes a `_rankingScore` field (0.0-1.0). When `show_ranking_score_details` is enabled, a `_rankingScoreDetails` object breaks down the contribution of each ranking rule.

**Sources:** [crates/meilisearch/src/search/mod.rs:1677-1823](), [crates/milli/src/score_details.rs:7-31]()

## Result Formatting

The `HitMaker` component transforms raw documents into formatted search results.

### HitMaker Operations

**Result Formatting Pipeline:**

```mermaid
graph TD
    RawDocs["Raw documents<br/>from milli::Index"]
    
    HitMaker["HitMaker::new()<br/>[crates/meilisearch/src/search/mod.rs:989-1042]"]
    
    subgraph "Document Formatting"
        RetrieveAttrs["Filter by<br/>attributes_to_retrieve"]
        Highlight["Highlight matching terms<br/>MatcherBuilder<br/>highlight_pre_tag/post_tag"]
        Crop["Crop long attributes<br/>FormatOptions<br/>crop_length/crop_marker"]
    end
    
    subgraph "Metadata Addition"
        AddScore["Add _rankingScore<br/>if show_ranking_score"]
        AddScoreDetails["Add _rankingScoreDetails<br/>if show_ranking_score_details"]
        AddMatches["Add _matchesPosition<br/>if show_matches_position"]
        AddVectors["Add _vectors<br/>if retrieve_vectors"]
    end
    
    FormattedHits["SearchHit structs<br/>Ready for response"]
    
    RawDocs --> HitMaker
    HitMaker --> RetrieveAttrs
    RetrieveAttrs --> Highlight
    Highlight --> Crop
    Crop --> AddScore
    AddScore --> AddScoreDetails
    AddScoreDetails --> AddMatches
    AddMatches --> AddVectors
    AddVectors --> FormattedHits
```

**Sources:** [crates/meilisearch/src/search/mod.rs:989-1042](), [crates/meilisearch/src/search/mod.rs:1150-1287]()

### Highlighting and Cropping

| Feature | Configuration | Purpose |
|---------|---------------|---------|
| Highlighting | `attributes_to_highlight`, `highlight_pre_tag`, `highlight_post_tag` | Wraps matching terms in custom tags (default: `<em>`) |
| Cropping | `attributes_to_crop`, `crop_length`, `crop_marker` | Truncates long attributes around matches (default: 10 words, `…` marker) |
| Matches Position | `show_matches_position` | Returns character offsets of matching terms |

**Sources:** [crates/meilisearch/src/search/mod.rs:1150-1287]()

## Personalization (Enterprise)

The personalization system reranks search results based on user context using external AI services.

### Personalization Architecture

```mermaid
graph TB
    SearchResults["Initial search results<br/>from perform_search()"]
    
    CheckPersonalize{"personalize<br/>parameter<br/>present?"}
    
    subgraph "Personalization Service"
        Service["PersonalizationService<br/>[crates/meilisearch/src/personalization/mod.rs:326-369]"]
        Cohere["CohereService<br/>rerank_search_results()<br/>[crates/meilisearch/src/personalization/mod.rs:74-132]"]
        
        subgraph "Cohere API"
            BuildPrompt["Build prompt:<br/>User Context + Query"]
            CallAPI["POST /v1/rerank<br/>Cohere API<br/>[crates/meilisearch/src/personalization/mod.rs:184-196]"]
            RetryLogic["Retry with exponential backoff<br/>MAX_RETRIES = 10"]
        end
        
        Reorder["Reorder hits by<br/>Cohere rerank indices"]
    end
    
    FinalResults["Reranked SearchResult"]
    
    SearchResults --> CheckPersonalize
    CheckPersonalize -->|Yes| Service
    CheckPersonalize -->|No| FinalResults
    
    Service --> Cohere
    Cohere --> BuildPrompt
    BuildPrompt --> CallAPI
    CallAPI --> RetryLogic
    RetryLogic --> Reorder
    Reorder --> FinalResults
```

### Cohere Reranking Flow

The `CohereService` implements the following flow:

1. **Extract user context** from `personalize.user_context` [crates/meilisearch/src/personalization/mod.rs:88]()
2. **Build prompt** by combining user context and query [crates/meilisearch/src/personalization/mod.rs:91-94]()
3. **Convert documents** to JSON strings for the API [crates/meilisearch/src/personalization/mod.rs:97-104]()
4. **Call Cohere rerank API** with retry logic (up to 10 attempts) [crates/meilisearch/src/personalization/mod.rs:134-182]()
5. **Handle errors**: 
   - 401: Invalid API key (give up) [crates/meilisearch/src/personalization/mod.rs:44]()
   - 429: Rate limited (retry with backoff) [crates/meilisearch/src/personalization/mod.rs:45]()
   - 5xx: Server errors (retry) [crates/meilisearch/src/personalization/mod.rs:47]()
   - Timeout: Return original results [crates/meilisearch/src/personalization/mod.rs:114-117]()
6. **Reorder hits** based on returned indices [crates/meilisearch/src/personalization/mod.rs:124-129]()

**Sources:** [crates/meilisearch/src/personalization/mod.rs:64-132](), [crates/meilisearch/src/personalization/mod.rs:134-182]()

### Configuration

Personalization is configured via the `--experimental-reranking-api-key` CLI option. If no API key is provided or the key is empty, personalization is disabled.

**Sources:** [crates/meilisearch/src/personalization/mod.rs:326-369]()

## Federated and Multi-Search

Federated search allows querying multiple indexes or remote instances in a single request, merging results into a unified response. For details, see [Federated and Multi-Search](#4.4).

### Multi-Search Endpoint

The `/multi-search` endpoint accepts an array of search queries:

```mermaid
graph TD
    Request["POST /multi-search<br/>[crates/meilisearch/src/routes/multi_search.rs:149-320]"]
    
    Parse["Parse FederatedSearch<br/>queries + federation"]
    
    CheckFederation{"federation<br/>parameter?"}
    
    subgraph "Non-Federated Mode"
        Sequential["Execute queries sequentially<br/>One per index"]
        IndividualResults["Return array of<br/>SearchResultWithIndex"]
    end
    
    subgraph "Federated Mode"
        Partition["PartitionedQueries<br/>Group by host + index<br/>[crates/meilisearch/src/search/federated/perform.rs:640-777]"]
        LocalExec["Execute local queries<br/>SearchByIndex<br/>[crates/meilisearch/src/search/federated/perform.rs:127-159]"]
        RemoteExec["Execute remote queries<br/>RemoteSearch::start()<br/>[crates/meilisearch/src/search/federated/perform.rs:779-847]"]
        Merge["merge_index_global_results()<br/>Merge + sort by score<br/>[crates/meilisearch/src/search/federated/perform.rs:355-386]"]
        FederatedResult["Single FederatedSearchResult"]
    end
    
    Request --> Parse
    Parse --> CheckFederation
    
    CheckFederation -->|No| Sequential
    Sequential --> IndividualResults
    
    CheckFederation -->|Yes| Partition
    Partition --> LocalExec
    Partition --> RemoteExec
    LocalExec --> Merge
    RemoteExec --> Merge
    Merge --> FederatedResult
```

**Sources:** [crates/meilisearch/src/routes/multi_search.rs:149-320](), [crates/meilisearch/src/search/federated/perform.rs:60-287]()

### Federated Search Query Partitioning

The `PartitionedQueries` structure groups queries by destination. For details, see [Federated and Multi-Search](#4.4).

**Partitioning Strategy:**

```mermaid
graph TB
    Queries["Array of SearchQueryWithIndex"]
    
    CheckRemote{"federation_options.remote<br/>present?"}
    CheckNetwork{"use_network<br/>parameter?"}
    
    Local["local_queries_by_index<br/>BTreeMap&lt;String, Vec&lt;QueryByIndex&gt;&gt;"]
    Remote["remote_queries_by_host<br/>BTreeMap&lt;String, (Remote, Vec&lt;...&gt;)&gt;"]
    
    NetworkPartition["network_partition()<br/>Split query across all remotes<br/>[crates/meilisearch/src/search/federated/network.rs:6-99]"]
    
    Queries --> CheckNetwork
    CheckNetwork -->|Yes| NetworkPartition
    NetworkPartition --> Queries
    
    CheckNetwork -->|No| CheckRemote
    CheckRemote -->|No| Local
    CheckRemote -->|Yes| Remote
```

The partitioning logic ensures:
- All queries to the same index use the same read transaction [crates/meilisearch/src/search/federated/perform.rs:163-165]()
- Remote queries are grouped by host for efficient parallel execution
- Network topology is respected (avoiding recursion)

**Sources:** [crates/meilisearch/src/search/federated/perform.rs:640-777](), [crates/meilisearch/src/search/federated/network.rs:6-99]()

### Result Merging

Federated results are merged using a weighted scoring system. For details, see [Federated and Multi-Search](#4.4).

**Weighted Score Merging:**

| Component | Description |
|-----------|-------------|
| `Weight` | Per-query weight (default: 1.0) from `federation_options.weight` |
| `WeightedScoreValue` | Individual rule scores multiplied by weight |
| `weighted_global_score` | Overall score × weight |
| Merge algorithm | k-way merge using `itertools::kmerge_by` with weighted score comparison |

The merge process:
1. Convert each hit to a scored item with weighted scores
2. Perform k-way merge across all query results
3. Break ties using `query_index` (preserves order)
4. Apply pagination (`skip` + `take`)

**Sources:** [crates/meilisearch/src/search/federated/perform.rs:333-353](), [crates/meilisearch/src/search/federated/perform.rs:355-386]()

### Facet Merging

When `merge_facets` is configured, facets from multiple indexes are combined. For details, see [Federated and Multi-Search](#4.4).

```mermaid
graph TB
    PerIndexFacets["Facets per index<br/>FederatedFacets"]
    
    CheckMerge{"merge_facets<br/>configured?"}
    
    Separate["facets_by_index<br/>Keep separate per index"]
    
    subgraph "Merge Process"
        CombineDistributions["Combine facet_distribution<br/>Sum counts across indexes"]
        CombineStats["Merge facet_stats<br/>Min/max/sum across indexes"]
        ApplyLimit["Apply max_values_per_facet<br/>Sort and truncate"]
    end
    
    MergedFacets["Unified facet_distribution<br/>+ facet_stats"]
    
    PerIndexFacets --> CheckMerge
    CheckMerge -->|No| Separate
    CheckMerge -->|Yes| CombineDistributions
    CombineDistributions --> CombineStats
    CombineStats --> ApplyLimit
    ApplyLimit --> MergedFacets
```

**Sources:** [crates/meilisearch/src/search/federated/types.rs:152-164]()

## Similar Document Search

The `/similar` endpoint finds documents similar to a reference document using vector similarity.

### Similar Search Flow

```mermaid
graph TD
    Request["GET/POST /indexes/{uid}/similar<br/>[crates/meilisearch/src/routes/indexes/similar.rs:107-256]"]
    
    Parse["Parse SimilarQuery<br/>id, embedder, filter, etc."]
    
    GetDoc["Retrieve reference document<br/>by id from index"]
    GetVector["Extract document vector<br/>for specified embedder"]
    
    VectorSearch["Perform vector similarity search<br/>VectorStore::nns_by_vector()"]
    
    ApplyFilter["Apply filter expression<br/>if specified"]
    
    Format["Format results<br/>HitMaker"]
    
    Response["SimilarResult<br/>hits + metadata"]
    
    Request --> Parse
    Parse --> GetDoc
    GetDoc --> GetVector
    GetVector --> VectorSearch
    VectorSearch --> ApplyFilter
    ApplyFilter --> Format
    Format --> Response
```

**Sources:** [crates/meilisearch/src/routes/indexes/similar.rs:107-256](), [crates/meilisearch/src/search/mod.rs:1895-2003]()

### SimilarQuery Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `id` | `Value` | Document ID to find similar documents for |
| `embedder` | `String` | Name of embedder to use for similarity |
| `offset` | `usize` | Number of results to skip |
| `limit` | `usize` | Maximum number of results |
| `filter` | `Option<Value>` | Filter expression to apply |
| `attributes_to_retrieve` | `Option<BTreeSet<String>>` | Fields to return |
| `retrieve_vectors` | `bool` | Include vector data in response |
| `show_ranking_score` | `bool` | Include similarity scores |
| `ranking_score_threshold` | `Option<f64>` | Minimum similarity threshold |

**Sources:** [crates/meilisearch/src/search/mod.rs:890-927]()

## Facet Search

The `/facet-search` endpoint searches for facet values with typo tolerance and prefix matching.

### Facet Search Architecture

```mermaid
graph TB
    Request["POST /indexes/{uid}/facet-search<br/>[crates/meilisearch/src/routes/indexes/facet_search.rs:33-273]"]
    
    Parse["Parse FacetSearchQuery<br/>facet_name, facet_query"]
    
    DetermineSearchKind["Determine SearchKind<br/>Based on q, vector, hybrid"]
    
    PrepareSearch["Prepare base search<br/>with filters"]
    
    subgraph "Facet Search Execution"
        MilliFacetSearch["milli::SearchForFacetValues<br/>Specialized facet searcher"]
        ApplyQuery["Apply facet_query<br/>Prefix + typo tolerance"]
        ComputeCandidates["Compute candidate documents<br/>from base search filters"]
        ExtractValues["Extract facet values<br/>from candidates"]
        SortValues["Sort lexicographically<br/>or by count"]
    end
    
    Response["FacetSearchResult<br/>facet_hits + processing_time"]
    
    Request --> Parse
    Parse --> DetermineSearchKind
    DetermineSearchKind --> PrepareSearch
    PrepareSearch --> MilliFacetSearch
    MilliFacetSearch --> ApplyQuery
    ApplyQuery --> ComputeCandidates
    ComputeCandidates --> ExtractValues
    ExtractValues --> SortValues
    SortValues --> Response
```

### Facet Search Features

- **Typo tolerance**: Facet search applies the same typo tolerance as regular search
- **Prefix search**: Supports searching facet values by prefix
- **Filter integration**: Respects base query filters (`q`, `vector`, `filter`, `hybrid`)
- **Sorting**: Facet values sorted according to `sortFacetValuesBy` index setting

**Sources:** [crates/meilisearch/src/routes/indexes/facet_search.rs:33-273](), [crates/meilisearch/src/search/mod.rs:2005-2126]()

## API Endpoints

### Search Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/indexes/{uid}/search` | GET, POST | Main search endpoint for keyword, semantic, or hybrid search |
| `/multi-search` | POST | Execute multiple search queries (federated or non-federated) |
| `/indexes/{uid}/similar` | GET, POST | Find documents similar to a reference document |
| `/indexes/{uid}/facet-search` | POST | Search for facet values with typo tolerance |

**Sources:** [crates/meilisearch/src/routes/indexes/search.rs:38-54](), [crates/meilisearch/src/routes/multi_search.rs:31-40](), [crates/meilisearch/src/routes/indexes/similar.rs:43-49](), [crates/meilisearch/src/routes/indexes/facet_search.rs:33-43]()

### Search Response Structure

**SearchResult Schema:**

```mermaid
graph TB
    SearchResult["SearchResult"]
    
    subgraph "Core Fields"
        Hits["hits: Vec&lt;SearchHit&gt;<br/>Matching documents"]
        Query["query: String<br/>Original query text"]
        ProcessingTime["processing_time_ms: u128"]
    end
    
    subgraph "Pagination"
        HitsInfo["hits_info: HitsInfo<br/>OffsetLimit or Pagination"]
        EstimatedTotal["estimated_total_hits<br/>or total_hits"]
    end
    
    subgraph "Vector Search"
        QueryVector["query_vector: Option&lt;Embedding&gt;<br/>Generated embedding"]
        SemanticCount["semantic_hit_count: Option&lt;u32&gt;<br/>Vector-matched hits"]
    end
    
    subgraph "Facets"
        FacetDist["facet_distribution<br/>Value counts"]
        FacetStats["facet_stats<br/>Min/max/sum"]
    end
    
    subgraph "Metadata"
        RequestUID["request_uid: Uuid"]
        Metadata["metadata: SearchMetadata<br/>Query info"]
        Degraded["degraded: bool"]
        NegativeOp["used_negative_operator: bool"]
    end
    
    SearchResult --> Hits
    SearchResult --> Query
    SearchResult --> ProcessingTime
    SearchResult --> HitsInfo
    SearchResult --> QueryVector
    SearchResult --> SemanticCount
    SearchResult --> FacetDist
    SearchResult --> FacetStats
    SearchResult --> RequestUID
    SearchResult --> Metadata
    SearchResult --> Degraded
    SearchResult --> NegativeOp
```

**Sources:** [crates/meilisearch/src/search/mod.rs:307-350]()

### SearchHit Structure

Each hit in the response includes:

| Field | Condition | Description |
|-------|-----------|-------------|
| Document fields | Always | User document data (filtered by `attributes_to_retrieve`) |
| `_formatted` | If cropping/highlighting | Formatted version of document |
| `_rankingScore` | If `show_ranking_score` | Score between 0.0 and 1.0 |
| `_rankingScoreDetails` | If `show_ranking_score_details` | Breakdown by ranking rule |
| `_matchesPosition` | If `show_matches_position` | Character offsets of matches |
| `_vectors` | If `retrieve_vectors` | Vector embeddings |
| `_federation` | In federated search | Origin index and query position |

**Sources:** [crates/meilisearch/src/search/mod.rs:291-305]()

## Search Queue and Rate Limiting

Search requests are managed through a `SearchQueue` that controls concurrency:

```mermaid
graph LR
    Request["Incoming search request"]
    GetPermit["search_queue.try_get_search_permit()<br/>[crates/meilisearch/src/search_queue.rs]"]
    Execute["Execute search"]
    DropPermit["permit.drop().await"]
    
    Request --> GetPermit
    GetPermit -->|Permit acquired| Execute
    GetPermit -->|Too many requests| Error429
    Execute --> DropPermit
```

This prevents overloading the server with concurrent search operations. The queue is checked before executing any search (single search, multi-search, similar, facet search).

**Sources:** [crates/meilisearch/src/routes/indexes/search.rs:433-434](), [crates/meilisearch/src/routes/multi_search.rs:160-164]()

---

# Page: Search Query Processing

# Search Query Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/meilisearch/src/documents_retrieval/mod.rs](crates/meilisearch/src/documents_retrieval/mod.rs)
- [crates/meilisearch/src/personalization/mod.rs](crates/meilisearch/src/personalization/mod.rs)
- [crates/meilisearch/src/routes/indexes/facet_search.rs](crates/meilisearch/src/routes/indexes/facet_search.rs)
- [crates/meilisearch/src/routes/indexes/search.rs](crates/meilisearch/src/routes/indexes/search.rs)
- [crates/meilisearch/src/routes/multi_search.rs](crates/meilisearch/src/routes/multi_search.rs)
- [crates/meilisearch/src/search/federated/perform.rs](crates/meilisearch/src/search/federated/perform.rs)
- [crates/meilisearch/src/search/federated/types.rs](crates/meilisearch/src/search/federated/types.rs)
- [crates/meilisearch/src/search/mod.rs](crates/meilisearch/src/search/mod.rs)
- [crates/meilisearch/src/search/ranking_rules.rs](crates/meilisearch/src/search/ranking_rules.rs)
- [crates/meilisearch/tests/search/distinct.rs](crates/meilisearch/tests/search/distinct.rs)
- [crates/meilisearch/tests/search/formatted.rs](crates/meilisearch/tests/search/formatted.rs)
- [crates/meilisearch/tests/search/matching_strategy.rs](crates/meilisearch/tests/search/matching_strategy.rs)
- [crates/meilisearch/tests/search/restrict_searchable.rs](crates/meilisearch/tests/search/restrict_searchable.rs)
- [crates/meilisearch/tests/search/snapshots/distinct.rs/distinct_at_search_time/succeed.snap](crates/meilisearch/tests/search/snapshots/distinct.rs/distinct_at_search_time/succeed.snap)
- [crates/meilisearch/tests/settings/errors.rs](crates/meilisearch/tests/settings/errors.rs)
- [crates/meilisearch/tests/upgrade/v1_12/snapshots/v1_12_0.rs/check_the_index_features/kefir_settings.snap](crates/meilisearch/tests/upgrade/v1_12/snapshots/v1_12_0.rs/check_the_index_features/kefir_settings.snap)
- [crates/milli/src/criterion.rs](crates/milli/src/criterion.rs)
- [crates/milli/src/heed_codec/mod.rs](crates/milli/src/heed_codec/mod.rs)
- [crates/milli/src/heed_codec/synonyms_key_codec.rs](crates/milli/src/heed_codec/synonyms_key_codec.rs)
- [crates/milli/src/search/facet/search.rs](crates/milli/src/search/facet/search.rs)
- [crates/milli/src/search/new/bucket_sort.rs](crates/milli/src/search/new/bucket_sort.rs)
- [crates/milli/src/search/new/exact_attribute.rs](crates/milli/src/search/new/exact_attribute.rs)
- [crates/milli/src/search/new/geo_sort.rs](crates/milli/src/search/new/geo_sort.rs)
- [crates/milli/src/search/new/graph_based_ranking_rule.rs](crates/milli/src/search/new/graph_based_ranking_rule.rs)
- [crates/milli/src/search/new/matches/matching_words.rs](crates/milli/src/search/new/matches/matching_words.rs)
- [crates/milli/src/search/new/matches/mod.rs](crates/milli/src/search/new/matches/mod.rs)
- [crates/milli/src/search/new/mod.rs](crates/milli/src/search/new/mod.rs)
- [crates/milli/src/search/new/query_graph.rs](crates/milli/src/search/new/query_graph.rs)
- [crates/milli/src/search/new/query_term/compute_derivations.rs](crates/milli/src/search/new/query_term/compute_derivations.rs)
- [crates/milli/src/search/new/query_term/parse_query.rs](crates/milli/src/search/new/query_term/parse_query.rs)
- [crates/milli/src/search/new/ranking_rules.rs](crates/milli/src/search/new/ranking_rules.rs)
- [crates/milli/src/search/new/sort.rs](crates/milli/src/search/new/sort.rs)
- [crates/milli/src/search/new/tests/sort.rs](crates/milli/src/search/new/tests/sort.rs)
- [crates/milli/src/snapshot_tests.rs](crates/milli/src/snapshot_tests.rs)

</details>



This document covers the search query processing pipeline in Meilisearch, from initial query parsing through execution path determination, ranking rules application, and personalization. It details how `SearchQuery` structures are parsed, validated, and executed to produce ranked results.

For information about filter parsing and evaluation, see [Filter System](#4.2). For vector search details, see [Vector Search](#4.3). For multi-index search, see [Federated and Multi-Search](#4.4).

## SearchQuery Structure

The `SearchQuery` struct in [crates/meilisearch/src/search/mod.rs:89-217]() encapsulates all search parameters and options. It is deserialized from HTTP request bodies (POST) or query parameters (GET) and validated before execution.

### Core SearchQuery Fields

```mermaid
graph TB
    SearchQuery["SearchQuery"] --> QueryParams["Query Parameters"]
    SearchQuery --> VectorParams["Vector Parameters"]
    SearchQuery --> PaginationParams["Pagination"]
    SearchQuery --> FilterParams["Filtering & Sorting"]
    SearchQuery --> FormattingParams["Result Formatting"]
    SearchQuery --> ScoringParams["Scoring Options"]
    SearchQuery --> PersonalizationParams["Personalization"]
    
    QueryParams --> q["q: Option<String>"]
    QueryParams --> matching_strategy["matching_strategy: MatchingStrategy"]
    QueryParams --> attributes_to_search_on["attributes_to_search_on"]
    
    VectorParams --> vector["vector: Option<Vec<f32>>"]
    VectorParams --> media["media: Option<Value>"]
    VectorParams --> hybrid["hybrid: Option<HybridQuery>"]
    VectorParams --> retrieve_vectors["retrieve_vectors: bool"]
    
    PaginationParams --> offset["offset: usize"]
    PaginationParams --> limit["limit: usize"]
    PaginationParams --> page["page: Option<usize>"]
    PaginationParams --> hits_per_page["hits_per_page: Option<usize>"]
    
    FilterParams --> filter["filter: Option<Value>"]
    FilterParams --> sort["sort: Option<Vec<String>>"]
    FilterParams --> distinct["distinct: Option<String>"]
    FilterParams --> facets["facets: Option<Vec<String>>"]
    
    FormattingParams --> attributes_to_retrieve["attributes_to_retrieve"]
    FormattingParams --> attributes_to_crop["attributes_to_crop"]
    FormattingParams --> attributes_to_highlight["attributes_to_highlight"]
    FormattingParams --> show_matches_position["show_matches_position"]
    
    ScoringParams --> show_ranking_score["show_ranking_score: bool"]
    ScoringParams --> show_ranking_score_details["show_ranking_score_details"]
    ScoringParams --> ranking_score_threshold["ranking_score_threshold"]
    
    PersonalizationParams --> personalize["personalize: Option<Personalize>"]
```

### HybridQuery Configuration

For hybrid search, the `HybridQuery` struct [crates/meilisearch/src/search/mod.rs:456-468]() configures the balance between keyword and semantic search:

| Field | Type | Purpose |
|-------|------|---------|
| `semantic_ratio` | `SemanticRatio` (f32, 0.0-1.0) | Weight between keyword (0.0) and semantic (1.0) |
| `embedder` | `String` | Name of the embedder to use for semantic search |

Sources: [crates/meilisearch/src/search/mod.rs:89-217](), [crates/meilisearch/src/search/mod.rs:456-468]()

## Query Parsing and Validation

Search queries arrive via two HTTP endpoints that handle different formats:

### GET /indexes/{uid}/search

Query parameters are parsed by `SearchQueryGet` [crates/meilisearch/src/routes/indexes/search.rs:60-227]() and converted to `SearchQuery`:

```mermaid
graph LR
    HTTPGet["GET /search?q=..."] --> SearchQueryGet["SearchQueryGet"]
    SearchQueryGet --> Deserialize["deserr::Deserr"]
    Deserialize --> Validation["Parameter Validation"]
    Validation --> Conversion["TryFrom<SearchQueryGet>"]
    Conversion --> SearchQuery["SearchQuery"]
    
    Validation --> FixSort["fix_sort_query_parameters()"]
    FixSort --> Conversion
```

The `fix_sort_query_parameters()` function [crates/meilisearch/src/routes/indexes/search.rs:342-362]() handles special parsing for `_geoPoint()` sort parameters that contain commas.

### POST /indexes/{uid}/search

JSON request bodies are directly deserialized into `SearchQuery` [crates/meilisearch/src/search/mod.rs:89-217]() using the `deserr` crate for validation.

### Validation Steps

1. **Authentication**: Check API key permissions via `GuardedData<ActionPolicy<{ actions::SEARCH }>>` [crates/meilisearch/src/routes/indexes/search.rs:421-428]()
2. **Pagination Validation**: Ensure `page`/`hitsPerPage` or `offset`/`limit` are not mixed [crates/meilisearch/src/search/mod.rs:589-591]()
3. **Hybrid Query Validation**: Require `embedder` when `vector` or `semanticRatio` is present [crates/meilisearch/src/routes/indexes/search.rs:275-296]()
4. **Search Rules Application**: Apply tenant token restrictions via `add_search_rules()` [crates/meilisearch/src/routes/indexes/search.rs:440-442]()
5. **Feature Gating**: Check if network/personalization features are enabled [crates/meilisearch/src/search/mod.rs:168-170]()

Sources: [crates/meilisearch/src/routes/indexes/search.rs:60-472](), [crates/meilisearch/src/search/mod.rs:89-217]()

## Search Kind Determination

After parsing, the system determines the search execution path using the `search_kind()` function [crates/meilisearch/src/routes/indexes/search.rs:639-728]():

### Search Kind Decision Tree

```mermaid
graph TD
    SearchQuery["SearchQuery"] --> CheckHybrid{"hybrid.is_some()"}
    
    CheckHybrid -->|Yes| CheckVector{"vector.is_some()"}
    CheckHybrid -->|No| CheckVectorOnly{"vector.is_some()"}
    
    CheckVector -->|Yes| HybridWithVector["SearchKind::Hybrid"]
    CheckVector -->|No| EmbedQuery["Embed q using embedder"]
    EmbedQuery --> HybridWithText["SearchKind::Hybrid"]
    
    CheckVectorOnly -->|Yes| SemanticOnly["SearchKind::SemanticOnly"]
    CheckVectorOnly -->|No| KeywordOnly["SearchKind::KeywordOnly"]
    
    HybridWithVector --> GetEmbedder["SearchKind::embedder()"]
    HybridWithText --> GetEmbedder
    SemanticOnly --> GetEmbedder
    
    GetEmbedder --> FetchEmbedder["index_scheduler.embedders()"]
    FetchEmbedder --> ValidateDims["Validate vector dimensions"]
    ValidateDims --> ReturnKind["Return SearchKind enum"]
```

### SearchKind Enum

The `SearchKind` enum [crates/meilisearch/src/search/mod.rs:470-554]() determines execution paths:

| Variant | Conditions | Execution |
|---------|-----------|-----------|
| `KeywordOnly` | No `vector` or `hybrid` | Standard keyword search using inverted index |
| `SemanticOnly` | `vector` provided, no `hybrid` | Pure vector similarity search |
| `Hybrid` | `hybrid` provided | Combined keyword + semantic with `semantic_ratio` weighting |

Each variant stores the embedder reference and whether the vectors are quantized for semantic/hybrid searches.

Sources: [crates/meilisearch/src/routes/indexes/search.rs:639-728](), [crates/meilisearch/src/search/mod.rs:470-554]()

## Search Execution Flow

The main search execution is orchestrated by the `search()` function in [crates/meilisearch/src/routes/indexes/search.rs:475-634]():

```mermaid
sequenceDiagram
    participant Client
    participant SearchRoute as "search()"
    participant SearchQueue as "SearchQueue"
    participant PrepareSearch as "prepare_search()"
    participant PerformSearch as "perform_search()"
    participant Personalization as "PersonalizationService"
    participant HitMaker as "HitMaker"
    participant SearchResult as "SearchResult"

    Client->>SearchRoute: HTTP search request
    SearchRoute->>SearchQueue: try_get_search_permit()
    SearchQueue-->>SearchRoute: Permit granted
    
    SearchRoute->>PrepareSearch: prepare_search()
    PrepareSearch->>PrepareSearch: build Filter from filter AST
    PrepareSearch->>PrepareSearch: determine SearchKind
    PrepareSearch-->>SearchRoute: SearchParams
    
    SearchRoute->>PerformSearch: perform_search()
    PerformSearch->>PerformSearch: execute search in milli
    PerformSearch-->>SearchRoute: SearchResult with hits
    
    alt Personalization enabled
        SearchRoute->>Personalization: rerank_search_results()
        Personalization-->>SearchRoute: Reranked hits
    end
    
    SearchRoute->>HitMaker: format_hits()
    HitMaker-->>SearchRoute: Formatted documents
    
    SearchRoute->>SearchResult: assemble final result
    SearchResult->>Client: HTTP response
```

### Main Execution Paths

| Path | Entry Point | Description |
|------|-------------|-------------|
| Standard Search | `perform_search()` [crates/meilisearch/src/search/mod.rs:891-1056]() | Keyword, semantic, or hybrid search |
| Federated Search | `perform_federated_search()` [crates/meilisearch/src/search/federated/perform.rs:60-287]() | Multi-index search with result merging |
| Similar Documents | `perform_similar()` [crates/meilisearch/src/search/mod.rs:1163-1277]() | Vector similarity search for a document |
| Facet Search | `perform_facet_search()` [crates/meilisearch/src/search/mod.rs:1058-1161]() | Search within facet values |

### Search Preparation

The `prepare_search()` function [crates/meilisearch/src/search/mod.rs:669-819]() prepares execution parameters:

1. **Filter Parsing**: Convert filter JSON to `Filter` via `FilterCondition` AST
2. **Sort Processing**: Parse sort strings and build `OrderBy` structures
3. **SearchKind Selection**: Call `search_kind()` to determine execution path
4. **Attribute Validation**: Check searchable/sortable/filterable attribute configurations
5. **Vector Preparation**: For semantic search, ensure embedders are available

Sources: [crates/meilisearch/src/routes/indexes/search.rs:475-634](), [crates/meilisearch/src/search/mod.rs:669-819](), [crates/meilisearch/src/search/mod.rs:891-1056]()

## Ranking Rules System

Meilisearch uses a configurable ranking rules system to determine document relevance:

```mermaid
graph TB
    QueryGraph["QueryGraph"] --> RankingRules["Ranking Rules Pipeline"]
    
    subgraph RankingRules["Ranking Rules Pipeline"]
        Words["Words Rule"]
        Typo["Typo Rule"] 
        Proximity["Proximity Rule"]
        Attribute["Attribute Rule"]
        Sort["Sort Rule"]
        Exactness["Exactness Rule"]
        Custom["Custom Rules"]
    end
    
    RankingRules --> BucketSort["bucket_sort()"]
    BucketSort --> DocumentScores["document_scores: Vec<Vec<ScoreDetails>>"]
    BucketSort --> DocumentIds["documents_ids: Vec<DocumentId>"]
```

The ranking rules are applied in sequence through the `bucket_sort()` algorithm:

### Core Ranking Rules

| Rule | Implementation | Purpose |
|------|----------------|---------|
| Words | `Words` [crates/milli/src/search/new/graph_based_ranking_rule.rs:51]() | Ensures documents match query terms |
| Typo | `Typo` [crates/milli/src/search/new/graph_based_ranking_rule.rs:33]() | Handles typo tolerance |
| Proximity | `Proximity` [crates/milli/src/search/new/graph_based_ranking_rule.rs:33]() | Considers word proximity |
| Attribute | `Fid`, `Position` [crates/milli/src/search/new/graph_based_ranking_rule.rs:33]() | Field-based ranking |
| Sort | `Sort` [crates/milli/src/search/new/sort.rs:46]() | Custom sort criteria |
| Exactness | `ExactAttribute`, `Exactness` [crates/milli/src/search/new/exact_attribute.rs:32]() | Exact match preference |

Sources: [crates/milli/src/search/new/mod.rs:41-53](), [crates/milli/src/search/new/ranking_rules.rs](), [crates/milli/src/search/new/graph_based_ranking_rule.rs](), [crates/milli/src/search/new/sort.rs](), [crates/milli/src/search/new/exact_attribute.rs]()

## Bucket Sort Algorithm

The bucket sort algorithm is the core of Meilisearch's ranking system, processing documents through multiple ranking rule stages:

```mermaid
graph TD
    Universe["universe: RoaringBitmap"] --> BucketSort["bucket_sort()"]
    BucketSort --> RankingRule1["Ranking Rule 0"]
    RankingRule1 --> Bucket1["Bucket 1"]
    RankingRule1 --> Bucket2["Bucket 2"]
    RankingRule1 --> BucketN["Bucket N"]
    
    Bucket1 --> RankingRule2["Ranking Rule 1"]
    Bucket2 --> RankingRule2
    BucketN --> RankingRule2
    
    RankingRule2 --> FinalBuckets["Final Sorted Buckets"]
    FinalBuckets --> Results["BucketSortOutput"]
    
    Results --> docids["docids: Vec<u32>"]
    Results --> scores["scores: Vec<Vec<ScoreDetails>>"]
    Results --> candidates["all_candidates: RoaringBitmap"]
```

The algorithm processes documents in stages:

1. **Universe Filtering**: Start with all candidate documents [crates/milli/src/search/new/bucket_sort.rs:28]()
2. **Ranking Rule Application**: Each rule splits candidates into buckets via `next_bucket` [crates/milli/src/search/new/bucket_sort.rs:193-200]()
3. **Recursive Processing**: Higher-ranked buckets are processed first
4. **Score Tracking**: Each ranking rule contributes to the final score [crates/milli/src/search/new/bucket_sort.rs:125]()
5. **Result Assembly**: Final ranked list with detailed scoring

Sources: [crates/milli/src/search/new/bucket_sort.rs:23-287]()

## Personalization

Personalization allows tailoring search results to a specific user context. When enabled via the `personalize` field in `SearchQuery` [crates/meilisearch/src/search/mod.rs:79-85](), the results are reranked by an external service (e.g., Cohere).

### Personalization Execution Path

```mermaid
graph TD
    SearchQuery["SearchQuery::personalize"] --> SearchExecution["perform_search()"]
    SearchExecution --> InitialHits["Initial Search Hits"]
    InitialHits --> CohereService["CohereService::rerank_search_results()"]
    CohereService --> BuildPrompt["Build Prompt (User Context + Query)"]
    BuildPrompt --> CohereAPI["Cohere Rerank API"]
    CohereAPI --> RerankedIndices["Reranked Indices"]
    RerankedIndices --> FinalHits["Final Reordered Hits"]
```

The `CohereService` [crates/meilisearch/src/personalization/mod.rs:59-72]() handles communication with the reranking API, including retry logic and deadline management [crates/meilisearch/src/personalization/mod.rs:134-182]().

Sources: [crates/meilisearch/src/personalization/mod.rs:74-132](), [crates/meilisearch/src/search/mod.rs:79-85]()

## Search Context and Caching

The `SearchContext` manages search execution state and database caching:

```mermaid
graph TB
    SearchContext["SearchContext<'ctx>"] --> Index["index: &Index"]
    SearchContext --> Txn["txn: &RoTxn"]
    SearchContext --> DbCache["db_cache: DatabaseCache"]
    SearchContext --> Interners["Word/Phrase Interners"]
    SearchContext --> RestrictedFids["restricted_fids: Option<RestrictedFids>"]
    
    DbCache --> WordDocids["word_docids cache"]
    DbCache --> FacetCache["facet cache"]
    DbCache --> PhraseCache["phrase_docids cache"]
```

Key responsibilities:
- **Database Access**: Manages read transaction and index reference [crates/milli/src/search/new/mod.rs:77-92]()
- **Caching**: Optimizes repeated database queries during search via `DatabaseCache` [crates/milli/src/search/new/db_cache.rs]()
- **Term Management**: Handles word and phrase internment [crates/milli/src/search/new/mod.rs:84-86]()
- **Field Restrictions**: Manages searchable field limitations via `RestrictedFids` [crates/milli/src/search/new/mod.rs:139-180]()

Sources: [crates/milli/src/search/new/mod.rs:77-133](), [crates/milli/src/search/new/db_cache.rs]()

## Result Generation and Formatting

The final step transforms ranked document IDs into formatted results:

```mermaid
graph TD
    SearchResult["SearchResult"] --> Documents["documents_ids: Vec<DocumentId>"]
    SearchResult --> Scores["document_scores: Vec<Vec<ScoreDetails>>"]
    SearchResult --> MatchingWords["matching_words: MatchingWords"]
    
    Documents --> Retrieval["Document Retrieval"]
    Scores --> ScoreCalc["Score Calculation"]
    MatchingWords --> Highlighting["Text Highlighting"]
    
    Retrieval --> FormattedDocs["Formatted Documents"]
    ScoreCalc --> RankingScores["_rankingScore fields"]
    Highlighting --> HighlightedText["Highlighted Text"]
    
    FormattedDocs --> HTTPResponse["HTTP Response"]
    RankingScores --> HTTPResponse
    HighlightedText --> HTTPResponse
```

Result formatting includes:
- **Document Retrieval**: Fetch full documents from storage
- **Field Filtering**: Apply `attributes_to_retrieve` [crates/meilisearch/src/search/mod.rs:137-142]()
- **Text Highlighting**: Mark matching terms with `highlight_pre_tag`/`highlight_post_tag` using `MatcherBuilder` [crates/milli/src/search/new/matches/mod.rs:24-87]()
- **Score Details**: Include ranking scores when requested via `show_ranking_score_details` [crates/meilisearch/src/search/mod.rs:205-207]()
- **Pagination**: Apply `offset` and `limit` [crates/meilisearch/src/search/mod.rs:105-118]()

Sources: [crates/meilisearch/src/search/mod.rs:822-890](), [crates/milli/src/search/new/matches/mod.rs:24-87](), [crates/meilisearch/src/search/hydration.rs]()

---

# Page: Filter System

# Filter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/filter-parser/Cargo.toml](crates/filter-parser/Cargo.toml)
- [crates/filter-parser/src/condition.rs](crates/filter-parser/src/condition.rs)
- [crates/filter-parser/src/constraint.rs](crates/filter-parser/src/constraint.rs)
- [crates/filter-parser/src/error.rs](crates/filter-parser/src/error.rs)
- [crates/filter-parser/src/lib.rs](crates/filter-parser/src/lib.rs)
- [crates/filter-parser/src/value.rs](crates/filter-parser/src/value.rs)
- [crates/index-scheduler/src/filter.rs](crates/index-scheduler/src/filter.rs)
- [crates/meilisearch/src/routes/indexes/fields.rs](crates/meilisearch/src/routes/indexes/fields.rs)
- [crates/milli/src/attribute_patterns.rs](crates/milli/src/attribute_patterns.rs)
- [crates/milli/src/fields_ids_map/metadata.rs](crates/milli/src/fields_ids_map/metadata.rs)
- [crates/milli/src/filterable_attributes_rules.rs](crates/milli/src/filterable_attributes_rules.rs)
- [crates/milli/src/prompt/fields.rs](crates/milli/src/prompt/fields.rs)
- [crates/milli/src/search/facet/filter/index_filter.rs](crates/milli/src/search/facet/filter/index_filter.rs)
- [crates/milli/src/search/facet/filter/mod.rs](crates/milli/src/search/facet/filter/mod.rs)
- [crates/milli/src/search/facet/filter/parser.rs](crates/milli/src/search/facet/filter/parser.rs)
- [crates/milli/src/search/facet/filter/tests.rs](crates/milli/src/search/facet/filter/tests.rs)
- [crates/milli/src/search/facet/filter/value_bounds.rs](crates/milli/src/search/facet/filter/value_bounds.rs)
- [crates/milli/src/search/facet/filter/vector.rs](crates/milli/src/search/facet/filter/vector.rs)
- [crates/milli/src/search/facet/mod.rs](crates/milli/src/search/facet/mod.rs)
- [crates/milli/src/search/new/query_term/mod.rs](crates/milli/src/search/new/query_term/mod.rs)
- [crates/milli/src/search/new/tests/cutoff.rs](crates/milli/src/search/new/tests/cutoff.rs)
- [crates/milli/src/update/del_add.rs](crates/milli/src/update/del_add.rs)
- [crates/milli/src/update/index_documents/enrich.rs](crates/milli/src/update/index_documents/enrich.rs)
- [crates/milli/src/update/index_documents/extract/extract_docid_word_positions.rs](crates/milli/src/update/index_documents/extract/extract_docid_word_positions.rs)
- [crates/milli/src/update/index_documents/extract/extract_facet_string_docids.rs](crates/milli/src/update/index_documents/extract/extract_facet_string_docids.rs)
- [crates/milli/src/update/test_settings.rs](crates/milli/src/update/test_settings.rs)
- [crates/milli/src/update/upgrade/v1_32.rs](crates/milli/src/update/upgrade/v1_32.rs)
- [crates/milli/tests/search/distinct.rs](crates/milli/tests/search/distinct.rs)
- [crates/milli/tests/search/filters.rs](crates/milli/tests/search/filters.rs)
- [crates/milli/tests/search/phrase_search.rs](crates/milli/tests/search/phrase_search.rs)
- [crates/milli/tests/search/sort.rs](crates/milli/tests/search/sort.rs)

</details>



The Filter System in Meilisearch provides functionality for parsing, validating, and evaluating filter expressions that constrain search results. This system handles the complete pipeline from filter expression parsing to document filtering during search execution.

For information about search processing in general, see [Search Query Processing](4.1-search-query-processing.md). For vector-specific search functionality, see [Vector Search](4.3-vector-search.md).

## Overview

The filter system operates through several interconnected components that transform user-provided filter expressions into efficient document filtering operations:

```mermaid
graph TB
    subgraph "Filter Processing Pipeline"
        UserQuery["User Filter Expression<br/>e.g., 'title = hello AND age > 18'"]
        Parser["filter-parser crate<br/>parse_filter()"]
        Validator["Filter Validation<br/>filterable_attributes_rules"]
        Evaluator["Filter Evaluation<br/>IndexFilter::evaluate()"]
        DocumentSet["Filtered Document Set<br/>RoaringBitmap"]
    end
    
    subgraph "Supporting Systems"
        FacetDB["Facet Databases<br/>FACET_ID_STRING_DOCIDS<br/>facet_id_f64_docids"]
        AttributeConfig["Filterable Attributes Rules<br/>FilterableAttributesRule"]
        VectorDB["Vector Database<br/>Arroy"]
        GeoIndex["Geo R-Tree Index"]
    end
    
    UserQuery --> Parser
    Parser --> Validator
    Validator --> Evaluator
    Evaluator --> DocumentSet
    
    AttributeConfig --> Validator
    FacetDB --> Evaluator
    VectorDB --> Evaluator
    GeoIndex --> Evaluator
```

**Sources:** [crates/filter-parser/src/lib.rs:257-263](), [crates/milli/src/search/facet/filter/index_filter.rs:47-74](), [crates/milli/src/search/facet/filter/index_filter.rs:20-20]()

## Filter Expression Parsing

The `filter-parser` crate provides a nom-based parser that converts filter strings into structured `FilterCondition` trees. The parser supports a comprehensive BNF grammar covering basic comparisons, logical operators, and special functions.

### Supported Filter Operators

| Operator Category | Operators | Example | Notes |
|-------------------|-----------|---------|-------|
| Comparison | `=`, `!=`, `<`, `>`, `<=`, `>=` | `age > 18` | Works on numbers and strings |
| Range | `TO` | `price 10 TO 100` | Inclusive range |
| Membership | `IN`, `NOT IN` | `category IN [book, movie]` | Array membership |
| Existence | `EXISTS`, `NOT EXISTS` | `title EXISTS` | Field presence |
| Null/Empty | `IS NULL`, `IS EMPTY` | `field IS NULL` | Special values |
| String Operations | `CONTAINS`, `STARTS WITH` | `title CONTAINS "search"` | Experimental |
| Logical | `AND`, `OR`, `NOT` | `title = hello AND age > 18` | Unlimited nesting |
| Geo | `_geoRadius`, `_geoBoundingBox`, `_geoPolygon` | `_geoRadius(45.0, 2.0, 1000)` | Geographic filtering |
| Vector | `_vectors.embedder EXISTS` | `_vectors.text.fragments.basic EXISTS` | Multimodal feature |

**Sources:** [crates/filter-parser/src/lib.rs:1-23](), [crates/filter-parser/src/condition.rs:37-54](), [crates/milli/tests/search/filters.rs:13-102]()

### FilterCondition AST Structure

The parser generates an Abstract Syntax Tree (AST) represented by the `FilterCondition` enum, which recursively defines all possible filter expressions.

```mermaid
graph TB
    FilterCondition["FilterCondition enum"]
    
    subgraph "Logical Operators"
        Not["Not(Box&lt;FilterCondition&gt;)"]
        And["And(Vec&lt;FilterCondition&gt;)"]
        Or["Or(Vec&lt;FilterCondition&gt;)"]
    end
    
    subgraph "Field Operations"
        Condition["Condition { fid: Token, op: Condition }"]
        In["In { fid: Token, els: Vec&lt;Token&gt; }"]
    end
    
    subgraph "Special Filters"
        VectorExists["VectorExists { fid: Token, embedder: Option&lt;Token&gt;, filter: VectorFilter }"]
        GeoLowerThan["GeoLowerThan { point: [Token; 2], radius: Token, resolution: Option&lt;Token&gt; }"]
        GeoBoundingBox["GeoBoundingBox { top_right_point: [Token; 2], bottom_left_point: [Token; 2] }"]
        GeoPolygon["GeoPolygon { points: Vec&lt;[Token; 2]&gt; }"]
        Foreign["Foreign { fid: Token, op: Box&lt;FilterCondition&gt; }"]
    end
    
    FilterCondition --> Not
    FilterCondition --> And
    FilterCondition --> Or
    FilterCondition --> Condition
    FilterCondition --> In
    FilterCondition --> VectorExists
    FilterCondition --> GeoLowerThan
    FilterCondition --> GeoBoundingBox
    FilterCondition --> GeoPolygon
    FilterCondition --> Foreign
```

The `Condition` enum represents binary operations on fields:

```mermaid
graph LR
    ConditionEnum["Condition enum"]
    
    subgraph "Comparison Operations"
        GreaterThan["GreaterThan(Token)"]
        GreaterThanOrEqual["GreaterThanOrEqual(Token)"]
        LowerThan["LowerThan(Token)"]
        LowerThanOrEqual["LowerThanOrEqual(Token)"]
        Equal["Equal(Token)"]
        NotEqual["NotEqual(Token)"]
    end
    
    subgraph "Existence Operations"
        Null["Null"]
        Empty["Empty"]
        Exists["Exists"]
    end
    
    subgraph "Range/String Operations"
        Between["Between { from: Token, to: Token }"]
        Contains["Contains { keyword: Token, word: Token }"]
        StartsWith["StartsWith { keyword: Token, word: Token }"]
    end
    
    ConditionEnum --> GreaterThan
    ConditionEnum --> Equal
    ConditionEnum --> Null
    ConditionEnum --> Between
    ConditionEnum --> Contains
```

**Sources:** [crates/filter-parser/src/lib.rs:143-163](), [crates/filter-parser/src/condition.rs:21-35]()

### Parser Architecture and Flow

The parser follows a recursive descent structure that respects operator precedence:

```mermaid
graph TB
    parse_filter["parse_filter()<br/>Entry Point"]
    parse_or["parse_or()<br/>OR Operations<br/>Lowest Precedence"]
    parse_and["parse_and()<br/>AND Operations"]
    parse_not["parse_not()<br/>NOT Operations"]
    parse_primary["parse_primary()<br/>Highest Precedence"]
    
    subgraph "Primary Parsers"
        parse_condition["parse_condition()<br/>Binary Operators"]
        parse_in["parse_in()<br/>IN Operator"]
        parse_exists["parse_exists()<br/>EXISTS Operator"]
        parse_geo["parse_geo_radius()<br/>Geo Functions"]
        parse_vector["parse_vectors_exists()<br/>Vector Filters"]
    end
    
    parse_filter --> parse_or
    parse_or --> parse_and
    parse_and --> parse_not
    parse_not --> parse_primary
    
    parse_primary --> parse_condition
    parse_primary --> parse_in
    parse_primary --> parse_exists
    parse_primary --> parse_geo
    parse_primary --> parse_vector
```

**Key Parser Features:**
- **Depth Limiting:** Maximum filter depth of 150 to prevent stack overflow [crates/filter-parser/src/lib.rs:80]().
- **Operator Precedence:** NOT > AND > OR [crates/filter-parser/src/lib.rs:340-397]().
- **Cut Combinators:** Once certain tokens are recognized (e.g., "IN"), subsequent parsing failures become hard errors using `cut` [crates/filter-parser/src/condition.rs:59-59]().
- **Token Preservation:** The `Token` struct preserves the original `OwnedSpan` and potentially modified fragments [crates/filter-parser/src/lib.rs:193-199]().

**Sources:** [crates/filter-parser/src/lib.rs:340-397](), [crates/filter-parser/src/lib.rs:261-267]()

### Error Handling

The parser provides detailed error messages with position information via the `Error` struct and `ErrorKind` enum.

```mermaid
graph TB
    Error["Error struct"]
    
    subgraph "Error Components"
        Context["context: OwnedSpan<br/>Position in Input"]
        Kind["kind: ErrorKind<br/>Error Type"]
    end
    
    subgraph "ErrorKind Variants"
        ReservedGeo["ReservedGeo(&str)"]
        InvalidPrimary["InvalidPrimary"]
        ReservedKeyword["ReservedKeyword(String)"]
        DepthLimitReached["DepthLimitReached"]
        MissingClosingDelimiter["MissingClosingDelimiter(char)"]
        ExpectedValue["ExpectedValue(ExpectedValueKind)"]
        VectorFilterMissingEmbedder["VectorFilterMissingEmbedder"]
    end
    
    Error --> Context
    Error --> Kind
    Kind --> ReservedGeo
    Kind --> InvalidPrimary
    Kind --> ReservedKeyword
    Kind --> DepthLimitReached
    Kind --> ExpectedValue
    Kind --> VectorFilterMissingEmbedder
```

**Sources:** [crates/filter-parser/src/error.rs:62-110](), [crates/filter-parser/src/error.rs:112-130]()

## Filter Evaluation Engine

The filter evaluation engine in `milli` transforms parsed filter conditions into efficient document bitmap operations using the facet databases.

### Core Evaluation Process

The entry point for evaluation is `IndexFilter::evaluate`, which first validates that all attributes in the filter are configured as filterable.

```mermaid
graph TD
    subgraph "IndexFilter::evaluate() Process"
        ValidateAttrs["Validate Filterable Attributes<br/>filterable_attributes_rules"]
        BuildFieldMap["Build FieldsIdsMap<br/>field name to FieldId"]
        EvaluateCondition["inner_evaluate()<br/>Recursive Evaluation"]
        CombineBitmaps["Combine Document Bitmaps<br/>RoaringBitmap operations"]
    end
    
    subgraph "Condition Evaluation"
        EqualityOp["Equality Operators<br/>= != IN"]
        ComparisonOp["Comparison Operators<br/>< > <= >= TO"]
        ExistenceOp["Existence Operators<br/>EXISTS IS NULL IS EMPTY"]
        StringOp["String Operators<br/>CONTAINS STARTS WITH"]
        LogicalOp["Logical Operators<br/>AND OR NOT"]
    end
    
    subgraph "Data Sources"
        StringFacets["FACET_ID_STRING_DOCIDS<br/>String Facet Values"]
        NumberFacets["facet_id_f64_docids<br/>Numeric Facet Values"]
        SpecialDatabases["null_faceted_documents_ids<br/>empty_faceted_documents_ids<br/>exists_faceted_documents_ids"]
    end
    
    ValidateAttrs --> BuildFieldMap
    BuildFieldMap --> EvaluateCondition
    EvaluateCondition --> CombineBitmaps
    
    EvaluateCondition --> EqualityOp
    EvaluateCondition --> ComparisonOp
    EvaluateCondition --> ExistenceOp
    EvaluateCondition --> StringOp
    EvaluateCondition --> LogicalOp
    
    EqualityOp --> StringFacets
    EqualityOp --> NumberFacets
    ComparisonOp --> NumberFacets
    ComparisonOp --> StringFacets
    ExistenceOp --> SpecialDatabases
```

**Sources:** [crates/milli/src/search/facet/filter/index_filter.rs:43-73](), [crates/milli/src/search/facet/filter/index_filter.rs:75-83](), [crates/milli/src/search/facet/filter/index_filter.rs:20-20]()

### Operator Implementation Details

The `evaluate_operator` function handles different filter conditions by querying appropriate facet databases.

**Equality Operations (`=`, `!=`):**
- Query both string and numeric facet databases via `evaluate_equal` [crates/milli/src/search/facet/filter/index_filter.rs:158-163]().
- Use exact key lookups in `FacetGroupKey` format.

**Range Operations (`<`, `>`, `<=`, `>=`, `TO`):**
- Use `explore_facet_levels` for efficient range traversal [crates/milli/src/search/facet/filter/index_filter.rs:132-152]().
- Leverage facet level hierarchy stored in the databases to skip large document sets.

**Existence Operations (`EXISTS`, `IS NULL`, `IS EMPTY`):**
- Query specialized pre-computed document bitmaps [crates/milli/src/search/facet/filter/index_filter.rs:155-157]().

**Sources:** [crates/milli/src/search/facet/filter/index_filter.rs:75-125](), [crates/milli/src/search/facet/filter/index_filter.rs:127-200]()

## Filterable Attributes Configuration

The `filterable_attributes_rules` system controls which document attributes can be used in filters and which operations are permitted.

### Configuration Structure

The `FilterableAttributesRule` enum allows defining rules either as simple strings (legacy) or as structured patterns with specific feature flags.

```mermaid
graph TB
    FilterableAttributesRule["FilterableAttributesRule enum"]
    
    subgraph "Rule Types"
        Field["Field(String)<br/>Legacy Field Name"]
        Pattern["Pattern(FilterableAttributesPatterns)<br/>Advanced Rule with Features"]
    end
    
    subgraph "FilterableAttributesPatterns"
        AttributePatterns["attribute_patterns: AttributePatterns<br/>Glob Patterns"]
        Features["features: FilterableAttributesFeatures"]
    end
    
    subgraph "FilterableAttributesFeatures"
        FacetSearch["facet_search: bool<br/>Enable facet value searching"]
        FilterFeatures["filter: FilterFeatures<br/>Allowed Filter Operations"]
    end
    
    subgraph "FilterFeatures"
        Equality["equality: bool<br/>Allow = != IN"]
        Comparison["comparison: bool<br/>Allow < > <= >= TO"]
        Empty["empty: bool<br/>Allow IS EMPTY"]
        Null["null: bool<br/>Allow IS NULL"]
        Exists["exists: bool<br/>Allow EXISTS"]
    end
    
    FilterableAttributesRule --> Field
    FilterableAttributesRule --> Pattern
    Pattern --> AttributePatterns
    Pattern --> Features
    Features --> FacetSearch
    Features --> FilterFeatures
    FilterFeatures --> Equality
    FilterFeatures --> Comparison
    FilterFeatures --> Empty
    FilterFeatures --> Null
    FilterFeatures --> Exists
```

**Sources:** [crates/milli/src/filterable_attributes_rules.rs:13-18](), [crates/milli/src/filterable_attributes_rules.rs:88-100](), [crates/milli/src/filterable_attributes_rules.rs:119-135](), [crates/milli/src/filterable_attributes_rules.rs:179-184]()

### Rule Matching and Metadata

Meilisearch caches metadata for every field ID in the `Metadata` struct, which includes the `filterable_attributes_rule_id` that matched the field name.

```mermaid
graph TB
    Metadata["Metadata struct"]
    FieldId["FieldId"]
    Rule["FilterableAttributesRule"]
    
    subgraph "Metadata Content"
        Searchable["searchable: PatternMatch"]
        FilterableId["filterable_attributes_rule_id: (PatternMatch, Option&lt;NonZeroU16&gt;)"]
        Sortable["sortable: PatternMatch"]
    end
    
    Metadata --> Searchable
    Metadata --> FilterableId
    Metadata --> Sortable
    
    FilterableId --> Rule
```

**Sources:** [crates/milli/src/fields_ids_map/metadata.rs:20-44](), [crates/milli/src/fields_ids_map/metadata.rs:175-183]()

## Special Filter Types

### Vector Filters

Vector filters enable querying documents based on the presence or absence of embeddings for specific embedders and fragments. The `parse_vectors` function handles the specific syntax for these filters.

**Supported Vector Filter Types:**
- **Fragment Filters:** `_vectors.embedder.fragments.fragment_name EXISTS`
- **User Provided:** `_vectors.embedder.userProvided EXISTS`
- **Document Template:** `_vectors.embedder.documentTemplate`
- **Regenerate:** `_vectors.embedder.regenerate`

**Sources:** [crates/filter-parser/src/condition.rs:120-180](), [crates/milli/src/search/facet/filter/vector.rs:51-76]()

### Foreign Index Filters

Meilisearch supports filtering based on fields in other indexes (foreign keys). The `index-scheduler` crate handles the resolution of these foreign filters by evaluating them in the target index and mapping the results back to the source index.

1. **Extraction:** `list_foreign_filters()` identifies nested foreign conditions [crates/index-scheduler/src/filter.rs:116-119]().
2. **Evaluation:** The scheduler opens a read transaction on the foreign index and evaluates the filter [crates/index-scheduler/src/filter.rs:171-191]().
3. **Conversion:** The resulting document IDs are mapped to the primary index using the foreign key relationship [crates/index-scheduler/src/filter.rs:215-220]().

**Sources:** [crates/index-scheduler/src/filter.rs:66-101](), [crates/index-scheduler/src/filter.rs:106-160]()

### Geo Filters

Geo filters provide spatial querying capabilities using coordinate-based filtering. The parser supports `_geoRadius`, `_geoBoundingBox`, and `_geoPolygon`.

**Sources:** [crates/filter-parser/src/lib.rs:20-22](), [crates/milli/src/search/facet/filter/index_filter.rs:648-684]()

## Integration with Search Pipeline

Filters are applied early in the search execution to constrain the candidate set of documents.

- **Degraded Search:** If a search hits a deadline, the system ensures that filters are still effectively applied even if ranking is cut short [crates/milli/src/search/new/tests/cutoff.rs:77-95]().
- **Fields Listing:** The `/indexes/{index_uid}/fields` endpoint uses `Metadata` and `FilterableAttributesRule` to report which fields are currently filterable [crates/meilisearch/src/routes/indexes/fields.rs:41-79]().

**Sources:** [crates/milli/src/search/new/tests/cutoff.rs:77-95](), [crates/meilisearch/src/routes/indexes/fields.rs:163-205]()

---

# Page: Vector Search

# Vector Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/index-scheduler/src/processing.rs](crates/index-scheduler/src/processing.rs)
- [crates/index-scheduler/src/scheduler/process_upgrade.rs](crates/index-scheduler/src/scheduler/process_upgrade.rs)
- [crates/index-scheduler/src/upgrade/v1_37.rs](crates/index-scheduler/src/upgrade/v1_37.rs)
- [crates/meilisearch/tests/vector/huggingface.rs](crates/meilisearch/tests/vector/huggingface.rs)
- [crates/milli/src/dynamic_search_rules.rs](crates/milli/src/dynamic_search_rules.rs)
- [crates/milli/src/lib.rs](crates/milli/src/lib.rs)
- [crates/milli/src/progress.rs](crates/milli/src/progress.rs)
- [crates/milli/src/search/hybrid.rs](crates/milli/src/search/hybrid.rs)
- [crates/milli/src/search/mod.rs](crates/milli/src/search/mod.rs)
- [crates/milli/src/search/new/matches/mod_test.rs](crates/milli/src/search/new/matches/mod_test.rs)
- [crates/milli/src/update/index_documents/extract/extract_vector_points.rs](crates/milli/src/update/index_documents/extract/extract_vector_points.rs)
- [crates/milli/src/update/index_documents/extract/mod.rs](crates/milli/src/update/index_documents/extract/mod.rs)
- [crates/milli/src/update/index_documents/mod_test.rs](crates/milli/src/update/index_documents/mod_test.rs)
- [crates/milli/src/update/new/document_change.rs](crates/milli/src/update/new/document_change.rs)
- [crates/milli/src/update/new/extract/vectors/mod.rs](crates/milli/src/update/new/extract/vectors/mod.rs)
- [crates/milli/src/update/upgrade/v1_37.rs](crates/milli/src/update/upgrade/v1_37.rs)
- [crates/milli/src/update/upgrade/v1_45.rs](crates/milli/src/update/upgrade/v1_45.rs)
- [crates/milli/src/vector/embedder/composite.rs](crates/milli/src/vector/embedder/composite.rs)
- [crates/milli/src/vector/embedder/hf.rs](crates/milli/src/vector/embedder/hf.rs)
- [crates/milli/src/vector/embedder/manual.rs](crates/milli/src/vector/embedder/manual.rs)
- [crates/milli/src/vector/embedder/mod.rs](crates/milli/src/vector/embedder/mod.rs)
- [crates/milli/src/vector/embedder/ollama.rs](crates/milli/src/vector/embedder/ollama.rs)
- [crates/milli/src/vector/embedder/openai.rs](crates/milli/src/vector/embedder/openai.rs)
- [crates/milli/src/vector/embedder/rest.rs](crates/milli/src/vector/embedder/rest.rs)
- [crates/milli/src/vector/error.rs](crates/milli/src/vector/error.rs)
- [crates/milli/src/vector/mod.rs](crates/milli/src/vector/mod.rs)
- [crates/milli/src/vector/parsed_vectors.rs](crates/milli/src/vector/parsed_vectors.rs)
- [crates/milli/src/vector/session.rs](crates/milli/src/vector/session.rs)
- [crates/milli/src/vector/store.rs](crates/milli/src/vector/store.rs)

</details>



## Purpose and Scope

This document describes the vector search system in Meilisearch, which enables semantic search capabilities through embedding-based similarity search. The system handles:

- Vector embedding generation from document text using various AI providers
- Storage and indexing of high-dimensional vectors using approximate nearest neighbor (ANN) algorithms
- Semantic search queries using vector similarity
- Hybrid search combining keyword and semantic search

For information about the overall search system architecture including keyword search and ranking, see [Search System](#4). For filter processing that applies to both keyword and semantic search, see [Filter System](#4.2). For federated search across multiple indexes, see [Federated and Multi-Search](#4.4).

## Architecture Overview

The vector search system is implemented primarily in the `milli` crate and consists of several interconnected components:

```mermaid
graph TB
    subgraph "Document Processing"
        DocInput["Document Input"]
        Extractor["vector::extractor<br/>EmbeddingExtractor"]
        Runtime["vector::runtime<br/>RuntimeEmbedders"]
    end
    
    subgraph "Embedding Generation"
        OpenAI["embedder::openai<br/>Embedder"]
        HF["embedder::hf<br/>Embedder"]
        Ollama["embedder::ollama<br/>Embedder"]
        REST["embedder::rest<br/>Embedder"]
        UserProvided["embedder::manual<br/>UserProvided"]
    end
    
    subgraph "Vector Storage"
        VectorStore["vector::store<br/>VectorStore"]
        Arroy["arroy::Database<br/>Angular/BinaryQuantized"]
        Hannoy["hannoy::Database<br/>Cosine/Hamming"]
    end
    
    subgraph "Search Execution"
        SearchQuery["Search API Request"]
        SemanticSearch["Semantic Search<br/>nns_by_vector"]
        HybridSearch["Hybrid Search<br/>Fusion + Reranking"]
    end
    
    DocInput --> Extractor
    Extractor --> Runtime
    Runtime --> OpenAI
    Runtime --> HF
    Runtime --> Ollama
    Runtime --> REST
    Runtime --> UserProvided
    
    OpenAI --> VectorStore
    HF --> VectorStore
    Ollama --> VectorStore
    REST --> VectorStore
    UserProvided --> VectorStore
    
    VectorStore --> Arroy
    VectorStore --> Hannoy
    
    SearchQuery --> SemanticSearch
    SearchQuery --> HybridSearch
    SemanticSearch --> VectorStore
    HybridSearch --> VectorStore
```

**Sources:** [crates/milli/src/vector/mod.rs:1-30](), [crates/milli/src/vector/store.rs:65-72]()

## Vector Storage Backends

Meilisearch supports two vector storage backends for approximate nearest neighbor (ANN) search: **Arroy** (stable, default) and **Hannoy** (experimental). Both backends are accessed through a unified `VectorStore` abstraction.

### VectorStore Abstraction

The `VectorStore` struct provides a backend-agnostic interface for vector operations:

```mermaid
graph LR
    subgraph "VectorStore Structure"
        VS["VectorStore"]
        Backend["backend: VectorStoreBackend"]
        DB["database: hannoy::Database"]
        Index["embedder_index: u8"]
        Quant["quantized: bool"]
    end
    
    VS --> Backend
    VS --> DB
    VS --> Index
    VS --> Quant
    
    Backend --> Arroy["VectorStoreBackend::Arroy"]
    Backend --> Hannoy["VectorStoreBackend::Hannoy"]
    
    Quant --> ArroyQuant["arroy::BinaryQuantizedCosine"]
    Quant --> ArroyAngular["arroy::Angular"]
    Quant --> HannoyHamming["hannoy::distances::Hamming"]
    Quant --> HannoyCosine["hannoy::distances::Cosine"]
```

**Key Operations:**

| Method | Purpose | Lines |
|--------|---------|-------|
| `add_items` | Add embeddings for a document | [crates/milli/src/vector/store.rs:308-335]() |
| `del_items` | Remove all embeddings for a document | [crates/milli/src/vector/store.rs:437-462]() |
| `nns_by_vector` | Find nearest neighbors by vector | [crates/milli/src/vector/store.rs:644-681]() |
| `nns_by_item` | Find nearest neighbors by item ID | [crates/milli/src/vector/store.rs:621-643]() |
| `build_and_quantize` | Build ANN graph indices | [crates/milli/src/vector/store.rs:213-276]() |

**Sources:** [crates/milli/src/vector/store.rs:55-72](), [crates/milli/src/vector/store.rs:308-681]()

### Backend Selection and Quantization

Each embedder can be configured with:

- **Backend**: `VectorStoreBackend::Arroy` (default, stable) or `VectorStoreBackend::Hannoy` (experimental) [crates/milli/src/vector/store.rs:46-53]()
- **Quantization**: Binary quantization for reduced memory usage (trades accuracy for space)

Quantization settings:

| Backend | Non-Quantized Distance | Quantized Distance |
|---------|----------------------|-------------------|
| Arroy | `arroy::distances::Angular` | `arroy::distances::BinaryQuantizedCosine` |
| Hannoy | `hannoy::distances::Cosine` | `hannoy::distances::Hamming` |

**Graph Parameters:**

- **Arroy**: Builds using configurable parameters via `arroy::Writer::builder()`
- **Hannoy**: Uses fixed parameters `HANNOY_M=16`, `HANNOY_M0=32`, `HANNOY_EF_CONSTRUCTION=125` [crates/milli/src/vector/store.rs:13-15]()

**Linear Search Optimization:**

Hannoy automatically switches to linear search for small datasets based on environment variables:
- `MEILI_EXPERIMENTAL_HNSW_LINEAR_BELOW`: Threshold for number of vectors (default: 300,000) [crates/milli/src/vector/store.rs:22-23]()
- `MEILI_EXPERIMENTAL_HNSW_LINEAR_BELOW_RATIO`: Percentage threshold (default: 0.1) [crates/milli/src/vector/store.rs:25-27]()

**Sources:** [crates/milli/src/vector/store.rs:46-53](), [crates/milli/src/vector/store.rs:13-27](), [crates/milli/src/vector/store.rs:213-276]()

### Backend Migration

The system supports converting between backends via `change_backend()`, which rebuilds the ANN graph in the target backend format. [crates/milli/src/vector/store.rs:142-149]() This process is also part of the upgrade path for older Meilisearch versions, specifically from v1.37.0. [crates/milli/src/update/upgrade/v1_37.rs:10-83]()

**Sources:** [crates/milli/src/vector/store.rs:142-149](), [crates/milli/src/update/upgrade/v1_37.rs:10-83]()

## Embedders

Embedders generate vector embeddings from text. Meilisearch supports multiple embedder sources configured per-index through settings.

### Embedder Types

```mermaid
graph TB
    subgraph "Embedder Trait"
        EmbedderTrait["Embedder trait<br/>embed, embed_chunks"]
    end
    
    subgraph "Implementations"
        OpenAI["openai::Embedder<br/>source: openai"]
        HF["hf::Embedder<br/>source: huggingFace"]
        Ollama["ollama::Embedder<br/>source: ollama"]
        REST["rest::Embedder<br/>source: rest"]
        Manual["manual::Embedder<br/>source: userProvided"]
    end
    
    EmbedderTrait --> OpenAI
    EmbedderTrait --> HF
    EmbedderTrait --> Ollama
    EmbedderTrait --> REST
    EmbedderTrait --> Manual
```

**Sources:** [crates/milli/src/vector/embedder/mod.rs]()

### Embedder Configuration

Embedders are configured in index settings under the `embedders` field. Each embedder has a unique name and configuration. [crates/milli/src/vector/settings.rs]()

**Common Configuration Fields:**

| Field | Purpose | Required |
|-------|---------|----------|
| `source` | Embedder type (openai, huggingFace, ollama, rest, userProvided) | Yes |
| `model` | Model identifier | Varies by source |
| `documentTemplate` | Template for extracting text from documents | No |
| `dimensions` | Expected embedding dimensions | Varies by source |
| `binaryQuantized` | Enable binary quantization | No |

**Sources:** [crates/milli/src/vector/settings.rs]()

### HuggingFace Embedder

The `hf::Embedder` uses models from the Hugging Face Hub for local embedding generation. It leverages `candle-core` for tensor operations. [crates/milli/src/vector/embedder/hf.rs:1-10]()

**Key Features:**
- **Model Loading**: Downloads models and tokenizers from Hugging Face Hub. [crates/milli/src/vector/embedder/hf.rs:223-226]()
- **Device Selection**: Prioritizes CUDA if available, otherwise CPU. [crates/milli/src/vector/embedder/hf.rs:212-218]()
- **Pooling Strategies**: Supports Mean, CLS, Max, MeanSqrtLen, LastToken. [crates/milli/src/vector/embedder/hf.rs:171-205]()

**Sources:** [crates/milli/src/vector/embedder/hf.rs:1-226](), [crates/meilisearch/tests/vector/huggingface.rs:7-23]()

### REST Embedder

The REST embedder allows integration with any HTTP-based embedding service using JSON templates. [crates/milli/src/vector/embedder/rest.rs:106-123]()

**Batch Processing:**
The REST embedder supports batching multiple texts in a single request using the `{{..}}` repeat marker. [crates/milli/src/vector/embedder/rest.rs:173-178]()

**Sources:** [crates/milli/src/vector/embedder/rest.rs:106-178]()

### RuntimeEmbedders

The `RuntimeEmbedders` struct manages multiple configured embedders for an index. [crates/milli/src/vector/runtime.rs:10-11]()

**Key Responsibilities:**
1. **Parallel Embedding**: Generates embeddings concurrently (up to `REQUEST_PARALLELISM=40`). [crates/milli/src/vector/mod.rs:24]()
2. **Progress Tracking**: Reports progress via `EmbedderStats`. [crates/milli/src/progress.rs:26-42]()

**Sources:** [crates/milli/src/vector/runtime.rs](), [crates/milli/src/vector/mod.rs:24](), [crates/milli/src/progress.rs:26-42]()

## Search Execution

Vector search operates in semantic, keyword, or hybrid modes.

### Semantic Search

Semantic search finds documents by vector similarity using `nns_by_vector`. [crates/milli/src/vector/store.rs:644-681]()

**Execution Steps:**
1. **ANN Search**: `VectorStore::nns_by_vector()` finds nearest neighbors. [crates/milli/src/vector/store.rs:644-681]()
2. **Distance Scoring**: Cosine similarity converted to scores. [crates/milli/src/search/mod.rs:44-50]()

**Sources:** [crates/milli/src/vector/store.rs:644-681](), [crates/milli/src/search/mod.rs:44-50]()

### Hybrid Search

Hybrid search combines keyword and semantic results using weighted fusion. [crates/milli/src/search/hybrid.rs:102-111]()

**Fusion Logic:**
- **Weighted Combination**: `score = (1 - semanticRatio) * keywordScore + semanticRatio * semanticScore`. [crates/milli/src/search/hybrid.rs:47-53]()
- **Pin Management**: Pinned documents are extracted before merging organic results. [crates/milli/src/search/hybrid.rs:118-134]()

**Sources:** [crates/milli/src/search/hybrid.rs:47-134]()

### Similar Document Search

The `/similar` endpoint finds documents similar to a source document ID. [crates/milli/src/search/similar.rs]()

**Execution:**
1. Retrieves stored embeddings for the source document.
2. Calls `VectorStore::nns_by_item()` with the document's item ID. [crates/milli/src/vector/store.rs:621-643]()

**Sources:** [crates/milli/src/vector/store.rs:621-643](), [crates/milli/src/search/similar.rs]()

## Document Indexing Pipeline

### Extraction Process

The `EmbeddingExtractor` coordinates vector generation during indexing. [crates/milli/src/update/new/extract/vectors/mod.rs:36-43]()

1. **Document Template**: Extracts text for embedding. [crates/milli/src/vector/extractor.rs:24-27]()
2. **Parallel Embedding**: Sends batches to providers (up to 40 concurrent). [crates/milli/src/vector/mod.rs:24]()
3. **Storage**: Vectors stored via `VectorStore::add_items()`. [crates/milli/src/vector/store.rs:308-335]()

**Sources:** [crates/milli/src/update/new/extract/vectors/mod.rs:36-109](), [crates/milli/src/vector/store.rs:308-335](), [crates/milli/src/vector/mod.rs:24]()

### Graph Building

After insertion, ANN graphs are built using `build_and_quantize()`. [crates/milli/src/vector/store.rs:213-276]()

**Hannoy Parameters:**
- `HANNOY_M=16`, `HANNOY_M0=32`, `HANNOY_EF_CONSTRUCTION=125`. [crates/milli/src/vector/store.rs:13-15]()

**Sources:** [crates/milli/src/vector/store.rs:213-276](), [crates/milli/src/vector/store.rs:13-15]()

## Error Handling and Stats

### Error Tracking

Embedding errors are tracked via `EmbedderStats`. [crates/milli/src/progress.rs:26-42]()

**EmbedderStats Fields:**
- `total_count`: Total requests made. [crates/milli/src/progress.rs:28]()
- `errors`: Count and last error message. [crates/milli/src/progress.rs:27]()

**Sources:** [crates/milli/src/progress.rs:26-42]()

### Progress Reporting

Vector operations report progress through the `Progress` system. [crates/milli/src/progress.rs:20-22]()

**Key Steps:**
- "generating embeddings" (atomic counter). [crates/milli/src/progress.rs:252-254]()
- "building vector index" (reported from arroy/hannoy). [crates/milli/src/progress.rs:181-186]()

**Sources:** [crates/milli/src/progress.rs:20-254](), [crates/index-scheduler/src/processing.rs:9-56]()

---

# Page: Federated and Multi-Search

# Federated and Multi-Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/meilisearch/src/documents_retrieval/mod.rs](crates/meilisearch/src/documents_retrieval/mod.rs)
- [crates/meilisearch/src/personalization/mod.rs](crates/meilisearch/src/personalization/mod.rs)
- [crates/meilisearch/src/routes/indexes/facet_search.rs](crates/meilisearch/src/routes/indexes/facet_search.rs)
- [crates/meilisearch/src/routes/indexes/search.rs](crates/meilisearch/src/routes/indexes/search.rs)
- [crates/meilisearch/src/routes/multi_search.rs](crates/meilisearch/src/routes/multi_search.rs)
- [crates/meilisearch/src/search/federated/mod.rs](crates/meilisearch/src/search/federated/mod.rs)
- [crates/meilisearch/src/search/federated/network.rs](crates/meilisearch/src/search/federated/network.rs)
- [crates/meilisearch/src/search/federated/network/community_edition.rs](crates/meilisearch/src/search/federated/network/community_edition.rs)
- [crates/meilisearch/src/search/federated/network/enterprise_edition.rs](crates/meilisearch/src/search/federated/network/enterprise_edition.rs)
- [crates/meilisearch/src/search/federated/perform.rs](crates/meilisearch/src/search/federated/perform.rs)
- [crates/meilisearch/src/search/federated/types.rs](crates/meilisearch/src/search/federated/types.rs)
- [crates/meilisearch/src/search/hydration.rs](crates/meilisearch/src/search/hydration.rs)
- [crates/meilisearch/src/search/mod.rs](crates/meilisearch/src/search/mod.rs)
- [crates/meilisearch/tests/search/document_join.rs](crates/meilisearch/tests/search/document_join.rs)
- [crates/meilisearch/tests/search/errors.rs](crates/meilisearch/tests/search/errors.rs)
- [crates/meilisearch/tests/search/facet_search.rs](crates/meilisearch/tests/search/facet_search.rs)
- [crates/meilisearch/tests/search/filters.rs](crates/meilisearch/tests/search/filters.rs)
- [crates/meilisearch/tests/search/mod.rs](crates/meilisearch/tests/search/mod.rs)
- [crates/meilisearch/tests/search/multi/mod.rs](crates/meilisearch/tests/search/multi/mod.rs)
- [crates/meilisearch/tests/search/multi/proxy.rs](crates/meilisearch/tests/search/multi/proxy.rs)
- [crates/milli/src/search/facet/search.rs](crates/milli/src/search/facet/search.rs)
- [crates/milli/src/value_paths_visitor.rs](crates/milli/src/value_paths_visitor.rs)
- [crates/permissive-json-pointer/src/lib.rs](crates/permissive-json-pointer/src/lib.rs)
- [crates/permissive-json-pointer/src/lib_test.rs](crates/permissive-json-pointer/src/lib_test.rs)

</details>



## Purpose and Scope

This document describes Meilisearch's federated and multi-search capabilities, which allow executing multiple search queries in a single HTTP request and optionally merging their results into a unified ranked list. Multi-search can operate in two modes: **non-federated** (returning separate results per query) and **federated** (merging results across queries). Federated search supports cross-index searching, weighted result merging, result personalization via external services, and remote instance querying (Enterprise Edition).

For information about single-index search execution, see [Search Query Processing](#4.1). For vector search specifics, see [Vector Search](#4.3). For network topology management in Enterprise Edition, see [Enterprise Edition](#1.3).

## Multi-Search vs Federated Search

Multi-search serves as an umbrella feature with two distinct operational modes:

**Non-Federated Multi-Search**: Executes multiple independent queries and returns their results as separate arrays. Each query operates on its specified index with its own parameters, and results are not combined. This mode is useful for fetching data from multiple indexes in a single HTTP round-trip without result merging.

**Federated Search**: Executes multiple queries and merges their results into a single ranked list. Results are combined using weighted scoring, with documents deduplicated by primary key. This mode enables cross-index search scenarios where results from different indexes should be ranked together.

The mode is determined by the presence of the `federation` field in the request body:

| Field | Mode | Response Structure |
|-------|------|-------------------|
| `federation: null` | Non-Federated | `{ results: [SearchResult, ...] }` |
| `federation: { ... }` | Federated | `FederatedSearchResult` |

**Sources**: [crates/meilisearch/src/routes/multi_search.rs:149-156](), [crates/meilisearch/src/search/federated/types.rs:155-170]()

## Request Structure

```mermaid
graph TB
    subgraph "FederatedSearch Request"
        FS["FederatedSearch (crates/meilisearch/src/search/federated/types.rs)"]
        QA["queries: Vec&lt;SearchQueryWithIndex&gt;"]
        FED["federation: Option&lt;Federation&gt;"]
    end
    
    subgraph "SearchQueryWithIndex"
        IU["index_uid: IndexUid"]
        Q["q, vector, hybrid, filter, ..."]
        FO["federation_options: Option&lt;FederationOptions&gt;"]
    end
    
    subgraph "Federation Config"
        LIM["limit, offset, page, hits_per_page"]
        FBI["facets_by_index: BTreeMap"]
        MF["merge_facets: Option&lt;MergeFacets&gt;"]
        PERS["personalize: Option&lt;Personalize&gt;"]
    end
    
    subgraph "FederationOptions Per-Query"
        W["weight: Weight (f64)"]
        R["remote: Option&lt;String&gt;"]
        QP["query_position: Option&lt;usize&gt;"]
    end
    
    FS --> QA
    FS --> FED
    QA --> IU
    QA --> Q
    QA --> FO
    FED --> LIM
    FED --> FBI
    FED --> MF
    FED --> PERS
    FO --> W
    FO --> R
    FO --> QP
```

### Core Request Types

**FederatedSearch** [crates/meilisearch/src/search/federated/types.rs:166-170]():
- `queries`: Array of `SearchQueryWithIndex` objects, each targeting a specific index.
- `federation`: Optional configuration controlling result merging behavior.

**SearchQueryWithIndex** [crates/meilisearch/src/search/mod.rs:598-705]():
- Contains standard search parameters (`q`, `vector`, `hybrid`, `filter`, etc.).
- Includes `index_uid` to specify the target index [crates/meilisearch/src/search/mod.rs:600]().
- Includes `federation_options` for per-query controls [crates/meilisearch/src/search/mod.rs:604]().

**Federation** [crates/meilisearch/src/search/federated/types.rs:94-128]():
- Controls global pagination: `limit`, `offset`, `page`, `hits_per_page`.
- `facets_by_index`: Maps index UIDs to facet names to retrieve for that index.
- `merge_facets`: Configuration for combining facet distributions.
- `personalize`: Optional [Personalize] structure containing `user_context` for Rerank services [crates/meilisearch/src/search/mod.rs:79-85]().

**FederationOptions** [crates/meilisearch/src/search/federated/types.rs:43-59]():
- `weight`: Multiplier applied to scores from this query (default: 1.0) [crates/meilisearch/src/search/federated/types.rs:27]().
- `remote`: Name of remote instance for Enterprise sharding [crates/meilisearch/src/search/federated/types.rs:54]().

**Sources**: [crates/meilisearch/src/search/mod.rs:598-705](), [crates/meilisearch/src/search/federated/types.rs:43-170]()

## HTTP Endpoint

The `/multi-search` endpoint accepts POST requests handled by `multi_search_with_post` [crates/meilisearch/src/routes/multi_search.rs:149]().

**Authorization**: Each query is validated independently. API keys must have search permissions for all referenced indexes. Tenant token rules are applied to each query's filter by `add_search_rules` [crates/meilisearch/src/routes/multi_search.rs:197]().

**Sources**: [crates/meilisearch/src/routes/multi_search.rs:149-320]()

## Query Partitioning

Meilisearch partitions queries to ensure consistent read transactions and manage remote instance communication.

```mermaid
graph TB
    subgraph "Partitioning Process (perform_federated_search)"
        INPUT["queries: Vec&lt;SearchQueryWithIndex&gt;"]
        PQ["PartitionedQueries (crates/meilisearch/src/search/federated/perform.rs)"]
        
        subgraph "Logic"
            CHK_NET["query.use_network?"]
            CHK_REM["federation_options.remote?"]
        end
        
        LOCAL["local_queries_by_index: BTreeMap&lt;String, Vec&lt;QueryByIndex&gt;&gt;"]
        REMOTE["remote_queries_by_host: BTreeMap&lt;String, (Remote, Vec&lt;SearchQueryWithIndex&gt;)&gt;"]
    end
    
    INPUT --> Logic
    Logic -->|"Local"| LOCAL
    Logic -->|"Remote Host"| REMOTE
    Logic -->|"Network Sharding"| REMOTE
```

### PartitionedQueries Structure

The `PartitionedQueries` struct [crates/meilisearch/src/search/federated/perform.rs:634-638]() groups queries:
- `local_queries_by_index`: Grouped by `IndexUid` to share a single read transaction.
- `remote_queries_by_host`: Grouped by host to bundle queries into single remote HTTP requests.

### Partitioning Logic

1. **Handle `use_network`**: If `use_network` is true, `network_partition` splits the query across all remotes in the network [crates/meilisearch/src/search/federated/network.rs:6-99]().
2. **Handle `remote`**: If `federation_options.remote` is set, the query is assigned to that host [crates/meilisearch/src/search/federated/perform.rs:750]().
3. **Handle Local**: Queries with no remote or matching the local instance name are grouped in `local_queries_by_index` [crates/meilisearch/src/search/federated/perform.rs:727-731]().

**Sources**: [crates/meilisearch/src/search/federated/perform.rs:634-777](), [crates/meilisearch/src/search/federated/network.rs:6-99]()

## Execution Flow

### Local Execution

Local queries are executed via `SearchByIndex` [crates/meilisearch/src/search/federated/perform.rs:127]().
- **Consistency**: All queries targeting the same index use the same `RoTxn` (Read Transaction) [crates/meilisearch/src/search/federated/perform.rs:143]().
- **Search Logic**: For each query, the system determines the `SearchKind` (Keyword, Semantic, or Hybrid) and calls `perform_search` [crates/meilisearch/src/routes/indexes/search.rs:475]().

### Remote Execution (Enterprise)

Remote queries are handled by `RemoteSearch` [crates/meilisearch/src/search/federated/perform.rs:779]().
- **Async Tasks**: For each remote host, a tokio task is spawned to perform the request [crates/meilisearch/src/search/federated/perform.rs:827]().
- **Proxying**: The system uses `proxy_search` [crates/meilisearch/src/search/federated/proxy.rs:39]() which adds the `Meili-Proxy-Search` header to prevent infinite recursion.

### Result Personalization (Reranking)

If `federation.personalize` is provided, the system uses the `CohereService` [crates/meilisearch/src/personalization/mod.rs:59]() to rerank merged results.
- **Service**: The service calls Cohere's Rerank API with the `user_context` and search query [crates/meilisearch/src/personalization/mod.rs:74-132]().
- **Deadline**: Reranking respects the search deadline; if exceeded, it returns the original results [crates/meilisearch/src/personalization/mod.rs:81-85]().

**Sources**: [crates/meilisearch/src/search/federated/perform.rs:127-168](), [crates/meilisearch/src/personalization/mod.rs:59-132](), [crates/meilisearch/src/search/federated/proxy.rs:39-45]()

## Result Merging

Results from all local and remote sources are merged using a weighted scoring algorithm.

### Weighted Score Comparison

Ranking is performed by `weighted_scores::compare` [crates/meilisearch/src/search/federated/weighted_scores.rs:1-50]().
1. **Global Score**: Hits from each query have a relevance score.
2. **Weight**: The score is multiplied by the query's `weight` [crates/meilisearch/src/search/federated/types.rs:50]().
3. **Tie-breaking**: If weighted scores are equal, the system uses detailed score components (`ScoreDetails`) and finally the query's position in the request [crates/meilisearch/src/search/federated/weighted_scores.rs:26-48]().

### Merge Algorithm

`merge_index_global_results` [crates/meilisearch/src/search/federated/perform.rs:355]() uses `itertools::kmerge_by` to combine sorted streams of hits from different sources while respecting global pagination (offset and limit).

**Sources**: [crates/meilisearch/src/search/federated/weighted_scores.rs:1-50](), [crates/meilisearch/src/search/federated/perform.rs:355-386]()

## Facet Merging

When multiple indexes return facets, they are combined into a single distribution.

### Merge Process

The `merge` method in `FederatedFacets` [crates/meilisearch/src/search/federated/types.rs:347]() handles the combination:
1. **Counts**: Sums counts for the same facet value across different indexes.
2. **Sorting**: Uses `FacetOrder` [crates/meilisearch/src/search/federated/types.rs:310]() to determine if the combined distribution should be sorted by count (descending) or name (ascending).
3. **Limit**: Applies `max_values_per_facet` from `MergeFacets` [crates/meilisearch/src/search/federated/types.rs:157]().

**Sources**: [crates/meilisearch/src/search/federated/types.rs:310-440](), [crates/meilisearch/src/search/federated/perform.rs:236-239]()

## Response Structure

### FederatedSearchResult

The response [crates/meilisearch/src/search/federated/types.rs:173-220]() includes:
- `hits`: Merged and ranked documents.
- `_federation`: Metadata on each hit (indexUid, queriesPosition) [crates/meilisearch/src/search/federated/types.rs:30-38]().
- `facetDistribution`: Merged facets.
- `metadata`: Array of `SearchMetadata` providing context for each query (primary keys, remotes) [crates/meilisearch/src/search/federated/types.rs:248-267]().

**Sources**: [crates/meilisearch/src/search/federated/types.rs:173-267]()

## Validation and Error Handling

| Error Code | Cause |
|------------|-------|
| `invalid_multi_search_weight` | Weight is negative [crates/meilisearch/src/search/federated/types.rs:75](). |
| `index_not_found` | One of the target indexes does not exist [crates/meilisearch/tests/search/errors.rs:16](). |
| `feature_not_enabled` | Using `remote` or `queryPosition` without `network` experimental feature [crates/meilisearch/tests/search/multi/proxy.rs:31-52](). |
| `remote_could_not_send_request` | Network failure during remote search [crates/meilisearch/src/personalization/mod.rs:48](). |

**Sources**: [crates/meilisearch/src/search/federated/types.rs:71-81](), [crates/meilisearch/tests/search/multi/proxy.rs:12-58](), [crates/meilisearch/src/personalization/mod.rs:40-57]()

---

# Page: Task Management

# Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dump/src/lib.rs](crates/dump/src/lib.rs)
- [crates/index-scheduler/src/dump.rs](crates/index-scheduler/src/dump.rs)
- [crates/index-scheduler/src/insta_snapshot.rs](crates/index-scheduler/src/insta_snapshot.rs)
- [crates/index-scheduler/src/lib.rs](crates/index-scheduler/src/lib.rs)
- [crates/index-scheduler/src/scheduler/autobatcher.rs](crates/index-scheduler/src/scheduler/autobatcher.rs)
- [crates/index-scheduler/src/scheduler/autobatcher_test.rs](crates/index-scheduler/src/scheduler/autobatcher_test.rs)
- [crates/index-scheduler/src/scheduler/create_batch.rs](crates/index-scheduler/src/scheduler/create_batch.rs)
- [crates/index-scheduler/src/scheduler/mod.rs](crates/index-scheduler/src/scheduler/mod.rs)
- [crates/index-scheduler/src/scheduler/process_batch.rs](crates/index-scheduler/src/scheduler/process_batch.rs)
- [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs](crates/index-scheduler/src/scheduler/process_snapshot_creation.rs)
- [crates/index-scheduler/src/test_utils.rs](crates/index-scheduler/src/test_utils.rs)
- [crates/index-scheduler/src/utils.rs](crates/index-scheduler/src/utils.rs)
- [crates/meilisearch-types/src/task_view.rs](crates/meilisearch-types/src/task_view.rs)
- [crates/meilisearch/src/lib.rs](crates/meilisearch/src/lib.rs)

</details>



## Purpose and Scope

Task Management in Meilisearch provides an asynchronous, queued execution system for all operations that modify indexes or system state. This document covers the complete task lifecycle from creation through execution, including task registration, queue persistence, batching strategies, and progress tracking.

For information about the Index Scheduler architecture that orchestrates task management, see [Index Scheduler](#2.2). For details on specific batch processing implementations, see [Batch Processing](#5.2). For task queue and batching internals, see [Task Queue and Batching](#5.1).

---

## Task Structure and Types

### Task Data Model

Tasks are represented by the `Task` struct which contains all metadata and processing state:

```mermaid
classDiagram
    class Task {
        +TaskId uid
        +Option~BatchId~ batch_uid
        +KindWithContent kind
        +Status status
        +Option~TaskId~ canceled_by
        +Option~Details~ details
        +Option~ResponseError~ error
        +OffsetDateTime enqueued_at
        +Option~OffsetDateTime~ started_at
        +Option~OffsetDateTime~ finished_at
        +Option~DbTaskNetwork~ network
    }
    
    class KindWithContent {
        <<enumeration>>
        DocumentAdditionOrUpdate
        DocumentDeletion
        DocumentDeletionByFilter
        DocumentEdition
        DocumentClear
        SettingsUpdate
        IndexCreation
        IndexDeletion
        IndexUpdate
        IndexSwap
        TaskCancelation
        TaskDeletion
        SnapshotCreation
        DumpCreation
        Export
        UpgradeDatabase
        IndexCompaction
        NetworkTopologyChange
    }
    
    class Status {
        <<enumeration>>
        Enqueued
        Processing
        Succeeded
        Failed
        Canceled
    }
    
    Task --> KindWithContent
    Task --> Status
```

**Sources:** [crates/meilisearch-types/src/task_view.rs:109-125](), [crates/index-scheduler/src/lib.rs:42-43](), [crates/index-scheduler/src/scheduler/create_batch.rs:9-16]()

### Task Kinds

Each task has a `KindWithContent` variant that determines its behavior and the data it carries:

| Kind | Purpose | Key Fields |
|------|---------|------------|
| `DocumentAdditionOrUpdate` | Add or update documents to index | `primary_key`, `method`, `documents_count`, `allow_index_creation` |
| `DocumentDeletion` | Delete documents by ID | `documents_ids` |
| `DocumentDeletionByFilter` | Delete documents by filter | `filter_expr` |
| `DocumentEdition` | Edit documents by function | `filter_expr`, `context`, `function` |
| `DocumentClear` | Clear all documents from an index | - |
| `SettingsUpdate` | Update index settings | `new_settings`, `is_deletion`, `allow_index_creation` |
| `IndexCreation` | Create new index | `primary_key` |
| `IndexDeletion` | Delete index | - |
| `IndexUpdate` | Update index metadata | `primary_key`, `uid` |
| `IndexSwap` | Swap two indexes | `swaps: Vec<IndexSwap>` |
| `TaskCancelation` | Cancel running tasks | `query`, `tasks` |
| `TaskDeletion` | Delete finished tasks | `query`, `tasks` |
| `SnapshotCreation` | Create database snapshot | - |
| `DumpCreation` | Export all data | `keys`, `instance_uid` |
| `Export` | Export to remote instance | `url`, `api_key`, `payload_size`, `indexes` |
| `UpgradeDatabase` | Upgrade database to new version | `from` |
| `IndexCompaction` | Compact an index | `index_uid` |

**Sources:** [crates/dump/src/lib.rs:106-171](), [crates/index-scheduler/src/scheduler/create_batch.rs:16-71]()

---

## Task Lifecycle

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> Enqueued: register()
    Enqueued --> Processing: create_next_batch()
    Processing --> Succeeded: process_batch() success
    Processing --> Failed: process_batch() error
    Processing --> Canceled: cancel_matched_tasks()
    Enqueued --> Canceled: cancel_matched_tasks()
    Succeeded --> [*]
    Failed --> [*]
    Canceled --> [*]
```

**Task Status Lifecycle:**

1. **Enqueued**: Task is registered and persisted to the queue database but not yet started.
2. **Processing**: Task is part of an active batch being executed by the scheduler.
3. **Succeeded**: Task completed successfully with its desired outcome.
4. **Failed**: Task encountered an error during execution.
5. **Canceled**: Task was explicitly canceled before or during execution.

**Sources:** [crates/meilisearch-types/src/task_view.rs:45](), [crates/index-scheduler/src/scheduler/process_batch.rs:88-119]()

### Critical Timestamps

Each task tracks three timestamps that define its lifecycle:

- `enqueued_at`: Set when task is first registered.
- `started_at`: Set when batch processing begins in `process_batch()`.
- `finished_at`: Set when batch completes (success, failure, or cancellation).

**Sources:** [crates/index-scheduler/src/utils.rs:141-148](), [crates/index-scheduler/src/utils.rs:91-102]()

---

## Task Registration

### Registration Flow

```mermaid
sequenceDiagram
    participant API as HTTP API Route
    participant IS as IndexScheduler
    participant Queue as Queue (LMDB)
    participant Waker as Scheduler Waker
    participant Thread as Scheduler Thread
    
    API->>IS: register(kind, task_id, dry_run)
    IS->>IS: Check queue size (40% threshold)
    IS->>Queue: Write txn
    IS->>Queue: Assign TaskId & persist
    IS->>Queue: Update status/kind/time indexes
    IS->>Queue: Commit txn
    Queue-->>IS: Task persisted
    IS->>Waker: send(ModifiedTasks::StartProcessing)
    Waker->>Thread: Wake up loop
    IS-->>API: Return Task
```

**Sources:** [crates/index-scheduler/src/lib.rs:764-839](), [crates/index-scheduler/src/scheduler/mod.rs:132-134]()

### Queue Size Management

The scheduler enforces a 40% utilization threshold to prevent queue exhaustion:

```rust
const TASK_SCHEDULER_SIZE_THRESHOLD_PERCENT_INT: u64 = 40;

if (self.env.non_free_pages_size()? * 100) / self.env.info().map_size as u64
    > TASK_SCHEDULER_SIZE_THRESHOLD_PERCENT_INT
{
    return Err(Error::NoSpaceLeftInTaskQueue);
}
```

**Sources:** [crates/index-scheduler/src/lib.rs:103](), [crates/index-scheduler/src/lib.rs:798-804]()

---

## Task Queue Persistence

### LMDB Database Structure

The task queue is implemented using multiple LMDB databases for efficient querying:

```mermaid
graph TB
    subgraph "Task Queue Databases (TaskQueue)"
        AllTasks["all_tasks<br/>Database&lt;BEU32, SerdeJson&lt;Task&gt;&gt;"]
        Status["status<br/>Database&lt;Status, RoaringBitmap&gt;"]
        Kind["kind<br/>Database&lt;Kind, RoaringBitmap&gt;"]
        IndexTasks["index_tasks<br/>Database&lt;Str, RoaringBitmap&gt;"]
        CanceledBy["canceled_by<br/>Database&lt;BEU32, RoaringBitmap&gt;"]
        EnqueuedAt["enqueued_at<br/>Database&lt;BEI128, RoaringBitmap&gt;"]
        StartedAt["started_at<br/>Database&lt;BEI128, RoaringBitmap&gt;"]
        FinishedAt["finished_at<br/>Database&lt;BEI128, RoaringBitmap&gt;"]
    end
```

**Sources:** [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:33-42](), [crates/index-scheduler/src/insta_snapshot.rs:74-108]()

---

## Batching Strategy

### Autobatching Concept

Meilisearch combines multiple compatible tasks into batches. The autobatcher analyzes the task queue and creates batches according to type-specific rules.

**Autobatching Rules:**
- Tasks must affect the same index (usually).
- Task types must be compatible (e.g., multiple document additions can batch).
- Respects `max_number_of_batched_tasks` and `batched_tasks_size_limit` configuration.

**Sources:** [crates/index-scheduler/src/scheduler/autobatcher.rs:1-6](), [crates/index-scheduler/src/scheduler/mod.rs:52-59]()

### Batch Creation

The `create_next_batch()` method implements the decision logic for finding work. For details, see [Task Queue and Batching](#5.1).

---

## Task Processing

### The Scheduler Tick Loop

The scheduler runs in a dedicated thread executing a continuous `tick()` loop.

**Sources:** [crates/index-scheduler/src/lib.rs:10-18](), [crates/index-scheduler/src/scheduler/mod.rs:168-193]()

### Progress Tracking

Tasks report progress through a hierarchical `Progress` system.

```mermaid
graph TB
    BatchProgress["BatchProgress"]
    AtomicTaskStep["AtomicTaskStep"]
    AtomicBatchStep["AtomicBatchStep"]
    
    BatchProgress --> AtomicTaskStep
    BatchProgress --> AtomicBatchStep
```

**Sources:** [crates/index-scheduler/src/processing.rs:1-20](), [crates/index-scheduler/src/utils.rs:150-165]()

---

## Export and Dump System

Meilisearch supports exporting data via Dumps and Exports.

- **Dumps**: A full archive of the instance state, used for version upgrades and backups.
- **Exports**: Streaming data to remote Meilisearch instances.
- **Snapshots**: Point-in-time LMDB environment copies.

For details, see [Export and Dump System](#5.3).

**Sources:** [crates/index-scheduler/src/scheduler/process_dump_creation.rs](), [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:81-103](), [crates/dump/src/lib.rs:25-30]()

---

## Webhooks

The system can notify external services upon task completion.

- **CLI Configuration**: `--task-webhook-url` and `--task-webhook-authorization-header`.
- **Dynamic Configuration**: Configurable via the API.

For details, see [Webhooks](#5.4).

**Sources:** [crates/index-scheduler/src/lib.rs:130-133](), [crates/index-scheduler/src/lib.rs:82]()

---

# Page: Task Queue and Batching

# Task Queue and Batching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dump/src/lib.rs](crates/dump/src/lib.rs)
- [crates/index-scheduler/src/dump.rs](crates/index-scheduler/src/dump.rs)
- [crates/index-scheduler/src/insta_snapshot.rs](crates/index-scheduler/src/insta_snapshot.rs)
- [crates/index-scheduler/src/lib.rs](crates/index-scheduler/src/lib.rs)
- [crates/index-scheduler/src/queue/mod.rs](crates/index-scheduler/src/queue/mod.rs)
- [crates/index-scheduler/src/queue/test.rs](crates/index-scheduler/src/queue/test.rs)
- [crates/index-scheduler/src/scheduler/autobatcher.rs](crates/index-scheduler/src/scheduler/autobatcher.rs)
- [crates/index-scheduler/src/scheduler/autobatcher_test.rs](crates/index-scheduler/src/scheduler/autobatcher_test.rs)
- [crates/index-scheduler/src/scheduler/create_batch.rs](crates/index-scheduler/src/scheduler/create_batch.rs)
- [crates/index-scheduler/src/scheduler/mod.rs](crates/index-scheduler/src/scheduler/mod.rs)
- [crates/index-scheduler/src/scheduler/process_batch.rs](crates/index-scheduler/src/scheduler/process_batch.rs)
- [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs](crates/index-scheduler/src/scheduler/process_snapshot_creation.rs)
- [crates/index-scheduler/src/test_utils.rs](crates/index-scheduler/src/test_utils.rs)
- [crates/index-scheduler/src/utils.rs](crates/index-scheduler/src/utils.rs)
- [crates/meilisearch-types/src/task_view.rs](crates/meilisearch-types/src/task_view.rs)
- [crates/meilisearch-types/src/tasks/mod.rs](crates/meilisearch-types/src/tasks/mod.rs)
- [crates/meilisearch/src/lib.rs](crates/meilisearch/src/lib.rs)
- [crates/meilisearch/src/routes/tasks_test.rs](crates/meilisearch/src/routes/tasks_test.rs)
- [crates/meilisearch/tests/batches/errors.rs](crates/meilisearch/tests/batches/errors.rs)
- [crates/meilisearch/tests/integration.rs](crates/meilisearch/tests/integration.rs)
- [crates/meilisearch/tests/network/mod.rs](crates/meilisearch/tests/network/mod.rs)
- [crates/meilisearch/tests/tasks/errors.rs](crates/meilisearch/tests/tasks/errors.rs)

</details>



This page describes how tasks are registered, queued, and batched for execution in Meilisearch's `IndexScheduler`. It covers the queue persistence mechanism, autobatching logic, priority rules, and the continuous scheduler loop that processes tasks.

## Overview

The task queue and batching system orchestrates all asynchronous operations in Meilisearch. When API requests create tasks (document additions, settings updates, index creation, etc.), these tasks are registered in a persistent queue, potentially combined with compatible tasks through autobatching, and then processed by a dedicated scheduler thread.

```mermaid
graph TB
    subgraph "API Layer"
        API1["POST /documents"]
        API2["PATCH /settings"]
        API3["POST /indexes"]
    end
    
    subgraph "Task Registration"
        Register["IndexScheduler::register()"]
        TaskID["Assign TaskId"]
        Persist["Queue::register()"]
    end
    
    subgraph "LMDB Queue Database"
        AllTasks["all_tasks Database"]
        Status["status Database"]
        Kind["kind Database"]
        IndexTasks["index_tasks Database"]
    end
    
    subgraph "Scheduler Thread Loop"
        WakeUp["wake_up Receiver"]
        Tick["tick() iteration"]
        CreateBatch["create_next_batch()"]
        ProcessBatch["process_batch()"]
    end
    
    subgraph "Autobatching Engine"
        AutoBatcher["autobatch() logic"]
        Limits["max_number_of_batched_tasks"]
    end
    
    API1 & API2 & API3 --> Register
    Register --> TaskID
    TaskID --> Persist
    Persist --> AllTasks
    Persist --> Status
    Persist --> Kind
    Persist --> IndexTasks
    Persist --> WakeUp
    WakeUp --> Tick
    Tick --> CreateBatch
    CreateBatch --> AutoBatcher
    AutoBatcher --> Limits
    CreateBatch --> ProcessBatch
```

**Task Queue and Batching Architecture**

Sources: [crates/index-scheduler/src/lib.rs:4-22](), [crates/index-scheduler/src/scheduler/mod.rs:154-168]()

## Core Data Structures

The task queue system is built around several key structures in the `index-scheduler` crate:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `IndexScheduler` | Main coordinator for task management | [crates/index-scheduler/src/lib.rs:174-233]() |
| `Queue` | Persistent task queue with LMDB databases | [crates/index-scheduler/src/queue/mod.rs:25-50]() |
| `Scheduler` | Scheduler loop configuration and state | [crates/index-scheduler/src/scheduler/mod.rs:42-83]() |
| `ProcessingTasks` | Tracks currently executing tasks | [crates/index-scheduler/src/processing.rs:1-50]() |
| `Task` | Individual task with metadata | [crates/meilisearch-types/src/tasks/mod.rs:98-115]() |

### IndexScheduler Structure

The `IndexScheduler` contains the following key components:

- **`env`**: The LMDB environment which the DBs are associated with [crates/index-scheduler/src/lib.rs:176]().
- **`queue`**: The `Queue` instance managing task persistence [crates/index-scheduler/src/lib.rs:209]().
- **`processing_tasks`**: Arc-wrapped `ProcessingTasks` tracking in-flight operations [crates/index-scheduler/src/lib.rs:179]().
- **`scheduler`**: The `Scheduler` configuration and waker handles [crates/index-scheduler/src/lib.rs:210]().

Sources: [crates/index-scheduler/src/lib.rs:174-233]()

## Task Registration

Tasks enter the system through the `IndexScheduler::register()` method.

```mermaid
sequenceDiagram
    participant API as "API Route Handler"
    participant IS as "IndexScheduler::register()"
    participant Queue as "Queue::register()"
    participant LMDB as "LMDB (heed)"
    participant Scheduler as "Scheduler Thread"
    
    API->>IS: register(KindWithContent)
    IS->>IS: Check queue capacity
    IS->>Queue: register(kind, ...)
    Queue->>Queue: Assign TaskId
    Queue->>LMDB: Write to all_tasks
    Queue->>LMDB: Update Status/Kind bitmaps
    LMDB-->>Queue: Transaction committed
    Queue-->>IS: Return Task
    IS->>Scheduler: waker.send(ModifiedTasks::StartProcessing)
    IS-->>API: Return Task
```

**Task Registration Sequence**

### Registration Process

1. **Capacity Check**: Before accepting a task, the scheduler checks if the task database has sufficient space. If the database is more than 40% full, registration for new non-deletion tasks fails [crates/index-scheduler/src/lib.rs:103]().
2. **Task ID Assignment**: The queue assigns the next sequential ID [crates/index-scheduler/src/queue/mod.rs:100-102]().
3. **Persistence**: The task is written to LMDB databases including `all_tasks`, `status`, `kind`, and `index_tasks` [crates/index-scheduler/src/queue/mod.rs:116-120]().
4. **Wake Signal**: After successful commit, `scheduler.waker.send(ModifiedTasks::StartProcessing)` is called to notify the scheduler thread [crates/index-scheduler/src/scheduler/mod.rs:134]().

Sources: [crates/index-scheduler/src/lib.rs:103](), [crates/index-scheduler/src/queue/mod.rs:100-120](), [crates/index-scheduler/src/scheduler/mod.rs:132-135]()

## Queue Persistence

The `Queue` structure manages task persistence using LMDB databases via the `heed` crate.

### Database Schema

The queue uses multiple databases to allow efficient querying of tasks by different criteria:

| Database Name | Key Type | Value Type | Purpose |
|--------------|----------|------------|---------|
| `all-tasks` | `BEU32` (TaskId) | `SerdeJson<Task>` | Complete task data [crates/index-scheduler/src/insta_snapshot.rs:169]() |
| `status` | `SerdeJson<Status>` | `RoaringBitmapCodec` | Tasks indexed by status [crates/index-scheduler/src/insta_snapshot.rs:79]() |
| `kind` | `SerdeJson<Kind>` | `RoaringBitmapCodec` | Tasks indexed by operation type [crates/index-scheduler/src/insta_snapshot.rs:83]() |
| `index-tasks` | `Str` | `RoaringBitmapCodec` | Tasks affecting a specific index [crates/index-scheduler/src/insta_snapshot.rs:87]() |

Sources: [crates/index-scheduler/src/insta_snapshot.rs:74-108](), [crates/index-scheduler/src/queue/mod.rs:25-50]()

### File Store

Tasks involving large payloads (e.g., `DocumentAdditionOrUpdate`) store their data in the `FileStore`. The task itself only contains a `content_uuid` [crates/index-scheduler/src/dump.rs:166]().
- **Creation**: Files are created in the `update_file_path` during registration [crates/index-scheduler/src/lib.rs:122]().
- **Processing**: The scheduler reads from these files during batch execution [crates/index-scheduler/src/scheduler/process_batch.rs:156-163]().
- **Cleanup**: Files are removed after successful processing or deletion [crates/index-scheduler/src/scheduler/process_batch.rs:2-3]().

Sources: [crates/index-scheduler/src/lib.rs:122](), [crates/index-scheduler/src/scheduler/process_batch.rs:2-3](), [crates/index-scheduler/src/dump.rs:117-142]()

## Autobatching System

Autobatching combines multiple compatible enqueued tasks into a single `Batch` to improve performance.

### Autobatching Configuration

- `autobatching_enabled`: Master switch [crates/index-scheduler/src/lib.rs:148]().
- `max_number_of_batched_tasks`: Maximum number of tasks in one batch [crates/index-scheduler/src/lib.rs:154]().
- `batched_tasks_size_limit`: Maximum cumulative size of tasks in a batch [crates/index-scheduler/src/lib.rs:157]().

### Batching Rules

The `autobatcher` determines if a task can be added to the current batch based on its `AutobatchKind` [crates/index-scheduler/src/scheduler/autobatcher.rs:18-30]().

- **Compatible Operations**: Multiple document additions to the same index can be batched together [crates/index-scheduler/src/scheduler/autobatcher.rs:199-215]().
- **Conflicting Operations**: An index deletion or swap usually breaks the batch [crates/index-scheduler/src/scheduler/autobatcher.rs:177-197]().
- **Priority Tasks**: Tasks like `TaskCancelation`, `DumpCreation`, and `SnapshotCreation` are never batched and run individually [crates/index-scheduler/src/scheduler/autobatcher.rs:76-83]().

Sources: [crates/index-scheduler/src/scheduler/autobatcher.rs:1-215](), [crates/index-scheduler/src/lib.rs:148-157]()

## Scheduler Tick Loop

The scheduler loop runs in a background thread and is responsible for picking up enqueued tasks and executing them.

### Tick Lifecycle

1. **Cleanup**: Checks if the task queue needs cleaning based on `max_number_of_tasks` [crates/index-scheduler/src/scheduler/mod.rs:178]().
2. **Batch Selection**: Calls `create_next_batch()` to find the next set of tasks to process [crates/index-scheduler/src/scheduler/mod.rs:182-185]().
3. **Status Update**: Transitions tasks to `Processing` status in LMDB [crates/index-scheduler/src/scheduler/mod.rs:200]().
4. **Execution**: Calls `process_batch()` to execute the operation [crates/index-scheduler/src/scheduler/mod.rs:208]().
5. **Finalization**: Updates tasks to `Succeeded` or `Failed` and commits the transaction [crates/index-scheduler/src/scheduler/mod.rs:220-222]().

Sources: [crates/index-scheduler/src/scheduler/mod.rs:154-225]()

### Wake-up Mechanism

The scheduler uses a `tokio::sync::broadcast` channel to wake up the loop:
- `wake_up`: The receiver end where the loop waits [crates/index-scheduler/src/scheduler/mod.rs:47]().
- `waker`: The sender end used when new tasks are registered [crates/index-scheduler/src/scheduler/mod.rs:50]().

Sources: [crates/index-scheduler/src/scheduler/mod.rs:42-51](), [crates/index-scheduler/src/scheduler/mod.rs:132-134]()

## Task Priority and Special Operations

### Snapshot and Dump Creation
These operations are high-priority and generally process as standalone batches:
- **Snapshots**: Capture the entire state of the scheduler and indexes [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:81-103]().
- **Dumps**: Export data into a portable format [crates/index-scheduler/src/scheduler/mod.rs:11]().

### Task Cancellation
`TaskCancelation` tasks are processed by identifying all tasks matching the cancellation query and transitioning them to `Canceled` status [crates/index-scheduler/src/scheduler/process_batch.rs:70-86]().

Sources: [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:81-103](), [crates/index-scheduler/src/scheduler/process_batch.rs:67-103]()

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dump/src/lib.rs](crates/dump/src/lib.rs)
- [crates/index-scheduler/src/dump.rs](crates/index-scheduler/src/dump.rs)
- [crates/index-scheduler/src/processing.rs](crates/index-scheduler/src/processing.rs)
- [crates/index-scheduler/src/scheduler/autobatcher.rs](crates/index-scheduler/src/scheduler/autobatcher.rs)
- [crates/index-scheduler/src/scheduler/autobatcher_test.rs](crates/index-scheduler/src/scheduler/autobatcher_test.rs)
- [crates/index-scheduler/src/scheduler/create_batch.rs](crates/index-scheduler/src/scheduler/create_batch.rs)
- [crates/index-scheduler/src/scheduler/process_batch.rs](crates/index-scheduler/src/scheduler/process_batch.rs)
- [crates/index-scheduler/src/scheduler/process_index_operation.rs](crates/index-scheduler/src/scheduler/process_index_operation.rs)
- [crates/index-scheduler/src/scheduler/process_upgrade.rs](crates/index-scheduler/src/scheduler/process_upgrade.rs)
- [crates/index-scheduler/src/upgrade/v1_37.rs](crates/index-scheduler/src/upgrade/v1_37.rs)
- [crates/index-scheduler/src/utils.rs](crates/index-scheduler/src/utils.rs)
- [crates/meilisearch-types/src/task_view.rs](crates/meilisearch-types/src/task_view.rs)
- [crates/milli/src/progress.rs](crates/milli/src/progress.rs)
- [crates/milli/src/update/new/indexer/document_changes.rs](crates/milli/src/update/new/indexer/document_changes.rs)
- [crates/milli/src/update/new/indexer/document_deletion.rs](crates/milli/src/update/new/indexer/document_deletion.rs)
- [crates/milli/src/update/new/indexer/document_operation.rs](crates/milli/src/update/new/indexer/document_operation.rs)
- [crates/milli/src/update/new/indexer/partial_dump.rs](crates/milli/src/update/new/indexer/partial_dump.rs)
- [crates/milli/src/update/new/indexer/update_by_function.rs](crates/milli/src/update/new/indexer/update_by_function.rs)
- [crates/milli/src/update/upgrade/v1_37.rs](crates/milli/src/update/upgrade/v1_37.rs)
- [crates/milli/src/update/upgrade/v1_45.rs](crates/milli/src/update/upgrade/v1_45.rs)
- [crates/milli/src/vector/mod.rs](crates/milli/src/vector/mod.rs)
- [crates/milli/src/vector/store.rs](crates/milli/src/vector/store.rs)

</details>



## Purpose and Scope

This document describes the batch processing subsystem within the Index Scheduler, which executes groups of related tasks that have been combined by the autobatcher. Batch processing is the core execution engine that performs actual work: indexing documents, updating settings, managing indexes, and handling system operations.

For information about how tasks are combined into batches, see [Task Queue and Batching](#5.1). For information about specific operations like exports and dumps, see [Export and Dump System](#5.3).

---

## Overview

The batch processing system receives `Batch` instances from the scheduler's tick loop and dispatches them to type-specific handlers. Each handler performs the operation, updates task statuses, and returns processed tasks with metadata about the execution.

### Batch Processing Dispatcher Flow

```mermaid
graph TD
    Scheduler["IndexScheduler::tick()"]
    CreateBatch["create_next_batch()"]
    ProcessBatch["process_batch()"]
    Dispatch["Batch Type Dispatcher"]
    
    Scheduler --> CreateBatch
    CreateBatch --> ProcessBatch
    ProcessBatch --> Dispatch
    
    Dispatch --> DocOps["IndexOperation (Documents/Settings)"]
    Dispatch --> IdxOps["Index Management (Creation/Deletion)"]
    Dispatch --> SysOps["System Operations (Dumps/Snapshots)"]
    Dispatch --> NetOps["Network Operations (Enterprise)"]
    
    DocOps --> Update["Update Tasks Status"]
    IdxOps --> Update
    SysOps --> Update
    NetOps --> Update
    
    Update --> Return["Return (Vec<Task>, ProcessBatchInfo)"]
```

**Sources:** [crates/index-scheduler/src/scheduler/process_batch.rs:53-59]()

---

## Batch Types and Dispatch

The `Batch` enum defines all possible batch types. The `process_batch` method acts as a dispatcher, matching on the batch type and routing to the appropriate handler.

### Batch Type Enumeration

| Batch Type | Description | Handler Location |
|------------|-------------|------------------|
| `TaskCancelation` | Cancels matching tasks | [crates/index-scheduler/src/scheduler/process_batch.rs:70-103]() |
| `TaskDeletions` | Deletes matching tasks | [crates/index-scheduler/src/scheduler/process_batch.rs:104-145]() |
| `SnapshotCreation` | Creates database snapshot | [crates/index-scheduler/src/scheduler/process_batch.rs:146-148]() |
| `Dump` | Creates full database dump | [crates/index-scheduler/src/scheduler/process_batch.rs:149-151]() |
| `IndexOperation` | Document/settings operations | [crates/index-scheduler/src/scheduler/process_batch.rs:152-227]() |
| `IndexCreation` | Creates new index | [crates/index-scheduler/src/scheduler/process_batch.rs:228-243]() |
| `IndexUpdate` | Updates index metadata | [crates/index-scheduler/src/scheduler/process_batch.rs:244-326]() |
| `IndexDeletion` | Deletes index | [crates/index-scheduler/src/scheduler/process_batch.rs:327-362]() |
| `IndexSwap` | Swaps two indexes | [crates/index-scheduler/src/scheduler/process_batch.rs:363-433]() |
| `IndexCompaction` | Compacts LMDB database | [crates/index-scheduler/src/scheduler/process_batch.rs:434-474]() |
| `Export` | Exports to remote instance | [crates/index-scheduler/src/scheduler/process_batch.rs:475-514]() |
| `UpgradeDatabase` | Upgrades database version | [crates/index-scheduler/src/scheduler/process_batch.rs:515-546]() |

**Sources:** [crates/index-scheduler/src/scheduler/create_batch.rs:24-81](), [crates/index-scheduler/src/scheduler/process_batch.rs:69-552]()

---

## Index Operation Handlers

Index operations are the most complex batch type, encompassing document additions, updates, deletions, and settings changes.

### IndexOperation Types

The `IndexOperation` enum defines specific sub-operations that can be batched together for a specific index.

```mermaid
graph TD
    IndexOperation["IndexOperation Batch"]
    
    IndexOperation --> DocOp["DocumentOperation"]
    IndexOperation --> DocEdit["DocumentEdition"]
    IndexOperation --> DocDel["DocumentDeletion"]
    IndexOperation --> DocClear["DocumentClear"]
    IndexOperation --> Settings["Settings"]
    IndexOperation --> ClearSettings["DocumentClearAndSetting"]
    
    DocOp --> ApplyIndexOp["apply_index_operation()"]
    DocEdit --> ApplyIndexOp
    DocDel --> ApplyIndexOp
    DocClear --> ApplyIndexOp
    Settings --> ApplyIndexOp
    ClearSettings --> ApplyIndexOp
    
    ApplyIndexOp --> IndexOps["milli::update::new::indexer::IndexOperations"]
    ApplyIndexOp --> MilliSettings["milli::update::Settings"]
```

**Sources:** [crates/index-scheduler/src/scheduler/create_batch.rs:94-127](), [crates/index-scheduler/src/scheduler/process_index_operation.rs:45-53]()

### Document Operation Processing

Document operations include additions and updates that point to `content_file` UUIDs in the file store.

| Operation Type | Implementation | Data Source |
|----------------|----------------|-------------|
| `Replace` | `replace_documents` | `Mmap` of update file |
| `Update` | `update_documents` | `Mmap` of update file |
| `Delete` | `delete_documents_by_external_ids` | External ID strings |
| `DeleteByFilter` | `delete_documents_by_internal_ids` | Filter evaluation candidates |

The `apply_index_operation` function orchestrates this by:
1. Mapping `content_file` UUIDs to memory-mapped files: [crates/index-scheduler/src/scheduler/process_index_operation.rs:92-100]()
2. Instantiating `IndexOperations`: [crates/index-scheduler/src/scheduler/process_index_operation.rs:107]()
3. Converting operations into changes using `into_changes`: [crates/milli/src/update/new/indexer/document_operation.rs:94-104]()

**Sources:** [crates/index-scheduler/src/scheduler/process_index_operation.rs:81-144](), [crates/milli/src/update/new/indexer/document_operation.rs:41-90]()

---

## Vector and Embedding Processing

Batch processing also handles vector embedding generation for documents when embedders are configured.

### Vector Data Flow

```mermaid
graph LR
    subgraph "Index Scheduler Layer"
        Batch["IndexOperation Batch"]
        Stats["EmbedderStats"]
    end

    subgraph "Milli Core Layer"
        Indexer["milli::update::new::indexer::Indexer"]
        Embedder["milli::vector::Embedder"]
        Store["milli::vector::VectorStore"]
    end

    Batch -->|provides stats| Indexer
    Indexer -->|requests embeddings| Embedder
    Embedder -->|stores vectors| Store
    Store -->|uses backend| Arroy["arroy/hannoy"]
```

The system tracks embedding progress and errors via `EmbedderStats`, which contains an `AtomicUsize` for total count and an `Arc<RwLock>` for error reporting.

**Sources:** [crates/milli/src/progress.rs:26-29](), [crates/milli/src/vector/store.rs:55-60](), [crates/index-scheduler/src/scheduler/process_index_operation.rs:51]()

---

## Progress Tracking

The `Progress` trait and `InnerProgress` structure allow the system to track hierarchical task execution.

### Progress Hierarchy

Progress is tracked through a stack of `Step` implementations. When a new step starts, the previous one is either finished or suspended.

```mermaid
classDiagram
    class Progress {
        +update_progress(step)
        +update_progress_scoped(step)
        +as_progress_view()
    }
    class InnerProgress {
        -steps: Vec<(TypeId, Box<dyn Step>, Instant)>
        -durations: Vec<(String, Duration)>
    }
    class Step {
        <<interface>>
        +name()
        +current()
        +total()
    }
    Progress --> InnerProgress
    InnerProgress --> Step
```

Specific steps are generated using macros like `make_enum_progress!` and `make_atomic_progress!`. For example, `DocumentOperationProgress` tracks the stages of document indexing: `RetrievingConfig`, `ComputingDocumentChanges`, `ReadingPayloadStats`, and `Indexing`.

**Sources:** [crates/milli/src/progress.rs:14-23](), [crates/index-scheduler/src/processing.rs:172-178](), [crates/milli/src/progress.rs:55-81]()

---

## Task Statistics and Batch Metadata

After a batch is processed, the `ProcessingBatch` structure is updated to reflect the final state of all tasks.

### ProcessingBatch Lifecycle

1. **Initialization**: Created with a unique `BatchId`: [crates/index-scheduler/src/utils.rs:47]()
2. **Task Association**: The `processing()` method associates tasks with the batch and initializes stats: [crates/index-scheduler/src/utils.rs:70-71]()
3. **Task Completion**: `update_from_task()` aggregates details and statuses from finished tasks: [crates/index-scheduler/src/utils.rs:125-126]()
4. **Finalization**: `finished()` clears transient data and sets the `finished_at` timestamp: [crates/index-scheduler/src/utils.rs:111-114]()

**Sources:** [crates/index-scheduler/src/utils.rs:30-44](), [crates/index-scheduler/src/utils.rs:150-165]()

---

## Dump and Snapshot Integration

Batch processing handles the registration of tasks and batches imported from dumps. The `Dump` struct provides methods to register dumped batches and tasks into the `IndexScheduler`'s LMDB databases.

### Dump Registration Logic

When importing a dump, the system:
1. Persists the batch metadata into `all_batches`: [crates/index-scheduler/src/dump.rs:55]()
2. Reconstructs the task timeline (enqueued, started, finished): [crates/index-scheduler/src/dump.rs:56-83]()
3. Re-creates update files in the file store for enqueued tasks: [crates/index-scheduler/src/dump.rs:118-128]()

**Sources:** [crates/index-scheduler/src/dump.rs:19-32](), [crates/index-scheduler/src/dump.rs:110-142]()

---

# Page: Export and Dump System

# Export and Dump System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dump/src/reader/compat/v5_to_v6.rs](crates/dump/src/reader/compat/v5_to_v6.rs)
- [crates/dump/src/reader/mod.rs](crates/dump/src/reader/mod.rs)
- [crates/dump/src/reader/v6/mod.rs](crates/dump/src/reader/v6/mod.rs)
- [crates/dump/src/writer.rs](crates/dump/src/writer.rs)
- [crates/dump/tests/assets/v6-with-webhooks.dump](crates/dump/tests/assets/v6-with-webhooks.dump)
- [crates/index-scheduler/src/insta_snapshot.rs](crates/index-scheduler/src/insta_snapshot.rs)
- [crates/index-scheduler/src/lib.rs](crates/index-scheduler/src/lib.rs)
- [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs](crates/index-scheduler/src/scheduler/enterprise_edition/network.rs)
- [crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs](crates/index-scheduler/src/scheduler/enterprise_edition/s3.rs)
- [crates/index-scheduler/src/scheduler/mod.rs](crates/index-scheduler/src/scheduler/mod.rs)
- [crates/index-scheduler/src/scheduler/process_dump_creation.rs](crates/index-scheduler/src/scheduler/process_dump_creation.rs)
- [crates/index-scheduler/src/scheduler/process_export.rs](crates/index-scheduler/src/scheduler/process_export.rs)
- [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs](crates/index-scheduler/src/scheduler/process_snapshot_creation.rs)
- [crates/index-scheduler/src/test_utils.rs](crates/index-scheduler/src/test_utils.rs)
- [crates/meilisearch/src/lib.rs](crates/meilisearch/src/lib.rs)
- [crates/meilisearch/src/routes/export.rs](crates/meilisearch/src/routes/export.rs)
- [crates/meilisearch/src/routes/indexes/settings_analytics.rs](crates/meilisearch/src/routes/indexes/settings_analytics.rs)

</details>



This document describes Meilisearch's data export and backup mechanisms. The system provides three primary capabilities: **exporting** data to remote Meilisearch instances, **creating dumps** (versioned portable backups), and **snapshot management** (raw database copies).

## Overview

The export and dump system is managed by the `IndexScheduler` [crates/index-scheduler/src/lib.rs:174-175](). These operations are treated as asynchronous tasks processed in the scheduler's tick loop [crates/index-scheduler/src/scheduler/mod.rs:168-191]().

| Subsystem | Purpose | Output Format | Implementation |
|-----------|---------|---------------|----------------|
| **Export** | Data migration/balancing | HTTP Gzip NDJSON | `process_export.rs` |
| **Dump** | Portable backup/restore | Versioned `.tar.gz` | `process_dump_creation.rs` |
| **Snapshot** | Fast raw backup | LMDB `data.mdb` | `process_snapshot_creation.rs` |

Sources: [crates/index-scheduler/src/scheduler/mod.rs:10-14](), [crates/index-scheduler/src/lib.rs:5-22]()

## Export System

The export system transfers documents and settings from the local instance to a remote Meilisearch server.

### Export Architecture
The `IndexScheduler::process_export` function orchestrates the transfer [crates/index-scheduler/src/scheduler/process_export.rs:38-45](). It matches index patterns provided in the request against existing user indexes [crates/index-scheduler/src/scheduler/process_export.rs:49-58]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        API["routes::export::export"]
        Sched["IndexScheduler::process_export"]
        OneIdx["IndexScheduler::export_one_index"]
        Ureq["UreqRequestWrapper"]
        Milli["milli::Index"]
    end

    subgraph "Data Flow"
        Req["Export Request Body"] -- "register()" --> Task["KindWithContent::Export"]
        Task -- "tick()" --> Sched
        Sched -- "Iterate Matches" --> OneIdx
        OneIdx -- "Read Txn" --> Milli
        Milli -- "NDJSON Documents" --> Ureq
        Ureq -- "HTTP POST (Gzip)" --> Remote["Remote Meilisearch"]
    end

    API -.-> Req
    Sched -.-> OneIdx
    OneIdx -.-> Ureq
```
Sources: [crates/meilisearch/src/routes/export.rs:58-97](), [crates/index-scheduler/src/scheduler/process_export.rs:38-135](), [crates/index-scheduler/src/scheduler/process_export.rs:137-142]()

### Parallel Document Streaming
To maximize throughput, Meilisearch uses a parallel document reading strategy within `export_one_index` [crates/index-scheduler/src/scheduler/process_export.rs:259-265]().

1.  **Thread Partitioning**: The document universe is split across threads using `rayon::broadcast` [crates/index-scheduler/src/scheduler/process_export.rs:268-271]().
2.  **Vector Injection**: If embeddings exist, they are injected into the `_vectors` field using `ExplicitVectors` [crates/index-scheduler/src/scheduler/process_export.rs:283-305]().
3.  **Buffering**: Documents are serialized into a buffer until the `payload_size` limit is reached [crates/index-scheduler/src/scheduler/process_export.rs:340-350]().
4.  **Compression**: The buffer is compressed using `GzEncoder` [crates/index-scheduler/src/scheduler/process_export.rs:499-502]().

Sources: [crates/index-scheduler/src/scheduler/process_export.rs:268-364](), [crates/index-scheduler/src/scheduler/process_export.rs:499-502]()

## Dump System

Dumps are `.tar.gz` archives designed for portability across Meilisearch versions. The current version is `V6` [crates/dump/src/reader/v6/mod.rs:151-153]().

### Dump Creation
`process_dump_creation` follows a strict sequence to ensure data integrity [crates/index-scheduler/src/scheduler/process_dump_creation.rs:23-28]():

1.  **API Keys**: Dumped first to ensure auth is restored [crates/index-scheduler/src/scheduler/process_dump_creation.rs:39-44]().
2.  **Tasks & Batches**: The entire task queue and batch history are serialized to `.jsonl` [crates/index-scheduler/src/scheduler/process_dump_creation.rs:58-144]().
3.  **Indexes**: For each index, metadata, documents, and settings are exported [crates/index-scheduler/src/scheduler/process_dump_creation.rs:147-168]().
4.  **Experimental Features**: The state of togglable features is preserved [crates/dump/src/reader/v6/mod.rs:80-95]().

Sources: [crates/index-scheduler/src/scheduler/process_dump_creation.rs:23-168](), [crates/dump/src/writer.rs:36-47]()

### Dump Import & Versioning
The `DumpReader` handles version detection and migration [crates/dump/src/reader/mod.rs:33-58](). If an older dump (e.g., V4) is provided, the system chains compatibility layers to upgrade the data to the current version in-memory during import [crates/dump/src/reader/mod.rs:49-57]().

```mermaid
graph LR
    subgraph "DumpReader Logic"
        Open["DumpReader::open"]
        V4["v4::V4Reader"]
        V5["v5::V5Reader"]
        V6["v6::V6Reader"]
        Compat["CompatV5ToV6"]
    end

    Open -->|Detect V4| V4
    V4 -->|to_v5| V5
    V5 -->|to_v6| Compat
    Compat --> V6
```
Sources: [crates/dump/src/reader/mod.rs:33-58](), [crates/dump/src/reader/compat/v5_to_v6.rs:9-11]()

## Snapshot System

Snapshots are raw copies of the LMDB environment. Unlike dumps, they are not portable across major versions but are significantly faster to create and restore.

### Snapshot Implementation
`process_snapshot` handles two modes [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:81-88]():
1.  **Disk Snapshots**: The LMDB environment is copied using `copy_to_path` with compaction enabled [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:133]().
2.  **S3 Snapshots (Enterprise)**: The snapshot is streamed directly to an S3 bucket [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:88-100]().

### Snapshot Task Cleaning
When a snapshot is created, Meilisearch performs "task removal" on the copy. It opens the newly created LMDB file and deletes the snapshot task itself from the task queue [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:21-78](). This prevents the instance from re-triggering the same snapshot creation task upon restoration.

Sources: [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:81-133](), [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs:21-78]()

## Enterprise Network Balancing

In Enterprise Edition, the export system is utilized for **Network Topology Changes** [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs:41-46]().

When a shard is moved between nodes:
1.  **Identification**: `balance_documents` identifies which documents belong to remote shards [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs:161-174]().
2.  **Export**: The `ExportMode::NetworkBalancing` is used, which includes specific origin headers [crates/index-scheduler/src/scheduler/process_export.rs:671-680]().
3.  **Coordination**: The `NetworkTopologyChange` task tracks the import status across remotes before marking the local task as finished [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs:126-158]().

Sources: [crates/index-scheduler/src/scheduler/enterprise_edition/network.rs:34-76](), [crates/index-scheduler/src/scheduler/process_export.rs:671-680]()

---

# Page: Webhooks

# Webhooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/meilisearch-types/src/webhooks.rs](crates/meilisearch-types/src/webhooks.rs)
- [crates/meilisearch/src/routes/webhooks.rs](crates/meilisearch/src/routes/webhooks.rs)
- [crates/meilisearch/tests/index/fields.rs](crates/meilisearch/tests/index/fields.rs)
- [crates/meilisearch/tests/index/snapshots/integration__index__fields__get_fields_with_documents_and_filters-4.snap](crates/meilisearch/tests/index/snapshots/integration__index__fields__get_fields_with_documents_and_filters-4.snap)
- [crates/meilisearch/tests/tasks/webhook.rs](crates/meilisearch/tests/tasks/webhook.rs)

</details>



This document covers Meilisearch's webhook notification system, which enables HTTP callbacks when tasks complete processing. Webhooks allow external systems to receive real-time notifications about task status changes without polling the task API.

## Overview

The webhook system provides HTTP-based notifications triggered when tasks finish processing. Users can register webhook endpoints via REST API or CLI configuration, with support for custom headers and multiple concurrent webhooks.

### Webhook Architecture Diagram
```mermaid
graph TB
    subgraph "Webhook Registration"
        API["POST /webhooks<br/>PATCH /webhooks/{uuid}"]
        CLI["CLI Configuration<br/>task_webhook_url"]
    end
    
    subgraph "Webhook Storage"
        RuntimeWebhooks["Runtime Webhooks<br/>BTreeMap<Uuid, Webhook>"]
        CLIWebhook["CLI Webhook<br/>UUID::nil()"]
    end
    
    subgraph "Task Processing"
        TaskCompletion["Task Completion"]
        WebhookTrigger["Webhook Trigger"]
        HTTPRequest["HTTP POST Request<br/>NDJSON + Gzip"]
    end
    
    subgraph "External Systems"
        UserEndpoint1["User Endpoint 1"]
        UserEndpoint2["User Endpoint 2"]
        UserEndpointN["User Endpoint N"]
    end
    
    API --> RuntimeWebhooks
    CLI --> CLIWebhook
    RuntimeWebhooks --> WebhookTrigger
    CLIWebhook --> WebhookTrigger
    TaskCompletion --> WebhookTrigger
    WebhookTrigger --> HTTPRequest
    HTTPRequest --> UserEndpoint1
    HTTPRequest --> UserEndpoint2
    HTTPRequest --> UserEndpointN
```

Sources: [crates/meilisearch/src/routes/webhooks.rs:33-43](), [crates/meilisearch-types/src/webhooks.rs:1-46](), [crates/meilisearch/tests/tasks/webhook.rs:1-70]()

## Core Data Structures

### Webhook
The `Webhook` struct represents a single webhook configuration [crates/meilisearch-types/src/webhooks.rs:8-12]().

| Field | Type | Description |
|-------|------|-------------|
| `url` | `String` | Target HTTP endpoint URL |
| `headers` | `BTreeMap<String, String>` | Custom HTTP headers for requests |

### WebhooksView and WebhooksDumpView
Container structures managing webhook collections:
- `WebhooksView`: Runtime view including CLI-configured webhooks [crates/meilisearch-types/src/webhooks.rs:34-37]().
- `WebhooksDumpView`: Dump-specific view excluding CLI webhooks [crates/meilisearch-types/src/webhooks.rs:43-46]().

### Webhook Code Entity Map
```mermaid
classDiagram
    class Webhook {
        +String url
        +BTreeMap~String,String~ headers
        +redact_authorization_header()
    }
    
    class WebhooksView {
        +BTreeMap~Uuid,Webhook~ webhooks
    }
    
    class WebhooksDumpView {
        +BTreeMap~Uuid,Webhook~ webhooks
    }
    
    class WebhookWithMetadataRedactedAuthorization {
        +Uuid uuid
        +bool is_editable
        +Webhook webhook
        +from(Uuid, Webhook)
    }
    
    WebhooksView --> Webhook
    WebhooksDumpView --> Webhook
    WebhookWithMetadataRedactedAuthorization --> Webhook
```

Sources: [crates/meilisearch-types/src/webhooks.rs:6-46](), [crates/meilisearch/src/routes/webhooks.rs:78-94]()

## REST API Endpoints

The webhook API provides CRUD operations with authentication requirements, defined by the `WebhooksApi` struct [crates/meilisearch/src/routes/webhooks.rs:33-44]().

| Method | Endpoint | Action | Description |
|--------|----------|--------|-------------|
| GET | `/webhooks` | `WEBHOOKS_GET` | List all webhooks [crates/meilisearch/src/routes/webhooks.rs:137-150]() |
| POST | `/webhooks` | `WEBHOOKS_CREATE` | Create new webhook [crates/meilisearch/src/routes/webhooks.rs:260-297]() |
| GET | `/webhooks/{uuid}` | `WEBHOOKS_GET` | Get specific webhook [crates/meilisearch/src/routes/webhooks.rs:313-328]() |
| PATCH | `/webhooks/{uuid}` | `WEBHOOKS_UPDATE` | Update webhook [crates/meilisearch/src/routes/webhooks.rs:352-389]() |
| DELETE | `/webhooks/{uuid}` | `WEBHOOKS_DELETE` | Delete webhook [crates/meilisearch/src/routes/webhooks.rs:410-435]() |

### Security and Redaction
When webhooks are retrieved via the API, authorization headers are redacted for security using `redact_authorization_header` [crates/meilisearch-types/src/webhooks.rs:15-29](). This function specifically targets headers matching "authorization" (case-insensitive) and hides secrets using `hide_secret` [crates/meilisearch-types/src/webhooks.rs:18-28]().

## CLI Configuration

Webhooks can be configured at startup using CLI parameters:
- `task_webhook_url`: The endpoint to notify [crates/meilisearch/tests/tasks/webhook.rs:76]().
- `task_webhook_authorization_header`: Optional header for authentication [crates/meilisearch/tests/tasks/webhook.rs:77]().

CLI-configured webhooks are assigned a `Uuid::nil()` (`00000000-0000-0000-0000-000000000000`) [crates/meilisearch/tests/tasks/webhook.rs:89](). They are considered non-editable (`is_editable: false`) and cannot be modified or deleted via the REST API [crates/meilisearch/src/routes/webhooks.rs:92]().

## Task Notification System

### HTTP Request Format
When tasks complete, Meilisearch sends a POST request with the following characteristics [crates/meilisearch/tests/tasks/webhook.rs:27-35]():
- **Content-Type**: `application/x-ndjson`
- **Transfer-Encoding**: `chunked`
- **Content-Encoding**: `gzip`
- **Accept-Encoding**: `gzip`

### Payload Structure
The payload is a series of newline-delimited JSON objects (NDJSON), where each object represents a processed task [crates/meilisearch/tests/tasks/webhook.rs:128-155]().

```json
{
  "uid": 1,
  "batchUid": 1,
  "indexUid": "tamo",
  "status": "succeeded",
  "type": "documentAdditionOrUpdate",
  "details": {
    "receivedDocuments": 1,
    "indexedDocuments": 1
  },
  "duration": "PT0.00213S",
  "enqueuedAt": "2023-10-27T10:00:00Z",
  "startedAt": "2023-10-27T10:00:01Z",
  "finishedAt": "2023-10-27T10:00:02Z"
}
```

### Webhook Execution Flow
```mermaid
sequenceDiagram
    participant Scheduler as "index_scheduler::IndexScheduler"
    participant WebhookSys as "Webhook System"
    participant Endpoint as "External HTTP Endpoint"
    
    Scheduler->>Scheduler: "Task batch finishes"
    Scheduler->>WebhookSys: "Trigger notifications"
    WebhookSys->>WebhookSys: "Format tasks as NDJSON"
    WebhookSys->>WebhookSys: "Gzip compression"
    loop For each registered Webhook
        WebhookSys->>Endpoint: "POST / (with custom headers)"
        Endpoint-->>WebhookSys: "200 OK"
    end
```

Sources: [crates/meilisearch/tests/tasks/webhook.rs:21-36](), [crates/meilisearch/tests/tasks/webhook.rs:127-160]()

## Validation and Limits

The system enforces strict limits to prevent server resource exhaustion:
- **Maximum Webhooks**: 20 per instance [crates/meilisearch/src/routes/webhooks.rs:190-192]().
- **Maximum Headers**: 200 per webhook [crates/meilisearch/src/routes/webhooks.rs:193-194]().
- **URL Validation**: Must be a valid HTTP or HTTPS URL [crates/meilisearch/src/routes/webhooks.rs:200-202]().
- **Immutable Fields**: The `uuid` and `isEditable` fields cannot be changed via PATCH requests [crates/meilisearch/src/routes/webhooks.rs:58-72]().

Sources: [crates/meilisearch/src/routes/webhooks.rs:186-231](), [crates/meilisearch/src/routes/webhooks.rs:49-56]()

## Integration with Index Scheduler

The `IndexScheduler` is responsible for persisting and retrieving webhooks from the underlying database (Heed).

| Function | Purpose |
|----------|---------|
| `webhooks_view()` | Returns a snapshot of all webhooks for API consumption [crates/meilisearch/src/routes/webhooks.rs:140](). |
| `retrieve_runtime_webhooks()` | Fetches API-created webhooks for modification [crates/meilisearch/src/routes/webhooks.rs:366](). |
| `update_runtime_webhooks()` | Commits webhook changes to storage [crates/meilisearch/src/routes/webhooks.rs:380](). |

Sources: [crates/meilisearch/src/routes/webhooks.rs:137-150](), [crates/meilisearch/src/routes/webhooks.rs:360-385]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.toml](config.toml)
- [crates/index-scheduler/src/features.rs](crates/index-scheduler/src/features.rs)
- [crates/meilisearch-types/src/features.rs](crates/meilisearch-types/src/features.rs)
- [crates/meilisearch/src/analytics/segment_analytics.rs](crates/meilisearch/src/analytics/segment_analytics.rs)
- [crates/meilisearch/src/option.rs](crates/meilisearch/src/option.rs)
- [crates/meilisearch/src/routes/features.rs](crates/meilisearch/src/routes/features.rs)

</details>



This document provides an overview of Meilisearch's configuration system, covering both server-level and index-level settings. It explains how configuration options are loaded, processed, and applied throughout the system.

For detailed server configuration options and environment variables, see [Server Configuration](#6.1). For index-specific settings including embedders and search parameters, see [Index Settings](#6.2).

## Configuration Overview

Meilisearch uses a two-tier configuration system:

| Configuration Level | Scope | Examples |
|-------------------|--------|----------|
| **Server Configuration** | Instance-wide settings that affect the entire Meilisearch server | Database path, HTTP address, master key, SSL settings |
| **Index Configuration** | Index-specific settings that control search behavior and document processing | Embedders, filterable attributes, ranking rules, search settings |

Server configuration is applied at startup and affects global behavior, while index configuration can be modified per-index during runtime through the API.

## Configuration Sources

Meilisearch loads configuration from multiple sources in order of precedence:

```mermaid
graph TD
    CLI["Command Line Arguments<br/>(Highest Priority)"]
    ENV["Environment Variables<br/>(MEILI_*)"]
    CONFIG["config.toml File<br/>(Default: ./config.toml)"]
    DEFAULTS["Built-in Defaults<br/>(Lowest Priority)"]
    
    CLI --> ConfigLoader["Configuration Loader"]
    ENV --> ConfigLoader
    CONFIG --> ConfigLoader
    DEFAULTS --> ConfigLoader
    
    ConfigLoader --> ServerConfig["Opt Struct"]
    ConfigLoader --> IndexConfig["Settings Struct"]
    
    ServerConfig --> ActixWebServer["actix_web Server"]
    ServerConfig --> IndexScheduler["IndexScheduler"]
    ServerConfig --> AuthController["AuthController"]
    
    IndexConfig --> SearchEngine["milli::Index"]
    IndexConfig --> VectorEngine["arroy / IndexerConfig"]
```

Sources: [crates/meilisearch/src/option.rs:28-114](), [crates/meilisearch/src/option.rs:150-180]()

## Configuration Categories

### Server Configuration Categories

The server configuration is organized into logical groups within the `Opt` struct:

| Category | Purpose | Key Settings |
|----------|---------|-------------|
| **Core Server** | Basic server operation | `db_path`, `env`, `http_addr`, `master_key` |
| **HTTP Settings** | Request handling and limits | `http_payload_size_limit` |
| **Indexing** | Resource limits for indexing operations | `max_indexing_memory`, `max_indexing_threads` |
| **Logging** | Debug and monitoring output | `log_level`, `experimental_logs_mode` |
| **Data Management** | Backup and restore operations | `dump_dir`, `snapshot_dir`, `schedule_snapshot` |
| **Security** | SSL/TLS and authentication | `ssl_cert_path`, `ssl_require_auth` |
| **Experimental** | Beta features and optimizations | `experimental_enable_metrics`, `experimental_contains_filter` |

Sources: [crates/meilisearch/src/option.rs:28-93](), [config.toml:4-135]()

### Configuration Mapping to Code Entities

The following diagram bridges natural language configuration concepts to the specific code structures used for enforcement.

```mermaid
graph LR
    subgraph "Natural Language Space"
        SrvOpt["Server Options"]
        FeatFlag["Experimental Features"]
        RuntimeFeat["Runtime Toggles"]
    end

    subgraph "Code Entity Space"
        OptStruct["crate::option::Opt"]
        InstFeat["InstanceTogglableFeatures"]
        RunFeat["RuntimeTogglableFeatures"]
        FeatData["index_scheduler::features::FeatureData"]
    end

    SrvOpt -.-> OptStruct
    FeatFlag -.-> InstFeat
    RuntimeFeat -.-> RunFeat
    InstFeat --> FeatData
    RunFeat --> FeatData
```

Sources: [crates/meilisearch/src/option.rs:120-148](), [crates/meilisearch-types/src/features.rs:11-39](), [crates/index-scheduler/src/features.rs:25-30]()

### Configuration Processing Flow

```mermaid
sequenceDiagram
    participant Startup as "Meilisearch Startup"
    participant ConfigLoader as "Opt::parse (clap)"
    participant EnvParser as "std::env"
    participant FileParser as "toml-rs"
    participant Validator as "Opt::validate"
    participant Components as "IndexScheduler / AuthController"

    Startup->>ConfigLoader: "Load Configuration"
    
    ConfigLoader->>EnvParser: "Parse MEILI_* variables"
    EnvParser-->>ConfigLoader: "Environment config"
    
    ConfigLoader->>FileParser: "Parse config.toml"
    FileParser-->>ConfigLoader: "File config"
    
    ConfigLoader->>ConfigLoader: "Merge with defaults & CLI args"
    ConfigLoader->>Validator: "Check paths & constraints"
    
    alt Configuration Valid
        Validator-->>ConfigLoader: "Valid Opt struct"
        ConfigLoader->>Components: "Initialize with Opt"
        Components-->>Startup: "Ready"
    else Configuration Invalid
        Validator-->>Startup: "Panic / Error Exit"
    end
```

Sources: [crates/meilisearch/src/option.rs:28-114](), [crates/meilisearch/src/analytics/segment_analytics.rs:120-181]()

## Experimental Features

Meilisearch distinguishes between configuration that must be set at startup and features that can be toggled at runtime via the API.

1.  **Instance Features**: Set via environment variables or CLI flags (e.g., `MEILI_EXPERIMENTAL_ENABLE_METRICS`). These are captured in `InstanceTogglableFeatures`.
2.  **Runtime Features**: Can be modified via the `PATCH /experimental-features` endpoint. These are stored in the `IndexScheduler` using the `FeatureData` structure and persisted in LMDB.

Sources: [crates/meilisearch-types/src/features.rs:11-39](), [crates/index-scheduler/src/features.rs:25-30](), [crates/meilisearch/src/routes/features.rs:80-129]()

## Default Configuration File

Meilisearch includes a comprehensive `config.toml` that documents all available server options. This file is parsed during initialization if present.

```toml
# Example from config.toml
db_path = "./data.ms"
env = "development"
http_addr = "localhost:7700"
http_payload_size_limit = "100 MB"
log_level = "INFO"
dump_dir = "dumps/"
snapshot_dir = "snapshots/"
```

Sources: [config.toml:1-135]()

## Runtime Configuration Changes

While server configuration (the `Opt` struct) requires a restart to take effect, index configuration and certain experimental features can be modified at runtime:

- **Server settings**: Applied at startup, immutable during the process lifecycle.
- **Experimental Features**: Toggled via `ExperimentalFeaturesApi`.
- **Index settings**: Updated via the `/settings` endpoint, handled by the `IndexScheduler` as asynchronous tasks.

Sources: [crates/meilisearch/src/routes/features.rs:15-27](), [crates/index-scheduler/src/features.rs:37-53]()

---

# Page: Server Configuration

# Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.toml](config.toml)
- [crates/index-scheduler/src/features.rs](crates/index-scheduler/src/features.rs)
- [crates/meilisearch-types/src/features.rs](crates/meilisearch-types/src/features.rs)
- [crates/meilisearch/src/analytics/mock_analytics.rs](crates/meilisearch/src/analytics/mock_analytics.rs)
- [crates/meilisearch/src/analytics/mod.rs](crates/meilisearch/src/analytics/mod.rs)
- [crates/meilisearch/src/analytics/segment_analytics.rs](crates/meilisearch/src/analytics/segment_analytics.rs)
- [crates/meilisearch/src/main.rs](crates/meilisearch/src/main.rs)
- [crates/meilisearch/src/option.rs](crates/meilisearch/src/option.rs)
- [crates/meilisearch/src/routes/features.rs](crates/meilisearch/src/routes/features.rs)
- [crates/meilisearch/tests/common/service.rs](crates/meilisearch/tests/common/service.rs)
- [crates/meilisearch/tests/logs/error.rs](crates/meilisearch/tests/logs/error.rs)
- [crates/meilisearch/tests/logs/mod.rs](crates/meilisearch/tests/logs/mod.rs)

</details>



## Purpose and Scope

This document describes server-level configuration for Meilisearch instances. Server configuration controls global behavior including database location, network settings, authentication, SSL/TLS, resource limits, and operational features like dumps and snapshots.

For per-index configuration such as searchable attributes, ranking rules, and embedders, see [Index Settings](#6.2). For feature flags and runtime toggles, refer to the feature flag system discussed in [Index Scheduler](#2.2).

---

## Configuration Sources

Meilisearch accepts configuration from three sources, applied in the following priority order (highest to lowest):

1. **Command-line arguments** - Passed when starting the binary using the `clap` parser [crates/meilisearch/src/option.rs:14]().
2. **Environment variables** - Prefixed with `MEILI_` [crates/meilisearch/src/option.rs:28-93]().
3. **Configuration file** - `config.toml` in the working directory [config.toml:1-135]().

This allows flexible deployment patterns where base configuration is committed in `config.toml`, environment-specific overrides use environment variables, and one-off adjustments use CLI flags. The `Opt::try_build()` function handles the merging and validation of these sources [crates/meilisearch/src/main.rs:96]().

### Configuration File Structure

The default configuration file is located at [config.toml:1-135]() and uses TOML format. Each configuration option includes a comment linking to official documentation.

**Configuration Data Flow**
```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["Command-line Arguments<br/>(clap parser)"]
        ENV["Environment Variables<br/>(MEILI_*)"]
        FILE["config.toml<br/>(toml parser)"]
    end
    
    subgraph "Configuration Parsing"
        Parser["Opt::try_build()"]
        Merge["Priority Merge Logic<br/>CLI > ENV > FILE"]
    end
    
    subgraph "Validated Configuration [Opt Struct]"
        DbPath["db_path: PathBuf"]
        HttpAddr["http_addr: String"]
        MasterKey["master_key: Option&lt;String&gt;"]
        Environment["env: String"]
        Limits["IndexerOpts"]
        SSL["SSL Options"]
        Features["InstanceTogglableFeatures"]
    end
    
    CLI --> Parser
    ENV --> Parser
    FILE --> Parser
    
    Parser --> Merge
    
    Merge --> DbPath
    Merge --> HttpAddr
    Merge --> MasterKey
    Merge --> Environment
    Merge --> Limits
    Merge --> SSL
    Merge --> Features
    
    DbPath --> IndexScheduler["setup_meilisearch()"]
    HttpAddr --> ActixServer["HttpServer::new()"]
    MasterKey --> AuthController["AuthController::new()"]
```
Sources: [crates/meilisearch/src/option.rs:1-114](), [crates/meilisearch/src/main.rs:96-97](), [crates/meilisearch/src/main.rs:129-141]()

---

## Core Configuration Options

### Database Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `db_path` | Path | `"./data.ms"` | Directory where LMDB databases are stored |
| `env` | String | `"development"` | Runtime environment: `production` or `development` |

The `db_path` directory contains all persistent state including the task queue database and index databases. Meilisearch also uses this path to store and retrieve the `instance-uid` for telemetry [crates/meilisearch/src/analytics/segment_analytics.rs:39-47]().

**Environment variable:** `MEILI_DB_PATH` [crates/meilisearch/src/option.rs:28]()
**CLI flag:** `--db-path`

The `env` setting controls security requirements. In `production`, a `master_key` of at least 16 bytes is mandatory [crates/meilisearch/src/main.rs:107-124]().

Sources: [config.toml:4-10](), [crates/meilisearch/src/option.rs:28-31](), [crates/meilisearch/src/option.rs:96-98]()

### HTTP Server Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `http_addr` | String | `"localhost:7700"` | Address and port for the HTTP API server |
| `http_payload_size_limit` | Byte | `"100 MB"` | Maximum size for HTTP request payloads |

The HTTP server is implemented using `actix-web` and initialized in `run_http` [crates/meilisearch/src/main.rs:146-194]().

**Environment variables:** `MEILI_HTTP_ADDR` [crates/meilisearch/src/option.rs:29](), `MEILI_HTTP_PAYLOAD_SIZE_LIMIT` [crates/meilisearch/src/option.rs:35]()

Sources: [config.toml:12-27](), [crates/meilisearch/src/option.rs:29](), [crates/meilisearch/src/option.rs:35](), [crates/meilisearch/src/option.rs:97-99]()

### Authentication Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `master_key` | String | None | Master key for API authentication |

The `master_key` protects all routes except `GET /health`. In production, the system validates that the key meets the `MASTER_KEY_MIN_SIZE` (16 bytes) [crates/meilisearch/src/main.rs:108-116]().

Sources: [config.toml:15-17](), [crates/meilisearch/src/option.rs:30](), [crates/meilisearch/src/main.rs:23](), [crates/meilisearch/src/main.rs:107-127]()

---

## Resource Limits

### Indexing Resource Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `max_indexing_memory` | MaxMemory | Available RAM / 2 | Maximum RAM for indexing operations |
| `max_indexing_threads` | MaxThreads | CPU cores | Maximum threads for parallel extraction |

These limits are passed to the `IndexerConfig` within `milli` [crates/meilisearch/src/option.rs:17](). The default indexing memory is calculated based on system total memory using the `sysinfo` crate [crates/meilisearch/src/option.rs:23]().

Sources: [config.toml:34-40](), [crates/meilisearch/src/option.rs:109-110]()

### Logging Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `log_level` | LevelFilter | `"INFO"` | Log verbosity: `OFF`, `ERROR`, `WARN`, `INFO`, `DEBUG`, `TRACE` |
| `experimental_logs_mode` | LogMode | `"Human"` | Log output format: `Human` or `Json` |

Logging is initialized via `tracing-subscriber`. The `LogMode` enum determines if the output is human-readable or structured JSON [crates/meilisearch/src/option.rs:120-147]().

Sources: [config.toml:29-32](), [crates/meilisearch/src/option.rs:52-53](), [crates/meilisearch/src/main.rs:37-53]()

---

## SSL/TLS Configuration

Meilisearch supports TLS termination using `rustls`.

| Option | Type | Description |
|--------|------|-------------|
| `ssl_cert_path` | PathBuf | Path to TLS certificate file |
| `ssl_key_path` | PathBuf | Path to private key file |
| `ssl_ocsp_path` | PathBuf | Path to OCSP stapling file |
| `ssl_auth_path` | PathBuf | Path to client certificate CA bundle |
| `ssl_require_auth` | bool | Require client certificate authentication |
| `ssl_resumption` | bool | Enable TLS session resumption |
| `ssl_tickets` | bool | Enable TLS session tickets |

**SSL Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities (meilisearch/src/option.rs)"
        Cert["MEILI_SSL_CERT_PATH"]
        Key["MEILI_SSL_KEY_PATH"]
        Auth["MEILI_SSL_AUTH_PATH"]
    end
    
    subgraph "External Libraries"
        RPP["rustls_pemfile::certs"]
        RSK["rustls_pemfile::rsa_private_keys"]
        WPV["rustls::server::WebPkiClientVerifier"]
    end
    
    subgraph "Actix Integration (meilisearch/src/main.rs)"
        HTTPS["HttpServer::bind_rustls()"]
    end
    
    Cert --> RPP
    Key --> RSK
    Auth --> WPV
    RPP --> HTTPS
    RSK --> HTTPS
    WPV --> HTTPS
```
Sources: [crates/meilisearch/src/option.rs:19-21](), [crates/meilisearch/src/option.rs:36-42](), [config.toml:90-120]()

---

## Dump and Snapshot Configuration

### Dump Configuration

Dumps are portable exports. The `dump_dir` defaults to `"dumps/"` [crates/meilisearch/src/option.rs:103]().

**Environment variables:** `MEILI_DUMP_DIR`, `MEILI_IMPORT_DUMP`, `MEILI_IGNORE_MISSING_DUMP`, `MEILI_IGNORE_DUMP_IF_DB_EXISTS` [crates/meilisearch/src/option.rs:48-51]().

### Snapshot Configuration

Snapshots are database-level copies. The default interval is 24 hours (86400 seconds) [crates/meilisearch/src/option.rs:101]().

**Environment variables:** `MEILI_SNAPSHOT_DIR`, `MEILI_SCHEDULE_SNAPSHOT`, `MEILI_IMPORT_SNAPSHOT`, `MEILI_IGNORE_MISSING_SNAPSHOT`, `MEILI_IGNORE_SNAPSHOT_IF_DB_EXISTS` [crates/meilisearch/src/option.rs:43-47]().

---

## Analytics and Telemetry

Meilisearch uses `SegmentAnalytics` for telemetry unless `no_analytics` is set [crates/meilisearch/src/analytics/mod.rs:139-144](). Telemetry includes an `instance-uid` generated as a UUID and persisted in the database path [crates/meilisearch/src/analytics/segment_analytics.rs:125-128]().

**Environment variable:** `MEILI_NO_ANALYTICS` [crates/meilisearch/src/option.rs:34]()

Sources: [crates/meilisearch/src/analytics/segment_analytics.rs:112-180](), [crates/meilisearch/src/analytics/mod.rs:1-161]()

---

## Experimental Features

Experimental features are managed via the `InstanceTogglableFeatures` and `RuntimeTogglableFeatures` structs [crates/meilisearch-types/src/features.rs:13-39]().

### Feature Flag Management

| Feature | CLI/Env Option | Runtime Toggle API |
|---------|----------------|--------------------|
| Metrics | `experimental_enable_metrics` | Yes |
| Logs Route | `experimental_enable_logs_route` | Yes |
| Contains Filter | `experimental_contains_filter` | Yes |
| Tasks Streaming | `experimental_enable_tasks_streaming_route` | Yes |

Runtime features are persisted in the `experimental-features` database within the `IndexScheduler` [crates/index-scheduler/src/features.rs:15-23]().

### S3 Snapshot Options (Enterprise)
Meilisearch supports S3 for snapshot storage with various configuration parameters including `MEILI_S3_BUCKET_NAME`, `MEILI_S3_ACCESS_KEY`, and `MEILI_S3_SECRET_KEY` [crates/meilisearch/src/option.rs:80-93]().

Sources: [crates/meilisearch/src/option.rs:54-93](), [crates/meilisearch/src/routes/features.rs:80-129](), [crates/index-scheduler/src/features.rs:59-218]()

---

## Configuration Best Practices

### Production vs Development

Meilisearch behavior changes based on the environment:
- **Production**: Requires `MEILI_MASTER_KEY`. Errors are sanitized.
- **Development**: Default mode. Provides an interactive dashboard at the root URL [crates/meilisearch/src/main.rs:153]().

### Resource Allocation
Meilisearch uses a fixed virtual address space for LMDB environments:
- **Indexes**: 2 TiB each [crates/meilisearch/src/option.rs:117]().
- **Task DB**: 20 GiB [crates/meilisearch/src/option.rs:118]().

These values represent the maximum possible size on disk before manual resizing is required, though they only consume actual disk space as data is written.

Sources: [crates/meilisearch/src/option.rs:113-119](), [crates/meilisearch/src/main.rs:107-127]()

---

# Page: Index Settings

# Index Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/meilisearch-types/src/settings.rs](crates/meilisearch-types/src/settings.rs)
- [crates/meilisearch/src/routes/indexes/fields.rs](crates/meilisearch/src/routes/indexes/fields.rs)
- [crates/meilisearch/tests/settings/distinct.rs](crates/meilisearch/tests/settings/distinct.rs)
- [crates/meilisearch/tests/settings/get_settings.rs](crates/meilisearch/tests/settings/get_settings.rs)
- [crates/meilisearch/tests/settings/proximity_settings.rs](crates/meilisearch/tests/settings/proximity_settings.rs)
- [crates/meilisearch/tests/settings/tokenizer_customization.rs](crates/meilisearch/tests/settings/tokenizer_customization.rs)
- [crates/milli/src/attribute_patterns.rs](crates/milli/src/attribute_patterns.rs)
- [crates/milli/src/fields_ids_map/metadata.rs](crates/milli/src/fields_ids_map/metadata.rs)
- [crates/milli/src/filterable_attributes_rules.rs](crates/milli/src/filterable_attributes_rules.rs)
- [crates/milli/src/index.rs](crates/milli/src/index.rs)
- [crates/milli/src/prompt/fields.rs](crates/milli/src/prompt/fields.rs)
- [crates/milli/src/search/new/vector_sort.rs](crates/milli/src/search/new/vector_sort.rs)
- [crates/milli/src/search/similar.rs](crates/milli/src/search/similar.rs)
- [crates/milli/src/update/chat.rs](crates/milli/src/update/chat.rs)
- [crates/milli/src/update/del_add.rs](crates/milli/src/update/del_add.rs)
- [crates/milli/src/update/index_documents/enrich.rs](crates/milli/src/update/index_documents/enrich.rs)
- [crates/milli/src/update/index_documents/extract/extract_docid_word_positions.rs](crates/milli/src/update/index_documents/extract/extract_docid_word_positions.rs)
- [crates/milli/src/update/index_documents/extract/extract_facet_string_docids.rs](crates/milli/src/update/index_documents/extract/extract_facet_string_docids.rs)
- [crates/milli/src/update/index_documents/mod.rs](crates/milli/src/update/index_documents/mod.rs)
- [crates/milli/src/update/index_documents/transform.rs](crates/milli/src/update/index_documents/transform.rs)
- [crates/milli/src/update/index_documents/typed_chunk.rs](crates/milli/src/update/index_documents/typed_chunk.rs)
- [crates/milli/src/update/settings.rs](crates/milli/src/update/settings.rs)
- [crates/milli/src/update/upgrade/v1_32.rs](crates/milli/src/update/upgrade/v1_32.rs)
- [crates/milli/src/vector/distribution.rs](crates/milli/src/vector/distribution.rs)
- [crates/milli/src/vector/settings.rs](crates/milli/src/vector/settings.rs)

</details>



Index settings are per-index configurations that control search behavior, ranking, filtering, and indexing processes. They determine which fields are searchable, how results are ranked, how typos are handled, and many other aspects of search functionality. For information about server-level configuration, see [Server Configuration](#6.1). For task management related to settings updates, see [Task Management](#5).

## Overview

Index settings in Meilisearch are managed through a type-safe system that distinguishes between set values, reset operations, and unset parameters. All settings are optional and can be independently configured, reset to defaults, or left unchanged.

### The Setting Type System

The core of the settings system is the `Setting<T>` enum, which represents three states for any configuration value:

```mermaid
graph TB
    Setting["Setting&lt;T&gt; Enum"]
    Set["Set(T)<br/>Explicit value provided"]
    Reset["Reset<br/>Return to default"]
    NotSet["NotSet<br/>No change requested"]
    
    Setting --> Set
    Setting --> Reset
    Setting --> NotSet
    
    Set --> Apply["Applied to index"]
    Reset --> Apply
    NotSet --> Skip["Ignored during update"]
```

**Sources:** [crates/milli/src/update/settings.rs:54-60]()

The `Settings` struct exists in two type states:
- **`Settings<Unchecked>`** - Raw input from API, requires validation.
- **`Settings<Checked>`** - Validated settings ready for application.

```mermaid
graph LR
    API["HTTP API Request<br/>JSON payload"]
    Unchecked["Settings&lt;Unchecked&gt;<br/>Deserialized input"]
    Validate["validate()<br/>Check constraints"]
    Checked["Settings&lt;Checked&gt;<br/>Validated settings"]
    Apply["Apply to Index<br/>Trigger reindexing if needed"]
    
    API --> Unchecked
    Unchecked --> Validate
    Validate --> Checked
    Checked --> Apply
```

**Sources:** [crates/meilisearch-types/src/settings.rs:49-53](), [crates/meilisearch-types/src/settings.rs:233-399]()

## Settings Structure

The complete settings structure is defined in `Settings<T>` with the following fields:

| Setting | Type | Purpose | Reindexing Impact |
|---------|------|---------|-------------------|
| `displayedAttributes` | `Vec<String>` | Fields returned in search results | None |
| `searchableAttributes` | `Vec<String>` | Fields searched for query terms | Full reindex |
| `filterableAttributes` | `Vec<FilterableAttributesRule>` | Fields usable in filters | Facet rebuild |
| `sortableAttributes` | `BTreeSet<String>` | Fields usable for sorting | Facet rebuild |
| `rankingRules` | `Vec<Criterion>` | Order of ranking criteria | Ranking only |
| `stopWords` | `BTreeSet<String>` | Words ignored in queries | Full reindex |
| `nonSeparatorTokens` | `BTreeSet<String>` | Characters kept in tokens | Full reindex |
| `separatorTokens` | `BTreeSet<String>` | Characters splitting tokens | Full reindex |
| `dictionary` | `BTreeSet<String>` | Multi-word terms | Full reindex |
| `synonyms` | `BTreeMap<String, Vec<String>>` | Synonym mappings | Synonym rebuild |
| `distinctAttribute` | `String` | Field for deduplication | None |
| `typoTolerance` | `TypoSettings` | Typo matching configuration | Partial reindex |
| `faceting` | `FacetingSettings` | Facet value limits and sorting | None |
| `pagination` | `PaginationSettings` | Search pagination limits | None |
| `embedders` | `BTreeMap<String, SettingEmbeddingSettings>` | Vector embedder configurations | Vector generation |
| `searchCutoffMs` | `u64` | Maximum search duration | None |
| `localizedAttributes` | `Vec<LocalizedAttributesRule>` | Language-specific tokenization | Full reindex |
| `proximityPrecision` | `ProximityPrecision` | Proximity calculation precision | Full reindex |
| `prefixSearch` | `PrefixSearch` | Prefix search mode | Prefix database |
| `facetSearch` | `bool` | Enable facet value search | None |
| `chat` | `ChatSettings` | AI chat configuration | None |

**Sources:** [crates/meilisearch-types/src/settings.rs:239-399](), [crates/milli/src/update/settings.rs:173-202]()

## Settings Categories

### Search Behavior Settings

**Searchable Attributes** (`searchableAttributes`)

Defines which fields are searched and their importance order. Fields earlier in the list are considered more important for the `attribute` ranking rule.

- **Default:** All fields (wildcard `*`).
- **Reindexing:** Full reindex when changed.
- **Code:** [crates/milli/src/update/settings.rs:570-592]()

**Ranking Rules** (`rankingRules`)

Ordered list of criteria used to rank search results. Built-in rules include:
- `words` - Number of matched query terms.
- `typo` - Number of typos.
- `proximity` - Distance between query terms.
- `attribute` / `attributeRank` / `attributePosition` - Field importance and position.
- `sort` - Dynamic sorting placeholder.
- `exactness` - Exact word matches.

Custom rules in format `field:asc` or `field:desc` can be added.

**Sources:** [crates/milli/src/criterion.rs:27-58](), [crates/milli/src/update/settings.rs:825-836]()

### Display and Filtering Settings

**Displayed Attributes** (`displayedAttributes`)

Fields included in search results. Does not affect indexing or search, only response formatting.

- **Default:** All fields.
- **Reindexing:** None.
- **Code:** [crates/milli/src/update/settings.rs:541-554]()

**Filterable Attributes** (`filterableAttributes`)

Fields that can be used in filter expressions. These fields are indexed in facet databases for fast filtering. Meilisearch supports both exact field names and wildcard patterns for filterable attributes.

```mermaid
graph TB
    FilterRule["FilterableAttributesRule"]
    Field["Field(&quot;genre&quot;)<br/>Exact field name"]
    Pattern["Pattern(&quot;metadata.*&quot;)<br/>Wildcard pattern"]
    
    FilterRule --> Field
    FilterRule --> Pattern
    
    Field --> FacetDB["facet_id_string_docids<br/>facet_id_f64_docids"]
    Pattern --> FacetDB
```

**Sources:** [crates/milli/src/update/settings.rs:795-806](), [crates/milli/src/filterable_attributes_rules.rs:15-18](), [crates/milli/src/filterable_attributes_rules.rs:88-100]()

**Sortable Attributes** (`sortableAttributes`)

Fields that can be used in the `sort` parameter at search time. Must be numeric or string fields.

**Sources:** [crates/milli/src/update/settings.rs:808-823]()

### Typo Tolerance Settings

The `typoTolerance` setting controls how Meilisearch handles spelling mistakes:

```mermaid
graph TB
    TypoSettings["TypoSettings"]
    Enabled["enabled: bool<br/>Enable/disable typo tolerance"]
    MinWordSize["minWordSizeForTypos<br/>oneTypo: u8 (default: 5)<br/>twoTypos: u8 (default: 9)"]
    DisableWords["disableOnWords<br/>BTreeSet&lt;String&gt;<br/>Exact-match-only words"]
    DisableAttrs["disableOnAttributes<br/>BTreeSet&lt;String&gt;<br/>Exact-match-only fields"]
    DisableNums["disableOnNumbers: bool<br/>Disable typos on numeric tokens"]
    
    TypoSettings --> Enabled
    TypoSettings --> MinWordSize
    TypoSettings --> DisableWords
    TypoSettings --> DisableAttrs
    TypoSettings --> DisableNums
```

**Sources:** [crates/meilisearch-types/src/settings.rs:95-138](), [crates/milli/src/update/settings.rs:869-932]()

### Tokenization Settings

**Stop Words** (`stopWords`)

Words that are ignored during search and indexing. Normalized before storage using the tokenizer.

**Synonyms** (`synonyms`)

Map of words to their synonyms. Both keys and values are normalized using the tokenizer configured with stop words, separators, and dictionary.

**Dictionary** (`dictionary`)

Multi-word terms that should be treated as single tokens (e.g., "San Francisco", "iPhone Pro").

**Separator Tokens** (`separatorTokens`)

Characters that split tokens (e.g., `"-"` makes "wifi-router" → "wifi", "router").

**Non-Separator Tokens** (`nonSeparatorTokens`)

Characters that do NOT split tokens (e.g., `"#"` keeps "#hashtag" as one token).

**Sources:** [crates/milli/src/update/settings.rs:594-698](), [crates/milli/src/update/settings.rs:700-774]()

### Faceting and Pagination Settings

**Faceting Settings** (`faceting`)

```json
{
  "maxValuesPerFacet": 100,
  "sortFacetValuesBy": {
    "genre": "count",
    "year": "alpha"
  }
}
```

- `maxValuesPerFacet` - Maximum facet values returned per field (default: 100).
- `sortFacetValuesBy` - Per-field sorting: `"count"` (by frequency) or `"alpha"` (alphabetically).

**Pagination Settings** (`pagination`)

```json
{
  "maxTotalHits": 1000
}
```

Controls the maximum number of results that can be retrieved across all pages (default: 1000).

**Sources:** [crates/meilisearch-types/src/settings.rs:140-159](), [crates/milli/src/update/settings.rs:966-1006]()

### Vector Search Settings

**Embedders** (`embedders`)

Configuration for vector embeddings used in semantic search. Each embedder has a name and configuration. Meilisearch supports various sources including OpenAI, HuggingFace, Ollama, and generic REST endpoints.

```mermaid
graph TB
    Embedders["embedders: BTreeMap&lt;String, SettingEmbeddingSettings&gt;"]
    
    Source["source<br/>openAi | huggingFace | ollama | rest | composite | userProvided"]
    Model["model<br/>Model identifier"]
    Dims["dimensions<br/>Embedding dimensions"]
    Template["documentTemplate<br/>Liquid template for text"]
    BinQuant["binaryQuantized<br/>Enable quantization"]
    
    Embedders --> Source
    Embedders --> Model
    Embedders --> Dims
    Embedders --> Template
    Embedders --> BinQuant
    
    Source --> OpenAI["OpenAI API"]
    Source --> HF["HuggingFace"]
    Source --> Ollama["Ollama"]
    Source --> REST["REST endpoint"]
    Source --> Composite["Composite Embedder"]
    Source --> Manual["User-provided vectors"]
```

**Sources:** [crates/milli/src/vector/settings.rs:22-160](), [crates/milli/src/update/settings.rs:1089-1265]()

### Chat Settings

**Chat** (`chat`)

Configuration for AI chat completions, defining how the index is described to an LLM and how it is queried. This includes a `documentTemplate` to format documents for LLM context.

```mermaid
graph TD
    ChatSettings["ChatSettings"]
    Description["description: String<br/>Index description for LLM"]
    DocTemplate["documentTemplate: String<br/>Liquid template for document text sent to LLM"]
    DocTemplateMaxBytes["documentTemplateMaxBytes: usize<br/>Max size of rendered document template"]
    SearchParams["searchParameters: ChatSearchParams<br/>Search parameters for LLM queries"]

    ChatSettings --> Description
    ChatSettings --> DocTemplate
    ChatSettings --> DocTemplateMaxBytes
    ChatSettings --> SearchParams

    subgraph ChatSearchParams
        Hybrid["hybrid: HybridQuery<br/>Hybrid search config (embedder, semanticRatio)"]
        Limit["limit: usize<br/>Max documents returned per LLM search"]
        Sort["sort: Vec<String><br/>Sort order for LLM search"]
        Distinct["distinct: String<br/>Distinct attribute for LLM search"]
        MatchingStrategy["matchingStrategy: MatchingStrategy<br/>How query terms are matched"]
        AttributesToSearchOn["attributesToSearchOn: Vec<String><br/>Attributes for LLM search"]
        RankingScoreThreshold["rankingScoreThreshold: RankingScoreThreshold<br/>Min ranking score for LLM search"]
    end
    SearchParams --> Hybrid
    SearchParams --> Limit
    SearchParams --> Sort
    SearchParams --> Distinct
    SearchParams --> MatchingStrategy
    SearchParams --> AttributesToSearchOn
    SearchParams --> RankingScoreThreshold
```

**Sources:** [crates/milli/src/update/chat.rs:11-48](), [crates/milli/src/update/chat.rs:95-158](), [crates/milli/src/update/settings.rs:202]()

## Settings Application Flow

When settings are updated, the system follows this flow:

```mermaid
graph TB
    API["PATCH /indexes/{uid}/settings<br/>JSON payload"]
    Deserialize["Deserialize to Settings&lt;Unchecked&gt;"]
    Validate["validate_settings()<br/>Check constraints"]
    
    Register["IndexScheduler::register()<br/>KindWithContent::SettingsUpdate"]
    Queue["Task Queue<br/>Status: Enqueued"]
    
    Tick["Scheduler tick()<br/>Create batch"]
    Execute["execute_settings_batch()<br/>Process task"]
    
    ApplySettings["Settings::execute()<br/>Apply settings to index"]
    CheckReindex["Determine reindexing needs<br/>InnerIndexSettingsDiff"]
    
    NoReindex["Update metadata only<br/>No document processing"]
    PartialReindex["Selective reindex<br/>e.g., facets, embeddings"]
    FullReindex["Full reindex<br/>reindex() method"]
    
    Success["Task Status: Succeeded"]
    
    API --> Deserialize
    Deserialize --> Validate
    Validate --> Register
    Register --> Queue
    Queue --> Tick
    Tick --> Execute
    Execute --> ApplySettings
    ApplySettings --> CheckReindex
    
    CheckReindex --> NoReindex
    CheckReindex --> PartialReindex
    CheckReindex --> FullReindex
    
    NoReindex --> Success
    PartialReindex --> Success
    FullReindex --> Success
```

**Sources:** [crates/meilisearch/src/routes/indexes/settings.rs:604-653](), [crates/milli/src/update/settings.rs:1267-1531]()

### Reindexing Triggers

The `InnerIndexSettingsDiff` compares old and new settings to minimize reindexing:

| Change | Reindexing Type | Reason |
|--------|----------------|---------|
| `searchable_attributes` | Full reindex | Word positions recalculated |
| `stop_words`, `separator_tokens`, `dictionary` | Full reindex | Tokenization changes |
| `filterable_attributes`, `sortable_attributes` | Facet rebuild | Facet databases regenerated |
| `exact_attributes`, `exact_words` | Partial reindex | Word/facet database split |
| `embedders` (model/template change) | Vector generation | Embeddings regenerated |
| `displayed_attributes`, `distinct_attribute` | None | Metadata only |

**Sources:** [crates/milli/src/update/settings.rs:1591-1746]()

### Settings Validation

Validation occurs in two phases:

1. **Type-level validation** during deserialization (via `deserr`).
2. **Business logic validation** via `validate_settings()`:

```rust
// Example validations:
// - ranking_rules: Cannot mix `attribute` with `attributeRank`/`attributePosition`
// - typo_tolerance.minWordSizeForTypos: `oneTypo` must be ≤ `twoTypos`
// - embedders: Source-specific required fields (e.g., `dimensions` for userProvided)
```

**Sources:** [crates/meilisearch-types/src/settings.rs:575-610](), [crates/meilisearch/src/routes/indexes/settings.rs:748-810]()

## HTTP API

### Route Structure

Settings routes are generated using the `make_setting_routes!` macro, creating three endpoints per setting:

```
GET    /indexes/{indexUid}/settings/{settingName}
PUT    /indexes/{indexUid}/settings/{settingName}  (or PATCH for nested settings)
DELETE /indexes/{indexUid}/settings/{settingName}
```

Plus aggregate routes:

```
GET    /indexes/{indexUid}/settings
PATCH  /indexes/{indexUid}/settings
DELETE /indexes/{indexUid}/settings
```

**Sources:** [crates/meilisearch/src/routes/indexes/settings.rs:24-67]()

### Example: Updating All Settings

```http
PATCH /indexes/movies/settings
Content-Type: application/json

{
  "searchableAttributes": ["title", "overview", "genres"],
  "filterableAttributes": ["genres", "release_date"],
  "sortableAttributes": ["release_date"],
  "rankingRules": [
    "words",
    "typo",
    "proximity",
    "attribute",
    "sort",
    "exactness"
  ],
  "typoTolerance": {
    "enabled": true,
    "minWordSizeForTypos": {
      "oneTypo": 5,
      "twoTypos": 9
    }
  }
}
```

Response:
```json
{
  "taskUid": 147,
  "indexUid": "movies",
  "status": "enqueued",
  "type": "settingsUpdate",
  "enqueuedAt": "2024-08-08T17:05:55.791772Z"
}
```

**Sources:** [crates/meilisearch/src/routes/indexes/settings.rs:532-602]()

### Getting Settings

Retrieve current settings with:

```http
GET /indexes/movies/settings
```

Returns `Settings<Checked>` with current values. Settings that are at their default value are shown (e.g., `displayedAttributes: ["*"]`).

For individual settings:

```http
GET /indexes/movies/settings/searchable-attributes
```

Returns just that setting's value.

**Sources:** [crates/meilisearch/src/routes/indexes/settings.rs:678-700](), [crates/milli/src/update/settings.rs:1747-1981]()

## Settings Implementation Details

### The Settings Builder Pattern

The `Settings` struct uses a builder pattern for updates:

```mermaid
graph LR
    New["Settings::new(wtxn, index, config)"]
    SetFields["set_searchable_fields()<br/>set_filterable_fields()<br/>set_ranking_rules()<br/>..."]
    Execute["execute()<br/>Apply to index"]
    
    New --> SetFields
    SetFields --> Execute
```

Each `set_*` method updates the internal `Setting<T>` field. The `execute()` method:

1. Applies metadata changes (displayed fields, distinct field, etc.).
2. Determines reindexing needs via `InnerIndexSettingsDiff::compute()`.
3. Triggers reindexing if required via `reindex()`.
4. Updates ranking rules, synonyms, facet configuration.

**Sources:** [crates/milli/src/update/settings.rs:204-244](), [crates/milli/src/update/settings.rs:1267-1531]()

### Field ID Map and Metadata

The index maintains a mapping between field names and internal `FieldId`s, along with metadata that caches setting-related properties for each field.

```mermaid
graph TD
    Index["Index"]
    FIDMap["FieldIdMapWithMetadata"]
    Metadata["Metadata"]
    
    Index --> FIDMap
    FIDMap --> Metadata
    
    Metadata --> Searchable["searchable: (PatternMatch, Weight)"]
    Metadata --> Sortable["sortable: PatternMatch"]
    Metadata --> Filterable["filterable: (PatternMatch, RuleId)"]
    Metadata --> Displayed["displayed: PatternMatch"]
    Metadata --> Localized["localized_attributes_rule_id: RuleId"]
```

**Sources:** [crates/milli/src/fields_ids_map/metadata.rs:21-44](), [crates/milli/src/fields_ids_map/metadata.rs:62-66]()

### Diff Computation

The `InnerIndexSettingsDiff` compares old and new settings to minimize reindexing:

```rust
pub struct InnerIndexSettingsDiff {
    pub old: InnerIndexSettings,
    pub new: InnerIndexSettings,
}

impl InnerIndexSettingsDiff {
    pub fn compute(/* ... */) -> Result<Self> {
        // Compare old vs new settings
        // Determine exact reindexing requirements
    }
    
    pub fn reindex_searchable(&self) -> bool { /* ... */ }
    pub fn reindex_facets(&self) -> bool { /* ... */ }
    pub fn reindex_vectors(&self) -> bool { /* ... */ }
}
```

**Sources:** [crates/milli/src/update/settings.rs:1591-1746]()

### Secret Handling

API keys in embedder settings are partially hidden when retrieved to prevent leaking sensitive information in logs or API responses:

```rust
pub fn hide_secret(secret: &mut String, secret_offset: usize) {
    // Redact most of the string, keeping only prefix
    // e.g., "sk-abc123def456" becomes "sk-ab...XXXXX"
}
```

**Sources:** [crates/meilisearch-types/src/settings.rs:401-438]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-openapi-file.yml](.github/workflows/check-openapi-file.yml)
- [.github/workflows/db-change-comments.yml](.github/workflows/db-change-comments.yml)
- [.github/workflows/db-change-missing.yml](.github/workflows/db-change-missing.yml)
- [.github/workflows/sdks-tests.yml](.github/workflows/sdks-tests.yml)
- [crates/meilisearch/src/routes/api_key.rs](crates/meilisearch/src/routes/api_key.rs)
- [crates/meilisearch/src/routes/batches.rs](crates/meilisearch/src/routes/batches.rs)
- [crates/meilisearch/src/routes/dump.rs](crates/meilisearch/src/routes/dump.rs)
- [crates/meilisearch/src/routes/indexes/compact.rs](crates/meilisearch/src/routes/indexes/compact.rs)
- [crates/meilisearch/src/routes/indexes/documents.rs](crates/meilisearch/src/routes/indexes/documents.rs)
- [crates/meilisearch/src/routes/indexes/mod.rs](crates/meilisearch/src/routes/indexes/mod.rs)
- [crates/meilisearch/src/routes/indexes/settings.rs](crates/meilisearch/src/routes/indexes/settings.rs)
- [crates/meilisearch/src/routes/indexes/similar.rs](crates/meilisearch/src/routes/indexes/similar.rs)
- [crates/meilisearch/src/routes/logs.rs](crates/meilisearch/src/routes/logs.rs)
- [crates/meilisearch/src/routes/mod.rs](crates/meilisearch/src/routes/mod.rs)
- [crates/meilisearch/src/routes/snapshot.rs](crates/meilisearch/src/routes/snapshot.rs)
- [crates/meilisearch/src/routes/swap_indexes.rs](crates/meilisearch/src/routes/swap_indexes.rs)
- [crates/meilisearch/src/routes/tasks.rs](crates/meilisearch/src/routes/tasks.rs)
- [crates/openapi-generator/.spectral.yaml](crates/openapi-generator/.spectral.yaml)
- [crates/openapi-generator/src/main.rs](crates/openapi-generator/src/main.rs)

</details>



This document provides comprehensive documentation of Meilisearch's REST API endpoints and their functionality. The API is built on the Actix Web framework and provides a RESTful HTTP interface for managing documents, performing searches, configuring settings, and monitoring system status.

The API specification is automatically generated using OpenAPI 3.0 standards with `utoipa` annotations throughout the codebase. All endpoints support JSON request/response formats and use bearer token authentication for access control.

This page covers:
- **OpenAPI Specification Generation** - How the API documentation is generated and maintained
- **Search Endpoints** - `/search`, `/multi-search`, `/similar`, `/facet-search` 
- **Document Management Endpoints** - CRUD operations for documents
- **Task Management API** - Monitoring and controlling asynchronous operations
- **Chat Completions (Enterprise)** - LLM-powered conversational search interface

For server configuration options, see page 6.1. For search engine internals, see page 2.3.

## OpenAPI Specification Generation

Meilisearch's API documentation is automatically generated from code annotations using the `utoipa` OpenAPI framework. This ensures that the API specification stays synchronized with the actual implementation.

### Generation Process

The OpenAPI specification is generated by the `openapi-generator` crate, which:

1.  **Collects Annotations** - Traverses `utoipa::OpenApi` implementations across all route modules [crates/openapi-generator/src/main.rs:54-54]().
2.  **Validates Specification** - Performs automated checks for summaries, descriptions, and path issues [crates/openapi-generator/src/main.rs:60-72]().
3.  **Lints Specification** - Uses `spectral` to ensure best practices and naming conventions [.github/workflows/check-openapi-file.yml:63-64]().
4.  **Generates Files** - Outputs the specification to a JSON file (default: `meilisearch-openapi.json`) [crates/openapi-generator/src/main.rs:85-95]().

```mermaid
graph LR
    ["utoipa Annotations in route modules"] --> ["openapi-generator"]
    ["SDK Repositories .code-samples.yaml"] --> ["openapi-generator"]
    
    ["openapi-generator"] --> ["Validation (summaries, descriptions, paths)"]
    ["Validation (summaries, descriptions, paths)"] --> ["meilisearch-openapi.json"]
    
    ["meilisearch-openapi.json"] --> ["swagger-cli validate"]
    ["meilisearch-openapi.json"] --> ["spectral lint"]
```

Sources: [crates/openapi-generator/src/main.rs:50-100](), [.github/workflows/check-openapi-file.yml:39-64](), [.github/workflows/sdks-tests.yml:1-13]()

### Annotation Structure

Each API endpoint is documented using `#[routes::path]` attributes, which provide metadata for OpenAPI generation. For example, the `list_indexes` endpoint defines its summary, description, and security requirements directly in the route definition [crates/meilisearch/src/routes/indexes/mod.rs:118-148]().

Request and response types use `#[derive(ToSchema)]` for automatic schema generation, such as `IndexView` [crates/meilisearch/src/routes/indexes/mod.rs:66-79]() or `SummarizedTaskView` [crates/meilisearch/src/routes/mod.rs:143-156](). The `MeilisearchApi` struct in [crates/meilisearch/src/routes/mod.rs:87-127]() aggregates all sub-API definitions and components.

Sources: [crates/meilisearch/src/routes/mod.rs:87-127](), [crates/meilisearch/src/routes/indexes/mod.rs:118-148](), [crates/meilisearch/src/routes/indexes/documents.rs:117-155]()

## API Architecture

Meilisearch provides a RESTful HTTP API organized into logical scopes. All routes are registered through Actix Web's service configuration in the `MeilisearchApi` definition [crates/meilisearch/src/routes/mod.rs:87-110]().

### Route Structure

**Top-Level API Routes**

```mermaid
graph TB
    ["MeilisearchApi"] --> ["/health"]
    ["MeilisearchApi"] --> ["/version"] 
    ["MeilisearchApi"] --> ["/stats"]
    ["MeilisearchApi"] --> ["/keys"]
    ["MeilisearchApi"] --> ["/tasks"]
    ["MeilisearchApi"] --> ["/batches"]
    ["MeilisearchApi"] --> ["/indexes"]
    ["MeilisearchApi"] --> ["/multi-search"]
    ["MeilisearchApi"] --> ["/dumps"]
    ["MeilisearchApi"] --> ["/snapshots"]
    ["MeilisearchApi"] --> ["/experimental-features"]
    ["MeilisearchApi"] --> ["/network"]
    ["MeilisearchApi"] --> ["/chats"]
    ["MeilisearchApi"] --> ["/webhooks"]
    ["MeilisearchApi"] --> ["/dynamic-search-rules"]
    ["MeilisearchApi"] --> ["/export"]
    ["MeilisearchApi"] --> ["/logs"]
    ["MeilisearchApi"] --> ["/metrics"]
    ["MeilisearchApi"] --> ["/swap-indexes"]
    
    ["/indexes"] --> ["/indexes/{index_uid}"]
    
    ["/indexes/{index_uid}"] --> ["/documents"]
    ["/indexes/{index_uid}"] --> ["/search"]
    ["/indexes/{index_uid}"] --> ["/facet-search"]
    ["/indexes/{index_uid}"] --> ["/similar"]
    ["/indexes/{index_uid}"] --> ["/settings"]
    ["/indexes/{index_uid}"] --> ["/compact"]
    ["/indexes/{index_uid}"] --> ["/fields"]
    ["/indexes/{index_uid}"] --> ["/stats"]
```

Sources: [crates/meilisearch/src/routes/mod.rs:87-110](), [crates/meilisearch/src/routes/indexes/mod.rs:42-54](), [crates/meilisearch/src/routes/indexes/documents.rs:98-106]()

### Request Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant ActixWeb as "actix_web::App"
    participant Auth as "GuardedData<ActionPolicy>"
    participant Handler as "Route Handler"
    participant Scheduler as "IndexScheduler"
    
    Client->>ActixWeb: "HTTP Request"
    ActixWeb->>Auth: "extract_authentication"
    
    alt Valid Authentication
        Auth->>Handler: "GuardedData<ActionPolicy, Data<T>>"
        
        alt Asynchronous Operation
            Handler->>Scheduler: "register(KindWithContent)"
            Scheduler-->>Handler: "Task"
            Handler-->>Client: "HTTP 202 Accepted (SummarizedTaskView)"
        else Synchronous Operation
            Handler->>Handler: "Execute Logic"
            Handler-->>Client: "HTTP 200 OK"
        end
        
    else Invalid Authentication
        Auth-->>Client: "HTTP 401 Unauthorized"
    end
```

Sources: [crates/meilisearch/src/routes/indexes/documents.rs:98-106](), [crates/meilisearch/src/routes/indexes/compact.rs:58-76](), [crates/meilisearch/src/routes/indexes/settings.rs:114-130]()

## Core API Categories

### Document Management
The document management API provides CRUD operations for managing documents within indexes. Operations include adding, updating, retrieving, and deleting documents. Supported formats include JSON, NDJSON, and CSV [crates/meilisearch/src/routes/indexes/documents.rs:71-73]().

| Operation | Method | Endpoint Pattern | Description |
|-----------|--------|------------------|-------------|
| Get Document | GET | `/indexes/{indexUid}/documents/{documentId}` | Retrieve single document |
| List Documents | GET | `/indexes/{indexUid}/documents` | Browse documents with pagination |
| Fetch Documents | POST | `/indexes/{indexUid}/documents/fetch` | Query documents with filters |
| Add/Replace | POST | `/indexes/{indexUid}/documents` | Replace documents completely |
| Add/Update | PUT | `/indexes/{indexUid}/documents` | Partial document updates |
| Delete Batch | POST | `/indexes/{indexUid}/documents/delete-batch` | Remove multiple documents by ID |
| Delete by Filter | POST | `/indexes/{indexUid}/documents/delete` | Remove documents matching filter |
| Edit by Function | POST | `/indexes/{indexUid}/documents/edit` | Transform documents with function |

For details, see [Document Management](#7.3).
Sources: [crates/meilisearch/src/routes/indexes/documents.rs:98-106]()

### Search Endpoints

Meilisearch provides multiple search endpoints for different query patterns. The core search functionality is accessible via `GET` and `POST` on `/{index_uid}/search` [crates/meilisearch/src/routes/indexes/mod.rs:51]().

- **Multi-Search**: Executes multiple queries across different indexes in one request [crates/meilisearch/src/routes/mod.rs:102]().
- **Similar Documents**: Finds documents semantically similar to a reference document [crates/meilisearch/src/routes/indexes/similar.rs:27-38]().
- **Facet Search**: Searches for values within a specific facet [crates/meilisearch/src/routes/indexes/mod.rs:47]().

For details, see [Search Endpoints](#7.2).

### Task Management API

Asynchronous operations (like document indexing or settings updates) are managed through the Tasks API. Tasks are often grouped into **Batches** for efficient processing [crates/meilisearch/src/routes/batches.rs:31-33]().

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/tasks` | List tasks with filtering and pagination |
| GET | `/tasks/{task_id}` | Get specific task details |
| POST | `/tasks/cancel` | Cancel enqueued or processing tasks |
| GET | `/batches` | List batches of tasks |
| GET | `/batches/{batch_id}` | Get specific batch details |

For details, see [Task Management API](#7.4).
Sources: [crates/meilisearch/src/routes/tasks.rs:36-44](), [crates/meilisearch/src/routes/batches.rs:23-29]()

### Settings API

The settings API allows for fine-grained control over index behavior, including searchable attributes, ranking rules, and typo tolerance. Settings can be updated globally via `PATCH /settings` or individually via sub-routes [crates/meilisearch/src/routes/indexes/settings.rs:41-54]().

For details, see [Index Settings](#6.2).

### Enterprise Features (EE)

Enterprise-specific endpoints include advanced networking, sharding management, and chat completions for LLM-integrated search.

- **Chat Completions**: Conversational interface using search as a tool [crates/meilisearch/src/routes/mod.rs:92]().
- **Network**: Management of remote instances and shards [crates/meilisearch/src/routes/mod.rs:106]().

For details, see [Chat Completions (Enterprise)](#7.5) and [Enterprise Edition](#1.3).

## Authentication

Access to API endpoints is controlled via API Keys. Each key has a set of allowed `actions` (e.g., `documents.add`, `search`) and `indexes` [crates/meilisearch/src/routes/api_key.rs:41-48]().

- **Master Key**: Used to create and manage other API keys.
- **API Keys**: Can be restricted by expiration date, specific indexes, and specific actions [crates/meilisearch/src/routes/api_key.rs:53-68]().

Sources: [crates/meilisearch/src/routes/api_key.rs:24-36](), [crates/meilisearch/src/extractors/authentication/policies.rs]()

---

# Page: OpenAPI Specification

# OpenAPI Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-openapi-file.yml](.github/workflows/check-openapi-file.yml)
- [.github/workflows/db-change-comments.yml](.github/workflows/db-change-comments.yml)
- [.github/workflows/db-change-missing.yml](.github/workflows/db-change-missing.yml)
- [.github/workflows/sdks-tests.yml](.github/workflows/sdks-tests.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/openapi-generator/.spectral.yaml](crates/openapi-generator/.spectral.yaml)
- [crates/openapi-generator/Cargo.toml](crates/openapi-generator/Cargo.toml)
- [crates/openapi-generator/src/main.rs](crates/openapi-generator/src/main.rs)

</details>



This document describes Meilisearch's OpenAPI specification generation system, which automatically produces machine-readable API documentation from source code annotations. The system generates OpenAPI 3.0 compliant JSON specifications that include endpoint definitions, request/response schemas, and code samples.

## Purpose and Scope

The OpenAPI specification system serves several purposes:
- **API Documentation**: Generates machine-readable specifications for tools like Redocly, Mintlify, and Swagger UI.
- **Quality Assurance**: Validates that all routes have proper documentation, summaries, descriptions, and examples through automated CI checks.
- **Explicit Parameter Validation**: Ensures that API parameters have explicit requirement statuses to avoid inference errors.
- **CI/CD Integration**: Automatically checks the specification during pull requests to prevent documentation regressions.

The system is implemented as a standalone crate `openapi-generator` located in `crates/openapi-generator` [[crates/openapi-generator/Cargo.toml:1-5]](). It extracts OpenAPI metadata from `utoipa` annotations in the main `meilisearch` crate's route handlers [[crates/openapi-generator/src/main.rs:7-12]]().

Sources: [crates/openapi-generator/src/main.rs:1-50](), [crates/openapi-generator/Cargo.toml:1-13]()

## Architecture Overview

The generation process bridges the gap between Rust source code and the final JSON specification.

```mermaid
graph TB
    subgraph "Source Code Entity Space"
        Routes["Route Handlers<br/>crates/meilisearch/src/routes/*"]
        UtoipaPath["#[utoipa::path]"]
        MeilisearchApi["MeilisearchApi Struct"]
        OpenApiTrait["utoipa::OpenApi Trait"]
    end
    
    subgraph "OpenAPI Generator Crate"
        Main["main.rs<br/>main()"]
        Cli["Cli Struct<br/>clap::Parser"]
        CheckSummaries["check_all_routes_have_summaries()"]
        CheckPaths["check_path_issues()"]
        CheckDocs["check_docs()"]
        CheckParams["check_params()"]
    end
    
    subgraph "External Tooling"
        SwaggerCLI["swagger-cli validate"]
        Spectral["spectral lint"]
        SpectralConfig[".spectral.yaml"]
    end
    
    Routes -- annotated with --> UtoipaPath
    UtoipaPath -- collected by --> MeilisearchApi
    MeilisearchApi -- implements --> OpenApiTrait
    
    Main -- calls --> MeilisearchApi
    Cli -- configures --> Main
    
    Main -- triggers --> CheckSummaries
    Main -- triggers --> CheckPaths
    Main -- triggers --> CheckDocs
    Main -- triggers --> CheckParams
    
    Main -- writes --> OutputFile["meilisearch-openapi.json"]
    OutputFile -- validated by --> SwaggerCLI
    OutputFile -- linted by --> Spectral
    Spectral -- uses --> SpectralConfig
```
**Diagram: OpenAPI Generation and Validation Flow**

The `MeilisearchApi` struct in the `meilisearch` crate serves as the central registry for all API routes [[crates/openapi-generator/src/main.rs:54-57]](). The `openapi-generator` tool then performs a series of semantic checks on the generated JSON before writing it to disk [[crates/openapi-generator/src/main.rs:59-99]]().

Sources: [crates/openapi-generator/src/main.rs:17-100](), [.github/workflows/check-openapi-file.yml:39-65]()

## OpenAPI Generation Process

### CLI Interface

The `openapi-generator` provides a CLI to control the generation and validation behavior, primarily used within GitHub Actions.

| Option | Type | Description |
|--------|------|-------------|
| `-o, --output <FILE>` | `PathBuf` | Output file path (default: `meilisearch-openapi.json`) [[crates/openapi-generator/src/main.rs:21-23]]() |
| `-p, --pretty` | `bool` | Pretty print the JSON output [[crates/openapi-generator/src/main.rs:25-27]]() |
| `--check-summaries` | `bool` | Check that all routes have a summary [[crates/openapi-generator/src/main.rs:29-31]]() |
| `--check-descriptions` | `bool` | Check that all routes have a description [[crates/openapi-generator/src/main.rs:33-35]]() |
| `--check-paths` | `bool` | Check for duplicate routes and path issues [[crates/openapi-generator/src/main.rs:37-39]]() |
| `--check-docs` | `bool` | Check parameter descriptions, 2xx response examples, and schema properties [[crates/openapi-generator/src/main.rs:41-43]]() |
| `--check-params` | `bool` | Check for explicit `required = true/false` in code [[crates/openapi-generator/src/main.rs:45-47]]() |

Sources: [crates/openapi-generator/src/main.rs:17-48]()

### Code Annotations with utoipa

Meilisearch uses `utoipa` to extract API metadata directly from Rust doc-comments and attributes.

- **Summaries and Descriptions**: The generator parses doc-comments. The first line becomes the `summary`, and subsequent lines become the `description` [[crates/openapi-generator/src/main.rs:133-142]]().
- **Path Attributes**: The `#[utoipa::path(...)]` attribute defines the HTTP method, path, tags, security, and response bodies [[crates/openapi-generator/src/main.rs:140-141]]().

```mermaid
graph LR
    subgraph "Rust Source"
        DocComment["/// Summary line<br/>///<br/>/// Description text"]
        UtoipaAttr["#[utoipa::path(post, path='/indexes', ...)]"]
        Handler["async fn create_index()"]
    end
    
    subgraph "OpenAPI JSON"
        SummaryField["summary: 'Summary line'"]
        DescField["description: 'Description text'"]
        PathField["/indexes: { post: { ... } }"]
    end
    
    DocComment --> SummaryField
    DocComment --> DescField
    UtoipaAttr --> PathField
    Handler -. associated with .-> UtoipaAttr
```
**Diagram: Doc-Comment to OpenAPI Mapping**

Sources: [crates/openapi-generator/src/main.rs:108-142]()

## Validation Logic

The generator implements several critical checks to maintain documentation quality.

### Path and Summary Validation
The `check_path_issues` function ensures all paths start with `/`, do not contain double slashes `//`, and are not duplicates [[crates/openapi-generator/src/main.rs:190-205]](). The `check_all_routes_have_summaries` and `check_all_routes_have_descriptions` functions iterate through the `paths` object to ensure no operation is missing these fields [[crates/openapi-generator/src/main.rs:147-182]]().

### Documentation and Parameter Checks
- **`check_docs`**: Validates that parameters have descriptions, 2xx responses have examples, and schema properties are documented [[crates/openapi-generator/src/main.rs:41-43]]().
- **`check_params`**: Ensures that query and body parameters have explicit `required` fields in the code, rather than relying on `utoipa` inference [[crates/openapi-generator/src/main.rs:80-82]]().

Sources: [crates/openapi-generator/src/main.rs:147-205](), [crates/openapi-generator/src/main.rs:41-82]()

## CI/CD Workflow Integration

The OpenAPI specification is continuously validated via GitHub Actions in `.github/workflows/check-openapi-file.yml`.

1. **Environment Setup**: Installs Rust and Node.js [[.github/workflows/check-openapi-file.yml:25-34]]().
2. **Tool Installation**: Installs `swagger-cli` and `spectral-cli` via npm [[.github/workflows/check-openapi-file.yml:36-37]]().
3. **Generation**: Runs `cargo run -p openapi-generator` to create the JSON file [[.github/workflows/check-openapi-file.yml:39-40]]().
4. **Internal Checks**: Executes all `--check-*` flags [[.github/workflows/check-openapi-file.yml:42-55]]().
5. **External Validation**: 
    - `swagger-cli validate` checks for schema compliance [[.github/workflows/check-openapi-file.yml:58-59]]().
    - `spectral lint` checks for best practices using `crates/openapi-generator/.spectral.yaml` [[.github/workflows/check-openapi-file.yml:63-64]]().

### Spectral Linting
The linting process uses a specific ruleset that disables certain standard warnings, such as `oas3-operation-security-defined` and `oas3-unused-component`, to accommodate Meilisearch's specific API key implementation and `utoipa`'s generation patterns [[crates/openapi-generator/.spectral.yaml:1-10]]().

Sources: [.github/workflows/check-openapi-file.yml:1-65](), [crates/openapi-generator/.spectral.yaml:1-20]()

---

# Page: Search Endpoints

# Search Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/meilisearch/src/documents_retrieval/mod.rs](crates/meilisearch/src/documents_retrieval/mod.rs)
- [crates/meilisearch/src/metrics.rs](crates/meilisearch/src/metrics.rs)
- [crates/meilisearch/src/personalization/mod.rs](crates/meilisearch/src/personalization/mod.rs)
- [crates/meilisearch/src/routes/api_key.rs](crates/meilisearch/src/routes/api_key.rs)
- [crates/meilisearch/src/routes/batches.rs](crates/meilisearch/src/routes/batches.rs)
- [crates/meilisearch/src/routes/dump.rs](crates/meilisearch/src/routes/dump.rs)
- [crates/meilisearch/src/routes/indexes/compact.rs](crates/meilisearch/src/routes/indexes/compact.rs)
- [crates/meilisearch/src/routes/indexes/documents.rs](crates/meilisearch/src/routes/indexes/documents.rs)
- [crates/meilisearch/src/routes/indexes/facet_search.rs](crates/meilisearch/src/routes/indexes/facet_search.rs)
- [crates/meilisearch/src/routes/indexes/mod.rs](crates/meilisearch/src/routes/indexes/mod.rs)
- [crates/meilisearch/src/routes/indexes/search.rs](crates/meilisearch/src/routes/indexes/search.rs)
- [crates/meilisearch/src/routes/indexes/search_analytics.rs](crates/meilisearch/src/routes/indexes/search_analytics.rs)
- [crates/meilisearch/src/routes/indexes/settings.rs](crates/meilisearch/src/routes/indexes/settings.rs)
- [crates/meilisearch/src/routes/indexes/similar.rs](crates/meilisearch/src/routes/indexes/similar.rs)
- [crates/meilisearch/src/routes/indexes/similar_analytics.rs](crates/meilisearch/src/routes/indexes/similar_analytics.rs)
- [crates/meilisearch/src/routes/logs.rs](crates/meilisearch/src/routes/logs.rs)
- [crates/meilisearch/src/routes/metrics.rs](crates/meilisearch/src/routes/metrics.rs)
- [crates/meilisearch/src/routes/mod.rs](crates/meilisearch/src/routes/mod.rs)
- [crates/meilisearch/src/routes/multi_search.rs](crates/meilisearch/src/routes/multi_search.rs)
- [crates/meilisearch/src/routes/multi_search_analytics.rs](crates/meilisearch/src/routes/multi_search_analytics.rs)
- [crates/meilisearch/src/routes/snapshot.rs](crates/meilisearch/src/routes/snapshot.rs)
- [crates/meilisearch/src/routes/swap_indexes.rs](crates/meilisearch/src/routes/swap_indexes.rs)
- [crates/meilisearch/src/routes/tasks.rs](crates/meilisearch/src/routes/tasks.rs)
- [crates/meilisearch/src/search/federated/perform.rs](crates/meilisearch/src/search/federated/perform.rs)
- [crates/meilisearch/src/search/federated/types.rs](crates/meilisearch/src/search/federated/types.rs)
- [crates/meilisearch/src/search/mod.rs](crates/meilisearch/src/search/mod.rs)
- [crates/meilisearch/src/search_queue.rs](crates/meilisearch/src/search_queue.rs)
- [crates/meilisearch/tests/similar/mod.rs](crates/meilisearch/tests/similar/mod.rs)
- [crates/milli/src/search/facet/search.rs](crates/milli/src/search/facet/search.rs)

</details>



This document describes the HTTP search endpoints exposed by Meilisearch, including single-index search, multi-search, federated search, similar documents, and facet search. These endpoints allow clients to query indexed documents using various search modalities including keyword search, semantic/vector search, and hybrid search.

For information about the search engine core implementation that powers these endpoints, see [Search System](#4). For OpenAPI specification generation, see [OpenAPI Specification](#7.1).

## Overview

Meilisearch exposes four primary search endpoint categories:

| Endpoint | Purpose | Federation Support |
|----------|---------|-------------------|
| `GET/POST /indexes/{uid}/search` | Single-index keyword, semantic, or hybrid search | Via `use_network` parameter |
| `POST /multi-search` | Multi-index search with optional result federation | Via `federation` object |
| `GET/POST /indexes/{uid}/similar` | Vector similarity search for finding similar documents | No |
| `POST /indexes/{uid}/facet-search` | Search for facet values with prefix matching | No |

All search endpoints are configured in the route handlers located at [crates/meilisearch/src/routes/indexes/mod.rs:46-55]() and [crates/meilisearch/src/routes/multi_search.rs:31-40]().

Sources: [crates/meilisearch/src/routes/indexes/mod.rs:46-55](), [crates/meilisearch/src/routes/multi_search.rs:31-40]()

## Endpoint Routing Architecture

```mermaid
graph TB
    Router["actix-web Router"]
    IndexScope["indexes/{index_uid} Scope"]
    MultiSearch["multi-search Scope"]
    
    SearchResource["search Resource"]
    SimilarResource["similar Resource"]
    FacetResource["facet-search Resource"]
    MultiResource["'' (root) Resource"]
    
    SearchGET["search_with_url_query<br/>GET handler"]
    SearchPOST["search_with_post<br/>POST handler"]
    SimilarGET["similar_get<br/>GET handler"]
    SimilarPOST["similar_post<br/>POST handler"]
    FacetPOST["search<br/>POST handler"]
    MultiPOST["multi_search_with_post<br/>POST handler"]
    
    SeqHandler1["SeqHandler wrapper"]
    SeqHandler2["SeqHandler wrapper"]
    SeqHandler3["SeqHandler wrapper"]
    SeqHandler4["SeqHandler wrapper"]
    SeqHandler5["SeqHandler wrapper"]
    SeqHandler6["SeqHandler wrapper"]
    
    Router --> IndexScope
    Router --> MultiSearch
    
    IndexScope --> SearchResource
    IndexScope --> SimilarResource
    IndexScope --> FacetResource
    
    MultiSearch --> MultiResource
    
    SearchResource --> SeqHandler1
    SearchResource --> SeqHandler2
    SimilarResource --> SeqHandler3
    SimilarResource --> SeqHandler4
    FacetResource --> SeqHandler5
    MultiResource --> SeqHandler6
    
    SeqHandler1 --> SearchGET
    SeqHandler2 --> SearchPOST
    SeqHandler3 --> SimilarGET
    SeqHandler4 --> SimilarPOST
    SeqHandler5 --> FacetPOST
    SeqHandler6 --> MultiPOST
```

Sources: [crates/meilisearch/src/routes/indexes/search.rs:38-54](), [crates/meilisearch/src/routes/indexes/similar.rs:43-49](), [crates/meilisearch/src/routes/indexes/facet_search.rs:34-45](), [crates/meilisearch/src/routes/multi_search.rs:31-40]()

## Single Index Search

The single index search endpoint (`/indexes/{uid}/search`) supports both GET and POST methods. POST is preferred for better performance due to preflight request caching.

### Request Structures

```mermaid
graph TB
    subgraph "GET Request"
        SearchQueryGet["SearchQueryGet<br/>Query Parameters"]
        TryInto1["TryFrom conversion"]
        SearchQueryGet --> TryInto1
    end
    
    subgraph "POST Request"
        SearchQueryPost["SearchQuery<br/>JSON Body"]
    end
    
    subgraph "Common Processing"
        SearchQuery["SearchQuery<br/>Unified Structure"]
        SearchParams["SearchParams"]
        PerformSearch["perform_search function"]
    end
    
    TryInto1 --> SearchQuery
    SearchQueryPost --> SearchQuery
    SearchQuery --> SearchParams
    SearchParams --> PerformSearch
```

The `SearchQueryGet` structure [crates/meilisearch/src/routes/indexes/search.rs:57-227]() contains query parameters for GET requests, which are converted to `SearchQuery` [crates/meilisearch/src/search/mod.rs:89-217]() via `TryFrom` [crates/meilisearch/src/routes/indexes/search.rs:263-337]().

Sources: [crates/meilisearch/src/routes/indexes/search.rs:57-227](), [crates/meilisearch/src/search/mod.rs:89-217](), [crates/meilisearch/src/routes/indexes/search.rs:263-337]()

### Key Query Parameters

The `SearchQuery` structure contains all search parameters:

| Parameter Group | Key Fields | Description |
|----------------|------------|-------------|
| **Query** | `q`, `vector`, `media`, `hybrid` | Search query text, vector, multimodal content, or hybrid configuration |
| **Pagination** | `offset`, `limit`, `page`, `hits_per_page` | Result pagination (offset/limit or page-based) |
| **Filtering** | `filter`, `facets`, `distinct` | Filter expressions, facet requests, deduplication |
| **Sorting** | `sort` | Sort criteria (attribute:asc/desc, _geoPoint) |
| **Formatting** | `attributes_to_retrieve`, `attributes_to_crop`, `crop_length`, `attributes_to_highlight`, `highlight_pre_tag`, `highlight_post_tag`, `crop_marker` | Result formatting and highlighting |
| **Matching** | `matching_strategy`, `attributes_to_search_on` | Matching strategy (last/all/frequency), attribute restriction |
| **Scoring** | `show_ranking_score`, `show_ranking_score_details`, `ranking_score_threshold` | Ranking score visibility and filtering |
| **Advanced** | `retrieve_vectors`, `locales`, `personalize`, `use_network` | Vector retrieval, localization, personalization, network queries |

Sources: [crates/meilisearch/src/search/mod.rs:89-217]()

### Hybrid Search Configuration

The `hybrid` parameter enables hybrid search combining keyword and semantic search:

```mermaid
graph TB
    HybridQuery["HybridQuery"]
    SemanticRatio["semantic_ratio: SemanticRatio<br/>0.0 = keyword only<br/>1.0 = semantic only<br/>Default: 0.5"]
    Embedder["embedder: String<br/>Name of configured embedder"]
    
    SearchKind["SearchKind enum"]
    KeywordOnly["KeywordOnly"]
    SemanticOnly["SemanticOnly"]
    Hybrid["Hybrid"]
    
    HybridQuery --> SemanticRatio
    HybridQuery --> Embedder
    
    SearchKind --> KeywordOnly
    SearchKind --> SemanticOnly
    SearchKind --> Hybrid
    
    Hybrid -.-> HybridQuery
```

The `HybridQuery` [crates/meilisearch/src/search/mod.rs:456-468]() specifies the semantic ratio and embedder name. This is converted to `SearchKind::Hybrid` [crates/meilisearch/src/search/mod.rs:471-475]() during search execution.

Sources: [crates/meilisearch/src/search/mod.rs:456-475]()

### Network-Distributed Search

The `use_network` parameter enables distributed search across a network topology. When `use_network: true` is specified, the search query is processed via `perform_federated_search` [crates/meilisearch/src/search/federated/perform.rs:60-71]().

1. **Partitioning**: The system partitions the queries by host and index to guarantee that all queries to a particular index use the same read transaction [crates/meilisearch/src/search/federated/perform.rs:163-169]().
2. **Network Check**: If the search is a proxy search, the `network` experimental feature flag is checked [crates/meilisearch/src/search/federated/perform.rs:72-74]().
3. **Pagination Handling**: The required hit count is calculated based on the federation page and hits_per_page settings [crates/meilisearch/src/search/federated/perform.rs:80-91]().

Sources: [crates/meilisearch/src/search/federated/perform.rs:60-91](), [crates/meilisearch/src/search/federated/perform.rs:163-171]()

### Search Execution Flow

```mermaid
graph TB
    Handler["search_with_url_query or<br/>search_with_post"]
    Permit["SearchQueue::try_get_search_permit"]
    AddRules["add_search_rules<br/>Apply tenant token filters"]
    SearchFn["search function"]
    
    SearchKindFn["search_kind function"]
    PerformSearch["perform_search"]
    PerformFederated["perform_federated_search"]
    
    Personalization["PersonalizationService::rerank_search_results"]
    
    Handler --> Permit
    Permit --> AddRules
    AddRules --> SearchFn
    
    SearchFn --> SearchKindFn
    SearchKindFn --> PerformSearch
    SearchKindFn --> PerformFederated
    
    PerformSearch --> Personalization
    
    Personalization --> Result["SearchResult"]
```

The execution flow [crates/meilisearch/src/routes/indexes/search.rs:420-472]() follows these steps:

1. **Permit acquisition**: Get a search permit from `SearchQueue` to limit concurrent searches [crates/meilisearch/src/routes/indexes/search.rs:433]().
2. **Rule application**: Apply search rules from tenant tokens [crates/meilisearch/src/routes/indexes/search.rs:440-442]().
3. **Search execution**: Call the `search` function [crates/meilisearch/src/routes/indexes/search.rs:448-458]().
4. **Personalization**: If requested, rerank results using `PersonalizationService` [crates/meilisearch/src/personalization/mod.rs:346-368]().

Sources: [crates/meilisearch/src/routes/indexes/search.rs:420-472](), [crates/meilisearch/src/personalization/mod.rs:346-368]()

### Response Format

The `SearchResult` structure [crates/meilisearch/src/search/mod.rs:707-747]() contains hits, processing time, and metadata. Optional fields like `facetDistribution`, `facetStats`, and `_rankingScoreDetails` are included based on query parameters.

Sources: [crates/meilisearch/src/search/mod.rs:707-747]()

## Multi-Search and Federated Search

The `/multi-search` endpoint [crates/meilisearch/src/routes/multi_search.rs:149-156]() allows bundling multiple search queries in a single HTTP request.

### Request Structure

The `FederatedSearch` structure [crates/meilisearch/src/search/federated/types.rs:164-173]() contains:
- `queries`: Array of `SearchQueryWithIndex` [crates/meilisearch/src/search/mod.rs:594-705]().
- `federation`: Optional `Federation` configuration [crates/meilisearch/src/search/federated/types.rs:90-122]().

Sources: [crates/meilisearch/src/search/federated/types.rs:164-173](), [crates/meilisearch/src/search/mod.rs:594-705](), [crates/meilisearch/src/search/federated/types.rs:90-122]()

### Federated Search Implementation

When `federation` is specified, results are merged across indexes using the `perform_federated_search` function [crates/meilisearch/src/search/federated/perform.rs:60-71]().

1. **Hydration Cache**: If foreign keys are enabled, the system initializes a `HydrationContext` to handle cross-index document references [crates/meilisearch/src/search/federated/perform.rs:114-144]().
2. **Parallel Remote Execution**: Remote searches are initiated as asynchronous tasks [crates/meilisearch/src/search/federated/perform.rs:173-179]().
3. **Result Merging**: Hits from different indexes are merged into a single page using weighted scores [crates/meilisearch/src/search/federated/perform.rs:246-258]().

Sources: [crates/meilisearch/src/search/federated/perform.rs:60-258]()

### Federation Options

Each query can specify `FederationOptions` [crates/meilisearch/src/search/federated/types.rs:40-54](), including a `weight` [crates/meilisearch/src/search/federated/types.rs:42]() which acts as a multiplier for ranking scores during merging.

Sources: [crates/meilisearch/src/search/federated/types.rs:40-54]()

## Similar Documents

The `/indexes/{uid}/similar` endpoint [crates/meilisearch/src/routes/indexes/similar.rs:107-133]() finds documents similar to a target document using vector similarity.

The `perform_similar` function [crates/meilisearch/src/search/mod.rs:930-1000]() retrieves the source document's embedding and performs a semantic search to find similar documents.

Sources: [crates/meilisearch/src/routes/indexes/similar.rs:107-133](), [crates/meilisearch/src/search/mod.rs:930-1000]()

## Facet Search

The `/indexes/{uid}/facet-search` endpoint [crates/meilisearch/src/routes/indexes/facet_search.rs:34-45]() searches for facet values within a given facet attribute.

The implementation [crates/meilisearch/src/routes/indexes/facet_search.rs:190-242]() validates that the `facet_name` is filterable and then uses `milli::SearchForFacetValues` to retrieve matching values and their counts.

Sources: [crates/meilisearch/src/routes/indexes/facet_search.rs:190-242]()

## Concurrency and Performance

Search requests are governed by a `SearchQueue` to prevent system overload. The `try_get_search_permit()` method is called at the start of search handlers [crates/meilisearch/src/routes/indexes/search.rs:433](), [crates/meilisearch/src/routes/multi_search.rs:163]().

The `Meili-Include-Metadata` header can be used to include performance and ranking details in the response [crates/meilisearch/src/routes/mod.rs:134-140]().

Sources: [crates/meilisearch/src/routes/indexes/search.rs:433](), [crates/meilisearch/src/routes/multi_search.rs:163](), [crates/meilisearch/src/routes/mod.rs:134-140]()

---

# Page: Document Management

# Document Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/file-store/src/lib.rs](crates/file-store/src/lib.rs)
- [crates/index-scheduler/src/index_mapper/index_map.rs](crates/index-scheduler/src/index_mapper/index_map.rs)
- [crates/index-scheduler/src/index_mapper/mod.rs](crates/index-scheduler/src/index_mapper/mod.rs)
- [crates/index-scheduler/src/scheduler/snapshots/test_document_addition.rs/test_mixed_document_addition/all_tasks_processed.snap](crates/index-scheduler/src/scheduler/snapshots/test_document_addition.rs/test_mixed_document_addition/all_tasks_processed.snap)
- [crates/index-scheduler/src/scheduler/test.rs](crates/index-scheduler/src/scheduler/test.rs)
- [crates/index-scheduler/src/scheduler/test_document_addition.rs](crates/index-scheduler/src/scheduler/test_document_addition.rs)
- [crates/index-scheduler/src/scheduler/test_embedders.rs](crates/index-scheduler/src/scheduler/test_embedders.rs)
- [crates/meilisearch-types/src/document_formats.rs](crates/meilisearch-types/src/document_formats.rs)
- [crates/meilisearch/src/routes/api_key.rs](crates/meilisearch/src/routes/api_key.rs)
- [crates/meilisearch/src/routes/batches.rs](crates/meilisearch/src/routes/batches.rs)
- [crates/meilisearch/src/routes/dump.rs](crates/meilisearch/src/routes/dump.rs)
- [crates/meilisearch/src/routes/indexes/compact.rs](crates/meilisearch/src/routes/indexes/compact.rs)
- [crates/meilisearch/src/routes/indexes/documents.rs](crates/meilisearch/src/routes/indexes/documents.rs)
- [crates/meilisearch/src/routes/indexes/mod.rs](crates/meilisearch/src/routes/indexes/mod.rs)
- [crates/meilisearch/src/routes/indexes/settings.rs](crates/meilisearch/src/routes/indexes/settings.rs)
- [crates/meilisearch/src/routes/indexes/similar.rs](crates/meilisearch/src/routes/indexes/similar.rs)
- [crates/meilisearch/src/routes/logs.rs](crates/meilisearch/src/routes/logs.rs)
- [crates/meilisearch/src/routes/mod.rs](crates/meilisearch/src/routes/mod.rs)
- [crates/meilisearch/src/routes/snapshot.rs](crates/meilisearch/src/routes/snapshot.rs)
- [crates/meilisearch/src/routes/swap_indexes.rs](crates/meilisearch/src/routes/swap_indexes.rs)
- [crates/meilisearch/src/routes/tasks.rs](crates/meilisearch/src/routes/tasks.rs)
- [crates/meilisearch/tests/documents/add_documents.rs](crates/meilisearch/tests/documents/add_documents.rs)
- [crates/meilisearch/tests/documents/delete_documents.rs](crates/meilisearch/tests/documents/delete_documents.rs)
- [crates/meilisearch/tests/index/create_index.rs](crates/meilisearch/tests/index/create_index.rs)

</details>



This page documents Meilisearch's document management system, covering the HTTP API endpoints for adding, updating, and deleting documents, as well as the internal processing pipeline that transforms these operations into database updates. Document operations are asynchronous and processed through the `IndexScheduler` task queue.

## Document Operations API

Meilisearch provides HTTP endpoints for document addition, update, and deletion. These operations create tasks that are processed asynchronously by the `IndexScheduler`.

### Document Addition/Update Endpoints

**Document Addition/Update Endpoints**

```mermaid
graph TB
    subgraph "HTTP Endpoints"
        POST["/indexes/{uid}/documents<br/>POST - Replace"]
        PUT["/indexes/{uid}/documents<br/>PUT - Update"]
    end
    
    subgraph "Request Processing"
        extract_mime["extract_mime_type()<br/>Validate Content-Type"]
        document_addition["document_addition()<br/>Process payload"]
    end
    
    subgraph "Task Creation"
        KindWithContent["KindWithContent::DocumentAdditionOrUpdate"]
        register["IndexScheduler::register()"]
        TaskView["SummarizedTaskView"]
    end
    
    subgraph "Supported Formats"
        JSON["application/json"]
        NDJSON["application/x-ndjson"]
        CSV["text/csv"]
    end
    
    POST --> extract_mime
    PUT --> extract_mime
    extract_mime --> document_addition
    
    document_addition --> KindWithContent
    KindWithContent --> register
    register --> TaskView
    
    JSON -.-> extract_mime
    NDJSON -.-> extract_mime
    CSV -.-> extract_mime
```

The key difference between POST and PUT:
- **POST (Replace)**: Uses `IndexDocumentsMethod::ReplaceDocuments` - completely replaces existing documents [crates/meilisearch/src/routes/indexes/documents.rs:671-709]().
- **PUT (Update)**: Uses `IndexDocumentsMethod::UpdateDocuments` - merges with existing documents, preserving unspecified fields [crates/meilisearch/src/routes/indexes/documents.rs:711-749]().

Both endpoints accept query parameters handled by `DocumentAdditionQuery`:
- `primaryKey`: Optional primary key field name [crates/meilisearch/src/routes/indexes/documents.rs:679]().
- `csvDelimiter`: CSV delimiter character (CSV format only) [crates/meilisearch/src/routes/indexes/documents.rs:682]().

Sources: [crates/meilisearch/src/routes/indexes/documents.rs:671-831](), [crates/meilisearch/src/routes/indexes/documents.rs:17-40]()

### Document Deletion Endpoints

**Document Deletion Operations**

```mermaid
graph TB
    subgraph "Deletion Endpoints"
        DELETE_single["DELETE /indexes/{uid}/documents/{doc_id}"]
        DELETE_all["DELETE /indexes/{uid}/documents"]
        POST_batch["POST /indexes/{uid}/documents/delete-batch"]
        POST_filter["POST /indexes/{uid}/documents/delete"]
    end
    
    subgraph "Task Types"
        DocumentDeletion["KindWithContent::DocumentDeletion<br/>document_ids"]
        DocumentClear["KindWithContent::DocumentClear"]
        DeletionByFilter["KindWithContent::DocumentDeletionByFilter<br/>filter_expr"]
    end
    
    subgraph "Processing"
        register["IndexScheduler::register()"]
        TaskView["SummarizedTaskView"]
    end
    
    DELETE_single --> DocumentDeletion
    DELETE_all --> DocumentClear
    POST_batch --> DocumentDeletion
    POST_filter --> DeletionByFilter
    
    DocumentDeletion --> register
    DocumentClear --> register
    DeletionByFilter --> register
    
    register --> TaskView
```

| Endpoint | Method | Task Type | Implementation |
|----------|--------|-----------|------------|
| `/indexes/{uid}/documents/{doc_id}` | DELETE | `KindWithContent::DocumentDeletion` | [crates/meilisearch/src/routes/indexes/documents.rs:274-299]() |
| `/indexes/{uid}/documents` | DELETE | `KindWithContent::DocumentClear` | [crates/meilisearch/src/routes/indexes/documents.rs:751-779]() |
| `/indexes/{uid}/documents/delete-batch` | POST | `KindWithContent::DocumentDeletion` | [crates/meilisearch/src/routes/indexes/documents.rs:400-430]() |
| `/indexes/{uid}/documents/delete` | POST | `KindWithContent::DocumentDeletionByFilter` | [crates/meilisearch/src/routes/indexes/documents.rs:432-470]() |

Sources: [crates/meilisearch/src/routes/indexes/documents.rs:274-299](), [crates/meilisearch/src/routes/indexes/documents.rs:400-470](), [crates/meilisearch/src/routes/indexes/documents.rs:751-779](), [crates/meilisearch/src/routes/indexes/documents.rs:38]()

## Document Retrieval and Fetching

Beyond standard search, Meilisearch provides endpoints to browse or fetch specific documents by their internal or external IDs.

### Retrieval Endpoints

- **GET Document**: Fetches a single document by its ID. Supports `fields` and `retrieveVectors` parameters [crates/meilisearch/src/routes/indexes/documents.rs:228-272]().
- **GET Documents**: Paginated retrieval of documents. Supports filtering via `IndexFilter` and sorting [crates/meilisearch/src/routes/indexes/documents.rs:472-555]().
- **POST Fetch**: A POST alternative to GET documents, allowing for complex filter payloads in the request body [crates/meilisearch/src/routes/indexes/documents.rs:604-635]().

Sources: [crates/meilisearch/src/routes/indexes/documents.rs:121-155](), [crates/meilisearch/src/routes/indexes/documents.rs:472-635]()

## Primary Key Handling

The primary key is a critical component that uniquely identifies documents. It can be specified explicitly or automatically determined.

### Primary Key Resolution Flow

**Primary Key Determination**

```mermaid
graph TB
    subgraph "Primary Key Sources"
        query_param["Query parameter:<br/>primaryKey"]
        index_db["Index database:<br/>index.primary_key()"]
        guess["Guess from documents"]
    end
    
    subgraph "Resolution Priority"
        check_param["Check query parameter"]
        check_db["Check index database"]
        check_guess["Guess from first document"]
    end
    
    query_param --> check_param
    check_param -->|Not found| check_db
    check_db -->|Not found| check_guess
```

Primary key resolution follows this priority:
1. **Query parameter**: Explicitly provided in the request via `DocumentAdditionQuery` [crates/meilisearch/src/routes/indexes/documents.rs:679]().
2. **Index database**: Previously set primary key for the index, retrieved via `IndexStats` or directly from the `Index` handle [crates/index-scheduler/src/index_mapper/mod.rs:136]().
3. **Automatic detection**: If not provided or stored, Meilisearch attempts to guess the primary key from the first document in the payload (looking for fields like `id` or `_id`).

Sources: [crates/meilisearch/src/routes/indexes/documents.rs:679](), [crates/index-scheduler/src/index_mapper/mod.rs:136](), [crates/meilisearch/src/routes/indexes/mod.rs:77-79]()

## Task Management and Batching

Document operations are grouped into batches by the `IndexScheduler` to optimize disk I/O and indexing performance.

### Task Lifecycle

1. **Registration**: When a request is received, a task is created with a `KindWithContent` variant (e.g., `DocumentAdditionOrUpdate`) and registered in the `IndexScheduler` [crates/meilisearch/src/routes/indexes/documents.rs:823-829]().
2. **Task Persistence**: The scheduler assigns a `TaskId` and stores the task in the tasks database [crates/index-scheduler/src/scheduler/test.rs:26-27]().
3. **Autobatching**: The scheduler groups compatible tasks (like multiple document additions to the same index) into a single `Batch` [crates/index-scheduler/src/scheduler/test.rs:81-83]().
4. **Execution**: The batch is processed, invoking the indexing engine (`milli`) to update the LMDB stores [crates/index-scheduler/src/scheduler/test.rs:70-78]().

### Task Filtering and Status

Users can monitor document operations using the `/tasks` API. Filtering is supported by:
- `indexUids`: Filter by target index [crates/meilisearch/src/routes/tasks.rs:107-109]().
- `types`: Filter by task kind (e.g., `documentAdditionOrUpdate`, `documentDeletion`) [crates/meilisearch/src/routes/tasks.rs:90-95]().
- `statuses`: Filter by current state (`enqueued`, `processing`, `succeeded`, `failed`, `canceled`) [crates/meilisearch/src/routes/tasks.rs:96-102]().

Sources: [crates/meilisearch/src/routes/tasks.rs:56-128](), [crates/index-scheduler/src/scheduler/test.rs:23-38]()

## Internal Data Flow

**Document Ingestion to Storage**

```mermaid
graph LR
    subgraph "API Layer"
        Req["HTTP Request"]
        Auth["GuardedData<br/>(Auth Policy)"]
    end

    subgraph "Scheduler Layer"
        IS["IndexScheduler"]
        TQ["Task Queue<br/>(LMDB)"]
        FS["FileStore<br/>(Payloads)"]
    end

    subgraph "Core Layer (milli)"
        IDX["Index Mapper"]
        LMDB["LMDB Environment"]
    end

    Req --> Auth
    Auth --> IS
    IS --> TQ
    IS --> FS
    TQ --> IDX
    IDX --> LMDB
```

- **FileStore**: Large document payloads are stored as temporary files in the `FileStore` before being processed by the indexing engine [crates/meilisearch/src/routes/indexes/documents.rs:786-815]().
- **IndexMapper**: Manages the mapping between `IndexUid` and the underlying UUIDs used for LMDB directory names [crates/index-scheduler/src/index_mapper/mod.rs:60-85]().
- **LRU Cache**: The `IndexMap` maintains an LRU cache of open `Index` handles to balance memory usage and performance [crates/index-scheduler/src/index_mapper/index_map.rs:26-33]().

Sources: [crates/meilisearch/src/routes/indexes/documents.rs:786-815](), [crates/index-scheduler/src/index_mapper/mod.rs:60-85](), [crates/index-scheduler/src/index_mapper/index_map.rs:26-33]()

## Error Handling

Document operations validate inputs early in the request lifecycle:
- **Content-Type**: Verified against `application/json`, `application/x-ndjson`, and `text/csv` [crates/meilisearch/src/routes/indexes/documents.rs:71-73]().
- **Payload Size**: Limited by server configuration to prevent memory exhaustion.
- **Index UID**: Must conform to naming conventions (alphanumeric, hyphens, underscores) [crates/meilisearch/src/routes/indexes/documents.rs:103]().

If a task fails during indexing, the error is captured in the task's `details` and the status is set to `failed` [crates/meilisearch/src/routes/mod.rs:151-155]().

Sources: [crates/meilisearch/src/routes/indexes/documents.rs:71-90](), [crates/meilisearch/src/routes/mod.rs:145-155]()

---

# Page: Task Management API

# Task Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/index-scheduler/src/error.rs](crates/index-scheduler/src/error.rs)
- [crates/index-scheduler/src/queue/mod.rs](crates/index-scheduler/src/queue/mod.rs)
- [crates/index-scheduler/src/queue/tasks.rs](crates/index-scheduler/src/queue/tasks.rs)
- [crates/index-scheduler/src/queue/test.rs](crates/index-scheduler/src/queue/test.rs)
- [crates/meili-snap/src/lib.rs](crates/meili-snap/src/lib.rs)
- [crates/meilisearch-types/src/error.rs](crates/meilisearch-types/src/error.rs)
- [crates/meilisearch/src/error.rs](crates/meilisearch/src/error.rs)
- [crates/meilisearch/src/routes/api_key.rs](crates/meilisearch/src/routes/api_key.rs)
- [crates/meilisearch/src/routes/batches.rs](crates/meilisearch/src/routes/batches.rs)
- [crates/meilisearch/src/routes/dump.rs](crates/meilisearch/src/routes/dump.rs)
- [crates/meilisearch/src/routes/indexes/compact.rs](crates/meilisearch/src/routes/indexes/compact.rs)
- [crates/meilisearch/src/routes/indexes/documents.rs](crates/meilisearch/src/routes/indexes/documents.rs)
- [crates/meilisearch/src/routes/indexes/mod.rs](crates/meilisearch/src/routes/indexes/mod.rs)
- [crates/meilisearch/src/routes/indexes/settings.rs](crates/meilisearch/src/routes/indexes/settings.rs)
- [crates/meilisearch/src/routes/indexes/similar.rs](crates/meilisearch/src/routes/indexes/similar.rs)
- [crates/meilisearch/src/routes/logs.rs](crates/meilisearch/src/routes/logs.rs)
- [crates/meilisearch/src/routes/mod.rs](crates/meilisearch/src/routes/mod.rs)
- [crates/meilisearch/src/routes/snapshot.rs](crates/meilisearch/src/routes/snapshot.rs)
- [crates/meilisearch/src/routes/swap_indexes.rs](crates/meilisearch/src/routes/swap_indexes.rs)
- [crates/meilisearch/src/routes/tasks.rs](crates/meilisearch/src/routes/tasks.rs)
- [crates/meilisearch/src/routes/tasks_test.rs](crates/meilisearch/src/routes/tasks_test.rs)
- [crates/meilisearch/tests/batches/errors.rs](crates/meilisearch/tests/batches/errors.rs)
- [crates/meilisearch/tests/documents/geojson/mod.rs](crates/meilisearch/tests/documents/geojson/mod.rs)
- [crates/meilisearch/tests/integration.rs](crates/meilisearch/tests/integration.rs)
- [crates/meilisearch/tests/network/mod.rs](crates/meilisearch/tests/network/mod.rs)
- [crates/meilisearch/tests/tasks/errors.rs](crates/meilisearch/tests/tasks/errors.rs)
- [crates/milli/src/error.rs](crates/milli/src/error.rs)
- [crates/milli/src/search/facet/facet_distribution.rs](crates/milli/src/search/facet/facet_distribution.rs)

</details>



## Purpose and Scope

This page documents the HTTP API endpoints for querying, canceling, and deleting tasks in Meilisearch. Tasks represent asynchronous operations such as document additions, settings updates, and index creation. For information about the internal task lifecycle, batching strategy, and processing mechanisms, see [Task Management](#5). For information about creating tasks through document or settings operations, see [Document Management](#7.3).

## Overview

The Task Management API provides endpoints for monitoring and controlling asynchronous operations. All task-related operations are exposed through the `/tasks` and `/batches` routes. Tasks can be filtered by status, type, index, and time range. The API enforces authorization rules to ensure users can only access tasks related to indexes they have permission to view.

**Key Characteristics:**
- All endpoints return paginated results with `from`/`limit` parameters.
- Filtering supports multiple criteria that can be combined.
- Authorization is enforced at the index level.
- Task UIDs are monotonically increasing 32-bit unsigned integers.
- Batch UIDs are separate from task UIDs and represent groups of tasks processed together.

Sources: [crates/meilisearch/src/routes/tasks.rs:53-125](), [crates/meilisearch/src/routes/mod.rs:87-127]()

## API Endpoints Architecture

```mermaid
graph TB
    subgraph "HTTP Routes [crates/meilisearch/src/routes/mod.rs]"
        TasksRoute["GET /tasks<br/>GET /tasks/{taskUid}"]
        BatchesRoute["GET /batches<br/>GET /batches/{batchUid}"]
        CancelRoute["POST /tasks/cancel"]
        DeleteRoute["DELETE /tasks"]
        CompactRoute["POST /tasks/compact"]
    end
    
    subgraph "Route Handlers [crates/meilisearch/src/routes/tasks.rs & batches.rs]"
        TaskListHandler["get_tasks()"]
        TaskGetHandler["get_task()"]
        BatchListHandler["get_batches()"]
        BatchGetHandler["get_batch()"]
        CancelHandler["cancel_tasks()"]
        DeleteHandler["delete_tasks()"]
        CompactHandler["compact_task_queue()"]
    end
    
    subgraph "IndexScheduler Methods [crates/index-scheduler/src/lib.rs]"
        GetTasks["get_tasks_from_authorized_indexes()"]
        GetBatches["get_batches_from_authorized_indexes()"]
        Register["register()<br/>KindWithContent::TaskCancelation<br/>KindWithContent::TaskDeletion<br/>KindWithContent::TaskQueueCompaction"]
    end
    
    subgraph "Queue Storage [crates/index-scheduler/src/queue/mod.rs]"
        TasksDB[("tasks database<br/>LMDB")]
        BatchesDB[("batches database<br/>LMDB")]
    end
    
    TasksRoute --> TaskListHandler
    TasksRoute --> TaskGetHandler
    BatchesRoute --> BatchListHandler
    BatchesRoute --> BatchGetHandler
    CancelRoute --> CancelHandler
    DeleteRoute --> DeleteHandler
    CompactRoute --> CompactHandler
    
    TaskListHandler --> GetTasks
    TaskGetHandler --> GetTasks
    BatchListHandler --> GetBatches
    BatchGetHandler --> GetBatches
    CancelHandler --> Register
    DeleteHandler --> Register
    CompactHandler --> Register
    
    GetTasks --> TasksDB
    GetBatches --> BatchesDB
    Register --> TasksDB
```

Sources: [crates/meilisearch/src/routes/tasks.rs:36-51](), [crates/meilisearch/src/routes/batches.rs:23-35](), [crates/meilisearch/src/routes/mod.rs:87-127]()

## Task Retrieval Endpoints

### GET /tasks

Retrieves a filtered and paginated list of tasks. This endpoint returns tasks visible to the authenticated user based on their index permissions.

**Query Parameters (`TasksFilterQuery`):**
- `limit`: Maximum number of tasks to return. Defaults to 20. [crates/meilisearch/src/routes/tasks.rs:58-60]()
- `from`: `uid` of the first task returned. [crates/meilisearch/src/routes/tasks.rs:62-64]()
- `reverse`: If `true`, returns results in the reverse order (oldest to most recent). [crates/meilisearch/src/routes/tasks.rs:65-68]()
- `batchUids`: Filter tasks by their batch identifier. [crates/meilisearch/src/routes/tasks.rs:74-76]()
- `uids`: Filter tasks by their specific task identifier. [crates/meilisearch/src/routes/tasks.rs:81-83]()
- `canceledBy`: Filter tasks by the UID of the task that canceled them. [crates/meilisearch/src/routes/tasks.rs:87-89]()
- `types`: Filter by task type (e.g., `documentAdditionOrUpdate`). [crates/meilisearch/src/routes/tasks.rs:93-95]()
- `statuses`: Filter by status (`enqueued`, `processing`, `succeeded`, `failed`, `canceled`). [crates/meilisearch/src/routes/tasks.rs:100-102]()
- `indexUids`: Filter by the targeted index. [crates/meilisearch/src/routes/tasks.rs:107-109]()
- `afterEnqueuedAt`/`beforeEnqueuedAt`: Filter by enqueued time. [crates/meilisearch/src/routes/tasks.rs:113-120]()
- `afterStartedAt`/`beforeStartedAt`: Filter by start time. [crates/meilisearch/src/routes/tasks.rs:123-130]()
- `afterFinishedAt`/`beforeFinishedAt`: Filter by completion time. [crates/meilisearch/src/routes/tasks.rs:133-140]()

**Implementation Flow:**

```mermaid
graph LR
    Request["HTTP Request<br/>GET /tasks?statuses=succeeded"]
    Parse["Parse Query<br/>TasksFilterQuery"]
    Auth["GuardedData<br/>ActionPolicy"]
    Scheduler["IndexScheduler::<br/>get_tasks_from_authorized_indexes()"]
    Filter["Filter tasks by:<br/>- Query parameters<br/>- Authorization filters"]
    Response["Return AllTasks struct"]
    
    Request --> Parse
    Parse --> Auth
    Auth --> Scheduler
    Scheduler --> Filter
    Filter --> Response
```

Sources: [crates/meilisearch/src/routes/tasks.rs:53-140](), [crates/meilisearch/src/routes/tasks.rs:158-184]()

### GET /tasks/{task_id}

Retrieves a single task by its UID. Returns a `TaskView` object. [crates/meilisearch/src/routes/tasks.rs:200-210]()

**Response Structure (`TaskView`):**
- `uid`: Task unique identifier.
- `indexUid`: Associated index.
- `status`: Current status (`Status` enum).
- `type`: Task type (`Kind` enum).
- `details`: Type-specific details (`DetailsView`).
- `error`: Error information if the task failed.
- `duration`: Processing duration.
- `enqueuedAt`, `startedAt`, `finishedAt`: RFC 3339 timestamps.

Sources: [crates/meilisearch/src/routes/mod.rs:145-160](), [crates/meilisearch/src/routes/tasks.rs:200-227]()

## Batch Retrieval Endpoints

### GET /batches

Retrieves a paginated list of batches. Meilisearch groups compatible tasks into batches for efficient processing. [crates/meilisearch/src/routes/batches.rs:136-140]()

**Query Parameters:**
Uses the same `TasksFilterQuery` as the `/tasks` route to filter batches based on the tasks they contain. [crates/meilisearch/src/routes/batches.rs:143-145]()

Sources: [crates/meilisearch/src/routes/batches.rs:147-173]()

### GET /batches/{batch_id}

Retrieves a single batch by its UID. [crates/meilisearch/src/routes/batches.rs:92-95]()

**Response Structure (`BatchView`):**
- `uid`: Batch identifier.
- `details`: Aggregate details of tasks in the batch.
- `stats`: `BatchStats` including task counts by status and type.
- `duration`: Total processing time for the batch.
- `startedAt`/`finishedAt`: Execution timestamps.

Sources: [crates/meilisearch/src/routes/batches.rs:48-73](), [crates/meilisearch/src/routes/batches.rs:120-132]()

## Task Operations

### POST /tasks/cancel

Cancels tasks matching the provided filters. This creates a `KindWithContent::TaskCancelation` task. [crates/meilisearch/src/routes/tasks.rs:229-231]()

**Constraints:**
- At least one filter parameter must be provided to avoid accidental cancellation of all tasks. [crates/meilisearch/src/routes/tasks.rs:232-235]()
- Only tasks in `enqueued` or `processing` status can be canceled.

Sources: [crates/meilisearch/src/routes/tasks.rs:247-268]()

### DELETE /tasks

Permanently deletes tasks from the task database matching the filters. This creates a `KindWithContent::TaskDeletion` task. [crates/meilisearch/src/routes/tasks.rs:270-272]()

**Constraints:**
- At least one filter parameter must be provided. [crates/meilisearch/src/routes/tasks.rs:273-276]()
- Only tasks in terminal states (`succeeded`, `failed`, `canceled`) can be deleted.

Sources: [crates/meilisearch/src/routes/tasks.rs:288-309]()

### POST /tasks/compact

Triggers a compaction of the task queue to reclaim storage space. [crates/meilisearch/src/routes/tasks/compact.rs:22-26]()

Sources: [crates/meilisearch/src/routes/tasks/compact.rs:68-75]()

## Error Handling

The Task Management API uses the standard `ResponseError` structure for all errors. [crates/meilisearch-types/src/error.rs:13-32]()

**Common Error Codes:**
- `task_not_found`: The requested `task_id` does not exist. [crates/index-scheduler/src/error.rs:125]()
- `batch_not_found`: The requested `batch_id` does not exist. [crates/index-scheduler/src/error.rs:129]()
- `invalid_task_uid`: The provided UID is not a valid numeric string. [crates/index-scheduler/src/error.rs:91-92]()
- `missing_task_filters`: A cancel or delete operation was attempted without filters. [crates/index-scheduler/src/error.rs:130-133]()

Sources: [crates/index-scheduler/src/error.rs:90-135](), [crates/meilisearch-types/src/error.rs:197-220]()

---

# Page: Chat Completions (Enterprise)

# Chat Completions (Enterprise)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/meilisearch/src/proxy/error.rs](crates/meilisearch/src/proxy/error.rs)
- [crates/meilisearch/src/routes/chats/chat_completions.rs](crates/meilisearch/src/routes/chats/chat_completions.rs)
- [crates/meilisearch/src/routes/chats/config.rs](crates/meilisearch/src/routes/chats/config.rs)
- [crates/meilisearch/src/routes/chats/errors.rs](crates/meilisearch/src/routes/chats/errors.rs)
- [crates/meilisearch/src/routes/chats/mod.rs](crates/meilisearch/src/routes/chats/mod.rs)
- [crates/meilisearch/src/routes/chats/settings.rs](crates/meilisearch/src/routes/chats/settings.rs)
- [crates/meilisearch/src/routes/chats/utils.rs](crates/meilisearch/src/routes/chats/utils.rs)
- [crates/meilisearch/src/routes/render.rs](crates/meilisearch/src/routes/render.rs)
- [crates/meilisearch/src/routes/render_analytics.rs](crates/meilisearch/src/routes/render_analytics.rs)
- [crates/milli/src/fields_ids_map/global.rs](crates/milli/src/fields_ids_map/global.rs)
- [crates/milli/src/prompt/document.rs](crates/milli/src/prompt/document.rs)
- [crates/milli/src/prompt/error.rs](crates/milli/src/prompt/error.rs)
- [crates/milli/src/prompt/mod.rs](crates/milli/src/prompt/mod.rs)
- [external-crates/async-openai-macros/src/lib.rs](external-crates/async-openai-macros/src/lib.rs)
- [external-crates/async-openai/src/config.rs](external-crates/async-openai/src/config.rs)
- [external-crates/async-openai/src/error.rs](external-crates/async-openai/src/error.rs)
- [external-crates/async-openai/src/types/assistant_impls.rs](external-crates/async-openai/src/types/assistant_impls.rs)
- [external-crates/async-openai/src/types/assistant_stream.rs](external-crates/async-openai/src/types/assistant_stream.rs)
- [external-crates/async-openai/src/types/chat.rs](external-crates/async-openai/src/types/chat.rs)
- [external-crates/async-openai/src/types/embedding.rs](external-crates/async-openai/src/types/embedding.rs)
- [external-crates/async-openai/src/types/fine_tuning.rs](external-crates/async-openai/src/types/fine_tuning.rs)
- [external-crates/async-openai/src/types/image.rs](external-crates/async-openai/src/types/image.rs)
- [external-crates/async-openai/src/types/impls.rs](external-crates/async-openai/src/types/impls.rs)
- [external-crates/async-openai/src/types/realtime/client_event.rs](external-crates/async-openai/src/types/realtime/client_event.rs)

</details>



## Purpose and Scope

The Chat Completions system is an **Enterprise Edition** feature that integrates Large Language Models (LLMs) with Meilisearch's search capabilities to provide conversational AI with Retrieval-Augmented Generation (RAG). This feature allows LLMs to dynamically search Meilisearch indexes during conversations, providing context-aware responses grounded in the indexed data.

This document covers the workspace management, LLM provider configuration, chat completion request processing, and the internal tool-calling mechanism that enables LLMs to query Meilisearch indexes.

**Sources**: [crates/meilisearch/src/routes/chats/mod.rs:22-62](), [crates/meilisearch/src/routes/chats/chat_completions.rs:69-75]()

## System Architecture

### Natural Language to Code Entity Mapping

The following diagram maps high-level system components to their corresponding code entities within the `meilisearch` and `milli` crates.

```mermaid
graph TB
    subgraph "Routes Layer (actix-web)"
        ChatRoute["POST /chats/{workspace_uid}/chat/completions"]
        SettingsRoute["GET/PATCH /chats/{workspace_uid}/settings"]
        ListRoute["GET /chats"]
    end
    
    subgraph "Chat Logic (crates/meilisearch/src/routes/chats/)"
        ChatHandler["chat_completions.rs::chat()"]
        RunConv["chat_completions.rs::run_conversation()"]
        SettingsHandler["settings.rs::patch_settings()"]
        Config["config.rs::Config"]
    end
    
    subgraph "Search & Tools"
        SearchProcessor["chat_completions.rs::process_search_request()"]
        DocFormatter["utils.rs::format_documents()"]
        PromptEngine["milli::prompt::Prompt"]
    end
    
    subgraph "Data Storage"
        IndexScheduler["index_scheduler::IndexScheduler"]
        ChatSettingsDB["IndexScheduler::chat_settings()"]
    end
    
    ChatRoute --> ChatHandler
    SettingsRoute --> SettingsHandler
    ChatHandler --> RunConv
    RunConv --> Config
    RunConv --> SearchProcessor
    SearchProcessor --> IndexScheduler
    SearchProcessor --> DocFormatter
    DocFormatter --> PromptEngine
    SettingsHandler --> ChatSettingsDB
```

**Sources**: [crates/meilisearch/src/routes/chats/mod.rs:49-62](), [crates/meilisearch/src/routes/chats/chat_completions.rs:142-143](), [crates/meilisearch/src/routes/chats/settings.rs:134-141](), [crates/milli/src/prompt/mod.rs:21-25]()

## Workspace Management

Chat workspaces are logical containers for conversation settings, identified by a unique string identifier. Each workspace maintains its own LLM provider configuration and custom prompts.

### Data Model

| Component | Type | Description |
|-----------|------|-------------|
| `workspace_uid` | `String` | Unique identifier for the workspace |
| `ChatCompletionSettings` | Struct | Provider configuration and API credentials |
| `ChatCompletionPrompts` | Struct | Custom system and search tool prompts |

### Workspace Operations

#### Listing Workspaces
The `list_workspaces()` function returns paginated workspace identifiers.
- **Endpoint**: `GET /chats`
- **Handler**: [crates/meilisearch/src/routes/chats/mod.rs:172-192]()
- **Sources**: [crates/meilisearch/src/routes/chats/mod.rs:172-192]()

#### Getting and Deleting Workspaces
- **Get**: `get_chat()` verifies workspace existence via `IndexScheduler::chat_workspace_exists()` [crates/meilisearch/src/routes/chats/mod.rs:103-115]().
- **Delete**: `delete_chat()` removes workspace settings via `IndexScheduler::delete_chat_settings()` [crates/meilisearch/src/routes/chats/mod.rs:147-159]().

## Settings Configuration

### LLM Provider Configuration
The `Config` enum handles connection parameters for different LLM providers, including OpenAI, Mistral, and Azure OpenAI.

```rust
pub enum Config {
    OpenAiCompatible(OpenAIConfig),
    AzureOpenAiCompatible(AzureConfig),
}
```
**Sources**: [crates/meilisearch/src/routes/chats/config.rs:7-10]()

The `Config::new` function maps `ChatCompletionSettings` to provider-specific configurations, handling `api_key`, `base_url`, and `org_id` [crates/meilisearch/src/routes/chats/config.rs:13-51]().

### Custom Prompts
The system uses customizable prompts defined in `ChatCompletionPrompts`:
- `system`: The base instructions for the LLM.
- `search_description`: Describes the search tool functionality.
- `search_q_param`: Describes the search query parameter.
- `search_filter_param`: Describes the search filter parameter.

**Sources**: [crates/meilisearch/src/routes/chats/settings.rs:8-13](), [crates/meilisearch/src/routes/chats/settings.rs:149-165]()

## Chat Completion Execution

### Request Processing Flow
The main entry point is `chat_completions::chat`. It performs the following steps:
1. **Feature Check**: Validates `chatCompletions` experimental feature is enabled [crates/meilisearch/src/routes/chats/chat_completions.rs:146]().
2. **Auth Validation**: Checks for `CHATS_COMPLETIONS` action policy [crates/meilisearch/src/routes/chats/chat_completions.rs:142-143]().
3. **Streaming Check**: Currently, only streamed responses (`stream: true`) are supported. Non-streaming requests return `UnimplementedNonStreamingChatCompletions` [crates/meilisearch/src/routes/chats/chat_completions.rs:384-387]().

### Search Tool Integration
The system injects a search tool named `_meiliSearchInIndex` into the LLM request.

```mermaid
graph LR
    subgraph "Search Tool Configuration"
        ToolName["_meiliSearchInIndex"]
        ParamQ["q: query string"]
        ParamFilter["filter: search filter"]
        ParamIndex["index_uid: target index"]
    end
    
    LLM["LLM Model"] -- "Calls Tool" --> ToolName
    ToolName -- "Triggers" --> SearchProc["process_search_request()"]
```

**Sources**: [crates/meilisearch/src/routes/chats/mod.rs:47](), [crates/meilisearch/src/routes/chats/chat_completions.rs:198-232]()

### Document Formatting and Prompting
Retrieved documents are formatted into strings using `milli::prompt::Prompt`. This uses a Liquid template engine to inject document fields into a text representation for the LLM.

- **Prompt Class**: `Prompt` [crates/milli/src/prompt/mod.rs:21-25]()
- **Rendering**: `Prompt::render_document` takes a document and renders it to a string using a `liquid::Template` [crates/milli/src/prompt/mod.rs:109-138]().
- **Default Template**: Meilisearch uses a default template that iterates over searchable fields [crates/milli/src/prompt/mod.rs:66-72]().

**Sources**: [crates/milli/src/prompt/mod.rs:109-138](), [crates/meilisearch/src/routes/render.rs:146-156]()

## Streaming Responses

Meilisearch uses Server-Sent Events (SSE) to stream the conversation back to the client.

### SSE Event Types
The `SseEventSender` struct handles sending various event types to the client:
- **Progress**: `_meiliSearchProgress` notifies the frontend of ongoing search operations [crates/meilisearch/src/routes/chats/utils.rs:32]().
- **Sources**: `_meiliSearchSources` provides the raw document sources used for a specific tool call [crates/meilisearch/src/routes/chats/utils.rs:43]().
- **Conversation Append**: `_meiliAppendConversationMessage` instructs the frontend to update the local conversation history [crates/meilisearch/src/routes/chats/utils.rs:38]().

**Sources**: [crates/meilisearch/src/routes/chats/utils.rs:29-43](), [crates/meilisearch/src/routes/chats/utils.rs:96-186]()

### Internal Search Execution
When the LLM calls the search tool, `process_search_request` is invoked:
1. It resolves the `Index` via the `IndexScheduler` [crates/meilisearch/src/routes/chats/chat_completions.rs:267]().
2. It builds a `SearchQuery` using parameters provided by the LLM [crates/meilisearch/src/routes/chats/chat_completions.rs:271-275]().
3. It executes the search using `search_from_kind` within a blocking task [crates/meilisearch/src/routes/chats/chat_completions.rs:297-321]().

**Sources**: [crates/meilisearch/src/routes/chats/chat_completions.rs:254-355]()

## Error Handling

Errors during the chat completion process are encapsulated in `StreamErrorEvent`.

- **Mistral Errors**: Mapped via `MistralError` [crates/meilisearch/src/routes/chats/errors.rs:22-38]().
- **OpenAI Errors**: Mapped via `OpenAiOutsideError` [crates/meilisearch/src/routes/chats/errors.rs:41-68]().
- **Internal Errors**: Generic conversion from `OpenAIError` to `StreamErrorEvent` handles transport, status code, and parsing failures [crates/meilisearch/src/routes/chats/errors.rs:101-186]().

**Sources**: [crates/meilisearch/src/routes/chats/errors.rs:76-83](), [crates/meilisearch/src/routes/chats/errors.rs:101-186]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/index-scheduler/src/error.rs](crates/index-scheduler/src/error.rs)
- [crates/index-scheduler/src/queue/tasks.rs](crates/index-scheduler/src/queue/tasks.rs)
- [crates/meili-snap/src/lib.rs](crates/meili-snap/src/lib.rs)
- [crates/meilisearch-types/src/error.rs](crates/meilisearch-types/src/error.rs)
- [crates/meilisearch/src/error.rs](crates/meilisearch/src/error.rs)
- [crates/meilisearch/tests/documents/geojson/mod.rs](crates/meilisearch/tests/documents/geojson/mod.rs)
- [crates/milli/src/error.rs](crates/milli/src/error.rs)
- [crates/milli/src/index.rs](crates/milli/src/index.rs)
- [crates/milli/src/search/facet/facet_distribution.rs](crates/milli/src/search/facet/facet_distribution.rs)
- [crates/milli/src/search/new/vector_sort.rs](crates/milli/src/search/new/vector_sort.rs)
- [crates/milli/src/search/similar.rs](crates/milli/src/search/similar.rs)
- [crates/milli/src/update/index_documents/mod.rs](crates/milli/src/update/index_documents/mod.rs)
- [crates/milli/src/update/index_documents/transform.rs](crates/milli/src/update/index_documents/transform.rs)
- [crates/milli/src/update/index_documents/typed_chunk.rs](crates/milli/src/update/index_documents/typed_chunk.rs)
- [crates/milli/src/update/settings.rs](crates/milli/src/update/settings.rs)

</details>



## Purpose and Scope

This document describes Meilisearch's comprehensive error handling system, which provides structured, user-friendly error reporting across all layers of the application. The error handling system ensures that errors from the search engine core, task scheduler, and HTTP layer are consistently transformed into standardized HTTP responses with appropriate status codes, error codes, and documentation links.

For information about specific error scenarios in task processing, see [Task Management](#5). For HTTP request/response handling, see [HTTP Server Layer](#2.1).

**Sources:** [crates/meilisearch-types/src/error.rs:1-106](), [crates/milli/src/error.rs:32-41]()

---

## Architecture Overview

Meilisearch implements a layered error handling architecture where errors from different system components are transformed into a unified `ResponseError` type that is returned to clients.

### Natural Language to Code Entity Space: Error Mapping

The following diagram maps high-level system components to the specific Rust structs and enums responsible for error definition and propagation.

```mermaid
graph TB
    subgraph "Core Layer (milli)"
        MilliError["milli::Error"]
        UserError["milli::UserError"]
        InternalError["milli::InternalError"]
        
        MilliError --> UserError
        MilliError --> InternalError
    end
    
    subgraph "Orchestration Layer (index-scheduler)"
        SchedulerError["index_scheduler::Error"]
    end
    
    subgraph "HTTP Layer (meilisearch)"
        MeilisearchHttpError["meilisearch::error::MeilisearchHttpError"]
    end
    
    subgraph "Shared Infrastructure (meilisearch-types)"
        ResponseError["meilisearch_types::error::ResponseError"]
        ErrorCodeTrait["meilisearch_types::error::ErrorCode trait"]
        CodeEnum["meilisearch_types::error::Code enum"]
        
        ErrorCodeTrait --> CodeEnum
        ResponseError --> CodeEnum
    end
    
    UserError --> ResponseError
    InternalError --> ResponseError
    SchedulerError --> ResponseError
    MeilisearchHttpError --> ResponseError
    
    ResponseError --> HTTPResponse["HTTP Response<br/>(Status Code + JSON)"]
```

**Sources:** [crates/meilisearch-types/src/error.rs:13-106](), [crates/milli/src/error.rs:32-41](), [crates/index-scheduler/src/error.rs:54-165](), [crates/meilisearch/src/error.rs:19-156]()

---

## Error Types and Categories

### ResponseError Structure

The `ResponseError` is the unified error type returned to HTTP clients. It contains all information needed to construct a proper error response, including a documentation link and a machine-readable code.

```mermaid
classDiagram
    class ResponseError {
        +StatusCode code
        +String message
        +String error_code
        +String error_type
        +String error_link
        +from_msg(message, code)
        +error_response() HttpResponse
        +status_code() StatusCode
    }
    
    class ErrorType {
        <<enumeration>>
        Internal
        InvalidRequest
        Auth
        System
    }
    
    class Code {
        <<enumeration>>
        ApiKeyAlreadyExists
        IndexNotFound
        InvalidSearchFilter
        IoError
        ...Variants generated by macro
        +http() StatusCode
        +name() String
        +type_() String
        +url() String
    }
    
    ResponseError --> ErrorType
    ResponseError --> Code
```

**Structure Definition:**

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `code` | `StatusCode` | HTTP status code (skipped in JSON serialization) | `404`, `400`, `500` |
| `message` | `String` | Human-readable error description | "Index `movies` not found." |
| `error_code` | `String` | Machine-readable error identifier (snake_case) | "index_not_found" |
| `error_type` | `String` | Error category | "invalid_request" |
| `error_link` | `String` | Link to documentation for this specific error | "https://docs.meilisearch.com/errors#index_not_found" |

**Sources:** [crates/meilisearch-types/src/error.rs:13-32](), [crates/meilisearch-types/src/error.rs:34-47](), [crates/meilisearch-types/src/error.rs:108-129]()

### Error Categories

The `ErrorType` enum categorizes all errors into four high-level categories used for reporting.

| Category | Description | Example Code Variants |
|----------|-------------|-----------------------|
| `Internal` | Server-side bugs or unexpected panics | `DatabaseSizeLimitReached`, `DumpProcessFailed` |
| `InvalidRequest` | Client-side input errors or missing resources | `IndexNotFound`, `InvalidSearchFilter`, `MissingPayload` |
| `Auth` | Authentication or authorization failures | `InvalidApiKey`, `MissingMasterKey` |
| `System` | External system issues (Disk, IO, Network) | `IoError`, `NoSpaceLeftOnDevice` |

**Sources:** [crates/meilisearch-types/src/error.rs:108-129](), [crates/meilisearch-types/src/error.rs:196-220]()

---

## Error Code System

### Code Enum Generation

Meilisearch defines its extensive list of error codes using the `make_error_codes!` macro. This macro generates the `Code` enum, the `http()` mapping to `StatusCode`, and the `url()` documentation generator.

[crates/meilisearch-types/src/error.rs:141-194]()

**Example Error Code Mappings:**

| Code Variant | Error Type | HTTP Status |
|--------------|------------|-------------|
| `ApiKeyAlreadyExists` | `InvalidRequest` | `CONFLICT` (409) |
| `IndexNotFound` | `InvalidRequest` | `NOT_FOUND` (404) |
| `BadParameter` | `InvalidRequest` | `BAD_REQUEST` (400) |
| `DatabaseSizeLimitReached` | `Internal` | `INTERNAL_SERVER_ERROR` (500) |
| `IoError` | `System` | `UNPROCESSABLE_ENTITY` (422) |

**Sources:** [crates/meilisearch-types/src/error.rs:148-180](), [crates/meilisearch-types/src/error.rs:196-220]()

### ErrorCode Trait

The `ErrorCode` trait is the core mechanism for converting internal library errors into standardized `Code` variants.

[crates/meilisearch-types/src/error.rs:84-106]()

```rust
pub trait ErrorCode {
    fn error_code(&self) -> Code;

    /// returns the HTTP status code associated with the error
    fn http_status(&self) -> StatusCode {
        self.error_code().http()
    }
    // ... other methods for name, type, and url
}
```

**Sources:** [crates/meilisearch-types/src/error.rs:84-90]()

---

## Layer-Specific Error Implementations

### Search Engine Core (`milli::Error`)

The `milli` crate distinguishes between `InternalError` (system failures) and `UserError` (invalid queries or data).

[crates/milli/src/error.rs:32-41]()

*   **UserError**: Includes `AttributeLimitReached`, `InvalidDocumentId`, and `InvalidFacetsDistribution`. [crates/milli/src/error.rs:131-175]()
*   **InternalError**: Includes `DatabaseMissingEntry`, `StorePut` failures, and `AbortedIndexation`. [crates/milli/src/error.rs:44-95]()

### Task Orchestration (`index_scheduler::Error`)

The scheduler wraps `milli` errors and adds context regarding task lifecycle and index management.

[crates/index-scheduler/src/error.rs:54-165]()

*   **Task Management**: `TaskNotFound`, `InvalidTaskUid`, `NoSpaceLeftInTaskQueue`. [crates/index-scheduler/src/error.rs:74-129]()
*   **Index Operations**: `IndexAlreadyExists`, `SwapIndexNotFound`. [crates/index-scheduler/src/error.rs:57-80]()

### HTTP Layer (`MeilisearchHttpError`)

The HTTP layer handles request-level errors such as payload size, content types, and search limiters.

[crates/meilisearch/src/error.rs:19-156]()

*   **Payload/Headers**: `MissingContentType`, `PayloadTooLarge`, `MissingPayload`. [crates/meilisearch/src/error.rs:20-64]()
*   **Search Limiting**: `TooManySearchRequests`, `SearchLimiterIsDown`. [crates/meilisearch/src/error.rs:60-63]()

---

## Error Propagation Flow

### Natural Language to Code Entity Space: Search Request Error Flow

This diagram traces how a search error (e.g., an invalid filter) propagates from the search logic up to the HTTP response.

```mermaid
sequenceDiagram
    participant Client
    participant HTTP as "meilisearch::routes"
    participant Scheduler as "index_scheduler::IndexScheduler"
    participant Milli as "milli::Index"
    
    Client->>HTTP: POST /indexes/movies/search { "filter": "invalid" }
    HTTP->>Scheduler: features.check_search()
    Scheduler->>Milli: search.execute()
    
    Note over Milli: Parser fails
    Milli-->>Scheduler: milli::Error::UserError(InvalidFilter)
    
    Note over Scheduler: Wraps milli error
    Scheduler-->>HTTP: index_scheduler::Error::Milli { error, index_uid }
    
    Note over HTTP: Converts to ResponseError via ErrorCode trait
    HTTP-->>Client: HTTP 400 { "code": "invalid_search_filter", ... }
```

**Sources:** [crates/milli/src/error.rs:32-41](), [crates/index-scheduler/src/error.rs:152-153](), [crates/meilisearch/src/error.rs:77-82](), [crates/meilisearch-types/src/error.rs:66-82]()

---

## Specialized Error Logic

### IO Error Enrichment

Meilisearch provides extra context for IO errors, specifically regarding disk space and permissions, as these are common deployment issues.

[crates/meilisearch-types/src/error.rs:35-38]()

```rust
impl ResponseError {
    pub fn from_msg(mut message: String, code: Code) -> Self {
        if code == Code::IoError {
            message.push_str(". This error generally happens when you have no space left on device or when your database doesn't have read or write right.");
        }
        // ...
    }
}
```

**Sources:** [crates/meilisearch-types/src/error.rs:35-46]()

### Actix-Web Integration

The `ResponseError` struct implements `aweb::error::ResponseError`, allowing it to be returned directly from Actix route handlers. It automatically sets the `Content-Type` to `application/json` and handles `RETRY_AFTER` headers for `503 Service Unavailable` errors.

[crates/meilisearch-types/src/error.rs:66-82]()

**Sources:** [crates/meilisearch-types/src/error.rs:66-82]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/check-release.sh](.github/scripts/check-release.sh)
- [.github/scripts/is-latest-release.sh](.github/scripts/is-latest-release.sh)
- [.github/workflows/bench-manual.yml](.github/workflows/bench-manual.yml)
- [.github/workflows/bench-pr.yml](.github/workflows/bench-pr.yml)
- [.github/workflows/bench-push-indexing.yml](.github/workflows/bench-push-indexing.yml)
- [.github/workflows/flaky-tests.yml](.github/workflows/flaky-tests.yml)
- [.github/workflows/fuzzer-indexing.yml](.github/workflows/fuzzer-indexing.yml)
- [.github/workflows/latest-git-tag.yml](.github/workflows/latest-git-tag.yml)
- [.github/workflows/publish-apt-brew-pkg.yml](.github/workflows/publish-apt-brew-pkg.yml)
- [.github/workflows/publish-docker-images.yml](.github/workflows/publish-docker-images.yml)
- [.github/workflows/publish-release-assets.yml](.github/workflows/publish-release-assets.yml)
- [.github/workflows/test-suite.yml](.github/workflows/test-suite.yml)
- [.github/workflows/update-cargo-toml-version.yml](.github/workflows/update-cargo-toml-version.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [TESTING.md](TESTING.md)
- [crates/index-scheduler/src/upgrade/mod.rs](crates/index-scheduler/src/upgrade/mod.rs)
- [crates/meilisearch-types/src/versioning.rs](crates/meilisearch-types/src/versioning.rs)
- [documentation/release.md](documentation/release.md)

</details>



This document describes the development workflows, testing strategies, CI/CD pipelines, and deployment procedures for Meilisearch. It covers how code changes flow from pull requests through automated testing and validation to final deployment as Docker images, binaries, and packages.

For detailed information about:
- Project structure and workspace organization, see [Project Structure](#9.1)
- CI/CD pipeline specifics, see [CI/CD Pipeline](#9.2)
- Docker image builds and container signing, see [Docker Deployment](#9.3)
- Testing framework and benchmarking, see [Testing Framework](#9.4)

## Development Workflow Overview

The development workflow begins with pull requests that trigger automated testing and validation. The system enforces code quality through multiple validation stages before code reaches the `main` branch.

### Pull Request Validation Pipeline

```mermaid
graph TB
    subgraph "Pull Request Triggers"
        PR["Pull Request<br/>Created/Updated"]
        Comment["Issue Comment<br/>/bench"]
    end
    
    subgraph "Automated Checks"
        Test["Test Suite<br/>test-suite.yml"]
        Clippy["Code Linting<br/>clippy --deny warnings"]
        Fmt["Code Formatting<br/>rustfmt --check"]
        OpenAPI["OpenAPI Validation<br/>openapi-generator"]
    end
    
    subgraph "Optional Benchmarks"
        BenchPR["Benchmark PR<br/>bench-pr.yml"]
        BenchComp["Benchmark Comparison<br/>critcmp vs main"]
    end
    
    subgraph "Test Matrix"
        Linux["Linux Tests<br/>ubuntu-22.04<br/>ubuntu-22.04-arm"]
        Windows["Windows Tests<br/>windows-2022"]
        MacOS["macOS Tests<br/>macos-14"]
        Enterprise["Enterprise Tests<br/>--features enterprise"]
    end
    
    PR --> Test
    PR --> Clippy
    PR --> Fmt
    PR --> OpenAPI
    Comment --> BenchPR
    
    Test --> Linux
    Test --> Windows
    Test --> MacOS
    Test --> Enterprise
    
    BenchPR --> BenchComp
    
    style PR fill:#f9f9f9
    style Test fill:#f9f9f9
```
**Sources:** [.github/workflows/test-suite.yml:1-46](), [.github/workflows/bench-pr.yml:1-83](), [CONTRIBUTING.md:62-69]()

The test suite runs on multiple platforms and feature combinations:

| Platform | Runner | Feature Variants | Trigger |
|----------|--------|-----------------|---------|
| Linux x64 | `ubuntu-22.04` | `""`, `--features enterprise` | PR, Schedule, Dispatch |
| Linux ARM | `ubuntu-22.04-arm` | `""`, `--features enterprise` | PR, Schedule, Dispatch |
| Windows | `windows-2022` | `""`, `--features enterprise` | PR (not merge group) |
| macOS | `macos-14` | `""`, `--features enterprise` | Schedule, Dispatch |

**Sources:** [.github/workflows/test-suite.yml:17-83]()

## Continuous Integration Architecture

The CI architecture ensures stability through specialized test runs and automated database migration checks.

### Quality Monitoring
- **Flaky Test Detection**: Uses `cargo-flaky` to run tests 100 times in critical crates like `index-scheduler` and `meilisearch`. [.github/workflows/flaky-tests.yml:27-36]()
- **Database Upgrades**: Validates that databases from previous minor versions can be upgraded via `--upgrade-db`. [documentation/release.md:12-12]()
- **Legacy Indexer Testing**: A specific job `test-legacy-indexer` ensures compatibility when `MEILI_EXPERIMENTAL_NO_EDITION_2024_FOR_SETTINGS` is enabled. [.github/workflows/test-suite.yml:140-162]()

### Performance Monitoring
Benchmarks are executed on dedicated `benchmarks` runners. Results are uploaded to a dashboard for comparison against the `main` branch performance. [.github/workflows/bench-pr.yml:16-16](), [.github/workflows/bench-pr.yml:75-79]()

## Release and Deployment Pipeline

Meilisearch follows a weekly release cycle and an automated publication pipeline for binaries, Docker images, and packages.

```mermaid
graph TB
    subgraph "Version Preparation"
        Manual["Manual Trigger<br/>update-cargo-toml-version.yml"]
        UpdateVersion["Update Cargo.toml<br/>sd utility"]
        CargoLock["Update Cargo.lock<br/>cargo build"]
    end
    
    subgraph "Release Tagging"
        Tag["Push Tag<br/>vX.Y.Z"]
        ValidateTag["Validate Release<br/>check-release.sh"]
    end
    
    subgraph "Build & Publish"
        DockerBuild["Docker Build<br/>amd64 + arm64"]
        BinaryBuild["Binary Build<br/>6 Platforms"]
        DebianPkg["Debian Package<br/>cargo-deb"]
        Homebrew["Homebrew Formula<br/>Bump PR"]
    end
    
    subgraph "Publication Targets"
        DockerHub["Docker Hub<br/>getmeili/meilisearch"]
        GitHubRelease["GitHub Release<br/>Assets + OpenAPI"]
        AptRepo["APT Repository<br/>Gemfury"]
    end
    
    Manual --> UpdateVersion
    UpdateVersion --> CargoLock
    Tag --> ValidateTag
    
    ValidateTag --> DockerBuild
    ValidateTag --> BinaryBuild
    ValidateTag --> DebianPkg
    
    DockerBuild --> DockerHub
    BinaryBuild --> GitHubRelease
    DebianPkg --> AptRepo
    ValidateTag --> Homebrew
```
**Sources:** [.github/workflows/update-cargo-toml-version.yml:1-49](), [.github/workflows/publish-docker-images.yml:1-110](), [.github/workflows/publish-release-assets.yml:1-108](), [.github/workflows/publish-apt-brew-pkg.yml:1-62]()

### Release Validation
The `check-release.sh` script ensures that the Git tag matches the version defined in `Cargo.toml` and `Cargo.lock` before publication proceeds. [.github/scripts/check-release.sh:1-42]()

### Docker Tag Strategy
- **Stable**: Pushes `vX.Y.Z`, `vX.Y`, `vX`, and `latest`.
- **Nightly**: Pushes a `nightly` tag daily from the `main` branch.
- **Enterprise**: Builds with `--features enterprise` and pushes to `getmeili/meilisearch-enterprise`.

**Sources:** [.github/workflows/publish-docker-images.yml:64-69](), [.github/workflows/publish-docker-images.yml:32-34]()

## Docker Build Process

The project uses a multi-stage `Dockerfile` to produce small, secure runtime images based on Alpine Linux.

```mermaid
graph LR
    subgraph "Stage: compiler"
        RustAlpine["rust:1.89-alpine3.22"]
        BuildDeps["apk add build-base<br/>openssl-dev"]
        CargoBuild["cargo build --release<br/>meilisearch + meilitool"]
    end
    
    subgraph "Stage: runtime"
        Alpine["alpine:3.22"]
        RuntimeDeps["apk add libgcc tini curl"]
        BinCopy["COPY --from=compiler<br/>/target/release/meilisearch"]
        Entry["ENTRYPOINT [tini, --]<br/>CMD /bin/meilisearch"]
    end
    
    RustAlpine --> BuildDeps
    BuildDeps --> CargoBuild
    CargoBuild --> BinCopy
    Alpine --> RuntimeDeps
    RuntimeDeps --> BinCopy
    BinCopy --> Entry
```
**Sources:** [Dockerfile:1-47]()

### Key Build Metadata
The build process embeds Git metadata into the binary using `vergen` environment variables:
- `VERGEN_GIT_SHA`: `COMMIT_SHA`
- `VERGEN_GIT_COMMIT_TIMESTAMP`: `COMMIT_DATE`
- `VERGEN_GIT_DESCRIBE`: `GIT_TAG`

**Sources:** [Dockerfile:8-12]()

## Testing Framework

Meilisearch employs a layered testing strategy to ensure reliability across different components.

- **Unit and Integration Tests**: Standard Rust tests triggered via `cargo test`. [CONTRIBUTING.md:64-66]()
- **Snapshot Testing**: Uses `insta` for managing expected outputs. The codebase provides custom macros to store snapshot hashes rather than full text to keep the repository size manageable. [CONTRIBUTING.md:92-105]()
- **Ollama Integration**: Tests vector search capabilities by pulling `nomic-embed-text` and `all-minilm` models into a local Ollama instance during CI. [.github/workflows/test-suite.yml:105-139]()
- **OpenAPI Validation**: Ensures the `meilisearch-openapi.json` generated by the `openapi-generator` crate remains accurate. [.github/workflows/publish-release-assets.yml:109-131]()

For details, see [Testing Framework](#9.4).

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [TESTING.md](TESTING.md)
- [crates/build-info/Cargo.toml](crates/build-info/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/file-store/Cargo.toml](crates/file-store/Cargo.toml)
- [crates/flatten-serde-json/Cargo.toml](crates/flatten-serde-json/Cargo.toml)
- [crates/index-scheduler/Cargo.toml](crates/index-scheduler/Cargo.toml)
- [crates/index-scheduler/src/upgrade/mod.rs](crates/index-scheduler/src/upgrade/mod.rs)
- [crates/json-depth-checker/Cargo.toml](crates/json-depth-checker/Cargo.toml)
- [crates/meilisearch-auth/Cargo.toml](crates/meilisearch-auth/Cargo.toml)
- [crates/meilisearch-types/Cargo.toml](crates/meilisearch-types/Cargo.toml)
- [crates/meilisearch-types/src/versioning.rs](crates/meilisearch-types/src/versioning.rs)
- [crates/meilisearch/Cargo.toml](crates/meilisearch/Cargo.toml)
- [crates/meilitool/Cargo.toml](crates/meilitool/Cargo.toml)
- [crates/milli/Cargo.toml](crates/milli/Cargo.toml)
- [crates/openapi-generator/Cargo.toml](crates/openapi-generator/Cargo.toml)
- [crates/tracing-trace/Cargo.toml](crates/tracing-trace/Cargo.toml)
- [crates/xtask/Cargo.toml](crates/xtask/Cargo.toml)
- [documentation/release.md](documentation/release.md)
- [rust-toolchain.toml](rust-toolchain.toml)

</details>



This document covers the workspace organization, crate relationships, and modular architecture of the Meilisearch codebase. It explains how the monorepo is structured as a Rust workspace and how different crates contribute to the overall system functionality.

For information about server configuration and environment setup, see [Server Configuration](#6.1). For details about the CI/CD build pipeline, see [CI/CD Pipeline](#9.2).

## Workspace Organization

Meilisearch is organized as a Rust workspace containing 26 distinct crates (including external-crates), each serving specific functional responsibilities. The workspace structure promotes modularity, code reuse, and clear separation of concerns across the different system components.

### Workspace Structure

```mermaid
graph TB
    subgraph "Workspace Root"
        CargoToml["Cargo.toml<br/>Workspace Definition"]
    end

    subgraph "Application Crates"
        Meilisearch["meilisearch<br/>Main HTTP Server"]
        Meilitool["meilitool<br/>CLI Tool"]
    end

    subgraph "Core Engine Crates"
        Milli["milli<br/>Search Engine Core"]
        IndexScheduler["index-scheduler<br/>Task Management"]
        FilterParser["filter-parser<br/>Query Filters"]
    end

    subgraph "Infrastructure Crates"
        MeilisearchTypes["meilisearch-types<br/>Shared Types"]
        MeilisearchAuth["meilisearch-auth<br/>Authentication"]
        FileStore["file-store<br/>File Management"]
        Dump["dump<br/>Import/Export"]
        Routes["routes<br/>API Route Definitions"]
        RoutesMacros["routes-macros<br/>Macro for Routes"]
        HttpClient["http-client<br/>HTTP Client Utilities"]
    end

    subgraph "Utility Crates"
        MeiliSnap["meili-snap<br/>Test Snapshots"]
        PermissiveJsonPointer["permissive-json-pointer<br/>JSON Path Handling"]
        FlattenSerdeJson["flatten-serde-json<br/>JSON Flattening"]
        JsonDepthChecker["json-depth-checker<br/>JSON Validation"]
        TracingTrace["tracing-trace<br/>Observability"]
    end

    subgraph "Development Tools"
        Fuzzers["fuzzers<br/>Fuzzing Tests"]
        Xtask["xtask<br/>Build Automation"]
        BuildInfo["build-info<br/>Build Metadata"]
        OpenApiGenerator["openapi-generator<br/>API Documentation"]
        AsyncOpenai["async-openai<br/>OpenAI API Client"]
        AsyncOpenaiMacros["async-openai-macros<br/>Macros for OpenAI Client"]
    end

    CargoToml --> Meilisearch
    CargoToml --> Meilitool
    CargoToml --> Milli
    CargoToml --> IndexScheduler
    CargoToml --> MeilisearchTypes
    CargoToml --> MeilisearchAuth
    CargoToml --> MeiliSnap
    CargoToml --> PermissiveJsonPointer
    CargoToml --> FlattenSerdeJson
    CargoToml --> JsonDepthChecker
    CargoToml --> Fuzzers
    CargoToml --> TracingTrace
    CargoToml --> Xtask
    CargoToml --> BuildInfo
    CargoToml --> OpenApiGenerator
    CargoToml --> HttpClient
    CargoToml --> RoutesMacros
    CargoToml --> Routes
    CargoToml --> AsyncOpenai
    CargoToml --> AsyncOpenaiMacros
```

Sources: [Cargo.toml:1-27]()

### Crate Categories

The workspace crates can be categorized into five main groups based on their functionality:

| Category | Crates | Purpose |
|----------|--------|---------|
| **Application** | `meilisearch`, `meilitool` | Main applications and CLI tools |
| **Core Engine** | `milli`, `index-scheduler`, `filter-parser` | Search engine and task processing |
| **Infrastructure** | `meilisearch-types`, `meilisearch-auth`, `file-store`, `dump`, `routes`, `routes-macros`, `http-client` | Shared infrastructure, data management, and API routing |
| **Utilities** | `meili-snap`, `permissive-json-pointer`, `flatten-serde-json`, `json-depth-checker`, `tracing-trace` | Helper libraries and utilities |
| **Development** | `fuzzers`, `xtask`, `build-info`, `openapi-generator`, `async-openai`, `async-openai-macros` | Development, testing, and build tools |

Sources: [Cargo.toml:3-27]()

## Core Crates Overview

### Application Layer

The **`meilisearch`** crate serves as the main HTTP server application, built on Actix Web. It provides the REST API interface, handles authentication, and orchestrates interactions between different system components. [crates/meilisearch/Cargo.toml:1-12]()

The **`meilitool`** crate provides command-line utilities for database management, debugging, and administrative tasks outside of the HTTP API. [crates/meilitool/Cargo.toml:1-2]()

### Search Engine Core

The **`milli`** crate contains the core search engine implementation, including document indexing, query processing, and data retrieval. It operates independently of the HTTP layer and can be used as a library. [crates/milli/Cargo.toml:1-13]()

The **`index-scheduler`** crate manages task queuing, batch processing, and asynchronous operation coordination. It acts as the central orchestrator for all index modifications and maintenance operations. [crates/index-scheduler/Cargo.toml:1-12]()

The **`filter-parser`** crate handles parsing and evaluation of filter expressions in search queries, providing a domain-specific language for data filtering. [crates/milli/Cargo.toml:71]()

### Infrastructure Components

```mermaid
graph LR
    subgraph "Infrastructure Crates"
        MeilisearchTypes["meilisearch-types<br/>SharedTypes"]
        MeilisearchAuth["meilisearch-auth<br/>AuthController"]
        FileStore["file-store<br/>FileStoreError"]
        Dump["dump<br/>DumpReader/DumpWriter"]
        Routes["routes<br/>ApiRoutes"]
        RoutesMacros["routes-macros<br/>route! macro"]
        HttpClient["http-client<br/>HttpClient"]
    end

    subgraph "Application Crates"
        Meilisearch["meilisearch<br/>ActixWeb Server"]
        IndexScheduler["index-scheduler<br/>IndexScheduler"]
        Milli["milli<br/>SearchEngine"]
    end

    Meilisearch --> MeilisearchTypes
    Meilisearch --> MeilisearchAuth
    Meilisearch --> Routes
    Meilisearch --> HttpClient

    IndexScheduler --> MeilisearchTypes
    IndexScheduler --> FileStore
    IndexScheduler --> Dump
    IndexScheduler --> HttpClient

    Milli --> MeilisearchTypes
    Milli --> HttpClient

    RoutesMacros --> Routes
    MeilisearchAuth --> MeilisearchTypes
```

Sources: [crates/meilisearch-types/Cargo.toml:1-12](), [crates/meilisearch/Cargo.toml:37-52](), [crates/index-scheduler/Cargo.toml:19-27](), [crates/milli/Cargo.toml:29-100]()

### Utility Libraries

Several utility crates provide specialized functionality:

- **`permissive-json-pointer`**: Implements JSON pointer operations with flexible error handling. [Cargo.toml:12]()
- **`flatten-serde-json`**: Provides JSON object flattening for search indexing. [Cargo.toml:15]()
- **`json-depth-checker`**: Validates JSON document depth to prevent stack overflow attacks. [Cargo.toml:16]()
- **`meili-snap`**: Custom snapshot testing framework for integration tests. [Cargo.toml:8]()
- **`tracing-trace`**: Enhanced tracing and observability utilities. [Cargo.toml:18]()
- **`xtask`**: Workspace automation tool following the xtask pattern. [Cargo.toml:19]()
- **`build-info`**: Provides build-time information. [Cargo.toml:20]()
- **`openapi-generator`**: Generates OpenAPI specification for the API. [Cargo.toml:21]()
- **`async-openai`**: Asynchronous OpenAI API client. [Cargo.toml:25]()
- **`async-openai-macros`**: Macros for the `async-openai` client. [Cargo.toml:26]()

Sources: [Cargo.toml:3-27]()

## Crate Dependency Relationships

### Primary Dependency Flow

```mermaid
graph TD
    subgraph "HTTP Layer"
        HttpServer["meilisearch<br/>HTTP Server"]
    end

    subgraph "Task Management"
        Scheduler["index-scheduler<br/>IndexScheduler"]
    end

    subgraph "Search Engine"
        SearchEngine["milli<br/>Index/Search"]
        FilterParser["filter-parser<br/>FilterCondition"]
    end

    subgraph "Shared Infrastructure"
        Types["meilisearch-types<br/>Settings/Tasks"]
        Auth["meilisearch-auth<br/>AuthController"]
        FileStore["file-store<br/>FileStore"]
        Dump["dump<br/>DumpReader"]
        Routes["routes<br/>ApiRoutes"]
        RoutesMacros["routes-macros<br/>route! macro"]
        HttpClient["http-client<br/>HttpClient"]
    end

    subgraph "Utilities"
        JsonPointer["permissive-json-pointer<br/>JsonPointer"]
        FlattenJson["flatten-serde-json<br/>flatten"]
        DepthChecker["json-depth-checker<br/>ShouldValidateDepth"]
        TracingTrace["tracing-trace<br/>TraceId"]
    end

    subgraph "External Integrations"
        AsyncOpenai["async-openai<br/>OpenAIClient"]
        AsyncOpenaiMacros["async-openai-macros<br/>openai_api_macro"]
    end

    HttpServer --> Scheduler
    HttpServer --> Auth
    HttpServer --> Types
    HttpServer --> Routes
    HttpServer --> HttpClient
    HttpServer --> TracingTrace
    HttpServer --> AsyncOpenai

    Scheduler --> SearchEngine
    Scheduler --> FileStore
    Scheduler --> Dump
    Scheduler --> Types
    Scheduler --> HttpClient

    SearchEngine --> FilterParser
    SearchEngine --> Types
    SearchEngine --> JsonPointer
    SearchEngine --> FlattenJson
    SearchEngine --> DepthChecker
    SearchEngine --> HttpClient

    Auth --> Types
    Dump --> Types
    Routes --> RoutesMacros
    AsyncOpenai --> AsyncOpenaiMacros
    Types --> Milli
```

Sources: [Cargo.toml:3-27](), [crates/meilisearch/Cargo.toml:15-114](), [crates/index-scheduler/Cargo.toml:13-49](), [crates/milli/Cargo.toml:14-108](), [crates/meilisearch-types/Cargo.toml:13-55]()

### Build Configuration

The workspace defines shared build configurations and optimization profiles that apply across all crates:

- **Release Profile**: Uses single codegen unit for better optimization. [Cargo.toml:44-45]()
- **Development Optimizations**: Specific crates like `flate2`, `grenad`, `roaring`, and `gemm-f16` are optimized even in debug builds for performance. [Cargo.toml:57-66]()
- **HEED Configuration**: Special debug assertion settings for the storage layer to detect corruption. [Cargo.toml:54-55]()
- **Mimalloc**: The `mimalloc` allocator is used across the workspace for memory management. [Cargo.toml:42]()

Sources: [Cargo.toml:42-66]()

## Modular Architecture Benefits

### Separation of Concerns

Each crate has a well-defined responsibility:
- Network handling and HTTP routing is isolated in the `meilisearch` crate using `actix-web`. [crates/meilisearch/Cargo.toml:22]()
- Core search logic and LMDB interaction is contained within `milli`. [crates/milli/Cargo.toml:38]()
- Task orchestration and upgrade logic is managed by `index-scheduler`. [crates/index-scheduler/src/upgrade/mod.rs:35-39]()
- Shared types and versioning constants are centralized in `meilisearch-types`. [crates/meilisearch-types/src/versioning.rs:11]()

### Reusability

Core crates like `milli` and `meilisearch-types` can be used independently or in other applications, promoting code reuse and enabling different deployment scenarios. For instance, `milli` is used by both the server and `meilitool`.

### Testing and Development

The modular structure enables:
- Independent testing of each component (e.g., `milli` has extensive `dev-dependencies` for testing). [crates/milli/Cargo.toml:126-134]()
- Focused development on specific functionality like the `filter-parser`.
- Clear interfaces between system components using shared types.
- Snapshot testing via `meili-snap` for consistent output validation. [crates/meilisearch/Cargo.toml:122]()

Sources: [Cargo.toml:1-27](), [crates/milli/Cargo.toml:126-134](), [crates/meilisearch/Cargo.toml:122]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/scripts/check-release.sh](.github/scripts/check-release.sh)
- [.github/scripts/is-latest-release.sh](.github/scripts/is-latest-release.sh)
- [.github/workflows/bench-manual.yml](.github/workflows/bench-manual.yml)
- [.github/workflows/bench-pr.yml](.github/workflows/bench-pr.yml)
- [.github/workflows/bench-push-indexing.yml](.github/workflows/bench-push-indexing.yml)
- [.github/workflows/check-openapi-file.yml](.github/workflows/check-openapi-file.yml)
- [.github/workflows/db-change-comments.yml](.github/workflows/db-change-comments.yml)
- [.github/workflows/db-change-missing.yml](.github/workflows/db-change-missing.yml)
- [.github/workflows/flaky-tests.yml](.github/workflows/flaky-tests.yml)
- [.github/workflows/fuzzer-indexing.yml](.github/workflows/fuzzer-indexing.yml)
- [.github/workflows/latest-git-tag.yml](.github/workflows/latest-git-tag.yml)
- [.github/workflows/publish-apt-brew-pkg.yml](.github/workflows/publish-apt-brew-pkg.yml)
- [.github/workflows/publish-docker-images.yml](.github/workflows/publish-docker-images.yml)
- [.github/workflows/publish-release-assets.yml](.github/workflows/publish-release-assets.yml)
- [.github/workflows/sdks-tests.yml](.github/workflows/sdks-tests.yml)
- [.github/workflows/test-suite.yml](.github/workflows/test-suite.yml)
- [.github/workflows/update-cargo-toml-version.yml](.github/workflows/update-cargo-toml-version.yml)
- [Dockerfile](Dockerfile)
- [crates/openapi-generator/.spectral.yaml](crates/openapi-generator/.spectral.yaml)
- [crates/openapi-generator/src/main.rs](crates/openapi-generator/src/main.rs)

</details>



This page documents Meilisearch's Continuous Integration and Continuous Deployment (CI/CD) pipeline. It covers the automated workflows for testing, building, releasing, and benchmarking the Meilisearch codebase.

## Overview

Meilisearch uses GitHub Actions for its CI/CD pipeline, with workflows defined in the `.github/workflows/` directory. These workflows automate various tasks such as running tests, building binaries, publishing releases, and monitoring performance across Linux, Windows, and macOS platforms.

## CI/CD Workflow Architecture

The following diagram associates the natural language trigger events with the specific GitHub Actions workflow files and the internal tools/scripts they execute.

```mermaid
flowchart TD
    subgraph "Development Triggers"
        PR["pull_request"] --> TestSuite[".github/workflows/test-suite.yml"]
        PRComment["issue_comment (/bench)"] --> BenchPR[".github/workflows/bench-pr.yml"]
        PR --> SDKTests[".github/workflows/sdks-tests.yml"]
        PR --> OpenAPICheck[".github/workflows/check-openapi-file.yml"]
    end
    
    subgraph "Main Branch & Release Triggers"
        Release["release (published)"] --> ReleaseAssets[".github/workflows/publish-release-assets.yml"]
        Release --> AptBrew[".github/workflows/publish-apt-brew-pkg.yml"]
        TagPush["push (tags)"] --> DockerPub[".github/workflows/publish-docker-images.yml"]
        Schedule["schedule (cron)"] --> Flaky[".github/workflows/flaky-tests.yml"]
    end
    
    subgraph "Internal Tools & Scripts"
        TestSuite --> XTask["cargo xtask list-features"]
        ReleaseAssets --> CheckRelease[".github/scripts/check-release.sh"]
        ReleaseAssets --> OpenAPIGen["crates/openapi-generator"]
        AptBrew --> CargoDeb["cargo-deb"]
        DockerPub --> Dockerfile["Dockerfile (multi-stage)"]
        Flaky --> CargoFlaky["cargo-flaky"]
        OpenAPICheck --> Spectral["spectral lint"]
    end
```

Sources: [.github/workflows/test-suite.yml:1-10](), [.github/workflows/publish-docker-images.yml:1-15](), [.github/workflows/publish-release-assets.yml:1-9](), [.github/workflows/bench-pr.yml:1-5](), [.github/workflows/flaky-tests.yml:1-6](), [.github/workflows/sdks-tests.yml:1-12](), [.github/workflows/check-openapi-file.yml:1-9]()

## Test Suite

The `test-suite.yml` workflow is the primary gatekeeper for code quality. It executes across a matrix of operating systems and feature sets.

### Test Matrix and Configuration
The suite runs on `ubuntu-22.04`, `ubuntu-22.04-arm`, `windows-2022`, and `macos-14` [.github/workflows/test-suite.yml:22,53,72](). It specifically tests two feature configurations: the default (community) and `--features enterprise` [.github/workflows/test-suite.yml:23,54,73]().

### Specialized Testing Jobs
- **Ollama Integration**: The `ollama-ubuntu` job installs the Ollama binary, pulls models (`nomic-embed-text`, `all-minilm`), and runs tests with the `test-ollama` feature enabled [.github/workflows/test-suite.yml:105-139]().
- **Legacy Indexer**: Tests the engine with `MEILI_EXPERIMENTAL_NO_EDITION_2024_FOR_SETTINGS` set to `true` to ensure backward compatibility for indexing logic [.github/workflows/test-suite.yml:140-162]().
- **Tokenization Isolation**: The `test-disabled-tokenization` job uses `cargo tree` to verify that the `lindera` crate is correctly excluded when default features are disabled, ensuring clean dependency separation [.github/workflows/test-suite.yml:164-186]().
- **Full Feature Coverage**: The `test-all-features` job uses `cargo xtask list-features` to dynamically enable all workspace features except hardware-specific ones like `cuda` [.github/workflows/test-suite.yml:85-103]().

Sources: [.github/workflows/test-suite.yml:17-186]()

## Build and Release Automation

Meilisearch automates the generation of artifacts for multiple distribution channels upon a GitHub Release event.

### Release Artifacts and Versioning
The `publish-release-assets.yml` workflow builds binaries for `linux`, `macos`, and `windows` across `amd64`, `aarch64`, and `riscv64` [.github/workflows/publish-release-assets.yml:47-85](). It uses `cross` for `riscv64` builds [.github/workflows/publish-release-assets.yml:86,91-93](). 

Before publishing, the `.github/scripts/check-release.sh` script is executed to validate that the git tag matches the version declared in `Cargo.toml` [.github/workflows/publish-release-assets.yml:38]().

### Docker Infrastructure
The `Dockerfile` utilizes a multi-stage build:
1.  **Compiler Stage**: Uses `rust:1.89-alpine3.22` to compile both `meilisearch` and `meilitool` [Dockerfile:2-18](). It passes `VERGEN` environment variables for git metadata [Dockerfile:12]().
2.  **Runtime Stage**: A minimal `alpine:3.22` image containing only the binaries and `tini` as the entrypoint [Dockerfile:21-46]().

The `publish-docker-images.yml` workflow handles multi-arch builds (`amd64`/`arm64`) for both `community` and `enterprise` editions [.github/workflows/publish-docker-images.yml:22-34](). It uses `cosign` for image signing [.github/workflows/publish-docker-images.yml:157-158]().

Sources: [.github/workflows/publish-release-assets.yml:40-108](), [Dockerfile:1-47](), [.github/workflows/publish-docker-images.yml:17-187](), [.github/scripts/check-release.sh:1-40]()

## SDK Integration Testing

To prevent breaking changes in downstream clients, the `sdks-tests.yml` workflow runs the test suites of official Meilisearch SDKs against the `nightly` Docker image or a specific dispatch image [.github/workflows/sdks-tests.yml:1-12]().

| SDK | Test Command | Environment |
|-----|--------------|-------------|
| .NET | `dotnet test` | Docker Compose setup [.github/workflows/sdks-tests.yml:64-67]() |
| Dart | `dart test` | Sidecar service [.github/workflows/sdks-tests.yml:73-81,92]() |
| Go | `go test --race` | Sidecar service [.github/workflows/sdks-tests.yml:98-106,123]() |
| Java | `./gradlew integrationTest` | Sidecar service [.github/workflows/sdks-tests.yml:129-137,151]() |
| JavaScript | `pnpm test` | Sidecar service [.github/workflows/sdks-tests.yml:157-165,179]() |
| PHP | `sh scripts/tests.sh` | Sidecar service [.github/workflows/sdks-tests.yml:187-195,210]() |

Sources: [.github/workflows/sdks-tests.yml:45-213]()

## OpenAPI Generation and Validation

The `openapi-generator` crate is a dedicated tool for maintaining the API specification.

```mermaid
flowchart LR
    subgraph "openapi-generator (crates/openapi-generator/src/main.rs)"
        MeilisearchApi["MeilisearchApi::openapi()"] --> Cli["Cli::parse()"]
        Cli --> CheckSum["check_all_routes_have_summaries"]
        Cli --> CheckDesc["check_all_routes_have_descriptions"]
        Cli --> CheckPath["check_path_issues"]
        Cli --> CheckDocs["check_docs"]
    end
    
    CheckDocs --> Output["meilisearch-openapi.json"]
    Output --> Spectral["Spectral Linter (.spectral.yaml)"]
    Output --> SwaggerCLI["swagger-cli validate"]
```

The generator performs several semantic checks:
- **Summaries/Descriptions**: Ensures every route handler has doc-comments which `utoipa` converts to OpenAPI fields [crates/openapi-generator/src/main.rs:147-182]().
- **Path Integrity**: Validates that paths start with `/` and contain no double slashes [crates/openapi-generator/src/main.rs:190-203]().
- **Parameter Validation**: Checks that query and body parameters have explicit `required` status [crates/openapi-generator/src/main.rs:79-82]().

The CI workflow `.github/workflows/check-openapi-file.yml` runs this generator and then applies external linters like `spectral` using the rules defined in `crates/openapi-generator/.spectral.yaml` [.github/workflows/check-openapi-file.yml:63-64]().

Sources: [crates/openapi-generator/src/main.rs:50-100](), [.github/workflows/check-openapi-file.yml:39-65]()

## Benchmarking and Performance Tracking

Meilisearch uses a custom `xtask` command to execute benchmarks. The `bench-pr.yml` workflow allows developers to trigger benchmarks on a PR by commenting `/bench` [.github/workflows/bench-pr.yml:14]().

- **Execution**: Runs `cargo xtask bench` with an API key and dashboard URL [.github/workflows/bench-pr.yml:75-78]().
- **Authentication**: The workflow verifies that both the PR author and the commenter have push permissions to the repository before running benchmarks on the `benchmarks` runner [.github/workflows/bench-pr.yml:19-49]().
- **Reporting**: Benchmark results are posted back to the PR as a comment [.github/workflows/bench-pr.yml:80-83]().

Sources: [.github/workflows/bench-pr.yml:13-83]()

## Maintenance Workflows

- **Flaky Test Detection**: The `flaky-tests.yml` workflow runs `cargo-flaky` 100 times on `crates/dump`, `crates/index-scheduler`, `crates/meilisearch-auth`, and `crates/meilisearch` to identify non-deterministic failures [.github/workflows/flaky-tests.yml:29-36]().
- **Version Management**: The `update-cargo-toml-version.yml` workflow automates version bumps using the `sd` tool and creates a PR with the updated `Cargo.lock` [.github/workflows/update-cargo-toml-version.yml:28-49]().
- **Package Managers**: The `publish-apt-brew-pkg.yml` workflow handles Debian package creation via `cargo-deb` and Homebrew formula updates [.github/workflows/publish-apt-brew-pkg.yml:35-62]().

Sources: [.github/workflows/flaky-tests.yml:8-37](), [.github/workflows/update-cargo-toml-version.yml:16-49](), [.github/workflows/publish-apt-brew-pkg.yml:1-62]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/scripts/check-release.sh](.github/scripts/check-release.sh)
- [.github/scripts/is-latest-release.sh](.github/scripts/is-latest-release.sh)
- [.github/workflows/latest-git-tag.yml](.github/workflows/latest-git-tag.yml)
- [.github/workflows/publish-docker-images.yml](.github/workflows/publish-docker-images.yml)
- [.github/workflows/publish-release-assets.yml](.github/workflows/publish-release-assets.yml)
- [Dockerfile](Dockerfile)

</details>



This document covers Meilisearch's Docker containerization, including the multi-stage build process, automated image publishing, and deployment configurations. For server configuration options within containers, see [Server Configuration](#6.1). For CI/CD pipeline details beyond Docker, see [CI/CD Pipeline](#9.2).

## Build Process

Meilisearch uses a multi-stage Docker build to compile Rust binaries in a build environment and create a minimal runtime image. The build process handles cross-platform compilation for AMD64 and ARM64 architectures, with separate builds for community and enterprise editions.

### Multi-Stage Dockerfile Architecture

The build process is split into two distinct stages: a `compiler` stage based on `rust:1.89-alpine3.22` and a final runtime stage based on `alpine:3.22`. This ensures that the final image does not contain the Rust toolchain or build dependencies, resulting in a significantly smaller footprint.

**Diagram: Multi-Stage Build Process**

```mermaid
graph TD
    subgraph "Compiler Stage [AS compiler]"
        RustAlpine["rust:1.89-alpine3.22"]
        BuildDeps["apk add build-base openssl-dev"]
        SourceCode["COPY . ."]
        BuildArgs["ARG COMMIT_SHA, COMMIT_DATE, GIT_TAG, EXTRA_ARGS"]
        VergenEnv["ENV VERGEN_GIT_SHA, VERGEN_GIT_COMMIT_TIMESTAMP, VERGEN_GIT_DESCRIBE"]
        RustFlags["ENV RUSTFLAGS='-C target-feature=-crt-static'"]
        CargoBuild["cargo build --release -p meilisearch -p meilitool ${EXTRA_ARGS}"]
        Binaries["/target/release/meilisearch<br/>/target/release/meilitool"]
    end
    
    subgraph "Runtime Stage"
        Alpine["alpine:3.22"]
        RuntimeDeps["apk add libgcc tini curl"]
        BinaryCopy["COPY --from=compiler /target/release/"]
        Symlink["ln -s /bin/meilisearch /meilisearch"]
        RuntimeEnv["ENV MEILI_HTTP_ADDR=0.0.0.0:7700<br/>ENV MEILI_SERVER_PROVIDER=docker"]
        Workdir["WORKDIR /meili_data"]
        EntryPoint["ENTRYPOINT ['tini', '--']<br/>CMD /bin/meilisearch"]
    end
    
    RustAlpine --> BuildDeps
    BuildDeps --> SourceCode
    SourceCode --> BuildArgs
    BuildArgs --> VergenEnv
    VergenEnv --> RustFlags
    RustFlags --> CargoBuild
    CargoBuild --> Binaries
    
    Alpine --> RuntimeDeps
    RuntimeDeps --> BinaryCopy
    Binaries --> BinaryCopy
    BinaryCopy --> Symlink
    Symlink --> RuntimeEnv
    RuntimeEnv --> Workdir
    Workdir --> EntryPoint
```

Sources: [Dockerfile:1-47]()

### Build Configuration

The Dockerfile accepts build arguments that control compilation behavior and inject metadata via environment variables used by the `vergen` crate during the build:

| Build Component | Purpose | Default/Usage |
|-----------------|---------|---------------|
| `COMMIT_SHA` | Git commit hash for version tracking | Passed from `github.sha` |
| `COMMIT_DATE` | ISO-strict commit timestamp | Extracted via `git show -s --format=%cd` |
| `GIT_TAG` | Git tag name | Passed from `github.ref_name` |
| `EXTRA_ARGS` | Feature flags for compilation | `""` (community) or `"--features enterprise"` |
| `VERGEN_GIT_SHA` | Build-time Git SHA | Set from `COMMIT_SHA` |
| `VERGEN_GIT_COMMIT_TIMESTAMP` | Build-time commit date | Set from `COMMIT_DATE` |
| `VERGEN_GIT_DESCRIBE` | Build-time Git tag | Set from `GIT_TAG` |
| `RUSTFLAGS="-C target-feature=-crt-static"` | Dynamic linking for Alpine compatibility | Required for Alpine builds |

The `EXTRA_ARGS` parameter enables enterprise features when building the enterprise edition via the matrix strategy in CI.

Sources: [Dockerfile:8-18](), [.github/workflows/publish-docker-images.yml:79-84]()

## Image Publishing Pipeline

The automated Docker image publishing uses GitHub Actions to build and distribute images to Docker Hub. The workflow builds both community and enterprise editions across AMD64 and ARM64 platforms.

### Build Matrix Strategy

The pipeline uses a strategy matrix to parallelize builds across architectures and editions.

**Diagram: Build Matrix to Code Association**

```mermaid
graph TB
    subgraph "Matrix Configuration [.github/workflows/publish-docker-images.yml]"
        Platform["platform: [amd64, arm64]"]
        Edition["edition: [community, enterprise]"]
    end
    
    subgraph "Code Entity Mapping"
        AMD64["platform: amd64<br/>runner: ubuntu-24.04"]
        ARM64["platform: arm64<br/>runner: ubuntu-24.04-arm"]
        CommEd["edition: community<br/>registry: getmeili/meilisearch<br/>EXTRA_ARGS: ''"]
        EntEd["edition: enterprise<br/>registry: getmeili/meilisearch-enterprise<br/>EXTRA_ARGS: '--features enterprise'"]
    end
    
    Platform --> AMD64
    Platform --> ARM64
    Edition --> CommEd
    Edition --> EntEd
```

Sources: [.github/workflows/publish-docker-images.yml:20-34]()

### Digest-Based Publishing Workflow

To avoid race conditions and ensure multi-architecture manifest consistency, the workflow uses a "push-by-digest" strategy. Individual runners build for a single platform and upload the resulting image digest as an artifact. A final `merge` job downloads all digests and creates the multi-arch manifest.

**Diagram: Multi-Arch Digest Workflow**

```mermaid
flowchart TD
    subgraph "Build Job (Matrix)"
        BuildX["Set up Docker Buildx"]
        Meta["Docker meta (tags/labels)"]
        PushDigest["build-push-action<br/>push-by-digest: true"]
        Upload["upload-artifact: digests-{edition}-{platform}"]
    end
    
    subgraph "Merge Job"
        Download["download-artifact (all platforms)"]
        CreateManifest["docker buildx imagetools create"]
        Cosign["cosign sign (keyless)"]
    end
    
    BuildX --> Meta --> PushDigest --> Upload
    Upload --> Download --> CreateManifest --> Cosign
```

Sources: [.github/workflows/publish-docker-images.yml:45-98](), [.github/workflows/publish-docker-images.yml:160-232]()

### Tag Management and Versioning

The publishing pipeline implements different tagging strategies based on the trigger event and version format. Tag generation uses `docker/metadata-action` with semantic versioning patterns.

**Tag Strategy Matrix**

| Trigger Event | Tag Pattern | Example Tags | Stable | Latest |
|--------------|-------------|--------------|--------|--------|
| Stable release tag push | `type=semver,pattern=v{{major}}.{{minor}}` | `v1.2.3`, `v1.2`, `v1`, `latest` | ✓ | If newest |
| Pre-release tag push | `type=ref,event=tag` | `v1.2.3-beta.1` | ✗ | ✗ |
| Nightly cron / Manual | `type=raw,value=nightly` | `nightly` | ✗ | ✗ |

The `check-tag-format` step in the `merge` job determines stability by matching against `^v[0-9]+\.[0-9]+\.[0-9]+$`. The `is-latest-release.sh` script queries the GitHub API to determine if the current tag represents the newest stable release.

Sources: [.github/workflows/publish-docker-images.yml:125-142](), [.github/scripts/is-latest-release.sh:8-46]()

## Container Configuration

### Runtime Environment

The container runs on Alpine Linux 3.22 and uses `tini` as the entrypoint to handle signal forwarding and process reaping.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| Base Image | Runtime environment | `alpine:3.22` |
| Working Directory | Data persistence location | `/meili_data` |
| Exposed Port | HTTP API endpoint | `7700/tcp` |
| Default Bind | `MEILI_HTTP_ADDR` | `0.0.0.0:7700` |
| Init System | `tini` | Handles `SIGTERM` and zombies |
| Server Provider | Analytics identifier | `docker` |

Sources: [Dockerfile:21-46]()

### Binary Layout

The container includes both the main `meilisearch` server and the `meilitool` administrative binary.

```mermaid
graph TD
    subgraph "Filesystem Layout"
        BinDir["/bin/"]
        Root["/"]
        DataDir["/meili_data/"]
    end
    
    subgraph "Binaries"
        MeiliBin["/bin/meilisearch"]
        ToolBin["/bin/meilitool"]
    end
    
    subgraph "Compatibility"
        LegacySymlink["/meilisearch -> /bin/meilisearch"]
    end
    
    BinDir --> MeiliBin
    BinDir --> ToolBin
    Root --> LegacySymlink
    DataDir --> Workdir["WORKDIR"]
```

The symlink `/meilisearch` is maintained for backward compatibility with versions prior to v0.27.0.

Sources: [Dockerfile:29-42]()

## Release Management

### Version Validation

Before publishing, the `check-release.sh` script ensures version consistency between the Git tag and the internal `Cargo.toml` and `Cargo.lock` files.

```mermaid
flowchart TD
    subgraph "check-release.sh"
        ExtractTag["Get version from GITHUB_REF"]
        ReadToml["Read version from Cargo.toml"]
        ReadLock["Read version from Cargo.lock (meilisearch-auth)"]
        Compare["Compare all three"]
        Fail["Exit 1 if mismatch"]
    end
    
    ExtractTag --> Compare
    ReadToml --> Compare
    ReadLock --> Compare
    Compare --> Fail
```

Sources: [.github/scripts/check-release.sh:4-42]()

### Container Signing

Docker images are signed using `cosign` in keyless mode. This requires `id-token: write` permissions in the GitHub Action to obtain a signing certificate from Sigstore.

Sources: [.github/workflows/publish-docker-images.yml:112-113](), [.github/workflows/publish-docker-images.yml:223-232]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bench-manual.yml](.github/workflows/bench-manual.yml)
- [.github/workflows/bench-pr.yml](.github/workflows/bench-pr.yml)
- [.github/workflows/bench-push-indexing.yml](.github/workflows/bench-push-indexing.yml)
- [.github/workflows/flaky-tests.yml](.github/workflows/flaky-tests.yml)
- [.github/workflows/fuzzer-indexing.yml](.github/workflows/fuzzer-indexing.yml)
- [.github/workflows/publish-apt-brew-pkg.yml](.github/workflows/publish-apt-brew-pkg.yml)
- [.github/workflows/test-suite.yml](.github/workflows/test-suite.yml)
- [.github/workflows/update-cargo-toml-version.yml](.github/workflows/update-cargo-toml-version.yml)
- [BENCHMARKS.md](BENCHMARKS.md)
- [crates/index-scheduler/src/error.rs](crates/index-scheduler/src/error.rs)
- [crates/index-scheduler/src/queue/tasks.rs](crates/index-scheduler/src/queue/tasks.rs)
- [crates/meili-snap/Cargo.toml](crates/meili-snap/Cargo.toml)
- [crates/meili-snap/src/lib.rs](crates/meili-snap/src/lib.rs)
- [crates/meilisearch-types/src/error.rs](crates/meilisearch-types/src/error.rs)
- [crates/meilisearch/src/error.rs](crates/meilisearch/src/error.rs)
- [crates/meilisearch/tests/common/index.rs](crates/meilisearch/tests/common/index.rs)
- [crates/meilisearch/tests/common/server.rs](crates/meilisearch/tests/common/server.rs)
- [crates/meilisearch/tests/documents/geojson/mod.rs](crates/meilisearch/tests/documents/geojson/mod.rs)
- [crates/meilisearch/tests/index/delete_index.rs](crates/meilisearch/tests/index/delete_index.rs)
- [crates/meilisearch/tests/index/get_index.rs](crates/meilisearch/tests/index/get_index.rs)
- [crates/meilisearch/tests/index/stats.rs](crates/meilisearch/tests/index/stats.rs)
- [crates/meilisearch/tests/index/update_index.rs](crates/meilisearch/tests/index/update_index.rs)
- [crates/meilisearch/tests/search/geo.rs](crates/meilisearch/tests/search/geo.rs)
- [crates/meilisearch/tests/search/metadata.rs](crates/meilisearch/tests/search/metadata.rs)
- [crates/milli/src/error.rs](crates/milli/src/error.rs)
- [crates/milli/src/search/facet/facet_distribution.rs](crates/milli/src/search/facet/facet_distribution.rs)
- [crates/milli/src/update/indexer_config.rs](crates/milli/src/update/indexer_config.rs)
- [crates/xtask/src/bench/dashboard.rs](crates/xtask/src/bench/dashboard.rs)
- [crates/xtask/src/bench/mod.rs](crates/xtask/src/bench/mod.rs)
- [crates/xtask/src/bench/workload.rs](crates/xtask/src/bench/workload.rs)
- [crates/xtask/src/common/args.rs](crates/xtask/src/common/args.rs)
- [crates/xtask/src/common/assets.rs](crates/xtask/src/common/assets.rs)
- [crates/xtask/src/common/command.rs](crates/xtask/src/common/command.rs)
- [crates/xtask/src/common/instance/mod.rs](crates/xtask/src/common/instance/mod.rs)
- [crates/xtask/src/common/instance/release.rs](crates/xtask/src/common/instance/release.rs)
- [crates/xtask/src/common/logs.rs](crates/xtask/src/common/logs.rs)
- [crates/xtask/src/common/mod.rs](crates/xtask/src/common/mod.rs)
- [crates/xtask/src/common/process.rs](crates/xtask/src/common/process.rs)
- [crates/xtask/src/common/workload.rs](crates/xtask/src/common/workload.rs)
- [crates/xtask/src/main.rs](crates/xtask/src/main.rs)
- [crates/xtask/src/test/mod.rs](crates/xtask/src/test/mod.rs)
- [crates/xtask/src/test/workload.rs](crates/xtask/src/test/workload.rs)

</details>



This document describes the comprehensive testing infrastructure and methodologies used in the Meilisearch codebase. It covers the various types of tests, how they are executed both locally and in CI, the tools employed, and best practices for test development.

## 1. Overview of Testing Infrastructure

Meilisearch employs a multi-faceted testing approach to ensure code quality, prevent regressions, and maintain performance. The testing framework consists of unit tests, integration tests, benchmarks, fuzzers, and flaky test detection, all orchestrated through CI/CD pipelines.

### Testing Framework Components

```mermaid
flowchart TB
    subgraph "Test Types"
        UnitTests["Unit Tests\n(cargo test --lib)"]
        IntegrationTests["Integration Tests\n(crates/meilisearch/tests/)"]
        DeclarativeTests["Declarative Tests\n(workloads/tests/*.json)"]
        Benchmarks["Benchmarks\n(crates/benchmarks/)"]
        Fuzzers["Fuzzers\n(crates/fuzzers/)"]
    end
    
    subgraph "Test Infrastructure"
        CommonModule["common/mod.rs\nServer, Index, Value"]
        MeiliSnap["meili_snap crate\nsnapshot!() macro"]
        ActixTest["actix_rt::test\nAsync test runtime"]
        CargoFlaky["cargo-flaky\nFlaky test detection"]
    end
    
    subgraph "CI Workflows"
        TestSuite["test-suite.yml\nMulti-platform tests"]
        FlakyDetection["flaky-tests.yml\nDaily flaky detection"]
        BenchWorkflows["bench-*.yml\nPerformance tracking"]
        FuzzerWorkflow["fuzzer-indexing.yml\nContinuous fuzzing"]
    end
    
    UnitTests --> CommonModule
    IntegrationTests --> CommonModule
    IntegrationTests --> MeiliSnap
    IntegrationTests --> ActixTest
    DeclarativeTests --> CargoXtask["cargo xtask test"]
    
    UnitTests --> TestSuite
    IntegrationTests --> TestSuite
    DeclarativeTests --> TestSuite
    Benchmarks --> BenchWorkflows
    Fuzzers --> FuzzerWorkflow
    
    TestSuite --> FlakyDetection
    FlakyDetection --> CargoFlaky
```

Sources: [.github/workflows/test-suite.yml:1-269](), [.github/workflows/flaky-tests.yml:1-37](), [.github/workflows/fuzzer-indexing.yml:1-21]()

## 2. Types of Tests

### 2.1 Integration Test Structure

Meilisearch organizes its tests into focused modules within `crates/meilisearch/tests/`, each testing specific functionality. The integration tests rely on a shared infrastructure defined in `crates/meilisearch/tests/common/`.

| Test Module | Purpose | Key Entities |
|------------|---------|-------------------|
| `common/server.rs` | Server abstraction | `Server` struct, `setup_meilisearch` call [crates/meilisearch/tests/common/server.rs:28-56]() |
| `common/index.rs` | Index abstraction | `Index` struct, `add_documents`, `search_post` [crates/meilisearch/tests/common/index.rs:14-19]() |
| `vector/` | Vector search | Testing embeddings and similarity |
| `search/` | Search logic | Testing filters, ranking, and queries |

### Integration Test Execution Flow

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        UserAction["Add documents to index"]
        VerifyResult["Verify search results"]
    end

    subgraph "Code Entity Space"
        ServerNew["Server::new().await"]
        IndexRef["Server::index(uid)"]
        AddDocs["Index::add_documents(docs, pk)"]
        ServicePost["Service::post_encoded(url, body, encoder)"]
        WaitTask["Server::wait_task(task_uid)"]
        
        ServerNew --> IndexRef
        IndexRef --> AddDocs
        AddDocs --> ServicePost
        ServicePost --> WaitTask
    end
    
    UserAction -.-> AddDocs
    WaitTask -.-> VerifyResult
```

Tests use `#[actix_rt::test]` for async execution and the `Server`/`Index` abstractions from `crates/meilisearch/tests/common/server.rs` and `crates/meilisearch/tests/common/index.rs`.

Sources: [crates/meilisearch/tests/common/server.rs:42-57](), [crates/meilisearch/tests/common/index.rs:90-96]()

### 2.2 Snapshot-based Testing with meili_snap

Meilisearch uses the `meili_snap` crate for snapshot-based testing. This allows developers to capture complex JSON responses and verify them against a stored "golden" file.

The `meili_snap` utility includes specialized redaction logic to handle non-deterministic data such as UUIDs and timestamps [crates/meili-snap/src/lib.rs:36-68]().

**Key Functions:**
- `snapshot!()`: The primary macro for capturing and comparing output [crates/meili-snap/src/lib.rs:90-162]().
- `json_string!()`: Used to filter or redact dynamic fields in JSON before snapshotting.

Sources: [crates/meili-snap/src/lib.rs:36-162]()

### 2.3 Benchmarking System

Meilisearch utilizes a workload-based benchmarking system orchestrated by `xtask`. Benchmarks are defined as JSON workloads and executed against a running instance.

**Workload Execution Flow:**
1. **Fetch Assets**: Download required datasets [crates/xtask/src/bench/workload.rs:101]().
2. **Start Meilisearch**: Launch the binary with specific CLI arguments [crates/xtask/src/bench/workload.rs:167-168]().
3. **Run Precommands**: Setup the index state [crates/xtask/src/bench/workload.rs:51-60]().
4. **Execute Commands**: Perform the actual timed operations [crates/xtask/src/bench/workload.rs:70-79]().
5. **Report**: Stop tracing and send results to the dashboard [crates/xtask/src/bench/workload.rs:81-83]().

```mermaid
flowchart LR
    subgraph "Benchmarking Entities"
        BenchWorkload["BenchWorkload struct"]
        ExecuteRun["execute_run()"]
        RunCommands["run_commands()"]
        DashboardClient["DashboardClient"]
    end

    BenchWorkload --> ExecuteRun
    ExecuteRun --> RunCommands
    RunCommands --> DashboardClient
```

Sources: [crates/xtask/src/bench/workload.rs:25-86](), [crates/xtask/src/bench/workload.rs:139-186]()

## 3. CI/CD Testing Pipeline

The `test-suite.yml` workflow is the primary CI pipeline, running on pull requests and schedules [.github/workflows/test-suite.yml:3-10]().

### Platform Matrix
- **Linux**: Ubuntu 22.04 on x86_64 and ARM [.github/workflows/test-suite.yml:22]().
- **Windows**: Windows 2022 [.github/workflows/test-suite.yml:53]().
- **macOS**: macOS 14 (Scheduled only) [.github/workflows/test-suite.yml:72-74]().

### Specialized CI Jobs
- **Ollama Integration**: Tests vector search using a local Ollama instance [.github/workflows/test-suite.yml:105-139]().
- **Legacy Indexer**: Tests settings processing with the `MEILI_EXPERIMENTAL_NO_EDITION_2024_FOR_SETTINGS` flag [.github/workflows/test-suite.yml:140-162]().
- **Tokenization Check**: Verifies that specific tokenizers (e.g., Lindera) are correctly included or excluded based on features [.github/workflows/test-suite.yml:164-186]().

Sources: [.github/workflows/test-suite.yml:17-186]()

## 4. Error Handling in Tests

Meilisearch tests extensively verify error codes. The `ResponseError` struct and `Code` enum are central to this [crates/meilisearch-types/src/error.rs:16-32]().

Integration tests check that the search engine returns the correct `StatusCode` and `Code` variant for invalid inputs, such as `DocumentNotFound` or `InvalidIndexUid` [crates/meilisearch-types/src/error.rs:204-228]().

Sources: [crates/meilisearch-types/src/error.rs:16-228](), [crates/meilisearch/src/error.rs:19-120]()

## 5. Declarative Test System

The `xtask` crate supports "Declarative Tests" where workloads define both the commands to run and the `expected_response` [crates/xtask/src/test/workload.rs:70-79]().

When running with `--update-responses`, the system automatically captures the actual response from the server, redacts dynamic values (timestamps, UUIDs), and updates the workload JSON file [crates/xtask/src/test/workload.rs:149-163]().

```mermaid
flowchart TD
    subgraph "Test Workload Processing"
        LoadWorkload["TestWorkload::run()"]
        RunCmds["run_commands()"]
        RefValue["produce_reference_value()"]
        UpdateJSON["Write back to .json"]
    end

    LoadWorkload --> RunCmds
    RunCmds --> RefValue
    RefValue --> UpdateJSON
```

Sources: [crates/xtask/src/test/workload.rs:30-64](), [crates/xtask/src/test/workload.rs:82-181]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/build-info/Cargo.toml](crates/build-info/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/file-store/Cargo.toml](crates/file-store/Cargo.toml)
- [crates/flatten-serde-json/Cargo.toml](crates/flatten-serde-json/Cargo.toml)
- [crates/index-scheduler/Cargo.toml](crates/index-scheduler/Cargo.toml)
- [crates/index-scheduler/src/error.rs](crates/index-scheduler/src/error.rs)
- [crates/index-scheduler/src/insta_snapshot.rs](crates/index-scheduler/src/insta_snapshot.rs)
- [crates/index-scheduler/src/lib.rs](crates/index-scheduler/src/lib.rs)
- [crates/index-scheduler/src/processing.rs](crates/index-scheduler/src/processing.rs)
- [crates/index-scheduler/src/queue/tasks.rs](crates/index-scheduler/src/queue/tasks.rs)
- [crates/index-scheduler/src/scheduler/mod.rs](crates/index-scheduler/src/scheduler/mod.rs)
- [crates/index-scheduler/src/scheduler/process_snapshot_creation.rs](crates/index-scheduler/src/scheduler/process_snapshot_creation.rs)
- [crates/index-scheduler/src/scheduler/process_upgrade.rs](crates/index-scheduler/src/scheduler/process_upgrade.rs)
- [crates/index-scheduler/src/test_utils.rs](crates/index-scheduler/src/test_utils.rs)
- [crates/index-scheduler/src/upgrade/v1_37.rs](crates/index-scheduler/src/upgrade/v1_37.rs)
- [crates/json-depth-checker/Cargo.toml](crates/json-depth-checker/Cargo.toml)
- [crates/meili-snap/src/lib.rs](crates/meili-snap/src/lib.rs)
- [crates/meilisearch-auth/Cargo.toml](crates/meilisearch-auth/Cargo.toml)
- [crates/meilisearch-types/Cargo.toml](crates/meilisearch-types/Cargo.toml)
- [crates/meilisearch-types/src/error.rs](crates/meilisearch-types/src/error.rs)
- [crates/meilisearch/Cargo.toml](crates/meilisearch/Cargo.toml)
- [crates/meilisearch/src/documents_retrieval/mod.rs](crates/meilisearch/src/documents_retrieval/mod.rs)
- [crates/meilisearch/src/error.rs](crates/meilisearch/src/error.rs)
- [crates/meilisearch/src/lib.rs](crates/meilisearch/src/lib.rs)
- [crates/meilisearch/src/personalization/mod.rs](crates/meilisearch/src/personalization/mod.rs)
- [crates/meilisearch/src/routes/indexes/facet_search.rs](crates/meilisearch/src/routes/indexes/facet_search.rs)
- [crates/meilisearch/src/routes/indexes/search.rs](crates/meilisearch/src/routes/indexes/search.rs)
- [crates/meilisearch/src/routes/multi_search.rs](crates/meilisearch/src/routes/multi_search.rs)
- [crates/meilisearch/src/search/federated/perform.rs](crates/meilisearch/src/search/federated/perform.rs)
- [crates/meilisearch/src/search/federated/types.rs](crates/meilisearch/src/search/federated/types.rs)
- [crates/meilisearch/src/search/mod.rs](crates/meilisearch/src/search/mod.rs)
- [crates/meilisearch/tests/documents/geojson/mod.rs](crates/meilisearch/tests/documents/geojson/mod.rs)
- [crates/meilitool/Cargo.toml](crates/meilitool/Cargo.toml)
- [crates/milli/Cargo.toml](crates/milli/Cargo.toml)
- [crates/milli/src/error.rs](crates/milli/src/error.rs)
- [crates/milli/src/progress.rs](crates/milli/src/progress.rs)
- [crates/milli/src/search/facet/facet_distribution.rs](crates/milli/src/search/facet/facet_distribution.rs)
- [crates/milli/src/search/facet/search.rs](crates/milli/src/search/facet/search.rs)
- [crates/milli/src/update/index_documents/extract/extract_geo_points.rs](crates/milli/src/update/index_documents/extract/extract_geo_points.rs)
- [crates/milli/src/update/new/channel.rs](crates/milli/src/update/new/channel.rs)
- [crates/milli/src/update/new/extract/geo/cellulite.rs](crates/milli/src/update/new/extract/geo/cellulite.rs)
- [crates/milli/src/update/new/indexer/extract.rs](crates/milli/src/update/new/indexer/extract.rs)
- [crates/milli/src/update/new/indexer/mod.rs](crates/milli/src/update/new/indexer/mod.rs)
- [crates/milli/src/update/new/indexer/post_processing/mod.rs](crates/milli/src/update/new/indexer/post_processing/mod.rs)
- [crates/milli/src/update/new/indexer/write.rs](crates/milli/src/update/new/indexer/write.rs)
- [crates/milli/src/update/new/merger.rs](crates/milli/src/update/new/merger.rs)
- [crates/milli/src/update/new/steps.rs](crates/milli/src/update/new/steps.rs)
- [crates/milli/src/update/new/words_prefix_docids.rs](crates/milli/src/update/new/words_prefix_docids.rs)
- [crates/milli/src/update/upgrade/v1_37.rs](crates/milli/src/update/upgrade/v1_37.rs)
- [crates/milli/src/update/upgrade/v1_45.rs](crates/milli/src/update/upgrade/v1_45.rs)
- [crates/milli/src/vector/mod.rs](crates/milli/src/vector/mod.rs)
- [crates/milli/src/vector/store.rs](crates/milli/src/vector/store.rs)
- [crates/openapi-generator/Cargo.toml](crates/openapi-generator/Cargo.toml)
- [crates/tracing-trace/Cargo.toml](crates/tracing-trace/Cargo.toml)
- [crates/xtask/Cargo.toml](crates/xtask/Cargo.toml)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used within the Meilisearch project. It aims to equip onboarding engineers with the necessary understanding of the system's components and their interactions.

## Core Components and Libraries

### milli
`milli` is the core search engine library of Meilisearch [crates/milli/Cargo.toml:2-2](). It handles the low-level indexing, searching, and ranking logic. It is a standalone crate within the Meilisearch workspace [Cargo.toml:13-13]().

Sources:
- [crates/milli/Cargo.toml:2-2]()
- [Cargo.toml:13-13]()

### heed/LMDB
`heed` is a Rust wrapper for LMDB (Lightning Memory-Mapped Database) [crates/milli/Cargo.toml:38-41](). LMDB is a fast, memory-mapped key-value store used by `milli` for persistent storage of index data. `heed` provides a safe and idiomatic Rust interface to LMDB. The `IndexScheduler` also uses LMDB for task management, specifically via an `Env<WithoutTls>` [crates/index-scheduler/src/lib.rs:65-65](), [crates/index-scheduler/src/lib.rs:176-176]().

Sources:
- [crates/milli/Cargo.toml:38-41]()
- [crates/index-scheduler/src/lib.rs:65-65]()
- [crates/index-scheduler/src/lib.rs:176-176]()

### BBQueue
`BBQueue` is a lock-free, SPSC (Single Producer Single Consumer) queue used for efficient inter-thread communication within `milli`'s indexing pipeline [crates/milli/Cargo.toml:107-107](). Specifically, it is used to transfer extracted document data from extractor threads to the writer thread during indexing via the `extractor_writer_bbqueue` function [crates/milli/src/update/new/indexer/mod.rs:94-96]().

Sources:
- [crates/milli/Cargo.toml:107-107]()
- [crates/milli/src/update/new/indexer/mod.rs:94-96]()

### arroy/hannoy
`arroy` and `hannoy` are libraries used for approximate nearest neighbor (ANN) search, specifically for vector search capabilities in Meilisearch [crates/milli/Cargo.toml:94-95](). `arroy` provides the vector store implementation, while `hannoy` is a wrapper that enables integration with the search engine.

Sources:
- [crates/milli/Cargo.toml:94-95]()

### charabia
`charabia` is Meilisearch's internal library for text processing, including tokenization, normalization, and language-specific segmentation [crates/milli/Cargo.toml:21-21](). It is a crucial component for handling various languages and ensuring accurate search results through the `TokenizerBuilder` [crates/meilisearch/src/search/mod.rs:38-38]().

Sources:
- [crates/milli/Cargo.toml:21-21]()
- [crates/meilisearch/src/search/mod.rs:38-38]()

### grenad
`grenad` is a library used in `milli` for managing and merging large sorted key-value lists efficiently [crates/milli/Cargo.toml:34-37](). It is particularly useful during the indexing process where intermediate data structures need to be sorted and combined. The `GrenadParameters` struct controls memory usage during these operations [crates/milli/src/update/new/indexer/mod.rs:72-72]().

Sources:
- [crates/milli/Cargo.toml:34-37]()
- [crates/milli/src/update/new/indexer/mod.rs:72-72]()

### roaring bitmaps
`roaring bitmaps` (specifically the `roaring` crate) are used extensively for efficient storage and manipulation of sets of integers, such as `DocumentId`s [crates/milli/Cargo.toml:53-53](). They provide fast set operations (union, intersection, difference) which are fundamental for search filtering and ranking [crates/meilisearch/src/search/federated/perform.rs:29-29]().

Sources:
- [crates/milli/Cargo.toml:53-53]()
- [crates/meilisearch/src/search/federated/perform.rs:29-29]()

### FST (Finite State Transducer)
FSTs (from the `fst` crate) are data structures used for efficient prefix search and dictionary lookups [crates/milli/Cargo.toml:30-30](). They allow for compact storage of terms and fast retrieval of matching words, contributing to Meilisearch's "search-as-you-type" performance [crates/milli/src/update/new/indexer/mod.rs:12-12]().

Sources:
- [crates/milli/Cargo.toml:30-30]()
- [crates/milli/src/update/new/indexer/mod.rs:12-12]()

## Indexing and Task Management

### autobatching
Autobatching is a feature in the `IndexScheduler` that automatically groups multiple incoming tasks into a single batch for more efficient processing [crates/index-scheduler/src/lib.rs:146-148](). This reduces overhead and improves throughput by combining tasks like multiple document additions into a single indexing operation.

Sources:
- [crates/index-scheduler/src/lib.rs:146-148]()

### KindWithContent
`KindWithContent` is an enum that represents the different types of tasks that can be processed by the `IndexScheduler` [crates/index-scheduler/src/lib.rs:81-81](). Each variant encapsulates the specific data and operation associated with a task, such as `DocumentAdditionOrUpdate`, `SettingsUpdate`, or `IndexDeletion`.

Sources:
- [crates/index-scheduler/src/lib.rs:81-81]()

### DocumentChanges
The `DocumentChanges` trait in `milli` defines the interface for providing document updates to the indexer [crates/milli/src/update/new/indexer/mod.rs:9-9](). Implementations handle how documents are ingested and transformed before being persisted via `index` [crates/milli/src/update/new/indexer/mod.rs:68-84]().

Sources:
- [crates/milli/src/update/new/indexer/mod.rs:9-9]()
- [crates/milli/src/update/new/indexer/mod.rs:68-84]()

### SettingsDelta
`SettingsDelta` represents a partial update to an index's settings [crates/milli/src/update/new/indexer/mod.rs:38-38](). Instead of sending the entire settings object, `SettingsDelta` allows for incremental changes, which are then applied to the index during the `index` operation [crates/milli/src/update/new/indexer/mod.rs:20-20]().

Sources:
- [crates/milli/src/update/new/indexer/mod.rs:38-38]()
- [crates/milli/src/update/new/indexer/mod.rs:20-20]()

### IndexScheduler
The `IndexScheduler` is the central component responsible for managing Meilisearch's indexes and scheduling tasks [crates/index-scheduler/src/lib.rs:174-175](). It handles task queuing, persistence in LMDB, and orchestrates the execution of batches [crates/index-scheduler/src/lib.rs:5-9]().

#### IndexScheduler Architecture
```mermaid
graph TD
    A["actix-web API"] --> B["IndexScheduler::register"]
    B -- "Register Task" --> C["Queue (LMDB)"]
    C -- "Batching Logic" --> D["Scheduler Loop"]
    D -- "KindWithContent" --> E["milli::update::index"]
    E -- "Write to DB" --> F["Index Data (LMDB)"]
    D -- "Update Task Status" --> C
    D -- "Webhooks" --> G["Webhook Service"]

    subgraph "index-scheduler crate"
        B
        C
        D
    end

    subgraph "milli crate"
        E
        F
    end
```
Sources:
- [crates/index-scheduler/src/lib.rs:174-175]()
- [crates/index-scheduler/src/lib.rs:5-22]()
- [crates/milli/src/update/new/indexer/mod.rs:68-84]()

## Features and Functionality

### RoFeatures
`RoFeatures` (Read-Only Features) is a struct that provides information about the currently enabled experimental features in Meilisearch, such as vector search or hybrid search [crates/index-scheduler/src/lib.rs:56-56](). It allows different parts of the codebase to conditionally enable or disable functionality [crates/meilisearch/src/search/mod.rs:16-16]().

Sources:
- [crates/index-scheduler/src/lib.rs:56-56]()
- [crates/meilisearch/src/search/mod.rs:16-16]()

### meilitool
`meilitool` is a command-line utility crate within the Meilisearch workspace [Cargo.toml:5-5](). It provides tools for interacting with Meilisearch databases, managing dumps, and performing low-level administrative tasks outside of the HTTP server.

Sources:
- [Cargo.toml:5-5]()

### dump/snapshot
A **dump** is a complete export of a Meilisearch instance's data into a portable format (e.g., a tarball) [crates/index-scheduler/src/lib.rs:128-129](). It is used for backup or migration. A **snapshot** is a point-in-time copy of the database, primarily used for disaster recovery [crates/index-scheduler/src/lib.rs:126-127]().

Sources:
- [crates/index-scheduler/src/lib.rs:126-129]()

### tenant tokens
Tenant tokens are security tokens that allow multi-tenancy by embedding search rules within a JWT [README.md:60-61](). They enable personalized search results and data access control for different users or tenants without creating multiple API keys.

Sources:
- [README.md:60-61]()

### filterable attributes rules
Filterable attributes are index settings that define which document attributes can be used for filtering search results [README.md:54-55](). The rules govern how the engine builds the internal data structures (like roaring bitmaps) to support these filters.

Sources:
- [README.md:54-55]()

### embedders
Embedders are components responsible for converting text or other data into vector embeddings [crates/meilisearch/src/search/mod.rs:29-29](). Meilisearch supports various embedder implementations (e.g., OpenAI, HuggingFace, Ollama) via the `RuntimeEmbedder` trait [crates/index-scheduler/src/lib.rs:71-73]().

Sources:
- [crates/meilisearch/src/search/mod.rs:29-29]()
- [crates/index-scheduler/src/lib.rs:71-73]()

### hybrid search
Hybrid search combines traditional keyword-based search (full-text search) with vector-based semantic search [README.md:52-52](). It uses a `SemanticRatio` to balance the influence of keyword and vector scores [crates/meilisearch/src/search/mod.rs:71-71]().

Sources:
- [README.md:52-52]()
- [crates/meilisearch/src/search/mod.rs:71-71]()

### federation
Federation in Meilisearch refers to the ability to perform searches across multiple indexes, potentially distributed across different instances [crates/meilisearch/src/search/federated/perform.rs:60-71](). The `perform_federated_search` function coordinates local index searches and remote proxy searches [crates/meilisearch/src/search/federated/perform.rs:169-173]().

#### Federated Search Data Flow
```mermaid
graph TD
    A["SearchQueryWithIndex"] --> B["perform_federated_search"]
    B -- "Local Query" --> C["PartitionedQueries"]
    B -- "Remote Query" --> D["proxy_search"]
    C -- "milli::Index::search" --> E["Local Result"]
    D -- "HTTP Client" --> F["Remote Instance Result"]
    E --> G["merge_positioned_hits_into_page"]
    F --> G
    G --> H["FederatedSearchResult"]

    subgraph "meilisearch crate (federated mod)"
        B
        C
        G
    end
```
Sources:
- [crates/meilisearch/src/search/federated/perform.rs:60-71]()
- [crates/meilisearch/src/search/federated/perform.rs:169-173]()
- [crates/meilisearch/src/search/federated/perform.rs:21-25]()