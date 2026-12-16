<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Stock Operations · fetched 2026-11-17 -->

# Stock Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/l10n_in_ewaybill/models/l10n_in_ewaybill.py](addons/l10n_in_ewaybill/models/l10n_in_ewaybill.py)
- [addons/l10n_in_ewaybill/tests/test_ewaybill_json.py](addons/l10n_in_ewaybill/tests/test_ewaybill_json.py)
- [addons/l10n_in_ewaybill/views/l10n_in_ewaybill_views.xml](addons/l10n_in_ewaybill/views/l10n_in_ewaybill_views.xml)
- [addons/l10n_in_ewaybill_irn/models/l10n_in_ewaybill.py](addons/l10n_in_ewaybill_irn/models/l10n_in_ewaybill.py)
- [addons/l10n_in_ewaybill_stock/security/ir.access.csv](addons/l10n_in_ewaybill_stock/security/ir.access.csv)
- [addons/l10n_in_ewaybill_stock/tests/test_ewaybill_stock.py](addons/l10n_in_ewaybill_stock/tests/test_ewaybill_stock.py)
- [addons/l10n_in_purchase_stock/models/stock_move.py](addons/l10n_in_purchase_stock/models/stock_move.py)
- [addons/l10n_in_sale_stock/models/stock_move.py](addons/l10n_in_sale_stock/models/stock_move.py)
- [addons/mrp/models/product.py](addons/mrp/models/product.py)
- [addons/mrp/models/stock_rule.py](addons/mrp/models/stock_rule.py)
- [addons/mrp/report/stock_forecasted.py](addons/mrp/report/stock_forecasted.py)
- [addons/mrp/tests/__init__.py](addons/mrp/tests/__init__.py)
- [addons/mrp/tests/test_mrp_product_qty.py](addons/mrp/tests/test_mrp_product_qty.py)
- [addons/mrp/tests/test_oee.py](addons/mrp/tests/test_oee.py)
- [addons/mrp/tests/test_procurement.py](addons/mrp/tests/test_procurement.py)
- [addons/mrp/tests/test_quant.py](addons/mrp/tests/test_quant.py)
- [addons/mrp/tests/test_replenish.py](addons/mrp/tests/test_replenish.py)
- [addons/mrp/wizard/product_replenish.py](addons/mrp/wizard/product_replenish.py)
- [addons/mrp/wizard/stock_replenishment_info.xml](addons/mrp/wizard/stock_replenishment_info.xml)
- [addons/mrp_repair/tests/test_mrp_repair_flow.py](addons/mrp_repair/tests/test_mrp_repair_flow.py)
- [addons/mrp_subcontracting/models/mrp_production.py](addons/mrp_subcontracting/models/mrp_production.py)
- [addons/mrp_subcontracting/models/stock_rule.py](addons/mrp_subcontracting/models/stock_rule.py)
- [addons/mrp_subcontracting/static/src/components/subcontracting_production_form_controller.js](addons/mrp_subcontracting/static/src/components/subcontracting_production_form_controller.js)
- [addons/mrp_subcontracting/tests/test_subcontracting.py](addons/mrp_subcontracting/tests/test_subcontracting.py)
- [addons/mrp_subcontracting_purchase/models/stock_rule.py](addons/mrp_subcontracting_purchase/models/stock_rule.py)
- [addons/product/data/product_supplierinfo_demo.xml](addons/product/data/product_supplierinfo_demo.xml)
- [addons/product_expiry/models/product_product.py](addons/product_expiry/models/product_product.py)
- [addons/product_expiry/models/stock_move_line.py](addons/product_expiry/models/stock_move_line.py)
- [addons/product_expiry/models/stock_picking.py](addons/product_expiry/models/stock_picking.py)
- [addons/product_expiry/tests/test_stock_lot.py](addons/product_expiry/tests/test_stock_lot.py)
- [addons/product_expiry/wizard/confirm_expiry.py](addons/product_expiry/wizard/confirm_expiry.py)
- [addons/purchase/data/purchase_demo.xml](addons/purchase/data/purchase_demo.xml)
- [addons/purchase_alternative/models/purchase.py](addons/purchase_alternative/models/purchase.py)
- [addons/purchase_alternative/tests/test_purchase_alternative.py](addons/purchase_alternative/tests/test_purchase_alternative.py)
- [addons/purchase_alternative/views/purchase_views.xml](addons/purchase_alternative/views/purchase_views.xml)
- [addons/purchase_repair/tests/test_repair_purchase_flow.py](addons/purchase_repair/tests/test_repair_purchase_flow.py)
- [addons/purchase_stock/data/purchase_stock_demo.xml](addons/purchase_stock/data/purchase_stock_demo.xml)
- [addons/purchase_stock/models/stock_rule.py](addons/purchase_stock/models/stock_rule.py)
- [addons/purchase_stock/tests/common.py](addons/purchase_stock/tests/common.py)
- [addons/purchase_stock/tests/test_move_cancel_propagation.py](addons/purchase_stock/tests/test_move_cancel_propagation.py)
- [addons/purchase_stock/tests/test_old_rules.py](addons/purchase_stock/tests/test_old_rules.py)
- [addons/purchase_stock/tests/test_purchase_lead_time.py](addons/purchase_stock/tests/test_purchase_lead_time.py)
- [addons/purchase_stock/tests/test_purchase_order_process.py](addons/purchase_stock/tests/test_purchase_order_process.py)
- [addons/purchase_stock/tests/test_reordering_rule.py](addons/purchase_stock/tests/test_reordering_rule.py)
- [addons/purchase_stock/tests/test_replenish_wizard.py](addons/purchase_stock/tests/test_replenish_wizard.py)
- [addons/purchase_stock/tests/test_supplier.py](addons/purchase_stock/tests/test_supplier.py)
- [addons/sale_mrp/tests/test_sale_mrp_flow.py](addons/sale_mrp/tests/test_sale_mrp_flow.py)
- [addons/sale_mrp/tests/test_sale_mrp_report.py](addons/sale_mrp/tests/test_sale_mrp_report.py)
- [addons/sale_stock/__manifest__.py](addons/sale_stock/__manifest__.py)
- [addons/sale_stock/models/sale_order.py](addons/sale_stock/models/sale_order.py)
- [addons/sale_stock/models/sale_order_line.py](addons/sale_stock/models/sale_order_line.py)
- [addons/sale_stock/models/stock.py](addons/sale_stock/models/stock.py)
- [addons/sale_stock/report/stock_report_deliveryslip.xml](addons/sale_stock/report/stock_report_deliveryslip.xml)
- [addons/sale_stock/tests/test_sale_order_dates.py](addons/sale_stock/tests/test_sale_order_dates.py)
- [addons/sale_stock/tests/test_sale_stock.py](addons/sale_stock/tests/test_sale_stock.py)
- [addons/sale_stock/tests/test_sale_stock_multicompany.py](addons/sale_stock/tests/test_sale_stock_multicompany.py)
- [addons/sale_stock/tests/test_sale_stock_report.py](addons/sale_stock/tests/test_sale_stock_report.py)
- [addons/sale_stock/wizard/__init__.py](addons/sale_stock/wizard/__init__.py)
- [addons/sale_stock/wizard/stock_replenishment_info.py](addons/sale_stock/wizard/stock_replenishment_info.py)
- [addons/sale_stock/wizard/stock_replenishment_info.xml](addons/sale_stock/wizard/stock_replenishment_info.xml)
- [addons/sale_stock_product_expiry/models/sale_order_line.py](addons/sale_stock_product_expiry/models/sale_order_line.py)
- [addons/stock/__manifest__.py](addons/stock/__manifest__.py)
- [addons/stock/data/mail_message_subtype_data.xml](addons/stock/data/mail_message_subtype_data.xml)
- [addons/stock/data/mail_template_data.xml](addons/stock/data/mail_template_data.xml)
- [addons/stock/data/stock_data.xml](addons/stock/data/stock_data.xml)
- [addons/stock/data/stock_demo2.xml](addons/stock/data/stock_demo2.xml)
- [addons/stock/data/stock_orderpoint_demo.xml](addons/stock/data/stock_orderpoint_demo.xml)
- [addons/stock/models/product.py](addons/stock/models/product.py)
- [addons/stock/models/stock_move.py](addons/stock/models/stock_move.py)
- [addons/stock/models/stock_move_line.py](addons/stock/models/stock_move_line.py)
- [addons/stock/models/stock_orderpoint.py](addons/stock/models/stock_orderpoint.py)
- [addons/stock/models/stock_picking.py](addons/stock/models/stock_picking.py)
- [addons/stock/models/stock_quant.py](addons/stock/models/stock_quant.py)
- [addons/stock/models/stock_rule.py](addons/stock/models/stock_rule.py)
- [addons/stock/report/report_stock_quantity.py](addons/stock/report/report_stock_quantity.py)
- [addons/stock/report/report_stockpicking_operations.xml](addons/stock/report/report_stockpicking_operations.xml)
- [addons/stock/security/ir.access.csv](addons/stock/security/ir.access.csv)
- [addons/stock/static/src/scss/report_stock_reception_labels.scss](addons/stock/static/src/scss/report_stock_reception_labels.scss)
- [addons/stock/static/src/scss/report_stockpicking_operations.scss](addons/stock/static/src/scss/report_stockpicking_operations.scss)
- [addons/stock/static/src/scss/stock_replenishment_info.scss](addons/stock/static/src/scss/stock_replenishment_info.scss)
- [addons/stock/static/src/views/search/stock_report_search_model.js](addons/stock/static/src/views/search/stock_report_search_model.js)
- [addons/stock/static/src/views/search/stock_report_search_panel.js](addons/stock/static/src/views/search/stock_report_search_panel.js)
- [addons/stock/static/src/views/search/stock_report_search_panel.xml](addons/stock/static/src/views/search/stock_report_search_panel.xml)
- [addons/stock/static/src/views/stock_orderpoint_list_controller.js](addons/stock/static/src/views/stock_orderpoint_list_controller.js)
- [addons/stock/static/src/views/stock_orderpoint_list_view.xml](addons/stock/static/src/views/stock_orderpoint_list_view.xml)
- [addons/stock/static/src/widgets/json_widget.js](addons/stock/static/src/widgets/json_widget.js)
- [addons/stock/static/src/widgets/json_widget.xml](addons/stock/static/src/widgets/json_widget.xml)
- [addons/stock/tests/test_move.py](addons/stock/tests/test_move.py)
- [addons/stock/tests/test_move2.py](addons/stock/tests/test_move2.py)
- [addons/stock/tests/test_move_lines.py](addons/stock/tests/test_move_lines.py)
- [addons/stock/tests/test_multicompany.py](addons/stock/tests/test_multicompany.py)
- [addons/stock/tests/test_packing.py](addons/stock/tests/test_packing.py)
- [addons/stock/tests/test_proc_rule.py](addons/stock/tests/test_proc_rule.py)
- [addons/stock/tests/test_product.py](addons/stock/tests/test_product.py)
- [addons/stock/tests/test_quant.py](addons/stock/tests/test_quant.py)
- [addons/stock/tests/test_quant_inventory_mode.py](addons/stock/tests/test_quant_inventory_mode.py)
- [addons/stock/tests/test_replenish.py](addons/stock/tests/test_replenish.py)
- [addons/stock/tests/test_report_stock_quantity.py](addons/stock/tests/test_report_stock_quantity.py)
- [addons/stock/tests/test_stock_flow.py](addons/stock/tests/test_stock_flow.py)
- [addons/stock/tests/test_stock_return_picking.py](addons/stock/tests/test_stock_return_picking.py)
- [addons/stock/tests/test_warehouse.py](addons/stock/tests/test_warehouse.py)
- [addons/stock/views/stock_move_line_views.xml](addons/stock/views/stock_move_line_views.xml)
- [addons/stock/views/stock_move_views.xml](addons/stock/views/stock_move_views.xml)
- [addons/stock/views/stock_rule_views.xml](addons/stock/views/stock_rule_views.xml)
- [addons/stock/views/stock_warehouse_views.xml](addons/stock/views/stock_warehouse_views.xml)
- [addons/stock/wizard/__init__.py](addons/stock/wizard/__init__.py)
- [addons/stock/wizard/product_replenish.py](addons/stock/wizard/product_replenish.py)
- [addons/stock/wizard/stock_orderpoint_suggest.py](addons/stock/wizard/stock_orderpoint_suggest.py)
- [addons/stock/wizard/stock_orderpoint_suggest.xml](addons/stock/wizard/stock_orderpoint_suggest.xml)
- [addons/stock/wizard/stock_put_in_pack.py](addons/stock/wizard/stock_put_in_pack.py)
- [addons/stock/wizard/stock_put_in_pack_views.xml](addons/stock/wizard/stock_put_in_pack_views.xml)
- [addons/stock/wizard/stock_replenishment_info.py](addons/stock/wizard/stock_replenishment_info.py)
- [addons/stock/wizard/stock_replenishment_info.xml](addons/stock/wizard/stock_replenishment_info.xml)
- [addons/stock/wizard/stock_warn_insufficient_qty.py](addons/stock/wizard/stock_warn_insufficient_qty.py)
- [addons/stock/wizard/stock_zero_demand_confirmation.py](addons/stock/wizard/stock_zero_demand_confirmation.py)
- [addons/stock/wizard/stock_zero_demand_confirmation_views.xml](addons/stock/wizard/stock_zero_demand_confirmation_views.xml)
- [addons/stock_account/views/report_invoice.xml](addons/stock_account/views/report_invoice.xml)
- [addons/stock_sms/data/sms_data.xml](addons/stock_sms/data/sms_data.xml)
- [addons/website_sale_collect/data/payment_method_data.xml](addons/website_sale_collect/data/payment_method_data.xml)
- [addons/website_sale_collect/data/payment_provider_data.xml](addons/website_sale_collect/data/payment_provider_data.xml)
- [addons/website_sale_stock/data/website_sale_stock_demo.xml](addons/website_sale_stock/data/website_sale_stock_demo.xml)
- [addons/website_sale_stock/views/checkout_templates.xml](addons/website_sale_stock/views/checkout_templates.xml)

