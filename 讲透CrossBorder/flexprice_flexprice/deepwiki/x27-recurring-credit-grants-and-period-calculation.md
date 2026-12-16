<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Recurring Credit Grants and Period Calculation · fetched 2026-11-17 -->

# Recurring Credit Grants and Period Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/creditgrant.go](ent/creditgrant.go)
- [ent/creditgrant/creditgrant.go](ent/creditgrant/creditgrant.go)
- [ent/creditgrant/where.go](ent/creditgrant/where.go)
- [ent/creditgrant_create.go](ent/creditgrant_create.go)
- [ent/creditgrant_update.go](ent/creditgrant_update.go)
- [ent/schema/creditgrant.go](ent/schema/creditgrant.go)
- [internal/api/dto/creditgrant.go](internal/api/dto/creditgrant.go)
- [internal/domain/creditgrant/model.go](internal/domain/creditgrant/model.go)
- [internal/domain/creditgrant/repository.go](internal/domain/creditgrant/repository.go)
- [internal/ee/service/coupon_association.go](internal/ee/service/coupon_association.go)
- [internal/ee/service/creditgrant.go](internal/ee/service/creditgrant.go)
- [internal/ee/service/creditgrant_test.go](internal/ee/service/creditgrant_test.go)
- [internal/ee/service/subscription_trial.go](internal/ee/service/subscription_trial.go)
- [internal/ee/service/subscription_trial_payment_matrix_test.go](internal/ee/service/subscription_trial_payment_matrix_test.go)
- [internal/ee/service/subscription_trial_test.go](internal/ee/service/subscription_trial_test.go)
- [internal/repository/ent/creditgrant.go](internal/repository/ent/creditgrant.go)
- [internal/testutil/inmemory_creditgrant_store.go](internal/testutil/inmemory_creditgrant_store.go)
- [internal/testutil/inmemory_creditgrantapplication_store.go](internal/testutil/inmemory_creditgrantapplication_store.go)
- [internal/types/billing_anchor_scenarios_test.go](internal/types/billing_anchor_scenarios_test.go)
- [internal/types/billing_test.go](internal/types/billing_test.go)
- [internal/types/creditgrant.go](internal/types/creditgrant.go)
- [internal/types/date.go](internal/types/date.go)
- [internal/types/date_test.go](internal/types/date_test.go)

</details>



This page explains how recurring credit grants automatically issue credits to customers on a periodic basis, how billing periods are calculated via `NextBillingDate` and `nextBillingDateCore`, how grants can operate on cadences different from subscription cycles, and how subsequent period applications are generated.

## Overview and Scope

Recurring credit grants enable automatic, periodic credit issuance to subscriptions or plans. The system manages period calculation using anchor-based date logic to ensure consistent billing cycles regardless of subscription modifications or processing delays. Each period generates a `creditgrantapplication.CreditGrantApplication` record that tracks whether credits were successfully applied, skipped, or failed.

The logic is primarily encapsulated in `creditGrantService` defined in `[internal/ee/service/creditgrant.go:66-76]()` and utilized by the `ProcessScheduledCreditGrantApplications` cron worker `[internal/ee/service/creditgrant.go:45-48]()`.

Sources: `[internal/api/dto/creditgrant.go:17-51]()`, `[internal/domain/creditgrant/model.go:15-49]()`, `[internal/ee/service/creditgrant.go:45-48]()`

---

## Credit Grant Cadence and Period Configuration

Credit grants support two cadence modes defined by the `CreditGrantCadence` type in `[internal/types/creditgrant.go:38-44]()`:

| Cadence | Description | Period Required | Application Frequency |
|---------|-------------|-----------------|----------------------|
| `ONETIME` | Single credit issuance | No | Once at grant creation or scheduled date |
| `RECURRING` | Periodic credit issuance | Yes | Every billing period until `end_date` or subscription cancellation |

For `RECURRING` grants, specific fields govern the schedule:
* `period`: Defines the frequency (e.g., `DAILY`, `WEEKLY`, `MONTHLY`, `ANNUAL`, `QUARTERLY`, `HALF_YEARLY`) `[internal/types/creditgrant.go:62-72]()`.
* `period_count`: Integer multiplier for the period (e.g., a multiplier of `3` with `MONTHLY` creates a quarterly cycle) `[internal/domain/creditgrant/model.go:25]()`.
* `credit_grant_anchor`: Reference date for period boundaries. If omitted, it defaults to the `start_date` `[internal/domain/creditgrant/model.go:33]()`.

Sources: `[internal/api/dto/creditgrant.go:23-34]()`, `[internal/domain/creditgrant/model.go:168-177]()`, `[internal/types/creditgrant.go:38-60]()`

---

## Period Calculation Algorithm

