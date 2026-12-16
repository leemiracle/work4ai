<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Credit Expiration Strategies · fetched 2026-11-17 -->

# Credit Expiration Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/creditgrant.go](ent/creditgrant.go)
- [ent/creditgrant/creditgrant.go](ent/creditgrant/creditgrant.go)
- [ent/creditgrant/where.go](ent/creditgrant/where.go)
- [ent/creditgrant_create.go](ent/creditgrant_create.go)
- [ent/creditgrant_update.go](ent/creditgrant_update.go)
- [ent/schema/creditgrant.go](ent/schema/creditgrant.go)
- [ent/schema/wallettransaction.go](ent/schema/wallettransaction.go)
- [ent/wallettransaction.go](ent/wallettransaction.go)
- [ent/wallettransaction/wallettransaction.go](ent/wallettransaction/wallettransaction.go)
- [ent/wallettransaction/where.go](ent/wallettransaction/where.go)
- [ent/wallettransaction_create.go](ent/wallettransaction_create.go)
- [ent/wallettransaction_update.go](ent/wallettransaction_update.go)
- [internal/api/dto/creditgrant.go](internal/api/dto/creditgrant.go)
- [internal/domain/creditgrant/model.go](internal/domain/creditgrant/model.go)
- [internal/domain/creditgrant/repository.go](internal/domain/creditgrant/repository.go)
- [internal/domain/wallet/transaction.go](internal/domain/wallet/transaction.go)
- [internal/repository/ent/creditgrant.go](internal/repository/ent/creditgrant.go)
- [internal/types/creditgrant.go](internal/types/creditgrant.go)

</details>



This page documents the three expiration strategies available for credit grants in FlexPrice, explaining how each strategy calculates expiry dates and how expired credits are handled during application processing and wallet consumption.

For information about credit grant creation and application processing, see **3.2.1 Credit Grant Application Processing**. For recurring grant period calculations, see **3.2.2 Recurring Credit Grants and Period Calculation**.

## Overview

FlexPrice supports three distinct expiration strategies that control the lifecycle of granted credits. These strategies are defined in the `CreditGrantExpiryType` enum [internal/types/creditgrant.go:74-84]() and stored on the `CreditGrant` domain model [internal/domain/creditgrant/model.go:26-29]().

| Strategy | Description | Configuration Required |
|----------|-------------|------------------------|
| `NEVER` | Credits stay available until they’re completely used—no time limit. | None |
| `DURATION` | Any unused credits disappear X days after they’re granted. | `expiration_duration`, `expiration_duration_unit` |
| `BILLING_CYCLE` | Unused credits reset at the end of each subscription period (matches the customer’s billing schedule). | None (uses subscription billing configuration) |

**Sources:** [internal/types/creditgrant.go:74-84](), [internal/domain/creditgrant/model.go:26-29]()

---

## Expiration Type Configuration

### NEVER Strategy
The `NEVER` strategy ensures credits do not have an automated expiration date. This is the default behavior if no expiration type is specified.

**Natural Language to Code Mapping: NEVER Strategy**
```mermaid
graph LR
    "User Selects 'NEVER'" --> "DTO[dto.CreateCreditGrantRequest.ExpirationType = types.CreditGrantExpiryTypeNever]"
    "DTO[dto.CreateCreditGrantRequest.ExpirationType = types.CreditGrantExpiryTypeNever]" --> "Service[creditGrantService.CreateCreditGrant]"
    "Service[creditGrantService.CreateCreditGrant]" --> "Repo[creditGrantRepository.Create]"
    "Repo[creditGrantRepository.Create]" --> "DB[CreditGrant.expiration_type = 'NEVER']"
```

When `expiration_type` is set to `CreditGrantExpiryTypeNever` [internal/types/creditgrant.go:79](), the system treats the expiry date as `nil`. The persistence layer reflects this in the `credit_grants` table where `expiration_type` is stored as a string via the `ent` repository [internal/repository/ent/creditgrant.go:65]().

**Sources:** [internal/types/creditgrant.go:79](), [internal/domain/creditgrant/model.go:26-29](), [internal/api/dto/creditgrant.go:27](), [internal/repository/ent/creditgrant.go:65]()

### DURATION Strategy
The `DURATION` strategy expires credits after a fixed time period calculated from the grant's effective date.

**Configuration Fields:**
- `expiration_duration`: An integer representing the length of time [internal/api/dto/creditgrant.go:28]().
- `expiration_duration_unit`: A `CreditGrantExpiryDurationUnit` enum (`DAY`, `WEEK`, `MONTH`, `YEAR`) [internal/types/creditgrant.go:103-112]().

**Validation Rules:**
The `CreateCreditGrantRequest.Validate()` method ensures that if the expiration type is `DURATION`, both the duration and unit are provided [internal/api/dto/creditgrant.go:132-217](). The `CreditGrantExpiryDurationUnit` must be one of the allowed values [internal/types/creditgrant.go:115-130]() and is resolved using `ResolveCreditsExpiry` [internal/types/creditgrant.go:167-176]().

**Sources:** [internal/api/dto/creditgrant.go:27-29](), [internal/api/dto/creditgrant.go:132-217](), [internal/types/creditgrant.go:103-112](), [internal/types/creditgrant.go:167-176]()

### BILLING_CYCLE Strategy
The `BILLING_CYCLE` strategy aligns credit expiration with the subscription's billing period boundaries. This is primarily used for `SUBSCRIPTION` and `PLAN` scoped grants [internal/types/creditgrant.go:16-17]().

