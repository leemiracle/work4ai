<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page POS Backend · fetched 2026-11-17 -->

# POS Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/l10n_fr_pos_cert/tests/test_hash.py](addons/l10n_fr_pos_cert/tests/test_hash.py)
- [addons/l10n_in_pos/tests/test_pos_flow.py](addons/l10n_in_pos/tests/test_pos_flow.py)
- [addons/mrp_account/models/stock_move.py](addons/mrp_account/models/stock_move.py)
- [addons/point_of_sale/data/mail_template_data.xml](addons/point_of_sale/data/mail_template_data.xml)
- [addons/point_of_sale/data/point_of_sale_data.xml](addons/point_of_sale/data/point_of_sale_data.xml)
- [addons/point_of_sale/data/scenarios/bakery_data.xml](addons/point_of_sale/data/scenarios/bakery_data.xml)
- [addons/point_of_sale/models/pos_config.py](addons/point_of_sale/models/pos_config.py)
- [addons/point_of_sale/models/pos_order.py](addons/point_of_sale/models/pos_order.py)
- [addons/point_of_sale/models/pos_session.py](addons/point_of_sale/models/pos_session.py)
- [addons/point_of_sale/models/product_attribute.py](addons/point_of_sale/models/product_attribute.py)
- [addons/point_of_sale/models/res_config_settings.py](addons/point_of_sale/models/res_config_settings.py)
- [addons/point_of_sale/receipt/pos_order_receipt.py](addons/point_of_sale/receipt/pos_order_receipt.py)
- [addons/point_of_sale/receipt/pos_order_receipt.xml](addons/point_of_sale/receipt/pos_order_receipt.xml)
- [addons/point_of_sale/static/src/app/screens/payment_screen/payment_lines/payment_lines.js](addons/point_of_sale/static/src/app/screens/payment_screen/payment_lines/payment_lines.js)
- [addons/point_of_sale/static/src/app/screens/payment_screen/payment_screen.js](addons/point_of_sale/static/src/app/screens/payment_screen/payment_screen.js)
- [addons/point_of_sale/static/src/app/screens/payment_screen/payment_screen.xml](addons/point_of_sale/static/src/app/screens/payment_screen/payment_screen.xml)
- [addons/point_of_sale/static/src/app/screens/payment_screen/payment_status/payment_status.js](addons/point_of_sale/static/src/app/screens/payment_screen/payment_status/payment_status.js)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/order_details_dialog/order_details_dialog.js](addons/point_of_sale/static/src/app/screens/ticket_screen/order_details_dialog/order_details_dialog.js)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/progress_bar/progress_bar.js](addons/point_of_sale/static/src/app/screens/ticket_screen/progress_bar/progress_bar.js)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/progress_bar/progress_bar.scss](addons/point_of_sale/static/src/app/screens/ticket_screen/progress_bar/progress_bar.scss)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/progress_bar/progress_bar.xml](addons/point_of_sale/static/src/app/screens/ticket_screen/progress_bar/progress_bar.xml)
- [addons/point_of_sale/static/src/app/utils/printer/generate_printer_data.js](addons/point_of_sale/static/src/app/utils/printer/generate_printer_data.js)
- [addons/point_of_sale/static/tests/pos/tours/order_receipt.js](addons/point_of_sale/static/tests/pos/tours/order_receipt.js)
- [addons/point_of_sale/static/tests/unit/components/popup/order_details_dialog.test.js](addons/point_of_sale/static/tests/unit/components/popup/order_details_dialog.test.js)
- [addons/point_of_sale/static/tests/unit/data/pos_config.data.js](addons/point_of_sale/static/tests/unit/data/pos_config.data.js)
- [addons/point_of_sale/static/tests/unit/data/pos_payment_method.data.js](addons/point_of_sale/static/tests/unit/data/pos_payment_method.data.js)
- [addons/point_of_sale/static/tests/unit/data/res_currency.data.js](addons/point_of_sale/static/tests/unit/data/res_currency.data.js)
- [addons/point_of_sale/static/tests/unit/scenarios/payment_screen_flow.test.js](addons/point_of_sale/static/tests/unit/scenarios/payment_screen_flow.test.js)
- [addons/point_of_sale/static/tests/unit/ui_utils.js](addons/point_of_sale/static/tests/unit/ui_utils.js)
- [addons/point_of_sale/static/tests/unit/utils.js](addons/point_of_sale/static/tests/unit/utils.js)
- [addons/point_of_sale/tests/test_order_receipt.py](addons/point_of_sale/tests/test_order_receipt.py)
- [addons/point_of_sale/tests/test_point_of_sale_flow.py](addons/point_of_sale/tests/test_point_of_sale_flow.py)
- [addons/point_of_sale/tests/test_pos_accounting.py](addons/point_of_sale/tests/test_pos_accounting.py)
- [addons/point_of_sale/tests/test_pos_basic_config.py](addons/point_of_sale/tests/test_pos_basic_config.py)
- [addons/point_of_sale/views/res_config_settings_views.xml](addons/point_of_sale/views/res_config_settings_views.xml)
- [addons/pos_bancontact_pay/static/tests/unit/app/pos_store.test.js](addons/pos_bancontact_pay/static/tests/unit/app/pos_store.test.js)
- [addons/pos_loyalty/tests/test_order_receipt.py](addons/pos_loyalty/tests/test_order_receipt.py)
- [addons/pos_mrp/models/__init__.py](addons/pos_mrp/models/__init__.py)
- [addons/pos_mrp/models/pos_order_line.py](addons/pos_mrp/models/pos_order_line.py)
- [addons/pos_mrp/models/stock_picking.py](addons/pos_mrp/models/stock_picking.py)
- [addons/pos_mrp/tests/test_pos_mrp_flow.py](addons/pos_mrp/tests/test_pos_mrp_flow.py)
- [addons/pos_online_payment_self_order/controllers/payment_portal.py](addons/pos_online_payment_self_order/controllers/payment_portal.py)
- [addons/pos_online_payment_self_order/models/pos_order.py](addons/pos_online_payment_self_order/models/pos_order.py)
- [addons/pos_online_payment_self_order/static/src/app/services/self_order_service.js](addons/pos_online_payment_self_order/static/src/app/services/self_order_service.js)
- [addons/pos_restaurant/models/pos_config.py](addons/pos_restaurant/models/pos_config.py)
- [addons/pos_restaurant/models/res_config_settings.py](addons/pos_restaurant/models/res_config_settings.py)
- [addons/pos_restaurant/views/res_config_settings_views.xml](addons/pos_restaurant/views/res_config_settings_views.xml)
- [addons/pos_sale/models/pos_order.py](addons/pos_sale/models/pos_order.py)
- [addons/pos_sale/models/sale_order.py](addons/pos_sale/models/sale_order.py)
- [addons/pos_sale/static/src/app/components/screens/product_screen/control_buttons/control_buttons.js](addons/pos_sale/static/src/app/components/screens/product_screen/control_buttons/control_buttons.js)
- [addons/pos_sale/static/src/app/services/pos_store.js](addons/pos_sale/static/src/app/services/pos_store.js)
- [addons/pos_sale/static/tests/tours/pos_sale_tour.js](addons/pos_sale/static/tests/tours/pos_sale_tour.js)
- [addons/pos_sale/static/tests/tours/utils/pos_sale_utils.js](addons/pos_sale/static/tests/tours/utils/pos_sale_utils.js)
- [addons/pos_sale/static/tests/unit/data/product_product.data.js](addons/pos_sale/static/tests/unit/data/product_product.data.js)
- [addons/pos_sale/static/tests/unit/data/product_template.data.js](addons/pos_sale/static/tests/unit/data/product_template.data.js)
- [addons/pos_sale/static/tests/unit/data/sale_order.data.js](addons/pos_sale/static/tests/unit/data/sale_order.data.js)
- [addons/pos_sale/static/tests/unit/data/sale_order_line.data.js](addons/pos_sale/static/tests/unit/data/sale_order_line.data.js)
- [addons/pos_sale/static/tests/unit/scenarios/pos_sale_flow.test.js](addons/pos_sale/static/tests/unit/scenarios/pos_sale_flow.test.js)
- [addons/pos_sale/static/tests/unit/scenarios/quotation_list_flow.test.js](addons/pos_sale/static/tests/unit/scenarios/quotation_list_flow.test.js)
- [addons/pos_sale/static/tests/unit/services/pos_store.test.js](addons/pos_sale/static/tests/unit/services/pos_store.test.js)
- [addons/pos_sale/static/tests/unit/ui_utils.js](addons/pos_sale/static/tests/unit/ui_utils.js)
- [addons/pos_sale/tests/test_pos_sale_flow.py](addons/pos_sale/tests/test_pos_sale_flow.py)
- [addons/pos_sale_stock/models/pos_order.py](addons/pos_sale_stock/models/pos_order.py)
- [addons/pos_sale_stock/models/pos_order_line.py](addons/pos_sale_stock/models/pos_order_line.py)
- [addons/pos_sale_stock/models/sale_order.py](addons/pos_sale_stock/models/sale_order.py)
- [addons/pos_sale_stock/static/src/app/services/pos_store.js](addons/pos_sale_stock/static/src/app/services/pos_store.js)
- [addons/pos_sale_stock/static/tests/tours/pos_sale_stock_tour.js](addons/pos_sale_stock/static/tests/tours/pos_sale_stock_tour.js)
- [addons/pos_sale_stock/tests/test_pos_sale_flow.py](addons/pos_sale_stock/tests/test_pos_sale_flow.py)
- [addons/pos_sale_stock/tests/test_pos_sale_lot.py](addons/pos_sale_stock/tests/test_pos_sale_lot.py)
- [addons/pos_self_order/controllers/orders.py](addons/pos_self_order/controllers/orders.py)
- [addons/pos_self_order/data/mail_template_data.xml](addons/pos_self_order/data/mail_template_data.xml)
- [addons/pos_self_order/data/preset_data.xml](addons/pos_self_order/data/preset_data.xml)
- [addons/pos_self_order/models/pos_order.py](addons/pos_self_order/models/pos_order.py)
- [addons/pos_self_order/models/pos_preset.py](addons/pos_self_order/models/pos_preset.py)
- [addons/pos_self_order/models/res_partner.py](addons/pos_self_order/models/res_partner.py)
- [addons/pos_self_order/receipt/pos_order_receipt.xml](addons/pos_self_order/receipt/pos_order_receipt.xml)
- [addons/pos_self_order/static/src/app/components/preset_info_popup/preset_info_popup.scss](addons/pos_self_order/static/src/app/components/preset_info_popup/preset_info_popup.scss)
- [addons/pos_self_order/static/src/overrides/models/pos_store.js](addons/pos_self_order/static/src/overrides/models/pos_store.js)
- [addons/pos_self_order/static/tests/pos/pos_self_order_tour.js](addons/pos_self_order/static/tests/pos/pos_self_order_tour.js)
- [addons/pos_self_order/static/tests/tours/self_order_kiosk_tour.js](addons/pos_self_order/static/tests/tours/self_order_kiosk_tour.js)
- [addons/pos_self_order/static/tests/tours/self_order_mobile_tour.js](addons/pos_self_order/static/tests/tours/self_order_mobile_tour.js)
- [addons/pos_self_order/static/tests/tours/self_order_prices_tour.js](addons/pos_self_order/static/tests/tours/self_order_prices_tour.js)
- [addons/pos_self_order/static/tests/tours/utils/combo_page_util.js](addons/pos_self_order/static/tests/tours/utils/combo_page_util.js)
- [addons/pos_self_order/tests/self_order_common_test.py](addons/pos_self_order/tests/self_order_common_test.py)
- [addons/pos_self_order/tests/test_self_order_attribute.py](addons/pos_self_order/tests/test_self_order_attribute.py)
- [addons/pos_self_order/tests/test_self_order_combo.py](addons/pos_self_order/tests/test_self_order_combo.py)
- [addons/pos_self_order/tests/test_self_order_controller.py](addons/pos_self_order/tests/test_self_order_controller.py)
- [addons/pos_self_order/tests/test_self_order_kiosk.py](addons/pos_self_order/tests/test_self_order_kiosk.py)
- [addons/pos_self_order/tests/test_self_order_mobile.py](addons/pos_self_order/tests/test_self_order_mobile.py)
- [addons/pos_self_order/tests/test_self_order_prices.py](addons/pos_self_order/tests/test_self_order_prices.py)
- [addons/pos_self_order/views/pos_preset_view.xml](addons/pos_self_order/views/pos_preset_view.xml)
- [addons/pos_stock/models/pos_config.py](addons/pos_stock/models/pos_config.py)
- [addons/pos_stock/models/pos_order.py](addons/pos_stock/models/pos_order.py)
- [addons/pos_stock/models/pos_order_line.py](addons/pos_stock/models/pos_order_line.py)
- [addons/pos_stock/models/stock_move.py](addons/pos_stock/models/stock_move.py)
- [addons/pos_stock/models/stock_picking.py](addons/pos_stock/models/stock_picking.py)
- [addons/pos_stock/receipt/pos_order_receipt.py](addons/pos_stock/receipt/pos_order_receipt.py)
- [addons/pos_stock/static/src/app/components/product_info_banner/product_info_banner.xml](addons/pos_stock/static/src/app/components/product_info_banner/product_info_banner.xml)
- [addons/pos_stock/static/src/app/models/pos_order.js](addons/pos_stock/static/src/app/models/pos_order.js)
- [addons/pos_stock/tests/__init__.py](addons/pos_stock/tests/__init__.py)
- [addons/pos_stock/tests/test_anglo_saxon.py](addons/pos_stock/tests/test_anglo_saxon.py)
- [addons/pos_stock/tests/test_pos_picking_backorder.py](addons/pos_stock/tests/test_pos_picking_backorder.py)
- [addons/pos_stock/tests/test_pos_stock_basic_config.py](addons/pos_stock/tests/test_pos_stock_basic_config.py)
- [addons/pos_stock/tests/test_pos_stock_flow.py](addons/pos_stock/tests/test_pos_stock_flow.py)
- [addons/pos_stock/tests/test_pos_stock_order_receipt.py](addons/pos_stock/tests/test_pos_stock_order_receipt.py)
- [addons/pos_stock/tests/test_res_config_settings.py](addons/pos_stock/tests/test_res_config_settings.py)
- [addons/sale_mrp_margin/tests/test_sale_mrp_flow.py](addons/sale_mrp_margin/tests/test_sale_mrp_flow.py)
- [addons/stock_fleet/views/stock_picking_type.xml](addons/stock_fleet/views/stock_picking_type.xml)

