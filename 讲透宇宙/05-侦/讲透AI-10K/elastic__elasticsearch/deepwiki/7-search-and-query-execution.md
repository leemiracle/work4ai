<!-- source: DeepWiki mcp.deepwiki.com · repo elastic/elasticsearch · page 7 Search and Query Execution · fetched 2026-11-19 -->

# Search and Query Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog/154412.yaml](docs/changelog/154412.yaml)
- [docs/changelog/154837.yaml](docs/changelog/154837.yaml)
- [modules/aggregations/src/yamlRestTest/resources/rest-api-spec/test/aggregations/top_hits_nested_metric.yml](modules/aggregations/src/yamlRestTest/resources/rest-api-spec/test/aggregations/top_hits_nested_metric.yml)
- [modules/data-streams/src/test/java/org/elasticsearch/datastreams/TimestampFieldMapperServiceTests.java](modules/data-streams/src/test/java/org/elasticsearch/datastreams/TimestampFieldMapperServiceTests.java)
- [modules/parent-join/src/main/java/org/elasticsearch/join/query/ParentChildInnerHitContextBuilder.java](modules/parent-join/src/main/java/org/elasticsearch/join/query/ParentChildInnerHitContextBuilder.java)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search/310_sequence_numbers_disabled.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/search/310_sequence_numbers_disabled.yml)
- [rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/update/110_seq_no_disabled.yml](rest-api-spec/src/yamlRestTest/resources/rest-api-spec/test/update/110_seq_no_disabled.yml)
- [server/src/internalClusterTest/java/org/elasticsearch/action/bulk/OperationsOnSeqNoDisabledIndicesIT.java](server/src/internalClusterTest/java/org/elasticsearch/action/bulk/OperationsOnSeqNoDisabledIndicesIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/search/SearchTimeoutIT.java](server/src/internalClusterTest/java/org/elasticsearch/search/SearchTimeoutIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/search/aggregations/QueryPhaseForcedTimeoutIT.java](server/src/internalClusterTest/java/org/elasticsearch/search/aggregations/QueryPhaseForcedTimeoutIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/search/functionscore/QueryRescorerIT.java](server/src/internalClusterTest/java/org/elasticsearch/search/functionscore/QueryRescorerIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/search/suggest/SuggesterCircuitBreakerIT.java](server/src/internalClusterTest/java/org/elasticsearch/search/suggest/SuggesterCircuitBreakerIT.java)
- [server/src/main/java/org/elasticsearch/action/ResolvedIndices.java](server/src/main/java/org/elasticsearch/action/ResolvedIndices.java)
- [server/src/main/java/org/elasticsearch/action/admin/indices/validate/query/TransportValidateQueryAction.java](server/src/main/java/org/elasticsearch/action/admin/indices/validate/query/TransportValidateQueryAction.java)
- [server/src/main/java/org/elasticsearch/action/explain/TransportExplainAction.java](server/src/main/java/org/elasticsearch/action/explain/TransportExplainAction.java)
- [server/src/main/java/org/elasticsearch/action/search/AbstractSearchAsyncAction.java](server/src/main/java/org/elasticsearch/action/search/AbstractSearchAsyncAction.java)
- [server/src/main/java/org/elasticsearch/action/search/CanMatchPreFilterSearchPhase.java](server/src/main/java/org/elasticsearch/action/search/CanMatchPreFilterSearchPhase.java)
- [server/src/main/java/org/elasticsearch/action/search/DfsQueryPhase.java](server/src/main/java/org/elasticsearch/action/search/DfsQueryPhase.java)
- [server/src/main/java/org/elasticsearch/action/search/FetchSearchPhase.java](server/src/main/java/org/elasticsearch/action/search/FetchSearchPhase.java)
- [server/src/main/java/org/elasticsearch/action/search/RankFeaturePhase.java](server/src/main/java/org/elasticsearch/action/search/RankFeaturePhase.java)
- [server/src/main/java/org/elasticsearch/action/search/SearchDfsQueryThenFetchAsyncAction.java](server/src/main/java/org/elasticsearch/action/search/SearchDfsQueryThenFetchAsyncAction.java)
- [server/src/main/java/org/elasticsearch/action/search/SearchQueryThenFetchAsyncAction.java](server/src/main/java/org/elasticsearch/action/search/SearchQueryThenFetchAsyncAction.java)
- [server/src/main/java/org/elasticsearch/action/search/SearchShardIterator.java](server/src/main/java/org/elasticsearch/action/search/SearchShardIterator.java)
- [server/src/main/java/org/elasticsearch/action/search/TransportOpenPointInTimeAction.java](server/src/main/java/org/elasticsearch/action/search/TransportOpenPointInTimeAction.java)
- [server/src/main/java/org/elasticsearch/action/search/TransportSearchAction.java](server/src/main/java/org/elasticsearch/action/search/TransportSearchAction.java)
- [server/src/main/java/org/elasticsearch/action/search/TransportSearchShardsAction.java](server/src/main/java/org/elasticsearch/action/search/TransportSearchShardsAction.java)
- [server/src/main/java/org/elasticsearch/index/engine/OCCNotSupportedException.java](server/src/main/java/org/elasticsearch/index/engine/OCCNotSupportedException.java)
- [server/src/main/java/org/elasticsearch/index/engine/UpdateNotSupportedException.java](server/src/main/java/org/elasticsearch/index/engine/UpdateNotSupportedException.java)
- [server/src/main/java/org/elasticsearch/index/query/CoordinatorRewriteContext.java](server/src/main/java/org/elasticsearch/index/query/CoordinatorRewriteContext.java)
- [server/src/main/java/org/elasticsearch/index/query/CoordinatorRewriteContextProvider.java](server/src/main/java/org/elasticsearch/index/query/CoordinatorRewriteContextProvider.java)
- [server/src/main/java/org/elasticsearch/index/query/NestedQueryBuilder.java](server/src/main/java/org/elasticsearch/index/query/NestedQueryBuilder.java)
- [server/src/main/java/org/elasticsearch/index/query/QueryRewriteContext.java](server/src/main/java/org/elasticsearch/index/query/QueryRewriteContext.java)
- [server/src/main/java/org/elasticsearch/index/query/RangeQueryBuilder.java](server/src/main/java/org/elasticsearch/index/query/RangeQueryBuilder.java)
- [server/src/main/java/org/elasticsearch/index/search/NestedHelper.java](server/src/main/java/org/elasticsearch/index/search/NestedHelper.java)
- [server/src/main/java/org/elasticsearch/index/shard/ShardId.java](server/src/main/java/org/elasticsearch/index/shard/ShardId.java)
- [server/src/main/java/org/elasticsearch/index/store/DirectoryMetrics.java](server/src/main/java/org/elasticsearch/index/store/DirectoryMetrics.java)
- [server/src/main/java/org/elasticsearch/indices/DateFieldRangeInfo.java](server/src/main/java/org/elasticsearch/indices/DateFieldRangeInfo.java)
- [server/src/main/java/org/elasticsearch/indices/TimestampFieldMapperService.java](server/src/main/java/org/elasticsearch/indices/TimestampFieldMapperService.java)
- [server/src/main/java/org/elasticsearch/lucene/grouping/SinglePassGroupingCollector.java](server/src/main/java/org/elasticsearch/lucene/grouping/SinglePassGroupingCollector.java)
- [server/src/main/java/org/elasticsearch/lucene/grouping/TopFieldGroups.java](server/src/main/java/org/elasticsearch/lucene/grouping/TopFieldGroups.java)
- [server/src/main/java/org/elasticsearch/search/DefaultSearchContext.java](server/src/main/java/org/elasticsearch/search/DefaultSearchContext.java)
- [server/src/main/java/org/elasticsearch/search/SearchService.java](server/src/main/java/org/elasticsearch/search/SearchService.java)
- [server/src/main/java/org/elasticsearch/search/aggregations/AggregationPhase.java](server/src/main/java/org/elasticsearch/search/aggregations/AggregationPhase.java)
- [server/src/main/java/org/elasticsearch/search/aggregations/AggregatorCollector.java](server/src/main/java/org/elasticsearch/search/aggregations/AggregatorCollector.java)
- [server/src/main/java/org/elasticsearch/search/aggregations/AggregatorCollectorManager.java](server/src/main/java/org/elasticsearch/search/aggregations/AggregatorCollectorManager.java)
- [server/src/main/java/org/elasticsearch/search/aggregations/SearchContextAggregations.java](server/src/main/java/org/elasticsearch/search/aggregations/SearchContextAggregations.java)
- [server/src/main/java/org/elasticsearch/search/aggregations/bucket/terms/StringTermsAggregatorFromFilters.java](server/src/main/java/org/elasticsearch/search/aggregations/bucket/terms/StringTermsAggregatorFromFilters.java)
- [server/src/main/java/org/elasticsearch/search/aggregations/metrics/CardinalityAggregatorFactory.java](server/src/main/java/org/elasticsearch/search/aggregations/metrics/CardinalityAggregatorFactory.java)
- [server/src/main/java/org/elasticsearch/search/aggregations/metrics/TopHitsAggregator.java](server/src/main/java/org/elasticsearch/search/aggregations/metrics/TopHitsAggregator.java)
- [server/src/main/java/org/elasticsearch/search/crossproject/SearchPlanningPhaseResolutionResult.java](server/src/main/java/org/elasticsearch/search/crossproject/SearchPlanningPhaseResolutionResult.java)
- [server/src/main/java/org/elasticsearch/search/dfs/DfsPhase.java](server/src/main/java/org/elasticsearch/search/dfs/DfsPhase.java)
- [server/src/main/java/org/elasticsearch/search/fetch/FetchPhase.java](server/src/main/java/org/elasticsearch/search/fetch/FetchPhase.java)
- [server/src/main/java/org/elasticsearch/search/fetch/FetchPhaseDocsIterator.java](server/src/main/java/org/elasticsearch/search/fetch/FetchPhaseDocsIterator.java)
- [server/src/main/java/org/elasticsearch/search/fetch/StreamingFetchPhaseDocsIterator.java](server/src/main/java/org/elasticsearch/search/fetch/StreamingFetchPhaseDocsIterator.java)
- [server/src/main/java/org/elasticsearch/search/fetch/subphase/InnerHitsContext.java](server/src/main/java/org/elasticsearch/search/fetch/subphase/InnerHitsContext.java)
- [server/src/main/java/org/elasticsearch/search/fetch/subphase/SeqNoPrimaryTermPhase.java](server/src/main/java/org/elasticsearch/search/fetch/subphase/SeqNoPrimaryTermPhase.java)
- [server/src/main/java/org/elasticsearch/search/internal/ContextIndexSearcher.java](server/src/main/java/org/elasticsearch/search/internal/ContextIndexSearcher.java)
- [server/src/main/java/org/elasticsearch/search/internal/FilteredSearchContext.java](server/src/main/java/org/elasticsearch/search/internal/FilteredSearchContext.java)
- [server/src/main/java/org/elasticsearch/search/internal/SearchContext.java](server/src/main/java/org/elasticsearch/search/internal/SearchContext.java)
- [server/src/main/java/org/elasticsearch/search/internal/SubSearchContext.java](server/src/main/java/org/elasticsearch/search/internal/SubSearchContext.java)
- [server/src/main/java/org/elasticsearch/search/query/QueryPhase.java](server/src/main/java/org/elasticsearch/search/query/QueryPhase.java)
- [server/src/main/java/org/elasticsearch/search/query/QueryPhaseCollectorManager.java](server/src/main/java/org/elasticsearch/search/query/QueryPhaseCollectorManager.java)
- [server/src/main/java/org/elasticsearch/search/rank/RankSearchContext.java](server/src/main/java/org/elasticsearch/search/rank/RankSearchContext.java)
- [server/src/main/java/org/elasticsearch/search/rank/feature/RankFeatureShardPhase.java](server/src/main/java/org/elasticsearch/search/rank/feature/RankFeatureShardPhase.java)
- [server/src/main/java/org/elasticsearch/search/rescore/RescorePhase.java](server/src/main/java/org/elasticsearch/search/rescore/RescorePhase.java)
- [server/src/main/java/org/elasticsearch/search/suggest/SuggestPhase.java](server/src/main/java/org/elasticsearch/search/suggest/SuggestPhase.java)
- [server/src/main/java/org/elasticsearch/search/suggest/Suggester.java](server/src/main/java/org/elasticsearch/search/suggest/Suggester.java)
- [server/src/main/java/org/elasticsearch/search/suggest/completion/CompletionSuggester.java](server/src/main/java/org/elasticsearch/search/suggest/completion/CompletionSuggester.java)
- [server/src/main/java/org/elasticsearch/search/suggest/phrase/PhraseSuggester.java](server/src/main/java/org/elasticsearch/search/suggest/phrase/PhraseSuggester.java)
- [server/src/main/java/org/elasticsearch/search/suggest/term/TermSuggester.java](server/src/main/java/org/elasticsearch/search/suggest/term/TermSuggester.java)
- [server/src/main/resources/transport/definitions/referable/occ_not_supported_exception.csv](server/src/main/resources/transport/definitions/referable/occ_not_supported_exception.csv)
- [server/src/test/java/org/elasticsearch/action/search/AbstractSearchAsyncActionTests.java](server/src/test/java/org/elasticsearch/action/search/AbstractSearchAsyncActionTests.java)
- [server/src/test/java/org/elasticsearch/action/search/CanMatchPreFilterSearchPhaseTests.java](server/src/test/java/org/elasticsearch/action/search/CanMatchPreFilterSearchPhaseTests.java)
- [server/src/test/java/org/elasticsearch/action/search/DfsQueryPhaseTests.java](server/src/test/java/org/elasticsearch/action/search/DfsQueryPhaseTests.java)
- [server/src/test/java/org/elasticsearch/action/search/FetchSearchPhaseTests.java](server/src/test/java/org/elasticsearch/action/search/FetchSearchPhaseTests.java)
- [server/src/test/java/org/elasticsearch/action/search/MockSearchPhaseContext.java](server/src/test/java/org/elasticsearch/action/search/MockSearchPhaseContext.java)
- [server/src/test/java/org/elasticsearch/action/search/RankFeaturePhaseTests.java](server/src/test/java/org/elasticsearch/action/search/RankFeaturePhaseTests.java)
- [server/src/test/java/org/elasticsearch/action/search/SearchAsyncActionTests.java](server/src/test/java/org/elasticsearch/action/search/SearchAsyncActionTests.java)
- [server/src/test/java/org/elasticsearch/action/search/SearchQueryThenFetchAsyncActionTests.java](server/src/test/java/org/elasticsearch/action/search/SearchQueryThenFetchAsyncActionTests.java)
- [server/src/test/java/org/elasticsearch/action/search/SearchShardIteratorTests.java](server/src/test/java/org/elasticsearch/action/search/SearchShardIteratorTests.java)
- [server/src/test/java/org/elasticsearch/action/search/TransportSearchActionTests.java](server/src/test/java/org/elasticsearch/action/search/TransportSearchActionTests.java)
- [server/src/test/java/org/elasticsearch/index/query/InnerHitContextBuilderCircuitBreakerTests.java](server/src/test/java/org/elasticsearch/index/query/InnerHitContextBuilderCircuitBreakerTests.java)
- [server/src/test/java/org/elasticsearch/index/query/NestedQueryBuilderTests.java](server/src/test/java/org/elasticsearch/index/query/NestedQueryBuilderTests.java)
- [server/src/test/java/org/elasticsearch/index/query/QueryRewriteContextTests.java](server/src/test/java/org/elasticsearch/index/query/QueryRewriteContextTests.java)
- [server/src/test/java/org/elasticsearch/index/search/NestedHelperTests.java](server/src/test/java/org/elasticsearch/index/search/NestedHelperTests.java)
- [server/src/test/java/org/elasticsearch/index/store/DirectoryMetricsTests.java](server/src/test/java/org/elasticsearch/index/store/DirectoryMetricsTests.java)
- [server/src/test/java/org/elasticsearch/search/DefaultSearchContextTests.java](server/src/test/java/org/elasticsearch/search/DefaultSearchContextTests.java)
- [server/src/test/java/org/elasticsearch/search/SearchServiceSingleNodeTests.java](server/src/test/java/org/elasticsearch/search/SearchServiceSingleNodeTests.java)
- [server/src/test/java/org/elasticsearch/search/SearchServiceTests.java](server/src/test/java/org/elasticsearch/search/SearchServiceTests.java)
- [server/src/test/java/org/elasticsearch/search/dfs/DfsPhaseTests.java](server/src/test/java/org/elasticsearch/search/dfs/DfsPhaseTests.java)
- [server/src/test/java/org/elasticsearch/search/dfs/DfsPhaseTimeoutTests.java](server/src/test/java/org/elasticsearch/search/dfs/DfsPhaseTimeoutTests.java)
- [server/src/test/java/org/elasticsearch/search/fetch/FetchPhaseDocsIteratorTests.java](server/src/test/java/org/elasticsearch/search/fetch/FetchPhaseDocsIteratorTests.java)
- [server/src/test/java/org/elasticsearch/search/internal/ContextIndexSearcherTests.java](server/src/test/java/org/elasticsearch/search/internal/ContextIndexSearcherTests.java)
- [server/src/test/java/org/elasticsearch/search/query/QueryPhaseTests.java](server/src/test/java/org/elasticsearch/search/query/QueryPhaseTests.java)
- [server/src/test/java/org/elasticsearch/search/query/QueryPhaseTimeoutTests.java](server/src/test/java/org/elasticsearch/search/query/QueryPhaseTimeoutTests.java)
- [server/src/test/java/org/elasticsearch/search/rank/RankFeatureShardPhaseTests.java](server/src/test/java/org/elasticsearch/search/rank/RankFeatureShardPhaseTests.java)
- [server/src/test/java/org/elasticsearch/search/suggest/phrase/PhraseSuggesterCircuitBreakerTests.java](server/src/test/java/org/elasticsearch/search/suggest/phrase/PhraseSuggesterCircuitBreakerTests.java)
- [test/framework/src/main/java/org/elasticsearch/search/aggregations/AggregatorTestCase.java](test/framework/src/main/java/org/elasticsearch/search/aggregations/AggregatorTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/test/AbstractBuilderTestCase.java](test/framework/src/main/java/org/elasticsearch/test/AbstractBuilderTestCase.java)
- [test/framework/src/main/java/org/elasticsearch/test/TestSearchContext.java](test/framework/src/main/java/org/elasticsearch/test/TestSearchContext.java)
- [x-pack/plugin/esql/qa/server/multi-node/src/javaRestTest/java/org/elasticsearch/xpack/esql/qa/multi_node/FlattenedConflictsIT.java](x-pack/plugin/esql/qa/server/multi-node/src/javaRestTest/java/org/elasticsearch/xpack/esql/qa/multi_node/FlattenedConflictsIT.java)
- [x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/enrich/ExpressionQueryListCircuitBreakerTests.java](x-pack/plugin/esql/src/test/java/org/elasticsearch/xpack/esql/enrich/ExpressionQueryListCircuitBreakerTests.java)
- [x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/70_semantic_text_exists_query.yml](x-pack/plugin/inference/src/yamlRestTest/resources/rest-api-spec/test/inference/70_semantic_text_exists_query.yml)
- [x-pack/plugin/searchable-snapshots/src/internalClusterTest/java/org/elasticsearch/xpack/searchablesnapshots/SearchableSnapshotsCanMatchOnCoordinatorIntegTests.java](x-pack/plugin/searchable-snapshots/src/internalClusterTest/java/org/elasticsearch/xpack/searchablesnapshots/SearchableSnapshotsCanMatchOnCoordinatorIntegTests.java)
- [x-pack/plugin/security/qa/multi-cluster/src/javaRestTest/java/org/elasticsearch/xpack/remotecluster/RemoteClusterWithoutSecurityFailureStoreRestIT.java](x-pack/plugin/security/qa/multi-cluster/src/javaRestTest/java/org/elasticsearch/xpack/remotecluster/RemoteClusterWithoutSecurityFailureStoreRestIT.java)
- [x-pack/plugin/security/src/internalClusterTest/java/org/elasticsearch/xpack/security/authz/SecuritySearchOperationListenerTests.java](x-pack/plugin/security/src/internalClusterTest/java/org/elasticsearch/xpack/security/authz/SecuritySearchOperationListenerTests.java)

