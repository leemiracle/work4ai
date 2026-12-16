<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · page 11 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/invoice.go](ent/invoice.go)
- [ent/invoice/invoice.go](ent/invoice/invoice.go)
- [ent/invoice/where.go](ent/invoice/where.go)
- [ent/invoice_create.go](ent/invoice_create.go)
- [ent/invoice_update.go](ent/invoice_update.go)
- [ent/schema/invoice.go](ent/schema/invoice.go)
- [ent/schema/meter.go](ent/schema/meter.go)
- [internal/api/dto/events.go](internal/api/dto/events.go)
- [internal/api/dto/invoice.go](internal/api/dto/invoice.go)
- [internal/api/dto/meter.go](internal/api/dto/meter.go)
- [internal/api/dto/price.go](internal/api/dto/price.go)
- [internal/api/dto/subscription.go](internal/api/dto/subscription.go)
- [internal/api/dto/subscription_test.go](internal/api/dto/subscription_test.go)
- [internal/api/v1/events.go](internal/api/v1/events.go)
- [internal/api/v1/invoice.go](internal/api/v1/invoice.go)
- [internal/api/v1/meter.go](internal/api/v1/meter.go)
- [internal/api/v1/price.go](internal/api/v1/price.go)
- [internal/api/v1/subscription.go](internal/api/v1/subscription.go)
- [internal/domain/events/repository.go](internal/domain/events/repository.go)
- [internal/domain/invoice/model.go](internal/domain/invoice/model.go)
- [internal/domain/invoice/repository.go](internal/domain/invoice/repository.go)
- [internal/domain/meter/model.go](internal/domain/meter/model.go)
- [internal/domain/price/model.go](internal/domain/price/model.go)
- [internal/ee/service/subscription.go](internal/ee/service/subscription.go)
- [internal/ee/service/subscription_addon.go](internal/ee/service/subscription_addon.go)
- [internal/ee/service/subscription_change_test.go](internal/ee/service/subscription_change_test.go)
- [internal/ee/service/subscription_line_item.go](internal/ee/service/subscription_line_item.go)
- [internal/ee/service/subscription_line_item_test.go](internal/ee/service/subscription_line_item_test.go)
- [internal/ee/service/subscription_test.go](internal/ee/service/subscription_test.go)
- [internal/ee/service/subscription_threshold_billing_test.go](internal/ee/service/subscription_threshold_billing_test.go)
- [internal/ee/service/subscription_timezone_test.go](internal/ee/service/subscription_timezone_test.go)
- [internal/interfaces/service.go](internal/interfaces/service.go)
- [internal/repository/clickhouse/aggregators.go](internal/repository/clickhouse/aggregators.go)
- [internal/repository/clickhouse/event.go](internal/repository/clickhouse/event.go)
- [internal/repository/ent/invoice.go](internal/repository/ent/invoice.go)
- [internal/repository/ent/price.go](internal/repository/ent/price.go)
- [internal/testutil/inmemory_event_store.go](internal/testutil/inmemory_event_store.go)
- [internal/testutil/inmemory_invoice_store.go](internal/testutil/inmemory_invoice_store.go)
- [internal/types/aggregation.go](internal/types/aggregation.go)
- [internal/types/aggregation_test.go](internal/types/aggregation_test.go)
- [internal/types/invoice.go](internal/types/invoice.go)
- [internal/types/price.go](internal/types/price.go)
- [internal/types/price_test.go](internal/types/price_test.go)
- [internal/types/subscription.go](internal/types/subscription.go)

</details>





This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within the FlexPrice billing platform. It serves as a reference for onboarding engineers to understand how natural language business requirements map to specific code entities and data structures.

---

## Core Billing Concepts

