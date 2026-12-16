<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 6 Inventory Management · fetched 2026-11-17 -->

# Inventory Management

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
- [plugins/webkul/sales/src/SaleManager.php](plugins/webkul/sales/src/SaleManager.php)
- [plugins/webkul/sales/src/SaleServiceProvider.php](plugins/webkul/sales/src/SaleServiceProvider.php)

</details>



The Inventory Management system tracks product movements, stock levels, storage locations, and warehouse operations through an orchestrated, operation-based workflow. The module is coordinated by `InventoryManager` [plugins/webkul/inventories/src/InventoryManager.php:21-153]() and integrates deeply with sales, purchasing, and manufacturing plugins to automate inventory transfers.

This is a parent wiki page. For comprehensive details, refer to the following child pages:
- [Inventory Operations](#6.1) — Document OperationResource and Receipt/Delivery/Internal/Dropship resources, operation types and states, and actions.
- [Stock and Location Management](#6.2) — Explain ProductQuantity (quants), reservation deltas, ManageQuantities pages, scrap, location types and putaway strategies.
- [Lots and Traceability](#6.3) — Detail LotResource, ProductTracking enum (QTY/LOT/SERIAL), expiration dates, lot assignment in move lines and serial uniqueness.
- [Warehouse Configuration, Routes and Rules](#6.4) — Document WarehouseResource, OperationType, Location, Route/Rule (push-pull) configuration, storage categories, package types and multi-step routes.
- [Barcode Scanning App](#6.5) — Describe the barcode plugin: Livewire Operation/Transfers/Adjustments screens, routes, native app support and its own authentication layer.

---

## 1. Inventory Orchestration and Core Architecture

The inventory subsystem revolves around top-level transfer documents (`Operation`) that break down into individual product movements (`Move`) and detailed stock lines (`MoveLine`) [plugins/webkul/inventories/src/Models/Operation.php:1-42](), [plugins/webkul/inventories/src/Models/Move.php:33-82](), [plugins/webkul/inventories/src/Models/MoveLine.php:21-50](). 

The `InventoryManager` service facade coordinates workflows such as confirming transfers, reserving stock, completing operations, and managing backorders [plugins/webkul/inventories/src/InventoryManager.php:21-153]().

```mermaid
erDiagram
    InventoryManager["InventoryManager"] ||--o{ TransferWorkflow : "orchestrates"
    TransferWorkflow ||--|{ Operation : "manages"
    Operation ||--|{ Move : "contains"
    Move ||--|{ MoveLine : "detailed_by"
    MoveLine ||--|| ProductQuantity : "updates_quant"
    Location ||--|{ ProductQuantity : "stores"
    ProductQuantity }o--|| Product : "tracks"
```
Sources: [plugins/webkul/inventories/src/InventoryManager.php:21-153](), [plugins/webkul/inventories/src/Models/Operation.php:36-72](), [plugins/webkul/inventories/src/Models/Move.php:33-82](), [plugins/webkul/inventories/src/Models/MoveLine.php:21-50](), [plugins/webkul/inventories/src/Models/ProductQuantity.php:26-51]()

---

## 2. Inventory Operations

Inventory operations represent physical or logical transfers of products (Receipts, Deliveries, Internal Transfers, and Dropships). Operations progress through states from draft to done, utilizing action handlers for validation, returns, and availability checks [plugins/webkul/inventories/src/InventoryManager.php:34-57]().

For detailed documentation on operation resources, operation types, and workflow actions, see [Inventory Operations](#6.1).

Sources: [plugins/webkul/inventories/src/InventoryManager.php:34-57](), [plugins/webkul/inventories/src/Models/Operation.php:36-84]()

---

## 3. Stock and Location Management

Product stock is tracked at granular levels through the `ProductQuantity` model (quants), which records quantities, reservations, and incoming/outgoing levels per location, lot, and package [plugins/webkul/inventories/src/Models/ProductQuantity.php:26-52](). Locations are organized hierarchically and categorized by types such as internal, transit, and inventory [plugins/webkul/inventories/src/Models/Location.php:26-66]().

For detailed information on stock quants, reservation deltas, inventory adjustments, and putaway strategies, see [Stock and Location Management](#6.2).

Sources: [plugins/webkul/inventories/src/Models/ProductQuantity.php:26-132](), [plugins/webkul/inventories/src/Models/Location.php:26-66]()

---

## 4. Lots and Traceability

For products requiring batch or serial tracking, the `ProductTracking` enum governs behavior, while the `Lot` model manages serial numbers, expiration dates, and alert schedules [plugins/webkul/inventories/src/Models/MoveLine.php:21-58](). Move lines bind specific lots to inventory operations to ensure full audit trails.

For detailed documentation on lot configuration, tracking modes, and expiration rules, see [Lots and Traceability](#6.3).

Sources: [plugins/webkul/inventories/src/Models/MoveLine.php:21-58]()

---

## 5. Warehouse Configuration, Routes and Rules

Warehouses (`WarehouseResource`), locations, storage categories, and package types form the spatial topology of the inventory plugin. Push and pull rules dictate how products automatically flow between locations based on route definitions [plugins/webkul/inventories/src/InventoryServiceProvider.php:48-112]().

For detailed configuration guides on multi-step routes, warehouses, storage categories, and push-pull rules, see [Warehouse Configuration, Routes and Rules](#6.4).

Sources: [plugins/webkul/inventories/src/InventoryServiceProvider.php:48-112]()

---

## 6. Barcode Scanning App

The inventory subsystem includes a dedicated barcode scanning companion interface. It provides Livewire-driven screens for operation picking, batch transfers, inventory adjustments, and native barcode reader integration with a separate authentication layer.

For detailed workflows, screen routes, and application setup, see [Barcode Scanning App](#6.5).

Sources: [plugins/webkul/inventories/src/InventoryServiceProvider.php:48-112]()

---

