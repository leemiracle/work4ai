<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/tantivy · page 6 Search and Result Collection · fetched 2026-11-19 -->

# Search and Result Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/mod.rs](src/core/mod.rs)
- [src/core/searcher.rs](src/core/searcher.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of how searches are executed in tantivy and how results are collected and aggregated. It introduces the core abstractions (`Searcher`, `Collector`, and parallel execution model) and explains the overall flow from query submission to final results.

**Related Pages:**
- [Searcher and IndexReader](#6.1): Details on `Searcher` lifecycle, `SearcherGeneration` versioning, and `IndexReader` reload mechanism
- [Collector Framework](#6.2): Implementation details of `Collector` and `SegmentCollector` traits, including `TopDocs`, `Count`, and `FacetCollector`
- [Aggregation System](#6.3): Bucket and metric aggregations with intermediate result merging
- [Query System](#5): Query parsing, `Query`/`Weight`/`Scorer` architecture, and BM25 scoring
- [Query Execution Pipeline](#5.2): How queries are transformed into segment-level scorers

## Overview

Search in tantivy follows a multi-stage pipeline that separates query execution from result collection:

```mermaid
graph LR
    App["Application"]
    IR["IndexReader"]
    S["Searcher<br/>(snapshot)"]
    Q["Query"]
    W["Weight"]
    E["Executor<br/>(thread pool)"]
    C["Collector"]
    
    App -->|"acquires"| IR
    IR -->|"returns"| S
    App -->|"search(query, collector)"| S
    S -->|"creates"| W
    Q -->|"weight()"| W
    S -->|"parallel map"| E
    E -->|"per segment"| Seg1["SegmentReader 0"]
    E -->|"per segment"| Seg2["SegmentReader 1"]
    E -->|"per segment"| SegN["SegmentReader N"]
    C -->|"collect_segment()"| Seg1
    C -->|"collect_segment()"| Seg2
    C -->|"collect_segment()"| SegN
    Seg1 -->|"SegmentFruit"| M["merge_fruits()"]
    Seg2 -->|"SegmentFruit"| M
    SegN -->|"SegmentFruit"| M
    M -->|"Fruit"| App
```

**Key Stages:**

1. **Snapshot Acquisition**: `IndexReader` produces a `Searcher` containing an immutable snapshot of segment readers (see [Searcher and IndexReader](#6.1))
2. **Query Preparation**: `Query::weight()` creates a `Weight` with optional BM25 statistics (see [Query Execution Pipeline](#5.2))
3. **Parallel Execution**: `Executor` distributes work across segments, with each segment processed independently
4. **Per-Segment Collection**: `Collector::collect_segment()` creates a `SegmentCollector` that gathers results from one segment
5. **Result Merging**: `Collector::merge_fruits()` combines per-segment results into final output (see [Collector Framework](#6.2))

This architecture enables **concurrent search and indexing**: searches use immutable segment snapshots while `IndexWriter` continues to modify the index independently.

**Sources:** [src/core/searcher.rs:166-237]()

## Searcher as an Index Snapshot

### Internal Structure

The `Searcher` is an immutable snapshot of the index at a specific point in time:

```mermaid
graph TB
    S["Searcher<br/>Arc&lt;SearcherInner&gt;"]
    SI["SearcherInner"]
    
    Schema["schema: Schema"]
    Index["index: Index"]
    SegReaders["segment_readers:<br/>Vec&lt;SegmentReader&gt;"]
    StoreReaders["store_readers:<br/>Vec&lt;StoreReader&gt;"]
    Gen["generation:<br/>TrackedObject&lt;SearcherGeneration&gt;"]
    
    S -->|"wraps"| SI
    SI --> Schema
    SI --> Index
    SI --> SegReaders
    SI --> StoreReaders
    SI --> Gen
    
    SegReaders --> SR0["SegmentReader[0]"]
    SegReaders --> SR1["SegmentReader[1]"]
    SegReaders --> SRN["SegmentReader[N]"]
    
    StoreReaders --> StR0["StoreReader[0]"]
    StoreReaders --> StR1["StoreReader[1]"]
    StoreReaders --> StRN["StoreReader[N]"]
    
    SR0 -.paired with.-> StR0
    SR1 -.paired with.-> StR1
    SRN -.paired with.-> StRN
```

| Component | Purpose |
|-----------|---------|
| `Searcher` | Lightweight `Arc` wrapper enabling cheap cloning |
| `SearcherInner` | Actual snapshot data shared across clones |
| `segment_readers` | Access to inverted indexes and fast fields for query execution |
| `store_readers` | Block-cached access to compressed document store |
| `generation` | Version identifier for cache management (see [Searcher and IndexReader](#6.1)) |

The `Arc<SearcherInner>` design [src/core/searcher.rs:64-71]() allows multiple threads to share a single snapshot with minimal overhead. Each segment is immutable, enabling lock-free concurrent reads.

**Sources:** [src/core/searcher.rs:64-71](), [src/core/searcher.rs:259-296]()

## Search Execution Flow

### Searcher::search() Entry Point

The `Searcher::search()` method [src/core/searcher.rs:180-186]() is the primary entry point for executing queries:

```rust
pub fn search<C: Collector>(
    &self,
    query: &dyn Query,
    collector: &C,
) -> crate::Result<C::Fruit>
```

**Execution Sequence:**

```mermaid
sequenceDiagram
    participant App["Application"]
    participant S["Searcher"]
    participant C["Collector"]
    participant Q["Query"]
    participant E["Executor"]
    participant SC["SegmentCollector"]
    
    App->>S: "search(query, collector)"
    S->>C: "requires_scoring()?"
    C-->>S: "bool"
    
    Note over S: "Determine EnableScoring<br/>based on collector needs"
    
    S->>Q: "weight(enabled_scoring)?"
    Q-->>S: "Box&lt;dyn Weight&gt;"
    
    S->>C: "check_schema(schema)?"
    
    S->>E: "map(closure, segment_readers)"
    
    loop "Each Segment (Parallel)"
        E->>C: "collect_segment(weight, ord, reader)"
        C->>SC: "create SegmentCollector"
        SC->>SC: "iterate docs and collect"
        SC-->>C: "SegmentFruit"
    end
    
    E-->>S: "Vec&lt;SegmentFruit&gt;"
    S->>C: "merge_fruits(segment_fruits)"
    C-->>S: "Fruit"
    S-->>App: "Result&lt;Fruit&gt;"
```

**Key Steps:**

1. **Scoring Decision** [src/core/searcher.rs:199-203](): `Collector::requires_scoring()` determines if BM25 scoring is needed. If false, scoring computation is skipped for performance.

2. **Weight Creation** [src/core/searcher.rs:227](): `Query::weight()` creates a segment-independent execution plan with optional BM25 statistics (see [Query Execution Pipeline](#5.2)).

3. **Parallel Execution** [src/core/searcher.rs:230-235](): The `Executor` thread pool processes segments in parallel. Each segment produces an independent `SegmentFruit` result.

4. **Result Merging** [src/core/searcher.rs:236](): `Collector::merge_fruits()` combines per-segment results into final output (see [Collector Framework](#6.2)).

**Sources:** [src/core/searcher.rs:180-237]()

### Search Method Variants

| Method | Signature | Use Case |
|--------|-----------|----------|
| `search()` | `search(query, collector)` | Standard search using `Searcher` for BM25 statistics |
| `search_with_statistics_provider()` | `search(..., statistics_provider)` | Custom BM25 statistics for distributed search |
| `search_with_executor()` | `search(..., executor, enabled_scoring)` | Full control over threading and scoring |

The `search_with_statistics_provider()` method [src/core/searcher.rs:193-206]() enables distributed scenarios where statistics are aggregated across multiple shards.

**Sources:** [src/core/searcher.rs:180-237]()

## The Collector Pattern

The `Collector` trait defines how search results are aggregated across segments. It follows a **scatter-gather** pattern:

```mermaid
graph TB
    C["Collector trait"]
    
    subgraph "Phase 1: Per-Segment Collection (Scatter)"
        CS["collect_segment(weight, ord, reader)<br/>→ SegmentFruit"]
        SC0["SegmentCollector<br/>for segment 0"]
        SC1["SegmentCollector<br/>for segment 1"]
        SCN["SegmentCollector<br/>for segment N"]
    end
    
    subgraph "Phase 2: Global Merge (Gather)"
        MF["merge_fruits(Vec&lt;SegmentFruit&gt;)<br/>→ Fruit"]
    end
    
    C --> CS
    CS -->|"creates"| SC0
    CS -->|"creates"| SC1
    CS -->|"creates"| SCN
    
    SC0 -->|"produces"| SF0["SegmentFruit 0"]
    SC1 -->|"produces"| SF1["SegmentFruit 1"]
    SCN -->|"produces"| SFN["SegmentFruit N"]
    
    SF0 --> MF
    SF1 --> MF
    SFN --> MF
    
    MF --> Final["Final Fruit"]
```

### Collector Trait Methods

| Method | Purpose | Called By |
|--------|---------|-----------|
| `requires_scoring()` | Indicates if BM25 scoring is needed | `Searcher` before creating `Weight` |
| `collect_segment()` | Processes one segment, returns partial result | `Executor` for each segment in parallel |
| `merge_fruits()` | Combines per-segment results into final output | `Searcher` after all segments complete |

**Example Implementations:**

- **`TopDocs`**: Each segment maintains a min-heap of top-K documents. `merge_fruits()` performs a K-way merge of heaps. (See [Collector Framework](#6.2))
- **`Count`**: Each segment counts matching documents. `merge_fruits()` sums the counts.
- **`FacetCollector`**: Each segment builds facet counts. `merge_fruits()` merges `BTreeMap`s.
- **`AggregationCollector`**: Each segment computes bucket metrics. `merge_fruits()` combines intermediate aggregation results. (See [Aggregation System](#6.3))

The `requires_scoring()` method enables a critical optimization: when `false`, tantivy skips BM25 score computation entirely, reducing CPU usage for filters, counts, and facet queries.

For implementation details and examples, see [Collector Framework](#6.2).

**Sources:** Referenced from [src/core/searcher.rs:180-237]()

## Segment-Level Parallelism

### Parallel Execution Model

Tantivy parallelizes search by distributing segments across threads:

```mermaid
graph TB
    S["Searcher::search()"]
    E["Executor<br/>(thread pool from Index)"]
    
    W["Weight"]
    C["Collector"]
    
    S -->|"index.search_executor()"| E
    S -->|"provides"| W
    S -->|"provides"| C
    
    E -->|"Task 1"| T1["Thread 1<br/>collect_segment(seg 0)"]
    E -->|"Task 2"| T2["Thread 2<br/>collect_segment(seg 1)"]
    E -->|"Task 3"| T3["Thread 3<br/>collect_segment(seg 2)"]
    E -->|"Task N"| TN["Thread N<br/>collect_segment(seg N-1)"]
    
    T1 --> F1["SegmentFruit 0"]
    T2 --> F2["SegmentFruit 1"]
    T3 --> F3["SegmentFruit 2"]
    TN --> FN["SegmentFruit N-1"]
    
    F1 --> M["merge_fruits()"]
    F2 --> M
    F3 --> M
    FN --> M
    
    M --> Result["Final Result"]
```

The `Executor::map()` method [src/core/searcher.rs:230-235]() distributes segments across the thread pool:

```rust
let fruits = executor.map(
    |(segment_ord, segment_reader)| {
        collector.collect_segment(weight.as_ref(), segment_ord as u32, segment_reader)
    },
    segment_readers.iter().enumerate(),
)?;
```

**Characteristics:**

- **One task per segment**: Parallelism is limited by segment count, not CPU cores
- **No data sharing**: Each segment is processed independently with no inter-thread communication
- **Immutable data**: Segments are read-only, enabling lock-free access

This model works well when the index has multiple segments of similar size. For indices with one large segment, search is effectively single-threaded. The merging policy (see [Segment Merging](#3.4)) balances query parallelism with index size.

**Sources:** [src/core/searcher.rs:230-235]()

## Document Retrieval

After collecting `DocAddress` results, applications retrieve full documents:

```rust
pub fn doc<D: DocumentDeserialize>(&self, doc_address: DocAddress) -> crate::Result<D>
```

**Process:**

```mermaid
graph LR
    DA["DocAddress<br/>{segment_ord, doc_id}"]
    S["Searcher"]
    SR["store_readers[segment_ord]"]
    SReader["StoreReader"]
    BC["BlockCache<br/>(LRU)"]
    Store[".store file"]
    D["Document"]
    
    DA -->|"doc(address)"| S
    S -->|"route"| SR
    SR -->|"get(doc_id)"| SReader
    SReader -->|"check"| BC
    BC -.miss.-> Store
    Store -.decompress.-> BC
    SReader -->|"deserialize"| D
```

The `DocAddress` [src/core/searcher.rs:88-91]() contains `segment_ord` (index into `store_readers`) and `doc_id` (document within segment). The `StoreReader` uses block-level LRU caching for decompression (see [Document Store](#8.2)).

**Additional Methods:**

- `doc_async()`: Async document retrieval for remote storage backends [src/core/searcher.rs:106-115]()
- `doc_store_cache_stats()`: Returns cache hit/miss statistics [src/core/searcher.rs:93-104]()

**Sources:** [src/core/searcher.rs:84-115]()

## Utility Methods

The `Searcher` provides various accessor and statistics methods:

| Method | Returns | Purpose |
|--------|---------|---------|
| `schema()` | `&Schema` | Access field definitions for validation |
| `num_docs()` | `u64` | Total document count across segments (excludes deletes) |
| `doc_freq(term)` | `u64` | Documents containing term (for BM25 statistics) |
| `segment_readers()` | `&[SegmentReader]` | Direct access to segment readers |
| `segment_reader(ord)` | `&SegmentReader` | Access specific segment by ordinal |
| `index()` | `&Index` | Reference to parent index |
| `generation()` | `&SearcherGeneration` | Snapshot version identifier |
| `space_usage()` | `SearcherSpaceUsage` | Storage footprint breakdown by component |

The `num_docs()` and `doc_freq()` methods [src/core/searcher.rs:122-154]() aggregate statistics across segments for BM25 scoring. The `Searcher` implements `Bm25StatisticsProvider` to supply these statistics during weight creation.

**Sources:** [src/core/searcher.rs:74-246]()

## Summary

The search and result collection system in tantivy centers on three key abstractions:

1. **`Searcher`**: The primary API for executing searches, managing segment readers, and coordinating result collection
2. **`SearcherGeneration`**: A versioning mechanism that identifies snapshots and enables cache management in the Warmer API
3. **`Collector` Pattern**: A flexible framework for parallel result aggregation across segments

The design emphasizes:
- **Immutability**: Segments are immutable, enabling safe concurrent access
- **Parallelism**: Search work distributes across segments via the `Executor`
- **Flexibility**: The `Collector` trait supports diverse aggregation strategies (top-K, counting, faceting, analytics)
- **Efficiency**: Scoring can be disabled when unnecessary, and document store access uses block-level caching

For deeper dives into specific topics:
- `IndexReader` lifecycle and reload mechanisms: [Searcher and IndexReader](#6.1)
- Collector implementations (TopDocs, Count, Facets): [Collector Framework](#6.2)  
- Aggregation framework: [Aggregation System](#6.3)
- Query execution details: [Query Execution](#5.2)

**Sources:** [src/core/searcher.rs:1-309](), [src/core/mod.rs:1-26]()

---

