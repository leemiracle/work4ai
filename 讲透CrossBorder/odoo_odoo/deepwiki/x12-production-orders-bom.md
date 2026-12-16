<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Production Orders & BoM · fetched 2026-11-17 -->

# Production Orders & BoM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/mrp/__init__.py](addons/mrp/__init__.py)
- [addons/mrp/__manifest__.py](addons/mrp/__manifest__.py)
- [addons/mrp/models/mrp_bom.py](addons/mrp/models/mrp_bom.py)
- [addons/mrp/models/mrp_production.py](addons/mrp/models/mrp_production.py)
- [addons/mrp/models/mrp_workorder.py](addons/mrp/models/mrp_workorder.py)
- [addons/mrp/models/stock_move.py](addons/mrp/models/stock_move.py)
- [addons/mrp/models/stock_move_line.py](addons/mrp/models/stock_move_line.py)
- [addons/mrp/models/stock_package.py](addons/mrp/models/stock_package.py)
- [addons/mrp/models/stock_package_history.py](addons/mrp/models/stock_package_history.py)
- [addons/mrp/models/stock_rule.py](addons/mrp/models/stock_rule.py)
- [addons/mrp/report/mrp_production_templates.xml](addons/mrp/report/mrp_production_templates.xml)
- [addons/mrp/report/mrp_report_views_main.xml](addons/mrp/report/mrp_report_views_main.xml)
- [addons/mrp/static/src/scss/mrp_report_bom_structure.scss](addons/mrp/static/src/scss/mrp_report_bom_structure.scss)
- [addons/mrp/static/src/scss/mrp_report_mo.scss](addons/mrp/static/src/scss/mrp_report_mo.scss)
- [addons/mrp/static/src/widgets/stock_pick_from.js](addons/mrp/static/src/widgets/stock_pick_from.js)
- [addons/mrp/static/tests/tours/mrp_mo_operation_mobile.js](addons/mrp/static/tests/tours/mrp_mo_operation_mobile.js)
- [addons/mrp/tests/common.py](addons/mrp/tests/common.py)
- [addons/mrp/tests/test_backorder.py](addons/mrp/tests/test_backorder.py)
- [addons/mrp/tests/test_bom.py](addons/mrp/tests/test_bom.py)
- [addons/mrp/tests/test_byproduct.py](addons/mrp/tests/test_byproduct.py)
- [addons/mrp/tests/test_cancel_mo.py](addons/mrp/tests/test_cancel_mo.py)
- [addons/mrp/tests/test_consume_component.py](addons/mrp/tests/test_consume_component.py)
- [addons/mrp/tests/test_manual_consumption.py](addons/mrp/tests/test_manual_consumption.py)
- [addons/mrp/tests/test_order.py](addons/mrp/tests/test_order.py)
- [addons/mrp/tests/test_procurement.py](addons/mrp/tests/test_procurement.py)
- [addons/mrp/tests/test_replenish.py](addons/mrp/tests/test_replenish.py)
- [addons/mrp/tests/test_workorder.py](addons/mrp/tests/test_workorder.py)
- [addons/mrp/views/mrp_bom_views.xml](addons/mrp/views/mrp_bom_views.xml)
- [addons/mrp/views/mrp_production_views.xml](addons/mrp/views/mrp_production_views.xml)
- [addons/mrp/views/mrp_workcenter_views.xml](addons/mrp/views/mrp_workcenter_views.xml)
- [addons/mrp/views/mrp_workorder_views.xml](addons/mrp/views/mrp_workorder_views.xml)
- [addons/mrp/wizard/change_production_qty.py](addons/mrp/wizard/change_production_qty.py)
- [addons/mrp/wizard/mrp_production_serial_numbers.py](addons/mrp/wizard/mrp_production_serial_numbers.py)
- [addons/mrp/wizard/mrp_production_serial_numbers.xml](addons/mrp/wizard/mrp_production_serial_numbers.xml)
- [addons/mrp/wizard/product_replenish.py](addons/mrp/wizard/product_replenish.py)
- [addons/mrp/wizard/stock_replenishment_info.xml](addons/mrp/wizard/stock_replenishment_info.xml)
- [addons/mrp_repair/tests/test_mrp_repair_flow.py](addons/mrp_repair/tests/test_mrp_repair_flow.py)
- [addons/mrp_subcontracting_purchase/models/stock_rule.py](addons/mrp_subcontracting_purchase/models/stock_rule.py)
- [addons/product/data/product_supplierinfo_demo.xml](addons/product/data/product_supplierinfo_demo.xml)
- [addons/project_mrp_account/models/mrp_production.py](addons/project_mrp_account/models/mrp_production.py)
- [addons/project_mrp_account/tests/test_analytic_account.py](addons/project_mrp_account/tests/test_analytic_account.py)
- [addons/purchase/data/purchase_demo.xml](addons/purchase/data/purchase_demo.xml)
- [addons/purchase_mrp/views/mrp_bom_views.xml](addons/purchase_mrp/views/mrp_bom_views.xml)
- [addons/purchase_repair/tests/test_repair_purchase_flow.py](addons/purchase_repair/tests/test_repair_purchase_flow.py)
- [addons/purchase_stock/data/purchase_stock_demo.xml](addons/purchase_stock/data/purchase_stock_demo.xml)
- [addons/purchase_stock/models/stock_rule.py](addons/purchase_stock/models/stock_rule.py)
- [addons/purchase_stock/tests/common.py](addons/purchase_stock/tests/common.py)
- [addons/purchase_stock/tests/test_move_cancel_propagation.py](addons/purchase_stock/tests/test_move_cancel_propagation.py)
- [addons/purchase_stock/tests/test_old_rules.py](addons/purchase_stock/tests/test_old_rules.py)
- [addons/purchase_stock/tests/test_purchase_lead_time.py](addons/purchase_stock/tests/test_purchase_lead_time.py)
- [addons/purchase_stock/tests/test_reordering_rule.py](addons/purchase_stock/tests/test_reordering_rule.py)
- [addons/purchase_stock/tests/test_replenish_wizard.py](addons/purchase_stock/tests/test_replenish_wizard.py)
- [addons/purchase_stock/tests/test_supplier.py](addons/purchase_stock/tests/test_supplier.py)
- [addons/repair/views/repair_views.xml](addons/repair/views/repair_views.xml)
- [addons/sale_mrp/models/mrp_bom.py](addons/sale_mrp/models/mrp_bom.py)
- [addons/sale_mrp/tests/test_sale_mrp_flow.py](addons/sale_mrp/tests/test_sale_mrp_flow.py)
- [addons/sale_stock/__manifest__.py](addons/sale_stock/__manifest__.py)
- [addons/sale_stock/wizard/__init__.py](addons/sale_stock/wizard/__init__.py)
- [addons/sale_stock/wizard/stock_replenishment_info.py](addons/sale_stock/wizard/stock_replenishment_info.py)
- [addons/sale_stock/wizard/stock_replenishment_info.xml](addons/sale_stock/wizard/stock_replenishment_info.xml)
- [addons/stock/__manifest__.py](addons/stock/__manifest__.py)
- [addons/stock/data/mail_message_subtype_data.xml](addons/stock/data/mail_message_subtype_data.xml)
- [addons/stock/data/stock_demo2.xml](addons/stock/data/stock_demo2.xml)
- [addons/stock/data/stock_orderpoint_demo.xml](addons/stock/data/stock_orderpoint_demo.xml)
- [addons/stock/models/stock_orderpoint.py](addons/stock/models/stock_orderpoint.py)
- [addons/stock/models/stock_rule.py](addons/stock/models/stock_rule.py)
- [addons/stock/security/ir.access.csv](addons/stock/security/ir.access.csv)
- [addons/stock/static/src/scss/report_stock_reception_labels.scss](addons/stock/static/src/scss/report_stock_reception_labels.scss)
- [addons/stock/static/src/scss/stock_replenishment_info.scss](addons/stock/static/src/scss/stock_replenishment_info.scss)
- [addons/stock/static/src/views/stock_orderpoint_list_controller.js](addons/stock/static/src/views/stock_orderpoint_list_controller.js)
- [addons/stock/static/src/views/stock_orderpoint_list_view.xml](addons/stock/static/src/views/stock_orderpoint_list_view.xml)
- [addons/stock/static/src/widgets/json_widget.js](addons/stock/static/src/widgets/json_widget.js)
- [addons/stock/static/src/widgets/json_widget.xml](addons/stock/static/src/widgets/json_widget.xml)
- [addons/stock/tests/test_proc_rule.py](addons/stock/tests/test_proc_rule.py)
- [addons/stock/tests/test_replenish.py](addons/stock/tests/test_replenish.py)
- [addons/stock/tests/test_stock_return_picking.py](addons/stock/tests/test_stock_return_picking.py)
- [addons/stock/views/stock_picking_views.xml](addons/stock/views/stock_picking_views.xml)
- [addons/stock/wizard/__init__.py](addons/stock/wizard/__init__.py)
- [addons/stock/wizard/product_replenish.py](addons/stock/wizard/product_replenish.py)
- [addons/stock/wizard/stock_orderpoint_suggest.py](addons/stock/wizard/stock_orderpoint_suggest.py)
- [addons/stock/wizard/stock_orderpoint_suggest.xml](addons/stock/wizard/stock_orderpoint_suggest.xml)
- [addons/stock/wizard/stock_replenishment_info.py](addons/stock/wizard/stock_replenishment_info.py)
- [addons/stock/wizard/stock_replenishment_info.xml](addons/stock/wizard/stock_replenishment_info.xml)
- [addons/stock/wizard/stock_zero_demand_confirmation.py](addons/stock/wizard/stock_zero_demand_confirmation.py)
- [addons/stock/wizard/stock_zero_demand_confirmation_views.xml](addons/stock/wizard/stock_zero_demand_confirmation_views.xml)
- [addons/web/tests/test_domain.py](addons/web/tests/test_domain.py)
- [addons/website_sale_stock/data/website_sale_stock_demo.xml](addons/website_sale_stock/data/website_sale_stock_demo.xml)
- [odoo/addons/test_base/models/test_orm.py](odoo/addons/test_base/models/test_orm.py)
- [odoo/addons/test_base/tests/test_orm/test_domain.py](odoo/addons/test_base/tests/test_orm/test_domain.py)
- [odoo/addons/test_base/tests/test_orm/test_views.py](odoo/addons/test_base/tests/test_orm/test_views.py)
- [odoo/orm/domains.py](odoo/orm/domains.py)

