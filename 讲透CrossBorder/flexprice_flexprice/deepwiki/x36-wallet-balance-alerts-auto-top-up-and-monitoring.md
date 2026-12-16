<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Wallet Balance Alerts, Auto Top-up, and Monitoring · fetched 2026-11-17 -->

# Wallet Balance Alerts, Auto Top-up, and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/schema/alertsettings.go](ent/schema/alertsettings.go)
- [internal/api/dto/alert.go](internal/api/dto/alert.go)
- [internal/ee/service/alert.go](internal/ee/service/alert.go)
- [internal/ee/service/alert_evaluation_test.go](internal/ee/service/alert_evaluation_test.go)
- [internal/ee/service/alert_test.go](internal/ee/service/alert_test.go)
- [internal/ee/service/alertlogs.go](internal/ee/service/alertlogs.go)
- [internal/ee/service/costsheet_usage_tracking.go](internal/ee/service/costsheet_usage_tracking.go)
- [internal/ee/service/event_consumption.go](internal/ee/service/event_consumption.go)
- [internal/ee/service/meter_usage_tracking.go](internal/ee/service/meter_usage_tracking.go)
- [internal/ee/service/meter_usage_tracking_post_insert.go](internal/ee/service/meter_usage_tracking_post_insert.go)
- [internal/ee/service/meter_usage_tracking_test.go](internal/ee/service/meter_usage_tracking_test.go)
- [internal/ee/service/onboarding.go](internal/ee/service/onboarding.go)
- [internal/ee/service/raw_event_consumption.go](internal/ee/service/raw_event_consumption.go)
- [internal/ee/service/wallet_balance_alert.go](internal/ee/service/wallet_balance_alert.go)
- [internal/pubsub/router/router.go](internal/pubsub/router/router.go)
- [internal/temporal/activities/alerts/alerts.go](internal/temporal/activities/alerts/alerts.go)
- [internal/temporal/models/usage_alert.go](internal/temporal/models/usage_alert.go)
- [internal/temporal/workflows/usage_alert_workflow.go](internal/temporal/workflows/usage_alert_workflow.go)
- [internal/types/alert.go](internal/types/alert.go)

</details>



## Purpose and Scope

This document details the architecture, implementation, and operational workflows for FlexPrice's wallet balance alert system, threshold configuration, alert logging, the Kafka-based `WalletBalanceAlertService` pipeline, and the auto top-up cooloff and in-flight guard system. This subsystem ensures prepaid and hybrid wallets are monitored in real-time as usage events stream through the system, automatically triggering notifications, webhooks, or automated balance top-ups when credit levels breach configured thresholds.

---

## 1. Wallet Balance Alert System & Integration Points

The wallet balance alert system monitors wallet credit balances and triggers notifications when balances fall below configured thresholds. Alerts are evaluated at three key integration points across the system:

1.  **Feature Usage Processing**: Triggered after usage events are processed and debited from customer wallets [internal/ee/service/wallet.go:70-72]().
2.  **Wallet Transactions**: Triggered after credits are explicitly added or removed via manual or programmatic adjustments [internal/ee/service/wallet.go:76-78]().
3.  **Real-time Usage Evaluation**: Triggered during the `meter_usage` processing pipeline to detect threshold breaches before billing cycles conclude [internal/ee/service/meter_usage_tracking_post_insert.go:49-51]().

The core orchestration resides in `EvaluateAlertsForWallet`, which resolves alert settings, checks for short-circuits (when no alerts or auto-top-up are configured), fetches real-time balances, and executes wallet alerts, feature alerts, and auto-top-up handlers in sequence [internal/ee/service/wallet.go:122-130]().

Sources: [internal/ee/service/wallet.go:70-130](), [internal/ee/service/meter_usage_tracking_post_insert.go:49-51]()

---

## 2. Kafka-Based `WalletBalanceAlertService` Pipeline

The system decouples real-time usage processing from alert evaluation by publishing asynchronous events to a Kafka topic (`wallet_alert`), processed by the `WalletBalanceAlertService` pipeline.

### Pipeline Architecture

When usage events impact a wallet balance, a `WalletBalanceAlertEvent` is dispatched:
-   **Deterministic Partitioning**: Messages are partitioned by `tenant_id` and `customer_id` to ensure strict ordering and single-consumer processing per customer [internal/ee/service/wallet_balance_alert.go:99-101]().
-   **Rate Limiting and Throttling**: Consumers employ Watermill throttle middleware (`middleware.NewThrottle`) to regulate alert evaluation bursts [internal/ee/service/wallet_balance_alert.go:167-167]().
-   **Resilience and DLQ**: Handlers are wired into the `pubsubRouter.Router` with automatic Poison Queue and Dead Letter Queue (DLQ) routing for failed evaluations [internal/pubsub/router/router.go:144-184]().

### Code Entity Mapping: Kafka Pipeline Components

Title: "Wallet Balance Alert Pipeline Components"
```mermaid
classDiagram
    class WalletBalanceAlertService {
        <<interface>>
        +PublishEvent(ctx, event)
        +RegisterHandler(router, cfg)
    }
    class walletBalanceAlertService {
        -pubSub pubsub.PubSub
        -cache cache.InMemoryCache
        +processMessage(ctx, msg)
        +processEvent(ctx, event)
    }
    class MeterUsageTrackingService {
        <<interface>>
        +PublishEvent(ctx, event)
        +RegisterHandler(router, cfg)
    }
    class Router {
        +AddNoPublishHandler(name, topic, dlq, sub, handler, middlewares)
    }

    WalletBalanceAlertService <|.. walletBalanceAlertService : "Implements"
    MeterUsageTrackingService ..> WalletBalanceAlertService : "Triggers via Kafka"
    walletBalanceAlertService ..> Router : "Registers via AddNoPublishHandler"
```