</details>



## Purpose and Scope

This document covers the backend architecture of the Point of Sale (POS) system in Odoo, focusing on the server-side models, business logic, and integration with accounting and inventory systems. It explains the implementation of the key models `pos.order` and `pos.session`, the order processing pipeline, session management and closing, configuration options via `pos.config`, integration with self-order and sale orders, and reporting facilities.

The page aims to provide in-depth technical details about the data flow, key methods, and interactions between the components in the POS backend. For frontend interactions, see [POS Frontend (4.2.3.1)](4.2.3.1). For accounting details, see [Core Accounting (4.1.1)](4.1.1).

---

## Core Models

The POS backend primarily relies on two main models: `pos.order` for sales transactions and `pos.session` for terminal shift management.

### pos.order Model

The `pos.order` model encapsulates individual sales transactions occurring during a POS session. It includes fields to store order details, lines, payments, fiscal data, and integration references.

**Key implementation details:**

- Defined in `addons/point_of_sale/models/pos_order.py` as `class PosOrder(models.Model)` starting at line 26.
- Inherits mixins like `portal.mixin`, `pos.bus.mixin`, `pos.order.receipt`, `pos.load.mixin`, and `mail.thread` which provide portal access, bus notifications, receipt generation, bulk load utilities, and messaging capabilities.
- Core fields include `name` (order reference), `session_id` (link to `pos.session`), `partner_id` (customer), `lines` (order lines), `payment_ids` (payments), `amount_total`, `amount_paid`, `state` (e.g. draft, paid, done), `account_move` (linked invoice), and `uuid` for frontend synchronization.
- The `source` field is extended by `pos_self_order` module to include values like `'mobile'` and `'kiosk'` for self-order scenarios [addons/pos_self_order/models/pos_order.py:13-20]().
- Orders belonging to closed sessions are re-routed to open sessions dynamically by `_get_valid_session()` to ensure continuous recording [addons/point_of_sale/models/pos_order.py:33-55]().
- Orders can be created or updated by `_process_order()` which applies changes including lines and payment updates from frontend JSON data. It ensures idempotency by handling commands appropriately and updating external UUID mappings [addons/point_of_sale/models/pos_order.py:66-135]().
- `_process_saved_order()` finalizes the order processing by computing prices, marking as paid, adjusting stock levels, and generating invoices if applicable [addons/point_of_sale/models/pos_order.py:136-146]().
- Supports signals and notifications for self-order receipts and order state changes using methods like `_send_notification()` in the self-order extension [addons/pos_self_order/models/pos_order.py:50-84]().

