<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 4 Sales Management · fetched 2026-11-17 -->

# Sales Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php)
- [plugins/webkul/inventories/src/InventoryManager.php](plugins/webkul/inventories/src/InventoryManager.php)
- [plugins/webkul/inventories/src/InventoryServiceProvider.php](plugins/webkul/inventories/src/InventoryServiceProvider.php)
- [plugins/webkul/inventories/src/Models/Location.php](plugins/webkul/inventories/src/Models/Location.php)
- [plugins/webkul/inventories/src/Models/Move.php](plugins/webkul/inventories/src/Models/Move.php)
- [plugins/webkul/inventories/src/Models/MoveLine.php](plugins/webkul/inventories/src/Models/MoveLine.php)
- [plugins/webkul/inventories/src/Models/Operation.php](plugins/webkul/inventories/src/Models/Operation.php)
- [plugins/webkul/inventories/src/Models/ProductQuantity.php](plugins/webkul/inventories/src/Models/ProductQuantity.php)
- [plugins/webkul/inventories/src/Models/Scrap.php](plugins/webkul/inventories/src/Models/Scrap.php)
- [plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php](plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php)
- [plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php](plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php)
- [plugins/webkul/manufacturing/src/Models/Warehouse.php](plugins/webkul/manufacturing/src/Models/Warehouse.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php)
- [plugins/webkul/purchases/src/Models/OrderLine.php](plugins/webkul/purchases/src/Models/OrderLine.php)
- [plugins/webkul/purchases/src/PurchaseOrder.php](plugins/webkul/purchases/src/PurchaseOrder.php)
- [plugins/webkul/purchases/src/PurchaseServiceProvider.php](plugins/webkul/purchases/src/PurchaseServiceProvider.php)
- [plugins/webkul/sales/resources/lang/en/filament/pages/sales-dashboard.php](plugins/webkul/sales/resources/lang/en/filament/pages/sales-dashboard.php)
- [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php](plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php)
- [plugins/webkul/sales/src/SaleManager.php](plugins/webkul/sales/src/SaleManager.php)
- [plugins/webkul/sales/src/SaleServiceProvider.php](plugins/webkul/sales/src/SaleServiceProvider.php)

</details>



## Purpose and Scope

The Sales Management module (`sales` plugin) orchestrates the end-to-end commercial workflow within AureusERP, guiding transactions from initial customer quotations through formal order confirmation, inventory fulfillment, and financial invoicing. Centralized business logic is coordinated by the `SaleManager` facade [plugins/webkul/sales/src/SaleManager.php:14-95](), bridging product configurations, inventory operations, and accounting ledgers.

