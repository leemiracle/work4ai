<!-- source: DeepWiki mcp.deepwiki.com · repo opensearch-project/OpenSearch · page 4 Search and Query Execution · fetched 2026-11-19 -->

# Search and Query Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/examples/system-search-processor/src/test/java/org/opensearch/example/systemsearchprocessor/ExampleSearchPhaseResultsProcessorTests.java](plugins/examples/system-search-processor/src/test/java/org/opensearch/example/systemsearchprocessor/ExampleSearchPhaseResultsProcessorTests.java)
- [plugins/examples/system-search-processor/src/test/java/org/opensearch/example/systemsearchprocessor/ExampleSearchRequestPostProcessorTests.java](plugins/examples/system-search-processor/src/test/java/org/opensearch/example/systemsearchprocessor/ExampleSearchRequestPostProcessorTests.java)
- [plugins/examples/system-search-processor/src/test/java/org/opensearch/example/systemsearchprocessor/ExampleSearchRequestPreProcessorTests.java](plugins/examples/system-search-processor/src/test/java/org/opensearch/example/systemsearchprocessor/ExampleSearchRequestPreProcessorTests.java)
- [plugins/examples/system-search-processor/src/test/java/org/opensearch/example/systemsearchprocessor/ExampleSearchResponseProcessorTests.java](plugins/examples/system-search-processor/src/test/java/org/opensearch/example/systemsearchprocessor/ExampleSearchResponseProcessorTests.java)
- [rest-api-spec/src/main/resources/rest-api-spec/test/search/110_field_collapsing.yml](rest-api-spec/src/main/resources/rest-api-spec/test/search/110_field_collapsing.yml)
- [rest-api-spec/src/main/resources/rest-api-spec/test/search/400_max_score.yml](rest-api-spec/src/main/resources/rest-api-spec/test/search/400_max_score.yml)
- [server/src/main/java/org/opensearch/action/search/TransportSearchAction.java](server/src/main/java/org/opensearch/action/search/TransportSearchAction.java)
- [server/src/main/java/org/opensearch/index/query/SourceFieldMatchQuery.java](server/src/main/java/org/opensearch/index/query/SourceFieldMatchQuery.java)
- [server/src/main/java/org/opensearch/plugins/SearchPipelinePlugin.java](server/src/main/java/org/opensearch/plugins/SearchPipelinePlugin.java)
- [server/src/main/java/org/opensearch/plugins/SearchPlugin.java](server/src/main/java/org/opensearch/plugins/SearchPlugin.java)
- [server/src/main/java/org/opensearch/search/DefaultSearchContext.java](server/src/main/java/org/opensearch/search/DefaultSearchContext.java)
- [server/src/main/java/org/opensearch/search/SearchModule.java](server/src/main/java/org/opensearch/search/SearchModule.java)
- [server/src/main/java/org/opensearch/search/SearchService.java](server/src/main/java/org/opensearch/search/SearchService.java)
- [server/src/main/java/org/opensearch/search/aggregations/metrics/MultiValueDocCountAggregationBuilder.java](server/src/main/java/org/opensearch/search/aggregations/metrics/MultiValueDocCountAggregationBuilder.java)
- [server/src/main/java/org/opensearch/search/aggregations/metrics/MultiValueDocCountAggregator.java](server/src/main/java/org/opensearch/search/aggregations/metrics/MultiValueDocCountAggregator.java)
- [server/src/main/java/org/opensearch/search/aggregations/metrics/MultiValueDocCountAggregatorFactory.java](server/src/main/java/org/opensearch/search/aggregations/metrics/MultiValueDocCountAggregatorFactory.java)
- [server/src/main/java/org/opensearch/search/collapse/CollapseContext.java](server/src/main/java/org/opensearch/search/collapse/CollapseContext.java)
- [server/src/main/java/org/opensearch/search/internal/ContextIndexSearcher.java](server/src/main/java/org/opensearch/search/internal/ContextIndexSearcher.java)
- [server/src/main/java/org/opensearch/search/internal/FilteredSearchContext.java](server/src/main/java/org/opensearch/search/internal/FilteredSearchContext.java)
- [server/src/main/java/org/opensearch/search/internal/MaxTargetSliceSupplier.java](server/src/main/java/org/opensearch/search/internal/MaxTargetSliceSupplier.java)
- [server/src/main/java/org/opensearch/search/internal/SearchContext.java](server/src/main/java/org/opensearch/search/internal/SearchContext.java)
- [server/src/main/java/org/opensearch/search/pipeline/Pipeline.java](server/src/main/java/org/opensearch/search/pipeline/Pipeline.java)
- [server/src/main/java/org/opensearch/search/pipeline/PipelinedRequest.java](server/src/main/java/org/opensearch/search/pipeline/PipelinedRequest.java)
- [server/src/main/java/org/opensearch/search/pipeline/ProcessorGenerationContext.java](server/src/main/java/org/opensearch/search/pipeline/ProcessorGenerationContext.java)
- [server/src/main/java/org/opensearch/search/pipeline/SearchPipelineService.java](server/src/main/java/org/opensearch/search/pipeline/SearchPipelineService.java)
- [server/src/main/java/org/opensearch/search/pipeline/SearchRequestProcessor.java](server/src/main/java/org/opensearch/search/pipeline/SearchRequestProcessor.java)
- [server/src/main/java/org/opensearch/search/pipeline/SearchResponseProcessor.java](server/src/main/java/org/opensearch/search/pipeline/SearchResponseProcessor.java)
- [server/src/main/java/org/opensearch/search/pipeline/SystemGeneratedPipelineWithMetrics.java](server/src/main/java/org/opensearch/search/pipeline/SystemGeneratedPipelineWithMetrics.java)
- [server/src/main/java/org/opensearch/search/query/TopDocsCollectorContext.java](server/src/main/java/org/opensearch/search/query/TopDocsCollectorContext.java)
- [server/src/test/java/org/opensearch/index/query/QueryCoordinatorContextTests.java](server/src/test/java/org/opensearch/index/query/QueryCoordinatorContextTests.java)
- [server/src/test/java/org/opensearch/lucene/grouping/CollapsingTopDocsCollectorTests.java](server/src/test/java/org/opensearch/lucene/grouping/CollapsingTopDocsCollectorTests.java)
- [server/src/test/java/org/opensearch/search/DefaultSearchContextTests.java](server/src/test/java/org/opensearch/search/DefaultSearchContextTests.java)
- [server/src/test/java/org/opensearch/search/SearchCancellationTests.java](server/src/test/java/org/opensearch/search/SearchCancellationTests.java)
- [server/src/test/java/org/opensearch/search/SearchModuleTests.java](server/src/test/java/org/opensearch/search/SearchModuleTests.java)
- [server/src/test/java/org/opensearch/search/SearchServiceTests.java](server/src/test/java/org/opensearch/search/SearchServiceTests.java)
- [server/src/test/java/org/opensearch/search/aggregations/metrics/MultiValueDocCountAggregatorTests.java](server/src/test/java/org/opensearch/search/aggregations/metrics/MultiValueDocCountAggregatorTests.java)
- [server/src/test/java/org/opensearch/search/internal/ContextIndexSearcherTests.java](server/src/test/java/org/opensearch/search/internal/ContextIndexSearcherTests.java)
- [server/src/test/java/org/opensearch/search/internal/MaxTargetSliceSupplierTests.java](server/src/test/java/org/opensearch/search/internal/MaxTargetSliceSupplierTests.java)
- [server/src/test/java/org/opensearch/search/pipeline/PipelinedRequestTests.java](server/src/test/java/org/opensearch/search/pipeline/PipelinedRequestTests.java)
- [server/src/test/java/org/opensearch/search/pipeline/SearchPipelineServiceTests.java](server/src/test/java/org/opensearch/search/pipeline/SearchPipelineServiceTests.java)
- [server/src/test/java/org/opensearch/search/profile/query/QueryProfilerTests.java](server/src/test/java/org/opensearch/search/profile/query/QueryProfilerTests.java)
- [server/src/test/java/org/opensearch/search/query/QueryPhaseTests.java](server/src/test/java/org/opensearch/search/query/QueryPhaseTests.java)
- [server/src/test/java/org/opensearch/search/query/QueryProfilePhaseTests.java](server/src/test/java/org/opensearch/search/query/QueryProfilePhaseTests.java)
- [test/framework/src/main/java/org/opensearch/node/MockNode.java](test/framework/src/main/java/org/opensearch/node/MockNode.java)
- [test/framework/src/main/java/org/opensearch/search/MockSearchService.java](test/framework/src/main/java/org/opensearch/search/MockSearchService.java)
- [test/framework/src/main/java/org/opensearch/search/aggregations/AggregatorTestCase.java](test/framework/src/main/java/org/opensearch/search/aggregations/AggregatorTestCase.java)
- [test/framework/src/main/java/org/opensearch/test/TestSearchContext.java](test/framework/src/main/java/org/opensearch/test/TestSearchContext.java)

