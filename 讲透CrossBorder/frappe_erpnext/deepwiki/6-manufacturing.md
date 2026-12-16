<!-- source: DeepWiki mcp.deepwiki.com · repo frappe/erpnext · page 6 Manufacturing · fetched 2026-11-17 -->

# Manufacturing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [erpnext/manufacturing/doctype/bom/bom.js](erpnext/manufacturing/doctype/bom/bom.js)
- [erpnext/manufacturing/doctype/bom/bom.json](erpnext/manufacturing/doctype/bom/bom.json)
- [erpnext/manufacturing/doctype/bom/bom.py](erpnext/manufacturing/doctype/bom/bom.py)
- [erpnext/manufacturing/doctype/bom/services/costing.py](erpnext/manufacturing/doctype/bom/services/costing.py)
- [erpnext/manufacturing/doctype/bom/services/operations_cost.py](erpnext/manufacturing/doctype/bom/services/operations_cost.py)
- [erpnext/manufacturing/doctype/bom/test_bom.py](erpnext/manufacturing/doctype/bom/test_bom.py)
- [erpnext/manufacturing/doctype/bom/test_records.json](erpnext/manufacturing/doctype/bom/test_records.json)
- [erpnext/manufacturing/doctype/bom_explosion_item/bom_explosion_item.json](erpnext/manufacturing/doctype/bom_explosion_item/bom_explosion_item.json)
- [erpnext/manufacturing/doctype/bom_item/bom_item.json](erpnext/manufacturing/doctype/bom_item/bom_item.json)
- [erpnext/manufacturing/doctype/bom_operation/bom_operation.json](erpnext/manufacturing/doctype/bom_operation/bom_operation.json)
- [erpnext/manufacturing/doctype/job_card/job_card.js](erpnext/manufacturing/doctype/job_card/job_card.js)
- [erpnext/manufacturing/doctype/job_card/job_card.json](erpnext/manufacturing/doctype/job_card/job_card.json)
- [erpnext/manufacturing/doctype/job_card/job_card.py](erpnext/manufacturing/doctype/job_card/job_card.py)
- [erpnext/manufacturing/doctype/job_card/test_job_card.py](erpnext/manufacturing/doctype/job_card/test_job_card.py)
- [erpnext/manufacturing/doctype/job_card_operation/job_card_operation.json](erpnext/manufacturing/doctype/job_card_operation/job_card_operation.json)
- [erpnext/manufacturing/doctype/job_card_time_log/job_card_time_log.json](erpnext/manufacturing/doctype/job_card_time_log/job_card_time_log.json)
- [erpnext/manufacturing/doctype/production_plan/services/reservation.py](erpnext/manufacturing/doctype/production_plan/services/reservation.py)
- [erpnext/manufacturing/doctype/work_order/mapper.py](erpnext/manufacturing/doctype/work_order/mapper.py)
- [erpnext/manufacturing/doctype/work_order/services/operations.py](erpnext/manufacturing/doctype/work_order/services/operations.py)
- [erpnext/manufacturing/doctype/work_order/services/required_items.py](erpnext/manufacturing/doctype/work_order/services/required_items.py)
- [erpnext/manufacturing/doctype/work_order/services/reservation.py](erpnext/manufacturing/doctype/work_order/services/reservation.py)
- [erpnext/manufacturing/doctype/work_order/services/status.py](erpnext/manufacturing/doctype/work_order/services/status.py)
- [erpnext/manufacturing/doctype/work_order/test_work_order.py](erpnext/manufacturing/doctype/work_order/test_work_order.py)
- [erpnext/manufacturing/doctype/work_order/work_order.js](erpnext/manufacturing/doctype/work_order/work_order.js)
- [erpnext/manufacturing/doctype/work_order/work_order.json](erpnext/manufacturing/doctype/work_order/work_order.json)
- [erpnext/manufacturing/doctype/work_order/work_order.py](erpnext/manufacturing/doctype/work_order/work_order.py)
- [erpnext/manufacturing/doctype/work_order_item/work_order_item.json](erpnext/manufacturing/doctype/work_order_item/work_order_item.json)
- [erpnext/manufacturing/doctype/work_order_item/work_order_item.py](erpnext/manufacturing/doctype/work_order_item/work_order_item.py)
- [erpnext/manufacturing/doctype/work_order_operation/work_order_operation.json](erpnext/manufacturing/doctype/work_order_operation/work_order_operation.json)
- [erpnext/manufacturing/doctype/work_order_operation/work_order_operation.py](erpnext/manufacturing/doctype/work_order_operation/work_order_operation.py)
- [erpnext/patches/v14_0/update_stock_uom_in_work_order_item.py](erpnext/patches/v14_0/update_stock_uom_in_work_order_item.py)
- [erpnext/patches/v16_0/set_output_qty_in_work_order_operations.py](erpnext/patches/v16_0/set_output_qty_in_work_order_operations.py)
- [erpnext/stock/doctype/stock_entry/services/disassemble.py](erpnext/stock/doctype/stock_entry/services/disassemble.py)
- [erpnext/stock/doctype/stock_entry/services/manufacturing.py](erpnext/stock/doctype/stock_entry/services/manufacturing.py)
- [erpnext/stock/doctype/stock_entry/services/material_transfer.py](erpnext/stock/doctype/stock_entry/services/material_transfer.py)
- [erpnext/stock/doctype/stock_entry/services/serial_batch.py](erpnext/stock/doctype/stock_entry/services/serial_batch.py)

