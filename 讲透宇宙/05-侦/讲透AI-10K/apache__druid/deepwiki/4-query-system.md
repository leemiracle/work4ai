<!-- source: DeepWiki mcp.deepwiki.com · repo apache/druid · page 4 Query System · fetched 2026-11-19 -->

# Query System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/test/java/org/apache/druid/benchmark/SinkQuerySegmentWalkerBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/SinkQuerySegmentWalkerBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/CachingClusteredClientBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/CachingClusteredClientBenchmark.java)
- [docs/api-reference/dynamic-configuration-api.md](docs/api-reference/dynamic-configuration-api.md)
- [docs/querying/datasource.md](docs/querying/datasource.md)
- [docs/querying/query-context-reference.md](docs/querying/query-context-reference.md)
- [docs/querying/query-context.md](docs/querying/query-context.md)
- [docs/querying/sql.md](docs/querying/sql.md)
- [docs/tutorials/tutorial-unnest-arrays.md](docs/tutorials/tutorial-unnest-arrays.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/server/EmbeddedBrokerDynamicConfigTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/server/EmbeddedBrokerDynamicConfigTest.java)
- [extensions-contrib/moving-average-query/src/test/java/org/apache/druid/query/movingaverage/MovingAverageQueryTest.java](extensions-contrib/moving-average-query/src/test/java/org/apache/druid/query/movingaverage/MovingAverageQueryTest.java)
- [processing/src/main/java/org/apache/druid/query/BaseQuery.java](processing/src/main/java/org/apache/druid/query/BaseQuery.java)
- [processing/src/main/java/org/apache/druid/query/Query.java](processing/src/main/java/org/apache/druid/query/Query.java)
- [processing/src/main/java/org/apache/druid/query/QueryContext.java](processing/src/main/java/org/apache/druid/query/QueryContext.java)
- [processing/src/main/java/org/apache/druid/query/QueryContexts.java](processing/src/main/java/org/apache/druid/query/QueryContexts.java)
- [processing/src/main/java/org/apache/druid/query/search/SearchQuery.java](processing/src/main/java/org/apache/druid/query/search/SearchQuery.java)
- [processing/src/main/java/org/apache/druid/query/select/SelectQuery.java](processing/src/main/java/org/apache/druid/query/select/SelectQuery.java)
- [processing/src/main/java/org/apache/druid/query/spec/SpecificSegmentQueryRunner.java](processing/src/main/java/org/apache/druid/query/spec/SpecificSegmentQueryRunner.java)
- [processing/src/test/java/org/apache/druid/query/QueryContextTest.java](processing/src/test/java/org/apache/druid/query/QueryContextTest.java)
- [processing/src/test/java/org/apache/druid/query/QueryContextsTest.java](processing/src/test/java/org/apache/druid/query/QueryContextsTest.java)
- [processing/src/test/java/org/apache/druid/query/spec/SpecificSegmentQueryRunnerTest.java](processing/src/test/java/org/apache/druid/query/spec/SpecificSegmentQueryRunnerTest.java)
- [server/src/main/java/org/apache/druid/client/CachingClusteredClient.java](server/src/main/java/org/apache/druid/client/CachingClusteredClient.java)
- [server/src/main/java/org/apache/druid/server/BrokerQueryResource.java](server/src/main/java/org/apache/druid/server/BrokerQueryResource.java)
- [server/src/main/java/org/apache/druid/server/ClientQuerySegmentWalker.java](server/src/main/java/org/apache/druid/server/ClientQuerySegmentWalker.java)
- [server/src/main/java/org/apache/druid/server/DefaultQueryBlocklistRule.java](server/src/main/java/org/apache/druid/server/DefaultQueryBlocklistRule.java)
- [server/src/main/java/org/apache/druid/server/QueryBlocklistRule.java](server/src/main/java/org/apache/druid/server/QueryBlocklistRule.java)
- [server/src/main/java/org/apache/druid/server/QueryLifecycle.java](server/src/main/java/org/apache/druid/server/QueryLifecycle.java)
- [server/src/main/java/org/apache/druid/server/QueryLifecycleFactory.java](server/src/main/java/org/apache/druid/server/QueryLifecycleFactory.java)
- [server/src/main/java/org/apache/druid/server/QueryResource.java](server/src/main/java/org/apache/druid/server/QueryResource.java)
- [server/src/main/java/org/apache/druid/server/QueryResourceQueryResultPusherFactory.java](server/src/main/java/org/apache/druid/server/QueryResourceQueryResultPusherFactory.java)
- [server/src/main/java/org/apache/druid/server/QueryResultPusher.java](server/src/main/java/org/apache/druid/server/QueryResultPusher.java)
- [server/src/main/java/org/apache/druid/server/QueryScheduler.java](server/src/main/java/org/apache/druid/server/QueryScheduler.java)
- [server/src/main/java/org/apache/druid/server/QuerySchedulerConfig.java](server/src/main/java/org/apache/druid/server/QuerySchedulerConfig.java)
- [server/src/main/java/org/apache/druid/server/QuerySchedulerProvider.java](server/src/main/java/org/apache/druid/server/QuerySchedulerProvider.java)
- [server/src/main/java/org/apache/druid/server/ResourceIOReaderWriterFactory.java](server/src/main/java/org/apache/druid/server/ResourceIOReaderWriterFactory.java)
- [server/src/main/java/org/apache/druid/server/broker/BrokerDynamicConfig.java](server/src/main/java/org/apache/druid/server/broker/BrokerDynamicConfig.java)
- [server/src/main/java/org/apache/druid/server/broker/PerSegmentTimeoutConfig.java](server/src/main/java/org/apache/druid/server/broker/PerSegmentTimeoutConfig.java)
- [server/src/test/java/org/apache/druid/client/CachingClusteredClientFunctionalityTest.java](server/src/test/java/org/apache/druid/client/CachingClusteredClientFunctionalityTest.java)
- [server/src/test/java/org/apache/druid/client/CachingClusteredClientPerfTest.java](server/src/test/java/org/apache/druid/client/CachingClusteredClientPerfTest.java)
- [server/src/test/java/org/apache/druid/client/CachingClusteredClientTest.java](server/src/test/java/org/apache/druid/client/CachingClusteredClientTest.java)
- [server/src/test/java/org/apache/druid/server/ClientQuerySegmentWalkerTest.java](server/src/test/java/org/apache/druid/server/ClientQuerySegmentWalkerTest.java)
- [server/src/test/java/org/apache/druid/server/PerSegmentTimeoutInjectionTest.java](server/src/test/java/org/apache/druid/server/PerSegmentTimeoutInjectionTest.java)
- [server/src/test/java/org/apache/druid/server/QueryBlocklistRuleTest.java](server/src/test/java/org/apache/druid/server/QueryBlocklistRuleTest.java)
- [server/src/test/java/org/apache/druid/server/QueryLifecycleTest.java](server/src/test/java/org/apache/druid/server/QueryLifecycleTest.java)
- [server/src/test/java/org/apache/druid/server/QueryResourceTest.java](server/src/test/java/org/apache/druid/server/QueryResourceTest.java)
- [server/src/test/java/org/apache/druid/server/QueryResultPusherTest.java](server/src/test/java/org/apache/druid/server/QueryResultPusherTest.java)
- [server/src/test/java/org/apache/druid/server/QuerySchedulerTest.java](server/src/test/java/org/apache/druid/server/QuerySchedulerTest.java)
- [server/src/test/java/org/apache/druid/server/QueryStackTests.java](server/src/test/java/org/apache/druid/server/QueryStackTests.java)
- [server/src/test/java/org/apache/druid/server/broker/BrokerDynamicConfigTest.java](server/src/test/java/org/apache/druid/server/broker/BrokerDynamicConfigTest.java)
- [server/src/test/java/org/apache/druid/server/broker/PerSegmentTimeoutConfigTest.java](server/src/test/java/org/apache/druid/server/broker/PerSegmentTimeoutConfigTest.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/DruidLiteral.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/DruidLiteral.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ScalarInArrayOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ScalarInArrayOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/TimeArithmeticOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/TimeArithmeticOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/Calcites.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/Calcites.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerConfig.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerConfig.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidCorrelateUnnestRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidCorrelateUnnestRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidJoinQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidJoinQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidOuterQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidOuterQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionDataSourceRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionDataSourceRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/PartialDruidQuery.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/PartialDruidQuery.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidJoinRule.java](sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidJoinRule.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidRules.java](sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidRules.java)
- [sql/src/main/java/org/apache/druid/sql/http/SqlResource.java](sql/src/main/java/org/apache/druid/sql/http/SqlResource.java)
- [sql/src/main/java/org/apache/druid/sql/http/SqlResourceQueryResultPusher.java](sql/src/main/java/org/apache/druid/sql/http/SqlResourceQueryResultPusher.java)
- [sql/src/main/java/org/apache/druid/sql/http/SqlResourceQueryResultPusherFactory.java](sql/src/main/java/org/apache/druid/sql/http/SqlResourceQueryResultPusherFactory.java)
- [sql/src/test/java/org/apache/druid/sql/avatica/DruidAvaticaHandlerTest.java](sql/src/test/java/org/apache/druid/sql/avatica/DruidAvaticaHandlerTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteSelectQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteSelectQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/expression/DruidExpressionTest.java](sql/src/test/java/org/apache/druid/sql/calcite/expression/DruidExpressionTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionsTest.java](sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionsTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/planner/CalcitesTest.java](sql/src/test/java/org/apache/druid/sql/calcite/planner/CalcitesTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/rule/DruidJoinRuleTest.java](sql/src/test/java/org/apache/druid/sql/calcite/rule/DruidJoinRuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/util/CalciteTests.java](sql/src/test/java/org/apache/druid/sql/calcite/util/CalciteTests.java)
- [sql/src/test/java/org/apache/druid/sql/http/SqlResourceTest.java](sql/src/test/java/org/apache/druid/sql/http/SqlResourceTest.java)
- [web-console/src/dialogs/broker-dynamic-config-dialog/broker-dynamic-config-completions.ts](web-console/src/dialogs/broker-dynamic-config-dialog/broker-dynamic-config-completions.ts)
- [web-console/src/dialogs/edit-context-dialog/query-context-completions.ts](web-console/src/dialogs/edit-context-dialog/query-context-completions.ts)
- [web-console/src/druid-models/broker-dynamic-config/broker-dynamic-config.tsx](web-console/src/druid-models/broker-dynamic-config/broker-dynamic-config.tsx)