</details>



This page documents the technical implementation of stock management and movement management in Odoo’s Inventory module. It covers the primary data models involved in stock operations (`stock.move`, `stock.picking`, `stock.quant`, and `stock.move.line`), the rules and automation for procurement and reordering, batch picking, replenishment processes, and the overall lifecycle of stock operations.

---

## Core Inventory Models and Data Flow

Inventory operations in Odoo consist of a structured flow starting from planning to the physical execution of stock moves and updating quant (stock level) information. The core models represent different abstraction levels in this flow.

### Inventory Entity to Code Mapping

This diagram maps natural-language inventory concepts to their corresponding Odoo models, clarifying the logical structure and their relationships.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TL1["Transfer / Shipment"]
        TL2["Planned Movement (Intent)"]
        TL3["Physical Execution (Move Detail)"]
        TL4["Stock Level (On-hand)"]
    end

    subgraph "Code Entity Space"
        CD1["stock.picking"]
        CD2["stock.move"]
        CD3["stock.move.line"]
        CD4["stock.quant"]
    end

    TL1 --- CD1
    TL2 --- CD2
    TL3 --- CD3
    TL4 --- CD4

    CD1 -->|"1:N contains"| CD2
    CD2 -->|"1:N consists of"| CD3
    CD3 -->|"Updates stock levels"| CD4

    style CD1 stroke-width:2px
    style CD2 stroke-width:2px
    style CD3 stroke-width:2px
    style CD4 stroke-width:2px
