<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Event Filtering and Property Extraction · fetched 2026-11-17 -->

# Event Filtering and Property Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/schema/meter.go](ent/schema/meter.go)
- [internal/api/dto/events.go](internal/api/dto/events.go)
- [internal/api/dto/meter.go](internal/api/dto/meter.go)
- [internal/api/v1/events.go](internal/api/v1/events.go)
- [internal/api/v1/meter.go](internal/api/v1/meter.go)
- [internal/domain/events/repository.go](internal/domain/events/repository.go)
- [internal/domain/meter/model.go](internal/domain/meter/model.go)
- [internal/repository/clickhouse/aggregators.go](internal/repository/clickhouse/aggregators.go)
- [internal/repository/clickhouse/event.go](internal/repository/clickhouse/event.go)
- [internal/testutil/inmemory_event_store.go](internal/testutil/inmemory_event_store.go)
- [internal/types/aggregation.go](internal/types/aggregation.go)
- [internal/types/aggregation_test.go](internal/types/aggregation_test.go)

</details>



## Purpose and Scope

This page details the mechanisms for event filtering and property extraction within the FlexPrice usage-based billing system. Event filtering allows for precise selection of events based on their metadata and custom properties before aggregation. Property extraction enables the system to read and transform values from the event's `properties` JSON field to calculate usage metrics, supporting both direct field access and complex Common Expression Language (CEL) expressions.

For information about how filtered events are aggregated, see **Aggregation Types and Query Strategies (4.2.1)**. For details on how meters define event matching criteria, see **Metering and Aggregation System (4.2)**.

Sources: [internal/domain/meter/model.go:29-53](), [internal/domain/events/repository.go:84-125]()

---

## Filter Types and Hierarchy

FlexPrice applies filters in a cascading hierarchy, moving from broad system-level constraints to granular, property-specific conditions.

### Filter Levels

The following diagram maps the logical filtering flow to the repository implementation in ClickHouse.

**Natural Language to Code Entity Space: Filtering Flow**

```mermaid
graph TB
    RawEvents["RawEvents"] -- "events table" --> TenantFilter
    
    subgraph "Repository Logic (internal/repository/clickhouse/event.go)"
        TenantFilter["Tenant & Environment Context<br/>(types.GetTenantID, types.GetEnvironmentID)"]
        EventNameFilter["Event Name Match<br/>(params.EventName)"]
        CustomerFilter["Customer ID Filter<br/>(buildUsageEventCustomerFilters)"]
        TimeFilter["Time Range Constraints<br/>(params.StartTime, params.EndTime)"]
    end

    subgraph "Aggregator Logic (internal/repository/clickhouse/aggregators.go)"
        MeterFilters["Meter-Level Filters<br/>(buildFilterConditions)"]
        QueryFilters["Query-Level Filters<br/>(params.Filters)"]
    end

    TenantFilter --> EventNameFilter
    EventNameFilter --> CustomerFilter
    CustomerFilter --> TimeFilter
    TimeFilter --> MeterFilters
    MeterFilters --> QueryFilters
```

Sources: [internal/repository/clickhouse/event.go:68-125](), [internal/repository/clickhouse/event.go:219-245](), [internal/repository/clickhouse/aggregators.go:99-133](), [internal/repository/clickhouse/aggregators.go:181-201]()

### Meter-Level Filters

Meters define persistent filters that apply to all usage calculations for that specific meter. These are defined in the `meter.Meter` domain model and stored as JSON in the database (`ent.Meter`).

| Field | Type | Description |
|-------|------|-------------|
| `Filters` | `[]Filter` | A list of filter objects containing a key and allowed values. |
| `Filter.Key` | `string` | The property key from `$event.properties` to filter on. |
| `Filter.Values` | `[]string` | The allowed values for the key; events must match one of these. |

Sources: [internal/domain/meter/model.go:29-31](), [internal/domain/meter/model.go:45-53](), [internal/domain/meter/model.go:137-149](), [ent/schema/meter.go:50-51]()

### Query-Level Filters

Dynamic filters can be passed at request time via `events.UsageParams` or `dto.GetUsageByMeterRequest`. These are combined with meter-level filters using `AND` logic. The API layer accepts these as a map of string arrays where the key is the property name and the value is a list of acceptable values.

Sources: [internal/domain/events/repository.go:96-96](), [internal/api/dto/events.go:104-104](), [internal/api/dto/events.go:139-155]()

---

## Property Extraction Mechanisms

Property extraction is the process of retrieving values from the `properties` JSON column in the `events` table. The system supports two primary methods: direct JSON field extraction via ClickHouse functions and dynamic evaluation using Common Expression Language (CEL).

### Extraction Logic to Code Mapping

**Natural Language to Code Entity Space: Extraction Implementation**

```mermaid
graph LR
    JSONColumn["JSONColumn"] -- "event.properties" --> DirectExt
    JSONColumn -- "event.properties" --> CELExt
    
    subgraph "Extraction Methods"
        DirectExt["JSONExtractFloat64<br/>(Direct Field)"]
        CELExt["CELEvaluator<br/>(Dynamic Expression)"]
    end

    subgraph "Code Entities"
        MeterAgg["MeterAggregation<br/>(internal/domain/meter/model.go)"]
        EventRepo["EventRepository<br/>(internal/repository/clickhouse/event.go)"]
        Aggregators["GetAggregator<br/>(internal/repository/clickhouse/aggregators.go)"]
    end

    MeterAgg --> DirectExt
    MeterAgg --> CELExt
    
    DirectExt --> Aggregators
    CELExt --> EventRepo
```

