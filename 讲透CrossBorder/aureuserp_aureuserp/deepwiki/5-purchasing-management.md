<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 5 Purchasing Management · fetched 2026-11-17 -->

# Purchasing Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/purchases/resources/lang/ar/filament/admin/clusters/orders/resources/order.php](plugins/webkul/purchases/resources/lang/ar/filament/admin/clusters/orders/resources/order.php)
- [plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/configurations/resources/vendor-price.php](plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/configurations/resources/vendor-price.php)
- [plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/orders/resources/order.php](plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/orders/resources/order.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/ManageReceipts.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/ManageReceipts.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderReceiptResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderReceiptResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationBillResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationBillResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationReceiptResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationReceiptResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/EditDelivery.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/EditDelivery.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/ManageMoves.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/ManageMoves.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/ViewDelivery.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/ViewDelivery.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/EditInvoice.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/EditInvoice.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/ManagePayments.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/ManagePayments.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/ViewInvoice.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/ViewInvoice.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource/Pages/ManageDeliveries.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource/Pages/ManageDeliveries.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource/Pages/ManageInvoices.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource/Pages/ManageInvoices.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationDeliveryResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationDeliveryResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationInvoiceResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationInvoiceResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ManageDeliveries.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ManageDeliveries.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ManageInvoices.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ManageInvoices.php)

</details>



The Purchasing Management module handles the complete procurement lifecycle within AureusERP, spanning from purchase agreements (requisitions) and vendor price lists to purchase orders, inventory receipts, and vendor bills. This document provides a high-level overview of the purchasing subsystem, its core workflows, and how it integrates with inventory and financial accounting.

For deep technical details, implementation specifics, and code-level walkthroughs, refer to the dedicated child pages:
- [Purchase Orders](#5.1)
- [Vendor Management](#5.2)
- [Purchase Agreements](#5.3)

---

## Overview of the Purchase Cycle

The procurement process orchestrates interactions across purchasing, inventory, and accounting plugins. The lifecycle begins with purchase agreements or direct quotations, transitions into confirmed purchase orders, generates inventory receipts upon delivery, and culminates in vendor bill reconciliation.

```mermaid
graph LR
    PA["Requisition<br/>(Purchase Agreement)"] -->|"Convert / Copy"| PO["Order<br/>(Purchase Order)"]
    PO -->|"DRAFT → SENT → PURCHASE"| Confirmed["Confirmed Order"]
    Confirmed -->|"Generate"| Receipt["Operation<br/>(Inventory Receipt)"]
    Confirmed -->|"Generate"| Bill["AccountMove<br/>(IN_INVOICE)"]
    Receipt -->|"Update Stock"| Stock["ProductQuantity"]
    Bill -->|"Payment"| Paid["Paid Bill"]
    
    Vendor["Partner<br/>(sub_type: supplier)"] -.->|"Supplies via Price List"| PO
    Product["Product"] -.->|"Line Items"| PO
```

**Core Models and Resources:**
- `Order` ([plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php]()) — Base model for Requests for Quotation (RFQs) and Purchase Orders.
- `Requisition` ([plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationResource.php]()) — Framework agreements and blanket orders.
- `Partner` — Vendor entities supplying goods and services.
- `AccountMove` — Vendor bills (`IN_INVOICE`) generated from purchase orders.
- `Operation` — Incoming inventory receipts fulfilling order lines.

Sources: [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php:1-50](), [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationResource.php:1-45]()

---

## 5.1 Purchase Orders

Purchase orders represent binding agreements with vendors to procure goods or services. Managed primarily through `OrderResource`, `QuotationResource`, and `PurchaseOrderResource`, orders follow a strictly governed state machine (`DRAFT` → `SENT` → `PURCHASE` → `DONE` / `CANCELED`).

Key aspects covered in the child page include:
- **Order Resource Structure:** Form schemas, product repeaters, pricing calculations, and summary components.
- **State Flow & Actions:** Transitioning between draft, sent, purchased, and locked states using actions like `ConfirmAction` and cancellation handlers.
- **Inventory and Accounting Integration:** Generating inventory receipts (`QuotationReceiptResource`) and vendor bills (`ManageBills`).

For detailed documentation, implementation patterns, and workflows, see [Purchase Orders](#5.1).

Sources: [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php:1-71](), [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderResource.php:1-40]()

---

## 5.2 Vendor Management

Vendors are modeled as specialized `Partner` entities within AureusERP, distinguished by supplier attributes and price lists. The system tracks vendor-specific product codes, lead times, minimum purchase quantities (`min_qty`), and currency-specific pricing structures.

Key aspects covered in the child page include:
- **Partner & Supplier Configuration:** Managing vendor profiles, addresses, and contacts across purchasing and accounting clusters.
- **Vendor Price Lists:** Supplier information mapping products to vendors with validity dates, discounts, and volume thresholds.
- **Cross-Cluster Relationships:** How vendor data flows into purchase orders and invoice matching.

For detailed documentation, database schema definitions, and vendor configuration guides, see [Vendor Management](#5.2).

Sources: [plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/configurations/resources/vendor-price.php:1-60]()

---

## 5.3 Purchase Agreements

Purchase Agreements (Requisitions) allow organizations to negotiate long-term terms or blanket orders with vendors before issuing individual purchase orders. The `PurchaseAgreementResource` manages these framework contracts, enabling streamlined line copying and RFQ conversion.

Key aspects covered in the child page include:
- **Requisition Models:** Managing `Requisition` records and `RequisitionLine` items.
- **Agreement Types:** Differentiating between blanket orders and competitive bidding processes.
- **Conversion Workflows:** Transforming agreement lines into active purchase orders.

For detailed documentation, state transitions, and form configurations, see [Purchase Agreements](#5.3).

Sources: [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationResource.php:65-77]()

---

