<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Subscription Line Items and Pricing · fetched 2026-11-17 -->

# Subscription Line Items and Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/schema/subscription_line_item.go](ent/schema/subscription_line_item.go)
- [ent/subscriptionlineitem.go](ent/subscriptionlineitem.go)
- [ent/subscriptionlineitem/subscriptionlineitem.go](ent/subscriptionlineitem/subscriptionlineitem.go)
- [ent/subscriptionlineitem/where.go](ent/subscriptionlineitem/where.go)
- [ent/subscriptionlineitem_create.go](ent/subscriptionlineitem_create.go)
- [ent/subscriptionlineitem_update.go](ent/subscriptionlineitem_update.go)
- [internal/api/dto/subscription_line_item.go](internal/api/dto/subscription_line_item.go)
- [internal/api/dto/subscription_line_item_test.go](internal/api/dto/subscription_line_item_test.go)
- [internal/domain/subscription/line_item.go](internal/domain/subscription/line_item.go)
- [internal/domain/subscription/line_item_repository.go](internal/domain/subscription/line_item_repository.go)
- [internal/domain/subscription/repository.go](internal/domain/subscription/repository.go)
- [internal/ee/service/subscription_plan_swap_test.go](internal/ee/service/subscription_plan_swap_test.go)
- [internal/repository/ent/subscription.go](internal/repository/ent/subscription.go)
- [internal/repository/ent/subscription_line_item.go](internal/repository/ent/subscription_line_item.go)
- [internal/testutil/inmemory_subscription_line_item_store.go](internal/testutil/inmemory_subscription_line_item_store.go)
- [internal/testutil/inmemory_subscription_store.go](internal/testutil/inmemory_subscription_store.go)
- [internal/types/commitment.go](internal/types/commitment.go)
- [internal/types/commitment_test.go](internal/types/commitment_test.go)
- [internal/types/subscription_line_item_filter.go](internal/types/subscription_line_item_filter.go)

</details>



## Purpose and Scope

This document explains the technical implementation of subscription line items in FlexPrice (`SubscriptionLineItem`). Subscription line items serve as the essential link between a subscription and its associated prices, defining what is being billed, at what quantity, and under what specific pricing terms. This section covers data structures, the creation of inline subscription-scoped prices via `SubscriptionPriceCreateRequest`, price overrides, quantity management, cadence compatibility rules, and commitment pricing (minimum spend and time-of-day buckets).

For the broader subscription lifecycle, refer to [2.1.3 Subscription Lifecycle and State Management](). For details on how these items are transformed into invoices, see [2.2 Billing Calculation Engine]().

Sources: [internal/domain/subscription/line_item.go:14-59](), [internal/api/dto/subscription_line_item.go:16-112]()

---

## Subscription Line Item Architecture

Subscription line items are the atomic units of a subscription's cost structure. They capture a snapshot of pricing at the time of association or point to specific subscription-scoped price overrides.

### Core Data Model

The `SubscriptionLineItem` domain entity bridges the `Subscription` and `Price` domains. It stores critical billing metadata such as quantity, billing periods, and commitment configurations.

**Diagram: Subscription Line Item Domain Relationships**
```mermaid
classDiagram
    class "SubscriptionLineItem" {
        +string ID
        +string SubscriptionID
        +string CustomerID
        +string PriceID
        +string EntityID
        +SubscriptionLineItemEntityType EntityType
        +PriceType PriceType
        +decimal.Decimal Quantity
        +BillingPeriod BillingPeriod
        +int BillingPeriodCount
        +time.Time StartDate
        +time.Time EndDate
        +CommitmentType CommitmentType
        +decimal.Decimal CommitmentAmount
        +decimal.Decimal CommitmentQuantity
        +types.TimeOfDayBuckets CommitmentTimeBuckets
    }

    class "Subscription" {
        +string ID
        +SubscriptionStatus SubscriptionStatus
        +string Currency
        +[]SubscriptionLineItem LineItems
    }

    class "Price" {
        +string ID
        +PriceType Type
        +BillingModel BillingModel
        +string Currency
    }

    "Subscription" "1" *-- "many" "SubscriptionLineItem" : "contains"
    "SubscriptionLineItem" "many" --> "1" "Price" : "references"
```
Sources: [internal/domain/subscription/line_item.go:15-59](), [ent/schema/subscription_line_item.go:28-195]()

