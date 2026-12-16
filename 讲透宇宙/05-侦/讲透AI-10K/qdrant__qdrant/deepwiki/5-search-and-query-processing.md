<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · page 5 Search and Query Processing · fetched 2026-11-19 -->

# Search and Query Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/collection_manager/segments_searcher.rs](lib/collection/src/collection_manager/segments_searcher.rs)
- [lib/edge/src/read_view/ops/search.rs](lib/edge/src/read_view/ops/search.rs)
- [lib/edge/src/read_view/ops/text.rs](lib/edge/src/read_view/ops/text.rs)
- [lib/segment/src/data_types/query_context.rs](lib/segment/src/data_types/query_context.rs)
- [lib/shard/src/query/query_context.rs](lib/shard/src/query/query_context.rs)

</details>



This page covers the high-level architecture for processing search and query operations in Qdrant, routing requests through cluster topology, preparing query contexts, filtering, scoring, and executing advanced queries. 

For detailed information on the request lifecycle, see [Query Request Flow](#5.1). For filter evaluation, scoring algorithms, and distance metrics, see [Filtering and Scoring](#5.2). For advanced features like prefetching, fusion, and recommendations, see [Advanced Query Features](#5.3). For write operations, see page 6 (Data Updates and Consistency).

## Overview and Request Pipeline

Search and query processing in Qdrant follows a multi-tier pipeline that routes API requests through the cluster dispatcher, collection manager, shard replica sets, local shards, and parallel segment searchers. Before searching segments, query contexts are initialized to gather necessary statistics (such as IDF statistics and text field statistics) across the shard [lib/segment/src/data_types/query_context.rs:18-72](), [lib/shard/src/query/query_context.rs:30-69]().

### Request Flow Architecture

Title: Search Request Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "API Layer"
    participant Dispatcher as "Dispatcher"
    participant ToC as "TableOfContent"
    participant Collection as "Collection"
    participant ReplicaSet as "ShardReplicaSet"
    participant LocalShard as "LocalShard"
    participant Searcher as "SegmentsSearcher"
    participant Segment as "Segment"
    
    Client->>API: "Search Request"
    API->>Dispatcher: "Route Request"
    Dispatcher->>ToC: "Get Collection"
    ToC->>Collection: "Forward Search"
    Collection->>ReplicaSet: "core_search_batch()"
    ReplicaSet->>LocalShard: "core_search()"
    LocalShard->>Searcher: "search()"
    Searcher->>Segment: "search_batch()"
    Segment-->>Searcher: "ScoredPoint"
    Searcher-->>LocalShard: "BatchSearchResult"
    LocalShard-->>ReplicaSet: "ShardQueryResponse"
    ReplicaSet-->>Collection: "Merged Results"
    Collection-->>API: "Final Results"
    API-->>Client: "Response"
```

Sources: [lib/collection/src/collection/search.rs:55-152](), [lib/collection/src/shards/local_shard/shard_ops.rs:54-83](), [lib/collection/src/collection_manager/segments_searcher.rs:54-78]()

For a detailed trace of this flow, see [Query Request Flow](#5.1).

## Query Context and Preparation

Before executing vector or text searches across segments, Qdrant constructs a `QueryContext` to accumulate corpus-level statistics, such as document frequencies for sparse vectors (`idf-dot`) and document lengths for BM25 scoring [lib/segment/src/data_types/query_context.rs:18-72](). 

Batch requests are initialized using `init_query_context` and `init_query_context_with_stopping_flag` to validate query parameters, track cancellation flags, and aggregate statistics across all segments in parallel [lib/shard/src/query/query_context.rs:14-69]().

Sources: [lib/segment/src/data_types/query_context.rs:18-72](), [lib/shard/src/query/query_context.rs:14-69]()

## Filtering and Scoring

Payload filtering conditions are evaluated either during index traversal or post-filtering depending on the query planner and index availability. Scoring is performed using configured distance metrics (Cosine, Dot, Euclidean, Manhattan) or text scoring mechanisms like BM25 with MaxScore pruning.

Title: Filtering and Scoring Pipeline

```mermaid
graph TB
    Filter["Filter Conditions"] --> Evaluator["Filter Evaluator"]
    Evaluator --> CandidateSet["Candidate Point Set"]
    CandidateSet --> Scorer["Distance Scorer / BM25"]
    Scorer --> Aggregator["BatchResultAggregator"]
```

Sources: [lib/edge/src/read_view/ops/search.rs:107-119](), [lib/edge/src/read_view/ops/text.rs:67-76]()

For detailed documentation on filter evaluation, vector distance metrics, and scoring algorithms, see [Filtering and Scoring](#5.2).

## Advanced Query Features

Qdrant supports sophisticated retrieval patterns via the universal query API (`PlannedQuery`), enabling multi-stage search pipelines with prefetching, score fusion (Reciprocal Rank Fusion - RRF, Distribution-Based Score Fusion - DBSF), group-by operations, recommendations, discovery, and formula-based rescoring [lib/collection/src/shards/local_shard/query.rs:37-201]().

Title: Advanced Query Architecture

```mermaid
graph LR
    Query["PlannedQuery"] --> Prefetch["Prefetch Stage"]
    Prefetch --> Fusion["Fusion (RRF/DBSF)"]
    Fusion --> MainQuery["Main Query Execution"]
    MainQuery --> Rescore["Formula Rescore"]
    Rescore --> Final["Result Output"]
```

Sources: [lib/collection/src/shards/local_shard/query.rs:37-201]()

For comprehensive details on advanced query capabilities, see [Advanced Query Features](#5.3).

---

