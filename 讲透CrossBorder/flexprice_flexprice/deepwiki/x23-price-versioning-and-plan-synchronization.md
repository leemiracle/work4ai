<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Price Versioning and Plan Synchronization · fetched 2026-11-17 -->

# Price Versioning and Plan Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/dto/price.go](internal/api/dto/price.go)
- [internal/api/dto/task.go](internal/api/dto/task.go)
- [internal/api/dto/task_test.go](internal/api/dto/task_test.go)
- [internal/api/v1/plan.go](internal/api/v1/plan.go)
- [internal/api/v1/price.go](internal/api/v1/price.go)
- [internal/api/v1/task.go](internal/api/v1/task.go)
- [internal/domain/planpricesync/repository.go](internal/domain/planpricesync/repository.go)
- [internal/domain/price/model.go](internal/domain/price/model.go)
- [internal/repository/ent/plan_price_sync.go](internal/repository/ent/plan_price_sync.go)
- [internal/repository/ent/plan_price_sync_v2.go](internal/repository/ent/plan_price_sync_v2.go)
- [internal/repository/ent/price.go](internal/repository/ent/price.go)
- [internal/temporal/activities/plan/plan_activities.go](internal/temporal/activities/plan/plan_activities.go)
- [internal/temporal/client/client.go](internal/temporal/client/client.go)
- [internal/temporal/client/interface.go](internal/temporal/client/interface.go)
- [internal/temporal/service/interface.go](internal/temporal/service/interface.go)
- [internal/temporal/worker/interface.go](internal/temporal/worker/interface.go)
- [internal/temporal/worker/worker.go](internal/temporal/worker/worker.go)
- [internal/testutil/inmemory_planpricesync_store.go](internal/testutil/inmemory_planpricesync_store.go)
- [internal/types/price.go](internal/types/price.go)
- [internal/types/price_test.go](internal/types/price_test.go)

</details>





## Purpose and Scope

This document describes the price versioning and synchronization mechanisms in FlexPrice. Price versioning implements a terminate-and-create pattern for critical price changes, maintaining price history through parent price chains. Price synchronization propagates plan price updates to active subscriptions via line item management, utilizing specialized repository operations, monotonic sequence stamping, and lineage tracking.

For information about price calculation logic, see **2.4.1 Price Models and Calculation Strategies**. For subscription-specific price overrides, see **2.4.4 Price Overrides and Subscription-Scoped Pricing**.

---

## Price Versioning Overview

FlexPrice implements immutable pricing through a versioning system that distinguishes between critical fields (requiring new price creation) and non-critical fields (allowing in-place updates). When critical fields change, the system terminates the existing price and creates a new one with an updated `parent_price_id` lineage.

### Critical vs Non-Critical Fields

The system categorizes price fields into two groups based on whether changes affect billing calculations:

| Field Category | Fields | Update Strategy |
|----------------|--------|-----------------|
| **Critical** | `amount`, `billing_model`, `tier_mode`, `tiers`, `transform_quantity`, `price_unit_amount`, `price_unit_tiers`, `bucket_size` | Terminate old price, create new price |
| **Non-Critical** | `lookup_key`, `description`, `display_name`, `metadata`, `effective_from` | In-place update |

The `UpdatePriceRequest` structure defines these fields [internal/api/dto/price.go:83-122](). The `Price` model includes a `sequence` field which is a monotonic stamp bumped on every state change that subscription line items need to react to. This sequence is set by the database on create and by the price repository on termination or compatibility-affecting edits [internal/domain/price/model.go:139-143]().

Sources: [internal/api/dto/price.go:83-122](), [internal/domain/price/model.go:139-143]()

---

### Price Update Decision Flow

The following diagram illustrates how the `service.PriceService` (implemented via `PriceHandler`) handles incoming requests by distinguishing between critical and non-critical field updates.

Title: Price Update Logic Flow
```mermaid
flowchart TD
    START["UpdatePrice Request<br/>dto.UpdatePriceRequest"]
    CHECK_CRITICAL["service.PriceService.UpdatePrice()"]
    CHECK_TERMINATED{"Price already<br/>terminated?"}
    VALIDATE_DATE{"effective_from<br/>before start_date?"}
    TERMINATE["Set existing price.end_date<br/>= effective_from or now()"]
    CREATE_NEW["Create new price<br/>with parent_price_id"]
    UPDATE_INPLACE["Update non-critical<br/>fields in place"]
    ERROR_TERMINATED["Error: Price already<br/>terminated"]
    ERROR_DATE["Error: effective_from<br/>before start_date"]
    SUCCESS["Return PriceResponse"]
    
    START --> CHECK_CRITICAL
    CHECK_CRITICAL -->|Has critical fields| CHECK_TERMINATED
    CHECK_CRITICAL -->|Only non-critical| UPDATE_INPLACE
    CHECK_TERMINATED -->|end_date != null| ERROR_TERMINATED
    CHECK_TERMINATED -->|end_date == null| VALIDATE_DATE
    VALIDATE_DATE -->|Invalid| ERROR_DATE
    VALIDATE_DATE -->|Valid| TERMINATE
    TERMINATE --> CREATE_NEW
    CREATE_NEW --> SUCCESS
    UPDATE_INPLACE --> SUCCESS
```