### Entity Classification

Line items track their origin via the `EntityType` field (`types.InvoiceLineItemEntityType`), allowing the system to distinguish between core plan features, optional addons, or custom subscription-specific items.

| Type | Constant | Description |
| :--- | :--- | :--- |
| **Plan** | `plan` | Standard line items derived from the base Plan prices. |
| **Addon** | `addon` | Items added via the Addon system (`AddonAssociationID`). |
| **Subscription** | `subscription` | Custom line items or overrides unique to a specific subscription. |

Sources: [ent/schema/subscription_line_item.go:54-60](), [internal/domain/subscription/line_item.go:19-20](), [internal/types/subscription.go:75-79]()

---

## Creation and Price Resolution

When a line item is added to a subscription via service methods, the system resolves whether to use an existing price or create a new subscription-scoped price override inline.

### Price Resolution Logic

The `dto.CreateSubscriptionLineItemRequest` DTO allows providing either an existing `price_id` or a `price` object (represented by `dto.SubscriptionPriceCreateRequest`) for inline creation.

**Diagram: Price Resolution Flow**
```mermaid
graph TD
    A["dto.CreateSubscriptionLineItemRequest"] --> B{"Price Object Provided?"}
    B -- "Yes" --> C["Prepare Subscription-Scoped Price"]
    C --> D["dto.SubscriptionPriceCreateRequest.ToCreatePriceRequest(sub)"]
    D --> E["NewPriceService.CreatePrice (inside DB.WithTx)"]
    B -- "No" --> F["Fetch Existing PriceID"]
    F --> G["Validate Price Currency/Status"]
    E --> H["Construct SubscriptionLineItem"]
    G --> H
    H --> I["subscriptionLineItemRepository.Create"]
```
Sources: [internal/api/dto/subscription_line_item.go:87-112](), [internal/api/dto/subscription_line_item.go:45-83](), [internal/repository/ent/subscription_line_item.go:55-153]()

**Key Implementation Details:**
1. **Inline Creation**: If the request contains a `Price` object (`dto.SubscriptionPriceCreateRequest`), the system invokes `ToCreatePriceRequest(sub)` to set `EntityType = PRICE_ENTITY_TYPE_SUBSCRIPTION` and `EntityID = sub.ID` [internal/api/dto/subscription_line_item.go:45-83]().
2. **Transaction Safety**: Inline price creation and subscription line item persistence execute within database transactions to ensure atomicity [internal/repository/ent/subscription_line_item.go:55-153]().
3. **Cadence Compatibility**: The system verifies billing period compatibility between the subscription cadence and line items.

Sources: [internal/api/dto/subscription_line_item.go:45-83](), [internal/repository/ent/subscription_line_item.go:55-153]()

---

## Commitment Pricing Configuration

FlexPrice supports commitment-based pricing, where a customer agrees to a minimum spend or quantity. If actual usage falls below this threshold, true-up mechanisms can be applied.

### Configuration Parameters

Commitments are configured via fields on the `subscription.SubscriptionLineItem` domain model and validated via DTO structures.

| Field | Type | Description |
| :--- | :--- | :--- |
| `CommitmentAmount` | `decimal.Decimal` | The minimum monetary amount committed. |
| `CommitmentQuantity` | `decimal.Decimal` | The minimum usage quantity committed. |
| `CommitmentType` | `types.CommitmentType` | Either `amount` or `quantity` [internal/types/commitment.go:12-19](). |
| `CommitmentOverageFactor` | `decimal.Decimal` | Multiplier for usage exceeding the commitment. |
| `CommitmentTrueUpEnabled` | `bool` | If true, applies a true-up fee when usage is below commitment. |
| `CommitmentWindowed`| `bool` | If true, commitment is evaluated per window instead of per billing period. |
| `CommitmentDuration` | `types.BillingPeriod` | The time frame of the commitment. |
| `CommitmentTimeBuckets` | `types.TimeOfDayBuckets` | Defines specific UTC day ranges for per-bucket commitments [internal/types/commitment.go:113-113](). |