</details>



Elasticsearch executes search requests using a distributed, multi-phase protocol designed to efficiently query data across multiple shards and nodes. The execution flow begins at the REST layer, proceeds to a coordinating node that manages the search lifecycle, and culminates in parallel execution on individual shards.

## Search Request Lifecycle

A search request typically follows a two-phase (Query-then-Fetch) or three-phase (DFS-Query-then-Fetch) pattern. The coordinating node is responsible for shard resolution, request fan-out, and final result merging.

### Coordinating Node Execution
When a `SearchRequest` arrives, `TransportSearchAction` acts as the primary entry point [server/src/main/java/org/elasticsearch/action/search/TransportSearchAction.java:113-115](). It resolves the target indices and shards using `ResolvedIndices` [server/src/main/java/org/elasticsearch/action/search/TransportSearchAction.java:139-145]().

The coordinator then initiates a search phase, typically starting with `QueryPhase` or a pre-filtering phase to prune shards that cannot match the query via `CanMatchPreFilterSearchPhase` [server/src/main/java/org/elasticsearch/search/SearchService.java:102-138](). The asynchronous logic for fanning out to shards is encapsulated in `AbstractSearchAsyncAction` [server/src/main/java/org/elasticsearch/action/search/AbstractSearchAsyncAction.java:79-100]().

