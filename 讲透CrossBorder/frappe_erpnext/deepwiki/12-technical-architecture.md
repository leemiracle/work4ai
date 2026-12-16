<!-- source: DeepWiki mcp.deepwiki.com · repo frappe/erpnext · page 12 Technical Architecture · fetched 2026-11-17 -->

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/helper/hydrate.sh](.github/helper/hydrate.sh)
- [.github/helper/install.sh](.github/helper/install.sh)
- [.github/helper/start-db.sh](.github/helper/start-db.sh)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/docs-checker.yml](.github/workflows/docs-checker.yml)
- [.github/workflows/initiate_release.yml](.github/workflows/initiate_release.yml)
- [.github/workflows/labels.yml](.github/workflows/labels.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/patch.yml](.github/workflows/patch.yml)
- [.github/workflows/pr-checks.yml](.github/workflows/pr-checks.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/release_notes.yml](.github/workflows/release_notes.yml)
- [.github/workflows/server-tests-mariadb.yml](.github/workflows/server-tests-mariadb.yml)
- [.github/workflows/server-tests-postgres.yml](.github/workflows/server-tests-postgres.yml)
- [.mergify.yml](.mergify.yml)
- [erpnext/accounts/doctype/purchase_invoice/purchase_invoice.js](erpnext/accounts/doctype/purchase_invoice/purchase_invoice.js)
- [erpnext/accounts/doctype/purchase_invoice/purchase_invoice.py](erpnext/accounts/doctype/purchase_invoice/purchase_invoice.py)
- [erpnext/accounts/doctype/purchase_invoice/test_purchase_invoice.py](erpnext/accounts/doctype/purchase_invoice/test_purchase_invoice.py)
- [erpnext/accounts/doctype/sales_invoice/sales_invoice.js](erpnext/accounts/doctype/sales_invoice/sales_invoice.js)
- [erpnext/accounts/doctype/sales_invoice/sales_invoice.py](erpnext/accounts/doctype/sales_invoice/sales_invoice.py)
- [erpnext/accounts/doctype/sales_invoice/test_sales_invoice.py](erpnext/accounts/doctype/sales_invoice/test_sales_invoice.py)
- [erpnext/buying/doctype/purchase_order/purchase_order.js](erpnext/buying/doctype/purchase_order/purchase_order.js)
- [erpnext/buying/doctype/purchase_order/purchase_order.py](erpnext/buying/doctype/purchase_order/purchase_order.py)
- [erpnext/buying/doctype/purchase_order/test_purchase_order.py](erpnext/buying/doctype/purchase_order/test_purchase_order.py)
- [erpnext/controllers/accounts_controller.py](erpnext/controllers/accounts_controller.py)
- [erpnext/controllers/buying_controller.py](erpnext/controllers/buying_controller.py)
- [erpnext/controllers/sales_and_purchase_return.py](erpnext/controllers/sales_and_purchase_return.py)
- [erpnext/controllers/selling_controller.py](erpnext/controllers/selling_controller.py)
- [erpnext/controllers/stock_controller.py](erpnext/controllers/stock_controller.py)
- [erpnext/selling/doctype/quotation/quotation.js](erpnext/selling/doctype/quotation/quotation.js)
- [erpnext/selling/doctype/quotation/quotation.py](erpnext/selling/doctype/quotation/quotation.py)
- [erpnext/selling/doctype/quotation/test_quotation.py](erpnext/selling/doctype/quotation/test_quotation.py)
- [erpnext/selling/doctype/sales_order/sales_order.js](erpnext/selling/doctype/sales_order/sales_order.js)
- [erpnext/selling/doctype/sales_order/sales_order.py](erpnext/selling/doctype/sales_order/sales_order.py)
- [erpnext/selling/doctype/sales_order/test_sales_order.py](erpnext/selling/doctype/sales_order/test_sales_order.py)
- [erpnext/stock/doctype/delivery_note/delivery_note.js](erpnext/stock/doctype/delivery_note/delivery_note.js)
- [erpnext/stock/doctype/delivery_note/delivery_note.py](erpnext/stock/doctype/delivery_note/delivery_note.py)
- [erpnext/stock/doctype/delivery_note/services/__init__.py](erpnext/stock/doctype/delivery_note/services/__init__.py)
- [erpnext/stock/doctype/delivery_note/services/billing_status.py](erpnext/stock/doctype/delivery_note/services/billing_status.py)
- [erpnext/stock/doctype/delivery_note/test_delivery_note.py](erpnext/stock/doctype/delivery_note/test_delivery_note.py)
- [erpnext/stock/doctype/purchase_receipt/purchase_receipt.js](erpnext/stock/doctype/purchase_receipt/purchase_receipt.js)
- [erpnext/stock/doctype/purchase_receipt/purchase_receipt.py](erpnext/stock/doctype/purchase_receipt/purchase_receipt.py)
- [erpnext/stock/doctype/purchase_receipt/test_purchase_receipt.py](erpnext/stock/doctype/purchase_receipt/test_purchase_receipt.py)