### Subscription Line Item (SLI)
The fundamental unit of a subscription that links a `Subscription` to a specific `Price`. It defines *what* is being billed, the quantity, and any overrides.
*   **Implementation**: Defined by the `SubscriptionLineItem` model and handled via `listSubscriptionLineItemsForUsageWindow` [internal/ee/service/subscription.go:49-61]().
*   **Data Flow**: Initialized during subscription creation in `subscriptionService.createSubscription` [internal/ee/service/subscription.go:74-143]() and persisted via repository interfaces.
*   **Key Logic**: Line items track `price_id`, `quantity`, and temporal boundaries such as `StartDate` and `EndDate` [internal/api/dto/subscription.go:68-69]().

Sources: [internal/ee/service/subscription.go:49-61](), [internal/ee/service/subscription.go:74-143](), [internal/api/dto/subscription.go:68-69]()

### Billing Anchor
The reference point in time used to determine the start of billing periods and the alignment of recurring charges or usage windows.
*   **Anniversary Billing**: The anchor defaults to the subscription's start timestamp [internal/ee/service/subscription.go:171-177]().
*   **Calendar Billing**: Calculated to align with specific calendar boundaries using `CalculateCalendarBillingAnchor` [internal/ee/service/subscription.go:173-174]().
*   **Usage Aggregation**: Supports custom monthly periods via the `BillingAnchor` field in `GetUsageRequest` [internal/api/dto/events.go:108-123]().

Sources: [internal/ee/service/subscription.go:171-177](), [internal/ee/service/subscription.go:173-174](), [internal/api/dto/events.go:108-123]()

### Commitment Pricing
A contract mechanism where a customer agrees to a minimum spend or quantity, with optional true-up billing for shortfalls.
*   **Configuration**: Defined via `LineItemCommitmentConfig` carrying `CommitmentAmount`, `CommitmentQuantity`, and `CommitmentType` [internal/api/dto/subscription.go:76-90]().
*   **Validation**: Validated through `LineItemCommitmentConfig.Validate` to enforce mutual exclusivity between amount and quantity commitments [internal/api/dto/subscription.go:148-178]().

Sources: [internal/api/dto/subscription.go:76-90](), [internal/api/dto/subscription.go:148-178]()

### Natural Language to Code: Subscription & Pricing Domain

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Plan["Subscription Plan"]
        NL_Price["Price Point"]
        NL_Sub["Active Subscription"]
        NL_SLI["Subscription Line Item"]
    end

    subgraph "Code Entity Space"
        Code_Plan["plan.Plan"]
        Code_Price["price.Price"]
        Code_Sub["subscription.Subscription"]
        Code_SLI["subscription.SubscriptionLineItem"]
    end

    NL_Plan --> Code_Plan
    NL_Price --> Code_Price
    NL_Sub --> Code_Sub
    NL_SLI --> Code_SLI
```
Sources: [internal/api/dto/subscription.go:10-13](), [internal/ee/service/subscription.go:11-21](), [internal/domain/price/model.go:36-146]()

---

## Usage and Metering Jargon

### Meter and Aggregation
A meter defines how raw telemetry events are aggregated into billable usage metrics.
*   **Aggregation Types**: Supported strategies include `COUNT`, `SUM`, `MAX`, `AVG`, `LATEST`, `COUNT_UNIQUE`, `SUM_WITH_MULTIPLIER`, and `WEIGHTED_SUM` [internal/api/dto/events.go:99]().
*   **Bucketing**: `BucketSize` windows meter aggregation for price calculations, defined in `CreatePriceRequest` [internal/api/dto/price.go:39-40]().

Sources: [internal/api/dto/events.go:99](), [internal/api/dto/price.go:39-40]()

### Event Ingestion Pipeline
The asynchronous ingestion flow responsible for receiving raw telemetry and writing it to analytical storage.
*   **Request Contract**: Events enter via `IngestEventRequest` and are converted using `IngestEventRequest.ToEvent` [internal/api/dto/events.go:26-91]().
*   **Persistence**: Handled via `EventRepository.InsertEvent` [internal/repository/clickhouse/event.go:68-125]() and `EventRepository.BulkInsertEvents` [internal/repository/clickhouse/event.go:128-212]().

Sources: [internal/api/dto/events.go:26-91](), [internal/repository/clickhouse/event.go:68-125](), [internal/repository/clickhouse/event.go:128-212]()

### Natural Language to Code: Event Ingestion & Analytics Pipeline

```mermaid
graph LR
    subgraph "Ingestion API"
        Req["dto.IngestEventRequest"] --> Convert["IngestEventRequest.ToEvent() internal/api/dto/events.go:79-91"]
    end

    subgraph "ClickHouse Storage"
        Convert --> Insert["EventRepository.InsertEvent() internal/repository/clickhouse/event.go:68-125"]
        Bulk["dto.BulkIngestEventRequest"] --> BulkInsert["EventRepository.BulkInsertEvents() internal/repository/clickhouse/event.go:128-212"]
    end

    subgraph "Analytics Engine"
        Query["EventRepository.GetUsage() internal/repository/clickhouse/event.go:219-225"] --> Scan["scanBucketedRow() internal/repository/clickhouse/event.go:50-66"]
    end
