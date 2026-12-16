<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 3 Financial Management · fetched 2026-11-17 -->

# Financial Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/src/AccountManager.php](plugins/webkul/accounts/src/AccountManager.php)
- [plugins/webkul/accounts/src/AccountServiceProvider.php](plugins/webkul/accounts/src/AccountServiceProvider.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php)
- [plugins/webkul/accounts/src/Filament/Resources/JournalResource.php](plugins/webkul/accounts/src/Filament/Resources/JournalResource.php)
- [plugins/webkul/accounts/src/Models/Journal.php](plugins/webkul/accounts/src/Models/Journal.php)
- [plugins/webkul/accounts/src/Models/Move.php](plugins/webkul/accounts/src/Models/Move.php)
- [plugins/webkul/accounts/src/Models/MoveLine.php](plugins/webkul/accounts/src/Models/MoveLine.php)
- [plugins/webkul/accounts/src/Models/Payment.php](plugins/webkul/accounts/src/Models/Payment.php)
- [plugins/webkul/accounts/src/Models/PaymentRegister.php](plugins/webkul/accounts/src/Models/PaymentRegister.php)
- [plugins/webkul/accounts/src/Models/Tax.php](plugins/webkul/accounts/src/Models/Tax.php)
- [plugins/webkul/accounts/src/TaxManager.php](plugins/webkul/accounts/src/TaxManager.php)
- [plugins/webkul/support/src/Models/Currency.php](plugins/webkul/support/src/Models/Currency.php)

</details>



The Financial Management subsystem in Aureus ERP provides a comprehensive accounting architecture centered around the unified `Move` model (`Webkul\Account\Models\Move`), which handles customer invoices, vendor bills, credit notes, refunds, and payment entries within a single database table (`accounts_account_moves`) [plugins/webkul/accounts/src/Models/Move.php:38-46](). Orchestrated via `AccountManager` [plugins/webkul/accounts/src/AccountManager.php:17-127]() and supported by domain services like `TaxManager` [plugins/webkul/accounts/src/TaxManager.php:10-192]() and `MoveWorkflow`, the subsystem manages double-entry bookkeeping, taxation, multi-currency conversions, and reporting.

As a parent page, this document outlines the core architecture and high-level relationships. For deep technical implementation details, form schemas, and resource workflows, refer to the respective child pages below.

---

## Unified Document Architecture

All financial documents in the system share the same core `Move` model structure [plugins/webkul/accounts/src/Models/Move.php:38-46](), differentiated by their `move_type` enum attributes and managed through specialized Filament resources.

```mermaid
graph TB
    subgraph "Core Data Entity"
        Move["Move Model<br/>(accounts_account_moves)"]
    end
    
    subgraph "Document Types (move_type)"
        OUT_INVOICE["OUT_INVOICE<br/>Customer Invoice"]
        IN_INVOICE["IN_INVOICE<br/>Vendor Bill"]
        OUT_REFUND["OUT_REFUND<br/>Customer Credit Note"]
        IN_REFUND["IN_REFUND<br/>Vendor Refund"]
        ENTRY["ENTRY<br/>Payment Entry"]
    end
    
    Move --> OUT_INVOICE
    Move --> IN_INVOICE
    Move --> OUT_REFUND
    Move --> IN_REFUND
    Move --> ENTRY
```

**Diagram Title**: Financial Document Model - Unified Move Architecture

Sources: [plugins/webkul/accounts/src/Models/Move.php:38-46](), [plugins/webkul/accounts/src/Models/Move.php:50-56]()

---

## Accounting Subsystem Child Pages

The financial management domain is divided into six specialized child pages covering distinct operational areas:

### 3.1 Invoice Management
Covers the customer invoice lifecycle (`DRAFT` through `POSTED` and `CANCEL`), Filament form schemas, line item management (`MoveLine`), automated tax calculations, and resource actions such as confirmation, cancellation, preview, and printing/sending. For details, see [Invoice Management](#3.1).

Sources: [plugins/webkul/accounts/src/Models/Move.php:38-124](), [plugins/webkul/accounts/src/Models/MoveLine.php:30-88]()

### 3.2 Bill Management
Details vendor bill handling under the `IN_INVOICE` document type, bill-specific table views and resource configurations, vendor cluster integrations, and associated validation workflows. For details, see [Bill Management](#3.2).

Sources: [plugins/webkul/accounts/src/Models/Move.php:53-53]()

### 3.3 Credit Notes and Refunds
Explains the `MoveReversal` system, `OUT_REFUND` and `IN_REFUND` document types, `MoveWorkflow` reversal orchestration services, and the complete refund processing lifecycle. For details, see [Credit Notes and Refunds](#3.3).

Sources: [plugins/webkul/accounts/src/Models/Move.php:52-54](), [plugins/webkul/accounts/src/AccountManager.php:53-56]()

### 3.4 Payment Processing
Describes `PayAction`, `PaymentRegister` and `PaymentRegistrar` models, payment methods, terms, partial/full settlements, ledger reconciliation, and `payment_state` transitions (`NOT_PAID`, `PARTIAL`, `PAID`, `IN_PAYMENT`). For details, see [Payment Processing](#3.4).

Sources: [plugins/webkul/accounts/src/Models/Payment.php:30-78](), [plugins/webkul/accounts/src/Models/PaymentRegister.php:22-58](), [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php:31-150]()

### 3.5 Chart of Accounts, Journals and Taxes
Documents the `Account` and `Journal` models, journal entries and items, multi-currency support (`Currency`), tax configuration, fiscal positions, and tax computation via `TaxManager`. For details, see [Chart of Accounts, Journals and Taxes](#3.5).

Sources: [plugins/webkul/accounts/src/Models/Journal.php:27-68](), [plugins/webkul/accounts/src/TaxManager.php:10-122](), [plugins/webkul/support/src/Models/Currency.php:13-35]()

### 3.6 Accounting Reporting and Dashboards
Covers the accounting reporting cluster (General Ledger, Partner Ledger, Aged Receivable/Payable, Trial Balance, Profit & Loss, Balance Sheet) and dashboard widgets tracking financial performance and revenue metrics. For details, see [Accounting Reporting and Dashboards](#3.6).

Sources: [plugins/webkul/accounts/src/AccountServiceProvider.php:47-122]()

---