</details>



The Query System is the set of components responsible for parsing, planning, and executing analytic queries in Druid. It supports two primary interfaces: **Druid SQL** (powered by Apache Calcite) and **Native JSON Queries**. Both paths converge into a unified execution pipeline that distributes work across the cluster.

## Query Lifecycle and Orchestration

The lifecycle of a query is managed by the `QueryLifecycle` class, which ensures a query progresses through initialization, authorization, execution, and logging in a strict order [[server/src/main/java/org/apache/druid/server/QueryLifecycle.java:77-85]]().

### Query Execution Flow
The following diagram bridges the high-level request path to the specific code entities responsible for processing.

```mermaid
graph TD
    subgraph "Entry Points"
        QR["QueryResource (Native)"]
        SR["SqlResource (SQL)"]
        AH["DruidAvaticaHandler (JDBC)"]
    end

    subgraph "Orchestration & Planning"
        QL["QueryLifecycle"]
        DP["DruidPlanner"]
        QS["QueryScheduler"]
    end

    subgraph "Execution & Distribution"
        CQSW["ClientQuerySegmentWalker"]
        CCC["CachingClusteredClient"]
        LQSW["LocalQuerySegmentWalker"]
    end

    QR -- "JSON Query" --> QL
    SR -- "SQL String" --> DP
    AH -- "JDBC/Avatica" --> DP
    DP -- "DruidQuery" --> QL
    QL -- "Priority/Laning" --> QS
    QS -- "run()" --> CQSW
    CQSW -- "Remote Segments" --> CCC
    CQSW -- "Local/Global" --> LQSW
```

