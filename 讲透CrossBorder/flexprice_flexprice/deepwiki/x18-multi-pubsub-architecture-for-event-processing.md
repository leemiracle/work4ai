<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Multi-PubSub Architecture for Event Processing · fetched 2026-11-17 -->

# Multi-PubSub Architecture for Event Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/ee/service/costsheet_usage_tracking.go](internal/ee/service/costsheet_usage_tracking.go)
- [internal/ee/service/event_consumption.go](internal/ee/service/event_consumption.go)
- [internal/ee/service/meter_usage_tracking.go](internal/ee/service/meter_usage_tracking.go)
- [internal/ee/service/onboarding.go](internal/ee/service/onboarding.go)
- [internal/ee/service/raw_event_consumption.go](internal/ee/service/raw_event_consumption.go)
- [internal/ee/service/wallet_balance_alert.go](internal/ee/service/wallet_balance_alert.go)
- [internal/kafka/base.go](internal/kafka/base.go)
- [internal/kafka/base_test.go](internal/kafka/base_test.go)
- [internal/kafka/consumer.go](internal/kafka/consumer.go)
- [internal/kafka/producer.go](internal/kafka/producer.go)
- [internal/pubsub/kafka/base.go](internal/pubsub/kafka/base.go)
- [internal/pubsub/kafka/base_test.go](internal/pubsub/kafka/base_test.go)
- [internal/pubsub/kafka/consumer.go](internal/pubsub/kafka/consumer.go)
- [internal/pubsub/kafka/producer.go](internal/pubsub/kafka/producer.go)
- [internal/pubsub/kafka/pubsub.go](internal/pubsub/kafka/pubsub.go)
- [internal/pubsub/router/router.go](internal/pubsub/router/router.go)
- [internal/pyroscope/pyroscope.go](internal/pyroscope/pyroscope.go)
- [internal/types/config.go](internal/types/config.go)
- [internal/types/pubsub.go](internal/types/pubsub.go)

</details>



## Purpose and Scope

This document describes the multi-consumer group architecture used for processing usage events through Kafka, specifically focusing on the **four separate consumer groups** (regular, backfill, lazy, and replay) that enable different processing modes and throughput characteristics for the event ingestion, feature usage tracking, and metering systems. This architecture allows FlexPrice to handle standard event processing, historical backfills, low-priority "lazy" processing, and event replay scenarios through dedicated Kafka topics and consumer groups with independent rate limiting and partitioning strategies.

For information about the V2 optimization pipeline that processes these events, see section 4.3.1. For aggregation strategies used after processing, see section 4.3.2.

Sources: [internal/ee/service/event_consumption.go:23-40](), [internal/ee/service/meter_usage_tracking.go:35-50]()

---

## Architecture Overview

The system utilizes distinct Kafka PubSub instances, each with its own consumer group, topic, and rate limiting configuration. While the ingestion layer manages the entry of events into Kafka, the background consumers handle the secondary processing of these events into specific usage records (metering) and enrichment.

### System Flow and Code Entities

The following diagram bridges the high-level data flow with the specific code entities responsible for each stage within the Kafka infrastructure, showing how services like `EventConsumptionService` and `MeterUsageTrackingService` interact with the `pubsubRouter.Router`.

Title: "Event Processing Data Flow and Code Entities"
```mermaid
graph TB
    subgraph "Ingestion_&_Routing"
        [API] -->|PublishEvent| [Router]
        [Router] == "internal/pubsub/router/router.go" ==> [RouterClass["Router"]]
    end
    
    subgraph "Processing_Services"
        [ECS] == "internal/ee/service/event_consumption.go" ==> [eventConsumptionService["eventConsumptionService"]]
        [FUTS] == "internal/ee/service/feature_usage_tracking.go" ==> [featureUsageTrackingService["featureUsageTrackingService"]]
        [MUTS] == "internal/ee/service/meter_usage_tracking.go" ==> [meterUsageTrackingService["meterUsageTrackingService"]]
        [CSUTS] == "internal/ee/service/costsheet_usage_tracking.go" ==> [costsheetUsageTrackingService["costsheetUsageTrackingService"]]
        [RECS] == "internal/ee/service/raw_event_consumption.go" ==> [rawEventConsumptionService["rawEventConsumptionService"]]
        [ONB] == "internal/ee/service/onboarding.go" ==> [onboardingService["onboardingService"]]
    end
    
    subgraph "Consumer_Groups"
        [CG_Reg] -- "Topic: events" --> [ECS]
        [CG_Lazy] -- "Topic: events_lazy" --> [ECS]
        [CG_Back] -- "Topic: events_backfill" --> [FUTS]
        [CG_Rep] -- "Topic: events_replay" --> [ECS]
        [CG_Raw] -- "Topic: raw_events" --> [RECS]
        [CG_Onboarding] -- "Topic: onboarding_events" --> [ONB]
    end
    
    subgraph "Storage"
        [ECS] -->|processMessage| [CH_Events["ClickHouse events"]]
        [MUTS] -->|processMessage| [CH_MeterUsage|ClickHouse meter_usage|]
        [CSUTS] -->|GetCostAnalyticsFromMeterUsage| [CH_MeterUsage_Read["ClickHouse meter_usage"]]
    end

    [RouterClass] -->|RegisterHandler| [ECS]
    [RouterClass] -->|RegisterHandlerLazy| [ECS]
    [RouterClass] -->|RegisterHandlerReplay| [ECS]
    [RouterClass] -->|RegisterHandler| [RECS]
    [RouterClass] -->|RegisterHandler| [ONB]
```
Sources: [internal/ee/service/event_consumption.go:210-250](), [internal/ee/service/meter_usage_tracking.go:135-184](), [internal/pubsub/router/router.go:136-199](), [internal/ee/service/costsheet_usage_tracking.go:136-157](), [internal/ee/service/raw_event_consumption.go:87-113](), [internal/ee/service/onboarding.go:203-205]()