</details>



This page provides a high-level overview of the search and query execution infrastructure in OpenSearch. It describes the request flow, core components, and the mechanisms for executing queries across Lucene segments.

## Overview

The search execution system is responsible for processing incoming search requests, coordinating execution across distributed shards, and managing the lifecycle of search resources. The process is divided into several phases (DFS, Query, and Fetch) that can be executed independently or sequentially.

- **Distributed Search**: Requests are fanned out to multiple shards, and results are merged (reduced) on a coordinating node. [server/src/main/java/org/opensearch/action/search/TransportSearchAction.java:142-160]()
- **Phase-based Execution**: The system uses distinct phases to separate document identification (`QueryPhase`) from document content retrieval (`FetchPhase`). [server/src/main/java/org/opensearch/search/query/QueryPhase.java:96-104]()
- **Context Management**: State is maintained across phases using a search context, which is particularly critical for scroll and Point-in-Time (PIT) searches. [server/src/main/java/org/opensearch/search/internal/SearchContext.java:100-107]()
- **Concurrent Search**: OpenSearch can parallelize search execution within a single shard by searching multiple Lucene segments concurrently using a `CollectorManager` pattern. [server/src/main/java/org/opensearch/search/DefaultSearchContext.java:133-140]()

**Sources**: [server/src/main/java/org/opensearch/search/SearchService.java:33-150](), [server/src/main/java/org/opensearch/action/search/TransportSearchAction.java:142-160](), [server/src/main/java/org/opensearch/search/internal/SearchContext.java:100-107]()

