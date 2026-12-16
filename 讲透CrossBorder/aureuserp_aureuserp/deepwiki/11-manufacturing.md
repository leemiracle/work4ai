<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 11 Manufacturing · fetched 2026-11-17 -->

# Manufacturing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/manufacturing/database/migrations/2026_03_31_064247_create_manufacturing_orders_table.php](plugins/webkul/manufacturing/database/migrations/2026_03_31_064247_create_manufacturing_orders_table.php)
- [plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/actions/done.php](plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/actions/done.php)
- [plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/resources/manufacturing-order.php](plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/resources/manufacturing-order.php)
- [plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/resources/manufacturing-order/pages/list-manufacturing-orders.php](plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/resources/manufacturing-order/pages/list-manufacturing-orders.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/actions/done.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/actions/done.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order/pages/list-manufacturing-orders.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order/pages/list-manufacturing-orders.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/CancelAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/CancelAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/ConfirmAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/ConfirmAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/DoneAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/DoneAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/PlanAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/PlanAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/StartAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/StartAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/UnplanAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/UnplanAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/CreateManufacturingOrder.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/CreateManufacturingOrder.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/EditManufacturingOrder.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/EditManufacturingOrder.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ListManufacturingOrders.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ListManufacturingOrders.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ViewManufacturingOrder.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ViewManufacturingOrder.php)
- [plugins/webkul/manufacturing/src/ManufacturingManager.php](plugins/webkul/manufacturing/src/ManufacturingManager.php)
- [plugins/webkul/manufacturing/src/Models/Move.php](plugins/webkul/manufacturing/src/Models/Move.php)
- [plugins/webkul/manufacturing/src/Models/Order.php](plugins/webkul/manufacturing/src/Models/Order.php)
- [plugins/webkul/manufacturing/src/Models/WorkOrder.php](plugins/webkul/manufacturing/src/Models/WorkOrder.php)

</details>



### Purpose and Scope

The manufacturing plugin provides comprehensive production management capabilities for AureusERP, orchestrating the end-to-end assembly and fabrication lifecycle. It integrates raw material consumption, component reservations, work center productivity tracking, and multi-step routing with the core inventory and product management subsystems. 

As a parent wiki page, this section delivers a high-level conceptual overview of the manufacturing workflow. For granular technical specifications, implementation details, and workflow parameters, consult the child pages:
- [Manufacturing Orders and Work Orders](#11.1)
- [Bills of Material and Work Centers](#11.2)

---

## Architecture Overview

The manufacturing subsystem revolves around the `ManufacturingManager` facade [plugins/webkul/manufacturing/src/ManufacturingManager.php:11-68] which delegates operations to dedicated services like `OrderWorkflow`, `ProductionRecorder`, and `KitExpander`. Production is tracked via the `Order` model (manufacturing orders) [plugins/webkul/manufacturing/src/Models/Order.php:42-79] and broken down into individual operational steps via the `WorkOrder` model [plugins/webkul/manufacturing/src/Models/WorkOrder.php:25-51].

```mermaid
graph TD
    subgraph "Filament UI Layer"
        MOR["ManufacturingOrderResource\nplugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource.php"]
        CA["ConfirmAction\nplugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/ConfirmAction.php"]
        PA["PlanAction\nplugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/PlanAction.php"]
        DA["DoneAction\nplugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/DoneAction.php"]
    end

    subgraph "Orchestration Layer"
        MM["ManufacturingManager\nplugins/webkul/manufacturing/src/ManufacturingManager.php"]
    end

    subgraph "Domain Models"
        MO["Order\nplugins/webkul/manufacturing/src/Models/Order.php"]
        WO["WorkOrder\nplugins/webkul/manufacturing/src/Models/WorkOrder.php"]
        MV["Move\nplugins/webkul/manufacturing/src/Models/Move.php"]
    end

    MOR --> CA
    MOR --> PA
    MOR --> DA
    CA --> MM
    PA --> MM
    DA --> MM
    MM --> MO
    MO --> WO
    MO --> MV
```
*Sources: [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource.php:28-36](), [plugins/webkul/manufacturing/src/ManufacturingManager.php:11-68](), [plugins/webkul/manufacturing/src/Models/Order.php:42-79](), [plugins/webkul/manufacturing/src/Models/WorkOrder.php:25-51](), [plugins/webkul/manufacturing/src/Models/Move.php:15-40]()*

---

## 11.1 Manufacturing Orders and Work Orders

Manufacturing orders serve as instructions to assemble or manufacture a specific quantity of a product using a defined Bill of Material (BoM). Each order coordinates raw material stock reservations and generates child work orders for shop floor execution. State transitions—such as moving from `DRAFT` to `CONFIRMED`, `PLANNED`, `PROGRESS`, and `DONE`—are managed through structured Filament actions and the `ManufacturingManager` facade. Inventory movements are tightly coupled via an extended `Move` model that handles raw material consumption and finished goods output.

For full implementation details, state machine actions, reservation flows, and inventory integration, see [Manufacturing Orders and Work Orders](#11.1).

Sources: 
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource.php:28-137]()
- [plugins/webkul/manufacturing/src/Models/Order.php:42-210]()
- [plugins/webkul/manufacturing/src/Models/WorkOrder.php:25-148]()
- [plugins/webkul/manufacturing/src/ManufacturingManager.php:11-68]()
- [plugins/webkul/manufacturing/src/Models/Move.php:15-40]()

---

## 11.2 Bills of Material and Work Centers

Bills of Material (BoMs) define the component recipes, kits, and byproducts required to manufacture finished goods. The BoM subsystem handles multi-level component explosions and variant-specific consumption rules. On the shop floor side, work centers represent physical or virtual manufacturing units that govern capacity, operational efficiencies, setup/cleanup times, and productivity logs.

For comprehensive details on BoM structures, kit expansion algorithms, work center configuration, and productivity tracking, see [Bills of Material and Work Centers](#11.2).

Sources:
- [plugins/webkul/manufacturing/src/Models/Order.php:163-166]()
- [plugins/webkul/manufacturing/src/Models/WorkOrder.php:85-88]()
- [plugins/webkul/manufacturing/src/ManufacturingManager.php:64-67]()

---

