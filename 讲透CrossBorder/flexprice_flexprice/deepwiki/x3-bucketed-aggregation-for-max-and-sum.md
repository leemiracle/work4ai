<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Bucketed Aggregation for MAX and SUM · fetched 2026-11-17 -->

# Bucketed Aggregation for MAX and SUM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/meter-usage-analytics-flow.md](docs/meter-usage-analytics-flow.md)
- [internal/api/dto/meter_usage.go](internal/api/dto/meter_usage.go)
- [internal/domain/events/aggregator.go](internal/domain/events/aggregator.go)
- [internal/domain/events/meter_usage.go](internal/domain/events/meter_usage.go)
- [internal/domain/events/models.go](internal/domain/events/models.go)
- [internal/ee/service/analytics_discount.go](internal/ee/service/analytics_discount.go)
- [internal/ee/service/analytics_discount_test.go](internal/ee/service/analytics_discount_test.go)
- [internal/ee/service/billing_coupon_period_test.go](internal/ee/service/billing_coupon_period_test.go)
- [internal/ee/service/coupon_selection.go](internal/ee/service/coupon_selection.go)
- [internal/ee/service/coupon_selection_test.go](internal/ee/service/coupon_selection_test.go)
- [internal/ee/service/meter_usage.go](internal/ee/service/meter_usage.go)
- [internal/ee/service/meter_usage_discount_test.go](internal/ee/service/meter_usage_discount_test.go)
- [internal/ee/service/meter_usage_test.go](internal/ee/service/meter_usage_test.go)
- [internal/repository/clickhouse/aggregators_test.go](internal/repository/clickhouse/aggregators_test.go)
- [internal/repository/clickhouse/group_by_property_validation_test.go](internal/repository/clickhouse/group_by_property_validation_test.go)
- [internal/repository/clickhouse/meter_usage.go](internal/repository/clickhouse/meter_usage.go)
- [internal/repository/clickhouse/meter_usage_aggregators.go](internal/repository/clickhouse/meter_usage_aggregators.go)
- [internal/repository/clickhouse/meter_usage_query_builder.go](internal/repository/clickhouse/meter_usage_query_builder.go)
- [internal/repository/clickhouse/processed_event.go](internal/repository/clickhouse/processed_event.go)
- [internal/repository/clickhouse/validation.go](internal/repository/clickhouse/validation.go)
- [internal/testutil/inmemory_meter_usage_store.go](internal/testutil/inmemory_meter_usage_store.go)
- [internal/types/basemodel.go](internal/types/basemodel.go)
- [internal/types/window_size.go](internal/types/window_size.go)

</details>



## Purpose and Scope

This page describes how the usage tracking system performs **bucketed aggregation** for meters configured with `MAX` and `SUM` aggregation types, and how event deduplication works via `unique_hash`. It covers the data structures, the dispatch logic in analytics queries, the ClickHouse query strategy for the `meter_usage` table, and the implementation of specialized bucketed analytics methods.

For the overall feature usage tracking pipeline (event ingestion and meter matching), see [4.3.1](). For general aggregation types and how they apply across the metering system, see [4.2.1]().

Sources: [internal/domain/events/meter_usage.go:1-65](), [internal/repository/clickhouse/meter_usage.go:137-169]()

---

## Background: Why Bucketed Aggregation?

Standard usage metering accumulates all events in a billing period with a single `SUM(qty_total)`. This is correct for counting discrete events (e.g., API calls). However, some meters measure values that represent **gauge-style snapshots**:

- A `MAX` meter might measure peak concurrent connections. Each event emits a current count. The correct total is: for each time bucket, take `MAX` of readings; then compute the final aggregate across those bucket maxima.
- A `SUM` meter with a bucket might measure total bytes transferred per hour. Events within a bucket should be aggregated before being rolled up across the full period.

