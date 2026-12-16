<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · page 6 Query and Search System · fetched 2026-11-19 -->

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

