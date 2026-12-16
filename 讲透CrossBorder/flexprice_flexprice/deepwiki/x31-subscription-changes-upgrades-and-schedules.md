<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Subscription Changes, Upgrades, and Schedules · fetched 2026-11-17 -->

# Subscription Changes, Upgrades, and Schedules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/dto/subscription_change_v2.go](internal/api/dto/subscription_change_v2.go)
- [internal/api/dto/subscription_schedule.go](internal/api/dto/subscription_schedule.go)
- [internal/api/dto/subscription_schedule_v2_test.go](internal/api/dto/subscription_schedule_v2_test.go)
- [internal/api/v1/subscription_plan_change.go](internal/api/v1/subscription_plan_change.go)
- [internal/ee/service/subscription_cancel_period_test.go](internal/ee/service/subscription_cancel_period_test.go)
- [internal/ee/service/subscription_change.go](internal/ee/service/subscription_change.go)
- [internal/ee/service/subscription_change_v2.go](internal/ee/service/subscription_change_v2.go)
- [internal/ee/service/subscription_change_v2_conflict_test.go](internal/ee/service/subscription_change_v2_conflict_test.go)
- [internal/ee/service/subscription_change_v2_grants_test.go](internal/ee/service/subscription_change_v2_grants_test.go)
- [internal/ee/service/subscription_change_v2_internal_test.go](internal/ee/service/subscription_change_v2_internal_test.go)
- [internal/ee/service/subscription_change_v2_parity_test.go](internal/ee/service/subscription_change_v2_parity_test.go)
- [internal/ee/service/subscription_change_v2_reset_test.go](internal/ee/service/subscription_change_v2_reset_test.go)
- [internal/ee/service/subscription_change_v2_test.go](internal/ee/service/subscription_change_v2_test.go)
- [internal/ee/service/subscription_price_override_test.go](internal/ee/service/subscription_price_override_test.go)
- [internal/types/subscription_change.go](internal/types/subscription_change.go)

</details>



This page documents the technical implementation of subscription lifecycle modifications in FlexPrice, covering plan upgrades and downgrades via `SubscriptionChangeService` [internal/ee/service/subscription_change.go:21-31]() and `subscriptionService` [internal/ee/service/subscription_change_v2.go:1-185](), mid-cycle modifications, proration logic, payment-gated flows, and scheduled plan changes.

Sources: [internal/ee/service/subscription_change.go:21-31](), [internal/ee/service/subscription_change_v2.go:1-185]()

---

## 1. Subscription Change Service (Upgrades/Downgrades)

The `SubscriptionChangeService` manages transitioning a subscription from one plan to another. It validates requests, determines the change classification (upgrade, downgrade, or lateral), and computes financial impacts.

### Implementation Details
The service supports two primary execution timings via `ChangeAt`:
1. **Immediate**: Applied instantly when `ChangeAt` is omitted or set to `immediate` [internal/api/dto/subscription_change_v2.go:19-21]().
2. **Scheduled**: Recorded and queued for execution at the end of the current billing period (`end_of_period`) [internal/api/dto/subscription_change_v2.go:19-21]().

Key execution steps:
* `PreviewSubscriptionChange`: Calculates proration and the next invoice preview without persisting database changes [internal/ee/service/subscription_change.go:45-166]().
* `ExecuteSubscriptionChange`: High-level entry point routing between immediate execution and period-end scheduling based on `ChangeAt` [internal/ee/service/subscription_change.go:169-189]().
* `ExecuteSubscriptionChangeInternal`: Performs the core plan swap, archiving the old subscription, generating a new one, and posting proration adjustments [internal/ee/service/subscription_change.go:29-30]().

**Diagram: Plan Change Execution Flow (Code Entity Space)**
```mermaid
sequenceDiagram
    participant API as "SubscriptionHandler"
    participant SCS as "subscriptionChangeService"
    participant PS as "ProrationCalculator"
    participant Repo as "SubscriptionRepo"
    participant DB as "Postgres_WithTx"

    API->>SCS: "ExecuteSubscriptionChange(ctx, subscriptionID, req)"
    SCS->>Repo: "GetWithLineItems(ctx, subscriptionID)"
    
    alt "req.ChangeAt == types.ScheduleTypePeriodEnd"
        SCS->>DB: "scheduleChangeForPeriodEnd()"
    else "Immediate Execution"
        SCS->>SCS: "ExecuteSubscriptionChangeInternal()"
        Note over SCS: "Start Transaction via DB.WithTx"
        SCS->>PS: "CalculateSubscriptionProration()"
        SCS->>Repo: "Update(oldSub) // Archive"
        SCS->>Repo: "Create(newSub) // New Plan"
        Note over SCS: "Commit Transaction"
    end
    SCS-->>API: "SubscriptionChangeExecuteResponse"
```
Sources: [internal/ee/service/subscription_change.go:21-189](), [internal/api/dto/subscription_change_v2.go:19-21]()

---

## 2. Plan Change V2 (Swap-in-Place)