Without bucketing, these meters would produce incorrect results because a simple `MAX(qty_total)` or `SUM(qty_total)` over all raw events ignores the intended bucket boundary. The meter definition carries a `BucketSize` (a `WindowSize`, e.g. `HOUR`) which signals that this two-level aggregation is required [internal/domain/events/models.go:113-130]().

Sources: [internal/domain/events/models.go:113-130]()

---

## Key Data Structures

### `Meter` Aggregation Configuration
The `Aggregation` struct within the `Meter` domain model defines how events are transformed into usage.

| Field | Type | Description |
|---|---|---|
| `Type` | `types.AggregationType` | The strategy (e.g., `MAX`, `SUM`, `COUNT_UNIQUE`) [internal/domain/events/meter_usage.go:48-48]() |
| `BucketSize` | `types.WindowSize` | Defines the size of time windows for sub-aggregation [internal/domain/events/models.go:115-116]() |

### `MeterUsage` Model
The system maintains records in ClickHouse. `MeterUsage` represents meter-level records that include the pre-extracted quantity and a deduplication hash.

| Field | Type | Description |
|---|---|---|
| `MeterID` | `string` | The matched meter for this event [internal/domain/events/meter_usage.go:18-19]() |
| `QtyTotal` | `decimal.Decimal` | The extracted quantity based on meter aggregation config [internal/domain/events/meter_usage.go:21-22]() |
| `UniqueHash` | `string` | Dedup hash (populated for `COUNT_UNIQUE`, event_name:event_id otherwise) [internal/domain/events/meter_usage.go:24-25]()

Sources: [internal/domain/events/meter_usage.go:11-26](), [internal/domain/events/models.go:113-130]()

---

## Deduplication via `unique_hash`

Every `MeterUsage` row stored in ClickHouse carries a `unique_hash` column [internal/domain/events/meter_usage.go:24-25](). For `COUNT_UNIQUE` aggregations, this hash is critical to ensure that the same entity (e.g., a specific `user_id`) is only counted once within the aggregation period.

The repository provides `IsDuplicate` methods to check for existing records using the unique hash before proceeding with ingestion [internal/repository/clickhouse/meter_usage.go:103-134]().

Sources: [internal/domain/events/meter_usage.go:24-25](), [internal/repository/clickhouse/meter_usage.go:103-134]()

---

## Query Dispatch and Aggregators

The system uses a Strategy pattern to handle different aggregation types. `GetMeterUsageAggregator` dispatches to type-specific implementations for the `meter_usage` table [internal/repository/clickhouse/meter_usage.go:149-150]().

### ClickHouse Meter Usage Aggregators
| Aggregator | Aggregation Type | Logic |
|---|---|---|
| `MeterUsageSumAggregator` | `SUM` | `SUM(qty_total)` [internal/repository/clickhouse/meter_usage_aggregators.go:20-27]() |
| `MeterUsageMaxAggregator` | `MAX` | `MAX(qty_total)` [internal/repository/clickhouse/meter_usage_aggregators.go:38-45]() |
| `MeterUsageCountUniqueAggregator` | `COUNT_UNIQUE` | `COUNT(DISTINCT unique_hash)` [internal/repository/clickhouse/meter_usage_aggregators.go:56-63]() |
| `MeterUsageLatestAggregator` | `LATEST` | `argMax(qty_total, timestamp)` [internal/repository/clickhouse/meter_usage_aggregators.go:74-81]() |

Sources: [internal/repository/clickhouse/meter_usage.go:137-169](), [internal/repository/clickhouse/meter_usage_query_builder.go:98-125](), [internal/repository/clickhouse/meter_usage_aggregators.go:20-27](), [internal/repository/clickhouse/meter_usage_aggregators.go:38-45](), [internal/repository/clickhouse/meter_usage_aggregators.go:56-63](), [internal/repository/clickhouse/meter_usage_aggregators.go:74-81]()

---

## Bucketed Aggregation Implementation

For meters requiring bucketed aggregation (where `BucketSize` is set), the `MeterUsageRepository` and `MeterUsageService` implement specialized logic to handle two-level rollups. This is specifically relevant for `MAX` and `SUM` aggregations where the total is computed as a rollup of individual bucket results.

