<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Subcontracting · fetched 2026-11-17 -->

# Subcontracting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/mrp_delivery/__init__.py](addons/mrp_delivery/__init__.py)
- [addons/mrp_delivery/__manifest__.py](addons/mrp_delivery/__manifest__.py)
- [addons/mrp_delivery/models/__init__.py](addons/mrp_delivery/models/__init__.py)
- [addons/mrp_delivery/models/stock_move_line.py](addons/mrp_delivery/models/stock_move_line.py)
- [addons/mrp_delivery/tests/__init__.py](addons/mrp_delivery/tests/__init__.py)
- [addons/mrp_delivery/tests/test_delivery_mrp_kit.py](addons/mrp_delivery/tests/test_delivery_mrp_kit.py)
- [addons/mrp_subcontracting/models/stock_move.py](addons/mrp_subcontracting/models/stock_move.py)
- [addons/mrp_subcontracting/models/stock_picking.py](addons/mrp_subcontracting/models/stock_picking.py)
- [addons/mrp_subcontracting/tests/common.py](addons/mrp_subcontracting/tests/common.py)
- [addons/mrp_subcontracting_dropshipping/models/stock_move.py](addons/mrp_subcontracting_dropshipping/models/stock_move.py)
- [addons/mrp_subcontracting_dropshipping/tests/test_purchase_subcontracting.py](addons/mrp_subcontracting_dropshipping/tests/test_purchase_subcontracting.py)
- [addons/mrp_subcontracting_dropshipping/tests/test_sale_dropshipping.py](addons/mrp_subcontracting_dropshipping/tests/test_sale_dropshipping.py)
- [addons/mrp_subcontracting_purchase/models/stock_move.py](addons/mrp_subcontracting_purchase/models/stock_move.py)
- [addons/mrp_subcontracting_purchase/models/stock_picking.py](addons/mrp_subcontracting_purchase/models/stock_picking.py)
- [addons/mrp_subcontracting_purchase/tests/test_mrp_subcontracting_purchase.py](addons/mrp_subcontracting_purchase/tests/test_mrp_subcontracting_purchase.py)
- [addons/project_purchase_stock/models/__init__.py](addons/project_purchase_stock/models/__init__.py)
- [addons/project_purchase_stock/models/purchase_order_line.py](addons/project_purchase_stock/models/purchase_order_line.py)
- [addons/project_purchase_stock/models/stock_move.py](addons/project_purchase_stock/models/stock_move.py)
- [addons/project_purchase_stock/models/stock_rule.py](addons/project_purchase_stock/models/stock_rule.py)
- [addons/project_purchase_stock/tests/__init__.py](addons/project_purchase_stock/tests/__init__.py)
- [addons/project_purchase_stock/tests/test_subcontracting_project.py](addons/project_purchase_stock/tests/test_subcontracting_project.py)
- [addons/purchase_mrp/models/mrp_bom.py](addons/purchase_mrp/models/mrp_bom.py)
- [addons/purchase_mrp/models/mrp_production.py](addons/purchase_mrp/models/mrp_production.py)
- [addons/purchase_mrp/models/purchase.py](addons/purchase_mrp/models/purchase.py)
- [addons/purchase_mrp/models/stock_move.py](addons/purchase_mrp/models/stock_move.py)
- [addons/purchase_mrp/tests/test_anglo_saxon_valuation.py](addons/purchase_mrp/tests/test_anglo_saxon_valuation.py)
- [addons/purchase_mrp/tests/test_purchase_mrp_flow.py](addons/purchase_mrp/tests/test_purchase_mrp_flow.py)
- [addons/purchase_stock/models/product.py](addons/purchase_stock/models/product.py)
- [addons/purchase_stock/models/purchase_order.py](addons/purchase_stock/models/purchase_order.py)
- [addons/purchase_stock/models/purchase_order_line.py](addons/purchase_stock/models/purchase_order_line.py)
- [addons/purchase_stock/models/res_partner.py](addons/purchase_stock/models/res_partner.py)
- [addons/purchase_stock/models/stock_move.py](addons/purchase_stock/models/stock_move.py)
- [addons/purchase_stock/tests/test_account.py](addons/purchase_stock/tests/test_account.py)
- [addons/purchase_stock/tests/test_create_picking.py](addons/purchase_stock/tests/test_create_picking.py)
- [addons/purchase_stock/tests/test_purchase_order.py](addons/purchase_stock/tests/test_purchase_order.py)
- [addons/purchase_stock/tests/test_purchase_order_suggest.py](addons/purchase_stock/tests/test_purchase_order_suggest.py)
- [addons/sale_mrp/models/__init__.py](addons/sale_mrp/models/__init__.py)
- [addons/sale_mrp/models/sale_order_line.py](addons/sale_mrp/models/sale_order_line.py)
- [addons/sale_mrp/models/stock_move.py](addons/sale_mrp/models/stock_move.py)
- [addons/sale_mrp/tests/test_sale_mrp_kit_bom.py](addons/sale_mrp/tests/test_sale_mrp_kit_bom.py)
- [addons/sale_project_stock/models/stock_move.py](addons/sale_project_stock/models/stock_move.py)
- [addons/sale_purchase_stock/models/purchase_order.py](addons/sale_purchase_stock/models/purchase_order.py)
- [addons/sale_purchase_stock/tests/test_sale_purchase_stock_flow.py](addons/sale_purchase_stock/tests/test_sale_purchase_stock_flow.py)
- [addons/stock_account/models/__init__.py](addons/stock_account/models/__init__.py)
- [addons/stock_account/static/src/views/stock_account_move_list_view.js](addons/stock_account/static/src/views/stock_account_move_list_view.js)
- [addons/stock_account/views/stock_move_views.xml](addons/stock_account/views/stock_move_views.xml)