**Typical Fields:**

|Field|Description|
|-|-|
|`name`|Order reference string|
|`session_id`|Many2one link to `pos.session`|
|`partner_id`|Customer partner|
|`lines`|One2many to `pos.order.line` representing order lines|
|`payment_ids`|One2many to `pos.payment` for payment records|
|`amount_total`|Total amount including taxes|
|`amount_paid`|Amount paid by the customer|
|`state`|Order workflow state (draft, paid, done, cancel)|
|`account_move`|Link to accounting invoice if invoiced|
|`uuid`|Unique identifier for frontend/backend synchronization|
|`source`|Indicates origin of order, e.g., pos, mobile, kiosk|

Sources: [addons/point_of_sale/models/pos_order.py:24-166](), [addons/pos_self_order/models/pos_order.py:12-46](), [addons/pos_self_order/models/pos_order.py:51-100]()

### pos.session Model

The `pos.session` model represents a working period during which orders are registered. It manages session lifecycle, financial reconciliation, and posting of aggregated accounting entries.

**Key implementation details:**

- Defined in `addons/point_of_sale/models/pos_session.py` as `class PosSession(models.Model)` starting at line 14.
- Manages the session state workflow:
  - `opening_control` — preparatory phase before orders
  - `opened` — active session accepting orders
  - `closing_control` — pre-closing phase for reconciliation
  - `closed` — finalized and posted session
