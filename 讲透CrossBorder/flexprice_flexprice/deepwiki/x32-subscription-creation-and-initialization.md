<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Subscription Creation and Initialization · fetched 2026-11-17 -->

# Subscription Creation and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/dto/subscription.go](internal/api/dto/subscription.go)
- [internal/api/dto/subscription_line_item.go](internal/api/dto/subscription_line_item.go)
- [internal/api/dto/subscription_line_item_test.go](internal/api/dto/subscription_line_item_test.go)
- [internal/api/dto/subscription_test.go](internal/api/dto/subscription_test.go)
- [internal/api/v1/subscription.go](internal/api/v1/subscription.go)
- [internal/domain/subscription/line_item.go](internal/domain/subscription/line_item.go)
- [internal/domain/subscription/line_item_repository.go](internal/domain/subscription/line_item_repository.go)
- [internal/domain/subscription/repository.go](internal/domain/subscription/repository.go)
- [internal/ee/service/subscription.go](internal/ee/service/subscription.go)
- [internal/ee/service/subscription_addon.go](internal/ee/service/subscription_addon.go)
- [internal/ee/service/subscription_change_test.go](internal/ee/service/subscription_change_test.go)
- [internal/ee/service/subscription_line_item.go](internal/ee/service/subscription_line_item.go)
- [internal/ee/service/subscription_line_item_test.go](internal/ee/service/subscription_line_item_test.go)
- [internal/ee/service/subscription_plan_swap_test.go](internal/ee/service/subscription_plan_swap_test.go)
- [internal/ee/service/subscription_test.go](internal/ee/service/subscription_test.go)
- [internal/ee/service/subscription_threshold_billing_test.go](internal/ee/service/subscription_threshold_billing_test.go)
- [internal/ee/service/subscription_timezone_test.go](internal/ee/service/subscription_timezone_test.go)
- [internal/interfaces/service.go](internal/interfaces/service.go)
- [internal/repository/ent/subscription.go](internal/repository/ent/subscription.go)
- [internal/repository/ent/subscription_line_item.go](internal/repository/ent/subscription_line_item.go)
- [internal/testutil/inmemory_subscription_line_item_store.go](internal/testutil/inmemory_subscription_line_item_store.go)
- [internal/testutil/inmemory_subscription_store.go](internal/testutil/inmemory_subscription_store.go)
- [internal/types/commitment.go](internal/types/commitment.go)
- [internal/types/commitment_test.go](internal/types/commitment_test.go)
- [internal/types/subscription.go](internal/types/subscription.go)
- [internal/types/subscription_line_item_filter.go](internal/types/subscription_line_item_filter.go)

</details>



This page details the subscription creation flow in FlexPrice, covering plan validation, customer verification, payment behavior configuration, collection methods, and initial invoice generation.

## Purpose and Scope

Subscription creation is the entry point for establishing a customer's recurring billing relationship. This process:
- Validates customer and plan eligibility.
- Configures payment and collection behavior.
- Calculates billing dates and periods.
- Creates subscription line items from plan prices, including overrides and commitments.
- Optionally generates an initial invoice and determines subscription status based on payment outcomes.
- Supports payment-gated creation via checkout sessions for B2B2C scenarios.

The core implementation resides in the `SubscriptionService` interface [internal/interfaces/service.go:96-108](), with the primary logic executed in the `createSubscription` method [internal/ee/service/subscription.go:74-213]().

Sources: [internal/interfaces/service.go:96-108](), [internal/ee/service/subscription.go:74-213]()

## Request Structure and Validation

### CreateSubscriptionRequest

The `dto.CreateSubscriptionRequest` defines all parameters for subscription creation [internal/api/dto/subscription.go:19-39]().

**Key Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `customer_id` | string | ✓* | FlexPrice customer ID |
| `external_customer_id` | string | ✓* | Customer ID from external system |
| `plan_id` | string | ✓ | Plan to subscribe to |
| `currency` | string | ✓ | 3-letter ISO currency code |
| `billing_period` | BillingPeriod | ✓ | DAY, WEEK, MONTH, etc. |
| `billing_cycle` | BillingCycle |  | ANNIVERSARY or CALENDAR |
| `start_date` | *time.Time |  | Subscription start (default: now) |
| `payment_behavior` | *PaymentBehavior|  | Controls status on payment failure |
| `collection_method` | *CollectionMethod|  | CHARGE_AUTOMATICALLY or SEND_INVOICE |
| `checkout` | *CheckoutRequest |  | Enables payment-gated activation |

\* Either `customer_id` or `external_customer_id` must be provided.

