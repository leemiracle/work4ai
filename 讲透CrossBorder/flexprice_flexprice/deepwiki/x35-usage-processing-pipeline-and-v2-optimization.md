<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Usage Processing Pipeline and V2 Optimization · fetched 2026-11-17 -->

# Usage Processing Pipeline and V2 Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/2026-08-11-plan-change-v2-erd.md](docs/design/2026-08-11-plan-change-v2-erd.md)
- [internal/domain/addonassociation/builder.go](internal/domain/addonassociation/builder.go)
- [internal/domain/price/model_test.go](internal/domain/price/model_test.go)
- [internal/ee/service/costsheet_usage_tracking.go](internal/ee/service/costsheet_usage_tracking.go)
- [internal/ee/service/event_consumption.go](internal/ee/service/event_consumption.go)
- [internal/ee/service/meter_usage_tracking.go](internal/ee/service/meter_usage_tracking.go)
- [internal/ee/service/onboarding.go](internal/ee/service/onboarding.go)
- [internal/ee/service/plan.go](internal/ee/service/plan.go)
- [internal/ee/service/plan_test.go](internal/ee/service/plan_test.go)
- [internal/ee/service/raw_event_consumption.go](internal/ee/service/raw_event_consumption.go)
- [internal/ee/service/wallet_balance_alert.go](internal/ee/service/wallet_balance_alert.go)
- [internal/pubsub/router/router.go](internal/pubsub/router/router.go)
- [internal/temporal/activities/customer/customer_activities.go](internal/temporal/activities/customer/customer_activities.go)
- [internal/temporal/activities/prepareprocessedevents/prepare_processed_events_activities.go](internal/temporal/activities/prepareprocessedevents/prepare_processed_events_activities.go)
- [internal/temporal/models/create_wallet_action_config_test.go](internal/temporal/models/create_wallet_action_config_test.go)
- [internal/temporal/models/customer_onboarding.go](internal/temporal/models/customer_onboarding.go)
- [internal/temporal/models/prepare_processed_events.go](internal/temporal/models/prepare_processed_events.go)
- [internal/temporal/models/workflow.go](internal/temporal/models/workflow.go)
- [internal/temporal/workflows/customer_onboarding_workflow.go](internal/temporal/workflows/customer_onboarding_workflow.go)
- [internal/temporal/workflows/prepare_processed_events_workflow.go](internal/temporal/workflows/prepare_processed_events_workflow.go)
- [internal/temporal/workflows/price_sync_v2_workflow.go](internal/temporal/workflows/price_sync_v2_workflow.go)
- [internal/types/creditgrant_expiry_test.go](internal/types/creditgrant_expiry_test.go)

</details>



## Purpose and Scope

The Usage Processing Pipeline is the **V2 quantity-only tracking pipeline** that consumes raw events from Kafka, matches them against active subscriptions and their meters, calculates usage quantities based on meter aggregation rules, and stores the resulting feature usage records in ClickHouse. This pipeline is implemented in `FeatureUsageTrackingService` and `MeterUsageTrackingService` to optimize for high-throughput event processing.

FlexPrice operates three parallel event processing pipelines:

| Pipeline | Service Interface | Table | Data Stored | Use Case |
|----------|-------------------|-------|-------------|----------|
| **V2 Feature Usage Tracking** | `FeatureUsageTrackingService` | `feature_usage` | Quantity only | High-volume usage tracking, real-time analytics |
| **V1 Event Post-Processing** | `EventPostProcessingService` | `events_processed` | Quantity + Cost | Legacy pipeline with cost calculation per event |
| **Meter Usage Tracking** | `MeterUsageTrackingService` | `meter_usage` | Raw meter quantity | Meter-level monitoring without subscription context |

This page details the **V2 optimization** logic, specifically the `prepareProcessedEventsV2` logic, customer onboarding integration, and the high-performance `MeterUsageTrackingService` pipeline which utilizes in-process caching and writes to the `meter_usage` table.

Sources: [internal/ee/service/meter_usage_tracking.go:31-50](), [internal/ee/service/event_consumption.go:22-40]()

---

## Pipeline Architecture and Multi-PubSub Model

