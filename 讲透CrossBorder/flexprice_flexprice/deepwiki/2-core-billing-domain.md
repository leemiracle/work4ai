<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · page 2 Core Billing Domain · fetched 2026-11-17 -->

# Core Billing Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/prds/multi-cadence-billing.md](docs/prds/multi-cadence-billing.md)
- [internal/api/dto/subscription.go](internal/api/dto/subscription.go)
- [internal/api/dto/subscription_test.go](internal/api/dto/subscription_test.go)
- [internal/api/v1/subscription.go](internal/api/v1/subscription.go)
- [internal/domain/subscription/model_test.go](internal/domain/subscription/model_test.go)
- [internal/ee/service/billing.go](internal/ee/service/billing.go)
- [internal/ee/service/billing_entitlement_quantity_test.go](internal/ee/service/billing_entitlement_quantity_test.go)
- [internal/ee/service/billing_meter_usage.go](internal/ee/service/billing_meter_usage.go)
- [internal/ee/service/billing_test.go](internal/ee/service/billing_test.go)
- [internal/ee/service/invoice_discount_credit_workflow_test.go](internal/ee/service/invoice_discount_credit_workflow_test.go)
- [internal/ee/service/line_item_proration.go](internal/ee/service/line_item_proration.go)
- [internal/ee/service/line_item_proration_test.go](internal/ee/service/line_item_proration_test.go)
- [internal/ee/service/multi_cadence_addon_matrix_test.go](internal/ee/service/multi_cadence_addon_matrix_test.go)
- [internal/ee/service/proration.go](internal/ee/service/proration.go)
- [internal/ee/service/subscription.go](internal/ee/service/subscription.go)
- [internal/ee/service/subscription_addon.go](internal/ee/service/subscription_addon.go)
- [internal/ee/service/subscription_addon_test.go](internal/ee/service/subscription_addon_test.go)
- [internal/ee/service/subscription_change_test.go](internal/ee/service/subscription_change_test.go)
- [internal/ee/service/subscription_create_test.go](internal/ee/service/subscription_create_test.go)
- [internal/ee/service/subscription_line_item.go](internal/ee/service/subscription_line_item.go)
- [internal/ee/service/subscription_line_item_test.go](internal/ee/service/subscription_line_item_test.go)
- [internal/ee/service/subscription_test.go](internal/ee/service/subscription_test.go)
- [internal/ee/service/subscription_threshold_billing_test.go](internal/ee/service/subscription_threshold_billing_test.go)
- [internal/ee/service/subscription_timezone_test.go](internal/ee/service/subscription_timezone_test.go)
- [internal/interfaces/service.go](internal/interfaces/service.go)
- [internal/testutil/inmemory_subscription_store_test.go](internal/testutil/inmemory_subscription_store_test.go)
- [internal/types/subscription.go](internal/types/subscription.go)

</details>



This page documents the core billing domain of FlexPrice, encompassing subscriptions, invoices, billing calculations, plans, and prices. The billing domain forms the heart of the FlexPrice system, orchestrating the conversion of customer subscriptions into invoices through calculation logic that handles fixed charges, usage-based consumption, proration, discounts, and credits.