Sources: [internal/domain/meter/model.go:55-81](), [internal/repository/clickhouse/aggregators.go:68-88](), [internal/repository/clickhouse/event.go:219-245]()

### Numeric Extraction for Aggregation

For aggregations like `SUM`, `AVG`, or `MAX`, the system extracts numeric values. The field name is determined by the `PropertyName` parameter in the usage request, which typically originates from the `Meter.Aggregation.Field` configuration.

**Key Aggregators and Extraction Fields:**

| Aggregation Type | Aggregator Implementation | Property Extraction Field |
|------------------|---------------------------|---------------------------|
| `SUM` | `SumAggregator` | `params.PropertyName` |
| `MAX` | `MaxAggregator` | `params.PropertyName` |
| `AVG` | `AvgAggregator` | `params.PropertyName` |
| `SUM_WITH_MULTIPLIER`| `SumWithMultiAggregator` | `params.PropertyName` |

Sources: [internal/repository/clickhouse/aggregators.go:68-88](), [internal/types/aggregation.go:35-42](), [internal/domain/meter/model.go:58-61]()

---

## Expression-Based Extraction (CEL)

Meters can define a Common Expression Language (CEL) `Expression` to compute values from multiple properties dynamically. This is particularly specialized for complex billing scenarios like computing usage as a product of tokens, duration, and scale factors.

### CEL Implementation Details

The `Aggregation` struct in the `meter` domain includes an `Expression` field. When set, it replaces the standard `Field`-based extraction for aggregations that compute a numeric per-event quantity.

- **Supported Types:** CEL expressions are supported for `SUM`, `AVG`, `MAX`, and `LATEST` aggregation types [internal/types/aggregation.go:49-59]().
- **Validation:** The `Validate` method ensures that `Field` or `Expression` is provided for aggregation types that require them [internal/domain/meter/model.go:196-198]().
- **Exclusion:** Expressions are rejected for `COUNT` (ignores quantity), `COUNT_UNIQUE` (needs a string discriminator), and types with built-in multi-field semantics like `SUM_WITH_MULTIPLIER` and `WEIGHTED_SUM` [internal/types/aggregation.go:49-59]().

Sources: [internal/domain/meter/model.go:63-65](), [internal/types/aggregation.go:49-59](), [internal/domain/meter/model.go:189-200](), [ent/schema/meter.go:82-84]()

---

## Filter Application in Queries

### Filter Construction Logic

The `buildFilterConditions` function in the ClickHouse repository generates SQL snippets for property filtering. It iterates through the provided filter map and constructs `JSONExtractString` calls.

**Implementation Details:**
- It skips empty filter values.
- It quotes values and joins them using the `IN` operator for multiple values.
- Multiple property filters are joined with `AND`.

Sources: [internal/repository/clickhouse/aggregators.go:181-201]()

### Dimensional Filtering (Group-By)

Dimensional filtering allows the system to group aggregation results by a specific property (e.g., grouping API usage by `region` or `sku`).

**Implementation in Repository:**
For bucketed aggregations (like windowed `MAX` or `SUM`), the repository includes the group-by property in the `SELECT` and `GROUP BY` clauses of the ClickHouse query. The results are scanned using `scanBucketedRow`, which handles the `groupKey` [internal/repository/clickhouse/event.go:50-66]().

- **Dimensional Support:** The `UsageParams` struct supports a `GroupBy` slice of strings (e.g., `properties.region`) for analytics grouping [internal/domain/events/repository.go:118-126]().
- **Request Mapping:** The API DTO `GetUsageRequest` provides `GroupByProperty` (deprecated) and `GroupBy` for parity with other analytics endpoints [internal/api/dto/events.go:125-136]().
- **Meter Configuration:** The `MeterAggregation` schema and domain model include a `GroupBy` field, primarily used for `MAX` aggregation with `bucket_size` [internal/domain/meter/model.go:82-88](), [ent/schema/meter.go:87-93]().

Sources: [internal/repository/clickhouse/event.go:50-66](), [internal/domain/events/repository.go:118-126](), [internal/api/dto/events.go:125-136](), [internal/domain/meter/model.go:82-88](), [ent/schema/meter.go:87-93]()

---

## Testing Implementation

The `InMemoryEventStore` replicates ClickHouse's filtering and extraction logic for local development and unit testing.

**Matching Logic:**
The store iterates through events and applies property filters by converting property values to strings and checking for matches within the `params.Filters` map [internal/testutil/inmemory_event_store.go:107-125]().

```go
// Apply property filters in memory (internal/testutil/inmemory_event_store.go)
for key, expectedValues := range params.Filters {
    if propertyValue, exists := event.Properties[key]; exists {
        valueStr := fmt.Sprintf("%v", propertyValue)
        valueMatches := false
        for _, expectedValue := range expectedValues {
            if valueStr == expectedValue {
                valueMatches = true
                break
            }
        }
        if !valueMatches {
            matchesFilters = false
            break
        }
    } else {
        matchesFilters = false
        break
    }
}
```

Sources: [internal/testutil/inmemory_event_store.go:105-125](), [internal/testutil/inmemory_event_store.go:165-182]()

---

