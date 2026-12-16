<!-- source: DeepWiki mcp.deepwiki.com · repo invoiceninja/invoiceninja · page 4 Business Features · fetched 2026-11-17 -->

# Business Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/CreditController.php](app/Http/Controllers/CreditController.php)
- [app/Http/Controllers/InvoiceController.php](app/Http/Controllers/InvoiceController.php)
- [app/Http/Controllers/PaymentController.php](app/Http/Controllers/PaymentController.php)
- [app/Http/Controllers/ProductController.php](app/Http/Controllers/ProductController.php)
- [app/Http/Controllers/PurchaseOrderController.php](app/Http/Controllers/PurchaseOrderController.php)
- [app/Http/Controllers/QuoteController.php](app/Http/Controllers/QuoteController.php)
- [app/Http/Controllers/RecurringInvoiceController.php](app/Http/Controllers/RecurringInvoiceController.php)
- [app/Http/Controllers/RecurringQuoteController.php](app/Http/Controllers/RecurringQuoteController.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/Expense.php](app/Models/Expense.php)
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Payment.php](app/Models/Payment.php)
- [app/Models/Product.php](app/Models/Product.php)
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)
- [app/Models/RecurringQuote.php](app/Models/RecurringQuote.php)
- [app/Models/Task.php](app/Models/Task.php)
- [app/Repositories/InvoiceRepository.php](app/Repositories/InvoiceRepository.php)
- [app/Services/Credit/CreditService.php](app/Services/Credit/CreditService.php)
- [app/Services/Credit/MarkSent.php](app/Services/Credit/MarkSent.php)
- [app/Services/PurchaseOrder/MarkSent.php](app/Services/PurchaseOrder/MarkSent.php)
- [app/Services/Quote/MarkSent.php](app/Services/Quote/MarkSent.php)
- [app/Services/Quote/QuoteService.php](app/Services/Quote/QuoteService.php)
- [app/Services/Recurring/RecurringService.php](app/Services/Recurring/RecurringService.php)
- [app/Transformers/CreditTransformer.php](app/Transformers/CreditTransformer.php)
- [app/Transformers/ExpenseTransformer.php](app/Transformers/ExpenseTransformer.php)
- [app/Transformers/InvoiceTransformer.php](app/Transformers/InvoiceTransformer.php)
- [app/Transformers/PaymentTransformer.php](app/Transformers/PaymentTransformer.php)
- [app/Transformers/ProductTransformer.php](app/Transformers/ProductTransformer.php)
- [app/Transformers/PurchaseOrderTransformer.php](app/Transformers/PurchaseOrderTransformer.php)
- [app/Transformers/QuoteTransformer.php](app/Transformers/QuoteTransformer.php)
- [app/Transformers/RecurringInvoiceTransformer.php](app/Transformers/RecurringInvoiceTransformer.php)
- [app/Transformers/RecurringQuoteTransformer.php](app/Transformers/RecurringQuoteTransformer.php)
- [database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php](database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php)

</details>



This document provides a comprehensive overview of the core business features of Invoice Ninja. It covers the fundamental business objects and processes that make up the system, including invoicing, quotes, credits, payments, recurring billing, and more. For information on implementation details, see [Backend Core](#3) and for frontend components, see [Frontend (Web Application)](#2).

## Core Business Entities

Invoice Ninja revolves around several primary business entities that interact to form a complete invoicing and billing system.

```mermaid
classDiagram
    Client --> Company
    Invoice --> Client
    Quote --> Client
    Credit --> Client
    Payment --> Client
    Payment --> Invoice
    RecurringInvoice --> Client
    RecurringInvoice --> Invoice
    PurchaseOrder --> Vendor
    Task --> Project
    Project --> Client
    Expense --> Client
    Expense --> Invoice
    Invoice --> Task
    Invoice --> Expense
    
    class Invoice {
        +number: string
        +status_id: int
        +amount: float
        +balance: float
        +date: date
        +due_date: date
        +line_items: object
    }
    
    class Client {
        +name: string
        +contacts: array
        +balance: float
        +paid_to_date: float
    }
    
    class Quote {
        +number: string
        +status_id: int
        +amount: float
        +date: date
        +valid_until: date
        +line_items: object
    }
    
    class Credit {
        +number: string
        +status_id: int
        +amount: float
        +balance: float
        +date: date
        +line_items: object
    }
    
    class Payment {
        +number: string
        +status_id: int
        +amount: float
        +date: date
        +type_id: int
    }
    
    class RecurringInvoice {
        +number: string
        +status_id: int
        +amount: float
        +frequency_id: int
        +next_send_date: date
        +remaining_cycles: int
    }
```

Sources: 
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/Payment.php](app/Models/Payment.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)

## Invoice Management

Invoices are the central entity in the system, representing billable items sent to clients.

### Invoice Statuses and Lifecycle