</details>



This page documents the core technical architecture of the Manufacturing Resource Planning (MRP) system in Odoo. It covers the definition of Bills of Materials (BoM), the lifecycle of Production Orders, Work Order management within Work Centers, and related processes such as backorders, unbuild orders, and replenishment via MRP.

---

## Core Models & Data Structure

The MRP system is built around four primary models that define what to make, how to make it, and the execution of the manufacturing process.

| Model                | Technical Name   | Description                                                                      |
|----------------------|------------------|----------------------------------------------------------------------------------|
| **Manufacturing Order** | `mrp.production` | The central document representing a request to produce a specific product quantity. |
| **Bill of Materials**  | `mrp.bom`        | The recipe/blueprint defining components (`mrp.bom.line`), by-products, and operations. |
| **Work Order**         | `mrp.workorder`  | An individual production step performed at a Work Center.                        |
| **Work Center**        | `mrp.workcenter` | The physical or logical location where Work Orders are executed, with defined capacity and costs. |

---

### Bill of Materials (BoM)

The `mrp.bom` model defines how to assemble finished products from components. It supports two BoM types:

- **Normal:** A classic manufacturing BoM for production.
- **Phantom (Kit):** A virtual BoM used to decompose kits into components during transfer or manufacturing.

Key fields:
- `product_tmpl_id`: The product template to manufacture.
- `bom_line_ids`: The components of the BoM.
- `operation_ids`: The routing operations related to the BoM.
- `product_qty`: The quantity of finished product the BoM is designed to produce.
- `type`: `normal` or `phantom`.