### Shard-Level Execution
On each shard, `SearchService` manages the execution context [server/src/main/java/org/elasticsearch/search/SearchService.java:11-30](). It creates a `SearchContext` (typically `DefaultSearchContext`) which holds the Lucene `IndexSearcher` and state required across phases [server/src/main/java/org/elasticsearch/search/DefaultSearchContext.java:107-116](). Shard-level search operations use a `ContextIndexSearcher`, a context-aware extension of Lucene's `IndexSearcher` that supports features like query profiling and circuit breaking [server/src/main/java/org/elasticsearch/search/internal/ContextIndexSearcher.java:64-85]().

### Search Execution Flow
| Component | Responsibility |
| :--- | :--- |
| `TransportSearchAction` | Coordinates the multi-phase search process across the cluster [server/src/main/java/org/elasticsearch/action/search/TransportSearchAction.java:113](). |
| `SearchService` | Entry point for shard-level search operations, managing `SearchContext` lifecycle [server/src/main/java/org/elasticsearch/search/SearchService.java:11](). |
| `SearchContext` | Holds the state (searcher, query, results) for a specific shard request [server/src/main/java/org/elasticsearch/search/internal/SearchContext.java:1](). |
| `QueryPhase` | Executes the Lucene query and populates `QuerySearchResult` with top doc IDs [server/src/main/java/org/elasticsearch/search/query/QueryPhase.java:1](). |
| `FetchPhase` | Retrieves the actual document `_source` and fields for the top hits [server/src/main/java/org/elasticsearch/search/fetch/FetchPhase.java:1](). |

