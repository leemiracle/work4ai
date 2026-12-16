<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Custom Billing Anchors and Time Windows · fetched 2026-11-17 -->

# Custom Billing Anchors and Time Windows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/domain/events/aggregator.go](internal/domain/events/aggregator.go)
- [internal/domain/events/models.go](internal/domain/events/models.go)
- [internal/ee/service/coupon_association.go](internal/ee/service/coupon_association.go)
- [internal/ee/service/creditgrant.go](internal/ee/service/creditgrant.go)
- [internal/ee/service/creditgrant_test.go](internal/ee/service/creditgrant_test.go)
- [internal/ee/service/subscription_trial.go](internal/ee/service/subscription_trial.go)
- [internal/ee/service/subscription_trial_payment_matrix_test.go](internal/ee/service/subscription_trial_payment_matrix_test.go)
- [internal/ee/service/subscription_trial_test.go](internal/ee/service/subscription_trial_test.go)
- [internal/repository/clickhouse/aggregators_test.go](internal/repository/clickhouse/aggregators_test.go)
- [internal/repository/clickhouse/group_by_property_validation_test.go](internal/repository/clickhouse/group_by_property_validation_test.go)
- [internal/repository/clickhouse/processed_event.go](internal/repository/clickhouse/processed_event.go)
- [internal/repository/clickhouse/validation.go](internal/repository/clickhouse/validation.go)
- [internal/testutil/inmemory_creditgrant_store.go](internal/testutil/inmemory_creditgrant_store.go)
- [internal/testutil/inmemory_creditgrantapplication_store.go](internal/testutil/inmemory_creditgrantapplication_store.go)
- [internal/types/basemodel.go](internal/types/basemodel.go)
- [internal/types/billing_anchor_scenarios_test.go](internal/types/billing_anchor_scenarios_test.go)
- [internal/types/billing_test.go](internal/types/billing_test.go)
- [internal/types/date.go](internal/types/date.go)
- [internal/types/date_test.go](internal/types/date_test.go)
- [internal/types/window_size.go](internal/types/window_size.go)

</details>



## Purpose and Scope

This document explains the technical implementation of temporal usage calculations in FlexPrice, focusing on how the system handles custom billing periods, windowed aggregations, bucket sizes for windowed `MAX`/`SUM` operations, and billing anchors for custom monthly periods. These mechanisms allow the platform to support complex usage-based billing scenarios such as anniversary billing, high-water-mark tracking, and custom monthly cycles.

The system provides three primary mechanisms:
1. **Billing Anchors (`BillingAnchor`)**: Used to define custom reference points for billing cycles (e.g., the 15th of every month) and for grouping events into non-calendar monthly buckets.
2. **Window Size (`WindowSize`)**: Defines the time granularity for time-series aggregation (e.g., `HOUR`, `DAY`, `WEEK`).
3. **Bucket Size (`BucketSize`)**: A specific configuration for `MAX` and `SUM` operations that enables windowed aggregation within a period (e.g., calculating the maximum usage within every 1-hour bucket over a month).

Sources: [internal/types/window_size.go:8-25](), [internal/domain/events/models.go:27-45]()

---

## Conceptual Overview

### Custom Billing Anchors
The `BillingAnchor` serves as a reference timestamp. Its primary roles are:
- **Subscription Lifecycle**: Determining the next billing date for a subscription in `NextBillingDate` [internal/types/date.go:98-114](). It defines the reference point for billing cycles: for `MONTHLY` periods, it sets the day of the month; for `ANNUAL` periods, it sets the month and day of the year [internal/types/date.go:78-86]().
- **Usage Aggregation**: Shifting the boundaries of monthly aggregation buckets in ClickHouse. When `WindowSize` is `MONTH` and a `BillingAnchor` is provided, events are grouped by custom monthly periods (e.g., 5th to 5th) rather than calendar months (1st to 1st) [internal/types/window_size.go:22-25](), [internal/domain/events/models.go:27-45]().

### Windowed and Bucketed Aggregation
FlexPrice supports granular time windows for usage tracking:
- **WindowSize**: Standard granularities defined in `types.WindowSize` (`MINUTE`, `15MIN`, `30MIN`, `HOUR`, `3HOUR`, `6HOUR`, `12HOUR`, `DAY`, `WEEK`, `MONTH`) used to bucket results [internal/types/window_size.go:30-39]().
- **BucketSize**: Used primarily for `MAX` and `SUM` aggregations. It allows the system to calculate a value within a smaller window (bucket) and then aggregate those bucket results over the total period [internal/domain/events/models.go:112-116](), [internal/domain/events/models.go:122-126](). For example, tracking the "maximum concurrent users" involves taking the `MAX` within a bucket and then aggregating results.

Sources: [internal/types/date.go:78-114](), [internal/types/window_size.go:22-39](), [internal/domain/events/models.go:27-45](), [internal/domain/events/models.go:112-116](), [internal/domain/events/models.go:122-126]()

---

## System Architecture

### Usage Calculation Flow

The following diagram illustrates how a request for usage data flows from the API through the service layer to the ClickHouse repository, where custom windowing logic is applied.

Title: "Usage Aggregation Data Flow"
```mermaid
sequenceDiagram
    participant API as "dto.GetUsageRequest"
    participant Svc as "service.EventService"
    participant Repo as "clickhouse.EventRepository"
    participant Agg as "clickhouse.Aggregators"
    participant DB as "ClickHouse (events table)"

    API->>Svc: "CreateEvent(ctx, req)"
    Svc->>Repo: "GetUsage(ctx, params)"
    Repo->>Agg: "GetAggregator(aggregationType)"
    Agg->>Agg: "formatWindowSize(window, tz)"
    Repo->>DB: "SELECT window, aggregate(value) GROUP BY window"
    DB-->>Repo: "Row Results"
    Repo-->>Svc: "*events.AggregationResult"
    Svc-->>API: "Response"
```