### Natural Language to Code Entity: Request Validation
This diagram maps high-level validation requirements to specific code functions and types.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        ReqInput["API Request Input"]
        ValidCust["Active Customer Check"]
        ValidPlan["Active Plan Check"]
        ValidCycle["Billing Cycle Defaults"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        DTO["dto.CreateSubscriptionRequest"]
        ValFunc["req.Validate()"]
        CustRepo["CustomerRepo.Get"]
        PlanRepo["PlanRepo.Get"]
        TypesBC["types.BillingCycleAnniversary"]
    end

    ReqInput --> DTO
    DTO --> ValFunc
    ValidCust --> CustRepo
    ValidPlan --> PlanRepo
    ValidCycle --> TypesBC
```
Sources: [internal/api/dto/subscription.go:19-62](), [internal/ee/service/subscription.go:78-121](), [internal/api/dto/subscription_test.go:43-85]()

## Subscription Creation Flow

The `subscriptionService.createSubscription` method [internal/ee/service/subscription.go:74-213]() orchestrates the initialization:

1.  **Customer & Plan Resolution**: Retrieves the customer [internal/ee/service/subscription.go:93-100]() and plan [internal/ee/service/subscription.go:112-115](), ensuring both are in `StatusPublished` [internal/ee/service/subscription.go:104-121]().
2.  **Timezone Inheritance**: The subscription always inherits the customer's timezone; the API request field is ignored to maintain billing consistency [internal/ee/service/subscription.go:131-136]().
3.  **Price Filtering**: Validates and filters prices associated with the plan using `ValidateAndFilterPricesForSubscription` [internal/ee/service/subscription.go:140]().
4.  **Date Calculation**: 
    - Sets `StartDate` (defaults to `time.Now().UTC()`) [internal/ee/service/subscription.go:166-170]().
    - Calculates `BillingAnchor`. For `BillingCycleCalendar`, it uses `types.CalculateCalendarBillingAnchor` [internal/ee/service/subscription.go:171-177]().
    - Computes `CurrentPeriodEnd` using `types.NextBillingDate` [internal/ee/service/subscription.go:181-185]().
5.  **Line Item Initialization**: Iterates through valid prices to create `SubscriptionLineItem` entities, applying quantity overrides and commitment configurations.
6.  **Persistence**: Saves the subscription and its line items within a database transaction via the repository layer.

### Natural Language to Code Entity: Database Persistence
This diagram maps domain concepts to specific ORM entities and repository methods.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        SaveSub["Save Subscription"]
        SaveItems["Save Line Items"]
        RepoAccess["Repository Access"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        EntSub["ent.Subscription"]
        SubRepo["SubscriptionRepo.Create"]
        SubModel["subscription.Subscription"]
        LineItemRepo["SubscriptionLineItemRepo.Create"]
    end

    SaveSub --> SubModel
    SubModel --> SubRepo
    SubRepo --> EntSub
    SaveItems --> LineItemRepo
```
Sources: [internal/ee/service/subscription.go:74-213](), [internal/repository/ent/subscription.go:42-113](), [internal/repository/ent/subscription_line_item.go:54-153]()

## Payment and Collection Configuration

### Collection Method
Determines how invoices are collected:
- `charge_automatically`: System attempts to charge the saved payment method.
- `send_invoice`: Invoice is sent to the customer for manual payment.

### Payment Behavior
Controls the subscription state if an immediate payment fails:

| Payment Behavior | Description |
|------------------|-------------|
| `allow_incomplete` | Attempts payment; if it fails, status becomes `incomplete`. |
| `default_incomplete` | Always starts as `incomplete` if payment is required. |
| `error_if_incomplete` | Subscription creation fails if the payment attempt fails. |
| `default_active` | Subscription becomes `active` without an immediate payment attempt. |

Sources: [internal/types/subscription.go:129-168](), [internal/ee/service/subscription_test.go:70-116]()

## Payment-Gated Subscription Creation

When the `checkout` parameter is provided in the `CreateSubscriptionRequest`, FlexPrice enables a "pay-first" flow:

1.  **Draft Creation**: The subscription is initially created with `SubscriptionStatusDraft`.
2.  **Invoice Calculation**: The system generates a draft invoice for the first period.
3.  **Checkout Decision**:
    - If the invoice amount is zero (e.g., usage-only plan or trial), the subscription is activated immediately.
    - If a positive amount is due, a `CheckoutSession` is created, and the subscription remains in `DRAFT` status until payment is confirmed via webhook.
4.  **Activation**: Upon successful payment, the `CheckoutSession` is marked `COMPLETED`, and the subscription status transitions to `ACTIVE`.

Sources: [internal/ee/service/subscription.go:79-85]()

## Commitment Configuration

Subscriptions support minimum spend or quantity commitments at the line-item level via `LineItemCommitmentConfig` [internal/api/dto/subscription.go:76-90]().

- **Commitment Type**: Can be `amount` or `quantity` [internal/api/dto/subscription.go:79]().
- **Overage Factor**: A multiplier for usage charges exceeding the commitment [internal/api/dto/subscription.go:80-81]().
- **Windowed Commitments**: If `IsWindowCommitment` is true, commitments are applied per time window (e.g., daily) rather than per billing cycle [internal/api/dto/subscription.go:84-85]().
- **True-Up**: `EnableTrueUp` determines if a fee is charged when usage falls below the commitment [internal/api/dto/subscription.go:82-83]().

Validation ensures that a single line item does not have both `commitment_amount` and `commitment_quantity` set [internal/api/dto/subscription.go:157-165]().

Sources: [internal/api/dto/subscription.go:76-180](), [internal/api/dto/subscription_test.go:13-41]()

## Key Files and Classes

| File Path | Role |
|-----------|------|
| `internal/ee/service/subscription.go` | Main implementation of subscription creation logic [internal/ee/service/subscription.go:36](). |
| `internal/interfaces/service.go` | Defines the `SubscriptionService` interface [internal/interfaces/service.go:96](). |
| `internal/api/dto/subscription.go` | Request/Response data transfer objects and validation [internal/api/dto/subscription.go:1](). |
| `internal/repository/ent/subscription.go` | ORM-backed subscription persistence layer [internal/repository/ent/subscription.go:26](). |

Sources: [internal/ee/service/subscription.go:36-44](), [internal/interfaces/service.go:96-108](), [internal/api/dto/subscription.go:1-62](), [internal/repository/ent/subscription.go:26-40]()

---