As a parent documentation page, this section provides a high-level conceptual overview of the sales domain. For deep technical specifications, implementation details, and code-level walkthroughs, refer to the dedicated child pages:
- **Quotations and Orders**: See [Quotations and Orders](#4.1) for `QuotationResource` forms, PDF email actions, and order line math.
- **Sales Order Lifecycle**: See [Sales Order Lifecycle](#4.2) for `SaleManager` workflow orchestration, pull rules, and state machines.
- **Customer Management**: See [Customer Management](#4.3) for `Partner` entity integration and customer relationship mappings.
- **Sales Settings and Dashboards**: See [Sales Settings and Dashboards](#4.4) for configuration panels and revenue analytics widgets.

Sources:
- [plugins/webkul/sales/src/SaleManager.php:14-95]()
- [plugins/webkul/sales/src/SaleServiceProvider.php:39-106]()

---

## Big Picture: The Sales Pipeline

The sales lifecycle transitions through distinct document statuses managed by `SaleManager` services, interacting closely with inventory procurement (`ProcurementRequester`) and invoicing (`Invoicer`).

Diagram: Sales Workflow Domain to Code Mapping
```mermaid
flowchart TB
    subgraph NaturalLanguage["Business Domain Space"]
        DraftQuote["Draft Quotation"] --> SentQuote["Sent Quotation"]
        SentQuote --> ConfirmedOrder["Confirmed Sale Order"]
        ConfirmedOrder --> Fulfillment["Inventory Fulfillment & Delivery"]
        ConfirmedOrder --> Billing["Invoice Generation"]
    end

    subgraph CodeSpace["Code Entity Space"]
        Manager["Webkul\Sale\SaleManager"]
        Workflow["Webkul\Sale\Services\OrderWorkflow"]
        Procure["Webkul\Sale\Services\ProcurementRequester"]
        Inv["Webkul\Sale\Services\Invoicer"]
        
        Manager -->|"confirmSaleOrder()"| Workflow
        Workflow -->|"applyInventoryRules()"| Procure
        Manager -->|"createInvoice()"| Inv
    end

    DraftQuote -.-> Manager
    ConfirmedOrder -.-> Manager
```
Sources:
- [plugins/webkul/sales/src/SaleManager.php:14-95]()
- [plugins/webkul/sales/src/Services/OrderWorkflow.php]()
- [plugins/webkul/sales/src/Services/ProcurementRequester.php]()

---

### 4.1 Quotations and Orders

Quotations represent preliminary commercial offers before being converted into confirmed sales orders. The user interface is built on Filament using `QuotationResource`, featuring structured form schemas, repeaters for line items, real-time summary components, and document actions such as PDF generation and email dispatch (`SendByEmailAction`).

For detailed documentation on form structures, table configurations, infolists, order line calculations, lock/cancel mechanics, and email dispatchers, see [Quotations and Orders](#4.1).

Sources:
- [plugins/webkul/sales/src/SaleManager.php:24-94]()
- [plugins/webkul/sales/src/SaleServiceProvider.php:39-106]()

---

### 4.2 Sales Order Lifecycle

Once a quotation is confirmed, `SaleManager` invokes workflow services to lock document states, apply inventory pull rules through `ProcurementRequester`, calculate delivered versus invoiced quantities, and generate downstream account moves (`AccountMove`). The lifecycle handles state progression from `DRAFT` through `SENT` and `SALE`, or into `CANCEL`.

For comprehensive details on state transitions, inventory fulfillment triggers, procurement grouping, and invoicing policies, see [Sales Order Lifecycle](#4.2).

Diagram: SaleManager Lifecycle Orchestration
```mermaid
flowchart LR
    subgraph ExecutionFlow["Lifecycle Execution Flow"]
        O1["Order::DRAFT"] -->|"SaleManager::confirmSaleOrder()"| O2["Order::SALE"]
        O2 -->|"ProcurementRequester::requestForLines()"| InvOp["Inventory Operation"]
        O2 -->|"Invoicer::invoiceOrder()"| AccMove["AccountMove Invoice"]
    end
    
    subgraph FacadeMethods["Facade Methods"]
        M1["computeSaleOrder()"]
        M2["cancelSaleOrder()"]
        M3["backToQuotation()"]
    end

    O2 -.-> M1
    O2 -.-> M2
    O2 -.-> M3
```
Sources:
- [plugins/webkul/sales/src/SaleManager.php:34-84]()
- [plugins/webkul/sales/src/SaleServiceProvider.php:108-125]()

---

### 4.3 Customer Management

Customers in the sales subsystem are represented as `Partner` entities with rank and tag filtering. Sales orders bind customer records to track default billing addresses (`partner_invoice_id`), shipping destinations (`partner_shipping_id`), commercial parents, and assigned salespersons or price lists.

For details on partner schema integration, customer-specific fields, and relationship bindings in sales transactions, see [Customer Management](#4.3).

Sources:
- [plugins/webkul/sales/src/SaleServiceProvider.php:137-155]()
- [plugins/webkul/sales/src/Models/Order.php]()

---

### 4.4 Sales Settings and Dashboards

The sales plugin provides administrative configuration settings—such as quotation validity periods, invoice policies (ordered vs. delivered quantities), pricing rules, and product defaults—alongside analytical dashboard widgets. These widgets track key performance indicators including total revenue, top-performing customers, top products, and monthly revenue performance charts.

For full coverage of settings panels and dashboard metrics widgets, see [Sales Settings and Dashboards](#4.4).

Sources:
- [plugins/webkul/sales/src/SaleServiceProvider.php:80-86]()
- [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php]()

---

