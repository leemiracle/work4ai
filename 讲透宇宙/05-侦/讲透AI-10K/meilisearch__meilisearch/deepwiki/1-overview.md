<!-- source: DeepWiki mcp.deepwiki.com · repo meilisearch/meilisearch · page 1 Overview · fetched 2026-11-19 -->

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