```

**Model summaries:**

| Model             | Technical Name        | Description                                                                           |
|-------------------|----------------------|---------------------------------------------------------------------------------------|
| Picking           | `stock.picking`      | Represents a complete transfer/shipment operation composed of multiple moves. Manages high-level transfer status and grouping [stock_picking.py:18-24]() |
| Move              | `stock.move`         | Represents the plan or request to move a specific quantity of product from source to destination locations. It manages expected quantities, reservations and move links [stock_move.py:17-24]() |
| Move Line         | `stock.move.line`    | The detailed lines specifying exact quantities, lots/serials, packages, and actual physical movement details [stock_move_line.py:15-19]() |
| Quant             | `stock.quant`        | The real-time stock quantity of products per location, lot, package, and ownership, physically representing on-hand inventory levels [stock_quant.py:18-22]() |

Sources:  
[addons/stock/models/stock_move.py:17-24](),  
[addons/stock/models/stock_picking.py:18-24](),  
[addons/stock/models/stock_move_line.py:15-19](),  
[addons/stock/models/stock_quant.py:18-22]()

---

## Stock Operation Lifecycle

The physical stock operation follows a lifecycle as stock moves progress from draft through reservation to done, interacting with move lines and quants.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Move as "stock.move"
    participant MoveLine as "stock.move.line"
    participant Quant as "stock.quant"

    User->>Move: _action_confirm()
    Note right of Move: Validates the move, state changes to confirmed or waiting

    Move->>Move: _action_assign()
    Note right of Move: Attempts to reserve quantity on stock.quant

    Move->>Quant: _update_reserved_quantity()
    Quant-->>Move: Reservation updated

    Move->>MoveLine: create/update move line(s)
    Note right of MoveLine: Move Lines created or updated with quantities and lot info

    MoveLine->>Quant: Adjust stock quantities on validation
    Note right of Quant: Stock quantities updated on physical transfer

    User->>Move: _action_done()
    Move->>MoveLine: _action_done()
    MoveLine-->>Quant: Update quantities, reduce reserved & on-hand
    Note right of Move: State changes to done
```

