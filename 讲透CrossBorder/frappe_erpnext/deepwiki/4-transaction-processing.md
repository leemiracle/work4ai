<!-- source: DeepWiki mcp.deepwiki.com · repo frappe/erpnext · page 4 Transaction Processing · fetched 2026-11-17 -->

# Transaction Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [erpnext/accounts/doctype/pos_invoice/pos_invoice.json](erpnext/accounts/doctype/pos_invoice/pos_invoice.json)
- [erpnext/accounts/doctype/purchase_invoice/purchase_invoice.js](erpnext/accounts/doctype/purchase_invoice/purchase_invoice.js)
- [erpnext/accounts/doctype/purchase_invoice/purchase_invoice.json](erpnext/accounts/doctype/purchase_invoice/purchase_invoice.json)
- [erpnext/accounts/doctype/purchase_invoice/purchase_invoice.py](erpnext/accounts/doctype/purchase_invoice/purchase_invoice.py)
- [erpnext/accounts/doctype/purchase_invoice/test_purchase_invoice.py](erpnext/accounts/doctype/purchase_invoice/test_purchase_invoice.py)
- [erpnext/accounts/doctype/sales_invoice/sales_invoice.js](erpnext/accounts/doctype/sales_invoice/sales_invoice.js)
- [erpnext/accounts/doctype/sales_invoice/sales_invoice.json](erpnext/accounts/doctype/sales_invoice/sales_invoice.json)
- [erpnext/accounts/doctype/sales_invoice/sales_invoice.py](erpnext/accounts/doctype/sales_invoice/sales_invoice.py)
- [erpnext/accounts/doctype/sales_invoice/test_sales_invoice.py](erpnext/accounts/doctype/sales_invoice/test_sales_invoice.py)
- [erpnext/buying/doctype/purchase_order/purchase_order.js](erpnext/buying/doctype/purchase_order/purchase_order.js)
- [erpnext/buying/doctype/purchase_order/purchase_order.json](erpnext/buying/doctype/purchase_order/purchase_order.json)
- [erpnext/buying/doctype/purchase_order/purchase_order.py](erpnext/buying/doctype/purchase_order/purchase_order.py)
- [erpnext/buying/doctype/purchase_order/test_purchase_order.py](erpnext/buying/doctype/purchase_order/test_purchase_order.py)
- [erpnext/buying/doctype/supplier_quotation/supplier_quotation.json](erpnext/buying/doctype/supplier_quotation/supplier_quotation.json)
- [erpnext/controllers/accounts_controller.py](erpnext/controllers/accounts_controller.py)
- [erpnext/controllers/buying_controller.py](erpnext/controllers/buying_controller.py)
- [erpnext/controllers/sales_and_purchase_return.py](erpnext/controllers/sales_and_purchase_return.py)
- [erpnext/controllers/selling_controller.py](erpnext/controllers/selling_controller.py)
- [erpnext/controllers/stock_controller.py](erpnext/controllers/stock_controller.py)
- [erpnext/selling/doctype/installation_note/installation_note.json](erpnext/selling/doctype/installation_note/installation_note.json)
- [erpnext/selling/doctype/quotation/quotation.js](erpnext/selling/doctype/quotation/quotation.js)
- [erpnext/selling/doctype/quotation/quotation.json](erpnext/selling/doctype/quotation/quotation.json)
- [erpnext/selling/doctype/quotation/quotation.py](erpnext/selling/doctype/quotation/quotation.py)
- [erpnext/selling/doctype/quotation/test_quotation.py](erpnext/selling/doctype/quotation/test_quotation.py)
- [erpnext/selling/doctype/sales_order/sales_order.js](erpnext/selling/doctype/sales_order/sales_order.js)
- [erpnext/selling/doctype/sales_order/sales_order.json](erpnext/selling/doctype/sales_order/sales_order.json)
- [erpnext/selling/doctype/sales_order/sales_order.py](erpnext/selling/doctype/sales_order/sales_order.py)
- [erpnext/selling/doctype/sales_order/test_sales_order.py](erpnext/selling/doctype/sales_order/test_sales_order.py)
- [erpnext/stock/doctype/delivery_note/delivery_note.js](erpnext/stock/doctype/delivery_note/delivery_note.js)
- [erpnext/stock/doctype/delivery_note/delivery_note.json](erpnext/stock/doctype/delivery_note/delivery_note.json)
- [erpnext/stock/doctype/delivery_note/delivery_note.py](erpnext/stock/doctype/delivery_note/delivery_note.py)
- [erpnext/stock/doctype/delivery_note/services/__init__.py](erpnext/stock/doctype/delivery_note/services/__init__.py)
- [erpnext/stock/doctype/delivery_note/services/billing_status.py](erpnext/stock/doctype/delivery_note/services/billing_status.py)
- [erpnext/stock/doctype/delivery_note/test_delivery_note.py](erpnext/stock/doctype/delivery_note/test_delivery_note.py)
- [erpnext/stock/doctype/purchase_receipt/purchase_receipt.js](erpnext/stock/doctype/purchase_receipt/purchase_receipt.js)
- [erpnext/stock/doctype/purchase_receipt/purchase_receipt.json](erpnext/stock/doctype/purchase_receipt/purchase_receipt.json)
- [erpnext/stock/doctype/purchase_receipt/purchase_receipt.py](erpnext/stock/doctype/purchase_receipt/purchase_receipt.py)
- [erpnext/stock/doctype/purchase_receipt/test_purchase_receipt.py](erpnext/stock/doctype/purchase_receipt/test_purchase_receipt.py)
- [erpnext/support/doctype/warranty_claim/warranty_claim.js](erpnext/support/doctype/warranty_claim/warranty_claim.js)
- [erpnext/support/doctype/warranty_claim/warranty_claim.json](erpnext/support/doctype/warranty_claim/warranty_claim.json)

