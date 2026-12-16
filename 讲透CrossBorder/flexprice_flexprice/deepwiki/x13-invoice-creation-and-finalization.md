<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Invoice Creation and Finalization · fetched 2026-11-17 -->

# Invoice Creation and Finalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ent/invoice.go](ent/invoice.go)
- [ent/invoice/invoice.go](ent/invoice/invoice.go)
- [ent/invoice/where.go](ent/invoice/where.go)
- [ent/invoice_create.go](ent/invoice_create.go)
- [ent/invoice_update.go](ent/invoice_update.go)
- [ent/schema/invoice.go](ent/schema/invoice.go)
- [internal/api/dto/invoice.go](internal/api/dto/invoice.go)
- [internal/api/dto/invoice_modification.go](internal/api/dto/invoice_modification.go)
- [internal/api/v1/invoice.go](internal/api/v1/invoice.go)
- [internal/api/v1/invoice_modification.go](internal/api/v1/invoice_modification.go)
- [internal/domain/invoice/model.go](internal/domain/invoice/model.go)
- [internal/domain/invoice/repository.go](internal/domain/invoice/repository.go)
- [internal/ee/service/credit_adjustment.go](internal/ee/service/credit_adjustment.go)
- [internal/ee/service/credit_adjustment_test.go](internal/ee/service/credit_adjustment_test.go)
- [internal/ee/service/credit_expiry_invoice_race_test.go](internal/ee/service/credit_expiry_invoice_race_test.go)
- [internal/ee/service/invoice.go](internal/ee/service/invoice.go)
- [internal/ee/service/invoice_apply_taxes_draft_test.go](internal/ee/service/invoice_apply_taxes_draft_test.go)
- [internal/ee/service/invoice_checkout.go](internal/ee/service/invoice_checkout.go)
- [internal/ee/service/invoice_checkout_test.go](internal/ee/service/invoice_checkout_test.go)
- [internal/ee/service/invoice_line_item_edit.go](internal/ee/service/invoice_line_item_edit.go)
- [internal/ee/service/invoice_modification_test.go](internal/ee/service/invoice_modification_test.go)
- [internal/ee/service/invoice_test.go](internal/ee/service/invoice_test.go)
- [internal/repository/ent/invoice.go](internal/repository/ent/invoice.go)
- [internal/testutil/inmemory_invoice_store.go](internal/testutil/inmemory_invoice_store.go)
- [internal/types/invoice.go](internal/types/invoice.go)

</details>



## Purpose and Scope

This page documents the invoice creation and finalization flows in FlexPrice, detailing the technical implementation of how invoices transition from draft to finalized states. It covers the distinction between subscription-generated invoices and manual one-off invoices, the idempotency logic used to prevent double-billing, and the core service methods that orchestrate these operations. It also details the invoice reprocessing spec with idempotency locks, audit trails for manual edits, and line item modifications.

For information about payment collection, see **2.3.3 Invoice Payment Collection and Status Updates**. For details on how line items and taxes are calculated, see **2.3.2 Invoice Line Items, Discounts, and Credits**.

Sources: [internal/ee/service/invoice.go:36-96](), [internal/api/dto/invoice.go:74-169]()

---

## Invoice Creation Overview

FlexPrice utilizes a multi-stage approach to invoice management, primarily handled by the `InvoiceService` interface defined in [internal/ee/service/invoice.go:36-96](). Invoices typically start in a `DRAFT` state [internal/api/dto/invoice.go:122](), allowing for computation and adjustment before being locked for payment via finalization.

### Core Creation Methods

| Method | Source | Purpose |
| :--- | :--- | :--- |
| `CreateOneOffInvoice` | [internal/ee/service/invoice.go:110-156]() | Entry point for manual invoices; handles coupon validation and tax preparation before persistence. |
| `CreateEmptyDraftInvoice` | [internal/ee/service/invoice.go:42]() | Creates a placeholder invoice without calculated line items for later computation. |
| `CreateWithLineItems` | [internal/repository/ent/invoice.go:145-204]() | Persists an invoice and its line items in a single database transaction. |

Sources: [internal/ee/service/invoice.go:36-96](), [internal/repository/ent/invoice.go:145-204]()

---

## Natural Language to Code Mapping