Sources: [internal/api/dto/price.go:83-122](), [internal/api/v1/price.go:152-176]()

---

### Parent Price ID Lineage

The `parent_price_id` field [internal/domain/price/model.go:128]() maintains price lineage by always pointing to the **root** price, not the immediate predecessor. This design simplifies override detection during plan synchronization.

**Lineage Chain Example:**
```
P1 (root, plan price)
 └─> P2 (parent_price_id = P1)
      └─> P3 (parent_price_id = P1, NOT P2)
           └─> P4 (parent_price_id = P1)
```

When a price is updated:
- If the source price has no parent: `parent_price_id` is set to the source price's ID (it becomes the root).
- If source price has a parent: `parent_price_id` is inherited from the source.

The `Price` struct uses `ParentPriceID` for lineage tracking [internal/domain/price/model.go:128](), and the `priceRepository` ensures this is persisted correctly during the `Create` operation [internal/repository/ent/price.go:106-108]().

Sources: [internal/domain/price/model.go:128](), [internal/repository/ent/price.go:38-131]()

---

### Price Creation with Lineage

Title: Price Update and Lineage Sequence
```mermaid
sequenceDiagram
    participant Client
    participant PriceHandler as "v1.PriceHandler"
    participant PriceService as "service.PriceService"
    participant PriceRepo as "ent.priceRepository"
    
    Client->>PriceHandler: UpdatePrice(ctx, id, req)
    PriceHandler->>PriceService: UpdatePrice(ctx, id, req)
    PriceService->>PriceRepo: Get(ctx, id)
    PriceRepo-->>PriceService: existing_price
    
    Note over PriceService: Check for Critical Field Changes
    
    PriceService->>PriceRepo: Update(existing_price) SET end_date
    
    Note over PriceService: Prepare new Price with ParentPriceID
    PriceService->>PriceRepo: Create(new_price)
    PriceRepo-->>PriceService: created_price
    PriceService-->>PriceHandler: PriceResponse
    PriceHandler-->>Client: 200 OK
```

Sources: [internal/api/v1/price.go:152-176](), [internal/repository/ent/price.go:38-131](), [internal/domain/price/model.go:164-209]()

---

## Plan Price Synchronization

Plan price synchronization propagates plan-level price changes to active subscriptions. FlexPrice supports two synchronization versions: V1 (cursor-based) and V2 (sequence-driven).

### Synchronization Architecture

Title: Plan Price Sync System Components
```mermaid
graph TB
    API["v1.PlanHandler<br/>SyncPlanPrices"]
    LOCK["Redis Cache<br/>price_sync:plan:{planID}"]
    WORKFLOW["Temporal Workflow<br/>SyncPlanPricesWorkflow"]
    ACTIVITY["plan.PlanActivities<br/>SyncPlanPricesV2"]
    PLAN_SVC["service.PlanService<br/>SyncPlanPricesV2()"]
    SYNC_REPO["ent.planPriceSyncRepository"]
    
    API --> LOCK
    LOCK -->|Acquired| WORKFLOW
    WORKFLOW --> ACTIVITY
    ACTIVITY --> PLAN_SVC
    PLAN_SVC --> SYNC_REPO
    
    subgraph "V2 Sync Logic"
        SEQ["CurrentPlanSequence<br/>Get max(prices.sequence)"]
        TERM_V2["TerminatePlanPricesLineItemsV2<br/>Bulk end line items for subs"]
        CREATE_V2["ListPlanLineItemsToCreateV2<br/>Find missing pairs for stale subs"]
        STAMP["StampSubsAsSynced<br/>Update synced_price_sequence"]
    end
    
    PLAN_SVC --> SEQ
    SEQ --> TERM_V2
    TERM_V2 --> CREATE_V2
    CREATE_V2 --> STAMP
```

Sources: [internal/api/v1/plan.go:19-47](), [internal/temporal/activities/plan/plan_activities.go:92-132](), [internal/repository/ent/plan_price_sync.go:14-24](), [internal/domain/planpricesync/repository.go:84-127]()

---

### Sequence-Driven Sync (V2)

The V2 synchronization mechanism uses a monotonic `sequence` number [internal/domain/price/model.go:143]() to track changes.