Sources: [internal/repository/clickhouse/processed_event.go:198-222]()

### Code Entity Mapping

This diagram maps natural language concepts to the specific structs and functions in the codebase.

Title: "Entity Relationship for Temporal Aggregation"
```mermaid
graph TB
    subgraph "API_Layer [internal/api/dto]"
        GUR["dto.GetUsageRequest"]
        GMBR["dto.GetUsageByMeterRequest"]
    end
    
    subgraph "Domain_Logic [internal/types]"
        NBD["types.NextBillingDate()"]
        AS["types.AggregationType"]
        WS["types.WindowSize"]
        CBA["types.CalculateCalendarBillingAnchor()"]
    end
    
    subgraph "Repository_Logic [internal/repository/clickhouse]"
        FWS["clickhouse.formatWindowSize()"]
        MA["clickhouse.MaxAggregator"]
        SA["clickhouse.SumAggregator"]
    end

    GUR --> AS
    GUR --> WS
    GMBR --> FWS
    WS --> FWS
    AS --> MA
    AS --> SA
    NBD --> WS
    NBD --> CBA
```

Sources: [internal/types/date.go:98-114](), [internal/types/billing_test.go:10-99](), [internal/types/window_size.go:30-39](), [internal/domain/events/models.go:27-45]()

---

## Implementation Details

### Next Billing Date Calculation
The `NextBillingDate` function in `internal/types/date.go` is the core logic for advancing billing cycles.
- **Anniversary Alignment**: For `MONTHLY` periods, if the current period starts before the anchor day in the same calendar month, the next billing date is that month's anchor day (handling the first partial period) [internal/types/date.go:201-216]().
- **Calendar Alignment**: For daily/weekly cycles, it uses the anchor's time component (hour/min/sec) to ensure periods start at the same time of day [internal/types/date.go:136-140]().
- **Month-End Handling**: It automatically handles month-end consistency and leap years (e.g., an anchor on the 31st will result in Feb 28th/29th) [internal/types/date_test.go:28-114]().
- **Timezone Support**: Boundary computation happens in local time using IANA timezone names before being returned as a UTC instant [internal/types/date.go:101-113]().

Sources: [internal/types/date.go:98-216](), [internal/types/date_test.go:28-114]()

### ClickHouse Window Expressions
The function `formatWindowSize` generates the SQL fragments for grouping events.

- **Standard Windows**: Uses ClickHouse functions like `toStartOfDay(timestamp, tz)` or `toStartOfHour(timestamp, tz)` [internal/repository/clickhouse/aggregators_test.go:10-10]().
- **Custom Monthly Buckets**: When a `BillingAnchor` is provided for a `MONTH` window, it generates a shifting expression [internal/domain/events/models.go:27-45]():
  1. Shifts timestamps by the day offset from the billing anchor.
  2. Applies `toStartOfMonth()` to get calendar month boundaries.
  3. Shifts back by the same day offset to create custom monthly periods.
- **Timezone Normalization**: Timezones are validated and normalized to UTC if invalid to prevent ClickHouse query errors [internal/types/date.go:16-24]().

Sources: [internal/domain/events/models.go:27-45](), [internal/types/date.go:16-24](), [internal/repository/clickhouse/aggregators_test.go:10-10]()

### Bucketed MAX/SUM Aggregation
For queries configured with a `bucket_size`, the system performs a two-stage aggregation:
1. **Stage 1**: Calculate the `MAX` or `SUM` within each bucket (e.g., every hour) defined by `BucketSize` [internal/domain/events/models.go:112-116](), [internal/domain/events/models.go:122-126]().
2. **Stage 2**: Aggregate these bucket results over the total period.
3. **Group By**: The system supports `GroupBy` within these buckets, where aggregation is applied per unique value of this property within each bucket, then the per-group results are summed to produce the bucket total [internal/domain/events/models.go:118-120](). This is handled by passing the configuration to the usage request via `UsageAnalyticsParams` [internal/domain/events/models.go:10-50]().

Sources: [internal/domain/events/models.go:10-50](), [internal/domain/events/models.go:112-126]()

---

## Implementation Reference Table

| Entity | Location | Purpose |
| :--- | :--- | :--- |
| `NextBillingDate` | [internal/types/date.go:98-114]() | Core logic for advancing billing cycles using anchors and timezones. |
| `UsageAnalyticsParams.BillingAnchor` | [internal/domain/events/models.go:27-45]() | Carries the reference timestamp for custom monthly grouping. |
| `WindowSize` | [internal/types/window_size.go:26-40]() | Defines the time window for aggregating usage data. |
| `MaxBucketFeatureInfo` | [internal/domain/events/models.go:112-120]() | Describes a feature aggregated as MAX over bucketed windows. |
| `SumBucketFeatureInfo` | [internal/domain/events/models.go:122-129]() | Describes a feature aggregated as SUM over bucketed windows. |
| `FloorToStartOfDay` | [internal/types/date.go:29-33]() | Returns the start of the calendar day in a given timezone. |
| `FloorToStartOfWeek` | [internal/types/date.go:59-67]() | Returns the start of the ISO 8601 week in a given timezone. |
| `FloorToStartOfHour` | [internal/types/date.go:46-54]() | Returns the start of the hour in a given timezone. |

Sources: [internal/types/date.go:29-114](), [internal/types/window_size.go:26-40](), [internal/domain/events/models.go:27-129]()

---