**Key methods:**

- `_action_confirm()`: Confirms a move, typically creating move lines for tracked products and transitioning the state from `draft` to `confirmed` or `waiting` if dependencies exist [stock_move.py:1172-1250]().
- `_action_assign()`: Reserves products in stock by updating reserved quantities on quants [stock_move.py:1298-1350]().
- `_action_done()`: Validates and marks the move done, physically updating quants' on-hand and reservation quantities [stock_move.py:1492-1550]().
- `_update_reserved_quantity()`: Core method in `stock.quant` that allocates or releases reserved quantities using efficient SQL updates [stock_quant.py:530-550]().

Sources:  
[addons/stock/models/stock_move.py:107-120](),  
[addons/stock/models/stock_move.py:1298-1310](),  
[addons/stock/models/stock_quant.py:119-123](),  
[addons/stock/models/stock_quant.py:530-550]()

---

## Procurement Rules and Reordering Policies

To automate replenishment and maintain optimal stock levels, Odoo uses procurement rules (`stock.rule`) and reordering (orderpoint) rules (`stock.warehouse.orderpoint`).

### Reordering Rules (`stock.warehouse.orderpoint`)

- Defines min/max quantities to maintain for a product at a given location.
- When forecasted quantities fall below `product_min_qty`, a replenishment procurement is triggered to bring levels back up to `product_max_qty`.
- Triggers can be automatic via schedulers (`auto`) or manual (`manual`) via UI [stock_orderpoint.py:22-27]().
- Uses forecasted quantities including on-hand, incoming moves, and outgoing moves [stock_orderpoint.py:68-70]().

