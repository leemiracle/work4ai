<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Aggregation Types and Query Strategies · fetched 2026-11-17 -->

# Aggregation Types and Query Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/schema/meter.go](ent/schema/meter.go)
- [internal/api/dto/events.go](internal/api/dto/events.go)
- [internal/api/dto/meter.go](internal/api/dto/meter.go)
- [internal/api/v1/events.go](internal/api/v1/events.go)
- [internal/api/v1/meter.go](internal/api/v1/meter.go)
- [internal/domain/events/aggregator.go](internal/domain/events/aggregator.go)
- [internal/domain/events/models.go](internal/domain/events/models.go)
- [internal/domain/events/repository.go](internal/domain/events/repository.go)
- [internal/domain/meter/model.go](internal/domain/meter/model.go)
- [internal/repository/clickhouse/aggregators.go](internal/repository/clickhouse/aggregators.go)
- [internal/repository/clickhouse/aggregators_test.go](internal/repository/clickhouse/aggregators_test.go)
- [internal/repository/clickhouse/event.go](internal/repository/clickhouse/event.go)
- [internal/repository/clickhouse/group_by_property_validation_test.go](internal/repository/clickhouse/group_by_property_validation_test.go)
- [internal/repository/clickhouse/processed_event.go](internal/repository/clickhouse/processed_event.go)
- [internal/repository/clickhouse/validation.go](internal/repository/clickhouse/validation.go)
- [internal/testutil/inmemory_event_store.go](internal/testutil/inmemory_event_store.go)
- [internal/types/aggregation.go](internal/types/aggregation.go)
- [internal/types/aggregation_test.go](internal/types/aggregation_test.go)
- [internal/types/basemodel.go](internal/types/basemodel.go)
- [internal/types/window_size.go](internal/types/window_size.go)

</details>



## Purpose and Scope

This page documents the eight aggregation types supported by FlexPrice (`COUNT`, `SUM`, `MAX`, `AVG`, `LATEST`, `COUNT_UNIQUE`, `SUM_WITH_MULTIPLIER`, and `WEIGHTED_SUM`) and the technical strategies used to dispatch and execute these aggregations. Aggregation types define how raw events are transformed into billable quantities (e.g., counting requests, summing data usage, or finding peak values). The system uses a strategy pattern via `GetAggregator` to dispatch to type-specific implementations that generate optimized ClickHouse queries for usage calculation.

For higher-level metering concepts, see [Metering and Aggregation System](4.2). For the underlying data storage, see [Event Ingestion Pipeline](4.1).

Sources: [internal/types/aggregation.go:7-16](), [internal/repository/clickhouse/aggregators.go:68-88]()

## Supported Aggregation Types

FlexPrice supports eight distinct aggregation types, each mapped to a specific implementation in the ClickHouse repository. These types are defined in the domain layer and used by the metering system to calculate usage.

| Aggregation Type | Code Constant | Implementation Class | Requires Field | Supports Expression |
|-----------------|---------------|----------------------|----------------|---------------------|
| **COUNT** | `AggregationCount` | `CountAggregator` | No | No |
| **SUM** | `AggregationSum` | `SumAggregator` | Yes | Yes |
| **MAX** | `AggregationMax` | `MaxAggregator` | Yes | Yes |
| **AVG** | `AggregationAvg` | `AvgAggregator` | Yes | Yes |
| **LATEST** | `AggregationLatest` | `LatestAggregator` | Yes | Yes |
| **COUNT_UNIQUE** | `AggregationCountUnique` | `CountUniqueAggregator` | Yes | No |
| **SUM_WITH_MULTIPLIER** | `AggregationSumWithMultiplier` | `SumWithMultiAggregator` | Yes | No |
| **WEIGHTED_SUM** | `AggregationWeightedSum` | `WeightedSumAggregator` | Yes | No |

Sources: [internal/types/aggregation.go:7-16](), [internal/repository/clickhouse/aggregators.go:68-88](), [internal/types/aggregation.go:35-42](), [internal/types/aggregation.go:49-59]()

## Aggregator Dispatch Logic

The system uses factory functions to instantiate the correct strategy based on the `AggregationType`. The primary dispatch point for raw event queries is `GetAggregator` [internal/repository/clickhouse/aggregators.go:68-88](). This function returns an `events.Aggregator` interface which provides methods for building the specific SQL fragments needed for ClickHouse.