---

## Kafka Configuration and Consumer Optimization

FlexPrice leverages the `Shopify/sarama` library under the hood, wrapped by `Watermill`. The system is optimized for high throughput and reliable delivery.

### Router and Middleware
The `Router` [internal/pubsub/router/router.go:19-26]() manages message flow and applies global middlewares:
- **Poison Queue**: Uses `middleware.PoisonQueue` [internal/pubsub/router/router.go:185-187]() to move failed messages to a DLQ after retries are exhausted.
- **Retry Strategy**: Implements exponential backoff with a maximum of 3 retries [internal/pubsub/router/router.go:191-199]().
- **Throttling**: Every service registers handlers with a `middleware.NewThrottle` based on its specific configuration [internal/ee/service/event_consumption.go:220-220](), [internal/ee/service/meter_usage_tracking.go:141-141]().
- **Tracing**: The `consumerContextMiddleware` [internal/pubsub/router/router.go:111-139]() starts a root span for every consumed message and attaches it to the message context.

### Consumer Tuning
The `NewConsumer` function [internal/kafka/consumer.go:24-61]() optimizes Sarama configurations for high-volume consumption:
- `Session.Timeout`: 45s to handle transient network issues or long-running batches [internal/kafka/consumer.go:36-36]().
- `Fetch.Max`: 10MB to increase throughput per fetch request [internal/kafka/consumer.go:38-38]().
- `MaxWaitTime`: 100ms to balance latency and batching efficiency [internal/kafka/consumer.go:40-40]().

Sources: [internal/pubsub/router/router.go:19-204](), [internal/ee/service/event_consumption.go:210-250](), [internal/kafka/consumer.go:24-61]()

---

## Specialized Consumer Groups and Processing Modes

FlexPrice isolates different types of background work into separate consumer groups to prevent head-of-line blocking and allow granular scaling.

### 1. Regular Processing
Used for real-time event ingestion. `EventConsumptionService` [internal/ee/service/event_consumption.go:210-235]() and `MeterUsageTrackingService` [internal/ee/service/meter_usage_tracking.go:135-156]() register handlers on the main `events` topic.
- **Use Case**: Standard usage events from active customers.
- **Rate Limiting**: Configured via `cfg.EventProcessing.RateLimit` or `cfg.MeterUsageTracking.RateLimit`.

### 2. Lazy Processing
Designed for "lazy-mode" tenants. This prevents high-volume, low-priority tenants from starving the main processing pipeline. Services like `EventConsumptionService` [internal/ee/service/event_consumption.go:238-264]() and `MeterUsageTrackingService` [internal/ee/service/meter_usage_tracking.go:163-184]() provide `RegisterHandlerLazy` methods.
- **Use Case**: Tenants with massive event volumes that do not require sub-second billing updates.
- **Topic**: `events_lazy`.

### 3. Backfill Processing
Specifically used for historical data. Reprocessing workflows utilize dedicated pubsub configurations to avoid impacting real-time traffic.
- **Use Case**: Reprocessing usage after a plan change or importing historical data.
- **Implementation**: Reprocessing is managed through the `RawEventsReprocessingService` and Temporal workflows (e.g., `ReprocessEventsForPlanWorkflow`).