Invoices progress through various statuses during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Sent: markSent()
    Sent --> Partial: Partial payment received
    Sent --> Paid: Full payment received
    Sent --> Overdue: Due date passed
    Partial --> Paid: Remaining payment received
    Partial --> Overdue: Due date passed with balance
    Paid --> [*]
    Draft --> Cancelled: cancel()
    Sent --> Cancelled: cancel()
    Partial --> Cancelled: cancel()
    Cancelled --> [*]
```

Status definitions:
- **Draft (1)**: Initial state, not yet sent to client
- **Sent (2)**: Sent to client, awaiting payment
- **Partial (3)**: Partially paid
- **Paid (4)**: Fully paid
- **Cancelled (5)**: Cancelled, no longer valid
- **Reversed (6)**: Reserved for accounting purposes
- **Overdue (-1)**: Past due date with unpaid balance
- **Unpaid (-2)**: Not fully paid (internal calculation)

Sources:
- [app/Models/Invoice.php:230-242](app/Models/Invoice.php:230-242)
- [app/Models/Invoice.php:456-472](app/Models/Invoice.php:456-472)

### Invoice Actions

Invoices support various actions through the API and UI:

| Action | Description | Implementation |
|--------|-------------|----------------|
| Create | Create new invoice | `InvoiceController::store()` |
| Edit | Modify invoice | `InvoiceController::update()` |
| Send | Send to client, mark as sent | `Invoice::markInvitationsSent()` |
| Mark Paid | Mark as paid without payment | `InvoiceService::markPaid()` |
| Download | Get PDF | `InvoiceController::downloadPdf()` |
| Clone | Create copy | `CloneInvoiceFactory::create()` |
| Convert to Quote | Create quote from invoice | `CloneInvoiceToQuoteFactory::create()` |
| Auto-bill | Charge client's stored payment method | `AutoBill::dispatch()` |
| Archive/Delete | Hide/remove invoice | `InvoiceRepository::delete()` |

Sources:
- [app/Http/Controllers/InvoiceController.php:213-250](app/Http/Controllers/InvoiceController.php:213-250)
- [app/Http/Controllers/InvoiceController.php:720-805](app/Http/Controllers/InvoiceController.php:720-805)

### Bulk Actions

The system supports performing operations on multiple invoices simultaneously:

```php
public function bulk(BulkInvoiceRequest $request)
{
    $action = $request->input('action');
    $ids = $request->input('ids');
    
    // Actions include: bulk_download, download, bulk_print, template, 
    // set_payment_link, email, mark_paid, mark_sent, restore, archive, delete
}
```

Sources:
- [app/Http/Controllers/InvoiceController.php:494-645](app/Http/Controllers/InvoiceController.php:494-645)

## Quote Management

Quotes represent price offers to clients that can be converted to invoices once approved.

### Quote Statuses and Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Sent: markSent()
    Sent --> Approved: approve()
    Sent --> Expired: Due date passed
    Approved --> Converted: convert()
    Converted --> [*]
    Expired --> [*]
```

Status definitions:
- **Draft (1)**: Initial creation state
- **Sent (2)**: Sent to client, pending approval
- **Approved (3)**: Client has approved the quote
- **Converted (4)**: Converted to invoice 
- **Expired (-1)**: Past valid_until date, no longer valid

Sources:
- [app/Models/Quote.php:186-194](app/Models/Quote.php:186-194)
- [app/Models/Quote.php:350-366](app/Models/Quote.php:350-366)

### Quote to Invoice Conversion

One of the key features is the ability to convert an approved quote to an invoice:

```mermaid
sequenceDiagram
    participant Client
    participant Quote
    participant QuoteService
    participant ConvertQuote
    participant Invoice
    
    Client->>Quote: approve()
    Quote->>QuoteService: approve()
    QuoteService->>QuoteService: setStatus(APPROVED)
    Note over QuoteService: Check auto_convert_quote setting
    QuoteService->>ConvertQuote: convert()
    ConvertQuote->>Invoice: Create new invoice
    ConvertQuote->>Quote: Update status_id to CONVERTED
    ConvertQuote->>Quote: Set invoice_id reference
    QuoteService->>Invoice: markSent()
    QuoteService-->>Client: Return updated quote
```

Sources:
- [app/Services/Quote/QuoteService.php:127-147](app/Services/Quote/QuoteService.php:127-147)
- [app/Services/Quote/QuoteService.php:164-171](app/Services/Quote/QuoteService.php:164-171)

## Credit Management

Credits represent amounts owed to clients, which can be applied to invoices or refunded.

### Credit Statuses and Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Sent: markSent()
    Sent --> Partial: Partially applied
    Sent --> Applied: Fully applied
    Partial --> Applied: Remaining amount applied
    Applied --> [*]
