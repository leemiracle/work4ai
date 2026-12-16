<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Invoice Line Items, Discounts, and Credits · fetched 2026-11-17 -->

# Invoice Line Items, Discounts, and Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/2026-07-24-subscription-updated-webhook-derivation.md](docs/design/2026-07-24-subscription-updated-webhook-derivation.md)
- [ent/schema/coupon.go](ent/schema/coupon.go)
- [internal/api/dto/coupon.go](internal/api/dto/coupon.go)
- [internal/api/dto/coupon_test.go](internal/api/dto/coupon_test.go)
- [internal/api/dto/dashboard.go](internal/api/dto/dashboard.go)
- [internal/api/dto/revenue_dashboard.go](internal/api/dto/revenue_dashboard.go)
- [internal/api/v1/dashboard.go](internal/api/v1/dashboard.go)
- [internal/domain/coupon/model.go](internal/domain/coupon/model.go)
- [internal/domain/coupon/repository.go](internal/domain/coupon/repository.go)
- [internal/domain/invoice/builder.go](internal/domain/invoice/builder.go)
- [internal/domain/invoice/line_item_repository.go](internal/domain/invoice/line_item_repository.go)
- [internal/domain/invoice/revenue.go](internal/domain/invoice/revenue.go)
- [internal/ee/service/billing_grouped_invoicing_coupon_test.go](internal/ee/service/billing_grouped_invoicing_coupon_test.go)
- [internal/ee/service/coupon_application.go](internal/ee/service/coupon_application.go)
- [internal/ee/service/coupon_application_test.go](internal/ee/service/coupon_application_test.go)
- [internal/ee/service/coupon_association_test.go](internal/ee/service/coupon_association_test.go)
- [internal/ee/service/invoice_recalculate_discount.go](internal/ee/service/invoice_recalculate_discount.go)
- [internal/ee/service/invoice_recalculate_discount_test.go](internal/ee/service/invoice_recalculate_discount_test.go)
- [internal/ee/service/subscription_coupon_test.go](internal/ee/service/subscription_coupon_test.go)
- [internal/ee/service/subscription_grouped_invoicing.go](internal/ee/service/subscription_grouped_invoicing.go)
- [internal/ee/service/subscription_grouped_invoicing_test.go](internal/ee/service/subscription_grouped_invoicing_test.go)
- [internal/ee/service/subscription_modification_grouped.go](internal/ee/service/subscription_modification_grouped.go)
- [internal/ee/service/subscription_modification_trial_end.go](internal/ee/service/subscription_modification_trial_end.go)
- [internal/repository/ent/coupon.go](internal/repository/ent/coupon.go)
- [internal/repository/ent/coupon_test.go](internal/repository/ent/coupon_test.go)
- [internal/repository/ent/invoice_line_item.go](internal/repository/ent/invoice_line_item.go)
- [internal/testutil/inmemory_coupon_store.go](internal/testutil/inmemory_coupon_store.go)
- [internal/testutil/inmemory_invoice_line_item_store.go](internal/testutil/inmemory_invoice_line_item_store.go)
- [internal/types/dashboard.go](internal/types/dashboard.go)
- [internal/types/invoice_line_item_filter.go](internal/types/invoice_line_item_filter.go)

</details>



## Purpose and Scope

This page provides a technical deep dive into the structure of invoice line items, the hierarchical discount system, and the application of prepaid credits within FlexPrice. It details the implementation of line-level vs. invoice-level coupons, draft invoice discount recalculation workflows, the calculation logic, and the strict order of operations required to maintain financial accuracy across the billing engine.

---

## Invoice Line Item Structure

Invoice line items (`InvoiceLineItem`) are the granular building blocks of an invoice. They represent specific charges, such as subscription fees, usage-based metered items, or manual adjustments.

### Data Model and Key Entities