---

## Search Request Flow

The search flow involves a coordinating node that manages the overall request and data nodes that execute the search against local shards.

```mermaid
graph TD
    subgraph "CoordinatingNode_Space"
        TSA["TransportSearchAction"]
        ASA["AbstractSearchAsyncAction"]
        SPS["SearchPipelineService"]
    end

    subgraph "DataNode_Shard_Space"
        SS["SearchService"]
        SC["DefaultSearchContext"]
        QP["QueryPhase"]
        CIS["ContextIndexSearcher"]
    end

    TSA -->|"1. resolvePipeline()"| SPS
    TSA -->|"2. start()"| ASA
    ASA -->|"3. send shard request"| SS
    SS -->|"4. create context"| SC
    SC -->|"5. execute()"| QP
    QP -->|"6. search()"| CIS
    CIS -->|"7. return QuerySearchResult"| ASA
    ASA -->|"8. reduce results"| TSA
```
**Diagram: Distributed Search Execution Flow**

1.  **TransportSearchAction**: Entry point for search requests. It resolves indices and interacts with the `SearchPipelineService` to process request-level transformations. [server/src/main/java/org/opensearch/action/search/TransportSearchAction.java:142-160]()
2.  **SearchPipelineService**: Resolves and executes search pipelines which can contain request, response, or phase results processors. [server/src/main/java/org/opensearch/search/pipeline/SearchPipelineService.java:77-110]()
3.  **SearchService**: Receives the shard-level request (`ShardSearchRequest`) and orchestrates local execution by creating a `SearchContext`. [server/src/main/java/org/opensearch/search/SearchService.java:791-850]()
4.  **QueryPhase**: Executes the Lucene query via a `QueryPhaseSearcher`. It handles suggestions, rescoring, and aggregations. [server/src/main/java/org/opensearch/search/query/QueryPhase.java:136-165]()
5.  **ContextIndexSearcher**: A context-aware extension of Lucene's `IndexSearcher` that supports query cancellation and profiling. [server/src/main/java/org/opensearch/search/internal/ContextIndexSearcher.java:108-130]()

**Sources**: [server/src/main/java/org/opensearch/action/search/TransportSearchAction.java:142-160](), [server/src/main/java/org/opensearch/search/pipeline/SearchPipelineService.java:77-110](), [server/src/main/java/org/opensearch/search/query/QueryPhase.java:136-165]()

---

## Core Components

### SearchService and Context Management
`SearchService` is the central orchestrator on a data node. It manages the lifecycle of `ReaderContext` (for Point-in-Time) and `SearchContext` (for active search execution), providing keep-alive mechanisms to prevent premature resource release. [server/src/main/java/org/opensearch/search/SearchService.java:190-250]()

