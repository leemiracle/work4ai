<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Credit Grant Application Processing · fetched 2026-11-17 -->

# Credit Grant Application Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/creditgrantapplication.go](ent/creditgrantapplication.go)
- [ent/creditgrantapplication/creditgrantapplication.go](ent/creditgrantapplication/creditgrantapplication.go)
- [ent/creditgrantapplication/where.go](ent/creditgrantapplication/where.go)
- [ent/creditgrantapplication_create.go](ent/creditgrantapplication_create.go)
- [ent/creditgrantapplication_update.go](ent/creditgrantapplication_update.go)
- [ent/schema/creditgrantapplication.go](ent/schema/creditgrantapplication.go)
- [internal/domain/creditgrantapplication/model.go](internal/domain/creditgrantapplication/model.go)
- [internal/ee/service/coupon_association.go](internal/ee/service/coupon_association.go)
- [internal/ee/service/creditgrant.go](internal/ee/service/creditgrant.go)
- [internal/ee/service/creditgrant_test.go](internal/ee/service/creditgrant_test.go)
- [internal/ee/service/subscription_trial.go](internal/ee/service/subscription_trial.go)
- [internal/ee/service/subscription_trial_payment_matrix_test.go](internal/ee/service/subscription_trial_payment_matrix_test.go)
- [internal/ee/service/subscription_trial_test.go](internal/ee/service/subscription_trial_test.go)
- [internal/repository/ent/creditgrantapplication.go](internal/repository/ent/creditgrantapplication.go)
- [internal/testutil/inmemory_creditgrant_store.go](internal/testutil/inmemory_creditgrant_store.go)
- [internal/testutil/inmemory_creditgrantapplication_store.go](internal/testutil/inmemory_creditgrantapplication_store.go)
- [internal/types/billing_anchor_scenarios_test.go](internal/types/billing_anchor_scenarios_test.go)
- [internal/types/billing_test.go](internal/types/billing_test.go)
- [internal/types/creditgrantapplication.go](internal/types/creditgrantapplication.go)
- [internal/types/date.go](internal/types/date.go)
- [internal/types/date_test.go](internal/types/date_test.go)

</details>



## Purpose and Scope

This page details the lifecycle, state machine, and background execution mechanisms for **Credit Grant Applications (CGAs)** within the FlexPrice credit system. It covers how scheduled allocations are managed from creation through application, skipping, cancellation, or failure, alongside state handler evaluation logic, atomic wallet top-up processing, and recurring grant chaining.

Sources: `[internal/domain/creditgrantapplication/model.go:12-31]()`, `[internal/types/creditgrantapplication.go:10-35]()`

---

## Core Entities and Database Schema

Credit grant applications bridge static grant rules (`CreditGrant`) with active customer execution instances (`CreditGrantApplication`).

| Entity | Go Type | Location | Role |
|---|---|---|---|
| `CreditGrant` | `creditgrant.CreditGrant` | `[internal/domain/creditgrant/model.go:15-49]()` | Configuration template: cadence, credits, expiry, and scope |
| `CreditGrantApplication` | `creditgrantapplication.CreditGrantApplication` | `[internal/domain/creditgrantapplication/model.go:12-31]()` | Scheduled application instance for a specific billing period |
| `Repository` | `creditgrantapplication.Repository` | `[internal/repository/ent/creditgrantapplication.go:25-32]()` | Ent-backed data access layer for querying and mutating CGA records |

The database schema defined in Ent (`[ent/schema/creditgrantapplication.go:11-114]()`) enforces unique `idempotency_key` constraints, tracks retry counts, records subscription status at the time of application, and stores failure reasons as text.

Sources: `[internal/domain/creditgrant/model.go:15-49]`, `[internal/domain/creditgrantapplication/model.go:12-31]`, `[ent/schema/creditgrantapplication.go:11-114]()`

---

## Application Status Lifecycle