The pipeline utilizes a multi-PubSub architecture to isolate different processing workloads. Each mode has its own Kafka consumer group and configurable rate limits. The `MeterUsageTrackingService` specifically manages three separate consumer groups to prevent bulk traffic from starving real-time streams.

### Processing Modes (Meter Usage)

| Mode | Topic | Consumer Group | Service Method |
|------|-------|----------------|----------------|
| **Normal** | `cfg.MeterUsageTracking.Topic` | `cfg.MeterUsageTracking.ConsumerGroup` | `RegisterHandler` |
| **Lazy** | `cfg.MeterUsageTrackingLazy.Topic` | `cfg.MeterUsageTrackingLazy.ConsumerGroup` | `RegisterHandlerLazy` |
| **Bulk** | `cfg.BulkMeterUsageTracking.Topic` | `cfg.BulkMeterUsageTracking.ConsumerGroup` | `RegisterBulkHandler` |

**V2 Usage Tracking Pipeline Architecture**

```mermaid
graph TB
    subgraph "Kafka_Topics"
        T_Normal["events"]
        T_Lazy["events_lazy"]
        T_Bulk["bulk-events"]
    end

    subgraph "MeterUsageTrackingService_Consumers"
        C_Normal["meter_usage_tracking_handler<br/>(Rate: cfg.MeterUsageTracking.RateLimit)"]
        C_Lazy["meter_usage_tracking_lazy_handler<br/>(Rate: cfg.MeterUsageTrackingLazy.RateLimit)"]
        C_Bulk["bulk_meter_usage_tracking_handler<br/>(Rate: cfg.BulkMeterUsageTracking.RateLimit)"]
    end

    ProcMsg["processMessage()"]
    ProcBulk["processBulkMessage()"]
    
    T_Normal --> C_Normal
    T_Lazy --> C_Lazy
    T_Bulk --> C_Bulk

    C_Normal & C_Lazy --> ProcMsg
    C_Bulk --> ProcBulk
    
    subgraph "Data_Persistence"
        ProcMsg --> SingleInsert["meterUsageRepo.InsertMeterUsage"]
        ProcBulk --> BulkInsert["meterUsageRepo.BulkInsertMeterUsage<br/>(Batch Size: 2000)"]
        SingleInsert & BulkInsert --> CH[("ClickHouse:<br/>meter_usage table")]
    end
```

Sources: [internal/ee/service/meter_usage_tracking.go:139-185](), [internal/pubsub/router/router.go:144-184]()

---

## V2 Optimization: Meter-First Lookup

The core of the V2 optimization lies in targeted resolution. Unlike the V1 pipeline which fetched all subscriptions for a customer first, V2 uses a "Meter-First" approach to filter candidate meters as early as possible based on the incoming `event_name`.

### Implementation Logic

1.  **Customer Resolution**: The `ResolveCustomerForUsageEvent` helper fetches the customer by `external_customer_id`. If the customer is not found, it triggers the `CustomerOnboardingWorkflow` via Temporal.
2.  **Meter Filtering**: The service filters events against meters using `checkMeterFilters`. It validates event properties against `meter.Filter` rules (e.g., checking if `region` matches `us-east-1`).
3.  **Quantity Extraction**: The `extractQuantity` method dispatches to specific logic based on `AggregationType`. For example, `AggregationCount` returns 1, while `AggregationSum` extracts a numeric value from event properties.
4.  **Unique Hash Generation**: To prevent double-counting, `generateUniqueHash` creates a deterministic ID. For `AggregationCountUnique`, it hashes the specific field value; for others, it uses the `event_id`.

### Natural Language to Code Entity Mapping

| System Concept | Code Entity / Method | Role |
|----------------|----------------------|------|
| **Meter Lookup** | `meter.Repository.List` | Filters meters by `event_name` |
| **Filter Logic** | `checkMeterFilters` | Validates event properties against meter filters |
| **Onboarding** | `ResolveCustomerForUsageEvent` | Triggers Temporal onboarding for new customers |
| **Deduplication** | `generateUniqueHash` | Creates stable keys for ClickHouse idempotency |

**V2 Lookup Optimization Sequence**

