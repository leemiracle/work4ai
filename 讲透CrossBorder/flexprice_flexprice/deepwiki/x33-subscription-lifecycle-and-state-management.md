<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Subscription Lifecycle and State Management · fetched 2026-11-17 -->

# Subscription Lifecycle and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/schema/subscription.go](ent/schema/subscription.go)
- [ent/subscription.go](ent/subscription.go)
- [ent/subscription/subscription.go](ent/subscription/subscription.go)
- [ent/subscription/where.go](ent/subscription/where.go)
- [ent/subscription_create.go](ent/subscription_create.go)
- [ent/subscription_update.go](ent/subscription_update.go)
- [internal/domain/subscription/model.go](internal/domain/subscription/model.go)
- [internal/ee/service/coupon_association.go](internal/ee/service/coupon_association.go)
- [internal/ee/service/creditgrant.go](internal/ee/service/creditgrant.go)
- [internal/ee/service/creditgrant_test.go](internal/ee/service/creditgrant_test.go)
- [internal/ee/service/subscription_trial.go](internal/ee/service/subscription_trial.go)
- [internal/ee/service/subscription_trial_payment_matrix_test.go](internal/ee/service/subscription_trial_payment_matrix_test.go)
- [internal/ee/service/subscription_trial_test.go](internal/ee/service/subscription_trial_test.go)
- [internal/testutil/inmemory_creditgrant_store.go](internal/testutil/inmemory_creditgrant_store.go)
- [internal/testutil/inmemory_creditgrantapplication_store.go](internal/testutil/inmemory_creditgrantapplication_store.go)
- [internal/types/billing_anchor_scenarios_test.go](internal/types/billing_anchor_scenarios_test.go)
- [internal/types/billing_test.go](internal/types/billing_test.go)
- [internal/types/date.go](internal/types/date.go)
- [internal/types/date_test.go](internal/types/date_test.go)

</details>



## Purpose and Scope

This page documents the subscription state machine, status transitions, billing period advancement, and lifecycle operations including activation, cancellation, pause/resume, and trial processing within the FlexPrice platform. It details the implementation of the `types.SubscriptionStatus` model and the services governing period transitions, trials, and billing.

Sources: [internal/types/subscription.go:92-101](), [internal/domain/subscription/model.go:13-143]()

---

## Subscription Status Model

### Status Enumeration

The system defines subscription statuses represented by the `types.SubscriptionStatus` type. These statuses control operational behavior, billing eligibility, and state transitions as defined in the Ent schema and domain models.

| Status | Description | Billable | Implementation Constant |
|--------|-------------|----------|-------------------------|
| `DRAFT` | Created but not yet activated. Initial state for un-activated subscriptions. | No | `types.SubscriptionStatusDraft` |
| `TRIALING` | In a trial period; trial boundaries are tracked via `TrialStart` and `TrialEnd`. | No/Yes* | `types.SubscriptionStatusTrialing` |
| `ACTIVE` | Operational and billing normally. | Yes | `types.SubscriptionStatusActive` |
| `PAUSED` | Temporarily suspended; billing is halted. | No | `types.SubscriptionStatusPaused` |
| `INCOMPLETE` | Awaiting initial payment for activation or trial end processing. | No | `types.SubscriptionStatusIncomplete` |
| `CANCELLED` | Terminated permanently. | No | `types.SubscriptionStatusCancelled` |

*\*Trial billing depends on specific plan and price configuration.*

Sources: [ent/schema/subscription.go:51-56](), [internal/domain/subscription/model.go:26-26]()

### State Machine and Code Entities

The following diagram bridges natural language lifecycle states to specific service methods and repository updates that trigger transitions within the codebase.

Title: Subscription State Machine Code Entity Mapping
```mermaid
graph TD
    subgraph "States (types.SubscriptionStatus)"
        DRAFT[""SubscriptionStatusDraft""]
        ACTIVE[""SubscriptionStatusActive""]
        TRIALING[""SubscriptionStatusTrialing""]
        PAUSED[""SubscriptionStatusPaused""]
        INCOMPLETE[""SubscriptionStatusIncomplete""]
        CANCELLED[""SubscriptionStatusCancelled""]
    end

    subgraph "Service Methods (internal/service)"
        CreateSub[""CreateSubscription""]
        ActivateSub[""ActivateIncompleteSubscription""]
        ProcessTrial[""ProcessTrialEndDue""]
        PauseSub[""PauseSubscription""]
        ResumeSub[""ResumeSubscription""]
        CancelSub[""CancelSubscription""]
    end

    [*] --> CreateSub
    CreateSub --> DRAFT
    CreateSub --> TRIALING
    CreateSub --> ACTIVE
    
    DRAFT -- "ActivateSub" --> ACTIVE
    TRIALING -- "ProcessTrial" --> INCOMPLETE
    INCOMPLETE -- "Payment Successful" --> ACTIVE
    
    ACTIVE -- "PauseSub" --> PAUSED
    PAUSED -- "ResumeSub" --> ACTIVE
    
    ACTIVE -- "CancelSub" --> CANCELLED
    TRIALING -- "CancelSub" --> CANCELLED
    PAUSED -- "CancelSub" --> CANCELLED
```

Sources: [ent/schema/subscription.go:51-56](), [internal/domain/subscription/model.go:26-26]()

---

## Trial Lifecycle Management

Trials are managed through temporal boundaries and automated processing routines.

### Trial Window Initialization
The trial period is configured during subscription creation. The system supports explicit trial dates or duration-based offsets calculated via price definitions.

