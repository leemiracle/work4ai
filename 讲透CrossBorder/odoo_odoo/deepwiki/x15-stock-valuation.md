<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Stock Valuation · fetched 2026-11-17 -->

# Stock Valuation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/account/models/product.py](addons/account/models/product.py)
- [addons/account/views/product_view.xml](addons/account/views/product_view.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_product_by_supplier_info.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_product_by_supplier_info.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_product_by_supplier_info_as_first_preference.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_product_by_supplier_info_as_first_preference.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_product_name.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_product_name.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_product_uom_category_mismatch.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_product_uom_category_mismatch.xml)
- [addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_retrieve_product.py](addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_retrieve_product.py)
- [addons/hr/tests/test_hr_department.py](addons/hr/tests/test_hr_department.py)
- [addons/l10n_gr_edi/views/product_template_views.xml](addons/l10n_gr_edi/views/product_template_views.xml)
- [addons/l10n_it_edi/tests/test_edi_pa.py](addons/l10n_it_edi/tests/test_edi_pa.py)
- [addons/mrp_account/__init__.py](addons/mrp_account/__init__.py)
- [addons/mrp_account/models/mrp_production.py](addons/mrp_account/models/mrp_production.py)
- [addons/mrp_account/models/mrp_workorder.py](addons/mrp_account/models/mrp_workorder.py)
- [addons/mrp_account/models/res_company.py](addons/mrp_account/models/res_company.py)
- [addons/mrp_account/tests/test_mrp_account.py](addons/mrp_account/tests/test_mrp_account.py)
- [addons/mrp_account/tests/test_valuation_layers.py](addons/mrp_account/tests/test_valuation_layers.py)
- [addons/mrp_account/tests/test_valuation_operation.py](addons/mrp_account/tests/test_valuation_operation.py)
- [addons/purchase_stock/tests/test_stock_valuation.py](addons/purchase_stock/tests/test_stock_valuation.py)
- [addons/sale_stock/models/account_move.py](addons/sale_stock/models/account_move.py)
- [addons/sale_stock/tests/test_anglo_saxon_valuation.py](addons/sale_stock/tests/test_anglo_saxon_valuation.py)
- [addons/sale_stock_margin/models/sale_order_line.py](addons/sale_stock_margin/models/sale_order_line.py)
- [addons/stock/models/stock_lot.py](addons/stock/models/stock_lot.py)
- [addons/stock/tests/test_stock_lot.py](addons/stock/tests/test_stock_lot.py)
- [addons/stock_account/models/account_move.py](addons/stock_account/models/account_move.py)
- [addons/stock_account/models/account_move_line.py](addons/stock_account/models/account_move_line.py)
- [addons/stock_account/models/product.py](addons/stock_account/models/product.py)
- [addons/stock_account/models/res_company.py](addons/stock_account/models/res_company.py)
- [addons/stock_account/models/stock_lot.py](addons/stock_account/models/stock_lot.py)
- [addons/stock_account/models/stock_move.py](addons/stock_account/models/stock_move.py)
- [addons/stock_account/models/stock_move_line.py](addons/stock_account/models/stock_move_line.py)
- [addons/stock_account/report/stock_avco_audit_report.py](addons/stock_account/report/stock_avco_audit_report.py)
- [addons/stock_account/tests/__init__.py](addons/stock_account/tests/__init__.py)
- [addons/stock_account/tests/common.py](addons/stock_account/tests/common.py)
- [addons/stock_account/tests/test_account_move.py](addons/stock_account/tests/test_account_move.py)
- [addons/stock_account/tests/test_lot_valuation.py](addons/stock_account/tests/test_lot_valuation.py)
- [addons/stock_account/tests/test_multicompany_lot_valuation.py](addons/stock_account/tests/test_multicompany_lot_valuation.py)
- [addons/stock_account/tests/test_stockvaluation.py](addons/stock_account/tests/test_stockvaluation.py)
- [addons/stock_account/tests/test_stockvaluationlayer.py](addons/stock_account/tests/test_stockvaluationlayer.py)
- [addons/stock_account/views/product_views.xml](addons/stock_account/views/product_views.xml)
- [addons/stock_dropshipping/models/__init__.py](addons/stock_dropshipping/models/__init__.py)
- [addons/stock_dropshipping/models/account_move_line.py](addons/stock_dropshipping/models/account_move_line.py)
- [addons/stock_dropshipping/tests/test_purchase_order.py](addons/stock_dropshipping/tests/test_purchase_order.py)
- [addons/stock_dropshipping/tests/test_stockvaluation.py](addons/stock_dropshipping/tests/test_stockvaluation.py)
- [addons/stock_landed_costs/models/stock_move.py](addons/stock_landed_costs/models/stock_move.py)
- [addons/stock_landed_costs/tests/test_stockvaluationlayer.py](addons/stock_landed_costs/tests/test_stockvaluationlayer.py)