The following diagrams map high-level billing operations to the specific Go functions and types within the codebase.

### Billing Operation Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Manual Billing Request"]
        B["Subscription Cycle Trigger"]
        C["Locking the Invoice"]
        D["Recalculate Totals"]
        E["Edit Line Item"]
    end

    subgraph "CodeEntitySpace"
        A1["service.invoiceService.CreateOneOffInvoice"]
        B1["service.invoiceService.CreateDraftInvoiceForSubscription"]
        C1["service.invoiceService.FinalizeInvoice"]
        D1["service.invoiceService.ComputeInvoice"]
        F1["service.invoiceService.UpdateLineItem"]
        
        A2["dto.CreateInvoiceRequest"]
        C2["types.InvoiceStatusFinalized"]
        D2["dto.InvoiceComputeRequest"]
        F2["dto.UpdateLineItemRequest"]
    end

    A --> A1
    A1 -.-> A2
    B --> B1
    C --> C1
    C1 -.-> C2
    D --> D1
    D1 -.-> D2
    E --> F1
    F1 -.-> F2
```
Sources: [internal/ee/service/invoice.go:41-50](), [internal/api/dto/invoice.go:61-107](), [internal/ee/service/invoice_line_item_edit.go:35-130]()

### Invoice Status State Machine
```mermaid
stateDiagram-v2
    [*] --> DRAFT : "CreateEmptyDraftInvoice"
    DRAFT --> DRAFT : "ComputeInvoice"
    DRAFT --> FINALIZED : "FinalizeInvoice"
    DRAFT --> SKIPPED : "ZeroOutAmounts"
    FINALIZED --> VOIDED : "VoidInvoice"
    VOIDED --> DRAFT : "RecalculatedInvoiceID"
    SKIPPED --> [*]
    VOIDED --> [*]

    note right of DRAFT
        "types.InvoiceStatusDraft"
    end note
    note right of FINALIZED
        "types.InvoiceStatusFinalized"
    end note
    note right of SKIPPED
        "types.InvoiceStatusSkipped"
    end note
```
Sources: [internal/types/invoice.go:164-188](), [internal/ee/service/invoice.go:44-49]()

---

## Technical Implementation of Creation

The creation process is designed to be atomic and idempotent, ensuring that invoices are correctly recorded even in the event of network retries.

### The Creation Pipeline
When `CreateOneOffInvoice` [internal/ee/service/invoice.go:110]() is called:
1.  **Coupon Validation**: The coupon validation checks all provided coupons [internal/ee/service/invoice.go:117-126]().
2.  **Tax Preparation**: The service resolves tax rates from overrides or IDs provided in `dto.CreateInvoiceRequest` [internal/api/dto/invoice.go:139-152]().
3.  **Persistence**: The repository executes `CreateWithLineItems` [internal/repository/ent/invoice.go:145](), which uses the Ent ORM to save the `Invoice` and associated line item entities [internal/repository/ent/invoice.go:163-204]().

### Idempotency Locks and Reprocessing Spec
FlexPrice prevents duplicate invoices using an `IdempotencyKey` [internal/api/dto/invoice.go:85-86](). The database schema enforces uniqueness via `Idx_tenant_environment_idempotency_key_unique` [ent/schema/invoice.go:16](). During repository operations, if a constraint error is encountered, the system returns `ierr.ErrAlreadyExists` [internal/repository/ent/invoice.go:119-127]().

For invoice reprocessing and updates, the system employs row-level locks (`GetForUpdate`) to coordinate concurrent computations [internal/ee/service/invoice_line_item_edit.go:44](). If an invoice has been manually modified (`IsManuallyEdited = true`), automated recomputations respect the manual edits [internal/ee/service/invoice_line_item_edit.go:120]().

```mermaid
sequenceDiagram
    participant API as "v1.InvoiceHandler"
    participant SVC as "service.invoiceService"
    participant REPO as "ent.invoiceRepository"
    participant DB as "PostgreSQL"

    API->>SVC: CreateOneOffInvoice(ctx, req)
    SVC->>REPO: CreateWithLineItems(ctx, inv)
    
    rect "DB Transaction"
        REPO->>DB: WithTx(ctx, fn)
        REPO->>DB: "Invoice.Create()"
        REPO->>DB: "InvoiceLineItem.CreateBulk()"
    end
    
    REPO-->>SVC: Success
    SVC-->>API: dto.InvoiceResponse