- **`QueryResource`**: The REST endpoint for native JSON queries at `/druid/v2/` [[server/src/main/java/org/apache/druid/server/QueryResource.java:69-70]]().
- **`SqlResource`**: The REST endpoint for SQL queries at `/druid/v2/sql/` [[sql/src/main/java/org/apache/druid/sql/http/SqlResource.java:1-50]]().
- **`DruidAvaticaHandler`**: Implements the Avatica-based JDBC implementation for Druid SQL [[sql/src/test/java/org/apache/druid/sql/avatica/DruidAvaticaHandlerTest.java:147-150]]().
- **`QueryScheduler`**: Handles query prioritization, laning (resource isolation), and cancellation [[server/src/main/java/org/apache/druid/server/QueryScheduler.java:1-100]]().
- **`ClientQuerySegmentWalker`**: The primary query handler on the Broker. It decides whether to run a query on the cluster, locally, or to inline subqueries [[server/src/main/java/org/apache/druid/server/ClientQuerySegmentWalker.java:91-99]]().

Sources: `QueryLifecycle.java`, `QueryResource.java`, `SqlResource.java`, `DruidAvaticaHandlerTest.java`, `ClientQuerySegmentWalker.java`

## Query Context and Configuration

Query behavior is heavily influenced by the **Query Context**, a map of key-value pairs that provide fine-grained control over execution [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:42-43]]().