- Fields include:
  - `config_id` — link to the POS configuration
  - `move_id` (and other move fields) for consolidated accounting entries
  - `opening_balance` and `closing_balance` for cash control
  - `order_ids` — all orders belonging to this session
  - Payment methods available during the session
- Closing a session triggers creation of journal entries, posts refunds and corrections, and can aggregate stock pickings if configured [addons/point_of_sale/models/pos_session.py:50-102]().
- Notifications are sent on session closing to inform connected frontends [addons/point_of_sale/models/pos_session.py:147-153]().
- The method `action_pos_session_closing_control()` manages transition toward closing and posting [addons/point_of_sale/models/pos_session.py:80-100]().
- The session is linked to accounting moves via `sale_move_ids`, `refund_move_ids`, and `correction_move_ids`.

**Typical Fields:**

|Field|Description|
|-|-|
|`state`|Session state (opening_control, opened, closing_control, closed)|
|`config_id`|POS Configuration reference|
|`user_id`|User who opened the session|
|`start_at`, `stop_at`|Start and stop timestamps|
|`opening_balance`, `closing_balance`|Cash register balances|
|`order_ids`|Orders in this session|
|`sale_move_ids`, `refund_move_ids`|Linked journal entries for sales and refunds|

Sources: [addons/point_of_sale/models/pos_session.py:14-125]()