</details>



## Purpose and Scope

This page gives a high-level view of ERPNext’s technical patterns, focusing on how transaction controllers share behavior, how client-side forms connect to server-side DocTypes, and where key architecture topics are documented. It is an overview, not a detailed reference; for specifics, see the child pages linked below.

Sources: [erpnext/controllers/accounts_controller.py:88-88]()

## Framework Integration and Transaction Architecture

ERPNext organizes business operations around DocTypes and their controllers. Transaction controllers reuse common accounting and stock behavior through inheritance, while service classes are composed where a document needs focused functionality. For example, `SalesInvoice` inherits from `SellingController` and imports services for POS, status, loyalty, and timesheet billing; `PurchaseReceipt` inherits from `BuyingController` and composes services for billing status, provisional accounting, and stock reservation.[erpnext/accounts/doctype/sales_invoice/sales_invoice.py:32-64]()[erpnext/stock/doctype/purchase_receipt/purchase_receipt.py:13-22]()

A submitted transaction can connect operational records to accounting and inventory effects. The `StockController` provides shared stock validation and inventory-account selection, and its `make_gl_entries` method handles general-ledger entries for stock-related documents when relevant settings apply.[erpnext/controllers/stock_controller.py:43-65]()[erpnext/controllers/stock_controller.py:126-204]()

Sources: [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:32-64](), [erpnext/stock/doctype/purchase_receipt/purchase_receipt.py:13-22](), [erpnext/controllers/stock_controller.py:43-65](), [erpnext/controllers/stock_controller.py:126-204]()

### Transaction Concepts Mapped to Code Entities

This diagram connects familiar transaction concepts to controller and service names that can be searched in the codebase.

```mermaid
flowchart LR
    Sales["Sales invoice"] --> SalesInvoice["SalesInvoice"]
    SalesInvoice --> SellingController["SellingController"]
    SellingController --> AccountsController["AccountsController"]
    AccountsController --> TransactionBase["TransactionBase"]
    SalesInvoice --> POSService["POSService"]
    SalesInvoice --> StatusService["StatusService"]
    Purchase["Purchase receipt"] --> PurchaseReceipt["PurchaseReceipt"]
    PurchaseReceipt --> BuyingController["BuyingController"]
    BuyingController --> SubcontractingController["SubcontractingController"]
    PurchaseReceipt --> BillingStatusService["BillingStatusService"]
    PurchaseReceipt --> PurchaseReceiptStockReservation["PurchaseReceiptStockReservation"]
    StockMovement["Stock transaction validation"] --> StockController["StockController"]
    StockController --> SerialBatchBundleService["SerialBatchBundleService"]
    StockController --> make_gl_entries["make_gl_entries"]
```

Sources: [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:32-64](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:69-69](), [erpnext/stock/doctype/purchase_receipt/purchase_receipt.py:13-22](), [erpnext/stock/doctype/purchase_receipt/purchase_receipt.py:27-27](), [erpnext/controllers/buying_controller.py:25-43](), [erpnext/controllers/stock_controller.py:43-50](), [erpnext/controllers/stock_controller.py:190-204]()

### Client Forms and Server-Side Documents

Client-side form controllers configure document behavior and expose actions that map to other documents. For example, the Sales Invoice form configures tax, payment, and POS behavior, and can offer actions such as creating a `Payment Entry` or `Delivery Note`. The server-side `SalesInvoice` class inherits from `SellingController` and composes services for transaction-specific behavior.[erpnext/accounts/doctype/sales_invoice/sales_invoice.js:4-12]()[erpnext/accounts/doctype/sales_invoice/sales_invoice.js:90-134]()[erpnext/accounts/doctype/sales_invoice/sales_invoice.py:32-69]()

Sources: [erpnext/accounts/doctype/sales_invoice/sales_invoice.js:4-12](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.js:90-134](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:32-69]()

### Form-to-Document Connections

```mermaid
flowchart LR
    SalesInvoiceForm["Sales Invoice form"]
    SalesInvoiceControllerJS["SalesInvoiceController"]
    SalesInvoiceDoc["SalesInvoice"]
    SellingController["SellingController"]
    PaymentEntryAction["Payment Entry action"]
    DeliveryNoteAction["Delivery Note action"]
    POSService["POSService"]
    StatusService["StatusService"]
    SalesInvoiceForm --> SalesInvoiceControllerJS
    SalesInvoiceControllerJS --> SalesInvoiceDoc
    SalesInvoiceControllerJS --> PaymentEntryAction
    SalesInvoiceControllerJS --> DeliveryNoteAction
    SalesInvoiceDoc --> SellingController
    SalesInvoiceDoc --> POSService
    SalesInvoiceDoc --> StatusService
```