For details, see [SearchService and Context Management](#4.1).

**Sources**: [server/src/main/java/org/opensearch/search/SearchService.java:190-250](), [server/src/main/java/org/opensearch/search/internal/SearchContext.java:107-165]()

### Query Phase Execution
The `QueryPhase` identifies matching documents. It supports both sequential and concurrent execution paths. Concurrent execution uses segment slicing to distribute work across the search thread pool. [server/src/main/java/org/opensearch/search/query/QueryPhase.java:96-135]()

For details, see [Query Phase Execution and Concurrent Search](#4.2).

**Sources**: [server/src/main/java/org/opensearch/search/query/QueryPhase.java:96-135](), [server/src/main/java/org/opensearch/search/query/TopDocsCollectorContext.java:101-140]()

### Aggregations Framework
Aggregations provide powerful data summarization capabilities. The framework executes an `Aggregator` tree during the query phase, often utilizing `BigArrays` for memory-efficient data structures. [server/src/main/java/org/opensearch/search/aggregations/AggregatorFactories.java:107-112]()

For details, see [Aggregations Framework](#4.3).

**Sources**: [server/src/main/java/org/opensearch/search/aggregations/AggregatorFactories.java:107-112](), [test/framework/src/main/java/org/opensearch/search/aggregations/AggregatorTestCase.java:76-117]()

### Search Plugins and Extension Points
The search system is highly extensible via `SearchPlugin`. Plugins can register custom `QueryBuilder` implementations, `Aggregator` types, and `SearchPipeline` processors. [server/src/main/java/org/opensearch/plugins/SearchPlugin.java:33-50]()

For details, see [Search Plugins and Extension Points](#4.4).

**Sources**: [server/src/main/java/org/opensearch/search/SearchModule.java:1-100](), [server/src/main/java/org/opensearch/search/pipeline/SearchPipelineService.java:134-150]()

---

## Concurrent Segment Search

OpenSearch parallelizes query execution within a shard by partitioning segments into "slices." This is managed by the `ConcurrentQueryPhaseSearcher` and governed by settings like `CLUSTER_CONCURRENT_SEGMENT_SEARCH_MODE`. [server/src/main/java/org/opensearch/search/DefaultSearchContext.java:133-140]()

```mermaid
graph LR
    subgraph "Shard_Index_Space"
        S1["Segment1"]
        S2["Segment2"]
        S3["Segment3"]
        S4["Segment4"]
    end

    subgraph "Execution_Logic_Space"
        CQPS["ConcurrentQueryPhaseSearcher"]
        MTSS["MaxTargetSliceSupplier"]
    end

    subgraph "Parallel_Execution_Space"
        SliceA["LeafReaderContextPartition_A"]
        SliceB["LeafReaderContextPartition_B"]
        CM["CollectorManager"]
    end

    S1 & S2 & S3 & S4 --> MTSS
    MTSS --> CQPS
    CQPS --> SliceA & SliceB
    SliceA & SliceB --> CM
    CM -->|"reduce()"| QSR["QuerySearchResult"]
```
**Diagram: Concurrent Segment Search Architecture**

- **CollectorManager**: Lucene abstraction used to manage multiple collectors across parallel threads and reduce their results into a single output. [server/src/main/java/org/opensearch/search/query/QueryPhase.java:42-47]()
- **MaxTargetSliceSupplier**: Logic that determines how to group segments into slices based on the available search thread pool and segment sizes. [server/src/main/java/org/opensearch/search/internal/MaxTargetSliceSupplier.java:33-50]()

**Sources**: [server/src/main/java/org/opensearch/search/DefaultSearchContext.java:133-140](), [server/src/main/java/org/opensearch/search/internal/MaxTargetSliceSupplier.java:33-50]()

---

## Query Optimization Techniques

The system employs several optimizations to reduce search latency:
- **Can Match Optimization**: Shards are pre-filtered using `can_match` logic to skip those that cannot contain matches based on index metadata or range filters. [server/src/main/java/org/opensearch/search/SearchService.java:1100-1120]()
- **Early Termination**: Stopping collection once sufficient documents are found, facilitated by `TopDocsCollectorContext`. [server/src/main/java/org/opensearch/search/query/TopDocsCollectorContext.java:148-165]()
- **Star-Tree Indexing**: Optimizing aggregation performance by using pre-computed star-tree data structures for specific dimensions. [server/src/main/java/org/opensearch/search/DefaultSearchContext.java:64-68]()
- **Low-Level Cancellation**: `ContextIndexSearcher` regularly checks for task cancellation during the collection process to free up resources via `addQueryCancellation`. [server/src/main/java/org/opensearch/search/internal/ContextIndexSearcher.java:174-185]()

**Sources**: [server/src/main/java/org/opensearch/search/query/QueryPhase.java:151-165](), [server/src/main/java/org/opensearch/search/internal/ContextIndexSearcher.java:174-185](), [server/src/main/java/org/opensearch/search/SearchService.java:1100-1120]()

---