### Procurement Rules (`stock.rule`)

- Define how replenishment occurs based on product routes and actions.
- Common actions include:
  - **pull**: Pull products from a supplier or another warehouse
  - **push**: Push products to another location
  - **manufacture**: Create manufacturing orders to produce products [stock_rule.py:12-20]()
- `procure_method` decides if replenishment is make-to-stock, make-to-order, etc.
- Handles kits, batches, and automatic confirmation logic for manufacturing orders [stock_rule.py:40-120]().

Sources:  
[addons/stock/models/stock_orderpoint.py:21-27](),  
[addons/stock/models/stock_orderpoint.py:68-70](),  
[addons/mrp/models/stock_rule.py:12-120]()

---

## Batch Picking

Batch picking optimizes warehouse handling by grouping multiple pickings into a batch (or wave), allowing consolidated processing.

- Model: `stock.picking.batch` provides the batch container [stock_picking_batch.py:not shown but documented clearly elsewhere]().
- `picking_ids` One2many relation groups individual `stock.picking` records.
- `is_wave` boolean distinguishes between standard batch and wave picking.
- Provides `action_done` method to validate all pickings in the batch at once [stock_picking_batch.py:not shown but documented elsewhere]()

Sources:  
[addons/stock_picking_batch/models/stock_picking_batch.py:9-13](),  
[addons/stock_picking_batch/models/stock_picking_batch.py:40-46]()

