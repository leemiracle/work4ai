<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · extra page Edge Developer Tools · fetched 2026-11-19 -->

# Edge Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/edge/tools/edge_tool/README.md](lib/edge/tools/edge_tool/README.md)
- [lib/edge/tools/edge_tool/src/args.rs](lib/edge/tools/edge_tool/src/args.rs)
- [lib/edge/tools/edge_tool/src/beir.rs](lib/edge/tools/edge_tool/src/beir.rs)
- [lib/edge/tools/edge_tool/src/create.rs](lib/edge/tools/edge_tool/src/create.rs)
- [lib/edge/tools/edge_tool/src/main.rs](lib/edge/tools/edge_tool/src/main.rs)
- [lib/edge/tools/edge_tool/src/points.rs](lib/edge/tools/edge_tool/src/points.rs)
- [lib/edge/tools/edge_tool/src/upsert.rs](lib/edge/tools/edge_tool/src/upsert.rs)
- [lib/edge/tools/shard_query/SKILL.md](lib/edge/tools/shard_query/SKILL.md)
- [lib/edge/tools/shard_query/src/cli.rs](lib/edge/tools/shard_query/src/cli.rs)
- [lib/edge/tools/shard_query/src/main.rs](lib/edge/tools/shard_query/src/main.rs)
- [lib/edge/tools/shard_query/src/parse.rs](lib/edge/tools/shard_query/src/parse.rs)
- [lib/edge/tools/shard_query/src/request.rs](lib/edge/tools/shard_query/src/request.rs)

</details>



## Purpose and Scope

This document details the developer utilities provided for the Qdrant Edge library (`qdrant-edge`): `edge-tool` and `edge-shard-query`. These command-line utilities allow developers to create, seed, optimize, benchmark (via BEIR), upload, and execute queries against edge shards directly, bypassing the need for a running server instance. 

`edge-tool` interacts with `edge::EdgeShard` to perform write, optimize, and mutation operations [lib/edge/tools/edge_tool/README.md:6-10](). Conversely, `edge-shard-query` interacts with `edge::ReadOnlyEdgeShard` to execute read-only queries against local mirrors of object storage (AWS S3, GCS) or live peers via gRPC [lib/edge/tools/shard_query/src/main.rs:1-27]().

```mermaid
graph TD
    subgraph "Code Entity Space: edge-tool"
        A["main::main()"] --> B["create::run()"]
        A --> C["upsert::run()"]
        A --> D["beir::run()"]
        A --> E["optimize::run()"]
        A --> F["upload::run()"]
        B --> G["EdgeShard::new()"]
        C --> H["EdgeShard::update()"]
        D --> H
        E --> I["EdgeShard::optimize()"]
    end

    subgraph "Code Entity Space: edge-shard-query"
        J["main::run()"] --> K["ReadOnlyEdgeShard"]
        J --> L["PreparedRequest::build()"]
        L --> M["parse::parse_filter_arg()"]
        L --> N["parse::parse_vector()"]
        L --> O["parse::parse_sparse_vector()"]
    end

    Sources: lib/edge/tools/edge_tool/src/main.rs:27-50, lib/edge/tools/shard_query/src/main.rs:131-160
```

---

## The `edge-tool` Binary: Shard Creation, Seeding, and Optimization

`edge-tool` is designed for building, seeding, and maintaining self-contained edge shards locally [lib/edge/tools/edge_tool/README.md:3-10](). It initializes feature flags such as `serverless_compatible` [lib/edge/tools/edge_tool/src/main.rs:36-39]() before executing subcommands like `create`, `upsert`, `load-beir`, `optimize`, and `upload` [lib/edge/tools/edge_tool/src/main.rs:43-49]().

### Shard Creation (`create`)

The `create` subcommand builds a minimal collection structure on disk [lib/edge/tools/edge_tool/README.md:21-46]() using `EdgeConfigBuilder` [lib/edge/tools/edge_tool/src/create.rs:29-56](). 

- **Vector Specifications**: Supports dense vectors (with custom names and dimensions) and sparse vectors [lib/edge/tools/edge_tool/README.md:27-35](). Dense vector specifications are parsed via `parse_dense_specs` [lib/edge/tools/edge_tool/src/create.rs:103-132](), and sparse vectors via `parse_sparse_specs` [lib/edge/tools/edge_tool/src/create.rs:143-154]().
- **Quantization & Indexing**: Applies quantization presets (`scalar`, `binary`, `product-*`, `turbo*`) [lib/edge/tools/edge_tool/README.md:36-38]() and configures index thresholds (`indexing_threshold_kb`) [lib/edge/tools/edge_tool/src/create.rs:51-56]().
- **Payload Indexing**: Adds payload field indexes (keyword, integer, float, text, bm25, geo) via `EdgeShard::update` operations [lib/edge/tools/edge_tool/src/create.rs:78-91]().