</details>



## Purpose and Scope

This page documents the inventory valuation system in Odoo, which determines the monetary value of products in stock. This system underpins accurate financial reporting and cost accounting by integrating inventory movements with accounting entries. It includes:

- Inventory **cost methods** (Standard Price, FIFO, Average Cost / AVCO) and their cost computations.
- **Valuation types** (Periodic vs. Perpetual / Real-time) and their accounting integration.
- The stock move valuation mechanism and value determination.
- Lot/serial-level valuation for tracked products.
- Periodic closing procedures for inventory valuation.
- The stock valuation report and its data flow.

---

## System Overview

The stock valuation system is primarily implemented in the `stock_account` addon, integrating product costs, stock moves, and accounting entries for inventory valuation.

### Architecture Diagram: Stock Valuation System Components

```mermaid
graph TB
  subgraph Configuration
    ResCompany["res.company (cost_method, valuation)"]
    ProductCategory["product.category (cost_method, valuation)"]
    ProductTemplate["product.template (cost_method, lot_valuated)"]
    ProductProduct["product.product (cost_method, total_value)"]
    ResCompany -->|"default cost method"| ProductCategory
    ProductCategory -->|"inherit property_cost_method"| ProductTemplate
    ProductTemplate --> ProductProduct
  end

  subgraph ValuationEngine
    ComputeValue["_compute_value() (product.product)"]
    RunStandard["_run_standard_batch()"]
    RunFIFO["_run_fifo_batch()"]
    RunAVCO["_run_avco_batch()"]
    ComputeValue -->|cost_method='standard'| RunStandard
    ComputeValue -->|cost_method='fifo'| RunFIFO
    ComputeValue -->|cost_method='average'| RunAVCO
  end

  subgraph StockMoveProcessing
    StockMove["stock.move"]
    ActionDone["_action_done()"]
    SetValue["_set_value()"]
    GetValueData["_get_value_data()"]
    CreateAccountMove["_create_account_move()"]
    StockMove --> ActionDone
    ActionDone --> SetValue
    SetValue --> GetValueData
    ActionDone --> CreateAccountMove
  end

  subgraph Accounting
    AccountMove["account.move"]
    Post["_post()"]
    AccountMoveLines["account.move.line (COGS lines)"]
    Post --> AccountMoveLines
    CreateAccountMove --> Post
  end

  ProductProduct --> ComputeValue
  StockMove --> CreateAccountMove

  %% Dotted arrows indicate data read flows
  RunStandard -.-> ProductProduct
  RunFIFO -.-> ProductProduct
  RunAVCO -.-> ProductProduct
```

**Key model relationships & fields controlling valuation:**

| Model                   | Field                | Values / Notes                             | Purpose                                         |
|-------------------------|----------------------|-------------------------------------------|-------------------------------------------------|
| `res.company`            | `cost_method`        | `'standard'`, `'fifo'`, `'average'`       | Default costing method used for product categories. [res_company.py:13-30]() |
| `product.category`       | `property_cost_method`| inherits from `res.company.cost_method`   | Cost method assigned to products in the category. [account/product.py:13-70]() |
| `product.template`       | `cost_method`        | inherited, can be `'fifo'` added            | Product-specific cost method used to compute valuation. [product.py:18-80]() |
| `product.template`       | `lot_valuated`       | Boolean, computed from tracking field      | Enables valuation at the lot/serial level. [product.py:24-35]() |
| `product.product`        | `total_value`        | Monetary, computed value of inventory      | Reflects computed monetary stock value. [product.py:83-151]() |
| `stock.move`             | various fields       | `value`, `remaining_qty`, `value_manual`  | Tracks move value used for valuation and accounting. [stock_move.py:19-75]() |
| `stock.lot`              | `standard_price`     | Lot-specific cost (for tracked products)  | Used when lot valuation is enabled. [stock_lot.py:6-111]() |