The Plan Change V2 API (`/subscriptions/{id}/change/v2/preview` and `/execute`) implements a "swap-in-place" model. Unlike V1, which archives and replaces the subscription entity, V2 mutates the existing subscription record and its line items [internal/ee/service/subscription_change_v2.go:78-83](), [internal/api/v1/subscription_plan_change.go:12-78]().

### Line-Item Model
During `resolvePlanChange`, line items are categorized into three buckets [internal/ee/service/subscription_change_v2.go:47-51]():
* **Carried (`carriedLineItems`)**: Line items present in both the source and target plans that bill identically, retained without modification [internal/ee/service/subscription_change_v2.go:49]().
* **Closing (`closingLineItems`)**: Line items from the old plan that are dropped or absent in the target plan, terminated at the `effectiveAt` date [internal/ee/service/subscription_change_v2.go:50]().
* **Opening (`openingLineItems`)**: New line items from the target plan, initialized starting at the `effectiveAt` date [internal/ee/service/subscription_change_v2.go:51]().

### Addon Disposition Policies
V2 permits granular control over attached addons during plan changes via `EntityPolicies` [internal/api/dto/subscription_change_v2.go:84-86]():
* **CARRY**: Preserves the addon and its underlying line items on the subscription [internal/api/dto/subscription_change_v2.go:115-115]().
* **DROP**: Terminates the addon association and routes its line items to the **Closing** bucket [internal/ee/service/subscription_change_v2.go:30-37]().

### Billing Period Behaviours and Re-anchoring
The `BillingPeriodBehaviour` field controls whether the billing anchor resets upon plan change [internal/types/subscription_change.go:83-107]():
* **`unchanged`**: Preserves the current billing anchor and period bounds.
* **`anchor_at_effect`**: Moves the billing anchor to the instant the change takes effect and starts a full new period there, triggering prorated credits for unused time on the outgoing plan [internal/types/subscription_change.go:89-92]().

**Diagram: Plan Change V2 Resolution Pipeline (Code Entity Space)**
```mermaid
graph TD
    A["PreviewSubscriptionPlanChangeV2"] --> B["subscriptionService.resolvePlanChange"]
    B --> C["planSvc.GetPlan"]
    B --> D["projectSubscriptionAfterChange"]
    B --> E["s.resolveLineItems"]
    B --> F["s.resolveAddonChanges"]
    B --> G["s.resetQuote / s.computePlanChange"]
    G --> H["s.resolveCreditGrantMigration"]
    H --> I["planChangeRequest"]
```
Sources: [internal/ee/service/subscription_change_v2.go:25-184](), [internal/api/dto/subscription_change_v2.go:12-31](), [internal/api/dto/subscription_change_v2.go:84-124](), [internal/api/v1/subscription_plan_change.go:27-78](), [internal/types/subscription_change.go:83-107]()

---

## 3. Subscription Modification Service (Mid-cycle Changes)

The `SubscriptionModificationService` orchestrates fine-grained modifications independent of full plan swaps.

### Modification Types
1. **Quantity Change**: Adjusts the `Quantity` of specific `SubscriptionLineItem` instances.
2. **Inheritance**: Promotes standalone subscriptions to `parent` status and provisions `inherited` child subscriptions.
3. **Grouped Invoicing**: Manages child subscription aggregation under a parent for consolidated invoicing.
4. **Trial End**: Immediately terminates or reschedules subscription trials.
5. **Coupons and Taxes**: Attaches or removes promotional coupons and tax associations.
6. **Addon**: Dynamically attaches or removes addons mid-cycle.

Sources: [internal/ee/service/subscription_change.go:21-31]()

---

## 4. Payment-Gated Quantity Changes and Proration Flows

For B2B2C and checkout scenarios, FlexPrice supports a pay-first modification flow.

### Flow Architecture
When a `checkout` block is provided and the net proration calculation yields a positive balance (`net > 0`), the system creates a `CheckoutSession` and a `DRAFT` invoice. The actual subscription line-item updates are deferred until the payment completes.

### Idempotency and Scopes
Mid-cycle proration invoices and plan change settlements utilize operation-scoped keys (`ScopeProrationCharge` and `ScopePlanChange`) to prevent duplicate billing on retry attempts [internal/idempotency/generator.go:37-41]().

Sources: [internal/idempotency/generator.go:35-42]()

---

## 5. Subscription Phases, Schedules, and Conflict Policies

Queued plan changes and future-dated modifications are managed via schedules and conflict policies.

### Subscription Schedule Response Representation
Scheduled changes are tracked via `SubscriptionSchedule` domain entities and exposed via `SubscriptionScheduleResponse`, which contains execution status, timing, and type-specific configurations [internal/api/dto/subscription_schedule.go:11-58]().

### Conflict Handling
When scheduling changes or modifying subscriptions with pending schedules, the `OnPendingSchedulePolicy` determines behavior [internal/types/subscription_change.go:51-61]():
* **`reject`**: Rejects incoming requests if a schedule already exists.
* **`supersede`**: Automatically cancels the queued schedule in favor of the new request [internal/api/dto/subscription_change_v2.go:79-82]().

Sources: [internal/api/dto/subscription_schedule.go:11-58](), [internal/types/subscription_change.go:51-79](), [internal/api/dto/subscription_change_v2.go:63-82]()

---