Sources: [internal/domain/subscription/line_item.go:42-49](), [internal/api/dto/subscription_line_item.go:104-111](), [ent/schema/subscription_line_item.go:154-193]()

### Time-of-Day Buckets

The system allows defining specific time windows (e.g., peak vs. off-peak) via `types.TimeOfDayBuckets`. Each bucket can carry its own `PriceID` and commitment values [internal/types/commitment.go:65-86]().

- **Validation**: `CommitmentBucketRequest.Validate` ensures that every bucket has a valid `types.Bucket` range, positive `CommitmentValue`, and an `OverageFactor` of at least `1.0` [internal/api/dto/subscription_line_item_test.go:18-172](), [internal/types/commitment.go:146-178]().
- **Materialization**: Bucket price definitions are instantiated as subscription-scoped prices during line item initialization [internal/api/dto/subscription_line_item.go:45-78]().

Sources: [internal/types/commitment.go:39-178](), [internal/api/dto/subscription_line_item_test.go:18-172]()

---

## Lifecycle and Temporal Management

Line items use effective dates and status flags to maintain billing integrity and historical accuracy.

### Effective Date Handling

The `IsActive(t time.Time)` method in `subscription.SubscriptionLineItem` determines if an item is active and eligible for billing or usage processing at reference time `t` [internal/domain/subscription/line_item.go:72-88]().

```go
func (li *SubscriptionLineItem) IsActive(t time.Time) bool {
	if li.Status != types.StatusPublished {
		return false
	}
	if li.StartDate.IsZero() {
		return false
	}
	if li.StartDate.After(t) {
		return false
	}
	if !li.EndDate.IsZero() && li.EndDate.Before(t) {
		return false
	}
	return true
}
```
Sources: [internal/domain/subscription/line_item.go:72-88]()

### Termination and Updates

- **Usage Checks**: `IsUsage()` checks if `PriceType == PRICE_TYPE_USAGE` and `MeterID != ""` [internal/domain/subscription/line_item.go:90-92]().
- **One-Time Checks**: `IsOneTime()` checks `BillingPeriod == BILLING_PERIOD_ONETIME` [internal/domain/subscription/line_item.go:96-98]().
- **Commitment Checks**: `HasCommitment()`, `HasAnyCommitment()`, and `HasTrueUpEnabled()` evaluate commitment criteria [internal/domain/subscription/line_item.go:105-137]().

Sources: [internal/domain/subscription/line_item.go:72-137]()

---

## Data Access and Persistence

The `subscriptionLineItemRepository` implements `subscription.LineItemRepository` using the Ent ORM against PostgreSQL [internal/repository/ent/subscription_line_item.go:23-36]().

### Multi-Tenant Isolation

Every database operation queries or writes with `tenant_id` and `environment_id` scopes derived from the request context.

**Diagram: Repository Persistence Sequence**
```mermaid
sequenceDiagram
    participant Svc as "subscriptionService"
    participant Repo as "subscriptionLineItemRepository"
    participant DB as "postgres.IClient"

    Svc->>Repo: Create(ctx, item)
    Repo->>Repo: StartRepositorySpan(ctx, "subscription_line_item", "create")
    Repo->>Repo: types.GetEnvironmentID(ctx)
    Repo->>DB: client.SubscriptionLineItem.Create().SetTenantID(...).SetEnvironmentID(...)
    DB-->>Repo: result
    Repo-->>Svc: error/nil
```
Sources: [internal/repository/ent/subscription_line_item.go:55-153]()

### Repository Operations

- **Batching**: Large numbers of line items are batched via `subscriptionLineItemBatchSize` (1000) to respect PostgreSQL parameter limits [internal/repository/ent/subscription_line_item.go:18-21]().
- **Active Filtering**: `applyActiveLineItemFilter` scopes queries to published line items where `EndDate` is nil or greater than or equal to `currentPeriodStart` [internal/repository/ent/subscription_line_item.go:38-52]().

Sources: [internal/repository/ent/subscription_line_item.go:18-153](), [internal/domain/subscription/line_item_repository.go:1-20]()

---