Sources: 
- [addons/stock_account/models/product.py:12-151]()
- [addons/stock_account/models/stock_move.py:19-75]()
- [addons/stock_account/models/res_company.py:8-30]()
- [addons/stock_account/models/stock_lot.py:6-110]()

---

## Cost Methods

Products use a single cost method which defines how their stock costs are computed. This method is stored on the product category and inherited by product templates and their variants.

### 1. Standard Price Method

- Uses a fixed cost defined manually on `product.product.standard_price`.
- The value of stock is computed as `quantity_on_hand * standard_price`.
- When changing the standard price, the system generates valuation records (`product.value`) to track cost changes.

**Key Implementation Details:**
- `_run_standard_batch()` computes value as the product quantity multiplied by its standard price for given products. [product.py:307-316]()
- Changes to standard price trigger creations of `product.value` records representing cost updates. [product.py:230-262]()

---

### 2. FIFO (First In, First Out)

FIFO simulates a stack of incoming stock layers consumed in chronological order when issuing stock out moves.

**Key Concepts:**

| Term           | Description                            |
|----------------|------------------------------------|
| Stack          | Ordered list of incoming `stock.move` with remaining quantity. |
| Remaining Qty  | Quantity of incoming move not yet consumed.                    |
| Remaining Value| Monetary value of the remaining quantity of incoming move.     |
| Outgoing Move  | Consumes quantity starting from the oldest incoming moves.     |

**Algorithm overview:**

- Retrieve the stack of incoming moves (`_run_fifo_get_stack()`).
- For an outgoing move, consume quantities from oldest incoming moves until its quantity is covered.
- The cost of the outgoing move is computed by summing proportional values consumed from each incoming move.
- Update remaining quantities accordingly for incoming moves to track cost exhaustion.

**Mermaid Diagram: FIFO stack consumption**

```mermaid
graph TD
  Start["_run_fifo()"]
  Stack["_run_fifo_get_stack()"]
  Loop["for move in stack"]
  ValuedQty["move._get_valued_qty()"]
  Consume["consume ratio = min(remaining_qty, required_qty)"]
  AddCost["fifo_cost += move.value * ratio / valued_qty"]
  ReduceRemQty["move.remaining_qty -= consumed_qty"]

  Start --> Stack --> Loop
  Loop --> ValuedQty --> Consume --> AddCost --> ReduceRemQty --> Loop
```

**Related model fields:**

- `stock.move.remaining_qty` (computed via `_get_remaining_moves()`) captures how much incoming quantity is still available. [stock_move.py:58-75]()
- `stock.move.value` stores the monetary value for the stock move. [stock_move.py:30-55]()
- FIFO valuation is triggered by `_run_fifo()` on products with cost method FIFO. [product.py:485-591]()

---

### 3. AVCO (Average Cost)

AVCO computes a weighted average cost by replaying product stock move history since the last manual cost adjustment.

**Algorithm steps:**

1. Determine the last manual cost update (`product.value` record) for the product.
2. Replay all stock moves in chronological order since that date:
    - For each incoming move, add its value and quantity to running totals, update average cost.
    - For each outgoing move, subtract quantity × current average cost from the running total.
3. The final average cost is the weighted total value divided by quantity on hand.

**Details:**

- Implements logic in `_run_avco()`: returns the updated average cost per product. [product.py:318-411]()

---

Sources:
- [addons/stock_account/models/product.py:300-411]()
- [addons/stock_account/models/product.py:485-591]()
- [addons/stock_account/models/stock_move.py:50-75]()

---

## Valuation Types: Periodic vs. Perpetual

### Periodic Valuation