### Point Seeding (`upsert`)

The `upsert` subcommand generates and writes random points conforming to the shard's live schema [lib/edge/tools/edge_tool/README.md:48-69](). 

- **Schema Inspection**: `Schema::of_shard` reads `shard.info()` and `shard.config()` to determine required dense/sparse vectors and payload structures [lib/edge/tools/edge_tool/src/points.rs:48-64]().
- **Batch Processing**: Points are generated in configurable batches (`--batch-size`, default `1000`) to maintain bounded memory consumption [lib/edge/tools/edge_tool/src/upsert.rs:32-52](). Each batch is encapsulated in an `UpdateOperation::PointOperation` and written to the shard via `EdgeShard::update` [lib/edge/tools/edge_tool/src/upsert.rs:67-74]().

### BEIR Corpus Loading (`load-beir`)

The `load-beir` subcommand ingests a BEIR `corpus.jsonl` file into an edge collection for BM25 text retrieval benchmarking [lib/edge/tools/edge_tool/README.md:70-85]().

- **Mapping**: Each JSON line contains `_id`, `title`, and `text` [lib/edge/tools/edge_tool/src/beir.rs:116-124](). Titles and texts are concatenated into the target payload field (`--field`, defaulting to `text`), while the BEIR identifier is mapped to the `doc_id` payload field [lib/edge/tools/edge_tool/src/beir.rs:125-138]().
- **Validation**: Checks if the target field possesses a scoring text index (e.g., `bm25`), emitting a warning if absent [lib/edge/tools/edge_tool/src/beir.rs:35-46]().

### Optimization and Upload (`optimize` & `upload`)

- **`optimize`**: Invokes `EdgeShard::optimize()`, executing merge, indexing, and vacuum cycles until no further optimization plan remains [lib/edge/tools/edge_tool/README.md:88-94]().
- **`upload`**: Recursively streams segment files to AWS S3 or Google Cloud Storage using multipart upload APIs while omitting the WAL directory [lib/edge/tools/edge_tool/README.md:96-129]().

```mermaid
graph TD
    subgraph "Code Entity Space: edge-tool Pipeline"
        CLI["Cli::parse()"] --> Create["create::run()"]
        CLI --> Upsert["upsert::run()"]
        CLI --> Beir["beir::run()"]
        CLI --> Opt["optimize::run()"]
        CLI --> Upload["upload::run()"]
        
        Create --> ESNew["EdgeShard::new()"]
        Upsert --> Schema["Schema::of_shard()"]
        Upsert --> RandPt["random_point()"]
        Upsert --> ESUp["EdgeShard::update()"]
        Beir --> DocPt["document_point()"]
        Beir --> ESUp
        Opt --> ESOpt["EdgeShard::optimize()"]
    end

    Sources: lib/edge/tools/edge_tool/src/main.rs:41-50, lib/edge/tools/edge_tool/src/create.rs:60-91, lib/edge/tools/edge_tool/src/upsert.rs:13-74, lib/edge/tools/edge_tool/src/beir.rs:23-96
```

---

## The `edge-shard-query` Binary: Querying and Inspection

`edge-shard-query` opens a `ReadOnlyEdgeShard` directly over object storage or a running Qdrant peer's `StorageRead` gRPC service to perform read operations [lib/edge/tools/shard_query/src/main.rs:1-27]().

### Storage Backends and Caching

The tool supports three backend types selected via `--backend` [lib/edge/tools/shard_query/SKILL.md:24-31]():
1. **`aws`**: AWS S3 or S3-compatible stores (MinIO, RustFS, LocalStack) [lib/edge/tools/shard_query/SKILL.md:28]()
2. **`gcs`**: Google Cloud Storage [lib/edge/tools/shard_query/SKILL.md:29]()
3. **`uio-grpc`**: Qdrant peer `StorageRead` gRPC service [lib/edge/tools/shard_query/SKILL.md:30]()

Object storage access is wrapped in a `DiskCache` (`io_bridge_object_store`), ensuring remote blocks are fetched once and served from a local mirror directory [lib/edge/tools/shard_query/src/main.rs:23-25, 137-139](). Segments are discovered via the leader's segment manifest [lib/edge/tools/shard_query/src/main.rs:25-27]().

### Query Parsing Helpers