For usage tracking and event processing, see [Usage-Based Billing and Event Processing](#4). For wallet and credit operations, see [Wallet and Credits System](#3). For payment gateway integrations, see [Payment Processing and Gateway Integrations](#6).

Sources: [internal/ee/service/subscription.go:35-44](), [internal/ee/service/billing.go:45-93]()

## Domain Architecture

The billing domain follows a layered service architecture separating API handlers, service logic, and repository layers. Core services operate on domain models and persist via Ent-based repositories.

### Core Services and Responsibilities

Title: "Billing Service Architecture"
```mermaid
graph TB
    subgraph "Service Layer"
        SS["subscriptionService"]
        BS["billingService"]
        IS["invoiceService"]
        PRS["priceService"]
        PLS["planService"]
    end
    
    subgraph "Domain Models"
        Sub["Subscription"]
        LineItem["SubscriptionLineItem"]
        Invoice["Invoice"]
        Price["Price"]
        Plan["Plan"]
    end
    
    subgraph "Interfaces"
        IntSub["SubscriptionService"]
        IntInv["InvoiceService"]
        IntBill["BillingService"]
    end
    
    IntSub --> SS
    IntInv --> IS
    IntBill --> BS
    
    SS --> Sub
    SS --> LineItem
    BS --> Sub
    IS --> Invoice
    PRS --> Price
    PLS --> Plan
```
**Key Service Interfaces:**

| Service | File Pointer | Primary Responsibilities |
|---------|------|-------------------------|
| `SubscriptionService` | [internal/interfaces/service.go:96-108]() | Subscription lifecycle (create, update, cancel, pause, resume), addon attachments, and line item management. |
| `InvoiceService` | [internal/interfaces/service.go:46-61]() | Invoice CRUD, draft computation, finalization, voiding, and external discount application. |
| `BillingService` | [internal/ee/service/billing.go:45-93]() | Orchestrates charge calculation, proration, usage billing, and invoice request generation. |
| `PlanService` | [internal/interfaces/service.go:63-72]() | Plan management, cloning, and price synchronization (`SyncPlanPrices`, `SyncPlanPricesV2`). |

Sources: [internal/interfaces/service.go:46-108](), [internal/ee/service/billing.go:45-93]()

### Domain Model Relationships

Title: "Billing Entity Relationship Diagram"
```mermaid
erDiagram
    "Subscription" ||--o{ "SubscriptionLineItem" : "has"
    "Subscription" }o--|| "Plan" : "references"
    "Subscription" }o--|| "Customer" : "belongs to"
    "SubscriptionLineItem" }o--|| "Price" : "references"
    "Invoice" }o--|| "Subscription" : "references"
    "Invoice" ||--o{ "InvoiceLineItem" : "contains"
    "InvoiceLineItem" }o--|| "Price" : "references"
    "Plan" ||--o{ "Price" : "has"
```

**Core Domain Objects:**
- **Subscription**: Central entity managing the billing relationship, statuses (`ACTIVE`, `TRIALING`, `CANCELLED`, etc.), and billing cycles [internal/ee/service/subscription.go:35-44]().
- **SubscriptionLineItem**: Connects subscriptions to specific prices (plan or addon scope), tracking quantities, overrides, and commitment configurations [internal/api/dto/subscription.go:76-90]().
- **Invoice**: Record of amounts due supporting subscription and one-off types [internal/interfaces/service.go:46-61]().
- **Price**: Defines cost structure, supporting `FLAT_FEE`, `PACKAGE`, and `TIERED` billing models across fiat and custom units [internal/ee/service/billing.go:113-141]().

Sources: [internal/ee/service/subscription.go:35-44](), [internal/api/dto/subscription.go:76-90](), [internal/interfaces/service.go:46-61](), [internal/ee/service/billing.go:113-141]()

### Natural Language to Code Entity Mapping

Title: "Subscription and Billing Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Create["Subscription Creation Flow"]
        NL_Calc["Billing & Proration Calculation"]
    end

    subgraph "Code Entity Space"
        CE_Create["subscriptionService.createSubscription() \n internal/ee/service/subscription.go:74"]
        CE_Addon["subscriptionService.AttachAddon() \n internal/ee/service/subscription_addon.go:19"]
        CE_Billing["billingService.CalculateAllCharges() \n internal/ee/service/billing.go:53"]
        CE_Proration["lineItemProrationService.Compute() \n internal/ee/service/line_item_proration.go:89"]
    end

    NL_Create --> CE_Create
    NL_Create --> CE_Addon
    NL_Calc --> CE_Billing
    NL_Calc --> CE_Proration
```
Sources: [internal/ee/service/subscription.go:74-74](), [internal/ee/service/subscription_addon.go:19-24](), [internal/ee/service/billing.go:53-53](), [internal/ee/service/line_item_proration.go:89-89]()

---

## 2.1 Subscription Management

Subscription management governs the lifecycle from creation through activation, modification, pausing, resumption, and cancellation. It handles line items, inline price creation, price overrides, commitment pricing, addons, subscription changes via Plan Change V2, and payment-gated flows (`CreateSubscription`, `AttachAddon`).

For full technical details, see [Subscription Management](#2.1).

Sources: [internal/ee/service/subscription.go:73-143](), [internal/api/dto/subscription.go:19-39]()

---

## 2.2 Billing Calculation Engine

The billing engine (`BillingService`) orchestrates charge calculations by combining fixed recurring fees and usage-based charges. It classifies invoice line items by cadence (`ADVANCE` vs `ARREAR`), applies proration using `LineItemProrationService`, and integrates with `meter_usage` queries for metered features.

For full technical details, see [Billing Calculation Engine](#2.2).

Sources: [internal/ee/service/billing.go:45-93](), [internal/ee/service/line_item_proration.go:74-79]()

---

## 2.3 Invoice Management

Invoice management handles creation, draft finalization, line item adjustments, discount/coupon application, and payment collection via `InvoiceService`. It also supports credit notes for refunds and adjustments on paid or unpaid invoices.

For full technical details, see [Invoice Management](#2.3).

Sources: [internal/interfaces/service.go:46-61]()

---

## 2.4 Plan and Price Management

Plan and price management handles pricing structure definition, versioning, multi-currency support (fiat and custom units), and subscription-scoped price overrides via `PlanService` and `PriceService`.

For full technical details, see [Plan and Price Management](#2.4).

Sources: [internal/interfaces/service.go:63-72]()

---