- Accounting entries for inventory valuation are created **only at closing**.
- During stock movements, no accounting entries are posted.
- Users perform manual or periodic valuation adjustments.

---

### Perpetual (Real-time) Valuation

- Accounting entries are created automatically **when stock moves are validated**.
- Stock moves carry monetary values representing cost.
- COGS and stock asset accounts update automatically.

**Implementation details:**

- `stock.move` triggers `_create_account_move()` on validation (`_action_done()`). [stock_move.py:155-200]()
- Cost of Goods Sold (COGS) lines are linked to stock moves and attached to customer invoices when posted. [sale_stock/models/account_move.py:12-72]()
- Incoming and outgoing stock moves generate corresponding debit and credit entries.

---

Sources:
- [addons/stock_account/models/stock_move.py:159-193]()
- [addons/sale_stock/models/account_move.py:10-90]()
- [addons/stock_account/models/stock_move.py:10-70]()

---

## Stock Move Valuation Process

Each stock move contains a monetary `value` that reflects its valuation cost. The method `_get_value_data()` determines a move's valuation source based on a prioritized sequence:

| Priority | Source                                   | Description                                            |
|----------|-----------------------------------------|--------------------------------------------------------|
| 1        | Manual Adjustments (`product.value`)     | Manual cost overrides associated with the move.       |
| 2        | Linked AccountMove Lines (Vendor Bills) | Invoice lines linked to the purchase order.            |
| 3        | Production Cost (MRP)                    | Manufacturing orders and production-related cost.      |
| 4        | Purchase Order Quotation Price           | Price from the originating PO quotation.               |
| 5        | Original Return Move Value                | Value of the return's original move.                    |
| 6        | Product Standard Price (Fallback)        | Last resort source: product's standard cost.            |

**Mermaid diagram: Valuation Source Priority**

```mermaid
graph TD
  A["_get_value_data()"]
  A --> B1["Manual product.value"]
  B1 --> B2["Account Move Lines linked to purchase bills"]
  B2 --> B3["Production MRP cost"]
  B3 --> B4["PO Quotation price"]
  B4 --> B5["Original return move's value"]
  B5 --> B6["Product standard price (fallback)"]
```

**Implementation notes:**

- Manual product values checked by searching `product.value` filtered by move. [stock_move.py:320-335]()
- Invoice-linked costs joined by SQL queries on account.move.line linked with PO lines. [stock_move.py:336-349]()
- Return moves reference their origin returned moves for value. [stock_move.py:377-391]()

---

Sources:
- [addons/stock_account/models/stock_move.py:320-400]()

---

## Lot-Level Valuation (Lot/Serial Tracking)

When products are tracked by lot or serial number (`tracking` field on `product.template` is `'lot'` or `'serial'`), the system can maintain valuation at the lot level.

### Configuration

- `product.template.lot_valuated` boolean enables lot-level valuations. Computed by checking the tracking field and product storable status. [product.py:24-35]()
- Before enabling lot valuation, system requires all on-hand quantity to be assigned a lot/serial. [product.py:46-65]()

---

### Implementation

- `stock.lot.standard_price`: lot-specific cost for valuation. [stock_lot.py:13-19]()
- `stock.lot.total_value` and `avg_cost` computed by applying product cost method restricted to moves related to this lot. [stock_lot.py:21-45]()
- Updating lot standard price invokes `_update_standard_price()` which calls the cost method application for the lot. [stock_lot.py:65-85]()
- Valuation fields on lots are computed in context of `lot_id`. This enables per-lot cost tracking for FIFO and AVCO methods. [stock_lot.py:23-50]()

---

Sources:
- [addons/stock_account/models/product.py:24-80]()
- [addons/stock_account/models/stock_lot.py:6-110]()

---

## Periodic Closing Procedure

For companies using periodic inventory valuation, discrepancies between stock accounting and physical inventory values are corrected during the stock closing process.

### Closing Flow

