<!-- source: DeepWiki mcp.deepwiki.com · repo akaunting/akaunting · page 2 Document Management System · fetched 2026-11-12 -->

# Document Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/View/Components/Documents/Form.php](app/Abstracts/View/Components/Documents/Form.php)
- [app/Abstracts/View/Components/Documents/Show.php](app/Abstracts/View/Components/Documents/Show.php)
- [app/Abstracts/View/Components/Documents/Template.php](app/Abstracts/View/Components/Documents/Template.php)
- [app/Abstracts/View/Components/Transactions/Show.php](app/Abstracts/View/Components/Transactions/Show.php)
- [app/Abstracts/View/Components/Transactions/Template.php](app/Abstracts/View/Components/Transactions/Template.php)
- [app/Jobs/Common/DuplicateContact.php](app/Jobs/Common/DuplicateContact.php)
- [app/Models/Banking/Transaction.php](app/Models/Banking/Transaction.php)
- [app/Models/Common/Contact.php](app/Models/Common/Contact.php)
- [app/Models/Document/Document.php](app/Models/Document/Document.php)
- [app/Traits/Documents.php](app/Traits/Documents.php)
- [app/Traits/Transactions.php](app/Traits/Transactions.php)
- [app/Traits/ViewComponents.php](app/Traits/ViewComponents.php)
- [resources/views/banking/recurring_transactions/show.blade.php](resources/views/banking/recurring_transactions/show.blade.php)
- [resources/views/components/documents/show/more-buttons.blade.php](resources/views/components/documents/show/more-buttons.blade.php)
- [resources/views/components/transactions/show/buttons.blade.php](resources/views/components/transactions/show/buttons.blade.php)
- [resources/views/components/transactions/show/more-buttons.blade.php](resources/views/components/transactions/show/more-buttons.blade.php)
- [resources/views/purchases/recurring_bills/show.blade.php](resources/views/purchases/recurring_bills/show.blade.php)
- [resources/views/sales/recurring_invoices/show.blade.php](resources/views/sales/recurring_invoices/show.blade.php)

</details>



## Purpose and Scope

The Document Management System is the core financial document engine in Akaunting, responsible for processing sales invoices and purchase bills. It implements a robust **dual-calculation architecture**—performing real-time computations client-side for user experience, while re-calculating and enforcing integrity server-side. The subsystem coordinates multi-currency conversions, complex multi-tier taxes, recurring schedules, and automatic state transitions tied to financial transactions.