```
Sources: [internal/api/dto/events.go:26-91](), [internal/repository/clickhouse/event.go:68-212](), [internal/repository/clickhouse/event.go:219-225](), [internal/repository/clickhouse/event.go:50-66]()

---

## Wallet and Credits System

### Wallet Operation
A transactional update to a customer's prepaid or postpaid balance.
*   **Interface**: Managed through the `WalletService` interface supporting operations like `CreateWallet`, `TopUpWallet`, `DebitWallet`, and `CreditWallet` [internal/interfaces/service.go:28-44]().
*   **Balance Calculation**: Real-time balance evaluation incorporates pending usage charges and unpaid invoices via `GetWalletBalance` and `GetWalletBalanceV2` [internal/interfaces/service.go:28-44]().

Sources: [internal/interfaces/service.go:28-44]()

---

## Technical Infrastructure and Patterns

### Ent ORM
The Go entity framework used for PostgreSQL interactions, schema definitions, and transactional mutations.
*   **Implementation**: Repositories leverage client transaction wrappers, such as `invoiceRepository.Create` [internal/repository/ent/invoice.go:40-142]() and `invoiceRepository.CreateWithLineItems` [internal/repository/ent/invoice.go:145-191]().

Sources: [internal/repository/ent/invoice.go:40-142](), [internal/repository/ent/invoice.go:145-191]()

### Data Transfer Objects (DTO)
Standardized structures for API contracts that isolate external payloads from internal domain models.
*   **Examples**: `SubscriptionPhaseCreateRequest` [internal/api/dto/subscription.go:19-39](), `CreateInvoiceRequest` [internal/api/dto/invoice.go:74-169](), and `CreatePriceRequest` [internal/api/dto/price.go:17-60]().

Sources: [internal/api/dto/subscription.go:19-39](), [internal/api/dto/invoice.go:74-169](), [internal/api/dto/price.go:17-60]()

---

## Technical Abbreviations Table

| Abbreviation | Full Term | Context | Code Pointer |
| :--- | :--- | :--- | :--- |
| **DTO** | Data Transfer Object | API request/response validation contracts | `internal/api/dto/` |
| **SLI** | Subscription Line Item | Link between subscription and pricing | `internal/ee/service/subscription.go:49` |
| **EE** | Enterprise Edition | Advanced features (Timezones, Costsheets) | `internal/ee/` |
| **ENT** | Ent ORM | Entity framework for PostgreSQL persistence | `internal/repository/ent/` |
| **CH** | ClickHouse | OLAP database for telemetry and meter usage | `internal/repository/clickhouse/` |
| **CG** | Credit Grant | Automated credit allocation system | `internal/ee/service/subscription_test.go:198` |
| **DI** | Dependency Injection | Uber Fx application wiring and lifecycle | `cmd/server/main.go` |
| **DLQ** | Dead Letter Queue | Kafka topic for failed event processing | `internal/config/config.yaml` |

Sources: [internal/api/dto/subscription.go](), [internal/repository/ent/invoice.go](), [internal/repository/clickhouse/event.go](), [internal/ee/service/subscription.go:49](), [internal/ee/service/subscription_test.go:198]()