### Code Entity Space: Aggregator Factory

Title: "Aggregator Dispatch Flow"
```mermaid
graph TD
    subgraph "API_Layer_internal_api_v1_events_go"
        Handler["EventsHandler.GetUsageByMeter"]
        HandlerStat["EventsHandler.GetUsage"]
    end

    subgraph "Dispatch_Logic_internal_repository_clickhouse_aggregators_go"
        Factory["GetAggregator(types.AggregationType)"]
    end

    subgraph "Implementations_internal_repository_clickhouse_aggregators_go"
        Count["CountAggregator"]
        Sum["SumAggregator"]
        Max["MaxAggregator"]
        Avg["AvgAggregator"]
        Latest["LatestAggregator"]
        Unique["CountUniqueAggregator"]
        Mult["SumWithMultiAggregator"]
        Weighted["WeightedSumAggregator"]
    end

    Handler -->|"calls eventService.GetUsageByMeter"| Factory
    HandlerStat -->|"calls eventService.GetUsage"| Factory
    Factory -->|"AggregationCount"| Count
    Factory -->|"AggregationSum"| Sum
    Factory -->|"AggregationMax"| Max
    Factory -->|"AggregationAvg"| Avg
    Factory -->|"AggregationLatest"| Latest
    Factory -->|"AggregationCountUnique"| Unique
    Factory -->|"AggregationSumWithMultiplier"| Mult
    Factory -->|"AggregationWeightedSum"| Weighted
```

Sources: [internal/repository/clickhouse/aggregators.go:68-88](), [internal/api/v1/events.go:177-187](), [internal/api/v1/events.go:300-310]()

## Query Strategies and Implementation

Each aggregator implements logic to generate SQL for ClickHouse. A common requirement across all strategies is **event deduplication**, as events may be ingested multiple times.

### 1. Deduplication Strategy
Aggregators typically use the event `id` as the primary deduplication key via `getDeduplicationKey` [internal/repository/clickhouse/aggregators.go:90-92](). In the processed data pipelines (e.g., `events_processed` or `costsheet_usage`), a `unique_hash` is used to maintain idempotency [internal/repository/clickhouse/processed_event.go:37-39]().

### 2. COUNT Aggregator
Calculates the total number of unique events. It is the only type that does not require a specific property field or CEL expression.
- **Implementation:** `CountAggregator`
- **Behavior:** Uses `COUNT(DISTINCT id)` to provide an idempotent count of events.

### 3. SUM and Bucketed SUM
Sums a numeric property across events. 
- **CEL Expression Support:** For `SUM`, `AVG`, `MAX`, and `LATEST`, the system supports CEL expressions to compute a per-event quantity before aggregation [internal/types/aggregation.go:49-59]().
- **Implementation:** `SumAggregator`

### 4. MAX and Bucketed MAX
Finds the maximum value of a property. This is used for peak usage tracking.
- **Implementation:** `MaxAggregator`
- **Windowing:** Supports `BucketSize` for windowed MAX operations to find the peak value within specific time intervals [internal/api/dto/events.go:103-103]().

### 5. COUNT_UNIQUE
Calculates the number of distinct values for a given property (e.g., unique users or unique session IDs).
- **Implementation:** `CountUniqueAggregator`

### 6. Additional Aggregators (AVG, LATEST, SUM_WITH_MULTIPLIER, WEIGHTED_SUM)
- **AVG:** Computes the arithmetic mean of a property field or expression values.
- **LATEST:** Retrieves the most recent property value using timestamp-based ordering (`argMax`).
- **SUM_WITH_MULTIPLIER:** Scales aggregated sum outputs by a fixed tenant or price multiplier (`[sum(value) * multiplier]`) [internal/types/aggregation.go:13-13]().
- **WEIGHTED_SUM:** Applies compound weighting mechanisms across multi-property event attributes.

Sources: [internal/repository/clickhouse/aggregators.go:68-88](), [internal/types/aggregation.go:35-59](), [internal/api/dto/events.go:103-103](), [internal/repository/clickhouse/processed_event.go:37-39]()

## Custom Billing Anchors and Windowing

FlexPrice supports non-calendar billing cycles (e.g., billing from the 15th of every month) through the `BillingAnchor` parameter [internal/api/dto/events.go:108-123]().