The period calculation engine determines the boundaries for subsequent credit issuances. It ensures that even if an application is processed late, it stays aligned with its original anchor date. The core engine is implemented via `NextBillingDate` and `nextBillingDateCore` in `[internal/types/date.go:102-160]()`.

### Diagram: NextBillingDate Function Call Flow
```mermaid
graph TD
    A[NextBillingDateParams] --> B{NextBillingDate(params)}
    B --> C{loadTimezone(params.Timezone)}
    C --> D[localStart = params.CurrentPeriodStart.In(loc)]
    C --> E[localAnchor = params.BillingAnchor.In(loc)]
    D --> F{nextBillingDateCore(localStart, localAnchor, ...)}
    E --> F
    F --> G[result.UTC()]
    G --> H[Calculated Next Billing Date]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
```
Sources: `[internal/types/date.go:90-115]()`

### Calculation Steps
1. **Timezone Resolution**: The system resolves the IANA timezone using `loadTimezone` (`[internal/types/date.go:16-24]()`) to evaluate boundaries in local wall-clock time before returning a UTC instant (`[internal/types/date.go:102-115]()`).
2. **Anchor Alignment**: For `MONTHLY` or `ANNUAL` periods, calendar-aligned boundaries are calculated using `nextBillingDateCore` (`[internal/types/date.go:119-160]()`), handling month-end clamping and leap years.
3. **Cliffing**: If a `SubscriptionEndDate` is provided in `NextBillingDateParams`, the result is cliffed so that it does not exceed the subscription lifecycle (`[internal/types/date.go:141-143]()`).

Sources: `[internal/types/date.go:79-115]()`, `[internal/types/date.go:119-160]()`

---

## Grants with Periods Different from Subscription Cycles

Credit grants are fully decoupled from the underlying subscription's billing frequency. A subscription can bill monthly while its attached credit grants operate on a quarterly, annual, or custom period schedule.

*   **Independent Anchors**: Each `CreditGrant` entity maintains its own `credit_grant_anchor` (`[internal/domain/creditgrant/model.go:33]()`) and `period` (`[internal/domain/creditgrant/model.go:24]()`), distinct from the subscription's billing cycle anchor.
*   **Period Mismatch Handling**: When a subscription renews monthly, the `creditGrantService` evaluates pending `CreditGrantApplication` records independently based on their scheduled application timestamps rather than forcing them to align with invoice generation cycles.

Sources: `[internal/domain/creditgrant/model.go:23-33]()`, `[internal/ee/service/creditgrant.go:45-56]()`

---

## Credit Grant Application Lifecycle and Chaining

Each active period for a recurring grant materializes a `CreditGrantApplication` record. The lifecycle is orchestrated by `creditGrantService` (`[internal/ee/service/creditgrant.go:66-76]()`) and persisted via `creditGrantRepository` (`[internal/repository/ent/creditgrant.go:18-32]()`).

### Diagram: Credit Grant Application Chaining
```mermaid
graph TD
    subgraph "Credit Grant Creation"
        A[CreateCreditGrantRequest] --> B{creditGrantService.CreateCreditGrant}
        B --> C{InitializeCreditGrantWorkflow}
        C --> D[Create Initial CreditGrantApplication (PENDING)]
    end

    subgraph "Scheduled Processing (Cron)"
        E[ProcessScheduledCreditGrantApplications (Cron Job)] --> F{Find PENDING/FAILED CreditGrantApplications}
        F --> G{creditGrantService.ProcessCreditGrantApplication}
        G --> H{Apply Credits to Wallet}
    end

    subgraph "Next Period Calculation & Chaining"
        H --> I{Is RECURRING and Not Expired?}
        I -- Yes --> J{Calculate Next Period Start (NextBillingDate)}
        J --> K[Create Next CreditGrantApplication (PENDING)]
        K --> F
        I -- No --> L[Credit Grant Lifecycle Ends]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources: `[internal/ee/service/creditgrant.go:45-56]()`, `[internal/ee/service/creditgrant.go:50-52]()`, `[internal/repository/ent/creditgrant.go:34-108]()`, `[internal/testutil/inmemory_creditgrantapplication_store.go:118-125]()`

### Application Creation and Chaining Logic
1.  **Workflow Initialization**: When a grant is attached, `InitializeCreditGrantWorkflow` (`[internal/ee/service/creditgrant.go:50-52]()`) generates the initial application.
2.  **Cron Processing**: The cron runner executes `ProcessScheduledCreditGrantApplications` every 15 minutes (`[internal/ee/service/creditgrant.go:45-48]()`), fetching pending records via `creditgrant.Repository`.
3.  **Next Period Generation**: Upon successfully applying credits to the customer's wallet, if the cadence is `RECURRING`, the system calculates the next period boundary and inserts a subsequent `PENDING` application.

Sources: `[internal/ee/service/creditgrant.go:45-56]()`, `[internal/repository/ent/creditgrant.go:34-108]()`

---