```mermaid
sequenceDiagram
    participant S as "MeterUsageTrackingService"
    participant C as "CustomerRepository"
    participant M as "MeterRepository"
    participant CH as "ClickHouse (meter_usage)"

    S->>C: GetByLookupKey(external_customer_id)
    Note over S,C: If not found, trigger Onboarding Workflow
    S->>M: List(EventName = event.EventName)
    M-->>S: List of candidate Meters
    loop For each Meter
        S->>S: checkMeterFilters(event, meter)
        S->>S: extractQuantity(event, meter)
        S->>S: generateUniqueHash(event, meter)
    end
    S->>CH: BulkInsertMeterUsage(records)
```

Sources: [internal/ee/service/meter_usage_tracking.go:31-60](), [internal/temporal/models/workflow.go:17-34]()

---

## MeterUsageTrackingService and In-Process Caching

The `MeterUsageTrackingService` handles raw meter-level tracking, skipping the complex subscription/price resolution required for billing to maximize ingestion speed [internal/ee/service/meter_usage_tracking.go:31-35]().

### In-Process Meter Caching
To avoid database lookups on every single event, the service uses an in-process meter cache. This is critical for high-volume environments where the same event names are processed repeatedly. The `meterUsageTrackingService` struct maintains these references through its `ServiceParams` [internal/ee/service/meter_usage_tracking.go:52-60]().

### Post-Insert Side Effects
After writing to ClickHouse, the service executes post-insert side effects to handle non-critical paths:
*   **Customer Resolution**: Ensures the `customer_id` is populated for the event.
*   **Usage Alerts**: Schedules a `UsageAlertWorkflow` in Temporal, which is debounced using a Redis lock (`PrefixUsageAlertSchedule`) to prevent spamming the workflow engine during event bursts.
*   **Spend Evaluation**: The system evaluates spend alerts for the resolved customer if configured in `UsageAlerts` settings.

Sources: [internal/ee/service/meter_usage_tracking.go:31-60](), [internal/ee/service/costsheet_usage_tracking.go:46-61]()

---

## Bulk Insert Batching

The pipeline is optimized for batch operations to suit ClickHouse's storage engine.

### Batching Logic
*   **Batch Size**: The `RegisterBulkHandler` processes `EventBatch` messages, which typically contain multiple events [internal/ee/service/event_consumption.go:146-160]().
*   **Repository Integration**: The `eventRepo.BulkInsertEvents` method handles the actual writing for raw events [internal/ee/service/event_consumption.go:193-201]().
*   **Meter Usage Batching**: In the `MeterUsageRepository`, records are chunked into sub-batches before being sent to ClickHouse using batch statements to ensure reliability and performance.

**Bulk Insert Data Flow**

```mermaid
graph LR
    API["Bulk Ingest API"]
    K["Kafka (bulk-events topic)"]
    Svc["eventConsumptionService"]
    Repo["EventRepository"]
    CH["ClickHouse (events table)"]

    API -- "RawEventBatch" --> K
    K -- "processBulkMessage" --> Svc
    Svc -- "BulkInsertEvents" --> Repo
    Repo -- "Batch Insert" --> CH
```

Sources: [internal/ee/service/event_consumption.go:111-141](), [internal/ee/service/event_consumption.go:146-207]()

---

## Customer Onboarding Workflow Integration

Automatic customer onboarding is a core feature of the processing pipeline, allowing the system to ingest events for previously unknown users without failing.

### Workflow Execution
1.  **Detection**: During event processing, if a customer lookup fails by lookup key, it checks if onboarding is enabled.
2.  **Temporal Trigger**: The system initiates the onboarding workflow (`WorkflowTypeCustomerOnboarding`) to create the customer record asynchronously [internal/temporal/models/workflow.go:18-24]().
3.  **Idempotent Execution**: Activities like `CreateCustomerActivity`, `CreateWalletActivity`, and `CreateSubscriptionActivity` ensure safe retries and idempotent state initialization [internal/temporal/activities/customer/customer_activities.go:40-42]().
4.  **Redis Guard**: A throttle lock is acquired to prevent redundant Temporal RPC calls during event bursts.

Sources: [internal/temporal/models/workflow.go:17-34](), [internal/temporal/activities/customer/customer_activities.go:40-106]()

---