### Windowing Logic
The `formatWindowSize` function generates ClickHouse expressions to shift event timestamps into the correct billing window. For `MONTH` windows with a `BillingAnchor`, the system generates ClickHouse expressions that:
1. Shift timestamps by the day offset from the billing anchor.
2. Apply `toStartOfMonth()` to get calendar boundaries.
3. Shift back by the same offset to create custom monthly periods [internal/repository/clickhouse/aggregators.go:27-34]().

Title: "Billing Anchor Window Calculation"
```mermaid
graph TD
    Input["WindowSize + BillingAnchor"]
    IsMonth{"Is WindowSize MONTH?"}
    HasAnchor{"Has BillingAnchor?"}
    
    Standard["formatWindowSize()"]
    Custom["Custom Monthly Expression"]
    
    Input --> IsMonth
    IsMonth -- "No" --> Standard
    IsMonth -- "Yes" --> HasAnchor
    HasAnchor -- "No" --> Standard
    HasAnchor -- "Yes" --> Custom

    subgraph "ClickHouse_SQL_Generation"
        Custom -->|"Shift Logic"| Shift["Shift by offset -> toStartOfMonth -> Shift back"]
    end
```

Sources: [internal/repository/clickhouse/aggregators.go:3-34](), [internal/api/dto/events.go:108-123](), [internal/repository/clickhouse/aggregators.go:163-180]()

## Data Flow: From Request to Result

The `EventRepository` orchestrates the execution of the selected aggregator and scans the results into a standardized result object.

### Implementation Detail: Result Scanning
The repository uses `scanBucketedRow` to handle results from ClickHouse queries. It applies `safeDecimalFromFloat` to handle potential `NaN` or `Inf` values and `clampToZero` to ensure non-negative usage values [internal/repository/clickhouse/event.go:33-66]().

| Step | Function/Class | File Reference |
|------|---------------|----------------|
| 1. Parameter Prep | `dto.GetUsageByMeterRequest` | [internal/api/dto/events.go:139-143]() |
| 2. Aggregator Selection | `GetAggregator` | [internal/repository/clickhouse/aggregators.go:68-88]() |
| 3. Query Execution | `EventRepository.GetUsage` | [internal/repository/clickhouse/event.go:219-227]() |
| 4. Row Scanning | `scanBucketedRow` | [internal/repository/clickhouse/event.go:50-66]() |
| 5. Safety Checks | `safeDecimalFromFloat` | [internal/repository/clickhouse/event.go:33-38]() |

Sources: [internal/repository/clickhouse/event.go:33-66](), [internal/repository/clickhouse/aggregators.go:68-88]()

## Code Entity Space: Usage Data Pipeline

Title: "Event Aggregation Pipeline"
```mermaid
graph LR
    subgraph "AggregationLogic_internal_repository_clickhouse_event_go"
        Repo["EventRepository.GetUsage"]
        Agg["GetAggregator"]
        Scan["scanBucketedRow"]
    end

    Repo --> Agg
    Repo -->|"Executes SQL"| DB[("ClickHouse events table")]
    DB --> Scan
    Scan -->|"Returns"| Result["AggregationResult"]
```

Sources: [internal/repository/clickhouse/event.go:219-227](), [internal/repository/clickhouse/event.go:50-66]()

## Validation Rules

Aggregation types and parameters are validated at multiple levels:
1. **Request Validation:** `IngestEventRequest` and `BulkIngestEventRequest` use struct tags and `Validate()` methods [internal/api/dto/events.go:37-47]().
2. **Safe Decimal Conversion:** All ClickHouse results are passed through `safeDecimalFromFloat` to prevent panics on non-finite numbers [internal/repository/clickhouse/event.go:33-38]().
3. **Multiplier Validation:** If a multiplier is provided in `UsageParams`, it must be greater than zero [internal/domain/events/repository.go:96-96]().
4. **Aggregation Compatibility:** The `AggregationType` defines whether it requires a property field (`RequiresField`) or supports expressions (`SupportsExpression`) [internal/types/aggregation.go:34-59]().

Sources: [internal/api/dto/events.go:37-47](), [internal/repository/clickhouse/event.go:33-38](), [internal/domain/events/repository.go:96-96](), [internal/types/aggregation.go:34-59]()

---