### Total vs Points Calculation
The `MeterUsageRepository` interface defines specific query methods to retrieve scalar totals and breakdown points:

1. **`GetUsage`**: Queries aggregated usage for a single meter [internal/repository/clickhouse/meter_usage.go:137-137]().
2. **`GetUsageMultiMeter`**: Queries aggregated usage for multiple meters, returning one result per meter [internal/domain/events/meter_usage.go:159-160]().

### ClickHouse Query Strategy
The `MeterUsageQueryBuilder` constructs queries that use window expressions to create the initial buckets based on the `WindowSize` [internal/repository/clickhouse/meter_usage_query_builder.go:98-102]().

For a windowed meter query:
1. **Inner/Window Aggregation**: The query builder constructs a `GROUP BY window_start` expression when `windowExpr != ""` [internal/repository/clickhouse/meter_usage_query_builder.go:103-115]().
2. **Scalar Queries**: For non-windowed totals, it omits the window expression and grouping [internal/repository/clickhouse/meter_usage_query_builder.go:117-125]().

Sources: [internal/repository/clickhouse/meter_usage.go:137-169](), [internal/repository/clickhouse/meter_usage_query_builder.go:98-125](), [internal/domain/events/meter_usage.go:159-160]()

---

## Diagram: Code Entity Relationships (Natural Language to Code Space)

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Bucket["Bucketed Aggregation"]
        NL_MaxSum["MAX and SUM Strategies"]
        NL_Dedup["Deduplication Hash"]
        NL_WindowGrouping["Window-based Grouping"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_MeterUsageService["MeterUsageService<br/>(internal/ee/service/meter_usage.go)"]
        CE_MeterUsageRepo["MeterUsageRepository<br/>(internal/repository/clickhouse/meter_usage.go)"]
        CE_MeterUsageQueryBuilder["MeterUsageQueryBuilder<br/>(internal/repository/clickhouse/meter_usage_query_builder.go)"]
        CE_MeterUsageModel["MeterUsage<br/>(internal/domain/events/meter_usage.go)"]
        CE_InMemoryStore["InMemoryMeterUsageStore<br/>(internal/testutil/inmemory_meter_usage_store.go)"]
        CE_AggregationType["types.AggregationType<br/>(internal/types/window_size.go)"]
        CE_WindowSize["types.WindowSize<br/>(internal/types/window_size.go)"]
        CE_MeterUsageAggregator["MeterUsageAggregator Interface<br/>(internal/domain/events/aggregator.go)"]
        CE_SumAggregator["MeterUsageSumAggregator<br/>(internal/repository/clickhouse/meter_usage_aggregators.go)"]
        CE_MaxAggregator["MeterUsageMaxAggregator<br/>(internal/repository/clickhouse/meter_usage_aggregators.go)"]
    end

    NL_Bucket -->|"Implemented by"| CE_MeterUsageService
    NL_MaxSum -->|"Uses"| CE_AggregationType
    NL_WindowGrouping -->|"Configured by"| CE_WindowSize
    NL_Dedup -->|"Relies on"| CE_MeterUsageModel

    CE_MeterUsageService -->|"Calls"| CE_MeterUsageRepo
    CE_MeterUsageRepo -->|"Uses to build queries"| CE_MeterUsageQueryBuilder
    CE_MeterUsageRepo -->|"Dispatches to"| CE_MeterUsageAggregator
    CE_MeterUsageAggregator <|-- CE_SumAggregator
    CE_MeterUsageAggregator <|-- CE_MaxAggregator
    CE_MeterUsageQueryBuilder -->|"Operates on"| CE_MeterUsageModel
    CE_MeterUsageRepo -->|"Tested with"| CE_InMemoryStore
    CE_InMemoryStore -->|"Simulates behavior of"| CE_MeterUsageQueryBuilder
    CE_InMemoryStore -->|"Simulates behavior of"| CE_MeterUsageAggregator
```

Sources: [internal/ee/service/meter_usage.go:38-74](), [internal/repository/clickhouse/meter_usage.go:23-35](), [internal/repository/clickhouse/meter_usage_query_builder.go:86-94](), [internal/domain/events/meter_usage.go:11-26](), [internal/testutil/inmemory_meter_usage_store.go:17-32](), [internal/types/window_size.go:1-1](), [internal/domain/events/aggregator.go:1-1](), [internal/repository/clickhouse/meter_usage_aggregators.go:20-27](), [internal/repository/clickhouse/meter_usage_aggregators.go:38-45]()

---

## Diagram: Analytics Processing Sequence

```mermaid
sequenceDiagram
    participant API as "API Endpoint<br/>(e.g., /v1/meter-usage/analytics)"
    participant DTO as "DTO Layer<br/>(internal/api/dto/meter_usage.go)"
    participant Svc as "MeterUsageService<br/>(internal/ee/service/meter_usage.go)"
    participant Repo as "MeterUsageRepository<br/>(internal/repository/clickhouse/meter_usage.go)"
    participant Aggregator as "MeterUsageAggregator<br/>(internal/domain/events/aggregator.go)"
    participant QB as "MeterUsageQueryBuilder<br/>(internal/repository/clickhouse/meter_usage_query_builder.go)"
    participant CH as "ClickHouseStore<br/>(internal/clickhouse/clickhouse.go)"

    API->>DTO: Request (MeterUsageAnalyticsRequest)
    DTO->>Svc: ToParams() -> GetUsageMultiMeter(ctx, params)
    Svc->>Repo: GetUsageMultiMeter(ctx, params)
    Repo->>Aggregator: GetMeterUsageAggregator(params.AggregationType)
    Aggregator->>QB: GetQuery(ctx, params, qb)
    QB->>QB: BuildWhereClause(params)
    QB->>QB: formatWindowSizeWithBillingAnchor(params.WindowSize, ...)
    QB->>Repo: Returns SQL Query String
    Repo->>CH: Execute Query (SQL, args)
    CH-->>Repo: Raw Query Results (rows)
    Repo->>Repo: Process rows into MeterUsageAggregationResult
    Repo-->>Svc: []*MeterUsageAggregationResult
    Svc-->>DTO: []*MeterUsageAggregationResult
    DTO-->>API: Response (MeterUsageAnalyticsResponse)
```

Sources: [internal/api/dto/meter_usage.go:89-118](), [internal/ee/service/meter_usage.go:38-74](), [internal/repository/clickhouse/meter_usage.go:137-169](), [internal/repository/clickhouse/meter_usage_query_builder.go:98-125](), [internal/domain/events/aggregator.go:1-1]()

---

## In-Memory Store for Testing

The system provides an `InMemoryMeterUsageStore` in `internal/testutil` to implement repository interfaces for unit testing without a live ClickHouse instance.

### `InMemoryMeterUsageStore`
This store mirrors ClickHouse SQL behavior in Go, supporting:
- All standard aggregations (SUM, COUNT, COUNT_UNIQUE, MAX, AVG, LATEST) [internal/testutil/inmemory_meter_usage_store.go:17-19]().
- Window bucketing with billing-anchor `MONTH` support [internal/testutil/inmemory_meter_usage_store.go:17-20]().
- Property and Source filters [internal/testutil/inmemory_meter_usage_store.go:17-23]().
- Bucketed meters (`MAX`/`SUM` with `bucket_size`) [internal/testutil/inmemory_meter_usage_store.go:17-25]().

The `truncateToWindow` function in the test utility replicates the ClickHouse `toStartOfInterval` logic for various `WindowSize` types [internal/testutil/inmemory_meter_usage_store.go:204-210]().

Sources: [internal/testutil/inmemory_meter_usage_store.go:17-32](), [internal/testutil/inmemory_meter_usage_store.go:204-210]()

---