1. **Explicit Window**: Handled via `TrialStart` and `TrialEnd` parameters in the subscription schema and domain model [ent/schema/subscription.go:82-87](), [internal/domain/subscription/model.go:68-72]().
2. **Status Transition**: Subscriptions with an active trial window are initialized with `types.SubscriptionStatusTrialing`.
3. **Price Configuration**: Individual prices can define trial parameters processed during the initialization flow [internal/domain/subscription/model.go:68-72]().

Sources: [ent/schema/subscription.go:82-87](), [internal/domain/subscription/model.go:68-72]()

---

## Billing Period Management

### Temporal Tracking
Subscriptions track cycle periods using fields persisted via `subscription` schema models:
- **BillingAnchor**: The reference point that aligns future billing cycle dates [ent/schema/subscription.go:63-64]().
- **CurrentPeriodStart / CurrentPeriodEnd**: The exact boundaries of the current active billing window [ent/schema/subscription.go:70-73]().
- **BillingCadence**: Determines the recurrence frequency [ent/schema/subscription.go:88-91]().

### Next Billing Date Calculation
The system uses `NextBillingDate` in `internal/types/date.go` to compute next period boundaries based on the `BillingAnchor`, `BillingPeriod`, and `Timezone`.

1. **Timezone Handling**: Dates are stored in UTC but calculations factor in the customer's IANA timezone configuration [internal/types/date.go:16-24](), [internal/types/date.go:99-115]().
2. **Billing Cycle Logic**: Supports both anniversary and calendar-aligned billing anchors [internal/types/date.go:81-89]().
3. **Period Advancement**: The core function `nextBillingDateCore` manages calendar arithmetic for monthly, annual, weekly, and daily periods [internal/types/date.go:118-170]().

Sources: [ent/schema/subscription.go:63-95](), [internal/types/date.go:16-170]()

---

## Pause and Resume Operations

Subscriptions can be paused to halt ongoing billing while retaining configuration state.

- **Pause Persistence**: The repository updates subscription records and records pause statuses (`PauseStatus`, `ActivePauseID`) [ent/schema/subscription.go:106-117]().
- **Pause History**: The system tracks pause intervals via associated pause records, enabling multiple pause/resume cycles [ent/schema/subscription.go:112-117]().
- **State Transition**: Paused subscriptions transition to `types.SubscriptionStatusPaused` [ent/schema/subscription.go:51-56]().

Sources: [ent/schema/subscription.go:51-117](), [internal/domain/subscription/model.go:89-94]()

---

## Cancellation and Termination

FlexPrice supports multiple cancellation behaviours via the state machine and repository flags:

1. **Immediate Cancellation**: Sets `SubscriptionStatus` to `cancelled` and records `CancelledAt` [ent/schema/subscription.go:51-56](), [ent/schema/subscription.go:74-76]().
2. **At Period End**: Sets the `CancelAtPeriodEnd` flag to `true`; the subscription remains active until `CurrentPeriodEnd` is reached [ent/schema/subscription.go:80-81]().
3. **Scheduled Cancellation**: Evaluates a specific `CancelAt` timestamp for future termination [ent/schema/subscription.go:77-79]().

Sources: [ent/schema/subscription.go:51-81](), [internal/domain/subscription/model.go:59-66]()

---

## Entitlement Grant Lifecycle Integration

Subscription state changes directly dictate entitlement grant validity windows and credit grant synchronization.

- **Grant Creation & Management**: `CreditGrantService` and related handlers manage usage buckets associated with subscription phases [internal/ee/service/creditgrant.go:20-64]().
- **Window Synchronization**: When subscription phases or line items change, existing windows terminate at calculated boundaries while successor windows tile without overlaps.

Sources: [internal/ee/service/creditgrant.go:20-64]()

---

## Implementation Data Flow and Code Entity Mapping

The following sequence diagram illustrates how service entities coordinate with repository layers to manage subscription lifecycle updates.

Title: Subscription Lifecycle Code Entity Flow
```mermaid
sequenceDiagram
    participant API as ""SubscriptionHandler""
    participant SVC as ""subscriptionService""
    participant REPO as ""subscriptionRepository""
    participant DB as ""postgres.IClient""

    API->>SVC: ""CreateSubscription(ctx, req)""
    SVC->>REPO: ""Create(ctx, sub)""
    REPO->>DB: ""client.Subscription.Create()""
    DB-->>REPO: ""ent.Subscription""
    REPO-->>SVC: ""domain.Subscription""
    SVC-->>API: ""SubscriptionResponse""

    Note over SVC, DB: ""Trial & State Processing""
    SVC->>REPO: ""GetForUpdate(ctx, id)""
    REPO->>DB: ""SELECT ... FOR UPDATE""
    SVC->>REPO: ""Update(ctx, sub)""
    REPO->>DB: ""client.Subscription.Update()""
```

Sources: [ent/subscription_create.go:26-224](), [ent/subscription_update.go:28-3028]()

---

## Summary of Core Lifecycle Entities

| Entity | Role | File Reference |
|--------|------|----------------|
| `Subscription` | Main state container, period tracker, and configuration root. | [ent/schema/subscription.go:17-220]() |
| `Subscription` (Domain) | Domain model representation of subscription state. | [internal/domain/subscription/model.go:13-143]() |
| `SubscriptionStatus` | Enumeration of lifecycle states (`ACTIVE`, `TRIALING`, etc.). | [ent/schema/subscription.go:51-56]() |
| `SubscriptionType` | Categorizes hierarchy role (`standalone`, `parent`, `inherited`). | [ent/schema/subscription.go:204-210]() |
| `SubscriptionPause` | Records pause/resume history and metadata fields. | [ent/schema/subscription.go:106-117]() |

Sources: [ent/schema/subscription.go:17-220](), [internal/domain/subscription/model.go:13-143]()

---