### Data Structure Diagram

```mermaid
classDiagram
    class pos_session {
        +Selection state
        +Many2one config_id
        +Many2one user_id
        +Datetime start_at
        +Datetime stop_at
        +Monetary opening_balance
        +Monetary closing_balance
        +One2many order_ids
        +One2many sale_move_ids
        +action_pos_session_closing_control()
    }
    class pos_order {
        +Char name
        +Char uuid
        +Many2one session_id
        +Many2one partner_id
        +One2many lines
        +One2many payment_ids
        +Float amount_total
        +Float amount_paid
        +Selection state
        +Boolean to_invoice
        +Many2one account_move
        +Selection source
        +_process_order()
        +_process_saved_order()
    }
    class pos_config {
        +Many2one sale_journal_id
        +Many2one closing_journal_id
        +Many2one invoice_journal_id
        +Many2one picking_type_id
        +Many2many payment_method_ids
    }
    class pos_order_line {
        +Many2one product_id
        +Float qty
        +Float price_unit
        +Many2one order_id
        +Char name
        +Float price_subtotal
        +Float price_subtotal_incl
    }
    pos_session --> "pos.config" : config_id
    pos_session --> "pos.order" : order_ids
    pos_order --> "pos.session" : session_id
    pos_order --> "pos.order.line" : lines
    pos_order --> "pos.payment" : payment_ids
    pos_order_line --> "pos.order" : order_id
    pos_order --> "account.move" : account_move
```

