<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Credit Notes and Refunds · fetched 2026-11-17 -->

# Credit Notes and Refunds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/2026-08-28-refund-architecture-erd.md](docs/design/2026-08-28-refund-architecture-erd.md)
- [ent/schema/creditnote.go](ent/schema/creditnote.go)
- [internal/api/v1/creditnote.go](internal/api/v1/creditnote.go)
- [internal/domain/refund/model.go](internal/domain/refund/model.go)
- [internal/domain/refund/repository.go](internal/domain/refund/repository.go)
- [internal/ee/service/creditnote.go](internal/ee/service/creditnote.go)
- [internal/ee/service/creditnote_test.go](internal/ee/service/creditnote_test.go)
- [internal/ee/service/refund.go](internal/ee/service/refund.go)
- [internal/ee/service/refund_test.go](internal/ee/service/refund_test.go)
- [internal/integration/azuremarketplace/client.go](internal/integration/azuremarketplace/client.go)
- [internal/integration/gcpmarketplace/client.go](internal/integration/gcpmarketplace/client.go)
- [internal/repository/ent/creditnote.go](internal/repository/ent/creditnote.go)
- [internal/repository/ent/refund.go](internal/repository/ent/refund.go)
- [internal/storage/detector.go](internal/storage/detector.go)
- [internal/storage/detector_test.go](internal/storage/detector_test.go)
- [internal/storage/keys.go](internal/storage/keys.go)
- [internal/storage/keys_test.go](internal/storage/keys_test.go)
- [internal/storage/storage.go](internal/storage/storage.go)
- [internal/storage/storage_test.go](internal/storage/storage_test.go)
- [internal/storage/storagetypes/types.go](internal/storage/storagetypes/types.go)
- [internal/storage/url.go](internal/storage/url.go)
- [internal/storage/url_test.go](internal/storage/url_test.go)
- [internal/testutil/inmemory_refund_store.go](internal/testutil/inmemory_refund_store.go)
- [internal/testutil/inmemory_refund_store_test.go](internal/testutil/inmemory_refund_store_test.go)
- [internal/types/oauth.go](internal/types/oauth.go)
- [internal/types/refund.go](internal/types/refund.go)

</details>



This page explains the credit note system in FlexPrice, which is used for issuing refunds for paid invoices and adjustments for unpaid invoices, along with the underlying asynchronous refund ledger architecture.

---

## 1. Overview and Core Concepts

A **credit note** is a financial document issued against a finalized invoice. It serves two primary functions depending on the payment status of the target invoice:
- **ADJUSTMENT**: Issued for invoices that are unpaid or partially paid (status `PENDING`, `FAILED`, or `PARTIAL`). It reduces the `amount_remaining` on the invoice [internal/ee/service/creditnote.go:96-97]().
- **REFUND**: Issued for invoices that are fully paid (status `SUCCEEDED`). This returns funds to the customer, triggering the refund ledger and payment gateway or wallet operations [internal/ee/service/creditnote.go:96-97]().

The refund architecture separates concerns:
- **Credit Note**: The accounting document capturing what the customer is owed (immediate, transactional) [docs/design/2026-08-28-refund-architecture-erd.md:20-24]().
- **Refund Row (`refunds` table)**: The money-movement ledger tracking asynchronous execution per funding source/attempt (`PENDING`, `PROCESSING`, `SUCCEEDED`, `FAILED`, `CANCELLED`) [docs/design/2026-08-28-refund-architecture-erd.md:20-24](), [internal/types/refund.go:8-17]().

Sources: [internal/ee/service/creditnote.go:96-97](), [docs/design/2026-08-28-refund-architecture-erd.md:20-24](), [internal/types/refund.go:8-17]()

---

## 2. Natural Language to Code Entity Space