BoMs incorporate variant handling via the relation to product template attribute values, controlling BoM applicability to product variants.

The critical technical method is the BoM explosion (`explode`), which recursively computes components needed for a requested quantity. It respects phantom BoMs by flattening them into their components, ensuring accurate component requirements during manufacturing. This recursive explosion accounts for quantities, rounding, and variant filters on BoM lines and operations.

```mermaid
flowchart TD
    Bom["mrp.bom"]
    BomLine["mrp.bom.line"]
    ProductTemplate["product.template"]
    Operation["mrp.routing.workcenter"]
    Byproduct["mrp.bom.byproduct"]

    Bom --> "bom_line_ids" --> BomLine
    Bom --> "product_tmpl_id" --> ProductTemplate
    Bom --> "operation_ids" --> Operation
    Bom --> "byproduct_ids" --> Byproduct
```

**Sources:** [addons/mrp/models/mrp_bom.py:12-90](), [addons/mrp/tests/test_bom.py:37-159]().

---

### Manufacturing Order (MO)

The `mrp.production` model represents a production order to manufacture a quantity of a product, linking BoMs, stock moves, and work orders.

Key characteristics:

- Starts in `draft` state, then confirmed to `confirmed` state by `action_confirm()`.
- Maintains fields for product, quantity, unit of measure, locations, and picking types.
- Manages related `stock.move` records for raw material consumption (`move_raw_ids`) and finished goods production (`move_finished_ids`).
- Supports variant attribute filtering for the product being manufactured.
- Links into `mrp.production.group` records that associate related production orders, especially for handling backorders.