Sources: [addons/point_of_sale/models/pos_order.py:24-166](), [addons/point_of_sale/models/pos_session.py:14-125](), [addons/point_of_sale/models/pos_config.py:22-130](), [addons/pos_self_order/models/pos_order.py:12-18]()

---

## Order Processing Pipeline

The POS backend processes orders received from the frontend through a comprehensive pipeline to ensure data consistency, order creation/update, payment reconciliation, stock movements, invoice generation, and notification.

### High-Level Overview

```mermaid
sequenceDiagram
    participant Frontend
    participant PosOrder as pos.order
    participant PosSession as pos.session
    participant Stock as stock.picking
    participant AccountMove as account.move

    Frontend->>PosOrder: _process_order(order_data)
    PosOrder->>PosSession: _get_valid_session() [if session closed]
    PosOrder->>PosOrder: create() or update write()
    PosOrder->>PosOrder: _update_lines(lines + payments)
    PosOrder->>PosSession: validate session state
    PosOrder->>PosOrder: _process_payment_lines()
    PosOrder->>PosOrder: _process_saved_order()
    PosOrder->>PosOrder: action_pos_order_paid()
    PosOrder->>Stock: _create_order_picking()
    Stock->>Stock: _create_moves_from_order_lines()
    PosOrder->>AccountMove: _generate_order_invoice() [if to_invoice=True]
    PosOrder->>PosOrder: _send_notification() (self-order only)
```

### Order Synchronization and Processing

- `_process_order(order, existing_order)` is invoked by the RPC API when frontend data arrives. Depending on whether the order exists, it either creates or updates a `pos.order`.
- If the linked `pos.session` is closed or closing, `_get_valid_session` searches for an open session with the same config to associate the order.
- The method handles:
  - Mapping frontend UUIDs to existing database records for related models via the `record_uuid_mapping` dictionary.
  - Execution of Odoo ORM commands (`Command.CREATE`, `Command.UPDATE`, `Command.DELETE`) on order lines and payments to reflect frontend changes.
  - Updates the order's core fields and adjusts the session association if changed.
- After creation or update, `_process_payment_lines` reconciles payments with the session.
- The final step is calling `_process_saved_order(draft)` which:
  - Computes prices,
  - Sets the order as paid if applicable,
  - Updates product quantities,
  - Calculates real-time costs,
  - Triggers invoice creation if requested.