</details>



The subcontracting system in Odoo enables a company to outsource the manufacturing of finished products to a third-party partner (the subcontractor). It manages the full process: sending raw components to the subcontractor, tracking subcontracted manufacturing via specialized Manufacturing Orders (MOs), handling serial number traceability, dropshipping scenarios, and accounting the valuation of subcontracted products.

## 1. Subcontracting Flow Overview

Subcontracting is automatically triggered when receiving a product that is listed as a subcontracted product in a Bill of Materials (BoM) of type `subcontract`. This is identified by the existence of a subcontracting BoM for the product and the receipt being from a supplier location.

### 1.1 Implementation Details

The key logic is implemented in the `stock.move` model [addons/mrp_subcontracting/models/stock_move.py:143-161](). When a receipt move meets subcontracting conditions:

- The move's `is_subcontract` boolean field is set to `True`.
- The source location of the move is set to the subcontractor's designated subcontracting location (`property_stock_subcontractor` on the partner).
- A Manufacturing Order (`mrp.production`) linked to this move is automatically created using the subcontracting BoM.

This process is encapsulated in the `_action_confirm` override, which detects subcontracting moves and triggers MO creation [addons/mrp_subcontracting/models/stock_move.py:143-161]().

### 1.2 Data Flow: Receipt to Production

The flow from stock receipt to subcontracting production can be visualized as:

```mermaid
graph TD
    subgraph "Inventory Space"
        SP["stock.picking (Receipt)"] -- "button_validate()" --> SM["stock.move"]
        SM -- "is_subcontract = True" --> SL["stock.location (Subcontractor)"]
    end

    subgraph "MRP Space"
        SM -- "_get_subcontract_bom()" --> BOM["mrp.bom (type='subcontract')"]
        BOM -- "creates" --> MO["mrp.production"]
        MO -- "state" --> MO_ST["Draft / Confirmed"]
    end

    subgraph "Execution"
        SP -- "button_validate()" --> MO_DONE["MO.button_mark_done()"]
        MO_DONE -- "consumes" --> COMP["Components at Subcontractor Location"]
    end
```

Here the receipt move linked to a subcontracting BoM automatically generates an MO. This MO when validated consumes components from the subcontractor's stock location and produces the finished goods delivered back to the company inventory.

Sources: [addons/mrp_subcontracting/models/stock_move.py:143-161](), [addons/mrp_subcontracting/tests/test_subcontracting.py:86-120](), [addons/mrp/models/mrp_production.py:108-115]()

## 2. Resupply of Subcontractors

To manufacture subcontracted goods, subcontractors must be supplied with components.

### 2.1 Resupply Methods

There are two main ways Odoo handles resupply of subcontractors:

- **Resupply on Order:** Components are sent directly when a subcontracting MO is created, typically using routes configured with `make_to_order` (MTO) or `mts_else_mto` procure methods. This sends raw materials to the subcontractor automatically when a subcontracting production is planned [addons/mrp_subcontracting_purchase/tests/test_mrp_subcontracting_purchase.py:130-132]().
- **Rule-based or Manual Resupply:** Components are replenished to subcontractors based on stock rules, reorder points, or manual transfers.

### 2.2 Subcontracting Locations and Warehouse Setup

Each company defines a default subcontracting location used as the internal stock for subcontractors (`subcontracting_location_id`) [addons/mrp_subcontracting/tests/test_subcontracting.py:18-21]().

Partners designated as subcontractors have a special location `property_stock_subcontractor` where component supplies and finished goods are tracked separately [addons/mrp_subcontracting/models/stock_move.py:155-156]().