| Parameter | Key Constant | Description |
|:---|:---|:---|
| **Priority** | `PRIORITY_KEY` | Sets query priority for the `QueryScheduler` [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:45]](). |
| **Timeout** | `TIMEOUT_KEY` | Total query execution timeout [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:47]](). |
| **Vectorize** | `VECTORIZE_KEY` | Enables vectorized execution for supported engines [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:56]](). |
| **Subquery Limit**| `MAX_SUBQUERY_ROWS_KEY` | Guardrail for subquery result sizes [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:59]](). |
| **Parallel Merge**| `BROKER_PARALLEL_MERGE_KEY` | Enables multi-threaded result merging on the Broker [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:52]](). |
| **SQL Time Zone** | `sqlTimeZone` | Configures the time zone for SQL planning and analysis [[docs/querying/query-context.md:73]](). |

For a full guide on using these, see the [Query Context Reference](docs/querying/query-context.md).

Sources: `QueryContexts.java`, `query-context.md`

## Sub-System Details

The Query System is divided into several specialized functional areas:

### [SQL Query Processing](#4.1)
Druid integrates **Apache Calcite** to provide a SQL layer [[docs/querying/sql.md:31-33]](). The `DruidPlanner` translates SQL into a `DruidQuery` object, which encapsulates the native query and its output signature [[sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:126-155]](). The `DruidOperatorTable` maps SQL operators to Druid-specific implementations [[sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java:21-30]]().
For details, see [SQL Query Processing](#4.1).

### [System Schema and Metadata Tables](#4.2)
Druid exposes cluster state (segments, tasks, servers) through the `sys` schema [[sql/src/test/java/org/apache/druid/sql/calcite/util/CalciteTests.java:91]](). This allows users to query operational metadata using standard SQL from the `INFORMATION_SCHEMA` or `sys` schemas [[docs/querying/sql.md:84-85]]().
For details, see [System Schema and Metadata Tables](#4.2).

### [Native Query Types](#4.3)
Native queries are JSON-based and map directly to Druid's internal execution engines. Key types include:
- **GroupByQuery**: General purpose multi-dimensional grouping [[sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:68]]().
- **ScanQuery**: Streaming retrieval of raw rows [[sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:80]]().
- **TimeseriesQuery**: Optimized time-bucketed aggregations [[sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:83]]().
- **TopNQuery**: Approximate ordered results for high-cardinality dimensions [[sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:88]]().
For details, see [Native Query Types](#4.3).

### [Segment Storage and Loading](#4.4)
Queries execute against **Segments**. This sub-system manages how segments are fetched from deep storage and cached on nodes. The `TimelineServerView` is used to track segment availability across the cluster [[server/src/main/java/org/apache/druid/client/CachingClusteredClient.java:116-120]]().
For details, see [Segment Storage and Loading](#4.4).

### [Expressions, Functions, and Filters](#4.5)
The query system supports a rich set of scalar functions and filters. `DruidExpression` represents the logic for these transformations [[sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:97]](). Support includes array functions [[sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java:125-130]]() and complex join conditions [[sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java:133-136]]().
For details, see [Expressions, Functions, and Filters](#4.5).

## Result Merging and Distribution

The `CachingClusteredClient` is responsible for fanning out queries to the relevant data nodes (Historicals and Realtime tasks). Results are merged back on the Broker, potentially using a `ForkJoinPool` for parallel merging if `enableParallelMerge` is enabled in the query context [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:52]]().

### Distribution Component Mapping
```mermaid
graph LR
    subgraph "Broker"
        CCC["CachingClusteredClient"]
        PM["ParallelMerge (Optional)"]
    end

    subgraph "Data Nodes"
        HIST["Historical Node"]
        RT["Real-time Task"]
    end

    CCC -- "QueryRequest" --> HIST
    CCC -- "QueryRequest" --> RT
    HIST -- "Result Frames" --> PM
    RT -- "Result Frames" --> PM
    PM -- "Final Result" --> User
```

Sources: `CachingClusteredClient.java`, `QueryContexts.java`, `DruidQuery.java`

---