```mermaid
flowchart LR
    MrpProduction["mrp.production"]
    MrpProductionGroup["mrp.production.group"]
    StockMoveRaw["stock.move (raw_material_production_id)"]
    StockMoveFinished["stock.move (production_id)"]
    ProductProduct["product.product"]
    Location["stock.location"]
    PickingType["stock.picking.type"]

    MrpProduction -- "production_group_id" --> MrpProductionGroup
    MrpProduction -- "move_raw_ids" --> StockMoveRaw
    MrpProduction -- "move_finished_ids" --> StockMoveFinished
    MrpProduction -- "product_id" --> ProductProduct
    MrpProduction -- "location_src_id" --> Location
    MrpProduction -- "location_dest_id" --> Location
    MrpProduction -- "picking_type_id" --> PickingType
```

**Sources:** [addons/mrp/models/mrp_production.py:38-145](), [addons/mrp/models/stock_move.py:9-129](), [addons/mrp/models/mrp_production.py:24-35]().

---

### Work Order & Work Center

The `mrp.workorder` model represents an atomic production operation tied to a work center (`mrp.workcenter`). Work Orders coordinate the execution of production steps specified by BoM operations.

Key data points:

- Ordered by planned start date and sequence.
- Tracks state (`draft`, `ready`, `progress`, `done`, `cancel`).
- Records quantities to produce (`qty_producing`), quantities produced (`qty_produced`), and remaining quantities (`qty_remaining`).
- Stores expected and actual durations.
- Contains links to related stock moves for components and finished products.
- Tied to `mrp.production` via `production_id` for context.

The `mrp.workcenter` model defines the physical or logical workspace with attributes like capacity, working hours, and costing.