1.  **CurrentPlanSequence**: Retrieves the latest sequence number for a plan's prices via `planPriceSyncRepository.CurrentPlanSequence` [internal/domain/planpricesync/repository.go:84-88](). It queries the `prices` table for the maximum sequence of published usage-based prices for the plan [internal/repository/ent/plan_price_sync_v2.go:19-62]().
2.  **Stale Detection**: Identifies subscriptions where `synced_price_sequence < TargetSequence` via `ListPlanLineItemsToCreateV2` [internal/domain/planpricesync/repository.go:97-100](). This method uses a CTE to find stale subscriptions and joins them with plan prices to find missing pairs [internal/repository/ent/plan_price_sync_v2.go:69-210]().
3.  **Termination**: Sets `end_date` on live plan-derived line items belonging to the given subs whose price has been ended via `TerminatePlanPricesLineItemsV2` [internal/domain/planpricesync/repository.go:107-110]().
4.  **Stamping**: Updates the subscription's `synced_price_sequence` to the target sequence via `StampSubsAsSynced` to mark it as up-to-date [internal/domain/planpricesync/repository.go:112-117]().

Sources: [internal/domain/price/model.go:139-143](), [internal/domain/planpricesync/repository.go:84-127](), [internal/repository/ent/plan_price_sync_v2.go:19-210]()

---

### Line Item Termination (V1)

The termination phase identifies subscription line items that reference expired plan prices and sets their `end_date` to match the price's `end_date`. The query excludes `FIXED` type prices to avoid terminating recurring subscription fees mid-cycle, focusing instead on ensuring `USAGE` prices are correctly transitioned.

The `TerminateExpiredPlanPricesLineItems` function executes a bulk update to find targets across `subscriptions`, `prices`, and `subscription_line_items` [internal/repository/ent/plan_price_sync.go:34-171](). It targets items where `li.end_date IS NULL` and joins with `ended_plan_prices` where `end_date IS NOT NULL` [internal/repository/ent/plan_price_sync.go:92-108]().

Sources: [internal/repository/ent/plan_price_sync.go:34-171](), [internal/repository/ent/plan_price_sync.go:177-271]()

---

### Redis Locking Mechanism

To prevent concurrent synchronization operations on the same plan, the system uses a Redis-based distributed lock. 

**Lock Acquisition:**
In the synchronization workflow, the system attempts to acquire the lock before starting. The key is generated using a prefix like `price_sync:plan:{planID}` (defined in `cache.PrefixPriceSyncLock`) [internal/temporal/activities/plan/plan_activities.go:61]().

**Lock Release:**
In `PlanActivities`, the lock is released in a `defer` block upon completion or failure to allow subsequent syncs [internal/temporal/activities/plan/plan_activities.go:62-72]().

Sources: [internal/temporal/activities/plan/plan_activities.go:61-72](), [internal/temporal/activities/plan/plan_activities.go:108-119]()

---

### Synchronization Tracking and Metrics

Metrics and data structures are used to track the progress of synchronization batches:

| Metric / Type | Description |
|--------|-------------|
| `DEFAULT_LIMIT` | Default batch size for sync operations (1000) [internal/repository/ent/plan_price_sync.go:27]() |
| `PlanLineItemCreationDelta` | DTO for tracking missing line items to create [internal/domain/planpricesync/repository.go:17-21]() |
| `PlanLineItemTerminationDelta` | DTO for tracking line items to terminate [internal/domain/planpricesync/repository.go:9-14]() |
| `SubscriptionSyncResult` | Summary of sync results for a single subscription [internal/api/dto/plan.go:164-172]() |

Sources: [internal/repository/ent/plan_price_sync.go:26-28](), [internal/domain/planpricesync/repository.go:9-21](), [internal/api/dto/plan.go:164-172]()

---

### Synchronization Eligibility Rules

### Subscription Eligibility
- Status: `published` [internal/repository/ent/plan_price_sync.go:120]()
- Subscription status: `active`, `trialing`, `draft`, or `incomplete` (V2) [internal/repository/ent/plan_price_sync_v2.go:155-158]().
- Subscription Type: Must be a type that owns line items (e.g., `STANDALONE`, `PARENT`, `CHILD`) [internal/repository/ent/plan_price_sync_v2.go:159-160]().

### Price Eligibility
- Status: `published` [internal/repository/ent/plan_price_sync.go:123]()
- Active window: `end_date IS NOT NULL` (for termination) [internal/repository/ent/plan_price_sync.go:89]().
- Entity Type: Must be `PLAN` [internal/repository/ent/plan_price_sync.go:124]().
- Type: `USAGE` (non-fixed) for creation/stamping logic [internal/repository/ent/plan_price_sync_v2.go:163]().

Sources: [internal/repository/ent/plan_price_sync.go:63-128](), [internal/domain/planpricesync/repository.go:84-127](), [internal/repository/ent/plan_price_sync_v2.go:96-168]()

---