Sources: [internal/ee/service/wallet_balance_alert.go:99-101](), [internal/ee/service/wallet_balance_alert.go:167-167](), [internal/pubsub/router/router.go:144-184]()

---

## 3. Auto Top-up and In-Flight/Cooloff Guard System

FlexPrice implements an authoritative auto top-up guard system to prevent duplicate top-up charges (burst triggers) caused by rapid-fire usage events.

### Guard Mechanisms

1.  **In-Flight Guard**: Before initiating a top-up checkout session, the system queries for any `PENDING` transactions or active `CheckoutSession` records associated with the wallet to guarantee an existing top-up is not already inflight.
2.  **Ledger-Authoritative Guard**: The system checks the authoritative transaction ledger via `GetLastAutoTopupTransactionForWallet`. If a successful top-up occurred within the configured `cooldown_duration`, the new request is suppressed.
3.  **Cooldown Configuration**: Configured via `SettingKeyWalletTopupConfig` (`types.SettingKeyWalletTopupConfig`), users define cooling periods and threshold triggers [internal/types/alert.go:101-110]().
4.  **Temporal Idempotency**: Retries managed by Temporal workflows combine a deterministic `autoTopupIdempotencySeed` with the wallet ID to preserve idempotency across activity retries [internal/ee/service/alert.go:56-58]().

### Data Flow: Auto Top-up Guard

Title: "Auto Top-up Cooloff Logic"
```mermaid
graph TD
    Start([Start_Evaluation]) --> CheckPending["Check_Pending_Transactions_Or_Sessions"]
    CheckPending -- "Exists" --> ExitAbort["Abort_TopUp_InFlight"]
    CheckPending -- "None" --> GetLast["GetLastAutoTopupTransactionForWallet"]
    GetLast --> ValidateCooldown["Validate_Cooldown_Duration"]
    ValidateCooldown -- "In_Cooldown" --> ExitAbort2["Suppress_TopUp"]
    ValidateCooldown -- "Expired" --> TriggerTopup["TopUpWallet_Or_CreateCheckoutSession"]
    TriggerTopup --> End([Complete])
```

Sources: [internal/ee/service/alert.go:56-58](), [internal/types/alert.go:101-110]()

---

## 4. Alert Configuration, Settings, and State Management

Alert thresholds and auto top-up parameters are managed dynamically through the Settings service repository (`domainSettings.Repository`) and validated using struct tags and validation rules [internal/types/alert.go:101-110]().

### Setting Keys

| Setting Key | Target Struct | Purpose |
| :--- | :--- | :--- |
| `wallet_balance_alert_config` | `SettingKeyWalletBalanceAlertConfig` | Threshold percentages or absolute amounts for balance alerts [internal/types/alert.go:101-110]() |
| `wallet_topup_config` | `SettingKeyWalletTopupConfig` | Auto top-up trigger amounts, default top-up sizes, and cooldown windows [internal/types/alert.go:101-110]() |
| `bonus_credits_topup_config` | `SettingKeyBonusCreditsTopupConfig` | Slab-based settings for bonus credits applied during top-ups [internal/types/alert.go:101-110]() |

### Evaluation Logic & Timeouts

To prevent high-throughput event consumers from blocking on database locks or complex balance derivations, real-time balance computation is bounded by a strict timeout (`walletBalanceComputeTimeout` = 8s). If computation exceeds this window, the system falls back to the most recent cached balance retrieved via `GetWalletBalanceFromCache` [internal/ee/service/wallet.go:53-55]().

Sources: [internal/ee/service/wallet.go:53-65](), [internal/types/alert.go:101-110]()

---

## 5. Real-Time Balance Monitoring and Cache Strategy

Scaling real-time balance alerts across thousands of concurrent metered events requires balancing read consistency with low latency.

### Cached Balance Retrieval

The `GetWalletBalanceFromCache` method accepts a `maxLiveSeconds` parameter to control cache staleness. When `maxLiveSeconds` is non-nil, cached entries older than the threshold are bypassed in favor of live recalculation, while fresh entries are served directly from Redis [internal/ee/service/wallet.go:53-55]().

### Event Processing Modes

The `MeterUsageTrackingService` utilizes dedicated Kafka consumer groups to partition incoming metering workloads based on latency and throughput priorities:
-   **Regular Mode (`RegisterHandler`)**: Standard throughput processing with throttle middleware [internal/ee/service/meter_usage_tracking.go:138-160]().
-   **Lazy Mode (`RegisterHandlerLazy`)**: Dedicated consumer group for lazy-mode tenants (`events_lazy` topic) to prevent resource contention [internal/ee/service/meter_usage_tracking.go:167-185]().
-   **Bulk Mode (`RegisterBulkHandler`)**: High-volume batch ingestion processing `RawEventBatch` payloads [internal/ee/service/meter_usage_tracking.go:46-50]().

Sources: [internal/ee/service/wallet.go:53-55](), [internal/ee/service/meter_usage_tracking.go:35-50]()

---