### 4. Replay Processing
Allows for re-consuming the event stream. `EventConsumptionService` registers a replay handler [internal/ee/service/event_consumption.go:267-293]() that consumes from a dedicated replay topic.
- **Use Case**: Auditing, debugging, or correcting data in ClickHouse by re-running raw events.
- **Configuration**: Requires `cfg.EventProcessingReplay.Topic` to be set [internal/ee/service/event_consumption.go:276-276]().

### 5. Bulk Ingestion
FlexPrice supports high-volume ingestion via bulk topics. The `RegisterBulkHandler` in `EventConsumptionService` [internal/ee/service/event_consumption.go:114-141]() and `MeterUsageTrackingService` [internal/ee/service/meter_usage_tracking.go:190-218]() allows processing `EventBatch` messages for single-call bulk inserts into ClickHouse.

### 6. Raw Event Consumption
The `RawEventConsumptionService` [internal/ee/service/raw_event_consumption.go:87-113]() handles consuming raw event batches from the `raw_events` Kafka topic, transforming them, and then publishing them to the `events` topic for further processing. This acts as an initial ingestion and transformation layer.

### 7. Onboarding Events
The `OnboardingService` [internal/ee/service/onboarding.go:203-205]() has a dedicated consumer group for `onboarding_events`. This is used for generating synthetic demo data or handling specific onboarding workflows without affecting core event processing.

| Consumer Mode | Service Method | Config Rate Limit Key |
| :--- | :--- | :--- |
| **Regular** | `RegisterHandler` | `EventProcessing.RateLimit` |
| **Lazy** | `RegisterHandlerLazy` | `EventProcessingLazy.RateLimit` |
| **Replay** | `RegisterHandlerReplay` | `EventProcessingReplay.RateLimit` |
| **Bulk** | `RegisterBulkHandler` | `BulkEventConsumption.RateLimit` |
| **Raw Events** | `RegisterHandler` | `RawEventConsumption.RateLimit` |
| **Onboarding** | `RegisterHandler` | `OnboardingEvents.RateLimit` |
| **Alerts** | `RegisterHandler` | `WalletBalanceAlert.RateLimit` |

Sources: [internal/ee/service/event_consumption.go:114-293](), [internal/ee/service/meter_usage_tracking.go:135-218](), [internal/ee/service/wallet_balance_alert.go:160-185](), [internal/ee/service/raw_event_consumption.go:87-113](), [internal/ee/service/onboarding.go:203-205]()

---

## Implementation Details

### Deterministic Partitioning
To ensure events for the same customer are processed in order, the system uses a deterministic partition key.
- **Logic**: The key is a combination of `TenantID` and `ExternalCustomerID` [internal/ee/service/meter_usage_tracking.go:115-118]().
- **Message UUID**: Generated by appending nanosecond timestamps and random bits to the event ID to ensure uniqueness in Kafka while maintaining the original event ID for idempotency [internal/ee/service/meter_usage_tracking.go:120-120]().

### Context and Cancellation Management
The `Router` detaches handlers from the message context cancellation using `context.WithoutCancel` [internal/pubsub/router/router.go:166-166](). This ensures that a consumer-group rebalance or subscriber shutdown does not kill an in-flight handler mid-write, relying on idempotency and redelivery for safety.

### Specialized Tracking Services
Beyond core event ingestion, several other services utilize the Multi-PubSub architecture:
- **Wallet Balance Alerts**: `WalletBalanceAlertService` [internal/ee/service/wallet_balance_alert.go:160-185]() uses a dedicated topic and consumer group to process alerts triggered by usage or transactions.
- **Integration Events**: The `IntegrationEventsPubSub` [internal/types/pubsub.go:9-13]() is a named wrapper that allows Fx to inject independent pubsub instances for external system synchronization.

Title: "Wallet Alert and Integration Event Flow"
```mermaid
graph LR
    subgraph "Input_Topics"
        [WAT["Topic: wallet_alert"]] -- "Consumed by" --> [WBAS]
        [SET["Topic: system_events"]] -- "Consumed by" --> [IEH]
    end

    subgraph "Consumers"
        [WBAS] == "internal/ee/service/wallet_balance_alert.go" ==> [walletBalanceAlertService["walletBalanceAlertService"]]
        [IEH] == "internal/types/pubsub.go" ==> [IntegrationEventsPubSub["IntegrationEventsPubSub"]]
    end

    subgraph "Outputs"
        [walletBalanceAlertService] -->|processEvent| [AlertLogs["Alert Logs/Webhooks"]]
        [IntegrationEventsPubSub] -->|Dispatch| [Temporal["Temporal Workflows"]]
    end
```
Sources: [internal/ee/service/wallet_balance_alert.go:160-185](), [internal/types/pubsub.go:9-13](), [internal/pubsub/router/router.go:152-162]()

---

