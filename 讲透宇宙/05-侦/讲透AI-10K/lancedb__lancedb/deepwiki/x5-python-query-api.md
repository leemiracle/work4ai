<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · extra page Python Query API · fetched 2026-11-19 -->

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