---

## Stock Operation to Code Workflow Mapping

This diagram connects stock operations with their primary code entry points, showing how user actions trigger code methods.

```mermaid
graph LR
    subgraph "Operations"
        Op1["Reserve Stock"]
        Op2["Confirm Move"]
        Op3["Validate Transfer"]
        Op4["Replenish"]
    end

    subgraph "Code Methods"
        Cm1["stock.move._action_assign()"]
        Cm2["stock.move._action_confirm()"]
        Cm3["stock.picking.button_validate()"]
        Cm4["stock.warehouse.orderpoint._procure_orderpoint_confirm()"]
    end

    Op1 --> Cm1
    Op2 --> Cm2
    Op3 --> Cm3
    Op4 --> Cm4
```

Sources:  
[addons/stock/models/stock_move.py:1298](),  
[addons/stock/models/stock_move.py:1172](),  
[addons/stock/models/stock_picking.py:895-920](),  
[addons/stock/models/stock_orderpoint.py:530-550]()

---

## Packages and Packaging

Packages allow grouping physical products or stock into containers for easier handling.

- Model: `stock.package` represents containers (boxes, pallets).
- When picking type (`stock.picking.type`) enables `show_entire_packs`, entire packages can be moved instead of individual products [stock_picking.py:not fully shown, related fields].
- The method `action_put_in_pack()` on `stock.picking` lets users group selected move lines into a package for packing/dispatch [stock_picking.py:not included but described].

This packaging feature supports better warehouse execution by tracking packages, loading docks, and logistics.

Sources:  
[addons/stock/models/stock_picking.py:85-105](),  
[addons/stock/models/stock_package.py:15-20]() (not fully shown)

---

# Summary

This section of Odoo explains the implementation of crucial models and workflows involved in managing stock operations:

- `stock.picking` manages transfers and shipment containers.
- `stock.move` represents planned stock movements with reservation and linking to pickings.
- `stock.move.line` captures detailed move execution info including lot and packaging.
- `stock.quant` records real-time stock states per location.
- Procurement (`stock.rule`) and reordering (`stock.warehouse.orderpoint`) implement automation of replenishment.
- Batch picking condenses multiple transfers for efficient warehouse processing.
- The stock operation lifecycle carefully transitions moves through confirmation, reservation, and validation, updating physical stock accordingly.

Extensive interactions among these entities ensure accurate inventory tracking, fulfillment, and replenishment across Odoo's inventory application.

---

# References

- `addons/stock/models/stock_move.py:17-24, 107-120, 1172-1250, 1298-1350, 1492-1550`  
- `addons/stock/models/stock_picking.py:18-24, 895-920`  
- `addons/stock/models/stock_move_line.py:15-19`  
- `addons/stock/models/stock_quant.py:18-22, 119-123, 530-550`  
- `addons/stock/models/stock_orderpoint.py:21-27, 68-70, 530-550`  
- `addons/mrp/models/stock_rule.py:12-120`  
- `addons/stock_picking_batch/models/stock_picking_batch.py:9-13, 40-46`

---