This mapping bridges natural language domain concepts to their exact code representations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Credit Note Document"]
        B["Refund Ledger Entry"]
        C["Credit Note Status"]
        D["Refund Target/Destination"]
    end

    subgraph "Code Entity Space"
        E["creditnote.CreditNote<br/>internal/domain/creditnote/model.go"]
        F["refund.Refund<br/>internal/domain/refund/model.go"]
        G["types.CreditNoteStatus<br/>internal/types/credit_note.go"]
        H["types.RefundTarget & types.RefundDestination<br/>internal/types/refund.go"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```

| System Concept | Code Entity / Type | File Reference |
| :--- | :--- | :--- |
| **Credit Note Record** | `creditnote.CreditNote` | [internal/domain/creditnote/model.go:1-20]() |
| **Refund Ledger Record** | `refund.Refund` | [internal/domain/refund/model.go:1-30]() |
| **Status Types** | `types.CreditNoteStatus` | [internal/types/credit_note.go:1-10]() |
| **Refund Status** | `types.RefundStatus` | [internal/types/refund.go:8-17]() |
| **Credit Reasons** | `types.CreditNoteReason` | [internal/types/credit_note.go:15-25]() |
| **Request DTO** | `dto.CreateCreditNoteRequest` | [internal/api/dto/credit_note.go:1-50]() |
| **Repositories** | `creditnoteRepository`, `refundRepository` | [internal/repository/ent/creditnote.go:26-31](), [internal/repository/ent/refund.go:18-22]() |

Sources: [internal/domain/creditnote/model.go:1-20](), [internal/domain/refund/model.go:1-30](), [internal/types/credit_note.go:1-25](), [internal/types/refund.go:8-125](), [internal/repository/ent/creditnote.go:26-31](), [internal/repository/ent/refund.go:18-22]()

---

## 3. Credit Note Creation and Finalization Workflow

The `creditNoteService.CreateCreditNote` method handles the lifecycle of a new credit note with strict safety guards [internal/ee/service/creditnote.go:56-60]().

1.  **Invoice Locking**: The service calls `s.InvoiceRepo.GetForUpdate(tx, req.InvoiceID)` at the start of the transaction. This prevents race conditions where concurrent requests could over-refund an invoice by reading stale `RefundedAmount` values (VAPT SFX-2026-0203-F02-EXT) [internal/ee/service/creditnote.go:71-82]().
2.  **Validation**: `ValidateCreditNoteCreation` checks if the total creditable amount (`AmountPaid` - `RefundedAmount`) is sufficient [internal/ee/service/creditnote.go:84-86]().
3.  **Idempotency**: A stable idempotency key is generated using `generateCreditNoteIdempotencyKey`, hashing the invoice ID, reason, type, and line items (excluding the randomly generated `credit_note_number`) [internal/ee/service/creditnote.go:103-105](), [internal/ee/service/creditnote.go:183-196]().
4.  **Draft Persistence**: The credit note is created in `CreditNoteStatusDraft` with line items atomically via `CreditNoteRepo.CreateWithLineItems` [internal/ee/service/creditnote.go:126-134]().
5.  **Auto-Processing**: If `ProcessCreditNote` is true, `FinalizeCreditNote` is invoked immediately [internal/ee/service/creditnote.go:166-170]().

### Data Flow: Credit Note Creation and Finalization

```mermaid
sequenceDiagram
    participant API as "API Handler"
    participant SVC as "creditNoteService<br/>internal/ee/service/creditnote.go"
    participant REF as "refundService<br/>internal/ee/service/refund.go"
    participant DB as "PostgreSQL (Ent)"

    API->>SVC: CreateCreditNote(req)
    SVC->>DB: WithTx()
    SVC->>DB: InvoiceRepo.GetForUpdate(invoiceID)
    Note over SVC, DB: Prevents VAPT SFX-2026-0203-F02-EXT
    SVC->>SVC: ValidateCreditNoteCreation()
    SVC->>DB: CreditNoteRepo.GetByIdempotencyKey()
    alt New Credit Note
        SVC->>DB: CreditNoteRepo.CreateWithLineItems(cn)
        SVC->>SVC: publishSystemEvent(WebhookEventCreditNoteCreated)
    else Idempotent Hit
        SVC-->>API: Return Existing Credit Note
    end
    opt ProcessCreditNote == true
        SVC->>SVC: FinalizeCreditNote(id, refundTarget)
        SVC->>REF: PrepareRefundsForCreditNote(cn, inv, target)
        REF->>DB: RefundRepo.CreateBulk(rows)
    end
    SVC-->>API: CreditNoteResponse
```

Sources: [internal/ee/service/creditnote.go:56-181](), [internal/ee/service/refund.go:58-82]()

---

## 4. Refund Architecture and Allocation Engine

When a refund credit note is finalized, `RefundService.PrepareRefundsForCreditNote` plans how funds are returned across past succeeded payments [internal/ee/service/refund.go:58-82]().

### Allocation Across Payments
`allocateAcrossPayments` splits the refund total over the invoice's succeeded payments. It respects each payment's capacity by querying settled and in-flight refund amounts [internal/ee/service/refund.go:127-196]():
- `SumSettledByPaymentIDs`: Queries settled refund amounts already successfully processed for given payment IDs [internal/domain/refund/repository.go:35-35]().
- `SumInFlightByPaymentIDs`: Sums requested refund amounts that have claimed money but not yet settled, preventing duplicate allocation [internal/domain/refund/repository.go:37-40]().
- **Wallet Fallback**: Any remaining amount that no payment can cover falls back to a single wallet refund row [internal/ee/service/refund.go:191-193]().

### Refund Architecture Component Flow

```mermaid
graph TD
    subgraph "Service Layer"
        CN["FinalizeCreditNote<br/>internal/ee/service/creditnote.go"] --> RS["RefundService<br/>internal/ee/service/refund.go"]
        RS --> AAP["allocateAcrossPayments()"]
    end

    subgraph "Query and Ledger Repositories"
        AAP --> SBP["SumSettledByPaymentIDs<br/>internal/domain/refund/repository.go"]
        AAP --> SIF["SumInFlightByPaymentIDs<br/>internal/domain/refund/repository.go"]
        AAP --> CB["CreateBulk (Refunds)<br/>internal/domain/refund/repository.go"]
    end

    subgraph "Storage"
        DB[(PostgreSQL)]
        SBP --> DB
        SIF --> DB
        CB --> DB
    end
```

Sources: [internal/ee/service/refund.go:58-196](), [internal/domain/refund/repository.go:35-40]()

---

## 5. Refund Status Lifecycle and Gateway Dispatch

Refund rows follow a strict lifecycle managed by `types.RefundStatus` [internal/types/refund.go:8-17]().

- **States**: `PENDING`, `PROCESSING`, `SUCCEEDED`, `FAILED`, `CANCELLED` [internal/types/refund.go:12-16]().
- **Terminal Validation**: `ValidateTransitionTo` ensures that once a refund reaches a terminal state (`SUCCEEDED`, `FAILED`, `CANCELLED`), redelivered webhooks cannot re-settle or mutate it [internal/types/refund.go:23-26](), [internal/types/refund.go:52-75]().

Sources: [internal/types/refund.go:8-75]()

---

## 6. Repository and Persistence Layer

- **CreditNote Repository**: Implements transactional creation with line items using `creditnoteRepository.CreateWithLineItems` and handles unique constraint violations (e.g., `Idx_tenant_environment_credit_note_number_unique`) [internal/repository/ent/creditnote.go:126-194](). The `creditnoteRepository` also supports fetching by idempotency key to ensure idempotent creation [internal/repository/ent/creditnote.go:97-105]().
- **Refund Repository**: Implements robust ledger tracking, row-locking via `GetForUpdate`, and payment-based summation methods [internal/repository/ent/refund.go:1-230](), [internal/domain/refund/repository.go:10-40](). The `refundRepository` provides methods like `GetByIdempotencyKey` and `GetByGatewayRefundID` for lookup and reconciliation [internal/domain/refund/repository.go:27-30](), [internal/domain/refund/repository.go:30-30]().

Sources: [internal/repository/ent/creditnote.go:126-194](), [internal/repository/ent/creditnote.go:97-105](), [internal/repository/ent/refund.go:1-230](), [internal/domain/refund/repository.go:10-40](), [internal/domain/refund/repository.go:27-30]()

---

## 7. Testing Patterns

The credit note and refund systems are verified via `CreditNoteServiceSuite` and `InMemoryRefundStore` tests [internal/ee/service/creditnote_test.go:24-44](), [internal/testutil/inmemory_refund_store.go:17-27]().

- **Test Fixtures**: Sets up test customers, plans, wallets, and invoices in various states (`finalized`, `succeeded`, `partialRefunded`) to test boundary conditions [internal/ee/service/creditnote_test.go:102-125]().
- **Ledger Assertions**: `TestInMemoryRefundStore_SumSettled_IgnoresUnsettledRows` validates that unsettled or in-flight refund rows do not erroneously contribute settled cash limits [internal/testutil/inmemory_refund_store_test.go:34-62]().
- **Gateway Refund ID Lookup**: `TestInMemoryRefundStore_GetByGatewayRefundID` verifies the ability to retrieve refunds using gateway-specific identifiers [internal/testutil/inmemory_refund_store_test.go:83-99]().

Sources: [internal/ee/service/creditnote_test.go:24-125](), [internal/testutil/inmemory_refund_store_test.go:34-62](), [internal/testutil/inmemory_refund_store_test.go:83-99]()

---