```

Status definitions:
- **Draft (1)**: Initial creation state
- **Sent (2)**: Finalized and visible to client
- **Partial (3)**: Partially applied to invoices
- **Applied (4)**: Fully applied to invoices

Sources:
- [app/Models/Credit.php:218-226](app/Models/Credit.php:218-226)
- [app/Services/Credit/CreditService.php:89-97](app/Services/Credit/CreditService.php:89-97)

### Applying Credits

Credits can be applied to invoices to reduce the invoice balance:

```mermaid
sequenceDiagram
    participant CreditService
    participant Credit
    participant Invoice
    participant Client
    
    CreditService->>CreditService: applyPayment(invoice, amount)
    CreditService->>Credit: adjustBalance(-amount)
    CreditService->>Invoice: adjustBalance(-amount)
    CreditService->>Client: updatePaidToDate(amount)
    CreditService->>Credit: setCalculatedStatus()
```

Sources:
- [app/Services/Credit/CreditService.php:168-175](app/Services/Credit/CreditService.php:168-175)
- [app/Services/Credit/CreditService.php:89-97](app/Services/Credit/CreditService.php:89-97)

## Payment Processing

The payment system records and manages all payments made against invoices.

### Payment Statuses

- **Pending (1)**: Payment initiated but not completed
- **Cancelled (2)**: Payment was cancelled
- **Failed (3)**: Payment attempt failed
- **Completed (4)**: Payment successfully processed
- **Partially Refunded (5)**: Part of payment was refunded
- **Refunded (6)**: Fully refunded

Sources:
- [app/Models/Payment.php:105-117](app/Models/Payment.php:105-117)
- [app/Models/Payment.php:318-344](app/Models/Payment.php:318-344)

### Payment Types

The system supports various payment methods:

```php
// Payment Types
const TYPE_CREDIT_CARD = 1;
const TYPE_BANK_TRANSFER = 2;
const TYPE_PAYPAL = 3;
const TYPE_CRYPTO = 4;
const TYPE_DWOLLA = 5;
const TYPE_CUSTOM1 = 6;
const TYPE_ALIPAY = 7;
const TYPE_SOFORT = 8;
const TYPE_SEPA = 9;
const TYPE_GOCARDLESS = 10;
const TYPE_APPLE_PAY = 11;
```

Sources:
- [app/Models/Payment.php:117-141](app/Models/Payment.php:117-141)

### Payment Application to Invoices

Payments are linked to invoices using a many-to-many relationship with a pivot table:

```mermaid
erDiagram
    Payments ||--o{ Paymentable : "has many"
    Paymentable }o--|| Invoice : "belongs to"
    Paymentable }o--|| Credit : "belongs to"
    
    Payments {
        id integer PK
        client_id integer FK
        amount float
        applied float
        refunded float
        date date
        status_id integer
        type_id integer
    }
    
    Paymentable {
        payment_id integer FK
        paymentable_id integer FK
        paymentable_type string
        amount float
        refunded float
    }
    
    Invoice {
        id integer PK
        client_id integer FK
        amount float
        balance float
        paid_to_date float
    }
```

Sources:
- [app/Models/Payment.php:225-236](app/Models/Payment.php:225-236)
- [app/Models/Invoice.php:364-375](app/Models/Invoice.php:364-375)

## Recurring Invoices

Recurring invoices automate the creation and sending of invoices on a scheduled basis.

### Recurrence Settings

Recurring invoices offer multiple frequency options:

| Frequency ID | Description | Implemented As |
|--------------|-------------|----------------|
| 1 | Daily | Add 1 day |
| 2 | Weekly | Add 1 week |
| 3 | Two Weeks | Add 2 weeks |
| 4 | Four Weeks | Add 4 weeks |
| 5 | Monthly | Add 1 month |
| 6 | Two Months | Add 2 months |
| 7 | Three Months | Add 3 months |
| 8 | Four Months | Add 4 months |
| 9 | Six Months | Add 6 months |
| 10 | Annually | Add 1 year |
| 11 | Two Years | Add 2 years |
| 12 | Three Years | Add 3 years |

Sources:
- [app/Models/RecurringInvoice.php:156-176](app/Models/RecurringInvoice.php:156-176)
- [app/Models/RecurringInvoice.php:425-468](app/Models/RecurringInvoice.php:425-468)

### Recurring Invoice Statuses

- **Draft (1)**: Initial setup, not active
- **Active (2)**: Actively generating invoices
- **Paused (3)**: Temporarily paused
- **Completed (4)**: All cycles complete
- **Pending (-1)**: Active but next date is in future

Sources:
- [app/Models/RecurringInvoice.php:143-150](app/Models/RecurringInvoice.php:143-150)
- [app/Models/RecurringInvoice.php:391-423](app/Models/RecurringInvoice.php:391-423)

### Recurring Invoice Cycle

```mermaid
sequenceDiagram
    participant RecurringJob
    participant RecurringInvoice
    participant Invoice
    participant Client
    
    RecurringJob->>RecurringInvoice: Process due recurring invoices
    RecurringInvoice->>Invoice: Generate new invoice
    RecurringInvoice->>RecurringInvoice: Calculate next_send_date
    RecurringInvoice->>RecurringInvoice: Decrement remaining_cycles
    Note over RecurringInvoice: If remaining_cycles == 0, mark completed
    Invoice->>Client: Send invoice
