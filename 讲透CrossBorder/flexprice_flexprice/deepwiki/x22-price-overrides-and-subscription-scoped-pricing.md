<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Price Overrides and Subscription-Scoped Pricing · fetched 2026-11-17 -->

# Price Overrides and Subscription-Scoped Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/schema/group.go](ent/schema/group.go)
- [internal/api/dto/group.go](internal/api/dto/group.go)
- [internal/api/v1/group.go](internal/api/v1/group.go)
- [internal/domain/group/group.go](internal/domain/group/group.go)
- [internal/domain/group/repository.go](internal/domain/group/repository.go)
- [internal/domain/price/repository.go](internal/domain/price/repository.go)
- [internal/ee/service/subscription_cancel_period_test.go](internal/ee/service/subscription_cancel_period_test.go)
- [internal/ee/service/subscription_change.go](internal/ee/service/subscription_change.go)
- [internal/ee/service/subscription_price_override_test.go](internal/ee/service/subscription_price_override_test.go)
- [internal/repository/ent/group.go](internal/repository/ent/group.go)
- [internal/testutil/inmemory_group_store.go](internal/testutil/inmemory_group_store.go)
- [internal/testutil/inmemory_price_store.go](internal/testutil/inmemory_price_store.go)
- [internal/types/group.go](internal/types/group.go)
- [internal/types/group_entity.go](internal/types/group_entity.go)

</details>



This page explains how FlexPrice supports pricing that is specific to a single subscription—distinct from plan-level pricing. It covers the inline price creation pattern, how `ParentPriceID` tracks price lineage, customer-specific pricing overrides, and the execution logic behind subscription price overrides.

For background on the general price data model and billing calculation strategies, see [2.4.1](). For how plan price changes are propagated to active subscriptions, see [2.4.2](). For subscription line items and commitment pricing, see [2.1.2]().

---

## Price Entity Types

Every `Price` record carries an `EntityType` and `EntityID` that together define what the price belongs to. The `PriceEntityType` type is defined in [internal/types/price.go:30-36]().

| `PriceEntityType` constant | Entity | Meaning |
|---|---|---|
| `PRICE_ENTITY_TYPE_PLAN` | Plan ID | The price belongs to a billing plan [internal/types/price.go:39]() |
| `PRICE_ENTITY_TYPE_SUBSCRIPTION` | Subscription ID | The price is scoped to one subscription [internal/types/price.go:40]() |
| `PRICE_ENTITY_TYPE_ADDON` | Addon ID | The price belongs to an addon [internal/types/price.go:41]() |
| `PRICE_ENTITY_TYPE_COSTSHEET` | Costsheet ID | Used for cost-sheet pricing [internal/types/price.go:43]() |
| `PRICE_ENTITY_TYPE_PRICE` | Price ID | Used for price overrides in subscription creation [internal/types/price.go:42]() |

Subscription-scoped prices (entity type `SUBSCRIPTION`) are the mechanism for per-customer/per-subscription overrides. They coexist in the same `prices` table as plan prices, differentiated only by `entity_type` and `entity_id` [internal/domain/price/model.go:121-125](). The system enforces a limit of `MAX_ACTIVE_PRICES` (5000) per entity [internal/domain/price/model.go:19-20]().

Sources: [internal/types/price.go:30-44](), [internal/domain/price/model.go:19-20](), [internal/domain/price/model.go:121-125]()

---

## The Inline Price Creation Pattern

When adding a line item to a subscription or creating a new subscription, the caller can either reference an existing price by ID or supply a full price definition inline. This is used for creating customer-specific overrides without requiring pre-publishing catalog items.

The `CreateSubscriptionLineItemRequest` DTO has two mutually exclusive fields for price resolution:
- `PriceID string` — reference an existing price.
- `Price *SubscriptionPriceCreateRequest` — define a new price inline.

### Conversion and the `SkipEntityValidation` Flag

When an inline price is provided, the service layer converts it to a standard `CreatePriceRequest` [internal/api/dto/price.go:17-60](). 
- Sets `EntityType = types.PRICE_ENTITY_TYPE_SUBSCRIPTION`.
- Sets `EntityID` to the specific Subscription ID.
- Sets `SkipEntityValidation = true` [internal/api/dto/price.go:53]().

`CreatePriceRequest` has a field `SkipEntityValidation bool` marked `json:"-"` at [internal/api/dto/price.go:53](). This is used internally when creating a subscription-scoped price to bypass validation checks that usually apply to plan-level prices, allowing the price to be linked directly to a subscription instance rather than a template plan.

Sources: [internal/api/dto/price.go:17-60](), [internal/types/price.go:38-44]()

---

## Transaction Flow: Inline Price + Line Item Creation

The creation of a subscription-scoped price and its associated line item happens inside a database transaction to ensure atomicity. This ensures that if the line item creation fails, the orphaned price record is not persisted.

The logic is orchestrated in the subscription service layer [internal/ee/service/subscription_line_item.go]().

### Code-to-System Flow Diagram