```mermaid
flowchart TB
    MrpWorkorder["mrp.workorder"]
    MrpWorkcenter["mrp.workcenter"]
    MrpProduction["mrp.production"]
    StockMoveRaw["stock.move (workorder_id)"]
    StockMoveFinished["stock.move (workorder_id)"]

    MrpWorkorder -- "workcenter_id" --> MrpWorkcenter
    MrpWorkorder -- "production_id" --> MrpProduction
    MrpWorkorder -- "move_raw_ids" --> StockMoveRaw
    MrpWorkorder -- "move_finished_ids" --> StockMoveFinished
```

**Sources:** [addons/mrp/models/mrp_workorder.py:15-125](), [addons/mrp/models/mrp_production.py:38-145]().

---

## Production Lifecycle & State Machine

The production process follows a defined state machine to guarantee inventory management correctness and traceability.

### Manufacturing Order State Transitions

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        draft["state = 'draft'"]
        confirmed["state = 'confirmed'"]
        progress["state = 'progress'"]
        to_close["state = 'to_close'"]
        done["state = 'done'"]
        cancel["state = 'cancel'"]

        confirm["action_confirm()"]
        assign["action_assign()"]
        produce_partial["button_mark_done() (partial)"]
        produce_full["button_mark_done() (full)"]
        cancel_action["action_cancel()"]
    end

    draft -->|confirm| confirmed
    confirmed -->|assign| confirmed
    confirmed -->|produce_partial| progress
    progress -->|produce_full| to_close
    to_close --> done
    draft -->|cancel| cancel
    confirmed -->|cancel| cancel
```

This workflow shows:

- **Draft:** Initial creation of MO.
- **Confirmed:** MO confirmed and ready for material reservation.
- **Progress:** Partial production has started.
- **To Close:** Produced full quantity but final operations remaining.
- **Done:** MO completed fully.
- **Cancel:** MO cancelled.

**Sources:** [addons/mrp/models/mrp_production.py:38-145](), [addons/mrp/tests/test_order.py:82-144]().

---

## Backorders in Production

When production completes with less quantity than initially planned, backorders handle the difference:

- The original MO is split.
- The remaining quantity spawns a new MO linked by `mrp.production.group`.
- The new MO has an incremented `backorder_sequence` as a versioning counter.
- Consumption discrepancies detected in `_get_consumption_issues()` require user acknowledgment.
- Behavior of consumption issues is controlled by BoM `consumption` field (`flexible`, `warning`, `strict`).

```mermaid
flowchart LR
    mo_original["mrp.production Original MO"]
    backorder_group["mrp.production.group"]
    mo_backorder["mrp.production Backorder MO"]

    mo_original -->|belongs to| backorder_group
    mo_backorder -->|belongs to| backorder_group
    mo_original -->|backorder_sequence increment| mo_backorder
```

Mechanism is triggered via `button_mark_done` in `mrp.production`.

**Sources:** [addons/mrp/models/mrp_production.py:80-90](), [addons/mrp/tests/test_order.py:108-116](), [addons/mrp/models/mrp_production.py:24-35]().

---

## Inventory Integration: Stock Moves & BoM

The MRP module extends the `stock.move` model with production-specific fields and logic to link moves with manufacturing orders:

- `production_id`: The MO producing finished products.
- `raw_material_production_id`: The MO consuming components.
- `unit_factor`: Ratio for component quantity per unit of finished product.
- `bom_line_id`: The BoM line generating this move.
- `workorder_id`: The work order triggering the move.
- Locations (`location_id` / `location_dest_id`) depend on move type (consume or produce).
- `consume_unbuild_id` and `unbuild_id` handle related unbuild operations.

```mermaid
flowchart LR
    StockMove["stock.move"]
    MrpProduction["mrp.production"]
    MrpBomLine["mrp.bom.line"]
    MrpWorkorder["mrp.workorder"]
    MrpUnbuild["mrp.unbuild"]
    Location["stock.location"]

    StockMove -- "production_id" --> MrpProduction
    StockMove -- "raw_material_production_id" --> MrpProduction
    StockMove -- "bom_line_id" --> MrpBomLine
    StockMove -- "workorder_id" --> MrpWorkorder
    StockMove -- "unbuild_id & consume_unbuild_id" --> MrpUnbuild
    StockMove -- "location_id & location_dest_id" --> Location