Sources: [erpnext/accounts/doctype/sales_invoice/sales_invoice.js:11-21](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.js:95-134](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:32-64](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:69-69]()

## Controller Hierarchy and Inheritance

ERPNext’s transaction controllers centralize shared behavior and specialize it by business domain. `AccountsController` extends `TransactionBase`; `StockController` extends `AccountsController`; `BuyingController` extends `SubcontractingController`. `SalesInvoice` and `SalesOrder` inherit from `SellingController`, while `PurchaseInvoice` and `PurchaseReceipt` inherit from `BuyingController`.[erpnext/controllers/accounts_controller.py:61-61]()[erpnext/controllers/accounts_controller.py:88-88]()[erpnext/controllers/stock_controller.py:43-43]()[erpnext/controllers/buying_controller.py:25-43]()[erpnext/accounts/doctype/sales_invoice/sales_invoice.py:32-33]()[erpnext/accounts/doctype/sales_invoice/sales_invoice.py:69-69]()[erpnext/selling/doctype/sales_order/sales_order.py:23-23]()[erpnext/selling/doctype/sales_order/sales_order.py:55-55]()[erpnext/accounts/doctype/purchase_invoice/purchase_invoice.py:42-54]()[erpnext/stock/doctype/purchase_receipt/purchase_receipt.py:13-27]()

For details on the hierarchy, service-class composition, shared queries, and common functionality, see [Controller Hierarchy and Inheritance](#12.1).

Sources: [erpnext/controllers/accounts_controller.py:61-61](), [erpnext/controllers/accounts_controller.py:88-88](), [erpnext/controllers/stock_controller.py:43-43](), [erpnext/controllers/buying_controller.py:25-43](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:32-33](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:69-69](), [erpnext/selling/doctype/sales_order/sales_order.py:23-23](), [erpnext/selling/doctype/sales_order/sales_order.py:55-55](), [erpnext/accounts/doctype/purchase_invoice/purchase_invoice.py:42-54](), [erpnext/stock/doctype/purchase_receipt/purchase_receipt.py:13-27]()

## Hooks and Event System

Hooks and settings provide configuration and extension points around ERPNext’s document behavior. The supplied code shows controllers reading singleton settings, such as `Buying Settings`, and the Sales Invoice form setting up tax, payment, and POS behavior. The hook registry, event declarations, workspace configuration, and email digest details are covered in the child page.[erpnext/controllers/buying_controller.py:86-99]()[erpnext/accounts/doctype/sales_invoice/sales_invoice.js:4-10]()

For details on `doc_events`, `scheduler_events`, settings singletons, workspaces, and email digests, see [Hooks and Event System](#12.2).

Sources: [erpnext/controllers/buying_controller.py:86-99](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.js:4-10]()

## Quality Management

Quality checks intersect with transaction processing: `StockController.validate` invokes inspection validation as part of stock-document validation, except for returns. The controller also re-exports quality-inspection exceptions, showing that inspection outcomes are part of stock transaction handling.[erpnext/controllers/stock_controller.py:25-30]()[erpnext/controllers/stock_controller.py:43-65]()

For Quality Goals, Reviews, Procedures, Non-Conformance tracking, inspections, and Quality Feedback, see [Quality Management](#12.3).

Sources: [erpnext/controllers/stock_controller.py:25-30](), [erpnext/controllers/stock_controller.py:43-65]()

## CI/CD and Development Tooling

The repository includes GitHub Actions workflow files for server testing on MariaDB and PostgreSQL, patch testing, pull-request checks, and release automation. Their configuration and related packaging, linting, and translation-sync processes are documented in the child page.[.github/workflows/server-tests-mariadb.yml]()[.github/workflows/server-tests-postgres.yml]()[.github/workflows/patch.yml]()[.github/workflows/pr-checks.yml]()[.github/workflows/release.yml]()[.github/workflows/initiate_release.yml]()

For workflow details, packaging, pre-commit, linting, patch testing, release automation, and Crowdin synchronization, see [CI/CD and Development Tooling](#12.4).

Sources: [.github/workflows/server-tests-mariadb.yml](), [.github/workflows/server-tests-postgres.yml](), [.github/workflows/patch.yml](), [.github/workflows/pr-checks.yml](), [.github/workflows/release.yml](), [.github/workflows/initiate_release.yml]()

---