As a parent page, this document provides a high-level architectural overview. For deep technical specifics, refer to the child pages:
- [Document Data Models](#2.1) — Detailed explanation of `Document`, `DocumentItem`, `DocumentTotal`, `DocumentItemTax`, and `DocumentHistory` models.
- [Document Creation and Editing](#2.2) — Document creation forms, `documents.js` Vue application, validation, and the `CreateDocumentItemsAndTotals` job pipeline.
- [Document Display and Print Templates](#2.3) — Template rendering engines, Blade component structures, and print styling.
- [Document Lifecycle and Status Management](#2.4) — State machine transitions, payment-driven status updates, and recurring workflows.
- [Customer Portal and Payments](#2.5) — Customer portal access, signed URLs, and gateway payment integrations via Omnipay.

Sources: [app/Models/Document/Document.php:22-24](), [app/Traits/Documents.php:69-107]()

## Document Types and Core Architecture

```mermaid
graph TB
    subgraph "Document Model Space"
        DocModel["App\Models\Document\Document"]
        DocScope["App\Scopes\Document"]
        DocTrait["App\Traits\Documents"]
    end

    subgraph "Document Types"
        Inv["Document::INVOICE_TYPE ('invoice')"]
        Bill["Document::BILL_TYPE ('bill')"]
        InvRec["Document::INVOICE_RECURRING_TYPE ('invoice-recurring')"]
        BillRec["Document::BILL_RECURRING_TYPE ('bill-recurring')"]
    end

    subgraph "Related Core Models"
        ContactModel["App\Models\Common\Contact"]
        CurrencyModel["App\Models\Setting\Currency"]
        TxnModel["App\Models\Banking\Transaction"]
    end

    Inv --> DocModel
    Bill --> DocModel
    InvRec --> DocModel
    BillRec --> DocModel
    
    DocModel --> DocScope
    DocModel --> DocTrait
    DocModel --> ContactModel
    DocModel --> CurrencyModel
    DocModel --> TxnModel
```

The base `Document` model handles both invoices and bills via its `type` attribute, distinguishing between standard documents and recurring templates [app/Models/Document/Document.php:26-30](). Global scopes automatically isolate standard documents from recurring templates [app/Models/Document/Document.php:108-111]().

Sources: [app/Models/Document/Document.php:26-30](), [app/Models/Document/Document.php:108-111]()

## Dual-Calculation Architecture

```mermaid
graph LR
    subgraph "Client-Side UX"
        VueApp["resources/assets/js/views/common/documents.js"]
        CalcUX["onCalculateTotal() / calculateItemTax()"]
    end

    subgraph "Server-Side Integrity"
        Controller["InvoicesController / BillsController"]
        JobPipeline["App\Jobs\Document\CreateDocumentItemsAndTotals"]
        ItemJob["App\Jobs\Document\CreateDocumentItem"]
    end

    VueApp --> CalcUX
    CalcUX -->|"Real-time DOM updates"| Controller
    Controller --> JobPipeline
    JobPipeline --> ItemJob
```

To balance responsive UI interactivity with strict accounting precision, the system implements two calculation layers:
1. **Client-Side Calculation**: Managed by the Vue application (`resources/assets/js/views/common/documents.js`), providing instantaneous subtotal, discount, tax, and grand total updates as line items change.
2. **Server-Side Calculation**: Executed during form submissions via job pipelines (`App\Jobs\Document\CreateDocumentItemsAndTotals`) to ensure database integrity, proper currency precision rounding, and storage of authoritative totals.

For implementation details, see [Document Creation and Editing](#2.2).

Sources: [app/Abstracts/View/Components/Documents/Form.php:17-20](), [resources/views/components/documents/form/totals.blade.php:1-247]()

## Document and Transaction Relationships

```mermaid
graph TB
    subgraph "Document Entity"
        Document["App\Models\Document\Document"]
        GetPaid["getPaidAttribute()"]
        GetDue["getAmountDueAttribute()"]
    end

    subgraph "Banking Domain"
        Transaction["App\Models\Banking\Transaction"]
        TxnLink["document_id FK"]
    end

    Transaction -->|"Belongs to Document"| TxnLink
    TxnLink --> Document
    Document --> GetPaid
    GetPaid --> GetDue
```

Documents link directly to payment transactions via the `document_id` column on the `transactions` table [app/Models/Banking/Transaction.php:47](). The `Document` model calculates total payments received dynamically through `getPaidAttribute()`, which converts multi-currency transactions into the document's native currency [app/Models/Document/Document.php:373-407]().

Sources: [app/Models/Document/Document.php:373-407](), [app/Models/Banking/Transaction.php:47]()

## Child Pages Reference

For comprehensive technical documentation on specific components of the Document Management System, consult the following child pages:

1. **[Document Data Models](#2.1)** — Covers database schemas, Eloquent relationships, accessors, scopes, and the `Cloneable` / `Recurring` patterns for `Document`, `DocumentItem`, `DocumentTotal`, `DocumentItemTax`, and `DocumentHistory`.
2. **[Document Creation and Editing](#2.2)** — Details form requests, `documents.js` real-time computation logic, tax ordering rules, and the `CreateDocumentItemsAndTotals` job execution pipeline.
3. **[Document Display and Print Templates](#2.3)** — Explains Blade component structures (`Template.php`, `Form.php`, `Show.php`), CSS styling, and stack extension points.
4. **[Document Lifecycle and Status Management](#2.4)** — Outlines status state machines (`draft` → `sent`/`received` → `partial` → `paid` → `cancelled`), recurring background jobs, and reconciliation checks.
5. **[Customer Portal and Payments](#2.5)** — Explores the client-facing portal, signed URL validation, payment gateway abstraction layers, and Omnipay integration.

Sources: [app/Abstracts/View/Components/Documents/Template.php:18-21](), [app/Abstracts/View/Components/Documents/Show.php:18-21]()

---