- `res.company.action_close_stock_valuation()` creates a journal entry to adjust inventory asset accounts. [res_company.py:50-85]()
- Inventory value computed from products' `total_value` considering stock quantities and valuations. [res_company.py:35-50]()
- The system also manages reclassification accounting entries for location-to-location stock moves within the company. [res_company.py:80-140]()
- A scheduled cron job (`_cron_post_stock_valuation()`) performs closing automatically for companies on daily or monthly closing frequencies. [res_company.py:135-152]()

---

Sources:
- [addons/stock_account/models/res_company.py:35-139]()

---

## Stock Valuation Report

Odoo provides a reporting interface to show inventory valuation and compare it with accounting entries, including valuation variation over time.

### Report Components

- **Frontend Controller**: Handles UI logic for date filtering and interaction with backend. Implemented in the JS controller `StockValuationReportController`. [static/src/stock_valuation/controller.js:7-93]()
- **Abstract Model**: `stock_account.stock.valuation.report` provides data aggregation for the report. [report/stock_valuation_report.py:6-9]()
- **Main Report Logic**: `_get_report_data()` computes initial balance, ending inventory value, and variance using product total values and posted accounting entries. [report/stock_valuation_report.py:28-153]()

---

Sources:
- [addons/stock_account/report/stock_valuation_report.py:6-153]()
- [addons/stock_account/static/src/stock_valuation/controller.js:7-93]()

---

# Summary Diagram: Linking Natural Language to Code Entities

```mermaid
graph TD
  PL1["ProductConfig: cost_method, lot_valuated"]
  SM1["StockMove: _action_done(), _set_value(), _get_value_data(), _create_account_move()"]
  VAL_ENGINE["Valuation: _run_standard_batch(), _run_fifo_batch(), _run_avco_batch()"]
  LOT1["StockLot: standard_price, total_value, _update_standard_price"]
  COMP1["Company: action_close_stock_valuation(), _cron_post_stock_valuation()"]
  REP1["StockValuationReport: _get_report_data(), controller.js"]

  PL1 --> VAL_ENGINE
  SM1 --> VAL_ENGINE
  SM1 --> COMP1
  LOT1 --> VAL_ENGINE
  COMP1 --> REP1
```

---

# Detailed Mermaid Flow: Stock Move Valuation and Accounting Integration

```mermaid
flowchart TD
  SM[stock.move] -->|on validate| ActionDone["_action_done()"]
  ActionDone --> SetValue["_set_value()"]
  SetValue --> GetValueData["_get_value_data()"]
  GetValueData -->|Determine cost source| CostSources[
    "1.Manual product.value\n2.Invoice lines\n3.MRP costs\n4.PO quotation\n5.Return move\n6.Standard price"]
  ActionDone --> CreateAM["_create_account_move()"]
  CreateAM --> AM["account.move (journal entry)"]
  AM --> AM_post["_post()"]
  AM_post --> AM_lines["account.move.line (COGS, valuation)"]

  VAL_METHODS["_run_standard(), _run_fifo(), _run_avco()"] --> SM.value
  LotValuation["stock.lot valuation\nstandard_price, total_value"] --> VAL_METHODS

  Closing["res.company.action_close_stock_valuation()"] --> AM
  Closing --> StockValue["current stock value (products.total_value)"]
  Closing --> AccountingValue["current accounting value (posted entries)"]

  Report["_get_report_data()"] --> StockValue
  Report --> AccountingValue
```

---

# References & Sources

- Product cost model and valuation computations: `addons/stock_account/models/product.py` [lines 12-151, 300-590]()
- Stock move valuation and accounting integration: `addons/stock_account/models/stock_move.py` [lines 19-75, 150-200, 320-400]()
- Lot valuation implementation: `addons/stock_account/models/stock_lot.py` [lines 6-111]()
- Company and periodic closing logic: `addons/stock_account/models/res_company.py` [lines 8-150]()
- Account move extensions for COGS lines: `addons/sale_stock/models/account_move.py`
- Stock valuation report and UI controller: `addons/stock_account/report/stock_valuation_report.py`, `addons/stock_account/static/src/stock_valuation/controller.js`
- Automated tests with valuation scenarios: `addons/stock_account/tests/test_stockvaluation.py` and `test_lot_valuation.py`

---

This completes the documentation for section 4.3.2 "Stock Valuation".

---