```
Sources: [internal/repository/ent/invoice.go:145-204](), [internal/ee/service/invoice.go:110-156](), [internal/api/v1/invoice.go:49-65](), [ent/schema/invoice.go:16](), [internal/ee/service/invoice_line_item_edit.go:44-120]()

---

## Finalization and Reprocessing

Finalization is the process of transitioning an invoice from `DRAFT` to `FINALIZED`. This step locks the invoice for payment and assigns a permanent invoice number.

### Finalization Logic
The `FinalizeInvoice` service method [internal/ee/service/invoice.go:44]() triggers the state transition. Once finalized:
1.  **Status Update**: `InvoiceStatus` transitions to `FINALIZED` via repository updates.
2.  **Locking**: The invoice is sealed; no further line items can be added.
3.  **Vendor Sync**: The system triggers synchronization to external vendors (Stripe, QuickBooks, Razorpay, etc.) [internal/ee/service/invoice.go:70-76]().

### Computation and In-place Reprocessing
Draft invoices can be recomputed to reflect updated usage or pricing via `ComputeInvoice` [internal/ee/service/invoice.go:49]().

**Reprocessing Specification:**
- **Idempotency Locks**: The system acquires row-level locks via `GetForUpdate` to prevent race conditions during recomputation [internal/ee/service/invoice_line_item_edit.go:44]().
- **Audit Trails**: The `Version` field tracks revisions [internal/domain/invoice/model.go:116-117](), and `LastComputedAt` records the timestamp of computation [internal/domain/invoice/model.go:92-93]().
- **Manual Edits**: If `IsManuallyEdited` is set to `true`, automated recomputations avoid overwriting manual changes [internal/ee/service/invoice_line_item_edit.go:120]().

### Manual Line Item Management
FlexPrice allows granular control over draft invoice line items through specialized methods:
- `UpdateLineItem`: Archives the old line item and creates a new version linked via `ParentLineItemID` [internal/ee/service/invoice_line_item_edit.go:35-130]().
- `AddBulkLineItem`: Appends new items to the draft and recalculates totals [internal/ee/service/invoice_line_item_edit.go:132-200]().

Sources: [internal/ee/service/invoice.go:44-61](), [internal/ee/service/invoice_line_item_edit.go:35-200](), [internal/domain/invoice/model.go:92-117]()

---

## Subscription vs. One-Off Invoices

FlexPrice distinguishes between automated recurring billing and manual ad-hoc billing.

| Feature | Subscription Invoice | One-Off Invoice |
| :--- | :--- | :--- |
| **Trigger Method** | `CreateSubscriptionInvoice` [internal/ee/service/invoice.go:47]() | `CreateOneOffInvoice` [internal/ee/service/invoice.go:41]() |
| **Billing Reason** | `subscription_cycle` [internal/api/dto/invoice.go:118-119]() | `manual` or custom reason |
| **Idempotency** | Managed via subscription period checks | Enforced via `IdempotencyKey` [internal/api/dto/invoice.go:85-86]() |

Sources: [internal/ee/service/invoice.go:41-47](), [internal/api/dto/invoice.go:74-120]()

---

## Key Entities and Functions

| Symbol | File Path | Role |
| :--- | :--- | :--- |
| `Invoice` | `internal/domain/invoice/model.go` | Core domain model representing the invoice entity. |
| `InvoiceService` | `internal/ee/service/invoice.go` | Orchestrates invoice lifecycle, finalization, and external syncs. |
| `invoiceRepository` | `internal/repository/ent/invoice.go` | Implementation of persistence logic using Ent ORM. |
| `CreateInvoiceRequest` | `internal/api/dto/invoice.go` | DTO for creating new invoices via API. |
| `recalculateTotalsFromLineItems` | `internal/ee/service/invoice_line_item_edit.go` | Internal helper to re-derive subtotal, tax, and amount due after edits. |

Sources: [internal/domain/invoice/model.go:14-142](), [internal/ee/service/invoice.go:36-96](), [internal/repository/ent/invoice.go:25-37](), [internal/api/dto/invoice.go:74-106](), [internal/ee/service/invoice_line_item_edit.go:16-33]()

---