- This workflow ensures the backend order state mirrors the frontend and triggers downstream accounting and inventory processes.
- For refund orders, special logic applies during processing to handle negative values and states.
- It also handles concurrency issues and ensures idempotency of operations.

Sources: [addons/point_of_sale/models/pos_order.py:57-135]()

### Invoicing, Stock Movements, and Payment Processing

- Once the order is finalized:
  - `action_pos_order_paid()` marks the order as paid and triggers workflows (not detailed here).
  - `_create_order_picking()` creates `stock.picking` records for physical goods delivery based on order lines. Only storable products generate picking lines [addons/point_of_sale/models/stock_picking.py:30-75]().
  - If the customer requested invoicing (`to_invoice`), an invoice (`account.move`) is automatically generated and linked to the order.
- Payment lines are reconciled against the session's payment methods and journal entries.

---

## Session Management and Closing

Sessions are crucial to partitioning sales and financial periods in POS.

### Session Lifecycle and Closing

- The session starts in `opening_control` state where initial cash declarations are made.
- Once opened, sales orders can be registered.
- When closing is requested, the session moves to `closing_control` to perform cash reconciliation and prepare accounting entries.
- Finally, the session enters the `closed` state once all entries are posted and validated by the accounting system.
- The method `action_pos_session_closing_control()` handles the transition including creating sales and refund journal entries [addons/point_of_sale/models/pos_session.py:147-152]().
- If configured (`update_stock_at_closing`), stock moves are consolidated during session closure to avoid partial inventory updates.
- After closing, the POS bus notifications send a 'CLOSING_SESSION' event to frontends [addons/point_of_sale/models/pos_session.py:146-153]().
- Session-level reports and metrics are computed from the aggregated orders and accounting entries owned by the session.

---

## Accounting Integration

- Each POS session groups orders and accumulates accounting journal entries.
- Journals are configured via `pos.config`:
  - `journal_id` for sales transactions,
  - `closing_journal_id` for closing moves,
  - `invoice_journal_id` for billing invoices.
- Payment methods link to journals for correct accounting distribution.
- The session maintains links to all related accounting moves (`sale_move_ids`, `refund_move_ids`, `correction_move_ids`) to allow financial reconciliation and audit trails.

---

## Configuration (pos.config)

`pos.config` controls terminal-specific settings:

- Located in `addons/point_of_sale/models/pos_config.py` (`class PosConfig` starting at line 22).
- Holds references to journals used for sales, closing, and invoicing.
- Sets warehouse and stock picking types to define inventory flow.
- Defines payment methods available for use by the POS interface.
- Configures UI parameters like tax calculation modes, auto printing, category filters.
- Also stores sequences used for numbering orders, backend order sequences, line and device sequences.
- The configuration is central to linking orders, sessions, and accounting accurately.

---

## Self-Order and Sale-Order Integration

### Self-Order Integration (`pos_self_order`)

- Extends `pos.order` to support self-service order origins (`mobile`, `kiosk`) with fields like `self_ordering_table_id` to identify restaurant tables.
- Implements additional synchronization logic and notifications to update frontend POS interfaces upon changes.
- Provides email receipt sending capabilities for self-orders, including image attachments of the order receipt [addons/pos_self_order/models/pos_order.py:12-142]().
- Typical use case involves asynchronous order creation and payment update flows with relevant notifications sent to devices.

### Sale-Order Integration (`pos_sale`)

- The `sale.order` and `sale.order.line` models are enhanced with `pos.load.mixin` to load sale orders into the POS frontend.
- A linkage exists via `pos_order_line_ids` to track POS order lines originated from sale orders.
- The frontend service `PosStore` manages sale order loading and processing. When a user selects a sale order:
  - Loads sale order data using `load_sale_order_from_pos`
  - Presents options to settle the order now or apply down payments
  - Converts sale order lines to POS lines with tax and attribute handling [addons/pos_sale/static/src/app/services/pos_store.js:13-149]().
