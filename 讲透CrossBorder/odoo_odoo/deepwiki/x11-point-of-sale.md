<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Point of Sale · fetched 2026-11-17 -->

# Point of Sale

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/l10n_in_pos/tests/test_pos_flow.py](addons/l10n_in_pos/tests/test_pos_flow.py)
- [addons/l10n_vn_edi_viettel_pos/static/src/overrides/components/invoice_button/invoice_button.js](addons/l10n_vn_edi_viettel_pos/static/src/overrides/components/invoice_button/invoice_button.js)
- [addons/l10n_vn_edi_viettel_pos/tests/test_l10n_vn_edi_pos_tour.py](addons/l10n_vn_edi_viettel_pos/tests/test_l10n_vn_edi_pos_tour.py)
- [addons/point_of_sale/data/point_of_sale_data.xml](addons/point_of_sale/data/point_of_sale_data.xml)
- [addons/point_of_sale/data/scenarios/bakery_data.xml](addons/point_of_sale/data/scenarios/bakery_data.xml)
- [addons/point_of_sale/models/pos_config.py](addons/point_of_sale/models/pos_config.py)
- [addons/point_of_sale/models/pos_order.py](addons/point_of_sale/models/pos_order.py)
- [addons/point_of_sale/models/pos_session.py](addons/point_of_sale/models/pos_session.py)
- [addons/point_of_sale/models/product_category.py](addons/point_of_sale/models/product_category.py)
- [addons/point_of_sale/models/res_config_settings.py](addons/point_of_sale/models/res_config_settings.py)
- [addons/point_of_sale/receipt/pos_order_change_receipt.xml](addons/point_of_sale/receipt/pos_order_change_receipt.xml)
- [addons/point_of_sale/receipt/pos_order_receipt.py](addons/point_of_sale/receipt/pos_order_receipt.py)
- [addons/point_of_sale/receipt/pos_order_receipt.xml](addons/point_of_sale/receipt/pos_order_receipt.xml)
- [addons/point_of_sale/receipt/pos_receipt_common.xml](addons/point_of_sale/receipt/pos_receipt_common.xml)
- [addons/point_of_sale/static/src/app/models/pos_order.js](addons/point_of_sale/static/src/app/models/pos_order.js)
- [addons/point_of_sale/static/src/app/plugins/pos_number_buffer_plugin.js](addons/point_of_sale/static/src/app/plugins/pos_number_buffer_plugin.js)
- [addons/point_of_sale/static/src/app/screens/payment_screen/payment_lines/payment_lines.js](addons/point_of_sale/static/src/app/screens/payment_screen/payment_lines/payment_lines.js)
- [addons/point_of_sale/static/src/app/screens/payment_screen/payment_screen.js](addons/point_of_sale/static/src/app/screens/payment_screen/payment_screen.js)
- [addons/point_of_sale/static/src/app/screens/payment_screen/payment_screen.xml](addons/point_of_sale/static/src/app/screens/payment_screen/payment_screen.xml)
- [addons/point_of_sale/static/src/app/screens/payment_screen/payment_status/payment_status.js](addons/point_of_sale/static/src/app/screens/payment_screen/payment_status/payment_status.js)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/invoice_button/invoice_button.js](addons/point_of_sale/static/src/app/screens/ticket_screen/invoice_button/invoice_button.js)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/search_bar/search_bar.scss](addons/point_of_sale/static/src/app/screens/ticket_screen/search_bar/search_bar.scss)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/search_bar/search_bar.xml](addons/point_of_sale/static/src/app/screens/ticket_screen/search_bar/search_bar.xml)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.js](addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.js)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.scss](addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.scss)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.xml](addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.xml)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/tip_cell/tip_cell.xml](addons/point_of_sale/static/src/app/screens/ticket_screen/tip_cell/tip_cell.xml)
- [addons/point_of_sale/static/src/app/services/pos_store.js](addons/point_of_sale/static/src/app/services/pos_store.js)
- [addons/point_of_sale/static/src/app/utils/printer/generate_printer_data.js](addons/point_of_sale/static/src/app/utils/printer/generate_printer_data.js)
- [addons/point_of_sale/static/src/customer_display/root.js](addons/point_of_sale/static/src/customer_display/root.js)
- [addons/point_of_sale/static/tests/pos/tours/barcode_scanning_tour.js](addons/point_of_sale/static/tests/pos/tours/barcode_scanning_tour.js)
- [addons/point_of_sale/static/tests/pos/tours/product_screen_tour.js](addons/point_of_sale/static/tests/pos/tours/product_screen_tour.js)
- [addons/point_of_sale/static/tests/pos/tours/ticket_screen_tour.js](addons/point_of_sale/static/tests/pos/tours/ticket_screen_tour.js)
- [addons/point_of_sale/static/tests/pos/tours/utils/ticket_screen_util.js](addons/point_of_sale/static/tests/pos/tours/utils/ticket_screen_util.js)
- [addons/point_of_sale/static/tests/unit/components/orderline_note_button.test.js](addons/point_of_sale/static/tests/unit/components/orderline_note_button.test.js)
- [addons/point_of_sale/static/tests/unit/components/ticket_screen.test.js](addons/point_of_sale/static/tests/unit/components/ticket_screen.test.js)
- [addons/point_of_sale/static/tests/unit/data/pos_config.data.js](addons/point_of_sale/static/tests/unit/data/pos_config.data.js)
- [addons/point_of_sale/static/tests/unit/data/pos_payment_method.data.js](addons/point_of_sale/static/tests/unit/data/pos_payment_method.data.js)
- [addons/point_of_sale/static/tests/unit/data/res_currency.data.js](addons/point_of_sale/static/tests/unit/data/res_currency.data.js)
- [addons/point_of_sale/static/tests/unit/models/pos_order.test.js](addons/point_of_sale/static/tests/unit/models/pos_order.test.js)
- [addons/point_of_sale/static/tests/unit/scenarios/payment_screen_flow.test.js](addons/point_of_sale/static/tests/unit/scenarios/payment_screen_flow.test.js)
- [addons/point_of_sale/static/tests/unit/ui_utils.js](addons/point_of_sale/static/tests/unit/ui_utils.js)
- [addons/point_of_sale/static/tests/unit/utils.js](addons/point_of_sale/static/tests/unit/utils.js)
- [addons/point_of_sale/tests/test_frontend.py](addons/point_of_sale/tests/test_frontend.py)
- [addons/point_of_sale/tests/test_order_receipt.py](addons/point_of_sale/tests/test_order_receipt.py)
- [addons/point_of_sale/tests/test_point_of_sale_flow.py](addons/point_of_sale/tests/test_point_of_sale_flow.py)
- [addons/point_of_sale/tests/test_pos_accounting.py](addons/point_of_sale/tests/test_pos_accounting.py)
- [addons/point_of_sale/tests/test_pos_product_variants.py](addons/point_of_sale/tests/test_pos_product_variants.py)
- [addons/point_of_sale/views/res_config_settings_views.xml](addons/point_of_sale/views/res_config_settings_views.xml)
- [addons/pos_hr/static/tests/unit/components/screens/ticket_screen.test.js](addons/pos_hr/static/tests/unit/components/screens/ticket_screen.test.js)
- [addons/pos_loyalty/tests/test_order_receipt.py](addons/pos_loyalty/tests/test_order_receipt.py)
- [addons/pos_restaurant/models/pos_config.py](addons/pos_restaurant/models/pos_config.py)
- [addons/pos_restaurant/models/res_config_settings.py](addons/pos_restaurant/models/res_config_settings.py)
- [addons/pos_restaurant/receipt/pos_order_change_receipt.xml](addons/pos_restaurant/receipt/pos_order_change_receipt.xml)
- [addons/pos_restaurant/receipt/pos_order_receipt.py](addons/pos_restaurant/receipt/pos_order_receipt.py)
- [addons/pos_restaurant/static/src/app/screens/product_screen/product_screen.js](addons/pos_restaurant/static/src/app/screens/product_screen/product_screen.js)
- [addons/pos_restaurant/static/src/app/services/pos_store.js](addons/pos_restaurant/static/src/app/services/pos_store.js)
- [addons/pos_restaurant/static/src/app/utils/devices_synchronisation.js](addons/pos_restaurant/static/src/app/utils/devices_synchronisation.js)
- [addons/pos_restaurant/static/src/app/utils/printer/generate_printer_data.js](addons/pos_restaurant/static/src/app/utils/printer/generate_printer_data.js)
- [addons/pos_restaurant/static/tests/unit/components/product_screen.test.js](addons/pos_restaurant/static/tests/unit/components/product_screen.test.js)
- [addons/pos_restaurant/static/tests/unit/services/pos_service.test.js](addons/pos_restaurant/static/tests/unit/services/pos_service.test.js)
- [addons/pos_restaurant/views/res_config_settings_views.xml](addons/pos_restaurant/views/res_config_settings_views.xml)
- [addons/pos_self_order/receipt/pos_order_change_receipt.xml](addons/pos_self_order/receipt/pos_order_change_receipt.xml)
- [addons/pos_self_order/receipt/pos_order_receipt.py](addons/pos_self_order/receipt/pos_order_receipt.py)
- [addons/pos_self_order/static/src/overrides/utils/printer/generate_printer_data.js](addons/pos_self_order/static/src/overrides/utils/printer/generate_printer_data.js)
- [addons/pos_self_order/static/tests/unit/services/preparation_receipt.test.js](addons/pos_self_order/static/tests/unit/services/preparation_receipt.test.js)
- [addons/pos_stock/models/__init__.py](addons/pos_stock/models/__init__.py)
- [addons/pos_stock/models/product_category.py](addons/pos_stock/models/product_category.py)
- [addons/pos_stock/models/product_removal.py](addons/pos_stock/models/product_removal.py)
- [addons/pos_stock/static/src/app/models/pos_order.js](addons/pos_stock/static/src/app/models/pos_order.js)
- [addons/pos_stock/static/src/app/services/pos_store.js](addons/pos_stock/static/src/app/services/pos_store.js)
- [addons/pos_stock/static/tests/pos/tours/barcode_scanning_tour.js](addons/pos_stock/static/tests/pos/tours/barcode_scanning_tour.js)
- [addons/pos_stock/static/tests/pos/tours/product_screen_tour.js](addons/pos_stock/static/tests/pos/tours/product_screen_tour.js)
- [addons/pos_stock/tests/test_frontend.py](addons/pos_stock/tests/test_frontend.py)
- [addons/pos_stock/tests/test_pos_stock_order_receipt.py](addons/pos_stock/tests/test_pos_stock_order_receipt.py)

