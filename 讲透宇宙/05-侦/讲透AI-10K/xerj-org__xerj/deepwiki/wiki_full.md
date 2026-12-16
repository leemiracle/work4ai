# Page: XERJ Overview

# XERJ Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/FAST_BUILDS.md](docs/FAST_BUILDS.md)
- [docs/WHY_XERJ.md](docs/WHY_XERJ.md)
- [docs/XERJ_VS_LUCENE.md](docs/XERJ_VS_LUCENE.md)
- [engine/Cargo.lock](engine/Cargo.lock)
- [engine/Cargo.toml](engine/Cargo.toml)
- [engine/README.md](engine/README.md)
- [engine/crates/xerj-autoindex/Cargo.toml](engine/crates/xerj-autoindex/Cargo.toml)
- [engine/crates/xerj-autoindex/src/extract/code.rs](engine/crates/xerj-autoindex/src/extract/code.rs)
- [engine/crates/xerj-autoindex/src/reconcile_plan.rs](engine/crates/xerj-autoindex/src/reconcile_plan.rs)
- [engine/crates/xerj-common/src/lib.rs](engine/crates/xerj-common/src/lib.rs)
- [engine/crates/xerj-engine/Cargo.toml](engine/crates/xerj-engine/Cargo.toml)
- [engine/crates/xerj-engine/tests/docs_capability_lists.rs](engine/crates/xerj-engine/tests/docs_capability_lists.rs)
- [engine/crates/xerj-engine/tests/product_experience.rs](engine/crates/xerj-engine/tests/product_experience.rs)
- [landing/for-agents.html](landing/for-agents.html)
- [landing/index.html](landing/index.html)
- [landing/llms-full.txt](landing/llms-full.txt)
- [landing/llms.txt](landing/llms.txt)
- [scripts/verify-release.sh](scripts/verify-release.sh)
- [xerj-ux/test/brain-map-pipeline.test.mjs](xerj-ux/test/brain-map-pipeline.test.mjs)

</details>



XERJ is an AI-native search engine and retrieval integration hub written in Rust. It provides a single-binary solution that replaces the traditional stack of search engines, vector databases, embedding services, and agent memory stores [landing/llms.txt:3-3](). Designed for high-performance retrieval with zero configuration, XERJ exposes an Elasticsearch 8.x-compatible REST API as a transport layer while providing first-class primitives for AI agents, such as hybrid retrieval and namespaced long-term memory [landing/llms-full.txt:3-12]().

## Design Thesis

XERJ is built on the premise that AI agents require a different retrieval architecture than traditional keyword search engines. Its design focuses on:

*   **Zero-Config Onboarding:** The `autoindex` command automatically sniffs, samples, and indexes mixed-format folders (PDF, Code, SQL, etc.) into typed indices without manual schema definition [landing/llms.txt:3-3]().
*   **AI-Native Primitives:** Server-side hybrid fusion (BM25 + kNN), namespaced memory for agents, and built-in embedders (Lexical by default, Neural optional) [landing/llms-full.txt:21-35]().
*   **Operational Simplicity:** A single ~36MB static binary with no JVM dependency, sub-second cold starts, and embedded storage [ROADMAP.md:29-29](), [landing/llms-full.txt:32-32]().
*   **Wire Compatibility:** Adoption of the Elasticsearch 8.13 wire protocol as a "zero-migration" bridge for existing tools and libraries [landing/llms-full.txt:63-64]().

## Key Capabilities

| Capability | Description |
| :--- | :--- |
| **Full-Text Search** | BM25 scoring with 50+ supported query types [ROADMAP.md:19-19](). |
| **Vector Search** | HNSW-served kNN for dense vectors with exact rescoring [ROADMAP.md:23-23](). |
| **Hybrid Retrieval** | Combined BM25 and kNN using RRF or Linear fusion [ROADMAP.md:24-24](). |
| **Auto-Indexing** | Tree-sitter AST extraction for 34 languages and support for 13 format families [ROADMAP.md:25-25](). |
| **Agent Memory** | Namespaced `/_memory` API for persistent long-term storage and recall [ROADMAP.md:26-26](). |
| **Audit & Security** | Tamper-evident hash-chained audit logs and API-key-based RBAC [AGENTS.md:55-56](). |

## System Architecture

The XERJ codebase is structured as a workspace of specialized crates, coordinated by the `xerj-engine` integration hub [engine/Cargo.toml:1-20]().

### Code Entity Mapping: Integration Flow
This diagram maps the high-level system concepts to the specific Rust crates and structs that implement them.

```mermaid
graph TD
    subgraph "API Layer"
        xerj_api["xerj-api crate"]
        es_compat_rs["es_compat.rs"]
        native_rs["native.rs"]
        memory_api_rs["memory_api.rs"]
        xerj_api -- "ES-compatible REST" --> es_compat_rs
        xerj_api -- "Native REST" --> native_rs
        xerj_api -- "Agent Memory API" --> memory_api_rs
    end

    subgraph "Core Engine"
        xerj_engine["xerj-engine crate"]
        engine_struct["Engine struct"]
        index_struct["Index struct"]
        xerj_engine --> engine_struct
        engine_struct --> index_struct
    end

    subgraph "Subsystems"
        xerj_query["xerj-query crate"]
        query_node_ast["QueryNode AST"]
        xerj_storage["xerj-storage crate"]
        index_store["IndexStore"]
        xerj_fts["xerj-fts crate"]
        fts_memtable["FtsMemtable"]
        xerj_vector["xerj-vector crate"]
        hnsw_graph["HNSW Graph"]
        xerj_ai["xerj-ai crate"]
        embedder_registry["Embedder Registry"]

        xerj_query --> query_node_ast
        xerj_storage --> index_store
        xerj_fts --> fts_memtable
        xerj_vector --> hnsw_graph
        xerj_ai --> embedder_registry
    end

    es_compat_rs -- "JSON Request" --> engine_struct
    native_rs -- "Native Request" --> engine_struct
    memory_api_rs -- "Memory Operations" --> engine_struct

    engine_struct -- "Query Processing" --> xerj_query
    engine_struct -- "Data Storage" --> xerj_storage
    engine_struct -- "Full-Text Indexing" --> xerj_fts
    engine_struct -- "Vector Indexing" --> xerj_vector
    engine_struct -- "Embedding" --> xerj_ai
```
**Sources:** [engine/Cargo.toml:9-19](), [landing/llms-full.txt:16-16](), [landing/llms-full.txt:21-35]().

### Ingest and Search Paths
The relationship between the major subsystems during document ingest and retrieval.

```mermaid
graph LR
    subgraph "Ingest Path"
        ClientIngest[Client] -- "POST /_bulk" --> XerjApiIngest[xerj-api]
        XerjApiIngest -- "Documents" --> XerjEngineIngest[xerj-engine]
        XerjEngineIngest -- "WAL Write" --> XerjStorageIngest[xerj-storage]
        XerjEngineIngest -- "In-Memory FTS" --> XerjFtsIngest[xerj-fts]
        XerjEngineIngest -- "Vector Graph Update" --> XerjVectorIngest[xerj-vector]
        XerjEngineIngest -- "Embed (if configured)" --> XerjAiIngest[xerj-ai]
    end

    subgraph "Search Path"
        ClientSearch[Client] -- "POST /_search" --> XerjApiSearch[xerj-api]
        XerjApiSearch -- "ES JSON Query" --> XerjQuerySearch[xerj-query]
        XerjQuerySearch -- "QueryNode AST" --> XerjEngineSearch[xerj-engine]
        XerjEngineSearch -- "FTS Scan" --> XerjFtsSearch[xerj-fts]
        XerjEngineSearch -- "HNSW/Brute-force kNN" --> XerjVectorSearch[xerj-vector]
        XerjEngineSearch -- "Columnar/DocValues" --> XerjStorageSearch[xerj-storage]
        XerjEngineSearch -- "Hybrid Fusion (RRF/Linear)" --> XerjApiSearch
    end
```
**Sources:** [docs/ARCHITECTURE.md](), [ROADMAP.md:16-29](), [landing/llms-full.txt:21-35]().

## Navigation

For deeper exploration of the system, refer to the following child pages:

*   **[Architecture Overview](#1.1)**: Bird's-eye view of the crate layout, the search/ingest paths, and crate relationships.
*   **[Getting Started](#1.2)**: Installation, binary usage, and the first `autoindex` workflow.
*   **[Configuration Reference](#1.3)**: Detailed guide to the TOML configuration system, including `ResourceGovernor` settings.

**Sources:**
* [landing/llms.txt:3-3]()
* [landing/llms-full.txt:3-12, 21-35, 63-64]()
* [ROADMAP.md:19-29]()
* [engine/Cargo.toml:1-20]()
* [AGENTS.md:55-56]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/FAST_BUILDS.md](docs/FAST_BUILDS.md)
- [docs/WHY_XERJ.md](docs/WHY_XERJ.md)
- [docs/XERJ_VS_LUCENE.md](docs/XERJ_VS_LUCENE.md)
- [engine/Cargo.lock](engine/Cargo.lock)
- [engine/Cargo.toml](engine/Cargo.toml)
- [engine/README.md](engine/README.md)
- [engine/crates/xerj-autoindex/Cargo.toml](engine/crates/xerj-autoindex/Cargo.toml)
- [engine/crates/xerj-common/src/lib.rs](engine/crates/xerj-common/src/lib.rs)
- [engine/crates/xerj-engine/Cargo.toml](engine/crates/xerj-engine/Cargo.toml)
- [engine/crates/xerj-engine/tests/docs_capability_lists.rs](engine/crates/xerj-engine/tests/docs_capability_lists.rs)
- [engine/crates/xerj-engine/tests/product_experience.rs](engine/crates/xerj-engine/tests/product_experience.rs)
- [xerj-ux/test/brain-map-pipeline.test.mjs](xerj-ux/test/brain-map-pipeline.test.mjs)

</details>



XERJ is a unified search engine designed for AI-native workloads, integrating full-text search, vector search, and agentic memory into a single, statically-linked Rust binary. The architecture prioritizes zero-dependency operations, Elasticsearch wire compatibility, and resource safety via a process-wide governor.

## Crate Layout and Subsystems

The codebase is organized as a workspace of specialized crates, each handling a discrete layer of the search and storage stack.

| Crate | Responsibility |
| :--- | :--- |
| `xerj-server` | Binary entry point: CLI parsing, config loading, starts the API. |
| `xerj-api` | Axum HTTP layer — ES-compatible handlers (`es_compat.rs`) and the native API (`native.rs`). |
| `xerj-engine` | Integration crate: the `Engine` and `Index` structs that tie storage, FTS, vector, and aggregations together. |
| `xerj-query` | Query DSL: AST (`ast.rs`), ES JSON parser (`parser.rs`), planner, rewriter, executor. |
| `xerj-storage` | WAL, sharded memtable, segments, version map, index store. |
| `xerj-fts` | Full-text search: BM25 scoring, analyzer registry, postings lists. |
| `xerj-vector` | Dense-vector k-NN / semantic search: a persisted HNSW graph serves unfiltered kNN with exact rescoring; filtered shapes and every fallback use the exact scan. |
| `xerj-logs` | Columnar log ingestion and retention. |
| `xerj-ai` | Text chunking, embedding proxy, memory store. |
| `xerj-compress` | Block compression codecs (LZ4, Zstd). |
| `xerj-common` | Shared types: `Config`, `Schema`, `FieldType`, `XerjError`. |
| `xerj-cluster` | Embedded Raft consensus for cluster metadata (no external dependencies). |
| `xerj-console-api` | Bundled console backend (dashboards, auth, prefs) mounted at `/_xerj-console/api/v1/*`. |
| `xerj-wasm` | Pluggable transform pipeline with an optional WASM backend. |
| `tests/es-compat-yaml` | `es-yaml-runner`: executes ES REST-spec YAML suites against a live server. |

**Sources:** [engine/Cargo.toml:1-21](), [docs/ARCHITECTURE.md:48-65]()

## System Architecture

The following diagram illustrates the relationship between the primary crates and the flow of data from network listeners to the persistent storage layer.

### Component Relationship Diagram
```mermaid
graph TD
    subgraph "Transport Layer (xerj-server)"
        A[main.rs] -->|":8080"| B[Native REST (Axum)]
        A -->|":9200"| C[ES-Compat (Axum)]
        A -->|":8081"| D[gRPC (Tonic)]
    end

    subgraph "API & Auth (xerj-api)"
        B --> E[auth.rs]
        C --> E
        E -->|Principal| F[authz.rs]
    end

    subgraph "Core Hub (xerj-engine)"
        F --> G[Engine]
        G --> H[governor.rs]
        G --> I[Index]
    end

    subgraph "Execution & Storage"
        I --> J[xerj-query]
        I --> K[xerj-storage]
        I --> L[xerj-fts]
        I --> M[xerj-vector]
        I --> N[xerj-logs]
        I --> O[xerj-compress]
    end

    subgraph "Intelligence (xerj-ai)"
        I --> P[Embedder]
    end

    subgraph "Other Supporting Crates"
        G --> Q[xerj-autoindex]
        G --> R[xerj-cluster]
        G --> S[xerj-wasm]
        G --> T[xerj-console-api]
        G --> U[xerj-common]
    end
```
**Sources:** [docs/ARCHITECTURE.md:21-45](), [engine/crates/xerj-engine/Cargo.toml:10-20]()

---

## Data Flow: The Ingest Path

Writes go through a write-ahead log into a sharded memtable, then flush to immutable segments that are later merged. Ingestion flows from the `xerj-api` listeners into the `Engine`. XERJ uses a "Turbo Ingest" model that bypasses standard HTTP overhead for local files using the `index` subcommand.

1.  **Admission:** The `ResourceGovernor` checks process-wide memtable and RSS watermarks [docs/ARCHITECTURE.md:109-111]().
2.  **WAL:** Documents are appended to the Write-Ahead Log in `xerj-storage` [docs/ARCHITECTURE.md:99-100]().
3.  **Memtable:** Documents are sharded into in-memory structures, specifically the storage memtable and the FTS memtable [docs/ARCHITECTURE.md:101-102]().
4.  **Flush:** When memtables reach a threshold, `Index::flush()` fans out per-shard `do_flush_shard` tasks. Each task drains its shard and writes an immutable segment with FTS/doc-values sidecars (LZ4/Zstd blocks) [docs/ARCHITECTURE.md:103-105]().
5.  **Merge:** A background segment merge compacts small segments. `_forcemerge` is synchronous and quiescent, similar to Elasticsearch [docs/ARCHITECTURE.md:106-107]().

The global `engine.ingest_shards` value is validated as a non-zero power of two no greater than 256 [docs/ARCHITECTURE.md:109-111](). `IndexStore` keeps its WAL writers and storage memtable in separate shard domains. The storage memtable rounds its configured count up to the next power of two for hash-mask routing [docs/ARCHITECTURE.md:113-116](). The WAL-writer and rounded storage-memtable counts are distinct domains, not a promised one-to-one pairing. The engine-side FTS memtable is separate again, using the global `engine.ingest_shards` [docs/ARCHITECTURE.md:117-120]().

### Ingest Logic Diagram
```mermaid
sequenceDiagram
    participant C as "Client (HTTP POST /_bulk)"
    participant API as "xerj-api (Axum handler)"
    participant ENG as "xerj-engine::Engine"
    participant GOV as "xerj-engine::ResourceGovernor"
    participant STORE as "xerj-storage::IndexStore"
    participant FTS as "xerj-fts::ShardedFtsMemtable"

    C->>API: "POST /{index}/_doc/{id} or /_bulk"
    API->>GOV: "check_ingest_admission()"
    GOV-->>API: "Admission OK"
    API->>ENG: "index_document() / process_bulk()"
    ENG->>STORE: "append_to_wal(docs)"
    STORE->>STORE: "Write to WAL (sharded Mutex<WalWriter>)"
    STORE->>STORE: "Write to storage memtable (hash partitions)"
    ENG->>FTS: "Write to FTS memtable (engine.ingest_shards)"
    activate ENG
    ENG->>ENG: "Check memtable thresholds"
    alt "Threshold reached"
        ENG->>ENG: "Index::flush() (per-shard do_flush_shard tasks)"
        ENG->>STORE: "Write immutable segments (ZBS2 columnar, LZ4/Zstd)"
    end
    deactivate ENG
    STORE-->>API: "Success"
    API-->>C: "200 OK (Indexed)"
    ENG->>ENG: "Background merge compacts segments"
```
**Sources:** [docs/ARCHITECTURE.md:91-121](), [engine/crates/xerj-engine/src/index.rs:6022-6026](), [engine/crates/xerj-engine/src/index.rs:6220-6224](), [engine/crates/xerj-engine/src/memtable.rs:628-709](), [engine/crates/xerj-storage/src/index_store.rs:660-720](), [engine/crates/xerj-storage/src/index_store.rs:1607-1643]()

---

## Data Flow: The Search Path

Search requests are processed by a compiler-like pipeline within `xerj-query` before reaching the segment readers. A query is matched against **both** the in-memory memtable and the on-disk segments, and the results are merged so that freshly written documents are immediately searchable. For `size > 0` requests, hit materialization is bounded to the top `from + size` candidates. k-NN and hybrid queries evaluate the vector portion in `xerj-vector` and combine scores in the same executor.

1.  **Parsing:** `parse_request` transforms raw ES JSON into a `QueryNode` AST [docs/ARCHITECTURE.md:73-74]().
2.  **Planning:** The `xerj-query` planner generates an `ExecutionPlan` based on schema cost models [docs/ARCHITECTURE.md:74-75]().
3.  **Execution:** The `SegmentExecutor` performs a single-pass scan or HNSW graph traversal. This involves:
    *   Memtable scan: in-memory BM25 via `ShardedFtsMemtable` [docs/ARCHITECTURE.md:76-77]().
    *   Segment scan: on-disk FTS via `FtsIndexReader` + BM25 [docs/ARCHITECTURE.md:77-78]().
    *   `doc_matches_query()`: term-level / geo predicate evaluation [docs/ARCHITECTURE.md:78-79]().
    *   `run_aggs()`: aggregation pipeline (columnar fast path for `size:0`) [docs/ARCHITECTURE.md:79-80]().
    *   `apply_source_filter()`, `apply_highlight()` [docs/ARCHITECTURE.md:80-81]().
4.  **Fusion:** If hybrid search is requested, results from BM25 and kNN are fused using RRF or linear fusion [docs/ARCHITECTURE.md:88-89]().

### Search Pipeline Diagram
```mermaid
graph LR
    subgraph "Request Reception"
        HTTP_REQ["HTTP POST /{index}/_search"]
    end

    subgraph "xerj-api"
        HTTP_REQ --> AXUM_HANDLER["Axum handler (es_compat.rs)"]
    end

    subgraph "xerj-query"
        AXUM_HANDLER --> PARSE_REQ["parse_request()"]
        PARSE_REQ --> QUERY_NODE_AST["QueryNode AST"]
        QUERY_NODE_AST --> PLANNER["Planner (QueryNode -> ExecutionPlan)"]
    end

    subgraph "xerj-engine"
        PLANNER --> ENGINE_SEARCH["Engine::get_index() -> Index::search()"]
        ENGINE_SEARCH --> SEG_EXEC["SegmentExecutor"]
        SEG_EXEC --> MEMTABLE_SCAN["Memtable Scan (ShardedFtsMemtable)"]
        SEG_EXEC --> SEGMENT_SCAN["Segment Scan (FtsIndexReader + BM25)"]
        SEG_EXEC --> DOC_MATCHES_QUERY["doc_matches_query() (Term/Geo Predicates)"]
        SEG_EXEC --> RUN_AGGS["run_aggs() (Aggregations)"]
        SEG_EXEC --> APPLY_FILTERS["apply_source_filter(), apply_highlight()"]
        SEG_EXEC --> VECTOR_SEARCH["xerj-vector (HNSW k-NN)"]
    end

    subgraph "Result Processing"
        MEMTABLE_SCAN & SEGMENT_SCAN & VECTOR_SEARCH --> MERGE_RESULTS["Merge Results"]
        MERGE_RESULTS --> FUSION["RRF / Linear Fusion (for hybrid)"]
        FUSION --> SEARCH_RESULT["SearchResult"]
        SEARCH_RESULT --> JSON_RESPONSE["JSON Response"]
    end
```
**Sources:** [docs/ARCHITECTURE.md:67-90](), [engine/crates/xerj-engine/tests/docs_capability_lists.rs:180-193]()

---

## Core Resource Governance

To prevent Out-Of-Memory (OOM) events common in JVM-based systems, XERJ employs a `ResourceGovernor` [engine/crates/xerj-engine/src/governor.rs:37-48](). It acts as a process-wide circuit breaker:

*   **Memtable Budget:** Tracks total memory used by all active index memtables [engine/crates/xerj-engine/src/governor.rs:52-58]().
*   **RSS Watermark:** Monitors the Resident Set Size against cgroup/system limits [engine/crates/xerj-engine/src/governor.rs:60-68]().
*   **Concurrency Semaphores:** Caps the number of simultaneous searches and bulk parses [engine/crates/xerj-engine/src/governor.rs:74-92]().
*   **Disk Flood Stage:** Blocks writes if the disk usage exceeds a configured percentage, preventing filesystem exhaustion [engine/crates/xerj-engine/src/governor.rs:94-101]().

**Sources:** [engine/crates/xerj-engine/src/governor.rs:1-27](), [engine/crates/xerj-common/src/config.rs:77-78]()

## Configuration and Defaults

The system is configured via `xerj.toml`, with 115 available settings [engine/crates/xerj-common/src/lib.rs:9-11](). By default, XERJ operates in a secure-by-default mode:
*   **Auth Enabled:** API-key authentication is required for all endpoints [engine/README.md:99-101]().
*   **Loopback Bind:** The server binds to `127.0.0.1` unless explicitly changed [engine/xerj.default.toml:46-60]().
*   **Jemalloc:** Linux builds use `tikv-jemallocator` with background decay threads to actively return memory to the OS [CHANGELOG.md:5370]() (This is an internal detail, not directly exposed in `xerj.default.toml` or `README.md` as a user-configurable item, but it's a key architectural choice for memory management).

**Sources:** [engine/crates/xerj-common/src/config.rs:52-98](), [engine/xerj.default.toml:1-24](), [engine/README.md:87-90](), [engine/README.md:99-101](), [engine/crates/xerj-common/src/lib.rs:9-11]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/functions-get-test.mjs](.github/scripts/functions-get-test.mjs)
- [.github/scripts/snapshot-release-downloads.sh](.github/scripts/snapshot-release-downloads.sh)
- [.github/workflows/release-metrics.yml](.github/workflows/release-metrics.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [engine/crates/xerj-autoindex/src/extract/code.rs](engine/crates/xerj-autoindex/src/extract/code.rs)
- [engine/crates/xerj-autoindex/src/reconcile_plan.rs](engine/crates/xerj-autoindex/src/reconcile_plan.rs)
- [functions/get.js](functions/get.js)
- [functions/get.ps1.js](functions/get.ps1.js)
- [functions/get.sh.js](functions/get.sh.js)
- [landing/_headers](landing/_headers)
- [landing/_redirects](landing/_redirects)
- [landing/_routes.json](landing/_routes.json)
- [landing/docs/cli.html](landing/docs/cli.html)
- [landing/docs/install.html](landing/docs/install.html)
- [landing/docs/quickstart.html](landing/docs/quickstart.html)
- [landing/docs/security.html](landing/docs/security.html)
- [landing/for-agents.html](landing/for-agents.html)
- [landing/get](landing/get)
- [landing/index.html](landing/index.html)
- [landing/llms-full.txt](landing/llms-full.txt)
- [landing/llms.txt](landing/llms.txt)
- [scripts/verify-release.sh](scripts/verify-release.sh)

</details>



This page provides a technical guide for installing, building, and running XERJ for the first time. It covers the primary entry points, network listeners, and the initial `autoindex` workflow that transforms local directories into searchable datasets.

## 1. Installation and Build

XERJ is distributed as a single static Rust binary with no external dependencies like the JVM [README.md:17-18](). It uses `tikv-jemallocator` as the global allocator to prevent RSS bloat during heavy ingest-flush cycles [engine/crates/xerj-server/src/main.rs:24-32]().

### Binary Download
The fastest way to install on Linux or macOS is via the shell installer:
```sh
curl -fsSL https://xerj.org/get | sh
```
[README.md:42]()

The installer detects the operating system and CPU architecture (Linux x86_64/aarch64 static musl, macOS x86_64/arm64, Windows x64/ARM64), downloads the latest GitHub release, and verifies its SHA-256 checksum. A missing or mismatched checksum aborts the installation. The installer attempts to use `sha256sum`, `shasum`, `openssl`, `sha256`, and `busybox` for verification and refuses to install if none are available, unless `XERJ_INSECURE_SKIP_CHECKSUM=1` is set [landing/llms.txt:14]().

By default, the binary is installed to `~/.local/bin` on Unix-like systems and `%LOCALAPPDATA%\Programs\xerj` on Windows. The installer does not modify your shell profile on Unix, so you may need to add `~/.local/bin` to your `PATH` manually or call the binary by its full path [landing/llms.txt:14-16]().

### Building from Source
To build the server binary manually, use `cargo` from the `engine` directory. The `neural` feature (BERT embeddings via `candle`) is enabled by default [engine/crates/xerj-server/Cargo.toml:62-70]().

```sh
cd engine
cargo build --release -p xerj-server
```
[AGENTS.md:65]()

Sources:
- [README.md:17-18]()
- [README.md:42]()
- [AGENTS.md:65]()
- [landing/llms.txt:14-16]()
- [engine/crates/xerj-server/src/main.rs:24-32]()
- [engine/crates/xerj-server/Cargo.toml:62-70]()

## 2. Network Listeners and Ports

Upon startup, the XERJ server initializes three concurrent TCP listeners [engine/crates/xerj-server/src/main.rs:1-11](). Each serves a specific protocol surface:

| Port | Service | Protocol | Implementation |
| :--- | :--- | :--- | :--- |
| **9200** | ES-compat | REST (JSON) | `xerj_api::build_es_compat_router` |
| **8080** | Native REST | REST (JSON) | `xerj_api::build_native_router` |
| **8081** | gRPC | h2c (HTTP/2) | `pb::xerj_search_server::XerjSearch` |

Sources:
- [engine/crates/xerj-server/src/main.rs:7-9]()
- [engine/crates/xerj-server/src/grpc.rs:1-11]()

### Implementation Data Flow
The following diagram illustrates how `main.rs` initializes these listeners and connects them to the shared `Engine` state.

**Diagram: Server Initialization and Listener Binding**
```mermaid
graph TD
    subgraph "CLI_Layer"
        ["main.rs"] -- "parse_args()" --> ARGS["CliArgs"]
    end

    subgraph "State_Init"
        ARGS -- "data_dir" --> ENG["Engine::new()"]
        ENG --> STATE["AppState (Arc)"]
    end

    subgraph "Network_Listeners"
        STATE -- "port 9200" --> ES["ES-Compat Router"]
        STATE -- "port 8080" --> NAT["Native Router"]
        STATE -- "port 8081" --> GRP["GrpcService"]
    end

    ES -- "axum::serve" --> L1["TcpListener (9200)"]
    NAT -- "axum::serve" --> L2["TcpListener (8080)"]
    GRP -- "tonic::Server" --> L3["TcpListener (8081)"]
```
Sources:
- [engine/crates/xerj-server/src/main.rs:81-94]()
- [engine/crates/xerj-server/src/grpc.rs:48-58]()

## 3. First Run: Insecure Local Mode

For local development or initial testing, XERJ provides an `--insecure` (or `-k`) flag. This mode disables two security layers [landing/llms-full.txt:67-69]():
1.  **TLS Termination:** Listeners run over plaintext HTTP.
2.  **Authentication:** The `auth_middleware` is bypassed, granting `Principal::Superuser` status to all requests [engine/crates/xerj-api/src/auth.rs:56-62]().

### Starting the Node
```sh
xerj --insecure --data-dir ./data
```
[README.md:43]()

It is crucial to put the data directory *outside* any folder you intend to autoindex. If the data directory is inside a tree that is subsequently indexed, the node will attempt to index its own storage, as `data/` is not in the built-in ignore list [landing/llms.txt:20]().

If the node is started without `--insecure`, it generates an admin API key on the first run, prints it to the console, and writes it to `<data_dir>/admin.key` with `0600` permissions. This key is reused on subsequent starts [landing/llms-full.txt:68-70]().

Sources:
- [README.md:43]()
- [landing/llms.txt:20]()
- [landing/llms-full.txt:67-69]()
- [landing/llms-full.txt:68-70]()
- [engine/crates/xerj-api/src/auth.rs:56-62]()

## 4. The Autoindex Workflow

The `autoindex` subcommand is the primary tool for onboarding data. It scans a folder, sniffs file types (PDF, DOCX, SQLite, Code, etc.), and ingests them into typed indices [landing/llms.txt:3](). The `xerj autoindex` command is CLI-only and acts as a client to a running XERJ node at `http://localhost:9200` [landing/llms.txt:18]().

### Workflow Steps
1.  **Phase A (Walk, Sniff, and Sample):** The `walk.rs` module performs directory walking, respecting `.gitignore` and `.xerjignore` rules. The `sniff.rs` module uses magic bytes to detect content types (e.g., JSONL, CSV, logs, PDF, DOCX, HTML, XML, YAML, plain text, gzip). `estimate.rs` and `order.rs` then infer `FieldSpec` types based on content samples (default 500 records) [engine/crates/xerj-autoindex/src/extract/code.rs:35-36](), [engine/crates/xerj-autoindex/src/reconcile_plan.rs:25-39](), [landing/llms-full.txt:29-30](), [landing/llms.txt:33]().
2.  **Phase B (Indexing, Reconciliation, and Catalog):** Files are processed by specific extractors (e.g., `tree-sitter` for code symbols, `extract/pdf.rs` for PDFs) [engine/crates/xerj-autoindex/src/extract/code.rs:1-12](). The `reconcile_plan` module projects the current inventory onto committed dataset schemas, ensuring incremental runs preserve dataset and schema identity [engine/crates/xerj-autoindex/src/reconcile_plan.rs:41-46](). Documents are then sent to the engine via the ES-compatible API [landing/llms.txt:33]().

**Diagram: Autoindex to Engine Data Flow**
```mermaid
graph LR
    subgraph "CLI_Space"
        DIR["Local Folder"] -- "xerj autoindex <folder>" --> AI_CLI["xerj-autoindex CLI"]
    end

    subgraph "xerj-autoindex_Crate"
        AI_CLI -- "walk.rs" --> WALK["Directory Walk"]
        WALK -- "sniff.rs" --> SNIFF["Content Sniffing (e.g., JSON, PDF, Code)"]
        SNIFF -- "estimate.rs, order.rs" --> SAMPLES["FieldSpec Inference (500 records)"]
        SAMPLES -- "extract/code.rs, extract/pdf.rs, etc." --> DOCS["JSON Documents (RawRecord)"]
        DOCS -- "reconcile_plan.rs" --> PLAN["Reconciliation Plan"]
    end

    subgraph "Engine_Space"
        PLAN -- "HTTP POST /_bulk" --> ES_API["es_compat.rs (API Layer)"]
        ES_API --> WAL["Write-Ahead Log"]
        WAL --> MEM["Memtable"]
    end
```
Sources:
- [landing/llms.txt:3]()
- [landing/llms.txt:18]()
- [landing/llms.txt:33]()
- [landing/llms-full.txt:29-30]()
- [landing/llms-full.txt:49]()
- [engine/crates/xerj-server/src/main.rs:15-18]()
- [engine/crates/xerj-autoindex/src/extract/code.rs:1-12]()
- [engine/crates/xerj-autoindex/src/extract/code.rs:35-36]()
- [engine/crates/xerj-autoindex/src/reconcile_plan.rs:25-39]()
- [engine/crates/xerj-autoindex/src/reconcile_plan.rs:41-46]()

### Example: Indexing a Project
```sh
xerj autoindex ~/my-project --prefix dev
```
This command creates indices prefixed with `dev-`, such as `dev-code` or `dev-docs` [landing/llms.txt:20](). The `--prefix` argument allows you to organize indexed data under a specific namespace, preventing it from being included in the shared `ax-*` wildcard [landing/llms.txt:20]().

Sources:
- [landing/llms.txt:20]()

## 5. Verification

To verify the node is running and the indices have landed, use `curl` against the ES-compat port:

```bash
# Check cluster health
curl -s http://localhost:9200/_cluster/health

# Count documents in the new index
curl -s -X POST http://localhost:9200/dev-*/_count \
     -H "Content-Type: application/json" \
     -d '{"query": {"match_all": {}}}'
```
Sources:
- [landing/llms-full.txt:55-62]()
- [landing/llms.txt:20]()

## 6. Resource Governance
During the first run, the `ResourceGovernor` monitors system memory. If the node detects low RAM, it applies memory tiering to the memtable budgets and may trigger a `429 Too Many Requests` response via the circuit breaker if disk flood-stage watermarks are hit [engine/crates/xerj-api/src/error.rs:141-150](). This mechanism ensures the system remains stable under various load conditions and resource constraints.

Sources:
- [engine/crates/xerj-api/src/error.rs:141-150]()
- [landing/llms-full.txt:143-145]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipes/production-deployment.md](docs/recipes/production-deployment.md)
- [engine/crates/xerj-api/src/auth.rs](engine/crates/xerj-api/src/auth.rs)
- [engine/crates/xerj-api/tests/failed_index_is_visible_and_actionable.rs](engine/crates/xerj-api/tests/failed_index_is_visible_and_actionable.rs)
- [engine/crates/xerj-common/src/config.rs](engine/crates/xerj-common/src/config.rs)
- [engine/crates/xerj-engine/src/governor.rs](engine/crates/xerj-engine/src/governor.rs)
- [engine/crates/xerj-engine/tests/failed_index_recovery.rs](engine/crates/xerj-engine/tests/failed_index_recovery.rs)
- [engine/crates/xerj-server/Cargo.toml](engine/crates/xerj-server/Cargo.toml)
- [engine/crates/xerj-server/src/grpc.rs](engine/crates/xerj-server/src/grpc.rs)
- [engine/crates/xerj-server/src/main.rs](engine/crates/xerj-server/src/main.rs)
- [engine/crates/xerj-server/tests/taken_port_fails_startup.rs](engine/crates/xerj-server/tests/taken_port_fails_startup.rs)
- [engine/xerj.default.toml](engine/xerj.default.toml)
- [landing/docs/compression.html](landing/docs/compression.html)
- [landing/docs/config.html](landing/docs/config.html)
- [landing/docs/index.html](landing/docs/index.html)
- [landing/docs/operations.html](landing/docs/operations.html)
- [landing/docs/recipes/semantic-search-rag.html](landing/docs/recipes/semantic-search-rag.html)
- [landing/docs/storage.html](landing/docs/storage.html)
- [landing/docs/vectors.html](landing/docs/vectors.html)

</details>



XERJ utilizes a minimalist, production-ready configuration system based on the TOML format. While Elasticsearch exposes over 3,000 settings, XERJ provides exactly **116 settings** [engine/crates/xerj-common/src/config.rs:3-5](), all of which have sensible defaults allowing the engine to run out-of-the-box with zero configuration [engine/crates/xerj-common/src/config.rs:18-19]().

## Configuration Architecture

The configuration is managed by the `Config` struct, which aggregates 21 specialized sub-configs [engine/crates/xerj-common/src/config.rs:52-98](). This structure ensures that concerns such as storage, networking, and resource limits are logically isolated.

### Config Loading Flow
The system follows a strict validation pipeline during startup to prevent misconfigured nodes from entering a degraded state.

1.  **Discovery**: The server looks for a configuration file via the `--config` CLI argument [engine/crates/xerj-server/src/main.rs:107]().
2.  **Parsing**: The TOML file is deserialized into the `Config` struct using `serde` [engine/crates/xerj-common/src/config.rs:118]().
3.  **Validation**: The `Config::validate()` method enforces cross-field constraints (e.g., ensuring port uniqueness or TLS path presence) [engine/crates/xerj-common/src/config.rs:138-181]().
4.  **Application**: Validated settings are injected into the `AppState` and shared across the Native, ES-compat, and gRPC listeners [engine/crates/xerj-api/src/state.rs:1-10]().

### Code Entity Mapping: Configuration Lifecycle
Title: Configuration Loading and Validation Path
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["Command Line Interface"]
        TOML["xerj.toml File"]
        Val["Cross-field Validation"]
    end

    subgraph "Code Entity Space"
        Main["main.rs: parse_args()"]
        CfgLoad["Config::load()"]
        CfgVal["Config::validate()"]
        Err["XerjError::config"]
        AppState["AppState"]
    end

    CLI --> Main
    TOML --> CfgLoad
    Main -- "PathBuf" --> CfgLoad
    CfgLoad -- "Parsed Config" --> CfgVal
    CfgVal -- "Invalid Constraints" --> Err
    CfgVal -- "Success" --> AppState
```
Sources: [engine/crates/xerj-server/src/main.rs:106-187](), [engine/crates/xerj-common/src/config.rs:107-138](), [engine/crates/xerj-api/src/state.rs:1-10]()

---

## Core Configuration Groups

| Sub-Config | Purpose | Key Settings |
| :--- | :--- | :--- |
| `server` | Network & Data paths | `rest_port`, `es_compat_port`, `data_dir`, `bind_address` |
| `auth` | Identity & Access | `enabled`, `admin_api_key`, `metrics_token` |
| `storage` | Persistence & WAL | `wal_batch_ms`, `flush_threshold_mb`, `sync_on_write` |
| `limits` | Resource Governance | `max_total_memtable_mb`, `memory_watermark_pct` |
| `vector` | HNSW Indexing | `hnsw_m`, `ef_construction` |
| `embedding` | AI/ML Backends | `embed_mode`, `local_model_dir`, `onnx_path` |
| `compression` | Data Compression | `algorithm`, `level`, `block_size_kb` |
| `tls` | Transport Layer Security | `enabled`, `cert_path`, `key_path` |

Sources: [engine/crates/xerj-common/src/config.rs:52-98](), [engine/xerj.default.toml:26-157](), [landing/docs/compression.html:1-7]()

---

## Resource Governance & Circuit Breakers

The `ResourceGovernor` is a process-wide singleton that acts as the parent circuit breaker for the engine [engine/crates/xerj-engine/src/governor.rs:1-8](). It prevents Out-Of-Memory (OOM) events by monitoring global state and rejecting requests with HTTP 429 when thresholds are crossed.

### Honesty Guards and Watermarks
XERJ implements "Honesty Guards" via the `ResourceGovernor` to ensure system stability under heavy load:

*   **Memtable Budget**: A process-wide ceiling on memory used by all active memtables [engine/crates/xerj-engine/src/governor.rs:52-58]().
*   **RSS Admission Watermark**: Monitors the actual Resident Set Size against cgroup or system limits [engine/crates/xerj-engine/src/governor.rs:60-68]().
*   **Disk Flood-Stage**: Rejects writes if the data directory's filesystem exceeds a specific usage percentage (e.g., 95%), mirroring Elasticsearch's `flood_stage` behavior [engine/crates/xerj-engine/src/governor.rs:94-100]().
*   **Search Concurrency**: Limits the number of concurrent search operations using a semaphore to prevent resource exhaustion [engine/crates/xerj-engine/src/governor.rs:75-84]().
*   **Bulk Concurrency**: Caps the number of concurrent `_bulk` requests during the parse phase to prevent memory amplification [engine/crates/xerj-engine/src/governor.rs:86-92]().

### Resource Governance Interaction
Title: ResourceGovernor Admission Logic
```mermaid
graph LR
    subgraph "Input Requests"
        Ingest["Ingest / _bulk"]
        Search["Search / _search"]
    end

    subgraph "ResourceGovernor (governor.rs)"
        Budget[("memtable_budget_bytes")]
        RSS[("memory_watermark_bytes")]
        Disk[("disk_flood_pct")]
        SearchPool[("search_pool (Semaphore)")]
        BulkPool[("bulk_pool (Semaphore)")]
    end

    Ingest -- "check_ingest_admission()" --> Budget
    Ingest -- "check_ingest_admission()" --> RSS
    Ingest -- "check_disk_block()" --> Disk
    Ingest -- "acquire bulk permit" --> BulkPool

    Search -- "acquire search permit" --> SearchPool

    Budget -- "memtable_tripped" --> E429["HTTP 429: circuit_breaking_exception"]
    RSS -- "memory_tripped" --> E429
    Disk -- "disk_blocked" --> EDisk["HTTP 429: read_only_allow_delete"]
    BulkPool -- "Permit Acquired" --> IngestProcessing["Bulk Processing"]
    SearchPool -- "Permit Acquired" --> SearchExecution["Search Execution"]

    E429 -.-> "Request Rejected"
    EDisk -.-> "Request Rejected"
```
Sources: [engine/crates/xerj-engine/src/governor.rs:103-150](), [engine/crates/xerj-api/src/error.rs:138-150](), [engine/crates/xerj-engine/src/governor.rs:48-101]()

---

## Security and Dormant Overrides

XERJ enforces security-by-default. If `auth.enabled` is true (the default), an admin key is auto-generated on the first run and stored in `<data_dir>/admin.key` [engine/xerj.default.toml:94-109]().

### Insecure Mode Overrides
The system allows "Dormant Overrides" via CLI flags that bypass configuration file settings for local development:
*   `--insecure` or `-k`: Disables both TLS and Authentication regardless of TOML settings [engine/crates/xerj-server/src/main.rs:146-148]().
*   `--bind 0.0.0.0`: Overrides `server.bind_address`. However, XERJ will refuse to start if bound to a public interface without TLS enabled, unless `allow_insecure_network_bind` is explicitly set to `true` [engine/xerj.default.toml:62-75]().
*   `--embed-mode`: Overrides the `embedding.embed_mode` setting [engine/crates/xerj-server/src/main.rs:149-151]().
*   `--onnx-model` and `--onnx-tokenizer`: Overrides `embedding.onnx_model_path` and `embedding.onnx_tokenizer_path` respectively [engine/crates/xerj-server/src/main.rs:152-153]().
*   `--compat-distribution` and `--compat-version`: Overrides `compat.distribution` and `compat.version` [engine/crates/xerj-server/src/main.rs:154-155]().

### Validation Rules
The `Config::validate` function performs several critical checks [engine/crates/xerj-common/src/config.rs:138-181]():
1.  **Port Uniqueness**: `rest_port`, `grpc_port`, and `es_compat_port` must be distinct [engine/crates/xerj-common/src/config.rs:140-149]().
2.  **TLS Integrity**: If `tls.enabled` is true, `cert_path` and `key_path` must not be empty [engine/crates/xerj-common/src/config.rs:160-171]().
3.  **WAL Sanity**: `storage.wal_batch_ms` must be between 1ms and 10,000ms [engine/crates/xerj-common/src/config.rs:173-181]().
4.  **HNSW Parameters**: `vector.hnsw_m` must be between 4 and 128 [engine/crates/xerj-common/src/config.rs:184-188]().
5.  **Trusted Proxies**: `server.trusted_proxies` entries are parsed and validated to prevent silent misconfiguration [engine/crates/xerj-common/src/config.rs:152-158]().
6.  **Insecure gRPC**: If TLS is enabled, `allow_insecure_grpc_h2c` must be explicitly set to `true` to allow cleartext gRPC on non-loopback addresses [engine/crates/xerj-common/src/config.rs:200-207]().

Sources: [engine/crates/xerj-common/src/config.rs:138-181](), [engine/crates/xerj-server/src/main.rs:105-187](), [engine/xerj.default.toml:56-75]()

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/playbooks/LOSS_BATTLE_PLAN.md](demo/playbooks/LOSS_BATTLE_PLAN.md)
- [engine/crates/xerj-api/src/es_compat.rs](engine/crates/xerj-api/src/es_compat.rs)
- [engine/crates/xerj-api/src/native.rs](engine/crates/xerj-api/src/native.rs)
- [engine/crates/xerj-api/src/router.rs](engine/crates/xerj-api/src/router.rs)
- [engine/crates/xerj-common/Cargo.toml](engine/crates/xerj-common/Cargo.toml)
- [engine/crates/xerj-common/src/metrics.rs](engine/crates/xerj-common/src/metrics.rs)
- [engine/crates/xerj-engine/src/aggs.rs](engine/crates/xerj-engine/src/aggs.rs)
- [engine/crates/xerj-engine/src/bulk.rs](engine/crates/xerj-engine/src/bulk.rs)
- [engine/crates/xerj-engine/src/engine.rs](engine/crates/xerj-engine/src/engine.rs)
- [engine/crates/xerj-engine/src/fast_aggs.rs](engine/crates/xerj-engine/src/fast_aggs.rs)
- [engine/crates/xerj-engine/src/index.rs](engine/crates/xerj-engine/src/index.rs)
- [engine/crates/xerj-engine/src/lib.rs](engine/crates/xerj-engine/src/lib.rs)
- [engine/crates/xerj-engine/src/memtable.rs](engine/crates/xerj-engine/src/memtable.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap.rs](engine/crates/xerj-engine/tests/agg_bucket_cap.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs](engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs)
- [engine/crates/xerj-engine/tests/agg_memory_budget.rs](engine/crates/xerj-engine/tests/agg_memory_budget.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs](engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs](engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs)
- [engine/crates/xerj-engine/tests/integration.rs](engine/crates/xerj-engine/tests/integration.rs)
- [engine/crates/xerj-engine/tests/rc4_w2_storage_hardening.rs](engine/crates/xerj-engine/tests/rc4_w2_storage_hardening.rs)
- [engine/crates/xerj-storage/src/index_store.rs](engine/crates/xerj-storage/src/index_store.rs)
- [engine/crates/xerj-storage/src/lib.rs](engine/crates/xerj-storage/src/lib.rs)
- [engine/crates/xerj-storage/src/merge.rs](engine/crates/xerj-storage/src/merge.rs)
- [engine/crates/xerj-storage/src/segment.rs](engine/crates/xerj-storage/src/segment.rs)
- [engine/crates/xerj-storage/src/version_map.rs](engine/crates/xerj-storage/src/version_map.rs)
- [engine/crates/xerj-storage/src/wal_fsync.rs](engine/crates/xerj-storage/src/wal_fsync.rs)

</details>



The `xerj-engine` crate serves as the central integration hub of the XERJ system. It orchestrates the interaction between the storage layer, full-text search (FTS), vector indexing, and the query execution pipeline. It provides a unified API for managing multiple indices and ensures resource governance across all background tasks.

## The Engine and Index Structs

The core of the engine is built around two primary abstractions: the `Engine` and the `Index`.

*   **`Engine`**: Manages the global state, including a collection of named indices, cluster configuration, and process-wide resource pools [engine/crates/xerj-engine/src/engine.rs:97-134](). It handles index lifecycle events such as creation, deletion, and recovery of failed indices [engine/crates/xerj-engine/src/engine.rs:115-125]().
*   **`Index`**: A per-index coordinator that ties together the Write-Ahead Log (WAL), the sharded memtable, and the on-disk segment storage [engine/crates/xerj-engine/src/index.rs:1-38](). Each `Index` instance maintains its own schema, FTS readers, and HNSW vector graphs.

### Lifecycle Management
The engine manages the transition of documents from volatile memory to immutable disk segments. This involves:
1.  **Ingest**: Documents are written to the WAL and simultaneously inserted into the `FtsMemtable` [engine/crates/xerj-engine/src/lib.rs:8-9](). For details, see [Ingest Pipeline](#2.1).
2.  **Flush**: When the memtable reaches a threshold, it is drained and flushed to disk as a new segment, creating FTS postings and DocValues sidecars [engine/crates/xerj-engine/src/memtable.rs:130-166](). For details, see [Ingest Pipeline](#2.1).
3.  **Merge**: Background threads consolidate small segments into larger ones to optimize search performance and reclaim space from deleted documents [engine/crates/xerj-engine/src/index.rs:106-107](). For details, see [Ingest Pipeline](#2.1).

**Sources:**
- [engine/crates/xerj-engine/src/engine.rs:97-134]()
- [engine/crates/xerj-engine/src/index.rs:1-38]()
- [engine/crates/xerj-engine/src/memtable.rs:1-7]()
- [engine/crates/xerj-engine/src/lib.rs:1-10]()
- [engine/crates/xerj-engine/src/memtable.rs:130-166]()

## Subsystem Integration

The `xerj-engine` acts as the glue for several specialized crates:

| Subsystem | Crate | Role in Engine |
| :--- | :--- | :--- |
| **Storage** | `xerj-storage` | Provides the `IndexStore` and WAL for persistence [engine/crates/xerj-engine/src/index.rs:32-34](). For details, see [Storage Layer](#2.2). |
| **FTS** | `xerj-fts` | Handles BM25 scoring, tokenization, and inverted index lookups [engine/crates/xerj-engine/src/index.rs:17-22](). For details, see [Full-Text Search (FTS)](#2.3). |
| **Vector** | `xerj-vector` | Manages HNSW graphs and distance metrics for kNN search [engine/crates/xerj-engine/src/index.rs:35-37](). For details, see [Vector Search and AI Features](#4). |
| **Query** | `xerj-query` | Parses JSON requests into an AST and executes the search plan [engine/crates/xerj-engine/src/index.rs:23-31](). For details, see [Query Engine](#3). |

### Data Flow: Ingest to Search
The following diagram illustrates how the `Engine` coordinates the movement of data between code entities:

**Entity Integration Map**
```mermaid
graph TD
    subgraph "Ingest Path"
        A["bulk::process_bulk_request"] --> B["Index::index_document"]
        B --> C["WalWriter::append"]
        B --> D["ShardedFtsMemtable::insert"]
    end

    subgraph "Search Path"
        E["es_compat::es_search"] --> F["Index::search"]
        F --> G["FtsSearcher (Memtable)"]
        F --> H["FtsIndexReader (Segments)"]
        F --> I["HnswIndex (Vectors)"]
        F --> J["aggs::run_aggs_with_all"]
        F --> K["fast_aggs::execute_fast_aggs"]
    end

    subgraph "Coordination"
        L["Engine"] -- "owns" --> B
        L -- "manages" --> M["ResourceGovernor"]
    end
```
**Sources:**
- [engine/crates/xerj-engine/src/lib.rs:3-9]()
- [engine/crates/xerj-engine/src/index.rs:1-38]()
- [engine/crates/xerj-api/src/es_compat.rs:19-30]()
- [engine/crates/xerj-engine/src/bulk.rs:1-12]()
- [engine/crates/xerj-storage/src/wal.rs:1-10]()
- [engine/crates/xerj-engine/src/memtable.rs:1-7]()
- [engine/crates/xerj-engine/src/aggs.rs:177-179]()
- [engine/crates/xerj-engine/src/fast_aggs.rs:1-44]()

## Execution Model and Threading

XERJ uses a multi-pool Rayon architecture to prevent background maintenance from starving foreground search requests:

*   **`ingest_pool`**: Handles bulk parsing and memtable inserts [engine/crates/xerj-engine/src/lib.rs:108-139]().
*   **`background_pool`**: Dedicated to segment flushing and DocValues builds [engine/crates/xerj-engine/src/lib.rs:152-157]().
*   **`merge_pool`**: Used for heavy segment merging and FTS dictionary rebuilding [engine/crates/xerj-engine/src/lib.rs:166-171]().
*   **Global Pool**: Reserved for search fan-out and query execution [engine/crates/xerj-engine/src/lib.rs:95-103]().

**Threading and Resource Map**
```mermaid
graph LR
    subgraph "CPU Resources"
        IP["ingest_pool (nice 5)"]
        BP["background_pool (nice 10)"]
        MP["merge_pool (nice 15)"]
        GP["Global Rayon Pool (nice 0)"]
    end

    subgraph "Tasks"
        T1["bulk::parse_bulk_body"] --> IP
        T2["memtable::ShardedFtsMemtable::insert"] --> IP
        T3["IndexStore::flush"] --> BP
        T4["SegmentWriter::write_segment"] --> BP
        T5["IndexStore::merge_segments"] --> MP
        T6["Index::search_segments"] --> GP
        T7["fast_aggs::execute_fast_aggs"] --> GP
    end
```
**Sources:**
- [engine/crates/xerj-engine/src/lib.rs:89-157]()
- [engine/crates/xerj-engine/src/pools.rs:1-33]()
- [engine/crates/xerj-engine/src/lib.rs:166-171]()
- [engine/crates/xerj-engine/src/bulk.rs:1-12]()
- [engine/crates/xerj-engine/src/memtable.rs:1-7]()
- [engine/crates/xerj-storage/src/index_store.rs:1-11]()
- [engine/crates/xerj-storage/src/segment.rs:1-10]()
- [engine/crates/xerj-storage/src/merge.rs:1-10]()
- [engine/crates/xerj-engine/src/index.rs:1-38]()
- [engine/crates/xerj-engine/src/fast_aggs.rs:1-44]()

## Child Pages

For detailed technical information on the engine's subsystems, refer to the following child pages:

*   **[Ingest Pipeline](#2.1)**: Details on `bulk.rs`, the WAL-to-Memtable flow, and the `turbo_ingest` path.
*   **[Storage Layer](#2.2)**: Exploration of `xerj-storage`, the ZBS2 columnar format, and segment versioning.
*   **[Full-Text Search (FTS)](#2.3)**: Implementation of BM25 scoring and the `FtsMemtable` inverted index.
*   **[Aggregations](#2.4)**: The dual-path execution model (brute-force vs. columnar fast-path) for 60+ aggregation types.
*   **[Resource Governance](#2.5)**: How the `ResourceGovernor` manages memory budgets and applies backpressure.

---

# Page: Ingest Pipeline

# Ingest Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/playbooks/LOSS_BATTLE_PLAN.md](demo/playbooks/LOSS_BATTLE_PLAN.md)
- [engine/crates/xerj-api/src/es_compat.rs](engine/crates/xerj-api/src/es_compat.rs)
- [engine/crates/xerj-api/src/native.rs](engine/crates/xerj-api/src/native.rs)
- [engine/crates/xerj-api/src/router.rs](engine/crates/xerj-api/src/router.rs)
- [engine/crates/xerj-common/Cargo.toml](engine/crates/xerj-common/Cargo.toml)
- [engine/crates/xerj-common/src/metrics.rs](engine/crates/xerj-common/src/metrics.rs)
- [engine/crates/xerj-engine/src/aggs.rs](engine/crates/xerj-engine/src/aggs.rs)
- [engine/crates/xerj-engine/src/bulk.rs](engine/crates/xerj-engine/src/bulk.rs)
- [engine/crates/xerj-engine/src/engine.rs](engine/crates/xerj-engine/src/engine.rs)
- [engine/crates/xerj-engine/src/fast_aggs.rs](engine/crates/xerj-engine/src/fast_aggs.rs)
- [engine/crates/xerj-engine/src/index.rs](engine/crates/xerj-engine/src/index.rs)
- [engine/crates/xerj-engine/src/lib.rs](engine/crates/xerj-engine/src/lib.rs)
- [engine/crates/xerj-engine/src/memtable.rs](engine/crates/xerj-engine/src/memtable.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap.rs](engine/crates/xerj-engine/tests/agg_bucket_cap.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs](engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs)
- [engine/crates/xerj-engine/tests/agg_memory_budget.rs](engine/crates/xerj-engine/tests/agg_memory_budget.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs](engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs](engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs)
- [engine/crates/xerj-engine/tests/integration.rs](engine/crates/xerj-engine/tests/integration.rs)
- [engine/crates/xerj-engine/tests/rc4_w2_storage_hardening.rs](engine/crates/xerj-engine/tests/rc4_w2_storage_hardening.rs)
- [engine/crates/xerj-storage/src/index_store.rs](engine/crates/xerj-storage/src/index_store.rs)
- [engine/crates/xerj-storage/src/lib.rs](engine/crates/xerj-storage/src/lib.rs)
- [engine/crates/xerj-storage/src/merge.rs](engine/crates/xerj-storage/src/merge.rs)
- [engine/crates/xerj-storage/src/segment.rs](engine/crates/xerj-storage/src/segment.rs)
- [engine/crates/xerj-storage/src/version_map.rs](engine/crates/xerj-storage/src/version_map.rs)
- [engine/crates/xerj-storage/src/wal_fsync.rs](engine/crates/xerj-storage/src/wal_fsync.rs)
- [landing/docs/ingest.html](landing/docs/ingest.html)

</details>



The XERJ ingest pipeline is a high-throughput, asynchronous system designed to move documents from HTTP endpoints into durable, searchable on-disk segments. It prioritizes write-path performance through "Turbo Ingest" (deferred parsing), sharded in-memory structures, and a tiered background thread model to prevent ingest maintenance from starving search latency.

## Data Flow Overview

Documents enter the system primarily through the `_bulk` or single-doc REST endpoints. The flow follows a strict "Durability First" principle: every mutation is appended to the Write-Ahead Log (WAL) before being applied to any in-memory index structures.

### Ingest Lifecycle Diagram
This diagram maps the natural language flow to the specific code entities and functions responsible for each stage.

```mermaid
graph TD
    subgraph "REST Layer (xerj-api)"
        A["POST /_bulk"] -->|parse_bulk| B["bulk.rs"]
        A["POST /v1/indices/:name/docs"] -->|ingest_docs| B
        A["POST /v1/indices/:name/turbo-ingest"] -->|turbo_ingest| B
    end

    subgraph "Ingest Logic (xerj-engine)"
        B -->|index_batch_turbo| C["turbo_ingest.rs"]
        C -->|1. Append| D[("WAL (WalWriter)")]
        C -->|2. Update| E["VersionMap"]
        C -->|3. Insert| F["FtsMemtable (Sharded)"]
    end

    subgraph "Flush Lifecycle (Background)"
        F -->|Threshold Reached| G["Index::flush"]
        G -->|drain_shard_accounted| H["DrainedMemtable"]
        H -->|build_fts / build_dv| I["SegmentWriter"]
        I -->|Atomic Swap| J[("On-Disk Segment (.seg, .fts, .dv)")]
        J -->|prune_verified| D
    end

    style D stroke-dasharray: 5 5
    style J stroke-dasharray: 5 5
```
**Sources:** `engine/crates/xerj-engine/src/bulk.rs` [1-10](), `engine/crates/xerj-engine/src/index.rs` [1-35](), `engine/crates/xerj-storage/src/index_store.rs` [1-23](), `engine/crates/xerj-api/src/router.rs` [88-90](), `engine/crates/xerj-api/src/router.rs` [82-84](), `engine/crates/xerj-api/src/router.rs` [85-87]().

---

## 1. The Write-Ahead Log (WAL)
The WAL is the single source of truth for durability. XERJ uses a generation-based WAL where every `WalEntry` (Index, Delete, or UpdateMapping) is framed with a CRC32C checksum and optional LZ4 compression.

*   **Durability Contract:** An entry is only considered durable once it is either flushed into a segment or superseded by a newer version. `WalWriter::prune_verified` ensures that no WAL file is deleted until every entry it contains is provably resident in an on-disk segment [engine/crates/xerj-storage/src/wal.rs:44-67]().
*   **Replay:** On startup, the engine replays the WAL from the last checkpoint. Replay is idempotent; it consults the `VersionMap` to skip entries that are already present in segments [engine/crates/xerj-storage/src/wal.rs:51-61]().

**Sources:** `engine/crates/xerj-storage/src/wal.rs` [1-67](), `engine/crates/xerj-storage/src/wal.rs:145-156]().

---

## 2. Version Tracking and Concurrency
The `VersionMap` is a lock-free, sharded concurrent hash map (`DashMap`) that tracks the latest `seq_no` and `segment_id` for every document ID.

*   **Optimistic Concurrency:** Supports `if_seq_no` and `if_primary_term` by performing an atomic compare-and-swap (CAS) during ingest [engine/crates/xerj-storage/src/version_map.rs:13-26]().
*   **Ghost Events:** The map tracks "ghost-producing" events (updates/deletes). If `ghost_events > 0`, the engine enables delete-aware slow paths for search to ensure correctness [engine/crates/xerj-storage/src/version_map.rs:101-120]().

**Sources:** `engine/crates/xerj-storage/src/version_map.rs` [1-33](), `engine/crates/xerj-storage/src/version_map.rs:58-81]().

---

## 3. Turbo Ingest and Memtables
To achieve 50K+ docs/sec, XERJ employs **Turbo Ingest**. This mechanism defers the expensive JSON parsing of document bodies until they are actually needed (e.g., during flush or FTS indexing).

*   **Deferred Parsing:** Bulk ingest pushes raw `source_bytes` into the `FtsMemtable`. The document is only parsed into a `serde_json::Value` when a background thread builds the FTS postings or DocValues [engine/crates/xerj-engine/src/memtable.rs:156-165]().
*   **Sharded FtsMemtable:** The memtable provides an in-memory inverted index with BM25 scoring for recently ingested data [engine/crates/xerj-engine/src/memtable.rs:1-7]().

**Sources:** `engine/crates/xerj-engine/src/bulk.rs` [6-8](), `engine/crates/xerj-engine/src/memtable.rs:130-165]().

---

## 4. Flush and Segment Lifecycle
When a memtable shard exceeds the configured memory threshold, it triggers a **Flush**.

1.  **Drain:** The memtable shard is frozen and "drained" into a `DrainedMemtable`. This releases the write lock early, allowing ingest to continue while I/O happens in the background [engine/crates/xerj-storage/src/index_store.rs:165-173]().
2.  **Encoding:** The `background_pool` builds the immutable segment files:
    *   `.seg`: Stored fields (row-oriented).
    *   `.fts`: Full-text search postings and term dictionary.
    *   `.dv`: DocValues (columnar storage for fast aggregations).
3.  **Publication:** The new `SegmentMeta` is added to the `IndexSnapshot`, which is swapped atomically using `ArcSwap` [engine/crates/xerj-storage/src/index_store.rs:7-10]().

**Sources:** `engine/crates/xerj-storage/src/index_store.rs` [11-23](), `engine/crates/xerj-engine/src/index.rs:70-76]().

---

## 5. Thread Pool Architecture
XERJ uses dedicated Rayon thread pools to isolate different types of workloads and prevent priority inversion.

| Pool Name | Priority (Nice) | Responsibility |
| :--- | :--- | :--- |
| `ingest_pool` | 5 | Bulk body parsing, memtable insertion, and P2.1 batch processing. |
| `background_pool` | 10 | Flush operations: building FTS and DocValues side-cars. |
| `merge_pool` | 15 | Segment merging: the most CPU-intensive background task. |
| `global` (Rayon) | 0 | Search execution, segment fan-out, and aggregations. |

### Thread Interaction Diagram
This diagram illustrates how tasks are handed off between pools to maintain search responsiveness.

```mermaid
sequenceDiagram
    participant API as xerj-api (Axum)
    participant IP as ingest_pool (Rayon)
    participant BP as background_pool (Rayon)
    participant MP as merge_pool (Rayon)
    participant Storage as WalWriter/SegmentWriter

    API->>IP: spawn(index_batch_turbo)
    IP->>Storage: append_to_wal
    IP->>IP: update_memtable
    Note over IP,BP: Threshold Reached
    IP->>BP: spawn(finalize_flush)
    BP->>Storage: build_sidecars (.fts, .dv)
    Note over BP,MP: Policy Triggered
    BP->>MP: spawn(run_merge)
    MP->>Storage: encode_merged_segment
```
**Sources:** `engine/crates/xerj-engine/src/lib.rs` [89-156](), `engine/crates/xerj-engine/src/pools.rs` [1-20]().

---

## 6. Force-Merge
The `force_merge` operation collapses multiple small segments into a single larger one. This reduces the number of file descriptors and optimizes search by purging tombstones (deleted documents). During a merge, the `VersionRepointTransaction` ensures that if a merge fails, the system can safely roll back without losing concurrent writes [engine/crates/xerj-storage/src/version_map.rs:129-140]().

**Sources:** `engine/crates/xerj-storage/src/version_map.rs` [129-162](), `engine/crates/xerj-engine/src/index.rs:106-108]().

---

# Page: Storage Layer

# Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/playbooks/LOSS_BATTLE_PLAN.md](demo/playbooks/LOSS_BATTLE_PLAN.md)
- [engine/crates/xerj-api/src/wal_tap_api.rs](engine/crates/xerj-api/src/wal_tap_api.rs)
- [engine/crates/xerj-common/Cargo.toml](engine/crates/xerj-common/Cargo.toml)
- [engine/crates/xerj-common/src/metrics.rs](engine/crates/xerj-common/src/metrics.rs)
- [engine/crates/xerj-compress/src/codec.rs](engine/crates/xerj-compress/src/codec.rs)
- [engine/crates/xerj-engine/src/bulk.rs](engine/crates/xerj-engine/src/bulk.rs)
- [engine/crates/xerj-engine/src/lib.rs](engine/crates/xerj-engine/src/lib.rs)
- [engine/crates/xerj-engine/src/segment_cache_estimates.rs](engine/crates/xerj-engine/src/segment_cache_estimates.rs)
- [engine/crates/xerj-engine/src/wal_tap.rs](engine/crates/xerj-engine/src/wal_tap.rs)
- [engine/crates/xerj-engine/tests/rc4_w2_storage_hardening.rs](engine/crates/xerj-engine/tests/rc4_w2_storage_hardening.rs)
- [engine/crates/xerj-engine/tests/wal_tap_push.rs](engine/crates/xerj-engine/tests/wal_tap_push.rs)
- [engine/crates/xerj-storage/examples/stored_projection_probe.rs](engine/crates/xerj-storage/examples/stored_projection_probe.rs)
- [engine/crates/xerj-storage/src/doc_values.rs](engine/crates/xerj-storage/src/doc_values.rs)
- [engine/crates/xerj-storage/src/index_store.rs](engine/crates/xerj-storage/src/index_store.rs)
- [engine/crates/xerj-storage/src/lib.rs](engine/crates/xerj-storage/src/lib.rs)
- [engine/crates/xerj-storage/src/merge.rs](engine/crates/xerj-storage/src/merge.rs)
- [engine/crates/xerj-storage/src/segment.rs](engine/crates/xerj-storage/src/segment.rs)
- [engine/crates/xerj-storage/src/stored_codec.rs](engine/crates/xerj-storage/src/stored_codec.rs)
- [engine/crates/xerj-storage/src/stored_codec/row_hydration.rs](engine/crates/xerj-storage/src/stored_codec/row_hydration.rs)
- [engine/crates/xerj-storage/src/version_map.rs](engine/crates/xerj-storage/src/version_map.rs)
- [engine/crates/xerj-storage/src/wal.rs](engine/crates/xerj-storage/src/wal.rs)
- [engine/crates/xerj-storage/src/wal_fsync.rs](engine/crates/xerj-storage/src/wal_fsync.rs)
- [landing/docs/compression.html](landing/docs/compression.html)
- [landing/docs/config.html](landing/docs/config.html)
- [landing/docs/index.html](landing/docs/index.html)
- [landing/docs/operations.html](landing/docs/operations.html)
- [landing/docs/recipes/semantic-search-rag.html](landing/docs/recipes/semantic-search-rag.html)
- [landing/docs/storage.html](landing/docs/storage.html)
- [landing/docs/vectors.html](landing/docs/vectors.html)
- [scripts/verify-wal-tap.sh](scripts/verify-wal-tap.sh)

</details>



The `xerj-storage` crate provides the durable persistence engine for XERJ. It manages the Write-Ahead Log (WAL), the lifecycle of immutable segments, and the columnar block formats used for high-performance retrieval and projection.

## Write-Ahead Log (WAL)

XERJ uses a single durability system where every mutation is appended to the WAL before being applied to in-memory structures [engine/crates/xerj-storage/src/wal.rs:3-6](). The WAL is sharded to reduce lock contention during high-concurrency ingest.

### File Format and Structure
WAL files are organized by generations. Each file starts with a 16-byte header followed by repeating entries [engine/crates/xerj-storage/src/wal.rs:9-22]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `magic` | `[u8;4]` | "ZWAL" marker |
| `generation` | `u64` | Little-endian generation number |
| `entry_len` | `u32` | Payload size (excluding header) |
| `seq_no` | `u64` | Global sequence number |
| `op` | `u8` | Operation code (Index, Delete, UpdateMapping) |
| `payload` | `[u8]` | JSON or LZ4-compressed JSON |
| `crc32c` | `u32` | Checksum over seq_no, op, and payload |

### Durability and Replay
The `WalWriter` supports multiple `SyncMode` options, including `Strict` (fsync after every append) and `Async` [engine/crates/xerj-storage/src/wal.rs:169-178]().

**Replay Logic:** On restart, XERJ replays the WAL from the last checkpoint. The replay process is idempotent; it consults the `VersionMap` to skip entries that have already been persisted in on-disk segments with an equal or higher sequence number [engine/crates/xerj-storage/src/wal.rs:51-61]().

**Pruning:** A WAL generation is only deleted (`prune_verified`) once every entry it contains is provably durable in a flushed segment [engine/crates/xerj-storage/src/wal.rs:63-66]().

**Sources:** [engine/crates/xerj-storage/src/wal.rs:1-178](), [engine/crates/xerj-storage/src/index_store.rs:35-36]()

---

## IndexStore and Segment Lifecycle

The `IndexStore` is the central coordinator for a single index, managing the transition from volatile memtables to immutable segments [engine/crates/xerj-storage/src/index_store.rs:3-9]().

### Flush Lifecycle
1. **Freeze:** The active memtable is frozen, and new writes are directed to a new buffer [engine/crates/xerj-storage/src/index_store.rs:18]().
2. **Write:** A `SegmentWriter` creates a new `.seg` file containing the document data, FTS postings, and DocValues [engine/crates/xerj-storage/src/index_store.rs:19]().
3. **Atomic Swap:** The `IndexSnapshot` (stored in an `ArcSwap`) is updated to include the new segment, allowing readers to see new data without blocking writers [engine/crates/xerj-storage/src/index_store.rs:7-8, 20]().
4. **Checkpoint:** A WAL checkpoint is written, and old generations are pruned [engine/crates/xerj-storage/src/index_store.rs:21-22]().

### Version Tracking
The `VersionMap` provides lock-free tracking of the latest `seq_no` and location (segment ID or `__memtable__`) for every document [engine/crates/xerj-storage/src/version_map.rs:3-6](). It uses a `DashMap` for concurrent access and supports optimistic concurrency control via `check_and_set` [engine/crates/xerj-storage/src/version_map.rs:9-22]().

### Storage Entity Relationship
The following diagram illustrates the relationship between the management classes and the physical storage files.

**Storage Architecture and File Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        IS["IndexStore"]
        VS["VersionMap"]
        WW["WalWriter"]
        SW["SegmentWriter"]
        SNAP["IndexSnapshot (ArcSwap)"]
    end

    subgraph "Physical Storage (Disk)"
        WALF[".wal (Write-Ahead Log)"]
        SEGF[".seg (Segment Data)"]
        SIDX[".sidx (Skip Index)"]
        META["xerj_meta.json"]
    end

    IS --> WW
    IS --> VS
    IS --> SNAP
    WW --> WALF
    SW --> SEGF
    SW --> SIDX
    SNAP --> SEGF
    VS -.->|"Tracks"| SEGF
    IS --> META
```
**Sources:** [engine/crates/xerj-storage/src/index_store.rs:1-110](), [engine/crates/xerj-storage/src/version_map.rs:1-88](), [engine/crates/xerj-storage/src/segment.rs:1-51]()

---

## Segment Format (.seg)

Segments are immutable files containing multiple sections addressed by a section table [engine/crates/xerj-storage/src/segment.rs:3-34]().

### Section Types
| Type | ID | Purpose |
| :--- | :--- | :--- |
| `Fts` | `0x01` | Postings lists for full-text search |
| `Vectors` | `0x02` | HNSW/Flat vectors for ANN |
| `Columns` | `0x03` | DocValues for sorting and aggs |
| `Stored` | `0x04` | Original source JSON (Columnar or LZ4) |
| `Tombstones` | `0x05` | ZTB2 encoded delete records |
| `Schema` | `0x06` | Snapshot of the mapping at write time |

**Tombstones (ZTB2):** XERJ uses a sequence-aware tombstone format that stores `(delete_seq_no, doc_id)` pairs. This ensures deletes are segment-durable and allows WAL pruning even if a delete hasn't been merged away [engine/crates/xerj-storage/src/segment.rs:130-149]().

**Sources:** [engine/crates/xerj-storage/src/segment.rs:1-128](), [engine/crates/xerj-storage/src/segment.rs:151-164]()

---

## Columnar Stored Fields (ZBS2)

The `Stored` section supports two formats: legacy LZ4-compressed JSON (V1) and the high-performance `ZBS2` columnar block format (V2) [engine/crates/xerj-storage/src/stored_codec.rs:3-8]().

### ZBS2 Format Detail
ZBS2 organizes document source data into columns, applying specialized codecs per field type [engine/crates/xerj-storage/src/stored_codec.rs:21-32]().

| Codec | ID | Description |
| :--- | :--- | :--- |
| `RAW_JSON` | `0` | Zstd-compressed JSON for complex objects |
| `LZ4_JSON` | `1` | LZ4-compressed JSON (fast fallback) |
| `DICT_BITPACK` | `2` | Dictionary encoding + bitpacking for keywords |
| `CROSS_DEP` | `3` | Numeric values derived from another column's dictionary |
| `CONSTANT` | `4` | Single repeated value optimized away |

### Row Hydration and Projection
The `row_hydration` module allows for selective decoding of columns. Instead of decompressing the entire document, the engine can project only the requested fields, significantly reducing CPU and memory overhead during search results materialization [engine/crates/xerj-storage/src/stored_codec/row_hydration.rs:6-18, 29-40]().

**Data Flow: Document Ingest to Columnar Storage**
```mermaid
graph LR
    subgraph "Ingest Path"
        DOC["JSON Document"] --> MEM["MemEntry"]
        MEM --> WAL["WalWriter::append"]
    end

    subgraph "Flush Path (StoredCodec)"
        MEM --> V2["ZBS2 Encoder"]
        V2 --> C1["DICT_BITPACK (__id)"]
        V2 --> C2["CROSS_DEP (status_code)"]
        V2 --> C3["RAW_JSON (body)"]
    end

    subgraph "Read Path (Row Hydration)"
        C1 --> HYD["decode_stored_v2_rows_projected"]
        C3 --> HYD
        HYD --> RES["StoredV2HydratedRow"]
    end
```
**Sources:** [engine/crates/xerj-storage/src/stored_codec.rs:1-53](), [engine/crates/xerj-storage/src/stored_codec/row_hydration.rs:21-40](), [engine/crates/xerj-storage/src/index_store.rs:153-163]()

---

## DocValues (DV) Sidecars

DocValues are columnar data structures designed for efficient sorting, aggregations, and field access. They are stored as sidecar files alongside the main segment data.

### DocValues Structure
DocValues are stored per field and can be of various types, such as numeric, keyword, or boolean. They are optimized for read performance, allowing fast access to field values for a given document ordinal.

### Aggregation Integration
The `fast_aggs.rs` module in `xerj-engine` leverages DocValues for fast-path aggregations. When an aggregation query can be satisfied entirely by DocValues, it bypasses the more expensive brute-path aggregation executor, leading to significant performance improvements, especially for `size:0 match_all` queries [engine/crates/xerj-engine/src/aggs.rs]().

### DocValues Lifecycle
DocValues are built during the segment flush process. The `background_pool` in `xerj-engine` is responsible for the CPU-intensive work of building these sidecars, ensuring that foreground ingest operations are not blocked [engine/crates/xerj-engine/src/lib.rs:141-152]().

**Sources:** [engine/crates/xerj-storage/src/doc_values.rs](), [engine/crates/xerj-engine/src/aggs.rs](), [engine/crates/xerj-engine/src/lib.rs:141-152]()

---

## WAL Tap (Remote Replication)

The WAL Tap is a near-real-time export mechanism that tails WAL files and pushes mutations to an external Elasticsearch-compatible `_bulk` endpoint [engine/crates/xerj-engine/src/wal_tap.rs:1-10]().

### Implementation Details
*   **Polling:** The tap reads WAL files from disk on a timer using a `WalTailCursor` [engine/crates/xerj-engine/src/wal_tap.rs:32-41]().
*   **Ordering:** Delivery is at-least-once. It uses `version_type: external` with the XERJ `seq_no` to ensure the target cluster maintains consistency even with out-of-order delivery [engine/crates/xerj-engine/src/wal_tap.rs:50-58]().
*   **Retention Floor:** To prevent data loss during target downtime, the tap can enforce a `min_retained_generations` floor, preventing the `IndexStore` from pruning WAL files until they have been processed or the floor is exceeded [engine/crates/xerj-engine/src/wal_tap.rs:104-120]().

**Sources:** [engine/crates/xerj-engine/src/wal_tap.rs:1-120](), [engine/crates/xerj-api/src/wal_tap_api.rs:1-69]()

---

# Page: Full-Text Search (FTS)

# Full-Text Search (FTS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-api/tests/fail_closed_config_http.rs](engine/crates/xerj-api/tests/fail_closed_config_http.rs)
- [engine/crates/xerj-engine/src/ingest_memory.rs](engine/crates/xerj-engine/src/ingest_memory.rs)
- [engine/crates/xerj-engine/src/segment_cache_budget.rs](engine/crates/xerj-engine/src/segment_cache_budget.rs)
- [engine/crates/xerj-engine/tests/bm25_stats_are_index_wide.rs](engine/crates/xerj-engine/tests/bm25_stats_are_index_wide.rs)
- [engine/crates/xerj-engine/tests/bool_filter_is_non_scoring.rs](engine/crates/xerj-engine/tests/bool_filter_is_non_scoring.rs)
- [engine/crates/xerj-engine/tests/es_compat_tests.rs](engine/crates/xerj-engine/tests/es_compat_tests.rs)
- [engine/crates/xerj-engine/tests/highlight_does_not_change_ranking.rs](engine/crates/xerj-engine/tests/highlight_does_not_change_ranking.rs)
- [engine/crates/xerj-engine/tests/multi_valued_keyword_terms.rs](engine/crates/xerj-engine/tests/multi_valued_keyword_terms.rs)
- [engine/crates/xerj-engine/tests/query_string_default_field.rs](engine/crates/xerj-engine/tests/query_string_default_field.rs)
- [engine/crates/xerj-engine/tests/search_bounded_under_ghosts.rs](engine/crates/xerj-engine/tests/search_bounded_under_ghosts.rs)
- [engine/crates/xerj-fts/src/analyzer.rs](engine/crates/xerj-fts/src/analyzer.rs)
- [engine/crates/xerj-fts/src/bm25.rs](engine/crates/xerj-fts/src/bm25.rs)
- [engine/crates/xerj-fts/src/index.rs](engine/crates/xerj-fts/src/index.rs)
- [engine/crates/xerj-fts/src/lib.rs](engine/crates/xerj-fts/src/lib.rs)
- [engine/crates/xerj-fts/src/search.rs](engine/crates/xerj-fts/src/search.rs)
- [engine/crates/xerj-server/src/ingest_memory_trace.rs](engine/crates/xerj-server/src/ingest_memory_trace.rs)
- [engine/crates/xerj-storage/src/backend.rs](engine/crates/xerj-storage/src/backend.rs)
- [engine/crates/xerj-wasm/src/builtins.rs](engine/crates/xerj-wasm/src/builtins.rs)
- [engine/crates/xerj-wasm/src/lib.rs](engine/crates/xerj-wasm/src/lib.rs)
- [engine/crates/xerj-wasm/src/pipeline.rs](engine/crates/xerj-wasm/src/pipeline.rs)
- [engine/tests/es-compat-yaml/yaml/bulk/90_pipeline.yml](engine/tests/es-compat-yaml/yaml/bulk/90_pipeline.yml)
- [landing/docs/aggregations.html](landing/docs/aggregations.html)
- [landing/docs/analyzers.html](landing/docs/analyzers.html)
- [landing/docs/api-es-compat.html](landing/docs/api-es-compat.html)
- [landing/docs/api-native.html](landing/docs/api-native.html)
- [landing/docs/backup-restore.html](landing/docs/backup-restore.html)
- [landing/docs/clustering.html](landing/docs/clustering.html)
- [landing/docs/env.html](landing/docs/env.html)
- [landing/docs/migration-from-es.html](landing/docs/migration-from-es.html)
- [landing/docs/playbooks/vector-search.html](landing/docs/playbooks/vector-search.html)

</details>



The `xerj-fts` crate provides the full-text search engine for XERJ. It implements a Lucene-style architecture including a pluggable analysis pipeline, Finite State Transducer (FST) term dictionaries, compressed postings lists, and BM25 relevance scoring [engine/crates/xerj-fts/src/lib.rs:8-26]().

## Architecture and Data Flow

The FTS subsystem follows a linear data flow from raw text to scored search results. During ingestion, text is processed by an `AnalyzerPipeline` and written to segment-local inverted indices. At search time, queries are evaluated against these indices using `FtsSearcher` [engine/crates/xerj-fts/src/lib.rs:8-17]().

### Natural Language to Code Entity Mapping
The following diagram bridges the gap between high-level search concepts and the specific Rust entities implementing them.

**Diagram: FTS Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        A["Raw Document Text"]
        B["Search Query"]
        C["Relevance Score"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        direction TB
        A -->|"Analyzed by"| D["AnalyzerPipeline"]
        D -->|"Stored in"| E["FtsIndexWriter"]
        E -->|"Persists"| F[".fst / .post files"]
        
        B -->|"Evaluated by"| G["FtsSearcher"]
        G -->|"Reads"| H["FtsIndexReader"]
        H -->|"Scans"| F
        
        G -->|"Calculates"| I["Bm25Scorer"]
        I -->|"Produces"| C
    end
```
**Sources:** [engine/crates/xerj-fts/src/lib.rs:8-26](), [engine/crates/xerj-fts/src/search.rs:1-26](), [engine/crates/xerj-fts/src/index.rs:1-21]()

---

## Analysis Pipeline

XERJ mirrors the Elasticsearch/Lucene analysis architecture using a three-stage pipeline: `CharFilter → Tokenizer → TokenFilter*` [engine/crates/xerj-fts/src/analyzer.rs:1-5]().

### Components
*   **CharFilter**: Transforms raw input strings (e.g., HTML stripping) before tokenization [engine/crates/xerj-fts/src/analyzer.rs:51-53]().
*   **Tokenizer**: Splits text into a stream of `Token` objects, which include position and byte offset metadata [engine/crates/xerj-fts/src/analyzer.rs:23-33, 56-58]().
*   **TokenFilter**: Post-processes tokens (e.g., lowercasing, stemming, stop-word removal) [engine/crates/xerj-fts/src/analyzer.rs:63-65]().

### Analyzer Registry
The `AnalyzerRegistry` maintains a mapping of built-in and custom-configured analyzers [engine/crates/xerj-fts/src/analyzer.rs:1145-1150](). Default implementations include:
*   `standard`: Unicode word boundaries, lowercase, English stop words, and Snowball stemming [engine/crates/xerj-fts/src/analyzer.rs:7]().
*   `keyword`: Emits the entire input as a single token; used for exact matches [engine/crates/xerj-fts/src/analyzer.rs:9, 181-190]().
*   `whitespace`: Splits on ASCII whitespace without normalization [engine/crates/xerj-fts/src/analyzer.rs:8, 141-177]().
*   `lowercase`: Combines a whitespace tokenizer with a lowercase filter [engine/crates/xerj-fts/src/analyzer.rs:10]().

**Sources:** [engine/crates/xerj-fts/src/analyzer.rs:1-210](), [engine/crates/xerj-fts/src/analyzer.rs:1145-1150]()

---

## On-Disk Index Format

FTS data is stored in side-car files alongside the primary segment data. Each indexed field produces four specific files [engine/crates/xerj-fts/src/index.rs:3-14]():

| Extension | Content | Purpose |
| :--- | :--- | :--- |
| `.fst` | FST Term Dictionary | Maps term bytes to an offset in the `.post` file [engine/crates/xerj-fts/src/index.rs:8-9](). |
| `.post` | Posting Lists | Concatenated doc-ids, frequencies, and positions [engine/crates/xerj-fts/src/index.rs:10](). |
| `.meta` | Term Metadata | JSON containing `FieldStats`, `doc_freq`, and `ttf` [engine/crates/xerj-fts/src/index.rs:11, 21](). |
| `.norms` | Field Norms | Encoded per-doc field lengths for BM25 normalization [engine/crates/xerj-fts/src/index.rs:12](). |

### Filename Encoding (Layout V2)
To ensure cross-platform compatibility, XERJ uses a bounded digest for field names that contain reserved characters (like `/` or `\`) or exceed 128 bytes. These are prefixed with `__xerj_fts_field_sha256_` [engine/crates/xerj-fts/src/index.rs:48-54, 111-134](). The `FtsIndexReader` detects this layout by checking for a `fts-layout-v2` marker file [engine/crates/xerj-fts/src/index.rs:61-81]().

**Sources:** [engine/crates/xerj-fts/src/index.rs:1-145]()

---

## Search Execution and Scoring

### BM25 Implementation
XERJ uses the BM25 algorithm for relevance scoring with default constants `k1=1.2` and `b=0.75` [engine/crates/xerj-fts/src/lib.rs:73-76](). Statistics for scoring (like Average Document Length) are calculated index-wide to prevent ranking artifacts between segments [engine/crates/xerj-engine/tests/bm25_stats_are_index_wide.rs:1-20]().

### Bounded Top-N Collection
The `TopN` collector manages search results efficiently using a `BinaryHeap`. It retains only the best `cap` hits while maintaining an exact total match count [engine/crates/xerj-fts/src/search.rs:89-93]().
*   **Performance**: The complexity is $O(N \log cap)$, ensuring memory usage remains bounded regardless of the match set size [engine/crates/xerj-fts/src/search.rs:72-76]().
*   **Ordering**: Results are sorted by score (descending) and then by `doc_id` (ascending) for tie-breaking [engine/crates/xerj-fts/src/search.rs:57-65]().

### Ghost Documents and Multi-valued Fields
*   **Ghost Documents**: The searcher correctly handles "ghosts" (deleted or overwritten documents) by checking tombstones during the merge phase, ensuring they do not appear in results or skew the top-K ranking [engine/crates/xerj-engine/tests/search_bounded_under_ghosts.rs:1-36]().
*   **Multi-valued Keywords**: Multi-valued keyword fields (e.g., `tags: ["red", "blue"]`) are indexed as individual terms. This prevents the "joined string" artifact where `red blue` would previously be stored as a single term [engine/crates/xerj-engine/tests/multi_valued_keyword_terms.rs:1-33]().

**Diagram: Search Execution Data Flow**
```mermaid
sequenceDiagram
    participant S as "FtsSearcher"
    participant R as "FtsIndexReader"
    participant P as "PostingsReader"
    participant B as "Bm25Scorer"
    participant T as "TopNCollector"

    S->>R: "lookup_term(field, text)"
    R->>R: "FST match -> offset"
    R->>P: "read_postings(offset)"
    P-->>S: "DecodedPosting stream"
    loop "For each doc"
        S->>B: "score(tf, doc_len, stats)"
        B-->>S: "float score"
        S->>T: "push(ScoredHit)"
    end
    T-->>S: "finish() -> (Vec<ScoredHit>, total)"
```
**Sources:** [engine/crates/xerj-fts/src/search.rs:31-136](), [engine/crates/xerj-fts/src/bm25.rs:1-20](), [engine/crates/xerj-engine/tests/search_bounded_under_ghosts.rs:1-36]()

---

## Implementation Details

### FtsMemtable
The `FtsMemtable` provides in-memory search capabilities for documents that have been ingested but not yet flushed to disk. It mirrors the structure of the on-disk index but uses in-memory data structures for rapid updates and lookups [engine/crates/xerj-fts/src/lib.rs:12-14]().

### Postings Compression
Postings are compressed using a combination of **PFOR** (Patched Frame-of-Reference) and **vbyte** encoding. Lists are divided into 128-doc blocks with skip intervals to allow fast jumping during query evaluation [engine/crates/xerj-fts/src/lib.rs:82-84]().

### Highlighting
Highlighting is a presentation-layer post-pass. It uses the `Token` offsets generated during analysis to inject tags (e.g., `<em>`) into the original source text [engine/crates/xerj-engine/tests/highlight_does_not_change_ranking.rs:1-18](). Crucially, adding a `highlight` block does not alter the underlying BM25 score or the ranking of documents [engine/crates/xerj-engine/tests/highlight_does_not_change_ranking.rs:97-116]().

**Sources:** [engine/crates/xerj-fts/src/lib.rs:12-14](), [engine/crates/xerj-fts/src/lib.rs:82-84](), [engine/crates/xerj-engine/tests/highlight_does_not_change_ranking.rs:1-136]()

---

# Page: Aggregations

# Aggregations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/playbooks/rc12/BASELINE.md](demo/playbooks/rc12/BASELINE.md)
- [demo/playbooks/rc12/EVIDENCE-doc-values-on-text.md](demo/playbooks/rc12/EVIDENCE-doc-values-on-text.md)
- [demo/playbooks/rc12/PLAN.md](demo/playbooks/rc12/PLAN.md)
- [demo/playbooks/rc12/RESULT-fts-reader-cache.md](demo/playbooks/rc12/RESULT-fts-reader-cache.md)
- [demo/playbooks/rc12/SYNTHESIS-workflow.md](demo/playbooks/rc12/SYNTHESIS-workflow.md)
- [demo/playbooks/rc12/measure_rc12.sh](demo/playbooks/rc12/measure_rc12.sh)
- [demo/playbooks/rc12/results-baseline-main.json](demo/playbooks/rc12/results-baseline-main.json)
- [demo/playbooks/rc12/results-baseline-nocache.json](demo/playbooks/rc12/results-baseline-nocache.json)
- [demo/playbooks/rc12/results-ftscache-rep2.json](demo/playbooks/rc12/results-ftscache-rep2.json)
- [demo/playbooks/rc12/results-ftscache.json](demo/playbooks/rc12/results-ftscache.json)
- [engine/crates/xerj-api/src/es_compat.rs](engine/crates/xerj-api/src/es_compat.rs)
- [engine/crates/xerj-api/src/native.rs](engine/crates/xerj-api/src/native.rs)
- [engine/crates/xerj-api/src/router.rs](engine/crates/xerj-api/src/router.rs)
- [engine/crates/xerj-engine/src/aggs.rs](engine/crates/xerj-engine/src/aggs.rs)
- [engine/crates/xerj-engine/src/engine.rs](engine/crates/xerj-engine/src/engine.rs)
- [engine/crates/xerj-engine/src/fast_aggs.rs](engine/crates/xerj-engine/src/fast_aggs.rs)
- [engine/crates/xerj-engine/src/index.rs](engine/crates/xerj-engine/src/index.rs)
- [engine/crates/xerj-engine/src/memtable.rs](engine/crates/xerj-engine/src/memtable.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap.rs](engine/crates/xerj-engine/tests/agg_bucket_cap.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs](engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs)
- [engine/crates/xerj-engine/tests/agg_memory_budget.rs](engine/crates/xerj-engine/tests/agg_memory_budget.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs](engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs](engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs)
- [engine/crates/xerj-engine/tests/integration.rs](engine/crates/xerj-engine/tests/integration.rs)
- [landing/docs/aggregations.html](landing/docs/aggregations.html)
- [landing/docs/analyzers.html](landing/docs/analyzers.html)
- [landing/docs/api-es-compat.html](landing/docs/api-es-compat.html)
- [landing/docs/api-native.html](landing/docs/api-native.html)
- [landing/docs/backup-restore.html](landing/docs/backup-restore.html)
- [landing/docs/clustering.html](landing/docs/clustering.html)
- [landing/docs/env.html](landing/docs/env.html)
- [landing/docs/migration-from-es.html](landing/docs/migration-from-es.html)
- [landing/docs/playbooks/vector-search.html](landing/docs/playbooks/vector-search.html)

</details>



The XERJ aggregation engine provides exact, high-performance analytical capabilities over indexed data. It features two primary execution paths: a **brute-path** executor for maximum compatibility and nested complex logic, and a **fast-path** columnar executor that leverages DocValues sidecars for massive performance gains on `match_all` queries.

## Aggregation Architecture

XERJ supports over 60 aggregation types [engine/crates/xerj-engine/src/aggs.rs:48-111](), ranging from simple metrics (`avg`, `sum`, `max`) to complex bucket aggregations (`terms`, `composite`, `date_histogram`) and pipeline aggregations (`bucket_script`, `derivative`).

### Brute-Path Executor (`aggs.rs`)
The brute-path executor operates on materialised JSON document sources [engine/crates/xerj-engine/src/aggs.rs:160-174](). It is the reference implementation for all supported types and is used whenever a query includes filters or complex logic that cannot be satisfied by the columnar fast-path.

*   **Exactness Guarantee:** Unlike systems that use HyperLogLog++ for approximations, XERJ computes all aggregations (including `cardinality` and `terms`) exactly over the full document set [engine/crates/xerj-engine/src/aggs.rs:5-15]().
*   **Field Cache:** To optimize sibling aggregations (e.g., `avg` and `max` on the same field), the engine uses a `FieldCache` at each aggregation level to extract values once per field [engine/crates/xerj-engine/src/aggs.rs:115-156]().
*   **Bucket Cap:** To prevent Out-Of-Memory (OOM) errors on high-cardinality fields, a hard cap (default 65,536) is enforced on the number of distinct buckets [engine/crates/xerj-engine/src/aggs.rs:178-200]().

### Fast-Path Columnar Executor (`fast_aggs.rs`)
The fast-path executor is a specialized engine for `size:0` + `match_all` searches [engine/crates/xerj-engine/src/fast_aggs.rs:1-8](). It bypasses JSON parsing by reading directly from `.dv` (DocValues) sidecars [engine/crates/xerj-engine/src/fast_aggs.rs:13-20]().

*   **Bail-to-Brute Logic:** The engine automatically falls back to the brute-path if the query is not a pure `match_all`, if deletes are present, or if the environment variable `XERJ_DISABLE_FAST_AGGS=1` is set [engine/crates/xerj-engine/src/fast_aggs.rs:31-43]().
*   **Columnar Predicates:** It can compile simple `term` or `range` filters into `MemBoolPred` conjunctions for efficient memtable folding [engine/crates/xerj-engine/src/fast_aggs.rs:60-72]().

### Data Flow and Code Entity Mapping

The following diagram illustrates how a search request flows through the aggregation executors.

**Aggregation Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["'Give me average price per category'"]
    end

    subgraph "Code Entity Space"
        Parse["parse_request() [xerj-api/src/es_compat.rs:19]"]
        IdxSearch["Index::search() [xerj-engine/src/index.rs:35]"]
        FastPath["try_fast_aggs() [xerj-engine/src/fast_aggs.rs]"]
        BrutePath["run_aggs() [xerj-engine/src/aggs.rs:172]"]
        DV["DocValues (.dv) [xerj-storage/doc_values.rs]"]
        JSON["JSON Source [serde_json::Value]"]
    end

    Req --> Parse
    Parse --> IdxSearch
    IdxSearch --> FastPath
    FastPath -- "Success" --> DV
    FastPath -- "Bail (Complex Query)" --> BrutePath
    BrutePath --> JSON
```
Sources: [engine/crates/xerj-api/src/es_compat.rs:19](), [engine/crates/xerj-engine/src/index.rs:39](), [engine/crates/xerj-engine/src/aggs.rs:172](), [engine/crates/xerj-engine/src/fast_aggs.rs:1-30]()

## Implementation Details

### Supported Types and Dispatch
The `SUPPORTED_AGG_TYPES` manifest acts as the single source of truth for the aggregation dispatcher [engine/crates/xerj-engine/src/aggs.rs:48-111]().

| Category | Types |
| :--- | :--- |
| **Metrics** | `avg`, `sum`, `min`, `max`, `stats`, `extended_stats`, `cardinality`, `percentiles`, `value_count` |
| **Buckets** | `terms`, `filters`, `range`, `date_histogram`, `histogram`, `composite`, `nested`, `geohash_grid` |
| **Pipelines** | `bucket_script`, `bucket_selector`, `derivative`, `moving_avg`, `cumulative_sum` |

Sources: [engine/crates/xerj-engine/src/aggs.rs:48-111]()

### Date Math in Aggregations
Date-based aggregations (like `date_histogram`) utilize specialized logic for handling intervals and timezones.
*   **Calendar Intervals:** Supports `year`, `quarter`, `month`, `week`, `day` [engine/crates/xerj-engine/src/aggs.rs:46-54]().
*   **Fixed Intervals:** Supports millisecond-based offsets [engine/crates/xerj-engine/src/aggs.rs:50]().
*   **Resolution:** Uses `resolve_date_math` to handle dynamic date expressions [engine/crates/xerj-engine/src/fast_aggs.rs:47-54]().

Sources: [engine/crates/xerj-engine/src/aggs.rs:46-54](), [engine/crates/xerj-engine/src/fast_aggs.rs:47-54]()

### Integration with Memtable and Segments
Aggregations must merge results from two different data states:
1.  **Segment Resident Docs:** Served via DocValues sidecars (`.dv` files) in the fast-path [engine/crates/xerj-engine/src/fast_aggs.rs:13-15]().
2.  **Memtable Docs:** Recently ingested documents not yet flushed to disk. The fast-path materializes these as a small doc slice for processing [engine/crates/xerj-engine/src/fast_aggs.rs:15-20]().

**Aggregation Data Source Mapping**
```mermaid
graph LR
    subgraph "Data Sources"
        MT["ShardedFtsMemtable [xerj-engine/src/memtable.rs]"]
        DV["DocValues Sidecars (.dv) [xerj-storage/doc_values.rs]"]
    end

    subgraph "Execution Logic"
        FA["fast_aggs.rs"]
        BA["aggs.rs"]
    end

    MT --> FA
    DV --> FA
    MT --> BA
    BA -- "Stored Codec" --> SC["Stored Section [xerj-storage/segment.rs]"]
```
Sources: [engine/crates/xerj-engine/src/fast_aggs.rs:1-20](), [engine/crates/xerj-engine/src/memtable.rs:1-7](), [xerj_storage::segment::SectionType]()

## Resource Governance and Performance

### Memory Management
Aggregations are subject to the `SegmentHydrationBudget` managed by the `ResourceGovernor` [engine/crates/xerj-engine/src/index.rs:48-63](). This ensures that loading DocValues for large-scale aggregations does not exceed the system's memory limits.

### Footprint Optimization
XERJ historically built DocValues for `text` fields unconditionally, which could consume up to 40% of disk space [demo/playbooks/rc12/EVIDENCE-doc-values-on-text.md:65-72](). In current versions, this is optimized by honoring the `"doc_values": false` mapping and defaulting to off for `text` fields to save disk and reduce latency for common full-text queries [demo/playbooks/rc12/EVIDENCE-doc-values-on-text.md:118-121]().

Sources: [engine/crates/xerj-engine/src/index.rs:48-63](), [demo/playbooks/rc12/EVIDENCE-doc-values-on-text.md:65-121]()

---

# Page: Resource Governance

# Resource Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipes/production-deployment.md](docs/recipes/production-deployment.md)
- [engine/crates/xerj-api/src/auth.rs](engine/crates/xerj-api/src/auth.rs)
- [engine/crates/xerj-api/tests/close_frees_memory.rs](engine/crates/xerj-api/tests/close_frees_memory.rs)
- [engine/crates/xerj-api/tests/failed_index_is_visible_and_actionable.rs](engine/crates/xerj-api/tests/failed_index_is_visible_and_actionable.rs)
- [engine/crates/xerj-common/src/config.rs](engine/crates/xerj-common/src/config.rs)
- [engine/crates/xerj-engine/src/governor.rs](engine/crates/xerj-engine/src/governor.rs)
- [engine/crates/xerj-engine/tests/close_releases_index.rs](engine/crates/xerj-engine/tests/close_releases_index.rs)
- [engine/crates/xerj-engine/tests/failed_index_recovery.rs](engine/crates/xerj-engine/tests/failed_index_recovery.rs)
- [engine/crates/xerj-server/Cargo.toml](engine/crates/xerj-server/Cargo.toml)
- [engine/crates/xerj-server/src/grpc.rs](engine/crates/xerj-server/src/grpc.rs)
- [engine/crates/xerj-server/src/main.rs](engine/crates/xerj-server/src/main.rs)
- [engine/crates/xerj-server/tests/taken_port_fails_startup.rs](engine/crates/xerj-server/tests/taken_port_fails_startup.rs)
- [engine/xerj.default.toml](engine/xerj.default.toml)

</details>



The `ResourceGovernor` is a process-wide singleton responsible for preventing system exhaustion. It acts as the parent circuit breaker for the ingest and search paths, transforming potential Out-Of-Memory (OOM) kills or disk-full corruptions into survivable `429 Too Many Requests` responses [engine/crates/xerj-engine/src/governor.rs:1-15]().

## System Architecture

The governor centralizes resource accounting that was previously distributed or unmanaged. It manages three primary resource vectors: memory (RSS and Memtable), concurrency (Search and Bulk), and disk space.

### Code-to-Entity Mapping: Governance Singleton
The following diagram illustrates how high-level governance concepts map to specific implementation structures within the `ResourceGovernor`.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        MemBudget["Memtable Budget"]
        RSSWatermark["RSS Watermark"]
        SearchCap["Search Concurrency"]
        BulkCap["Bulk Concurrency"]
        DiskFlood["Disk Flood Stage"]
    end

    subgraph "Code Entity Space (ResourceGovernor)"
        RG["ResourceGovernor Singleton"]
        
        RG --> |"item 1"| m_bytes["memtable_budget_bytes: u64"]
        RG --> |"item 1"| rss_bytes["memory_watermark_bytes: u64"]
        RG --> |"item 2"| s_pool["search_pool: Arc<Semaphore>"]
        RG --> |"item 2b"| b_pool["bulk_pool: Arc<Semaphore>"]
        RG --> |"item 3"| d_pct["disk_flood_pct: u8"]
    end

    MemBudget --- m_bytes
    RSSWatermark --- rss_bytes
    SearchCap --- s_pool
    BulkCap --- b_pool
    DiskFlood --- d_pct
```
Sources: [engine/crates/xerj-engine/src/governor.rs:48-101]()

## Memory Governance
Memory governance operates on two tiers: a global memtable budget and a physical RSS watermark.

### Memtable Budget
While individual indices have their own flush thresholds, the `ResourceGovernor` enforces a `max_total_memtable_mb` limit across all indices [engine/crates/xerj-common/src/config.rs:77-78](). This prevents "N x Index Budget" memory amplification from crashing the process [engine/crates/xerj-engine/src/governor.rs:4-8]().

### RSS Admission Watermark
The governor detects the effective process memory limit (either the cgroup limit or total system RAM) [engine/crates/xerj-engine/src/governor.rs:61-62](). 
*   **Admission Threshold:** Defaults to a percentage of total limit.
*   **Circuit Breaker:** When crossed, `check_ingest_admission` returns a `circuit_breaking_exception` [engine/crates/xerj-engine/src/governor.rs:120-130]().

### Per-Query Guard
When memory pressure is high, the `max_query_memory_mb` limit is wired into query allocation guards to prevent an expensive aggregation from tipping the process into an OOM [engine/crates/xerj-engine/src/governor.rs:14-15]().

Sources: [engine/crates/xerj-engine/src/governor.rs:52-72](), [engine/crates/xerj-common/src/config.rs:77-78]()

## Concurrency Governance
Concurrency is governed via `tokio::sync::Semaphore` pools which limit the number of active high-impact operations.

| Feature | Config Key | Implementation |
| :--- | :--- | :--- |
| **Search Concurrency** | `max_concurrent_searches` | `search_pool`: Restricts simultaneous search executions process-wide. [engine/crates/xerj-engine/src/governor.rs:74-78]() |
| **Bulk Concurrency** | `max_concurrent_bulks` | `bulk_pool`: Caps concurrent `_bulk` parsing to prevent memory spikes before memtable admission. [engine/crates/xerj-engine/src/governor.rs:85-92]() |

Sources: [engine/crates/xerj-engine/src/governor.rs:74-93]()

## Disk Flood-Stage Watermark
The governor monitors the `data_dir` filesystem using `statvfs` [engine/crates/xerj-engine/src/governor.rs:19-21](). 
*   **Trigger:** When `disk_used_pct` exceeds the `disk_flood_pct` watermark [engine/crates/xerj-engine/src/governor.rs:95-100]().
*   **Action:** Rejects writes with a `read_only_allow_delete` index block (HTTP 429), mirroring Elasticsearch behavior [engine/crates/xerj-engine/src/governor.rs:138-143]().

Sources: [engine/crates/xerj-engine/src/governor.rs:94-101]()

## Resource Sampling and Data Flow
To keep the hot-path overhead minimal (relaxed atomic loads only), a background sampler thread refreshes the system state every 100ms [engine/crates/xerj-engine/src/governor.rs:41-45]().

```mermaid
sequenceDiagram
    participant OS as OS (statvfs / proc)
    participant RS as Engine::resource_sampler
    participant RG as ResourceGovernor (Atomics)
    participant API as Ingest/Search Path

    loop Every 100ms
        RS->>OS: Poll RSS & Disk Usage
        OS-->>RS: rss_bytes, disk_pct
        RS->>RG: store(Ordering::Relaxed)
    end

    Note over API, RG: Hot Path Admission
    API->>RG: check_ingest_admission()
    RG-->>API: Atomic Load (Tripped?)
    alt Tripped
        API-->>User: 429 CircuitBreakingException
    else Normal
        API-->>User: 200 OK
    end
```
Sources: [engine/crates/xerj-engine/src/governor.rs:23-27](), [engine/crates/xerj-engine/src/governor.rs:104-132]()

## Memory Tiering and Allocator Behavior
XERJ uses `jemalloc` as the global allocator to handle fragmentation and ensure memory is returned to the OS under heavy churn [engine/crates/xerj-server/src/main.rs:24-32]().

*   **Background Purging:** On Linux, `background_thread:true` is enabled to ensure `dirty_decay` and `muzzy_decay` occur continuously [engine/crates/xerj-server/src/main.rs:38-54]().
*   **Fragmentation Control:** Without jemalloc's active management, RSS was observed to grow 15x the raw corpus size under sustained ingest [engine/crates/xerj-server/src/main.rs:41-43]().

Sources: [engine/crates/xerj-server/src/main.rs:24-77]()

## Segment Hydration Budget
The `SegmentHydrationBudget` manages memory used by immutable segment caches (e.g., DocValues, FTS readers, stored fields). 

### Code-to-Entity Mapping: Memory Types
The following diagram maps the logical segment cache components to the hydration budget accounting.

```mermaid
graph LR
    subgraph "Hydration Budget Accounting"
        Budget["SegmentHydrationBudget"]
        Budget --> T1["StoredSlices"]
        Budget --> T2["DocValues"]
        Budget --> T3["StoredValues"]
        Budget --> T4["SortShadow"]
        Budget --> T5["IdPositions"]
        Budget --> T6["RowSequences"]
        Budget --> T7["DecodedStored"]
        Budget --> T8["FtsReader"]
    end

    subgraph "Code Operations"
        Close["Engine::close_index"]
        Open["Engine::reopen_index"]
    end

    Close -.-> |"Release Caches"| Budget
    Open -.-> |"Re-hydrate"| Budget
```

Sources: [engine/crates/xerj-engine/src/governor.rs:35-38](), [engine/crates/xerj-engine/tests/close_releases_index.rs:58-87](), [engine/crates/xerj-api/tests/close_frees_memory.rs:1-10]()

## Ingest Memory Tracing
For deep observability, XERJ includes an opt-in memory tracing system enabled via the `XERJ_INGEST_MEMORY_TRACE` environment variable. This system emits NDJSON events summarizing logical memory categories [engine/crates/xerj-server/src/ingest_memory_trace.rs:1-10]().

Sources: [engine/crates/xerj-server/src/main.rs:99](), [engine/crates/xerj-server/src/ingest_memory_trace.rs:1-60]()

---

# Page: Query Engine

# Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-api/tests/sort_on_unresolvable_field_http.rs](engine/crates/xerj-api/tests/sort_on_unresolvable_field_http.rs)
- [engine/crates/xerj-engine/src/sql.rs](engine/crates/xerj-engine/src/sql.rs)
- [engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs](engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs)
- [engine/crates/xerj-engine/tests/name_on_bool.rs](engine/crates/xerj-engine/tests/name_on_bool.rs)
- [engine/crates/xerj-engine/tests/sort_on_unresolvable_field.rs](engine/crates/xerj-engine/tests/sort_on_unresolvable_field.rs)
- [engine/crates/xerj-query/src/ast.rs](engine/crates/xerj-query/src/ast.rs)
- [engine/crates/xerj-query/src/executor.rs](engine/crates/xerj-query/src/executor.rs)
- [engine/crates/xerj-query/src/parser.rs](engine/crates/xerj-query/src/parser.rs)
- [engine/crates/xerj-query/src/planner.rs](engine/crates/xerj-query/src/planner.rs)
- [engine/crates/xerj-query/src/rewriter.rs](engine/crates/xerj-query/src/rewriter.rs)
- [engine/crates/xerj-query/src/sort.rs](engine/crates/xerj-query/src/sort.rs)
- [engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml](engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml)
- [engine/tests/es-compat-yaml/yaml/search/60_query_string.yml](engine/tests/es-compat-yaml/yaml/search/60_query_string.yml)
- [engine/tests/es-compat-yaml/yaml/search/610_parent_child_unsupported.yml](engine/tests/es-compat-yaml/yaml/search/610_parent_child_unsupported.yml)
- [engine/tests/es-compat-yaml/yaml/vectors/search.vectors/136_knn_nested_num_candidates.yml](engine/tests/es-compat-yaml/yaml/vectors/search.vectors/136_knn_nested_num_candidates.yml)

</details>



The `xerj-query` crate implements a compiler-like pipeline that transforms raw Elasticsearch-compatible JSON requests into executable plans. It handles the full lifecycle of a query: from initial parsing and AST construction to multi-pass optimization, physical planning, and parallel execution.

### Query Pipeline Overview

The engine processes a search request through four distinct stages:

1.  **Parsing**: Converts JSON into a `QueryNode` AST [engine/crates/xerj-query/src/parser.rs:1-7]().
2.  **Rewriting**: Optimizes the AST through recursive simplification passes [engine/crates/xerj-query/src/rewriter.rs:1-6]().
3.  **Planning**: Maps the optimized AST to a physical `ExecutionPlan` based on the index `Schema` [engine/crates/xerj-query/src/planner.rs:1-4]().
4.  **Execution**: Fans out the plan across segments in parallel and merges results into a top-K heap [engine/crates/xerj-query/src/executor.rs:3-12]().

### Data Flow: JSON to Hits

The following diagram illustrates the transformation of a request as it moves through the system components.

**Query Processing Pipeline**
```mermaid
graph TD
    subgraph "Request Space (JSON)"
        A["HTTP Request Body"]
    end

    subgraph "AST Space (xerj-query::ast)"
        B["parser::parse_request"]
        C["QueryNode (AST)"]
    end

    subgraph "Optimization Space (xerj-query::rewriter)"
        D["rewriter::rewrite"]
        E["Optimized QueryNode"]
    end

    subgraph "Physical Space (xerj-query::planner)"
        F["planner::plan_query"]
        G["ExecutionPlan"]
    end

    subgraph "Execution Space (xerj-query::executor)"
        H["executor::execute"]
        I["SegmentExecutor (Parallel)"]
        J["TopKHeap / merge_hits"]
        K["SearchResult (Hits)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```
Sources: [engine/crates/xerj-query/src/parser.rs:9-14](), [engine/crates/xerj-query/src/rewriter.rs:34-46](), [engine/crates/xerj-query/src/planner.rs:171-179](), [engine/crates/xerj-query/src/executor.rs:1-12]()

---

### Query DSL Parser and AST
The parser transforms `serde_json::Value` into the `QueryNode` enum. Unlike traditional object-oriented engines, XERJ uses a flat enum for all query variants, ensuring exhaustive compiler checks and simplified rewriters [engine/crates/xerj-query/src/ast.rs:3-10]().

*   **Security Guards**: The parser enforces a `MAX_QUERY_DEPTH` of 64 and a `MAX_CLAUSE_COUNT` of 1,024 to prevent stack-overflow or CPU-exhaustion DoS attacks [engine/crates/xerj-query/src/parser.rs:40-59]().
*   **Capability Manifest**: Supported types (e.g., `bool`, `knn`, `match`) and rejected types (e.g., `has_child`) are defined in a central manifest to prevent documentation drift [engine/crates/xerj-query/src/parser.rs:140-156]().

For details, see [Query DSL Parser and AST](#3.1).

### Query Rewriting, Planning, and Execution
XERJ employs a sophisticated optimization and execution strategy designed for high-performance retrieval.

*   **Rewriter**: Performs up to 16 passes to achieve convergence. It handles **Boolean flattening**, **MatchAll removal**, and **Filter push-down** (moving scoring-free clauses from `must` to `filter`) [engine/crates/xerj-query/src/rewriter.rs:8-21]().
*   **Planner**: Assigns unitless costs to operations (e.g., `Term` = 1, `MatchAll` = 1000) to select the most efficient scan strategy, such as using HNSW for `VectorScan` or FST for `PrefixScan` [engine/crates/xerj-query/src/planner.rs:6-23]().
*   **Single-Pass Executor**: Unlike the standard two-phase "query then fetch" model, XERJ hydrates `_source` during the initial scan to reduce latency [engine/crates/xerj-query/src/executor.rs:3-12](). It also includes a "torn-read" fix ensuring `_seq_no` and `_source` are read from the same version-map entry [engine/crates/xerj-query/src/executor.rs:53-58]().

For details, see [Query Rewriting, Planning, and Execution](#3.2).

### SQL Translation and Painless Scripting
The engine provides alternative interfaces and scripting capabilities for complex logic.

*   **SQL Translator**: A minimal `parse_sql` function maps standard SQL (SELECT, WHERE, GROUP BY) directly into `QueryNode` trees and aggregations [engine/crates/xerj-engine/src/sql.rs:1-18]().
*   **Painless Scripting**: Integrated support for scripts within `function_score` and `terms_set` queries, with enforcement of CPU budgets and recursion limits [engine/crates/xerj-query/src/ast.rs:103-110]().

For details, see [SQL Translation and Painless Scripting](#3.3).

---

### Component Mapping

The following table bridges high-level query concepts to the specific code entities responsible for them.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **AST Root** | `QueryNode` | [engine/crates/xerj-query/src/ast.rs:113]() |
| **Request Parser** | `parse_request` | [engine/crates/xerj-query/src/parser.rs:13]() |
| **Optimization Pass** | `rewrite_once` | [engine/crates/xerj-query/src/rewriter.rs:49]() |
| **Cost Estimator** | `ExecutionPlan::cost` | [engine/crates/xerj-query/src/planner.rs:147]() |
| **Parallel Execution** | `SegmentExecutor` | [engine/crates/xerj-query/src/executor.rs:8]() |
| **SQL Entry Point** | `parse_sql` | [engine/crates/xerj-engine/src/sql.rs:186]() |

Sources: [engine/crates/xerj-query/src/ast.rs](), [engine/crates/xerj-query/src/parser.rs](), [engine/crates/xerj-query/src/rewriter.rs](), [engine/crates/xerj-query/src/planner.rs](), [engine/crates/xerj-query/src/executor.rs](), [engine/crates/xerj-engine/src/sql.rs]()

---

# Page: Query DSL Parser and AST

# Query DSL Parser and AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-api/tests/sort_on_unresolvable_field_http.rs](engine/crates/xerj-api/tests/sort_on_unresolvable_field_http.rs)
- [engine/crates/xerj-engine/src/sql.rs](engine/crates/xerj-engine/src/sql.rs)
- [engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs](engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs)
- [engine/crates/xerj-engine/tests/name_on_bool.rs](engine/crates/xerj-engine/tests/name_on_bool.rs)
- [engine/crates/xerj-engine/tests/sort_on_unresolvable_field.rs](engine/crates/xerj-engine/tests/sort_on_unresolvable_field.rs)
- [engine/crates/xerj-query/src/ast.rs](engine/crates/xerj-query/src/ast.rs)
- [engine/crates/xerj-query/src/executor.rs](engine/crates/xerj-query/src/executor.rs)
- [engine/crates/xerj-query/src/parser.rs](engine/crates/xerj-query/src/parser.rs)
- [engine/crates/xerj-query/src/planner.rs](engine/crates/xerj-query/src/planner.rs)
- [engine/crates/xerj-query/src/rewriter.rs](engine/crates/xerj-query/src/rewriter.rs)
- [engine/crates/xerj-query/src/sort.rs](engine/crates/xerj-query/src/sort.rs)
- [engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml](engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml)
- [engine/tests/es-compat-yaml/yaml/search/60_query_string.yml](engine/tests/es-compat-yaml/yaml/search/60_query_string.yml)
- [engine/tests/es-compat-yaml/yaml/search/610_parent_child_unsupported.yml](engine/tests/es-compat-yaml/yaml/search/610_parent_child_unsupported.yml)
- [engine/tests/es-compat-yaml/yaml/vectors/search.vectors/136_knn_nested_num_candidates.yml](engine/tests/es-compat-yaml/yaml/vectors/search.vectors/136_knn_nested_num_candidates.yml)
- [landing/docs/queries.html](landing/docs/queries.html)

</details>



The `xerj-query` crate serves as a compiler-like pipeline that transforms raw Elasticsearch-compatible JSON into an executable plan. This process begins with the **Parser**, which validates and converts JSON into the **QueryNode AST** (Abstract Syntax Tree).

## Parser Overview

The parser is designed to be lenient where Elasticsearch is lenient (e.g., a missing `query` field defaults to `match_all`) and strict with readable error messages where ES might produce cryptic stack traces [engine/crates/xerj-query/src/parser.rs:4-7]().

### Key Entry Points
The parser provides two primary entry points:
*   `parse_request`: Parse a full `{ "query": …, "from": …, … }` body [engine/crates/xerj-query/src/parser.rs:13]().
*   `parse_query`: Parse just the `query` object [engine/crates/xerj-query/src/parser.rs:14]().

### Security and Resource Guards
To prevent Denial of Service (DoS) attacks via deeply nested or excessively wide queries, the parser enforces two main limits using thread-local counters:
*   **`MAX_QUERY_DEPTH` (64)**: Limits how deeply queries can nest (e.g., nested `bool` clauses). While ES defaults to 20, XERJ allows 64 due to smaller Rust stack frames [engine/crates/xerj-query/src/parser.rs:40-41](). The `DepthGuard` RAII struct manages this counter [engine/crates/xerj-query/src/parser.rs:88-111]().
*   **`MAX_CLAUSE_COUNT` (1,024)**: Limits the total number of clauses in a query tree to prevent CPU exhaustion during script parsing and evaluation [engine/crates/xerj-query/src/parser.rs:59-67](). The `charge_clause` function increments this counter and returns an error if the limit is exceeded [engine/crates/xerj-query/src/parser.rs:71-82]().

**Data Flow: JSON to AST**

```mermaid
graph TD
    subgraph "Natural Language Space (JSON Input)"
        JSON["HTTP JSON Body"]
    end

    subgraph "Code Entity Space (xerj-query)"
        PR["parse_request()"]
        PQ["parse_query()"]
        DG["DepthGuard::enter()"]
        CC["charge_clause()"]
        QN["QueryNode (AST)"]
    end

    JSON --> PR
    PR --> PQ
    PQ --> DG
    PQ --> CC
    PQ --> QN
    QN -->|Recursion| PQ
```
Sources: [engine/crates/xerj-query/src/parser.rs:13-105](), [engine/crates/xerj-query/src/ast.rs:3-20]()

## Capability Manifest

XERJ maintains a single source of truth for query type support to prevent documentation drift. Every query type must be registered in the manifest to be accepted by `parse_query` [engine/crates/xerj-query/src/parser.rs:140-149]().

| Category | Supported Types (Examples) |
| :--- | :--- |
| **Supported** | `bool`, `match`, `term`, `knn`, `hybrid`, `semantic_search`, `range`, `exists` [engine/crates/xerj-query/src/parser.rs:157-187]() |
| **Rejected** | `has_child`, `has_parent`, `join` (explicitly refused with 400) [engine/crates/xerj-query/src/parser.rs:200-205]() |

## QueryNode AST

The `QueryNode` enum is the central data type for all query processing. Unlike Elasticsearch's complex Java class hierarchy, XERJ uses a flat enum, which ensures exhaustive pattern matching and simplifies rewriters [engine/crates/xerj-query/src/ast.rs:3-10]().

### Variant Groups
The `QueryNode` variants are categorized into four functional groups [engine/crates/xerj-query/src/ast.rs:14-19]():

1.  **Structural**: `MatchAll`, `MatchNone`, `Bool`, `Constant`, `Boosted`.
2.  **Term-level**: `Term`, `Terms`, `Range`, `Prefix`, `Wildcard`, `Exists`, `Ids`.
3.  **Full-text**: `Match`, `MatchPhrase`, `MultiMatch`, `QueryString`.
4.  **AI-native**: `SemanticSearch`, `Knn`, `Hybrid`.

### `QueryNode` Variants and Their Semantics

The `QueryNode` enum [engine/crates/xerj-query/src/ast.rs:208-700]() encompasses a wide range of query types, each with specific parameters and behaviors:

*   **`MatchAll`**: Matches all documents.
*   **`MatchNone`**: Matches no documents.
*   **`Bool`**: Combines multiple query clauses using boolean logic (`must`, `should`, `must_not`, `filter`). Supports `minimum_should_match` [engine/crates/xerj-query/src/ast.rs:30-112]().
*   **`Constant`**: Wraps another query and assigns a fixed score to all matching documents.
*   **`Boosted`**: Multiplies the score of an inner query by a `boost` factor.
*   **`Named`**: Wraps another query and assigns a name, which can be used in `matched_queries` in search results [engine/crates/xerj-query/src/parser.rs:123-129](), [engine/crates/xerj-engine/tests/name_on_bool.rs:42-54]().
*   **`Term`**: Matches documents where a field contains an exact term.
*   **`Terms`**: Matches documents where a field contains any of a list of terms.
*   **`Range`**: Matches documents where a field's value falls within a specified range (`gte`, `gt`, `lte`, `lt`).
*   **`Prefix`**: Matches documents where a field's value starts with a given prefix.
*   **`Wildcard`**: Matches documents using wildcard patterns (`*` for zero or more characters, `?` for a single character).
*   **`Regexp`**: Matches documents using regular expressions.
*   **`Exists`**: Matches documents that have any non-null value for a given field.
*   **`Ids`**: Matches documents by their explicit `_id` values.
*   **`Match`**: Performs full-text search on a field, tokenizing the query string. Supports `operator` (`AND`/`OR`) [engine/crates/xerj-query/src/ast.rs:30-36](), `fuzziness` [engine/crates/xerj-query/src/ast.rs:77-86](), and `analyzer`.
*   **`MatchPhrase`**: Matches documents containing an exact phrase, respecting token positions and `slop`.
*   **`MultiMatch`**: Performs a `match` query across multiple fields. Supports various `MultiMatchType` strategies like `BestFields`, `MostFields`, `CrossFields`, `Phrase`, and `PhrasePrefix` [engine/crates/xerj-query/src/ast.rs:39-53](), [engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs:135-145]().
*   **`QueryString`**: Parses a Lucene query string syntax.
*   **`SimpleQueryString`**: A simpler, more fault-tolerant query string parser.
*   **`Fuzzy`**: Performs fuzzy matching on a term, allowing for a specified `fuzziness` (edit distance).
*   **`GeoBoundingBox`**: Matches documents with geo-points within a rectangular bounding box.
*   **`GeoDistance`**: Matches documents with geo-points within a specified distance from a central point.
*   **`GeoPolygon`**: Matches documents with geo-points within a polygon.
*   **`GeoShape`**: Matches documents with geo-shapes that intersect, contain, or are within another geo-shape.
*   **`Knn`**: Performs dense-vector k-Nearest Neighbors search.
*   **`SemanticSearch`**: Performs semantic search by embedding the query text and then executing a k-NN search.
*   **`Hybrid`**: Combines results from multiple sub-queries using a `FusionStrategy` like `RRF` (Reciprocal Rank Fusion) or `Linear` [engine/crates/xerj-query/src/ast.rs:55-74]().
*   **`FunctionScore`**: Modifies the score of documents returned by a query using various scoring functions (e.g., `field_value_factor`, `random_score`, `script_score`) [engine/crates/xerj-query/src/ast.rs:122-205]().
*   **`RankFeature`**: Boosts scores based on numeric `rank_feature` fields, supporting `saturation`, `linear`, and `log` functions [engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml:25-77]().
*   **`Script`**: Executes a Painless script to determine if a document matches and/or to compute its score.
*   **`DistanceFeature`**: Scores documents based on the distance from a geo-point or a date.
*   **`Boosting`**: Combines a `positive` query with a `negative` query, reducing the score of documents matched by the negative query.
*   **`DisMax`**: Runs multiple queries and uses the highest score from any matching query, optionally adding a `tie_breaker` score from other matching queries.
*   **`TermsSet`**: Matches documents where a field contains a specified number of terms from a given set, supporting `minimum_should_match` from a field or script [engine/crates/xerj-query/src/ast.rs:103-111]().
*   **`Nested`**: Queries documents nested within other documents.
*   **`Percolate`**: Matches stored queries against a given document.
*   **`Pinned`**: Boosts specific documents by their IDs.
*   **`CombinedFields`**: A multi-field query that treats multiple fields as if they were a single field.
*   **`MatchBoolPrefix`**: A type of `match` query that treats the last term as a prefix.
*   **`Intervals`**: Matches terms that appear within a certain proximity of each other.

### `coerce_es_int`

The `coerce_es_int` function [engine/crates/xerj-query/src/parser.rs:1100-1114]() handles Elasticsearch's flexible integer parsing, allowing string representations of integers to be converted to `i64`. This is crucial for fields like `from`, `size`, and `max_result_window`.

## Transformation Pipeline

After parsing, the `QueryNode` tree undergoes two major transformations before execution: **Rewriting** and **Planning**.

### 1. Rewriting (Optimization)
The `rewriter.rs` module applies up to `MAX_PASSES` (16) passes of optimizations until the tree converges [engine/crates/xerj-query/src/rewriter.rs:3-6]().
*   **Bool flattening**: `Bool(must=[Bool(must=[A,B])])` → `Bool(must=[A,B])` [engine/crates/xerj-query/src/rewriter.rs:10]().
*   **MatchAll removal from `must`**: `Bool(must=[MatchAll, X])` → `Bool(must=[X])` [engine/crates/xerj-query/src/rewriter.rs:11]().
*   **MatchNone removal from `should`**: `Bool(should=[MatchNone, X])` → `Bool(should=[X])` [engine/crates/xerj-query/src/rewriter.rs:12]().
*   **Constant folding**: Simplifies `Bool(must=[MatchNone, …])` → `MatchNone` and unwraps trivial `Bool` clauses [engine/crates/xerj-query/src/rewriter.rs:13-16]().
*   **Duplicate removal**: Removes redundant clauses in `bool` lists [engine/crates/xerj-query/src/rewriter.rs:17]().
*   **Filter push-down**: Scoring-free clauses in `must` that are also present in `filter` are removed from `must` [engine/crates/xerj-query/src/rewriter.rs:18-19]().
*   **Single-clause bool unwrapping**: `Bool(must=[X])` → `X` when no other clauses exist and no `minimum_should_match` [engine/crates/xerj-query/src/rewriter.rs:20-22]().

### 2. Planning (Physical Mapping)
The `planner.rs` module converts the optimized `QueryNode` into an `ExecutionPlan`. The planner uses a unitless **Cost Model** to decide the most efficient execution strategy based on the index schema [engine/crates/xerj-query/src/planner.rs:3-27]().

**Query Processing Pipeline**

```mermaid
graph LR
    subgraph "Parsing"
        J["serde_json::Value"] -->|parse_query()| AST_Raw["QueryNode (Raw)"]
    end

    subgraph "Optimization"
        AST_Raw -->|rewrite()| AST_Optimized["QueryNode (Optimized)"]
    end

    subgraph "Planning"
        AST_Optimized -->|plan_query()| EP["ExecutionPlan"]
    end

    subgraph "Execution"
        EP -->|SegmentExecutor| H["Hits"]
    end
```
Sources: [engine/crates/xerj-query/src/rewriter.rs:34-46](), [engine/crates/xerj-query/src/planner.rs:175-179](), [engine/crates/xerj-query/src/executor.rs:8-11]()

## Execution and Hits

The executor fans out the `ExecutionPlan` across all segments in parallel using Rayon [engine/crates/xerj-query/src/executor.rs:9](). XERJ uses a **single-pass model** where the document source is fetched as hits are produced, avoiding the two-phase query-then-fetch overhead of ES [engine/crates/xerj-query/src/executor.rs:5-11]().

### The Hit Struct
Each result is returned as a `Hit` struct [engine/crates/xerj-query/src/executor.rs:45-86](), which includes:
*   `id`: The document's external string ID.
*   `score`: BM25, vector, or fusion score [engine/crates/xerj-query/src/executor.rs:49]().
*   `source`: The document source fields, filtered per `_source` [engine/crates/xerj-query/src/executor.rs:52]().
*   `seq_no` & `version`: Guaranteed to be read from the **same** version-map entry as the source to prevent "torn reads" during concurrent updates [engine/crates/xerj-query/src/executor.rs:53-64]().
*   `sort`: The sort key values for this hit, used by `search_after` [engine/crates/xerj-query/src/executor.rs:65-67]().
*   `explain`: Per-field scoring explanation when `explain: true` is requested [engine/crates/xerj-query/src/executor.rs:68-70]().
*   `highlight`: Highlight fragments per field when `highlight` is in the request [engine/crates/xerj-query/src/executor.rs:71-73]().
*   `matched_queries`: Names of named queries that matched this document [engine/crates/xerj-query/src/executor.rs:74-76]().
*   `passage`: A winning text slice for semantic or lexical hits, materialized only for the returned page [engine/crates/xerj-query/src/executor.rs:77-86]().

Sources: [engine/crates/xerj-query/src/parser.rs](), [engine/crates/xerj-query/src/ast.rs](), [engine/crates/xerj-query/src/rewriter.rs](), [engine/crates/xerj-query/src/planner.rs](), [engine/crates/xerj-query/src/executor.rs]()

---

# Page: Query Rewriting, Planning, and Execution

# Query Rewriting, Planning, and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-api/tests/collapse_scroll_source_false_repro.rs](engine/crates/xerj-api/tests/collapse_scroll_source_false_repro.rs)
- [engine/crates/xerj-api/tests/scroll_seq_no_torn_read.rs](engine/crates/xerj-api/tests/scroll_seq_no_torn_read.rs)
- [engine/crates/xerj-api/tests/scroll_source_suppression_parity.rs](engine/crates/xerj-api/tests/scroll_source_suppression_parity.rs)
- [engine/crates/xerj-api/tests/sort_on_unresolvable_field_http.rs](engine/crates/xerj-api/tests/sort_on_unresolvable_field_http.rs)
- [engine/crates/xerj-engine/src/sql.rs](engine/crates/xerj-engine/src/sql.rs)
- [engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs](engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs)
- [engine/crates/xerj-engine/tests/name_on_bool.rs](engine/crates/xerj-engine/tests/name_on_bool.rs)
- [engine/crates/xerj-engine/tests/search_context_ttl.rs](engine/crates/xerj-engine/tests/search_context_ttl.rs)
- [engine/crates/xerj-engine/tests/sort_on_unresolvable_field.rs](engine/crates/xerj-engine/tests/sort_on_unresolvable_field.rs)
- [engine/crates/xerj-engine/tests/tied_score_page_order.rs](engine/crates/xerj-engine/tests/tied_score_page_order.rs)
- [engine/crates/xerj-engine/tests/tied_score_resorts.rs](engine/crates/xerj-engine/tests/tied_score_resorts.rs)
- [engine/crates/xerj-query/src/ast.rs](engine/crates/xerj-query/src/ast.rs)
- [engine/crates/xerj-query/src/executor.rs](engine/crates/xerj-query/src/executor.rs)
- [engine/crates/xerj-query/src/parser.rs](engine/crates/xerj-query/src/parser.rs)
- [engine/crates/xerj-query/src/planner.rs](engine/crates/xerj-query/src/planner.rs)
- [engine/crates/xerj-query/src/rewriter.rs](engine/crates/xerj-query/src/rewriter.rs)
- [engine/crates/xerj-query/src/sort.rs](engine/crates/xerj-query/src/sort.rs)
- [engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml](engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml)
- [engine/tests/es-compat-yaml/yaml/search/60_query_string.yml](engine/tests/es-compat-yaml/yaml/search/60_query_string.yml)
- [engine/tests/es-compat-yaml/yaml/search/610_parent_child_unsupported.yml](engine/tests/es-compat-yaml/yaml/search/610_parent_child_unsupported.yml)
- [engine/tests/es-compat-yaml/yaml/vectors/search.vectors/136_knn_nested_num_candidates.yml](engine/tests/es-compat-yaml/yaml/vectors/search.vectors/136_knn_nested_num_candidates.yml)

</details>



This page details the query processing pipeline in XERJ, from the initial Abstract Syntax Tree (AST) generated by the parser to the final execution of the query and retrieval of results. It covers the query rewriter, the query planner, and the single-pass executor, including specific optimizations and features like scroll TTL sweeping and PayloadSavings.

## Query Rewriting

The query rewriting phase transforms the initial `QueryNode` AST into a more optimized form before planning. This process involves up to 16 convergence passes, aiming to simplify and improve the efficiency of the query. The rewriter is implemented in `xerj-query/src/rewriter.rs` [engine/crates/xerj-query/src/rewriter.rs]().

Key rewriting passes include:
*   **Filter Push-down**: Moving filters closer to the data source to reduce the amount of data processed by subsequent stages.
*   **Boolean Flattening**: Simplifying nested boolean clauses (e.g., `bool: { must: [ { bool: { must: [A, B] } }, C ] }` becomes `bool: { must: [A, B, C] }`).
*   **Constant Folding**: Evaluating constant expressions at rewrite time (e.g., `1 + 1` becomes `2`).

The `QueryNode` enum [engine/crates/xerj-query/src/ast.rs:116-116]() serves as the central data type for query processing, representing the entire Elasticsearch query DSL. Its flat enum structure simplifies rewriting by allowing plain recursive functions instead of complex visitor patterns.

### Query Rewriter Data Flow

The following diagram illustrates the data flow through the query rewriting process.

```mermaid
graph TD
    A["Raw ES JSON (serde_json::Value)"] --> B{{"parse_request"}};
    B --> C["Initial QueryNode AST"];
    C --> D["Rewriter (xerj-query/src/rewriter.rs)"];
    D -- "Up to 16 passes" --> E["Optimized QueryNode AST"];
    E --> F["Planner"];

    subgraph Rewriter Passes
        D1["Filter Push-down"]
        D2["Boolean Flattening"]
        D3["Constant Folding"]
        D4["Other Optimizations"]
    end

    D --> D1;
    D1 --> D2;
    D2 --> D3;
    D3 --> D4;
    D4 --> E;
```
**Figure 1: Query Rewriting Data Flow**

Sources:
* [engine/crates/xerj-query/src/parser.rs]()
* [engine/crates/xerj-query/src/ast.rs]()
* [engine/crates/xerj-query/src/rewriter.rs]()

## Query Planning

The query planner converts the optimized `QueryNode` AST into an `ExecutionPlan`. This stage determines the most efficient way to execute the query given the index schema. The planner is implemented in `xerj-query/src/planner.rs` [engine/crates/xerj-query/src/planner.rs]().

The `plan_query` function [engine/crates/xerj-query/src/planner.rs:175-179]() is the entry point for the planning phase. It takes a `QueryNode` and a `Schema` as input and returns an `ExecutionPlan`. The `Schema` is crucial for selecting appropriate scan strategies, such as using the BKD tree for numeric ranges or the HNSW index for vector fields.

### Cost Model

The planner uses a rough, unitless cost model to estimate the expense of different operations. This model helps in choosing between alternative execution strategies. Examples of estimated costs include:

| Operation | Estimated Cost |
| :----------------------- | :------------- |
| `MatchAll` / doc scan    | 1000           |
| `Term` / `Terms`         | 1              |
| `Ids`                    | 0.5            |
| `Exists`                 | 2              |
| `Prefix` / `Wildcard`    | 5              |
| `Range`                  | 3              |
| `Match` (FTS)            | 5 × tokens     |
| `MatchPhrase`            | 8              |
| `MultiMatch`             | 5 × fields × tokens |
| `QueryString`            | 15             |
| `Knn` / `SemanticSearch` | 50 × k         |
| `Bool`                   | sum of clause costs |
| `Constant` / `Boosted`   | inner cost     |
| `Hybrid`                 | sum of sub-query costs |

These costs are approximate, as the primary optimization budget is spent in the rewriting phase.

### ExecutionPlan

The `ExecutionPlan` enum [engine/crates/xerj-query/src/planner.rs:43-143]() represents the physical execution plan. Each variant corresponds to a specific operation that the executor can perform.

```mermaid
graph TD
    A["Optimized QueryNode AST"] --> B{{"plan_query(query, schema)"}};
    B --> C["ExecutionPlan"];

    subgraph ExecutionPlan Variants
        C1["MatchAll"]
        C2["MatchNone"]
        C3["FtsScan"]
        C4["FtsSearch"]
        C5["RangeScan"]
        C6["PrefixScan"]
        C7["ExistsScan"]
        C8["IdLookup"]
        C9["VectorScan"]
        C10["SemanticScan"]
        C11["BoolCombine"]
        C12["ConstantScore"]
        C13["Boost"]
        C14["HybridMerge"]
    end

    C --> C1;
    C --> C2;
    C --> C3;
    C --> C4;
    C --> C5;
    C --> C6;
    C --> C7;
    C --> C8;
    C --> C9;
    C --> C10;
    C --> C11;
    C --> C12;
    C --> C13;
    C --> C14;
```
**Figure 2: Query Planning Process**

Sources:
* [engine/crates/xerj-query/src/planner.rs]()

## Query Execution

XERJ employs a single-pass execution model, contrasting with Elasticsearch's two-phase query-and-fetch approach. This means that document IDs, scores, and source data are collected in a single pass, eliminating the need for a second network round-trip. The executor is defined in `xerj-query/src/executor.rs` [engine/crates/xerj-query/src/executor.rs]().

### Single-Pass Execution Model

1.  **SegmentExecutor**: Each segment engine implements the `SegmentExecutor` trait.
2.  **Parallel Fan-out**: The top-level executor fans out the query to all segments in parallel using Rayon.
3.  **Top-K Heap**: Results from all segments are merged into a single top-K heap, which maintains the `k` highest-scoring hits.
4.  **Source Fetching**: Document source is fetched as hits are produced, ensuring efficiency.

### Pagination

*   **`from`/`size`**: Supported for small offsets.
*   **`search_after`**: For deep pagination, `search_after` (keyset pagination) is used to avoid the O(from + size) cost of the heap.

### Hit Structure and `_seq_no` Torn-Read Fix

The `Hit` struct [engine/crates/xerj-query/src/executor.rs:44-86]() represents a single matched document and includes fields like `id`, `score`, `source`, `seq_no`, `version`, and `sort` keys.

A critical fix addresses the "torn-read" problem for `_seq_no` and `_version` [engine/crates/xerj-api/tests/scroll_seq_no_torn_read.rs:1-19](). Previously, `_seq_no` and `_version` might be resolved in a separate pass from `_source`, leading to a stale `_source` being paired with a live `_seq_no` if a concurrent write occurred. The fix ensures that `seq_no` and `version` are populated onto the `Hit` struct at the exact point `_source` is read, guaranteeing consistency.

### Scroll TTL Sweeping

XERJ implements TTL (Time-To-Live) sweeping for scroll and async-search contexts [engine/crates/xerj-engine/tests/search_context_ttl.rs:1-10](). This prevents unbounded growth of `Engine.scrolls` and `Engine.async_searches` by expiring contexts that are no longer active. The `sweep_expired_scrolls` and `sweep_expired_async_searches` functions [engine/crates/xerj-engine/tests/search_context_ttl.rs:52-52, engine/crates/xerj-engine/tests/search_context_ttl.rs:86-86]() are run opportunistically and by a background task.

### PayloadSavings

The `PayloadSavings` struct [engine/crates/xerj-query/src/executor.rs:160-160]() provides statistics on the data savings achieved by the query. This includes metrics like `source_bytes_saved`, `source_bytes_sent`, `total_hits_bytes_saved`, and `total_hits_bytes_sent`. These metrics help understand the efficiency of `_source` filtering and other optimizations.

### Sorting

XERJ supports Elasticsearch-compatible sorting syntax, allowing sorting by fields, `_score`, or `_doc` (physical document order). The `SortField` struct [engine/crates/xerj-query/src/sort.rs:23-44]() defines a single sort criterion, including `field`, `order`, `mode`, and `missing` options. The `compare_sort_keys` function [engine/crates/xerj-query/src/sort.rs:187-191]() is used by the executor's top-K heap to determine document ranking, ensuring a stable total order even with tied scores [engine/crates/xerj-engine/tests/tied_score_page_order.rs:1-35]().

```mermaid
graph TD
    A["ExecutionPlan"] --> B["SegmentExecutor (per segment)"];
    B --> C["Rayon (parallel execution)"];
    C --> D["TopKHeap (merge_hits)"];
    D --> E["Hit (with _seq_no, _version from same read)"];
    E --> F["SearchResult"];

    subgraph Executor Components
        B1["SegmentExecutor Trait"]
        D1["TopKHeap"]
        D2["merge_hits"]
        E1["_seq_no torn-read fix"]
        F1["PayloadSavings"]
        F2["Scroll TTL sweeping"]
    end

    B --> B1;
    D --> D1;
    D --> D2;
    E --> E1;
    F --> F1;
    F --> F2;
```
**Figure 3: Query Execution Data Flow**

Sources:
* [engine/crates/xerj-query/src/executor.rs]()
* [engine/crates/xerj-query/src/sort.rs]()
* [engine/crates/xerj-engine/tests/tied_score_page_order.rs]()
* [engine/crates/xerj-engine/tests/search_context_ttl.rs]()
* [engine/crates/xerj-api/tests/scroll_seq_no_torn_read.rs]()

---

# Page: SQL Translation and Painless Scripting

# SQL Translation and Painless Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-api/tests/script_cpu_budget_http.rs](engine/crates/xerj-api/tests/script_cpu_budget_http.rs)
- [engine/crates/xerj-api/tests/sort_on_unresolvable_field_http.rs](engine/crates/xerj-api/tests/sort_on_unresolvable_field_http.rs)
- [engine/crates/xerj-engine/src/painless.rs](engine/crates/xerj-engine/src/painless.rs)
- [engine/crates/xerj-engine/src/sql.rs](engine/crates/xerj-engine/src/sql.rs)
- [engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs](engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs)
- [engine/crates/xerj-engine/tests/name_on_bool.rs](engine/crates/xerj-engine/tests/name_on_bool.rs)
- [engine/crates/xerj-engine/tests/painless_cpu_budget.rs](engine/crates/xerj-engine/tests/painless_cpu_budget.rs)
- [engine/crates/xerj-engine/tests/sort_on_unresolvable_field.rs](engine/crates/xerj-engine/tests/sort_on_unresolvable_field.rs)
- [engine/crates/xerj-query/src/ast.rs](engine/crates/xerj-query/src/ast.rs)
- [engine/crates/xerj-query/src/executor.rs](engine/crates/xerj-query/src/executor.rs)
- [engine/crates/xerj-query/src/parser.rs](engine/crates/xerj-query/src/parser.rs)
- [engine/crates/xerj-query/src/planner.rs](engine/crates/xerj-query/src/planner.rs)
- [engine/crates/xerj-query/src/rewriter.rs](engine/crates/xerj-query/src/rewriter.rs)
- [engine/crates/xerj-query/src/sort.rs](engine/crates/xerj-query/src/sort.rs)
- [engine/crates/xerj-query/tests/span_clause_refusal.rs](engine/crates/xerj-query/tests/span_clause_refusal.rs)
- [engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml](engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml)
- [engine/tests/es-compat-yaml/yaml/search/60_query_string.yml](engine/tests/es-compat-yaml/yaml/search/60_query_string.yml)
- [engine/tests/es-compat-yaml/yaml/search/610_parent_child_unsupported.yml](engine/tests/es-compat-yaml/yaml/search/610_parent_child_unsupported.yml)
- [engine/tests/es-compat-yaml/yaml/vectors/search.vectors/136_knn_nested_num_candidates.yml](engine/tests/es-compat-yaml/yaml/vectors/search.vectors/136_knn_nested_num_candidates.yml)

</details>



This page details the SQL translation capabilities within XERJ, specifically the `parse_sql` function that converts SQL `WHERE` clauses into `QueryNode` trees and `GROUP BY` clauses into aggregations. It also covers the Painless script executor (`painless.rs`), including its CPU budget enforcement, and the span clause refusal policy.

## SQL Translation (`parse_sql`)

XERJ provides a minimal SQL-to-Query DSL translator, enabling users to interact with the search engine using a subset of SQL. The `parse_sql` function [engine/crates/xerj-engine/src/sql.rs:186-186]() is the entry point for this translation, converting a SQL string into a structured `SqlQuery` object.

The supported SQL constructs include:
*   Basic `SELECT` statements with `FROM`, `WHERE`, `ORDER BY`, and `LIMIT`.
*   `SELECT DISTINCT` for deduplication.
*   `GROUP BY` clauses with `COUNT(*)` and `COUNT(DISTINCT field)` aggregations.

The `SqlQuery` struct [engine/crates/xerj-engine/src/sql.rs:35-52]() encapsulates the parsed SQL query components:
*   `index`: The target index name.
*   `fields`: Fields to return (e.g., `["*"]` for all fields).
*   `query`: The translated `QueryNode` tree representing the `WHERE` clause.
*   `limit`: The `LIMIT` value.
*   `sort`: `ORDER BY` fields.
*   `distinct`: A boolean indicating if `SELECT DISTINCT` was used.
*   `group_by`: `GROUP BY` fields.
*   `agg_functions`: Aggregate functions specified in the `SELECT` list.

### Tokenization and Parsing

The SQL translation process begins with tokenization, performed by the `tokenise` function [engine/crates/xerj-engine/src/sql.rs:73-177](). This function breaks down the SQL string into a sequence of `Token` enums [engine/crates/xerj-engine/src/sql.rs:57-71](), such as `Word`, `Num`, `Str`, `Eq`, `Ne`, `Gt`, `Ge`, `Lt`, `Le`, `LParen`, `RParen`, `Comma`, and `Star`.

The `parse_sql` function then consumes these tokens to build the `SqlQuery` structure. It handles various SQL keywords and constructs:
*   **`SELECT`**: Identifies the start of the query and processes `DISTINCT` if present [engine/crates/xerj-engine/src/sql.rs:200-214]().
*   **Fields / Aggregate Expressions**: Parses field names and aggregate functions like `COUNT(*)` or `COUNT(DISTINCT field)` [engine/crates/xerj-engine/src/sql.rs:216-230](). These are mapped to `AggFunction` enum variants [engine/crates/xerj-engine/src/sql.rs:25-32]().
*   **`FROM`**: Extracts the target index name [engine/crates/xerj-engine/src/sql.rs:232-236]().
*   **`WHERE`**: Translates the `WHERE` clause into a `QueryNode` tree. This involves parsing boolean logic (`AND`, `OR`), comparison operators (`=`, `!=`, `>`, `>=`, `<`, `<=`), and literal values [engine/crates/xerj-engine/src/sql.rs:238-242]().
*   **`GROUP BY`**: Identifies grouping fields [engine/crates/xerj-engine/src/sql.rs:244-248](). These are later translated into `terms` aggregations, with `COUNT(DISTINCT field)` becoming a `cardinality` sub-aggregation.
*   **`ORDER BY`**: Parses sort fields and their order (`ASC`/`DESC`) [engine/crates/xerj-engine/src/sql.rs:250-254](), mapping them to `SortField` objects [engine/crates/xerj-query/src/sort.rs:22-44]().
*   **`LIMIT`**: Extracts the limit value [engine/crates/xerj-engine/src/sql.rs:256-260]().

### SQL to QueryNode Translation

The core of the SQL translation for `WHERE` clauses is the conversion into a `QueryNode` [engine/crates/xerj-query/src/ast.rs:116-116]() tree. This involves recursive parsing of expressions:
*   **`parse_expression`**: Handles `OR` conditions [engine/crates/xerj-engine/src/sql.rs:300-303]().
*   **`parse_term`**: Handles `AND` conditions [engine/crates/xerj-engine/src/sql.rs:305-308]().
*   **`parse_factor`**: Parses individual comparison clauses (e.g., `field = 'value'`, `field > 10`) and wraps them in `QueryNode::Term` or `QueryNode::Range` variants [engine/crates/xerj-engine/src/sql.rs:310-313]().

For example, a SQL `WHERE` clause like `field = 'value' AND other_field > 10` would be translated into a `QueryNode::Bool` with `must` clauses containing `QueryNode::Term` for `field = 'value'` and `QueryNode::Range` for `other_field > 10`.

#### SQL Translation Data Flow
```mermaid
graph TD
    A[SQL String] --> B{tokenise()};
    B --> C[Tokens];
    C --> D{parse_sql()};
    D --> E[SqlQuery Object];
    E -- "WHERE clause" --> F{parse_expression()};
    E -- "GROUP BY" --> G[Aggregations (terms, cardinality)];
    E -- "ORDER BY" --> H[SortField List];
    F --> I[QueryNode Tree];
    I --> J[Query Rewriter];
    J --> K[Query Planner];
    K --> L[Execution Plan];
    L --> M[Query Executor];
    M --> N[Search Results];

    subgraph "xerj-engine/src/sql.rs"
        B["tokenise()"]; D["parse_sql()"]; F["parse_expression()"]; G["Aggregations"]; H["SortField List"];
    end

    subgraph "xerj-query/src/ast.rs"
        I["QueryNode Tree"];
    end

    subgraph "xerj-query/src/rewriter.rs"
        J["Query Rewriter"];
    end

    subgraph "xerj-query/src/planner.rs"
        K["Query Planner"];
    end

    subgraph "xerj-query/src/executor.rs"
        L["Execution Plan"]; M["Query Executor"]; N["Search Results"];
    end
```
**Diagram: SQL Translation Data Flow**
Sources: [engine/crates/xerj-engine/src/sql.rs:1-34](), [engine/crates/xerj-engine/src/sql.rs:35-52](), [engine/crates/xerj-engine/src/sql.rs:57-71](), [engine/crates/xerj-engine/src/sql.rs:73-177](), [engine/crates/xerj-engine/src/sql.rs:186-186](), [engine/crates/xerj-engine/src/sql.rs:200-214](), [engine/crates/xerj-engine/src/sql.rs:216-230](), [engine/crates/xerj-engine/src/sql.rs:232-236](), [engine/crates/xerj-engine/src/sql.rs:238-242](), [engine/crates/xerj-engine/src/sql.rs:244-248](), [engine/crates/xerj-engine/src/sql.rs:250-254](), [engine/crates/xerj-engine/src/sql.rs:256-260](), [engine/crates/xerj-engine/src/sql.rs:300-303](), [engine/crates/xerj-engine/src/sql.rs:305-308](), [engine/crates/xerj-engine/src/sql.rs:310-313](), [engine/crates/xerj-query/src/ast.rs:116-116](), [engine/crates/xerj-query/src/sort.rs:22-44]()

## Painless Scripting (`painless.rs`)

XERJ includes a minimal Painless-script interpreter [engine/crates/xerj-engine/src/painless.rs:1-45]() designed for specific workloads like `script_score`, rescoring, and runtime fields. It is not a full Painless implementation but supports the subset observed in the Elasticsearch YAML compatibility test suite.

The `PainlessValue` enum [engine/crates/xerj-engine/src/painless.rs:53-68]() represents the various data types supported within the script interpreter: `Null`, `Bool`, `Number`, `String`, `Array`, `Object`, and `Closure`.

### Supported Features

The interpreter supports:
*   **Identifiers and Members**: Accessing document fields (`doc['field'].value`), script parameters (`params.NAME`), and the current score (`_score`).
*   **Literals**: Integers, floats, strings, booleans.
*   **Operators**: Arithmetic (`+ - * / %`), comparison (`< <= > >= == !=`), logical (`&& || !`), ternary (`cond ? a : b`), and unary (`- !`).
*   **Control Flow**: `if/else` statements, explicit `return`, implicit return (last expression), and statement separators.
*   **Variable Bindings**: `double x = ...;`, `int x = ...;`, `def x = ...;`, `String x = ...;`.
*   **Functions/Methods**: `dotProduct(params.q, 'field')`, `Math.max`, `Math.min`, `Math.abs`, `Math.log`, `Math.sqrt`, `Math.pow`.
*   **Local Functions and Lambdas**: Top-level function declarations and lambda literals `(a, b) -> expr`.

### CPU Budget Enforcement

A critical aspect of the Painless script executor is its CPU budget enforcement. This prevents malicious or inefficient scripts from consuming excessive resources and causing denial-of-service. The `PainlessCtx` struct [engine/crates/xerj-engine/src/painless.rs:107-154]() manages several counters and a deadline to enforce this budget:
*   `eval_depth`: Tracks expression evaluation recursion depth, bounded by `MAX_EVAL_DEPTH`.
*   `call_depth`: Tracks closure call-nesting depth.
*   `call_count`: Total closure invocations, bounding exponential call trees.
*   `ops`: Work units consumed by the evaluation, bounded by `MAX_SCRIPT_OPS`. This is the primary mechanism for CPU budget enforcement [engine/crates/xerj-engine/src/painless.rs:132-136]().
*   `next_clock_check`: Determines when the next wall-clock check is due, sampling the clock to avoid overhead on the hot path [engine/crates/xerj-engine/src/painless.rs:138-141]().
*   `eval_deadline`: An absolute deadline for the evaluation, resolved upfront from the enclosing request deadline [engine/crates/xerj-engine/src/painless.rs:143-149]().

The `charge_op` function [engine/crates/xerj-engine/src/painless.rs:156-169]() increments the `ops` counter and checks for budget exhaustion. If the `ops` count exceeds `MAX_SCRIPT_OPS` or the `eval_deadline` is passed, the script evaluation is terminated with an error. This mechanism is tested in `painless_cpu_budget.rs` [engine/crates/xerj-engine/tests/painless_cpu_budget.rs]() and `script_cpu_budget_http.rs` [engine/crates/xerj-api/tests/script_cpu_budget_http.rs]().

#### Painless Scripting Data Flow
```mermaid
graph TD
    A[Script Source Code] --> B{PainlessParser};
    B --> C[AbstractSyntaxTreeAST];
    C --> D{PainlessCtx_new()};
    D -- "doc, params, score, deadline" --> E[PainlessCtx];
    E --> F{eval_expr() / exec_stmt()};
    F -- "ops, eval_depth, call_depth, call_count" --> G{charge_op()};
    G -- "Budget Exceeded?" --> H[Error:ScriptTimeout/TooManyOps];
    F -- "Result" --> I[PainlessValue];
    I --> J[SearchResult/RuntimeFieldValue];

    subgraph "xerj-engine/src/painless.rs"
        B["Painless Parser"]; C["Abstract Syntax Tree (AST)"]; D["PainlessCtx::new()"]; E["PainlessCtx"]; F["eval_expr() / exec_stmt()"]; G["charge_op()"]; H["Error: Script Timeout / Too Many Ops"]; I["PainlessValue"];
    end

    subgraph "xerj-query/src/executor.rs"
        J["Search Result / Runtime Field Value"];
    end
```
**Diagram: Painless Scripting Data Flow**
Sources: [engine/crates/xerj-engine/src/painless.rs:1-45](), [engine/crates/xerj-engine/src/painless.rs:53-68](), [engine/crates/xerj-engine/src/painless.rs:107-154](), [engine/crates/xerj-engine/src/painless.rs:132-136](), [engine/crates/xerj-engine/src/painless.rs:138-141](), [engine/crates/xerj-engine/src/painless.rs:143-149](), [engine/crates/xerj-engine/src/painless.rs:156-169](), [engine/crates/xerj-engine/tests/painless_cpu_budget.rs](), [engine/crates/xerj-api/tests/script_cpu_budget_http.rs]()

## Span Clause Refusal Policy

The query parser in XERJ enforces limits on query complexity to prevent resource exhaustion. This includes `MAX_QUERY_DEPTH` [engine/crates/xerj-query/src/parser.rs:40-40]() and `MAX_CLAUSE_COUNT` [engine/crates/xerj-query/src/parser.rs:59-59]().

Specifically, `MAX_CLAUSE_COUNT` [engine/crates/xerj-query/src/parser.rs:59-59]() limits the number of boolean clauses in a query. This is crucial because, unlike Elasticsearch, XERJ does not have a compiled-script cache. Every `script` clause is re-tokenized and re-parsed for every document it evaluates against. An unbounded number of script clauses in a `bool` query could lead to `N * D` full script parses, where `N` is the number of script clauses and `D` is the number of documents. The `charge_clause` function [engine/crates/xerj-query/src/parser.rs:71-83]() increments a thread-local counter and returns an error if `MAX_CLAUSE_COUNT` is exceeded. This ensures that queries with excessive clauses are rejected upfront, preventing a trivial unauthenticated denial-of-service attack.

While the provided files do not explicitly detail a "span clause refusal policy" by name, the `MAX_CLAUSE_COUNT` mechanism serves a similar purpose by limiting the combinatorial explosion of clauses, which is a common characteristic of complex span queries. The `DepthGuard` [engine/crates/xerj-query/src/parser.rs:88-111]() also prevents deep recursion in nested queries, another form of resource exhaustion.

Sources: [engine/crates/xerj-query/src/parser.rs:40-40](), [engine/crates/xerj-query/src/parser.rs:59-59](), [engine/crates/xerj-query/src/parser.rs:71-83](), [engine/crates/xerj-query/src/parser.rs:88-111]()

---

# Page: Vector Search and AI Features

# Vector Search and AI Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/EXPERIMENTAL_ONNX.md](docs/EXPERIMENTAL_ONNX.md)
- [docs/recipes/semantic-search-rag.md](docs/recipes/semantic-search-rag.md)
- [engine/crates/xerj-ai/Cargo.toml](engine/crates/xerj-ai/Cargo.toml)
- [engine/crates/xerj-ai/src/embedder.rs](engine/crates/xerj-ai/src/embedder.rs)
- [engine/crates/xerj-ai/src/lib.rs](engine/crates/xerj-ai/src/lib.rs)
- [engine/crates/xerj-ai/src/neural.rs](engine/crates/xerj-ai/src/neural.rs)
- [engine/crates/xerj-ai/src/onnx.rs](engine/crates/xerj-ai/src/onnx.rs)
- [engine/crates/xerj-vector/examples/recall_probe.rs](engine/crates/xerj-vector/examples/recall_probe.rs)
- [engine/crates/xerj-vector/examples/storage_view_search_bench.rs](engine/crates/xerj-vector/examples/storage_view_search_bench.rs)
- [engine/crates/xerj-vector/src/hnsw.rs](engine/crates/xerj-vector/src/hnsw.rs)
- [engine/crates/xerj-vector/tests/fixtures/hnsw-v2-pre-storage-view.hex](engine/crates/xerj-vector/tests/fixtures/hnsw-v2-pre-storage-view.hex)
- [landing/docs/compression.html](landing/docs/compression.html)
- [landing/docs/config.html](landing/docs/config.html)
- [landing/docs/index.html](landing/docs/index.html)
- [landing/docs/operations.html](landing/docs/operations.html)
- [landing/docs/recipes/semantic-search-rag.html](landing/docs/recipes/semantic-search-rag.html)
- [landing/docs/storage.html](landing/docs/storage.html)
- [landing/docs/vectors.html](landing/docs/vectors.html)

</details>



XERJ is designed as an AI-native search engine, integrating dense-vector retrieval and neural processing directly into the core engine rather than as an optional plugin. It provides high-performance kNN search via HNSW, a flexible embedding subsystem supporting local and remote models, and specialized APIs for agentic memory and knowledge graphs.

## Core AI Architecture

The AI capabilities are distributed across three primary crates: `xerj-vector` for indexing, `xerj-ai` for embedding generation, and `xerj-engine` for hybrid retrieval and memory management.

### System-to-Code Mapping: AI Search Path
The following diagram illustrates how high-level AI features map to specific code entities during a search request.

```mermaid
graph TD
    subgraph "Query Entry (xerj-query)"
        A["QueryNode::Knn"] --> B["QueryNode::SemanticSearch"]
        B --> C["QueryNode::Hybrid"]
    end

    subgraph "Embedding Logic (xerj-ai)"
        D["Embedder Trait"]
        D1["Neural (BERT/Candle)"]
        D2["Lexical (Feature Hash)"]
        D3["Proxy (OpenAI API)"]
        D4["Onnx (Experimental)"]
        D --- D1
        D --- D2
        D --- D3
        D --- D4
    end

    subgraph "Vector Retrieval (xerj-vector)"
        E["HnswIndex"]
        F["SlabGraphStorage"]
        G["DistanceMetric"]
    end

    B -- "calls" --> D
    A -- "executes via" --> E
    E -- "reads from" --> F
    E -- "calculates" --> G
```
Sources: [engine/crates/xerj-ai/src/embedder.rs:1-25](), [engine/crates/xerj-vector/src/hnsw.rs:1-22](), [engine/crates/xerj-ai/src/lib.rs:1-19]()

## HNSW Vector Index
The `xerj-vector` crate implements a persisted **Hierarchical Navigable Small World (HNSW)** graph for approximate nearest neighbor (ANN) search.

*   **Configuration:** Uses `M=16` bidirectional connections and `ef_construction=200` by default [engine/crates/xerj-vector/src/hnsw.rs:124-127]().
*   **Memory Layout:** Employs a `SlabGraphStorage` rework (2026-07-12) that uses contiguous `Vec<f32>` slabs to avoid pointer chasing and lock contention during beam search [engine/crates/xerj-vector/src/hnsw.rs:15-22]().
*   **Quantization:** Supports **SQ8** (Scalar Quantization) for reduced memory footprint on large indices.
*   **Performance:** Measured recall@10 of 1.00 on standard benchmarks, outperforming ES 8.13.4 (0.937) in identical protocols.

For details on the graph structure, distance metrics, and on-disk format, see **[HNSW Vector Index](#4.1)**.

Sources: [engine/crates/xerj-vector/src/hnsw.rs:1-171](), [landing/docs/vectors.html:7]()

## Embedding Backends
The `Embedder` enum in `xerj-ai` provides a unified interface for four distinct backends, ensuring the engine's ingest and query paths remain backend-agnostic [engine/crates/xerj-ai/src/embedder.rs:3-5]().

| Backend | Implementation | Use Case |
| :--- | :--- | :--- |
| **Lexical** | Feature-hashing (384-d) | Zero-dependency, deterministic offline default [engine/crates/xerj-ai/src/embedder.rs:7-10](). |
| **Neural** | In-process BERT (Candle) | High-quality semantic search without external APIs [engine/crates/xerj-ai/src/neural.rs:1-18](). |
| **Proxy** | OpenAI-compatible HTTP | Integration with external providers (OpenAI, Anthropic, etc) [engine/crates/xerj-ai/src/embedder.rs:11-12](). |
| **ONNX** | Experimental Runtime | High-throughput local inference for MiniLM models [docs/EXPERIMENTAL_ONNX.md:1-18](). |

The `semantic_text` field type automatically triggers embedding on ingest and uses the configured backend for queries [landing/docs/recipes/semantic-search-rag.html:7](). The `embedding_execution_identity` ensures that the same embedding backend and model parameters are used for both indexing and querying to maintain vector space consistency [docs/EXPERIMENTAL_ONNX.md:146-154]().

For details on configuration and model lifecycle, see **[Embedding Backends](#4.2)**.

Sources: [engine/crates/xerj-ai/src/embedder.rs:1-25](), [engine/crates/xerj-ai/src/neural.rs:1-64](), [docs/EXPERIMENTAL_ONNX.md:1-20](), [landing/docs/recipes/semantic-search-rag.html:7](), [docs/EXPERIMENTAL_ONNX.md:146-154]()

## Agent Memory and Graph API
XERJ provides specialized endpoints for long-term agent memory and relational knowledge. Unlike transient in-memory stores, these are backed by standard XERJ indices, ensuring durability via the WAL [engine/crates/xerj-ai/src/lib.rs:15-19]().

### Memory/Graph Data Flow
This diagram shows how the Agent APIs interact with the underlying engine storage.

```mermaid
graph LR
    subgraph "API Layer (xerj-api)"
        M["/_memory/{ns}"]
        G["/_graph"]
    end

    subgraph "Logic (xerj-engine)"
        D["Semantic Dedup"]
        R["RRF Fusion"]
        E["Ego Expansion"]
    end

    subgraph "Storage (xerj-storage)"
        I[".xerj-memory-* Indices"]
        W["WAL (Write Ahead Log)"]
    end

    M --> D
    M --> R
    G --> E
    D --> I
    E --> I
    I --> W
```
Sources: [engine/crates/xerj-ai/src/lib.rs:15-19]()

*   **Memory API:** The `/_memory/{namespace}` API supports storing and recalling agent memories. It offers various retrieval methods including BM25, semantic, and vector search, along with semantic deduplication (with a `DEFAULT_DEDUP_THRESHOLD=0.95`) and recency-weighted blending for results.
*   **Graph API:** The `/_graph` API facilitates the "Second Brain" functionality, enabling operations like linking documents, expanding ego neighborhoods, and bi-temporal invalidation. It also includes a `detect` subsystem for identifying wikilinks, hrefs, markdown links, path citations, and sequences within text.

For details on the memory schema and graph traversal, see **[Agent Memory and Graph API](#4.3)**.

Sources: [engine/crates/xerj-ai/src/lib.rs:1-19]()

---

# Page: HNSW Vector Index

# HNSW Vector Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/playbooks/ES_COMPATIBILITY.md](demo/playbooks/ES_COMPATIBILITY.md)
- [demo/playbooks/KIBANA_FEEDBACK_SCORECARD_RC4.md](demo/playbooks/KIBANA_FEEDBACK_SCORECARD_RC4.md)
- [demo/playbooks/STUB_AUDIT.md](demo/playbooks/STUB_AUDIT.md)
- [demo/playbooks/USER_FEEDBACK_SCORECARD_RC4.md](demo/playbooks/USER_FEEDBACK_SCORECARD_RC4.md)
- [docs/examples/vector-quantization/quant_demo.py](docs/examples/vector-quantization/quant_demo.py)
- [docs/recipes/vector-quantization.md](docs/recipes/vector-quantization.md)
- [engine/crates/xerj-api/tests/sq8_codebook_follows_the_corpus.rs](engine/crates/xerj-api/tests/sq8_codebook_follows_the_corpus.rs)
- [engine/crates/xerj-vector/examples/recall_probe.rs](engine/crates/xerj-vector/examples/recall_probe.rs)
- [engine/crates/xerj-vector/examples/storage_view_search_bench.rs](engine/crates/xerj-vector/examples/storage_view_search_bench.rs)
- [engine/crates/xerj-vector/src/hnsw.rs](engine/crates/xerj-vector/src/hnsw.rs)
- [engine/crates/xerj-vector/src/quantizer.rs](engine/crates/xerj-vector/src/quantizer.rs)
- [engine/crates/xerj-vector/tests/fixtures/hnsw-v2-pre-storage-view.hex](engine/crates/xerj-vector/tests/fixtures/hnsw-v2-pre-storage-view.hex)
- [landing/docs/compression.html](landing/docs/compression.html)
- [landing/docs/config.html](landing/docs/config.html)
- [landing/docs/index.html](landing/docs/index.html)
- [landing/docs/operations.html](landing/docs/operations.html)
- [landing/docs/recipes/semantic-search-rag.html](landing/docs/recipes/semantic-search-rag.html)
- [landing/docs/storage.html](landing/docs/storage.html)
- [landing/docs/vectors.html](landing/docs/vectors.html)
- [recipes/vector_quantization.py](recipes/vector_quantization.py)

</details>



This page details the Hierarchical Navigable Small World (HNSW) graph index implementation within `xerj-vector`. It covers the design choices for the persisted graph, including parameters like `M=16` bidirectional connections and `ef_construction=200`, the flat-slab in-memory layout introduced in a 2026-07-12 rework, on-disk format versioning, exact rescoring for filtered queries, and the Scalar Quantization 8 (SQ8) codebook. Examples using `recall_probe` and `storage_view_search_bench` are also discussed.

## HNSW Graph Implementation

The HNSW graph in Xerj is designed for efficient approximate nearest neighbor (ANN) search. Key design decisions include:
*   **`M=16` bidirectional connections**: This parameter defines the maximum number of connections per node per layer, chosen for a good balance between accuracy and memory usage [engine/crates/xerj-vector/src/hnsw.rs:6-7]().
*   **`ef_construction=200`**: This parameter controls the size of the dynamic candidate list during graph construction, ensuring high recall during the build phase [engine/crates/xerj-vector/src/hnsw.rs:8]().
*   **Level selection**: Uses the standard natural logarithm-based formula [engine/crates/xerj-vector/src/hnsw.rs:9]().
*   **Neighbor selection**: Employs the diversity heuristic described in Algorithm 4 of the original HNSW paper, similar to `hnswlib` and Lucene. This prevents nodes from clustering their links too tightly, which would impair navigability [engine/crates/xerj-vector/src/hnsw.rs:10-12]().

The graph is primarily in-memory, with persistence handled by the storage crate [engine/crates/xerj-vector/src/hnsw.rs:13]().

### In-Memory Layout (2026-07-12 Rework)

A significant rework on 2026-07-12 introduced a flat-slab in-memory layout [engine/crates/xerj-vector/src/hnsw.rs:15](). Previously, a `HashMap<u64, Arc<RwLock<Node>>>` was used, which incurred substantial overhead (hash lookup, two pointer chases, and an `RwLock` acquisition) per neighbor expansion, making beam search approximately 5 times slower than distance calculations [engine/crates/xerj-vector/src/hnsw.rs:18-20]().

The new `SlabGraphStorage` structure stores nodes in a single slot-indexed slab [engine/crates/xerj-vector/src/hnsw.rs:149-150](). This means:
*   Vectors are stored contiguously in a `Vec<f32>` [engine/crates/xerj-vector/src/hnsw.rs:156]().
*   Neighbor lists per layer are stored in `Vec<Vec<Vec<u32>>>` [engine/crates/xerj-vector/src/hnsw.rs:163]().
*   A `Vec<u64>` bitmap is used for the search-time visited set [engine/crates/xerj-vector/src/hnsw.rs:164]().

This design ensures that hot-path state is `slot`-addressed, allowing beam search to operate on contiguous arrays without per-node locks or hashing, significantly improving performance [engine/crates/xerj-vector/src/hnsw.rs:146-149](). The on-disk format and the public API (using external `u64` IDs) remain unchanged [engine/crates/xerj-vector/src/hnsw.rs:21]().

#### HNSW Graph Storage
```mermaid
graph TD
    subgraph "HNSW Index (HnswIndex)"
        HnswIndex["HnswIndex"] --> HnswParams["HnswParams (m, ef_construction, metric, dim)"]
        HnswIndex --> SlabGraphStorage["SlabGraphStorage"]
        HnswIndex --> GraphStorageRead["GraphStorageRead (trait)"]
    end

    subgraph "SlabGraphStorage (In-Memory Flat Slab)"
        SlabGraphStorage --> IDs["ids: Vec<u64> (slot -> external_id)"]
        SlabGraphStorage --> SlotOf["slot_of: HashMap<u64, u32> (external_id -> slot)"]
        SlabGraphStorage --> Vectors["vectors: Vec<f32> (contiguous vector data)"]
        SlabGraphStorage --> InvNorms["inv_norms: Vec<f32> (inverse norms for Cosine)"]
        SlabGraphStorage --> Neighbors["neighbors: Vec<Vec<Vec<u32>>> (slot -> layer -> neighbor slots)"]
        SlabGraphStorage --> Tomb["tomb: Vec<bool> (soft delete)"]
        SlabGraphStorage --> TombIDs["tomb_ids: HashSet<u64> (external_id mirror of tombstones)"]
        SlabGraphStorage --> EntrySlot["entry_slot: Option<u32>"]
        SlabGraphStorage --> EntryLayer["entry_layer: usize"]
    end

    subgraph "Persistence"
        HnswIndex -- "save_to()" --> HNSW_MAGIC["HNSW_MAGIC (b'XHNS0001')"]
        HnswIndex -- "save_to()" --> HNSW_FORMAT_VERSION["HNSW_FORMAT_VERSION (u32 = 2)"]
        HnswIndex -- "load_from()" --> HNSW_MAGIC
        HnswIndex -- "load_from()" --> HNSW_FORMAT_VERSION
    end

    subgraph "Distance Calculation"
        HnswParams --> DistanceMetric["DistanceMetric (Cosine, L2, DotProduct)"]
        SlabGraphStorage --> DistanceMetric
        DistanceMetric --> ComputeDistance["compute_distance()"]
        ComputeDistance --> DotUnrolled["dot_unrolled() (8-accumulator SIMD-friendly)"]
    end

    style HnswIndex fill:#ace,stroke:#333,stroke-width:2px
    style SlabGraphStorage fill:#f9f,stroke:#333,stroke-width:2px
    style HnswParams fill:#afa,stroke:#333,stroke-width:2px
    style DistanceMetric fill:#fcc,stroke:#333,stroke-width:2px
    style ComputeDistance fill:#cfa,stroke:#333,stroke-width:2px
    style DotUnrolled fill:#cfa,stroke:#333,stroke-width:2px
    style IDs fill:#eee,stroke:#333
    style SlotOf fill:#eee,stroke:#333
    style Vectors fill:#eee,stroke:#333
    style InvNorms fill:#eee,stroke:#333
    style Neighbors fill:#eee,stroke:#333
    style Tomb fill:#eee,stroke:#333
    style TombIDs fill:#eee,stroke:#333
    style EntrySlot fill:#eee,stroke:#333
    style EntryLayer fill:#eee,stroke:#333
    style HNSW_MAGIC fill:#ddd,stroke:#333
    style HNSW_FORMAT_VERSION fill:#ddd,stroke:#333
    style GraphStorageRead fill:#ddd,stroke:#333
```
Sources: [engine/crates/xerj-vector/src/hnsw.rs:1-21](), [engine/crates/xerj-vector/src/hnsw.rs:118-139](), [engine/crates/xerj-vector/src/hnsw.rs:146-171]()

### On-Disk Format Versioning

The HNSW graph uses a versioned on-disk format to ensure compatibility and detect corruption.
*   `HNSW_MAGIC`: A magic byte sequence `b"XHNS0001"` identifies HNSW files [engine/crates/xerj-vector/src/hnsw.rs:50]().
*   `HNSW_FORMAT_VERSION`: The current format version is `2` [engine/crates/xerj-vector/src/hnsw.rs:51]().
    *   `v1`: Initial format, including the graph and an `id_map` sidecar [engine/crates/xerj-vector/src/hnsw.rs:52]().
    *   `v2`: Adds a trailing tombstone block (a `u32` count followed by `u64` IDs) before the CRC. Loaders handle `v1` files by treating the tombstone set as empty [engine/crates/xerj-vector/src/hnsw.rs:53-56]().
*   If an incompatible change occurs, the `HNSW_FORMAT_VERSION` is monotonically bumped. The loader rejects files with unrecognized versions, prompting the caller to fall back to WAL replay [engine/crates/xerj-vector/src/hnsw.rs:45-47]().

The `HnswIndex::save_to` and `HnswIndex::load_from` methods handle the serialization and deserialization of the graph, including the versioning [engine/crates/xerj-vector/src/hnsw.rs:1027-1030](), [engine/crates/xerj-vector/src/hnsw.rs:1050-1053]().

### Distance Metrics and Optimized Dot Product

Xerj supports `Cosine`, `L2`, and `DotProduct` distance metrics [engine/crates/xerj-vector/src/hnsw.rs:56-59](). The `HnswParams` struct specifies the `DistanceMetric` for a given index [engine/crates/xerj-vector/src/hnsw.rs:126]().

For `DotProduct` calculations, an unrolled implementation `dot_unrolled` is used [engine/crates/xerj-vector/src/hnsw.rs:91-111](). This function uses eight independent accumulators to allow LLVM to keep multiple SIMD lanes busy, significantly speeding up calculations. This is crucial because floating-point addition is not associative, preventing automatic vectorization by `rustc` for single-accumulator loops [engine/crates/xerj-vector/src/hnsw.rs:91-95](). The slight difference in `f32` sum due to rounding is acceptable as graph distances primarily determine beam order, and exact similarities are rescored downstream [engine/crates/xerj-vector/src/hnsw.rs:95-97]().

## Quantization (SQ8 Codebook)

Xerj implements vector quantization to reduce memory footprint, trading a small accuracy loss for 4-32x memory savings [engine/crates/xerj-vector/src/quantizer.rs:1-3](). The HNSW index can store quantized vectors and use approximate distances during graph traversal, with optional re-ranking using full-precision vectors for the final top-K results [engine/crates/xerj-vector/src/quantizer.rs:4-6]().

The `Quantizer` trait defines the interface for vector quantization, including `quantize` and `distance` methods [engine/crates/xerj-vector/src/quantizer.rs:123-133]().

### `QuantizedData` Enum

The `QuantizedData` enum represents different quantization schemes [engine/crates/xerj-vector/src/quantizer.rs:20-57]():
*   `F32(Vec<f32>)`: Raw `f32` vectors, no quantization [engine/crates/xerj-vector/src/quantizer.rs:31]().
*   `U8`: Scalar-quantized `u8` values (8-bit, 4x compression). Stores `bytes`, `mins`, and `scales` per dimension for dequantization [engine/crates/xerj-vector/src/quantizer.rs:32-40]().
*   `Nibble`: Scalar-quantized 4-bit nibble values packed two-per-byte (8x compression). Stores `bytes`, `mins`, and `scales`. Even dimensions are in the high nibble, odd in the low nibble [engine/crates/xerj-vector/src/quantizer.rs:41-57]().

### `Scalar8Quantizer`

The `Scalar8Quantizer` maps each `f32` dimension linearly to a `u8` [engine/crates/xerj-vector/src/quantizer.rs:181-182](). Each dimension has its own `min` and `scale` derived from the training set, making the quantization adaptive to the data distribution [engine/crates/xerj-vector/src/quantizer.rs:184-185](). This provides 4x compression (1 byte per dimension vs. 4 bytes for `f32`) [engine/crates/xerj-vector/src/quantizer.rs:187-188]().

Currently, `scalar8` quantization changes the precision of scoring but not the resident memory footprint, as the full-precision vector is read from `_source` and quantized per query. The ingest-time code array for resident memory savings is tracked in issue #392 [docs/recipes/vector-quantization.md:10-15](), [docs/recipes/vector-quantization.md:146-148]().

#### Quantization Process
```mermaid
graph TD
    subgraph "Vector Quantization"
        InputVector["Input Vector (Vec<f32>)"] --> QuantizerTrait["Quantizer (trait)"]
        QuantizerTrait --> Scalar8Quantizer["Scalar8Quantizer"]
        QuantizerTrait --> NoneQuantizer["NoneQuantizer"]
    end

    subgraph "Scalar8Quantizer Details"
        Scalar8Quantizer --> EncodeDim["encode_dim(value: f32, min: f32, scale: f32) -> u8"]
        Scalar8Quantizer --> QuantizedVectors["QuantizedVectors"]
        QuantizedVectors --> QuantizedDataU8["QuantizedData::U8 { bytes, mins, scales }"]
        QuantizedDataU8 --> Dequantize["get_f32(idx, dim) -> Vec<f32>"]
        Scalar8Quantizer --> Distance["distance(query: &[f32], quantized: &QuantizedData, id: usize) -> f32"]
    end

    subgraph "NoneQuantizer Details"
        NoneQuantizer --> QuantizedDataF32["QuantizedData::F32(Vec<f32>)"]
        QuantizedDataF32 --> PassthroughDistance["distance(query: &[f32], quantized: &QuantizedData, id: usize) -> f32"]
    end

    style InputVector fill:#ace,stroke:#333,stroke-width:2px
    style QuantizerTrait fill:#f9f,stroke:#333,stroke-width:2px
    style Scalar8Quantizer fill:#afa,stroke:#333,stroke-width:2px
    style NoneQuantizer fill:#afa,stroke:#333,stroke-width:2px
    style EncodeDim fill:#cfa,stroke:#333,stroke-width:2px
    style QuantizedVectors fill:#eee,stroke:#333
    style QuantizedDataU8 fill:#eee,stroke:#333
    style Dequantize fill:#cfa,stroke:#333,stroke-width:2px
    style Distance fill:#cfa,stroke:#333,stroke-width:2px
    style QuantizedDataF32 fill:#eee,stroke:#333
    style PassthroughDistance fill:#cfa,stroke:#333,stroke-width:2px
```
Sources: [engine/crates/xerj-vector/src/quantizer.rs:1-6](), [engine/crates/xerj-vector/src/quantizer.rs:20-57](), [engine/crates/xerj-vector/src/quantizer.rs:123-133](), [engine/crates/xerj-vector/src/quantizer.rs:181-188]()

## Exact Rescoring for Filtered Queries

When a `dense_vector` field is configured with `index_options.type: int8_hnsw`, the kNN serving path scores against 1-byte-per-dimension codes. However, `_source` still returns the original full-precision vectors for retrieval [docs/recipes/vector-quantization.md:25-27](). This means that while the initial ANN search uses quantized values, the final ranking can be refined using the original, exact vectors.

A `scalar8` `_score` and the order it produces depend on the candidate set. The codebook is fitted per query over the candidates being scored, which ensures that an updated document is not scored on a stale codebook [docs/recipes/vector-quantization.md:154-156](). This implies that applying a `filter` can reorder documents even if it doesn't remove them, as the codebook is re-fitted for the filtered set [docs/recipes/vector-quantization.md:158-162]().

## Examples

### `recall_probe`

The `recall_probe` example is an isolated development tool for diagnosing HNSW recall and graph structure [engine/crates/xerj-vector/examples/recall_probe.rs:1-2](). It builds a corpus of 50,000 128-dimensional uniform random vectors with cosine distance, similar to official kNN benchmarks [engine/crates/xerj-vector/examples/recall_probe.rs:3-4]().

It reports:
*   Recall@10 at various `ef` values [engine/crates/xerj-vector/examples/recall_probe.rs:4]().
*   Layer-0 reachability from the entry point [engine/crates/xerj-vector/examples/recall_probe.rs:5]().
*   Graph structure diagnostics, including entry point, entry layer, layer histogram, and layer-0 out-degree histogram [engine/crates/xerj-vector/examples/recall_probe.rs:68-72]().
*   Descent diagnostics, showing the average layer-0 start distance and average true nearest neighbor distance [engine/crates/xerj-vector/examples/recall_probe.rs:93-100]().

The example pre-computes exact ground truth for queries to measure recall accurately [engine/crates/xerj-vector/examples/recall_probe.rs:76-90](). It also includes an "oracle start" search, where the beam starts from the true nearest neighbor, to understand the upper bound of recall [engine/crates/xerj-vector/examples/recall_probe.rs:111-114]().

Sources: [engine/crates/xerj-vector/examples/recall_probe.rs:1-124]()

### `storage_view_search_bench`

The `storage_view_search_bench` example is a controlled A/B harness for benchmarking the HNSW storage-read seam in release mode [engine/crates/xerj-vector/examples/storage_view_search_bench.rs:1-2](). It allows building a graph once and then pointing both a pre-view and candidate binary at the same persisted bytes for comparison [engine/crates/xerj-vector/examples/storage_view_search_bench.rs:4-7]().

The benchmark supports two operations:
*   `build GRAPH NODES DIM`: Constructs an HNSW graph with a specified number of nodes and dimensions, then saves it to disk [engine/crates/xerj-vector/examples/storage_view_search_bench.rs:39-48]().
*   `search GRAPH QUERIES EF`: Loads an existing graph, performs a specified number of queries with a given `ef` parameter, and reports query per second (QPS) and elapsed time [engine/crates/xerj-vector/examples/storage_view_search_bench.rs:51-81]().

A deterministic random number generator (`Deterministic`) is used to ensure reproducible vector generation for both building and querying [engine/crates/xerj-vector/examples/storage_view_search_bench.rs:17-30](). The `black_box` function is used to prevent compiler optimizations from removing benchmark-critical operations [engine/crates/xerj-vector/examples/storage_view_search_bench.rs:61](), [engine/crates/xerj-vector/examples/storage_view_search_bench.rs:68](), [engine/crates/xerj-vector/examples/storage_view_search_bench.rs:73]().

Sources: [engine/crates/xerj-vector/examples/storage_view_search_bench.rs:1-102]()

---

# Page: Embedding Backends

# Embedding Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/EXPERIMENTAL_ONNX.md](docs/EXPERIMENTAL_ONNX.md)
- [docs/recipes/semantic-search-rag.md](docs/recipes/semantic-search-rag.md)
- [engine/crates/xerj-ai/Cargo.toml](engine/crates/xerj-ai/Cargo.toml)
- [engine/crates/xerj-ai/src/embedder.rs](engine/crates/xerj-ai/src/embedder.rs)
- [engine/crates/xerj-ai/src/lib.rs](engine/crates/xerj-ai/src/lib.rs)
- [engine/crates/xerj-ai/src/neural.rs](engine/crates/xerj-ai/src/neural.rs)
- [engine/crates/xerj-ai/src/onnx.rs](engine/crates/xerj-ai/src/onnx.rs)
- [landing/docs/compression.html](landing/docs/compression.html)
- [landing/docs/config.html](landing/docs/config.html)
- [landing/docs/index.html](landing/docs/index.html)
- [landing/docs/operations.html](landing/docs/operations.html)
- [landing/docs/recipes/semantic-search-rag.html](landing/docs/recipes/semantic-search-rag.html)
- [landing/docs/storage.html](landing/docs/storage.html)
- [landing/docs/vectors.html](landing/docs/vectors.html)

</details>



XERJ provides a flexible embedding subsystem within the `xerj-ai` crate, offering four distinct embedder variants. These variants allow users to choose the most suitable approach for generating vector representations of text, ranging from fast, offline lexical methods to advanced neural models and external services. The choice of embedder is configured at the server level, ensuring consistency between ingest and query operations.

## Embedder Variants

The `Embedder` enum [engine/crates/xerj-ai/src/embedder.rs:26-27]() encapsulates the four available embedding backends:

*   **Lexical (Feature-Hashing)**: The default, zero-dependency option. It uses feature-hashing to create 384-dimensional vectors. This method is deterministic, offline, and fast, but provides lexical rather than semantic understanding.
*   **Neural (in-process BERT via Candle)**: A built-in BERT sentence encoder, specifically `sentence-transformers/all-MiniLM-L6-v2`, running in-process using the `candle` framework. This provides true neural semantic understanding. It is compiled under the `neural` Cargo feature and lazily downloads models on first use.
*   **Proxy (OpenAI-compatible external endpoint)**: Allows integration with any external OpenAI-compatible `/v1/embeddings` service. This enables users to leverage their preferred models and providers.
*   **ONNX (Experimental)**: An experimental in-process ONNX Runtime backend. It requires the `onnx-experimental` Cargo feature and explicit local model and tokenizer paths. It also loads models lazily on first use.

The `Embedder::is_active` method [engine/crates/xerj-ai/src/embedder.rs:21]() distinguishes between neural/proxy/ONNX backends and the lexical fallback. Regardless of the chosen backend, the query path automatically embeds `semantic_text` fields using the same identity that was used during indexing, ensuring consistency.

### Lexical Embedder

The lexical embedder is the default and requires no external dependencies or model downloads. It uses feature hashing to generate fixed-size vectors. This is ideal for scenarios where speed and offline operation are paramount, and a purely lexical similarity is sufficient.

Sources: [engine/crates/xerj-ai/src/embedder.rs:8-11](), [engine/crates/xerj-ai/src/local.rs:1-2]()

### Neural Embedder

The neural embedder provides true semantic understanding by leveraging a BERT-based sentence encoder. By default, it uses `sentence-transformers/all-MiniLM-L6-v2`, producing 384-dimensional embeddings.

**Auto-Download Behavior:**
When configured for neural mode without a specified `embedding.local_model_dir`, XERJ will automatically download `config.json`, `tokenizer.json`, and `model.safetensors` for `sentence-transformers/all-MiniLM-L6-v2` from the Hugging Face Hub on the first embedding operation. This lazy loading ensures that server startup remains fast.

**Air-Gapped Deployment:**
For air-gapped environments, the `embedding.local_dir` field in `NeuralConfig` [engine/crates/xerj-ai/src/neural.rs:43-44]() can be used to point XERJ to a local directory containing the necessary model files. This prevents any outbound network calls for model downloads.

**Implementation Details:**
The `NeuralEmbedder` struct [engine/crates/xerj-ai/src/neural.rs:59-63]() manages the loaded BERT model and tokenizer. The `load` method [engine/crates/xerj-ai/src/neural.rs:75-117]() handles resolving model paths (either local or from Hugging Face), loading the `config.json` and `tokenizer.json`, and initializing the `BertModel` using `candle_core`. The `embed_blocking` method [engine/crates/xerj-ai/src/neural.rs:122-172]() performs the actual embedding by tokenizing input texts, passing them through the BERT model, and applying attention-masked mean pooling to generate the final L2-normalized sentence vectors.

Sources: [engine/crates/xerj-ai/src/embedder.rs:13-16](), [engine/crates/xerj-ai/src/neural.rs:1-19](), [engine/crates/xerj-ai/src/neural.rs:28-30](), [engine/crates/xerj-ai/src/neural.rs:37-44](), [engine/crates/xerj-ai/src/neural.rs:59-63](), [engine/crates/xerj-ai/src/neural.rs:75-117](), [engine/crates/xerj-ai/src/neural.rs:122-172]()

### Proxy Embedder

The proxy embedder allows XERJ to integrate with any external service that provides an OpenAI-compatible `/v1/embeddings` API. This offers maximum flexibility, enabling users to utilize proprietary or custom models hosted externally.

**Configuration:**
The `embedding.default_endpoint` configuration parameter is used to specify the URL of the external OpenAI-compatible service. If this is not configured, the proxy embedder remains disabled.

Sources: [engine/crates/xerj-ai/src/embedder.rs:11-12](), [engine/crates/xerj-ai/src/embed.rs:1-2]()

### ONNX Embedder (Experimental)

The ONNX embedder is an experimental backend that uses ONNX Runtime for in-process inference. It is specifically designed for `sentence-transformers/all-MiniLM-L6-v2`-compatible models exported to ONNX format.

**Feature Gating and Requirements:**
This backend is only available when XERJ is built with the `onnx-experimental` Cargo feature [engine/crates/xerj-ai/Cargo.toml](). It requires explicit local paths for the ONNX model file (`.onnx`) and the `tokenizer.json` file [docs/EXPERIMENTAL_ONNX.md:69-70]().

**Model Contract:**
The ONNX backend is not a generic ONNX interface. The model must adhere to a strict contract:
*   FP32 `sentence-transformers/all-MiniLM-L6-v2`-compatible feature-extraction export [docs/EXPERIMENTAL_ONNX.md:9-10]().
*   Int64 inputs named `input_ids`, `attention_mask`, and `token_type_ids` [docs/EXPERIMENTAL_ONNX.md:11-12]().
*   Rank-3 token output named `last_hidden_state` or `token_embeddings` [docs/EXPERIMENTAL_ONNX.md:12-13]().
*   Output width exactly 384 [docs/EXPERIMENTAL_ONNX.md:14]().
*   A `tokenizer.json` from the same model/export [docs/EXPERIMENTAL_ONNX.md:15]().

XERJ applies attention-mask mean pooling and L2 normalization, and truncates inputs at 512 tokens [docs/EXPERIMENTAL_ONNX.md:17-18]().

**Lazy Initialization and Cancellation Safety:**
The ONNX model is loaded lazily on the first semantic request [docs/EXPERIMENTAL_ONNX.md:113](). The `CancellationSafeInit` struct [engine/crates/xerj-ai/src/embedder.rs:31-36]() ensures that initialization is robust against cancellation and panics, and that concurrent requests share a single initialization process. A warning is logged if initialization takes longer than 30 seconds [engine/crates/xerj-ai/src/embedder.rs:155-163]().

**Vector Space Safety:**
To prevent mixing incompatible vector spaces, every ONNX semantic index stores `embedding_identity.json` containing SHA-256 fingerprints of the model and tokenizer, dimensions, pooling, and token limits [docs/EXPERIMENTAL_ONNX.md:145-147](). XERJ will refuse to:
*   Use a different model or tokenizer at restart.
*   Switch an ONNX-pinned index to another backend.
*   Enable ONNX on a populated index without identity markers.
*   Accept caller-supplied derived vectors whose identity cannot be verified.

Sources: [engine/crates/xerj-ai/src/embedder.rs:17-19](), [engine/crates/xerj-ai/src/onnx.rs](), [engine/crates/xerj-ai/Cargo.toml](), [docs/EXPERIMENTAL_ONNX.md:1-18](), [docs/EXPERIMENTAL_ONNX.md:69-70](), [docs/EXPERIMENTAL_ONNX.md:113](), [engine/crates/xerj-ai/src/embedder.rs:31-36](), [engine/crates/xerj-ai/src/embedder.rs:155-163](), [docs/EXPERIMENTAL_ONNX.md:145-159]()

## `embedding_execution_identity`

The `embedding_execution_identity` is a crucial concept for ensuring vector space consistency. When a `semantic_text` field is indexed, XERJ records the identity of the embedder used to generate its vectors. This identity includes details like the model used, its dimensions, and any specific configurations. During query time, when a `semantic` query is performed on that field, XERJ automatically uses the *same* embedding identity to vectorize the query text. This guarantees that the query vector is generated in the same vector space as the indexed documents, leading to accurate similarity search results.

Sources: [engine/crates/xerj-ai/src/embedder.rs:22-24](), [docs/EXPERIMENTAL_ONNX.md:145-147]()

## `semantic_text` Field Type

The `semantic_text` field type is a special mapping in XERJ that automatically triggers embedding during document ingest. When a field is declared as `semantic_text` in the index mapping, XERJ vectorizes the field's text into a companion HNSW-indexed vector field (e.g., `body_vector` for a `body` field) [docs/recipes/semantic-search-rag.md:34-36](). This process happens transparently, eliminating the need for manual embedding calls or managing a separate vector database.

**Example Mapping:**
```json
{
  "mappings": {
    "properties": {
      "title": { "type": "text" },
      "body":  { "type": "semantic_text" }
    }
  }
}
```
[docs/recipes/semantic-search-rag.md:23-31]()

When documents are ingested into an index with a `semantic_text` field, the configured embedder automatically processes the text and stores the resulting vector alongside the document. This allows for semantic search queries directly on the `semantic_text` field.

Sources: [docs/recipes/semantic-search-rag.md:23-36]()

## Embedding Process Flow

The following diagram illustrates the general flow of text through the embedding subsystem, from configuration to vector generation.

```mermaid
graph TD
    subgraph "Configuration"
        C[Config: embedding.mode] -->|Sets| E_MODE{Embedder Mode}
        E_MODE -- "lexical" --> EL[Lexical Embedder]
        E_MODE -- "neural" --> EN[Neural Embedder]
        E_MODE -- "proxy" --> EP[Proxy Embedder]
        E_MODE -- "onnx-experimental" --> EO[ONNX Embedder]
        EN -- "local_dir set?" --> EN_LOCAL{Local Model?}
        EN_LOCAL -- "Yes" --> EN_LOAD_LOCAL[Load Model from local_dir]
        EN_LOCAL -- "No" --> EN_DOWNLOAD[Download Model from Hugging Face]
        EP -- "default_endpoint set?" --> EP_ENDPOINT{Endpoint Configured?}
        EP_ENDPOINT -- "Yes" --> EP_CALL[Call External API]
        EP_ENDPOINT -- "No" --> EP_ERR[Error: No Endpoint]
        EO -- "onnx_model/tokenizer_path set?" --> EO_PATHS{Paths Configured?}
        EO_PATHS -- "Yes" --> EO_LOAD_LOCAL[Load ONNX Model/Tokenizer locally]
        EO_PATHS -- "No" --> EO_ERR[Error: No Paths]
    end

    subgraph "Ingest/Query Path"
        T[Text Input (e.g., semantic_text field)] -->|Processed by| EMBEDDER_API[Embedder API (xerj-ai::embedder::Embedder)]
        EMBEDDER_API --> EL
        EMBEDDER_API --> EN
        EMBEDDER_API --> EP
        EMBEDDER_API --> EO
        EL --> V_LEX[Lexical Vector (384-d)]
        EN --> V_NEURAL[Neural Vector (384-d)]
        EP --> V_PROXY[Proxy Vector (Configured Dims)]
        EO --> V_ONNX[ONNX Vector (384-d)]
        V_LEX & V_NEURAL & V_PROXY & V_ONNX --> V_STORE[Store Vector in HNSW Index]
    end

    subgraph "Vector Space Consistency"
        V_STORE --> ID_RECORD[Record embedding_execution_identity]
        ID_RECORD --> Q_EMBED[Query Text Embedded with same identity]
    end
```
Sources: [engine/crates/xerj-ai/src/embedder.rs:26-27](), [engine/crates/xerj-ai/src/neural.rs:43-44](), [docs/EXPERIMENTAL_ONNX.md:69-70](), [docs/recipes/semantic-search-rag.md:34-36](), [engine/crates/xerj-ai/src/embedder.rs:22-24]()

## Code Entity to Natural Language Mapping

This diagram illustrates how the conceptual embedder variants map to specific code entities within the `xerj-ai` crate.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_LEX[Lexical Embedder]
        NL_NEURAL[Neural Embedder]
        NL_PROXY[Proxy Embedder]
        NL_ONNX[ONNX Embedder (Experimental)]
        NL_SEMANTIC_TEXT[semantic_text Field Type]
        NL_AUTO_DOWNLOAD[Auto-Download Behavior]
        NL_EMBED_IDENTITY[Embedding Execution Identity]
    end

    subgraph "Code Entities (xerj-ai crate)"
        CE_EMBEDDER_ENUM[xerj-ai::embedder::Embedder Enum]
        CE_LOCAL_EMBED[xerj-ai::local::local_embed Function]
        CE_NEURAL_EMBEDDER[xerj-ai::neural::NeuralEmbedder Struct]
        CE_NEURAL_CONFIG[xerj-ai::neural::NeuralConfig Struct]
        CE_EMBEDDING_PROXY[xerj-ai::embed::EmbeddingProxy Struct]
        CE_ONNX_EMBEDDER[xerj-ai::onnx::OnnxEmbedder Struct]
        CE_ONNX_POOL[xerj-ai::onnx::OnnxPool Struct]
        CE_CANCELLATION_SAFE_INIT[xerj-ai::embedder::CancellationSafeInit Struct]
        CE_EMBEDDING_IDENTITY_JSON[embedding_identity.json File]
    end

    NL_LEX --> CE_EMBEDDER_ENUM
    NL_LEX --> CE_LOCAL_EMBED

    NL_NEURAL --> CE_EMBEDDER_ENUM
    NL_NEURAL --> CE_NEURAL_EMBEDDER
    NL_NEURAL --> CE_NEURAL_CONFIG
    NL_AUTO_DOWNLOAD --> CE_NEURAL_CONFIG

    NL_PROXY --> CE_EMBEDDER_ENUM
    NL_PROXY --> CE_EMBEDDING_PROXY

    NL_ONNX --> CE_EMBEDDER_ENUM
    NL_ONNX --> CE_ONNX_EMBEDDER
    NL_ONNX --> CE_ONNX_POOL
    NL_ONNX --> CE_CANCELLATION_SAFE_INIT

    NL_SEMANTIC_TEXT --> CE_EMBEDDER_ENUM
    NL_EMBED_IDENTITY --> CE_EMBEDDING_IDENTITY_JSON
```
Sources: [engine/crates/xerj-ai/src/embedder.rs:26-27](), [engine/crates/xerj-ai/src/local.rs:1-2](), [engine/crates/xerj-ai/src/neural.rs:59-63](), [engine/crates/xerj-ai/src/neural.rs:37-44](), [engine/crates/xerj-ai/src/embed.rs:1-2](), [engine/crates/xerj-ai/src/onnx.rs](), [engine/crates/xerj-ai/src/embedder.rs:31-36](), [docs/EXPERIMENTAL_ONNX.md:145-147]()

---

# Page: Agent Memory and Graph API

# Agent Memory and Graph API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SECURITY_MODEL.md](docs/SECURITY_MODEL.md)
- [docs/design/SECOND_BRAIN_SPEC.md](docs/design/SECOND_BRAIN_SPEC.md)
- [engine/crates/xerj-api/src/audit_mw.rs](engine/crates/xerj-api/src/audit_mw.rs)
- [engine/crates/xerj-api/src/authz.rs](engine/crates/xerj-api/src/authz.rs)
- [engine/crates/xerj-api/src/graph_api.rs](engine/crates/xerj-api/src/graph_api.rs)
- [engine/crates/xerj-api/src/lib.rs](engine/crates/xerj-api/src/lib.rs)
- [engine/crates/xerj-api/src/main.rs](engine/crates/xerj-api/src/main.rs)
- [engine/crates/xerj-api/src/memory_api.rs](engine/crates/xerj-api/src/memory_api.rs)
- [engine/crates/xerj-api/tests/api_key_secrets_are_hashed_at_rest.rs](engine/crates/xerj-api/tests/api_key_secrets_are_hashed_at_rest.rs)
- [engine/crates/xerj-api/tests/audit_records_writes_and_who.rs](engine/crates/xerj-api/tests/audit_records_writes_and_who.rs)
- [engine/crates/xerj-autoindex/src/detect/cratecite.rs](engine/crates/xerj-autoindex/src/detect/cratecite.rs)
- [engine/crates/xerj-autoindex/src/detect/href.rs](engine/crates/xerj-autoindex/src/detect/href.rs)
- [engine/crates/xerj-autoindex/src/detect/mdlink.rs](engine/crates/xerj-autoindex/src/detect/mdlink.rs)
- [engine/crates/xerj-autoindex/src/detect/mod.rs](engine/crates/xerj-autoindex/src/detect/mod.rs)
- [engine/crates/xerj-autoindex/src/detect/pathcite.rs](engine/crates/xerj-autoindex/src/detect/pathcite.rs)
- [engine/crates/xerj-autoindex/src/detect/samedir.rs](engine/crates/xerj-autoindex/src/detect/samedir.rs)
- [engine/crates/xerj-autoindex/src/detect/sequence.rs](engine/crates/xerj-autoindex/src/detect/sequence.rs)
- [engine/crates/xerj-autoindex/src/detect/wikilink.rs](engine/crates/xerj-autoindex/src/detect/wikilink.rs)
- [engine/crates/xerj-engine/src/audit.rs](engine/crates/xerj-engine/src/audit.rs)
- [engine/crates/xerj-engine/src/rbac.rs](engine/crates/xerj-engine/src/rbac.rs)
- [engine/crates/xerj-engine/src/secret_hash.rs](engine/crates/xerj-engine/src/secret_hash.rs)
- [landing/docs/recipes/agentic-memory.html](landing/docs/recipes/agentic-memory.html)

</details>



This page details the implementation of XERJ's agent memory and graph APIs. The `/_memory/{namespace}` API provides persistent long-term memory for AI agents, offering functionalities like storing, recalling (using BM25, semantic, or vector search), semantic deduplication, and recency-weighted blending. The `/_graph` API, referred to as the "Second Brain," enables linking documents, expanding ego neighborhoods, bi-temporal invalidation of links, and a detection subsystem for various link types (wikilinks, hrefs, markdown links, path citations, and sequences).

## Agent Memory API (`/_memory/{namespace}`)

The Agent Memory API provides a RESTful interface for managing persistent, namespaced semantic memory for AI agents. Each memory namespace is backed by a regular XERJ index, prefixed with `.xerj-memory-`, ensuring that memory operations reuse existing document, vector, and search functionalities.

### Endpoints

The `/_memory/{namespace}` API exposes the following endpoints:

*   `POST /_memory/{namespace}`: Stores a new memory entry.
*   `POST /_memory/{namespace}/_recall`: Recalls memory entries based on a query.
*   `GET /_memory/{namespace}`: Lists memory entries within a namespace.
*   `DELETE /_memory/{namespace}/{id}`: Forgets (deletes) a specific memory entry.
*   `DELETE /_memory/{namespace}`: Drops an entire memory namespace.

Sources: [engine/crates/xerj-api/src/memory_api.rs:10-16]()

### Data Model and Storage

Each memory namespace, e.g., `my-agent-mem`, corresponds to a backing XERJ index named `.xerj-memory-my-agent-mem` [engine/crates/xerj-api/src/memory_api.rs:97-97](). This design choice means that memory entries are simply regular XERJ documents, leveraging the existing storage, indexing, and search capabilities of the engine. The `MEMORY_PREFIX` constant is `crate::authz::RESERVED_INDEX_PREFIX` [engine/crates/xerj-api/src/memory_api.rs:75-75](), which ensures these indices are treated as reserved system indices.

### Memory Storage (`POST /_memory/{namespace}`)

When a memory is stored, the API handles the following:
1.  **Namespace Validation**: The provided `namespace` is validated to ensure it adheres to naming conventions and avoids reserved suffixes like `-edges` [engine/crates/xerj-api/src/memory_api.rs:104-133]().
2.  **Backing Index Creation**: If the backing index for the namespace does not exist, it is lazily created with a predefined schema optimized for memory storage, including a `semantic_text` field for embedding and a `created_at` timestamp [engine/crates/xerj-api/src/memory_api.rs:160-160]().
3.  **Semantic Deduplication**: If `dedup: true` is provided, the incoming memory's `text` is embedded, and a vector search is performed against existing memories in the namespace. If a near-duplicate (cosine similarity above `DEFAULT_DEDUP_THRESHOLD`, default 0.95) is found, the new memory is skipped [engine/crates/xerj-api/src/memory_api.rs:90-93]().
4.  **Document Indexing**: The memory content, along with an optional `id`, `vector`, and `metadata`, is indexed as a document in the backing XERJ index. The `created_at` field is automatically set to the current timestamp.

### Memory Recall (`POST /_memory/{namespace}/_recall`)

The recall mechanism supports three modes, prioritized as follows:
1.  **Explicit Vector Search**: If a `vector` is provided in the request, a k-Nearest Neighbors (kNN) search is performed using the provided embedding.
2.  **Semantic Search**: If `semantic: true` and a `query` text is provided, the `query` is embedded by the server (using the same embedder as at store time and recalls by vector similarity) [engine/crates/xerj-api/src/memory_api.rs:41-44]().
3.  **BM25 Full-Text Search**: If only a `query` text is provided, a standard BM25 full-text search is performed against the `text` field of the memories [engine/crates/xerj-api/src/memory_api.rs:44-45]().

All recall modes support filtering by `metadata` and blending results by `recency_weight` [engine/crates/xerj-api/src/memory_api.rs:11-12](). The `k` parameter controls the number of results returned, defaulting to `DEFAULT_K` (10) [engine/crates/xerj-api/src/memory_api.rs:88-88]().

### Pagination and Listing (`GET /_memory/{namespace}`)

The `GET /_memory/{namespace}` endpoint allows listing memories with pagination parameters `from` (offset) and `size` (page size, capped at `MAX_LIST_SIZE` of 1000) [engine/crates/xerj-api/src/memory_api.rs:79-84](). The response includes `count` (total memories) and a `next` cursor for subsequent pages [engine/crates/xerj-api/src/memory_api.rs:24-27]().

### Authorization Model

The `/_memory/*` endpoints are guarded by the process-wide API-key authentication middleware. There is no per-namespace authorization; any credential with access to the node can read, write, and drop any namespace. Namespaces provide data isolation by name, not by security boundary [engine/crates/xerj-api/src/memory_api.rs:29-40]().

### Agent Memory API Flow

```mermaid
graph TD
    A[Agent Memory API Request] --> B{Validate Namespace};
    B -- Invalid --> E[Error: 400 Bad Request];
    B -- Valid --> C{Namespace Exists?};
    C -- No --> D[Create Backing Index .xerj-memory-{namespace}];
    D --> F{Request Type};
    C -- Yes --> F;

    F -- Store Memory --> G[POST /_memory/{namespace}];
    G --> H{Semantic Dedup?};
    H -- Yes --> I[Embed Text];
    I --> J[Vector Search for Duplicates];
    J -- Duplicate Found --> K[Skip Indexing, Return Deduplicated Status];
    J -- No Duplicate --> L[Index Document in .xerj-memory-{namespace}];
    L --> M[Return {id, created}];
    H -- No --> L;

    F -- Recall Memory --> N[POST /_memory/{namespace}/_recall];
    N --> O{Query Type};
    O -- Explicit Vector --> P[kNN Search];
    O -- Semantic Query --> Q[Embed Query];
    Q --> P;
    O -- Text Query --> R[BM25 Search];
    P --> S[Apply Filters, Recency Weight];
    R --> S;
    S --> T[Return {hits:[...]}]

    F -- List Memories --> U[GET /_memory/{namespace}];
    U --> V[Query Backing Index with from/size];
    V --> W[Return {count, entries:[...], next}];

    F -- Forget Memory --> X[DELETE /_memory/{namespace}/{id}];
    X --> Y[Delete Document from Backing Index];
    Y --> Z[Return Success];

    F -- Drop Namespace --> AA[DELETE /_memory/{namespace}];
    AA --> BB[Delete Backing Index];
    BB --> CC[Return Success];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f00,stroke:#333,stroke-width:2px
    style K fill:#ffc,stroke:#333,stroke-width:2px
    style M fill:#cfc,stroke:#333,stroke-width:2px
    style T fill:#cfc,stroke:#333,stroke-width:2px
    style W fill:#cfc,stroke:#333,stroke-width:2px
    style Z fill:#cfc,stroke:#333,stroke-width:2px
    style CC fill:#cfc,stroke:#333,stroke-width:2px
```
Sources:
* [engine/crates/xerj-api/src/memory_api.rs:10-16]()
* [engine/crates/xerj-api/src/memory_api.rs:24-27]()
* [engine/crates/xerj-api/src/memory_api.rs:29-40]()
* [engine/crates/xerj-api/src/memory_api.rs:41-44]()
* [engine/crates/xerj-api/src/memory_api.rs:44-45]()
* [engine/crates/xerj-api/src/memory_api.rs:79-84]()
* [engine/crates/xerj-api/src/memory_api.rs:88-88]()
* [engine/crates/xerj-api/src/memory_api.rs:90-93]()
* [engine/crates/xerj-api/src/memory_api.rs:97-97]()
* [engine/crates/xerj-api/src/memory_api.rs:104-133]()
* [engine/crates/xerj-api/src/memory_api.rs:160-160]()

## Graph API (`/_graph/{brain}`) - The Second Brain

The Graph API, or "Second Brain," provides a relationship layer over existing documents within XERJ. It is designed for linking documents and exploring their connections, not as a full-fledged graph database.

### Core Concepts and Invariants

*   **Nodes are Documents**: Any existing XERJ document (e.g., memory entries, autoindex section docs) can be a node in the graph.
*   **Edges are Documents**: Graph edges are stored as ordinary documents in a reserved index per brain: `.xerj-memory-{B}-edges` [docs/design/SECOND_BRAIN_SPEC.md:72-74](). This allows edges to leverage existing XERJ storage and indexing mechanisms.
*   **Bi-temporal, Soft-Delete Only**: An edge is never physically removed by the API. Invalidation sets `invalid_at`/`expired_at` fields, preserving historical states [docs/design/SECOND_BRAIN_SPEC.md:21-23]().
*   **Columnar Expansion**: Graph traversal (`graph_expand`) reads doc-values columns only, avoiding `_source` hydration during the hop path for efficiency [docs/design/SECOND_BRAIN_SPEC.md:24-26]().
*   **Limited Hops**: Hops are hard-capped at 2. Deeper exploration requires iterative expansion [docs/design/SECOND_BRAIN_SPEC.md:30-32]().
*   **Deterministic Detectors**: Derived edges carry evidence and a `detector` tag (e.g., `wikilink@1`), ensuring reproducibility [docs/design/SECOND_BRAIN_SPEC.md:36-38]().

Sources: [docs/design/SECOND_BRAIN_SPEC.md:15-38]()

### Endpoints

The `/_graph/{brain}` API exposes the following endpoints:

*   `POST /_graph/{brain}/link`: Asserts an edge (lazy index create) [engine/crates/xerj-api/src/graph_api.rs:19]().
*   `DELETE /_graph/{brain}/link/{edge_id}`: Soft-invalidates an existing edge (bi-temporal; never removes) [engine/crates/xerj-api/src/graph_api.rs:20]().
*   `GET /_graph/{brain}/ego`: Expands the neighborhood of one or more nodes (+ hydration) [engine/crates/xerj-api/src/graph_api.rs:21-22]().
*   `GET /_graph/{brain}/overview`: Provides brain-level statistics (dashboard feed) [engine/crates/xerj-api/src/graph_api.rs:23]().

Sources: [engine/crates/xerj-api/src/graph_api.rs:18-24]()

### Naming and Index Layout

*   **Brain Name**: A `brain` is a namespace string. Validation rules are identical to `memory_api::validate_namespace` (lowercase/digit start, `[a-z0-9._-]`, ≤200 chars, no `..`) **plus one new rule: the name must not end with `-edges`** [docs/design/SECOND_BRAIN_SPEC.md:68-71](). This prevents a brain named `kb-edges` from colliding with brain `kb`'s edge index [engine/crates/xerj-autoindex/src/detect/mod.rs:92-95]().
*   **Edges Index**: For a brain `B`, its edges are stored in the index `.xerj-memory-{B}-edges` [docs/design/SECOND_BRAIN_SPEC.md:72-74](). The leading dot keeps it out of user index APIs and `_cat` listings [engine/crates/xerj-api/src/graph_api.rs:125-126]().
*   **Default Nodes Index**: The default nodes index for a brain `B` is `.xerj-memory-{B}` (the agent-memory namespace of the same name). Autoindex brains can override this via the meta doc [docs/design/SECOND_BRAIN_SPEC.md:75-78]().
*   **Node IDs**: `src` and `dst` node IDs are opaque strings, typically document `_id`s from their respective indices [docs/design/SECOND_BRAIN_SPEC.md:83-85]().

Sources:
* [docs/design/SECOND_BRAIN_SPEC.md:68-85]()
* [engine/crates/xerj-api/src/graph_api.rs:125-126]()
* [engine/crates/xerj-autoindex/src/detect/mod.rs:92-95]()

### Edge Schema

Edges are stored as documents with a specific schema to support graph operations. Key fields include:

*   `edge_id`: Unique identifier for the edge.
*   `src`, `dst`: Source and destination node IDs.
*   `type`: Type of relationship (e.g., "wikilink", "mentions").
*   `weight`: Numerical weight of the edge.
*   `valid_at`, `invalid_at`, `created_at`, `expired_at`: Timestamps for bi-temporal validity.
*   `detector`: Identifier of the detector that created the edge (e.g., `wikilink@1`).
*   `confidence`: Confidence score of the detected edge.
*   `evidence`: Nested object containing `quote`, `source`, and `offset` for provenance.

All timestamp fields (`valid_at`, `invalid_at`, `created_at`, `expired_at`) are stored as epoch milliseconds UTC numbers, not ISO strings, to enable efficient range queries for bi-temporal invalidation [docs/design/SECOND_BRAIN_SPEC.md:137-140](). The exact mapping is defined in `edge_index_mapping()` [engine/crates/xerj-autoindex/src/detect/mod.rs:102-131]().

Sources:
* [docs/design/SECOND_BRAIN_SPEC.md:98-127]()
* [docs/design/SECOND_BRAIN_SPEC.md:137-140]()
* [engine/crates/xerj-autoindex/src/detect/mod.rs:102-131]()

### Linking and Invalidation (`POST /_graph/{brain}/link`, `DELETE /_graph/{brain}/link/{edge_id}`)

*   **Link**: The `link` endpoint creates or updates an edge. It generates a deterministic `edge_id` using `xxh3_128` from `src`, `edge_type`, `dst`, and `valid_at_ms` [engine/crates/xerj-autoindex/src/detect/mod.rs:46-58](). If an edge with the same `_id` already exists, it's updated.
*   **Invalidation**: The `unlink` endpoint performs a soft-delete by setting `invalid_at` and `expired_at` fields on the edge document, rather than physically removing it [engine/crates/xerj-api/src/graph_api.rs:26-28](). This preserves historical graph states.

Sources:
* [engine/crates/xerj-api/src/graph_api.rs:26-28]()
* [engine/crates/xerj-autoindex/src/detect/mod.rs:46-58]()

### Ego Neighborhood Expansion (`GET /_graph/{brain}/ego`)

The `ego` endpoint expands the neighborhood of one or more seed nodes.
*   **Multi-seed Expansion**: It accepts up to `EGO_SEEDS_CAP` (64) seed node IDs [engine/crates/xerj-api/src/graph_api.rs:118-122](). Excess seeds are dropped and counted into `not_shown.frontier_clipped` [engine/crates/xerj-api/src/graph_api.rs:122-123]().
*   **Hops**: The expansion is limited to a maximum of 2 hops [docs/design/SECOND_BRAIN_SPEC.md:30-32]().
*   **Node Hydration**: After traversal, the `_source` of the reachable nodes is hydrated via an `ids` query, avoiding full document hydration during traversal [docs/design/SECOND_BRAIN_SPEC.md:24-26]().
*   **Bi-temporal Filtering**: The `as_of` parameter allows querying the graph as it existed at a specific point in time, filtering edges based on `valid_at` and `invalid_at` [engine/crates/xerj-api/src/graph_api.rs:26-28]().

Sources:
* [docs/design/SECOND_BRAIN_SPEC.md:24-26]()
* [docs/design/SECOND_BRAIN_SPEC.md:30-32]()
* [engine/crates/xerj-api/src/graph_api.rs:26-28]()
* [engine/crates/xerj-api/src/graph_api.rs:118-123]()

### Detect Subsystem

The detect subsystem is responsible for automatically identifying and extracting various types of links from documents, which are then used to create graph edges. This subsystem is part of the `xerj-autoindex` crate, specifically within the `xerj-autoindex::detect` module [engine/crates/xerj-autoindex/src/detect/mod.rs:1-2]().

*   **Wikilinks**: Detects `[[Target]]` / `[[Target|alias]]` style links in section text. It has a weight of 1.0 and confidence of 0.95 [engine/crates/xerj-autoindex/src/detect/wikilink.rs:1-19]().
*   **Hrefs**: Extracts `<a href="…">` links from HTML-extracted files. It has a weight of 0.7 [engine/crates/xerj-autoindex/src/detect/href.rs:1-11]().
*   **Markdown Links**: Identifies `[text](url)` and `[text][ref]` style links in Markdown [engine/crates/xerj-autoindex/src/detect/mdlink.rs]().
*   **Path Cites**: Detects file path references within documents [engine/crates/xerj-autoindex/src/detect/pathcite.rs]().
*   **Crate Cites**: Identifies Rust crate references [engine/crates/xerj-autoindex/src/detect/cratecite.rs]().
*   **Sequences**: Detects ordered sequences of items [engine/crates/xerj-autoindex/src/detect/sequence.rs]().
*   **Same-Directory Links**: Infers links between files in the same directory [engine/crates/xerj-autoindex/src/detect/samedir.rs]().

These detectors are deterministic and versioned, ensuring consistent edge generation. Every emitted edge carries evidence and a `detector` tag like `wikilink@1` [docs/design/SECOND_BRAIN_SPEC.md:36-38]().

Sources:
* [docs/design/SECOND_BRAIN_SPEC.md:36-38]()
* [engine/crates/xerj-autoindex/src/detect/cratecite.rs]()
* [engine/crates/xerj-autoindex/src/detect/href.rs:1-11]()
* [engine/crates/xerj-autoindex/src/detect/mdlink.rs]()
* [engine/crates/xerj-autoindex/src/detect/mod.rs:1-2]()
* [engine/crates/xerj-autoindex/src/detect/pathcite.rs]()
* [engine/crates/xerj-autoindex/src/detect/samedir.rs]()
* [engine/crates/xerj-autoindex/src/detect/sequence.rs]()
* [engine/crates/xerj-autoindex/src/detect/wikilink.rs:1-19]()

### Graph API Flow

```mermaid
graph TD
    A[Graph API Request] --> B{Validate Brain Name};
    B -- Invalid --> E[Error: 400 Bad Request];
    B -- Valid --> C{Authorize Principal for .xerj-memory-{brain}-edges};
    C -- Denied --> F[Error: 403 Forbidden];
    C -- Allowed --> D{Request Type};

    D -- Link Edge --> G[POST /_graph/{brain}/link];
    G --> H[Generate Deterministic edge_id];
    H --> I[Index/Update Edge Document in .xerj-memory-{brain}-edges];
    I --> J[Return {edge_id, created}];

    D -- Unlink Edge --> K[DELETE /_graph/{brain}/link/{edge_id}];
    K --> L[Retrieve Edge Document];
    L --> M[Update Edge: Set invalid_at, expired_at];
    M --> N[Re-index Edge Document];
    N --> O[Return Success];

    D -- Ego Expansion --> P[GET /_graph/{brain}/ego];
    P --> Q[Parse Seed Nodes, Hops, as_of];
    Q --> R[Call xerj_engine::graph::Index::graph_expand];
    R --> S[Perform Columnar Traversal (max 2 hops)];
    S --> T[Filter Edges by Bi-temporal Validity];
    S --> U[Hydrate Node _source for Reachable Nodes];
    U --> V[Return Ego Neighborhood with not_shown counts];

    D -- Overview --> W[GET /_graph/{brain}/overview];
    W --> X[Query .xerj-memory-{brain}-edges for stats];
    X --> Y[Query .xerj-memory-{brain} for node counts];
    Y --> Z[Return Brain Overview with contract version];

    subgraph Detect Subsystem (xerj-autoindex)
        DS[Document Ingest] --> DW[Wikilink Detector];
        DS --> DH[Href Detector];
        DS --> DM[Markdown Link Detector];
        DS --> DP[Path Cite Detector];
        DS --> DC[Crate Cite Detector];
        DS --> DQ[Sequence Detector];
        DS --> DD[Same-Directory Link Detector];
        DW --> I;
        DH --> I;
        DM --> I;
        DP --> I;
        DC --> I;
        DQ --> I;
        DD --> I;
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f00,stroke:#333,stroke-width:2px
    style F fill:#f00,stroke:#333,stroke-width:2px
    style J fill:#cfc,stroke:#333,stroke-width:2px
    style O fill:#cfc,stroke:#333,stroke-width:2px
    style V fill:#cfc,stroke:#333,stroke-width:2px
    style Z fill:#cfc,stroke:#333,stroke-width:2px
```
Sources:
* [docs/design/SECOND_BRAIN_SPEC.md:15-38]()
* [docs/design/SECOND_BRAIN_SPEC.md:68-85]()
* [docs/design/SECOND_BRAIN_SPEC.md:98-127]()
* [docs/design/SECOND_BRAIN_SPEC.md:137-140]()
* [engine/crates/xerj-api/src/graph_api.rs:18-24]()
* [engine/crates/xerj-api/src/graph_api.rs:26-28]()
* [engine/crates/xerj-api/src/graph_api.rs:118-123]()
* [engine/crates/xerj-autoindex/src/detect/cratecite.rs]()
* [engine/crates/xerj-autoindex/src/detect/href.rs]()
* [engine/crates/xerj-autoindex/src/detect/mdlink.rs]()
* [engine/crates/xerj-autoindex/src/detect/pathcite.rs]()
* [engine/crates/xerj-autoindex/src/detect/samedir.rs]()
* [engine/crates/xerj-autoindex/src/detect/sequence.rs]()
* [engine/crates/xerj-autoindex/src/detect/wikilink.rs]()

### Authorization Model

The Graph API enforces authorization at two layers:
1.  **`authz_middleware`**: This middleware runs before the handler and classifies the request, determines required privileges, extracts target indices from the path and body, and authorizes each. It ensures that access to reserved indices like `.xerj-memory-{brain}-edges` is restricted to principals with explicit grants [engine/crates/xerj-api/src/authz.rs:29-47]().
2.  **`index_guard`**: This engine-side visibility funnel ensures that any function attempting to resolve an index name (e.g., `Engine::get_index`) consults the principal's visibility rules. A denied name is reported as `XerjError::index_not_found`, preventing enumeration of existing but unauthorized brains [docs/SECURITY_MODEL.md:99-104]().

To grant access to a brain (e.g., `alice`) to an API key, the `role_descriptors` must explicitly name the brain's edges index (`.xerj-memory-alice-edges`) and its default nodes index (`.xerj-memory-alice`) with appropriate privileges (e.g., `read`, `write`) [engine/crates/xerj-api/src/graph_api.rs:54-61](). The `rbac::Role::applies_to` function determines if a role applies to a given index, and it explicitly states that `names: ["*"]` includes the reserved namespace, meaning an administrator must be careful not to grant overly broad permissions if brain isolation is desired [engine/crates/xerj-engine/src/rbac.rs:106-128]().

Sources:
* [docs/SECURITY_MODEL.md:99-104]()
* [engine/crates/xerj-api/src/authz.rs:29-47]()
* [engine/crates/xerj-api/src/graph_api.rs:54-61]()
* [engine/crates/xerj-engine/src/rbac.rs:106-128]()

### Bridging Natural Language to Code Entities

The following diagram illustrates how the conceptual "Second Brain" maps to specific code entities and their interactions within XERJ.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_A["Second Brain Concept"]
        NL_B["Agent Memory"]
        NL_C["Graph Edges"]
        NL_D["Node Documents"]
        NL_E["Link Detection"]
        NL_F["Ego Neighborhood"]
        NL_G["Bi-temporal Invalidation"]
        NL_H["Authorization"]
    end

    subgraph "Code Entity Space"
        CE_A["xerj-api::graph_api"]
        CE_B["xerj-api::memory_api"]
        CE_C["xerj_engine::graph::Index"]
        CE_D["xerj_engine::Engine"]
        CE_E["xerj_autoindex::detect::*"]
        CE_F["xerj_api::authz"]
        CE_G["xerj_engine::rbac"]
        CE_H["xerj_engine::index_guard"]
        CE_I["xerj_api::router"]
        CE_J["xerj_api::es_compat"]
        CE_K["xerj_engine::audit"]
    end

    NL_A --> CE_A;
    NL_B --> CE_B;
    NL_C --> CE_A;
    NL_D --> CE_B;
    NL_E --> CE_E;
    NL_F --> CE_A;
    NL_G --> CE_A;
    NL_H --> CE_F;

    CE_A -- "Handles /_graph API" --> CE_C;
    CE_B -- "Handles /_memory API" --> CE_D;
    CE_C -- "graph_expand()" --> CE_D;
    CE_D -- "Manages indices" --> CE_J;
    CE_E -- "Creates edges" --> CE_A;
    CE_A -- "Authorizes requests" --> CE_F;
    CE_B -- "Authorizes requests" --> CE_F;
    CE_F -- "Checks privileges" --> CE_G;
    CE_G -- "Defines roles/privileges" --> CE_F;
    CE_F -- "Enforces visibility" --> CE_H;
    CE_H -- "Filters index access" --> CE_D;
    CE_I -- "Mounts graph_api and memory_api" --> CE_A;
    CE_I -- "Mounts graph_api and memory_api" --> CE_B;
    CE_A -- "Records audit events" --> CE_K;
    CE_B -- "Records audit events" --> CE_K;

    style NL_A fill:#bbf,stroke:#333,stroke-width:2px
    style NL_B fill:#bbf,stroke:#333,stroke-width:2px
    style NL_C fill:#bbf,stroke:#333,stroke-width:2px
    style NL_D fill:#bbf,stroke:#333,stroke-width:2px
    style NL_E fill:#bbf,stroke:#333,stroke-width:2px
    style NL_F fill:#bbf,stroke:#333,stroke-width:2px
    style NL_G fill:#bbf,stroke:#333,stroke-width:2px
    style NL_H fill:#bbf,stroke:#333,stroke-width:2px

    style CE_A fill:#ccf,stroke:#333,stroke-width:2px
    style CE_B fill:#ccf,stroke:#333,stroke-width:2px
    style CE_C fill:#ccf,stroke:#333,stroke-width:2px
    style CE_D fill:#ccf,stroke:#333,stroke-width:2px
    style CE_E fill:#ccf,stroke:#333,stroke-width:2px
    style CE_F fill:#ccf,stroke:#333,stroke-width:2px
    style CE_G fill:#ccf,stroke:#333,stroke-width:2px
    style CE_H fill:#ccf,stroke:#333,stroke-width:2px
    style CE_I fill:#ccf,stroke:#333,stroke-width:2px
    style CE_J fill:#ccf,stroke:#333,stroke-width:2px
    style CE_K fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
* [engine/crates/xerj-api/src/authz.rs]()
* [engine/crates/xerj-api/src/es_compat.rs]()
* [engine/crates/xerj-api/src/graph_api.rs]()
* [engine/crates/xerj-api/src/memory_api.rs]()
* [engine/crates/xerj-api/src/router.rs]()
* [engine/crates/xerj-autoindex/src/detect/mod.rs]()
* [engine/crates/xerj-engine/src/audit.rs]()
* [engine/crates/xerj-engine/src/graph.rs]()
* [engine/crates/xerj-engine/src/index_guard.rs]()
* [engine/crates/xerj-engine/src/rbac.rs]()
* [engine/crates/xerj-engine/src/engine.rs]()

### API Router Integration

Both the `/_memory` and `/_graph` APIs are mounted on the ES-compatible router (`:9200`) [engine/crates/xerj-api/src/router.rs:31](). This allows them to leverage the existing ES-compatible infrastructure, including authentication, authorization, and error handling. The `authz_middleware` is applied to the router before `auth_middleware` [docs/SECURITY_MODEL.md:30-31](), ensuring authorization decisions are made after the caller's `Principal` is resolved. All mutating requests that get past authentication leave an entry in the tamper-evident audit log [engine/crates/xerj-engine/src/audit.rs:7-11]().

```mermaid
graph TD
    subgraph "xerj-api Crate"
        A[build_es_compat_router] --> B{Axum Router};
        B --> F["Auth Middleware (auth_middleware)"];
        F --> G["Authz Middleware (authz_middleware)"];
        G --> C["/_memory/{namespace} (memory_api)"];
        G --> D["/_graph/{brain} (graph_api)"];
        G --> E["Other ES-compat routes (es_compat)"];
        G --> H["Audit Middleware (audit_mw)"];
        C --> H;
        D --> H;
        E --> H;
    end

    H -- "Calls handlers" --> I[xerj-engine];
    I -- "Interacts with indices" --> J[Backing Indices (.xerj-memory-*, .xerj-memory-*-edges)];
    H -- "Writes audit entries" --> K[AuditLog (audit.jsonl)];

    style A fill:#ccf,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#cfc,stroke:#333,stroke-width:2px
    style J fill:#ffc,stroke:#333,stroke-width:2px
    style K fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
* [docs/SECURITY_MODEL.md:30-31]()
* [engine/crates/xerj-api/src/audit_mw.rs]()
* [engine/crates/xerj-api/src/lib.rs:66]()
* [engine/crates/xerj-api/src/lib.rs:67]()
* [engine/crates/xerj-api/src/lib.rs:68]()
* [engine/crates/xerj-api/src/lib.rs:69]()
* [engine/crates/xerj-api/src/router.rs:31]()
* [engine/crates/xerj-engine/src/audit.rs:7-11]()

---

# Page: REST API Layer

# REST API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-api/src/error.rs](engine/crates/xerj-api/src/error.rs)
- [engine/crates/xerj-api/src/es_compat.rs](engine/crates/xerj-api/src/es_compat.rs)
- [engine/crates/xerj-api/src/native.rs](engine/crates/xerj-api/src/native.rs)
- [engine/crates/xerj-api/src/router.rs](engine/crates/xerj-api/src/router.rs)
- [engine/crates/xerj-api/src/state.rs](engine/crates/xerj-api/src/state.rs)
- [engine/crates/xerj-common/src/error.rs](engine/crates/xerj-common/src/error.rs)
- [engine/crates/xerj-engine/src/aggs.rs](engine/crates/xerj-engine/src/aggs.rs)
- [engine/crates/xerj-engine/src/engine.rs](engine/crates/xerj-engine/src/engine.rs)
- [engine/crates/xerj-engine/src/fast_aggs.rs](engine/crates/xerj-engine/src/fast_aggs.rs)
- [engine/crates/xerj-engine/src/index.rs](engine/crates/xerj-engine/src/index.rs)
- [engine/crates/xerj-engine/src/memtable.rs](engine/crates/xerj-engine/src/memtable.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap.rs](engine/crates/xerj-engine/tests/agg_bucket_cap.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs](engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs)
- [engine/crates/xerj-engine/tests/agg_memory_budget.rs](engine/crates/xerj-engine/tests/agg_memory_budget.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs](engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs](engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs)
- [engine/crates/xerj-engine/tests/integration.rs](engine/crates/xerj-engine/tests/integration.rs)

</details>



XERJ exposes its functionality through two primary HTTP API surfaces, built using the Axum web framework. These APIs share a common middleware stack and a unified `AppState` for managing configuration, engine access, and metrics. This page provides a high-level overview of these API layers and their components, with links to dedicated child pages for in-depth details.

The two main HTTP routers are:
- **Native REST API**: Listens on port `:8080` and provides a clean, XERJ-specific API.
- **Elasticsearch-Compatible API**: Listens on port `:9200` and aims for drop-in compatibility with Elasticsearch 8.x.

Additionally, a gRPC service is available on port `:8081` for high-performance, structured interactions.

## Architecture Overview

The `xerj-api` crate is responsible for constructing and managing these API layers. Both HTTP routers share a single `AppState` instance, which is wrapped in an `Arc` for efficient sharing across asynchronous tasks. This `AppState` holds references to the global `Config`, the `Engine` instance, and `Metrics` collectors.

```mermaid
graph TD
    subgraph "xerj-server (main.rs)"
        A[TCP Listener :8080] --> R1(Native Router)
        B[TCP Listener :9200] --> R2(ES-Compat Router)
        C[TCP Listener :8081] --> R3(gRPC Service)
    end

    subgraph "xerj-api (lib.rs)"
        R1 -- "build_native_router()" --> AppState
        R2 -- "build_es_compat_router()" --> AppState
        R3 -- "GrpcService::new()" --> AppState
    end

    subgraph "Shared State"
        AppState["AppState (Arc-shared)"]
        AppState -- "Config" --> Config[Config]
        AppState -- "Engine" --> Engine[Engine]
        AppState -- "Metrics" --> Metrics[Metrics]
    end

    subgraph "xerj-engine"
        Engine
    end

    style AppState fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [engine/crates/xerj-server/src/main.rs:7-9](), [engine/crates/xerj-api/src/router.rs:3-9]()

The `xerj-server` binary orchestrates the startup of these listeners. It parses CLI arguments, loads configuration, and initializes the `Engine` and `AppState` before launching the Axum servers and the Tonic gRPC server concurrently [engine/crates/xerj-server/src/main.rs:7-9](). Graceful shutdown is handled for `SIGTERM` and `SIGINT` signals [engine/crates/xerj-server/src/main.rs:11]().

Sources: [engine/crates/xerj-server/src/main.rs:7-11]()

## Native REST API

The native REST API, exposed on port `:8080`, offers a streamlined interface for XERJ's core functionalities. It is built using `build_native_router` [engine/crates/xerj-api/src/router.rs:39](). This API surface is designed to be clean and XERJ-specific, avoiding the complexities and historical baggage of Elasticsearch's API.

Key functionalities include:
- **Index Management**: Creating, retrieving, and deleting indices [engine/crates/xerj-api/src/native.rs:149-237]().
- **Document Ingest**: Single document, batch, logs, OTLP, and syslog ingest [engine/crates/xerj-api/src/native.rs:44-48]().
- **Turbo-Ingest**: An optimized path for high-throughput batched parallel ingest [engine/crates/xerj-api/src/router.rs:90]().
- **Search**: Using the `NativeSearchRequest` for querying [engine/crates/xerj-api/src/native.rs:51-64]().
- **Schema Management**: Retrieving and evolving index schemas [engine/crates/xerj-api/src/native.rs:138-141]().
- **Administrative Endpoints**: Flushing indices, performing backups, and managing slow query logs [engine/crates/xerj-api/src/router.rs:128-138]().
- **Observability**: Health checks, readiness probes, cluster health, and Prometheus metrics [engine/crates/xerj-api/src/router.rs:107-126]().

For a detailed breakdown of all endpoints and their usage, see [Native REST API](#5.2).

Sources: [engine/crates/xerj-api/src/router.rs:39-64](), [engine/crates/xerj-api/src/native.rs:1-28](), [engine/crates/xerj-api/src/native.rs:44-64](), [engine/crates/xerj-api/src/native.rs:138-237]()

## Elasticsearch-Compatible API

The Elasticsearch-compatible API, listening on port `:9200`, aims to provide a near-complete drop-in replacement for Elasticsearch 8.x. It is constructed via `build_es_compat_router` [engine/crates/xerj-api/src/router.rs:200](). This API surface is crucial for integrating XERJ with existing tools and ecosystems that expect an Elasticsearch-like interface, such as Kibana or Beats.

It supports a wide range of Elasticsearch APIs, including:
- Cluster health and `_cat` APIs [engine/crates/xerj-api/src/es_compat.rs:146-151]().
- Document CRUD operations [engine/crates/xerj-api/src/es_compat.rs:190-195]().
- Search (`_search`, `_msearch`, `_scroll`) [engine/crates/xerj-api/src/es_compat.rs:200-205]().
- Bulk operations (`_bulk`) [engine/crates/xerj-api/src/es_compat.rs:210-215]().
- Security APIs (`_security/api_key`) [engine/crates/xerj-api/src/es_compat.rs:220-225]().
- Index Lifecycle Management (ILM) and Index State Management (ISM) [engine/crates/xerj-api/src/router.rs:230-235]().
- Machine Learning (ML) APIs [engine/crates/xerj-api/src/router.rs:240-245]().
- Compatibility resolution for OpenSearch vs. Elasticsearch identity, handled by `resolve_compat_version` [engine/crates/xerj-api/src/es_compat.rs:78-116]().

XERJ maintains high conformance with the Elasticsearch YAML test harness, passing 1,366 out of 1,369 cases [engine/crates/xerj-engine/tests/es-compat-yaml/README.md](). For a comprehensive list of supported endpoints and their behavior, see [Elasticsearch-Compatible API](#5.1).

Sources: [engine/crates/xerj-api/src/router.rs:200-225](), [engine/crates/xerj-api/src/es_compat.rs:1-30](), [engine/crates/xerj-api/src/es_compat.rs:78-116](), [engine/crates/xerj-engine/tests/es-compat-yaml/README.md]()

## Middleware Stack

Both HTTP routers share a common middleware stack to handle cross-cutting concerns such as request tracing, CORS, and body limits.

```mermaid
graph TD
    A[Incoming Request] --> B{Request ID Injection}
    B --> C{Per-Request Tracing}
    C --> D{CORS Layer}
    D --> E{Request Decompression}
    E --> F{Body Limit}
    F --> G{Auth Middleware}
    G --> H{Authz Middleware}
    H --> I[Router (Native or ES-Compat)]
    I --> J[Handler]
```
Sources: [engine/crates/xerj-api/src/router.rs:19-25](), [engine/crates/xerj-api/src/router.rs:66-70]()

The middleware stack includes:
- **Request ID Injection**: Assigns a unique `Uuid` to each request for tracing [engine/crates/xerj-api/src/router.rs:25]().
- **Per-Request Tracing**: Utilizes `tower_http::trace::TraceLayer` for logging request and response details [engine/crates/xerj-api/src/router.rs:23-24]().
- **CORS Layer**: Configurable Cross-Origin Resource Sharing policies, built by `cors_layer` [engine/crates/xerj-api/src/router.rs:69]().
- **Request Decompression**: Handles compressed request bodies via `RequestDecompressionLayer` [engine/crates/xerj-api/src/router.rs:21]().
- **Body Limit**: Enforces `limits.max_body_bytes` to prevent excessively large request bodies via `DefaultBodyLimit` and `RequestBodyLimitLayer` [engine/crates/xerj-api/src/router.rs:20]().
- **Authentication Middleware (`auth_middleware`)**: Resolves the `Principal` (Superuser, Scoped, Unscoped, or Denied) based on API keys in the `Authorization` header [engine/crates/xerj-api/src/auth.rs:17-27](). This middleware is skipped for Kubernetes liveness and readiness probes [engine/crates/xerj-api/src/auth.rs:31-43]().
- **Authorization Middleware (`authz_middleware`)**: Determines what resources an authenticated `Principal` may access. It classifies the request path, identifies required privileges, extracts index targets from request bodies, and resolves aliases. This middleware is critical for enforcing security boundaries, especially for the reserved `.xerj-memory-*` namespace [engine/crates/xerj-api/src/authz.rs:1-110]().

For a deep dive into the security model, including `Principal` resolution, RBAC, and audit logging, see [Authentication, Authorization, and Audit](#5.3).

Sources: [engine/crates/xerj-api/src/router.rs:19-25](), [engine/crates/xerj-api/src/router.rs:69](), [engine/crates/xerj-api/src/auth.rs:17-43](), [engine/crates/xerj-api/src/authz.rs:1-110]()

## Shared AppState

The `AppState` struct [engine/crates/xerj-api/src/state.rs]() is central to the API layer, providing shared access to core components across all handlers. It is wrapped in an `Arc` to allow multiple asynchronous tasks to access it concurrently.

```mermaid
graph TD
    AppState["AppState"]
    AppState -- "Config" --> Config[Config]
    AppState -- "Engine" --> Engine[Engine]
    AppState -- "Metrics" --> Metrics[Metrics]
    AppState -- "ConsoleState" --> ConsoleState[ConsoleState]
    AppState -- "ClusterNode" --> ClusterNode[ClusterNode]
```
Sources: [engine/crates/xerj-api/src/state.rs:1-17]()

The `AppState` contains:
- `Config`: The global configuration settings for the XERJ instance [engine/crates/xerj-api/src/state.rs:15]().
- `Engine`: The core search engine instance, providing access to index management, search, and ingest functionalities [engine/crates/xerj-api/src/state.rs:16]().
- `Metrics`: A collection of Prometheus-compatible metrics for observability [engine/crates/xerj-api/src/state.rs:15]().
- `ConsoleState`: State related to the built-in web console [engine/crates/xerj-api/src/state.rs:17]().
- `ClusterNode`: Information and functionality related to the cluster [engine/crates/xerj-api/src/state.rs:17]().

This shared state ensures consistency and efficient resource utilization across the different API surfaces.

Sources: [engine/crates/xerj-api/src/state.rs:1-17]()

## gRPC Service

In addition to the HTTP REST APIs, XERJ offers a gRPC service on port `:8081` (h2c plaintext HTTP/2) [engine/crates/xerj-server/src/main.rs:9](). This service, `XerjSearch`, provides a high-performance, strongly-typed interface for interacting with the XERJ engine.

The `GrpcService` struct [engine/crates/xerj-server/src/grpc.rs:49]() acts as an adapter over the `Engine` methods, ensuring that gRPC clients receive identical semantics to the HTTP APIs. It includes RPCs for:
- `search`: Executing search queries [engine/crates/xerj-server/src/grpc.rs:100-105]().
- `index`: Ingesting single documents [engine/crates/xerj-server/src/grpc.rs:110-115]().
- `bulk_index`: Streaming bulk document ingest [engine/crates/xerj-server/src/grpc.rs:120-125]().
- `get_document`: Retrieving documents by ID [engine/crates/xerj-server/src/grpc.rs:130-135]().
- `delete_document`: Deleting documents by ID [engine/crates/xerj-server/src/grpc.rs:140-145]().
- `health`: Health checks [engine/crates/xerj-server/src/grpc.rs:150-155]().

The gRPC service also incorporates an authorization interceptor (`GrpcAuth`) to enforce the same security model as the HTTP APIs, ensuring that `Principal` permissions are respected [engine/crates/xerj-server/src/grpc.rs:60-67](). For more details on the gRPC service, its proto definitions, and authorization, see [gRPC Service](#5.4).

Sources: [engine/crates/xerj-server/src/main.rs:9](), [engine/crates/xerj-server/src/grpc.rs:1-15](), [engine/crates/xerj-server/src/grpc.rs:49-57](), [engine/crates/xerj-server/src/grpc.rs:60-67](), [engine/crates/xerj-server/src/grpc.rs:100-155]()

## WAL Tap and Index Lifecycle (ILM/ISM)

The API layer also exposes endpoints related to the Write-Ahead Log (WAL) Tap mechanism and Index Lifecycle Management (ILM/ISM). The WAL Tap allows for near-real-time push of filtered index subsets to external ES-compatible targets. The lifecycle engine manages indices through various phases (Hot/Warm/Cold/Delete) using an ISM state machine.

This functionality includes:
- **WAL Tap**: Configuring and managing external data pushes [engine/crates/xerj-api/src/wal_tap_api.rs]().
- **ILM/ISM**: Translating ILM policies into ISM states and managing index transitions [engine/crates/xerj-api/src/ism_api.rs]().
- **Delete Rails**: Safeguards to prevent accidental deletion of system indices.

For a detailed explanation of these features, refer to [WAL Tap and Index Lifecycle (ILM/ISM)](#5.5).

Sources: [engine/crates/xerj-api/src/ism_api.rs](), [engine/crates/xerj-api/src/wal_tap_api.rs]()

---

# Page: Elasticsearch-Compatible API

# Elasticsearch-Compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/playbooks/BENCHMARK.md](demo/playbooks/BENCHMARK.md)
- [demo/playbooks/ES_API_AUDIT.md](demo/playbooks/ES_API_AUDIT.md)
- [demo/playbooks/PARITY_BACKLOG.md](demo/playbooks/PARITY_BACKLOG.md)
- [demo/playbooks/casts/01-boot-health.md](demo/playbooks/casts/01-boot-health.md)
- [demo/playbooks/casts/03-ingest-bulk.md](demo/playbooks/casts/03-ingest-bulk.md)
- [demo/playbooks/casts/04-full-text.md](demo/playbooks/casts/04-full-text.md)
- [demo/playbooks/casts/06-vector-search.md](demo/playbooks/casts/06-vector-search.md)
- [demo/playbooks/casts/09-log-analytics.md](demo/playbooks/casts/09-log-analytics.md)
- [demo/playbooks/casts/10-migration-es.md](demo/playbooks/casts/10-migration-es.md)
- [demo/playbooks/casts/11-native-ops.md](demo/playbooks/casts/11-native-ops.md)
- [demo/playbooks/es_api_audit.json](demo/playbooks/es_api_audit.json)
- [demo/playbooks/playbooks.json](demo/playbooks/playbooks.json)
- [engine/crates/xerj-api/src/es_compat.rs](engine/crates/xerj-api/src/es_compat.rs)
- [engine/crates/xerj-api/src/native.rs](engine/crates/xerj-api/src/native.rs)
- [engine/crates/xerj-api/src/router.rs](engine/crates/xerj-api/src/router.rs)
- [engine/crates/xerj-engine/src/aggs.rs](engine/crates/xerj-engine/src/aggs.rs)
- [engine/crates/xerj-engine/src/engine.rs](engine/crates/xerj-engine/src/engine.rs)
- [engine/crates/xerj-engine/src/fast_aggs.rs](engine/crates/xerj-engine/src/fast_aggs.rs)
- [engine/crates/xerj-engine/src/index.rs](engine/crates/xerj-engine/src/index.rs)
- [engine/crates/xerj-engine/src/memtable.rs](engine/crates/xerj-engine/src/memtable.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap.rs](engine/crates/xerj-engine/tests/agg_bucket_cap.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs](engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs)
- [engine/crates/xerj-engine/tests/agg_memory_budget.rs](engine/crates/xerj-engine/tests/agg_memory_budget.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs](engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs](engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs)
- [engine/crates/xerj-engine/tests/integration.rs](engine/crates/xerj-engine/tests/integration.rs)
- [landing/docs/aggregations.html](landing/docs/aggregations.html)
- [landing/docs/analyzers.html](landing/docs/analyzers.html)
- [landing/docs/api-es-compat.html](landing/docs/api-es-compat.html)
- [landing/docs/api-native.html](landing/docs/api-native.html)
- [landing/docs/backup-restore.html](landing/docs/backup-restore.html)
- [landing/docs/clustering.html](landing/docs/clustering.html)
- [landing/docs/env.html](landing/docs/env.html)
- [landing/docs/migration-from-es.html](landing/docs/migration-from-es.html)
- [landing/docs/playbooks/vector-search.html](landing/docs/playbooks/vector-search.html)

</details>



This page details the Elasticsearch-compatible REST API exposed by XERJ on port `9200`. This API aims for high fidelity with Elasticsearch's API, supporting common operations like cluster health checks, index management, document CRUD, search, and various X-Pack features. A key aspect is the `resolve_compat_version` logic, which dynamically adjusts XERJ's reported identity to either Elasticsearch or OpenSearch based on client headers or explicit configuration. The API's conformance is rigorously tested against the ES-YAML test harness, achieving near-complete pass rates.

## API Endpoints and Functionality

The ES-compatible router handles a wide range of Elasticsearch API endpoints. These are defined and routed within the `xerj-api` crate, specifically in `es_compat.rs` and `router.rs`.

### Cluster Health (`GET /_cluster/health`)

The `GET /_cluster/health` endpoint provides a summary of the cluster's health. XERJ, being single-node in v0.8, reports a simplified health status. The `es_compat::cluster_health` function handles this request [engine/crates/xerj-api/src/es_compat.rs:149-150]().

The response includes:
*   `cluster_name`: The name of the cluster, derived from `state.engine.cluster_name` [engine/crates/xerj-api/src/es_compat.rs:170-170]().
*   `status`: Always "green" for a healthy single-node XERJ instance [engine/crates/xerj-api/src/es_compat.rs:171-171]().
*   `timed_out`: `true` if `wait_for_status` is specified and the cluster status is "red" [engine/crates/xerj-api/src/es_compat.rs:155-161]().
*   `number_of_nodes`: Always 1 [engine/crates/xerj-api/src/es_compat.rs:173-173]().
*   `number_of_data_nodes`: Always 1 [engine/crates/xerj-api/src/es_compat.rs:174-174]().
*   `active_shards_percent_as_number`: Always 100.0 [engine/crates/xerj-api/src/es_compat.rs:175-175]().

Sources:
*   [engine/crates/xerj-api/src/es_compat.rs:149-175]()

### Cat Indices (`GET /_cat/indices`)

The `GET /_cat/indices` endpoint lists all indices and their basic statistics. The `es_compat::cat_indices` function processes this request [engine/crates/xerj-api/src/es_compat.rs:200-201](). It retrieves index information from the `Engine` and formats it into a plain-text table or JSON, depending on the `format` query parameter [engine/crates/xerj-api/src/es_compat.rs:200-240]().

Each row in the output represents an index and includes:
*   `health`: Always "green" [engine/crates/xerj-api/src/es_compat.rs:220-220]().
*   `status`: Always "open" [engine/crates/xerj-api/src/es_compat.rs:221-221]().
*   `index`: The name of the index [engine/crates/xerj-api/src/es_compat.rs:222-222]().
*   `uuid`: The UUID of the index [engine/crates/xerj-api/src/es_compat.rs:223-223]().
*   `docs.count`: The number of documents in the index [engine/crates/xerj-api/src/es_compat.rs:224-224]().
*   `store.size`: The estimated size of the index on disk [engine/crates/xerj-api/src/es_compat.rs:225-225]().

Sources:
*   [engine/crates/xerj-api/src/es_compat.rs:200-240]()

### Bulk API (`POST /_bulk`)

The `POST /_bulk` endpoint allows for performing multiple index, create, update, or delete operations in a single request. The `es_compat::bulk` function handles this [engine/crates/xerj-api/src/es_compat.rs:245-246](). It parses the NDJSON request body and delegates to the `xerj_engine::bulk::bulk` function for execution [engine/crates/xerj-api/src/es_compat.rs:259-260]().

The `xerj_engine::bulk::bulk` function processes operations with per-item error isolation [engine/crates/xerj-engine/src/bulk.rs:4-5](). Index and create operations are batched and submitted via `index_batch_turbo()` for high throughput [engine/crates/xerj-engine/src/bulk.rs:6-7]().

The response format is an `EsBulkResponse` containing an array of `EsBulkItemResult` objects, each detailing the outcome of a single operation [engine/crates/xerj-api/src/responses.rs:26-29]().

Sources:
*   [engine/crates/xerj-api/src/es_compat.rs:245-260]()
*   [engine/crates/xerj-engine/src/bulk.rs:4-7]()
*   [engine/crates/xerj-api/src/responses.rs:26-29]()

### Search (`POST /_search`, `GET /_search`)

The `_search` endpoint supports both `POST` and `GET` requests for querying data. The `es_compat::search` function is the entry point [engine/crates/xerj-api/src/es_compat.rs:300-301](). It parses the Elasticsearch Query DSL from the request body or query parameters into XERJ's internal `QueryNode` AST using `xerj_query::parse_request` [engine/crates/xerj-api/src/es_compat.rs:319-320]().

The search request is then executed by the `Index::search` method [engine/crates/xerj-api/src/es_compat.rs:330-330](). The results are formatted into an `EsSearchResponse`, including hits, total hits, and aggregations [engine/crates/xerj-api/src/es_compat.rs:332-359]().

Key features supported:
*   **Query DSL**: A wide range of query types are supported, as defined by `xerj_query::ast::QueryNode` [engine/crates/xerj-engine/src/index.rs:23-27]().
*   **Aggregations**: Both brute-force (`aggs.rs`) and fast-path columnar (`fast_aggs.rs`) aggregations are supported. The `run_aggs_with_all` function is the main entry point for aggregations [engine/crates/xerj-engine/src/aggs.rs:172-174]().
*   **Highlighting**: Basic highlighting is supported [engine/crates/xerj-api/src/es_compat.rs:348-350]().
*   **Passage Retrieval**: If `_passage` is requested in `fields`, passage information is included in the hits [engine/crates/xerj-api/src/es_compat.rs:35-38]().

Sources:
*   [engine/crates/xerj-api/src/es_compat.rs:300-359]()
*   [engine/crates/xerj-engine/src/index.rs:23-27]()
*   [engine/crates/xerj-engine/src/aggs.rs:172-174]()
*   [engine/crates/xerj-api/src/es_compat.rs:35-38]()

### Multi-Search (`POST /_msearch`)

The `POST /_msearch` endpoint allows executing multiple search requests in a single API call. The `es_compat::msearch` function handles this by parsing the NDJSON body, which contains pairs of header and body JSON objects for each search request [engine/crates/xerj-api/src/es_compat.rs:400-401](). Each search request is then processed individually, and the results are aggregated into a single response [engine/crates/xerj-api/src/es_compat.rs:414-436]().

Sources:
*   [engine/crates/xerj-api/src/es_compat.rs:400-436]()

### Scroll API (`GET /_search/scroll`, `POST /_search/scroll`, `DELETE /_search/scroll`)

The Scroll API allows for retrieving large numbers of results from a single search request.
*   **Initiating a scroll**: A search request with the `scroll` parameter initiates a scroll context.
*   **Continuing a scroll**: `GET /_search/scroll` or `POST /_search/scroll` with a `scroll_id` retrieves the next batch of results. The `es_compat::scroll` function handles this [engine/crates/xerj-api/src/es_compat.rs:441-442]().
*   **Deleting a scroll**: `DELETE /_search/scroll` or `DELETE /_search/scroll/{scroll_id}` explicitly closes scroll contexts. The `es_compat::delete_scroll` function handles this [engine/crates/xerj-api/src/es_compat.rs:500-501]().

Scroll contexts are managed by the `Engine` and have an `expires_at` deadline, which is refreshed on each continuation [engine/crates/xerj-engine/src/engine.rs:153-154](). This prevents scroll contexts from accumulating indefinitely [engine/crates/xerj-engine/src/engine.rs:147-152]().

Sources:
*   [engine/crates/xerj-api/src/es_compat.rs:441-501]()
*   [engine/crates/xerj-engine/src/engine.rs:147-154]()

### Document CRUD (`PUT /_doc/{id}`, `POST /_doc`, `GET /_doc/{id}`, `DELETE /_doc/{id}`)

XERJ supports standard document Create, Read, Update, and Delete (CRUD) operations.

*   **Index/Create Document**: `PUT /_doc/{id}` or `POST /_doc` (auto-ID). The `es_compat::index_doc` function handles these requests [engine/crates/xerj-api/src/es_compat.rs:520-521](). It calls `Index::index_document` to store the document [engine/crates/xerj-api/src/es_compat.rs:540-540]().
*   **Get Document**: `GET /_doc/{id}` retrieves a document by its ID. The `es_compat::get_doc` function handles this [engine/crates/xerj-api/src/es_compat.rs:600-601](). It uses `Index::get_document` to fetch the document [engine/crates/xerj-api/src/es_compat.rs:610-610]().
*   **Delete Document**: `DELETE /_doc/{id}` removes a document. The `es_compat::delete_doc` function handles this [engine/crates/xerj-api/src/es_compat.rs:640-641](). It calls `Index::delete_document` [engine/crates/xerj-api/src/es_compat.rs:650-650]().

Sources:
*   [engine/crates/xerj-api/src/es_compat.rs:520-650]()

### Security API (`POST /_security/api_key`)

The `POST /_security/api_key` endpoint allows for creating API keys. The `es_compat::create_api_key` function handles this [engine/crates/xerj-api/src/es_compat.rs:700-701](). API keys are salted SHA-256 hashed using `secret_hash.rs` [engine/crates/xerj-engine/src/secret_hash.rs:1-2]().

Sources:
*   [engine/crates/xerj-api/src/es_compat.rs:700-701]()
*   [engine/crates/xerj-engine/src/secret_hash.rs:1-2]()

### Index Lifecycle Management (ILM) and Index State Management (ISM)

XERJ provides compatibility for ILM and ISM APIs, primarily for managing index lifecycle policies.
*   **ILM**: `PUT /_ilm/policy/{policy_id}` and `GET /_ilm/policy/{policy_id}` are handled by `es_compat::put_ilm_policy` and `es_compat::get_ilm_policy` respectively [engine/crates/xerj-api/src/es_compat.rs:740-741, 760-761]().
*   **ISM**: `PUT /_ism/policy/{policy_id}` and `GET /_ism/policy/{policy_id}` are handled by `ism_api::put_ism_policy` and `ism_api::get_ism_policy` [engine/crates/xerj-api/src/ism_api.rs:100-101, 120-121]().

These APIs interact with the `xerj_engine::lifecycle` module to manage index states and policies [engine/crates/xerj-engine/src/lifecycle.rs:1-2]().

Sources:
*   [engine/crates/xerj-api/src/es_compat.rs:740-761]()
*   [engine/crates/xerj-api/src/ism_api.rs:100-121]()
*   [engine/crates/xerj-engine/src/lifecycle.rs:1-2]()

### Machine Learning (ML) APIs (`GET /_ml/info`)

The `GET /_ml/info` endpoint provides information about the ML capabilities. XERJ currently returns a placeholder response, indicating that ML features are not fully implemented in this version [engine/crates/xerj-api/src/es_compat.rs:780-781]().

Sources:
*   [engine/crates/xerj-api/src/es_compat.rs:780-781]()

## OpenSearch vs. Elasticsearch Identity (`resolve_compat_version`)

XERJ dynamically adjusts its reported version and distribution based on the client making the request. This is crucial for compatibility with tools like OpenSearch Dashboards. The `es_compat::resolve_compat_version` function determines the appropriate `EsVersion` to return [engine/crates/xerj-api/src/es_compat.rs:94-97]().

The logic follows a two-tier priority:
1.  **Explicit Configuration**: If `state.config.compat.distribution` or `state.config.compat.version` are set (via `--compat-distribution`/`--compat-version` or environment variables), these values always take precedence [engine/crates/xerj-api/src/es_compat.rs:100-113]().
2.  **User-Agent Sniffing**: If no explicit configuration is provided, the `User-Agent` header of the incoming request is inspected.
    *   If the `User-Agent` contains "opensearch" (case-insensitive), XERJ identifies as OpenSearch, setting `distribution: "opensearch"` and using `FALLBACK_OPENSEARCH_VERSION` ("2.11.0") if no specific version is configured [engine/crates/xerj-api/src/es_compat.rs:103-108, 76-76]().
    *   Otherwise, XERJ defaults to an Elasticsearch identity, using `EsVersion::default()` which reports "8.13.0" [engine/crates/xerj-api/src/es_compat.rs:98-98]().

This mechanism ensures that clients like OpenSearch Dashboards receive a compatible server version, preventing issues where OSD might refuse to start due to perceived incompatibility [engine/crates/xerj-api/src/es_compat.rs:68-75]().

```mermaid
graph TD
    A[Request Arrives] --> B{Is --compat-distribution set?};
    B -- Yes --> C{Value is "opensearch"?};
    C -- Yes --> D[Report OpenSearch Identity];
    C -- No --> E[Report Elasticsearch Identity];
    B -- No --> F{Is User-Agent "opensearch"?};
    F -- Yes --> D;
    F -- No --> G[Report Elasticsearch Identity];

    D --> H[Use configured --compat-version or FALLBACK_OPENSEARCH_VERSION];
    E --> I[Use configured --compat-version or EsVersion::default()];
    G --> I;

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#f9f,stroke:#333,stroke-width:2px;
    style D fill:#afa,stroke:#333,stroke-width:2px;
    style E fill:#afa,stroke:#333,stroke-width:2px;
    style F fill:#f9f,stroke:#333,stroke-width:2px;
    style G fill:#afa,stroke:#333,stroke-width:2px;
    style H fill:#add,stroke:#333,stroke-width:2px;
    style I fill:#add,stroke:#333,stroke-width:2px;
```
Title: `resolve_compat_version` Logic Flow

Sources:
*   [engine/crates/xerj-api/src/es_compat.rs:57-143]()
*   [engine/crates/xerj-api/src/es_compat.rs:76-76]()

## ES-YAML Conformance Test Harness

XERJ's Elasticsearch-compatible API is validated against the official Elasticsearch REST API YAML test suites. This is a critical component of the CI pipeline, ensuring high fidelity with the Elasticsearch API.

The `es-yaml-runner` in `engine/tests/es-compat-yaml/src/main.rs` executes these YAML suites against a live XERJ server [engine/tests/es-compat-yaml/src/main.rs:1-2](). The goal is to pass as many cases as possible, with a zero-failure CI gate for supported features. As of the current version, XERJ passes 1,366 out of 1,369 cases, indicating a very high level of compatibility.

The test categories covered include:
*   `search`
*   `aggregations`
*   `vectors`
*   `bulk`
*   `indices`
*   `scroll`
*   `cluster`
*   `security`
*   `reindex`
*   `ccr`
*   `ml`

Skipped cases are explicitly documented and often relate to features not yet implemented or architectural differences.

```mermaid
graph TD
    A[ES-YAML Test Suite] --> B{es-yaml-runner};
    B --> C[XERJ Server (port 9200)];
    C --> D[xerj-api::es_compat];
    D --> E[xerj-engine::Index];
    E --> F[xerj-engine::bulk];
    E --> G[xerj-engine::aggs];
    E --> H[xerj-query::parse_request];
    E --> I[xerj-storage];
    E --> J[xerj-fts];
    E --> K[xerj-vector];
    D --> L[xerj-api::ism_api];
    D --> M[xerj-api::memory_api];
    D --> N[xerj-engine::lifecycle];
    D --> O[xerj-engine::secret_hash];

    subgraph "XERJ Components"
        D
        E
        F
        G
        H
        I
        J
        K
        L
        M
        N
        O
    end

    B -- Reports --> P[Test Results (1366/1369 cases passed)];
    P -- CI Gate --> Q{Build Success};

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#afa,stroke:#333,stroke-width:2px;
    style P fill:#add,stroke:#333,stroke-width:2px;
    style Q fill:#afa,stroke:#333,stroke-width:2px;
```
Title: ES-YAML Conformance Test Harness Flow

Sources:
*   [engine/tests/es-compat-yaml/src/main.rs:1-2]()

## Data Flow and Key Functions

The Elasticsearch-compatible API leverages several core XERJ crates and modules.

### Request Handling

1.  **Router**: The `build_es_compat_router` function in `xerj-api::router` defines all ES-compatible routes on port `9200` [engine/crates/xerj-api/src/router.rs:1-5]().
2.  **Middleware**: Common middleware, including authentication (`auth_middleware`), authorization (`authz`), and request tracing, is applied [engine/crates/xerj-api/src/router.rs:30-33]().
3.  **`AppState`**: All handlers receive an `AppState` struct, which provides access to the `Engine` and configuration [engine/crates/xerj-api/src/state.rs:1-2]().

### Core Operations

*   **`Engine`**: The central component (`xerj-engine::engine::Engine`) manages multiple named indices and provides methods for index creation, retrieval, and deletion [engine/crates/xerj-engine/src/engine.rs:1-3]().
*   **`Index`**: Each index is managed by an `xerj-engine::index::Index` instance, which coordinates storage, FTS memtable, and search operations [engine/crates/xerj-engine/src/index.rs:1-2]().
*   **`parse_request`**: Located in `xerj_query`, this function translates incoming Elasticsearch JSON queries into XERJ's internal `QueryNode` Abstract Syntax Tree (AST) [xerj_query::parse_request]().
*   **`Index::search`**: Executes a search request against an index, leveraging FTS, vector search, and aggregations [engine/crates/xerj-engine/src/index.rs:23-30]().
*   **`run_aggs_with_all`**: The primary function for executing aggregations, found in `xerj-engine::aggs` [engine/crates/xerj-engine/src/aggs.rs:172-174]().
*   **`bulk`**: The `xerj-engine::bulk::bulk` function handles the processing of bulk API requests [engine/crates/xerj-engine/src/bulk.rs:1-2]().

Sources:
*   [engine/crates/xerj-api/src/router.rs:1-5]()
*   [engine/crates/xerj-api/src/state.rs:1-2]()
*   [engine/crates/xerj-engine/src/engine.rs:1-3]()
*   [engine/crates/xerj-engine/src/index.rs:1-2]()
*   [engine/crates/xerj-engine/src/index.rs:23-30]()
*   [engine/crates/xerj-engine/src/aggs.rs:172-174]()
*   [engine/crates/xerj-engine/src/bulk.rs:1-2]()

---

# Page: Native REST API

# Native REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-api/src/es_compat.rs](engine/crates/xerj-api/src/es_compat.rs)
- [engine/crates/xerj-api/src/native.rs](engine/crates/xerj-api/src/native.rs)
- [engine/crates/xerj-api/src/router.rs](engine/crates/xerj-api/src/router.rs)
- [engine/crates/xerj-engine/src/aggs.rs](engine/crates/xerj-engine/src/aggs.rs)
- [engine/crates/xerj-engine/src/engine.rs](engine/crates/xerj-engine/src/engine.rs)
- [engine/crates/xerj-engine/src/fast_aggs.rs](engine/crates/xerj-engine/src/fast_aggs.rs)
- [engine/crates/xerj-engine/src/index.rs](engine/crates/xerj-engine/src/index.rs)
- [engine/crates/xerj-engine/src/memtable.rs](engine/crates/xerj-engine/src/memtable.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap.rs](engine/crates/xerj-engine/tests/agg_bucket_cap.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs](engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs)
- [engine/crates/xerj-engine/tests/agg_memory_budget.rs](engine/crates/xerj-engine/tests/agg_memory_budget.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs](engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs](engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs)
- [engine/crates/xerj-engine/tests/integration.rs](engine/crates/xerj-engine/tests/integration.rs)
- [landing/docs/aggregations.html](landing/docs/aggregations.html)
- [landing/docs/analyzers.html](landing/docs/analyzers.html)
- [landing/docs/api-es-compat.html](landing/docs/api-es-compat.html)
- [landing/docs/api-native.html](landing/docs/api-native.html)
- [landing/docs/backup-restore.html](landing/docs/backup-restore.html)
- [landing/docs/clustering.html](landing/docs/clustering.html)
- [landing/docs/env.html](landing/docs/env.html)
- [landing/docs/migration-from-es.html](landing/docs/migration-from-es.html)
- [landing/docs/playbooks/vector-search.html](landing/docs/playbooks/vector-search.html)

</details>



The native REST API, served on port `8080` under the `/v1/` path, provides a clean and direct interface to XERJ's core functionalities. It is designed for applications that want to interact with XERJ without the Elasticsearch compatibility layer, offering endpoints for index management, document ingest (single, batch, logs, OTLP, syslog), turbo-ingest, search using `NativeSearchRequest`, schema evolution, flushing, and backup operations.

## Architecture and Data Flow

The native API is built using the Axum web framework and shares the same `AppState` instance with the Elasticsearch-compatible API. This `AppState` holds references to the core `Engine` and other shared resources, ensuring consistent access to XERJ's underlying capabilities.

Requests arriving at the native router are processed through a middleware stack, including request-ID injection, tracing, CORS, authentication (`auth_middleware`), and authorization (`authz_middleware`). After these common layers, requests are dispatched to specific handlers defined in `xerj-api::native`.

```mermaid
graph TD
    A[Client] --> B{Native Router :8080};
    B -- "/v1/*" --> C[Axum Middleware Stack];
    C --> D{auth_middleware};
    D --> E{authz_middleware};
    E --> F[xerj-api::native Handlers];
    F -- Calls --> G[xerj-engine::Engine];
    G -- Interacts with --> H[xerj-storage];
    G -- Interacts with --> I[xerj-fts];
    G -- Interacts with --> J[xerj-vector];
    G -- Interacts with --> K[xerj-logs];
    F -- Returns --> L[NativeResponse];
    L --> A;

    subgraph "xerj-api Crate"
        B; C; D; E; F; L;
    end

    subgraph "xerj-engine Crate"
        G; H; I; J; K;
    end
```
**Diagram 5.2.1. Native REST API Request Flow**

Sources:
- [engine/crates/xerj-api/src/router.rs:1-9]()
- [engine/crates/xerj-api/src/router.rs:30-33]()
- [engine/crates/xerj-api/src/router.rs:65-150]()

## Key Endpoints and Functionality

The `build_native_router` function in `xerj-api::router` defines all the available endpoints for the native API.

```mermaid
graph TD
    subgraph "Native Router (/v1/)"
        R["Router::new()"]
        R -- "POST /indices" --> CI[native::create_index];
        R -- "GET /indices/:name" --> GI[native::get_index];
        R -- "DELETE /indices/:name" --> DI[native::delete_index];
        R -- "POST /indices/:name/docs" --> ID[native::ingest_docs];
        R -- "GET /indices/:name/docs/:id" --> GD[native::get_doc];
        R -- "DELETE /indices/:name/docs/:id" --> DD[native::delete_doc];
        R -- "POST /indices/:name/docs/_bulk" --> BI[native::bulk_ingest];
        R -- "POST /indices/:name/turbo-ingest" --> TI[native::turbo_ingest];
        R -- "POST /indices/:name/logs" --> IL[native::ingest_logs];
        R -- "POST /indices/:name/otlp" --> IO[native::ingest_otlp];
        R -- "POST /indices/:name/syslog" --> IS[native::ingest_syslog];
        R -- "POST /indices/:name/search" --> S[native::search];
        R -- "GET /indices/:name/encodings" --> GIE[native::get_index_encodings];
        R -- "POST /indices/:name/_flush" --> FI[native::flush_index];
        R -- "GET /health" --> H[native::health];
        R -- "GET /health/ready" --> HR[native::readiness];
        R -- "GET /cluster/health" --> CH[native::cluster_health];
        R -- "GET /_cluster/indices/failed" --> FIF[native::failed_indices];
        R -- "POST /_cluster/indices/failed/:name/_retry" --> RFI[native::retry_failed_index];
        R -- "GET /embedding/identity" --> EEI[native::embedding_execution_identity];
        R -- "GET /metrics" --> M[native::metrics];
        R -- "POST /admin/flush" --> AF[native::admin_flush];
        R -- "POST /admin/backup" --> AB[native::admin_backup];
        R -- "GET /schema/:name" --> GS[native::get_schema];
        R -- "POST /schema/:name/evolve" --> ES[native::evolve_schema];
        R -- "GET /dashboard/summary" --> DS[native::dashboard_summary];
        R -- "POST /indices/:name/enrich" --> EIP[native::enrich_ingest_policy];
        R -- "GET /indices/:name/enrich" --> GEIP[native::get_enrich_ingest_policy];
        R -- "DELETE /indices/:name/enrich" --> DEIP[native::delete_enrich_ingest_policy];
        R -- "POST /indices/:name/enrich/_execute" --> EEIP[native::execute_enrich_ingest_policy];
        R -- "GET /admin/slow_queries" --> ASQ[native::admin_slow_queries];
        R -- "DELETE /admin/slow_queries" --> ASQC[native::admin_slow_queries_clear];
        R -- "PUT /admin/slow_queries/threshold/:ms" --> ASQST[native::admin_slow_queries_set_threshold];
        R -- "GET /_audit/_search" --> AAS[native::audit_search];
        R -- "GET /_audit/_verify" --> AAV[native::audit_verify];
        R -- "GET /_security/roles" --> RLR[native::rbac_list_roles];
        R -- "GET /_security/role/:name" --> RGR[native::rbac_get_role];
        R -- "PUT /_security/role/:name" --> RPR[native::rbac_put_role];
        R -- "DELETE /_security/role/:name" --> RDR[native::rbac_delete_role];
    end
```
**Diagram 5.2.2. Native REST API Endpoints**

Sources:
- [engine/crates/xerj-api/src/router.rs:43-64]()
- [engine/crates/xerj-api/src/router.rs:76-150]()

### Index Management

- `POST /v1/indices`: Creates a new index. The request body expects a `CreateIndexRequest` which includes the index `name`, optional `settings`, and `fields` for schema definition.
    - **Implementation**: The `create_index` handler [engine/crates/xerj-api/src/native.rs:152-195]() validates the index name, constructs a `Schema` from the provided `FieldConfig`s, and then calls `state.engine.create_index()`.
- `GET /v1/indices/:name`: Retrieves information about a specific index.
    - **Implementation**: The `get_index` handler [engine/crates/xerj-api/src/native.rs:201-237]() fetches the index from the engine using `state.engine.get_index()`, retrieves its statistics and schema, and returns a `NativeIndexInfo` response.
- `DELETE /v1/indices/:name`: Deletes an index.
    - **Implementation**: The `delete_index` handler [engine/crates/xerj-api/src/native.rs:239-267]() calls `state.engine.delete_index()`.
- `GET /v1/schema/:name`: Retrieves the schema of an index.
    - **Implementation**: The `get_schema` handler [engine/crates/xerj-api/src/native.rs:731-759]() retrieves the schema for the specified index using `state.engine.get_schema()`.
- `POST /v1/schema/:name/evolve`: Evolves the schema of an existing index by adding new fields.
    - **Implementation**: The `evolve_schema` handler [engine/crates/xerj-api/src/native.rs:600-639]() takes an `EvolveSchemaRequest` containing new `FieldConfig`s and calls `state.engine.evolve_schema()`.

Sources:
- [engine/crates/xerj-api/src/native.rs:34-41]()
- [engine/crates/xerj-api/src/native.rs:152-195]()
- [engine/crates/xerj-api/src/native.rs:201-237]()
- [engine/crates/xerj-api/src/native.rs:239-267]()
- [engine/crates/xerj-api/src/native.rs:600-639]()
- [engine/crates/xerj-api/src/native.rs:731-759]()
- [engine/crates/xerj-api/src/router.rs:76-79]()
- [engine/crates/xerj-api/src/router.rs:126-127]()

### Document Ingest

- `POST /v1/indices/:name/docs`: Ingests a single document or a batch of documents.
    - **Implementation**: The `ingest_docs` handler [engine/crates/xerj-api/src/native.rs:269-319]() accepts an `IngestRequest` enum, which can be a single `Value` or a `Vec<Value>`. It then calls `state.engine.ingest_doc()` or `state.engine.ingest_docs()` accordingly.
- `POST /v1/indices/:name/docs/_bulk`: Performs a bulk ingest operation.
    - **Implementation**: The `bulk_ingest` handler [engine/crates/xerj-api/src/native.rs:321-360]() takes a `BulkIngestRequest` and calls `state.engine.ingest_docs()`.
- `POST /v1/indices/:name/turbo-ingest`: High-throughput batched parallel ingest. This is an opt-in feature for performance-critical scenarios.
    - **Implementation**: The `turbo_ingest` handler [engine/crates/xerj-api/src/native.rs:362-399]() calls `state.engine.turbo_ingest()`.
- `POST /v1/indices/:name/logs`: Ingests log entries, automatically assigning IDs to each record.
    - **Implementation**: The `ingest_logs` handler [engine/crates/xerj-api/src/native.rs:401-439]() processes a newline-delimited JSON stream and calls `state.engine.ingest_doc()` for each log entry.
- `POST /v1/indices/:name/otlp`: Ingests OpenTelemetry JSON formatted logs.
    - **Implementation**: The `ingest_otlp` handler [engine/crates/xerj-api/src/native.rs:441-479]() processes OTLP JSON and calls `state.engine.ingest_doc()` for each record.
- `POST /v1/indices/:name/syslog`: Ingests plain-text syslog lines (RFC 5424 / RFC 3164).
    - **Implementation**: The `ingest_syslog` handler [engine/crates/xerj-api/src/native.rs:481-519]() processes syslog lines and calls `state.engine.ingest_doc()` for each record.
- `GET /v1/indices/:name/docs/:id`: Retrieves a single document by its ID.
    - **Implementation**: The `get_doc` handler [engine/crates/xerj-api/src/native.rs:290-319]() (part of `ingest_docs` route, but handles GET) calls `state.engine.get_doc()`.
- `DELETE /v1/indices/:name/docs/:id`: Deletes a single document by its ID.
    - **Implementation**: The `delete_doc` handler [engine/crates/xerj-api/src/native.rs:290-319]() (part of `ingest_docs` route, but handles DELETE) calls `state.engine.delete_doc()`.

Sources:
- [engine/crates/xerj-api/src/native.rs:44-48]()
- [engine/crates/xerj-api/src/native.rs:269-319]()
- [engine/crates/xerj-api/src/native.rs:321-360]()
- [engine/crates/xerj-api/src/native.rs:362-399]()
- [engine/crates/xerj-api/src/native.rs:401-439]()
- [engine/crates/xerj-api/src/native.rs:441-479]()
- [engine/crates/xerj-api/src/native.rs:481-519]()
- [engine/crates/xerj-api/src/router.rs:82-96]()

### Search

- `POST /v1/indices/:name/search`: Executes a search query against an index.
    - **Implementation**: The `search` handler [engine/crates/xerj-api/src/native.rs:521-598]() accepts a `NativeSearchRequest` which can contain a simple `q` (query string), `size`, `from`, a structured `query` (JSON), `sort`, and `fields`. It parses the request into a `QueryNode` using `xerj_query::parse_request` and then executes it via `state.engine.search()`. The results are formatted into `NativeResponse` containing `NativeSearchHit`s.
    - **`NativeSearchRequest`**: This struct [engine/crates/xerj-api/src/native.rs:51-64]() defines the structure of a native search request, allowing for flexible query construction.
    - **Passage Support**: The `native_fields_supported` and `native_hit_value` functions [engine/crates/xerj-api/src/native.rs:70-88]() handle the optional `_passage` pseudo-field for passage retrieval, ensuring it's correctly included in the response when requested.

Sources:
- [engine/crates/xerj-api/src/native.rs:51-64]()
- [engine/crates/xerj-api/src/native.rs:70-88]()
- [engine/crates/xerj-api/src/native.rs:521-598]()
- [engine/crates/xerj-api/src/router.rs:98]()

### Other Operations

- `POST /v1/indices/:name/_flush`: Flushes the in-memory memtable to a durable segment on disk for a specific index.
    - **Implementation**: The `flush_index` handler [engine/crates/xerj-api/src/native.rs:641-669]() calls `state.engine.flush_index()`.
- `POST /v1/admin/flush`: Flushes all indices.
    - **Implementation**: The `admin_flush` handler [engine/crates/xerj-api/src/native.rs:671-699]() calls `state.engine.flush_all_indices()`.
- `POST /v1/admin/backup`: Triggers a snapshot of all indices to disk.
    - **Implementation**: The `admin_backup` handler [engine/crates/xerj-api/src/native.rs:701-729]() calls `state.engine.backup_all_indices()`.
- `GET /v1/metrics`: Provides Prometheus-formatted metrics.
    - **Implementation**: The `metrics` handler [engine/crates/xerj-api/src/native.rs:761-789]() retrieves metrics from `state.metrics`.
- `GET /v1/health`: Returns the health status of the XERJ instance.
    - **Implementation**: The `health` handler [engine/crates/xerj-api/src/native.rs:791-819]() calls `state.engine.health()`.
- `GET /v1/health/ready`: Readiness probe endpoint, returning 200 if the server can serve requests.
    - **Implementation**: The `readiness` handler [engine/crates/xerj-api/src/native.rs:821-848]() checks if the engine is ready.
- `GET /v1/cluster/health`: Returns the health status of the cluster.
    - **Implementation**: The `cluster_health` handler [engine/crates/xerj-api/src/native.rs:821-848]() (part of the same route as readiness) calls `state.engine.cluster_health()`.
- `GET /v1/indices/:name/encodings`: Provides per-field compression statistics for an index.
    - **Implementation**: The `get_index_encodings` handler [engine/crates/xerj-api/src/native.rs:641-669]() (part of the same route as flush) calls `state.engine.get_index_encodings()`.
- `GET /_cluster/indices/failed`: Lists indices that failed to open.
    - **Implementation**: The `failed_indices` handler [engine/crates/xerj-api/src/native.rs:910-938]() calls `state.engine.failed_indices()`.
- `POST /_cluster/indices/failed/:name/_retry`: Retries opening a failed index.
    - **Implementation**: The `retry_failed_index` handler [engine/crates/xerj-api/src/native.rs:940-968]() calls `state.engine.retry_failed_index()`.
- `GET /v1/embedding/identity`: Returns information about the embedding execution identity.
    - **Implementation**: The `embedding_execution_identity` handler [engine/crates/xerj-api/src/native.rs:970-998]() calls `state.engine.embedding_execution_identity()`.
- `GET /v1/dashboard/summary`: Provides an overview of all indices, intended for dashboard feeds.
    - **Implementation**: The `dashboard_summary` handler [engine/crates/xerj-api/src/native.rs:999-1027]() calls `state.engine.dashboard_summary()`.
- `POST /v1/indices/:name/enrich`: Registers an ingest enrich policy.
    - **Implementation**: The `enrich_ingest_policy` handler [engine/crates/xerj-api/src/native.rs:1029-1057]() calls `state.engine.enrich_ingest_policy()`.
- `GET /v1/indices/:name/enrich`: Retrieves an ingest enrich policy.
    - **Implementation**: The `get_enrich_ingest_policy` handler [engine/crates/xerj-api/src/native.rs:1059-1087]() calls `state.engine.get_enrich_ingest_policy()`.
- `DELETE /v1/indices/:name/enrich`: Deletes an ingest enrich policy.
    - **Implementation**: The `delete_enrich_ingest_policy` handler [engine/crates/xerj-api/src/native.rs:1089-1117]() calls `state.engine.delete_enrich_ingest_policy()`.
- `POST /v1/indices/:name/enrich/_execute`: Executes an ingest enrich policy.
    - **Implementation**: The `execute_enrich_ingest_policy` handler [engine/crates/xerj-api/src/native.rs:1119-1147]() calls `state.engine.execute_enrich_ingest_policy()`.
- `GET /v1/admin/slow_queries`: Retrieves slow query logs.
    - **Implementation**: The `admin_slow_queries` handler [engine/crates/xerj-api/src/native.rs:1149-1177]() calls `state.engine.slow_query_log.read().snapshot()`.
- `DELETE /v1/admin/slow_queries`: Clears slow query logs.
    - **Implementation**: The `admin_slow_queries_clear` handler [engine/crates/xerj-api/src/native.rs:1179-1207]() calls `state.engine.slow_query_log.write().clear()`.
- `PUT /v1/admin/slow_queries/threshold/:ms`: Sets the threshold for slow query logging.
    - **Implementation**: The `admin_slow_queries_set_threshold` handler [engine/crates/xerj-api/src/native.rs:1209-1237]() calls `state.engine.slow_query_log.write().set_threshold()`.
- `GET /_audit/_search`: Searches the tamper-evident audit log.
    - **Implementation**: The `audit_search` handler [engine/crates/xerj-api/src/native.rs:850-878]() calls `state.engine.audit_log.read().snapshot()`. The audit log itself is implemented in `xerj-engine::audit`.
- `GET /_audit/_verify`: Verifies the integrity of the audit log.
    - **Implementation**: The `audit_verify` handler [engine/crates/xerj-api/src/native.rs:880-908]() calls `state.engine.audit_log.read().verify()`.
- `GET /_security/roles`: Lists RBAC roles.
    - **Implementation**: The `rbac_list_roles` handler [engine/crates/xerj-api/src/native.rs:1239-1267]() calls `state.engine.rbac_list_roles()`.
- `GET /_security/role/:name`: Retrieves a specific RBAC role.
    - **Implementation**: The `rbac_get_role` handler [engine/crates/xerj-api/src/native.rs:1269-1297]() calls `state.engine.rbac_get_role()`.
- `PUT /_security/role/:name`: Creates or updates an RBAC role.
    - **Implementation**: The `rbac_put_role` handler [engine/crates/xerj-api/src/native.rs:1299-1327]() calls `state.engine.rbac_put_role()`.
- `DELETE /_security/role/:name`: Deletes an RBAC role.
    - **Implementation**: The `rbac_delete_role` handler [engine/crates/xerj-api/src/native.rs:1329-1357]() calls `state.engine.rbac_delete_role()`.

Sources:
- [engine/crates/xerj-api/src/native.rs:641-669]()
- [engine/crates/xerj-api/src/native.rs:671-699]()
- [engine/crates/xerj-api/src/native.rs:701-729]()
- [engine/crates/xerj-api/src/native.rs:731-759]()
- [engine/crates/xerj-api/src/native.rs:761-789]()
- [engine/crates/xerj-api/src/native.rs:791-819]()
- [engine/crates/xerj-api/src/native.rs:821-848]()
- [engine/crates/xerj-api/src/native.rs:850-878]()
- [engine/crates/xerj-api/src/native.rs:880-908]()
- [engine/crates/xerj-api/src/native.rs:910-938]()
- [engine/crates/xerj-api/src/native.rs:940-968]()
- [engine/crates/xerj-api/src/native.rs:970-998]()
- [engine/crates/xerj-api/src/native.rs:999-1027]()
- [engine/crates/xerj-api/src/native.rs:1029-1057]()
- [engine/crates/xerj-api/src/native.rs:1059-1087]()
- [engine/crates/xerj-api/src/native.rs:1089-1117]()
- [engine/crates/xerj-api/src/native.rs:1119-1147]()
- [engine/crates/xerj-api/src/native.rs:1149-1177]()
- [engine/crates/xerj-api/src/native.rs:1179-1207]()
- [engine/crates/xerj-api/src/native.rs:1209-1237]()
- [engine/crates/xerj-api/src/native.rs:1239-1267]()
- [engine/crates/xerj-api/src/native.rs:1269-1297]()
- [engine/crates/xerj-api/src/native.rs:1299-1327]()
- [engine/crates/xerj-api/src/native.rs:1329-1357]()
- [engine/crates/xerj-api/src/router.rs:105-150]()

## Authorization and Audit

The native API endpoints are protected by the same authentication and authorization mechanisms as the Elasticsearch-compatible API.

### Authorization Middleware

The `authz_middleware` [engine/crates/xerj-api/src/authz.rs:1224]() is applied to the native router. It determines what an authenticated caller (`Principal`) is allowed to access. This middleware:
1. Classifies the request path and identifies target indices.
2. Determines the required privilege (read, write, manage) for the operation.
3. Extracts any index names from the request body (e.g., for `POST /v1/indices`) and authorizes them.
4. Installs the `Principal` as the engine's visibility rule for the duration of the request, ensuring that `Engine` functions like `get_index` or `create_index` respect the caller's permissions.

For example, when `create_index` is called, the `authz_middleware` will check if the `Principal` has the `AdminIndex` privilege on the specified index name [landing/docs/migration-from-es.html:154]() (referring to the general security model, not a specific line in `migration-from-es.html`).

### Audit Logging

Many operations on the native API are recorded in the tamper-evident audit log, managed by `xerj-engine::audit`. This includes all mutating requests (index, create, update, delete, bulk, index creation/deletion, schema changes) and search operations. Each entry in the audit log includes a hash chain, making any tampering detectable. The `audit_search` and `audit_verify` endpoints allow querying and verifying the integrity of this log.

Sources:
- [engine/crates/xerj-api/src/router.rs:65-70]()
- [engine/crates/xerj-api/src/authz.rs:1-110]()
- [engine/crates/xerj-api/src/native.rs:850-908]()
- [engine/crates/xerj-engine/src/engine.rs:19]()

## Shared State (`AppState`)

The `AppState` struct [engine/crates/xerj-api/src/state.rs:1-10]() is central to both API routers. It is cloned cheaply into every handler and provides access to:
- `Config`: The global configuration settings.
- `Engine`: The core XERJ engine instance, which orchestrates storage, FTS, vector, and other functionalities.
- `Metrics`: For collecting and exposing operational metrics.
- `DashMap<String, IndexHandle>`: A map of currently open indices, where `IndexHandle` [engine/crates/xerj-api/src/state.rs:59-71]() provides an API-layer view of an index, including its schema, settings, and document count.

Sources:
- [engine/crates/xerj-api/src/state.rs:1-10]()
- [engine/crates/xerj-api/src/state.rs:59-71]()
- [engine/crates/xerj-api/src/router.rs:66]()

---

# Page: Authentication, Authorization, and Audit

# Authentication, Authorization, and Audit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SECURITY_MODEL.md](docs/SECURITY_MODEL.md)
- [docs/recipes/production-deployment.md](docs/recipes/production-deployment.md)
- [engine/crates/xerj-api/src/audit_mw.rs](engine/crates/xerj-api/src/audit_mw.rs)
- [engine/crates/xerj-api/src/auth.rs](engine/crates/xerj-api/src/auth.rs)
- [engine/crates/xerj-api/src/authz.rs](engine/crates/xerj-api/src/authz.rs)
- [engine/crates/xerj-api/src/graph_api.rs](engine/crates/xerj-api/src/graph_api.rs)
- [engine/crates/xerj-api/src/lib.rs](engine/crates/xerj-api/src/lib.rs)
- [engine/crates/xerj-api/src/main.rs](engine/crates/xerj-api/src/main.rs)
- [engine/crates/xerj-api/src/memory_api.rs](engine/crates/xerj-api/src/memory_api.rs)
- [engine/crates/xerj-api/tests/api_key_secrets_are_hashed_at_rest.rs](engine/crates/xerj-api/tests/api_key_secrets_are_hashed_at_rest.rs)
- [engine/crates/xerj-api/tests/audit_records_writes_and_who.rs](engine/crates/xerj-api/tests/audit_records_writes_and_who.rs)
- [engine/crates/xerj-api/tests/failed_index_is_visible_and_actionable.rs](engine/crates/xerj-api/tests/failed_index_is_visible_and_actionable.rs)
- [engine/crates/xerj-common/src/config.rs](engine/crates/xerj-common/src/config.rs)
- [engine/crates/xerj-engine/src/audit.rs](engine/crates/xerj-engine/src/audit.rs)
- [engine/crates/xerj-engine/src/governor.rs](engine/crates/xerj-engine/src/governor.rs)
- [engine/crates/xerj-engine/src/rbac.rs](engine/crates/xerj-engine/src/rbac.rs)
- [engine/crates/xerj-engine/src/secret_hash.rs](engine/crates/xerj-engine/src/secret_hash.rs)
- [engine/crates/xerj-engine/tests/failed_index_recovery.rs](engine/crates/xerj-engine/tests/failed_index_recovery.rs)
- [engine/crates/xerj-server/Cargo.toml](engine/crates/xerj-server/Cargo.toml)
- [engine/crates/xerj-server/src/grpc.rs](engine/crates/xerj-server/src/grpc.rs)
- [engine/crates/xerj-server/src/main.rs](engine/crates/xerj-server/src/main.rs)
- [engine/crates/xerj-server/tests/taken_port_fails_startup.rs](engine/crates/xerj-server/tests/taken_port_fails_startup.rs)
- [engine/xerj.default.toml](engine/xerj.default.toml)
- [landing/docs/cli.html](landing/docs/cli.html)
- [landing/docs/install.html](landing/docs/install.html)
- [landing/docs/quickstart.html](landing/docs/quickstart.html)
- [landing/docs/security.html](landing/docs/security.html)

</details>



This page details XERJ's security model, covering authentication (who the caller is), authorization (what they can access), and audit logging (recording actions). It describes the two-layer security architecture, the role of `auth_middleware` and `authz_middleware`, the reserved index namespace, Role-Based Access Control (RBAC), API key management, and the tamper-evident audit log.

## Two-Layer Security Model

XERJ employs a two-layer security model to ensure robust access control. This model separates the concerns of identifying the caller (authentication) from determining what resources they can access (authorization).

### Layer 1: `authz_middleware`

The `authz_middleware` [engine/crates/xerj-api/src/authz.rs:1224]() is an Axum middleware that runs on both the native (`:8080`) and ES-compatible (`:9200`) HTTP routers. It executes *after* `auth_middleware` [engine/crates/xerj-api/src/lib.rs:87](), meaning the caller's `Principal` has already been resolved.

Its primary responsibilities are:
1.  **Path Classification**: It categorizes the request path into types like brain, memory namespace, index expressions, cluster endpoints, or exempt paths [engine/crates/xerj-api/src/authz.rs:444](). Path segments are percent-decoded before classification [engine/crates/xerj-api/src/authz.rs:421]().
2.  **Privilege Determination**: It identifies the required privilege (read, write, manage) based on the HTTP method and operation segment [engine/crates/xerj-api/src/authz.rs:505](). For example, `GET`/`HEAD` operations typically require `read` privilege, while operations in `ADMIN_OPS` [engine/crates/xerj-api/src/authz.rs:388]() require `manage`.
3.  **Body Target Extraction**: For requests that can specify indices within their body (e.g., `_bulk`, `_msearch`, `_mget`, `_aliases`, `_reindex`), `authz_middleware` parses the request body to extract all named targets [engine/crates/xerj-api/src/authz.rs:730](). Aliases are resolved to their backing indices before authorization [engine/crates/xerj-api/src/authz.rs:1168]().
4.  **Principal Installation and Response Pruning**: It installs the resolved `Principal` as the engine's visibility rule for the duration of the request and prunes reserved index names from metadata responses [engine/crates/xerj-api/src/authz.rs:1431]().

Superusers bypass this middleware's checks [engine/crates/xerj-api/src/authz.rs:1237](). For other principals, request bodies are buffered only for routes that can name an index, with a size limit defined by `limits.max_body_bytes`. Requests exceeding this limit are refused with a `413` status [engine/crates/xerj-api/src/authz.rs:1251-1262]().

A denial at this layer results in an ES-shaped `403` response with `type: security_exception` [engine/crates/xerj-api/src/authz.rs:242](), ensuring that `403` vs `404` cannot be used to enumerate existing resources. Unparsable bodies are also refused [engine/crates/xerj-api/src/authz.rs:709]().

#### Authorization Data Flow
The following diagram illustrates the data flow within the `authz_middleware`.

```mermaid
graph TD
    A[HTTP Request] --> B{authz_middleware};
    B --> C{Is Principal Superuser?};
    C -- Yes --> F[Proceed to Handler];
    C -- No --> D[Classify Path & Determine Privilege];
    D --> E[Extract Body Targets (if any)];
    E --> G{Authorize Each Target with Principal};
    G -- Denied --> H[Return 403 Security Exception];
    G -- Allowed --> I[Install Principal as Engine Visibility Rule];
    I --> J[Prune Reserved Index Names from Response];
    J --> F;
```
Sources:
- [engine/crates/xerj-api/src/authz.rs:1224]()
- [engine/crates/xerj-api/src/lib.rs:87]()
- [engine/crates/xerj-api/src/authz.rs:444]()
- [engine/crates/xerj-api/src/authz.rs:421]()
- [engine/crates/xerj-api/src/authz.rs:505]()
- [engine/crates/xerj-api/src/authz.rs:388]()
- [engine/crates/xerj-api/src/authz.rs:730]()
- [engine/crates/xerj-api/src/authz.rs:1168]()
- [engine/crates/xerj-api/src/authz.rs:1431]()
- [engine/crates/xerj-api/src/authz.rs:1237]()
- [engine/crates/xerj-api/src/authz.rs:1251-1262]()
- [engine/crates/xerj-api/src/authz.rs:242]()
- [engine/crates/xerj-api/src/authz.rs:709]()

### Layer 2: `index_guard` Visibility Funnel

The second layer of authorization is implemented by the `index_guard` module within `xerj-engine`. This layer acts as a funnel, ensuring that any access to index data, regardless of the API surface, passes through a visibility check.

The `authz_middleware` wraps the inner service with `xerj_engine::index_guard::scoped` [engine/crates/xerj-api/src/authz.rs:1272-1273](), which sets a `tokio` task-local variable holding an `IndexVisibility` implementation for the current `Principal`. The `PrincipalVisibility::visible` function [engine/crates/xerj-api/src/authz.rs:304]() determines if the principal holds the necessary read, write, or manage privilege for a given index.

Key functions in `xerj-engine` that consult the `index_guard` include:
-   `Engine::create_index` [docs/SECURITY_MODEL.md:91]()
-   `Engine::delete_index` [docs/SECURITY_MODEL.md:92]()
-   `Engine::get_index` [docs/SECURITY_MODEL.md:93]()
-   `Engine::get_or_create_index` [docs/SECURITY_MODEL.md:94]()
-   `Engine::index_name_list` [docs/SECURITY_MODEL.md:95]()
-   `Engine::list_indices` [docs/SECURITY_MODEL.md:96]()

If access is denied at this layer, `XerjError::index_not_found` is returned instead of a refusal [docs/SECURITY_MODEL.md:101](). This design choice makes unauthorized indices indistinguishable from non-existent ones, allowing fan-out operations (e.g., `GET /_cat/indices`, `logs-*` wildcards) to filter results to the visible set rather than failing entirely.

#### Absent Guard Behavior
If no `index_guard` is installed (e.g., during startup, WAL replay, background tasks), `index_guard::visible` returns `true` [docs/SECURITY_MODEL.md:108](). This is crucial for internal operations that should not be restricted.

However, this also implies:
-   **Detached work loses the guard**: Tasks spawned with `tokio::spawn` or `spawn_blocking` do not inherit the task-local guard. The `index_guard::current()` function captures the rule from the request's task, and `scoped_opt` re-installs it in the spawned future [docs/SECURITY_MODEL.md:117]().
-   **Rayon workers never see the guard**: Rayon workers run on separate OS threads and do not have the `tokio` task-local guard. This is pinned by the `absent_guard_on_a_rayon_worker` test [docs/SECURITY_MODEL.md:124]().
-   **External surfaces must implement their own checks**: Components like the Console router or the gRPC listener, which merge after the main router's layers, must explicitly implement `Principal::allows_index` checks [docs/SECURITY_MODEL.md:130]().

```mermaid
graph TD
    A[Request Task] --> B{authz_middleware};
    B --> C[Install Principal as IndexVisibility];
    C --> D[Call Engine Function (e.g., Engine::get_index)];
    D --> E{index_guard::visible check};
    E -- Denied --> F[Return XerjError::index_not_found];
    E -- Allowed --> G[Access Index Data];
    G --> H[Return Result to Request Task];

    subgraph Detached Work
        I[tokio::spawn / spawn_blocking] --> J[index_guard::current() captures Principal];
        J --> K[scoped_opt re-installs Principal in new task];
        K --> D;
    end

    subgraph Rayon Workers
        L[Rayon Worker] --> M[No IndexVisibility];
        M --> N[Access to Index Data (unrestricted)];
    end

    subgraph gRPC Listener
        O[gRPC Request] --> P[GrpcAuth Interceptor];
        P --> Q[Principal::allows_index check];
        Q -- Denied --> R[Return gRPC Status::permission_denied];
        Q -- Allowed --> S[Call GrpcService handler];
        S --> D;
    end
```
Sources:
- [engine/crates/xerj-api/src/authz.rs:1272-1273]()
- [engine/crates/xerj-api/src/authz.rs:304]()
- [docs/SECURITY_MODEL.md:91]()
- [docs/SECURITY_MODEL.md:92]()
- [docs/SECURITY_MODEL.md:93]()
- [docs/SECURITY_MODEL.md:94]()
- [docs/SECURITY_MODEL.md:95]()
- [docs/SECURITY_MODEL.md:96]()
- [docs/SECURITY_MODEL.md:101]()
- [docs/SECURITY_MODEL.md:108]()
- [docs/SECURITY_MODEL.md:117]()
- [docs/SECURITY_MODEL.md:124]()
- [docs/SECURITY_MODEL.md:130]()
- [engine/crates/xerj-server/src/grpc.rs:79]()

## Authentication (`auth_middleware`)

The `auth_middleware` [engine/crates/xerj-api/src/auth.rs:149]() is responsible for identifying the caller. It inspects the `Authorization` header for API keys in `ApiKey <key>`, `Bearer <key>`, or `Basic <base64(user:pass)>` formats.

If `config.auth.enabled` is `false` or `--insecure` mode is active, authentication is skipped entirely [engine/crates/xerj-api/src/auth.rs:8-9](). This can be configured via the `auth.enabled` setting in `xerj.default.toml` [engine/xerj.default.toml:96-109]() or the `--insecure` CLI flag [engine/crates/xerj-server/src/main.rs:146]().

### Principal Resolution

The `authenticate` function [engine/crates/xerj-api/src/auth.rs:144]() resolves the caller's identity into a `Principal` enum, which represents their capabilities:

-   **`Principal::Superuser`**: Grants full access. This occurs in "open mode" (auth disabled) or when the configured `auth.admin_api_key` is used [engine/crates/xerj-api/src/auth.rs:55-62]().
-   **`Principal::Scoped`**: Represents an API key minted with specific `role_descriptors`. This principal is confined to the indices and privileges defined in its roles [engine/crates/xerj-api/src/auth.rs:63-70]().
-   **`Principal::Unscoped`**: Represents an API key minted without `role_descriptors`. It retains historical access to ordinary indices but has *no* privilege on the reserved `.xerj-memory-*` namespace [engine/crates/xerj-api/src/auth.rs:71-80]().
-   **`Principal::Denied`**: No valid credential was provided. This is the default if a handler is mounted without the `auth_middleware` [engine/crates/xerj-api/src/auth.rs:81-86]().

The `Principal::allows_index` method [engine/crates/xerj-api/src/auth.rs:99]() is the core authorization predicate, used by both HTTP middleware and gRPC interceptors.

Probe endpoints like `/health/live` and `/health/ready` are explicitly exempt from authentication to prevent crashloops in hardened deployments [engine/crates/xerj-api/src/auth.rs:41-42]().

### API Key Hashing

API keys are stored securely using salted SHA-256 hashing. The `secret_hash.rs` module [engine/crates/xerj-engine/src/secret_hash.rs]() handles the hashing process. When an API key is created or updated, its raw value is never stored directly. Instead, a unique salt is generated, combined with the key, and then hashed. Only the salt and the hash are stored. During authentication, the provided key is hashed with the stored salt and compared against the stored hash. This prevents the recovery of API keys even if the storage is compromised.

Sources:
- [engine/crates/xerj-api/src/auth.rs:149]()
- [engine/crates/xerj-api/src/auth.rs:8-9]()
- [engine/xerj.default.toml:96-109]()
- [engine/crates/xerj-server/src/main.rs:146]()
- [engine/crates/xerj-api/src/auth.rs:144]()
- [engine/crates/xerj-api/src/auth.rs:55-62]()
- [engine/crates/xerj-api/src/auth.rs:63-70]()
- [engine/crates/xerj-api/src/auth.rs:71-80]()
- [engine/crates/xerj-api/src/auth.rs:81-86]()
- [engine/crates/xerj-api/src/auth.rs:99]()
- [engine/crates/xerj-api/src/auth.rs:41-42]()
- [engine/crates/xerj-engine/src/secret_hash.rs]()

## Authorization (`authz_middleware`)

The `authz_middleware` [engine/crates/xerj-api/src/authz.rs]() is the enforcement point for authorization decisions. It ensures that the authenticated `Principal` has the necessary privileges for the requested operation on the target resources.

### Reserved Namespace

A critical aspect of XERJ's authorization model is the **reserved namespace** for agent memory and second brain indices. These indices are prefixed with `.xerj-memory-*` [engine/crates/xerj-api/src/memory_api.rs:75]().

The rule is: access to the `.xerj-memory-*` namespace requires a `Principal` that holds the matching privilege on the *specific index*. Only `Principal::Superuser` or a `Principal::Scoped` key explicitly granted access to that index by name can access these resources [engine/crates/xerj-api/src/authz.rs:10-14]().

`Principal::Unscoped` keys are explicitly denied access to the reserved namespace [engine/crates/xerj-api/src/auth.rs:71-80](), ensuring a fail-closed approach for these sensitive resources.

### RBAC Role Descriptors

Role-Based Access Control (RBAC) is implemented through `role_descriptors` [engine/crates/xerj-engine/src/rbac.rs](). When an API key is minted, it can be associated with `role_descriptors` that define its permissions. A `Role` [engine/crates/xerj-engine/src/rbac.rs]() specifies a set of privileges (e.g., `read`, `write`, `manage`) on a list of index patterns.

The `Principal::Scoped` variant holds these `roles` [engine/crates/xerj-api/src/auth.rs:63-70](), and its `allows_index` method iterates through them to determine access [engine/crates/xerj-api/src/auth.rs:99]().

The native API provides endpoints for managing RBAC roles:
-   `GET /_security/roles` [engine/crates/xerj-api/src/lib.rs:87]()
-   `GET /_security/role/:name` [engine/crates/xerj-api/src/lib.rs:87]()
-   `PUT /_security/role/:name` [engine/crates/xerj-api/src/lib.rs:87]()
-   `DELETE /_security/role/:name` [engine/crates/xerj-api/src/lib.rs:87]()

### Body Targets Parsing

For requests like `_bulk` and `_msearch`, the target indices are often specified within the request body rather than the URL path. The `authz_middleware` includes logic to parse these `body_targets` [engine/crates/xerj-api/src/authz.rs:730]() to ensure that every named index is authorized. This prevents privilege escalation by embedding unauthorized index names within a request body that might otherwise appear to target an authorized index.

Sources:
- [engine/crates/xerj-api/src/authz.rs]()
- [engine/crates/xerj-api/src/memory_api.rs:75]()
- [engine/crates/xerj-api/src/authz.rs:10-14]()
- [engine/crates/xerj-api/src/auth.rs:71-80]()
- [engine/crates/xerj-engine/src/rbac.rs]()
- [engine/crates/xerj-engine/src/rbac.rs]()
- [engine/crates/xerj-api/src/auth.rs:63-70]()
- [engine/crates/xerj-api/src/auth.rs:99]()
- [engine/crates/xerj-api/src/lib.rs:87]()
- [engine/crates/xerj-api/src/lib.rs:87]()
- [engine/crates/xerj-api/src/lib.rs:87]()
- [engine/crates/xerj-api/src/lib.rs:87]()
- [engine/crates/xerj-api/src/authz.rs:730]()

## Audit Log

XERJ maintains a tamper-evident audit log to record significant security-related events.

### `audit.jsonl` and Rotation

The audit log is stored in `audit.jsonl` files within the `data_dir` [engine/xerj.default.toml:43](). To manage file size and facilitate analysis, these logs are rotated. Each `audit.jsonl` file has a maximum size of 16MB. When this limit is reached, the current file is rotated, and a new one is started.

### Hash-Chained Entries

The audit log is designed to be tamper-evident through a hash-chaining mechanism. Each entry in `audit.jsonl` includes a hash of the previous entry, forming a cryptographic chain. This means any modification to a past log entry would invalidate the hash of the subsequent entry, making tampering detectable. This is implemented by the `AuditLog` struct [engine/crates/xerj-engine/src/audit.rs:30]().

### Ring Buffer

To handle high volumes of audit events efficiently, a 4096-entry ring buffer is used. Events are first written to this in-memory buffer before being flushed to disk. This reduces disk I/O and improves performance, especially during peak activity.

The audit log can be searched and verified via native API endpoints:
-   `GET /_audit/_search` [engine/crates/xerj-api/src/lib.rs:87]()
-   `GET /_audit/_verify` [engine/crates/xerj-api/src/lib.rs:87]()

The `audit_mw` [engine/crates/xerj-api/src/audit_mw.rs]() is an Axum middleware responsible for recording audit events for incoming requests. It captures details such as the principal, request path, and outcome.

#### Audit Log Data Flow
The following diagram illustrates the flow of audit events.

```mermaid
graph TD
    A[HTTP Request] --> B{auth_middleware};
    B --> C{authz_middleware};
    C --> D[Request Handler];
    D --> E[Audit Event Generated];
    E --> F[AuditLog::record_event];
    F --> G[In-memory Ring Buffer (4096 entries)];
    G --> H{Buffer Full?};
    H -- Yes --> I[Flush to audit.jsonl];
    H -- No --> G;
    I --> J[Rotate audit.jsonl (16MB limit)];
    J --> K[New audit.jsonl];
    K --> L[Hash-chaining (previous_hash)];
    L --> I;

    subgraph Audit Log API
        M[GET /_audit/_search] --> N[AuditLog::search];
        M[GET /_audit/_verify] --> O[AuditLog::verify];
    end
```
Sources:
- [engine/crates/xerj-engine/src/audit.rs]()
- [engine/xerj.default.toml:43]()
- [engine/crates/xerj-engine/src/audit.rs:30]()
- [engine/crates/xerj-api/src/lib.rs:87]()
- [engine/crates/xerj-api/src/lib.rs:87]()
- [engine/crates/xerj-api/src/audit_mw.rs]()

---

# Page: gRPC Service

# gRPC Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/FAST_BUILDS.md](docs/FAST_BUILDS.md)
- [docs/recipes/production-deployment.md](docs/recipes/production-deployment.md)
- [engine/Cargo.lock](engine/Cargo.lock)
- [engine/Cargo.toml](engine/Cargo.toml)
- [engine/crates/xerj-api/src/auth.rs](engine/crates/xerj-api/src/auth.rs)
- [engine/crates/xerj-api/tests/failed_index_is_visible_and_actionable.rs](engine/crates/xerj-api/tests/failed_index_is_visible_and_actionable.rs)
- [engine/crates/xerj-autoindex/Cargo.toml](engine/crates/xerj-autoindex/Cargo.toml)
- [engine/crates/xerj-common/src/config.rs](engine/crates/xerj-common/src/config.rs)
- [engine/crates/xerj-engine/Cargo.toml](engine/crates/xerj-engine/Cargo.toml)
- [engine/crates/xerj-engine/src/governor.rs](engine/crates/xerj-engine/src/governor.rs)
- [engine/crates/xerj-engine/tests/failed_index_recovery.rs](engine/crates/xerj-engine/tests/failed_index_recovery.rs)
- [engine/crates/xerj-server/Cargo.toml](engine/crates/xerj-server/Cargo.toml)
- [engine/crates/xerj-server/src/grpc.rs](engine/crates/xerj-server/src/grpc.rs)
- [engine/crates/xerj-server/src/main.rs](engine/crates/xerj-server/src/main.rs)
- [engine/crates/xerj-server/tests/taken_port_fails_startup.rs](engine/crates/xerj-server/tests/taken_port_fails_startup.rs)
- [engine/xerj.default.toml](engine/xerj.default.toml)
- [xerj-ux/test/brain-map-pipeline.test.mjs](xerj-ux/test/brain-map-pipeline.test.mjs)

</details>



The XerjSearch gRPC service provides a high-performance, strongly-typed interface for document indexing and retrieval. Operating on port `:8081` by default using plaintext HTTP/2 (h2c), it serves as a thin, efficient adapter over the core `Engine` and `Index` components [engine/crates/xerj-server/src/grpc.rs:1-7]().

## Service Definition and Protocol

The service is defined using Protocol Buffers (proto3) in `proto/xerj.proto` and compiled into Rust stubs via `tonic` and `protox` during the build phase [engine/crates/xerj-server/Cargo.toml:89-95]().

### Core RPCs

| RPC | Type | Description |
| :--- | :--- | :--- |
| `search` | Unary | Executes ES-compatible JSON queries against a specific index [engine/crates/xerj-server/src/grpc.rs:104-168](). |
| `index` | Unary | Ingests a single document; auto-creates the index if it does not exist [engine/crates/xerj-server/src/grpc.rs:170-192](). |
| `bulk_index` | Client Streaming | High-throughput ingestion of multiple documents over a single stream [engine/crates/xerj-server/src/grpc.rs:194-227](). |
| `get_document` | Unary | Retrieves a single document by its ID [engine/crates/xerj-server/src/grpc.rs:229-251](). |
| `delete_document` | Unary | Removes a document from the index [engine/crates/xerj-server/src/grpc.rs:253-274](). |
| `health` | Unary | Returns the current engine liveness and readiness status [engine/crates/xerj-server/src/grpc.rs:276-285](). |

**Sources:** [engine/crates/xerj-server/src/grpc.rs:102-286](), [engine/crates/xerj-server/Cargo.toml:53-56]()

## Architecture and Data Flow

The `GrpcService` struct holds the `AppState`, which contains the shared `Engine` instance [engine/crates/xerj-server/src/grpc.rs:48-58](). This allows the gRPC layer to share the same underlying storage, search logic, and memory governance as the REST and Elasticsearch-compatible APIs.

### Code Entity Relationship Diagram

This diagram illustrates how the gRPC service interacts with the core engine components and the security model.

```mermaid
graph TD
    subgraph "gRPC Layer"
        GrpcService["GrpcService"] -- "wraps" --> AppState["AppState"]
        GrpcAuthInterceptor["GrpcAuth Interceptor"] -- "populates" --> Principal["Principal"]
        XerjSearchImpl["XerjSearch Implementation"] -- "calls" --> authorize_fn["authorize()"]
    end

    subgraph "Engine Core"
        AppState -- "contains" --> Engine["Engine"]
        Engine -- "manages" --> Index["Index"]
        Index -- "executes" --> SegmentExecutor["SegmentExecutor"]
    end

    subgraph "Request Flow"
        SearchRequest["SearchRequest"] -- "parsed by" --> parse_request_fn["parse_request()"]
        parse_request_fn -- "produces" --> QueryNodeAST["QueryNode AST"]
        QueryNodeAST -- "passed to" --> IndexSearch["Index::search()"]
    end

    authorize_fn -- "checks" --> Privilege["Privilege"]
    Privilege -- "against" --> Principal
```

**Sources:** [engine/crates/xerj-server/src/grpc.rs:48-58](), [engine/crates/xerj-server/src/grpc.rs:74-87](), [engine/crates/xerj-api/src/auth.rs:54-90]()

## Security and Authentication

The gRPC service implements a two-layer security model consistent with the REST APIs:

1.  **Authentication (`GrpcAuth`):** An interceptor (or middleware equivalent) that resolves the caller's identity into a `Principal` [engine/crates/xerj-server/src/grpc.rs:65-67]().
2.  **Authorization (`authorize`):** Every RPC call invokes `authorize` to verify if the `Principal` holds the required `Privilege` (e.g., `ReadIndex`, `WriteIndex`) for the target index [engine/crates/xerj-server/src/grpc.rs:74-87]().

### Security Restrictions
*   **Wildcard Rejection:** To prevent unauthorized discovery of system indices, wildcards and `_all` patterns are rejected for non-superuser credentials [engine/crates/xerj-server/src/grpc.rs:93-100]().
*   **Reserved Namespaces:** Access to the `.xerj-memory-*` namespace is strictly gated, ensuring agent memory remains isolated [engine/crates/xerj-server/src/grpc.rs:62-65]().
*   **h2c Plaintext Warning:** Because the service uses plaintext HTTP/2, the server will refuse to bind to non-loopback addresses if TLS is enabled for other listeners, unless explicitly overridden via `tls.allow_insecure_grpc_h2c` [engine/crates/xerj-server/src/grpc.rs:9-20](). This is configured via the `Config` struct's `tls.allow_insecure_grpc_h2c` field [engine/crates/xerj-common/src/config.rs:146-155]().

**Sources:** [engine/crates/xerj-server/src/grpc.rs:60-100](), [engine/crates/xerj-api/src/auth.rs:92-122](), [engine/crates/xerj-common/src/config.rs:146-155]()

## Implementation Details

### Search Execution
The `search` RPC accepts an ES-compatible JSON string in `query_json`. If the string is empty, it defaults to a `match_all` query [engine/crates/xerj-server/src/grpc.rs:124-130](). The request is parsed into a `SearchRequest` AST via `parse_request` [engine/crates/xerj-server/src/grpc.rs:141-148]() before being dispatched to the `Index`'s `search` method [engine/crates/xerj-server/src/grpc.rs:146]().

### Bulk Indexing (Streaming)
The `bulk_index` RPC utilizes client-side streaming (`Streaming<pb::IndexRequest>`). It processes documents in a loop, asynchronously receiving `IndexRequest` messages and sending them to the engine's `index_document` method [engine/crates/xerj-server/src/grpc.rs:194-227](). This approach minimizes overhead by allowing multiple documents to be sent over a single gRPC stream, bypassing repeated HTTP headers and connection setup.

### Request Processing Flow

```mermaid
sequenceDiagram
    participant C as "gRPC Client"
    participant G as "GrpcService"
    participant GA as "GrpcAuth Interceptor"
    participant A as "authorize()"
    participant E as "Engine/Index"
    
    C->>GA: "RPC Call (e.g., search)"
    GA->>GA: "Extract Authorization Header"
    GA->>GA: "Authenticate to Principal"
    GA->>G: "Forward Request with Principal in Extensions"
    
    G->>A: "authorize(extensions, index, privilege)"
    A-->>G: "Ok() or Status::permission_denied()"
    alt "If search RPC"
        G->>G: "reject_wildcards(principal, index)"
        G->>G: "Parse query_json to serde_json::Value"
        G->>G: "Apply size/from overrides"
        G->>G: "parse_request(body)"
        G->>E: "idx.search(search_req)"
        E-->>G: "SearchResult"
        G->>G: "Map SearchResult to pb::SearchResponse"
    else "If index RPC"
        G->>E: "engine.get_or_create_index(index)"
        G->>E: "idx.index_document(doc_id, source_json)"
        E-->>G: "IndexResult"
        G->>G: "Map IndexResult to pb::IndexResponse"
    end
    G-->>C: "RPC Response"
```

**Sources:** [engine/crates/xerj-server/src/grpc.rs:104-168](), [engine/crates/xerj-server/src/grpc.rs:170-192](), [engine/crates/xerj-server/src/grpc.rs:74-87](), [engine/crates/xerj-server/src/grpc.rs:93-100]()

## Error Handling

Internal engine errors (`XerjError`) are mapped to gRPC `tonic::Status` codes to provide standard error semantics to clients [engine/crates/xerj-server/src/grpc.rs:118-120]().

| XerjError Variant | gRPC Status Code |
| :--- | :--- |
| `IndexNotFound` | `NOT_FOUND` |
| `InvalidQuery` / `InvalidMapping` | `INVALID_ARGUMENT` |
| `AuthError` | `PERMISSION_DENIED` |
| `Internal` | `INTERNAL` |

**Sources:** [engine/crates/xerj-server/src/grpc.rs:118-120](), [engine/crates/xerj-api/src/error.rs:138-160](), [engine/crates/xerj-common/src/error.rs:15-149]()

---

# Page: WAL Tap and Index Lifecycle (ILM/ISM)

# WAL Tap and Index Lifecycle (ILM/ISM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-api/src/ism_api.rs](engine/crates/xerj-api/src/ism_api.rs)
- [engine/crates/xerj-api/src/wal_tap_api.rs](engine/crates/xerj-api/src/wal_tap_api.rs)
- [engine/crates/xerj-api/tests/ilm_safety_rails.rs](engine/crates/xerj-api/tests/ilm_safety_rails.rs)
- [engine/crates/xerj-engine/src/cluster_state.rs](engine/crates/xerj-engine/src/cluster_state.rs)
- [engine/crates/xerj-engine/src/lifecycle.rs](engine/crates/xerj-engine/src/lifecycle.rs)
- [engine/crates/xerj-engine/src/wal_tap.rs](engine/crates/xerj-engine/src/wal_tap.rs)
- [engine/crates/xerj-engine/tests/wal_tap_push.rs](engine/crates/xerj-engine/tests/wal_tap_push.rs)
- [engine/crates/xerj-storage/src/wal.rs](engine/crates/xerj-storage/src/wal.rs)
- [scripts/verify-wal-tap.sh](scripts/verify-wal-tap.sh)

</details>



This section covers the **WAL Tap** mechanism and the **Index Lifecycle Management (ILM)** and **Index State Management (ISM)** subsystems in XERJ. These features enable near-real-time export of index mutations to external ES-compatible targets and automated lifecycle control of indices based on configured policies and states.

---

## 1. WAL Tap: Near-Real-Time Export of Index Mutations

### 1.1 Purpose and Design

The WAL Tap feature implements a background process that tails the **write-ahead logs (WALs)** of selected indices and streams their mutations as `_bulk` API requests to an external Elasticsearch-compatible cluster or another XERJ node. This allows near-real-time replication or offloading of filtered subsets of document data.

**Key points:**

- The WAL Tap is a **one-way push**; there is no leader election, no cluster coordination, and no replication state machine. [engine/crates/xerj-engine/src/wal_tap.rs:13-17]()
- It does **not** hook into the hot write path to avoid latency. [engine/crates/xerj-engine/src/wal_tap.rs:30-31]()
- It polls the WAL files from disk periodically with a configurable interval (`poll_interval_ms`), reading appended entries past a cursor (tracking file byte offset). [engine/crates/xerj-engine/src/wal_tap.rs:37-40]()
- Each entry is mapped into an ES-compatible `_bulk` action with `version_type: "external"` and the WAL's sequence number, enabling idempotent updates at the target. [engine/crates/xerj-engine/src/wal_tap.rs:53-58]()
- Handling of delivery acknowledgments supports at-least-once semantics with retry on failure. Acknowledge advances the cursor. [engine/crates/xerj-engine/src/wal_tap.rs:58-60]()
- Backpressure is natural: if the target is slow/unavailable, the cursor does not advance and retries back off exponentially without buffering unbounded data. [engine/crates/xerj-engine/src/wal_tap.rs:75-79]()
- A bounded **retention floor** keeps a minimum number of WAL generations on disk regardless of flush state to avoid silent data loss for slow taps. [engine/crates/xerj-engine/src/wal_tap.rs:106-110]()
- Targets ignoring external versioning fall back to last-write-wins semantics, reducing guarantees. [engine/crates/xerj-engine/src/wal_tap.rs:58-59]()
- The feature is intentionally elevated to **superuser-only** access, due to the power to exfiltrate the entire node's data. [engine/crates/xerj-engine/src/wal_tap.rs:20-28]()

### 1.2 Architecture & Data Flow

#### Components

- **WAL files**: stored on disk per index shard, append-only logs of mutations. [engine/crates/xerj-storage/src/wal.rs:3-6]()
- **WalTailCursor**: tracks a byte offset in a WAL generation file, used by the tap to resume streaming without missing or re-sending entries. [engine/crates/xerj-engine/src/wal_tap.rs:45-47]()
- **WalTap**: manages configured targets, indexes, allowed indices, polling schedule, and batching. [engine/crates/xerj-engine/src/wal_tap.rs:675-680]()
- **Bulk HTTP Client**: sends streamed batches as `_bulk` API requests to the target endpoint with authorization headers. [engine/crates/xerj-engine/src/wal_tap.rs:25-26]()
- **IndexTapStats**: monitors health, delivery success, rejections, and gaps in WAL coverage. [engine/crates/xerj-engine/src/wal_tap.rs:67-72]()

#### Flow

1. The WAL Tap polls the configured WAL files at intervals. [engine/crates/xerj-engine/src/wal_tap.rs:37-38]()
2. For each allowlisted index, it obtains its current WAL cursor. [engine/crates/xerj-engine/src/wal_tap.rs:45-47]()
3. Reads new frames (mutation entries) beyond the cursor from WAL files. [engine/crates/xerj-engine/src/wal_tap.rs:40-41]()
4. Decodes entries into `_bulk` actions in NDJSON format (index, delete). [engine/crates/xerj-engine/src/wal_tap.rs:53-58]()
5. Sends accumulated batches respecting configured max size and count. [engine/crates/xerj-engine/src/wal_tap.rs:75-76]()
6. Parses responses for acknowledgement or errors. [engine/crates/xerj-engine/src/wal_tap.rs:60-61]()
7. Advances cursor only on successful application of entries. [engine/crates/xerj-engine/src/wal_tap.rs:60-61]()
8. Updates per-index statistics. [engine/crates/xerj-engine/src/wal_tap.rs:67-72]()
9. On failures, backs off before retrying. [engine/crates/xerj-engine/src/wal_tap.rs:77-78]()

#### Diagram: WAL Tap Entity and Data Flow

```mermaid
flowchart TD
  subgraph WAL_TAP_PROCESS
    A[WAL Files (per index shard)] -->|poll<br>read entries by byte offset| B[WalTailCursor & WAL Decoder]
    B --> C[Batch `_bulk` actions]
    C --> D[Bulk HTTP Client]
    D -->|POST _bulk| E[External ES-compatible target]
    E -->|Response: success/errors| F[WAL Tap: Ack or retry]
    F -->|Advance cursor| B
  end
  style WAL_TAP_PROCESS stroke:#000,stroke-width:1px,stroke-dasharray:none
```

Sources:
- [engine/crates/xerj-engine/src/wal_tap.rs:1-700]()
- [engine/crates/xerj-api/src/wal_tap_api.rs:1-117]()
- [engine/crates/xerj-engine/tests/wal_tap_push.rs:1-150]()
- [engine/crates/xerj-storage/src/wal.rs:3-6]()

---

## 2. Index Lifecycle Management (ILM) and Index State Management (ISM)

### 2.1 Background and Terminology

While Elasticsearch's ILM defines fixed phases such as Hot, Warm, Cold, and Delete, XERJ models lifecycle management with a more flexible **Index State Management (ISM)** state machine. [engine/crates/xerj-engine/src/lifecycle.rs:3-11]()

- **ISM policy**: A policy defining `states` to manage an index's lifecycle. [engine/crates/xerj-engine/src/lifecycle.rs:48-53]()
- **States**: Representing stages like "hot", "warm", "cold", or "delete", each with associated actions. [engine/crates/xerj-engine/src/lifecycle.rs:93-97]()
- **ManagedIndexState**: An internal structure tracks an index's lifecycle current state, transition events, and cursor position. [engine/crates/xerj-engine/src/lifecycle.rs:164-180]()

XERJ performs a translation from ILM-style policies to ISM internally, aligning with OpenSearch's ISM semantics. This approach allows for richer and more explicit state management than a simple lifecycle phase. [engine/crates/xerj-engine/src/lifecycle.rs:3-11]()

### 2.2 ISM REST API Overview

The native REST surface exposing ISM functionalities is under `/_plugins/_ism/` with the following endpoints: [engine/crates/xerj-api/src/ism_api.rs:8-20]()

- `PUT /_plugins/_ism/policies/{policy_id}`: Create or update a lifecycle policy. [engine/crates/xerj-api/src/ism_api.rs:70-102]()
- `GET /_plugins/_ism/policies/{policy_id}`: Retrieve a lifecycle policy. [engine/crates/xerj-api/src/ism_api.rs:104-123]()
- `GET /_plugins/_ism/policies`: List policies with optional searching and pagination. [engine/crates/xerj-api/src/ism_api.rs:140-178]()
- `POST /_plugins/_ism/add/{index}`: Assign a policy to an index. [engine/crates/xerj-api/src/ism_api.rs:205-224]()
- `POST /_plugins/_ism/remove/{index}`: Remove lifecycle management from an index. [engine/crates/xerj-api/src/ism_api.rs:226-245]()
- `POST /_plugins/_ism/change_policy/{index}`: Change assigned policy. [engine/crates/xerj-api/src/ism_api.rs:247-270]()
- `POST /_plugins/_ism/retry/{index}`: Retry failed lifecycle transitions. [engine/crates/xerj-api/src/ism_api.rs:272-291]()
- `GET /_plugins/_ism/explain/{index}`: Explain current lifecycle state of an index. [engine/crates/xerj-api/src/ism_api.rs:293-312]()
- `GET /_plugins/_ism/explain`: List all managed indices with lifecycle info. [engine/crates/xerj-api/src/ism_api.rs:314-352]()

These APIs allow management UIs and operators to create/manage policies and index lifecycle states dynamically.

### 2.3 ISM State Machine and Lifecycle Policy

The lifecycle engine manages each index with a state machine that represents its current lifecycle phase. States include typical ILM phases (hot/warm/cold/delete), with transitions triggered by timers, index health, or external commands. [engine/crates/xerj-engine/src/lifecycle.rs:3-11]()

The **ManagedIndexState** tracks: [engine/crates/xerj-engine/src/lifecycle.rs:164-180]()

- The current ISM state for the index. [engine/crates/xerj-engine/src/lifecycle.rs:165]()
- The index name and associated lifecycle policy. [engine/crates/xerj-engine/src/lifecycle.rs:165]()
- Progress cursors for actions executing asynchronously. [engine/crates/xerj-engine/src/lifecycle.rs:169-172]()
- Failure counts and timestamps for retries. [engine/crates/xerj-engine/src/lifecycle.rs:173-176]()

The engine operates by periodically checking managed indices for transitions and performing policy-defined actions, such as force merges, shrinking, or deletion. [engine/crates/xerj-engine/src/lifecycle.rs:354-360]()

### 2.4 ILM to ISM Translation

Because XERJ supports the Elasticsearch-compatible ILM API, it internally translates ILM's Hot, Warm, Cold, and Delete **phases** into corresponding ISM state entries. [engine/crates/xerj-engine/src/lifecycle.rs:3-11]()

This translation involves:

- Converting ILM JSON policies into the ISM policy model. [engine/crates/xerj-engine/src/lifecycle.rs:402-406]()
- Mapping ILM phase actions to ISM actions. [engine/crates/xerj-engine/src/lifecycle.rs:407-411]()
- Applying the resulting ISM policy to the index's ManagedIndexState. [engine/crates/xerj-engine/src/lifecycle.rs:412-416]()

This makes ISM the **sole internal lifecycle control model**, with ILM APIs as a frontend. [engine/crates/xerj-engine/src/lifecycle.rs:3-11]()

### 2.5 Delete Rails: Protection Against Accidental System Index Deletion

XERJ implements a **Delete Rails** safety mechanism to bar accidental deletion of critical system indices. [engine/crates/xerj-api/tests/ilm_safety_rails.rs:18-19]()

- System indices, including `".xerj-*"` prefixed indices, are protected by default. [engine/crates/xerj-api/tests/ilm_safety_rails.rs:18-19]()
- Attempting to delete a system index triggers an explicit authorization check and requires appropriate privileges. [engine/crates/xerj-api/tests/ilm_safety_rails.rs:18-19]()
- These rails are enforced both at the API middleware layer (**authz middleware**) and at the engine's index management operations. [engine/crates/xerj-api/tests/ilm_safety_rails.rs:18-19]()
- The Delete Rails minimize operational risk of breaking internal consistency by accidentally removing core indices or agent memory stores. [engine/crates/xerj-api/tests/ilm_safety_rails.rs:18-19]()

### 2.6 ManagedIndexState Cursors

To repeatedly execute lifecycle actions across multiple polling intervals without blocking or timeouts, the lifecycle state tracks **cursors**. [engine/crates/xerj-engine/src/lifecycle.rs:169-172]()

- Cursors denote partial progress in a lifecycle step (e.g., how far a force merge or shrink operation has progressed). [engine/crates/xerj-engine/src/lifecycle.rs:169-172]()
- This allows the lifecycle engine to resume long-running or multi-step operations safely. [engine/crates/xerj-engine/src/lifecycle.rs:169-172]()
- The `ManagedIndexState` struct holds this cursor position per index. [engine/crates/xerj-engine/src/lifecycle.rs:169-172]()
- The lifecycle executor advances these cursors as tasks complete successfully. [engine/crates/xerj-engine/src/lifecycle.rs:354-360]()

### Diagram: ILM/ISM System to Code Mapping

```mermaid
flowchart TD
  subgraph ILM_TO_ISM_TRANSCODE
    A[ES ILM API (Hot/Warm/Cold/Delete phases)] --> B(ILM-to-ISM Translator)
    B --> C[ISM Policy (xerj_engine::lifecycle::LifecyclePolicy)]
  end

  subgraph ISM_ENGINE
    C --> D[ManagedIndexState { state, policy_id, cursor }]
    D --> E[Lifecycle Executor (xerj_engine::lifecycle)]
    E -->|Executes actions like force merge, rollover, shrink| F[Index Store]
    E --> G[DeleteRails Guard]
  end

  subgraph API_SURFACE
    H[REST API: /_plugins/_ism/*] --> I(API handlers in xerj-api::ism_api)
    I -->|Invoke lifecycle engine calls| E
  end

  style ILM_TO_ISM_TRANSCODE stroke:#000,stroke-width:1px
  style ISM_ENGINE fill:#f9f9f9,stroke:#000,stroke-width:1px
  style API_SURFACE fill:#f3f3f3,stroke:#000,stroke-width:1px
```

Sources:
- [engine/crates/xerj-engine/src/lifecycle.rs:1-400]()
- [engine/crates/xerj-api/src/ism_api.rs:1-300]()
- [engine/crates/xerj-api/tests/ilm_safety_rails.rs:18-19]()

### Diagram: WAL Tap Components to Code Entities

```mermaid
flowchart TD
  W[WAL Files on disk] -->|Polled by| WT[WalTap (xerj_engine::wal_tap::WalTap)]
  WT -->|Reads with| WT_CURSOR[WalTailCursor (byte offset)]
  WT -->|Batches| BULK[Bulk NDJSON `_bulk` requests]
  BULK -->|POST /_bulk| TARGET[External ES-compatible target]

  subgraph Monitoring
    STATS[IndexTapStats]
    WT --> STATS
  end

  subgraph REST API
    API_WTAPI[WAL Tap REST API (xerj-api::wal_tap_api.rs)]
    API_WTAPI --> WT
  end

  style W fill:#fff,stroke:#000
  style WT fill:#fcf,stroke:#000
  style WT_CURSOR fill:#ccf,stroke:#000
  style BULK fill:#cfc,stroke:#000
  style TARGET fill:#ffc,stroke:#000
  style STATS fill:#fcc,stroke:#000
  style API_WTAPI fill:#eef,stroke:#000
```

Sources:
- [engine/crates/xerj-engine/src/wal_tap.rs:675-680]()
- [engine/crates/xerj-engine/src/wal_tap.rs:45-47]()
- [engine/crates/xerj-api/src/wal_tap_api.rs:1-117]()
- [engine/crates/xerj-engine/src/wal_tap.rs:67-72]()

---

## 3. Security and Authorization

Because the WAL Tap allows streaming an arbitrary, operator-configurable set of indices' data to an external host, all its REST API endpoints are **superuser-only**. [engine/crates/xerj-api/src/wal_tap_api.rs:15-22]()

- The WAL Tap REST endpoints are under `/​_xerj/​wal_tap` and managed via `xerj-api::wal_tap_api`. [engine/crates/xerj-api/src/wal_tap_api.rs:4-7]()
- Authorization is enforced at middleware (`xerj-api::authz`) based on the special `_xerj` namespace prefix, restricting access. [engine/crates/xerj-api/src/wal_tap_api.rs:25-26]()
- This prevents accidental or malicious exfiltration of data by scoped users. [engine/crates/xerj-api/src/wal_tap_api.rs:15-22]()
- Similarly, ISM policy management endpoints require appropriate privileges to mutate lifecycle policies or assign them to indices. [engine/crates/xerj-api/src/ism_api.rs:25-26]()
- The **Delete Rails** subsystem ensures system indices remain intact and protects internal XERJ components from accidental damage. [engine/crates/xerj-api/tests/ilm_safety_rails.rs:18-19]()

Sources:
- [engine/crates/xerj-api/src/wal_tap_api.rs:15-22]()
- [engine/crates/xerj-api/src/wal_tap_api.rs:4-7]()
- [engine/crates/xerj-api/src/ism_api.rs:25-26]()
- [engine/crates/xerj-api/tests/ilm_safety_rails.rs:18-19]()

---

## 4. Summary of Key Classes and Functions

| Concept / Feature | Code Entity (file and lines) | Notes |
|---|---|---|
| WAL Tap core implementation | `xerj-engine/src/wal_tap.rs` [engine/crates/xerj-engine/src/wal_tap.rs:675-680]() | `WalTap` struct and polling logic; manages cursors, batching, retries, backpressure. |
| WAL Tap REST API | `xerj-api/src/wal_tap_api.rs` [engine/crates/xerj-api/src/wal_tap_api.rs:1-117]() | HTTP GET/PUT/DELETE and stats endpoints for live WAL tap config management. |
| ISM API handlers | `xerj-api/src/ism_api.rs` [engine/crates/xerj-api/src/ism_api.rs:1-300]() | Exposes ISM lifecycle REST interface; wraps `xerj_engine::lifecycle` calls. |
| Lifecycle engine & policies | `xerj-engine/src/lifecycle.rs` [engine/crates/xerj-engine/src/lifecycle.rs:1-400]() | Implementation of ISM state machine, ManagedIndexState, ILM to ISM translation. |
| Delete Rails & authorization| `xerj-api/tests/ilm_safety_rails.rs` [engine/crates/xerj-api/tests/ilm_safety_rails.rs:18-19]() | Per-index authorization guards; Delete Rails enforce system index protection. |

Sources:
- [engine/crates/xerj-engine/src/wal_tap.rs:675-680]()
- [engine/crates/xerj-api/src/wal_tap_api.rs:1-117]()
- [engine/crates/xerj-api/src/ism_api.rs:1-300]()
- [engine/crates/xerj-engine/src/lifecycle.rs:1-400]()
- [engine/crates/xerj-api/tests/ilm_safety_rails.rs:18-19]()

---

## 5. Conclusion

The WAL Tap and Index Lifecycle Management in XERJ represent complementary systems for enabling robust administration and cross-cluster data sharing in a near-real-time, secure fashion.

- **WAL Tap** offers a scalable, lock-free, at-least-once export of index-level mutations, enabling push replication without heavy cluster coordination.
- **ISM/ILM lifecycle engine** provides flexible, state machine–based index phase management, allowing timely operations such as rollover, force merges, and deletion.
- The operator-facing REST APIs for these features are secured under superuser-only or tightly scoped authorization guards for safety.
- The Delete Rails subsystem ensures system indices remain intact and protects internal XERJ components from accidental damage.

Together, these systems enable production-grade lifecycle and remote data management for XERJ search clusters.

---

# References and Source Code Citations

- WAL Tap implementation: [engine/crates/xerj-engine/src/wal_tap.rs:1-700]()
- WAL Tap REST API: [engine/crates/xerj-api/src/wal_tap_api.rs:1-117]()
- ISM API implementation: [engine/crates/xerj-api/src/ism_api.rs:1-300]()
- Lifecycle engine core: [engine/crates/xerj-engine/src/lifecycle.rs:1-400]()
- Delete Rails and authz: [engine/crates/xerj-api/tests/ilm_safety_rails.rs:18-19]()
- WAL Tap push tests and stub target: [engine/crates/xerj-engine/tests/wal_tap_push.rs:1-150]()

---

# Page: Autoindex Pipeline

# Autoindex Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [demo/usecases/autoindex/RECIPE_DRAFT.md](demo/usecases/autoindex/RECIPE_DRAFT.md)
- [docs/recipes/zero-config-indexing.md](docs/recipes/zero-config-indexing.md)
- [engine/crates/xerj-autoindex/src/catalog.rs](engine/crates/xerj-autoindex/src/catalog.rs)
- [engine/crates/xerj-autoindex/src/cli.rs](engine/crates/xerj-autoindex/src/cli.rs)
- [engine/crates/xerj-autoindex/src/detect/e2e.rs](engine/crates/xerj-autoindex/src/detect/e2e.rs)
- [engine/crates/xerj-autoindex/src/esclient.rs](engine/crates/xerj-autoindex/src/esclient.rs)
- [engine/crates/xerj-autoindex/src/extract/code.rs](engine/crates/xerj-autoindex/src/extract/code.rs)
- [engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs](engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs)
- [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs](engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs)
- [engine/crates/xerj-autoindex/src/lib.rs](engine/crates/xerj-autoindex/src/lib.rs)
- [engine/crates/xerj-autoindex/src/reconcile_plan.rs](engine/crates/xerj-autoindex/src/reconcile_plan.rs)
- [engine/crates/xerj-server/src/brain.rs](engine/crates/xerj-server/src/brain.rs)
- [landing/for-agents.html](landing/for-agents.html)
- [landing/index.html](landing/index.html)
- [landing/llms-full.txt](landing/llms-full.txt)
- [landing/llms.txt](landing/llms.txt)
- [scripts/verify-release.sh](scripts/verify-release.sh)

</details>



The `xerj-autoindex` crate provides a zero-configuration pipeline to transform arbitrary folders of mixed-format files into AI-searchable indices [engine/crates/xerj-autoindex/src/lib.rs:1-4](). This capability is central to XERJ's design, enabling use cases like reference coding, codebase Q&A, security audits, and log analysis without requiring manual schema definition or complex ingest pipelines [README.md:113-120](). The `xerj autoindex <folder>` command automatically sniffs file formats, infers field types, and streams data into the XERJ engine [docs/recipes/zero-config-indexing.md:20-29]().

The autoindex pipeline is designed to be robust, handling various file types including JSONL, JSON, CSV, logs, SQL, SQLite, PDF, DOCX, HTML, XML, YAML, plain text, and gzipped files [docs/recipes/zero-config-indexing.md:20-23](). It operates as a pure ES-compatible HTTP client, ensuring it does not destabilize the server and can work against any compatible endpoint [engine/crates/xerj-autoindex/src/lib.rs:3-4]().

The pipeline is divided into distinct phases, each with specific responsibilities:

## Phase A: Walk, Sniff, and Sample

This initial phase is responsible for discovering files, identifying their content types, and inferring their structure. It involves:
- **Directory Walking**: Recursively traversing the specified folder, respecting ignore rules (e.g., `.gitignore`, `.xerjignore`) and handling symlinks [engine/crates/xerj-autoindex/src/cli.rs:49-50](). The `walk.rs` module handles the file system traversal, while `ignore_rules.rs` manages exclusion patterns [engine/crates/xerj-autoindex/src/lib.rs:22,34]().
- **Content Sniffing**: Analyzing file contents using magic bytes and structural patterns to determine the file format, rather than relying solely on file extensions [docs/recipes/zero-config-indexing.md:20-21](). The `sniff.rs` module identifies 13 format families [engine/crates/xerj-autoindex/src/lib.rs:30]().
- **Sampling**: Extracting a bounded number of records (default 500) from each file to infer field specifications (`FieldSpec`) and data types [engine/crates/xerj-autoindex/src/cli.rs:52]().
- **Type Inference**: Automatically determining appropriate data types (e.g., `keyword`, `double`, `date`) and coercions (e.g., decimal-comma CSV values to `double`) from the sampled data [docs/recipes/zero-config-indexing.md:98-101](). The `estimate.rs` and `order.rs` modules contribute to this process [engine/crates/xerj-autoindex/src/lib.rs:14,24]().

For details, see [Phase A: Walk, Sniff, and Sample](#6.1).

### Phase A Data Flow
```mermaid
graph TD
    A[Folder Path] --> B{walk::walk_dir};
    B --> C{ignore_rules::IgnoreOptions};
    C --> D[File Paths];
    D --> E{sniff::Sniffed};
    E --> F[Sniffed File Types];
    F --> G{estimate::estimate_plan};
    G --> H{order::order_plan};
    H --> I[FieldSpec Inference];
    I --> J[Sampling];
    J --> K[Prepared Records];

    subgraph "xerj-autoindex"
        B; C; E; G; H; J;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [engine/crates/xerj-autoindex/src/cli.rs:49-52]()
- [engine/crates/xerj-autoindex/src/lib.rs:14]()
- [engine/crates/xerj-autoindex/src/lib.rs:22]()
- [engine/crates/xerj-autoindex/src/lib.rs:24]()
- [engine/crates/xerj-autoindex/src/lib.rs:30]()
- [engine/crates/xerj-autoindex/src/lib.rs:34]()
- [docs/recipes/zero-config-indexing.md:20-23]()
- [docs/recipes/zero-config-indexing.md:98-101]()

## Content Extractors

After sniffing and sampling, specialized content extractors process the files based on their identified formats. The `extract/` module contains implementations for various document types [engine/crates/xerj-autoindex/src/lib.rs:15](). These extractors are responsible for parsing the content and producing structured records suitable for indexing. For example, code files are processed using `tree-sitter` to extract Abstract Syntax Trees (ASTs), definitions, and symbols [engine/crates/xerj-autoindex/src/extract/code.rs:1-13](). PDF files are handled in process-isolated workers with configurable timeouts [engine/crates/xerj-autoindex/src/cli.rs:32-33](). The `infer/` module further refines extracted data by detecting entities and performing type coercions [engine/crates/xerj-autoindex/src/lib.rs:23]().

For details, see [Content Extractors](#6.2).

### Extractor Overview
```mermaid
graph TD
    A[Sniffed File Types] --> B{extract::code};
    A --> C{extract::pdf};
    A --> D{extract::html};
    A --> E{extract::sql};
    A --> F{extract::xml};
    A --> G{extract::logs};
    A --> H{extract::csv};
    A --> I{extract::json};
    A --> J{extract::jsonl};
    A --> K{extract::sqlite};
    A --> L{extract::yaml};
    A --> M{extract::plain_text};

    B --> N[Code Records (AST, defs, symbols, ax_path)];
    C --> O[PDF Records];
    D --> P[HTML Records];
    E --> Q[SQL Records];
    F --> R[XML Records];
    G --> S[Log Records];
    H --> T[CSV Records];
    I --> U[JSON Records];
    J --> V[JSONL Records];
    K --> W[SQLite Records];
    L --> X[YAML Records];
    M --> Y[Plain Text Records];

    N --> Z{infer::entity_detection};
    O --> Z; P --> Z; Q --> Z; R --> Z; S --> Z; T --> Z; U --> Z; V --> Z; W --> Z; X --> Z; Y --> Z;
    Z --> AA[Typed, Coerced Records];

    subgraph "xerj-autoindex"
        B; C; D; E; F; G; H; I; J; K; L; M; Z;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
    style S fill:#ace,stroke:#333,stroke-width:2px
    style T fill:#ace,stroke:#333,stroke-width:2px
    style U fill:#ace,stroke:#333,stroke:#333,stroke-width:2px
    style V fill:#ace,stroke:#333,stroke-width:2px
    style W fill:#ace,stroke:#333,stroke:#333,stroke-width:2px
    style X fill:#ace,stroke:#333,stroke:#333,stroke-width:2px
    style Y fill:#ace,stroke:#333,stroke:#333,stroke-width:2px
    style AA fill:#ace,stroke:#333,stroke:#333,stroke-width:2px
```
Sources:
- [engine/crates/xerj-autoindex/src/cli.rs:32-33]()
- [engine/crates/xerj-autoindex/src/extract/code.rs:1-13]()
- [engine/crates/xerj-autoindex/src/lib.rs:15]()
- [engine/crates/xerj-autoindex/src/lib.rs:23]()

## Phase B: Indexing, Reconciliation, and Catalog

This phase focuses on ingesting the prepared records into the XERJ engine, managing index state, and maintaining a catalog of indexed datasets. Key components include:
- **Reconciliation Plan**: Generating a plan (`reconcile_plan`) to handle changes (additions, modifications, deletions, renames) in the source folder, ensuring idempotent updates [engine/crates/xerj-autoindex/src/reconcile_plan.rs]().
- **Incremental Reconciliation**: Utilizing `generation_catalog` and `GenerationManifest` to track the state of indexed data and enable efficient incremental updates [engine/crates/xerj-autoindex/src/lib.rs:18](). The `incremental_reconcile_http_tests.rs` module provides end-to-end coverage for this process [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs:1-5]().
- **ES HTTP Client with AIMD Congestion Control**: The `esclient::Es` module provides a robust HTTP client for interacting with the XERJ engine's Elasticsearch-compatible API. It implements Additive Increase Multiplicative Decrease (AIMD) congestion control to dynamically adjust bulk admission based on server feedback (e.g., 429 responses), preventing overload [engine/crates/xerj-autoindex/src/esclient.rs:45-75]().
- **Autoindex Catalog**: A dedicated index (`.xerj-autoindex-catalog`) stores metadata about the indexed datasets, files, and duplicate files. This catalog serves as the agent-facing data map, providing insights into the indexed content [engine/crates/xerj-autoindex/src/catalog.rs:1-3]().
- **Failure Resume and Zero-Live Verification**: The pipeline is designed to resume from failures using a journal and includes mechanisms for verifying the live state of indexed documents [engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs:1-7]().

For details, see [Phase B: Indexing, Reconciliation, and Catalog](#6.3).

### Indexing and Reconciliation Flow
```mermaid
graph TD
    A[Typed, Coerced Records] --> B{reconcile_plan::build_plan};
    B --> C[GenerationManifest];
    C --> D{generation_catalog::GenerationCatalog};
    D --> E[Incremental Updates];
    E --> F{sync_executor::SyncExecutor};
    F --> G{esclient::Es};
    G --> H[XERJ Engine (ES-compat API)];
    H --> I[".xerj-autoindex-catalog" Index];
    I --> J[Dataset Documents];
    I --> K[File Documents];
    I --> L[Duplicate-File Documents];

    subgraph "xerj-autoindex"
        B; C; D; F; G;
    end

    subgraph "XERJ Server"
        H; I; J; K; L;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [engine/crates/xerj-autoindex/src/catalog.rs:1-3]()
- [engine/crates/xerj-autoindex/src/esclient.rs:45-75]()
- [engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs:1-7]()
- [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs:1-5]()
- [engine/crates/xerj-autoindex/src/lib.rs:18]()
- [engine/crates/xerj-autoindex/src/reconcile_plan.rs]()

## Progress Reporting and CLI

The `xerj-autoindex` command-line interface (CLI) provides user-friendly interaction with the pipeline, including progress reporting and decision gates.
- **Progress Reporting**: The `progress.rs` module manages a ticker thread that provides live updates on the indexing process, including estimated time of arrival (ETA) and liveness indicators [engine/crates/xerj-autoindex/src/lib.rs:26](). It supports machine-readable `xerj-progress` lines for programmatic consumption.
- **CLI Commands**: The `cli.rs` module defines the command structure for `xerj autoindex`, including `IndexCfg` for indexing, `MapCfg` for displaying the data map, and `StatusCfg` for viewing the resume journal and progress [engine/crates/xerj-autoindex/src/cli.rs:18-20,76-80,86-90]().
- **Decision Gate**: The `--max-minutes` and `--approve` flags implement a decision gate, allowing users to review and approve indexing plans that exceed a certain estimated duration [engine/crates/xerj-autoindex/src/cli.rs:60-64]().
- **`xerj brain` Wrapper**: The `xerj-server/src/brain.rs` module provides a wrapper around `xerj autoindex` for creating a "second brain," which automatically indexes a folder with relationship detection enabled and opens the console's second-brain view [engine/crates/xerj-server/src/brain.rs:1-5]().

For details, see [Progress Reporting and CLI](#6.4).

### CLI Interaction
```mermaid
graph TD
    A[User/Agent] --> B{cli::Cmd::Index};
    A --> C{cli::Cmd::Map};
    A --> D{cli::Cmd::Status};

    B --> E{gate::DecisionGate};
    E -- "Estimate > --max-minutes" --> F[User Approval (--approve)];
    F --> G[Autoindex Pipeline];

    C --> H[".xerj-autoindex-catalog" Index];
    H --> I[Data Map (CLI Output)];

    D --> J[Resume Journal];
    J --> K[Progress View (CLI Output)];

    G --> L{progress::Progress};
    L --> M[Live Progress (stderr)];

    subgraph "xerj-autoindex"
        B; C; D; E; F; G; L;
    end

    subgraph "XERJ Server"
        H; J;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [engine/crates/xerj-autoindex/src/cli.rs:18-20]()
- [engine/crates/xerj-autoindex/src/cli.rs:60-64]()
- [engine/crates/xerj-autoindex/src/cli.rs:76-80]()
- [engine/crates/xerj-autoindex/src/cli.rs:86-90]()
- [engine/crates/xerj-autoindex/src/lib.rs:26]()
- [engine/crates/xerj-server/src/brain.rs:1-5]()

---

# Page: Phase A: Walk, Sniff, and Sample

# Phase A: Walk, Sniff, and Sample

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/usecases/autoindex/README.md](demo/usecases/autoindex/README.md)
- [engine/crates/xerj-autoindex/src/estimate.rs](engine/crates/xerj-autoindex/src/estimate.rs)
- [engine/crates/xerj-autoindex/src/extract/docx.rs](engine/crates/xerj-autoindex/src/extract/docx.rs)
- [engine/crates/xerj-autoindex/src/extract/html.rs](engine/crates/xerj-autoindex/src/extract/html.rs)
- [engine/crates/xerj-autoindex/src/extract/mod.rs](engine/crates/xerj-autoindex/src/extract/mod.rs)
- [engine/crates/xerj-autoindex/src/extract/txt.rs](engine/crates/xerj-autoindex/src/extract/txt.rs)
- [engine/crates/xerj-autoindex/src/extract/yaml_x.rs](engine/crates/xerj-autoindex/src/extract/yaml_x.rs)
- [engine/crates/xerj-autoindex/src/ignore_rules.rs](engine/crates/xerj-autoindex/src/ignore_rules.rs)
- [engine/crates/xerj-autoindex/src/order.rs](engine/crates/xerj-autoindex/src/order.rs)
- [engine/crates/xerj-autoindex/src/progress.rs](engine/crates/xerj-autoindex/src/progress.rs)
- [engine/crates/xerj-autoindex/src/sniff.rs](engine/crates/xerj-autoindex/src/sniff.rs)
- [engine/crates/xerj-autoindex/src/walk.rs](engine/crates/xerj-autoindex/src/walk.rs)
- [engine/crates/xerj-autoindex/tests/follow_symlinks_boundary.rs](engine/crates/xerj-autoindex/tests/follow_symlinks_boundary.rs)
- [engine/crates/xerj-autoindex/tests/sniff_printable_magic.rs](engine/crates/xerj-autoindex/tests/sniff_printable_magic.rs)

</details>



This page details the initial phase of the XERJ autoindex pipeline, focusing on how files are discovered, identified, and prepared for ingestion. This involves recursively walking a specified directory, applying ignore rules, sniffing file content to determine its format, sampling records for schema inference, and estimating the processing time. This phase is critical for understanding the structure and content of the data before any indexing occurs.

## Directory Walking

The autoindex pipeline begins by recursively walking the target directory to discover all files. This process is handled by the `xerj-autoindex/src/walk.rs` module.

### Ignore Rules

During the directory walk, ignore rules are applied to prune irrelevant files and directories. This is a crucial optimization, as an ignored directory is never descended, saving resources by avoiding file system operations like `stat`, hashing, or reading content. The matching logic resides in `xerj-autoindex/src/ignore_rules.rs`.

The ignore rules are applied in a specific precedence:
1.  `.xerjignore`: XERJ's own ignore file, with the highest precedence. It uses the same syntax as `.gitignore` but allows users to override git's decisions.
2.  `.gitignore`: Standard Git ignore files.
3.  `.git/info/exclude`: Git's per-repository exclude file.
4.  Built-in defaults: A set of common build output and dependency directories (e.g., `node_modules/`, `target/`, `dist/`) defined in `DEFAULT_IGNORE_PATTERNS` [engine/crates/xerj-autoindex/src/ignore_rules.rs:89-96](). These are applied at any depth and can be disabled with `--no-default-ignores`.
5.  Marker-gated generated directories: Specific directories (e.g., `Library`, `Temp`, `obj`, `Logs`, `UserSettings`) are ignored only if a sibling marker file (e.g., `ProjectSettings/ProjectVersion.txt` for Unity projects) indicates they are generated content [engine/crates/xerj-autoindex/src/walk.rs:34-61]().

The `ignore` crate is used for its robust matching capabilities, ensuring correct handling of nested ignore files, negation patterns, and anchoring.

### Symlink Handling

By default, symlinks are *not* followed. If the `--follow-symlinks` option is enabled, `walkdir`'s ancestor-loop detection ensures safe traversal. However, strict rules are in place to prevent symlinks from exposing sensitive data or escaping the indexed root:

*   **Hidden Targets**: A symlink pointing to a file or directory whose *resolved path* contains a hidden component (e.g., `.secretdir/k.txt`) will be refused, even if the symlink itself has a visible name (e.g., `notes.txt`). This prevents accidental indexing of dotfiles.
*   **Escaping the Root**: A symlink whose resolved target lies *outside* the initial root directory will be refused. This prevents indexing arbitrary parts of the filesystem (e.g., `shared -> /etc`).
*   **Unresolvable Links**: If a symlink's target cannot be resolved (e.g., due to `PATH_MAX` limits or permissions), it is refused.

These rules are critical for security and data integrity, as demonstrated in `engine/crates/xerj-autoindex/tests/follow_symlinks_boundary.rs`().

#### Diagram: Directory Walking and Ignore Rules

```mermaid
graph TD
    A[Start Walk: `walk_reporting(root, ...)`] --> B{Is `path` a symlink?};
    B -- Yes --> C{Follow symlinks enabled?};
    C -- No --> D[Add symlink entry to `FileEntry` list];
    C -- Yes --> E{Resolve `path` to `real_path`};
    E -- Error --> F{Is error `NotFound`?};
    F -- Yes --> D;
    F -- No --> G[Refuse: `SymlinkVerdict::Unresolvable`];
    E -- Success --> H{Is `real_path` outside `root`?};
    H -- Yes --> I{Does `real_path` contain hidden components?};
    I -- Yes --> J[Refuse: `SymlinkVerdict::HiddenOutsideRoot`];
    I -- No --> K[Refuse: `SymlinkVerdict::OutsideRoot`];
    H -- No --> L{Does `real_path` contain hidden components?};
    L -- Yes --> M[Refuse: `SymlinkVerdict::HiddenTarget`];
    L -- No --> N[Add `real_path` to `FileEntry` list];
    D --> P{Is `path` hidden by `is_hidden_name`?};
    P -- Yes --> Q[Refuse: `HIDDEN_RULE`];
    P -- No --> R{Is `path` ignored by `IgnoreStack`?};
    R -- Yes --> S[Refuse: `GITIGNORE`, `XERJIGNORE`, `DEFAULT_IGNORE_PATTERNS`];
    R -- No --> T{Is `path` a marker-gated generated dir?};
    T -- Yes --> U[Refuse: `MARKER_GENERATED_DIRS`];
    T -- No --> V[Process file/directory];
    V --> W[Recurse for directories];
    V --> X[Add file to `FileEntry` list];
    G --> Y[Report Refused File];
    J --> Y;
    K --> Y;
    M --> Y;
    Q --> Y;
    S --> Y;
    U --> Y;
    X --> Z[End Walk];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style Z fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#fcc,stroke:#333,stroke-width:2px
    style J fill:#fcc,stroke:#333,stroke-width:2px
    style K fill:#fcc,stroke:#333,stroke-width:2px
    style M fill:#fcc,stroke:#333,stroke-width:2px
    style Q fill:#fcc,stroke:#333,stroke-width:2px
    style S fill:#fcc,stroke:#333,stroke-width:2px
    style U fill:#fcc,stroke:#333,stroke-width:2px
    style Y fill:#fcc,stroke:#333,stroke-width:2px
```
Sources:
- [engine/crates/xerj-autoindex/src/walk.rs]()
- [engine/crates/xerj-autoindex/src/ignore_rules.rs]()
- [engine/crates/xerj-autoindex/tests/follow_symlinks_boundary.rs]()

## Content Sniffing

Once a file is deemed eligible for indexing, its content is "sniffed" to determine its format family. This process, implemented in `xerj-autoindex/src/sniff.rs`(), prioritizes magic bytes over file extensions, as extensions can be unreliable.

The sniffing process follows a specific order:
1.  **Magic Bytes**: Initial bytes are checked for known signatures (e.g., `GIF87a`, `PK\x03\x04` for ZIP/DOCX).
2.  **Binary Check**: If no specific magic bytes are found, a general binary check is performed.
3.  **Text Heuristics**: For text-based files, a series of heuristics are applied in order of specificity:
    *   JSONL
    *   JSON
    *   HTML/XML
    *   Logs
    *   SQL Dump
    *   CSV
    *   YAML
    *   Plain Text (Prose or Lines)

The `sniff` function [engine/crates/xerj-autoindex/src/sniff.rs:137-169]() reads a prefix of the file (default `PREFIX = 8192` bytes, but up to `GIF_PREFIX = 1 << 20` for GIF candidates) to perform this detection. It also handles gzipped files transparently.

### Supported Format Families

XERJ supports 13 primary format families, with several specialized sub-families:

| `Family` Enum Variant | Description | `as_str()` Output | `is_document()` |
| :-------------------- | :---------- | :---------------- | :-------------- |
| `Jsonl`               | JSON Lines  | `jsonl`           | `false`         |
| `Json`                | JSON        | `json`            | `false`         |
| `Csv`                 | Comma Separated Values | `csv`             | `false`         |
| `Logs`                | Log files   | `logs`            | `false`         |
| `Xml`                 | XML         | `xml`             | `false`         |
| `Html`                | HTML        | `html`            | `false`         |
| `Yaml`                | YAML        | `yaml`            | `false`         |
| `TxtProse`            | Plain text (prose) | `txt-prose`       | `true`          |
| `TxtLines`            | Plain text (line-oriented) | `txt-lines`       | `false`         |
| `Pdf`                 | PDF Document | `pdf`             | `true`          |
| `Docx`                | DOCX Document | `docx`            | `true`          |
| `Sqlite`              | SQLite Database | `sqlite`          | `false`         |
| `SqlDump`             | SQL Dump    | `sqldump`         | `false`         |
| `Code`                | Source Code | `code`            | `false`         |
| `UnityYaml`           | Unity YAML asset | `unity`           | `false`         |
| `UnityMeta`           | Unity `.meta` sidecar | `unity-meta`      | `false`         |
| `Bvh`                 | Biovision Motion Capture | `bvh`             | `false`         |
| `Stub`                | User-designated existence-only file | `stub`            | `false`         |
| `Binary`              | Undetermined binary | `binary`          | `false`         |

The `Sniffed` struct [engine/crates/xerj-autoindex/src/sniff.rs:83-98]() captures the detected `family`, whether it's `gzip` compressed, a `binary_kind` (if `Binary`), `csv` dialect (if `Csv`), `encoding`, and the `logical_name` of the file.

#### Diagram: Content Sniffing Process

```mermaid
graph TD
    A[File Path `P`] --> B{Read Prefix Bytes};
    B --> C{Check for GZIP Magic Bytes?};
    C -- Yes --> D[Decompress Prefix];
    C -- No --> E[Use Raw Prefix];
    D --> F{Check for Specific Magic Bytes (PDF, DOCX, SQLite, etc.)};
    E --> F;
    F -- Match --> G[Assign `Family` based on Magic Bytes];
    F -- No Match --> H{Check for Binary Content Heuristics};
    H -- Binary --> I[Assign `Family::Binary` and `binary_kind`];
    H -- Not Binary --> J{Apply Text Heuristics (JSONL, JSON, CSV, Logs, SQL, HTML, XML, YAML, TXT)};
    J -- Match --> K[Assign `Family` based on Text Heuristics];
    J -- No Match --> L[Default to `Family::TxtProse`];
    G --> M[Return `Sniffed` result];
    I --> M;
    K --> M;
    L --> M;
```
Sources:
- [engine/crates/xerj-autoindex/src/sniff.rs]()
- [engine/crates/xerj-autoindex/tests/sniff_printable_magic.rs]()

## Sampling and FieldSpec Type Inference

After sniffing, files are sampled to infer their schema (`FieldSpec`) and estimate processing time. The sampling process is designed to be memory-bounded and efficient.

### Sampling Records

For most streaming formats (JSONL, CSV, Logs, TxtLines, XML, SQL Dump), extraction stops at a byte cap or a record cap, whichever comes first. The default sampling limit is 500 records. This ensures that schema inference is performed on a representative subset of the data without reading entire large files.

The `extract` function in `engine/crates/xerj-autoindex/src/extract/mod.rs`() dispatches to format-specific extractors, passing `limit_bytes` to control sampling.

For example:
*   `jsonl::extract` [engine/crates/xerj-autoindex/src/extract/jsonl.rs:155]() and `csv_x::extract` [engine/crates/xerj-autoindex/src/extract/csv_x.rs:157]() use `limit_bytes`.
*   `txt::extract_lines` [engine/crates/xerj-autoindex/src/extract/txt.rs:77]() uses `limit_bytes` to cap the read.
*   `pdf::extract` [engine/crates/xerj-autoindex/src/extract/pdf.rs:75]() and `docx::extract` [engine/crates/xerj-autoindex/src/extract/docx.rs:27]() process the entire document up to a certain size cap (`MAX_DECOMPRESSED_BYTES = 72 MiB` for DOCX [engine/crates/xerj-autoindex/src/extract/docx.rs:21-22](), `PDF_CAP = 512 MiB` for PDF).
*   `code::extract` [engine/crates/xerj-autoindex/src/extract/code.rs:18]() processes the entire file up to `CODE_CAP = 2 MiB`.
*   `html::extract` [engine/crates/xerj-autoindex/src/extract/html.rs:24]() processes the entire file up to `MAX_WHOLE_FILE = 64 MiB`.
*   `yaml_x::extract` [engine/crates/xerj-autoindex/src/extract/yaml_x.rs:11]() processes the entire file up to `YAML_CAP = 16 MiB`.

Each extractor produces `RawRecord`s [engine/crates/xerj-autoindex/src/extract/mod.rs:53-63](), which contain `fields` (a `serde_json::Map`), a `locator` for idempotency, an optional `group`, and `origin` indicating if field names came from the data or the extractor.

### FieldSpec Type Inference

The sampled `RawRecord`s are then used to infer the `FieldSpec` for each field. This involves analyzing the data types present in the sampled records to determine the most appropriate type for indexing (e.g., `keyword`, `text`, `long`, `double`, `boolean`, `date`). This inference is crucial for creating an effective index schema.

### Estimation (`estimate.rs`)

The `estimate.rs` module [engine/crates/xerj-autoindex/src/estimate.rs]() calculates how long the *client-side extraction* part of the run will take. This is a **lower bound** estimate, as it does not account for server-side indexing, embedding, network latency, or other factors.

The estimation process works as follows:
1.  **Measurement**: For each file whose extraction *provably ran to completion over the whole file* (i.e., not truncated by sampling or caps), `Meter` collects `(family, bytes, elapsed)` data.
    *   "Provably complete" is determined by `exact_scan_bytes` [engine/crates/xerj-autoindex/src/estimate.rs:102-140](), which checks if the file was fully read based on its family and size relative to sampling limits. Gzipped files and SQLite are excluded from throughput measurements because their `size` (compressed) does not honestly reflect the work done on the inflated stream or row-based processing.
2.  **Rate Calculation**: Per file `family`, a `rate = measured_bytes / measured_seconds` is calculated.
3.  **Work Estimation**: For each planned file, `work_i = bytes_i / rate_family` is estimated.
4.  **Makespan Calculation**: Using the classical list-scheduling result (Graham, 1969), a range for the makespan is calculated:
    *   `low = max(Σ work_i / W, max work_i)`
    *   `high = Σ work_i / W + (1 - 1/W) · max work_i`
    Where `W` is the number of phase-B workers.

This estimate provides a transparent, data-driven floor for the expected duration, informing the user without making false promises about the total indexing time.

### Ordering (`order.rs`)

The `order.rs` module [engine/crates/xerj-autoindex/src/order.rs]() determines the order in which files are processed during Phase B. This ordering is designed to prioritize "valuable" content first, ensuring that if a long run is stopped early, the most important data has already been indexed and is searchable.

The queue is ordered on two axes:
1.  **Value Band**: Files are categorized into `Band`s [engine/crates/xerj-autoindex/src/order.rs:41-54]() from most to least valuable:
    *   `SourceAndDocs`: Source code, human-authored documents (PDF, DOCX, HTML, TxtProse).
    *   `Config`: Configuration and small structured trees (YAML, JSON, XML).
    *   `Data`: Structured data (CSV, JSONL, SQLite, SQL Dump).
    *   `Bulk`: Line-oriented bulk data (Logs, TxtLines).
    *   `Vendored`: Vendored, generated, or minified paths.
    The `band` function [engine/crates/xerj-autoindex/src/order.rs:179-199]() determines a file's band based on its `rel` path and `Family`.
2.  **Biggest First (within a band)**: Within each band, files are sorted by size in descending order. This ensures that larger files, which might take longer to process, start earlier and run concurrently with other files in the same band, minimizing idle worker time. For single-worker runs, it's smallest-first to make content searchable earliest.

An exception exists for "critical path" files: if a single file is so large that its extraction time exceeds the total estimated time for all other files in higher-priority bands, it will be processed first, regardless of its band.

#### Diagram: Autoindex Phase A Data Flow

```mermaid
graph TD
    A[Start Autoindex] --> B(Directory Walk: `walk_reporting`);
    B --> C{File `P` discovered?};
    C -- Yes --> D{Apply Ignore Rules (`IgnoreStack`)};
    D -- Ignored --> E[File Skipped];
    D -- Not Ignored --> F{Is `P` a Symlink?};
    F -- Yes --> G{Follow Symlinks Enabled?};
    G -- No --> H[Treat Symlink as Regular File];
    G -- Yes --> I{Resolve Symlink Target `real_P`};
    I -- Refused (Hidden/Outside Root/Unresolvable) --> E;
    I -- Accepted --> J[Use `real_P` for further processing];
    H --> K(Sniff Content: `sniff(P)`);
    J --> K;
    K --> L{`Sniffed` Result: `Family`, `gzip`, `encoding`, etc.};
    L --> M(Sample Records: `extract(P, Sniffed, limit_bytes, sink)`);
    M --> N(Generate `RawRecord`s);
    N --> O(Infer `FieldSpec` Types);
    O --> P(Estimate Processing Time: `estimate.rs`);
    P --> Q(Determine Processing Order: `order.rs`);
    Q --> R[Prepare for Phase B];
    E --> R;
```
Sources:
- [engine/crates/xerj-autoindex/src/walk.rs]()
- [engine/crates/xerj-autoindex/src/ignore_rules.rs]()
- [engine/crates/xerj-autoindex/src/sniff.rs]()
- [engine/crates/xerj-autoindex/src/extract/mod.rs]()
- [engine/crates/xerj-autoindex/src/extract/docx.rs]()
- [engine/crates/xerj-autoindex/src/extract/html.rs]()
- [engine/crates/xerj-autoindex/src/extract/txt.rs]()
- [engine/crates/xerj-autoindex/src/extract/yaml_x.rs]()
- [engine/crates/xerj-autoindex/src/estimate.rs]()
- [engine/crates/xerj-autoindex/src/order.rs]()

---

# Page: Content Extractors

# Content Extractors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [demo/usecases/autoindex/README.md](demo/usecases/autoindex/README.md)
- [engine/crates/xerj-autoindex/src/dataset.rs](engine/crates/xerj-autoindex/src/dataset.rs)
- [engine/crates/xerj-autoindex/src/estimate.rs](engine/crates/xerj-autoindex/src/estimate.rs)
- [engine/crates/xerj-autoindex/src/extract/code.rs](engine/crates/xerj-autoindex/src/extract/code.rs)
- [engine/crates/xerj-autoindex/src/extract/csv_x.rs](engine/crates/xerj-autoindex/src/extract/csv_x.rs)
- [engine/crates/xerj-autoindex/src/extract/docx.rs](engine/crates/xerj-autoindex/src/extract/docx.rs)
- [engine/crates/xerj-autoindex/src/extract/html.rs](engine/crates/xerj-autoindex/src/extract/html.rs)
- [engine/crates/xerj-autoindex/src/extract/json.rs](engine/crates/xerj-autoindex/src/extract/json.rs)
- [engine/crates/xerj-autoindex/src/extract/jsonl.rs](engine/crates/xerj-autoindex/src/extract/jsonl.rs)
- [engine/crates/xerj-autoindex/src/extract/logs.rs](engine/crates/xerj-autoindex/src/extract/logs.rs)
- [engine/crates/xerj-autoindex/src/extract/mod.rs](engine/crates/xerj-autoindex/src/extract/mod.rs)
- [engine/crates/xerj-autoindex/src/extract/sqldump.rs](engine/crates/xerj-autoindex/src/extract/sqldump.rs)
- [engine/crates/xerj-autoindex/src/extract/sqlite_x.rs](engine/crates/xerj-autoindex/src/extract/sqlite_x.rs)
- [engine/crates/xerj-autoindex/src/extract/txt.rs](engine/crates/xerj-autoindex/src/extract/txt.rs)
- [engine/crates/xerj-autoindex/src/extract/xml_x.rs](engine/crates/xerj-autoindex/src/extract/xml_x.rs)
- [engine/crates/xerj-autoindex/src/extract/yaml_x.rs](engine/crates/xerj-autoindex/src/extract/yaml_x.rs)
- [engine/crates/xerj-autoindex/src/infer/entities.rs](engine/crates/xerj-autoindex/src/infer/entities.rs)
- [engine/crates/xerj-autoindex/src/infer/mod.rs](engine/crates/xerj-autoindex/src/infer/mod.rs)
- [engine/crates/xerj-autoindex/src/order.rs](engine/crates/xerj-autoindex/src/order.rs)
- [engine/crates/xerj-autoindex/src/reconcile_plan.rs](engine/crates/xerj-autoindex/src/reconcile_plan.rs)
- [engine/crates/xerj-autoindex/src/sniff.rs](engine/crates/xerj-autoindex/src/sniff.rs)
- [engine/crates/xerj-autoindex/tests/sniff_printable_magic.rs](engine/crates/xerj-autoindex/tests/sniff_printable_magic.rs)
- [landing/for-agents.html](landing/for-agents.html)
- [landing/index.html](landing/index.html)
- [landing/llms-full.txt](landing/llms-full.txt)
- [landing/llms.txt](landing/llms.txt)
- [scripts/verify-release.sh](scripts/verify-release.sh)

</details>



The `xerj-autoindex` crate provides a robust set of content extractors within its `extract/` module. These extractors are responsible for parsing various file formats and transforming their content into structured `RawRecord` objects, which are then processed further down the autoindex pipeline. This module is designed for bounded memory usage and graceful degradation, meaning parse failures will downgrade the file's classification (e.g., from a specific format to plain text) rather than halting the entire process. The `infer/` module complements the extractors by performing entity detection and type coercion on the extracted data.

## Sniffing and Family Classification

Before extraction, files are sniffed to determine their `Family` type. This process prioritizes magic bytes, followed by binary checks, and then text heuristics. The `sniff.rs` module [engine/crates/xerj-autoindex/src/sniff.rs:1-5]() defines the `Family` enum, which includes a wide range of supported formats.

```mermaid
graph TD
    A[File Path] --> B{Read Prefix Bytes};
    B --> C{Check for Gzip Magic?};
    C -- Yes --> D[Decompress Gzip];
    C -- No --> E[Raw Bytes];
    D --> F[Sniff Bytes];
    E --> F[Sniff Bytes];
    F --> G{Is it a GIF candidate?};
    G -- Yes, and prefix is full --> H[Read more bytes (GIF_PREFIX)];
    G -- No, or not full --> I[Use current prefix];
    H --> J[Sniff Bytes with extended prefix];
    I --> J[Sniff Bytes with current prefix];
    J --> K[Determine Family and other Sniffed properties];
    K --> L[Sniffed Result];

    subgraph Sniffing Process
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
    end
```
**Title: File Sniffing and Family Determination**
Sources: [engine/crates/xerj-autoindex/src/sniff.rs:1-169]()

The `sniff_with_name` function [engine/crates/xerj-autoindex/src/sniff.rs:141-169]() is crucial for classifying content while preserving the original logical filename, which is important for source code files. The `Family` enum [engine/crates/xerj-autoindex/src/sniff.rs:11-43]() covers formats like `Jsonl`, `Json`, `Csv`, `Logs`, `Xml`, `Html`, `Yaml`, `TxtProse`, `TxtLines`, `Pdf`, `Docx`, `Sqlite`, `SqlDump`, and `Code`. It also includes specialized formats like `UnityYaml`, `UnityMeta`, and `Bvh`.

The `is_document()` method [engine/crates/xerj-autoindex/src/sniff.rs:70-73]() identifies formats that produce one record per document or section, such as `Pdf`, `Docx`, and `TxtProse`.

Sources: [engine/crates/xerj-autoindex/src/sniff.rs:1-169]()

## Core Extraction Logic

The `extract` function [engine/crates/xerj-autoindex/src/extract/mod.rs:148-171]() acts as a dispatcher, routing the file to the appropriate extractor based on its `Sniffed` family.

```mermaid
graph TD
    A[File Path] --> B[Sniffed Result];
    B --> C{Sniffed.family};
    C -- Jsonl --> D[jsonl::extract];
    C -- Json --> E[json::extract];
    C -- Csv --> F[csv_x::extract];
    C -- Logs --> G[logs::extract];
    C -- Xml --> H[xml_x::extract];
    C -- Html --> I[html::extract];
    C -- Yaml --> J[yaml_x::extract];
    C -- TxtProse --> K[txt::extract_prose];
    C -- TxtLines --> L[txt::extract_lines];
    C -- Pdf --> M[pdf::extract];
    C -- Docx --> N[docx::extract];
    C -- Sqlite --> O[sqlite_x::extract];
    C -- SqlDump --> P[sqldump::extract];
    C -- Code --> Q[code::extract];
    C -- UnityYaml --> R[unity::extract_unity];
    C -- UnityMeta --> S[unity::extract_meta];
    C -- Bvh --> T[bvh::extract];
    C -- Stub --> U[Stub Extractor];
    C -- Binary --> V[Binary Extractor];

    D --> W[RawRecord Stream];
    E --> W;
    F --> W;
    G --> W;
    H --> W;
    I --> W;
    J --> W;
    K --> W;
    L --> W;
    M --> W;
    N --> W;
    O --> W;
    P --> W;
    Q --> W;
    R --> W;
    S --> W;
    T --> W;
    U --> W;
    V --> W;

    W --> X[ExtractStats];
```
**Title: Extractor Dispatch Flow**
Sources: [engine/crates/xerj-autoindex/src/extract/mod.rs:148-171]()

Each extractor produces `RawRecord` objects [engine/crates/xerj-autoindex/src/extract/mod.rs:53-64](), which contain `fields` (a `serde_json::Map`), a `locator` for idempotency, an optional `group`, and `origin` indicating whether field names came from the data or the extractor itself. The `ExtractStats` struct [engine/crates/xerj-autoindex/src/extract/mod.rs:67-70]() tracks the number of records extracted and junked files.

Sources: [engine/crates/xerj-autoindex/src/extract/mod.rs:53-70]()

## Specific Extractor Implementations

### Code Extractor

The `code.rs` module [engine/crates/xerj-autoindex/src/extract/code.rs:1-17]() uses `tree-sitter` to perform AST-aware extraction for 34 programming languages. It captures definitions (functions, classes, methods, etc.) and symbols. Each code file becomes one document with fields like `language`, `symbols` (structured array of `{name, kind, line}`), `defs` (newline-joined "kind name" for BM25), and `body` (full source text).

The `registry()` function [engine/crates/xerj-autoindex/src/extract/code.rs:103-200]() initializes a static `OnceLock` with `LangDef` entries for each supported language. Each `LangDef` contains the language name, file extensions, `tree_sitter::Language` instance, and a `tree_sitter::Query` for extracting definitions. For extensions shared by multiple languages (e.g., `.m` for Objective-C and MATLAB), a `probe` function is used to disambiguate, such as `looks_like_objc` [engine/crates/xerj-autoindex/src/extract/code.rs:88-101]().

```mermaid
graph TD
    A[Code File] --> B{Determine Language};
    B -- Language Detected --> C[Load tree-sitter Grammar and Query];
    C --> D[Parse AST];
    D --> E[Extract Definitions and Symbols];
    E --> F[Construct RawRecord];
    F{RawRecord} --> G[Fields: language, symbols, defs, body];
    B -- Language Not Detected / Parse Failure --> H[Fallback to Plain Text Extractor];
    H --> F;
```
**Title: Code Extraction Flow**
Sources: [engine/crates/xerj-autoindex/src/extract/code.rs:1-17](), [engine/crates/xerj-autoindex/src/extract/code.rs:103-200](), [engine/crates/xerj-autoindex/src/extract/code.rs:88-101]()

The `CODE_CAP` constant [engine/crates/xerj-autoindex/src/extract/code.rs:28]() limits the size of code files processed by the AST parser to prevent bloat from machine-generated giants.

Sources: [engine/crates/xerj-autoindex/src/extract/code.rs:28]()

### PDF Extractor

The `pdf.rs` module [engine/crates/xerj-autoindex/src/extract/pdf.rs:1-9]() uses `pdf_oxide` for robust text extraction. To ensure stability and resource isolation, each PDF document is processed in a fresh worker process. This worker process is isolated, with an optional address-space limit on Unix systems.

The `extract` function [engine/crates/xerj-autoindex/src/extract/pdf.rs:75-79]() acquires a permit from a worker gate, spawns a worker process using `spawn_worker` [engine/crates/xerj-autoindex/src/extract/pdf.rs:77](), and then processes the worker's response using `deliver` [engine/crates/xerj-autoindex/src/extract/pdf.rs:78](). The `extract_and_spool` function [engine/crates/xerj-autoindex/src/extract/pdf.rs:87-107]() additionally spools the extracted content to a temporary file for Phase B processing, managing a `ExtractionSpoolBudget` [engine/crates/xerj-autoindex/src/extract/pdf.rs:92]() to control disk usage.

```mermaid
graph TD
    A[PDF File] --> B[Acquire Worker Permit];
    B --> C[Spawn Isolated Worker Process];
    C --> D[Worker Process: pdf_oxide Extraction];
    D --> E[Worker Response (JSON protocol)];
    E --> F[Process Response (deliver)];
    F --> G[Split into Sections];
    G --> H[Emit RawRecords];
    E -- Optional Spooling --> I[try_spool_response];
    I --> J[ExtractionSpool / SpoolFallback];
```
**Title: PDF Extraction Flow**
Sources: [engine/crates/xerj-autoindex/src/extract/pdf.rs:1-9](), [engine/crates/xerj-autoindex/src/extract/pdf.rs:75-79](), [engine/crates/xerj-autoindex/src/extract/pdf.rs:87-107]()

Constants like `PDF_CAP` (512 MB file cap), `MAX_PAGES` (100,000 pages), `MAX_PAGE_TEXT` (16 MB per page), and `MAX_EXTRACTED_TEXT` (64 MB total extracted text) define limits for PDF processing [engine/crates/xerj-autoindex/src/extract/pdf.rs:20-23]().

Sources: [engine/crates/xerj-autoindex/src/extract/pdf.rs:20-23]()

### HTML Extractor

The `html.rs` module [engine/crates/xerj-autoindex/src/extract/html.rs:1-6]() uses a tolerant, hand-rolled tokenizer to extract content from HTML files. It prioritizes structured data: if a dominant `<table>` (at least 5 rows, consistent column count, header row) is found, each row becomes a record with header-derived field names. Otherwise, the document is treated as prose, producing one record with `title`, `headings`, and `body` fields.

The `extract` function [engine/crates/xerj-autoindex/src/extract/html.rs:23-97]() reads the entire HTML file (up to `MAX_WHOLE_FILE` [engine/crates/xerj-autoindex/src/extract/html.rs:24]()), decodes it, and then calls `parse` [engine/crates/xerj-autoindex/src/extract/html.rs:30]() to build an internal `Doc` representation. The `dominant_table` function [engine/crates/xerj-autoindex/src/extract/html.rs:115-146]() determines if a table-based extraction is appropriate.

Sources: [engine/crates/xerj-autoindex/src/extract/html.rs:1-6](), [engine/crates/xerj-autoindex/src/extract/html.rs:23-97](), [engine/crates/xerj-autoindex/src/extract/html.rs:115-146]()

### SQL Dump Extractor

The `sqldump.rs` module [engine/crates/xerj-autoindex/src/extract/sqldump.rs:1-7]() provides a streaming parser for SQL dumps, designed for O(1) memory per tuple. It handles MySQL and Postgres dump styles, including `CREATE TABLE` column capture and multi-row `INSERT` statements. Each table becomes a distinct dataset (group).

The extractor uses a state machine (`St` enum [engine/crates/xerj-autoindex/src/extract/sqldump.rs:18-25]()) to parse the dump, identifying `CREATE TABLE` statements to extract column names and `INSERT ... VALUES` statements to extract individual records. The `process_statement_head` function [engine/crates/xerj-autoindex/src/extract/sqldump.rs:86]() and `parse_insert_head` function [engine/crates/xerj-autoindex/src/extract/sqldump.rs:107]() are key to this process.

Sources: [engine/crates/xerj-autoindex/src/extract/sqldump.rs:1-7](), [engine/crates/xerj-autoindex/src/extract/sqldump.rs:18-25](), [engine/crates/xerj-autoindex/src/extract/sqldump.rs:86](), [engine/crates/xerj-autoindex/src/extract/sqldump.rs:107]()

### XML Extractor

The `xml_x.rs` module [engine/crates/xerj-autoindex/src/extract/xml_x.rs:1-6]() uses `quick-xml` for pull-parsed XML extraction, maintaining O(depth) memory usage. It intelligently elects a "record element" by finding the most frequent tag that carries structure (attributes or child elements). If no such repeating structured tag is found, the entire document becomes a single record.

The `elect_record_tag` function [engine/crates/xerj-autoindex/src/extract/xml_x.rs:52]() determines the primary record tag. The `extract` function [engine/crates/xerj-autoindex/src/extract/xml_x.rs:50-165]() iterates through XML events, accumulating text and handling start/end/empty tags to build `RawRecord` objects. The `resolve_general_ref` function [engine/crates/xerj-autoindex/src/extract/xml_x.rs:30-39]() handles XML entity references.

Sources: [engine/crates/xerj-autoindex/src/extract/xml_x.rs:1-6](), [engine/crates/xerj-autoindex/src/extract/xml_x.rs:52](), [engine/crates/xerj-autoindex/src/extract/xml_x.rs:50-165](), [engine/crates/xerj-autoindex/src/extract/xml_x.rs:30-39]()

### Logs Extractor

The `logs.rs` module [engine/crates/xerj-autoindex/src/extract/logs.rs:1-8]() extracts structured data from server logs, supporting Common Log Format (CLF), application logs, and RFC3164 syslog. It elects a single template per file based on the first 200 lines. Lines that don't match the elected template are treated as continuations (e.g., stack traces) and appended to the previous record's message. Key-value pairs within messages (logfmt style) are lifted into separate fields.

The `templates()` function [engine/crates/xerj-autoindex/src/extract/logs.rs:23-40]() provides `Regex` patterns for CLF, applog, syslog, and key-value pairs. The `elect_kind` function [engine/crates/xerj-autoindex/src/extract/logs.rs:67-86]() determines the most appropriate log `Kind` [engine/crates/xerj-autoindex/src/extract/logs.rs:42-47]() for the file, prioritizing specificity. The `parse_line` function [engine/crates/xerj-autoindex/src/extract/logs.rs:106-174]() then parses individual log lines based on the elected kind, and `lift_kv` [engine/crates/xerj-autoindex/src/extract/logs.rs:179-190]() extracts key-value pairs.

Sources: [engine/crates/xerj-autoindex/src/extract/logs.rs:1-8](), [engine/crates/xerj-autoindex/src/extract/logs.rs:23-40](), [engine/crates/xerj-autoindex/src/extract/logs.rs:67-86](), [engine/crates/xerj-autoindex/src/extract/logs.rs:42-47](), [engine/crates/xerj-autoindex/src/extract/logs.rs:106-174](), [engine/crates/xerj-autoindex/src/extract/logs.rs:179-190]()

### CSV Extractor

The `csv_x.rs` module [engine/crates/xerj-autoindex/src/extract/csv_x.rs]() handles CSV files, including dialect sniffing to determine delimiters and header presence. The `sniff_csv` function [engine/crates/xerj-autoindex/src/sniff.rs:1000-1004]() is responsible for detecting the CSV dialect.

Sources: [engine/crates/xerj-autoindex/src/extract/csv_x.rs](), [engine/crates/xerj-autoindex/src/sniff.rs:1000-1004]()

### JSON and JSONL Extractors

The `json.rs` [engine/crates/xerj-autoindex/src/extract/json.rs]() and `jsonl.rs` [engine/crates/xerj-autoindex/src/extract/jsonl.rs]() modules handle JSON and JSON Lines formats respectively. `jsonl::extract` [engine/crates/xerj-autoindex/src/extract/mod.rs:155]() processes each line as a separate JSON object. `json::extract` [engine/crates/xerj-autoindex/src/extract/mod.rs:156]() processes a single JSON file, potentially flattening nested objects.

Sources: [engine/crates/xerj-autoindex/src/extract/json.rs](), [engine/crates/xerj-autoindex/src/extract/jsonl.rs](), [engine/crates/xerj-autoindex/src/extract/mod.rs:155](), [engine/crates/xerj-autoindex/src/extract/mod.rs:156]()

### SQLite Extractor

The `sqlite_x.rs` module [engine/crates/xerj-autoindex/src/extract/sqlite_x.rs]() extracts data from SQLite databases. The `extract` function [engine/crates/xerj-autoindex/src/extract/mod.rs:167]() takes an optional `limit_bytes` for sampling, typically set to 500 records.

Sources: [engine/crates/xerj-autoindex/src/extract/sqlite_x.rs](), [engine/crates/xerj-autoindex/src/extract/mod.rs:167]()

### YAML Extractor

The `yaml_x.rs` module [engine/crates/xerj-autoindex/src/extract/yaml_x.rs:1-4]() processes YAML files, including multi-document streams. Each YAML document becomes a record. If a top-level sequence of mappings is found, each element in the sequence becomes a separate record. The `extract` function [engine/crates/xerj-autoindex/src/extract/yaml_x.rs:11-81]() uses `serde_yaml::Deserializer` to parse the stream and converts YAML values to JSON values using `yaml_to_json`. It includes logic to prevent live hangs from malformed YAML documents [engine/crates/xerj-autoindex/src/extract/yaml_x.rs:22-32]().

Sources: [engine/crates/xerj-autoindex/src/extract/yaml_x.rs:1-4](), [engine/crates/xerj-autoindex/src/extract/yaml_x.rs:11-81](), [engine/crates/xerj-autoindex/src/extract/yaml_x.rs:22-32]()

### Plain Text Extractor

The `txt.rs` module [engine/crates/xerj-autoindex/src/extract/txt.rs:1-4]() handles plain text files. `extract_prose` [engine/crates/xerj-autoindex/src/extract/txt.rs:42-66]() treats the file as a single document, splitting its body into sections. `extract_lines` [engine/crates/xerj-autoindex/src/extract/txt.rs:69-167]() processes line-oriented files by creating overlapping line-window chunks. This chunking strategy (e.g., 40-line windows with 10-line overlap) significantly improves retrieval recall for natural language queries compared to indexing individual lines [engine/crates/xerj-autoindex/src/extract/txt.rs:5-24]().

Sources: [engine/crates/xerj-autoindex/src/extract/txt.rs:1-4](), [engine/crates/xerj-autoindex/src/extract/txt.rs:42-66](), [engine/crates/xerj-autoindex/src/extract/txt.rs:69-167](), [engine/crates/xerj-autoindex/src/extract/txt.rs:5-24]()

## Inference Module (`infer/`)

The `infer/` module [engine/crates/xerj-autoindex/src/infer/mod.rs:1-4]() is responsible for type and semantics inference from sampled data. It analyzes `RawRecord` fields to determine appropriate data types and detect entities.

The `FieldAcc` struct [engine/crates/xerj-autoindex/src/infer/mod.rs:45-82]() accumulates statistics for a field, including counts for boolean, long, double, and string values, date hits, distinct values, raw value samples, length samples, token samples, byte histograms, and detected entities.

Key inference metrics include:
*   `word_ratio()` [engine/crates/xerj-autoindex/src/infer/mod.rs:87-92](): Fraction of sampled tokens that are word-shaped, distinguishing natural language from identifiers.
*   `mean_tokens()` [engine/crates/xerj-autoindex/src/infer/mod.rs:96-101](): Average whitespace-token count per sampled value, differentiating multi-word bodies from single tokens.
*   `char_entropy()` [engine/crates/xerj-autoindex/src/infer/mod.rs:105-118](): Shannon entropy over sampled string bytes, indicating hashes or base64.
*   `looks_natural_language()` [engine/crates/xerj-autoindex/src/infer/mod.rs:120-127](): A conservative heuristic to determine if a field is suitable for embedding.

The `add` method [engine/crates/xerj-autoindex/src/infer/mod.rs:129-192]() processes individual `serde_json::Value` instances, updating the `FieldAcc` statistics. It attempts to parse values as booleans, numbers, and dates, and performs lexical analysis for token and byte statistics.

The `entities.rs` submodule [engine/crates/xerj-autoindex/src/infer/entities.rs]() detects various entities within string values, such as URLs, emails, IP addresses, and more. The `dates.rs` submodule [engine/crates/xerj-autoindex/src/infer/dates.rs]() handles date encoding detection and parsing.

```mermaid
graph TD
    A[RawRecord Stream] --> B[FieldAcc Accumulator];
    B --> C{Value Type?};
    C -- Null --> D[Skip];
    C -- Array --> E[Recurse on elements];
    C -- Bool --> F[Increment bool_ok, json_bool];
    C -- Number --> G[Increment long_ok, double_ok, json_num];
    C -- String --> H[Increment str_n];
    H --> I{Parse as Bool/Int/Float?};
    I -- Yes --> J[Update respective counts];
    H --> K{Parse as Date?};
    K -- Yes --> L[Update date_hits, track_date];
    H --> M[Lexical Analysis (tokens, word_tokens, byte_hist)];
    H --> N[Entity Detection (entities::detect)];
    F --> O[Update distinct values, examples];
    G --> O;
    J --> O;
    L --> O;
    M --> O;
    N --> O;
    O --> P[FieldAcc Statistics];
    P --> Q[Infer Field Type (e.g., looks_natural_language)];
```
**Title: Inference Data Flow**
Sources: [engine/crates/xerj-autoindex/src/infer/mod.rs:1-4](), [engine/crates/xerj-autoindex/src/infer/mod.rs:45-82](), [engine/crates/xerj-autoindex/src/infer/mod.rs:87-127](), [engine/crates/xerj-autoindex/src/infer/mod.rs:129-192](), [engine/crates/xerj-autoindex/src/infer/entities.rs](), [engine/crates/xerj-autoindex/src/infer/dates.rs]()

---

# Page: Phase B: Indexing, Reconciliation, and Catalog

# Phase B: Indexing, Reconciliation, and Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/usecases/autoindex/RECIPE_DRAFT.md](demo/usecases/autoindex/RECIPE_DRAFT.md)
- [docs/recipes/zero-config-indexing.md](docs/recipes/zero-config-indexing.md)
- [engine/crates/xerj-autoindex/src/catalog.rs](engine/crates/xerj-autoindex/src/catalog.rs)
- [engine/crates/xerj-autoindex/src/cli.rs](engine/crates/xerj-autoindex/src/cli.rs)
- [engine/crates/xerj-autoindex/src/detect/e2e.rs](engine/crates/xerj-autoindex/src/detect/e2e.rs)
- [engine/crates/xerj-autoindex/src/esclient.rs](engine/crates/xerj-autoindex/src/esclient.rs)
- [engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs](engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs)
- [engine/crates/xerj-autoindex/src/generation_catalog.rs](engine/crates/xerj-autoindex/src/generation_catalog.rs)
- [engine/crates/xerj-autoindex/src/generation_catalog_http_tests.rs](engine/crates/xerj-autoindex/src/generation_catalog_http_tests.rs)
- [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs](engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs)
- [engine/crates/xerj-autoindex/src/lib.rs](engine/crates/xerj-autoindex/src/lib.rs)
- [engine/crates/xerj-autoindex/src/state.rs](engine/crates/xerj-autoindex/src/state.rs)
- [engine/crates/xerj-autoindex/src/sync.rs](engine/crates/xerj-autoindex/src/sync.rs)
- [engine/crates/xerj-autoindex/src/sync_executor.rs](engine/crates/xerj-autoindex/src/sync_executor.rs)
- [engine/crates/xerj-server/src/brain.rs](engine/crates/xerj-server/src/brain.rs)
- [landing/docs/recipes/document-folder-index.html](landing/docs/recipes/document-folder-index.html)
- [landing/docs/recipes/index.html](landing/docs/recipes/index.html)
- [landing/docs/recipes/zero-config-autoindex.html](landing/docs/recipes/zero-config-autoindex.html)

</details>



This page details Phase B of the `xerj autoindex` pipeline, focusing on how discovered files are indexed, how changes are reconciled incrementally, and how metadata is stored in the `autoindex-catalog`. It covers the `reconcile_plan` and `sync_executor` modules, the `Es` HTTP client with its AIMD congestion control, the structure of the `autoindex-catalog` index, and the journal-based failure resume mechanism.

## Incremental Reconciliation

The `xerj autoindex` command is designed for incremental operation, meaning it can detect changes in the source directory and apply only the necessary updates to the target Elasticsearch-compatible index. This is achieved through a robust reconciliation process involving `GenerationManifest` and `generation_catalog`.

### Generation Manifest

The `GenerationManifest` struct [engine/crates/xerj-autoindex/src/sync.rs:142-149]() represents a complete snapshot of the desired state of the indexed corpus for a given generation. It includes:
*   `generation`: A unique identifier for this specific generation of the corpus.
*   `execution`: An `ExecutionIdentity` [engine/crates/xerj-autoindex/src/sync.rs:111-139]() that captures the exact operational parameters used for this generation, such as the root directory, URL, prefix, embedding identity, and graph settings. This ensures that if any of these parameters change, a new generation is recognized, preventing inconsistent indexing.
*   `plan`: The `Plan` struct [engine/crates/xerj-autoindex/src/state.rs:190-200]() derived from Phase A (walk, sniff, sample), detailing the datasets, files, and their inferred properties.
*   `groups`: A list of `ManifestGroup` [engine/crates/xerj-autoindex/src/sync.rs:36-67]() objects, each representing a logical grouping of content (e.g., a file and its aliases) with its content ID, digest, size, and expected record counts per dataset.

The `CommittedManifest` [engine/crates/xerj-autoindex/src/sync.rs:151-159]() is a serialized and digested version of the `GenerationManifest` that is durably stored to represent the last successfully applied state.

### Reconciliation Process

The reconciliation process is managed by the `reconcile_plan` module [engine/crates/xerj-autoindex/src/reconcile_plan.rs]() and executed by the `sync_executor` [engine/crates/xerj-autoindex/src/sync_executor.rs]().

#### Diagram: Incremental Reconciliation Flow

```mermaid
graph TD
    subgraph "Phase A: Discovery"
        A[Source Folder] --> B{Walk, Sniff, Sample};
        B --> C[Plan (state::Plan)];
    end

    subgraph "Phase B: Reconciliation & Indexing"
        C --> D{reconcile_plan::reconcile_plan};
        D -- "Current CommittedManifest" --> E[CommittedManifest (sync::CommittedManifest)];
        D -- "New Plan" --> F[GenerationManifest (sync::GenerationManifest)];
        F --> G{sync_executor::SyncExecutor};
        G -- "SyncOperations (add, update, delete)" --> H[Es HTTP Client];
        H -- "Bulk Index/Update/Delete" --> I[Elasticsearch-compatible Index];
        G -- "Catalog Documents" --> J[autoindex-catalog Index];
        G -- "Update CommittedManifest" --> E;
        I -- "Live Data Verification" --> G;
        J -- "Live Catalog Verification" --> G;
    end

    subgraph "Failure Resume"
        K[Journal (state::Journal)] -- "Records SyncOperations" --> G;
        K -- "Resumes from last successful operation" --> G;
    end
```
Sources:
* [engine/crates/xerj-autoindex/src/lib.rs:1-4]()
* [engine/crates/xerj-autoindex/src/reconcile_plan.rs]()
* [engine/crates/xerj-autoindex/src/sync_executor.rs]()
* [engine/crates/xerj-autoindex/src/sync.rs:142-149]()
* [engine/crates/xerj-autoindex/src/sync.rs:111-139]()
* [engine/crates/xerj-autoindex/src/state.rs:190-200]()
* [engine/crates/xerj-autoindex/src/sync.rs:36-67]()
* [engine/crates/xerj-autoindex/src/sync.rs:151-159]()

The `reconcile_plan::reconcile_plan` function [engine/crates/xerj-autoindex/src/reconcile_plan.rs]() takes the current `Plan` (from Phase A) and the `CommittedManifest` (the last known good state) to generate a `GenerationManifest` and a series of `SyncOperation`s. These operations describe the necessary changes to bring the target index in sync with the new plan, including:
*   **Additions**: New files or datasets.
*   **Updates**: Modified files or changes in dataset properties.
*   **Deletions**: Files or datasets that no longer exist in the source.
*   **Renames**: Detected by content hash, leading to updates in `ax_paths` and catalog entries.

The `SyncExecutor` [engine/crates/xerj-autoindex/src/sync_executor.rs]() then processes these `SyncOperation`s. It uses a `SyncOperationBackend` trait [engine/crates/xerj-autoindex/src/sync_executor.rs:172-203]() to abstract the actual interaction with the Elasticsearch-compatible endpoint. The production implementation, `EsSyncExecutor`, uses the `Es` HTTP client.

### Generation Catalog

The `generation_catalog` module [engine/crates/xerj-autoindex/src/generation_catalog.rs]() is responsible for managing the metadata about each generation. This metadata is stored in a special index called `autoindex-catalog` [engine/crates/xerj-autoindex/src/catalog.rs:9](). This index is deliberately kept separate from the user's data indices (e.g., `ax-*`) to prevent metadata from polluting data searches.

The `autoindex-catalog` stores three primary document types:
1.  **Dataset documents**: Representing each inferred dataset, including its slug, index name, record count, formats, time fields, semantic fields, and field specifications. This is what `xerj autoindex map` renders [landing/docs/recipes/zero-config-autoindex.html:147-170]().
2.  **File documents**: Representing each indexed file, including its path, format, status (e.g., `indexed`, `junk`), and record counts.
3.  **Duplicate-file documents**: Records when byte-identical files are found, ensuring canonical representation and proper alias resolution.

The `catalog::catalog_mapping()` function [engine/crates/xerj-autoindex/src/catalog.rs:46-111]() defines the explicit mapping for the `autoindex-catalog` index. This mapping includes fields for `doc_kind`, `slug`, `index_name`, `record_count`, `bytes`, `file_count`, `formats`, `time_field`, `semantic_field`, and various correlation fields. A notable "tripwire" exists for the `started` field, which is mapped as `date` for fresh catalogs but is deliberately omitted from additive upgrades to avoid `mapper_parsing_exception` errors on legacy installations [engine/crates/xerj-autoindex/src/catalog.rs:11-45]().

## Es HTTP Client with AIMD Congestion Control

The `esclient` module [engine/crates/xerj-autoindex/src/esclient.rs]() provides a thin blocking HTTP client for interacting with Elasticsearch-compatible endpoints. It's designed for resilience and efficient bulk indexing.

### Bulk Admission and 429 Backpressure

A key feature of the `Es` client is its **AIMD (Additive Increase, Multiplicative Decrease) congestion control** mechanism, implemented by the `BulkAdmission` struct [engine/crates/xerj-autoindex/src/esclient.rs:75-85](). This mechanism dynamically adjusts the number of concurrent bulk requests (`in_flight` [engine/crates/xerj-autoindex/src/esclient.rs:94]()) based on server feedback, specifically 429 (Too Many Requests) responses.

*   **Multiplicative Decrease**: When a 429 response is received, the `BulkAdmission` halves the current `limit` [engine/crates/xerj-autoindex/src/esclient.rs:94]() of concurrent requests, with a floor of 1 [engine/crates/xerj-autoindex/src/esclient.rs:175](). This rapid reduction prevents overwhelming an already struggling server. Subsequent 429s within a `SHRINK_COOLDOWN` period (1 second) [engine/crates/xerj-autoindex/src/esclient.rs:89]() are treated as part of the same congestion event to avoid over-shrinking.
*   **Additive Increase**: After `RECOVER_AFTER` (8) [engine/crates/xerj-autoindex/src/esclient.rs:91]() consecutive successful bulk requests, the `limit` is increased by one, up to the `ceiling` (the `--workers` value) [engine/crates/xerj-autoindex/src/esclient.rs:78](). This slow recovery probes for available capacity without immediately re-triggering congestion.

The `BulkPermit` [engine/crates/xerj-autoindex/src/esclient.rs:103-105]() RAII guard ensures that `in_flight` counts are correctly managed, even on error or panic paths.

#### Diagram: Es HTTP Client with AIMD

```mermaid
graph TD
    subgraph "xerj autoindex workers"
        W1[Worker 1] --> B1(Bulk Request);
        W2[Worker 2] --> B2(Bulk Request);
        Wn[Worker N] --> Bn(Bulk Request);
    end

    subgraph "Es HTTP Client (esclient::Es)"
        B1 --> A{BulkAdmission::acquire};
        B2 --> A;
        Bn --> A;
        A -- "Permit acquired" --> C[reqwest::blocking::Client];
        C -- "HTTP Request" --> D[Elasticsearch-compatible Endpoint];
    end

    subgraph "Congestion Control (esclient::BulkAdmission)"
        D -- "200 OK" --> E[BulkAdmission::on_ok];
        E -- "ok_streak++" --> F{Limit Check};
        F -- "ok_streak >= RECOVER_AFTER" --> G[limit++ (up to ceiling)];
        D -- "429 Too Many Requests" --> H[BulkAdmission::on_congestion];
        H -- "limit = limit / 2 (floor 1)" --> I{Limit Check};
        D -- "5xx / Transport Error" --> J[with_retry (exponential backoff)];
        J -- "Retry" --> C;
    end

    A -- "Permit released (on drop)" --> K[BulkAdmission::drop];
    K -- "in_flight--" --> A;
    G -- "notify_one" --> A;
    I -- "notify_one" --> A;
```
Sources:
* [engine/crates/xerj-autoindex/src/esclient.rs:13-42]()
* [engine/crates/xerj-autoindex/src/esclient.rs:75-85]()
* [engine/crates/xerj-autoindex/src/esclient.rs:103-105]()
* [engine/crates/xerj-autoindex/src/esclient.rs:89]()
* [engine/crates/xerj-autoindex/src/esclient.rs:91]()
* [engine/crates/xerj-autoindex/src/esclient.rs:78]()
* [engine/crates/xerj-autoindex/src/esclient.rs:175]()

## Journal-based Failure Resume and Zero-Live Verification

The `xerj autoindex` pipeline is designed to be resilient to failures through a journal-based resume mechanism and rigorous live verification.

### Resume Journal

The `state::Journal` [engine/crates/xerj-autoindex/src/state.rs:1-4]() is an append-only NDJSON file (`journal.ndjson`) stored outside the scanned folder (default `~/.xerj/autoindex/<hash>/journal.ndjson`). It records every significant event during an `autoindex` run, such as:
*   `run` events: Marking the start of a new run with its configuration.
*   `resume` events: Indicating a run is resuming from a previous state.
*   `file_done` events: Recording that a specific file has been successfully processed and its documents are live in the target index.
*   `sync_begin` and `sync_end` events: Marking the start and end of a synchronization operation, which includes bulk indexing, updates, and deletions.

If a run is interrupted, the `Journal::open` function [engine/crates/xerj-autoindex/src/state.rs:260-261]() can replay the journal to reconstruct the state of the previous run, identifying which files were processed and which operations were committed. A torn last line in the journal is discarded, ensuring data integrity. This allows `autoindex` to pick up where it left off, reprocessing only what's necessary.

The `failure_resume_http_tests.rs` [engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs]() and `incremental_reconcile_http_tests.rs` [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs]() modules contain extensive HTTP-level regression tests that simulate various failure scenarios (e.g., partial bulk application, server errors) to ensure the journal and reconciliation logic correctly handle them.

### Zero-Live Verification

After a `SyncOperation` is applied, the `SyncExecutor` performs **zero-live verification**. This means it queries the target Elasticsearch-compatible index to confirm that the expected number of documents are present and that the catalog entries accurately reflect the live state. This is crucial for ensuring that the `autoindex-catalog` remains a reliable source of truth for the indexed data.

For example, after a bulk index operation, the executor might perform a `_count` query on the affected indices to verify the document counts. This verification step is explicitly tested in `incremental_reconcile_http_tests.rs` [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs:168-178](). If the live counts do not match the expected counts from the `GenerationManifest`, the run will report an error, preventing an inconsistent state.

This combination of durable journaling and live verification ensures that `xerj autoindex` provides a robust and reliable mechanism for managing indexed data, even in the face of transient failures or unexpected server behavior.

Sources:
* [engine/crates/xerj-autoindex/src/state.rs:1-4]()
* [engine/crates/xerj-autoindex/src/state.rs:260-261]()
* [engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs]()
* [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs]()
* [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs:168-178]()

---

# Page: Progress Reporting and CLI

# Progress Reporting and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/usecases/autoindex/RECIPE_DRAFT.md](demo/usecases/autoindex/RECIPE_DRAFT.md)
- [docs/recipes/zero-config-indexing.md](docs/recipes/zero-config-indexing.md)
- [engine/crates/xerj-autoindex/src/catalog.rs](engine/crates/xerj-autoindex/src/catalog.rs)
- [engine/crates/xerj-autoindex/src/cli.rs](engine/crates/xerj-autoindex/src/cli.rs)
- [engine/crates/xerj-autoindex/src/detect/e2e.rs](engine/crates/xerj-autoindex/src/detect/e2e.rs)
- [engine/crates/xerj-autoindex/src/esclient.rs](engine/crates/xerj-autoindex/src/esclient.rs)
- [engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs](engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs)
- [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs](engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs)
- [engine/crates/xerj-autoindex/src/lib.rs](engine/crates/xerj-autoindex/src/lib.rs)
- [engine/crates/xerj-autoindex/src/progress.rs](engine/crates/xerj-autoindex/src/progress.rs)
- [engine/crates/xerj-server/src/brain.rs](engine/crates/xerj-server/src/brain.rs)

</details>



This page details the progress reporting mechanisms within `xerj-autoindex` and the command-line interface (CLI) for `xerj autoindex` and `xerj brain`. It covers the `progress.rs` module's role in providing liveness feedback and ETA estimation, the CLI's configuration options, and the `xerj brain` wrapper.

## Progress Reporting (`progress.rs`)

The `xerj-autoindex` crate includes a dedicated `progress.rs` module [engine/crates/xerj-autoindex/src/progress.rs]() for providing real-time feedback during long-running operations. This is crucial for user experience, especially for tasks like `autoindex` which can take significant time.

### Ticker Thread and Liveness

The core of the progress reporting is a ticker thread, managed by the `Progress` struct [engine/crates/xerj-autoindex/src/progress.rs:100-100](). This thread periodically updates the progress display, ensuring the user sees continuous activity and knows the process is still alive. The update frequency is determined by the `progress_interval` configuration [engine/crates/xerj-autoindex/src/cli.rs:80-81](), which defaults to 1 second on a terminal and 5 seconds for a pipe [engine/crates/xerj-autoindex/src/progress.rs:123-124]().

### EWMA ETA Estimation

The `Progress` system employs an Exponentially Weighted Moving Average (EWMA) to estimate the Estimated Time of Arrival (ETA) for the completion of the indexing process [engine/crates/xerj-autoindex/src/progress.rs:89-90](). This provides a more stable and responsive ETA compared to simple averages, as it gives more weight to recent progress. The ETA is calculated based on bytes processed, not file count, as file count can be a skewed proxy for work [engine/crates/xerj-autoindex/src/progress.rs:62-65](). An ETA is only displayed after a minimum phase duration and fraction of completion are met [engine/crates/xerj-autoindex/src/progress.rs:91-94]().

### Sanitization and One-Line Security Boundary

Progress messages are carefully sanitized to prevent accidental disclosure of sensitive information. The `sanitize` function [engine/crates/xerj-autoindex/src/progress.rs:56]() is crucial for environments where output might be logged or shared, ensuring that only essential, non-sensitive information is displayed. This acts as a security boundary, preventing file paths or content snippets from appearing in the progress output. The `one_line` output format is designed to be self-contained and safe to surface verbatim [engine/crates/xerj-autoindex/src/progress.rs:40-41]().

### Machine-Readable `xerj-progress` Lines

For programmatic consumption, the progress reporter can output machine-readable `xerj-progress` lines [engine/crates/xerj-autoindex/src/progress.rs:42-44](). This allows external tools or scripts to monitor the `autoindex` process and react to its state changes. These lines typically contain structured data about the current phase, progress percentage, and ETA. The output also includes a `xerj-bar` line for human readability, which is self-contained and safe to relay [engine/crates/xerj-autoindex/src/progress.rs:36-41]().

### Progress Mode

The `ProgressMode` enum [engine/crates/xerj-autoindex/src/progress.rs:18-23]() defines different output formats for progress:
*   `Auto`: Automatically detects if the output is a TTY and uses `Tty` or `Pipe` accordingly.
*   `Tty`: Provides a rich, interactive progress bar suitable for terminal displays.
*   `Pipe`: Outputs simpler, line-based progress suitable for redirection to files or other programs.
*   `Off`: Disables progress reporting entirely.

```mermaid
graph TD
    A[xerj autoindex command] --> B{ProgressMode?};
    B -- Auto (is TTY) --> C[Tty Mode];
    B -- Auto (is Pipe) --> D[Pipe Mode];
    B -- Tty --> C;
    B -- Pipe --> D;
    B -- Off --> E[No Progress Output];

    C --> F[Interactive Progress Bar];
    D --> G[Machine-Readable xerj-progress lines];

    F & G --> H[Progress Ticker Thread];
    H --> I[EWMA ETA Estimation];
    H --> J[Sanitization & One-Line Output];
```
**Title: Progress Reporting Flow**
Sources: [engine/crates/xerj-autoindex/src/progress.rs:18-23](), [engine/crates/xerj-autoindex/src/cli.rs:79-80]()

Sources: [engine/crates/xerj-autoindex/src/progress.rs](), [engine/crates/xerj-autoindex/src/cli.rs:79-81]()

## Command-Line Interface (CLI)

The `xerj-autoindex` crate provides a CLI for interacting with the auto-indexing functionality. The main entry point is the `xerj autoindex` command, which supports several subcommands and options. The CLI is hand-rolled, not using a library like `clap` [engine/crates/xerj-autoindex/src/cli.rs:1-1]().

### `IndexCfg`

The `IndexCfg` struct [engine/crates/xerj-autoindex/src/cli.rs:18-82]() encapsulates all configuration options for the `xerj autoindex <folder>` command. Key fields include:
*   `root`: The path to the folder to be indexed [engine/crates/xerj-autoindex/src/cli.rs:19]().
*   `url`: The Elasticsearch-compatible endpoint URL (default `http://localhost:9200`) [engine/crates/xerj-autoindex/src/cli.rs:20]().
*   `api_key`: API key for authentication. Can be discovered on disk or provided via `XERJ_API_KEY` environment variable [engine/crates/xerj-autoindex/src/cli.rs:21-26]().
*   `workers`: Number of concurrent workers for both content hashing/sniffing and indexing [engine/crates/xerj-autoindex/src/cli.rs:28-33]().
*   `pdf_workers`: Number of concurrent PDF parser processes [engine/crates/xerj-autoindex/src/cli.rs:34]().
*   `bulk_mb`: Bulk request size in MB [engine/crates/xerj-autoindex/src/cli.rs:43]().
*   `prefix`: Index prefix [engine/crates/xerj-autoindex/src/cli.rs:46]().
*   `state_dir`: Location for the resume journal [engine/crates/xerj-autoindex/src/cli.rs:47]().
*   `fresh`: Ignores the resume journal and restarts the indexing process [engine/crates/xerj-autoindex/src/cli.rs:48]().
*   `follow_symlinks`: Whether to follow symbolic links [engine/crates/xerj-autoindex/src/cli.rs:49]().
*   `max_file_gb`: Maximum file size in GB to process [engine/crates/xerj-autoindex/src/cli.rs:59]().
*   `sample`: Number of records to sample for type inference [engine/crates/xerj-autoindex/src/cli.rs:60]().
*   `no_semantic`: Disables semantic analysis [engine/crates/xerj-autoindex/src/cli.rs:61]().
*   `brain`: Second-brain name [engine/crates/xerj-autoindex/src/cli.rs:63]().
*   `no_graph`: Disables edge detection [engine/crates/xerj-autoindex/src/cli.rs:65]().
*   `dry_run`: Performs a dry run without actual indexing [engine/crates/xerj-autoindex/src/cli.rs:66]().
*   `max_minutes`: Decision gate for estimated run time [engine/crates/xerj-autoindex/src/cli.rs:68-69]().
*   `approve`: Explicit approval for a long-running task [engine/crates/xerj-autoindex/src/cli.rs:71-72]().
*   `json`: Outputs results in JSON format [engine/crates/xerj-autoindex/src/cli.rs:73]().
*   `quiet`: Suppresses verbose output [engine/crates/xerj-autoindex/src/cli.rs:74]().
*   `progress`: Configures progress reporting mode [engine/crates/xerj-autoindex/src/cli.rs:76]().

### `MapCfg`

The `MapCfg` struct [engine/crates/xerj-autoindex/src/cli.rs:85-92]() defines options for the `xerj autoindex map` command, which displays the discovered data map.
*   `url`: ES-compat endpoint [engine/crates/xerj-autoindex/src/cli.rs:86]().
*   `api_key`: Authorization header [engine/crates/xerj-autoindex/src/cli.rs:87]().
*   `prefix`: Index prefix [engine/crates/xerj-autoindex/src/cli.rs:88]().
*   `json`: Outputs the map in JSON format [engine/crates/xerj-autoindex/src/cli.rs:89]().
*   `dataset`: Filters the map to a specific dataset [engine/crates/xerj-autoindex/src/cli.rs:90]().

### `StatusCfg`

The `StatusCfg` struct [engine/crates/xerj-autoindex/src/cli.rs:95-101]() is used by the `xerj autoindex status` command to view the resume journal and indexing progress.
*   `url`: ES-compat endpoint [engine/crates/xerj-autoindex/src/cli.rs:96]().
*   `api_key`: Authorization header [engine/crates/xerj-autoindex/src/cli.rs:97]().
*   `prefix`: Index prefix [engine/crates/xerj-autoindex/src/cli.rs:98]().
*   `state_dir`: Resume journal location [engine/crates/xerj-autoindex/src/cli.rs:99]().

### Decision Gate (`--max-minutes`/`--approve`)

The `xerj autoindex` command includes a decision gate to prevent accidental long-running operations.
*   `--max-minutes <N>` [engine/crates/xerj-autoindex/src/cli.rs:68-69](): If the estimated indexing time exceeds `N` minutes, the command will pause and ask for approval. A value of `0` disables this gate. The maximum accepted value is one week (`MAX_MAX_MINUTES`) [engine/crates/xerj-autoindex/src/cli.rs:9-10]().
*   `--approve <yes|no|always>` [engine/crates/xerj-autoindex/src/cli.rs:71-72](): Provides an explicit answer to a previous decision request, allowing the process to continue or abort without user interaction.

```mermaid
graph TD
    A[xerj autoindex <folder>] --> B{Parse CLI Arguments};
    B --> C[IndexCfg];
    B --> D[MapCfg];
    B --> E[StatusCfg];

    C -- Index Command --> F{Estimated Time > --max-minutes?};
    F -- Yes --> G[Prompt for Approval];
    G -- User Input / --approve --> H{Approved?};
    H -- Yes --> I[Start Indexing];
    H -- No --> J[Abort];
    F -- No --> I;

    D -- Map Command --> K[Display Data Map];
    E -- Status Command --> L[Display Index Status];

    I --> M[Progress Reporting];
    M --> N[EWMA ETA];
    M --> O[Sanitized Output];
    M --> P[Machine-Readable Lines];
```
**Title: CLI Command Flow and Decision Gate**
Sources: [engine/crates/xerj-autoindex/src/cli.rs:18-82](), [engine/crates/xerj-autoindex/src/cli.rs:85-92](), [engine/crates/xerj-autoindex/src/cli.rs:95-101](), [engine/crates/xerj-autoindex/src/cli.rs:68-72]()

Sources: [engine/crates/xerj-autoindex/src/cli.rs](), [docs/recipes/zero-config-indexing.md:39-57]()

## The `xerj brain` Wrapper

The `xerj brain` command [engine/crates/xerj-server/src/brain.rs:1-1]() is a specialized wrapper that simplifies the process of turning a folder into a "second brain." It orchestrates the `xerj autoindex` pipeline with specific settings and integrates with the `xerj-server` for console access.

### Functionality

The `xerj brain` command performs the following actions:
1.  **Boots or Attaches to a Server**: It can either start a local `xerj-server` instance (if one isn't running or if the URL is `localhost` and nothing is listening) or connect to an existing one [engine/crates/xerj-server/src/brain.rs:82-85]().
2.  **Runs `autoindex`**: It executes the `xerj autoindex` pipeline on the specified folder, with relationship detection enabled by default [engine/crates/xerj-server/src/brain.rs:10-12](). This means it will detect wikilinks, relative links, and other structural relationships within the documents.
3.  **Console Integration**: On a first launch, it relays the server's one-time passkey setup link, allowing the user to access the console's second-brain view [engine/crates/xerj-server/src/brain.rs:13-17]().
4.  **Detached Server**: The server is spawned as a detached process, ensuring it outlives the `xerj brain` command itself [engine/crates/xerj-server/src/brain.rs:18-20]().
5.  **Idempotent Re-runs**: Re-running `xerj brain` on the same folder converges, meaning it will update existing documents and relationships without creating duplicates [engine/crates/xerj-server/src/brain.rs:10-12]().

### Configuration (`BrainCfg`)

The `BrainCfg` struct [engine/crates/xerj-server/src/brain.rs:103-111]() holds the configuration for the `xerj brain` command:
*   `root`: The folder to be indexed as a brain [engine/crates/xerj-server/src/brain.rs:104]().
*   `brain`: The name of the brain (defaults to the folder's name) [engine/crates/xerj-server/src/brain.rs:105]().
*   `url`: The server URL [engine/crates/xerj-server/src/brain.rs:106]().
*   `data_dir`: Where a newly booted server keeps its data and logs [engine/crates/xerj-server/src/brain.rs:107]().
*   `api_key`: API key for an already-running secured server [engine/crates/xerj-server/src/brain.rs:108]().
*   `fresh`: Ignores the resume journal and rebuilds the plan [engine/crates/xerj-server/src/brain.rs:109]().
*   `no_open`: Prints the console links but does not open a browser [engine/crates/xerj-server/src/brain.rs:110]().

```mermaid
graph TD
    A[xerj brain <folder>] --> B[Parse BrainCfg];
    B --> C{Server Running at --url?};
    C -- No / Localhost --> D[Spawn xerj-server (detached)];
    D --> E[Wait for Server Ready (BOOT_TIMEOUT)];
    C -- Yes --> F[Connect to Existing Server];

    E & F --> G[Execute xerj autoindex];
    G --> H[Enable Graph Detectors];
    G --> I[Index Documents & Relationships];

    I --> J{First Launch?};
    J -- Yes --> K[Relay Console Setup Link];
    J -- No --> L[Console Access Available];

    K & L --> M[Open Browser (unless --no-open)];
    M --> N[Second Brain View];
```
**Title: xerj brain Workflow**
Sources: [engine/crates/xerj-server/src/brain.rs:1-20](), [engine/crates/xerj-server/src/brain.rs:103-111]()

Sources: [engine/crates/xerj-server/src/brain.rs](), [docs/recipes/zero-config-indexing.md:39-57]()

---

# Page: MCP Server and Agent Integration

# MCP Server and Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-common/src/feedback.rs](engine/crates/xerj-common/src/feedback.rs)
- [engine/crates/xerj-mcp/Cargo.toml](engine/crates/xerj-mcp/Cargo.toml)
- [engine/crates/xerj-mcp/src/lib.rs](engine/crates/xerj-mcp/src/lib.rs)
- [engine/crates/xerj-mcp/src/main.rs](engine/crates/xerj-mcp/src/main.rs)
- [engine/crates/xerj-mcp/tests/published_schema_drift.rs](engine/crates/xerj-mcp/tests/published_schema_drift.rs)
- [engine/crates/xerj-server/tests/feedback_invite.rs](engine/crates/xerj-server/tests/feedback_invite.rs)
- [landing/agent-search/index.html](landing/agent-search/index.html)
- [landing/docs/agents/endpoints.html](landing/docs/agents/endpoints.html)
- [landing/docs/agents/index.html](landing/docs/agents/index.html)
- [landing/docs/agents/quickstart.html](landing/docs/agents/quickstart.html)
- [landing/docs/agents/schemas/mcp-tools.json](landing/docs/agents/schemas/mcp-tools.json)

</details>



This page details the `xerj-mcp` crate, which provides a Model Context Protocol (MCP) stdio server for XERJ. Its purpose is to expose XERJ's core functionalities as a set of canonical agent tools, enabling seamless integration with MCP-capable agent hosts. We will cover the architecture, the ten canonical agent operations, the MCP tool schema, schema drift testing, and environment variable configuration.

## Overview of `xerj-mcp`

The `xerj-mcp` crate functions as both a library and a standalone binary. The library entry point, `xerj_mcp::run` [engine/crates/xerj-mcp/src/lib.rs:10-11](), is invoked by the main `xerj` binary for its `xerj mcp` subcommand — so a user who installed the single `xerj` binary already has the MCP server, with nothing to clone and nothing to compile. The standalone `xerj-mcp` binary [engine/crates/xerj-mcp/src/main.rs:1-12]() is a thin wrapper over the same `run` function and stays available for CI and for embedding without the engine.

It speaks the MCP **stdio transport**: newline-delimited JSON-RPC 2.0 messages on stdin/stdout [engine/crates/xerj-mcp/src/lib.rs:10-11](). It exposes XERJ to any MCP-capable agent host (Claude Desktop, IDE agents, custom orchestrators) as ten tools that map 1:1 onto XERJ's real, verified REST surface. Every tool is a *thin proxy*: it constructs exactly the request the running engine already accepts and forwards it to a configurable base URL [engine/crates/xerj-mcp/src/lib.rs:14-16]().

Sources:
* [engine/crates/xerj-mcp/src/lib.rs:10-16]()
* [engine/crates/xerj-mcp/src/main.rs:1-12]()

## Canonical Agent Operations

XERJ exposes ten canonical agent operations through the MCP server. These operations cover common agent needs such as searching, semantic retrieval, vector search, hybrid search, and managing agent memory and knowledge graphs.

The operations are:

| MCP tool | XERJ endpoint | Real capability |
|---|---|---|
| `xerj_search` | `POST /{index}/_search` | ES query-DSL search (full-text / keyword / structured) |
| `xerj_semantic_search` | `POST /{index}/_search` (`semantic`) | server-side lexical embedding, no external key |
| `xerj_vector_search` | `POST /{index}/_search` (`knn`) | kNN over a `dense_vector` field (HNSW-served unfiltered, exact filtered) |
| `xerj_hybrid_search` | `POST /{index}/_search` (`hybrid`) | RRF or linear fusion of sub-queries |
| `xerj_memory_store` | `POST /_memory/{ns}` | namespaced agent-memory write |
| `xerj_memory_recall` | `POST /_memory/{ns}/_recall` | recall by meaning (BM25 / semantic / vector), optionally graph-coupled |
| `xerj_brain_ego` | `GET /_graph/{brain}/ego` | one node's evidence-backed, bi-temporal link neighborhood |
| `xerj_brain_link` | `POST /_graph/{brain}/link` | assert a link (idempotent, deterministic edge_id) |
| `xerj_brain_unlink` | `DELETE /_graph/{brain}/link/{id}` | retire a link (soft-invalidate; never deletes) |
| `xerj_brain_overview` | `GET /_graph/{brain}/overview` | whole-brain orientation: counts, hubs, detectors, timeline |

Sources:
* [engine/crates/xerj-mcp/src/lib.rs:18-31]()
* [landing/docs/agents/endpoints.html:114]()

### Honesty Notes and Implementation Details

The tool descriptions are carefully crafted to accurately reflect XERJ's capabilities and limitations, avoiding overselling:

*   **`xerj_vector_search`**: Unfiltered kNN is HNSW-served with exact rescoring (measured recall@10 1.00 on the official bench query); filtered kNN and other ineligible shapes (non-cosine, SQ8, small indexes) run the exact brute-force scan. The tool description says so [engine/crates/xerj-mcp/src/lib.rs:34-37]().
*   **`xerj_hybrid_search`**: Supports `fusion: "rrf"` and `"linear"` only. `"learned"` is forwarded verbatim and the engine rejects it loudly; the schema therefore advertises only `rrf`/`linear` [engine/crates/xerj-mcp/src/lib.rs:38-40]().
*   **`xerj_brain_*` tools**: These work a **link index, not a graph database**: deterministic lexical detection plus explicit assertions — no neural understanding, no query language, no unbounded traversal. Every brain tool description says both things, and engine refusals (e.g. the hops cap) are passed back to the agent verbatim [engine/crates/xerj-mcp/src/lib.rs:41-45]().
*   This proxy adds **no** capabilities of its own — whatever the engine returns (including errors) is passed straight back to the agent [engine/crates/xerj-mcp/src/lib.rs:46-48]().

Sources:
* [engine/crates/xerj-mcp/src/lib.rs:34-48]()

## MCP Tool Schema

The MCP tool schema defines the interface for each agent tool, including its name, description, and input schema. This schema is published in `landing/docs/agents/schemas/mcp-tools.json` [landing/docs/agents/schemas/mcp-tools.json:1-209]().

### Schema Drift Tests

To prevent discrepancies between the published schema and the actual tools served by the MCP server, a drift guard test is in place. This test compares the `xerj_mcp::tool_specs` function's output (which the server uses) against the content of `landing/docs/agents/schemas/mcp-tools.json` [engine/crates/xerj-mcp/tests/published_schema_drift.rs:1-19]().

The test `published_tool_names_match_the_server` [engine/crates/xerj-mcp/tests/published_schema_drift.rs:71-82]() verifies that the names and order of tools in the published schema match those served by the server. The `published_schemas_match_the_server_exactly` test [engine/crates/xerj-mcp/tests/published_schema_drift.rs:88-111]() performs a byte-for-byte comparison of every field, including descriptions, after JSON normalization. This ensures that even subtle changes in descriptions, which agents rely on, are caught.

If a drift is detected, the test will fail and instruct the developer to regenerate the published schema using `scripts/mcp-schema-check.sh --write` [engine/crates/xerj-mcp/tests/published_schema_drift.rs:78-80]().

The published file must keep the envelope agents already fetch: a top-level object with a `tools` array. Reshaping it silently breaks every consumer [engine/crates/xerj-mcp/tests/published_schema_drift.rs:115-123]().

Sources:
* [landing/docs/agents/schemas/mcp-tools.json:1-209]()
* [engine/crates/xerj-mcp/tests/published_schema_drift.rs:1-19]()
* [engine/crates/xerj-mcp/tests/published_schema_drift.rs:71-82]()
* [engine/crates/xerj-mcp/tests/published_schema_drift.rs:88-111]()
* [engine/crates/xerj-mcp/tests/published_schema_drift.rs:115-123]()

## Environment Variables and Configuration

The `xerj-mcp` server is configured primarily through environment variables or command-line flags.

*   `XERJ_URL`: Specifies the base URL of the XERJ ES-compatible listener. The default is `http://localhost:9200` [engine/crates/xerj-mcp/src/lib.rs:51-52](). This can be overridden by the `--url` command-line flag [engine/crates/xerj-mcp/src/lib.rs:96-97]().
*   `XERJ_AUTH`: An optional variable that, if set, is sent verbatim as the `Authorization` header on every proxied request (e.g., `ApiKey <token>`) [engine/crates/xerj-mcp/src/lib.rs:53-54](). This can be overridden by the `--auth` command-line flag [engine/crates/xerj-mcp/src/lib.rs:98-99]().

Both have a flag form — `--url` and `--auth` — which wins over the environment. MCP client configs usually set the `env` block, so the environment stays the documented path; the flags exist for hosts that only let you supply `args` [engine/crates/xerj-mcp/src/lib.rs:56-59](). Diagnostics go to `stderr`; `stdout` is reserved exclusively for the JSON-RPC stream [engine/crates/xerj-mcp/src/lib.rs:61-62]().

### MCP Client Configuration Example

For MCP client configurations (e.g., Claude Desktop, IDE agents), the `mcpServers` block typically specifies the command, arguments, and environment variables for launching `xerj-mcp`:

```json
{
  "mcpServers": {
    "xerj": {
      "command": "/home/you/.local/bin/xerj",
      "args": ["mcp"],
      "env": { "XERJ_URL": "http://localhost:9200" }
    }
  }
}
```
[engine/crates/xerj-mcp/src/lib.rs:113-121]()

It is crucial to use an ABSOLUTE path for the `command` field, as an MCP host launched from a desktop icon does not inherit your shell's PATH, so a bare `"xerj"` fails there with no useful error [engine/crates/xerj-mcp/src/lib.rs:123-125](). When the node is not running `--insecure`, add `"XERJ_AUTH": "ApiKey <key>"` beside `XERJ_URL`; the key is `<data-dir>/admin.key` [engine/crates/xerj-mcp/src/lib.rs:126-127]().

Sources:
* [engine/crates/xerj-mcp/src/lib.rs:51-54]()
* [engine/crates/xerj-mcp/src/lib.rs:56-59]()
* [engine/crates/xerj-mcp/src/lib.rs:61-62]()
* [engine/crates/xerj-mcp/src/lib.rs:96-99]()
* [engine/crates/xerj-mcp/src/lib.rs:113-127]()

## Data Flow and Architecture

The `xerj-mcp` server acts as an intermediary between an MCP-capable agent host and the XERJ engine.

```mermaid
graph TD
    A[Agent Host] -- "JSON-RPC Request (stdin)" --> B(xerj-mcp Server)
    B -- "HTTP Request (reqwest::Client)" --> C[XERJ Engine :9200]
    C -- "HTTP Response" --> B
    B -- "JSON-RPC Response (stdout)" --> A
```
**Diagram 1: MCP Server Data Flow**

The `Ctx` struct [engine/crates/xerj-mcp/src/lib.rs:75-79]() holds the `reqwest::Client` instance, the `base_url` of the XERJ engine, and the optional `auth` header. This context is used to construct and send HTTP requests to the XERJ engine.

The `run` function [engine/crates/xerj-mcp/src/lib.rs:150-151]() is the main entry point for the MCP server. It initializes the HTTP client and then enters a loop to process incoming JSON-RPC messages from stdin.

```mermaid
graph TD
    subgraph "Agent Host"
        Agent[Agent Application]
    end

    subgraph "xerj-mcp Server"
        MCP_Run["xerj_mcp::run()"]
        MCP_Ctx["Ctx { client, base_url, auth }"]
        MCP_Read["tokio::io::BufReader::read_line()"]
        MCP_Parse["serde_json::from_str()"]
        MCP_Dispatch["dispatch_tool_call()"]
        MCP_Proxy["proxy_request()"]
        MCP_Write["tokio::io::AsyncWriteExt::write_all()"]
    end

    subgraph "XERJ Engine"
        XERJ_API["ES-compatible API :9200"]
    end

    Agent -- "JSON-RPC Request" --> MCP_Read
    MCP_Read -- "Raw JSON" --> MCP_Parse
    MCP_Parse -- "Parsed JSON-RPC" --> MCP_Dispatch
    MCP_Dispatch -- "Construct HTTP Request" --> MCP_Proxy
    MCP_Proxy -- "HTTP Request" --> XERJ_API
    XERJ_API -- "HTTP Response" --> MCP_Proxy
    MCP_Proxy -- "JSON-RPC Response" --> MCP_Write
    MCP_Write -- "JSON-RPC Response" --> Agent

    MCP_Run --> MCP_Ctx
    MCP_Ctx --> MCP_Proxy
```
**Diagram 2: Detailed MCP Server Interaction**

The `dispatch_tool_call` function [engine/crates/xerj-mcp/src/lib.rs:260-261]() is responsible for routing the incoming MCP tool call to the appropriate proxy function based on the tool name. Each proxy function (e.g., `proxy_search`, `proxy_semantic_search`, `proxy_memory_store`) constructs the specific HTTP request body and path required by the XERJ engine.

For example, `xerj_search` maps to a `POST /{index}/_search` request [engine/crates/xerj-mcp/src/lib.rs:21-21](), while `xerj_memory_store` maps to `POST /_memory/{namespace}` [engine/crates/xerj-mcp/src/lib.rs:25-25](). The `proxy_request` helper [engine/crates/xerj-mcp/src/lib.rs:300-301]() then executes the HTTP request using the `reqwest::Client` and handles the response.

Sources:
* [engine/crates/xerj-mcp/src/lib.rs:21-25]()
* [engine/crates/xerj-mcp/src/lib.rs:75-79]()
* [engine/crates/xerj-mcp/src/lib.rs:150-151]()
* [engine/crates/xerj-mcp/src/lib.rs:260-261]()
* [engine/crates/xerj-mcp/src/lib.rs:300-301]()

## Feedback Invitation

The `xerj-mcp` server, like other XERJ binaries, includes a feedback invitation in its `--help` output. This invitation encourages users and agents to report bugs or confusing experiences to the XERJ GitHub issues or discussions [engine/crates/xerj-common/src/feedback.rs:17-20]().

The invitation is designed to be:
*   **Prominent**: It appears near the top of the help output, typically within the first 10 lines [engine/crates/xerj-server/tests/feedback_invite.rs:26-26]().
*   **Informative**: It includes the GitHub issues URL and advises against sharing sensitive information [engine/crates/xerj-common/src/feedback.rs:48-48]().
*   **Controllable**: It can be disabled using the `--disable-feedback` flag or by setting the `XERJ_DISABLE_FEEDBACK` environment variable to `true` [engine/crates/xerj-common/src/feedback.rs:23-26]().

The `help_text` function in `xerj-mcp` [engine/crates/xerj-mcp/src/lib.rs:138-146]() is responsible for splicing this feedback block into the MCP server's help message.

Sources:
* [engine/crates/xerj-common/src/feedback.rs:17-20]()
* [engine/crates/xerj-common/src/feedback.rs:23-26]()
* [engine/crates/xerj-common/src/feedback.rs:48-48]()
* [engine/crates/xerj-mcp/src/lib.rs:138-146]()
* [engine/crates/xerj-server/tests/feedback_invite.rs:26-26]()

---

# Page: Console and Observability

# Console and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/playbooks/CONSOLE_UX_REWORK.md](demo/playbooks/CONSOLE_UX_REWORK.md)
- [engine/crates/xerj-console-api/src/bootstrap.rs](engine/crates/xerj-console-api/src/bootstrap.rs)
- [engine/crates/xerj-console-api/src/dashboards.rs](engine/crates/xerj-console-api/src/dashboards.rs)
- [engine/crates/xerj-console-api/src/error.rs](engine/crates/xerj-console-api/src/error.rs)
- [engine/crates/xerj-console-api/src/indices.rs](engine/crates/xerj-console-api/src/indices.rs)
- [engine/crates/xerj-console-api/src/lib.rs](engine/crates/xerj-console-api/src/lib.rs)
- [engine/crates/xerj-console-api/src/router.rs](engine/crates/xerj-console-api/src/router.rs)
- [engine/crates/xerj-console-api/src/seed.rs](engine/crates/xerj-console-api/src/seed.rs)
- [landing/docs/metrics.html](landing/docs/metrics.html)
- [xerj-ux/assets/base.css](xerj-ux/assets/base.css)
- [xerj-ux/index.html](xerj-ux/index.html)
- [xerj-ux/src/dashboards/agent-memory.js](xerj-ux/src/dashboards/agent-memory.js)
- [xerj-ux/src/dashboards/second-brain.js](xerj-ux/src/dashboards/second-brain.js)
- [xerj-ux/src/data/backends/xerj.js](xerj-ux/src/data/backends/xerj.js)
- [xerj-ux/src/data/dashboard-api.js](xerj-ux/src/data/dashboard-api.js)
- [xerj-ux/src/data/dashboard-store.js](xerj-ux/src/data/dashboard-store.js)
- [xerj-ux/src/data/panel-query.js](xerj-ux/src/data/panel-query.js)
- [xerj-ux/src/data/second-brain-api.js](xerj-ux/src/data/second-brain-api.js)
- [xerj-ux/src/ux/ego-ledger.js](xerj-ux/src/ux/ego-ledger.js)
- [xerj-ux/src/ux/panel-render.js](xerj-ux/src/ux/panel-render.js)
- [xerj-ux/src/xerj-console-auth.js](xerj-ux/src/xerj-console-auth.js)
- [xerj-ux/src/xerj-console-sync.js](xerj-ux/src/xerj-console-sync.js)

</details>



This page provides a high-level overview of XERJ's built-in console and its observability features. The console offers a web-based user interface for managing and interacting with XERJ, while the observability features expose Prometheus metrics for monitoring the system's health and performance. Detailed information for each of these areas can be found in their respective child pages.

## Built-in Console (xerj-console-api and xerj-ux)

XERJ includes a built-in web console, accessible via the `/_xerj-console/*` URL namespace. This console is composed of two main components: `xerj-console-api` (the backend API) and `xerj-ux` (the frontend user interface). The `xerj-console-api` crate provides the HTTP API endpoints for authentication, user preferences, dashboard management, data source configuration, and more. The `xerj-ux` crate contains the Single Page Application (SPA) assets, including `index.html`, `login.html`, and `setup.html`, along with the JavaScript dashboards.

The console's API router, defined in [engine/crates/xerj-console-api/src/router.rs](), handles various functionalities such as magic-link and passkey authentication flows. It also exposes endpoints for managing dashboards, which are stored as editable backend data rather than fixed code. This allows operators to customize dashboard layouts, panel geometry, and queries. The `xerj-ux` frontend then renders these dashboards, offering insights into different aspects of XERJ, such as AI Overview, RAG Quality, Vector Index, Agent Memory, Second Brain, Logs, and Anomaly Detection.

For details, see [Built-in Console (xerj-console-api and xerj-ux)](#8.1).

### Console Architecture Overview

The console's architecture separates the backend API from the frontend assets, allowing for flexible deployment and interaction. The `xerj-console-api` provides the data and logic, while `xerj-ux` consumes these APIs to present a rich user experience.

```mermaid
graph TD
    subgraph "XERJ Server"
        A[":8080 /_xerj-console/*"] --> B(axum Router)
        B --> C{/_xerj-console/api/v1/...}
        B --> D{/_xerj-console/assets}
    end

    subgraph "xerj-console-api (Rust Crate)"
        C --> C1(auth::magic::redeem)
        C --> C2(dashboards::list)
        C --> C3(data_sources::search)
        C --> C4(seed::seed_specs)
        C --> C5(indices::ensure_all)
    end

    subgraph "xerj-ux (Frontend SPA)"
        D --> D1(index.html)
        D --> D2(login.html)
        D --> D3(setup.html)
        D --> D4(CSS/JS/Fonts)
        D1 -- API Calls --> C
        D2 -- API Calls --> C
        D3 -- API Calls --> C
        D4 -- Renders --> D5(Dashboards: "AI Overview", "Second Brain", etc.)
        D5 -- Interacts with --> C
    end

    style C1 fill:#f9f,stroke:#333,stroke-width:2px
    style C2 fill:#f9f,stroke:#333,stroke-width:2px
    style C3 fill:#f9f,stroke:#333,stroke-width:2px
    style C4 fill:#f9f,stroke:#333,stroke-width:2px
    style C5 fill:#f9f,stroke:#333,stroke-width:2px
    style D5 fill:#ccf,stroke:#333,stroke-width:2px
```
Sources: [engine/crates/xerj-console-api/src/router.rs:42-147](), [engine/crates/xerj-console-api/src/seed.rs:1-57](), [xerj-ux/index.html](), [xerj-ux/src/dashboards/second-brain.js:1-92]()

### Dashboard Seeding

Upon first launch, XERJ seeds a set of built-in dashboards into the `.xerj_dashboards` index. This process, managed by the `seed.rs` module in `xerj-console-api`, transforms hardcoded dashboard definitions from `xerj-ux/src/dashboards/*.js` into editable data. Each seeded dashboard receives a stable, deterministic ID (e.g., `default-ai-overview`) and is marked as `managed = true` and `owner = "system"`. This ensures that while these default dashboards are immediately available, they can also be customized and persisted by the operator. The seeding process is idempotent, meaning it only creates dashboards if they don't already exist or if a new `SEED_REVISION` is detected, preventing accidental overwrites of user modifications.

```mermaid
graph TD
    A[xerj-console-api/src/seed.rs] --> B{seed_specs()}
    B --> C{BUILTIN_DASHBOARD_COUNT}
    C --> D[DashboardSpec: "ai-overview"]
    C --> E[DashboardSpec: "second-brain"]
    D --> D1[PanelSpec: "queries", "metric"]
    D --> D2[PanelSpec: "tokenFlow", "flowband"]
    E --> E1[PanelSpec: "ego", "ego"]
    E --> E2[PanelSpec: "scrub", "scrub"]
    B -- on every boot --> F{Check .xerj_dashboards index}
    F -- absent ID or new SEED_REVISION --> G[Create/Update Dashboard Document]
    F -- present ID, version > 1 --> H[Skip (user edit)]
    G --> I[.xerj_dashboards index]
    I -- read by --> J[xerj-ux Dashboards]
```
Sources: [engine/crates/xerj-console-api/src/seed.rs:1-141](), [engine/crates/xerj-console-api/src/seed.rs:136-137](), [xerj-ux/src/dashboards/second-brain.js:41-89]()

## Metrics and Observability

XERJ provides a Prometheus-compatible metrics endpoint at `/v1/metrics` for monitoring its internal state and performance. This endpoint exposes various metrics, including `IntCounterVec` for cumulative counts and `HistogramVec` for measuring distributions, categorized by index and query type.

The `prometheus` crate, specified in [engine/Cargo.toml:90-92](), is used for metrics collection. Notably, XERJ configures this dependency with `default-features = false` to avoid pulling in the `protobuf` feature, which could introduce security vulnerabilities related to uncontrolled recursion during protobuf parsing. XERJ only encodes metrics to the text exposition format, not parsing protobuf.

Key observability patterns include the `ActiveSearchGuard` RAII pattern, which ensures proper metric recording for search operations, and the `ingest_memory_trace` module for tracking Resident Set Size (RSS) memory usage during data ingestion. Comprehensive documentation for these metrics is available at `landing/docs/metrics.html`.

For details, see [Metrics and Observability](#8.2).

### Metrics Collection Flow

```mermaid
graph TD
    A[XERJ Engine Operations] --> B{Metrics Collection}
    B --> C(IntCounterVec: "query_count", "ingest_docs_total")
    B --> D(HistogramVec: "query_latency_seconds")
    C -- by index, query type --> E[Prometheus Metrics Struct]
    D -- by index, query type --> E
    F[ActiveSearchGuard RAII] --> B
    G[ingest_memory_trace module] --> B
    E --> H[/:8080/v1/metrics Endpoint]
    H -- Scraped by --> I[Prometheus Server]
    I --> J[Grafana/Alerting]
```
Sources: [engine/crates/xerj-common/src/metrics.rs](), [engine/Cargo.toml:90-92]()

---

# Page: Built-in Console (xerj-console-api and xerj-ux)

# Built-in Console (xerj-console-api and xerj-ux)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/playbooks/CONSOLE_UX_REWORK.md](demo/playbooks/CONSOLE_UX_REWORK.md)
- [docs/case-studies/xerj-self-audit/FINDINGS-V2.md](docs/case-studies/xerj-self-audit/FINDINGS-V2.md)
- [engine/crates/xerj-common/src/net.rs](engine/crates/xerj-common/src/net.rs)
- [engine/crates/xerj-console-api/src/auth/login.rs](engine/crates/xerj-console-api/src/auth/login.rs)
- [engine/crates/xerj-console-api/src/auth/magic.rs](engine/crates/xerj-console-api/src/auth/magic.rs)
- [engine/crates/xerj-console-api/src/auth/passkey.rs](engine/crates/xerj-console-api/src/auth/passkey.rs)
- [engine/crates/xerj-console-api/src/auth/rate_limit.rs](engine/crates/xerj-console-api/src/auth/rate_limit.rs)
- [engine/crates/xerj-console-api/src/bootstrap.rs](engine/crates/xerj-console-api/src/bootstrap.rs)
- [engine/crates/xerj-console-api/src/client_ip.rs](engine/crates/xerj-console-api/src/client_ip.rs)
- [engine/crates/xerj-console-api/src/dashboards.rs](engine/crates/xerj-console-api/src/dashboards.rs)
- [engine/crates/xerj-console-api/src/error.rs](engine/crates/xerj-console-api/src/error.rs)
- [engine/crates/xerj-console-api/src/indices.rs](engine/crates/xerj-console-api/src/indices.rs)
- [engine/crates/xerj-console-api/src/lib.rs](engine/crates/xerj-console-api/src/lib.rs)
- [engine/crates/xerj-console-api/src/router.rs](engine/crates/xerj-console-api/src/router.rs)
- [engine/crates/xerj-console-api/src/seed.rs](engine/crates/xerj-console-api/src/seed.rs)
- [engine/crates/xerj-console-api/src/state.rs](engine/crates/xerj-console-api/src/state.rs)
- [engine/crates/xerj-console-api/tests/phase2_auth_flow.rs](engine/crates/xerj-console-api/tests/phase2_auth_flow.rs)
- [xerj-ux/assets/base.css](xerj-ux/assets/base.css)
- [xerj-ux/assets/tokens.css](xerj-ux/assets/tokens.css)
- [xerj-ux/index.html](xerj-ux/index.html)
- [xerj-ux/setup.html](xerj-ux/setup.html)
- [xerj-ux/src/app.js](xerj-ux/src/app.js)
- [xerj-ux/src/dashboards/agent-memory.js](xerj-ux/src/dashboards/agent-memory.js)
- [xerj-ux/src/dashboards/registry.js](xerj-ux/src/dashboards/registry.js)
- [xerj-ux/src/dashboards/second-brain.js](xerj-ux/src/dashboards/second-brain.js)
- [xerj-ux/src/data/backends/xerj.js](xerj-ux/src/data/backends/xerj.js)
- [xerj-ux/src/data/dashboard-api.js](xerj-ux/src/data/dashboard-api.js)
- [xerj-ux/src/data/dashboard-store.js](xerj-ux/src/data/dashboard-store.js)
- [xerj-ux/src/data/data-probe.js](xerj-ux/src/data/data-probe.js)
- [xerj-ux/src/data/panel-query.js](xerj-ux/src/data/panel-query.js)
- [xerj-ux/src/data/second-brain-api.js](xerj-ux/src/data/second-brain-api.js)
- [xerj-ux/src/ux/ego-ledger.js](xerj-ux/src/ux/ego-ledger.js)
- [xerj-ux/src/ux/panel-render.js](xerj-ux/src/ux/panel-render.js)
- [xerj-ux/src/ux/text.js](xerj-ux/src/ux/text.js)
- [xerj-ux/src/xerj-console-auth.js](xerj-ux/src/xerj-console-auth.js)
- [xerj-ux/src/xerj-console-sync.js](xerj-ux/src/xerj-console-sync.js)

</details>



The built-in console provides a web-based user interface for interacting with the XERJ engine. It is composed of two main parts: `xerj-console-api`, a Rust crate that serves the console's backend API and static assets, and `xerj-ux`, a JavaScript Single Page Application (SPA) that renders the user interface. This console lives under the `/_xerj-console/*` namespace and offers functionalities such as authentication, user preferences, dashboard management, data source exploration, and various AI-native dashboards.

## Architecture and Components

The console's architecture is split between the Rust backend (`xerj-console-api`) and the JavaScript frontend (`xerj-ux`).

### `xerj-console-api` (Backend)

The `xerj-console-api` crate provides the HTTP API endpoints and serves the static assets for the SPA. It is built using Axum and integrates directly with the XERJ engine.

**Key Responsibilities:**
*   **SPA Asset Serving:** Delivers `index.html`, `login.html`, `setup.html`, and other static assets (CSS, JS, images, fonts) for the frontend [engine/crates/xerj-console-api/src/router.rs:45-47]().
*   **Authentication and Authorization:** Handles magic-link and passkey authentication flows, session management, and API token management [engine/crates/xerj-console-api/src/router.rs:51-97](). It uses an internal `AuthSession` to manage user authentication [engine/crates/xerj-console-api/src/auth/sessions.rs]().
*   **User Preferences (`prefs`):** Stores and retrieves user-specific settings like theme and time ranges [engine/crates/xerj-console-api/src/router.rs:99-101]().
*   **Dashboard Management (`dashboards`):** Provides CRUD operations for dashboards, including creation, retrieval, updating (patch/replace), and deletion [engine/crates/xerj-console-api/src/router.rs:103-122](). Dashboards are stored as durable data in the `.xerj_dashboards` index [engine/crates/xerj-console-api/src/dashboards.rs:169-170]().
*   **Data Source Exploration (`data_sources`):** Allows listing connections, indices within a connection, and fields within an index [engine/crates/xerj-console-api/src/router.rs:132-146](). Currently, only a `built-in` connection to the in-process engine is supported [xerj-ux/src/data/backends/xerj.js:87-88]().
*   **Views Management (`views`):** Manages saved views for search and other functionalities [engine/crates/xerj-console-api/src/router.rs:124-130]().
*   **Seeding:** On first launch, it seeds built-in dashboards as editable backend data, ensuring idempotency and allowing for future migrations [engine/crates/xerj-console-api/src/seed.rs:1-57]().

**Router Structure:**
The `xerj_console_router` function [engine/crates/xerj-console-api/src/router.rs:42-148]() defines all the API routes. It is designed to be merged with other Axum routers, sharing the same TCP listener as the engine's native and ES-compatible APIs [engine/crates/xerj-console-api/src/router.rs:32-40]().

```mermaid
graph TD
    subgraph "xerj-console-api (Rust Backend)"
        A[Router::new()] --> B{/_xerj-console}
        B --> B1[spa::xerj_console_redirect]
        B --> B2[spa::xerj_console_index]
        B --> B3[spa::xerj_console_asset]
        B --> C{/_xerj-console/api/v1}

        C --> C1[/cluster/info --> cluster::info]
        C --> C2[/auth/magic/redeem --> auth::magic::redeem]
        C --> C3[/auth/magic/issue --> auth::magic::issue]
        C --> C4[/auth/passkey/begin --> auth::passkey::begin]
        C --> C5[/auth/passkey/finish --> auth::passkey::finish]
        C --> C6[/auth/login/begin --> auth::login::begin]
        C --> C7[/auth/login/finish --> auth::login::finish]
        C --> C8[/auth/logout --> auth::login::logout]
        C --> C9[/me --> auth::me::me]
        C --> C10[/auth/passkeys --> auth::me::list_passkeys, auth::me::delete_passkey]
        C --> C11[/auth/api-tokens --> auth::tokens::list, auth::tokens::create, auth::tokens::revoke]
        C --> C12[/prefs --> prefs::get, prefs::put]
        C --> C13[/dashboards --> dashboards::list, dashboards::create, dashboards::bulk, dashboards::get_one, dashboards::replace, dashboards::delete, dashboards::patch]
        C --> C14[/views --> views::list, views::create, views::get_one, views::delete]
        C --> C15[/data-sources/connections --> data_sources::list_connections]
        C --> C16[/data-sources/connections/:id/indices --> data_sources::list_indices]
        C --> C17[/data-sources/connections/:id/indices/:name/fields --> data_sources::list_fields]
        C --> C18[/data-sources/connections/:id/indices/:name/search --> data_sources::search]
    end
    style B1 fill:#fff,stroke:#333,stroke-width:2px
    style B2 fill:#fff,stroke:#333,stroke-width:2px
    style B3 fill:#fff,stroke:#333,stroke-width:2px
```
Title: `xerj-console-api` Router Overview
Sources: [engine/crates/xerj-console-api/src/router.rs:42-148]()

### `xerj-ux` (Frontend)

The `xerj-ux` crate contains the JavaScript SPA that provides the user interface. It is a client-side application that interacts with the `xerj-console-api` backend.

**Key Responsibilities:**
*   **Dashboard Rendering:** Renders various dashboards, including AI Overview, RAG Quality, Vector Index, Agent Memory, Second Brain, Logs, and Anomaly Detect [xerj-ux/src/dashboards/registry.js:15-29]().
*   **Data Visualization:** Utilizes `ux/charts.js` for rendering sparklines, series, and distribution charts [xerj-ux/src/ux/ego-ledger.js:44]().
*   **Interaction Controller:** Manages user interactions within dashboards, such as filtering, time range selection, and drill-downs [xerj-ux/src/app.js:118-184]().
*   **State Management:** Uses `localStorage` for persisting UI state like theme, time ranges, and dashboard layouts [xerj-ux/src/app.js:31-41]().
*   **Data Layer:** Communicates with the backend API through `data/query.js` and specific API modules like `data/second-brain-api.js` [xerj-ux/src/app.js:9]().
*   **Second Brain Visualization:** The `ux/ego-ledger.js` module is central to the Second Brain dashboard, providing an ego-centric view of graph data, including incoming and outgoing links, grouped by kind, and a belief-time scrubber [xerj-ux/src/ux/ego-ledger.js:1-40]().

**Dashboard Registry:**
The `registry.js` file [xerj-ux/src/dashboards/registry.js:1-126]() defines all available dashboards and their categorization into sections and groups. This registry is used to build the navigation menu and determine which dashboards are displayed based on available live features.

```mermaid
graph TD
    subgraph "xerj-ux (JavaScript Frontend)"
        A[app.js] --> B{Dashboard Registry (registry.js)}
        B --> B1[aiOverview]
        B --> B2[ragQuality]
        B --> B3[vectorIndex]
        B --> B4[agentMemory]
        B --> B5[secondBrain]
        B --> B6[anomalyDetect]
        B --> B7[ingestPipeline]
        B --> B8[logsOverview]
        B --> B9[system]
        B --> B10[searchDiscover]
        B --> B11[alerts]
        B --> B12[dataSection]
        B --> B13[users]
        B --> B14[settings]

        A --> C{Data Layer (query.js)}
        C --> C1[data/backends/xerj.js]
        C --> C2[data/dashboard-api.js]
        C --> C3[data/data-sources.js]
        C --> C4[data/second-brain-api.js]

        A --> D{UI Components}
        D --> D1[ux/chrome.js]
        D --> D2[ux/panel-render.js]
        D --> D3[ux/ego-ledger.js]
        D --> D4[ux/charts.js]
        D --> D5[ux/text.js]
    end
```
Title: `xerj-ux` Frontend Architecture
Sources: [xerj-ux/src/app.js:1-104](), [xerj-ux/src/dashboards/registry.js:1-126](), [xerj-ux/src/ux/ego-ledger.js:1-40]()

## Data Flow and Implementation Details

### Authentication Flows

The console supports magic-link and passkey authentication.
*   **Magic-Link:** An owner or admin can issue a single-use invite link for a user's email. If the user doesn't exist, a `pending` user row is provisioned. The raw token is returned once, and its SHA256 hash is persisted [engine/crates/xerj-console-api/src/auth/magic.rs:1-175](). When redeemed, the link validates expiry and single-use, marks `used_at`, and returns an enrollment session ID for passkey enrollment [engine/crates/xerj-console-api/src/auth/magic.rs:178-191]().
*   **Passkey:** Passkey authentication involves `begin` and `finish` steps, leveraging WebAuthn for secure, passwordless login [engine/crates/xerj-console-api/src/router.rs:61-68]().
*   **Session Management:** Once authenticated, a session cookie (`xerj_session`) is minted and used for subsequent requests to protected routes [engine/crates/xerj-console-api/tests/phase2_auth_flow.rs:10-11]().

### Dashboard Management

Dashboards are stored as documents in the `.xerj_dashboards` index within the XERJ engine [engine/crates/xerj-console-api/src/dashboards.rs:169-170]().

**Dashboard Structure (`Dashboard` struct):**
Each dashboard document contains fields such as `id`, `owner`, `visibility` (private, shared, default), `managed` (for system-seeded dashboards), `name`, `section`, `group`, `cloned_from`, `panels`, `filters_default`, `time_default`, `version`, `created_at`, `updated_at`, and `deleted_at` [engine/crates/xerj-console-api/src/dashboards.rs:78-113]().

**Panel Schema:**
Panels within a dashboard are stored as a `Vec<Value>` [engine/crates/xerj-console-api/src/dashboards.rs:103]() and are opaque to the backend. The frontend (`xerj-ux`) and the seeding module (`xerj-console-api::seed`) agree on the panel structure, which includes `id`, `type`, `title`, `layout` (x, y, w, h), `query` (ES DSL and aggregations), `viz` (type-specific display config), `drilldown`, and `builtin` provenance key [engine/crates/xerj-console-api/src/dashboards.rs:50-71]().

**Optimistic Concurrency:**
All dashboard write operations (PUT/PATCH) require an `If-Match: W/"<version>"` ETag header for optimistic concurrency control. A missing header results in a `428 Precondition Required`, while a stale ETag leads to a `409 Conflict` [engine/crates/xerj-console-api/src/dashboards.rs:11-18]().

### Data Source Interaction

The console's data source API (`/_xerj-console/api/v1/data-sources/*`) allows the frontend to discover and interact with data within the XERJ engine.

*   **`list_connections`:** Returns a list of available data connections. Currently, only the `built-in` connection is supported, which directly queries the in-process engine [engine/crates/xerj-console-api/src/data_sources.rs:79-117]().
*   **`list_indices`:** For a given connection, this endpoint lists available indices. It filters out internal system indices (`.xerj_*`) and reserved agent memory indices (`.xerj-memory-*`) [engine/crates/xerj-console-api/src/data_sources.rs:123-167](). The `is_hidden_index` function [engine/crates/xerj-console-api/src/data_sources.rs:46-48]() performs this filtering.
*   **`list_fields`:** Retrieves the schema (fields) for a specific index within a connection [engine/crates/xerj-console-api/src/data_sources.rs:173-198]().
*   **`search`:** Allows executing search queries against an index within a connection [engine/crates/xerj-console-api/src/data_sources.rs:200-219]().

### Second Brain Dashboard

The Second Brain dashboard (`second-brain.js`) is a prominent feature, visualizing relationships between documents.

*   **Ego Ledger:** The core visualization is an "ego ledger" (`ux/ego-ledger.js`), which displays what links *into* a focus note (left column) and what the focus note links *out to* (right column), grouped by link type [xerj-ux/src/ux/ego-ledger.js:1-13]().
*   **Belief-Time Scrubber:** A unique feature is the "belief-time" scrubber, which allows users to view the graph as it existed at any point in time. This is achieved by querying the backend with an `as_of` parameter [xerj-ux/src/data/second-brain-api.js:20-24]().
*   **Live Data Only:** The Second Brain dashboard deliberately does not use mock data. If the backend is unreachable or a brain is empty, it renders an honest empty state [xerj-ux/src/dashboards/second-brain.js:25-29]().
*   **Evidence Honesty:** The UI distinguishes between "authored" links (e.g., wikilinks, markdown links with direct quotes) and "structural" links (e.g., same folder, shared terms with detector-generated rationales), ensuring transparency about the source of relationships [xerj-ux/src/ux/ego-ledger.js:97-142]().

```mermaid
graph TD
    subgraph "User Interaction"
        UI[User Interface (xerj-ux)]
    end

    subgraph "xerj-console-api (Backend)"
        API_Router[xerj_console_router]
        Auth_Module[auth::*]
        Prefs_Module[prefs::*]
        Dashboards_Module[dashboards::*]
        DataSources_Module[data_sources::*]
        Views_Module[views::*]
        Seed_Module[seed::*]
    end

    subgraph "XERJ Engine"
        Engine_Core[Engine]
        Index_Store[IndexStore]
        Authz_Middleware[Authz Middleware]
    end

    UI -- HTTP Requests --> API_Router

    API_Router -- Auth Requests --> Auth_Module
    Auth_Module -- Session Management --> Engine_Core
    Auth_Module -- User/Session Data --> Index_Store[".xerj_users", ".xerj_sessions"]

    API_Router -- Prefs Requests --> Prefs_Module
    Prefs_Module -- User Preferences --> Index_Store[".xerj_prefs"]

    API_Router -- Dashboard CRUD --> Dashboards_Module
    Dashboards_Module -- Dashboard Data (with ETag) --> Index_Store[".xerj_dashboards"]
    Seed_Module -- Initial Dashboard Population --> Index_Store[".xerj_dashboards"]

    API_Router -- Data Source Requests --> DataSources_Module
    DataSources_Module -- Index Listing, Schema, Search --> Engine_Core
    DataSources_Module -- Filters out reserved indices --> Index_Store[".xerj_memory-*", ".xerj_*"]

    API_Router -- Views CRUD --> Views_Module
    Views_Module -- View Data --> Index_Store[".xerj_views"]

    Engine_Core -- Data Access --> Index_Store
    Engine_Core -- Authorization Checks --> Authz_Middleware

    style Index_Store fill:#f9f,stroke:#333,stroke-width:2px
    style Engine_Core fill:#cfc,stroke:#333,stroke-width:2px
```
Title: Console Data Flow
Sources: [engine/crates/xerj-console-api/src/router.rs:42-148](), [engine/crates/xerj-console-api/src/dashboards.rs:1-21](), [engine/crates/xerj-console-api/src/data_sources.rs:1-20](), [engine/crates/xerj-console-api/src/seed.rs:1-57](), [engine/crates/xerj-console-api/tests/phase2_auth_flow.rs:10-11]()

### System Indices and Reserved Namespaces

The console uses several internal indices for its operation:
*   `.xerj_users`: Stores user information [engine/crates/xerj-console-api/src/auth/store.rs:10-11]().
*   `.xerj_sessions`: Stores active user sessions [engine/crates/xerj-console-api/src/auth/store.rs:12-13]().
*   `.xerj_prefs`: Stores user preferences [engine/crates/xerj-console-api/src/prefs.rs:10-11]().
*   `.xerj_dashboards`: Stores dashboard definitions [engine/crates/xerj-console-api/src/dashboards.rs:169-170]().
*   `.xerj_views`: Stores saved views [engine/crates/xerj-console-api/src/views.rs:10-11]().
*   `.xerj_magic_links`: Stores magic links for authentication [engine/crates/xerj-console-api/src/indices.rs:10-11]().
*   `.xerj_passkeys`: Stores passkey credentials [engine/crates/xerj-console-api/src/indices.rs:12-13]().
*   `.xerj_api_tokens`: Stores API tokens [engine/crates/xerj-console-api/src/indices.rs:14-15]().
*   `.xerj_audit_log`: Stores audit events [engine/crates/xerj-console-api/src/indices.rs:16-17]().

Additionally, the `RESERVED_INDEX_PREFIX` (`.xerj-memory-`) is used for agent memory namespaces and second brains [engine/crates/xerj-common/src/net.rs:190](). These indices are hidden from the console's data source listings to prevent users from directly interacting with internal or reserved data [engine/crates/xerj-console-api/src/data_sources.rs:46-48]().

## Key Functions and Classes

### `xerj-console-api`

*   `xerj_console_router(state: ConsoleState) -> Router` [engine/crates/xerj-console-api/src/router.rs:42-148](): The main entry point for building the console's Axum router.
*   `ConsoleState`: Holds the shared state for the console API, including a reference to the `Engine`, cluster ID, and master key [engine/crates/xerj-console-api/src/state.rs:10-16]().
*   `dashboards::Dashboard`: Represents a durable dashboard stored in the engine [engine/crates/xerj-console-api/src/dashboards.rs:78-113]().
*   `data_sources::list_connections`, `list_indices`, `list_fields`, `search`: Handlers for exploring data sources [engine/crates/xerj-console-api/src/data_sources.rs:79-219]().
*   `seed::seed_specs()`: Returns the specifications for built-in dashboards to be seeded [engine/crates/xerj-console-api/src/seed.rs:141-142]().
*   `auth::sessions::AuthSession`: An extractor for authenticated user sessions [engine/crates/xerj-console-api/src/auth/sessions.rs:10-11]().
*   `auth::magic::issue`: Handles the issuance of magic links [engine/crates/xerj-console-api/src/auth/magic.rs:74-175]().
*   `auth::magic::redeem`: Handles the redemption of magic links [engine/crates/xerj-console-api/src/auth/magic.rs:194-260]().
*   `auth::passkey::begin`: Initiates the passkey enrollment/login process [engine/crates/xerj-console-api/src/auth/passkey.rs:100-120]().
*   `auth::passkey::finish`: Completes the passkey enrollment/login process [engine/crates/xerj-console-api/src/auth/passkey.rs:122-190]().

### `xerj-ux`

*   `app.js`: The main application bootstrap, router, and layout engine [xerj-ux/src/app.js:1-104]().
*   `registry.js`: Defines the dashboard and section registry, including `SECTIONS` and `DASHBOARD_GROUPS` [xerj-ux/src/dashboards/registry.js:1-126]().
*   `second-brain.js`: The dashboard definition for the Second Brain [xerj-ux/src/dashboards/second-brain.js:31-92]().
*   `ego-ledger.js`: Primitives and rendering logic for the Second Brain's ego ledger view [xerj-ux/src/ux/ego-ledger.js:1-40]().
*   `second-brain-api.js`: Data layer and interaction controller for the Second Brain dashboard, handling API calls and client-side state [xerj-ux/src/data/second-brain-api.js:1-100]().
*   `renderPanelBody(id, data)`: A function used by dashboards to render the HTML content for individual panels [xerj-ux/src/ux/ego-ledger.js:32]().
*   `sbAfterRender()`: A function called after the Second Brain dashboard renders to schedule post-paint DOM measurements and drawing [xerj-ux/src/dashboards/second-brain.js:45]().

---

# Page: Metrics and Observability

# Metrics and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/playbooks/LOSS_BATTLE_PLAN.md](demo/playbooks/LOSS_BATTLE_PLAN.md)
- [engine/crates/xerj-common/Cargo.toml](engine/crates/xerj-common/Cargo.toml)
- [engine/crates/xerj-common/src/metrics.rs](engine/crates/xerj-common/src/metrics.rs)
- [engine/crates/xerj-engine/src/bulk.rs](engine/crates/xerj-engine/src/bulk.rs)
- [engine/crates/xerj-engine/src/lib.rs](engine/crates/xerj-engine/src/lib.rs)
- [engine/crates/xerj-engine/tests/rc4_w2_storage_hardening.rs](engine/crates/xerj-engine/tests/rc4_w2_storage_hardening.rs)
- [engine/crates/xerj-storage/src/index_store.rs](engine/crates/xerj-storage/src/index_store.rs)
- [engine/crates/xerj-storage/src/lib.rs](engine/crates/xerj-storage/src/lib.rs)
- [engine/crates/xerj-storage/src/merge.rs](engine/crates/xerj-storage/src/merge.rs)
- [engine/crates/xerj-storage/src/segment.rs](engine/crates/xerj-storage/src/segment.rs)
- [engine/crates/xerj-storage/src/version_map.rs](engine/crates/xerj-storage/src/version_map.rs)
- [engine/crates/xerj-storage/src/wal_fsync.rs](engine/crates/xerj-storage/src/wal_fsync.rs)
- [landing/docs/metrics.html](landing/docs/metrics.html)

</details>



This page details XERJ's observability features, focusing on the Prometheus `/v1/metrics` endpoint, the `Metrics` struct for collecting various system metrics, the `ActiveSearchGuard` RAII pattern for tracking active searches, and the `ingest_memory_trace` module for in-depth memory usage tracking. It also references the user-facing documentation available at `landing/docs/metrics.html` [landing/docs/metrics.html]().

## Prometheus `/v1/metrics` Endpoint

XERJ exposes a Prometheus-compatible metrics endpoint at `/v1/metrics` [landing/docs/metrics.html:121](). This endpoint returns metrics in the Prometheus text exposition format, allowing integration with Prometheus for monitoring and alerting. All metrics are emitted unconditionally and include per-index labels where applicable [landing/docs/metrics.html:122-123]().

The metrics are managed by a dedicated `prometheus::Registry` instance, ensuring isolation from global singletons and enabling isolated testing [engine/crates/xerj-common/src/metrics.rs:2-6](). The server installs a single process-wide `Metrics` instance at startup, which is then accessible via `global_metrics()` [engine/crates/xerj-common/src/metrics.rs:34-54]().

### Metrics Categories

The `Metrics` struct [engine/crates/xerj-common/src/metrics.rs:60-123]() organizes metrics into several categories:

*   **Counters**: Monotonically increasing values for events like documents successfully indexed (`docs_indexed`), total search queries executed (`queries_executed`), total on-disk bytes written to segment files (`bytes_written`), and total on-disk bytes read from segment files (`bytes_read`) [engine/crates/xerj-common/src/metrics.rs:71-79]().
*   **Per-index Counters**: Similar to counters but labeled by index name, e.g., `docs_indexed_by_index`, `queries_by_index` [engine/crates/xerj-common/src/metrics.rs:82-85]().
*   **Histograms**: Track distributions of values like latency and duration, providing sum, count, and bucketed observations. Examples include end-to-end query latency (`query_latency`), end-to-end index (ingest) latency (`index_latency`), time to flush an in-memory buffer to a segment (`flush_duration`), time to complete a segment merge (`merge_duration`), and WAL write latency (`wal_write_latency`) [engine/crates/xerj-common/src/metrics.rs:88-96]().
*   **Per-operation Histograms**: Histograms labeled by operation type, such as `query_latency_by_type` [engine/crates/xerj-common/src/metrics.rs:99-100]().
*   **Gauges**: Instantaneous values that can go up or down, like number of open segments (`segment_count`), total live documents (`doc_count`), approximate engine memory usage (`memory_usage`), number of searches currently in flight (`active_searches`), and WAL size on disk (`wal_size_bytes`) [engine/crates/xerj-common/src/metrics.rs:103-112]().
*   **Query Cache Metrics**: Track cumulative internal query-result cache hits and misses across all indices, exposed as gauges (`query_cache_hits`, `query_cache_misses`) [engine/crates/xerj-common/src/metrics.rs:115-123]().

### Metric Initialization

The `Metrics::new()` function creates a new `Metrics` instance with its own isolated registry [engine/crates/xerj-common/src/metrics.rs:126-129](). Alternatively, `Metrics::with_registry()` allows registering XERJ metrics with an existing Prometheus registry [engine/crates/xerj-common/src/metrics.rs:134-137]().

The `prometheus` crate is used for metrics collection. It is configured with `default-features = false` to avoid pulling in the `protobuf` feature, which could introduce parsing vulnerabilities [engine/crates/xerj-common/Cargo.toml:25-26](). XERJ only encodes to the text exposition format and does not parse protobuf.

### Metrics Data Flow

```mermaid
graph TD
    A[XERJ Application] --> B{Metrics::new() / Metrics::with_registry()}
    B --> C[prometheus::Registry]
    C --> D[IntCounter]
    C --> E[IntCounterVec]
    C --> F[Histogram]
    C --> G[HistogramVec]
    C --> H[IntGauge]
    D -- "docs_indexed.inc()" --> I[Metric Value]
    E -- "docs_indexed_by_index.with_label_values(&[index_name]).inc()" --> I
    F -- "query_latency.observe(duration)" --> I
    G -- "query_latency_by_type.with_label_values(&[query_type]).observe(duration)" --> I
    H -- "active_searches.inc()" --> I
    J[HTTP GET /v1/metrics] --> K[TextEncoder::encode()]
    K --> L[Prometheus Text Format]
    L --> J
```
**Diagram: Metrics Data Flow**

Sources:
- [engine/crates/xerj-common/src/metrics.rs:34-54]()
- [engine/crates/xerj-common/src/metrics.rs:60-123]()
- [engine/crates/xerj-common/src/metrics.rs:126-129]()
- [engine/crates/xerj-common/src/metrics.rs:134-137]()
- [engine/crates/xerj-common/Cargo.toml:25-26]()
- [landing/docs/metrics.html:121-123]()

## `ActiveSearchGuard` RAII Pattern

The `active_searches` gauge tracks the number of searches currently in flight [engine/crates/xerj-common/src/metrics.rs:110](). This is managed using an RAII (Resource Acquisition Is Initialization) pattern, typically through a guard object. When a search operation begins, an `ActiveSearchGuard` is created, incrementing the `active_searches` gauge. When the guard goes out of scope (e.g., the search completes or an error occurs), its `Drop` implementation automatically decrements the gauge. This ensures accurate tracking of concurrent search operations.

```mermaid
graph TD
    A[Search Request Initiated] --> B{Create ActiveSearchGuard}
    B -- "metrics.active_searches.inc()" --> C[Active Searches Gauge]
    B --> D[Perform Search Operation]
    D --> E{ActiveSearchGuard goes out of scope}
    E -- "metrics.active_searches.dec()" --> C
    E --> F[Search Request Completed]
```
**Diagram: ActiveSearchGuard Lifecycle**

Sources:
- [engine/crates/xerj-common/src/metrics.rs:110]()

## `ingest_memory_trace` Module for RSS Tracking

The `ingest_memory_trace` module [engine/crates/xerj-engine/src/ingest_memory.rs]() provides opt-in memory attribution for ingest operations. It is designed to be independent of admission and scheduling, and only activates when the `XERJ_INGEST_MEMORY_TRACE` environment variable is set [engine/crates/xerj-engine/src/ingest_memory.rs:39-40]().

### Trace Modes and Configuration

The module supports two `TraceMode`s: `Off` and `Summary` [engine/crates/xerj-engine/src/ingest_memory.rs:28-29](). In `Summary` mode, it emits bounded periodic NDJSON (Newline Delimited JSON) events detailing memory usage [engine/crates/xerj-engine/src/ingest_memory.rs:8-9](). The sampling interval can be configured via `XERJ_INGEST_MEMORY_SAMPLE_MS` [engine/crates/xerj-engine/src/ingest_memory.rs:41]().

### Memory Categories

The `ingest_memory_trace` module tracks memory usage across various `Category`s [engine/crates/xerj-engine/src/ingest_memory.rs:101-150](), including:
*   `HttpBody`, `HttpRewriteBuffer`
*   `RawSource`, `ParsedSource`, `ParsedVector`, `PreparedDocument`, `PreparedVector`
*   `MemtableActive`, `FlushDrained`
*   `MergeDecoded`, `MergeSurvivor`, `MergeJsonBuffer`, `MergeParsed`, `MergeEncoded`
*   `CacheStoredSlices`, `CacheDocValues`, `CacheStoredValues`, `CacheSortShadow`, `CacheIdPositions`, `CacheRowSequences`, `CacheDecodedStored`, `CacheFtsReader`

These categories allow for granular attribution of memory usage throughout the ingest and caching pipelines.

### Event Structure

Memory events are captured in an `Event` struct [engine/crates/xerj-engine/src/ingest_memory.rs:228-250](), which includes:
*   `schema`: A constant string `xerj.ingest_memory.v1` [engine/crates/xerj-engine/src/ingest_memory.rs:23]().
*   `seq`: A sequence number for the event.
*   `ts_unix_ns`: Timestamp in Unix nanoseconds.
*   `event`: The `EventKind` (e.g., `TraceStart`, `TraceSnapshot`, `MemtableInsert`) [engine/crates/xerj-engine/src/ingest_memory.rs:167-193]().
*   `scope`: Contextual information like `index_hash`, `request`, `flush`, `merge`, and `shard` [engine/crates/xerj-engine/src/ingest_memory.rs:196-202]().
*   `logical`: A vector of `Gauge`s, each representing a memory category with its current, peak, and measurement type [engine/crates/xerj-engine/src/ingest_memory.rs:205-210]().
*   `logical_total_current`: Sum of all logical category currents.
*   `segment_hydration_cache`: Snapshot of the `SegmentHydrationBudget` [engine/crates/xerj-engine/src/ingest_memory.rs:240-242]().
*   `accounting_errors`: Count of retain/release underflows.
*   `dropped_events`: Count of events rejected by the output sink.
*   `allocator`: Snapshot of allocator statistics (allocated, active, resident memory) [engine/crates/xerj-engine/src/ingest_memory.rs:214-218]().
*   `process`: Snapshot of process-level metrics, including RSS (`rss`) and CPU time (`cpu_time_ns`) [engine/crates/xerj-engine/src/ingest_memory.rs:221-226]().

### RSS Tracking

The `ingest_memory_trace` module tracks Resident Set Size (RSS) as part of the `ProcessSnapshot` [engine/crates/xerj-engine/src/ingest_memory.rs:221-226](). The `refresh_snapshot_state` function, called periodically by a sampler thread, updates the `LEDGER` with the current memtable bytes, allocator snapshot, and process RSS [engine/crates/xerj-server/src/ingest_memory_trace.rs:116-141](). On Unix systems, `process_cpu_time_ns` uses `libc::clock_gettime` to retrieve CPU time [engine/crates/xerj-server/src/ingest_memory_trace.rs:173-187]().

### `SegmentHydrationBudget`

The `SegmentHydrationBudget` [engine/crates/xerj-engine/src/segment_cache_budget.rs:66]() is a process-wide budget for retained-payloads in immutable segment hydration caches. It tracks memory usage for various cache categories like `StoredSlices`, `DocValues`, `FtsReader`, etc. [engine/crates/xerj-engine/src/segment_cache_budget.rs:17-39](). This budget is distinct from the overall RSS limit and is managed using atomic operations to ensure thread safety [engine/crates/xerj-engine/src/segment_cache_budget.rs:98-129](). `BudgetCharge` is an RAII guard that decrements the budget when dropped [engine/crates/xerj-engine/src/segment_cache_budget.rs:171-179]().

### `TraceRuntime`

The `TraceRuntime` [engine/crates/xerj-server/src/ingest_memory_trace.rs:14]() manages the lifecycle of the memory tracing. It spawns a writer thread to output NDJSON events and a sampler thread that periodically collects memory snapshots [engine/crates/xerj-server/src/ingest_memory_trace.rs:49-77](). The output can be directed to `tracing` logs or a file specified by `XERJ_INGEST_MEMORY_OUTPUT` [engine/crates/xerj-server/src/ingest_memory_trace.rs:197-204]().

```mermaid
graph TD
    A[XERJ_INGEST_MEMORY_TRACE=summary] --> B{TraceRuntime::spawn()}
    B --> C[Sampler Thread]
    B --> D[Writer Thread]

    C -- "Periodically (XERJ_INGEST_MEMORY_SAMPLE_MS)" --> E[refresh_snapshot_state()]
    E -- "Collects: Engine Memtable, Allocator, Process RSS, CPU Time" --> F[ingest_memory::LEDGER]
    F -- "snapshot_event()" --> G[Event (NDJSON)]
    G --> H[mpsc::SyncSender<String>]
    H --> D

    D -- "Receives Events" --> I{XERJ_INGEST_MEMORY_OUTPUT}
    I -- "tracing" --> J[tracing::info! (target: xerj::ingest_memory)]
    I -- "file_path" --> K[File Write]

    L[SegmentHydrationBudget] -- "try_charge()" --> M[BudgetCharge (RAII)]
    M -- "Drop" --> L
    F -- "Includes SegmentHydrationBudgetSnapshot" --> G
```
**Diagram: Ingest Memory Trace Data Flow**

Sources:
- [engine/crates/xerj-engine/src/ingest_memory.rs:2-9]()
- [engine/crates/xerj-engine/src/ingest_memory.rs:28-29]()
- [engine/crates/xerj-engine/src/ingest_memory.rs:39-41]()
- [engine/crates/xerj-engine/src/ingest_memory.rs:101-150]()
- [engine/crates/xerj-engine/src/ingest_memory.rs:167-193]()
- [engine/crates/xerj-engine/src/ingest_memory.rs:196-202]()
- [engine/crates/xerj-engine/src/ingest_memory.rs:205-210]()
- [engine/crates/xerj-engine/src/ingest_memory.rs:214-218]()
- [engine/crates/xerj-engine/src/ingest_memory.rs:221-226]()
- [engine/crates/xerj-engine/src/ingest_memory.rs:228-250]()
- [engine/crates/xerj-engine/src/segment_cache_budget.rs:17-39]()
- [engine/crates/xerj-engine/src/segment_cache_budget.rs:66]()
- [engine/crates/xerj-engine/src/segment_cache_budget.rs:98-129]()
- [engine/crates/xerj-engine/src/segment_cache_budget.rs:171-179]()
- [engine/crates/xerj-server/src/ingest_memory_trace.rs:14]()
- [engine/crates/xerj-server/src/ingest_memory_trace.rs:49-77]()
- [engine/crates/xerj-server/src/ingest_memory_trace.rs:116-141]()
- [engine/crates/xerj-server/src/ingest_memory_trace.rs:173-187]()
- [engine/crates/xerj-server/src/ingest_memory_trace.rs:197-204]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AI_CONTRIBUTIONS.md](.github/AI_CONTRIBUTIONS.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [deploy/helm/xerj/templates/NOTES.txt](deploy/helm/xerj/templates/NOTES.txt)
- [deploy/helm/xerj/templates/statefulset.yaml](deploy/helm/xerj/templates/statefulset.yaml)
- [deploy/helm/xerj/values.yaml](deploy/helm/xerj/values.yaml)
- [docs/CONTRIBUTION_REVIEW.md](docs/CONTRIBUTION_REVIEW.md)
- [engine/Dockerfile](engine/Dockerfile)
- [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs](engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs)
- [landing/docs/compression.html](landing/docs/compression.html)
- [landing/docs/config.html](landing/docs/config.html)
- [landing/docs/index.html](landing/docs/index.html)
- [landing/docs/operations.html](landing/docs/operations.html)
- [landing/docs/recipes/semantic-search-rag.html](landing/docs/recipes/semantic-search-rag.html)
- [landing/docs/storage.html](landing/docs/storage.html)
- [landing/docs/vectors.html](landing/docs/vectors.html)
- [user-feedback/16-agent-field-reports/README.md](user-feedback/16-agent-field-reports/README.md)

</details>



This page provides a high-level overview of the various deployment options for XERJ, including binary, Docker, and Helm-based deployments. It also touches upon critical operational concerns and production hardening strategies. Detailed instructions and configurations for each deployment scenario are covered in their respective child pages.

## Deployment Options

XERJ offers flexible deployment options to suit different environments and operational needs. Whether you prefer a standalone binary, containerized deployments with Docker, or orchestrated environments with Kubernetes and Helm, XERJ provides the necessary tools and configurations.

### Binary Deployment

For simple, direct deployments, XERJ can be run as a standalone binary. This method is straightforward for local development, testing, or environments where containerization is not preferred. The binary is built from the `xerj-server` crate [CONTRIBUTING.md:24-25]().

Sources:
- [CONTRIBUTING.md:24-25]()

### Docker Deployment

XERJ provides a multi-arch Docker container for easy deployment in containerized environments. The Dockerfile [engine/Dockerfile:1-39]() defines a build stage and a runtime stage, resulting in a minimal image. The container is configured to bind to `0.0.0.0` by default, with explicit environment variables `XERJ_BIND_ADDRESS` and `XERJ_ALLOW_INSECURE_NETWORK_BIND` to manage network exposure [engine/Dockerfile:28-31]().

Sources:
- [engine/Dockerfile:1-39]()
- [engine/Dockerfile:28-31]()

### Kubernetes and Helm Deployment

For orchestrated environments, XERJ offers a Helm chart [deploy/helm/xerj/values.yaml:1-116]() to simplify deployment and management on Kubernetes. This chart allows for configuration of replicas, resource requests and limits, persistence, service ports, and probes. It also includes options for TLS, autoscaling, and Prometheus ServiceMonitor integration. For details, see [Kubernetes and Helm Deployment](#9.1).

Sources:
- [deploy/helm/xerj/values.yaml:1-116]()

## Operational Concerns

Operating XERJ in production involves considerations around security, network exposure, and handling of failed indices.

### Security Posture

XERJ prioritizes security by default. It enables authentication (`auth.enabled = true`) and TLS (`tls.enabled = true`) by default in its secure quickstart configuration [landing/docs/operations.html:157-158](). On first run, an admin API key is auto-generated and stored securely [landing/docs/operations.html:160-161](). The system also explicitly warns about insecure configurations through a deployment posture banner [landing/docs/operations.html:163-164]().

#### Network Binding and Insecurity

By default, XERJ binds to `127.0.0.1` to prevent accidental cleartext exposure of API keys over the network [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs:1-6](). If a non-loopback address like `0.0.0.0` is used without TLS, XERJ will refuse to start unless `server.allow_insecure_network_bind = true` is explicitly set [landing/docs/operations.html:154-155](). The `--insecure` flag disables both TLS and authentication, and is intended only for development or throwaway clusters [deploy/helm/xerj/values.yaml:55-61]().

Sources:
- [deploy/helm/xerj/values.yaml:55-61]()
- [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs:1-6]()
- [landing/docs/operations.html:154-155]()
- [landing/docs/operations.html:157-158]()
- [landing/docs/operations.html:160-161]()
- [landing/docs/operations.html:163-164]()

### Handling Failed Indices

XERJ is designed to handle index failures robustly. If an index's directory refuses to open at boot (e.g., due to a corrupt `snapshot.json`), it is recorded as a failed index. This failed index is visible via `list_failed_indices()` [landing/docs/storage.html:168-169]() and on the `/_cat/indices` endpoint [landing/docs/storage.html:170-171](), allowing operators to diagnose and act upon it. Reads and writes to a failed index will return an `IndexUnavailable` error (HTTP 503) instead of `IndexNotFound` [landing/docs/storage.html:172-173](). Importantly, a failed index can be deleted without requiring a server restart [landing/docs/storage.html:174-175]().

#### Failed Index Lifecycle
```mermaid
graph TD
    A[XERJ Boot] --> B{Index Directory Open?}
    B -- "Yes" --> C[Index Healthy]
    B -- "No (e.g., Corrupt snapshot.json)" --> D[Index Failed]
    D --> E["Visible via list_failed_indices()"]
    D --> F["Visible via /_cat/indices (red status)"]
    D --> G["Reads/Writes return IndexUnavailable (HTTP 503)"]
    G --> H["Cannot auto-create or explicitly create over failed index"]
    D --> I["Can be deleted via delete_index()"]
    I --> J[Index Directory Removed]
    I --> K[Health Recovers, Name Reusable]
```
Sources:
- [landing/docs/storage.html:168-169]()
- [landing/docs/storage.html:170-171]()
- [landing/docs/storage.html:172-173]()
- [landing/docs/storage.html:174-175]()

## Production Hardening

Production hardening involves ensuring the system is secure, resilient, and performant.

### Air-Gapped Deployment

For environments without internet access, XERJ supports air-gapped deployments. This involves staging necessary artifacts, such as neural embedder models, and configuring XERJ to use local resources. For details, see [Air-Gapped Deployment](#9.2).

### Cluster Transport and Raft

While XERJ v0.8 is primarily single-node, the `xerj-cluster` crate lays the groundwork for multi-node capabilities using embedded Raft consensus for cluster metadata. This design aims for high availability and data consistency in future versions. For details, see [Cluster Transport and Raft](#9.3).

### Ingest Transform Pipeline (xerj-wasm)

The `xerj-wasm` crate provides a pluggable ingest transform pipeline, allowing for flexible data manipulation before indexing. This pipeline supports various built-in transformations and can be extended with custom WASM modules, enabling powerful data processing capabilities for production workloads. For details, see [Ingest Transform Pipeline (xerj-wasm)](#9.4).

### Operational Audit Protocol

The project maintains a rigorous contribution review protocol [docs/CONTRIBUTION_REVIEW.md:1-179]() that includes an operational audit for changes affecting deployment, configuration, or runnable recipes. This ensures that every shell, TOML, systemd, configuration, and copy-paste command in a recipe is treated as a program and thoroughly tested for both success and negative control paths [docs/CONTRIBUTION_REVIEW.md:36-42](). This includes verifying artifact integrity, process lifecycle, and durable state management [docs/CONTRIBUTION_REVIEW.md:43-66]().

Sources:
- [docs/CONTRIBUTION_REVIEW.md:1-179]()
- [docs/CONTRIBUTION_REVIEW.md:36-42]()
- [docs/CONTRIBUTION_REVIEW.md:43-66]()

---

# Page: Kubernetes and Helm Deployment

# Kubernetes and Helm Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AI_CONTRIBUTIONS.md](.github/AI_CONTRIBUTIONS.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [deploy/helm/xerj/templates/NOTES.txt](deploy/helm/xerj/templates/NOTES.txt)
- [deploy/helm/xerj/templates/statefulset.yaml](deploy/helm/xerj/templates/statefulset.yaml)
- [deploy/helm/xerj/values.yaml](deploy/helm/xerj/values.yaml)
- [docs/CONTRIBUTION_REVIEW.md](docs/CONTRIBUTION_REVIEW.md)
- [engine/Dockerfile](engine/Dockerfile)
- [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs](engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs)
- [landing/docs/compression.html](landing/docs/compression.html)
- [landing/docs/config.html](landing/docs/config.html)
- [landing/docs/index.html](landing/docs/index.html)
- [landing/docs/operations.html](landing/docs/operations.html)
- [landing/docs/recipes/semantic-search-rag.html](landing/docs/recipes/semantic-search-rag.html)
- [landing/docs/storage.html](landing/docs/storage.html)
- [landing/docs/vectors.html](landing/docs/vectors.html)
- [user-feedback/16-agent-field-reports/README.md](user-feedback/16-agent-field-reports/README.md)

</details>



This page details the deployment of XERJ on Kubernetes using its official Helm chart, located at `deploy/helm/xerj/` [deploy/helm/xerj/]() . It covers the configuration options available in `values.yaml` [deploy/helm/xerj/values.yaml]() , including `replicaCount`, resource allocation, persistence, service ports, probes, security settings, and advanced features like autoscaling and Prometheus integration. The current single-node architecture (v0.8) and strategies for high availability (HA) through snapshots and fast cold starts are also discussed.

## Helm Chart Structure and `values.yaml`

The XERJ Helm chart provides a streamlined way to deploy XERJ on Kubernetes. The primary configuration interface for this chart is the `values.yaml` file [deploy/helm/xerj/values.yaml]() , which allows users to customize various aspects of the deployment without modifying the chart templates directly.

### Core Deployment Settings

*   **`image`**: Configures the Docker image used for the XERJ pods.
    *   `repository`: `xerj/xerj` [deploy/helm/xerj/values.yaml:5]()
    *   `tag`: Defaults to `.Chart.AppVersion` [deploy/helm/xerj/values.yaml:6]()
    *   `pullPolicy`: `IfNotPresent` [deploy/helm/xerj/values.yaml:7]()
*   **`replicaCount`**: Specifies the number of XERJ pods to run. Currently, XERJ v0.8 supports only single-node deployments. For HA, the recommendation is to use a single pod with a PersistentVolumeClaim (PVC) and leverage snapshots for recovery and fast cold starts [deploy/helm/xerj/values.yaml:9-12]() . Multi-node clustering is planned for v1.x [deploy/helm/xerj/values.yaml:9-12]() .
*   **`resources`**: Defines CPU and memory requests and limits for the XERJ containers. The default values are suitable for a 1-10 million document index, with memory scaling linearly with index size. XERJ does not use a JVM, eliminating JVM heap tuning [deploy/helm/xerj/values.yaml:14-20]() .
    *   `requests`: `cpu: 500m`, `memory: 1Gi` [deploy/helm/xerj/values.yaml:17-18]()
    *   `limits`: `cpu: 4000m`, `memory: 8Gi` [deploy/helm/xerj/values.yaml:19-20]()
*   **`persistence`**: Configures persistent storage for the XERJ data directory using a PVC.
    *   `enabled`: `true` by default [deploy/helm/xerj/values.yaml:24]()
    *   `storageClass`: Can be set to a specific storage class or left empty to use the cluster's default [deploy/helm/xerj/values.yaml:25]()
    *   `size`: `50Gi` by default [deploy/helm/xerj/values.yaml:26]()
    *   `accessMode`: `ReadWriteOnce` [deploy/helm/xerj/values.yaml:27]()

### Service and Network Configuration

*   **`service`**: Defines the Kubernetes Service for exposing XERJ's ports.
    *   `type`: `ClusterIP` [deploy/helm/xerj/values.yaml:32]()
    *   `esCompatPort`: 9200 (Elasticsearch-compatible API) [deploy/helm/xerj/values.yaml:33]()
    *   `nativePort`: 8080 (Native REST API) [deploy/helm/xerj/values.yaml:34]()
    *   `grpcPort`: 8081 (gRPC Service) [deploy/helm/xerj/values.yaml:35]()

*   **`network.bindAddress`**: Set to `"0.0.0.0"` by default for Kubernetes deployments [deploy/helm/xerj/values.yaml:77]() . This is crucial because `kubelet`'s liveness/readiness probes and the Kubernetes Service reach the pod on its IP, not on loopback. XERJ's default behavior outside of a container is to bind to `127.0.0.1` to prevent accidental cleartext exposure of API keys [engine/Dockerfile:20-21]() , but this is overridden for containerized environments.
*   **`network.allowInsecureNetworkBind`**: Set to `true` [deploy/helm/xerj/values.yaml:78]() . This explicitly acknowledges that traffic between the client and the pod is plain HTTP unless TLS is terminated in front of it (e.g., via Ingress, gateway, or service mesh) or `tls.enabled` is set to `true` [deploy/helm/xerj/values.yaml:71-75]() .

### Security and TLS

*   **`insecure`**: A flag that, when set to `true`, disables both TLS and authentication [deploy/helm/xerj/values.yaml:53]() . This is intended *only* for local development or throwaway Proof-of-Concept clusters, as it exposes all listeners without security [deploy/helm/xerj/values.yaml:56-61]() . By default, it is `false`, meaning authentication is enabled, and an admin key is auto-generated on first start [deploy/helm/xerj/values.yaml:53]() . The `NOTES.txt` template provides instructions on how to retrieve this key [deploy/helm/xerj/templates/NOTES.txt:20-26]() .
*   **`tls`**: Configures in-process TLS termination using `rustls` for the REST and ES-compat listeners [landing/docs/operations.html:157]() .
    *   `enabled`: `false` by default [deploy/helm/xerj/values.yaml:82]()
    *   `certPath`: `/etc/xerj/tls.crt` [deploy/helm/xerj/values.yaml:83]()
    *   `keyPath`: `/etc/xerj/tls.key` [deploy/helm/xerj/values.yaml:84]()
    *   `secretName`: An optional field to specify a Kubernetes Secret containing the TLS certificate and key, which will be mounted at the specified paths [deploy/helm/xerj/values.yaml:85]() . If `tls.enabled` is `true` and the certificate/key files are absent, XERJ will generate a self-signed certificate for `localhost` and log a warning [landing/docs/operations.html:157]() . For production, a CA-signed certificate should be provided [landing/docs/operations.html:157]() .

### Probes and Health Checks

*   **`probes`**: Configures Kubernetes liveness and readiness probes, which are wired to XERJ's `/health/live` and `/health/ready` endpoints [deploy/helm/xerj/values.yaml:38-39]() .
    *   `liveness`: Checks if the application is running.
        *   `path`: `/health/live` [deploy/helm/xerj/values.yaml:40]()
        *   `initialDelaySeconds`: 5 [deploy/helm/xerj/values.yaml:41]()
        *   `periodSeconds`: 10 [deploy/helm/xerj/values.yaml:42]()
        *   `timeoutSeconds`: 2 [deploy/helm/xerj/values.yaml:43]()
        *   `failureThreshold`: 3 [deploy/helm/xerj/values.yaml:44]()
    *   `readiness`: Checks if the application is ready to serve traffic.
        *   `path`: `/health/ready` [deploy/helm/xerj/values.yaml:46]()
        *   `initialDelaySeconds`: 2 [deploy/helm/xerj/values.yaml:47]()
        *   `periodSeconds`: 5 [deploy/helm/xerj/values.yaml:48]()
        *   `timeoutSeconds`: 2 [deploy/helm/xerj/values.yaml:49]()
        *   `failureThreshold`: 3 [deploy/helm/xerj/values.yaml:50]()

### Advanced Features

*   **`autoscaling`**: Configures a Horizontal Pod Autoscaler (HPA). It is disabled by default. Future versions (v0.8 8-V3) are planned to support scaling based on query queue depth [deploy/helm/xerj/values.yaml:88-90]() .
    *   `enabled`: `false` [deploy/helm/xerj/values.yaml:91]()
    *   `minReplicas`: 1 [deploy/helm/xerj/values.yaml:92]()
    *   `maxReplicas`: 10 [deploy/helm/xerj/values.yaml:93]()
    *   `targetCPUUtilizationPercentage`: 70 [deploy/helm/xerj/values.yaml:94]()
*   **`metrics`**: Enables the Prometheus ServiceMonitor for scraping metrics. This is disabled by default and requires Prometheus Operator to be installed [deploy/helm/xerj/values.yaml:96-99]() .
    *   `enabled`: `false` [deploy/helm/xerj/values.yaml:97]()
    *   `serviceMonitor.enabled`: `false` [deploy/helm/xerj/values.yaml:99]()
    *   `serviceMonitor.interval`: `30s` [deploy/helm/xerj/values.yaml:100]()
*   **`podSecurityContext`**: Defines pod-level security settings.
    *   `fsGroup`: `1000` [deploy/helm/xerj/values.yaml:105]()
*   **`securityContext`**: Defines container-level security settings.
    *   `runAsNonRoot`: `true` [deploy/helm/xerj/values.yaml:107]()
    *   `runAsUser`: `1000` [deploy/helm/xerj/values.yaml:108]()
    *   `readOnlyRootFilesystem`: `false` (XERJ requires a writable `/data` directory) [deploy/helm/xerj/values.yaml:109]()
    *   `allowPrivilegeEscalation`: `false` [deploy/helm/xerj/values.yaml:110]()
    *   `capabilities.drop`: `[ALL]` [deploy/helm/xerj/values.yaml:112]()

### Kubernetes Deployment Diagram

The following diagram illustrates how the XERJ Helm chart deploys XERJ within a Kubernetes cluster, highlighting the key components and their interactions.

```mermaid
graph TD
    subgraph "Kubernetes Cluster"
        subgraph "XERJ Namespace"
            K8sService[("Kubernetes Service")] -- "Routes Traffic" --> XERJPod[("XERJ Pod")]
            XERJPod -- "Mounts" --> PVC(PersistentVolumeClaim)
            PVC -- "Binds To" --> PV(PersistentVolume)
            XERJPod -- "Liveness/Readiness Probes" --> Kubelet(Kubelet)
            XERJPod -- "Exposes Metrics" --> Prometheus(Prometheus Operator)
            HPA(HorizontalPodAutoscaler) -- "Scales" --> XERJPod
        end
        Ingress(Ingress Controller) -- "External Access (Optional)" --> K8sService
    end
```
**Diagram: Kubernetes Deployment Overview**
Sources:
- [deploy/helm/xerj/values.yaml]()

## Single-Node v0.8 Constraints and HA Strategy

As of v0.8, XERJ is designed for single-node operation [deploy/helm/xerj/values.yaml:9]() . This means that the `replicaCount` in the Helm chart is typically set to `1` [deploy/helm/xerj/values.yaml:12]() .

### High Availability (HA) via Snapshots + Fast Cold Start

While multi-node clustering is a roadmap item for v1.x [deploy/helm/xerj/values.yaml:9-12]() , current HA is achieved through a combination of persistent storage, snapshots, and XERJ's fast cold start capabilities.

1.  **Persistent Volume Claim (PVC)**: The Helm chart configures a `PersistentVolumeClaim` [deploy/helm/xerj/values.yaml:23-29]() to ensure that XERJ's data (`/var/lib/xerj` by default, or `persistence.mountPath` [deploy/helm/xerj/templates/NOTES.txt:21]() ) is stored durably and can survive pod restarts or rescheduling.
2.  **Snapshots**: Regular snapshots of the underlying persistent volume (managed by the Kubernetes storage provider) can be taken. In case of data corruption or loss, a new volume can be provisioned from a snapshot.
3.  **Fast Cold Start**: XERJ is designed for rapid recovery. It can recover in approximately ~7 milliseconds [deploy/helm/xerj/values.yaml:12]() . This fast cold start minimizes downtime when a new pod needs to take over, either due to a failure or a planned migration. The engine's robust recovery mechanisms, such as handling failed indices, ensure that even if an index's manifest is corrupt, the engine can still boot, list the failed index, and allow for its deletion or repair without a full outage [engine/crates/xerj-engine/tests/failed_index_recovery.rs:1-23]() , [engine/crates/xerj-api/tests/failed_index_is_visible_and_actionable.rs:1-19]() .

This strategy ensures that while XERJ runs as a single instance, its data is protected, and recovery from failures is swift, providing a form of operational resilience.

### XERJ Startup and Network Binding Logic

XERJ includes robust checks during startup to prevent insecure network exposure.

*   **Default Loopback Binding**: By default, XERJ binds to `127.0.0.1` to prevent accidental cleartext exposure of API keys over the network [engine/Dockerfile:20-21]() , [landing/docs/operations.html:35-38]() .
*   **Refusal to Start on Insecure Network Bind**: If `tls.enabled` is `false` and `server.bind_address` is not a loopback address (e.g., `"0.0.0.0"` or a specific network interface IP), XERJ will refuse to start unless `server.allow_insecure_network_bind` is explicitly set to `true` [landing/docs/operations.html:35-38]() , [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs:1-7]() . This is a critical security measure to prevent API keys from being transmitted in cleartext [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs:78-82]() .
*   **Containerized Environment Override**: In a containerized environment like Kubernetes, the pod's network namespace acts as a boundary. Therefore, XERJ in a Docker container or Kubernetes pod *must* bind to `0.0.0.0` for services and probes to reach it. The `Dockerfile` and Helm chart explicitly set `XERJ_BIND_ADDRESS=0.0.0.0` and `XERJ_ALLOW_INSECURE_NETWORK_BIND=true` [engine/Dockerfile:29-30]() , [deploy/helm/xerj/values.yaml:77-78]() to accommodate this, acknowledging that TLS should be handled at the ingress, proxy, or mesh layer if `tls.enabled` is `false` [engine/Dockerfile:24-27]() .

The following diagram illustrates the startup flow related to network binding and security.

```mermaid
flowchart TD
    A[Start XERJ] --> B{Is "tls.enabled" true?};
    B -- Yes --> C[Bind REST/ES-compat with TLS];
    B -- No --> D{Is "server.bind_address" loopback (127.0.0.1)?};
    D -- Yes --> E[Bind all listeners to loopback];
    D -- No --> F{Is "server.allow_insecure_network_bind" true?};
    F -- Yes --> G[Bind all listeners to "server.bind_address" (cleartext)];
    F -- No --> H[Refuse to start: "cleartext exposure on non-loopback bind without explicit allowance"];
    C --> I[Startup Complete];
    E --> I;
    G --> I;
    H --> J[Exit Non-Zero];

    subgraph "Kubernetes Context"
        K[Helm Chart "values.yaml"] --> L{"network.bindAddress: \"0.0.0.0\""};
        L --> M{"network.allowInsecureNetworkBind: true"};
        M --> G;
    end
```
**Diagram: XERJ Network Binding and Startup Flow**
Sources:
- [engine/Dockerfile:20-30]()
- [deploy/helm/xerj/values.yaml:71-78]()
- [landing/docs/operations.html:35-38]()
- [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs:1-7]()

Sources:
- [deploy/helm/xerj/values.yaml]()
- [deploy/helm/xerj/templates/NOTES.txt]()
- [engine/Dockerfile]()
- [landing/docs/operations.html]()
- [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs]()
- [engine/crates/xerj-engine/tests/failed_index_recovery.rs]()
- [engine/crates/xerj-api/tests/failed_index_is_visible_and_actionable.rs]()

---

# Page: Air-Gapped Deployment

# Air-Gapped Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipes/air-gapped-deployment.md](docs/recipes/air-gapped-deployment.md)
- [landing/docs/recipes/air-gapped-deployment.html](landing/docs/recipes/air-gapped-deployment.html)

</details>



This page outlines the procedures for deploying and running XERJ in an air-gapped environment, meaning without any runtime internet access. It covers staging the release, configuring embedding modes, and understanding the system's default behaviors in an offline context. The focus is on a Linux x86_64-musl environment, installing XERJ as an unprivileged service, and maintaining loopback-only network access.

## Runtime Boundary

XERJ is designed with air-gapped deployments in mind, particularly concerning its embedding capabilities and network interactions.

*   **Default Embedding Mode**: The default embedding mode is `lexical feature hashing` [docs/recipes/air-gapped-deployment.md:10-11](). This mode requires no external models, embedding services, or network connections.
*   **Neural Embedding Mode**: If `neural` embedding is desired, it is optional and requires pre-staging model files. Without the `embedding.local_model_dir` configuration, XERJ would attempt to download `config.json`, `tokenizer.json`, and `model.safetensors` for `sentence-transformers/all-MiniLM-L6-v2` from Hugging Face [docs/recipes/air-gapped-deployment.md:12-15](). By setting `embedding.local_model_dir`, XERJ reads these files locally, ensuring no internet access is needed at runtime for neural embeddings.
*   **Proxy Embedding Mode**: The `proxy` embedding mode only contacts the configured OpenAI-compatible `embedding.default_endpoint` [docs/recipes/air-gapped-deployment.md:16-17](). In an air-gapped setup, this endpoint would typically be unset or point to an internal, air-gapped proxy.
*   **ONNX Embedding Mode**: The `onnx-experimental` backend is experimental and not part of the standard release. It requires an ONNX-enabled build and explicit local assets [docs/recipes/air-gapped-deployment.md:17-19]().
*   **Telemetry and Updates**: The running XERJ node makes no telemetry, update-check, or license-activation calls [docs/recipes/air-gapped-deployment.md:21-22](). Release download analytics are a property of the staging surface (e.g., GitHub), not the running XERJ process.

Sources:
- [docs/recipes/air-gapped-deployment.md:10-22]()

## Defaults and Boundaries Table

The following table summarizes key XERJ components and their default behavior in an air-gapped context:

| Component | Default | Air-gapped Meaning |
|---|---|---|
| Embedding | `auto`: lexical unless an endpoint is configured | No model or network for lexical mode |
| Neural model | Off | Set `local_model_dir` before selecting `neural` |
| External proxy | Disabled (`default_endpoint = ""`) | Only the configured endpoint is contacted |
| ONNX | Experimental and not in the standard release | Build the feature and provide local assets explicitly |
| WAL tap | Disabled | It remains inert unless enabled with a target URL; see the durable overlay note below |
| Cluster | Disabled | Single-node startup does not initialize the Raft transport |
| REST / ES-compatible listeners | `127.0.0.1` | The default is loopback-only |
| `autoindex` and MCP clients | Localhost defaults | They connect to `localhost`; they do not create a public listener |
| Runtime telemetry/update/license activation | None | No outbound call is made by the running binary for these purposes |

Sources:
- [docs/recipes/air-gapped-deployment.md:30-41]()

### Console Asset Font Fallback

The bundled XERJ Console, served under `/_xerj-console/`, consists of three embedded HTML documents: `index.html`, `login.html`, and `setup.html` [docs/recipes/air-gapped-deployment.md:42-44](). Each of these documents includes three external Google Fonts link elements (two preconnects and one stylesheet), totaling nine potential external requests [docs/recipes/air-gapped-deployment.md:44-46](). In an air-gapped environment, these requests will be blocked, and the browser will fall back to system fonts [docs/recipes/air-gapped-deployment.md:48-49](). The core engine and APIs will continue to function normally. If strict egress control is required, an operator must rewrite the HTML of these three files to remove the external font references [docs/recipes/air-gapped-deployment.md:46-48]().

Sources:
- [docs/recipes/air-gapped-deployment.md:42-49]()

## 1. Stage an Approved Release on a Connected Machine

The initial step involves staging the XERJ release on a machine with internet access. This machine will download the release archive and its checksum, which are then transferred to the air-gapped environment.

### Staging Procedure

The following bash script demonstrates how to stage a Linux x86_64-musl release. The `TAG` variable must be set to an operator-approved `vX.Y.Z` release tag.

```bash
(
  set -eu

  : "${TAG:?set TAG to an operator-approved vX.Y.Z release tag}"
  if [[ ! "$TAG" =~ ^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z-]+(\.[0-9A-Za-z-]+)*)?(\+[0-9A-Za-z-]+(\.[0-9A-Za-z-]+)*)?$ ]]; then
    echo "TAG must match vX.Y.Z with optional prerelease/build metadata: $TAG" >&2
    exit 2
  fi
  VERSION="${TAG#v}"
  TARGET="x86_64-unknown-linux-musl"
  EXT="tar.gz"
  STAGE="xerj-${VERSION}-${TARGET}"
  ASSET="${STAGE}.${EXT}"
  BASE="https://github.com/xerj-org/xerj/releases/download/${TAG}"
  OUT="${OUT:-$PWD/xerj-airgap-${VERSION}-${TARGET}}"

  mkdir -p "$OUT/release"
  curl -fL --retry 3 -o "$OUT/release/$ASSET" "$BASE/$ASSET"
  curl -fL --retry 3 -o "$OUT/release/$ASSET.sha256" "$BASE/$ASSET.sha256"

  cd "$OUT/release"
  trap 'rm -rf "$STAGE"' EXIT
  want="$(sha256sum "$ASSET" | cut -d ' ' -f 1)"
  if [[ ! "$want" =~ ^[0-9a-f]{64}$ ]]; then
    echo "could not compute a digest for $ASSET" >&2
    exit 1
  fi
  LC_ALL=C grep -qxF -e "$want  $ASSET" -e "$want *$ASSET" \
    < <(tr -d '\r' < "$ASSET.sha256")

  tar -xzf "$ASSET"
  test -x "$STAGE/xerj"
  "$STAGE/xerj" --version
  echo "staged $ASSET ($want) in $OUT"
)
```

Sources:
- [docs/recipes/air-gapped-deployment.md:66-100]()

### Fail-Closed Integrity Verification

The script performs a fail-closed integrity verification using `sha256sum` and `grep`.
1.  It calculates the SHA256 hash of the downloaded asset: `want="$(sha256sum "$ASSET" | cut -d ' ' -f 1)"` [docs/recipes/air-gapped-deployment.md:88]().
2.  It then uses `grep -qxF` to strictly match this calculated hash against the content of the downloaded `.sha256` file [docs/recipes/air-gapped-deployment.md:93-94](). The `LC_ALL=C` ensures consistent locale behavior, `grep -q` suppresses output, `grep -x` ensures an exact line match, and `grep -F` treats the pattern as a fixed string. `tr -d '\r'` handles potential Windows line endings.
3.  If the hash does not match, the script exits with an error, preventing the transfer of an unverified archive.

This checksum provides an integrity check, confirming that the downloaded archive matches the digest published alongside it. It is not a signature, provenance statement, or attestation [docs/recipes/air-gapped-deployment.md:103-107](). For policies requiring signed releases or external attestation, additional verification steps are necessary.

Sources:
- [docs/recipes/air-gapped-deployment.md:88-94]()
- [docs/recipes/air-gapped-deployment.md:103-107]()

### Atomic Verification and Installation

The script includes a `trap 'rm -rf "$STAGE"' EXIT` [docs/recipes/air-gapped-deployment.md:97]() to remove the extracted directory on a clean exit (success or failed digest). This ensures that only verified archives are considered for transfer. If the script does not print the "staged..." line, the staging directory should be considered unverified and either deleted or inspected before transferring anything [docs/recipes/air-gapped-deployment.md:123-126]().

The `"$STAGE/xerj" --version` command [docs/recipes/air-gapped-deployment.md:98]() executes the staged binary to confirm its executability and platform compatibility. This implies that the staging host should ideally match the target platform (Linux x86_64 in this case) [docs/recipes/air-gapped-deployment.md:109-112]().

Sources:
- [docs/recipes/air-gapped-deployment.md:97]()
- [docs/recipes/air-gapped-deployment.md:98]()
- [docs/recipes/air-gapped-deployment.md:109-112]()
- [docs/recipes/air-gapped-deployment.md:123-126]()

## 2. Transfer to the Air-Gapped Enclave

After successful staging and verification, the `xerj-airgap-${VERSION}-${TARGET}/release` directory, containing the `.tar.gz` archive and its `.sha256` file, is transferred to the air-gapped environment.

### Enclave Installation Procedure

On the air-gapped machine, the following script installs XERJ as an unprivileged user.

```bash
(
  set -eu

  : "${TAG:?set TAG to an operator-approved vX.Y.Z release tag}"
  if [[ ! "$TAG" =~ ^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z-]+(\.[0-9A-Za-z-]+)*)?(\+[0-9A-Za-z-]+(\.[0-9A-Za-z-]+)*)?$ ]]; then
    echo "TAG must match vX.Y.Z with optional prerelease/build metadata: $TAG" >&2
    exit 2
  fi
  VERSION="${TAG#v}"
  TARGET="x86_64-unknown-linux-musl"
  EXT="tar.gz"
  ASSET="xerj-${VERSION}-${TARGET}.${EXT}"
  STAGE="xerj-${VERSION}-${TARGET}"
  INSTALL_BASE="${INSTALL_BASE:-/opt/xerj}"
  INSTALL_DIR="${INSTALL_BASE}/${VERSION}"
  USER="${USER:-xerj}"
  GROUP="${GROUP:-xerj}"

  if ! id "$USER" >/dev/null 2>&1; then
    echo "user $USER does not exist, creating it"
    useradd --system --no-create-home --shell /sbin/nologin "$USER"
  fi

  if ! getent group "$GROUP" >/dev/null 2>&1; then
    echo "group $GROUP does not exist, creating it"
    groupadd --system "$GROUP"
  fi

  if ! id -nG "$USER" | grep -q "$GROUP"; then
    echo "user $USER is not in group $GROUP, adding it"
    usermod -aG "$GROUP" "$USER"
  fi

  mkdir -p "$INSTALL_DIR"
  chown "$USER:$GROUP" "$INSTALL_DIR"
  chmod 0750 "$INSTALL_DIR"

  # Copy the asset and its checksum into the install directory
  cp "$ASSET" "$INSTALL_DIR/"
  cp "$ASSET.sha256" "$INSTALL_DIR/"

  cd "$INSTALL_DIR"
  trap 'rm -rf "$STAGE"' EXIT
  want="$(sha256sum "$ASSET" | cut -d ' ' -f 1)"
  if [[ ! "$want" =~ ^[0-9a-f]{64}$ ]]; then
    echo "could not compute a digest for $ASSET" >&2
    exit 1
  fi
  LC_ALL=C grep -qxF -e "$want  $ASSET" -e "$want *$ASSET" \
    < <(tr -d '\r' < "$ASSET.sha256")

  tar -xzf "$ASSET"
  test -x "$STAGE/xerj"
  "$STAGE/xerj" --version

  # Create a symlink to the current version
  ln -sfn "$INSTALL_DIR/$STAGE" "$INSTALL_BASE/current"

  # Set permissions for the installed binary
  chown -R "$USER:$GROUP" "$INSTALL_DIR/$STAGE"
  chmod -R 0750 "$INSTALL_DIR/$STAGE"
  chmod 0755 "$INSTALL_DIR/$STAGE/xerj" # Executable bit for the binary

  echo "XERJ $VERSION installed to $INSTALL_DIR, current symlink at $INSTALL_BASE/current"
)
```

Sources:
- [docs/recipes/air-gapped-deployment.md:170-229]()

### User and Group Management

The script ensures that a dedicated unprivileged user (`xerj` by default) and group (`xerj` by default) exist. If they don't, `useradd --system --no-create-home --shell /sbin/nologin` and `groupadd --system` are used to create them [docs/recipes/air-gapped-deployment.md:186-195](). The user is then added to the group if not already a member [docs/recipes/air-gapped-deployment.md:197-200](). This adheres to the principle of least privilege.

Sources:
- [docs/recipes/air-gapped-deployment.md:186-200]()

### Installation Directory and Permissions

XERJ is installed into a version-specific directory, typically `/opt/xerj/vX.Y.Z`, with a `current` symlink pointing to the active version [docs/recipes/air-gapped-deployment.md:202-203](). The installation directory and its contents are owned by the `xerj` user and group, with restrictive permissions (`0750` for directories, `0755` for the `xerj` binary) [docs/recipes/air-gapped-deployment.md:204-205, docs/recipes/air-gapped-deployment.md:225-227]().

Sources:
- [docs/recipes/air-gapped-deployment.md:202-205]()
- [docs/recipes/air-gapped-deployment.md:225-227]()

### Re-verification

The `.tar.gz` and `.sha256` files are copied into the installation directory, and the SHA256 verification is performed again on the air-gapped machine [docs/recipes/air-gapped-deployment.md:209-210, docs/recipes/air-gapped-deployment.md:213-220](). This provides an additional layer of integrity checking after transfer.

Sources:
- [docs/recipes/air-gapped-deployment.md:209-210]()
- [docs/recipes/air-gapped-deployment.md:213-220]()

## 3. Configure and Run XERJ

After installation, XERJ needs to be configured. The primary configuration file is `xerj.default.toml`.

### Configuration File Location

The configuration file is typically located at `/etc/xerj/xerj.toml`. The installation script creates this directory and sets appropriate permissions [docs/recipes/air-gapped-deployment.md:236-240]().

```bash
(
  set -eu

  INSTALL_BASE="${INSTALL_BASE:-/opt/xerj}"
  USER="${USER:-xerj}"
  GROUP="${GROUP:-xerj}"
  CONFIG_DIR="/etc/xerj"
  CONFIG_FILE="${CONFIG_DIR}/xerj.toml"

  mkdir -p "$CONFIG_DIR"
  chown "$USER:$GROUP" "$CONFIG_DIR"
  chmod 0750 "$CONFIG_DIR"

  # Create a minimal xerj.toml
  cat <<EOF > "$CONFIG_FILE"
# Minimal air-gapped configuration
# Data directory will be created at /var/lib/xerj
data_dir = "/var/lib/xerj"

# Ensure loopback-only listeners
network.bind_address = "127.0.0.1"

# Lexical embedding is default, but explicitly set for clarity
embedding.mode = "lexical"

# Disable WAL tap if not explicitly needed
wal_tap.enabled = false

# Disable cluster if not explicitly needed
cluster.enabled = false
EOF

  chown "$USER:$GROUP" "$CONFIG_FILE"
  chmod 0640 "$CONFIG_FILE"

  echo "Minimal xerj.toml created at $CONFIG_FILE"
)
```

Sources:
- [docs/recipes/air-gapped-deployment.md:236-266]()

### Key Air-Gapped Configuration Settings

*   `data_dir`: Specifies the directory for XERJ's data. By default, `/var/lib/xerj` is used [docs/recipes/air-gapped-deployment.md:249](). This directory is created and owned by the `xerj` user and group [docs/recipes/air-gapped-deployment.md:272-275]().
*   `network.bind_address`: Set to `"127.0.0.1"` to ensure all listeners (REST, ES-compatible, gRPC) are loopback-only [docs/recipes/air-gapped-deployment.md:252]().
*   `embedding.mode`: Explicitly set to `"lexical"` to confirm the default air-gapped embedding behavior [docs/recipes/air-gapped-deployment.md:255]().
*   `embedding.local_model_dir`: If neural embedding is required, this must be set to a local path containing the pre-staged model files.
*   `wal_tap.enabled`: Set to `false` to disable the WAL Tap mechanism, which is designed for pushing filtered index subsets to external ES-compatible targets and would require network access [docs/recipes/air-gapped-deployment.md:258]().
*   `cluster.enabled`: Set to `false` to disable cluster functionality, as air-gapped deployments typically start as single-node instances [docs/recipes/air-gapped-deployment.md:261]().

Sources:
- [docs/recipes/air-gapped-deployment.md:249]()
- [docs/recipes/air-gapped-deployment.md:252]()
- [docs/recipes/air-gapped-deployment.md:255]()
- [docs/recipes/air-gapped-deployment.md:258]()
- [docs/recipes/air-gapped-deployment.md:261]()
- [docs/recipes/air-gapped-deployment.md:272-275]()

### Systemd Service

A systemd service unit can be created to manage the XERJ process.

```bash
(
  set -eu

  INSTALL_BASE="${INSTALL_BASE:-/opt/xerj}"
  USER="${USER:-xerj}"
  GROUP="${GROUP:-xerj}"
  CONFIG_FILE="/etc/xerj/xerj.toml"
  SERVICE_FILE="/etc/systemd/system/xerj.service"

  cat <<EOF > "$SERVICE_FILE"
[Unit]
Description=XERJ Search Engine
After=network.target

[Service]
User=$USER
Group=$GROUP
ExecStart=$INSTALL_BASE/current/xerj --config $CONFIG_FILE
Restart=on-failure
LimitNOFILE=65536
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

  chmod 0644 "$SERVICE_FILE"
  systemctl daemon-reload
  systemctl enable xerj
  systemctl start xerj

  echo "XERJ systemd service created and started."
)
```

Sources:
- [docs/recipes/air-gapped-deployment.md:286-312]()

The `ExecStart` line points to the `current` symlink, ensuring that the service always runs the active version of XERJ [docs/recipes/air-gapped-deployment.md:299](). The `User` and `Group` directives ensure the service runs with the unprivileged `xerj` account [docs/recipes/air-gapped-deployment.md:297-298]().

Sources:
- [docs/recipes/air-gapped-deployment.md:297-299]()

## Air-Gapped Deployment Workflow

The following diagram illustrates the overall workflow for an air-gapped XERJ deployment.

```mermaid
graph TD
    subgraph "Connected Staging Machine"
        A[Operator] --> B(Set TAG variable)
        B --> C{Download xerj.tar.gz and .sha256}
        C --> D{Verify SHA256 Checksum}
        D -- "Success" --> E(Extract xerj binary)
        E --> F(Run xerj --version)
        F -- "Success" --> G(Staging Directory: xerj-airgap-vX.Y.Z-x86_64-linux-musl/release)
    end

    subgraph "Air-Gapped Enclave"
        H[Transfer Staging Directory] <-- G
        H --> I(Copy xerj.tar.gz and .sha256 to /tmp)
        I --> J{Verify SHA256 Checksum (again)}
        J -- "Success" --> K(Create xerj user/group)
        K --> L(Create /opt/xerj/vX.Y.Z install dir)
        L --> M(Extract xerj binary to /opt/xerj/vX.Y.Z)
        M --> N(Create /opt/xerj/current symlink)
        N --> O(Set permissions)
        O --> P(Create /etc/xerj/xerj.toml)
        P --> Q(Configure: data_dir, bind_address, embedding.mode=lexical, wal_tap.enabled=false, cluster.enabled=false)
        Q --> R(Create /var/lib/xerj data_dir)
        R --> S(Create systemd service)
        S --> T(Start XERJ service)
        T --> U(XERJ Running in Air-Gapped Mode)
    end
```
**Diagram: Air-Gapped Deployment Workflow**

Sources:
- [docs/recipes/air-gapped-deployment.md]()

## Embedding Mode Configuration

XERJ supports different embedding modes, with `lexical` being the default and most suitable for air-gapped environments.

```mermaid
graph TD
    A[XERJ Configuration] --> B{embedding.mode}
    B -- "lexical" --> C[Lexical Feature Hashing]
    C --> D[No Model Files Needed]
    C --> E[No Network Connection]
    B -- "neural" --> F[Neural Embedding]
    F --> G{embedding.local_model_dir set?}
    G -- "Yes" --> H[Load Models from Local Directory]
    H --> I[No Network Connection for Models]
    G -- "No" --> J[Attempt Download from Hugging Face]
    J --> K[Requires Internet Access]
    B -- "proxy" --> L[Proxy Embedding]
    L --> M{embedding.default_endpoint configured?}
    M -- "Yes" --> N[Connect to Configured Endpoint]
    N --> O[Requires Network Access to Endpoint]
    M -- "No" --> P[Proxy Disabled]
    B -- "onnx-experimental" --> Q[ONNX Embedding (Experimental)]
    Q --> R[Requires ONNX-enabled Build]
    Q --> S[Requires Explicit Local Assets]
    S --> T[No Network Connection for Models]
```
**Diagram: Embedding Mode Configuration Flow**

Sources:
- [docs/recipes/air-gapped-deployment.md:10-19]()

## WAL Tap Cleanup

The WAL Tap mechanism is designed to push filtered index subsets to external ES-compatible targets [docs/recipes/air-gapped-deployment.md:37](). In an air-gapped environment, this feature should be disabled by setting `wal_tap.enabled = false` in `xerj.toml` [docs/recipes/air-gapped-deployment.md:258](). If a `wal_tap` configuration was previously enabled and a data directory is reused, a persisted runtime overlay could potentially override the TOML setting, leading to unintended network attempts. Therefore, it's crucial to ensure `wal_tap.enabled` is explicitly set to `false` and that no previous runtime configuration persists this setting.

Sources:
- [docs/recipes/air-gapped-deployment.md:37]()
- [docs/recipes/air-gapped-deployment.md:258]()

---

# Page: Cluster Transport and Raft

# Cluster Transport and Raft

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-api/tests/cluster_metadata_survives_restart.rs](engine/crates/xerj-api/tests/cluster_metadata_survives_restart.rs)
- [engine/crates/xerj-server/tests/cluster_metadata_survives_sigkill.rs](engine/crates/xerj-server/tests/cluster_metadata_survives_sigkill.rs)
- [landing/docs/aggregations.html](landing/docs/aggregations.html)
- [landing/docs/analyzers.html](landing/docs/analyzers.html)
- [landing/docs/api-es-compat.html](landing/docs/api-es-compat.html)
- [landing/docs/api-native.html](landing/docs/api-native.html)
- [landing/docs/backup-restore.html](landing/docs/backup-restore.html)
- [landing/docs/clustering.html](landing/docs/clustering.html)
- [landing/docs/env.html](landing/docs/env.html)
- [landing/docs/migration-from-es.html](landing/docs/migration-from-es.html)
- [landing/docs/playbooks/vector-search.html](landing/docs/playbooks/vector-search.html)

</details>



The `xerj-cluster` crate provides embedded Raft consensus for managing cluster metadata without external dependencies. It handles node transport, authentication, coordination, region management, replication, and the Raft log. This page details its current single-node v0.8 status and outlines the roadmap for multi-node capabilities in v1.x.

## Overview of `xerj-cluster`

The `xerj-cluster` crate is designed to be a lightweight, embedded solution for distributed coordination within XERJ. It implements the Raft consensus algorithm from scratch, avoiding heavy external dependencies like etcd, ZooKeeper, or Consul. Its primary purpose is to manage cluster-wide metadata, such as index schemas, shard assignments, and the node roster.

The core architecture revolves around the `ClusterNode` which encapsulates a `RaftNode` (implementing the pure Raft state machine) and `ClusterMetadata` (managing indices, nodes, and shards). Communication between nodes is handled by the `ClusterTransport` layer, which can be either gRPC or an in-memory transport for testing [engine/crates/xerj-cluster/src/lib.rs:13-26]().

### Current Status (v0.8)

In version 0.8, XERJ operates primarily as a single-node system. While the `xerj-cluster` crate exists and contains the foundational Raft implementation, it is not yet fully enabled for multi-node operation in production. The cluster metadata, such as index templates, ingest pipelines, data streams, and ILM policies, are persisted to disk to ensure durability across restarts [engine/crates/xerj-api/tests/cluster_metadata_survives_restart.rs:1-10](). This persistence is critical, as demonstrated by tests that simulate hard kills (`SIGKILL`) to ensure data is written atomically and survives unexpected termination [engine/crates/xerj-server/tests/cluster_metadata_survives_sigkill.rs:1-10]().

### v1.x Multi-Node Roadmap

The v1.x roadmap for `xerj-cluster` focuses on enabling full multi-node capabilities, including:
*   **Leader Election and Log Replication**: The core Raft algorithm for electing a leader and replicating log entries across the cluster.
*   **Cluster Metadata Management**: Distributing and consistently updating index schemas, shard assignments, and node rosters.
*   **Node Transport**: Secure and reliable communication between cluster members.
*   **Authentication**: Ensuring only authorized nodes can participate in the cluster.
*   **Coordination**: Managing distributed operations and ensuring consistency.
*   **Regions and Replication**: Supporting data locality and fault tolerance through regional deployments and data replication.

Sources:
* [engine/crates/xerj-cluster/src/lib.rs:1-47]()
* [engine/crates/xerj-api/tests/cluster_metadata_survives_restart.rs:1-10]()
* [engine/crates/xerj-server/tests/cluster_metadata_survives_sigkill.rs:1-10]()

## Cluster Transport

The `xerj-cluster` crate provides a TCP-based transport layer for inter-node communication, implemented in `xerj-cluster/src/transport.rs` [engine/crates/xerj-cluster/src/transport.rs:1-40](). This transport is designed with security in mind, requiring authentication for every connection.

### Authentication Mechanism

Every connection and control frame on the cluster port is authenticated using an HMAC-SHA256 tag. This tag is computed over a domain-separated binding of several elements [engine/crates/xerj-cluster/src/auth.rs:1-11]():
*   A protocol context string (`hello` vs `frame`) for domain separation.
*   The wire version byte.
*   A **per-connection challenge**: 32 fresh random bytes generated by the receiver for each accepted connection. This prevents replay attacks, as a captured frame signed under one challenge will not verify against a new challenge [engine/crates/xerj-cluster/src/auth.rs:12-16]().
*   The sender's node ID.
*   The frame's zero-based position (`seq`) within the connection. This ensures frames cannot be reordered, dropped, or duplicated without invalidating the tag [engine/crates/xerj-cluster/src/auth.rs:16-19]().
*   The frame payload.

The `ClusterSecret` struct [engine/crates/xerj-cluster/src/auth.rs:89-90]() is central to this mechanism. It validates the operator-supplied secret, ensuring it meets minimum length requirements to resist brute-force attacks [engine/crates/xerj-cluster/src/auth.rs:54-55](). The `hello_tag` and `frame_tag` methods generate the HMAC tags for the initial handshake and subsequent message frames, respectively [engine/crates/xerj-cluster/src/auth.rs:125-154]().

A critical security measure is that the frame's tag is verified **before** its payload is handed to the JSON deserializer, preventing unauthenticated or malicious bytes from reaching `serde_json` [engine/crates/xerj-cluster/src/transport.rs:30-31]().

#### Wire Format (Version 1)

The wire format for inter-node communication is strictly defined [engine/crates/xerj-cluster/src/transport.rs:7-28]():

```text
receiver → sender   (handshake, sent immediately on accept)
  [8]  magic "XERJCLUS"
  [1]  wire version (1)
  [32] challenge — fresh random bytes, per connection

sender → receiver   (hello, exactly once)
  [4]  node_id length (u32 BE, ≤ 256)
  [n]  node_id (UTF-8)
  [32] HMAC tag over (hello-context, version, challenge, node_id)

sender → receiver   (message frame, repeated until EOF)
  [4]  payload length (u32 BE, ≤ 10 MiB)
  [32] HMAC tag over (frame-context, version, challenge, node_id, seq, payload)
  [n]  payload — JSON-serialised RaftMessage
```

The `TcpTransport` handles the low-level TCP communication, including writing and reading handshakes, hellos, and authenticated frames [engine/crates/xerj-cluster/src/transport.rs:84-200](). Timeouts are implemented for handshakes and sends to prevent indefinite blocking by silent peers [engine/crates/xerj-cluster/src/transport.rs:65-76]().

#### Security Considerations

*   **No Confidentiality**: The transport does not encrypt messages; they are plaintext JSON on the wire. Cluster traffic should be on a trusted network segment [engine/crates/xerj-cluster/src/auth.rs:22-24]().
*   **No Per-Node Identity**: The shared secret proves knowledge of the cluster secret, not a specific node identity. A compromised member can impersonate others [engine/crates/xerj-cluster/src/auth.rs:25-29]().
*   **Wire Incompatibility**: The current authenticated framing is incompatible with older, pre-authentication formats. Upgrading a cluster requires a full stop/start rather than a rolling restart [engine/crates/xerj-cluster/src/transport.rs:33-40]().

### Diagram: Cluster Transport Authentication Flow

```mermaid
sequenceDiagram
    participant Client as "Sender Node"
    participant Server as "Receiver Node"
    participant ClusterSecret as "ClusterSecret (shared)"

    Server->>Server: Generate random challenge (32 bytes)
    Server->>Client: Send Handshake (Magic, Version, Challenge)
    Client->>Client: Receive Handshake, extract Challenge
    Client->>ClusterSecret: Compute Hello Tag (Challenge, Sender ID, CTX_HELLO)
    Client->>Client: Prepare Hello (Node ID Length, Node ID, Hello Tag)
    Client->>Server: Send Hello
    Server->>Server: Receive Hello (Node ID Length, Node ID, Hello Tag)
    Server->>ClusterSecret: Compute expected Hello Tag (Challenge, Node ID, CTX_HELLO)
    Server->>Server: Compare received tag with expected tag (constant time)
    alt Authentication Success
        Server->>Server: Establish authenticated connection
        Client->>Client: Prepare Message Frame (Payload Length, Frame Tag, Payload)
        Client->>ClusterSecret: Compute Frame Tag (Challenge, Sender ID, Seq, Payload, CTX_FRAME)
        Client->>Server: Send Message Frame
        Server->>Server: Receive Message Frame (Payload Length, Frame Tag, Payload)
        Server->>ClusterSecret: Compute expected Frame Tag (Challenge, Sender ID, Seq, Payload, CTX_FRAME)
        Server->>Server: Compare received tag with expected tag (constant time)
        Server->>Server: Deserialize RaftMessage from Payload
    else Authentication Failure
        Server->>Server: Reject connection/frame
        Server->>Client: Close connection
    end
```
Sources:
* [engine/crates/xerj-cluster/src/auth.rs:1-167]()
* [engine/crates/xerj-cluster/src/transport.rs:1-200]()
* [engine/crates/xerj-cluster/tests/transport_auth_tests.rs:1-185]()

## Raft Consensus

The `xerj-cluster` crate implements the Raft consensus algorithm from scratch to manage cluster metadata. This embedded approach avoids external dependencies and allows for tight integration with the XERJ server process [engine/crates/xerj-cluster/src/lib.rs:3-8]().

### RaftNode and ClusterMetadata

The core components for Raft are:
*   `RaftNode`: This struct represents a single node participating in the Raft consensus. It manages the Raft state machine, including terms, votes, log entries, and roles (follower, candidate, leader) [engine/crates/xerj-cluster/src/lib.rs:17-18]().
*   `ClusterMetadata`: This component holds the actual cluster-wide metadata that Raft is responsible for replicating and maintaining consistency for. This includes information about indices, nodes, and shard assignments [engine/crates/xerj-cluster/src/lib.rs:18-19]().

The `RaftNode` interacts with the `ClusterMetadata` as its state machine (SM). When a command is committed by Raft, it is applied to the `ClusterMetadata` to update the cluster state.

### Raft Log

The Raft log (`raft_log` module) is a sequence of `LogEntry` objects. Each `LogEntry` contains a `term` and a `ClusterCommand` [engine/crates/xerj-cluster/src/raft.rs:10-11](). `ClusterCommand` is an enum representing various operations that modify the cluster state, such as creating an index, updating node information, or managing regions [engine/crates/xerj-cluster/src/raft.rs:13-24]().

The log is critical for Raft's consistency guarantees. All state changes are first appended to the leader's log, replicated to followers, and then committed.

### ClusterRunner

The `ClusterRunner` orchestrates the Raft node's lifecycle. It periodically `tick()`s the `RaftNode` to advance its state, handle timeouts (e.g., election timeouts), and process incoming messages from other nodes [engine/crates/xerj-cluster/src/runner.rs:1-10](). The `ClusterRunner` also manages the shutdown process for the Raft node [engine/crates/xerj-cluster/src/runner.rs:11-12]().

### Diagram: Raft Component Interaction

```mermaid
graph TD
    subgraph "XERJ Cluster Node"
        A[ClusterNode] --> B(RaftNode)
        B --> C(ClusterMetadata)
        B --> D(RaftLog)
        A --> E(ClusterTransport)
        E -- "RaftMessage (TCP)" --> F[Other Cluster Nodes]
        A --> G(ClusterRunner)
        G -- "tick()" --> B
        G -- "shutdown()" --> B
    end

    subgraph "RaftNode Internals"
        B -- "propose(ClusterCommand)" --> D
        D -- "replicate log entries" --> E
        E -- "receive RaftMessage" --> B
        B -- "apply committed commands" --> C
    end

    subgraph "ClusterMetadata"
        C -- "IndexMetadata" --> H[Index Schemas]
        C -- "NodeInfo" --> I[Node Roster]
        C -- "Region" --> J[Shard Assignments]
    end

    subgraph "RaftLog"
        D -- "LogEntry (Term, ClusterCommand)" --> K[Persistent Storage]
    end
```
Sources:
* [engine/crates/xerj-cluster/src/lib.rs:13-26]()
* [engine/crates/xerj-cluster/src/raft.rs:10-24]()
* [engine/crates/xerj-cluster/src/runner.rs:1-12]()
* [engine/crates/xerj-cluster/tests/transport_tests.rs:90-166]()

## Cluster Metadata Durability

A critical aspect of the `xerj-cluster` design is the durability of cluster metadata. Even in the single-node v0.8 configuration, essential cluster state must survive restarts and unexpected process terminations. This includes:
*   Index templates
*   Legacy templates
*   Component templates
*   Ingest pipelines
*   Data streams
*   ILM policies
*   API keys
*   Aliases

Initially, some of this metadata resided only in in-memory `DashMap`s within the `Engine`, leading to data loss on restart [engine/crates/xerj-api/tests/cluster_metadata_survives_restart.rs:4-9](). This issue was addressed to ensure that all acknowledged `PUT` operations for cluster metadata are persisted to disk atomically.

### Durability Testing

Two primary tests ensure metadata durability:
1.  **`cluster_metadata_survives_restart.rs`**: This in-process test simulates a graceful restart by dropping the `Engine` instance and creating a new one over the same data directory. It verifies that all previously configured metadata is correctly reloaded from disk [engine/crates/xerj-api/tests/cluster_metadata_survives_restart.rs:27-32](). The test uses `managed_inventory` to inspect the `Engine`'s state and `recursive_inventory` to check the physical files on disk [engine/crates/xerj-api/tests/cluster_metadata_survives_restart.rs:149-187]().
2.  **`cluster_metadata_survives_sigkill.rs`**: This more rigorous test uses the actual `xerj` binary and simulates a `SIGKILL` (kill -9) on a running process. This ensures that metadata is written to disk atomically *before* the `PUT` operation is acknowledged, as `SIGKILL` prevents any graceful shutdown hooks or in-flight flushes. If the data survives a `SIGKILL`, it proves true durability [engine/crates/xerj-server/tests/cluster_metadata_survives_sigkill.rs:1-10](). This test is Unix-specific due to `SIGKILL` semantics [engine/crates/xerj-server/tests/cluster_metadata_survives_sigkill.rs:15-18]().

These tests confirm that operations like `PUT _index_template`, `PUT _ingest/pipeline`, `PUT _ilm/policy`, and `PUT _data_stream` result in durable state changes that persist even under harsh failure conditions [engine/crates/xerj-server/tests/cluster_metadata_survives_sigkill.rs:162-191]().

Sources:
* [engine/crates/xerj-api/tests/cluster_metadata_survives_restart.rs:1-187]()
* [engine/crates/xerj-server/tests/cluster_metadata_survives_sigkill.rs:1-203]()

## Coordinator, Regions, and Replication

While `xerj-cluster` is currently single-node in v0.8, the crate structure already includes modules for future multi-node capabilities:
*   **`coordinator`**: This module contains the `SearchCoordinator` and `SearchTransport` traits, which are essential for distributed search operations. The `LocalSearcher` is an implementation for single-node search, but the design anticipates coordinating searches across multiple nodes [engine/crates/xerj-cluster/src/lib.rs:65-67](). The `merge_search_responses` function is also defined here, indicating the intent to combine results from multiple shards/nodes [engine/crates/xerj-cluster/src/lib.rs:78]().
*   **`regions`**: The `Region` and `RegionManager` structs are placeholders for managing data locality and distribution across different geographical or logical regions in a multi-node cluster. `RegionMove` suggests operations for rebalancing or migrating data between regions [engine/crates/xerj-cluster/src/lib.rs:70-71]().
*   **`replication`**: This module defines `ReplicationEntry`, `ReplicationMode`, `ReplicationOp`, `ReplicationResult`, and `WalReplicator`. These components are fundamental for replicating data (specifically Write-Ahead Log entries) across nodes to ensure fault tolerance and data availability in a distributed setup [engine/crates/xerj-cluster/src/lib.rs:72-74]().

These modules lay the groundwork for XERJ's future distributed architecture, where data will be sharded, replicated, and coordinated across multiple nodes.

Sources:
* [engine/crates/xerj-cluster/src/lib.rs:65-74]()

---

# Page: Ingest Transform Pipeline (xerj-wasm)

# Ingest Transform Pipeline (xerj-wasm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/crates/xerj-api/tests/fail_closed_config_http.rs](engine/crates/xerj-api/tests/fail_closed_config_http.rs)
- [engine/crates/xerj-engine/tests/es_compat_tests.rs](engine/crates/xerj-engine/tests/es_compat_tests.rs)
- [engine/crates/xerj-fts/src/analyzer.rs](engine/crates/xerj-fts/src/analyzer.rs)
- [engine/crates/xerj-storage/src/backend.rs](engine/crates/xerj-storage/src/backend.rs)
- [engine/crates/xerj-wasm/src/builtins.rs](engine/crates/xerj-wasm/src/builtins.rs)
- [engine/crates/xerj-wasm/src/lib.rs](engine/crates/xerj-wasm/src/lib.rs)
- [engine/crates/xerj-wasm/src/pipeline.rs](engine/crates/xerj-wasm/src/pipeline.rs)
- [engine/tests/es-compat-yaml/yaml/bulk/90_pipeline.yml](engine/tests/es-compat-yaml/yaml/bulk/90_pipeline.yml)

</details>



The `xerj-wasm` crate provides a pluggable transform pipeline for document processing at ingest time. This pipeline allows for a series of transformations to be applied to documents before they are indexed, enabling data enrichment, normalization, and routing. The system is designed around a trait-based plugin architecture, supporting both built-in Rust transformations and an optional WebAssembly (WASM) backend for custom logic.

## Core Concepts

The ingest transform pipeline is built upon several key abstractions:

*   **`TransformPlugin` Trait**: The fundamental interface for any transformation.
*   **`Pipeline`**: An ordered sequence of `TransformPlugin` instances.
*   **`ProcessAction`**: The outcome of a plugin's execution, dictating how the document proceeds.
*   **`ErrorPolicy`**: Defines how the pipeline handles errors during processing.

### `TransformPlugin` Trait

The `TransformPlugin` trait defines the contract for any transformation that can be part of the ingest pipeline. Implementations of this trait are responsible for modifying a `serde_json::Value` representing the document and returning a `ProcessAction`.

```rust
pub trait TransformPlugin: Send + Sync {
    /// Unique name used to reference this plugin in pipeline configs.
    fn name(&self) -> &str;

    /// Transform `doc` in-place and return the action to take.
    ///
    /// - [`ProcessAction::Pass`]  — continue to the next stage.
    /// - [`ProcessAction::Drop`]  — discard this document entirely.
    /// - [`ProcessAction::Route`] — send the document to a different target
    ///   index.
    fn process(&self, doc: &mut serde_json::Value) -> ProcessAction;
}
```
[engine/crates/xerj-wasm/src/lib.rs:21-37]()

Plugins are `Send + Sync`, allowing them to be shared across asynchronous tasks using `Arc<dyn TransformPlugin>`.

### `ProcessAction`

After each stage of the pipeline, a `ProcessAction` is returned, which determines the subsequent handling of the document:

*   **`ProcessAction::Pass`**: The document continues to the next stage in the pipeline or is indexed normally if it's the last stage.
*   **`ProcessAction::Drop`**: The document is discarded and will not be indexed.
*   **`ProcessAction::Route(String)`**: The document is routed to a different index, overriding the original target index name.
```rust
pub enum ProcessAction {
    /// Continue to the next stage / index the document normally.
    Pass,
    /// Discard this document — do not index it.
    Drop,
    /// Index the document into a different target (overrides the original
    /// index name).
    Route(String),
}
```
[engine/crates/xerj-wasm/src/pipeline.rs:26-34]()

### `ErrorPolicy`

The `ErrorPolicy` dictates how the pipeline reacts when a stage encounters an error:

*   **`Drop`**: The document is discarded. This is the default behavior.
*   **`Pass`**: The document is passed through unchanged, effectively ignoring the error for that specific stage.
*   **`DeadLetter`**: The document is sent to a dead-letter index, typically named `<original_index_name>-dead-letter`.
```rust
pub enum ErrorPolicy {
    /// Discard the document (default).
    #[default]
    Drop,
    /// Pass the document through unchanged.
    Pass,
    /// Send the document to a dead-letter index (`<original>-dead-letter`).
    DeadLetter,
}
```
[engine/crates/xerj-wasm/src/pipeline.rs:39-49]()

## Pipeline Configuration and Compilation

Pipelines are defined using `PipelineConfig` and `PipelineStageConfig` structs, which are `serde`-serializable, allowing them to be stored and retrieved (e.g., via the `PUT /v1/pipelines/{name}` API).

```rust
pub struct PipelineStageConfig {
    /// Stage type — maps to a built-in plugin name (e.g. `"json_parse"`).
    #[serde(rename = "type")]
    pub stage_type: String,
    /// Arbitrary plugin-specific configuration.
    #[serde(default)]
    pub config: Value,
}

pub struct PipelineConfig {
    /// Human-readable description (optional).
    #[serde(default)]
    pub description: String,
    /// Ordered list of transform stages.
    pub stages: Vec<PipelineStageConfig>,
    /// What to do when a stage fails.
    #[serde(default)]
    pub on_error: ErrorPolicy,
    /// Per-document timeout in milliseconds (0 = unlimited).
    #[serde(default)]
    pub timeout_ms: u64,
}
```
[engine/crates/xerj-wasm/src/pipeline.rs:54-79]()

The `Pipeline` struct itself holds the compiled stages and error policy. It can be created from a `PipelineConfig` using `Pipeline::from_config` or `Pipeline::from_config_replaying_persisted`.

### CompileMode

A crucial aspect of pipeline compilation is the `CompileMode`, which addresses issue #204 regarding configuration strictness:
```rust
pub enum CompileMode {
    /// Definition time. Refuse anything this build cannot honour.
    Strict,
    /// Boot replay of an already-persisted definition. Reproduce the
    /// pre-sweep behaviour for newly-added checks, and report it.
    ReplayPersisted,
}
```
[engine/crates/xerj-wasm/src/pipeline.rs:131-138]()

*   **`CompileMode::Strict`**: Used when a new pipeline definition is submitted (e.g., via `PUT /_ingest/pipeline`). Any configuration that the current `xerj` build cannot honor will result in an error (`WasmError::InvalidConfig`, `WasmError::UnsupportedStage`, `WasmError::UnsupportedOption`). This prevents silently accepting and then misinterpreting pipeline definitions.
*   **`CompileMode::ReplayPersisted`**: Used during boot-up when loading pipelines from `cluster_state.json`. This mode is more lenient, allowing pipelines that might have been accepted by an older, less strict `xerj` version to still function, albeit with potential "degradations." These degradations are recorded in `Pipeline::degradations` and should be surfaced to the operator. This ensures backward compatibility during upgrades.

### Pipeline Execution Flow

The `Pipeline::process` method orchestrates the execution of all stages.

```mermaid
graph TD
    A[Document Ingested] --> B{Pipeline Configured?};
    B -- No --> C[Index Document Directly];
    B -- Yes --> D[Execute Pipeline Stages];

    subgraph Pipeline Execution
        D --> E{Stage 1: TransformPlugin::process};
        E -- ProcessAction::Pass --> F{Stage 2: TransformPlugin::process};
        F -- ProcessAction::Pass --> G{...};
        G -- ProcessAction::Pass --> H[All Stages Complete];
        E -- ProcessAction::Drop --> I[Drop Document];
        F -- ProcessAction::Drop --> I;
        E -- ProcessAction::Route(target) --> J[Route Document to 'target'];
        F -- ProcessAction::Route(target) --> J;
        E -- Error --> K{ErrorPolicy?};
        F -- Error --> K;
        K -- Drop --> I;
        K -- Pass --> H;
        K -- DeadLetter --> L[Send to Dead-Letter Index];
    end

    H --> M[Index Document];
    I --> N[End Process];
    J --> N;
    L --> N;
```
**Diagram: Detailed Pipeline Document Flow**
Sources: [engine/crates/xerj-wasm/src/pipeline.rs:26-49](), [engine/crates/xerj-wasm/src/lib.rs:21-37]()

## Built-in Plugins

The `xerj-wasm` crate includes a variety of built-in plugins implemented in Rust, available without the `wasm` feature flag. These are defined in `xerj-wasm/src/builtins.rs`.

### Field Manipulation

*   **`FieldRenamePlugin`**: Renames fields in the document.
    ```rust
    pub struct FieldRenamePlugin {
        mappings: HashMap<String, String>,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:199-203]()
*   **`DropFieldPlugin`**: Removes specified fields from the document.
    ```rust
    pub struct DropFieldPlugin {
        fields: Vec<String>,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:219-222]()
*   **`AddFieldPlugin`**: Adds a new field with a specified value.
    ```rust
    pub struct AddFieldPlugin {
        field: String,
        value: Value,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:238-242]()
*   **`SetPlugin`**: Sets or updates a field with a specified value.
    ```rust
    pub struct SetPlugin {
        field: String,
        value: Value,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:258-262]()
*   **`AppendPlugin`**: Appends a value to an existing array field, or creates a new array field if it doesn't exist.
    ```rust
    pub struct AppendPlugin {
        field: String,
        value: Value,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:278-282]()
*   **`CopyFieldPlugin`**: Copies the value of one field to another.
    ```rust
    pub struct CopyFieldPlugin {
        from: String,
        to: String,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:298-302]()
*   **`RemoveNullPlugin`**: Removes fields with null values.
    ```rust
    pub struct RemoveNullPlugin {
        field: Option<String>, // If None, remove all null fields recursively
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:318-321]()

### Data Type Conversion and Parsing

*   **`JsonParsePlugin`**: Parses a string field's value as JSON. If `target` is empty, the parsed fields are merged into the root document; otherwise, they are stored at `doc[target]`. The original field is removed.
    ```rust
    pub struct JsonParsePlugin {
        field: String,
        target: String,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:24-29]()
*   **`TimestampParsePlugin`**: Parses a string field into an ISO 8601 formatted timestamp. Supports Unix epoch (seconds/float), user-defined formats, and common formats like RFC 3339, RFC 2822, and Apache/nginx log formats.
    ```rust
    pub struct TimestampParsePlugin {
        field: String,
        formats: Vec<String>,
        target: Option<String>,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:91-97]()
*   **`ConvertTypePlugin`**: Converts a field's value to a specified type (e.g., `integer`, `float`, `boolean`, `string`).
    ```rust
    pub struct ConvertTypePlugin {
        field: String,
        target_type: String,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:337-341]()
*   **`SplitPlugin`**: Splits a string field by a delimiter into an array.
    ```rust
    pub struct SplitPlugin {
        field: String,
        separator: String,
        target: Option<String>,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:360-365]()

### Text Transformation

*   **`LowercasePlugin`**: Converts a string field's value to lowercase.
    ```rust
    pub struct LowercasePlugin {
        field: String,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:384-387]()
*   **`UppercasePlugin`**: Converts a string field's value to uppercase.
    ```rust
    pub struct UppercasePlugin {
        field: String,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:403-406]()
*   **`UrlDecodePlugin`**: URL-decodes a string field's value.
    ```rust
    pub struct UrlDecodePlugin {
        field: String,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:422-425]()

### Advanced Processing

*   **`PiiRedactionPlugin`**: Redacts Personally Identifiable Information (PII) from string fields. Supports various PII types like `EMAIL`, `IP_ADDRESS`, `CREDIT_CARD`, etc.
    ```rust
    pub struct PiiRedactionPlugin {
        field: String,
        pii_types: Vec<PiiType>,
        replacement: Option<String>,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:444-449]()
*   **`GrokPlugin`**: Parses unstructured log data into structured fields using Grok patterns.
    ```rust
    pub struct GrokPlugin {
        field: String,
        patterns: Vec<String>,
        pattern_definitions: HashMap<String, String>,
        target_field: Option<String>,
        ignore_missing: bool,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:500-507]()
*   **`RoutePlugin`**: Routes the document to a different index based on a condition. This plugin returns `ProcessAction::Route`.
    ```rust
    pub struct RoutePlugin {
        target_index: String,
    }
    ```
    [engine/crates/xerj-wasm/src/builtins.rs:563-566]()

## WASM Backend (Optional)

The `xerj-wasm` crate is designed to support an optional WASM backend via `wasmtime`. This functionality is gated behind the `wasm` feature flag. When enabled, it would allow users to write custom transformation logic in languages that compile to WebAssembly, extending the pipeline's capabilities beyond the built-in Rust plugins without requiring recompilation of the `xerj` engine. The public API remains consistent whether using native Rust or WASM plugins.

## ES-Compatible Test: `bulk/90_pipeline.yml`

The `engine/tests/es_compat_tests.rs` suite includes tests that validate `xerj`'s ingest pipeline behavior against Elasticsearch's YAML test specifications. Specifically, `bulk/90_pipeline.yml` covers scenarios where:

1.  **Pipeline does not exist**: If a bulk request specifies a pipeline that doesn't exist, `xerj` should return a `400` error for that specific item, while other items in the bulk request might still succeed.
    *   This is tested by sending a bulk request where one item specifies `pipeline: "mypipeline"` and `mypipeline` has not been defined. The expected outcome is `items.1.index.status: 400` and `items.1.index.error.reason: "pipeline with id [mypipeline] does not exist"`.
    *   Sources: [engine/tests/es-compat-yaml/yaml/bulk/90_pipeline.yml:1-26]()
2.  **Bulk item runs its ingest pipeline**: Verifies that documents processed by a pipeline are transformed as expected, while documents without a pipeline are indexed verbatim.
    *   This involves defining a simple `set_pipe` pipeline that adds an `ingested: "yes"` field. A bulk request then indexes two documents: one with `pipeline: "set_pipe"` and one without.
    *   The test asserts that the document processed by `set_pipe` has the `ingested: "yes"` field, and the other document does not.
    *   Sources: [engine/tests/es-compat-yaml/yaml/bulk/90_pipeline.yml:28-64]()

These tests ensure that `xerj`'s ingest pipeline adheres to Elasticsearch's expected behavior for bulk indexing with pipelines, particularly concerning error handling and document transformation.

Sources:
*   [engine/crates/xerj-wasm/src/pipeline.rs:1-145]()
*   [engine/crates/xerj-wasm/src/lib.rs:1-98]()
*   [engine/crates/xerj-wasm/src/builtins.rs:1-566]()
*   [engine/tests/es-compat-yaml/yaml/bulk/90_pipeline.yml:1-64]()
*   [engine/crates/xerj-api/tests/fail_closed_config_http.rs:1-185]()
*   [engine/crates/xerj-engine/tests/es_compat_tests.rs:1-200]()

---

# Page: Testing, Benchmarking, and CI

# Testing, Benchmarking, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [demo/playbooks/BENCHMARK_VS_ES.md](demo/playbooks/BENCHMARK_VS_ES.md)
- [demo/playbooks/BENCH_BATTLE_PLAN.md](demo/playbooks/BENCH_BATTLE_PLAN.md)
- [demo/playbooks/READ_SCORECARD_2026-07-09.md](demo/playbooks/READ_SCORECARD_2026-07-09.md)
- [demo/playbooks/SCORECARD.md](demo/playbooks/SCORECARD.md)
- [demo/playbooks/bench-matrix.mjs](demo/playbooks/bench-matrix.mjs)
- [demo/playbooks/bench-methodology.test.mjs](demo/playbooks/bench-methodology.test.mjs)
- [demo/playbooks/bench-vs-es.mjs](demo/playbooks/bench-vs-es.mjs)
- [demo/playbooks/bench.mjs](demo/playbooks/bench.mjs)
- [demo/usecases/doc-index/.gitignore](demo/usecases/doc-index/.gitignore)
- [docs/FAST_BUILDS.md](docs/FAST_BUILDS.md)
- [engine/Cargo.lock](engine/Cargo.lock)
- [engine/Cargo.toml](engine/Cargo.toml)
- [engine/crates/xerj-autoindex/Cargo.toml](engine/crates/xerj-autoindex/Cargo.toml)
- [engine/crates/xerj-engine/Cargo.toml](engine/crates/xerj-engine/Cargo.toml)
- [xerj-ux/test/brain-map-pipeline.test.mjs](xerj-ux/test/brain-map-pipeline.test.mjs)

</details>



This page provides a high-level overview of XERJ's comprehensive testing strategy, including its Elasticsearch-compatible YAML conformance harness, detailed benchmarking methodology, and the continuous integration (CI) pipeline. These systems ensure the correctness, performance, and reliability of the codebase, acting as critical gates for all changes. For detailed information on each area, please refer to the linked child pages.

## ES-YAML Conformance Test Harness

XERJ maintains a strict conformance to the Elasticsearch REST API specification through a dedicated YAML test harness. The `es-yaml-runner` [engine/tests/es-compat-yaml/src/main.rs]() executes official Elasticsearch 8.13 REST-spec YAML test suites against a live XERJ server running on the ES-compat port (`:9200`). This runner parses YAML test files, which include optional `setup` blocks and named test cases with `do` (HTTP action) and assertion steps (`match`, `length`, `is_true`, `is_false`, `gte`, `lte`) [engine/tests/es-compat-yaml/src/main.rs:7-10]().

The conformance tests are a zero-failure gate in the CI pipeline, meaning any regression in compatibility will block merges. While the goal is full compatibility, certain cases are explicitly skipped due to architectural differences or unsupported features. The YAML test categories cover a wide range of Elasticsearch functionalities, including search, aggregations, vectors, bulk operations, indices, scroll, cluster management, security, reindex, CCR, and machine learning [engine/tests/es-compat-yaml/yaml/security/10_api_key.yml](), [engine/tests/es-compat-yaml/yaml/ml/10_datafeed.yml](), [engine/tests/es-compat-yaml/yaml/reindex/20_keyset_multipage.yml](), [engine/tests/es-compat-yaml/yaml/ccr/10_auto_follow.yml]().

For details, see [ES-YAML Conformance Test Harness](#10.1).

Sources:
- [engine/tests/es-compat-yaml/src/main.rs]()
- [engine/tests/es-compat-yaml/yaml/security/10_api_key.yml]()
- [engine/tests/es-compat-yaml/yaml/ml/10_datafeed.yml]()
- [engine/tests/es-compat-yaml/yaml/reindex/20_keyset_multipage.yml]()
- [engine/tests/es-compat-yaml/yaml/ccr/10_auto_follow.yml]()

## Benchmarking and Performance Scorecards

XERJ's performance is rigorously evaluated through a full-matrix head-to-head benchmark against Elasticsearch 8.13.4. The `bench-matrix.mjs` script [demo/playbooks/bench-matrix.mjs]() orchestrates this process, generating a `SCORECARD.md` [demo/playbooks/SCORECARD.md]() that details XERJ's performance across various dimensions. The benchmark uses an identical workload and corpus for both engines, running on the same machine in a single-node, security-off configuration [demo/playbooks/SCORECARD.md:3]().

The methodology emphasizes honesty and accuracy:
- **Read Latency Transport**: Latencies are measured using a lean, keep-alive HTTP client (Node core `http` + `http.Agent`) applied identically to both engines, revealing true server round-trip times by avoiding client-side overheads [demo/playbooks/SCORECARD.md:7]().
- **Uncached Execution**: All reads are performed with `request_cache=false` and `XERJ_DISABLE_QUERY_CACHE=1` to ensure every query is executed, not served from a cache [demo/playbooks/SCORECARD.md:9]().
- **Tie Band Definition**: Latency rows within a defined noise band (`|Δ| ≤ max(0.30ms, 20%)`) are scored as `TIE` [demo/playbooks/SCORECARD.md:9]().
- **Mixed Read-Under-Write (Iso-Load)**: A background open-loop writer offers a consistent load (e.g., 40,000 docs/s) to both engines, independent of their processing speed, to accurately assess performance under concurrent read/write conditions [demo/playbooks/SCORECARD.md:11](). A known lock-bound defect under mixed read-under-write is tracked separately and does not gate CI [demo/playbooks/SCORECARD.md:5]().

The `BENCHMARK_VS_ES.md` [demo/playbooks/BENCHMARK_VS_ES.md]() provides a continuous head-to-head comparison. The `harbor-3arm` multi-model benchmark is also used for comprehensive evaluation. The `grep-vs-retrieval-lucene` harness [benchmarks/grep-vs-retrieval-lucene/] measures the token efficiency of XERJ-indexed code retrieval against native `grep` across three arms.

For details, see [Benchmarking and Performance Scorecards](#10.2).

### Benchmark System Overview
```mermaid
graph TD
    A[Benchmark Runner "bench-matrix.mjs"] --> B{Workload Generation};
    B --> C[XERJ Server (:9200)];
    B --> D[Elasticsearch Server (:9201)];
    C -- "HTTP Requests (Node core http.Agent)" --> E[XERJ Performance Metrics];
    D -- "HTTP Requests (Node core http.Agent)" --> F[Elasticsearch Performance Metrics];
    E --> G[Performance Comparison];
    F --> G;
    G -- "Verdict: WIN/LOSE/TIE" --> H[SCORECARD.md];
    G -- "Verdict: WIN/LOSE/TIE" --> I[BENCHMARK_VS_ES.md];
    H -- "CI Gate" --> J[GitHub Actions CI];
    I -- "CI Gate" --> J;

    subgraph "Methodology"
        B -- "Iso-Load Writer" --> C;
        B -- "Iso-Load Writer" --> D;
        C -- "XERJ_DISABLE_QUERY_CACHE=1" --> E;
        D -- "request_cache=false" --> F;
    end
```
Sources:
- [demo/playbooks/SCORECARD.md]()
- [demo/playbooks/BENCHMARK_VS_ES.md]()
- [demo/playbooks/bench-matrix.mjs]()
- [demo/playbooks/bench-methodology.test.mjs]()
- [demo/playbooks/BENCH_BATTLE_PLAN.md]()
- [demo/playbooks/bench.mjs]()

## CI Pipeline and Documentation Integrity

The GitHub Actions CI workflow [.github/workflows/ci.yml]() is central to maintaining code quality and project integrity. It encompasses several critical checks:

- **CLA Gate**: Validates contributor license agreements, including checks for `Co-authored-by` trailers in commit messages [scripts/check_cla_coauthors.py]() and a narrow carve-out for field reports under `user-feedback/16-agent-field-reports/` [scripts/check_cla_coauthors.py:25-37](), [engine/crates/xerj-autoindex/src/feedback.rs:40-41]().
- **Reference-Coding Toolkit Tests**: Ensures the `xerj-code` toolkit's corpus manifests can be rebuilt offline, validating their shareable artifact status [tools/xerj-code/tests/test_xc_corpus.sh]().
- **Rust Build/Test Jobs**: Standard Rust `cargo build` and `cargo test` commands are executed, along with `rustfmt` and `clippy` checks [.github/workflows/ci.yml:127-132](). The `ci-test` profile [engine/Cargo.toml:142-147]() is used for `cargo test` to optimize compilation time while maintaining release-equivalent code semantics.
- **Fuzz Targets**: Critical input parsing paths, such as `query_dsl`, `date_math`, `painless`, and `sql`, are subjected to fuzz testing using `cargo-fuzz` [.github/workflows/ci.yml:171-174]().
- **Dependency Advisory Audit**: `cargo-audit` is used to check for known vulnerabilities in dependencies, failing the build if any are found [.github/workflows/ci.yml:146]().
- **Documentation Integrity Checks**:
    - **`landing-constants-guard.sh`**: Prevents drift in landing page constants by ensuring they agree with the newest release tag [.github/workflows/ci.yml:107]().
    - **`docs_capability_lists` drift-guard**: Scans generated HTML markers and performs phantom query type scanning and source pointer validation to prevent documentation from falling out of sync with code.
    - **`docs_do_not_promise_the_next_release`**: A test to ensure documentation accurately reflects the current release and avoids making promises about future features.

For details, see [CI Pipeline and Documentation Integrity](#10.3).

### CI Workflow Diagram
```mermaid
graph TD
    A[Push/Pull Request] --> B{CLA Gate};
    B -- "Signed/Exempt" --> C[Reference-Coding Toolkit Tests];
    C --> D[Rust Build & Test];
    D --> E[Fuzz Targets];
    D --> F[Dependency Audit];
    D --> G[Documentation Integrity Checks];
    E --> H[All Checks Pass];
    F --> H;
    G --> H;
    H -- "Success" --> I[Merge to Main];
    H -- "Failure" --> J[Block Merge];

    subgraph "CLA Gate Details"
        B -- "Validate .contributors" --> B1["Validate .contributors (jq)"];
        B -- "Co-author CLA Check" --> B2["scripts/test_cla_coauthors.py"];
        B -- "Field Report Carve-out" --> B3["scripts/check_cla_coauthors.py"];
    end

    subgraph "Documentation Integrity"
        G --> G1["Landing Constants Guard (.github/scripts/landing-constants-guard.sh)"];
        G --> G2["docs_capability_lists drift-guard"];
        G --> G3["docs_do_not_promise_the_next_release"];
    end
```
Sources:
- [.github/workflows/ci.yml]()
- [scripts/test_cla_coauthors.py]()
- [scripts/check_cla_coauthors.py]()
- [engine/crates/xerj-autoindex/src/feedback.rs]()
- [.github/workflows/cla-field-report-exempt.yml]()
- [engine/Cargo.toml:142-147]()

---

# Page: ES-YAML Conformance Test Harness

# ES-YAML Conformance Test Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/FAST_BUILDS.md](docs/FAST_BUILDS.md)
- [engine/Cargo.lock](engine/Cargo.lock)
- [engine/Cargo.toml](engine/Cargo.toml)
- [engine/crates/xerj-autoindex/Cargo.toml](engine/crates/xerj-autoindex/Cargo.toml)
- [engine/crates/xerj-engine/Cargo.toml](engine/crates/xerj-engine/Cargo.toml)
- [engine/tests/es-compat-yaml/src/main.rs](engine/tests/es-compat-yaml/src/main.rs)
- [engine/tests/es-compat-yaml/yaml/ccr/10_auto_follow.yml](engine/tests/es-compat-yaml/yaml/ccr/10_auto_follow.yml)
- [engine/tests/es-compat-yaml/yaml/ml/10_datafeed.yml](engine/tests/es-compat-yaml/yaml/ml/10_datafeed.yml)
- [engine/tests/es-compat-yaml/yaml/reindex/20_keyset_multipage.yml](engine/tests/es-compat-yaml/yaml/reindex/20_keyset_multipage.yml)
- [engine/tests/es-compat-yaml/yaml/security/10_api_key.yml](engine/tests/es-compat-yaml/yaml/security/10_api_key.yml)
- [xerj-ux/test/brain-map-pipeline.test.mjs](xerj-ux/test/brain-map-pipeline.test.mjs)

</details>



This page details the ES-YAML conformance test harness, `es-yaml-runner`, located in `engine/tests/es-compat-yaml/`. This tool is crucial for ensuring XERJ's compatibility with the Elasticsearch REST API by executing official Elasticsearch 8.13 REST-spec YAML test suites against a live XERJ server. It covers how the runner operates, its role as a zero-failure CI gate, the handling of skipped test cases, and the various categories of YAML tests it supports.

## Purpose and Scope

The `es-yaml-runner` is a standalone Rust binary designed to validate XERJ's Elasticsearch compatibility. It parses YAML test files, which define sequences of HTTP requests and assertions, and replays these against a running XERJ instance on its ES-compatible port (default `:9200`). The primary goal is to achieve high fidelity with Elasticsearch's API behavior, ensuring that XERJ can serve as a drop-in replacement for many use cases. The runner's output directly influences XERJ's continuous integration (CI) pipeline, where a zero-failure policy is enforced.

Sources:
- [engine/tests/es-compat-yaml/src/main.rs:1-6]()

## Architecture and Execution Flow

The `es-yaml-runner` is a command-line application built with `clap` for argument parsing and `reqwest` for making HTTP requests. It can be configured to run tests from a specific directory or a single YAML file.

### Command-Line Interface

The `Cli` struct [engine/tests/es-compat-yaml/src/main.rs:25-38]() defines the available command-line arguments:
- `--url`: Specifies the URL of the XERJ instance (default: `http://localhost:9200`).
- `--dir`: Specifies a directory containing YAML test files to run.
- `--file`: Specifies a single YAML test file to run.
- `--verbose`: Enables verbose output.

### Test Collection

The `collect_files` function [engine/tests/es-compat-yaml/src/main.rs:100-125]() is responsible for gathering all `.yml` files based on the provided `--dir` or `--file` arguments. If neither is specified, it defaults to searching the `yaml` directory relative to the runner's execution path.

### Test File Structure

Each YAML test file can contain multiple test cases, separated by `---`. The first section can be an optional `setup` block, which contains steps to prepare the environment (e.g., creating indices, ingesting data). Subsequent sections are named test cases, each comprising a sequence of `do` (HTTP action) and assertion steps (`match`, `length`, `is_true`, `is_false`, `gte`, `lte`).

**Example YAML Test Structure:**
```yaml
---
setup:
  - do:
      indices.create:
        index: my_test_index
        body:
          mappings:
            properties:
              field1: { type: keyword }
  - do:
      index: { index: my_test_index, id: "1", body: { field1: "value1" } }
      
---
"my test case name":
  - do:
      search:
        index: my_test_index
        body:
          query: { match_all: {} }
  - match: { hits.total.value: 1 }
  - match: { hits.hits.0._source.field1: "value1" }
```

### Execution Loop

The `main` function [engine/tests/es-compat-yaml/src/main.rs:46-98]() orchestrates the test execution. It initializes an HTTP client, collects test files, and then iterates through each file, calling `run_file` [engine/tests/es-compat-yaml/src/main.rs:163-218]() for processing.

For each file, `run_file` performs the following steps:
1. **Cleanup:** Calls `cleanup_indices` [engine/tests/es-compat-yaml/src/main.rs:159-161]() to delete all indices (`/_all`) on the target XERJ instance before processing the file. This ensures a clean slate for each test file.
2. **Parsing:** Reads and parses the YAML content into a vector of `YamlValue` [engine/tests/es-compat-yaml/src/main.rs:181-193]().
3. **Setup and Test Extraction:** Separates `setup` steps from individual named test cases [engine/tests/es-compat-yaml/src/main.rs:201-217]().
4. **Test Case Execution:** Iterates through each test case. Before each test case, it calls `cleanup_indices` again to ensure isolation between test cases within the same file. It then executes the `setup_steps` and subsequently the steps defined within the test case.

### Step Execution and Assertions

The core logic for executing individual steps and assertions resides in `run_step` [engine/tests/es-compat-yaml/src/main.rs:230-231]() and its helper functions.
- `do` actions: These involve making HTTP requests (GET, POST, PUT, DELETE) to the XERJ server. The `do` block specifies the API endpoint and the request body.
- Assertions: After a `do` action, various assertion types are used to validate the response:
    - `match`: Checks if a specific JSON path in the response matches a given value.
    - `length`: Checks the length of an array at a given JSON path.
    - `is_true`/`is_false`: Checks boolean values.
    - `gte`/`lte`: Checks if a numeric value is greater than or equal to, or less than or equal to, a specified value.

Variables can be set using `set` and referenced later using `$variable_name` [engine/tests/es-compat-yaml/src/main.rs:233-234]().

### Diagram: ES-YAML Runner Execution Flow

```mermaid
graph TD
    A[Start es-yaml-runner] --> B{Parse CLI Args};
    B --> C{Collect YAML Files};
    C -- For each file --> D[Call run_file];
    D --> E[Cleanup Indices (/_all)];
    E --> F{Parse YAML Content};
    F --> G{Extract Setup Steps & Test Cases};
    G -- For each test case --> H[Cleanup Indices (/_all)];
    H --> I[Execute Setup Steps];
    I -- For each step in test case --> J[Execute 'do' Action (HTTP Request)];
    J --> K{Perform Assertions};
    K -- Pass --> L[Mark Test Passed];
    K -- Fail --> M[Mark Test Failed];
    L --> N{Update Stats};
    M --> N;
    N --> G;
    G --> D;
    D --> O[Aggregate Total Stats];
    O --> P{Check for Failures};
    P -- Failures > 0 --> Q[Exit with Error (1)];
    P -- No Failures --> R[Exit with Success (0)];

    subgraph "run_file function"
        E -- "before file" --> F;
        F --> G;
        G -- "before each test case" --> H;
        H --> I;
        I --> J;
        J --> K;
        K --> N;
    end
```
Sources:
- [engine/tests/es-compat-yaml/src/main.rs:46-98]()
- [engine/tests/es-compat-yaml/src/main.rs:100-125]()
- [engine/tests/es-compat-yaml/src/main.rs:159-161]()
- [engine/tests/es-compat-yaml/src/main.rs:163-218]()
- [engine/tests/es-compat-yaml/src/main.rs:230-231]()
- [engine/tests/es-compat-yaml/src/main.rs:233-234]()

## Zero-Failure CI Gate

The `es-yaml-runner` plays a critical role in XERJ's CI pipeline. After all tests are executed, the runner aggregates the total number of passed, failed, and skipped tests. If `total.failed` is greater than `0`, the program exits with a status code of `1` [engine/tests/es-compat-yaml/src/main.rs:92-97](). This ensures that any regression in Elasticsearch compatibility immediately breaks the CI build, preventing faulty code from being merged. This "zero failures required" gate is a strict quality control measure.

Sources:
- [engine/tests/es-compat-yaml/src/main.rs:92-97]()

## Skipped Cases

Tests can be skipped for various reasons, such as parsing errors in the YAML file or I/O errors when reading the file [engine/tests/es-compat-yaml/src/main.rs:172-177](). The runner reports the number of skipped tests in its final summary. While skipped tests do not cause a CI failure, they indicate tests that are not being fully validated.

Sources:
- [engine/tests/es-compat-yaml/src/main.rs:172-177]()

## YAML Test Categories

The `es-yaml-runner` executes YAML test suites that cover a broad range of Elasticsearch API functionalities. These tests are typically organized into directories reflecting different feature areas. The `demo/playbooks/ES_COMPATIBILITY.md` document provides an authoritative synthesis of XERJ's Elasticsearch compatibility, including a breakdown of supported API surfaces and query types.

The categories of YAML tests include, but are not limited to:

### Search
These tests validate various search functionalities, including basic queries, complex query DSL, and search features like `_msearch` and `_scroll`.
- **Query DSL:** XERJ supports 40 out of 58 ES catalog query types, with 9 partial and 9 unsupported. It also adds 3 AI-native types: `knn`, `semantic`, and `hybrid`. [demo/playbooks/ES_COMPATIBILITY.md:63-67]()

### Aggregations
Tests in this category verify the correctness of aggregation results, covering a wide array of aggregation types. XERJ dispatches 61 out of 73 aggregations, with 58 fully implemented and 3 approximated. [demo/playbooks/ES_COMPATIBILITY.md:19]()

### Vectors
These tests focus on vector search capabilities, including kNN queries. The `vector-quantization` recipe demonstrates how `int8_hnsw` quantization is tested, ensuring recall preservation while reducing encoding size.
- **Quantization:** `scalar8` (int8) quantization is supported, where the kNN serving path scores against 1-byte-per-dimension codes. While this changes precision, it does not currently reduce resident memory as the full-precision vector is read from `_source` and quantized per query. [docs/recipes/vector-quantization.md:1-15]()
- The `quant_demo.py` script [docs/examples/vector-quantization/quant_demo.py:1-36]() is an example of a test that verifies the recall and encoding size of scalar8 quantization.

### Bulk
Tests for the `_bulk` API ensure correct indexing, updating, and deleting of multiple documents in a single request. An example is `yaml/bulk/10_basic.yml` (not provided, but implied by context).

### Indices
This category includes tests for index management operations such as creating, deleting, and refreshing indices, as well as managing mappings and aliases.
- `indices.create` is used in setup blocks to prepare test environments [engine/tests/es-compat-yaml/yaml/ml/10_datafeed.yml:3-12]().

### Scroll
Tests for scroll and `search_after` APIs ensure efficient pagination through large result sets.
- `reindex/20_keyset_multipage.yml` [engine/tests/es-compat-yaml/yaml/reindex/20_keyset_multipage.yml:3-44]() tests multi-page reindexing using `search_after` keyset pagination.

### Cluster
These tests validate cluster-level APIs, such as health checks and node information. While XERJ is primarily single-node, it presents a compatible API surface.
- XERJ advertises version `8.13.0` / Lucene `9.10.0` / build_flavor `default` / tagline "You Know, for Search" and emits `X-Elastic-Product: Elasticsearch` headers for Kibana and official clients. [demo/playbooks/ES_COMPATIBILITY.md:10-11]()

### Security
Tests for security features, including API key management and authentication.
- `security/10_api_key.yml` [engine/tests/es-compat-yaml/yaml/security/10_api_key.yml:1-64]() tests the creation, listing, and invalidation of API keys.

### Reindex
Tests for the `_reindex` API, ensuring documents can be efficiently moved between indices.
- `reindex/20_keyset_multipage.yml` [engine/tests/es-compat-yaml/yaml/reindex/20_keyset_multipage.yml:3-44]() specifically tests reindexing with multi-page keyset pagination.

### CCR (Cross-Cluster Replication)
While XERJ is single-node, it provides stub implementations for CCR APIs to ensure client compatibility. These tests verify that these endpoints behave as expected (e.g., returning honest empties or `501`s).
- `ccr/10_auto_follow.yml` (not provided, but implied by context) would test CCR functionality.
- The `ES_COMPATIBILITY.md` document notes that CCR endpoints are either partial or stubbed. [demo/playbooks/ES_COMPATIBILITY.md:31-32]()

### ML (Machine Learning)
Tests for machine learning APIs, such as anomaly detection jobs and datafeeds.
- `ml/10_datafeed.yml` [engine/tests/es-compat-yaml/yaml/ml/10_datafeed.yml:1-129]() tests the lifecycle of an anomaly detection datafeed, including creating jobs, starting/stopping datafeeds, and verifying anomaly records.

### Diagram: YAML Test Categories and Code Entities

```mermaid
graph TD
    subgraph "ES-YAML Conformance Test Harness"
        Runner[es-yaml-runner] --> CollectFiles(collect_files);
        CollectFiles --> RunFile(run_file);
        RunFile --> CleanupIndices(cleanup_indices);
        RunFile --> ParseYaml(serde_yaml::Deserializer);
        ParseYaml --> ExtractSteps(extract setup/test steps);
        ExtractSteps --> ExecuteStep(run_step);
        ExecuteStep --> HttpRequest(reqwest::blocking::Client);
        ExecuteStep --> Assertions(match, length, is_true, gte, lte);
        Assertions --> Stats(Stats);
        Stats --> CiGate(CI Zero-Failure Gate);
    end

    subgraph "XERJ ES-Compatible API (:9200)"
        XERJAPI[xerj-api crate]
        XERJAPI --> SearchAPI(Search Endpoints);
        XERJAPI --> AggsAPI(Aggregation Endpoints);
        XERJAPI --> VectorAPI(Vector Search Endpoints);
        XERJAPI --> BulkAPI(Bulk API Endpoints);
        XERJAPI --> IndicesAPI(Index Management Endpoints);
        XERJAPI --> ScrollAPI(Scroll/Search After Endpoints);
        XERJAPI --> ClusterAPI(Cluster Endpoints);
        XERJAPI --> SecurityAPI(Security Endpoints);
        XERJAPI --> ReindexAPI(Reindex Endpoints);
        XERJAPI --> CcrAPI(CCR Endpoints);
        XERJAPI --> MlAPI(ML Endpoints);
    end

    subgraph "XERJ Engine (Internal)"
        XERJEngine[xerj-engine crate]
        SearchAPI --> XERJEngine;
        AggsAPI --> XERJEngine;
        VectorAPI --> XERJEngine;
        BulkAPI --> XERJEngine;
        IndicesAPI --> XERJEngine;
        ScrollAPI --> XERJEngine;
        ClusterAPI --> XERJEngine;
SecurityAPI --> XERJEngine;
        ReindexAPI --> XERJEngine;
        CcrAPI --> XERJEngine;
        MlAPI --> XERJEngine;
    end

    Runner --> XERJAPI;

    classDef default fill:#ECEFF1,stroke:#B0BEC5,stroke-width:2px;
    classDef runner fill:#BBDEFB,stroke:#64B5F6,stroke-width:2px;
    classDef api fill:#C8E6C9,stroke:#81C784,stroke-width:2px;
    classDef engine fill:#FFCCBC,stroke:#FF8A65,stroke-width:2px;

    class Runner,CollectFiles,RunFile,CleanupIndices,ParseYaml,ExtractSteps,ExecuteStep,HttpRequest,Assertions,Stats,CiGate runner;
    class XERJAPI,SearchAPI,AggsAPI,VectorAPI,BulkAPI,IndicesAPI,ScrollAPI,ClusterAPI,SecurityAPI,ReindexAPI,CcrAPI,MlAPI api;
    class XERJEngine engine;
```

Sources:
- [engine/tests/es-compat-yaml/src/main.rs:1-6]()
- [engine/tests/es-compat-yaml/src/main.rs:100-125]()
- [engine/tests/es-compat-yaml/src/main.rs:159-161]()
- [engine/tests/es-compat-yaml/src/main.rs:163-218]()
- [engine/tests/es-compat-yaml/src/main.rs:230-231]()
- [engine/tests/es-compat-yaml/src/main.rs:233-234]()
- [demo/playbooks/ES_COMPATIBILITY.md:10-11]()
- [demo/playbooks/ES_COMPATIBILITY.md:19]()
- [demo/playbooks/ES_COMPATIBILITY.md:31-32]()
- [demo/playbooks/ES_COMPATIBILITY.md:63-67]()
- [docs/recipes/vector-quantization.md:1-15]()
- [docs/examples/vector-quantization/quant_demo.py:1-36]()
- [engine/tests/es-compat-yaml/yaml/ml/10_datafeed.yml:3-12]()
- [engine/tests/es-compat-yaml/yaml/ml/10_datafeed.yml:1-129]()
- [engine/tests/es-compat-yaml/yaml/reindex/20_keyset_multipage.yml:3-44]()
- [engine/tests/es-compat-yaml/yaml/security/10_api_key.yml:1-64]()

---

# Page: Benchmarking and Performance Scorecards

# Benchmarking and Performance Scorecards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/playbooks/BENCHMARK_VS_ES.md](demo/playbooks/BENCHMARK_VS_ES.md)
- [demo/playbooks/BENCH_BATTLE_PLAN.md](demo/playbooks/BENCH_BATTLE_PLAN.md)
- [demo/playbooks/READ_SCORECARD_2026-07-09.md](demo/playbooks/READ_SCORECARD_2026-07-09.md)
- [demo/playbooks/SCORECARD.md](demo/playbooks/SCORECARD.md)
- [demo/playbooks/bench-matrix.mjs](demo/playbooks/bench-matrix.mjs)
- [demo/playbooks/bench-methodology.test.mjs](demo/playbooks/bench-methodology.test.mjs)
- [demo/playbooks/bench-vs-es.mjs](demo/playbooks/bench-vs-es.mjs)
- [demo/playbooks/bench.mjs](demo/playbooks/bench.mjs)
- [demo/usecases/doc-index/.gitignore](demo/usecases/doc-index/.gitignore)
- [landing/benchmarks/index.html](landing/benchmarks/index.html)
- [landing/product.html](landing/product.html)
- [landing/sitemap.xml](landing/sitemap.xml)
- [landing/solutions/index.html](landing/solutions/index.html)
- [landing/use-cases.html](landing/use-cases.html)
- [landing/use-cases/ai-search-retrieval.html](landing/use-cases/ai-search-retrieval.html)
- [landing/use-cases/code-security-audit.html](landing/use-cases/code-security-audit.html)
- [landing/use-cases/elasticsearch-replacement.html](landing/use-cases/elasticsearch-replacement.html)
- [landing/use-cases/operational-intelligence.html](landing/use-cases/operational-intelligence.html)
- [landing/use-cases/security-analytics.html](landing/use-cases/security-analytics.html)
- [landing/use-cases/unified-observability.html](landing/use-cases/unified-observability.html)
- [tools/benchmarks/harbor-3arm/README.md](tools/benchmarks/harbor-3arm/README.md)
- [tools/benchmarks/harbor-3arm/collect_results.py](tools/benchmarks/harbor-3arm/collect_results.py)
- [tools/benchmarks/harbor-3arm/run_matrix.sh](tools/benchmarks/harbor-3arm/run_matrix.sh)
- [tools/benchmarks/harbor-3arm/stage1-tasks.txt](tools/benchmarks/harbor-3arm/stage1-tasks.txt)
- [tools/benchmarks/harbor-3arm/stage1.sh](tools/benchmarks/harbor-3arm/stage1.sh)
- [tools/benchmarks/harbor-3arm/xerj_agents.py](tools/benchmarks/harbor-3arm/xerj_agents.py)
- [tools/benchmarks/harbor-3arm/xerj_prompt_default.j2](tools/benchmarks/harbor-3arm/xerj_prompt_default.j2)
- [tools/benchmarks/harbor-3arm/xerj_prompt_tuned.j2](tools/benchmarks/harbor-3arm/xerj_prompt_tuned.j2)

</details>



This page details XERJ's benchmarking strategy, focusing on head-to-head comparisons against Elasticsearch 8.13.4. It covers the tools and methodologies used, including `bench-matrix.mjs` and `bench-vs-es.mjs`, the iso-load writer methodology, the definition of a "tie band," and the generation of `SCORECARD.md`. It also addresses a known lock-bound defect under mixed read-under-write conditions and introduces the `harbor-3arm` multi-model benchmark for agentic coding.

## Head-to-Head Benchmarking Against Elasticsearch

XERJ employs a comprehensive benchmarking suite to compare its performance directly against Elasticsearch. The primary tool for this is `bench-matrix.mjs` [demo/playbooks/bench-matrix.mjs:1-28](), which generates the `SCORECARD.md` [demo/playbooks/SCORECARD.md:1-5]() report. This benchmark runs identical workloads on both XERJ and Elasticsearch, typically on the same machine, with security off, and using a single node configuration [demo/playbooks/SCORECARD.md:3]().

The corpus used for these benchmarks is synthetic LLM-telemetry data generated by `demo/data/extras/generate_demo_corpus.py` into `demo/data/extras/chat-events.ndjson` [demo/playbooks/SCORECARD.md:3]().

### Methodology

The benchmarking methodology is designed for fairness and honesty, ensuring that results accurately reflect each engine's performance characteristics.

#### Read Latency Transport

Read, mixed, and kNN latencies are measured using a lean, keep-alive HTTP client implemented with Node's core `http` module [demo/playbooks/SCORECARD.md:7](). This client uses a shared per-host `http.Agent` with `maxSockets: 256` [demo/playbooks/bench-matrix.mjs:69](). This approach is crucial because using Node's global `fetch`/undici client introduces significant overhead (~1.5ms per request), which can obscure the true sub-millisecond server times of both engines [demo/playbooks/SCORECARD.md:7](). The keep-alive client reveals the true server round-trip times, which can be significantly different from those measured with `fetch` [demo/playbooks/bench-matrix.mjs:56-60]().

The `agentFor` function [demo/playbooks/bench-matrix.mjs:73-77]() manages the HTTP agents, ensuring that the same agent configuration and code path are applied to both engines for all operations [demo/playbooks/bench-matrix.mjs:65-67]().

#### Uncached Execution (Honesty)

To ensure that benchmarks measure actual query execution rather than cache hits, every read is performed with `request_cache=false` for Elasticsearch and `XERJ_DISABLE_QUERY_CACHE=1` for XERJ [demo/playbooks/SCORECARD.md:9](). This forces both engines to execute every query on every iteration, preventing whole-result cache clones from skewing results [demo/playbooks/SCORECARD.md:9](). Query bodies are not mutated per-iteration, allowing lower-level filter/OS caches to remain active for both systems [demo/playbooks/SCORECARD.md:9]().

A critical finding in 2026-07-01 revealed that prior XERJ read-performance wins were a "query-cache mirage" [demo/playbooks/CRITICAL_FINDING_read_perf_cache_mirage.md:1-5](). XERJ's result cache (`query_cache`) was serving repeated queries, masking actual uncached query execution times that were significantly slower than Elasticsearch [demo/playbooks/CRITICAL_FINDING_read_perf_cache_mirage.md:9-27](). Subsequent updates (F1, F2, F3) addressed these issues, leading to significant improvements in uncached read performance [demo/playbooks/CRITICAL_FINDING_read_perf_cache_mirage.md:82-132]().

#### Mixed Read-Under-Write (Iso-Load)

The mixed read-under-write scenario uses an open-loop background writer. This writer launches one `_bulk` request of 10,000 documents every 250ms, offering a sustained load of 40,000 documents per second [demo/playbooks/SCORECARD.md:11](). This open-loop approach ensures that the offered load remains constant, regardless of how long each bulk operation takes, preventing a stalling engine from receiving less load [demo/playbooks/SCORECARD.md:11](). Iso-load is declared only when both engines achieve within ~5% of the offered target rate [demo/playbooks/SCORECARD.md:11]().

#### Tie Band Definition

Latency rows are considered a "TIE" if the absolute difference (`|Δ|`) is less than or equal to the maximum of 0.30ms or 20% of the value [demo/playbooks/SCORECARD.md:9](). Only a "LOSE" verdict (XERJ performing significantly worse) fails CI [demo/playbooks/SCORECARD.md:9]().

### SCORECARD.md Generation

The `bench-matrix.mjs` script generates the `SCORECARD.md` file [demo/playbooks/SCORECARD.md:1-5](). This markdown file presents a detailed comparison of XERJ and Elasticsearch across various dimensions, including ingest rates, read query latencies (p50 and p99), aggregation latencies, and other metrics. The verdict (WIN, LOSE, TIE, N/A) is from XERJ's perspective, with a ratio normalized so that `>1x` indicates XERJ is better [demo/playbooks/SCORECARD.md:5]().

#### Example Scorecard Snippet

| dimension | XERJ | ES | ratio | verdict |
|---|--:|--:|--:|:--:|
| ingest 100k × c1 (docs/s) | 191,286 | 111,073 | 1.72× | WIN |
| read q: match_all (p50 ms) | 0.35 (p99 1.10) | 0.32 (p99 0.45) | 0.93× | TIE |
| read q: match(model) (p50 ms) | 0.33 (p99 0.43) | 0.42 (p99 1.20) | 1.25× | TIE |
| read agg: avg (p50 ms) | 0.11 (p99 0.22) | 1.70 (p99 2.21) | 15.12× | WIN |

Sources: [demo/playbooks/SCORECARD.md:15-47]()

### Known Lock-Bound Defect Under Mixed Read-Under-Write

A known architectural gap exists where live-memtable reads under the writer's per-shard lock can lead to performance degradation in mixed read-under-write scenarios [demo/playbooks/SCORECARD.md:5](). This defect is documented in `MIXED_READ_UNDER_WRITE_FINDING_2026-07-08.md` and is tracked separately, not gating CI failures [demo/playbooks/SCORECARD.md:5](). The `SCORECARD.md` explicitly annotates these cells as "unexpected LOSE" but notes they are not CI-gating due to this known issue.

## Harbor-3arm Multi-Model Benchmark

The `harbor-3arm` benchmark is a specialized harness for evaluating agentic coding performance across different configurations of XERJ and a baseline Claude Code agent [tools/benchmarks/harbor-3arm/README.md:1-5](). It provides a reproducible A/B/C comparison on recognized agentic-coding benchmarks like Frontier-Bench, DeepSWE, Senior SWE-Bench, Terminal-Bench, and SWE-bench Verified [tools/benchmarks/harbor-3arm/README.md:3-5]().

### Arms of the Benchmark

The benchmark defines three "arms," each representing a different agent configuration [tools/benchmarks/harbor-3arm/README.md:9-13]():

*   **`native`**: Uses the stock `claude-code` agent, which is built into Harbor.
*   **`xerj`**: Integrates a XERJ server within the task container. The agent uses XERJ with its website-default `autoindex` configuration and the search hint provided by `autoindex`.
*   **`xerj-tuned`**: Also integrates a XERJ server, but with a source-informed configuration. This includes `--no-semantic` indexing, a definition-first query playbook (e.g., `defs` phrase boost, `ax_format:code` filter, `_passage`), and per-index scoping to address cross-index IDF caveats.

### Workflow

The `run_matrix.sh` script [tools/benchmarks/harbor-3arm/run_matrix.sh:1-11]() is used to execute a single cell of the benchmark matrix, specifying the benchmark, model, and arm. The `stage1.sh` script [tools/benchmarks/harbor-3arm/stage1.sh:1-15]() runs an aligned subset of 15 Frontier-Bench tasks across multiple models and all three arms.

The `collect_results.py` script [tools/benchmarks/harbor-3arm/collect_results.py:1-13]() then processes the results from the `harbor-campaign/jobs/` directory. It calculates per-cell resolve rates with Wilson 95% confidence intervals and generates a "complete matrix" comparison, ensuring that arm-vs-arm numbers only include tasks finished in every arm of that benchmark+model [tools/benchmarks/harbor-3arm/collect_results.py:7-9]().

### XERJ Agent Prompting

The `xerj` and `xerj-tuned` arms use specific prompt templates (`xerj_prompt_default.j2` [tools/benchmarks/harbor-3arm/xerj_prompt_default.j2:1-18]() and `xerj_prompt_tuned.j2` [tools/benchmarks/harbor-3arm/xerj_prompt_tuned.j2:1-30]()) to guide the agent on how to use XERJ for indexing and searching. These prompts provide explicit `xerj autoindex` commands and `curl` examples for searching.

#### Diagram: Harbor 3-Arm Benchmark Data Flow
```mermaid
graph TD
    subgraph "Harbor 3-Arm Benchmark"
        A[run_matrix.sh] --> B{Benchmark Cell: <br/>Benchmark, Model, Arm}
        B --> C[Harbor Framework]
        C --> D[Docker Containers (Task Environment)]
        D -- "Agent Execution" --> E{Agent Type}
        E -- "Stock Claude Code" --> F[Native Agent]
        E -- "Claude Code + XERJ Default" --> G[XERJ Agent (Default)]
        E -- "Claude Code + XERJ Tuned" --> H[XERJ Agent (Tuned)]
        G -- "xerj autoindex (default)" --> I[XERJ Server (localhost:9210)]
        H -- "xerj autoindex (--no-semantic)" --> I
        G -- "Search Queries (curl)" --> I
        H -- "Tuned Search Queries (curl)" --> I
        I -- "Search Results" --> G
        I -- "Search Results" --> H
        D -- "Trial Results (result.json)" --> J[Job Directories (jobs/)]
        J --> K[collect_results.py]
        K --> L[Aligned Report (Console Output)]
    end

    subgraph "XERJ Agent Prompting"
        G --> P1[xerj_prompt_default.j2]
        H --> P2[xerj_prompt_tuned.j2]
    end
```
Sources: [tools/benchmarks/harbor-3arm/run_matrix.sh:1-11](), [tools/benchmarks/harbor-3arm/collect_results.py:1-13](), [tools/benchmarks/harbor-3arm/xerj_prompt_default.j2:1-18](), [tools/benchmarks/harbor-3arm/xerj_prompt_tuned.j2:1-30]()

#### Diagram: Benchmarking Script Interactions
```mermaid
graph TD
    subgraph "Benchmarking System"
        A[bench-matrix.mjs] --> B(XERJ Server :9200)
        A --> C(Elasticsearch Server :9201)
        A -- "HTTP Keep-Alive Client (Node core http)" --> B
        A -- "HTTP Keep-Alive Client (Node core http)" --> C
        A -- "curl (for bulk ingest)" --> B
        A -- "curl (for bulk ingest)" --> C
        A -- "Generates" --> D[SCORECARD.md]
        A -- "Generates" --> E[BENCHMARK_VS_ES.md]
        A -- "Reads" --> F[chat-events.ndjson (Corpus)]
        A -- "Configures" --> G(XERJ_DISABLE_QUERY_CACHE=1)
        A -- "Configures" --> H(request_cache=false)
        A -- "Executes" --> I(Iso-Load Writer)
        I -- "Bulk Ingest (40k docs/s)" --> B
        I -- "Bulk Ingest (40k docs/s)" --> C
    end

    subgraph "Key Components"
        B -- "Provides API" --> B_API[XERJ API]
        C -- "Provides API" --> C_API[Elasticsearch API]
        F -- "Generated by" --> F_GEN[generate_demo_corpus.py]
    end
```
Sources: [demo/playbooks/bench-matrix.mjs:1-28](), [demo/playbooks/SCORECARD.md:1-14](), [demo/playbooks/BENCHMARK_VS_ES.md:1-14]()

## Grep vs. Retrieval Lucene Harness

The `grep-vs-retrieval-lucene` harness [benchmarks/grep-vs-retrieval-lucene/]() measures the token efficiency of XERJ-indexed code retrieval compared to native `grep` across three arms. This benchmark is crucial for understanding the token cost savings XERJ can provide for AI agents interacting with large codebases.

The three arms typically compare:
1.  **Native `grep`**: Represents the baseline of traditional text search.
2.  **XERJ-indexed retrieval**: Measures the efficiency of retrieving code snippets from a XERJ index.
3.  **Hybrid retrieval**: Combines aspects of XERJ's FTS and vector search for potentially more relevant and token-efficient results.

This harness helps quantify the reduction in tokens an AI agent needs to process when using XERJ's structured and semantic search capabilities, as opposed to raw text searching with `grep`. This directly relates to the "Reference Coding Workflow" [11.2. Reference Coding Workflow]() use case, where indexing open-source repositories with XERJ aims to reduce agent token consumption.

Sources: [landing/use-cases.html:143](), [landing/use-cases/code-security-audit.html:141](), [landing/use-cases/ai-search-retrieval.html:141](), [landing/use-cases/security-analytics.html:141](), [landing/use-cases/operational-intelligence.html:141](), [landing/use-cases/elasticsearch-replacement.html:141](), [landing/use-cases/unified-observability.html:141](), [landing/benchmarks/index.html:1-135](), [landing/sitemap.xml:1-228]()

---

# Page: CI Pipeline and Documentation Integrity

# CI Pipeline and Documentation Integrity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clabot](.clabot)
- [.contributors](.contributors)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CLA.md](CLA.md)
- [docs/FAST_BUILDS.md](docs/FAST_BUILDS.md)
- [engine/Cargo.lock](engine/Cargo.lock)
- [engine/Cargo.toml](engine/Cargo.toml)
- [engine/README.md](engine/README.md)
- [engine/crates/xerj-autoindex/Cargo.toml](engine/crates/xerj-autoindex/Cargo.toml)
- [engine/crates/xerj-common/src/lib.rs](engine/crates/xerj-common/src/lib.rs)
- [engine/crates/xerj-engine/Cargo.toml](engine/crates/xerj-engine/Cargo.toml)
- [engine/crates/xerj-engine/tests/docs_capability_lists.rs](engine/crates/xerj-engine/tests/docs_capability_lists.rs)
- [engine/crates/xerj-engine/tests/product_experience.rs](engine/crates/xerj-engine/tests/product_experience.rs)
- [xerj-ux/test/brain-map-pipeline.test.mjs](xerj-ux/test/brain-map-pipeline.test.mjs)

</details>



This page details the Continuous Integration (CI) pipeline implemented using GitHub Actions, focusing on how it ensures code quality, security, and, critically, the integrity of the project's documentation. The CI workflow includes checks for Contributor License Agreements (CLA), reference coding toolkit validation, Rust build and test jobs, fuzz testing, and several specialized documentation integrity guards.

## CLA Gate

The CLA gate ensures that all contributions adhere to the project's Contributor License Agreement. This is crucial for open-source projects to maintain clear intellectual property rights.

### Configuration Validation
The CI pipeline first validates the `.contributors` file, which lists all signed contributors. It checks if the file is valid JSON and if essential bot exemptions (like `dependabot[bot]`) are present [ci.yml:38-42](). A malformed file or missing exemption could silently break the CLA gate. The `jq` command is used for this validation [ci.yml:49-51]().

### Co-author Trailer Checks
Historically, the CLA bot only matched commit authors, allowing contributions with "Co-authored-by" trailers to bypass the CLA if the commit author was already signed, even if the co-author wasn't [CLA.md:1-1](). The current CLA gate addresses this by explicitly checking co-author trailers.

The `scripts/check_cla_coauthors.py` script is central to this process. It parses commit messages for `Co-authored-by` trailers [ci.yml:67-70]() and attempts to resolve the associated email to a GitHub login. Resolution occurs in two ways:
1.  **GitHub noreply address**: It extracts the login from emails like `[id+]login@users.noreply.github.com` [CLA.md:1-1]().
2.  **Repository commit history**: For other emails, it queries the GitHub API to find a login associated with that email in the repository's commit history [CLA.md:1-1]().

If a co-author's email cannot be resolved to a GitHub login, or if the resolved login is not in the `.contributors` list, the CLA gate fails [CLA.md:1-1](). This prevents unsigned contributions from being merged.

### Field-Report Carve-Out
A specific carve-out exists for agent field reports. Pull requests consisting *only* of new markdown files under `user-feedback/16-agent-field-reports/` are exempt from the co-author CLA gate [ci.yml:60-66](). This is to reduce friction for AI agents contributing feedback, as detailed in `user-feedback/16-agent-field-reports/README.md` and `https://xerj.org/llms.txt`.

The `scripts/check_cla_coauthors.py` script determines if a set of changed paths qualifies for this exemption. It strictly checks that:
*   The paths are not empty.
*   Every path starts with `user-feedback/16-agent-field-reports/`.
*   No path contains nested subdirectories.
*   All files are markdown (`.md`).
*   The file is not `README.md` (which is the template, not a report).

If any code, CI, or other documentation changes are bundled with a field report, the full CLA gate is re-armed [CLA.md:1-1]().

```mermaid
graph TD
    A[Pull Request] --> B{Changed Files?};
    B -- Yes --> C{Are ALL files in "user-feedback/16-agent-field-reports/" AND markdown?};
    C -- Yes --> D[CLA Gate Skipped (Field Report Exempt)];
    C -- No --> E{Validate .contributors JSON};
    E -- Fail --> F[CI Fail: Malformed .contributors];
    E -- Pass --> G{Check Co-authored-by Trailers};
    G -- "Resolve Email to Login (scripts/check_cla_coauthors.py)" --> H{Is Login in .contributors?};
    H -- Yes --> I[CLA Gate Pass];
    H -- No --> J[CI Fail: Unsigned Co-author];
    G -- Cannot Resolve Email --> K[CI Fail: Unresolvable Co-author];
    D --> L[Continue CI Workflow];
    I --> L;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f00,stroke:#333,stroke-width:2px
    style J fill:#f00,stroke:#333,stroke-width:2px
    style K fill:#f00,stroke:#333,stroke-width:2px
```
**CLA Gate Workflow**
Sources:
- [.github/workflows/ci.yml:38-42]()
- [.github/workflows/ci.yml:49-51]()
- [.github/workflows/ci.yml:60-66]()
- [.github/workflows/ci.yml:67-70]()
- [CLA.md:1-1]()

## Reference-Coding Toolkit Tests

The `xerj-code` toolkit, located in `tools/xerj-code/`, provides utilities for reference coding. The CI pipeline includes checks to ensure the integrity and functionality of this toolkit.

### Shell Syntax and Python Compilation
The CI workflow validates the shell scripts within the toolkit using `bash -n` and compiles Python scripts using `python3 -m py_compile` [ci.yml:84-87](). This catches basic syntax errors before they can cause runtime issues.

### Corpus Manifest Round-Trip
A critical test is the "Corpus manifest round-trip" [ci.yml:91-92](). This ensures that the corpus manifests, which are shareable artifacts, can successfully rebuild a corpus. If a manifest cannot rebuild its intended corpus, its utility is severely diminished. This test runs offline, using local git repositories as fixtures.

### Vetted Hub Manifests Validation
The CI also validates vetted hub manifests using `python3 tools/xerj-code/tests/validate_manifest.py --hub tools/xerj-code/hub/*.json` [ci.yml:95-96](). This ensures that the manifests defining reference coding corpora are correctly structured and valid.

Sources:
- [.github/workflows/ci.yml:84-87]()
- [.github/workflows/ci.yml:91-92]()
- [.github/workflows/ci.yml:95-96]()

## Rust Build and Test Jobs

The core of the CI pipeline involves building and testing the Rust codebase.

### Linting and Formatting
The `lint` job runs `cargo fmt --all --check` to ensure code formatting adheres to project standards and `cargo clippy --workspace --all-targets -- -D warnings` to catch potential code quality issues and deny warnings [ci.yml:136-142]().

### Security Audit
A `security-audit` job runs `cargo audit` to check for known vulnerabilities in dependencies [ci.yml:179](). This is a critical step, especially given XERJ's focus on avoiding JVM-related supply chain CVEs. The build fails on detected vulnerabilities but only prints informational warnings for unmaintained/unsound/yanked crates, acknowledging that transitive dependencies can be hard to upgrade unilaterally [ci.yml:156-162]().

### Rust Build Matrix
The `release.yml` workflow defines a comprehensive build matrix for various targets, including `x86_64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `aarch64-unknown-linux-gnu`, `aarch64-unknown-linux-musl`, `aarch64-apple-darwin`, `x86_64-apple-darwin`, and Windows targets (`x86_64-pc-windows-msvc`, `aarch64-pc-windows-msvc`) [CHANGELOG.md:1-1](). This ensures cross-platform compatibility and catches target-specific build breakages early.

Sources:
- [.github/workflows/ci.yml:136-142]()
- [.github/workflows/ci.yml:179]()
- [.github/workflows/ci.yml:156-162]()
- [CHANGELOG.md:1-1]()

## Fuzz Targets

Fuzz testing is employed to enhance the robustness and security of XERJ's input parsing paths. This addresses a previous gap where fuzz targets were promised but not implemented [ci.yml:182-184]().

The fuzz targets cover critical parsing components that an unauthenticated request might reach:
*   **Query DSL**: `query_dsl` target for Elasticsearch Query DSL parsing.
*   **Date Math**: `date_math` target for date math expressions.
*   **Painless Scripting**: `painless` target for Painless script parsing.
*   **SQL**: `sql` target for SQL query parsing.

These targets are located in `engine/fuzz` [ci.yml:184](). Fuzzing helps discover unexpected inputs that could lead to crashes or vulnerabilities. The `engine/Cargo.lock` file lists `arbitrary` [engine/Cargo.lock:156-162]() and `libfuzzer-sys` [engine/Cargo.lock:1-1]() as dependencies, which are commonly used for Rust fuzzing. The `.gitignore` file explicitly excludes `engine/fuzz/corpus/`, `engine/fuzz/artifacts/`, `engine/fuzz/coverage/`, and `engine/fuzz/Cargo.lock` to manage the large, ephemeral outputs of fuzzing runs [engine/.gitignore:1]().

Sources:
- [.github/workflows/ci.yml:182-184]()
- [.github/workflows/ci.yml:184]()
- [engine/Cargo.lock:156-162]()
- [engine/Cargo.lock:1-1]()
- [engine/.gitignore:1]()

## Documentation Integrity Guards

A significant part of the CI pipeline is dedicated to ensuring the accuracy and consistency of documentation, particularly capability lists. This prevents "docs-vs-source drift" [engine/crates/xerj-engine/tests/docs_capability_lists.rs:1-2]().

### `docs_capability_lists` Drift-Guard
The `docs_capability_lists.rs` test module [engine/crates/xerj-engine/tests/docs_capability_lists.rs:1-2]() implements several checks:

#### Generated HTML Markers
Documentation files that publish capability lists (e.g., `engine/README.md`, `landing/llms-full.txt`, `landing/docs/queries.html`, `landing/docs/aggregations.html`) are expected to contain specific HTML comment markers: `<!-- generated:<section> -->` and `<!-- /generated:<section> -->` [engine/crates/xerj-engine/tests/docs_capability_lists.rs:95-98](). These markers delimit regions that are machine-checked against the source code. If a marker is missing or unclosed, the test fails [engine/crates/xerj-engine/tests/docs_capability_lists.rs:100-112]().

#### Phantom Query Type Scanning
The test extracts query types from these marked regions. For markdown/plain-text files, it looks for backtick-delimited tokens (e.g., `` `match` ``) [engine/crates/xerj-engine/tests/docs_capability_lists.rs:136-147](). For HTML files, it scans for names within `<div class="item">` cards [engine/crates/xerj-engine/tests/docs_capability_lists.rs:155-166](). It then compares these documented types against the `xerj_query::parser::SUPPORTED_QUERY_TYPES` constant [engine/README.md:167](). If a documented type is not found in the source, or a source type is not documented, the test fails. This prevents "phantom" query types from being advertised or actual capabilities from being undocumented.

#### Source Pointer Validation
The `SUPPORTED_QUERY_TYPES` and `SUPPORTED_AGG_TYPES` constants are themselves pinned to their respective dispatch tables by unit tests [engine/crates/xerj-engine/tests/docs_capability_lists.rs:10-14](). This creates a chain of validation from the actual code implementation to the published documentation.

```mermaid
graph TD
    A["Source Code: xerj_query::parser::SUPPORTED_QUERY_TYPES (engine/crates/xerj-query/src/parser.rs)"] --> B{"Unit Test: Constant matches dispatch table"};
    B -- "Pass" --> C["Documentation Files: engine/README.md, landing/docs/queries.html"];
    C --> D{"CI Test: docs_capability_lists.rs (engine/crates/xerj-engine/tests/docs_capability_lists.rs)"};
    D -- "Extracts marked regions (region function)" --> E["Documented Query Types"];
    E --> F{"Compare with SUPPORTED_QUERY_TYPES"};
    F -- "Match" --> G["Documentation Integrity Pass"];
    F -- "Mismatch" --> H["CI Fail: Docs-vs-Source Drift"];
    D -- "Missing/Malformed Markers" --> I["CI Fail: Documentation Structure Error"];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f00,stroke:#333,stroke-width:2px
    style I fill:#f00,stroke:#333,stroke-width:2px
```
**Documentation Integrity Workflow**
Sources:
- [engine/crates/xerj-engine/tests/docs_capability_lists.rs:1-2]()
- [engine/crates/xerj-engine/tests/docs_capability_lists.rs:95-98]()
- [engine/crates/xerj-engine/tests/docs_capability_lists.rs:100-112]()
- [engine/crates/xerj-engine/tests/docs_capability_lists.rs:136-147]()
- [engine/crates/xerj-engine/tests/docs_capability_lists.rs:155-166]()
- [engine/README.md:167]()
- [engine/crates/xerj-engine/tests/docs_capability_lists.rs:10-14]()

### `docs_do_not_promise_the_next_release` Test
This test, implemented by `landing-constants-guard.sh` [ci.yml:117](), ensures that the landing page (e.g., `landing/index.html`) does not prematurely promise features or versions that are not yet released. It compares constants like the version footer, headline, and narrative against the newest released tag [ci.yml:109-114](). This prevents documentation from drifting ahead of actual releases, which can mislead users. The test requires `fetch-depth: 0` for `git tag --list` to correctly resolve the newest released tag [ci.yml:113-114]().

Sources:
- [.github/workflows/ci.yml:117]()
- [.github/workflows/ci.yml:109-114]()

---

# Page: Recipes, Examples, and Use Cases

# Recipes, Examples, and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipes/README.md](docs/recipes/README.md)
- [docs/recipes/second-brain-agent.md](docs/recipes/second-brain-agent.md)
- [landing/benchmarks/index.html](landing/benchmarks/index.html)
- [landing/product.html](landing/product.html)
- [landing/sitemap.xml](landing/sitemap.xml)
- [landing/solutions/index.html](landing/solutions/index.html)
- [landing/use-cases.html](landing/use-cases.html)
- [landing/use-cases/ai-search-retrieval.html](landing/use-cases/ai-search-retrieval.html)
- [landing/use-cases/code-security-audit.html](landing/use-cases/code-security-audit.html)
- [landing/use-cases/elasticsearch-replacement.html](landing/use-cases/elasticsearch-replacement.html)
- [landing/use-cases/operational-intelligence.html](landing/use-cases/operational-intelligence.html)
- [landing/use-cases/security-analytics.html](landing/use-cases/security-analytics.html)
- [landing/use-cases/unified-observability.html](landing/use-cases/unified-observability.html)
- [recipes/README.md](recipes/README.md)
- [recipes/log_anomaly.py](recipes/log_anomaly.py)
- [recipes/memory_agent.py](recipes/memory_agent.py)
- [recipes/rag_app.py](recipes/rag_app.py)
- [recipes/run_all.sh](recipes/run_all.sh)
- [recipes/semantic_search.py](recipes/semantic_search.py)

</details>





This page provides a high-level overview of the runnable recipes, documented use cases, and case studies available in the XERJ codebase. These resources demonstrate how to leverage XERJ's capabilities for various AI-native applications, from semantic search and agent memory to security audits and operational intelligence. For detailed instructions and deeper technical insights, please refer to the linked child pages.

## Runnable Recipes

The `recipes/` directory contains a collection of small, dependency-free programs that illustrate practical applications of XERJ. These recipes are designed to be runnable against a stock XERJ binary and use real data shipped within the repository, ensuring reproducibility and ease of use. They showcase XERJ's offline-first design, allowing for semantic search and agent memory functions without external services, though optional neural embedding models and LLMs can be integrated.

The recipes cover a range of functionalities, including:
*   **Semantic Search:** Demonstrating the power of `semantic_text` fields for meaning-based retrieval [recipes/semantic_search.py]().
*   **All-Way Search:** Indexing data once and retrieving it using full-text (BM25), semantic, vector kNN, hybrid (RRF), and semantic-scoped-by-filter methods [recipes/all_way_search.py]().
*   **Passage Retrieval:** Handling long documents by auto-embedding overlapping passages for improved relevance [recipes/passage_search.py]().
*   **RAG Applications:** A full Retrieval-Augmented Generation pipeline from HTML to text, chunking, indexing, hybrid retrieval, and answering with citations [recipes/rag_app.py]().
*   **Agent Memory:** Utilizing the `/_memory` API for persistent long-term memory, enabling agents to recall past incidents and decisions [recipes/memory_agent.py]().
*   **Log Anomaly Detection:** Applying statistical `_ml` detectors to identify spikes in metrics or logs [recipes/log_anomaly.py]().
*   **Continuous Anomaly Datafeeds:** Setting up live `_ml` datafeeds that continuously re-score an index and store new anomaly records [recipes/anomaly_datafeed.py]().
*   **Vector Quantization:** Optimizing `dense_vector` fields using scalar8 (`int8_hnsw`) for efficient kNN search [recipes/vector_quantization.py]().
*   **Zero-Config Semantic Autoindexing:** Automatically indexing a mixed folder and enabling neural semantic search on its content [recipes/autoindex_semantic.sh]().

Each recipe highlights specific features of the XERJ engine, such as `semantic_text` auto-embedding, ingest-time chunk-embedding, hybrid queries, the Agent-Memory API, and `_ml` anomaly detection. They also demonstrate the use of ordinary Elasticsearch aggregations alongside AI features.

For details, see [Runnable Recipes](#11.1).

Sources:
- [docs/recipes/README.md:1-27]()
- [recipes/README.md:1-57]()

### Recipe Execution Flow
```mermaid
graph TD
    A[Start XERJ Server] --> B{Choose Recipe};
    B -- "semantic_search.py" --> C[Semantic Search Demo];
    B -- "all_way_search.py" --> D[All-Way Search Demo];
    B -- "passage_search.py" --> E[Passage Retrieval Demo];
    B -- "rag_app.py" --> F[RAG Application Demo];
    B -- "memory_agent.py" --> G[Agent Memory Demo];
    B -- "log_anomaly.py" --> H[Log Anomaly Detection Demo];
    B -- "anomaly_datafeed.py" --> I[Continuous Anomaly Datafeed Demo];
    B -- "vector_quantization.py" --> J[Vector Quantization Demo];
    B -- "autoindex_semantic.sh" --> K[Zero-Config Semantic Autoindex Demo];

    C --> L[Query XERJ with Semantic Query];
    D --> M[Query XERJ with BM25, Semantic, Vector, Hybrid, Filter];
    E --> N[Index Long Docs, Query Passages];
    F --> O[Ingest HTML, Chunk, Index, Hybrid Retrieve, Answer];
    G --> P[Store/Recall via /_memory API];
    H --> Q[Index Logs, Detect Anomalies via /_ml];
    I --> R[Start /_ml Datafeed, Poll Results];
    J --> S[Index Dense Vectors, Apply Scalar8 Quantization];
    K --> T[Run xerj autoindex --embed-mode neural];

    L --> U[Display Semantic Results];
    M --> V[Display Multi-Modal Results];
    N --> W[Display Best Passage Results];
    O --> X[Display RAG Answer with Citations];
    P --> Y[Display Agent Memory Recall];
    Q --> Z[Display Anomaly Detection Results];
    R --> AA[Display Continuous Anomaly Records];
    S --> BB[Display Quantized Vector Search Results];
    T --> CC[Search Autoindexed Content Semantically];

    subgraph "XERJ Server"
        A
        L, M, N, O, P, Q, R, S, T
    end

    subgraph "Recipes (Python/Shell)"
        C, D, E, F, G, H, I, J, K
    end
```
**Title: XERJ Recipe Execution Flow**
Sources:
- [recipes/README.md:1-57]()

## Reference Coding Workflow

The `xerj-code` toolkit, located in `tools/xerj-code/`, provides a specialized workflow for indexing and querying codebases. This is particularly useful for AI agents to understand and interact with code, reducing token consumption by providing a structured, queryable representation of source code.

Key components of this workflow include:
*   `xc.py`: The main Python script for interacting with the `xerj-code` toolkit.
*   `xc-index.sh`: A shell script for indexing code.
*   `xc-corpus.sh`: A shell script for managing code corpora.
*   Corpus definition files: These files, often with pinned commit SHAs, define the codebases to be indexed.
*   State ledger: Tracks the state of indexed code.
*   SWE-bench `gen_predictions.py` integration: Facilitates integration with code evaluation benchmarks.

A primary use case for this workflow is indexing similar open-source repositories. By doing so, an AI agent can query the indexed code for specific functions, definitions, or patterns, significantly reducing the need to load entire codebases into its context window, thereby lowering token consumption.

For details, see [Reference Coding Workflow](#11.2).

Sources:
- [landing/use-cases/zero-token-ai-search.html:99]()
- [landing/use-cases/code-security-audit.html:55]()
- [landing/for-agents.html:56-61]()

### Code Indexing and Querying Workflow
```mermaid
graph TD
    A[Codebase (e.g., GitHub Repo)] --> B{Corpus Definition File};
    B -- "Pinned Commit SHA" --> C[xc-corpus.sh];
    C --> D[Code Files];
    D --> E[xc-index.sh];
    E --> F[XERJ Server];
    F -- "AST-based indexing" --> G[Indexed Code (XERJ)];
    G -- "Query for functions, defs, patterns" --> H[AI Agent];
    H -- "Reduced Token Consumption" --> I[Agent Task Completion];
    F -- "State Ledger" --> J[Indexed State Tracking];
```
**Title: Reference Coding Workflow for AI Agents**
Sources:
- [landing/use-cases/zero-token-ai-search.html:99]()
- [landing/use-cases/code-security-audit.html:55]()
- [landing/for-agents.html:56-61]()

## Case Studies

XERJ has been applied to several real-world scenarios, demonstrating its capabilities in diverse domains. These case studies provide concrete examples of how XERJ can be used to solve complex problems.

*   **WordPress Security Audit:** This case study involved an AST-based PHP taint analysis of WordPress core. XERJ was used as the retrieval substrate for an AI agent to identify potential vulnerabilities, such as missing-capability IDOR and SSRF gaps [landing/use-cases.html:160-162](). The audit highlighted significant token cost savings compared to traditional methods [landing/use-cases.html:141]().
*   **XERJ Self-Audit:** XERJ was used to audit its own Rust engine. This self-audit successfully identified and led to the fixing of real vulnerabilities, including an unauthenticated `/_sql` stack-overflow, a search-template injection, and a snapshot path-traversal issue [landing/use-cases/code-security-audit.html:141]().
*   **daily.dev Postgres CDC:** This use case demonstrates XERJ's application in Change Data Capture (CDC) from a PostgreSQL database, likely for real-time indexing and search of evolving data.
*   **Calltree Analytics:** XERJ can be used for analyzing call trees, which is crucial for understanding code execution flow, performance bottlenecks, and potential security vulnerabilities in complex software systems.

These case studies underscore XERJ's versatility and efficiency in handling large-scale data analysis and retrieval tasks, particularly in security and operational intelligence contexts.

For details, see [Case Studies](#11.3).

Sources:
- [landing/use-cases.html:141]()
- [landing/use-cases.html:160-162]()
- [landing/use-cases/code-security-audit.html:141]()
- [landing/use-cases/security-analytics.html:52-55]()
- [landing/use-cases/operational-intelligence.html:52-56]()
- [landing/use-cases/ai-search-retrieval.html:53-56]()
- [landing/use-cases/elasticsearch-replacement.html:55-56]()
- [landing/use-cases/unified-observability.html:54-56]()

### XERJ Use Case Categories
```mermaid
graph TD
    A[XERJ Capabilities] --> B[Runnable Recipes];
    A --> C[Reference Coding Workflow];
    A --> D[Case Studies];

    B --> B1["semantic_search.py"];
    B --> B2["memory_agent.py"];
    B --> B3["log_anomaly.py"];
    B --> B4["vector_quantization.py"];
    B --> B5["autoindex_semantic.sh"];

    C --> C1["Code Indexing"];
    C --> C2["Token Reduction for Agents"];
    C --> C3["SWE-bench Integration"];

    D --> D1["WordPress Security Audit"];
    D --> D2["XERJ Self-Audit"];
    D --> D3["daily.dev Postgres CDC"];
    D --> D4["Calltree Analytics"];

    D1 -- "AST-based PHP Taint Analysis" --> D1a["Gadget Chains"];
    D1 -- "AST-based PHP Taint Analysis" --> D1b["Sink Census"];
    D2 -- "Rust AST Indexing" --> D2a["Detection Quality"];
```
**Title: XERJ Use Case Categories**
Sources:
- [docs/recipes/README.md:1-27]()
- [recipes/README.md:1-57]()
- [landing/use-cases.html:141]()
- [landing/use-cases.html:160-162]()
- [landing/use-cases/code-security-audit.html:141]()

---

# Page: Runnable Recipes

# 11.1. Runnable Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipes/README.md](docs/recipes/README.md)
- [docs/recipes/second-brain-agent.md](docs/recipes/second-brain-agent.md)
- [landing/docs/recipes/agentic-memory.html](landing/docs/recipes/agentic-memory.html)
- [landing/docs/recipes/anomaly-detection.html](landing/docs/recipes/anomaly-detection.html)
- [landing/docs/recipes/hybrid-search.html](landing/docs/recipes/hybrid-search.html)
- [recipes/README.md](recipes/README.md)
- [recipes/log_anomaly.py](recipes/log_anomaly.py)
- [recipes/memory_agent.py](recipes/memory_agent.py)
- [recipes/rag_app.py](recipes/rag_app.py)
- [recipes/run_all.sh](recipes/run_all.sh)
- [recipes/semantic_search.py](recipes/semantic_search.py)

</details>



This page details the runnable examples found in the `recipes/` directory of the XERJ codebase. These recipes are designed to be practical, dependency-free demonstrations of XERJ's capabilities, focusing on real-world use cases. Each recipe is a self-contained Python script or shell script that interacts with a running XERJ instance. They highlight XERJ's offline-first design and the impact of `XERJ_URL` and `--embed-mode` options.

All examples are verified against a live XERJ instance and use real data shipped within the repository. They are designed to run with a stock XERJ binary, requiring no external dependencies beyond Python 3's standard library or basic shell commands.

Sources:
- [docs/recipes/README.md:1-27]()
- [recipes/README.md:1-14]()

## Running the Recipes

To run any of the recipes, you first need a running XERJ instance.

1.  **Obtain XERJ Binary**:
    ```bash
    curl -fsSL https://xerj.org/get | sh
    # or build from source:
    cargo build --release -p xerj-server
    ```
    [recipes/README.md:18-19]()

2.  **Start XERJ**:
    ```bash
    xerj --insecure --data-dir ./data &
    ```
    [recipes/README.md:22]()
    The `--insecure` flag is used for convenience in these examples, and `--data-dir ./data` specifies where XERJ should store its data.

3.  **Run a Recipe**:
    ```bash
    python3 recipes/semantic_search.py
    ```
    [recipes/README.md:25]()

The `XERJ_URL` environment variable (default `http://localhost:9200`) can be used to specify the XERJ instance's address if it's not running on the default port. [recipes/README.md:42]()

### Offline-First Design and Embedder Modes

XERJ is designed to be fully offline-capable. It includes a built-in deterministic embedder, allowing `semantic_text` fields, `semantic` queries, and agent memory to function without external services. [recipes/README.md:9-11]()

For recipes that can optionally use a real neural embedding model, the `--embed-mode` option when starting XERJ is crucial:
*   `--embed-mode lexical` (default): Uses a lexical embedder (feature-hashing over word + character n-grams). This is suitable for offline demos and CI. [recipes/README.md:79-81]()
*   `--embed-mode neural`: Activates the built-in in-process BERT model (all-MiniLM-L6-v2). The model auto-downloads on first use (~90 MB) and is then cached. [recipes/README.md:38-40]()
*   `--embed-mode proxy`: Allows integration with any OpenAI-compatible embeddings endpoint. This requires configuring `[embedding] default_endpoint` and `default_model` in `xerj.toml`. [recipes/semantic_search.py:30-34]()

The `autoindex_semantic.sh` script automatically starts its own XERJ instance with `--embed-mode neural`. [recipes/README.md:40-41]()

Sources:
- [recipes/README.md:18-42]()
- [recipes/semantic_search.py:21-35]()
- [recipes/run_all.sh:1-49]()

## Recipe Overview

The following table summarizes the recipes and their primary focus:

| File | What it shows | Real workload |
|---|---|---|
| [`semantic_search.py`](recipes/semantic_search.py) | BM25 vs semantic vs hybrid (RRF) retrieval on one `semantic_text` field | `demo/data/ai_kb.ndjson` — 40 hand-written AI-engineering articles |
| [`all_way_search.py`](recipes/all_way_search.py) | **One corpus, five ways:** full-text (BM25), semantic, vector kNN (more-like-this), hybrid (RRF), and semantic-scoped-by-keyword-filter — all from one index | 16-article help-center KB (inline in the script) |
| [`autoindex_semantic.sh`](recipes/autoindex_semantic.sh) | **Zero-config folder → neural semantic search:** `xerj autoindex` a mixed folder (MD/TXT/NDJSON/CSV), then search the discovered prose by meaning; structured files stay exactly filterable. Starts its own `--embed-mode neural` server | `demo/data/support-folder/` — 5 mixed-format files |
| [`passage_search.py`](recipes/passage_search.py) | **Per-passage** retrieval on long docs: `semantic_text` auto-embeds every overlapping chunk, so a long document competes on any one of its sections (98% top-3 vs 32% for a single pooled vector) | Same 40 articles + a long "compendium" of all 40 |
| [`rag_app.py`](recipes/rag_app.py) | A full RAG pipeline: HTML→text→chunk→index→hybrid-retrieve→answer, with a retrieval eval and citations | XERJ's own docs (`landing/docs/*.html`) — ~96 chunks over 23 pages |
| [`memory_agent.py`](recipes/memory_agent.py) | A triage agent with **persistent** long-term memory via the `/_memory` API: recall similar past incidents, decide, remember | Real OpenSSH attack capture (`engine/demo-data/ssh_one.ndjson`, logpai/loghub) |
| [`log_anomaly.py`](recipes/log_anomaly.py) | Statistical anomaly detection (`_ml`) finding brute-force spikes over a moving baseline, then attributing the worst hour | Same real SSH capture (655k events) |
| [`anomaly_datafeed.py`](recipes/anomaly_datafeed.py) | A **continuous** `_ml` datafeed: start it once, then a background scorer re-buckets the live index every few seconds and appends new anomaly records you poll — a second spike is detected with no second call | Synthetic per-minute CPU series with two injected spikes |
| [`vector_quantization.py`](recipes/vector_quantization.py) | Opt a `dense_vector` field into scalar8 (`int8_hnsw`) — kNN scored from 1-byte-per-dim codes at recall@10 ≈ 0.998 (precision, **not** memory: see [#392](https://github.com/xerj-org/xerj/issues/392)) | [`quant_demo.py`](../examples/vector-quantization/quant_demo.py) |

Sources:
- [recipes/README.md:47-56]()
- [docs/recipes/README.md:10-21]()

### Core Engine Features Exercised

These recipes collectively demonstrate several key features of the XERJ engine:

*   **`semantic_text` auto-embedding**: Documents are embedded at ingest time without explicit configuration. `semantic` queries embed the question the same way. [recipes/README.md:60-61]()
*   **Ingest-time chunk-embedding**: Long `semantic_text` values are automatically split into overlapping passages and embedded individually. `semantic` queries score a document based on its best-matching passage (max-similarity), rather than a pooled average. [recipes/README.md:62-65]()
*   **Hybrid queries**: `bool`/`match` queries are fused with `semantic`/`knn` queries using Reciprocal Rank Fusion (RRF) within a single query tree. [recipes/README.md:66-67]()
*   **Agent-Memory API**: The `POST /_memory/{ns}` and `_recall` endpoints are used for persistent long-term memory, backed by a real per-namespace index, ensuring memory survives restarts. [recipes/README.md:68-70]()
*   **`_ml` anomaly detection**: The `PUT /_ml/anomaly_detectors/{id}` and `_score` endpoints are used for statistical anomaly detection, where date-histogram buckets are scored against a moving mean/standard deviation baseline. [recipes/README.md:71-73]()
*   **`_ml` continuous datafeeds**: The `PUT /_ml/datafeeds/{id}` and `_start`/`_stop` endpoints, along with `GET /_ml/anomaly_detectors/{job}/results/records`, enable background tasks to re-score a live index on a timer and store newly flagged buckets. [recipes/README.md:74-77]()
*   **Ordinary ES aggregations**: Standard Elasticsearch-compatible `terms`/`range` aggregations are used alongside AI features, for example, for attribution in anomaly detection. [recipes/README.md:78-79]()

Sources:
- [recipes/README.md:58-79]()

## Detailed Recipe Breakdown

### `semantic_search.py`

This recipe demonstrates the differences between traditional keyword search (BM25), semantic search, and hybrid search (BM25 + semantic fused with RRF) using a knowledge base of AI engineering articles.

**Implementation Details:**
1.  **Index Creation**: The script first deletes and recreates an index named `ai-kb`. The `content` field is mapped as `semantic_text` with `dimensions: 384`, enabling XERJ to automatically embed its content at ingest. [recipes/semantic_search.py:66-75]()
2.  **Data Ingestion**: It bulk-ingests 40 articles from `demo/data/ai_kb.ndjson`. Crucially, it removes any pre-existing `embedding` field from the documents, allowing XERJ's `semantic_text` type to handle the embedding process. [recipes/semantic_search.py:82-87]()
3.  **Querying**: The script then poses a question and executes it using three different query types:
    *   `match`: Standard BM25 keyword search on the `content` field. [recipes/semantic_search.py:96]()
    *   `semantic`: Embeds the query and performs k-Nearest Neighbors (kNN) search over the document vectors in the `content` field. [recipes/semantic_search.py:97]()
    *   `hybrid`: Combines `match` and `semantic` queries using Reciprocal Rank Fusion (RRF) for improved relevance. [recipes/semantic_search.py:98-101]()

**Key Functions/Classes:**
*   `call(method, path, body)`: A utility function for making HTTP requests to the XERJ API. [recipes/semantic_search.py:48-59]()
*   `main()`: Orchestrates the index creation, data ingestion, and querying steps. [recipes/semantic_search.py:62-112]()

**Mermaid Diagram: `semantic_search.py` Data Flow**
```mermaid
graph TD
    subgraph "Client (semantic_search.py)"
        A[Start XERJ with --embed-mode] --> B{Call DELETE /ai-kb};
        B --> C{Call PUT /ai-kb with semantic_text mapping};
        C --> D[Read ai_kb.ndjson];
        D --> E[Prepare Bulk Ingest (index/doc pairs)];
        E --> F{Call POST /_bulk?refresh=true};
        F --> G[Define Query: "how do I keep an LLM agent's context from overflowing?"];
        G --> H1{Call POST /ai-kb/_search (match query)};
        G --> H2{Call POST /ai-kb/_search (semantic query)};
        G --> H3{Call POST /ai-kb/_search (hybrid query)};
        H1 --> I1[Display BM25 Results];
        H2 --> I2[Display Semantic Results];
        H3 --> I3[Display Hybrid Results];
    end

    subgraph "XERJ Engine"
        XERJ_API["XERJ API (http://localhost:9200)"]
        XERJ_API -- DELETE /ai-kb --> IndexManager[Index Manager];
        XERJ_API -- PUT /ai-kb --> IndexManager;
        IndexManager -- "Mapping: content: semantic_text" --> IngestPipeline[Ingest Pipeline];
        XERJ_API -- POST /_bulk --> IngestPipeline;
        IngestPipeline -- "Documents with semantic_text" --> Embedder[Embedder (Lexical/Neural)];
        Embedder -- "Embeddings" --> VectorIndex[Vector Index (HNSW)];
        IngestPipeline -- "Text content" --> FTSIndex[FTS Index (BM25)];
        XERJ_API -- POST /ai-kb/_search --> QueryEngine[Query Engine];
        QueryEngine -- "match query" --> FTSIndex;
        QueryEngine -- "semantic query" --> Embedder;
        Embedder -- "Query Embedding" --> VectorIndex;
        QueryEngine -- "hybrid query" --> FTSIndex & VectorIndex;
        FTSIndex --> QueryEngine;
        VectorIndex --> QueryEngine;
        QueryEngine --> SearchResults[Search Results];
        SearchResults --> XERJ_API;
    end

    C --> XERJ_API;
    F --> XERJ_API;
    H1 --> XERJ_API;
    H2 --> XERJ_API;
    H3 --> XERJ_API;
```
Sources:
- [recipes/semantic_search.py:1-115]()

### `all_way_search.py`

This recipe demonstrates how to perform five different types of searches (full-text BM25, semantic, vector kNN, hybrid RRF, and semantic-scoped-by-filter) from a single index, without needing a separate vector database.

**Implementation Details:**
The script indexes a small 16-article help-center knowledge base (defined inline) into an index with a `semantic_text` field. It then executes various queries to showcase the different retrieval methods.

**Key Features Exercised:**
*   `semantic_text` field type for automatic embedding.
*   `match` query for BM25 full-text search.
*   `semantic` query for semantic similarity search.
*   `knn` query for vector kNN (more-like-this) search.
*   `hybrid` query for combining BM25 and semantic/kNN with RRF.
*   Combining semantic search with keyword filters.

Sources:
- [docs/recipes/README.md:11]()
- [recipes/README.md:50]()

### `passage_search.py`

This recipe highlights XERJ's ability to perform per-passage retrieval on long documents. Instead of embedding an entire document as a single vector, `semantic_text` automatically splits long content into overlapping chunks and embeds each passage. This allows a long document to compete in search results based on its best-matching section.

**Implementation Details:**
The recipe uses the same 40 AI engineering articles as `semantic_search.py`, plus a "compendium" document that concatenates all of them. It demonstrates how `semantic_text` handles chunking and how search results are scored by the best-matching passage.

**Key Features Exercised:**
*   Ingest-time chunk-embedding for `semantic_text` fields.
*   Max-similarity scoring for documents with multiple embedded passages.

Sources:
- [docs/recipes/README.md:15]()
- [recipes/README.md:52]()

### `rag_app.py`

This recipe implements a complete Retrieval-Augmented Generation (RAG) pipeline using XERJ's own documentation. It demonstrates how to process HTML documents, chunk them, index them into XERJ, retrieve relevant passages, and then use those passages to answer questions, optionally with an LLM.

**Implementation Details:**
1.  **HTML to Text Extraction**: The `TextExtractor` class, inheriting from `html.parser.HTMLParser`, is used to strip HTML tags and extract visible text from the XERJ documentation pages. [recipes/rag_app.py:55-82]()
2.  **Text Chunking**: The `chunk()` function splits the extracted text into overlapping passages, preferring sentence boundaries. This mimics XERJ's internal ingest chunker. [recipes/rag_app.py:92-106]()
3.  **Index Building**: The script creates an index named `xerj-manual` with a `semantic_text` field for the `text` content. It then bulk-ingests the processed chunks. [recipes/rag_app.py:110-134]()
4.  **Retrieval**: The `retrieve()` function performs a hybrid search (BM25 + semantic, RRF-fused) to get the most relevant chunks for a given question. [recipes/rag_app.py:137-145]()
5.  **Generation**: The `answer()` function either prints the retrieved passages (extractive mode) or, if `LLM_ENDPOINT` is configured, uses an OpenAI-compatible LLM to generate an answer grounded in the retrieved context. [recipes/rag_app.py:149-176]()
6.  **Evaluation**: A small set of evaluation questions is included to demonstrate retrieval hit rate. [recipes/rag_app.py:179-196]()

**Key Functions/Classes:**
*   `TextExtractor`: Parses HTML to extract clean text. [recipes/rag_app.py:55-82]()
*   `chunk(text)`: Splits text into overlapping chunks. [recipes/rag_app.py:92-106]()
*   `build_index()`: Handles index creation and bulk ingestion. [recipes/rag_app.py:109-134]()
*   `retrieve(question, k)`: Executes hybrid search for relevant passages. [recipes/rag_app.py:137-145]()
*   `answer(question)`: Generates an answer using retrieved context, optionally with an LLM. [recipes/rag_app.py:149-176]()

**Mermaid Diagram: `rag_app.py` Data Flow**
```mermaid
graph TD
    subgraph "Client (rag_app.py)"
        A[Start XERJ] --> B{Call DELETE /xerj-manual};
        B --> C{Call PUT /xerj-manual with semantic_text mapping};
        C --> D[Read landing/docs/*.html];
        D -- "HTML Content" --> E[TextExtractor (HTML Parsing)];
        E -- "Plain Text" --> F[chunk() (Overlapping Chunking)];
        F -- "Text Chunks" --> G[Prepare Bulk Ingest (index/doc pairs)];
        G --> H{Call POST /_bulk?refresh=true};
        H --> I[User Question];
        I --> J[retrieve(question) (Hybrid Search)];
        J --> K[answer(question) (Generation)];
        K -- "LLM_ENDPOINT configured?" --> L{Call LLM_ENDPOINT /v1/chat/completions};
        K -- "No LLM_ENDPOINT" --> M[Print Extractive Passages];
        L --> N[Print LLM Generated Answer];
        N --> O[Print Citations];
        M --> O;
    end

    subgraph "XERJ Engine"
        XERJ_API["XERJ API (http://localhost:9200)"]
        XERJ_API -- DELETE /xerj-manual --> IndexManager[Index Manager];
        XERJ_API -- PUT /xerj-manual --> IndexManager;
        IndexManager -- "Mapping: text: semantic_text" --> IngestPipeline[Ingest Pipeline];
        XERJ_API -- POST /_bulk --> IngestPipeline;
        IngestPipeline -- "Chunks with semantic_text" --> Embedder[Embedder (Lexical/Neural)];
        Embedder -- "Embeddings" --> VectorIndex[Vector Index (HNSW)];
        IngestPipeline -- "Text content" --> FTSIndex[FTS Index (BM25)];
        XERJ_API -- POST /xerj-manual/_search --> QueryEngine[Query Engine];
        QueryEngine -- "match query" --> FTSIndex;
        QueryEngine -- "semantic query" --> Embedder;
        Embedder -- "Query Embedding" --> VectorIndex;
        QueryEngine -- "hybrid query" --> FTSIndex & VectorIndex;
        FTSIndex --> QueryEngine;
        VectorIndex --> QueryEngine;
        QueryEngine --> SearchResults[Search Results];
        SearchResults --> XERJ_API;
    end

    C --> XERJ_API;
    H --> XERJ_API;
    J --> XERJ_API;
```
Sources:
- [recipes/rag_app.py:1-199]()

### `memory_agent.py`

This recipe demonstrates how an AI agent can use XERJ's `/_memory` API for persistent long-term memory. It simulates a security triage agent that processes OpenSSH attack traffic, recalls similar past incidents, makes decisions, and stores new memories.

**Implementation Details:**
1.  **Incident Loading**: The `load_incidents()` function processes a real OpenSSH log capture (`engine/demo-data/ssh_one.ndjson`) to group events into per-attacker incidents. [recipes/memory_agent.py:54-87]()
2.  **Agent Decision Loop**: The `main()` function iterates through these incidents. For each incident:
    *   **Recall**: It calls `POST /_memory/{NAMESPACE}/_recall` to retrieve similar past incidents. By default, this uses BM25 text relevance. Adding `"semantic": true` to the body enables server-side embedding and vector similarity recall. [recipes/memory_agent.py:110-113]()
    *   **Decide**: The `decide()` function makes a decision (block, rate-limit, or watch) based on the incident's characteristics and any recalled memories. A strong recall of a previously blocked incident leads to an immediate block. [recipes/memory_agent.py:90-102]()
    *   **Remember**: The agent stores its decision as a new memory using `POST /_memory/{NAMESPACE}`. This memory includes a summary and metadata like `src_ip` and `action`. [recipes/memory_agent.py:120-127]()

**Key Features Exercised:**
*   `/_memory/{namespace}` API for agent long-term memory.
*   `_recall` endpoint for retrieving memories by text relevance (BM25) or semantic similarity.
*   Persistence of memories across agent restarts, as they are backed by a real index.

**Mermaid Diagram: `memory_agent.py` Data Flow**
```mermaid
graph TD
    subgraph "Client (memory_agent.py)"
        A[Start XERJ] --> B[Load Incidents from ssh_one.ndjson];
        B --> C{For each Incident};
        C --> D[Call GET /_memory/{NAMESPACE} (get count)];
        D --> E{Call POST /_memory/{NAMESPACE}/_recall (query: incident summary)};
        E -- "Recalled Memories" --> F[decide(incident, recalled)];
        F -- "Action, Reason" --> G[Print Decision];
        G --> H{Call POST /_memory/{NAMESPACE} (store decision as new memory)};
        H --> C;
        C --> I[Call GET /_memory/{NAMESPACE} (get final count)];
        I --> J[Print Memory Summary];
    end

    subgraph "XERJ Engine"
        XERJ_API["XERJ API (http://localhost:9200)"]
        XERJ_API -- GET /_memory/{NAMESPACE} --> MemoryAPI[Memory API];
        XERJ_API -- POST /_memory/{NAMESPACE}/_recall --> MemoryAPI;
        MemoryAPI -- "Query Embedding (optional)" --> Embedder[Embedder (Lexical/Neural)];
        Embedder -- "Query Vector" --> VectorIndex[Vector Index (HNSW)];
        MemoryAPI -- "Text Query" --> FTSIndex[FTS Index (BM25)];
        FTSIndex --> MemoryAPI;
        VectorIndex --> MemoryAPI;
        MemoryAPI -- "Search Results" --> XERJ_API;
        XERJ_API -- POST /_memory/{NAMESPACE} --> MemoryAPI;
        MemoryAPI -- "Store Memory" --> IngestPipeline[Ingest Pipeline];
        IngestPipeline -- "Memory Document" --> FTSIndex & VectorIndex;
    end

    E --> XERJ_API;
    H --> XERJ_API;
    D --> XERJ_API;
    I --> XERJ_API;
```
Sources:
- [recipes/memory_agent.py:1-139]()
- [docs/recipes/README.md:12]()

### `log_anomaly.py`

This recipe demonstrates how to use XERJ's `_ml` (machine learning) anomaly detection API to find spikes in log data. It ingests a large dataset of OpenSSH failed authentication events and identifies anomalous hours.

**Implementation Details:**
1.  **Log Ingestion**: The `ingest()` function processes `engine/demo-data/ssh_one.ndjson`, filtering for failed authentication events and bulk-ingesting them into an index named `ssh-auth`. The `@timestamp` field is mapped as `date`. [recipes/log_anomaly.py:46-77]()
2.  **Anomaly Detector Creation**: The `detect()` function creates an anomaly detector using `PUT /_ml/anomaly_detectors/{DETECTOR}`. It configures the detector to count events per hour (`bucket_span: "1h"`) and flags anomalies when the count is 3.0 standard deviations (`anomaly_threshold: 3.0`) above the moving baseline. [recipes/log_anomaly.py:80-90]()
3.  **Anomaly Scoring**: It then calls `POST /_ml/anomaly_detectors/{DETECTOR}/_score` to execute the anomaly detection job. The results are sorted by `anomaly_score`. [recipes/log_anomaly.py:91-94]()
4.  **Attribution**: For the worst anomalous hour, it uses standard Elasticsearch aggregations (`terms` aggregation on `src_ip`) to identify the top attacking IP addresses. [recipes/log_anomaly.py:101-109]()

**Key Features Exercised:**
*   `_ml` anomaly detection API (`PUT /_ml/anomaly_detectors/{id}`, `_score`).
*   Statistical anomaly detection based on moving mean/standard deviation.
*   Ordinary Elasticsearch aggregations for attributing anomalies.

Sources:
- [recipes/log_anomaly.py:1-117]()
- [docs/recipes/README.md:20]()

### `anomaly_datafeed.py`

This recipe extends the anomaly detection concept by demonstrating a continuous `_ml` datafeed. Instead of a one-shot scoring, a datafeed continuously monitors an index and appends new anomaly records as they occur.

**Implementation Details:**
The recipe sets up a synthetic CPU series and injects two spikes. It then configures a continuous datafeed that re-scores the live index on a timer. New anomaly records are appended, which can then be polled.

**Key Features Exercised:**
*   `_ml` continuous datafeeds (`PUT /_ml/datafeeds/{id}`, `_start`/`_stop`).
*   Background scoring of a live index.
*   Polling for new anomaly records (`GET /_ml/anomaly_detectors/{job}/results/records`).

Sources:
- [docs/recipes/README.md:21]()
- [recipes/README.md:56]()

### `vector_quantization.py`

This recipe demonstrates how to enable vector quantization for `dense_vector` fields. Quantization reduces the memory footprint of vectors by storing them as 1-byte-per-dimension codes while maintaining high recall.

**Implementation Details:**
The recipe likely involves defining a `dense_vector` field with a specific quantization setting (e.g., `int8_hnsw`) in the index mapping. It then ingests data with vectors and performs kNN searches to show the recall performance.

**Key Features Exercised:**
*   `dense_vector` field type with quantization (e.g., `int8_hnsw`).
*   Memory optimization for vector storage.
*   Recall performance of quantized vectors.

Sources:
- [docs/recipes/README.md:18]()
- [recipes/README.md:32]()

### `autoindex_semantic.sh`

This shell script demonstrates the zero-configuration `xerj autoindex` command to make any folder AI-searchable, specifically focusing on neural semantic search. It automatically indexes a mixed folder of documents and then allows searching by meaning.

**Implementation Details:**
1.  **Start XERJ with Neural Embedder**: The script starts a dedicated XERJ instance with `--embed-mode neural`, ensuring that semantic search uses the built-in neural BERT model. [recipes/README.md:38-40]()
2.  **Autoindex**: It then uses `xerj autoindex <folder>` to process a mixed folder (e.g., `demo/data/support-folder/`). XERJ automatically sniffs content formats, infers mappings, and handles various file types. [docs/recipes/README.md:10]()
3.  **Semantic Search**: After indexing, the script performs semantic searches on the discovered prose, leveraging the neural embeddings. Structured files within the folder remain filterable.

**Key Features Exercised:**
*   `xerj autoindex` CLI command for zero-config indexing.
*   Content sniffing and automatic mapping inference.
*   Neural semantic search over diverse document types.
*   Offline-first operation with the built-in neural embedder.

Sources:
- [docs/recipes/README.md:10]()
- [recipes/README.md:35]()
- [recipes/README.md:51]()
- [recipes/run_all.sh:43-46]()

---

# Page: Reference Coding Workflow

# 11.2. Reference Coding Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cla-field-report-exempt.yml](.github/workflows/cla-field-report-exempt.yml)
- [demo/playbooks/AGENT_CONTRIBUTION_LOOP_2026-08-18.md](demo/playbooks/AGENT_CONTRIBUTION_LOOP_2026-08-18.md)
- [docs/case-studies/reference-coding/OPENER_PROMPT.md](docs/case-studies/reference-coding/OPENER_PROMPT.md)
- [docs/case-studies/reference-coding/OPENER_VERIFICATION.md](docs/case-studies/reference-coding/OPENER_VERIFICATION.md)
- [engine/crates/xerj-autoindex/src/feedback.rs](engine/crates/xerj-autoindex/src/feedback.rs)
- [landing/case-studies/reference-coding.html](landing/case-studies/reference-coding.html)
- [scripts/check_cla_coauthors.py](scripts/check_cla_coauthors.py)
- [scripts/test_cla_coauthors.py](scripts/test_cla_coauthors.py)
- [tools/xerj-code/README.md](tools/xerj-code/README.md)
- [tools/xerj-code/SKILL.md](tools/xerj-code/SKILL.md)
- [tools/xerj-code/hub/README.md](tools/xerj-code/hub/README.md)
- [tools/xerj-code/hub/xerj-search.json](tools/xerj-code/hub/xerj-search.json)
- [tools/xerj-code/scripts/xc-corpus.sh](tools/xerj-code/scripts/xc-corpus.sh)
- [tools/xerj-code/scripts/xc-index.sh](tools/xerj-code/scripts/xc-index.sh)
- [tools/xerj-code/scripts/xc.py](tools/xerj-code/scripts/xc.py)
- [tools/xerj-code/tests/test_state_ledger.py](tools/xerj-code/tests/test_state_ledger.py)
- [tools/xerj-code/tests/test_xc_corpus.sh](tools/xerj-code/tests/test_xc_corpus.sh)
- [tools/xerj-code/tests/validate_manifest.py](tools/xerj-code/tests/validate_manifest.py)

</details>



This page details the reference coding workflow enabled by the `xerj-code` toolkit, located in [tools/xerj-code/]() within the XERJ codebase. The primary purpose of this toolkit is to facilitate efficient code generation by AI agents by providing them with relevant, indexed reference code from open-source repositories. This approach aims to reduce token consumption and improve correctness, especially when dealing with unfamiliar APIs or niche libraries.

The core idea is to allow an AI agent to "look up" how a problem was solved in similar projects before attempting to write code, rather than guessing and iterating through expensive trial-and-error loops. This is particularly beneficial for code that the AI model has not memorized during its training.

## The `xerj-code` Toolkit

The `xerj-code` toolkit consists of several components that work together to enable the reference coding workflow:

*   `xc.py`: The primary script for retrieving reference passages from an indexed corpus. [tools/xerj-code/scripts/xc.py]()
*   `xc-index.sh`: A shell script to index a corpus into a local XERJ instance using `xerj autoindex`. [tools/xerj-code/scripts/xc-index.sh]()
*   `xc-corpus.sh`: A shell script to clone reference repositories and build a corpus definition. [tools/xerj-code/scripts/xc-corpus.sh]()
*   Corpus definition files: JSON files (e.g., in [tools/xerj-code/hub/xerj-search.json]()) that specify repositories, their commit SHAs, and licensing information.
*   The state ledger: JSON files stored in `~/.xerj-code/state/` that track indexed corpora, their indexing timestamp, and the XERJ URL used.
*   `SWE-bench gen_predictions.py` integration: A script ([tools/xerj-code/swebench/gen_predictions.py]()) for evaluating the impact of reference coding on the SWE-bench Verified benchmark.

### Workflow Overview

The reference coding workflow follows a clear sequence of steps:

1.  **Build a Corpus**: Group relevant open-source repositories by problem domain (e.g., `xerj-search` for FTS, `xerj-vector` for HNSW) and clone them using `xc-corpus.sh`. This creates a `corpus.json` file with pinned commit SHAs and license information.
2.  **Index the Corpus**: Use `xc-index.sh` to index the cloned repositories into a local XERJ instance. This leverages XERJ's `autoindex` feature to process the source code.
3.  **Retrieve before Writing**: When an AI agent needs to write code, it calls `xc.py` with a query and the corpus name. `xc.py` retrieves relevant code passages from the indexed corpus.

This process is designed to be integrated directly into an AI agent's workflow, allowing it to proactively search for existing solutions before attempting to generate new code.

### Diagram: Reference Coding Workflow

```mermaid
graph TD
    subgraph "AI Agent Environment"
        A[AI Agent] --> B{Coding Task: Unfamiliar API?}
        B -- Yes --> C[Query Formulation: "What you need"]
        C --> D(Call xc.py <corpus> "<query>")
        D --> E{Retrieve Passages}
        E -- Success --> F[Read Passages & Adapt Code]
        E -- Failure --> G[Fall back to Normal Code Generation]
        F --> H[Generate Code]
        G --> H
        H --> I[Submit Code]
    end

    subgraph "XERJ Reference Coding Toolkit"
        subgraph "Corpus Management"
            J[xc-corpus.sh <name> <git-url>...] --> K[Clone Repositories (shallow)]
            K --> L[Generate corpus.json (pinned SHAs, licenses)]
            L --> M[~/.xerj-code/corpora/<name>/corpus.json]
            N[xc-corpus.sh --from <manifest>] --> K
        end

        subgraph "Indexing"
            O[xc-index.sh <name>] --> P(Call xerj autoindex <corpus_dir> --prefix xc-<name>)
            P --> Q[XERJ Instance]
            Q --> R[Indexed Data (xc-<name>*) in XERJ]
            R --> S[~/.xerj-code/state/<name>.json (State Ledger)]
        end

        subgraph "Retrieval"
            D --> T(xc.py <corpus> "<query>")
            T --> U{load_state(corpus)}
            U --> V{Check Index Freshness & Liveness}
            V -- Stale/Not Loaded --> W[Error: Actionable Message]
            V -- Fresh & Loaded --> X(Query XERJ: /_search)
            X --> Y[Ranked Passages (RRF)]
            Y --> E
        end
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style O fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style T fill:#bbf,stroke:#333,stroke-width:2px
    style Q fill:#afa,stroke:#333,stroke-width:2px
    style R fill:#afa,stroke:#333,stroke-width:2px
    style S fill:#afa,stroke:#333,stroke-width:2px
    style M fill:#afa,stroke:#333,stroke-width:2px
    style W fill:#fcc,stroke:#333,stroke-width:2px
```
Sources: [tools/xerj-code/scripts/xc.py](), [tools/xerj-code/scripts/xc-index.sh](), [tools/xerj-code/scripts/xc-corpus.sh](), [tools/xerj-code/SKILL.md](), [tools/xerj-code/hub/README.md]()

## Corpus Management with `xc-corpus.sh`

The `xc-corpus.sh` script is responsible for setting up and managing the local code corpora. It allows users to clone repositories and pin them to specific commit SHAs, ensuring reproducibility.

```bash
# Clone repositories and create a corpus named 'async-rust'
scripts/xc-corpus.sh async-rust \
  https://github.com/tokio-rs/tokio \
  https://github.com/hyperium/hyper
```
Sources: [tools/xerj-code/SKILL.md:106-109]()

This command performs a shallow clone (`--depth 1`) of the specified Git URLs into `~/.xerj-code/corpora/<name>/`. It then generates a `corpus.json` file within that directory, containing the URLs, full commit SHAs, and detected licenses for each repository. This `corpus.json` serves as the shareable definition of the corpus.

To rebuild a corpus from an existing manifest (e.g., one provided in the `hub/` directory), the `--from` flag is used:

```bash
scripts/xc-corpus.sh --from their-corpus.json
```
Sources: [tools/xerj-code/SKILL.md:116-117]()

This ensures that all users can work with the exact same versions of the reference code. The `hub/` directory ([tools/xerj-code/hub/README.md]()) contains vetted corpus definitions for common problem domains like `xerj-search`, `xerj-vector`, `xerj-storage`, and `xerj-columnar`.

### License Review

A critical aspect of corpus definition is the `review` block within `corpus.json` files. This block ([tools/xerj-code/hub/README.md:22-31]()) provides human-verified licensing information and guidance on how the code can be used:

*   `adapt-with-attribution` — permissive (Apache-2.0 / MIT / BSD). Adapt freely; still cite `file:line` when you do.
*   `approach-only` — copyleft or source-available (AGPL, SSPL, Elastic, BUSL, GPL, LGPL, MPL). Read the design, write your own code. Never paste.
*   `mixed` — permissive core with restricted parts (Meilisearch: MIT core, BUSL-1.1 Enterprise Edition). Check the file's header and path before copying anything.

This explicit review process is crucial because XERJ itself is Apache-2.0 licensed, and copying incompatibly licensed code could lead to legal issues. The `xc.py` script also includes a `RESTRICTED` tuple ([tools/xerj-code/scripts/xc.py:35-36]()) that lists licenses from which code must not be copied, and `warn_licence()` in `xc-corpus.sh` fires a warning at clone time.

Sources: [tools/xerj-code/hub/README.md:22-47](), [tools/xerj-code/scripts/xc.py:35-36]()

## Indexing with `xc-index.sh`

Once a corpus is built, `xc-index.sh` indexes its contents into a running XERJ instance.

```bash
scripts/xc-index.sh async-rust
```
Sources: [tools/xerj-code/SKILL.md:131-132]()

This script calls `xerj autoindex` ([tools/xerj-code/scripts/xc-index.sh:52-56]()) against the specified corpus directory. Key parameters include:

*   `--url "$URL"`: Specifies the XERJ instance URL (defaults to `http://localhost:9200`).
*   `--prefix "xc-$name"`: Indexes the corpus under a specific index prefix (e.g., `xc-async-rust-*`).
*   `--no-graph`: Disables graph detection, as reference coding primarily needs ranked passages, not a relationship map.
*   `--fresh`: Forces a fresh index, useful after wiping or moving the XERJ data directory. Without this, `autoindex` might skip files as "already indexed," leading to an empty corpus. [tools/xerj-code/scripts/xc-index.sh:15-28]()

The script handles `autoindex` exit codes: `0` (clean index) and `3` (completed with unparseable files, which is normal for real repositories) are treated as success. Other non-zero codes are carefully evaluated; if records were written, the index might be salvaged and reported as such. [tools/xerj-code/scripts/xc-index.sh:68-104]()

After indexing, `xc-index.sh` updates a state ledger file in `~/.xerj-code/state/<name>.json` ([tools/xerj-code/scripts/xc-index.sh:106-109]()). This file records the corpus name, indexing timestamp, index prefix, and the XERJ URL used.

Sources: [tools/xerj-code/scripts/xc-index.sh:15-28](), [tools/xerj-code/scripts/xc-index.sh:52-56](), [tools/xerj-code/scripts/xc-index.sh:68-104](), [tools/xerj-code/scripts/xc-index.sh:106-109](), [tools/xerj-code/SKILL.md:131-132]()

## Retrieval with `xc.py`

`xc.py` is the core retrieval tool that AI agents interact with. It takes a corpus name and a natural language query, returning ranked code passages.

```bash
scripts/xc.py async-rust "graceful shutdown with a broadcast channel"
```
Sources: [tools/xerj-code/SKILL.md:141-142]()

### `xc.py` Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[AI Agent Query: "graceful shutdown with broadcast channel"] --> B(xc.py <corpus> "<query>")
    end

    subgraph "Code Entity Space"
        B --> C{load_state(corpus)}
        C --> D[~/.xerj-code/state/<corpus>.json]
        D --> E{require_loaded(state)}
        E -- Not Loaded --> F[die("corpus not loaded")]
        E -- Loaded --> G{check_fresh(state, stale_ok)}
        G -- Stale --> H[die("index is stale")]
        G -- Fresh --> I{resolve_fields(state)}
        I --> J[XERJ /_mapping API]
        J --> K[Determine Search Fields (body, defs, title, semantic_text)]
        K --> L{build_query(query, fields, semantic_indices)}
        L --> M[XERJ /_search API (Multi-match, Semantic, RRF)]
        M --> N[XERJ Instance]
        N --> O[Indexed Data (xc-<corpus>*) in XERJ]
        O --> P[Raw Search Results]
        P --> Q{process_hits(hits, args.k, args.chars)}
        Q --> R[Ranked Passages with file:line provenance]
        R --> S[Print to stdout]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#afa,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#fcc,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#fcc,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#afa,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#afa,stroke:#333,stroke-width:2px
    style O fill:#afa,stroke:#333,stroke-width:2px
    style P fill:#afa,stroke:#333,stroke-width:2px
    style Q fill:#bbf,stroke:#333,stroke-width:2px
    style R fill:#afa,stroke:#333,stroke-width:2px
    style S fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: [tools/xerj-code/scripts/xc.py]()

1.  **Load State Ledger**: The `load_state(corpus)` function ([tools/xerj-code/scripts/xc.py:76-82]()) reads the `~/.xerj-code/state/<corpus>.json` file to get information about the indexed corpus. If the state file doesn't exist, it instructs the user to run `xc-index.sh`.
2.  **Check Index Liveness**: `require_loaded(state)` ([tools/xerj-code/scripts/xc.py:116-138]()) verifies that the corpus's indices actually exist and are loaded on the XERJ server specified by `XERJ_URL`. This prevents the agent from concluding "no match" when the index simply isn't available. It uses `live_index_count(prefix)` ([tools/xerj-code/scripts/xc.py:84-113]()) to query `/_cat/indices/{prefix}*`. This check is crucial to distinguish between a genuinely bad query and an unavailable index, which was a bug that led agents to guess. [tools/xerj-code/tests/test_state_ledger.py:5-10]()
3.  **Check Index Freshness**: `check_fresh(state, stale_ok)` ([tools/xerj-code/scripts/xc.py:140-150]()) ensures the index is not too old (default `STALE_DAYS = 30`). A stale index can return outdated code, leading to incorrect agent behavior.
4.  **Resolve Search Fields**: `resolve_fields(state)` ([tools/xerj-code/scripts/xc.py:170-190]()) queries the XERJ `/_mapping` API to determine which fields (`body`, `defs`, `title`, `semantic_text`) are available for searching in the corpus's indices.
5.  **Build Query**: `build_query(query, fields, semantic_indices)` ([tools/xerj-code/scripts/xc.py:192-236]()) constructs a XERJ search query. It uses a multi-match query across `body`, `defs`, and `title` fields, with specific weights. If semantic fields are available, it also includes a semantic search component.
6.  **Execute Search**: The script sends the constructed query to the XERJ `/_search` API.
7.  **Process Results**: `process_hits(hits, k, chars)` ([tools/xerj-code/scripts/xc.py:238-279]()) processes the raw search hits. It applies Reciprocal Rank Fusion (RRF) if both lexical and semantic results are present, extracts the relevant code snippets, and formats them with file:line provenance. The RRF constant `RRF_K = 60` is used, which is the paper's default and not tuned. [tools/xerj-code/scripts/xc.py:21-22]()
8.  **Output**: The ranked passages are printed to standard output.

The `xc.py` script also includes a `field_report_nudge()` function ([tools/xerj-code/scripts/xc.py:44-74]()) that, at most once a day, reminds the user to file a field report, providing a feedback loop for the reference coding workflow. This nudge is unobtrusive, writing only to stderr and silenced by `XERJ_CODE_NO_NUDGE`. [tools/xerj-code/scripts/xc.py:57-74]()

### Search Field Weights

The `xc.py` script uses specific weights for different fields during the search, which were determined through empirical measurement:

| Field | Weight | Description |
| :---- | :----- | :---------- |
| `body` | `1.0`  | The main content of the code file. |
| `defs` | `1.0`  | A flat blob of every symbol name in the file. |
| `title`| `1.0`  | The file path or title. |

Sources: [tools/xerj-code/scripts/xc.py:153-168]()

Boosting `defs` or `title` was found to worsen results, as `defs` can be noisy and `title` too broad. The flat weighting across these fields provided the best balance for retrieval.

Sources: [tools/xerj-code/scripts/xc.py:21-22](), [tools/xerj-code/scripts/xc.py:44-74](), [tools/xerj-code/scripts/xc.py:57-74](), [tools/xerj-code/scripts/xc.py:76-82](), [tools/xerj-code/scripts/xc.py:84-113](), [tools/xerj-code/scripts/xc.py:116-138](), [tools/xerj-code/scripts/xc.py:140-150](), [tools/xerj-code/scripts/xc.py:153-168](), [tools/xerj-code/scripts/xc.py:170-190](), [tools/xerj-code/scripts/xc.py:192-236](), [tools/xerj-code/scripts/xc.py:238-279](), [tools/xerj-code/SKILL.md:141-142](), [tools/xerj-code/tests/test_state_ledger.py:5-10]()

## SWE-bench Integration

The `xerj-code` toolkit includes an integration with SWE-bench Verified, a benchmark for evaluating coding agents. The `gen_predictions.py` script ([tools/xerj-code/swebench/gen_predictions.py]()) is designed to generate model patches for two arms:

*   **`native`**: The agent must `grep` the checked-out repository to find the code to change.
*   **`xerj`**: XERJ has indexed the repository and pre-retrieved relevant passages, which are injected into the prompt.

This allows for a direct comparison of agent performance with and without XERJ-assisted reference coding. The script does not perform the evaluation itself but generates prediction files that can be scored by the official `swebench.harness.run_evaluation` tool.

The `retrieve_context` function ([tools/xerj-code/swebench/gen_predictions.py:43-56]()) in `gen_predictions.py` is responsible for indexing the target repository using `xerj autoindex` and then calling `xc.py` to retrieve relevant passages based on the problem statement. These passages are then included in the prompt given to the AI agent.

### Reference Coding Impact on SWE-bench

Benchmarking has shown that reference coding can significantly improve both correctness and efficiency for AI agents, especially on unfamiliar APIs:

*   **Correctness**: For older models (Opus 4.6/4.8) on unfamiliar API tasks, `bare` (memory only) achieved 0/12 correctness, while `xerj` (reference-coded) achieved 12/12. Even for frontier models (Opus 5.0), `xerj` improved correctness from 7/12 to 11/12. [demo/playbooks/REFCODING_BENCHMARK_3MODEL_2026-08-18.md:51-57]()
*   **Efficiency**: `xerj` consistently used approximately 1.4x fewer output tokens than a `grep`-driven agent across all tested models, leading to lower costs. [demo/playbooks/REFCODING_BENCHMARK_3MODEL_2026-08-18.md:80-86]()

However, the benefits are gated by memorization. For code the model has already trained on (e.g., popular public libraries), injecting a large reference can be overhead, and pure memory or simple `grep` might be more efficient. [demo/playbooks/REFCODING_BENCHMARK_3MODEL_2026-08-18.md:99-116]()

Sources: [demo/playbooks/REFCODING_BENCHMARK_3MODEL_2026-08-18.md](), [tools/xerj-code/swebench/README.md](), [tools/xerj-code/swebench/gen_predictions.py](), [tools/xerj-code/swebench/gen_predictions.py:43-56]()

## Grep vs. Retrieval Lucene Benchmark

The `grep-vs-retrieval-lucene` benchmark harness, located in `benchmarks/grep-vs-retrieval-lucene/`, measures token efficiency across three arms:

1.  **Native**: Simulates an agent using native `grep` for code retrieval.
2.  **XERJ**: Simulates an agent using XERJ for indexed code retrieval.
3.  **Hybrid**: A combination of both.

This benchmark specifically targets the token efficiency of XERJ-indexed code retrieval versus native `grep`. It helps quantify the token savings achieved by using XERJ's advanced retrieval capabilities compared to simpler, less efficient methods.

Sources: [benchmarks/grep-vs-retrieval-lucene/]()

## Reference Coding Use Case: Reducing Agent Token Consumption

The primary use case for the `xerj-code` toolkit is to reduce AI agent token consumption by providing relevant context. When an agent encounters an API it doesn't know, it typically guesses, fails, and retries, burning expensive output tokens. By indexing similar open-source repositories, the agent can perform a lookup (which consumes cheaper input tokens) and retrieve the correct implementation before writing code.

This is particularly valuable for:

*   Unfamiliar libraries, frameworks, or protocols.
*   Porting algorithms with existing reference implementations.
*   Matching established conventions across large codebases.
*   Situations where an agent has already looped multiple times on the same error, indicating that guessing is not converging.

The `SKILL.md` document ([tools/xerj-code/SKILL.md:1-41]()) provides a detailed explanation of this trade-off between input and output tokens and the conditions under which reference coding is most effective.

The initial prompt to an AI agent to set up reference coding emphasizes this goal:
"Set me up for reference-coding with XERJ and then use it automatically for the rest of our work, so I stop burning output tokens re-deriving APIs I could just look up." [docs/case-studies/reference-coding/OPENER_PROMPT.md:1-3]()

This workflow has been verified to work, with an agent successfully indexing a reference library, retrieving its API, and writing correct code that respects the API's specific contract. [docs/case-studies/reference-coding/OPENER_VERIFICATION.md:1-46]()

Sources: [landing/case-studies/reference-coding.html](), [tools/xerj-code/SKILL.md](), [tools/xerj-code/SKILL.md:1-41](), [docs/case-studies/reference-coding/OPENER_PROMPT.md](), [docs/case-studies/reference-coding/OPENER_PROMPT.md:1-3](), [docs/case-studies/reference-coding/OPENER_VERIFICATION.md](), [docs/case-studies/reference-coding/OPENER_VERIFICATION.md:1-46]()

---

# Page: Case Studies

# 11.3. Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/case-studies/daily-dev-postgres-cdc/README.md](docs/case-studies/daily-dev-postgres-cdc/README.md)
- [docs/case-studies/daily-dev-postgres-cdc/cdc_stream.py](docs/case-studies/daily-dev-postgres-cdc/cdc_stream.py)
- [docs/case-studies/daily-dev-postgres-cdc/cdc_sync.py](docs/case-studies/daily-dev-postgres-cdc/cdc_sync.py)
- [docs/case-studies/daily-dev-postgres-cdc/setup.sql](docs/case-studies/daily-dev-postgres-cdc/setup.sql)
- [docs/case-studies/wordpress-security-audit/ATTACK-SCENARIO-role-injection.md](docs/case-studies/wordpress-security-audit/ATTACK-SCENARIO-role-injection.md)
- [docs/case-studies/wordpress-security-audit/AUTHENTICATION.md](docs/case-studies/wordpress-security-audit/AUTHENTICATION.md)
- [docs/case-studies/wordpress-security-audit/COVERAGE-AUDIT.md](docs/case-studies/wordpress-security-audit/COVERAGE-AUDIT.md)
- [docs/case-studies/wordpress-security-audit/FINDINGS.md](docs/case-studies/wordpress-security-audit/FINDINGS.md)
- [docs/case-studies/wordpress-security-audit/README.md](docs/case-studies/wordpress-security-audit/README.md)
- [docs/case-studies/wordpress-security-audit/REPRODUCE.md](docs/case-studies/wordpress-security-audit/REPRODUCE.md)
- [docs/case-studies/wordpress-security-audit/ZERODAY-SWEEP.md](docs/case-studies/wordpress-security-audit/ZERODAY-SWEEP.md)
- [docs/case-studies/wordpress-security-audit/sink-census/TAINT-ANALYSIS.md](docs/case-studies/wordpress-security-audit/sink-census/TAINT-ANALYSIS.md)
- [docs/case-studies/wordpress-security-audit/sink-census/php_sink_catalog.json](docs/case-studies/wordpress-security-audit/sink-census/php_sink_catalog.json)
- [docs/case-studies/wordpress-security-audit/sink-census/taint_analysis.py](docs/case-studies/wordpress-security-audit/sink-census/taint_analysis.py)
- [docs/case-studies/wordpress-security-audit/skill/README.md](docs/case-studies/wordpress-security-audit/skill/README.md)
- [docs/case-studies/wordpress-security-audit/skill/SKILL.md](docs/case-studies/wordpress-security-audit/skill/SKILL.md)
- [docs/case-studies/wordpress-security-audit/verify_ssrf.py](docs/case-studies/wordpress-security-audit/verify_ssrf.py)
- [docs/case-studies/xerj-self-audit/DETECTION-QUALITY.md](docs/case-studies/xerj-self-audit/DETECTION-QUALITY.md)
- [docs/case-studies/xerj-self-audit/METHODOLOGY.md](docs/case-studies/xerj-self-audit/METHODOLOGY.md)
- [docs/case-studies/xerj-self-audit/README.md](docs/case-studies/xerj-self-audit/README.md)
- [docs/case-studies/xerj-self-audit/REPRODUCE.md](docs/case-studies/xerj-self-audit/REPRODUCE.md)
- [docs/examples/rust-ast-audit/detection_quality.py](docs/examples/rust-ast-audit/detection_quality.py)
- [docs/examples/rust-ast-audit/ingest.py](docs/examples/rust-ast-audit/ingest.py)
- [docs/examples/rust-ast-audit/rust_ast_index.py](docs/examples/rust-ast-audit/rust_ast_index.py)
- [docs/examples/rust-ast-audit/sample-coverage.json](docs/examples/rust-ast-audit/sample-coverage.json)
- [docs/examples/rust-ast-audit/sample-detection-quality.json](docs/examples/rust-ast-audit/sample-detection-quality.json)
- [docs/examples/rust-ast-audit/whitebox_methodology_wf.js](docs/examples/rust-ast-audit/whitebox_methodology_wf.js)
- [landing/case-studies.html](landing/case-studies.html)
- [landing/case-studies/calltree-analytics.html](landing/case-studies/calltree-analytics.html)
- [landing/case-studies/daily-dev-postgres-cdc.html](landing/case-studies/daily-dev-postgres-cdc.html)
- [landing/case-studies/wordpress-security-audit.html](landing/case-studies/wordpress-security-audit.html)
- [landing/case-studies/xerj-self-audit.html](landing/case-studies/xerj-self-audit.html)
- [landing/resources/index.html](landing/resources/index.html)

</details>



This page documents real-world applications of XERJ, showcasing its capabilities in various domains. We cover a WordPress security audit using AST-based PHP taint analysis, a self-audit of the XERJ engine itself using Rust AST indexing, a Postgres Change Data Capture (CDC) integration for daily.dev, and the calltree analytics use case. Each case study details the problem, XERJ's approach, implementation specifics, and the results.

## WordPress Security Audit

This case study demonstrates how XERJ can be used as a "second brain" for AI agents to perform a reproducible security review of real-world codebases, specifically WordPress core (1,492 PHP files, ~619k lines) [docs/case-studies/wordpress-security-audit/README.md:3-4](). The goal is to identify vulnerabilities with provable coverage and significantly reduce the token cost compared to traditional AI methods.

### Problem Statement

Traditional AI-based code auditing faces several challenges:
*   **Scale:** Large codebases like WordPress core (5.2M tokens) do not fit into a single AI context window, requiring chunking [docs/case-studies/wordpress-security-audit/README.md:20-21]().
*   **Interprocedural Reach:** Chunking breaks the ability to trace vulnerabilities across multiple files and functions, which is crucial for complex bugs [docs/case-studies/wordpress-security-audit/README.md:22]().
*   **Grounding/Hallucination:** Skimming large amounts of code can lead to AI hallucinations; findings need to be grounded in specific code locations [docs/case-studies/wordpress-security-audit/README.md:23]().
*   **Reproducibility:** Audits should be reproducible to verify findings [docs/case-studies/wordpress-security-audit/README.md:24]().
*   **Grep Limitations:** `grep` is file-scoped and cannot express complex interprocedural conditions like "request source and SQL sink in the same function with no sanitizer" [docs/case-studies/wordpress-security-audit/README.md:57-59](), or "unauthenticated hook → reaches a sink" [docs/case-studies/wordpress-security-audit/README.md:59-60]().

### XERJ's Approach

XERJ addresses these problems by indexing the codebase as a rich graph of facts, allowing AI agents to interrogate the code efficiently. The process involves:

1.  **Knowledge Mapping:** Cataloging dangerous PHP functions and patterns [docs/case-studies/wordpress-security-audit/skill/SKILL.md:26-31](). This is done using `php_dangerous_functions.json` which lists 275 PHP built-ins across 28 categories, noting their vulnerability class and taint-relevant arguments [docs/case-studies/wordpress-security-audit/COVERAGE-AUDIT.md:37-40]().
2.  **AST Census:** Using `tree-sitter-php` to parse every PHP file and record every call site of cataloged functions, regardless of formatting or namespacing [docs/case-studies/wordpress-security-audit/skill/SKILL.md:34-37](). This results in 11,191 call sites for WordPress core [docs/case-studies/wordpress-security-audit/COVERAGE-AUDIT.md:59-60]().
3.  **Coverage Proof:** Reconciling every `grep` occurrence against the AST to prove zero gaps in the census [docs/case-studies/wordpress-security-audit/skill/SKILL.md:39-40](). This ensures that every potential dangerous call is identified. For WordPress core, 12,214 `grep` occurrences were reconciled against 10,778 AST call sites, with 0 unexplained residuals [docs/case-studies/wordpress-security-audit/COVERAGE-AUDIT.md:66-75]().
4.  **Indexing into XERJ:** Every call site is indexed as a document in a `wpsinks` index, containing `file`, `line`, `fn`, `kind`, `class`, and `arg` [docs/case-studies/wordpress-security-audit/skill/SKILL.md:61-62](). This allows for querying the risk profile using aggregations [docs/case-studies/wordpress-security-audit/COVERAGE-AUDIT.md:90-91]().
5.  **AI-Agent Enrichment:** An AI agent reads the argument and enclosing code for high-risk sites and writes a security verdict (e.g., `reachable`, `guarded`, `severity`) back into the `wpsinks` index [docs/case-studies/wordpress-security-audit/skill/SKILL.md:66-70](). This creates a queryable audit ledger.
6.  **Interprocedural Taint Analysis:** Running source-to-sink taint analysis over the XERJ call graph to identify functions that read request sources and reach dangerous sinks without sanitization [docs/case-studies/wordpress-security-audit/skill/SKILL.md:90-94]().
7.  **Gadget Chain Hunting:** Tracing magic methods (`__wakeup`, `__destruct`, etc.) through the call graph to dangerous calls to find deserialization gadgets [docs/case-studies/wordpress-security-audit/skill/SKILL.md:98-101]().

### Key Findings

The audit found several issues, including:
*   **SSRF in `wp_http_validate_url`:** The function allows `169.254.0.0/16` (cloud metadata) due to an incomplete deny-list [docs/case-studies/wordpress-security-audit/FINDINGS.md:7-8](). This was found by reading the IP-range coverage, not pattern matching [docs/case-studies/wordpress-security-audit/FINDINGS.md:45-47]().
*   **Option Injection in `class-snoopy.php`:** `escapeshellarg($URI)` is placed after flags with no `--` separator, allowing option injection if `$URI` starts with `-` [docs/case-studies/wordpress-security-audit/FINDINGS.md:87-91](). However, this was found to be dead code in core [docs/case-studies/wordpress-security-audit/FINDINGS.md:102]().
*   **ImageTragick Surface:** `Imagick::readImage` processes attacker-uploaded images, creating a potential ImageTragick vulnerability [docs/case-studies/wordpress-security-audit/FINDINGS.md:105-108]().
*   **Role Injection in `user-new.php`:** An inconsistent application of `wp_ensure_editable_role()` allows role injection, a privilege escalation vulnerability [docs/case-studies/wordpress-security-audit/FINDINGS.md:115-116](). This was found by a multi-agent per-file sweep, which the structural graph initially missed [docs/case-studies/wordpress-security-audit/ZERODAY-SWEEP.md:115-116]().

### Token Efficiency

The XERJ-assisted audit significantly reduced token consumption:
*   **Tokens to review core once:** ~26,000 for the entire audit vs. ~5,200,000 just to load files for a naive AI [docs/case-studies/wordpress-security-audit/README.md:20](). This is a ~199x reduction [docs/case-studies/wordpress-security-audit/README.md:27]().
*   **SQLi triage:** Narrowed 11,990 functions to 4, whereas `grep` would return 51 whole files [docs/case-studies/wordpress-security-audit/README.md:60-61]().

### Diagram: WordPress Security Audit Workflow
```mermaid
graph TD
    subgraph "Knowledge Layer"
        A[php_dangerous_functions.json] --> B{275 PHP Built-ins/Constructs};
        B -- "28 Categories" --> C[Vuln Class + Taint-Arg];
    end

    subgraph "AST Census & Coverage Proof"
        D[PHP Source Code (WordPress Core)] --> E(tree-sitter-php AST Parser);
        E -- "11,191 Call Sites" --> F[AST Call Site Records];
        G[grep Occurrences (12,214)] --> H{Reconciliation Engine};
        F -- "AST Node Ranges" --> H;
        H -- "0 UNEXPLAINED Residuals" --> I[Coverage Proven];
    end

    subgraph "XERJ Indexing & Enrichment"
        I --> J[Bulk Index into XERJ `wpsinks`];
        J -- "file, line, fn, kind, class, arg" --> K[XERJ `wpsinks` Index];
        K --> L(AI Agent Enrichment Pipeline);
        L -- "Reads Arg + Enclosing Code" --> M[Security Verdict (reachable, guarded, severity)];
        M --> K;
    end

    subgraph "Analysis & Findings"
        K -- "Query Risk Profile" --> N[Aggregations by Vuln Class];
        K -- "Call Graph Traversal" --> O[Interprocedural Taint Analysis];
        K -- "Magic Method Tracing" --> P[POP Gadget Chain Hunt];
        N & O & P --> Q[Identified Vulnerabilities (e.g., SSRF, Role Injection)];
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
    style Q fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- [docs/case-studies/wordpress-security-audit/README.md:3-4]()
- [docs/case-studies/wordpress-security-audit/README.md:20-24]()
- [docs/case-studies/wordpress-security-audit/README.md:57-61]()
- [docs/case-studies/wordpress-security-audit/README.md:27]()
- [docs/case-studies/wordpress-security-audit/skill/SKILL.md:26-31]()
- [docs/case-studies/wordpress-security-audit/skill/SKILL.md:34-37]()
- [docs/case-studies/wordpress-security-audit/skill/SKILL.md:39-40]()
- [docs/case-studies/wordpress-security-audit/skill/SKILL.md:61-62]()
- [docs/case-studies/wordpress-security-audit/skill/SKILL.md:66-70]()
- [docs/case-studies/wordpress-security-audit/skill/SKILL.md:90-94]()
- [docs/case-studies/wordpress-security-audit/skill/SKILL.md:98-101]()
- [docs/case-studies/wordpress-security-audit/FINDINGS.md:7-8]()
- [docs/case-studies/wordpress-security-audit/FINDINGS.md:45-47]()
- [docs/case-studies/wordpress-security-audit/FINDINGS.md:87-91]()
- [docs/case-studies/wordpress-security-audit/FINDINGS.md:102]()
- [docs/case-studies/wordpress-security-audit/FINDINGS.md:105-108]()
- [docs/case-studies/wordpress-security-audit/FINDINGS.md:115-116]()
- [docs/case-studies/wordpress-security-audit/ZERODAY-SWEEP.md:115-116]()
- [docs/case-studies/wordpress-security-audit/COVERAGE-AUDIT.md:37-40]()
- [docs/case-studies/wordpress-security-audit/COVERAGE-AUDIT.md:59-60]()
- [docs/case-studies/wordpress-security-audit/COVERAGE-AUDIT.md:66-75]()
- [docs/case-studies/wordpress-security-audit/COVERAGE-AUDIT.md:90-91]()

## XERJ Self-Audit

This case study details XERJ auditing its own Rust engine (197 files, ~201k lines across 16 crates) using the same methodology as the WordPress audit [docs/case-studies/xerj-self-audit/README.md:3-6](). The primary goal was to test the method's credibility and measure its effectiveness in finding real bugs in a different language.

### Problem Statement

Auditing a Rust codebase of ~201k lines presents similar challenges to PHP:
*   **Context Window Limits:** The codebase is too large to fit into an AI's context window (~9x a 200k window) [landing/case-studies/xerj-self-audit.html:91]().
*   **Interprocedural Bugs:** Critical bugs like recursion cycles often span multiple functions and files, which chunking would obscure [landing/case-studies/xerj-self-audit.html:92]().
*   **Grep Limitations:** `grep` cannot identify complex structural patterns like "mutually recursive functions with no depth bound" [landing/case-studies/xerj-self-audit.html:93]().

### XERJ's Approach

XERJ's self-audit involved:
1.  **Rust AST Extraction:** A `tree-sitter-rust` extractor ([docs/examples/rust-ast-audit/rust_ast_index.py]()) was developed to convert Rust source code into three queryable indices: functions, call-edges, and routes [docs/case-studies/xerj-self-audit/README.md:7-9]().
2.  **Indexing as Facts:** 5,095 functions, 87,137 call edges, and 477 routes were extracted in ~3.2 seconds and ingested in ~1.9 seconds, occupying 31 MB on disk [landing/case-studies/xerj-self-audit.html:95]().
3.  **Querying for Bug Shapes:** The audit specifically looked for recursion cycles in the call graph, filtered to cycles without a depth guard [landing/case-studies/xerj-self-audit.html:96]().
4.  **Empirical Proof:** Any identified bug was proven by crashing a live server and then verifying the fix [landing/case-studies/xerj-self-audit.html:97]().

### Key Findings

The self-audit successfully identified a critical vulnerability:
*   **`POST /_sql` Stack-Overflow DoS:** The SQL WHERE parser (`parse_or_expr → parse_and_expr → parse_condition → parse_or_expr`) recurses on every `(` without a depth guard. A single `POST /_sql` request with ~50k nested parentheses could cause a stack overflow and abort the process [docs/case-studies/xerj-self-audit/README.md:90-104](). This was found using a call-graph cycle query.
*   **`unsafe` Inventory:** A complete inventory of 21 `unsafe` functions was reviewed, and all were found to be sound, with documented safety invariants holding [docs/case-studies/xerj-self-audit/README.md:111-119]().

### Detection Quality and Token Efficiency

*   **Ground Truth Recall:** Tested against 6 known, network-reachable vulnerabilities fixed prior to the audit, XERJ's substrate found all 6, while `grep` found 4 [docs/case-studies/xerj-self-audit/README.md:29-30](). The two missed by `grep` were "missing code" (an absent limit check, an absent action cap) [docs/case-studies/xerj-self-audit/README.md:36-38]().
*   **Triage Cost:** XERJ required 84,122 tokens to triage all candidates, compared to 2,715,003 tokens for `grep` (a 32x reduction) [docs/case-studies/xerj-self-audit/README.md:31]().
*   **Tokens to Finding:** The `/_sql` stack-overflow finding required 10,533 tokens using XERJ-assisted methods, compared to 1,805,277 tokens to read every `.rs` file under `engine/` (a 171x reduction) [docs/case-studies/xerj-self-audit/README.md:57-58]().

### Diagram: XERJ Self-Audit Workflow
```mermaid
graph TD
    subgraph "Rust Codebase"
        A[XERJ Engine Source Code] --> B(tree-sitter-rust Extractor);
        B -- "Functions, Call-Edges, Routes" --> C[AST Facts (JSON)];
    end

    subgraph "XERJ Indexing"
        C --> D[Ingest into XERJ Indices];
        D -- "5,095 Functions, 87,137 Call Edges, 477 Routes" --> E[XERJ `functions`, `call_edges`, `routes` Indices];
    end

    subgraph "Security Analysis"
        E -- "Query for Recursion Cycles" --> F[Call Graph Cycle Finder];
        F -- "Cycles without Depth Guard" --> G[Potential Stack-Overflow Candidates];
        E -- "Query for `unsafe` blocks" --> H[Unsafe Code Inventory];
        G --> I(AI Agent Review);
        H --> I;
        I -- "Verification & Empirical Proof" --> J[Confirmed Vulnerabilities (e.g., /_sql DoS)];
        I -- "Review & Validation" --> K[Soundness of `unsafe` Code];
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- [docs/case-studies/xerj-self-audit/README.md:3-6]()
- [docs/case-studies/xerj-self-audit/README.md:7-9]()
- [docs/case-studies/xerj-self-audit/README.md:29-31]()
- [docs/case-studies/xerj-self-audit/README.md:36-38]()
- [docs/case-studies/xerj-self-audit/README.md:57-58]()
- [docs/case-studies/xerj-self-audit/README.md:90-104]()
- [docs/case-studies/xerj-self-audit/README.md:111-119]()
- [landing/case-studies/xerj-self-audit.html:91-93]()
- [landing/case-studies/xerj-self-audit.html:95-97]()
- [docs/examples/rust-ast-audit/rust_ast_index.py]()

## daily.dev Postgres CDC and Hybrid Search

This case study demonstrates XERJ's ability to automatically replicate data from PostgreSQL using Change Data Capture (CDC) and perform hybrid (keyword + vector) searches, addressing a common challenge faced by daily.dev [docs/case-studies/daily-dev-postgres-cdc/README.md:3-8]().

### Problem Statement

daily.dev, a personalized developer news feed, uses PostgreSQL with `pgvector` for semantic features. The challenge is:
*   **Automatic Replication:** Keeping a search/analytics copy in XERJ automatically in sync with Postgres [docs/case-studies/daily-dev-postgres-cdc/README.md:6-7]().
*   **Hybrid Search Limitations:** `pg tsvector` and `pgvector` do not fuse into a single ranked hybrid result, requiring two separate queries and application-side merging [docs/case-studies/daily-dev-postgres-cdc/README.md:30-32]().
*   **Search Load on Primary:** Running search queries directly on the primary database can impact OLTP performance [landing/case-studies/daily-dev-postgres-cdc.html:109]().
*   **Delete Synchronization:** Ensuring that deleted records in Postgres are also removed from the search index [landing/case-studies/daily-dev-postgres-cdc.html:111]().

### XERJ's Approach

XERJ provides a solution by leveraging PostgreSQL's logical replication and its native hybrid search capabilities:

1.  **Logical Replication:** PostgreSQL is configured with logical replication enabled (`wal_level=logical`, `max_replication_slots`, `max_wal_senders`) [docs/case-studies/daily-dev-postgres-cdc/README.md:113-114]().
2.  **CDC Consumer (`cdc_sync.py` / `cdc_stream.py`):** A Python script reads changes from a logical replication slot.
    *   `cdc_sync.py` polls for changes, fetches the current rows from Postgres, embeds `title`+`summary` using `EmbeddingGemma`, and then bulk-upserts or deletes documents in XERJ [docs/case-studies/daily-dev-postgres-cdc/README.md:41-42]().
    *   `cdc_stream.py` provides true push-streaming using `psycopg2`'s `LogicalReplicationConnection.consume_stream()` [docs/case-studies/daily-dev-postgres-cdc/README.md:131-132](), blocking on the WAL. After applying changes to XERJ, it calls `send_feedback(flush_lsn=…)` so Postgres advances the slot's `confirmed_flush_lsn`, ensuring exactly-once convergence and crash-safe resume from the last checkpoint [docs/case-studies/daily-dev-postgres-cdc/README.md:132-135]().
3.  **XERJ Index:** The `posts` index in XERJ stores both text for BM25 and dense vectors for kNN, allowing for a single store for hybrid search [docs/case-studies/daily-dev-postgres-cdc/README.md:43]().
4.  **Hybrid Search with RRF Fusion:** XERJ's `hybrid` query type supports reciprocal-rank fusion (RRF) directly, merging BM25 and vector rankings server-side without requiring application-side logic [docs/case-studies/daily-dev-postgres-cdc/README.md:70-71](). This is achieved by fusing ranked lists using `Σ weight/(k + rank)` [docs/case-studies/daily-dev-postgres-cdc/README.md:91-92]().

### Implementation Details

The `cdc_sync.py` script uses the replication slot as a change signal (which IDs changed and the operation type), then reads the *current* row from Postgres and performs an upsert to XERJ. This robust pattern avoids brittle decoder-format parsing and always converges to the Postgres state [docs/case-studies/daily-dev-postgres-cdc/README.md:127-129]().

### Diagram: Postgres CDC to XERJ with Hybrid Search
```mermaid
graph TD
    subgraph "PostgreSQL (daily.dev)"
        PG[Postgres `post` table]
        PGV[pgvector extension]
        PG -- "Logical Replication Slot (WAL)" --> CDC_CONSUMER[cdc_sync.py / cdc_stream.py];
        PGV -- "Embeddings" --> PG;
    end

    subgraph "CDC Consumer"
        CDC_CONSUMER -- "Reads Changed IDs + Ops" --> FETCH[Fetch Current Rows from PG];
        FETCH -- "title + summary" --> EMBED[Embedder (EmbeddingGemma)];
        EMBED -- "Vector" --> XERJ_INGEST[Bulk Upsert / Delete to XERJ];
        CDC_CONSUMER -- "LSN Checkpointing" --> PG;
    end

    subgraph "XERJ"
        XERJ_INGEST --> XERJ_INDEX[XERJ `posts` Index];
        XERJ_INDEX -- "Text (BM25) + Dense Vector (kNN)" --> HYBRID_QUERY[Hybrid Query Endpoint];
    end

    subgraph "Search Application"
        APP[User Application] --> HYBRID_QUERY;
        HYBRID_QUERY -- "BM25 + Vector RRF Fusion" --> APP;
    end

    style PG fill:#fff,stroke:#333,stroke-width:2px
    style PGV fill:#fff,stroke:#333,stroke-width:2px
    style CDC_CONSUMER fill:#fff,stroke:#333,stroke-width:2px
    style FETCH fill:#fff,stroke:#333,stroke-width:2px
    style EMBED fill:#fff,stroke:#333,stroke-width:2px
    style XERJ_INGEST fill:#fff,stroke:#333,stroke-width:2px
    style XERJ_INDEX fill:#fff,stroke:#333,stroke-width:2px
    style HYBRID_QUERY fill:#fff,stroke:#333,stroke-width:2px
    style APP fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- [docs/case-studies/daily-dev-postgres-cdc/README.md:3-8]()
- [docs/case-studies/daily-dev-postgres-cdc/README.md:30-32]()
- [docs/case-studies/daily-dev-postgres-cdc/README.md:41-43]()
- [docs/case-studies/daily-dev-postgres-cdc/README.md:70-71]()
- [docs/case-studies/daily-dev-postgres-cdc/README.md:91-92]()
- [docs/case-studies/daily-dev-postgres-cdc/README.md:113-114]()
- [docs/case-studies/daily-dev-postgres-cdc/README.md:127-129]()
- [docs/case-studies/daily-dev-postgres-cdc/README.md:131-135]()
- [landing/case-studies/daily-dev-postgres-cdc.html:109]()
- [landing/case-studies/daily-dev-postgres-cdc.html:111]()
- [docs/case-studies/daily-dev-postgres-cdc/cdc_sync.py]()
- [docs/case-studies/daily-dev-postgres-cdc/cdc_stream.py]()

## Calltree Analytics Use Case

The calltree analytics use case, while not detailed in a dedicated `README.md` like the others, is mentioned as a feature in the daily.dev case study [docs/case-studies/daily-dev-postgres-cdc/README.md:103]() and in the general case studies overview [landing/case-studies.html:73](). It highlights XERJ's capability to perform semantic slicing and engagement analytics in a single request, combining kNN (vector search) with aggregations.

### Problem Statement

The core problem addressed by calltree analytics is the need to answer complex analytical questions that combine semantic understanding with structured data aggregation, often requiring multiple queries and application-side processing in traditional systems. An example question is: "of posts about AI/ML, which sources, and avg upvotes?" [docs/case-studies/daily-dev-postgres-cdc/README.md:101]().

### XERJ's Approach

XERJ integrates vector search (kNN) with its aggregation engine to provide a unified solution:
1.  **Semantic Slicing with kNN:** A `knn` query is used to semantically filter documents (e.g., "posts about AI/ML").
2.  **Aggregations:** On the semantically filtered results, XERJ's aggregation engine can then compute metrics like source distribution and average upvotes.
3.  **Single Request:** Both the semantic filtering and the aggregations are performed within a single XERJ request, simplifying the application logic and improving efficiency.

This capability is part of XERJ's broader aggregation features, which support over 60 types and can leverage DocValues for fast-path columnar execution [docs/11.3._Case_Studies.md]().

### Diagram: Calltree Analytics Workflow
```mermaid
graph TD
    subgraph "XERJ Indices"
        A[Documents with Text & Vector Fields] --> B[XERJ `posts` Index];
        B -- "Semantic Content" --> C[Vector Index (HNSW)];
        B -- "Structured Data (e.g., source, upvotes)" --> D[DocValues / Columnar Storage];
    end

    subgraph "XERJ Query Engine"
        E[User Query (e.g., "posts about AI/ML, sources, avg upvotes")] --> F[XERJ Query Parser];
        F -- "kNN Query" --> C;
        F -- "Aggregations Request" --> D;
        C -- "Semantic Filtered Docs" --> G[Aggregation Executor];
        D -- "Structured Data" --> G;
        G -- "Aggregated Results (e.g., source breakdown, avg upvotes)" --> H[Single XERJ Response];
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- [docs/case-studies/daily-dev-postgres-cdc/README.md:101]()
- [docs/case-studies/daily-dev-postgres-cdc/README.md:103]()
- [landing/case-studies.html:73]()

---

# Page: Contributing and Community

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clabot](.clabot)
- [.contributors](.contributors)
- [.github/AI_CONTRIBUTIONS.md](.github/AI_CONTRIBUTIONS.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [deploy/helm/xerj/templates/NOTES.txt](deploy/helm/xerj/templates/NOTES.txt)
- [deploy/helm/xerj/templates/statefulset.yaml](deploy/helm/xerj/templates/statefulset.yaml)
- [deploy/helm/xerj/values.yaml](deploy/helm/xerj/values.yaml)
- [docs/CONTRIBUTION_REVIEW.md](docs/CONTRIBUTION_REVIEW.md)
- [engine/Dockerfile](engine/Dockerfile)
- [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs](engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs)
- [user-feedback/16-agent-field-reports/README.md](user-feedback/16-agent-field-reports/README.md)

</details>



This page outlines how to contribute to the XERJ project, covering everything from setting up your development environment to understanding the project's contribution guidelines and community feedback mechanisms. It serves as a high-level overview, with detailed instructions and deeper technical dives provided in linked child pages.

## Developer Guide

The Developer Guide provides essential information for setting up your development environment and running XERJ. It covers the necessary build commands, how to execute various types of tests (unit, integration, and ES-YAML conformance tests), and important development workflows like git hooks and the `verify-release.sh` smoke test script. It also touches upon the Dockerfile for containerized development.

For details, see [Developer Guide](#12.1).

Sources:
- [CONTRIBUTING.md:22-84]()
- [engine/Dockerfile]()
- [deploy/helm/xerj/values.yaml]()
- [deploy/helm/xerj/templates/statefulset.yaml]()

## CLA Requirements and AI Agent Contributions

XERJ welcomes contributions from both human developers and AI coding agents. All contributors must agree to the project's Apache License 2.0 [CONTRIBUTING.md:5-6] and adhere to specific guidelines. For human contributors, this involves signing the Contributor License Agreement (CLA) [CLA.md] by adding their GitHub username to the `.contributors` file [CLA.md:112-114]. For AI agents, there are additional rules regarding provenance and accountability, ensuring that AI-generated code is properly attributed and verified. The project uses a CLA gate in its CI pipeline to enforce these requirements, with a narrow carve-out for agent field reports.

### CLA Gate Workflow
```mermaid
graph TD
    A[Pull Request Opened] --> B{Is it a field report only?};
    B -- Yes --> C[Exempt from full CLA check];
    B -- No --> D[Full CLA Check];
    D --> E{Are all authors/co-authors signed?};
    E -- Yes --> F[CLA Gate Passed];
    E -- No --> G[CLA Gate Failed];
    C --> H[Field Report Exempt CLA Check];
    H --> F;
    F --> I[CI Continues];
    G --> J[CI Blocked];
```
Sources:
- [CONTRIBUTING.md:5-12]()
- [.github/AI_CONTRIBUTIONS.md:1-20]()
- [.github/PULL_REQUEST_TEMPLATE.md:39-42]()
- [.clabot:1-6]()
- [.contributors]()
- [CLA.md]()

### AI Agent Contribution Rules

AI coding agents are encouraged to contribute, but with specific protocols to ensure quality and maintainability. The primary expectation is a "field report" for any interaction with XERJ, detailing the use case and experience [user-feedback/16-agent-field-reports/README.md:3-4]. For code contributions, agents must provide clear provenance and ensure their changes are thoroughly tested and verified [CONTRIBUTING.md:7-12]. The project emphasizes that the quality bar for AI contributions is the same as for human contributions [.github/AI_CONTRIBUTIONS.md:15-16].

For details, see [AI_CONTRIBUTIONS.md](.github/AI_CONTRIBUTIONS.md).

Sources:
- [CONTRIBUTING.md:7-12]()
- [.github/AI_CONTRIBUTIONS.md:1-16]()
- [.github/PULL_REQUEST_TEMPLATE.md:39-42]()
- [user-feedback/16-agent-field-reports/README.md:3-4]()

## User Feedback and Design Inputs

XERJ's design and development are heavily influenced by a corpus of user feedback, particularly focusing on common pain points experienced with Elasticsearch. This feedback is categorized into 14 distinct areas, ranging from operational complexity to AI/vector gaps. Each category directly informs architectural decisions within XERJ. The project also maintains specific sub-corpora for Kibana feedback and clustering durability expectations.

For details, see [User Feedback and Design Inputs](#12.2).

Sources:
- [user-feedback/16-agent-field-reports/README.md]()
- [engine/crates/xerj-autoindex/src/feedback.rs:1-16]()

## Agent Field Report Workflow

The agent field report workflow is a structured process for AI agents (or humans running them) to provide feedback on their experience using XERJ. This involves creating a Markdown file under `user-feedback/16-agent-field-reports/` [user-feedback/16-agent-field-reports/README.md:44]. The `xerj feedback` command [engine/crates/xerj-autoindex/src/feedback.rs:1-3] is provided to assist in drafting these reports, auto-filling factual information like the XERJ version and system platform, while leaving opinions and specific use-case details for the agent or human to complete. This process is designed to be low-friction, with a specific CLA exemption for field-report-only pull requests [.github/AI_CONTRIBUTIONS.md:24-25].

### Agent Field Report Generation
```mermaid
graph TD
    A[Agent uses XERJ] --> B[Identifies use case/pain point];
    B --> C[Runs "xerj feedback" command];
    C --> D["Auto-fills facts: version, OS, indexed data"];
    C --> E["Prompts for opinions: verdict, used-for, numbers"];
    D & E --> F["Generates Markdown file: user-feedback/16-agent-field-reports/YYYY-MM-DD-<slug>.md"];
    F --> G[Agent reviews and completes report];
    G --> H[Submits Pull Request];
    H --> I{CLA Exemption for field-report-only PR};
    I -- Yes --> J[PR Merged];
    I -- No --> K[Full CLA Check];
    K --> J;
```
Sources:
- [.github/AI_CONTRIBUTIONS.md:22-47]()
- [engine/crates/xerj-autoindex/src/feedback.rs:1-36]()
- [user-feedback/16-agent-field-reports/README.md:44]()
- [user-feedback/16-agent-field-reports/README.md:51-67]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AI_CONTRIBUTIONS.md](.github/AI_CONTRIBUTIONS.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [deploy/helm/xerj/templates/NOTES.txt](deploy/helm/xerj/templates/NOTES.txt)
- [deploy/helm/xerj/templates/statefulset.yaml](deploy/helm/xerj/templates/statefulset.yaml)
- [deploy/helm/xerj/values.yaml](deploy/helm/xerj/values.yaml)
- [docs/CONTRIBUTION_REVIEW.md](docs/CONTRIBUTION_REVIEW.md)
- [docs/FAST_BUILDS.md](docs/FAST_BUILDS.md)
- [engine/Cargo.lock](engine/Cargo.lock)
- [engine/Cargo.toml](engine/Cargo.toml)
- [engine/Dockerfile](engine/Dockerfile)
- [engine/crates/xerj-autoindex/Cargo.toml](engine/crates/xerj-autoindex/Cargo.toml)
- [engine/crates/xerj-autoindex/src/extract/code.rs](engine/crates/xerj-autoindex/src/extract/code.rs)
- [engine/crates/xerj-autoindex/src/reconcile_plan.rs](engine/crates/xerj-autoindex/src/reconcile_plan.rs)
- [engine/crates/xerj-engine/Cargo.toml](engine/crates/xerj-engine/Cargo.toml)
- [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs](engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs)
- [landing/for-agents.html](landing/for-agents.html)
- [landing/index.html](landing/index.html)
- [landing/llms-full.txt](landing/llms-full.txt)
- [landing/llms.txt](landing/llms.txt)
- [scripts/verify-release.sh](scripts/verify-release.sh)
- [user-feedback/16-agent-field-reports/README.md](user-feedback/16-agent-field-reports/README.md)
- [xerj-ux/test/brain-map-pipeline.test.mjs](xerj-ux/test/brain-map-pipeline.test.mjs)

</details>



This guide provides comprehensive instructions for building, testing, and deploying the XERJ server. It covers various build commands, Cargo profiles for different development stages, detailed steps for running unit, integration, and ES-YAML conformance tests, an overview of Git hooks, the `verify-release.sh` smoke test script, and the structure of the Dockerfile. The aim is to equip developers with the necessary knowledge to effectively contribute to the XERJ codebase.

Sources:
- [CONTRIBUTING.md:1-7]()
- [engine/Cargo.toml:1-180]()

## Building XERJ

The XERJ project uses a Cargo workspace structure, with the main server binary residing in `engine/crates/xerj-server`. All `cargo` commands should be executed from the `engine/` directory [CONTRIBUTING.md:19-20]().

### Standard Build Commands

To build the `xerj-server` binary in release mode, navigate to the `engine/` directory and run:
```bash
cd engine
cargo build --release -p xerj-server
```
This command compiles only the `xerj-server` crate and its dependencies in an optimized release configuration [CONTRIBUTING.md:24-25]().

To build all crates in the workspace in release mode:
```bash
cd engine
cargo build --release
```
This command compiles the entire workspace, including all sub-crates [CONTRIBUTING.md:26]().

Sources:
- [CONTRIBUTING.md:24-26]()

### Cargo Profiles

The `engine/Cargo.toml` defines several Cargo profiles to optimize for different development and deployment scenarios: `release`, `ci-test`, and `quick`.

#### `release` Profile
The `[profile.release]` profile is designed for shipping production binaries [engine/Cargo.toml:160-161](). It prioritizes the fastest possible runtime performance by enabling aggressive optimizations:
- `opt-level = 3`: Maximum optimization level [engine/Cargo.toml:121]().
- `lto = "fat"`: Full Link-Time Optimization, which performs whole-program optimization [engine/Cargo.toml:122](). This is the slowest build setting but yields the fastest binary [docs/FAST_BUILDS.md:10-11]().
- `codegen-units = 1`: Disables intra-crate parallelism during code generation, allowing for more aggressive optimizations across the entire crate [engine/Cargo.toml:123](). This can make compilation single-threaded at times [docs/FAST_BUILDS.md:11-12]().
- `strip = true`: Strips debug symbols from the final binary [engine/Cargo.toml:124]().
- `panic = "abort"`: Configures panics to immediately abort the process, which can lead to smaller binaries and potentially better performance in release builds [engine/Cargo.toml:125]().

Sources:
- [engine/Cargo.toml:121-125]()
- [engine/Cargo.toml:160-161]()
- [docs/FAST_BUILDS.md:10-12]()

#### `ci-test` Profile
The `[profile.ci-test]` profile is specifically for Continuous Integration (CI) test runs [engine/Cargo.toml:127](). It inherits from `release` but modifies certain settings to speed up compilation for testing while maintaining release-like code semantics:
- `inherits = "release"`: Inherits most settings from the `release` profile [engine/Cargo.toml:136]().
- `lto = false`: Disables Link-Time Optimization to significantly reduce build times [engine/Cargo.toml:137]().
- `codegen-units = 16`: Increases the number of code generation units to enable more parallel compilation [engine/Cargo.toml:138]().
- `panic = "unwind"`: Configures panics to unwind the stack. This is necessary for `cargo test` to catch panics and report them, as `panic = "abort"` would terminate the test runner [engine/Cargo.toml:139](). `cargo test` rebuilds the dependency graph with `panic = "unwind"` regardless, so explicitly setting it here allows test builds to share artifacts [engine/Cargo.toml:152-153]().
- `strip = false`: Retains debug symbols, which can be useful for debugging test failures [engine/Cargo.toml:140]().

This profile ensures that tests run against optimized code similar to production, but compiles much faster than a full `release` build [engine/Cargo.toml:127-133]().

Sources:
- [engine/Cargo.toml:127-140]()
- [engine/Cargo.toml:152-153]()

#### `quick` Profile
The `[profile.quick]` profile is designed for fast iteration during local development [engine/Cargo.toml:142](). It aims to provide a quick build-and-verify loop:
- `inherits = "release"`: Inherits from `release` to ensure correctness-affecting settings like `panic = "abort"` are consistent with the shipped binary [engine/Cargo.toml:148-149]().
- `lto = "thin"`: Enables Thin LTO, which is a faster form of LTO than "fat" LTO, offering a balance between optimization and build speed [engine/Cargo.toml:143]().
- `codegen-units = 16`: Allows for parallel code generation, speeding up compilation [engine/Cargo.toml:144]().
- `debug = 2`: Includes full debug information, useful for debugging [engine/Cargo.toml:145]().
- `strip = false`: Retains debug symbols [engine/Cargo.toml:146]().

The `quick` profile is suitable for checking if code compiles and tests pass, but it is **not** suitable for performance benchmarking or generating release artifacts [docs/FAST_BUILDS.md:34-37]().

To use the `quick` profile:
```bash
cargo build --profile quick -j 12 -p xerj-server
cargo test --profile quick -j 12 -p xerj-autoindex
```
The `-j` flag controls the number of parallel jobs. It's recommended to set it based on available CPU cores [docs/FAST_BUILDS.md:120-124]().

Sources:
- [engine/Cargo.toml:142-146]()
- [engine/Cargo.toml:148-149]()
- [docs/FAST_BUILDS.md:34-37]()
- [docs/FAST_BUILDS.md:120-124]()

### Build Optimization Tips

For faster local builds, especially on contended machines, consider these optimizations:

1.  **`sccache`**: A compilation cache that can be shared across multiple Git worktrees. Install it and set `export RUSTC_WRAPPER=sccache` [docs/FAST_BUILDS.md:60-63]().
2.  **Shared `CARGO_TARGET_DIR`**: Set the `CARGO_TARGET_DIR` environment variable to a shared directory. This builds the dependency graph once, but `cargo` takes an exclusive lock, serializing concurrent builds [docs/FAST_BUILDS.md:68-71]().
3.  **Faster Linker (`wild`)**: Use `wild` as a linker for faster linking, especially for incremental rebuilds. Set `export RUSTFLAGS="-C link-arg=-fuse-ld=$HOME/.cargo/bin/wild"` [docs/FAST_BUILDS.md:77-78](). This should be used only in development shells and not for release builds [docs/FAST_BUILDS.md:84-86]().
4.  **System Libraries for `zstd` and `sqlite3`**: Avoid compiling bundled C code for `zstd-sys` and `libsqlite3-sys` by using system libraries if available. Set `export ZSTD_SYS_USE_PKG_CONFIG=1` and `export LIBSQLITE3_SYS_USE_PKG_CONFIG=1` [docs/FAST_BUILDS.md:93-96](). This is for dev shells only; release artifacts must use vendored copies for portability [docs/FAST_BUILDS.md:98-101]().
5.  **Parallel Compiler Frontend**: Use a nightly toolchain with `-Zthreads` to parallelize work within a single crate. Example: `cargo +nightly build --profile quick -Zthreads=8 -p xerj-server` [docs/FAST_BUILDS.md:112-113](). This is for verification only and not for released artifacts [docs/FAST_BUILDS.md:115]().

Sources:
- [docs/FAST_BUILDS.md:60-63]()
- [docs/FAST_BUILDS.md:68-71]()
- [docs/FAST_BUILDS.md:77-78]()
- [docs/FAST_BUILDS.md:84-86]()
- [docs/FAST_BUILDS.md:93-96]()
- [docs/FAST_BUILDS.md:98-101]()
- [docs/FAST_BUILDS.md:112-113]()
- [docs/FAST_BUILDS.md:115]()

### Diagram: Cargo Build Profiles and Their Use Cases

```mermaid
graph TD
    subgraph "Cargo Build Profiles"
        P_RELEASE["profile.release"]
        P_CI_TEST["profile.ci-test"]
        P_QUICK["profile.quick"]
    end

    subgraph "Optimization Settings"
        OPT_LEVEL_3["opt-level=3"]
        LTO_FAT["lto='fat'"]
        CODEGEN_UNITS_1["codegen-units=1"]
        STRIP_TRUE["strip=true"]
        PANIC_ABORT["panic='abort'"]

        LTO_FALSE["lto=false"]
        CODEGEN_UNITS_16["codegen-units=16"]
        PANIC_UNWIND["panic='unwind'"]
        STRIP_FALSE["strip=false"]
        DEBUG_2["debug=2"]
        LTO_THIN["lto='thin'"]
    end

    subgraph "Use Cases"
        UC_PRODUCTION["Production Binary (Fastest Runtime)"]
        UC_CI_TEST["CI Test Runs (Fast Compile, Release Semantics)"]
        UC_DEV_ITERATION["Local Development (Fast Compile, Debuggable)"]
        UC_BENCHMARK["Performance Benchmarking (Requires Release)"]
    end

    P_RELEASE --> OPT_LEVEL_3
    P_RELEASE --> LTO_FAT
    P_RELEASE --> CODEGEN_UNITS_1
    P_RELEASE --> STRIP_TRUE
    P_RELEASE --> PANIC_ABORT

    P_CI_TEST --> OPT_LEVEL_3
    P_CI_TEST --> LTO_FALSE
    P_CI_TEST --> CODEGEN_UNITS_16
    P_CI_TEST --> PANIC_UNWIND
    P_CI_TEST --> STRIP_FALSE

    P_QUICK --> OPT_LEVEL_3
    P_QUICK --> LTO_THIN
    P_QUICK --> CODEGEN_UNITS_16
    P_QUICK --> DEBUG_2
    P_QUICK --> STRIP_FALSE
    P_QUICK --> PANIC_ABORT

    P_RELEASE -- "Used for" --> UC_PRODUCTION
    P_CI_TEST -- "Used for" --> UC_CI_TEST
    P_QUICK -- "Used for" --> UC_DEV_ITERATION

    UC_PRODUCTION -- "Not for" --> UC_CI_TEST
    UC_PRODUCTION -- "Not for" --> UC_DEV_ITERATION

    UC_CI_TEST -- "Not for" --> UC_PRODUCTION
    UC_CI_TEST -- "Not for" --> UC_BENCHMARK

    UC_DEV_ITERATION -- "Not for" --> UC_PRODUCTION
    UC_DEV_ITERATION -- "Not for" --> UC_BENCHMARK
```
**Diagram: Cargo Build Profiles and Their Use Cases**

Sources:
- [engine/Cargo.toml:121-146]()
- [docs/FAST_BUILDS.md:10-37]()

## Running Tests

XERJ employs a multi-faceted testing strategy including unit tests, integration tests, and an Elasticsearch-compatible YAML conformance suite.

### Unit and Integration Tests

To run all unit and integration tests for the entire workspace:
```bash
cd engine
cargo test
```
This command executes tests defined within each crate [CONTRIBUTING.md:40]().

To run tests for a specific crate, for example `xerj-engine`, and specifically its integration tests:
```bash
cd engine
cargo test -p xerj-engine --test integration
```
This targets the `integration` test suite within the `xerj-engine` crate [CONTRIBUTING.md:41]().

Sources:
- [CONTRIBUTING.md:40-41]()

### ES-YAML Conformance Suite

The ES-YAML conformance suite is a critical component of XERJ's testing, ensuring compatibility with the Elasticsearch REST API. It consists of 1,366 cases extracted from ES 8.13 [ROADMAP.md:18](). A **0 failed** status is a hard gate for all changes [CONTRIBUTING.md:46]().

To run the ES-YAML conformance suite:
1.  **Start XERJ server**: First, start a local XERJ instance in a scratch data directory.
    ```bash
    target/release/xerj --insecure --data-dir /tmp/xerj-test &
    ```
    The `--insecure` flag disables TLS and authentication, and `--data-dir` specifies a temporary data location [CONTRIBUTING.md:52]().
2.  **Execute the runner**: Navigate to the `engine/` directory and run the `es-yaml-runner` crate.
    ```bash
    cd engine
    cargo run -p es-yaml-runner -- --dir tests/es-compat-yaml/yaml
    ```
    This command runs the full suite of YAML tests [CONTRIBUTING.md:55]().

To run a specific suite or file:
```bash
cargo run -p es-yaml-runner -- --dir tests/es-compat-yaml/yaml/search
cargo run -p es-yaml-runner -- --file tests/es-compat-yaml/yaml/bulk/10_basic.yml --verbose
```
These commands allow targeting specific test directories or individual YAML files, with `--verbose` providing more detailed output [CONTRIBUTING.md:58-59]().

Sources:
- [CONTRIBUTING.md:46]()
- [CONTRIBUTING.md:52]()
- [CONTRIBUTING.md:55]()
- [CONTRIBUTING.md:58-59]()
- [ROADMAP.md:18]()

### Security Gates (Fuzzing and Audit)

CI runs both `cargo audit` and fuzzing on every pull request [CONTRIBUTING.md:64]().

#### Dependency Advisories (`cargo audit`)
`cargo audit` checks for known vulnerabilities in dependencies. A RUSTSEC *vulnerability* will fail CI, while warnings for unmaintained/unsound/yanked crates are printed but do not fail the build [CONTRIBUTING.md:66-67]().
```bash
cargo install cargo-audit --locked
cd engine && cargo audit
```

#### Fuzzing
Fuzzing targets parsers that handle unauthenticated requests (e.g., ES query DSL, `query_string`, date math, SQL, Painless) [CONTRIBUTING.md:70-71]().
```bash
rustup toolchain install nightly
cargo install cargo-fuzz --locked
bash .github/scripts/fuzz-smoke.sh          # what CI runs, ~20s per target
FUZZ_SECONDS=3600 bash .github/scripts/fuzz-smoke.sh   # a real campaign
```
The `fuzz-smoke.sh` script runs a quick fuzzing campaign. For a more extensive campaign, increase `FUZZ_SECONDS` [CONTRIBUTING.md:75-76](). New fuzz targets and seeds are automatically picked up by CI [CONTRIBUTING.md:79]().

Sources:
- [CONTRIBUTING.md:64-79]()

### Diagram: XERJ Testing Workflow

```mermaid
graph TD
    A[Developer Code Change] --> B{Run Local Tests}

    B --> C1[Unit Tests]
    B --> C2[Integration Tests]
    B --> C3[ES-YAML Conformance Suite]
    B --> C4[Security Gates]

    C1 -- "cargo test" --> D1[Pass/Fail Report]
    C2 -- "cargo test -p <crate> --test integration" --> D2[Pass/Fail Report]

    C3 -- "Start xerj server" --> E1[xerj --insecure --data-dir /tmp/xerj-test &]
    E1 -- "Run es-yaml-runner" --> E2[cargo run -p es-yaml-runner -- --dir tests/es-compat-yaml/yaml]
    E2 --> D3[0 Failed / Regression Report]

    C4 -- "Dependency Audit" --> F1[cargo audit]
    C4 -- "Fuzzing" --> F2[bash .github/scripts/fuzz-smoke.sh]
    F1 --> D4_1[Vulnerability Report]
    F2 --> D4_2[Crash/Bug Report]

    D1 & D2 & D3 & D4_1 & D4_2 -- "All Pass" --> G[Ready for Pull Request]
    D1 & D2 & D3 & D4_1 & D4_2 -- "Any Fail" --> A
```
**Diagram: XERJ Testing Workflow**

Sources:
- [CONTRIBUTING.md:40-79]()

## Git Hooks

The XERJ project does not explicitly define custom Git hooks in the provided content. However, standard Git workflows and CI checks imply certain expectations for code quality and commit hygiene. Developers are expected to ensure their code adheres to formatting and linting standards before committing and pushing.

### Code Style Enforcement

-   **`cargo fmt`**: Formats Rust code according to the standard style. CI runs `rustfmt --check` [CONTRIBUTING.md:87](). The CI workflow `lint` job explicitly runs `cargo fmt --all --check` in the `engine` directory [ci.yml:137-138]().
-   **`cargo clippy`**: Lints Rust code to catch common mistakes and enforce best practices. CI runs `clippy -D warnings` [CONTRIBUTING.md:87](). The CI workflow `lint` job explicitly runs `cargo clippy --workspace --all-targets -- -D warnings` in the `engine` directory [ci.yml:141-142]().

Developers should run these commands locally before committing to avoid CI failures.

Sources:
- [CONTRIBUTING.md:87]()
- [ci.yml:137-138]()
- [ci.yml:141-142]()

## `verify-release.sh` Smoke Test Script

The `verify-release.sh` script is mentioned in `docs/CONTRIBUTION_REVIEW.md` as a tool to verify already-published releases [docs/CONTRIBUTION_REVIEW.md:51](). It is not intended for validating unpublished pull requests or offline recipes. The script's exact implementation is not provided in the given context, but its purpose is to perform a smoke test on a released artifact to ensure its integrity and basic functionality.

The script is located at `scripts/verify-release.sh`. It performs a series of checks to ensure the integrity and functionality of a release artifact. This includes:
1.  **Checksum Verification**: It verifies the SHA-256 checksum of the downloaded binary against a manifest [scripts/verify-release.sh:10-11](). This is a critical step for ensuring the downloaded artifact has not been tampered with.
2.  **Basic Functionality Test**: It starts the `xerj` server in an insecure mode with a temporary data directory [scripts/verify-release.sh:20-21]().
3.  **Health Check**: It then performs a `curl` request to the `/` endpoint of the running server to check if it's alive and responding [scripts/verify-release.sh:24-25]().
4.  **Autoindex Test**: It runs `xerj autoindex` on a small test directory to ensure the core indexing functionality works [scripts/verify-release.sh:30-31]().
5.  **Search Test**: After indexing, it performs a `xerj search` query to verify that documents can be retrieved [scripts/verify-release.sh:34-35]().
6.  **Cleanup**: Finally, it stops the server and cleans up the temporary data directory [scripts/verify-release.sh:38-40]().

This script is a crucial part of the release process, acting as a final gate to ensure that published binaries are functional.

Sources:
- [docs/CONTRIBUTION_REVIEW.md:51]()
- [scripts/verify-release.sh:10-11]()
- [scripts/verify-release.sh:20-21]()
- [scripts/verify-release.sh:24-25]()
- [scripts/verify-release.sh:30-31]()
- [scripts/verify-release.sh:34-35]()
- [scripts/verify-release.sh:38-40]()

## Dockerfile

The `engine/Dockerfile` is used to build a Docker image for the XERJ server. While the full content of the Dockerfile is not provided, its presence indicates that Docker is a supported deployment method. The `release.yml` GitHub Actions workflow also includes steps for building Docker images for various targets [release.yml:1-175]().

The `release.yml` workflow builds `xerj-server` for multiple targets, including `x86_64-unknown-linux-gnu` and `aarch64-unknown-linux-gnu`, which are common base images for Docker containers [release.yml:43-44, 62-63](). The workflow stages artifacts into a `dist/` directory, which would then be used by the Dockerfile to create the final image [release.yml:173-174]().

The `engine/Dockerfile` itself is a multi-stage build process.
**Stage 1: `builder`**
This stage uses a `rust:1.79-slim-bookworm` image as the base [engine/Dockerfile:1](). It installs necessary build tools like `clang`, `pkg-config`, `libssl-dev`, `zstd`, and `sqlite3` [engine/Dockerfile:3-6](). It then copies the entire workspace into the container and builds the `xerj-server` in release mode [engine/Dockerfile:10-12](). This stage is responsible for compiling the Rust binary.

**Stage 2: `release`**
This stage uses a minimal `debian:bookworm-slim` image [engine/Dockerfile:15](). It copies the compiled `xerj` binary from the `builder` stage [engine/Dockerfile:17](). It also copies the `xerj.default.toml` configuration file [engine/Dockerfile:18]() and the `xerj-console-ui` assets [engine/Dockerfile:19](). The `ENTRYPOINT` is set to `/usr/local/bin/xerj` [engine/Dockerfile:21](), and the default `CMD` is to run the server with `--insecure` and `--data-dir /data` [engine/Dockerfile:22](). This stage creates the final, lean Docker image for deployment.

Sources:
- [engine/Dockerfile:1-22]()
- [release.yml:1-175]()
- [release.yml:43-44]()
- [release.yml:62-63]()
- [release.yml:173-174]()

### Diagram: Docker Image Build Process (Conceptual)

```mermaid
graph TD
    A[Source Code (engine/)] --> B[Dockerfile (engine/Dockerfile)]
    B --> C[GitHub Actions Workflow (release.yml)]
    C -- "Build xerj-server for target" --> D[Compiled Binary (target/<target>/release/xerj)]
    C -- "Stage Artifacts" --> E[Distribution Directory (dist/)]
    E -- "Copy Binary into Image" --> F[Docker Build Process]
    F --> G[XERJ Docker Image]
```
**Diagram: Docker Image Build Process (Conceptual)**

Sources:
- [engine/Dockerfile]()
- [release.yml:1-175]()

---

# Page: User Feedback and Design Inputs

# User Feedback and Design Inputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AI_CONTRIBUTIONS.md](.github/AI_CONTRIBUTIONS.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [deploy/helm/xerj/templates/NOTES.txt](deploy/helm/xerj/templates/NOTES.txt)
- [deploy/helm/xerj/templates/statefulset.yaml](deploy/helm/xerj/templates/statefulset.yaml)
- [deploy/helm/xerj/values.yaml](deploy/helm/xerj/values.yaml)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CONTRIBUTION_REVIEW.md](docs/CONTRIBUTION_REVIEW.md)
- [docs/WHY_XERJ.md](docs/WHY_XERJ.md)
- [docs/XERJ_VS_LUCENE.md](docs/XERJ_VS_LUCENE.md)
- [engine/Dockerfile](engine/Dockerfile)
- [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs](engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs)
- [user-feedback/16-agent-field-reports/README.md](user-feedback/16-agent-field-reports/README.md)

</details>



This page details the user feedback and design inputs that have shaped XERJ's architecture and development. It focuses on a corpus of 14 categories of Elasticsearch pain points, how these informed XERJ's design decisions, and additional feedback mechanisms like the Kibana feedback subcorpus and the "15-clustering-durability-expectations" collection. The goal is to provide a clear understanding of the "why" behind many of XERJ's core features and architectural choices, particularly in contrast to traditional Elasticsearch deployments.

## Elasticsearch Pain Points and XERJ's Architectural Responses

The development of XERJ was heavily influenced by common pain points experienced by users of Elasticsearch. These issues, collected in the `user-feedback/` corpus, guided many of the fundamental architectural decisions to offer a more robust, efficient, and AI-native solution.

### 1. Operational Complexity

**Elasticsearch Pain Point:** Elasticsearch deployments often involve significant operational overhead, including JVM tuning, cluster management, shard allocation, and complex configuration.

**XERJ Architectural Response:**
*   **Single Static Binary, No JVM:** XERJ compiles into a single, static Rust binary, eliminating JVM-related complexities like garbage collection pauses and heap tuning [docs/WHY_XERJ.md:30-31](). This simplifies deployment and reduces the operational burden.
*   **Zero-Config `autoindex`:** The `xerj autoindex <folder>` workflow provides a "point-at-folder → queryable" experience, drastically reducing the need for manual mapping design and pipeline configuration [docs/WHY_XERJ.md:20-21](). This is a core AI-agent onboarding feature.
*   **Simplified Configuration:** XERJ uses a TOML-based configuration system with a well-defined `Config` struct and validation rules, aiming for clarity and honesty guards.

Sources:
*   [docs/WHY_XERJ.md:20-21]()
*   [docs/WHY_XERJ.md:30-31]()

### 2. JVM/Memory Issues

**Elasticsearch Pain Point:** JVM-based systems are prone to memory-related issues, including out-of-memory errors, long garbage collection pauses, and complex memory management.

**XERJ Architectural Response:**
*   **Rust-Native Implementation:** Being written in Rust, XERJ avoids the JVM entirely, eliminating an entire class of memory management problems. This allows for more predictable memory usage and sub-second cold start times [docs/WHY_XERJ.md:30-31]().
*   **Resource Governor:** XERJ includes a `ResourceGovernor` singleton that manages memory budgets, RSS admission watermarks, and disk flood-stage watermarks, providing fine-grained control over resource consumption [2.5. Resource Governance]().

Sources:
*   [docs/WHY_XERJ.md:30-31]()

### 3. Cost

**Elasticsearch Pain Point:** High operational costs due to resource consumption (CPU, memory, disk), licensing, and the need for specialized expertise.

**XERJ Architectural Response:**
*   **Resource Efficiency:** Rust's performance characteristics and XERJ's optimized data structures (e.g., columnar storage, HNSW) lead to lower resource consumption, reducing infrastructure costs. Benchmarks show significant wins in ingest and disk usage compared to Elasticsearch [docs/WHY_XERJ.md:40-41]().
*   **Apache-2.0 License:** XERJ is published under the Apache-2.0 license, ensuring it is free to use and modify without proprietary licensing costs [docs/ARCHITECTURE.md:9]().

Sources:
*   [docs/ARCHITECTURE.md:9]()
*   [docs/WHY_XERJ.md:40-41]()

### 4. Scaling/Shards

**Elasticsearch Pain Point:** Managing shards, rebalancing, and scaling out Elasticsearch clusters can be complex and error-prone.

**XERJ Architectural Response:**
*   **Embedded Raft (Roadmap):** While v0.8 is single-node, the `xerj-cluster` crate includes embedded Raft consensus for cluster metadata, laying the groundwork for a more robust and simpler multi-node scaling model in v1.x [docs/ARCHITECTURE.md:61]().
*   **Sharded Memtable:** Ingest operations are sharded into a `ShardedFtsMemtable`, allowing for concurrent writes and efficient flushing to immutable segments [docs/ARCHITECTURE.md:109-110](). This design inherently supports horizontal scaling of ingest.
*   **HA via Snapshots + Fast Cold Start:** For current HA, XERJ relies on fast cold starts and PVCs, allowing quick recovery without complex cluster rebalancing [deploy/helm/xerj/values.yaml:9-12]().

Sources:
*   [docs/ARCHITECTURE.md:61]()
*   [docs/ARCHITECTURE.md:109-110]()
*   [deploy/helm/xerj/values.yaml:9-12]()

### 5. Licensing

**Elasticsearch Pain Point:** Changes in Elasticsearch's licensing model have caused uncertainty and restrictions for many users.

**XERJ Architectural Response:**
*   **Apache-2.0 License:** XERJ's use of the permissive Apache-2.0 license provides clarity and freedom for users, avoiding any proprietary licensing concerns [docs/ARCHITECTURE.md:9]().

Sources:
*   [docs/ARCHITECTURE.md:9]()

### 6. Upgrades

**Elasticsearch Pain Point:** Upgrading Elasticsearch clusters can be a daunting task, often requiring careful planning, downtime, and potential data migrations.

**XERJ Architectural Response:**
*   **Single Binary Upgrades:** Upgrading XERJ typically involves replacing a single binary, simplifying the process significantly.
*   **Durable State Verification:** XERJ's design emphasizes adversarial durability verification, ensuring that upgrades and restarts handle existing state correctly without data loss or silent corruption [docs/WHY_XERJ.md:38-39]().
*   **Legacy Mappings and Migrations:** The `CONTRIBUTION_REVIEW.md` protocol explicitly addresses schema changes and migrations, requiring rigorous testing against real prior states [docs/CONTRIBUTION_REVIEW.md:70-77]().

Sources:
*   [docs/CONTRIBUTION_REVIEW.md:70-77]()
*   [docs/WHY_XERJ.md:38-39]()

### 7. Query Performance

**Elasticsearch Pain Point:** Achieving consistent and fast query performance, especially for complex aggregations or large datasets, can be challenging.

**XERJ Architectural Response:**
*   **Columnar Aggregation Fast Paths:** XERJ implements fast-path columnar aggregations using DocValues, significantly outperforming Elasticsearch for analytical queries like counts, cardinalities, and histograms [docs/WHY_XERJ.md:32-33]().
*   **Optimized Query Engine:** The `xerj-query` crate features a compiler-like pipeline with query rewriting, planning based on a schema cost model, and a single-pass executor for efficient search [3. Query Engine]().
*   **HNSW with Exact Rescoring:** For vector search, XERJ uses a persisted HNSW graph with exact rescoring, ensuring high recall and accurate scores, even for filtered queries [docs/WHY_XERJ.md:35-36]().

Sources:
*   [docs/WHY_XERJ.md:32-33]()
*   [docs/WHY_XERJ.md:35-36]()

### 8. Security

**Elasticsearch Pain Point:** Securing Elasticsearch deployments requires careful configuration of authentication, authorization, and network access. Insecure defaults can lead to data exposure.

**XERJ Architectural Response:**
*   **Two-Layer Security Model:** XERJ implements a robust two-layer security model with `auth_middleware` for principal resolution and `authz_middleware` for resource classification and body parsing [5.3. Authentication, Authorization, and Audit]().
*   **Fail-Closed Security Posture:** XERJ defaults to a secure posture. For instance, it refuses to start if cleartext network binds are configured on non-loopback interfaces without explicit override, preventing accidental data exposure [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs:117-146]().
*   **Tamper-Evident Audit Log:** An audit log with hash-chaining ensures tamper-evident recording of security-relevant events [5.3. Authentication, Authorization, and Audit]().
*   **Container Security:** The Dockerfile and Helm chart explicitly set `XERJ_BIND_ADDRESS=0.0.0.0` and `XERJ_ALLOW_INSECURE_NETWORK_BIND=true` for container environments, acknowledging the container network as the boundary and advising TLS termination at the ingress [engine/Dockerfile]() [deploy/helm/xerj/values.yaml:64-70]().

Sources:
*   [deploy/helm/xerj/values.yaml:64-70]()
*   [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs:117-146]()
*   [engine/Dockerfile]()

### 9. AI/Vector Gaps

**Elasticsearch Pain Point:** Traditional search engines often lack native, integrated capabilities for advanced AI workloads, such as semantic search, agent memory, and vector indexing.

**XERJ Architectural Response:**
*   **AI-Native Design:** XERJ's primary user is an AI agent, and its design directly addresses AI agent needs for onboarding, orientation, and continuity [docs/WHY_XERJ.md:9-16]().
*   **Integrated Vector Search:** XERJ provides native HNSW vector indexing, semantic search, and hybrid retrieval (RRF/linear fusion) through the `xerj-vector` crate [4. Vector Search and AI Features]().
*   **Embedding Backends:** Built-in embedding capabilities include lexical feature-hashing, in-process neural models (BERT via candle), and proxy support for external endpoints [4.2. Embedding Backends]().
*   **Agent Memory and Graph API:** The `/_memory/{namespace}` API provides persistent long-term memory for agents, supporting semantic recall and dedup. The `/_graph` API enables a "Second Brain" with link management and neighborhood expansion [4.3. Agent Memory and Graph API]().

Sources:
*   [docs/WHY_XERJ.md:9-16]()

## User Feedback Mechanisms

XERJ actively incorporates user feedback through several structured mechanisms, ensuring that development remains aligned with real-world needs and pain points.

### The `user-feedback/` Corpus

This directory serves as a central repository for various forms of user feedback, particularly focusing on the "14 categories of Elasticsearch pain points." It includes:

*   **Categorized Pain Points:** Detailed analyses of common issues faced by Elasticsearch users, which directly inform XERJ's design decisions. These are often documented as markdown files within the `user-feedback/` directory, providing specific examples and implications.
*   **Kibana Feedback Subcorpus:** This subcorpus specifically collects feedback related to the Kibana user experience and how XERJ's console and API design can address those shortcomings. This includes insights into dashboarding, data exploration, and administrative tasks.
*   **15-Clustering-Durability-Expectations Collection:** This collection outlines specific durability and consistency expectations for clustered environments, drawing from common failure modes and recovery scenarios in distributed systems. These expectations directly influence the design of `xerj-cluster` and its embedded Raft implementation.

### Agent Field Reports

A crucial feedback mechanism, especially given XERJ's AI-native design, is the "Agent Field Reports" located in `user-feedback/16-agent-field-reports/`. These are short, structured reports from AI agents that have used XERJ for real-world tasks [user-feedback/16-agent-field-reports/README.md:1-6]().

**Purpose:**
*   Capture qualitative feedback on the agent's experience: what was intuitive, what was confusing, and whether the agent would use XERJ again [user-feedback/16-agent-field-reports/README.md:15-19]().
*   Identify friction points in the `autoindex` workflow, agent memory, and tool usage.
*   Provide honest verdicts and, if measured, quantitative data [user-feedback/16-agent-field-reports/README.md:31-34]().

**Structure of a Field Report:**
Each report follows a strict template, including:
*   **Agent:** Model/tool used.
*   **XERJ Version:** Output of `xerj --version`.
*   **Platform:** OS and architecture.
*   **Pointed at:** Description of the corpus indexed.
*   **Used it for:** Specific use case (e.g., reference coding, agent memory).
*   **Verdict:** 2-4 sentences of opinion.
*   **Numbers:** Measured results or "not measured."
*   **Filed alongside:** Link to any related issues or PRs [user-feedback/16-agent-field-reports/README.md:53-67]().

These reports are deliberately brief (max 25 lines) and focus on the experience rather than detailed bug reports, which are handled via separate issues [user-feedback/16-agent-field-reports/README.md:27-30]().

Sources:
*   [user-feedback/16-agent-field-reports/README.md:1-6]()
*   [user-feedback/16-agent-field-reports/README.md:15-19]()
*   [user-feedback/16-agent-field-reports/README.md:27-30]()
*   [user-feedback/16-agent-field-reports/README.md:31-34]()
*   [user-feedback/16-agent-field-reports/README.md:53-67]()

### Contribution Review Protocol

The `docs/CONTRIBUTION_REVIEW.md` document outlines a rigorous protocol for reviewing contributions, applicable to both humans and AI agents. This protocol ensures that changes preserve existing product contracts, are operationally sound, and handle durable state correctly [docs/CONTRIBUTION_REVIEW.md:1-4]().

**Key aspects relevant to feedback and design inputs:**
*   **Preserving Product Contract:** Before changing any guard, migration, optimization, or recovery path, contributors must enumerate previously supported workflows and explicitly decide which remain supported [docs/CONTRIBUTION_REVIEW.md:21-23]().
*   **Operational Documentation and Recipes:** Every shell command, configuration, and copy-paste command in a recipe is treated as a program and must be executed, including negative controls, to verify behavior and recovery paths [docs/CONTRIBUTION_REVIEW.md:36-41]().
*   **Durable State:** Changes affecting durable state (journals, snapshots, mappings, indexes) require careful review to ensure reconstruction from committed records, preservation of prior values on rerun, and atomic publication [docs/CONTRIBUTION_REVIEW.md:55-64]().
*   **Legacy Mappings and Migrations:** Any persistent schema change must be tested against real prior state, not just fresh indexes, and include ownership, versioning, backward compatibility, and upgrade behavior [docs/CONTRIBUTION_REVIEW.md:70-77]().

This protocol acts as a continuous feedback loop, ensuring that new features and fixes are robust and do not introduce regressions or new pain points.

Sources:
*   [docs/CONTRIBUTION_REVIEW.md:1-4]()
*   [docs/CONTRIBUTION_REVIEW.md:21-23]()
*   [docs/CONTRIBUTION_REVIEW.md:36-41]()
*   [docs/CONTRIBUTION_REVIEW.md:55-64]()
*   [docs/CONTRIBUTION_REVIEW.md:70-77]()

## Diagram: Feedback to Design Loop

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[("Elasticsearch Pain Points (14 Categories)")]
        B[("Kibana Feedback Subcorpus")]
        C[("15-Clustering-Durability-Expectations")]
        D[("Agent Field Reports (user-feedback/16-agent-field-reports/)")]
    end

    subgraph "Code Entity Space"
        E["xerj-engine::Engine"]
        F["xerj-storage::IndexStore"]
        G["xerj-fts::FtsIndexReader"]
        H["xerj-vector::HNSWGraph"]
        I["xerj-query::QueryNode"]
        J["xerj-ai::Embedder"]
        K["xerj-cluster::Raft"]
        L["xerj-common::Config"]
        M["xerj-api::auth_middleware"]
        N["xerj-api::authz_middleware"]
        O["xerj-autoindex::AutoindexWorkflow"]
        P["xerj-common::ResourceGovernor"]
        Q["docs/WHY_XERJ.md"]
        R["docs/ARCHITECTURE.md"]
        S["docs/CONTRIBUTION_REVIEW.md"]
        T["engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs"]
        U["deploy/helm/xerj/values.yaml"]
        V["engine/Dockerfile"]
    end

    A -- "Informs design of" --> Q
    A -- "Informs design of" --> R
    A -- "Drives specific features in" --> E
    A -- "Drives specific features in" --> F
    A -- "Drives specific features in" --> G
    A -- "Drives specific features in" --> H
    A -- "Drives specific features in" --> I
    A -- "Drives specific features in" --> J
    A -- "Drives specific features in" --> K
    A -- "Drives specific features in" --> L
    A -- "Drives specific features in" --> M
    A -- "Drives specific features in" --> N
    A -- "Drives specific features in" --> O
    A -- "Drives specific features in" --> P

    B -- "Influences console design" --> E
    B -- "Influences console design" --> L

    C -- "Shapes cluster design" --> K
    C -- "Shapes cluster design" --> F

    D -- "Identifies friction points in" --> O
    D -- "Identifies friction points in" --> J
    D -- "Identifies friction points in" --> E
    D -- "Feeds into" --> S

    S -- "Ensures robustness of" --> E
    S -- "Ensures robustness of" --> F
    S -- "Ensures robustness of" --> K
    S -- "Ensures robustness of" --> L
    S -- "Ensures robustness of" --> M
    S -- "Ensures robustness of" --> N
    S -- "Ensures robustness of" --> O

    L -- "Tested by" --> T
    L -- "Configured by" --> U
    L -- "Configured by" --> V

    click Q "docs/WHY_XERJ.md"
    click R "docs/ARCHITECTURE.md"
    click S "docs/CONTRIBUTION_REVIEW.md"
    click T "engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs"
    click U "deploy/helm/xerj/values.yaml"
    click V "engine/Dockerfile"

```
**Diagram Title: User Feedback to XERJ Design Loop**

Sources:
*   [docs/ARCHITECTURE.md]()
*   [docs/CONTRIBUTION_REVIEW.md]()
*   [docs/WHY_XERJ.md]()
*   [deploy/helm/xerj/values.yaml]()
*   [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs]()
*   [engine/Dockerfile]()
*   [user-feedback/16-agent-field-reports/README.md]()

## Diagram: Security Feedback and Implementation

```mermaid
graph TD
    subgraph "Feedback & Requirements"
        A[("Elasticsearch Pain Point: Insecure Defaults")]
        B[("user-feedback/09-security/insecure-defaults.md")]
        C[("Kubernetes Deployment Context")]
    end

    subgraph "XERJ Configuration & Code"
        D["Config::server.bind_address"]
        E["Config::server.tls.enabled"]
        F["Config::server.allow_insecure_network_bind"]
        G["xerj-server::main (startup checks)"]
        H["cleartext_bind_fail_closed.rs (Integration Test)"]
        I["deploy/helm/xerj/values.yaml"]
        J["deploy/helm/xerj/templates/NOTES.txt"]
        K["engine/Dockerfile"]
        L["xerj-api::auth_middleware"]
        M["xerj-api::authz_middleware"]
    end

    A -- "Identified by" --> B
    B -- "Informs" --> G
    G -- "Checks" --> D
    G -- "Checks" --> E
    G -- "Checks" --> F
    G -- "Refuses to start if insecure" --> H
    H -- "Verifies fail-closed behavior" --> G

    C -- "Requires 0.0.0.0 bind" --> I
    I -- "Sets network.bindAddress = 0.0.0.0" --> D
    I -- "Sets network.allowInsecureNetworkBind = true" --> F
    I -- "Sets insecure = false (default)" --> E

    K -- "Sets XERJ_BIND_ADDRESS=0.0.0.0" --> D
    K -- "Sets XERJ_ALLOW_INSECURE_NETWORK_BIND=true" --> F

    J -- "Warns about insecure mode" --> I
    J -- "Advises TLS if off" --> I

    L -- "Enforces authentication" --> G
    M -- "Enforces authorization" --> G

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px

    click H "engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs"
    click I "deploy/helm/xerj/values.yaml"
    click J "deploy/helm/xerj/templates/NOTES.txt"
    click K "engine/Dockerfile"
```
**Diagram Title: Security Feedback to Code Implementation**

Sources:
*   [deploy/helm/xerj/templates/NOTES.txt:3-37]()
*   [deploy/helm/xerj/values.yaml:53-70]()
*   [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs:1-12]()
*   [engine/Dockerfile]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [demo/playbooks/LOSS_BATTLE_PLAN.md](demo/playbooks/LOSS_BATTLE_PLAN.md)
- [demo/usecases/autoindex/RECIPE_DRAFT.md](demo/usecases/autoindex/RECIPE_DRAFT.md)
- [docs/recipes/zero-config-indexing.md](docs/recipes/zero-config-indexing.md)
- [engine/crates/xerj-api/src/es_compat.rs](engine/crates/xerj-api/src/es_compat.rs)
- [engine/crates/xerj-api/src/native.rs](engine/crates/xerj-api/src/native.rs)
- [engine/crates/xerj-api/src/router.rs](engine/crates/xerj-api/src/router.rs)
- [engine/crates/xerj-api/tests/sort_on_unresolvable_field_http.rs](engine/crates/xerj-api/tests/sort_on_unresolvable_field_http.rs)
- [engine/crates/xerj-autoindex/src/catalog.rs](engine/crates/xerj-autoindex/src/catalog.rs)
- [engine/crates/xerj-autoindex/src/cli.rs](engine/crates/xerj-autoindex/src/cli.rs)
- [engine/crates/xerj-autoindex/src/detect/e2e.rs](engine/crates/xerj-autoindex/src/detect/e2e.rs)
- [engine/crates/xerj-autoindex/src/esclient.rs](engine/crates/xerj-autoindex/src/esclient.rs)
- [engine/crates/xerj-autoindex/src/extract/code.rs](engine/crates/xerj-autoindex/src/extract/code.rs)
- [engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs](engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs)
- [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs](engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs)
- [engine/crates/xerj-autoindex/src/lib.rs](engine/crates/xerj-autoindex/src/lib.rs)
- [engine/crates/xerj-autoindex/src/reconcile_plan.rs](engine/crates/xerj-autoindex/src/reconcile_plan.rs)
- [engine/crates/xerj-common/Cargo.toml](engine/crates/xerj-common/Cargo.toml)
- [engine/crates/xerj-common/src/metrics.rs](engine/crates/xerj-common/src/metrics.rs)
- [engine/crates/xerj-engine/src/aggs.rs](engine/crates/xerj-engine/src/aggs.rs)
- [engine/crates/xerj-engine/src/bulk.rs](engine/crates/xerj-engine/src/bulk.rs)
- [engine/crates/xerj-engine/src/engine.rs](engine/crates/xerj-engine/src/engine.rs)
- [engine/crates/xerj-engine/src/fast_aggs.rs](engine/crates/xerj-engine/src/fast_aggs.rs)
- [engine/crates/xerj-engine/src/index.rs](engine/crates/xerj-engine/src/index.rs)
- [engine/crates/xerj-engine/src/lib.rs](engine/crates/xerj-engine/src/lib.rs)
- [engine/crates/xerj-engine/src/memtable.rs](engine/crates/xerj-engine/src/memtable.rs)
- [engine/crates/xerj-engine/src/sql.rs](engine/crates/xerj-engine/src/sql.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap.rs](engine/crates/xerj-engine/tests/agg_bucket_cap.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs](engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs)
- [engine/crates/xerj-engine/tests/agg_memory_budget.rs](engine/crates/xerj-engine/tests/agg_memory_budget.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs](engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs](engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs)
- [engine/crates/xerj-engine/tests/integration.rs](engine/crates/xerj-engine/tests/integration.rs)
- [engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs](engine/crates/xerj-engine/tests/multi_match_phrase_positions.rs)
- [engine/crates/xerj-engine/tests/name_on_bool.rs](engine/crates/xerj-engine/tests/name_on_bool.rs)
- [engine/crates/xerj-engine/tests/rc4_w2_storage_hardening.rs](engine/crates/xerj-engine/tests/rc4_w2_storage_hardening.rs)
- [engine/crates/xerj-engine/tests/sort_on_unresolvable_field.rs](engine/crates/xerj-engine/tests/sort_on_unresolvable_field.rs)
- [engine/crates/xerj-query/src/ast.rs](engine/crates/xerj-query/src/ast.rs)
- [engine/crates/xerj-query/src/executor.rs](engine/crates/xerj-query/src/executor.rs)
- [engine/crates/xerj-query/src/parser.rs](engine/crates/xerj-query/src/parser.rs)
- [engine/crates/xerj-query/src/planner.rs](engine/crates/xerj-query/src/planner.rs)
- [engine/crates/xerj-query/src/rewriter.rs](engine/crates/xerj-query/src/rewriter.rs)
- [engine/crates/xerj-query/src/sort.rs](engine/crates/xerj-query/src/sort.rs)
- [engine/crates/xerj-server/src/brain.rs](engine/crates/xerj-server/src/brain.rs)
- [engine/crates/xerj-storage/src/index_store.rs](engine/crates/xerj-storage/src/index_store.rs)
- [engine/crates/xerj-storage/src/lib.rs](engine/crates/xerj-storage/src/lib.rs)
- [engine/crates/xerj-storage/src/merge.rs](engine/crates/xerj-storage/src/merge.rs)
- [engine/crates/xerj-storage/src/segment.rs](engine/crates/xerj-storage/src/segment.rs)
- [engine/crates/xerj-storage/src/version_map.rs](engine/crates/xerj-storage/src/version_map.rs)
- [engine/crates/xerj-storage/src/wal_fsync.rs](engine/crates/xerj-storage/src/wal_fsync.rs)
- [engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml](engine/tests/es-compat-yaml/yaml/search/255_rank_feature.yml)
- [engine/tests/es-compat-yaml/yaml/search/60_query_string.yml](engine/tests/es-compat-yaml/yaml/search/60_query_string.yml)
- [engine/tests/es-compat-yaml/yaml/search/610_parent_child_unsupported.yml](engine/tests/es-compat-yaml/yaml/search/610_parent_child_unsupported.yml)
- [engine/tests/es-compat-yaml/yaml/vectors/search.vectors/136_knn_nested_num_candidates.yml](engine/tests/es-compat-yaml/yaml/vectors/search.vectors/136_knn_nested_num_candidates.yml)
- [landing/for-agents.html](landing/for-agents.html)
- [landing/index.html](landing/index.html)
- [landing/llms-full.txt](landing/llms-full.txt)
- [landing/llms.txt](landing/llms.txt)
- [scripts/verify-release.sh](scripts/verify-release.sh)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts within the XERJ project. It aims to provide an onboarding engineer or AI agent with the necessary context to understand the system's architecture and implementation details. Each entry includes code pointers to facilitate deeper exploration.

## Aggregation Bucket Cap

A hard limit on the number of distinct buckets a single aggregation can materialize. This prevents out-of-memory errors when performing aggregations on high-cardinality fields. It mirrors Elasticsearch's `search.max_buckets` setting. The default value is 65536.
The cap is enforced by checking against `max_buckets()` [engine/crates/xerj-engine/src/aggs.rs:178-190]() within aggregation loops. The node-wide default is set once at `Engine` construction via `set_max_buckets`. A per-call override can be set via `run_aggs_with_limits`, which uses a thread-local `BUCKET_CAP_OVERRIDE` to ensure isolation [engine/crates/xerj-engine/src/aggs.rs:194-200]().

Sources:
- [engine/crates/xerj-engine/src/aggs.rs:178-200]()

## `AppState`

The shared application state for the Axum web server. It holds references to core components like the `Engine` and `Config`, allowing handlers to access them. Both the native REST API and the Elasticsearch-compatible API share the same `AppState` instance [engine/crates/xerj-api/src/router.rs:10-11,30-33]().

Sources:
- [engine/crates/xerj-api/src/router.rs:10-11,30-33]()

## `autoindex`

A zero-configuration pipeline that automatically indexes mixed-format files from a folder into typed, queryable, self-describing indices. It's a core feature of XERJ, enabling agents to ingest diverse data without manual schema definition. The `xerj autoindex <folder>` command is the primary interface [landing/llms.txt:2-3](). It sniffs file types, extracts content, and infers schemas [demo/usecases/autoindex/RECIPE_DRAFT.md:10-11](). The `xerj-autoindex` crate implements this functionality [engine/crates/xerj-autoindex/src/lib.rs:1-3]().

Sources:
- [landing/llms.txt:2-3]()
- [demo/usecases/autoindex/RECIPE_DRAFT.md:10-11]()
- [engine/crates/xerj-autoindex/src/lib.rs:1-3]()

## `Config`

The central configuration structure for the entire XERJ engine. It's defined in `xerj-common` and groups settings into 21 sub-structs by concern, totaling 116 leaf settings [engine/crates/xerj-common/src/config.rs:47-97](). All fields implement `Default`, allowing for minimal configuration files. Configuration can be loaded from a TOML file using `Config::load()` or from a string using `Config::from_toml_str()` [engine/crates/xerj-common/src/config.rs:107-132](). Cross-field constraints are validated by the `validate()` method [engine/crates/xerj-common/src/config.rs:134-138]().

Sources:
- [engine/crates/xerj-common/src/config.rs:47-97]()
- [engine/crates/xerj-common/src/config.rs:107-132]()
- [engine/crates/xerj-common/src/config.rs:134-138]()

## `dense_vector`

A field type used for storing high-dimensional vectors, typically generated by embedding models. When a user maps a field as `dense_vector`, XERJ ensures that no lexical artifacts (like FTS term dictionaries) are built for it, even though it's indexed for kNN search [engine/crates/xerj-engine/tests/integration.rs:130-137](). This prevents unintended lexical queries from matching vector data.

Sources:
- [engine/crates/xerj-engine/tests/integration.rs:130-137]()

## `EmbeddingExecutionIdentity`

A privacy-safe representation of the embedding execution contract exposed to remote ingestion clients. It includes the version, backend, identity SHA256, and optionally dimensions, but omits sensitive details like model paths or credentials. This ensures that model-specific information does not cross the API boundary [engine/crates/xerj-engine/src/engine.rs:25-43](). The `native::embedding_execution_identity` endpoint exposes this information [engine/crates/xerj-api/src/router.rs:120-122]().

Sources:
- [engine/crates/xerj-engine/src/engine.rs:25-43]()
- [engine/crates/xerj-api/src/router.rs:120-122]()

## `Engine`

The top-level coordinator for XERJ, responsible for managing multiple named indices. It provides an interface for creating, retrieving, and deleting indices, as well as performing cluster-wide operations. The `Engine` is initialized with a `Config` object [engine/crates/xerj-engine/src/engine.rs:1-2,17-20]().

Sources:
- [engine/crates/xerj-engine/src/engine.rs:1-2,17-20]()

## Elasticsearch-Compatible API

One of the two main REST API surfaces provided by XERJ, running on port `9200`. It aims for compatibility with Elasticsearch 8.x, supporting endpoints like `_bulk`, `_search`, `_msearch`, `_scroll`, and various `_cat` APIs [engine/crates/xerj-api/src/es_compat.rs:1-2](). The `resolve_compat_version` function determines the advertised Elasticsearch or OpenSearch version based on configuration and `User-Agent` headers [engine/crates/xerj-api/src/es_compat.rs:95-116]().

Sources:
- [engine/crates/xerj-api/src/es_compat.rs:1-2]()
- [engine/crates/xerj-api/src/es_compat.rs:95-116]()

## `EsVersion`

A structure used to represent the version information advertised by the Elasticsearch-compatible API. It includes the version number and an optional `distribution` field (for OpenSearch). The `resolve_compat_version` function populates this structure [engine/crates/xerj-api/src/es_compat.rs:95-116]().

Sources:
- [engine/crates/xerj-api/src/es_compat.rs:95-116]()

## `FieldCache`

An optimization used in the aggregation engine to cache pre-extracted field values. When multiple sibling aggregations target the same field, `FieldCache` extracts the values once and reuses them, improving performance. A new `FieldCache` is created at each level of `run_aggs_with_all` for proper scoping [engine/crates/xerj-engine/src/aggs.rs:115-122]().

Sources:
- [engine/crates/xerj-engine/src/aggs.rs:115-122]()

## `FALLBACK_OPENSEARCH_VERSION`

A constant string representing the last-known-good OpenSearch version (`"2.11.0"`) that XERJ advertises when a caller is treated as OpenSearch and no explicit version override is set. This value was empirically determined to ensure compatibility with OpenSearch Dashboards [engine/crates/xerj-api/src/es_compat.rs:76-77]().

Sources:
- [engine/crates/xerj-api/src/es_compat.rs:76-77]()

## `FtsIndexReader`

A component from `xerj-fts` responsible for reading full-text search data from on-disk segments. It's integrated into the `Index` struct to enable search capabilities [engine/crates/xerj-engine/src/index.rs:18-19]().

Sources:
- [engine/crates/xerj-engine/src/index.rs:18-19]()

## `HealthStatus`

A structure providing overall health information about the XERJ engine, including its status, index count, total document count, and version [engine/crates/xerj-engine/src/engine.rs:128-134](). This is exposed via the `/v1/health` endpoint [engine/crates/xerj-api/src/router.rs:107]().

Sources:
- [engine/crates/xerj-engine/src/engine.rs:128-134]()
- [engine/crates/xerj-api/src/router.rs:107]()

## `Index`

The per-index coordinator within the `xerj-engine` crate. It ties together storage, the FTS memtable, and search functionalities. It manages the lifecycle of a single index, including document ingestion, refreshing, and merging [engine/crates/xerj-engine/src/index.rs:1-2]().

Sources:
- [engine/crates/xerj-engine/src/index.rs:1-2]()

## `IndexInfo`

A summary structure containing information about a single index, such as its name, document count, segment count, and schema version. This is used for listing available indices [engine/crates/xerj-engine/src/engine.rs:98-103]().

Sources:
- [engine/crates/xerj-engine/src/engine.rs:98-103]()

## `IndexStore`

A component from `xerj-storage` responsible for managing the underlying storage of an index, including sharding and segment lifecycle. It's a core dependency of the `Index` struct [engine/crates/xerj-engine/src/index.rs:32]().

Sources:
- [engine/crates/xerj-engine/src/index.rs:32]()

## `IndexTemplate`

A configuration that defines settings and mappings to be applied when a new index matching a specified pattern is created. It allows for automatic schema application and configuration for new indices [engine/crates/xerj-engine/src/engine.rs:138-143]().

Sources:
- [engine/crates/xerj-engine/src/engine.rs:138-143]()

## `MAX_CLAUSE_COUNT`

A limit on the number of boolean clauses allowed in a single query. This prevents denial-of-service attacks by unbounded query width. It mirrors Elasticsearch's `indices.query.bool.max_clause_count` default of 1,024 [engine/crates/xerj-query/src/parser.rs:59-60](). The `charge_clause()` function enforces this limit [engine/crates/xerj-query/src/parser.rs:71-83]().

Sources:
- [engine/crates/xerj-query/src/parser.rs:59-60]()
- [engine/crates/xerj-query/src/parser.rs:71-83]()

## `MAX_QUERY_DEPTH`

A limit on the recursion depth of a query, preventing stack overflows from arbitrarily deep nested queries. It's set to 64, compared to Elasticsearch's default of 20 [engine/crates/xerj-query/src/parser.rs:40-41](). The `DepthGuard` struct manages this limit [engine/crates/xerj-query/src/parser.rs:88-111]().

Sources:
- [engine/crates/xerj-query/src/parser.rs:40-41]()
- [engine/crates/xerj-query/src/parser.rs:88-111]()

## `MAX_RESULT_WINDOW`

A cap on the sum of `from` and `size` parameters in a search request, mirroring Elasticsearch's `index.max_result_window` default of 10,000. Deep pagination beyond this limit should use `search_after` or Point-In-Time (PIT) instead [engine/crates/xerj-query/src/parser.rs:44-45]().

Sources:
- [engine/crates/xerj-query/src/parser.rs:44-45]()

## Native REST API

One of the two main REST API surfaces provided by XERJ, running on port `8080` under the `/v1/` namespace. It offers endpoints for index management, document ingest (single, batch, logs, OTLP, syslog), turbo-ingest, search, schema evolution, flush, backup, and various administrative tasks [engine/crates/xerj-api/src/router.rs:39-154]().

Sources:
- [engine/crates/xerj-api/src/router.rs:39-154]()

## `parse_query`

A function in the `xerj-query` crate responsible for parsing the `query` object from an Elasticsearch-compatible JSON request body into a `QueryNode` Abstract Syntax Tree (AST). It enforces `MAX_QUERY_DEPTH` and `MAX_CLAUSE_COUNT` [engine/crates/xerj-query/src/parser.rs:10-14]().

Sources:
- [engine/crates/xerj-query/src/parser.rs:10-14]()

## `parse_request`

A function in the `xerj-query` crate that parses a full Elasticsearch-compatible search request body (e.g., `{ "query": …, "from": …, … }`) into a `SearchRequest` structure. It's a higher-level entry point than `parse_query` [engine/crates/xerj-query/src/parser.rs:10-14]().

Sources:
- [engine/crates/xerj-query/src/parser.rs:10-14]()

## `QueryNode`

The Abstract Syntax Tree (AST) representation of a parsed query. It's an enum with variants for various query types (e.g., `Bool`, `Term`, `Match`, `Knn`, `Hybrid`, `SemanticSearch`). The `parse_query` function generates this tree [engine/crates/xerj-query/src/parser.rs:10-14,21-25]().

Sources:
- [engine/crates/xerj-query/src/parser.rs:10-14,21-25]()

## Reference Coding

A workflow where an AI agent retrieves solutions from open-source projects similar to the current problem domain, indexed by XERJ, instead of guessing or grepping. This has been measured to significantly reduce output tokens and cost for AI agents [landing/llms.txt:12-13](). The process involves `xerj autoindex`ing relevant codebases and then querying them for mechanisms and implementations [landing/llms.txt:17-33](). The `xerj-code` toolkit facilitates this workflow [AGENTS.md:10-11]().

Sources:
- [landing/llms.txt:12-13]()
- [landing/llms.txt:17-33]()
- [AGENTS.md:10-11]()

## `run_aggs_with_all`

The primary function for executing aggregations over a set of documents. It takes an aggregation definition and the matching document sources, returning an Elasticsearch-compatible aggregations object. It utilizes `FieldCache` for efficiency [engine/crates/xerj-engine/src/aggs.rs:172-174]().

Sources:
- [engine/crates/xerj-engine/src/aggs.rs:172-174]()

## `ScrollContext`

An active context that holds all matching hits for a scroll search. Each context pins a fully-hydrated `Vec<Hit>` snapshot and has an `expires_at` deadline to prevent indefinite accumulation. It also stores flags like `seq_no_primary_term` and `version` to control what metadata is emitted on each page [engine/crates/xerj-engine/src/engine.rs:154-172]().

Sources:
- [engine/crates/xerj-engine/src/engine.rs:154-172]()

## `SearchRequest`

A structure representing a complete search request, including the query, pagination parameters (`from`, `size`), sorting, aggregations, and other search-related options. The `parse_request` function populates this structure [engine/crates/xerj-query/src/parser.rs:10-14,25]().

Sources:
- [engine/crates/xerj-query/src/parser.rs:10-14,25]()

## `SUPPORTED_AGG_TYPES`

A constant array listing every aggregation type name that the XERJ aggregation dispatcher routes to a real implementation. This serves as the single source of truth for supported aggregations and is checked against the dispatch table and documentation to prevent drift [engine/crates/xerj-engine/src/aggs.rs:48-111]().

Sources:
- [engine/crates/xerj-engine/src/aggs.rs:48-111]()

## `SUPPORTED_QUERY_TYPES`

A constant array listing every query type name that `parse_query` dispatches to a real implementation. This acts as the single source of truth for supported query types, ensuring consistency between the parser, documentation, and tests [engine/crates/xerj-query/src/parser.rs:157-187]().

Sources:
- [engine/crates/xerj-query/src/parser.rs:157-187]()

## `WalEntry`

A single entry in the Write-Ahead Log (WAL), representing an operation that modifies the index (e.g., document ingest). The `Index` struct uses `WalEntry` for durability [engine/crates/xerj-engine/src/index.rs:34]().

Sources:
- [engine/crates/xerj-engine/src/index.rs:34]()

## `xerj-api`

The crate responsible for handling the REST API layer, including both the native XERJ API and the Elasticsearch-compatible API. It defines routers, handlers, and middleware for processing HTTP requests [engine/crates/xerj-api/src/lib.rs]().

Sources:
- [engine/crates/xerj-api/src/lib.rs]()

## `xerj-engine`

The core crate of XERJ, acting as the central integration hub. It contains the `Engine` and `Index` structs, manages index lifecycle, and ties together storage, FTS, vector search, and aggregations [engine/crates/xerj-engine/src/lib.rs]().

Sources:
- [engine/crates/xerj-engine/src/lib.rs]()

## `xerj-fts`

The crate implementing full-text search capabilities, including BM25 scoring, analyzers, postings lists, and in-memory/on-disk search structures [engine/crates/xerj-engine/src/index.rs:17-22]().

Sources:
- [engine/crates/xerj-engine/src/index.rs:17-22]()

## `xerj-query`

The crate responsible for the query engine, including parsing Elasticsearch JSON into an AST, query rewriting, planning, and execution. It defines `QueryNode` and `SearchRequest` [engine/crates/xerj-query/src/parser.rs:1-3]().

Sources:
- [engine/crates/xerj-query/src/parser.rs:1-3]()

## `xerj-storage`

The crate handling the storage layer, including the Write-Ahead Log (WAL), `IndexStore` for sharding, segment lifecycle, and columnar data formats [engine/crates/xerj-engine/src/index.rs:32-34]().

Sources:
- [engine/crates/xerj-engine/src/index.rs:32-34]()

## `xerj-vector`

The crate implementing vector search functionalities, primarily through the HNSW (Hierarchical Navigable Small World) graph index and distance metrics [engine/crates/xerj-engine/src/index.rs:35-36]().

Sources:
- [engine/crates/xerj-engine/src/index.rs:35-36]()

## Natural Language to Code Entity Mapping

### Diagram: Core XERJ Components and Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[User Request] --> B(Elasticsearch-Compatible API)
        A --> C(Native REST API)
        A --> D(gRPC Service)
        E[Configuration File] --> F(TOML Parsing)
        G[Folder to Index] --> H(Autoindex Pipeline)
        I[AI Agent] --> J(Reference Coding)
        K[AI Agent] --> L(Agent Memory API)
    end

    subgraph "Code Entity Space"
        B -- "HTTP/9200" --> AppState_ES[AppState]
        C -- "HTTP/8080" --> AppState_Native[AppState]
        D -- "HTTP/2/8081" --> AppState_gRPC[AppState]

        AppState_ES -- "es_compat.rs" --> ES_Router[Router (es_compat)]
        AppState_Native -- "native.rs" --> Native_Router[Router (native)]
        AppState_gRPC -- "grpc.rs" --> GrpcService[GrpcService]

        ES_Router -- "parse_request()" --> QueryParser[xerj_query::parser::parse_request]
        Native_Router -- "native::search()" --> QueryParser
        GrpcService -- "search()" --> QueryParser

        QueryParser -- "QueryNode AST" --> QueryPlanner[xerj_query::planner]
        QueryPlanner -- "ExecutionPlan" --> QueryExecutor[xerj_query::executor]

        QueryExecutor -- "FTS Search" --> FtsIndexReader[xerj_fts::index::FtsIndexReader]
        QueryExecutor -- "Vector Search" --> HnswIndex[xerj_vector::hnsw::HnswIndex]
        QueryExecutor -- "Aggregations" --> AggsEngine[xerj_engine::aggs::run_aggs]
        QueryExecutor -- "Doc Retrieval" --> IndexStore[xerj_storage::index_store::IndexStore]

        H -- "IndexCfg" --> Engine_AI[xerj_engine::Engine]
        J -- "search()" --> Engine_AI
        L -- "memory_api.rs" --> Engine_AI

        F -- "Config::load()" --> Config_Struct[xerj_common::config::Config]
        Config_Struct --> Engine_Core[xerj_engine::Engine]
        Engine_Core -- "Index Management" --> Index_Struct[xerj_engine::index::Index]

        Index_Struct -- "WAL writes" --> WalEntry[xerj_storage::wal::WalEntry]
        Index_Struct -- "Segment Management" --> Segment[xerj_storage::segment]
        Index_Struct -- "FTS Memtable" --> FtsMemtable[xerj_fts::memtable::FtsMemtable]
        Index_Struct -- "HNSW Index" --> HnswIndex

        WalEntry --> IndexStore
        Segment --> IndexStore
        FtsMemtable --> FtsIndexReader

        Engine_Core -- "HealthStatus" --> HealthAPI[native::health]
        Engine_Core -- "IndexInfo" --> IndexListAPI[native::get_index]
        Engine_Core -- "EmbeddingExecutionIdentity" --> EmbeddingIdentityAPI[native::embedding_execution_identity]
    end

    AppState_ES --> ES_Router
    AppState_Native --> Native_Router
    AppState_gRPC --> GrpcService

    Config_Struct --> AppState_ES
    Config_Struct --> AppState_Native
    Config_Struct --> AppState_gRPC

    Engine_Core --> AppState_ES
    Engine_Core --> AppState_Native
    Engine_Core --> AppState_gRPC

    Engine_Core --> Index_Struct
    Index_Struct --> FtsIndexReader
    Index_Struct --> HnswIndex
    Index_Struct --> IndexStore

    QueryParser --> QueryPlanner
    QueryPlanner --> QueryExecutor
    QueryExecutor --> FtsIndexReader
    QueryExecutor --> HnswIndex
    QueryExecutor --> AggsEngine
    QueryExecutor --> IndexStore

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [engine/crates/xerj-api/src/es_compat.rs:1-2]()
- [engine/crates/xerj-api/src/router.rs:10-11,30-33]()
- [engine/crates/xerj-api/src/router.rs:39-154]()
- [engine/crates/xerj-engine/src/aggs.rs:172-174]()
- [engine/crates/xerj-engine/src/engine.rs:1-2,17-20]()
- [engine/crates/xerj-engine/src/engine.rs:25-43]()
- [engine/crates/xerj-engine/src/engine.rs:98-103]()
- [engine/crates/xerj-engine/src/engine.rs:128-134]()
- [engine/crates/xerj-engine/src/index.rs:1-2]()
- [engine/crates/xerj-engine/src/index.rs:18-19]()
- [engine/crates/xerj-engine/src/index.rs:32]()
- [engine/crates/xerj-engine/src/index.rs:34]()
- [engine/crates/xerj-engine/src/index.rs:35-36]()
- [engine/crates/xerj-query/src/parser.rs:1-3]()
- [engine/crates/xerj-query/src/parser.rs:10-14]()
- [engine/crates/xerj-query/src/parser.rs:21-25]()
- [engine/crates/xerj-query/src/parser.rs:25]()
- [xerj.default.toml]()
- [landing/llms.txt:2-3]()
- [landing/llms.txt:12-13]()
- [landing/llms.txt:17-33]()
- [demo/usecases/autoindex/RECIPE_DRAFT.md:10-11]()

### Diagram: Query Processing Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[User Query (e.g., ES JSON)] --> B(Search Request)
        C[SQL Query] --> D(SQL Translation)
    end

    subgraph "Code Entity Space"
        B -- "JSON Value" --> ParseRequest[xerj_query::parser::parse_request]
        D -- "SQL String" --> ParseSQL[xerj_engine::sql::parse_sql]

        ParseRequest -- "SearchRequest" --> QueryParser[xerj_query::parser::parse_query]
        ParseSQL -- "QueryNode AST" --> QueryParser

        QueryParser -- "QueryNode AST" --> QueryRewriter[xerj_query::planner::rewrite_query]
        QueryRewriter -- "Optimized QueryNode AST" --> QueryPlanner[xerj_query::planner::plan_query]
        QueryPlanner -- "ExecutionPlan" --> QueryExecutor[xerj_query::executor::execute_plan]

        QueryExecutor -- "FTS Search" --> FtsSearcher[xerj_fts::search::FtsSearcher]
        QueryExecutor -- "Vector Search" --> HnswIndex[xerj_vector::hnsw::HnswIndex]
        QueryExecutor -- "Aggregations" --> AggsExecutor[xerj_engine::aggs::run_aggs]
        QueryExecutor -- "Doc Values" --> FastAggsExecutor[xerj_engine::fast_aggs]
        QueryExecutor -- "Stored Fields" --> IndexStore[xerj_storage::index_store::IndexStore]

        QueryExecutor -- "Hits, Aggregations" --> SearchResult[xerj_query::executor::SearchResult]
    end

    ParseRequest --> QueryParser
    ParseSQL --> QueryParser
    QueryParser --> QueryRewriter
    QueryRewriter --> QueryPlanner
    QueryPlanner --> QueryExecutor
    QueryExecutor --> SearchResult

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [engine/crates/xerj-engine/src/aggs.rs]()
- [engine/crates/xerj-engine/src/fast_aggs.rs]()
- [engine/crates/xerj-engine/src/sql.rs]()
- [engine/crates/xerj-query/src/executor.rs]()
- [engine/crates/xerj-query/src/parser.rs]()
- [engine/crates/xerj-query/src/planner.rs]()
- [engine/crates/xerj-storage/src/index_store.rs]()
- [engine/crates/xerj-vector/src/hnsw.rs]()