```

**Sources:** [addons/mrp/models/stock_move.py:9-129](), [addons/mrp/models/mrp_production.py:38-145]().

---

## Unbuild Orders

Unbuild orders (modeled by `mrp.unbuild`) allow reversing the production by disassembling a finished product back into components.

- Optionally linked to an MO (`mo_id`) to ensure exact reversal.
- Without an MO, it estimates via BoM.
- `action_unbuild()` method manages stock moves to consume the finished product and produce components back into inventory.
- Accounting reverses the cost of the original manufacturing.

This process enables returns, refurbishing, or recycling workflows in the manufacturing system.

**Sources:** (Not fully shown in provided files, referenced in tests and related modules).

---

## Replenishment & Procurement Integration

MRP replenishment is integrated with Odoo's procurement and stock rules infrastructure:

- The `stock.rule` model contains the procurement and replenishment rules.
- For `manufacture` rules, if a product's replenishment is triggered, a new `mrp.production` order is automatically created.
- The `_run_manufacture()` method orchestrates manufacturing order creation from stock rules.
- BoM batch size constraints are considered to define appropriate MO quantities.
- The `_prepare_mo_vals()` strategy method prepares MO values for procurement.
- The system supports Make-To-Order (MTO) workflows where component procurement triggers child MOs or purchase orders.

This tight integration enables automatic replenishment of manufactured products triggered by demand signals like sales orders or stock minimum rules.

**Sources:** [addons/mrp/models/stock_rule.py:12-130](), [addons/mrp/tests/test_procurement.py:10-185](), [addons/mrp/models/mrp_bom.py:80-90]().

---

# Summary Mermaid Diagrams Linking Natural Language Concepts to Code Entities

## Concept: Manufacturing Order Lifecycle

```mermaid
graph LR
    MO["Manufacturing Order"]
    BoM["Bill of Materials"]
    StockMoveRaw["Stock Moves (Components)"]
    StockMoveFinished["Stock Moves (Finished)"]
    WorkOrder["Work Orders"]
    WorkCenter["Work Centers"]
    ProdGroup["Production Group (backorders)"]

    MO --> BoM
    MO --> StockMoveRaw
    MO --> StockMoveFinished
    MO --> WorkOrder
    WorkOrder --> WorkCenter
    MO --> ProdGroup
```

## Concept: MRP & Stock Move Relationship

```mermaid
flowchart LR
    ProductionOrder["mrp.production"]
    RawMaterialMove["stock.move (raw_material_production_id)"]
    FinishedMove["stock.move (production_id)"]
    BOMLine["mrp.bom.line"]
    WorkOrder["mrp.workorder"]
    UnbuildOrder["mrp.unbuild"]

    ProductionOrder --> RawMaterialMove
    ProductionOrder --> FinishedMove

    RawMaterialMove --- BOMLine
    FinishedMove --- BOMLine

    RawMaterialMove --> WorkOrder
    FinishedMove --> WorkOrder

    RawMaterialMove --> UnbuildOrder
    FinishedMove --> UnbuildOrder
```

---

# References

- Bill of Materials - `addons/mrp/models/mrp_bom.py` [1-90]()
- Manufacturing Order - `addons/mrp/models/mrp_production.py` [38-145]()
- Work Order - `addons/mrp/models/mrp_workorder.py` [15-125]()
- Stock Move extensions for MRP - `addons/mrp/models/stock_move.py` [9-129]()
- Manufacturing Order Tests with Backorder handling - `addons/mrp/tests/test_order.py` [26-144]()
- BoM Explosion Tests - `addons/mrp/tests/test_bom.py` [37-159]()
- Stock Rule & Procurement integration - `addons/mrp/models/stock_rule.py` [12-130]()

This completes the full technical overview of production orders and bills of materials in Odoo's MRP module.

---