</details>



The Point of Sale (POS) system in Odoo provides a user-friendly and highly extensible platform for managing sales transactions across retail and restaurant environments. Built for robustness and flexibility, it supports online and offline operation modes, hardware integration, advanced configuration, loyalty programs, and modern interfaces such as self-order kiosks.

This page offers a high-level overview of the POS architecture and key subsystems, linking to detailed child pages for deeper technical coverage.

## Overview

Odoo's POS is a comprehensive system composed of a modern JavaScript frontend built with Owl and a powerful Python backend using Odoo's ORM. The frontend renders interactive UI components and maintains reactive application state, while the backend manages core models such as `pos.order`, `pos.session`, and `pos.config`. These models handle order processing, session management, accounting integration, and configuration.

Notable features include:

- An offline-first design enabling data synchronization with conflict resolution.
- Rich product and order capabilities supporting combos, variants, and modifiers.
- Seamless hardware integration with printers, scales, barcode scanners.
- Extensions for restaurants including floor plans, table management, and kitchen printing.
- Self-order kiosk support for customer autonomy.
- Loyalty program integration with gift cards, coupons, and promotional campaigns.
- IoT integration linking point-of-sale hardware using proxies and polling.

For detailed technical coverage, this overview is supplemented by two child pages:

- [POS Frontend](#4.2.3.1) — Covers the frontend services including `PosStore`, order management, product/payment/ticket screens, popups, restaurant extensions, loyalty features, and IndexedDB synchronization.
- [POS Backend](#4.2.3.2) — Details backend models `pos.order` and `pos.session`, session workflows, accounting integration, configuration, self-order and sale order linkage, and reporting.

## Architecture

The POS system is organized as a bifurcated frontend/backend design, communicating via RPC and WebSocket protocols to provide real-time updates and offline resilience.

### Frontend Architecture

The front-end is a reactive Owl.js application managing POS state, UI, and local data storage. The core service is the `PosStore`, which orchestrates data flow, manages orders and sessions, synchronizes with the backend, handles offline order queues, hardware devices, and UI navigation.

```mermaid
graph TD
    subgraph "POS Frontend (JavaScript)"
        PosStore["PosStore Service<br/>addons/point_of_sale/static/src/app/services/pos_store.js"]
        PosOrder["PosOrder Model<br/>addons/point_of_sale/static/src/app/models/pos_order.js"]
        UIComponents["UI Components<br/>ProductScreen, PaymentScreen, TicketScreen"]
        IndexedDB["IndexedDB Cache<br/>(pos_data service)"]
        Services["Services<br/>number_buffer, barcode_reader, hardware_proxy, printer, bus_service"]
        Router["Router Service<br/>pos_router_plugin"]
    end

    PosStore --> PosOrder : "Manages order state and business logic"
    PosStore --> UIComponents : "Provides reactive UI state and user interaction"
    PosStore --> IndexedDB : "Caches data locally for offline operation"
    PosStore --> Services : "Interfaces with hardware and input services"
    PosStore --> Router : "Handles URL navigation and screen routing"

    UIComponents --> PosOrder : "User interacts with order data"
    UIComponents --> PosStore : "Triggers state changes and commands"

    IndexedDB <--> BackendRPC["Backend RPC"] : "Data synchronization, fetch and push"
    Services <--> BackendWS["Backend WebSocket"] : "Real-time event notifications and updates"
```

**`PosStore` Service**  
Defined in `addons/point_of_sale/static/src/app/services/pos_store.js`, `PosStore` is the main reactive state container for the POS frontend. It manages the lifecycle of orders, customer data, synchronization queues, hardware interactions, and UI state. It integrates core plugins for routing, customer display terminals, access rights, plus services for barcode reading, dialogs, notifications, and sound effects [addons/point_of_sale/static/src/app/services/pos_store.js:1-176]().  

**UI Components and Screens**  
The frontend UI includes:

- **ProductScreen**: Product selection and configuration, including combos and loyalty integration.
- **PaymentScreen**: Handles payment input, validation, and tip management.
- **TicketScreen**: Provides order browsing, refund handling, and filtering.

These components interact with `PosStore` and `PosOrder` to ensure consistent state and user experience. Various popup dialogs enrich workflow flexibility. The POS frontend also manages offline order queueing and reload states.

For all UI and frontend code details, consult [POS Frontend](#4.2.3.1).

---

### Backend Architecture

The backend is implemented with the Odoo ORM in Python, defining models encapsulating the POS workflow and accounting integration.

```mermaid
graph TD
    subgraph "POS Backend (Python)"
        PosOrder["pos.order Model<br/>addons/point_of_sale/models/pos_order.py"]
        PosSession["pos.session Model<br/>addons/point_of_sale/models/pos_session.py"]
        PosConfig["pos.config Model<br/>addons/point_of_sale/models/pos_config.py"]
        PosPayment["pos.payment Model<br/>(not shown)"]
    end

    PosOrder --> AccountMove["account.move"] : "Generates invoices and journal entries"
    PosOrder --> StockPicking["stock.picking"] : "Manages stock movements"
    PosOrder --> PosSession : "Belongs to POS session"
    PosOrder --> PosPayment : "Includes payment details"

    PosSession --> PosConfig : "Configured by POS settings"
    PosSession --> AccountMove : "Posts session accounting entries"

    FrontendRPC["Frontend RPC"] -.-> PosOrder : "Processes order submissions"
    FrontendRPC -.-> PosSession : "Loads session and order data"
```

**`pos.order` Model**  
Located in `addons/point_of_sale/models/pos_order.py`, the `pos.order` model embodies the POS sales transaction. It supports draft and finalized orders, tracks sessions, integrates payments, and manages refunds. The `_process_order` method handles incoming orders from the frontend, applying validation and creating or updating backend records accordingly [addons/point_of_sale/models/pos_order.py:10-134]().

**`pos.session` Model**  
The `pos.session` model (`addons/point_of_sale/models/pos_session.py`) manages active register sessions through states like "opening_control", "opened", "closing_control", and "closed". It aggregates orders, reconciles payments, posts accounting journal entries, and coordinates session closure processes.

**`pos.config` Model**  
This model (`addons/point_of_sale/models/pos_config.py`) defines the POS's configuration including payment journals, receipts, UI options, hardware devices, and default partners. It also controls sequence numbering and session closing policies [addons/point_of_sale/models/pos_config.py:19-120]().

For backend implementation and business logic details, see [POS Backend](#4.2.3.2).

---

## Configuration and Extensions

The POS system supports rich configuration via `pos.config`. Key options include:

- Hardware device control for cash drawers, printers, and scales.
- Receipt printing automation.
- Product category filtering and pricelist selection.
- User and group access restrictions (POS Manager/User).
- Fiscal position and invoicing defaults.

### Restaurant Extension

The `pos_restaurant` module patches `PosStore` to support restaurant operations [addons/pos_restaurant/static/src/app/services/pos_store.js:1-179]():

- Managed floor plans and table selection via FloorScreen.
- Comprehensive order states and preparation ticket workflows.
- Guest count and preset management.
- Enhanced synchronization and notification across multiple devices.

### Loyalty and Promotions

Loyalty programs integrate tightly with POS, managing points, gift cards, coupons, and e-wallet systems. These extend order processing and UI components to provide reward-based incentives.

### Self-Order Kiosk

The self-order kiosk mode runs a self-service POS interface, consuming the same backend but tailored for customer interactions. It supports real-time order status updates via WebSocket and provides a mobile-friendly UI.

---

## IoT and Hardware Integration

Hardware peripherals are integrated using the `hardware_proxy` service acting as a bridge between the frontend and connected printers/scales. Printer modules like `EpsonPrinter` or `HWPrinter` provide ESC/POS-compatible printing capabilities. The IoT long polling service interfaces with IoT Boxes for device discovery and event handling.

This architecture enables seamless management of receipt printing, kitchen tickets, and cash drawer controls from the POS frontend.

---

## Testing and Quality Assurance

Odoo's POS system maintains quality through extensive testing:

- **Frontend Tests**: JavaScript integration and unit tests covering UI components and workflows, e.g., `ProductScreenTour` and `TicketScreenTour` in web_tour framework [addons/point_of_sale/static/tests/pos/tours/product_screen_tour.js:1-126]().

- **Backend Tests**: Python tests validate order refund scenarios, session management, accounting integration, and order lifecycle [addons/point_of_sale/tests/test_frontend.py:13-183]().

- **E2E and Scenario Testing**: Tests simulating offline usage, synchronization conflicts, and complex UI flows.

---

## Summary Diagram: High-Level POS System Overview

```mermaid
graph LR
  subgraph "POS Frontend"
    POSStore[PosStore<br/>services/pos_store.js]
    PosOrderModel[PosOrder Model<br/>models/pos_order.js]
    UI[UI Components<br/>Product, Payment, Ticket Screens]
    IndexedDB[IndexedDB<br/>Local Data Cache]
    Services[Services<br/>Numpad, Barcode, Hardware Proxy, Printer, Bus]
  end

  subgraph "POS Backend"
    PosOrder[Model pos.order<br/>models/pos_order.py]
    PosSession[Model pos.session<br/>models/pos_session.py]
    PosConfig[Model pos.config<br/>models/pos_config.py]
    AccountMove[account.move Accounting Entries]
    StockPicking[stock.picking Stock Operations]
  end

  POSStore --> PosOrderModel
  POSStore --> UI
  POSStore --> IndexedDB
  POSStore --> Services

  UI --> PosOrderModel

  PosOrderModel <--> PosOrder
  PosOrder --> PosSession
  PosOrder --> PosPayment[Model pos.payment]

  PosSession --> PosConfig
  PosSession --> AccountMove
  PosOrder --> AccountMove
  PosOrder --> StockPicking

  FrontendRPC["Frontend RPC"] -.-> PosOrder
  FrontendRPC -.-> PosSession
```

---

For detailed technical information about implementation, configuration, and extension points, navigate to the child pages:

- [POS Frontend](#4.2.3.1)  
- [POS Backend](#4.2.3.2)

---

## Sources

- addons/point_of_sale/static/src/app/services/pos_store.js:1-176  
- addons/point_of_sale/static/src/app/models/pos_order.js:10-214  
- addons/point_of_sale/models/pos_order.py:10-134  
- addons/point_of_sale/models/pos_config.py:19-120  
- addons/point_of_sale/models/pos_session.py:1-186  
- addons/pos_restaurant/static/src/app/services/pos_store.js:1-179  
- addons/point_of_sale/static/tests/pos/tours/product_screen_tour.js:1-126  
- addons/point_of_sale/tests/test_frontend.py:13-183

---