```mermaid
classDiagram
    class "InvoiceLineItem" {
        +String ID
        +String InvoiceID
        +String CustomerID
        +String SubscriptionID
        +String EntityID
        +String EntityType
        +String PriceID
        +String PriceType
        +String MeterID
        +Decimal Amount
        +Decimal Quantity
        +Decimal LineItemDiscount
        +Decimal InvoiceLevelDiscount
        +Decimal PrepaidCreditsApplied
        +Decimal AdjustedEntitlementQuantity
        +Time PeriodStart
        +Time PeriodEnd
        +String ParentLineItemID
    }

    class "Invoice" {
        +String ID
        +Decimal Subtotal
        +Decimal TotalDiscount
        +Decimal TotalTax
        +Decimal TotalPrepaidCreditsApplied
        +Decimal Total
        +Decimal AmountDue
    }

    "Invoice" "1" -- "*" "InvoiceLineItem" : "contains via line_items edge"
```

The domain model for `InvoiceLineItem` includes fields for tracking both line-level and distributed invoice-level discounts, as well as the amount of prepaid credits applied to that specific item [internal/repository/ent/invoice_line_item.go:172-174](). The database schema mirrors this, using `numeric(20,8)` for high-precision financial values [internal/repository/ent/invoice_line_item.go:72-73]().

Each line item can also track `AdjustedEntitlementQuantity`, representing units covered by entitlements that were deducted from raw usage [internal/repository/ent/invoice_line_item.go:82](). For auditability, line items maintain a `ParentLineItemID` to track history across edits, forming a linked-list chain when a draft invoice is modified [internal/repository/ent/invoice_line_item.go:83](). The model also supports custom currency projections via `CustomCurrency` [internal/repository/ent/invoice_line_item.go:80]().

The `invoiceLineItemRepository` handles persistence operations for `InvoiceLineItem` entities, including `Create` [internal/repository/ent/invoice_line_item.go:39-116]() and `CreateBulk` [internal/repository/ent/invoice_line_item.go:119-189](). The `CreateBulk` method batches inserts to avoid PostgreSQL's parameter limit [internal/repository/ent/invoice_line_item.go:182]().

**Sources:**
[internal/repository/ent/invoice_line_item.go:39-189]()

---

## Discount and Coupon Application

FlexPrice supports a hierarchical discount model where coupons can be applied at either the **Invoice Level** or the **Line Item Level**. This is managed by the `CouponApplicationService` [internal/ee/service/coupon_application.go:43-53]() and orchestrated during draft updates via specialized service routines [internal/ee/service/invoice_recalculate_discount.go:17-35]().

### Draft Recalculation Flow
When an open draft invoice requires discount or tax updates, `recalculateDiscountOnInvoice` validates that the invoice is in a `DRAFT` state, wipes existing coupon applications, and reapplies active discounts [internal/ee/service/invoice_recalculate_discount.go:17-35]().
*   **Wiping Existing Discounts**: `wipeCouponApplications` deletes existing `CouponApplication` repository records and resets line-level and invoice-level discount fields to zero [internal/ee/service/invoice_recalculate_discount.go:94-119]().
*   **Re-deriving Totals**: `applyCurrentDiscountToDraft` resolves active coupons for the subscription period, applies them via `CouponApplicationService`, recalibrates taxes, and updates the invoice `Subtotal`, `TotalDiscount`, `Total`, and `AmountDue` [internal/ee/service/invoice_recalculate_discount.go:37-92]().

### Line-Level vs. Invoice-Level
1.  **Line Item Coupons**: Applied directly to a specific `InvoiceLineItem` identified by `SubscriptionLineItemID` or `PriceID`. The `resolveInvoiceLineItemToBeDiscounted` function determines the target line item based on these IDs [internal/ee/service/coupon_application.go:116-129]().
2.  **Invoice Level Coupons**: Applied to the total invoice amount and distributed across eligible line items.

**Natural Language to Code Entity Space: Coupons**

```mermaid
graph TD
    subgraph "Natural_Language_Discount_Concepts"
        A["'SUMMER20' code for 20% off total"]
        B["'$10 off the API Usage' item"]
        C["Draft invoice recalculation"]
    end

    subgraph "Code_Entity_Space_internal_ee_service"
        A -->|Processed_by| D["CouponApplicationService.ApplyCouponsToInvoice"]
        B -->|Processed_by| D
        C -->|Executed_by| E["invoiceService.recalculateDiscountOnInvoice"]
        E --> F["invoiceService.wipeCouponApplications"]
        E --> G["invoiceService.applyCurrentDiscountToDraft"]
    end

    subgraph "Domain_Entities"
        G --> H["InvoiceLineItem.LineItemDiscount"]
        G --> I["InvoiceLineItem.InvoiceLevelDiscount"]
    end

    subgraph "Persistence"
        H --> J["coupon_application table"]
        I --> J
    end
```

