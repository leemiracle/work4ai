<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 13 Glossary · fetched 2026-11-19 -->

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