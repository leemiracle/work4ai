<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · page 5 Query Processing · fetched 2026-11-19 -->

# Query Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/core/unittest/test_timestamptz_compare.cpp](internal/core/unittest/test_timestamptz_compare.cpp)
- [internal/parser/planparserv2/Plan.g4](internal/parser/planparserv2/Plan.g4)
- [internal/parser/planparserv2/generated/Plan.interp](internal/parser/planparserv2/generated/Plan.interp)
- [internal/parser/planparserv2/generated/Plan.tokens](internal/parser/planparserv2/generated/Plan.tokens)
- [internal/parser/planparserv2/generated/PlanLexer.interp](internal/parser/planparserv2/generated/PlanLexer.interp)
- [internal/parser/planparserv2/generated/PlanLexer.tokens](internal/parser/planparserv2/generated/PlanLexer.tokens)
- [internal/parser/planparserv2/generated/plan_base_visitor.go](internal/parser/planparserv2/generated/plan_base_visitor.go)
- [internal/parser/planparserv2/generated/plan_lexer.go](internal/parser/planparserv2/generated/plan_lexer.go)
- [internal/parser/planparserv2/generated/plan_parser.go](internal/parser/planparserv2/generated/plan_parser.go)
- [internal/parser/planparserv2/generated/plan_visitor.go](internal/parser/planparserv2/generated/plan_visitor.go)
- [internal/parser/planparserv2/parser_visitor.go](internal/parser/planparserv2/parser_visitor.go)
- [internal/parser/planparserv2/plan_parser_v2.go](internal/parser/planparserv2/plan_parser_v2.go)
- [internal/parser/planparserv2/plan_parser_v2_test.go](internal/parser/planparserv2/plan_parser_v2_test.go)
- [internal/parser/planparserv2/utils.go](internal/parser/planparserv2/utils.go)
- [internal/parser/planparserv2/utils_test.go](internal/parser/planparserv2/utils_test.go)
- [internal/proxy/impl.go](internal/proxy/impl.go)
- [internal/proxy/impl_test.go](internal/proxy/impl_test.go)
- [internal/proxy/meta_cache.go](internal/proxy/meta_cache.go)
- [internal/proxy/meta_cache_test.go](internal/proxy/meta_cache_test.go)
- [internal/proxy/mock_cache.go](internal/proxy/mock_cache.go)
- [internal/proxy/proxy_test.go](internal/proxy/proxy_test.go)
- [internal/proxy/search_pipeline.go](internal/proxy/search_pipeline.go)
- [internal/proxy/search_pipeline_test.go](internal/proxy/search_pipeline_test.go)
- [internal/proxy/search_util.go](internal/proxy/search_util.go)
- [internal/proxy/task.go](internal/proxy/task.go)
- [internal/proxy/task_delete.go](internal/proxy/task_delete.go)
- [internal/proxy/task_delete_test.go](internal/proxy/task_delete_test.go)
- [internal/proxy/task_index.go](internal/proxy/task_index.go)
- [internal/proxy/task_index_test.go](internal/proxy/task_index_test.go)
- [internal/proxy/task_insert.go](internal/proxy/task_insert.go)
- [internal/proxy/task_insert_test.go](internal/proxy/task_insert_test.go)
- [internal/proxy/task_query.go](internal/proxy/task_query.go)
- [internal/proxy/task_query_namespace_test.go](internal/proxy/task_query_namespace_test.go)
- [internal/proxy/task_query_test.go](internal/proxy/task_query_test.go)
- [internal/proxy/task_search.go](internal/proxy/task_search.go)
- [internal/proxy/task_search_namespace_test.go](internal/proxy/task_search_namespace_test.go)
- [internal/proxy/task_search_test.go](internal/proxy/task_search_test.go)
- [internal/proxy/task_statistic.go](internal/proxy/task_statistic.go)
- [internal/proxy/task_statistic_test.go](internal/proxy/task_statistic_test.go)
- [internal/proxy/task_test.go](internal/proxy/task_test.go)
- [internal/proxy/task_upsert.go](internal/proxy/task_upsert.go)
- [internal/proxy/task_upsert_test.go](internal/proxy/task_upsert_test.go)
- [internal/proxy/util.go](internal/proxy/util.go)
- [internal/proxy/util_test.go](internal/proxy/util_test.go)
- [pkg/util/paramtable/autoindex_param.go](pkg/util/paramtable/autoindex_param.go)
- [pkg/util/typeutil/schema.go](pkg/util/typeutil/schema.go)
- [pkg/util/typeutil/schema_test.go](pkg/util/typeutil/schema_test.go)