```mermaid
sequenceDiagram
    participant "API Client" as Client
    participant "SubSvc" as "subscriptionService [internal/ee/service/subscription_line_item.go]"
    participant "PriceSvc" as "PriceService [internal/ee/service/price.go]"
    participant "PriceRepo" as "priceRepository [internal/repository/ent/price.go]"
    participant "LineItemRepo" as "subscriptionLineItemRepository [internal/repository/ent/subscription_line_item.go]"

    Client->>SubSvc: "AddSubscriptionLineItem (with inline Price)"
    SubSvc->>SubSvc: "Start DB Transaction (WithTx)"
    
    SubSvc->>PriceSvc: "CreatePrice (SkipEntityValidation=true)"
    PriceSvc->>PriceRepo: "Create(ctx, priceModel) [internal/repository/ent/price.go:38]"
    PriceRepo->>PriceRepo: "SetEntityType(SUBSCRIPTION) [internal/repository/ent/price.go:95]"
    PriceRepo-->>PriceSvc: "Success"
    PriceSvc-->>SubSvc: "PriceResponse"

    SubSvc->>LineItemRepo: "Create(ctx, lineItem)"
    LineItemRepo-->>SubSvc: "Success"
    
    SubSvc->>SubSvc: "Commit Transaction"
    SubSvc-->>Client: "SubscriptionLineItemResponse"
```

Sources: [internal/repository/ent/price.go:38-131](), [internal/api/dto/price.go:17-60]()

---

## `ParentPriceID` and Price Lineage

The `Price` struct in [internal/domain/price/model.go:36-146]() includes a `ParentPriceID` field [internal/domain/price/model.go:128]().

**Invariant:** `ParentPriceID` references the root price for lineage tracking. When a price is cloned or overridden for a subscription, this field ensures the system can trace the price back to its original definition (usually a Plan Price).

### Price Lineage Architecture

```mermaid
graph TD
    subgraph "Plan Definition Space [PRICE_ENTITY_TYPE_PLAN]"
        P1["Price: P1 (Plan Price, ParentPriceID='')"]
        P2["Price: P2 (Updated Plan Price, ParentPriceID=P1)"]
    end

    subgraph "Subscription Space [PRICE_ENTITY_TYPE_SUBSCRIPTION]"
        P3["Price: P3 (Subscription Override, ParentPriceID=P1)"]
    end

    P1 -- "Versioned via SyncPlanPrices" --> P2
    P1 -- "Overridden for Sub via CreateSubscription" --> P3
```

In the `Price.CopyWith` method [internal/domain/price/model.go:164-167](), the `ParentPriceID` is explicitly handled. If provided in `PriceCloneOverrides`, it is set [internal/domain/price/model.go:154](); otherwise, the existing lineage is preserved.

Sources: [internal/domain/price/model.go:36-167]()

---

## ProcessSubscriptionPriceOverrides Logic

When processing subscriptions with custom customer pricing or modifications, the `ProcessSubscriptionPriceOverrides` workflow evaluates incoming price override payloads against active plan templates.

### Override Processing Sequence

```mermaid
sequenceDiagram
    participant "Workflow/API" as Caller
    participant "SubService" as SubscriptionService
    participant "PriceSvc" as PriceService
    participant "PriceRepo" as "priceRepository [internal/repository/ent/price.go]"

    Caller->>SubService: "ProcessSubscriptionPriceOverrides(ctx, req)"
    loop For Each Override Item
        alt Inline Price Definition
            SubService->>PriceSvc: "CreatePrice(ctx, inlineReq)"
            PriceSvc->>PriceRepo: "Create(ctx, overridePrice)"
            PriceRepo-->>PriceSvc: "Stored SUBSCRIPTION Price"
        else Reference Existing Override
            SubService->>PriceSvc: "GetPrice(ctx, priceID)"
        end
    end
    SubService-->>Caller: "Resolved Subscription Prices"
```

The repository implementation at [internal/repository/ent/price.go:133-180]() and [internal/repository/ent/price.go:182-222]() applies entity-specific filters using `applyEntityQueryOptions` [internal/repository/ent/price.go:201](). This ensures that queries for subscription line items can accurately retrieve the associated custom price, even if it differs from the global plan price.

Sources: [internal/repository/ent/price.go:133-222]()

---

## Code Entity Relationships

```mermaid
classDiagram
    class CreatePriceRequest {
        +PriceEntityType entity_type
        +string entity_id
        +bool skip_entity_validation
        +string parent_price_id
    }

    class Price {
        +string id
        +PriceEntityType entity_type
        +string entity_id
        +string parent_price_id
    }

    class SubscriptionLineItem {
        +string subscription_id
        +string price_id
    }

    CreatePriceRequest ..> Price : "Persists as [internal/repository/ent/price.go:62]"
    SubscriptionLineItem --> Price : "References"
    Price -- Price : "ParentPriceID Lineage [internal/domain/price/model.go:128]"
```

Sources: [internal/api/dto/price.go:17-60](), [internal/domain/price/model.go:36-146](), [internal/repository/ent/price.go:38-131]()

---