Warehouses ensure subcontracting routes (`subcontracting_route_id`) and picking types (`subcontracting_type_id`) exist, particularly for resupplying subcontractors with components using internal transfers [addons/mrp_subcontracting/tests/test_subcontracting.py:26-41](). The default picking operation for resupply uses the internal operation code.

Sources: [addons/mrp_subcontracting/tests/test_subcontracting.py:18-73](), [addons/mrp_subcontracting/models/stock_move.py:155-161](), [addons/mrp_subcontracting_purchase/tests/test_mrp_subcontracting_purchase.py:114-139]()

## 3. Serial Number Handling in Subcontracting

Tracking serialized products built by subcontractors adds complexity to traceability.

### 3.1 Serial Numbers Assignment Wizard

Odoo extends the standard production serial assignment wizard (`mrp.production.serials`) to support subcontracting scenarios [addons/mrp/wizard/mrp_production_serial_numbers.py:8-70]().

In subcontracting:

- The first serial number assigned via the wizard sets the main `lot_producing_ids` on the Manufacturing Order.
- Additional serial numbers create extra `stock.move.line` records linked to the subcontracting receipt move, ensuring each serial number is uniquely tracked in the stock picking [addons/mrp_subcontracting/wizard/mrp_production_serial_numbers.py:6-48]().

### 3.2 Integration With Stock Move Lines

The wizard's `apply_serial_numbers` extension ensures that each serialized lot corresponds to a separate move line on the subcontract receipt, keeping serialized quantities consistent with the physical flows.

Sources: [addons/mrp/wizard/mrp_production_serial_numbers.py:8-70](), [addons/mrp_subcontracting/wizard/mrp_production_serial_numbers.py:6-48]()

## 4. Accounting and Valuation of Subcontracted Products

Subcontracted products combine component costs with service costs from a Purchase Order to the subcontractor.

### 4.1 Cost of Goods Sold and Accounting Links

Inventory valuation and accounting entries are managed through the linkage between stock moves and purchase order lines:

- The `stock.move` model includes a `purchase_line_id` field linking it to the `purchase.order.line` representing the subcontractor’s service cost [addons/purchase_stock/models/stock_move.py:13-30]().
- Upon posting invoices, related accounting moves (`account.move`, `account.move.line`) connect to these purchase lines, enabling correct cost capture and COGS accounting.

```mermaid
classDiagram
    class AccountMove {
        +stock_move_ids
        +action_post()
    }
    class AccountMoveLine {
        +purchase_line_id
        +product_id
        +balance
    }
    class StockMove {
        +is_subcontract: Boolean
        +purchase_line_id: Many2one
        +price_unit: Float
    }
    AccountMove "1" *-- "n" AccountMoveLine
    AccountMoveLine --> StockMove : "via purchase_line_id"
```

### 4.2 Subcontracting Valuation Logic

The valuation includes:

1. **Component Consumption:** When subcontracting MO is validated as done, components are moved from the subcontractor location back to the warehouse with their stock value removed from subcontractor's stock [addons/mrp_subcontracting/tests/test_subcontracting.py:122-129]().

2. **Finished Good Entry:** The finished product is received in inventory with a total cost equal to the sum of component costs plus the subcontracting service price (from the Purchase Order).

3. **Purchase Order & Move Linking:** The quantity received on the purchase order line is tracked via linked stock moves [addons/purchase_stock/models/purchase_order_line.py:30-87](). When the purchase order price or quantity changes, the system triggers valuation updates of linked moves.

4. **Cost Adjustment:** The `stock.move` valuation method is extended (notably in `mrp_subcontracting_purchase`) to include the subcontracting cost from vendor bills and the purchase order price to affect the finished product valuation [addons/mrp_subcontracting_purchase/models/stock_move.py:16-38]().

Sources: [addons/purchase_stock/models/stock_move.py:13-93](), [addons/purchase_stock/models/purchase_order_line.py:25-123](), [addons/mrp_subcontracting/tests/test_subcontracting.py:122-129](), [addons/mrp_subcontracting_purchase/models/stock_move.py:16-38]()

## 5. Dropshipping Integration with Subcontracting

Odoo supports integration between subcontracting and dropshipping flows, enabling flexible supply chain models.

### 5.1 Resupply Dropshipping

When resupplying components to subcontractors via dropshipping:

- Stock moves are created with the destination set to the subcontractor’s subcontracting location but the source remains the external supplier.
- This allows components to ship directly from the vendor to the subcontractor without passing through company stock [addons/mrp_subcontracting_dropshipping/models/stock_move.py:1-15]().

### 5.2 Finished Product Dropshipping

In cases where the subcontractor ships finished goods directly to the customer:

- The finished product has a subcontracting BoM combined with the `dropship` route.
- The related stock picking has the subcontractor location as source and the customer location as destination, enabling direct shipment without intermediate company stock [addons/mrp_subcontracting_dropshipping/tests/test_purchase_subcontracting.py:30-70]().

These combined flows facilitate complex logistics while preserving valuation and traceability.

Sources: [addons/mrp_subcontracting_dropshipping/tests/test_purchase_subcontracting.py:1-20,30-70](), [addons/mrp_subcontracting_dropshipping/models/stock_move.py:1-15](), [addons/purchase_stock/models/stock_move.py:40-42]()

---

# Key Classes and Methods

| Class / Model                  | Key Fields / Methods                               | Description                                           |
|-------------------------------|---------------------------------------------------|-------------------------------------------------------|
| `stock.move`                  | `is_subcontract` (bool), `_action_confirm()`      | Detects subcontracting moves, triggers MO generation.  |
| `mrp.production`              | `bom_id`, `button_mark_done()`                     | Represents subcontracted manufacturing order.          |
| `mrp.production.serials` wizard | `apply_serial_numbers()`                          | Handles serial number assignment in subcontracting.    |
| `purchase.order.line`          | `qty_received`, link to `stock.move`               | Tracks quantities and costs received from subcontractors. |
| `account.move.line`            | `purchase_line_id` linkage                          | Links accounting entries to subcontract service cost.  |

---

# Summary Diagram: Natural Language to Code Entities

```mermaid
graph TD
    subgraph Natural Language Concepts
        A[Subcontract Receipt Move]
        B[Subcontract Manufacturing Order]
        C[Subcontractor Resupply]
        D[Serial Number Assignment]
        E[Accounting Entries]
        F[Dropshipping Scenario]
    end

    subgraph Code Entities
        M1["stock.move.is_subcontract"]
        M2["stock.move._action_confirm()"]
        M3["mrp.production (mo)"]
        M4["mrp.production.serials.apply_serial_numbers()"]
        M5["purchase.order.line.qty_received"]
        M6["account.move.line.purchase_line_id"]
        M7["mrp_subcontracting_purchase.models.stock_move"]
        M8["mrp_subcontracting_dropshipping.models.stock_move"]
    end

    A -->|detected by| M1
    A -->|confirmed in| M2
    B -->|generated as| M3
    C -->|resupply via| M7
    D -->|handled by| M4
    E -->|linked through| M5 --> M6
    F -->|managed in| M8
```

---

# Subcontracting Flow Code Entity Interactions

```mermaid
flowchart TD
    PO["purchase.order"] -->|Creates| SM["stock.move"]
    SM -->|If subcontract| SCMO["mrp.production (subcontract MO)"]
    SCMO -->|Upon completion| Stock["stock.quant update (component and finished goods)"]
    SCMO -->|Assign Serial(s)| SS["mrp.production.serials"]
    PO -->|Price linked| ALine["account.move.line"]
    ALine -->|Valuation affects| Stock["stock.quant"]

    SM -.->|Dropshipping link| Dropship["mrp_subcontracting_dropshipping.models.stock_move"]

    style PO fill:#f9f,stroke:#333,stroke-width:1px
    style SM fill:#bbf,stroke:#f66,stroke-width:1px
    style SCMO fill:#bfb,stroke:#363,stroke-width:1px
    style SS fill:#fc9,stroke:#963,stroke-width:1px
    style ALine fill:#fbb,stroke:#933,stroke-width:1px
    style Stock fill:#9cf,stroke:#39f,stroke-width:1px
    style Dropship fill:#ccf,stroke:#55f,stroke-width:1px
```

---

This concludes the detailed technical overview of Odoo's subcontracting functionality, covering flow execution, resupply logistics, dropshipping integration, serial number handling, and accounting/valuation.

---

Sources:

- addons/mrp_subcontracting/models/stock_move.py:11-163,143-161,155-161]()
- addons/mrp_subcontracting/tests/test_subcontracting.py:18-73,86-120,122-129]()
- addons/mrp/models/mrp_production.py:100-120 (inferred)()
- addons/mrp/wizard/mrp_production_serial_numbers.py:8-70]()
- addons/mrp_subcontracting/wizard/mrp_production_serial_numbers.py:6-48]()
- addons/purchase_stock/models/stock_move.py:13-93,40-42]()
- addons/purchase_stock/models/purchase_order_line.py:12-87,110-123]()
- addons/mrp_subcontracting_purchase/models/stock_move.py:16-38]()
- addons/mrp_subcontracting_dropshipping/tests/test_purchase_subcontracting.py:1-20,30-70]()
- addons/mrp_subcontracting_dropshipping/models/stock_move.py:1-15]()

---