Input arguments, filters, and vectors are parsed using modules in `src/parse.rs`:
- **`read_data_arg`**: Reads raw inline data, files (`@path`), or standard input (`@-`) [lib/edge/tools/shard_query/src/parse.rs:11-26]().
- **`parse_filter_arg`**: Parses JSON filter expressions conforming to Qdrant's filter DSL [lib/edge/tools/shard_query/src/parse.rs:30-34]().
- **`parse_vector`**: Parses dense query vectors from JSON arrays or comma-separated strings [lib/edge/tools/shard_query/src/parse.rs:73-90]().
- **`parse_sparse_vector`**: Parses and validates sparse vectors (`index:value` pairs or JSON objects), automatically sorting indices and checking uniqueness [lib/edge/tools/shard_query/src/parse.rs:96-130]().

### Prepared Read Requests

Subcommands construct a `PreparedRequest` enum which executes repeatedly during live-reload iterations [lib/edge/tools/shard_query/src/request.rs:39-47](). Supported request types include:
- **`Scroll`**: Paginates over points with optional filtering, sorting (`order_by`), and payload/vector retrieval [lib/edge/tools/shard_query/src/request.rs:52-80]().
- **`Search` & `SearchSparse`**: Executes dense or sparse nearest-neighbor searches against named vectors with configurable HNSW parameters (`hnsw_ef`, `exact`) [lib/edge/tools/shard_query/src/request.rs:81-159]().
- **`Text`**: Performs BM25 scoring queries over payload text indexes [lib/edge/tools/shard_query/src/main.rs:12-13]().
- **`Count` & `Facet`**: Computes point counts or unique value aggregations [lib/edge/tools/shard_query/src/main.rs:14-15]().

### Live-Reload Mode

Using `--live-reload <SECONDS>` or `--live-reload-key`, the tool maintains execution after the initial query [lib/edge/tools/shard_query/src/main.rs:91-99](). It repeatedly triggers `ReadOnlyEdgeShard::live_reload`, re-runs the request, and computes diff outputs (`+`, `-`, `~`) against previous results to observe active writes from a leader instance [lib/edge/tools/shard_query/src/main.rs:92-96]().

```mermaid
graph TD
    subgraph "Code Entity Space: shard_query Execution Flow"
        CLIInput["Cli::parse()"] --> RemoteConfig["backend::build_*_config()"]
        RemoteConfig --> CachedFS["build_cached_fs()"]
        CachedFS --> DiskCache["DiskCache"]
        DiskCache --> ROShard["ReadOnlyEdgeShard"]
        
        PrepReq["PreparedRequest::build()"] --> ParseFilter["parse::parse_filter_arg()"]
        PrepReq --> ParseVec["parse::parse_vector()"]
        PrepReq --> ParseSparse["parse::parse_sparse_vector()"]
        
        ROShard --> Exec["Execute Request (Scroll/Search/Text)"]
        Reload["ReloadTrigger::wait()"] --> ROShard
    end

    Sources: lib/edge/tools/shard_query/src/main.rs:121-160, lib/edge/tools/shard_query/src/parse.rs:12-130, lib/edge/tools/shard_query/src/cli.rs:62-88
```

---

## Summary of CLI Commands

| Tool | Subcommand | Target Structure | Primary Function |
| :--- | :--- | :--- | :--- |
| `edge-tool` | `create` | `EdgeShard` | Initialize collection config, vector parameters, and payload indexes [lib/edge/tools/edge_tool/README.md:21-46]() |
| `edge-tool` | `upsert` | `EdgeShard` | Generate and write random points matching schema [lib/edge/tools/edge_tool/README.md:48-69]() |
| `edge-tool` | `load-beir`| `EdgeShard` | Ingest BEIR corpus jsonl files for BM25 testing [lib/edge/tools/edge_tool/README.md:70-85]() |
| `edge-tool` | `optimize` | `EdgeShard` | Execute compaction, indexing, and vacuum sweeps [lib/edge/tools/edge_tool/README.md:88-94]() |
| `edge-tool` | `upload`   | Object Store | Recursively upload segment files via multipart API [lib/edge/tools/edge_tool/README.md:96-129]() |
| `edge-shard-query` | `scroll` | `ReadOnlyEdgeShard` | Paginate and inspect point data and payloads [lib/edge/tools/shard_query/SKILL.md:74-80]() |
| `edge-shard-query` | `search` | `ReadOnlyEdgeShard` | Run dense vector nearest-neighbor queries [lib/edge/tools/shard_query/SKILL.md:81-89]() |
| `edge-shard-query` | `search-sparse` | `ReadOnlyEdgeShard` | Run sparse vector nearest-neighbor queries [lib/edge/tools/shard_query/SKILL.md:90-95]() |
| `edge-shard-query` | `text` | `ReadOnlyEdgeShard` | Execute BM25 text ranking queries [lib/edge/tools/shard_query/SKILL.md:96-100]() |

Sources: [lib/edge/tools/edge_tool/README.md:21-129](), [lib/edge/tools/shard_query/SKILL.md:74-100]()

---