```

Sources:
- [app/Models/RecurringInvoice.php:596-602](app/Models/RecurringInvoice.php:596-602)
- [app/Services/Recurring/RecurringService.php:34-37](app/Services/Recurring/RecurringService.php:34-37)

## Purchase Orders

Purchase orders represent orders sent to vendors for goods or services.

### Purchase Order Statuses

- **Draft**: Initial creation state
- **Sent**: Sent to vendor
- **Accepted**: Vendor has accepted
- **Received**: Items/services received
- **Cancelled**: Cancelled before fulfillment
- **Completed**: Fully processed
- **Expired**: Past valid date

Sources:
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)

## Task Management

Tasks can be tracked and billed to clients by adding them to invoices.

### Task Integration with Invoicing

```mermaid
flowchart TD
    Task["Task
    - description
    - duration
    - rate"]
    Project["Project
    - client_id"]
    Invoice["Invoice
    - line_items
    - client_id"]
    
    Task -->|belongs to| Project
    Task -->|can be added to| Invoice
    Project -->|belongs to| Client
    Invoice -->|belongs to| Client
```

Tasks can:
- Be assigned to projects
- Track time with start/stop functionality
- Be converted to invoice line items
- Include documents that can be attached to invoices

Sources:
- [app/Models/Task.php:102-138](app/Models/Task.php:102-138)
- [app/Models/Task.php:198-214](app/Models/Task.php:198-214)
- [app/Models/Task.php:249-271](app/Models/Task.php:249-271)

## Expense Management

Expenses can be recorded and optionally rebilled to clients.

### Expense Properties

- Category assignment
- Tax rates and tax amount calculations
- Vendor association
- Currency conversion with exchange rates
- Document attachment
- Invoice inclusion flag (`should_be_invoiced`)

Sources:
- [app/Models/Expense.php](app/Models/Expense.php)

### Expense to Invoice Flow

```mermaid
sequenceDiagram
    participant Expense
    participant InvoiceService
    participant Invoice
    
    Expense->>Expense: Set should_be_invoiced = true
    InvoiceService->>Expense: Get billable expenses
    InvoiceService->>Invoice: Create line item for expense
    InvoiceService->>Expense: Set invoice_id
    Note over Expense: If invoice_documents = true
    Expense->>Invoice: Attach expense documents
```

Sources:
- [app/Models/Invoice.php:692-708](app/Models/Invoice.php:692-708)

## Document Management

The system includes a flexible document system that allows files to be attached to various entities.

### Document Polymorphic Association

```mermaid
classDiagram
    Document <|-- Invoice: morphMany
    Document <|-- Quote: morphMany
    Document <|-- Credit: morphMany
    Document <|-- Payment: morphMany
    Document <|-- Task: morphMany
    Document <|-- Expense: morphMany
    
    class Document {
        +documentable_type: string
        +documentable_id: int
        +user_id: int
        +path: string
        +name: string
        +type: string
        +size: int
        +is_public: bool
    }
```

Sources:
- [app/Models/Invoice.php:356-359](app/Models/Invoice.php:356-359)
- [app/Models/Quote.php:305-308](app/Models/Quote.php:305-308)
- [app/Models/Task.php:159-162](app/Models/Task.php:159-162)
- [database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php](database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php)

## API Transformers

The system uses transformer classes to standardize API responses for all business entities:

| Entity | Transformer |
|--------|-------------|
| Invoice | InvoiceTransformer |
| Quote | QuoteTransformer |
| Credit | CreditTransformer |
| Payment | PaymentTransformer |
| RecurringInvoice | RecurringInvoiceTransformer |
| Expense | ExpenseTransformer |
| Product | ProductTransformer |
| PurchaseOrder | PurchaseOrderTransformer |

These transformers handle:
- Primary and foreign key encoding
- Date formatting
- Proper type casting
- Including related entities
- Calculated fields

Sources:
- [app/Transformers/InvoiceTransformer.php](app/Transformers/InvoiceTransformer.php)
- [app/Transformers/QuoteTransformer.php](app/Transformers/QuoteTransformer.php)
- [app/Transformers/RecurringInvoiceTransformer.php](app/Transformers/RecurringInvoiceTransformer.php)
- [app/Transformers/PaymentTransformer.php](app/Transformers/PaymentTransformer.php)

---