</details>



## Purpose and Scope

Transaction processing forms the operational core of ERPNext, handling all business documents that record the movement of goods, services, and money. This includes sales transactions, purchase transactions, inventory movements, pricing rules, tax computations, and analytical reporting.

This is a **PARENT** page providing a high-level overview. For deep technical details, see the following child pages:
- [Transaction Controllers](#4.1) — Explain the controller hierarchy: `AccountsController`, `SellingController`, `BuyingController`, `StockController`, `TransactionBase` [erpnext/controllers/accounts_controller.py:88-88](), [erpnext/controllers/stock_controller.py:43-43](), [erpnext/controllers/buying_controller.py:43-43]()
- [Sales Cycle](#4.2) — Document Quotation, Sales Order, Delivery Note, and Sales Invoice flow, blanket orders, product bundles, delivery trips, and status updates [erpnext/selling/doctype/sales_order/sales_order.py:55-55](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:69-69]()
- [Purchase Cycle](#4.3) — Detail Material Request, RFQ, Supplier Quotation, Purchase Order, Purchase Receipt, and Purchase Invoice workflow and business logic [erpnext/accounts/doctype/purchase_invoice/purchase_invoice.py:54-54](), [erpnext/stock/doctype/purchase_receipt/purchase_receipt.py:27-27]()
- [Item Details and Pricing System](#4.4) — Explain `get_item_details` function, pricing rules, item prices/price lists, shipping rules, item tax templates, and price list rate fetching [erpnext/controllers/accounts_controller.py:33-37]()
- [Tax and Totals Calculation](#4.5) — Detail the taxes_and_totals calculation engine, charge types, inclusive/exclusive tax handling, tax rules, and tax withholding (TDS/TCS) [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:25-25]()
- [Status Updates and Document Linking](#4.6) — Describe `status_updater` system, mappers, bulk transactions, document linking, and inter-company transactions [erpnext/stock/doctype/purchase_receipt/purchase_receipt.py:156-186]()
- [Client-Server Integration](#4.7) — Explain client-side JS controllers, `item_code` triggers, barcode scanning, and dynamic field updates [erpnext/accounts/doctype/sales_invoice/sales_invoice.js:11-13]()
- [Point of Sale System](#4.8) — Document the POS interface, POS Profile, POS Invoice lifecycle, POS Closing, loyalty programs, and invoice consolidation [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:47-54]()
- [Subcontracting](#4.9) — Document the subcontracting workflow including Subcontracting Order, Subcontracting Receipt, inward subcontracting, raw material supply tracking, backflushing, and subcontracting BOM [erpnext/controllers/buying_controller.py:25-25]()
- [Sales and Purchase Analytics](#4.10) — Cover sales/purchase registers, order analysis reports, trends framework, gross profit, procurement tracker, and sales funnel analytics

---

## Controller Class Hierarchy

All transaction documents inherit from a hierarchy of controller classes that provide shared validation and processing logic. The base of this hierarchy is `AccountsController`, which extends `TransactionBase`. Documents involving inventory movements inherit from `StockController`, which further branches into `SellingController` and `BuyingController`.

**Diagram: Transaction Controller Inheritance Hierarchy**

```mermaid
graph TB
    TransactionBase["TransactionBase<br/>erpnext.utilities.transaction_base"]
    AccountsController["AccountsController<br/>erpnext.controllers.accounts_controller"]
    StockController["StockController<br/>erpnext.controllers.stock_controller"]
    
    SellingController["SellingController<br/>erpnext.controllers.selling_controller"]
    BuyingController["BuyingController<br/>erpnext.controllers.buying_controller"]
    
    SalesInvoice["SalesInvoice<br/>erpnext.accounts.doctype.sales_invoice.sales_invoice"]
    SalesOrder["SalesOrder<br/>erpnext.selling.doctype.sales_order.sales_order"]
    PurchaseInvoice["PurchaseInvoice<br/>erpnext.accounts.doctype.purchase_invoice.purchase_invoice"]
    PurchaseReceipt["PurchaseReceipt<br/>erpnext.stock.doctype.purchase_receipt.purchase_receipt"]
    
    TransactionBase --> AccountsController
    AccountsController --> StockController
    StockController --> SellingController
    StockController --> BuyingController
    
    SellingController --> SalesInvoice
    SellingController --> SalesOrder
    
    BuyingController --> PurchaseInvoice
    BuyingController --> PurchaseReceipt
```

Sources: [erpnext/controllers/accounts_controller.py:88-88](), [erpnext/controllers/stock_controller.py:43-43](), [erpnext/controllers/buying_controller.py:43-43](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:69-69](), [erpnext/selling/doctype/sales_order/sales_order.py:55-55](), [erpnext/accounts/doctype/purchase_invoice/purchase_invoice.py:54-54](), [erpnext/stock/doctype/purchase_receipt/purchase_receipt.py:27-27]()

---

## Document Lifecycle and State Transitions

Transaction documents follow a strict lifecycle governed by `docstatus`. Draft documents (`docstatus = 0`) are fully editable and do not affect accounting or stock ledgers. Submitted documents (`docstatus = 1`) trigger ledger postings and update linked transaction quantities. Cancelled documents (`docstatus = 2`) reverse all ledger entries.

**Diagram: Transaction Document State Machine**

```mermaid
stateDiagram-v2
    [*] --> Draft: "insert() / save()"
    Draft --> Submitted: "submit()"
    Submitted --> Cancelled: "cancel()"
    Cancelled --> [*]
    
    note right of Draft
        "AccountsController.validate()"
        "StockController.validate()"
    end note
    
    note right of Submitted
        "AccountsController.make_gl_entries()"
        "StockController.make_sl_entries()"
        "status_updater processing"
    end note
```

During validation, controllers perform crucial checks such as verifying party blocking status [erpnext/controllers/accounts_controller.py:164-174](), validating item UOM conversion factors [erpnext/controllers/buying_controller.py:58-60](), and checking serial/batch bundle integrity [erpnext/controllers/stock_controller.py:44-61]().

Sources: [erpnext/controllers/accounts_controller.py:164-174](), [erpnext/controllers/stock_controller.py:44-61](), [erpnext/controllers/buying_controller.py:58-60]()

---

## Core Transaction Processing Steps

Transaction processing integrates pricing, taxation, stock updates, and document linking into a unified execution pipeline.

### 1. Item Details and Pricing
When items are added to a transaction, `get_item_details` retrieves default accounts, price list rates, and tax templates [erpnext/controllers/accounts_controller.py:59-59](). Pricing rules are then evaluated to apply discounts or free items [erpnext/controllers/accounts_controller.py:33-37](). For details, see [Item Details and Pricing System](#4.4).

### 2. Tax and Totals Calculation
Taxes and charges are computed via the backend calculation engine, handling inclusive and exclusive tax configurations as well as tax withholding rules like TDS/TCS [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:25-25](). For details, see [Tax and Totals Calculation](#4.5).

### 3. Status Updating and Document Linking
The `status_updater` system tracks progress across chained transactions (e.g., Purchase Order to Purchase Receipt to Purchase Invoice), updating fulfillment percentages like `per_received` and `per_billed` [erpnext/stock/doctype/purchase_receipt/purchase_receipt.py:156-186](). For details, see [Status Updates and Document Linking](#4.6).

**Diagram: Status Updater Logic Space**

```mermaid
graph LR
    SourceDoc["Source: Purchase Order Item"]
    TargetDoc["Target: Purchase Receipt Item"]
    
    TargetDoc -- "on_submit()" --> UpdateLogic["status_updater logic"]
    UpdateLogic -- "Updates" --> SourceDoc
    
    subgraph "Code Entity Space"
        UpdateLogic -->|"update_qty()"| POItem["Purchase Order Item<br/>received_qty += row.received_qty"]
        UpdateLogic -->|"set_status()"| PODoc["Purchase Order<br/>per_received update"]
    end
```

Sources: [erpnext/controllers/accounts_controller.py:59-59](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:25-25](), [erpnext/stock/doctype/purchase_receipt/purchase_receipt.py:156-186]()

---

## Specialized Transaction Systems

ERPNext provides specialized transaction workflows to support retail, manufacturing, and multi-company environments:

- **Point of Sale (POS):** Retail operations are managed via `POS Invoice` and `POS Profile`, supporting offline synchronization, multiple payment modes, and consolidation via `POS Closing Entry` [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:47-54](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.js:8-8](). For details, see [Point of Sale System](#4.8).
- **Subcontracting:** Material transfers, backflushing of raw materials, and finished good receipts are handled through `Subcontracting Order` and `Subcontracting Receipt` [erpnext/controllers/buying_controller.py:25-25](). For details, see [Subcontracting](#4.9).
- **Inter-Company Transactions:** Automated mapping allows companies within the same group to generate mirror transactions (e.g., Sales Invoice to Purchase Invoice) [erpnext/accounts/doctype/sales_invoice/test_sales_invoice.py:22-22](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.js:173-194](). For details, see [Status Updates and Document Linking](#4.6).

Sources: [erpnext/accounts/doctype/sales_invoice/sales_invoice.py:47-54](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.js:8-8](), [erpnext/controllers/buying_controller.py:25-25](), [erpnext/accounts/doctype/sales_invoice/test_sales_invoice.py:22-22](), [erpnext/accounts/doctype/sales_invoice/sales_invoice.js:173-194]()

---

## Client-Server Integration

Client-side JavaScript controllers extend transaction forms to provide real-time UI updates, barcode scanning triggers, and dynamic field visibility [erpnext/accounts/doctype/sales_invoice/sales_invoice.js:11-13](). These scripts coordinate with server-side methods to fetch pricing, validate quantities, and render ledger previews instantly. For details, see [Client-Server Integration](#4.7).

Sources: [erpnext/accounts/doctype/sales_invoice/sales_invoice.js:11-13]()

---

