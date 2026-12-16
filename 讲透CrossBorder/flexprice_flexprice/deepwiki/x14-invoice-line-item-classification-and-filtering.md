<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Invoice Line Item Classification and Filtering · fetched 2026-11-17 -->

# Invoice Line Item Classification and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/prds/multi-cadence-billing.md](docs/prds/multi-cadence-billing.md)
- [ent/invoicelineitem.go](ent/invoicelineitem.go)
- [ent/invoicelineitem/invoicelineitem.go](ent/invoicelineitem/invoicelineitem.go)
- [ent/invoicelineitem/where.go](ent/invoicelineitem/where.go)
- [ent/invoicelineitem_create.go](ent/invoicelineitem_create.go)
- [ent/invoicelineitem_update.go](ent/invoicelineitem_update.go)
- [ent/schema/invoice_line_item.go](ent/schema/invoice_line_item.go)
- [internal/domain/invoice/line_item.go](internal/domain/invoice/line_item.go)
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
- [internal/ee/service/subscription_addon_test.go](internal/ee/service/subscription_addon_test.go)
- [internal/ee/service/subscription_create_test.go](internal/ee/service/subscription_create_test.go)
- [internal/testutil/inmemory_subscription_store_test.go](internal/testutil/inmemory_subscription_store_test.go)

</details>



This page explains how subscription line items are classified by their billing cadence (`ADVANCE` vs `ARREAR`), how they are filtered for specific invoicing periods, and the logic the system uses to determine which items to bill.

---

## Overview

The billing engine determines which subscription line items are eligible for invoicing by evaluating their configuration against a target billing period. This process involves:
1.  **Classification**: Categorizing line items based on whether they are billed in advance (typically fixed fees) or in arrears (typically usage-based charges).
2.  **Filtering**: Evaluating each line item's effective dates (`StartDate`, `EndDate`) and status against the target invoice period.
3.  **Charge Selection**: Determining which items to include in a `PrepareSubscriptionInvoiceRequest` based on the reference point and cadence.

The system relies on the `SubscriptionLineItem` domain model and the `BillingService` implementation to orchestrate these decisions.

Sources: [internal/ee/service/billing.go:43-84](), [internal/domain/subscription/line_item.go:15-59]()

---

## Line Item Classification

Line items are classified primarily by their `InvoiceCadence`. This classification dictates when the charge is recognized and how the billing period boundaries are calculated. The `BillingService` provides a `ClassifyLineItems` method to categorize items into `ADVANCE` and `ARREAR` buckets.

### Classification Categories

| Category | Cadence | Description |
| :--- | :--- | :--- |
| **Advance** | `ADVANCE` | Items billed at the start of a period (e.g., flat fees). The invoice covers the *upcoming* period. |
| **Arrear** | `ARREAR` | Items billed at the end of a period (e.g., usage). The invoice covers the *preceding* period. |

### Implementation Logic: `ClassifyLineItems`

The `ClassifyLineItems` method in `internal/ee/service/billing.go` processes a subscription's line items and returns a `LineItemClassification` DTO.
*   **Fixed Charges**: Generally classified as `ADVANCE` [internal/ee/service/billing.go:143-152]().
*   **Usage Charges**: Typically classified as `ARREAR` [internal/ee/service/billing.go:48-50]().
*   **State Check**: The `IsActive(t time.Time)` helper on the `SubscriptionLineItem` model ensures the item is published and the timestamp falls within the `[StartDate, EndDate)` range [internal/domain/subscription/line_item.go:72-88]().

**Diagram: Natural Language to Code Entity Mapping: Classification**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1["Advance Billing Cadence"] --> C1["ADVANCE"]
        NL2["Arrear Billing Cadence"] --> C2["ARREAR"]
    end

    subgraph "Code_Entity_Space"
        BS["service.BillingService"] --> CI["ClassifyLineItems"]
        CI --> LIC["subscription.SubscriptionLineItem"]
        LIC --> IC["types.InvoiceCadence"]
        IC --> ICA["types.InvoiceCadenceAdvance"]
        IC --> ICD["types.InvoiceCadenceArrear"]
    end

    C1 --> ICA
    C2 --> ICD
```

Sources: [internal/ee/service/billing.go:59-60](), [internal/domain/subscription/line_item.go:72-98](), [internal/ee/service/billing.go:143-152]()

---

## Period Filtering and Matching

Filtering determines if a specific line item "fits" into the requested invoicing window. This is critical for generating accurate invoices for specific billing cycles.

### FilterLineItemsToBeInvoiced
The `FilterLineItemsToBeInvoiced` method is the primary entry point for determining which items are relevant for a given period. It evaluates effective date ranges and matches cycle alignments.

### Repository Level Filtering
The `SubscriptionLineItemRepository` restricts queries to active items where the `EndDate` is either `nil` or greater than or equal to the current period start. This ensures that historical or future items do not pollute the current billing calculation.

**Diagram: Natural Language to Code Entity Mapping: Period Calculation and Filtering**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        N1["Period Matching and Filtering"] --> N2["Filter Items by Window"]
    end

    subgraph "Code_Entity_Space"
        BS["service.BillingService"] --> F1["FilterLineItemsToBeInvoiced"]
        F1 --> F2["FindMatchingLineItemPeriodForInvoice"]
        F2 --> INP["service.FindMatchingLineItemPeriodInput"]
        F2 --> RES["service.FindMatchingLineItemPeriodResult"]
        RES --> LI["subscription.SubscriptionLineItem"]
    end

    N2 --> F1
```

Sources: [internal/ee/service/billing.go:27-42](), [internal/ee/service/billing.go:62-63](), [internal/ee/service/billing.go:143-164]()

---

## Charge Calculation Integration

The `BillingService` integrates these classifications and filters to calculate final invoice line items.

### Fixed Charge Logic
`CalculateFixedCharges` processes items where `PriceType == types.PRICE_TYPE_FIXED` [internal/ee/service/billing.go:143-152]().
*   It skips items starting after the period end.
*   It distinguishes between one-time charges (no proration) and recurring charges that may require proration.

### Usage Charge Logic
`CalculateUsageCharges` handles items where `PriceType == types.PRICE_TYPE_USAGE` [internal/ee/service/billing.go:48-50]().
*   **Classification**: These are almost exclusively `ARREAR` charges.
*   **Bucketed Processing**: For meters with grouping or tiered pricing, it uses `calculateBucketedMeterCost` to independently price each group or apply tiered slabs [internal/ee/service/billing.go:113-141]().

### Commitment Handling
If a line item has commitments configured (e.g., `CommitmentAmount` or `CommitmentQuantity`), the billing engine evaluates these during the calculation phase [internal/ee/service/billing.go:70-92]() and computes usage-based line items via `CalculateMeterUsageCharges` [internal/ee/service/billing.go:68-69]().

Sources: [internal/ee/service/billing.go:48-70](), [internal/ee/service/billing.go:113-141](), [internal/ee/service/billing.go:143-152]()

---

