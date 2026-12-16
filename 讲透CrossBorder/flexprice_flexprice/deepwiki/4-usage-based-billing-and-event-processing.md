<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · page 4 Usage-Based Billing and Event Processing · fetched 2026-11-17 -->

# Usage-Based Billing and Event Processing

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

This page provides an architectural overview of the event-driven usage tracking system in FlexPrice, enabling real-time metering, aggregation, and usage-based billing at scale using Kafka and ClickHouse. As a parent page, it introduces core concepts across ingestion, metering, processing pipelines, analytics, backfills, spend alerts, and time-boxed quotas. 

For deep technical specifications, refer to the respective child pages:
- [Event Ingestion Pipeline](#4.1)
- [Metering and Aggregation System](#4.2)
- [Feature Usage Tracking and Processing](#4.3)
- [Usage Analytics and Reporting](#4.4)
- [Event Reprocessing and Backfill](#4.5)
- [Spend Notifications and Usage Alerts](#4.6)
- [Entitlement Grants and Time-Boxed Quotas](#4.7)

---

## Overview

FlexPrice processes high-volume usage events through a multi-stage pipeline: REST API ingestion, asynchronous streaming via Kafka topics, context enrichment, and ClickHouse storage for real-time analytics and billing calculations [internal/api/v1/events.go:54-124](), [internal/repository/clickhouse/event.go:128-212]().

**Key components:**
- **Event Ingestion API** — REST endpoints for single and bulk event ingestion with payload validation [internal/api/dto/events.go:26-47](), [internal/api/v1/events.go:54-124]().
- **Kafka Event Streaming** — Multi-consumer architecture supporting regular, backfill, lazy, and bulk processing modes [internal/pubsub/router/router.go:141-180]().
- **Meter System** — Configurable aggregation rules mapping event names to usage metrics via `event_name`, filters, and expressions [internal/domain/meter/model.go:13-36]().
- **Feature & Meter Usage Tracking** — Pipelines transforming raw events into subscription-linked records [internal/domain/events/repository.go:26-55]().
- **Usage Analytics** — Query APIs for time-series analytics with flexible grouping, filtering, and custom `BillingAnchor` dates [internal/repository/clickhouse/event.go:219-225]().

### Diagram: End-to-end usage billing pipeline

```mermaid
flowchart LR
    subgraph Ingestion_Space["Ingestion Space"]
        API["POST /events<br/>dto.IngestEventRequest"]
        EventSvc["EventService<br/>.CreateEvent"]
        KafkaEvents["Kafka Topic:<br/>events"]
        CHInsert["EventRepository<br/>.BulkInsertEvents"]
        EventsTable["ClickHouse:<br/>events table"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        MeterUsageSvc["meterUsageTrackingService<br/>.processMessage"]
        MeterUsageRepo["MeterUsageRepository<br/>.BulkInsertMeterUsage"]
        MeterUsageTable["ClickHouse:<br/>meter_usage table"]
    end

    subgraph Query_Space["Query Space"]
        Billing["GetLineItemUsage<br/>(ProcessedEventRepository)"]
        Analytics["GetDetailedUsageAnalytics<br/>(ProcessedEventRepository)"]
        MeterQuery["MeterUsageService<br/>.GetSubscriptionMeterUsage"]
    end

    API --> EventSvc
    EventSvc --> KafkaEvents
    KafkaEvents --> CHInsert
    CHInsert --> EventsTable
    
    EventsTable --> MeterUsageSvc
    
    MeterUsageSvc --> MeterUsageRepo
    MeterUsageRepo --> MeterUsageTable
    
    MeterUsageTable --> Analytics
    MeterUsageTable --> Billing
    MeterUsageTable --> MeterQuery
```
Sources: [internal/api/v1/events.go:54-124](), [internal/repository/clickhouse/event.go:128-212](), [internal/domain/events/repository.go:42-55]()

---

## Event Ingestion Pipeline

The ingestion pipeline handles incoming raw usage events and ensures robust persistence and routing. 

API entrypoints like `EventsHandler` handle `POST /events` and `POST /events/bulk` using `IngestEventRequest` and `BulkIngestEventRequest` [internal/api/v1/events.go:54-124](), [internal/api/dto/events.go:26-47](). For raw payload handling, `BulkIngestRawEventRequest` accepts JSON message batches destined for Kafka [internal/api/dto/events.go:52-77](). Events are validated for required fields such as `event_name` and `external_customer_id` [internal/api/dto/events.go:27-30](), before being written in batches to ClickHouse via `EventRepository.BulkInsertEvents` [internal/repository/clickhouse/event.go:128-212]().

For details, see [Event Ingestion Pipeline](#4.1).

Sources: [internal/api/dto/events.go:26-91](), [internal/api/v1/events.go:54-175](), [internal/repository/clickhouse/event.go:128-212]()

---

## Metering and Aggregation System

Meters define how raw events matching an `event_name` are filtered, grouped, and aggregated into billing quantities [internal/domain/meter/model.go:13-36]().

The system supports eight aggregation types: `COUNT`, `SUM`, `MAX`, `AVG`, `LATEST`, `COUNT_UNIQUE`, `SUM_WITH_MULTIPLIER`, and `WEIGHTED_SUM` [internal/types/aggregation.go:7-16](). `GetAggregator` dynamically dispatches queries to specific aggregators [internal/repository/clickhouse/aggregators.go:68-88](). Dimensional metering filters events using `Filter` rules [internal/domain/meter/model.go:45-53](), which are compiled into ClickHouse `PREWHERE` clauses [internal/repository/clickhouse/aggregators.go:94-134](). Time windowing supports standard intervals and custom `BillingAnchor` dates [internal/repository/clickhouse/aggregators.go:1-34]().

For details, see [Metering and Aggregation System](#4.2).

Sources: [internal/domain/meter/model.go:13-81](), [internal/repository/clickhouse/aggregators.go:1-184](), [internal/types/aggregation.go:7-59]()

---

## Feature Usage Tracking and Processing

The system transforms raw ingested events into processed usage metrics stored in `meter_usage` and `feature_usage` tables [internal/domain/events/repository.go:26-55]().

The processing engine uses a meter-first lookup cache and supports quantity extraction via property fields or Common Expression Language (CEL) expressions [internal/domain/meter/model.go:55-65](). Dedicated consumer groups isolate regular traffic, backfill operations, and replay streams to ensure high throughput and reliability.

### Diagram: Processing Pipeline Enrichment

```mermaid
graph TD
    RawEvent["Raw Event<br/>events.Event"] --> Process["meterUsageTrackingService<br/>.processMessage"]
    Process --> LookupMeters["Meter Cache"]
    LookupMeters --> ExtractQty["extractQuantity<br/>(Field or CEL)"]
    ExtractQty --> Dedupe["generateUniqueHash<br/>(for deduplication)"]
    Dedupe --> CH_MU["MeterUsageRepository<br/>.BulkInsertMeterUsage"]

    subgraph Processing_Logic["Processing Logic"]
        ExtractQty -- "Uses" --> AggType["types.AggregationType"]
        AggType -- "Logic" --> AggSvc["MeterUsageAggregator"]
    end
```

For details, see [Feature Usage Tracking and Processing](#4.3).

Sources: [internal/domain/meter/model.go:55-81](), [internal/types/aggregation.go:49-59]()

---

## Usage Analytics and Reporting

FlexPrice provides robust reporting and cost analytics by leveraging ClickHouse query engines and pre-aggregated tables [internal/repository/clickhouse/event.go:219-225]().

- **Detailed Analytics**: `GetDetailedUsageAnalytics` handles rich filtering, grouping, and time-series aggregation [internal/domain/events/repository.go:53-55]().
- **Cost Calculation**: Integration with costsheet pricing allows real-time cost projection from raw usage quantities [internal/domain/events/repository.go:43-48]().
- **ReplacingMergeTree**: The `meter_usage` table utilizes ClickHouse `ReplacingMergeTree` for efficient deduplication and idempotent writes.

For details, see [Usage Analytics and Reporting](#4.4).

Sources: [internal/api/dto/events.go:93-137](), [internal/domain/events/repository.go:27-55]()

---

## Event Reprocessing and Backfill

When subscription rules, line items, or pricing models change retroactively, historical events must be reprocessed.

The repository layer provides `FindUnprocessedRawEvents` utilizing `ANTI JOIN` semantics against processed records [internal/domain/events/repository.go:62-64](). A dedicated backfill consumer group and Temporal workflows (`ReprocessEventsForPlanWorkflow`) orchestrate safe, ordered replays via `RawEventsReprocessingService` [internal/api/v1/events.go:24]().

For details, see [Event Reprocessing and Backfill](#4.5).

Sources: [internal/domain/events/repository.go:57-65](), [internal/api/v1/events.go:21-39]()

---

## Spend Notifications and Usage Alerts

To prevent bill shock, the platform includes a spend alert system evaluating customer usage against configured thresholds.

Inline evaluations (`EvaluateSpendAlertsForCustomer`) run directly within the meter usage tracking loop, utilizing alert scopes and the `alert_settings` configuration table. Debounced alerts are coordinated via Temporal workflows and delivered through webhook channels.

For details, see [Spend Notifications and Usage Alerts](#4.6).

Sources: [internal/api/v1/events.go:54-124]()

---

## Entitlement Grants and Time-Boxed Quotas

The `EntitlementGrant` system provides time-boxed usage quotas, tracking free units versus billable overages.

`EnsureGrants` manages grant lifecycles across subscription billing intervals. The system supports additive or parallel aggregation modes, automated quota exhaustion webhooks, and billing integration via `adjustMeterUsageGrants`.

For details, see [Entitlement Grants and Time-Boxed Quotas](#4.7).

Sources: [internal/domain/events/repository.go:42-45]()

---