The `CouponApplicationService` provides methods like `CreateCouponApplication` [internal/ee/service/coupon_application.go:55-102]() and `ApplyCouponsToInvoice` [internal/ee/service/coupon_application.go:32]() (which internally calls `prepareCouponApplications` [internal/ee/service/coupon_application.go:162-180]()) to manage the application of discounts. It also offers `CalculateCouponsForInvoice` [internal/ee/service/coupon_application.go:34-40]() for previewing discounts without persisting changes.

**Sources:**
[internal/ee/service/invoice_recalculate_discount.go:17-119]()
[internal/ee/service/coupon_application.go:32-180]()
[internal/api/dto/coupon.go:179-180]()
[internal/domain/coupon/repository.go:10-24]()
[internal/repository/ent/coupon.go:28-35]()
[internal/testutil/inmemory_invoice_line_item_store.go:109-113]()

---

## Prepaid Credit Application

Prepaid credits from a customer's wallet are applied to reduce the final `amount_due`. In the Enterprise Edition, this is orchestrated alongside usage processing.

### Credit Application to Usage Items
The system specifically targets usage-based line items for credit application after discounts have been applied. The `PrepaidCreditsApplied` field on the `InvoiceLineItem` tracks exactly how much the line item was reduced by wallet balances [internal/repository/ent/invoice_line_item.go:84]().

### Proration and Credits
When subscriptions change mid-cycle, the system calculates if a credit is owed to the customer. If the net proration is negative (a credit), the system tops up the customer's wallet rather than generating a negative invoice.

**Natural Language to Code Entity Space: Credits**

```mermaid
graph LR
    subgraph "Natural_Language_Credit_Concepts"
        A["Customer has $50 prepaid balance"]
        B["Apply credits to usage charges"]
        C["Proration refund to wallet"]
    end

    subgraph "Code_Entity_Space_Services"
        A --> D["CreditAdjustmentService"]
        B --> D
        C --> E["LineItemProrationService"]
    end

    subgraph "Data_Flow"
        D --> F["InvoiceLineItem.PrepaidCreditsApplied"]
        E --> G["WalletService.TopUpWalletForProratedCharge"]
    end
```

**Sources:**
[internal/repository/ent/invoice_line_item.go:84]()
[internal/domain/invoice/builder.go:65-70]()

---

## Order of Operations for Calculations

FlexPrice follows a strict sequence during invoice generation, draft recalculation, and finalization to ensure mathematical consistency:

1.  **Usage Calculation**: Aggregate usage events and calculate costs for usage-based line items.
2.  **Entitlement Deduction**: Subtract units covered by entitlements, updating `AdjustedEntitlementQuantity` [internal/repository/ent/invoice_line_item.go:82]().
3.  **Line-Level Discounts**: Apply coupons targeted at specific prices or subscription line items.
4.  **Invoice-Level Discounts**: Apply global coupons and distribute the discount across remaining line item amounts.
5.  **Prepaid Credit Application**: Apply wallet balances to the net amount of usage-based line items (`PrepaidCreditsApplied`) [internal/repository/ent/invoice_line_item.go:84]().
6.  **Tax Calculation**: Calculate taxes based on the discounted, credit-adjusted subtotal, honoring real `TaxApplied` records [internal/ee/service/invoice_recalculate_discount.go:66-82]().
7.  **Final Total**: Sum all components to reach the `Total`, `AmountDue`, and `AmountRemaining` [internal/ee/service/invoice_recalculate_discount.go:84-86]().

**Sources:**
[internal/repository/ent/invoice_line_item.go:82-84]()
[internal/ee/service/invoice_recalculate_discount.go:66-86]()

---