The lifecycle of a credit grant application is governed by `types.ApplicationStatus` (`[internal/types/creditgrantapplication.go:10-35]()`):

| Status Constant | Value | Description |
|---|---|---|
| `ApplicationStatusPending` | `"pending"` | Initial state; ready to be picked up by background schedulers `[internal/types/creditgrantapplication.go:25-25]()`. |
| `ApplicationStatusApplied` | `"applied"` | Terminal state; credits successfully deposited into the wallet `[internal/types/creditgrantapplication.go:16-16]()`. |
| `ApplicationStatusFailed` | `"failed"` | Execution encountered an error; will be retried on subsequent scheduler runs `[internal/types/creditgrantapplication.go:20-20]()`. |
| `ApplicationStatusSkipped` | `"skipped"` | Bypassed due to paused subscription state or out-of-bounds conditions `[internal/types/creditgrantapplication.go:29-29]()`. |
| `ApplicationStatusCancelled` | `"cancelled"` | Terminal state; application cancelled due to subscription cancellation `[internal/types/creditgrantapplication.go:34-34]()`. |

Sources: `[internal/types/creditgrantapplication.go:10-35]`, `[ent/schema/creditgrantapplication.go:63-65]()`

---

## Scheduled Application Processing Flow

Background cron tasks scan for pending or failed credit grant applications whose `ScheduledFor` timestamp has elapsed.

### Diagram: Processing Pipeline (Natural Language to Code Entity Space)

```mermaid
sequenceDiagram
    participant "CronJob" as CJ
    participant "CreditGrantService" as CGS
    participant "CreditGrantApplicationRepository" as CGAR
    participant "SubscriptionService" as SS
    participant "WalletService" as WS

    CJ->>CGS: "ProcessScheduledCreditGrantApplications(ctx)"
    CGS->>CGAR: "List(ctx, filter {Status: PENDING/FAILED, ScheduledFor <= now})"
    CGAR-->>CGS: "[]*CreditGrantApplication"
    
    loop "For each application"
        CGS->>SS: "GetSubscription(ctx, subscriptionID)"
        SS-->>CGS: "Subscription entity"
        CGS->>CGS: "EvaluateSubscriptionState(sub.Status)"
        
        alt "Status == ACTIVE"
            CGS->>WS: "TopUpWallet(ctx, topupReq)"
            CGS->>CGAR: "Update(ctx, application {status: applied})"
        else "Status == PAUSED"
            CGS->>CGAR: "Update(ctx, application {status: skipped})"
        end
    end
```

Sources: `[internal/repository/ent/creditgrantapplication.go:152-182]`, `[internal/types/creditgrantapplication.go:12-35]()`

---

## Subscription State Handler Logic

When `ProcessCreditGrantApplication` executes, the system inspects the target subscription's status at the moment of application (`SubscriptionStatusAtApplication`) to decide the appropriate action:

| Subscription Status | Action Taken | Result Status |
|---|---|---|
| `SubscriptionStatusActive` | Deposit credits to wallet | `ApplicationStatusApplied` |
| `SubscriptionStatusTrialing` | Deposit credits to wallet | `ApplicationStatusApplied` |
| `SubscriptionStatusPaused` | Skip credit allocation for period | `ApplicationStatusSkipped` |
| `SubscriptionStatusCancelled` | Terminate application chain | `ApplicationStatusCancelled` |

For `ADDON`-scoped grants, if the underlying addon association defines an expiration or end date, recurring grants are capped at that boundary.

Sources: `[internal/types/creditgrantapplication.go:65-76]`, `[ent/schema/creditgrantapplication.go:82-88]()`

---

## Atomic Wallet Application and Transaction Flow

Executing a valid credit grant application involves coordinating repository updates and wallet ledger operations.

### Diagram: Wallet Top-Up and Persistence State Machine