</details>



The Manufacturing module manages production workflows from planning through execution. It handles Bill of Materials (BOMs) that define product recipes, Production Plans for demand aggregation, Work Orders for production tracking, and Job Cards for operation-level execution. This module integrates tightly with Inventory Management (see [Inventory Management](#5)) for material consumption and Stock Entry creation.

For asset-related manufacturing equipment, see [Asset Management](#8). For subcontracting workflows, this module creates Subcontracting Orders that are managed separately.

---

## Bill of Materials (BOM)

The `BOM` DocType defines the recipe for manufacturing or repacking items. It specifies raw materials, operations, and cost calculations required to produce a finished good.

### BOM Document Structure

The `BOM` class in [erpnext/manufacturing/doctype/bom/bom.py:127-198]() extends `WebsiteGenerator` and contains:

| Field Category | Key Fields | Purpose |
|---|---|---|
| Production Item | `item`, `quantity`, `uom` | Defines the finished good being manufactured [erpnext/manufacturing/doctype/bom/bom.py:167-194]() |
| Materials | `items` (BOM Item table) | Raw materials with quantities, rates, and sub-assembly BOMs [erpnext/manufacturing/doctype/bom/bom.py:169]() |
| Operations | `operations` (BOM Operation table), `with_operations` | Manufacturing operations and routing [erpnext/manufacturing/doctype/bom/bom.py:170-198]() |
| Costing | `raw_material_cost`, `operating_cost`, `total_cost` | Cost breakdown in base and selected currency [erpnext/manufacturing/doctype/bom/bom.py:144-181]() |
| Explosion | `exploded_items` (BOM Explosion Item table) | Flattened view of all materials including sub-assemblies [erpnext/manufacturing/doctype/bom/bom.py:159]() |
| Configuration | `is_active`, `is_default`, `is_phantom_bom` | BOM status and behavior flags [erpnext/manufacturing/doctype/bom/bom.py:164-166]() |

**BOM Tree Representation**

The `BOMTree` class [erpnext/manufacturing/doctype/bom/bom.py:53-124]() provides a full tree representation of a BOM hierarchy:

```mermaid
graph TD
    BOMTree["BOMTree Class"]
    BOMTree --> Properties["Properties:<br/>name: str<br/>item_code: str<br/>is_bom: bool<br/>qty: float<br/>exploded_qty: float<br/>child_items: list[BOMTree]"]
    BOMTree --> Methods["Methods:<br/>__create_tree()<br/>level_order_traversal()"]
    
    Properties --> TreeStructure["Tree Structure"]
    TreeStructure --> RootBOM["Root BOM<br/>(FG Item)"]
    RootBOM --> SubAssy1["Sub-Assembly 1<br/>(has BOM)"]
    RootBOM --> SubAssy2["Sub-Assembly 2<br/>(has BOM)"]
    RootBOM --> RawItem["Raw Item<br/>(no BOM)"]
    SubAssy1 --> RawItem1["Raw Item A"]
    SubAssy1 --> RawItem2["Raw Item B"]
    SubAssy2 --> RawItem3["Raw Item C"]
    
    Methods --> Traversal["level_order_traversal()<br/>Returns: flat list of nodes"]
```

For details on BOM structure and explosion logic, see [Bill of Materials (BOM)](#6.1).

**Sources:** [erpnext/manufacturing/doctype/bom/bom.py:53-124](), [erpnext/manufacturing/doctype/bom/bom.py:127-198]()

---

## Work Orders and Production

The `WorkOrder` DocType [erpnext/manufacturing/doctype/work_order/work_order.py:94-180]() drives manufacturing execution. It specifies what to produce, tracks material transfers, and manages production completion.

### Work Order Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Submitted: "on_submit()"
    
    Submitted --> NotStarted: "status='Not Started'"
    NotStarted --> StockReserved: "status='Stock Reserved'"
    NotStarted --> StockPartiallyReserved: "status='Stock Partially Reserved'"
    
    StockReserved --> InProcess: "status='In Process'"
    StockPartiallyReserved --> InProcess
    NotStarted --> InProcess: "status='In Process'"
    
    InProcess --> Completed: "status='Completed'"
    InProcess --> Stopped: "status='Stopped'"
    Stopped --> InProcess
    
    Completed --> Closed: "status='Closed'"
    InProcess --> Closed: "status='Closed'"
    
    Submitted --> Cancelled: "on_cancel()"
```

The `WorkOrder` status transitions are managed by the `StatusService` [erpnext/manufacturing/doctype/work_order/services/status.py]() and standard Frappe document lifecycle. Statuses are defined as literals in the `WorkOrder` class [erpnext/manufacturing/doctype/work_order/work_order.py:158-170]().

For details on status transitions and material planning, see [Work Orders and Production](#6.2).

**Sources:** [erpnext/manufacturing/doctype/work_order/work_order.py:94-180](), [erpnext/manufacturing/doctype/work_order/work_order.py:158-170]()

---

## Production Planning

The `ProductionPlan` DocType [erpnext/manufacturing/doctype/production_plan/production_plan.py:54-129]() aggregates manufacturing demand from Sales Orders or Material Requests and creates Work Orders and Material Requests.

### Production Plan Document Flow

```mermaid
flowchart TD
    Start["ProductionPlan (DocType)"]
    Start --> Source["get_items_from (Literal)"]
    
    Source -->|Sales Order| SalesOrders["sales_orders (ProductionPlanSalesOrder)"]
    Source -->|Material Request| MaterialRequests["material_requests (ProductionPlanMaterialRequest)"]
    
    SalesOrders --> POItems["po_items (ProductionPlanItem)"]
    MaterialRequests --> POItems
    
    POItems --> SubAssy["sub_assembly_items (ProductionPlanSubAssemblyItem)"]
    POItems --> MRItems["mr_items (MaterialRequestPlanItem)"]
    
    POItems --> MakeWO["make_work_order()"]
    MRItems --> MakeMR["make_material_request()"]
    
    MakeWO --> WO["Work Order (DocType)"]
    MakeMR --> MR["Material Request (DocType)"]
```

The `ProductionPlan` aggregates data using various services, such as `SalesOrderSourcingService` and `WorkOrderCreationService` [erpnext/manufacturing/doctype/production_plan/services/work_order_quantities.py:25-33]().

For details on demand aggregation and material request generation, see [Production Planning](#6.3).

**Sources:** [erpnext/manufacturing/doctype/production_plan/services/work_order_quantities.py:25-33]()

---

## Job Cards and Operations Tracking

The `JobCard` DocType [erpnext/manufacturing/doctype/job_card/job_card.py:72-160]() tracks individual operations from Work Orders. Each operation in a Work Order can have one or more Job Cards for execution.

### Job Card Structure and Time Logging

Job Cards use `time_logs` [erpnext/manufacturing/doctype/job_card/job_card.py:149]() to track actual time spent by employees on specific operations.

```mermaid
classDiagram
    class JobCard {
        +work_order: Link
        +operation: Link
        +workstation: Link
        +for_quantity: Float
        +time_logs: Table~JobCardTimeLog~
        +status: Select
        +set_status()
        +validate_time_logs()
    }
    
    class JobCardTimeLog {
        +from_time: Datetime
        +to_time: Datetime
        +time_in_mins: Float
        +completed_qty: Float
        +employee: Link
    }
    
    JobCard --> JobCardTimeLog : "time_logs"
```

For details on workstation capacity management and time logging, see [Job Cards and Operations Tracking](#6.4).

**Sources:** [erpnext/manufacturing/doctype/job_card/job_card.py:72-160](), [erpnext/manufacturing/doctype/job_card/job_card.py:149]()

---

## Manufacturing Stock Entries

Manufacturing workflows create specific Stock Entry types for material movement and consumption.

### Stock Entry Types for Manufacturing

The module supports several manufacturing-specific purposes:
- **Material Transfer for Manufacture**: Move raw materials to WIP warehouse.
- **Material Consumption for Manufacture**: Explicitly consume materials.
- **Manufacture**: Consume raw materials and produce finished goods (Backflushing).
- **Disassemble**: Break down finished goods into components.

The `BaseManufactureStockEntry` class [erpnext/stock/doctype/stock_entry/services/manufacturing.py:39-59]() provides common logic for setting default warehouses for raw materials (`s_warehouse`) and finished goods (`t_warehouse`). The `add_finished_goods` method [erpnext/stock/doctype/stock_entry/services/manufacturing.py:142-178]() handles the creation of finished good items in the Stock Entry, including serial and batch number assignment if configured.

```mermaid
classDiagram
    class StockEntry {
        +purpose: Literal
        +work_order: Link
        +bom_no: Link
        +items: Table~StockEntryDetail~
        +from_warehouse: Link
        +to_warehouse: Link
        +submit()
        +cancel()
    }

    class BaseManufactureStockEntry {
        +set_default_warehouse()
        +validate_warehouse()
        +validate_raw_materials_exists()
        +add_secondary_items()
        +set_process_loss_qty()
        +add_finished_goods()
        +set_serial_nos_for_finished_good()
    }
    
    class ManufactureStockEntryService {
        +process()
    }
    class MaterialConsumptionForManufactureService {
        +process()
    }
    class MaterialTransferForManufactureService {
        +process()
    }
    class DisassembleService {
        +process()
    }

    BaseManufactureStockEntry <|-- ManufactureStockEntryService
    BaseManufactureStockEntry <|-- MaterialConsumptionForManufactureService
    BaseManufactureStockEntry <|-- MaterialTransferForManufactureService
    BaseManufactureStockEntry <|-- DisassembleService

    StockEntry "1" -- "1" ManufactureStockEntryService : purpose="Manufacture"
    StockEntry "1" -- "1" MaterialConsumptionForManufactureService : purpose="Material Consumption for Manufacture"
    StockEntry "1" -- "1" MaterialTransferForManufactureService : purpose="Material Transfer for Manufacture"
    StockEntry "1" -- "1" DisassembleService : purpose="Disassemble"

    note on StockEntry::purpose
        The `purpose` field determines
        which handler class is used.
    end note
```

For details on backflushing and disassembly logic, see [Manufacturing Stock Entries](#6.5).

**Sources:** [erpnext/stock/doctype/stock_entry/services/manufacturing.py:39-59](), [erpnext/stock/doctype/stock_entry/services/manufacturing.py:142-178]()

---

## BOM Updates and Versioning

The system provides tools for managing BOM updates and versions. The `BOM Update Tool` allows for batch updates to BOM costs. The `BOM Update Log` tracks changes made to BOMs over time.

For details on BOM versioning and cost updates, see [BOM Updates and Versioning](#6.6).

**Sources:** [erpnext/manufacturing/doctype/bom_update_log/test_bom_update_log.py:17-18]()

---

## Manufacturing Configuration

The `Manufacturing Settings` DocType configures module-wide behavior, which is loaded into controllers during runtime (e.g., in `WorkOrder.onload`) [erpnext/manufacturing/doctype/work_order/work_order.py:200-208]():

- **Material Consumption**: If enabled, allows tracking explicit material consumption.
- **Backflush Raw Materials Based On**: Determines if consumption is based on the `BOM` or `Material Transferred for Manufacture`.
- **Overproduction Percentage**: Configures the `overproduction_percentage_for_work_order` to allow producing more than the original planned quantity.

**Sources:** [erpnext/manufacturing/doctype/work_order/work_order.py:200-208](), [erpnext/manufacturing/doctype/work_order/test_work_order.py:109-111]()

---