**Natural Language to Code Mapping: BILLING_CYCLE Logic**
```mermaid
graph TB
    subgraph "subscription.Subscription"
        "Sub[CurrentPeriodStart / CurrentPeriodEnd]"
    end
    
    subgraph "creditGrantService Logic"
        "Match[Find Application Period]"
        "Logic[application.PeriodStart >= CurrentPeriodStart]"
        "Set[expiryDate = CurrentPeriodEnd]"
    end
    
    "Sub" --> "Match"
    "Match" --> "Logic"
    "Logic" --> "Set"
```

The system calculates the expiration date by determining the end of the billing cycle during which the credit is applied. This logic is enforced during the `CreditGrantApplication` lifecycle and stored in the `expiration_type` field [internal/repository/ent/creditgrant.go:65]().

**Sources:** [internal/types/creditgrant.go:83](), [internal/domain/creditgrant/model.go:26-29](), [internal/repository/ent/creditgrant.go:65]()

---

## Expiry Date Calculation Logic

The core logic for date advancement and boundary alignment resides in the `types` package [internal/types/creditgrant.go:141-159]().

### Calendar Alignment & Duration Helpers
For `DURATION` expiry types, `AddExpiryDuration` advances the start timestamp by duration units (`DAY`, `WEEK`, `MONTH`, `YEAR`) in the customer's local timezone, returning a UTC instant [internal/types/creditgrant.go:141-159]().

- **Calendar Arithmetic**: Uses `AddDate` for all units (including days and weeks) to correctly handle DST transitions and maintain local wall-clock alignment [internal/types/creditgrant.go:136-138]().
- **ResolveCreditsExpiry**: Combines duration and unit validation with `AddExpiryDuration` using UTC for non-subscription contexts like standalone wallet top-ups [internal/types/creditgrant.go:167-176]().

**Sources:** [internal/types/creditgrant.go:141-176]()

---

## Expiration Processing Flow

The expiration logic is evaluated during the application of a `CreditGrantApplication` to a customer wallet.

**Credit Grant Expiry Processing Flow**
```mermaid
stateDiagram-v2
    [*] --> PendingApp: "Create Credit Grant Application"
    PendingApp --> CheckExpiry: "Process Application"
    
    CheckExpiry --> SkipApp: "Expiry Date < Current Time"
    CheckExpiry --> ApplyApp: "Expiry Date >= Current Time or Nil"
    
    SkipApp --> UpdateStatusSkipped: "Set Status = SKIPPED"
    ApplyApp --> CreditWallet: "Apply Credits with Expiry"
    CreditWallet --> UpdateStatusApplied: "Set Status = APPLIED"
```

### Persistence and Storage
When a credit grant is created, the persistence layer records the expiration configurations via the `ent` client [internal/repository/ent/creditgrant.go:54-81]():
- `SetExpirationType` [internal/repository/ent/creditgrant.go:65]()
- `SetNillableExpirationDuration` [internal/repository/ent/creditgrant.go:66]()
- `SetNillableExpirationDurationUnit` [internal/repository/ent/creditgrant.go:67]()

**Sources:** [internal/repository/ent/creditgrant.go:54-81]()

---

## Credit Consumption and Expiry Handling

### Consumption Priority
FlexPrice uses a priority-based system for consuming credits from wallets. The `CreditGrant` model includes a `Priority` field [internal/domain/creditgrant/model.go:29](). During wallet debiting, credits are consumed based on priority order and expiration date, ensuring credits expiring soonest are exhausted first to minimize credit waste.

### Handling Expired Credits
When a credit grant reaches its expiry date, any remaining unused balance associated with that specific grant is rendered ineligible for consumption during wallet debit operations. The underlying ledger entries remain intact for auditability, but active balance calculation excludes expired grants. The `WalletTransaction` entity stores the `ExpiryDate` [internal/domain/wallet/transaction.go:28]() and `CreditsAvailable` [internal/domain/wallet/transaction.go:29]() fields, which are used to track and manage the usable balance of credits. The `wallet_transactions` table schema defines these fields [ent/schema/wallettransaction.go:96-108](). Queries for available credits will filter out transactions where `ExpiryDate` is in the past and `CreditsAvailable` is greater than zero.

**Sources:** [internal/domain/creditgrant/model.go:29](), [internal/domain/wallet/transaction.go:28-29](), [ent/schema/wallettransaction.go:96-108]()

---

## Data Model Summary

The `CreditGrant` entity stores the following expiration-related fields:

| Field | Type | Description |
|-------|------|-------------|
| `expiration_type` | `types.CreditGrantExpiryType` | NEVER, DURATION, or BILLING_CYCLE [internal/domain/creditgrant/model.go:26] |
| `expiration_duration` | `*int` | Length of time for DURATION strategy [internal/domain/creditgrant/model.go:27] |
| `expiration_duration_unit` | `*types.CreditGrantExpiryDurationUnit` | Time unit (DAY, WEEK, etc.) for DURATION strategy [internal/domain/creditgrant/model.go:28] |
| `start_date` | `*time.Time` | Effective start of the grant [internal/domain/creditgrant/model.go:31] |
| `end_date` | `*time.Time` | Effective end of the grant (optional) [internal/domain/creditgrant/model.go:32] |

**Sources:** [internal/domain/creditgrant/model.go:15-49]()

---