For a detailed breakdown of the internal classes and the asynchronous phase state machine, see **[Search Request Pipeline](#7.1)**.

Sources: [server/src/main/java/org/elasticsearch/action/search/TransportSearchAction.java](), [server/src/main/java/org/elasticsearch/search/SearchService.java](), [server/src/main/java/org/elasticsearch/action/search/AbstractSearchAsyncAction.java](), [server/src/main/java/org/elasticsearch/search/internal/ContextIndexSearcher.java]().

## The Multi-Phase Protocol

Elasticsearch uses specific phases to minimize data transfer across the network:

1.  **DFS Phase (Optional):** Gathers global term frequencies via `DfsPhase` to improve scoring accuracy [server/src/main/java/org/elasticsearch/search/dfs/DfsPhase.java:1]().
2.  **Query Phase:** Shards return their local top document IDs and scores to the coordinator. This is managed by actions like `SearchQueryThenFetchAsyncAction` [server/src/main/java/org/elasticsearch/action/search/SearchQueryThenFetchAsyncAction.java:84]().
3.  **Fetch Phase:** The coordinator identifies the global top hits and requests only those specific documents from their respective shards via `FetchSearchPhase` [server/src/main/java/org/elasticsearch/action/search/FetchSearchPhase.java:1]().

### Query and Fetch Interactions
`FetchPhase` supports both traditional in-memory fetching and a streaming mode to reduce peak memory usage on the shard [server/src/main/java/org/elasticsearch/search/fetch/FetchPhase.java:74-83](). It iterates through document IDs and uses sub-phases to retrieve fields, doc values, and highlights [server/src/main/java/org/elasticsearch/search/DefaultSearchContext.java:134-138]().

**Search Request Component Interaction**
```mermaid
graph TD
    subgraph CoordinatingNode ["Coordinating Node"]
        TSA["TransportSearchAction"]
        SQTFAA["SearchQueryThenFetchAsyncAction"]
        SPC["SearchPhaseController"]
    end

    subgraph DataNode ["Data Node (Shard)"]
        SS["SearchService"]
        DSC["DefaultSearchContext"]
        QP["QueryPhase"]
        FP["FetchPhase"]
        CIS["ContextIndexSearcher"]
    end

    TSA -->|"1. Shard Resolution"| TSA
    TSA -->|"2. execute()"| SQTFAA
    SQTFAA -->|"3. ShardSearchRequest"| SS
    SS --> DSC
    DSC --> QP
    QP --> CIS
    QP -->|"4. QuerySearchResult"| SQTFAA
    SQTFAA --> SPC
    SPC -->|"5. Global Sort/Merge"| SQTFAA
    SQTFAA -->|"6. ShardFetchRequest"| SS
    SS --> FP
    FP -->|"7. FetchSearchResult"| SQTFAA
    SQTFAA -->|"8. SearchResponse"| TSA
```
Sources: [server/src/main/java/org/elasticsearch/action/search/TransportSearchAction.java](), [server/src/main/java/org/elasticsearch/action/search/SearchQueryThenFetchAsyncAction.java](), [server/src/main/java/org/elasticsearch/search/SearchService.java](), [server/src/main/java/org/elasticsearch/search/DefaultSearchContext.java]().

## Aggregations and Special Queries

Beyond simple document retrieval, Elasticsearch supports complex data analytics via the Aggregations framework. Aggregations are executed during the `QueryPhase` using `AggregationPhase` to collect metrics or build buckets based on matching documents [server/src/main/java/org/elasticsearch/search/aggregations/AggregationPhase.java:1]().

Specialized search capabilities include:
*   **kNN Search:** Vector-based similarity search integrated via `KnnSearchBuilder` [server/src/test/java/org/elasticsearch/action/search/TransportSearchActionTests.java:98]().
*   **Point in Time (PIT):** Managed via `TransportOpenPointInTimeAction`, providing a consistent view of data across multiple requests [server/src/main/java/org/elasticsearch/action/search/TransportOpenPointInTimeAction.java:79]().
*   **Query Rewriting:** The `QueryRewriteContext` allows `QueryBuilder` instances to simplify themselves before execution [server/src/main/java/org/elasticsearch/index/query/QueryRewriteContext.java:66]().

For details on these features, see **[Aggregations and Specialized Queries](#7.2)**.

## System Entity Mapping

This diagram associates high-level search concepts with their corresponding implementation classes.

**Search Entity to Code Mapping**
```mermaid
classDiagram
    class SearchRequest {
        +SearchSourceBuilder source
        +IndicesOptions indicesOptions
    }
    class TransportSearchAction {
        +doExecute(Task, SearchRequest)
    }
    class AbstractSearchAsyncAction {
        +executePhaseOnShard()
        +onShardFailure()
    }
    class SearchService {
        +executeQueryPhase(ShardSearchRequest)
        +executeFetchPhase(ShardFetchRequest)
    }
    class DefaultSearchContext {
        +ContextIndexSearcher searcher
        +QuerySearchResult queryResult
        +FetchSearchResult fetchResult
    }
    class ContextIndexSearcher {
        +slices(leaves)
        +setProfiler(QueryProfiler)
    }

    SearchRequest --> TransportSearchAction : "REST Entry"
    TransportSearchAction --> AbstractSearchAsyncAction : "Phase Management"
    AbstractSearchAsyncAction --> SearchService : "Transport Layer"
    SearchService --> DefaultSearchContext : "Shard Context"
    DefaultSearchContext --> ContextIndexSearcher : "Lucene Searcher"
```
Sources: [server/src/main/java/org/elasticsearch/action/search/TransportSearchAction.java](), [server/src/main/java/org/elasticsearch/action/search/AbstractSearchAsyncAction.java](), [server/src/main/java/org/elasticsearch/search/SearchService.java](), [server/src/main/java/org/elasticsearch/search/DefaultSearchContext.java](), [server/src/main/java/org/elasticsearch/search/internal/ContextIndexSearcher.java]().

## Related Subsystems

*   **[Search Request Pipeline](#7.1)** — Deep dive into `TransportSearchAction`, `SearchPhaseController`, and the asynchronous phase logic.
*   **[Aggregations and Specialized Queries](#7.2)** — Details on the `AggregationPhase`, kNN retrievers, and the Search DSL.
*   **[Index Shards and Storage Engine](#4.1)** — How the `IndexShard` and Lucene `IndexSearcher` provide the underlying data for queries.
*   **[ESQL Query Processing](#5)** — A separate, specialized execution engine for the Elasticsearch Query Language.

---