- Computes unpaid amounts on sale orders considering POS payments.
- Facilitates seamless sale-POS interaction for multi-channel sales operations.

---

## Reporting

The POS backend includes reporting components such as the `report.point_of_sale.report_saledetails` which generate detailed sales summaries including products, taxes, payments aggregated per session or period.

- Aggregates via ORM and SQL queries from `pos.order.line` and related payment models.
- Provides metrics useful for financial and stock reconciliation and auditing.
- Typically integrated with session closing and backend accounting reports.

---

## Technical Diagrams

### System to Code Entity Mapping Diagram

```mermaid
graph LR
    subgraph POS_Frontend
        UI[Point of Sale UI]
        SelfOrderUI[Self-Order Kiosk/Mobile]
    end

    subgraph Backend
        PosOrder["pos.order (addons/point_of_sale/models/pos_order.py)"]
        PosSession["pos.session (addons/point_of_sale/models/pos_session.py)"]
        PosConfig["pos.config (addons/point_of_sale/models/pos_config.py)"]
        SaleOrder["sale.order (addons/pos_sale/models/sale_order.py)"]
        StockPicking["stock.picking (addons/point_of_sale/models/stock_picking.py)"]
        AccountMove["account.move"]
        PosSelfOrderCtrl["pos_self_order.controllers.orders (addons/pos_self_order/controllers/orders.py)"]
        PosStoreService["pos_sale.static.src.app.services.pos_store (addons/pos_sale/static/src/app/services/pos_store.js)"]
    end

    UI -->|Sync Orders| PosOrder
    SelfOrderUI -->|Process Orders| PosSelfOrderCtrl
    PosSelfOrderCtrl --> PosOrder
    PosOrder --> PosSession
    PosOrder --> StockPicking
    PosOrder --> AccountMove
    PosOrder --> PosSelfOrderCtrl
    UI --> PosStoreService
    PosStoreService --> SaleOrder
    SaleOrder --> PosOrder
    PosStoreService --> PosOrder
    PosOrder --> PosConfig
    PosSession --> PosConfig
```

### Order Lifecycle Through POS Backend Pipeline

```mermaid
sequenceDiagram
    participant Frontend as POS Frontend
    participant Controller as pos_self_order.controllers.orders
    participant PosOrder as pos.order
    participant PosSession as pos.session
    participant Picking as stock.picking
    participant Invoice as account.move

    Frontend->>Controller: /pos-self-order/process-order/<device_type>
    Controller->>PosOrder: Validate and create/update order
    PosOrder->>PosSession: Check session state (_get_valid_session)
    PosOrder->>PosOrder: _process_order (create/update lines, payments)
    PosOrder->>PosOrder: _process_saved_order (compute prices, stock, invoice)
    PosOrder->>Picking: _create_order_picking()
    PosOrder->>Invoice: _generate_order_invoice() [if invoicing]
    PosOrder->>Controller: Send notifications and receipts
```

---

## Summary

The POS backend efficiently manages sales orders, sessions, and their integration into accounting and inventory systems. The `pos.order` and `pos.session` models form the core of its transactional and session logic. The system supports advanced features such as self-order kiosks, sale order integration, automatic invoicing, and consolidated closing operations. Configuration through `pos.config` adapts the system to company needs including journals, warehouses, and payment methods. Notifications and reports ensure real-time updates and historical analyses for seamless business operations.

---

# References

- `addons/point_of_sale/models/pos_order.py:1-162`  
- `addons/point_of_sale/models/pos_session.py:1-125`  
- `addons/point_of_sale/models/pos_config.py:1-130`  
- `addons/pos_self_order/models/pos_order.py:1-142`  
- `addons/pos_self_order/controllers/orders.py:1-34`  
- `addons/pos_sale/models/sale_order.py:1-142`  
- `addons/pos_sale/static/src/app/services/pos_store.js:1-149`  
- `addons/point_of_sale/models/stock_picking.py:10-72`

---