</details>



## Purpose and Scope

This document provides a high-level overview of how Milvus processes read requests—specifically vector similarity search and scalar query/retrieve operations—from initial client receipt through execution planning, shard dispatch, retrieval, reranking, and final response assembly. 

As a parent page, this document summarizes the end-to-end query lifecycle and links to specialized child pages for deep technical dives:
- For expression parsing, plan generation, and parameter validation, see [Query Planning and Validation](#5.1).
- For request dispatch, parallel shard execution, and channel coordination, see [Search Execution Flow](#5.2).
- For retrieve operations, pagination, and query stream pipelines, see [Query and Retrieval](#5.3).
- For result reduction, reranking strategies (RRF, weighted), and search aggregation, see [Reranking and Result Processing](#5.4).
- For consistency levels, TSafe maintenance, and MVCC semantics, see [Consistency and TSafe](#5.5).

Sources: [internal/proxy/impl.go:1-164](), [internal/proxy/task_search.go:63-131]()

## Overview

Query processing in Milvus bridges client-facing gRPC/REST APIs with distributed storage engines. The Proxy service accepts incoming requests via `ProxyServer` (`internal/proxy/impl.go`), wraps them into task objects such as `searchTask` (`internal/proxy/task_search.go`) and `queryTask` (`internal/proxy/task_query.go`), validates schemas via `MetaCache` (`internal/proxy/meta_cache.go`), compiles expressions using `planparserv2` (`internal/parser/planparserv2/plan_parser_v2.go`), and dispatches workloads across cluster shards through `ShardClientMgr` (`internal/proxy/shardclient/`).

### High-Level Architecture and Code Mapping

The following diagram bridges the logical request flow to the specific Go and C++ code entities responsible for query execution.

```mermaid
graph TB
    Client["Client SDK"]
    Proxy["ProxyService<br/>internal/proxy/impl.go"]
    SearchTask["searchTask<br/>internal/proxy/task_search.go"]
    QueryTask["queryTask<br/>internal/proxy/task_query.go"]
    MetaCache["MetaCache<br/>internal/proxy/meta_cache.go"]
    Parser["planparserv2<br/>internal/parser/planparserv2"]
    ShardMgr["ShardClientMgr<br/>internal/proxy/shardclient"]
    Delegator["shardDelegator<br/>internal/querynodev2/delegator/delegator.go"]
    QueryNode["QueryNodeService<br/>internal/querynodev2/services.go"]
    Segcore["SegcoreEngine<br/>internal/core"]

    Client -->|"gRPC Request"| Proxy
    Proxy -->|"NewSearchTask"| SearchTask
    Proxy -->|"NewQueryTask"| QueryTask
    SearchTask -->|"GetCollectionSchema"| MetaCache
    QueryTask -->|"GetCollectionSchema"| MetaCache
    SearchTask -->|"ParseExpr"| Parser
    QueryTask -->|"CreateRetrievePlan"| Parser
    SearchTask -->|"GetShardClient"| ShardMgr
    QueryTask -->|"GetShardClient"| ShardMgr
    ShardMgr -->|"Route RPC"| Delegator
    Delegator -->|"Search/Query"| QueryNode
    QueryNode -->|"ExecutePlan"| Segcore
```

Sources: [internal/proxy/impl.go:1-164](), [internal/proxy/task_search.go:63-131](), [internal/proxy/task_query.go:53-93](), [internal/querynodev2/delegator/delegator.go:71-115]()

### Task Lifecycle and Execution Pipeline

The execution pipeline standardizes how tasks transition from client invocation through pre-execution validation, remote shard scatter-gather, and result reduction.

```mermaid
graph LR
    Enqueue["OnEnqueue()<br/>internal/proxy/task.go"]
    PreExec["PreExecute()<br/>internal/proxy/task_search.go"]
    BuildPlan["CreateSearchPlan()<br/>internal/parser/planparserv2"]
    Dispatch["Search() RPC<br/>internal/proxy/shardclient"]
    Reduce["searchReduceOperator<br/>internal/proxy/search_pipeline.go"]

    Enqueue --> PreExec
    PreExec --> BuildPlan
    BuildPlan --> Dispatch
    Dispatch --> Reduce
```

Sources: [internal/proxy/task_search.go:161-186](), [internal/proxy/search_pipeline.go:140-222]()

## Core Query Sub-Topics

### 1. Query Planning and Validation
Incoming textual expressions or vector similarity queries are parsed into structured abstract syntax trees (ASTs) and compiled into execution plan protos (`planpb.PlanNode`). During `PreExecute`, tasks perform thorough schema validation, check data types (such as ensuring `TEXT` fields enforce StorageV3 parameters), and resolve timezone offsets for `timestamptz` predicates.

For complete details on grammar parsing (`Plan.g4`), plan compilation, and parameter checks, see [Query Planning and Validation](#5.1).

Sources: [internal/proxy/task_search.go:161-186](), [internal/parser/planparserv2/plan_parser_v2.go](), [internal/parser/planparserv2/Plan.g4]()

### 2. Search Execution Flow
Once planned, requests are mapped to physical channels and dispatched concurrently across collection shards using `ShardClientMgr`. On the receiving `QueryNode`, the `shardDelegator` intercepts requests, coordinates with the `TSafe` watermark to guarantee visibility consistency, and coordinates execution across sealed segments (backed by `Knowhere` indexes) and growing segments (in-memory DML buffers).

For complete details on shard look-aside routing, parallel dispatch, and delegator coordination, see [Search Execution Flow](#5.2).

Sources: [internal/proxy/shardclient/](), [internal/querynodev2/delegator/delegator.go:374-410](), [internal/querynodev2/services.go:107-130]()

### 3. Query and Retrieval
Retrieve operations execute point lookups or filtered collection scans without vector distance scoring. When primary key filters (e.g., `pk in [...]`) are present, `shardDelegator` consults the `pkoracle` bloom filter structures to prune non-matching segments before scanning. Output field projection, pagination (`limit`/`offset`), and iterator cursors are handled uniformly.

For complete details on point lookups, projection selection, and query stream pipeline operators (`queryutil`), see [Query and Retrieval](#5.3).

Sources: [internal/proxy/task_query.go:53-122](), [internal/querynodev2/delegator/delegator.go:630-650]()

### 4. Reranking and Result Processing
Because collections are sharded, the Proxy receives partial `SearchResults` or `RetrieveResults` from each replica. The `search_agg` package and search pipeline operators execute result reduction, top-$K$ sorting, group-by aggregation, and hierarchical order-by formatting. For multi-vector or hybrid queries, rerankers such as Reciprocal Rank Fusion (`RRF`) and weighted scoring merge disparate score distributions.

For complete details on reduction operators, hybrid reranking models, and aggregation pipelines, see [Reranking and Result Processing](#5.4).

Sources: [internal/proxy/search_agg/](), [internal/proxy/search_pipeline.go:140-222](), [internal/proxy/task_search.go:122-131]()

### 5. Consistency and TSafe
Milvus supports tunable consistency levels (Strong, Session, Bounded, Eventually). The `TSafe` mechanism maintains a per-channel watermark representing the highest logical timestamp whose DML mutations have been fully applied on QueryNodes. Tasks consult guarantee timestamps against `TSafe` to determine whether query execution can proceed immediately or must wait for ingestion to catch up.

For complete details on guarantee timestamp evaluation, MVCC read fences, and consistency guarantees, see [Consistency and TSafe](#5.5).

Sources: [internal/proxy/task_search.go:132-159](), [internal/proxy/task_query.go:104-110](), [internal/querynodev2/delegator/delegator.go:101-104]()

## Child Pages

- [Query Planning and Validation](#5.1) — Explain query plan generation, expression parsing (`Plan.g4` ANTLR grammar, `plan_parser_v2`), plan proto compilation, and parameter validation.
- [Search Execution Flow](#5.2) — Document search request dispatch, parallel execution across shards, shard client load balancing (look-aside, round-robin), and channel-level coordination.
- [Query and Retrieval](#5.3) — Explain retrieve operations, output field selection, pagination, query stream, and the `queryutil` pipeline operators (dedup, reduce, remap, slice).
- [Reranking and Result Processing](#5.4) — Document result reduction, reranking strategies (RRF, weighted, model-based rerankers), hybrid search, search aggregation (group-by, order-by, hierarchical aggregation), and the `search_agg` pipeline.
- [Consistency and TSafe](#5.5) — Explain consistency levels (Strong, Session, Bounded, Eventually), `TSafe` mechanism, guarantee timestamp handling, and MVCC node in query execution.

---