```mermaid
flowchart TD
    START["ProcessCreditGrantApplication"] --> EXP{"Is Expired or Cancelled?"}
    EXP -->|"Yes"| SKIP["Update CGA: status=skipped"]
    EXP -->|"No"| WALLET["Resolve Customer Wallet ID"]
    
    subgraph "TransactionBoundary"
        WALLET --> TOPUP["WalletService.TopUpWallet()"]
        TOPUP --> UPDATE["CreditGrantApplicationRepo.Update: status=applied"]
        UPDATE --> RECUR{"Is Cadence RECURRING?"}
        RECUR -->|"Yes"| NEXT["Initialize Next Period CGA"]
    end
    
    NEXT --> COMMIT["Commit Transaction"]
    RECUR -->|"No"| COMMIT
    SKIP --> COMMIT
```

Sources: `[internal/repository/ent/creditgrantapplication.go:247-285]`, `[internal/domain/creditgrantapplication/model.go:12-31]()`

The top-up payload constructs a ledger entry using:
- `Credits`: Populated from `cga.Credits` `[internal/domain/creditgrantapplication/model.go:22-22]()`.
- `TransactionReason`: Set to subscription credit or purchased credit context.
- `IdempotencyKey`: Derived from `cga.IdempotencyKey` `[internal/domain/creditgrantapplication/model.go:28-28]()` to prevent duplicate ledger postings.

---

## Proration and Mid-Cycle Grants

When grants are initialized mid-cycle (such as during addon attachment or mid-term upgrades), the first period may be prorated using `FirstPeriodProration` (`[internal/api/dto/creditgrant.go:84-96]()`). 

- **Strategies**: Supports `StrategySecondBased` and `StrategyDayBased` calculations.
- **Auditing**: The `Source` field (e.g., `"addon_attach"`) records the trigger for audit trails `[internal/api/dto/creditgrant.go:94-95]()`. Proration applies strictly to the initial period; subsequent recurring periods allocate full credit amounts.

Sources: `[internal/api/dto/creditgrant.go:80-96]()`

---

## Recurring Grant Chaining

Recurring grants automatically schedule subsequent applications to maintain billing continuity:

1.  **Period Calculation**: Determines the next `PeriodStart` and `PeriodEnd` based on the configured cadence. This calculation uses `NextBillingDate` (`[internal/types/date.go:99-115]()`) which considers the `BillingAnchor`, `Unit`, `Period`, and `SubscriptionEndDate` to accurately determine the next billing date in the customer's local timezone, then converts it to UTC. For calendar-aligned billing, `CalculateCalendarBillingAnchor` (`[internal/types/billing_test.go:10-94]()`) is used to determine the anchor.
2.  **End Date Verification**: Verifies that the next period start does not exceed `CreditGrant.EndDate` `[internal/domain/creditgrant/model.go:32-32]()`.
3.  **Application Creation**: Inserts a new `CreditGrantApplication` with `ApplicationStatusPending` `[internal/repository/ent/creditgrantapplication.go:34-101]()`.
4.  **Idempotency Enforcement**: Generates scoped idempotency keys for each cycle to guarantee exactly-once application.

Sources: `[internal/domain/creditgrant/model.go:32-32]`, `[internal/repository/ent/creditgrantapplication.go:34-101]`, `[internal/types/date.go:99-115]()`, `[internal/types/billing_test.go:10-94]()`

---

## Error Handling and Retry Policies

If wallet top-up or persistence encounters transient errors:
1.  **Status Transition**: The application status is set to `ApplicationStatusFailed` `[internal/types/creditgrantapplication.go:20-20]()`.
2.  **Retry Tracking**: The `RetryCount` field is incremented, and `FailureReason` records the error string `[internal/domain/creditgrantapplication/model.go:25-26]()`.
3.  **Re-enqueue**: Scheduled cron runners automatically re-query `FAILED` applications for subsequent execution attempts.

Sources: `[internal/domain/creditgrantapplication/model.go:25-26]`, `[internal/types/creditgrantapplication.go:18-20]`, `[internal/repository/ent/creditgrantapplication.go:247-285]()`

---

