<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 12 Point of Sale · fetched 2026-11-17 -->

# Point of Sale

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/point-of-sale/resources/dist/point-of-sale.css](plugins/webkul/point-of-sale/resources/dist/point-of-sale.css)
- [plugins/webkul/point-of-sale/resources/js/till/App.vue](plugins/webkul/point-of-sale/resources/js/till/App.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/Cart.vue](plugins/webkul/point-of-sale/resources/js/till/components/Cart.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/FloorScreen.vue](plugins/webkul/point-of-sale/resources/js/till/components/FloorScreen.vue)
- [plugins/webkul/point-of-sale/resources/js/till/store/till.js](plugins/webkul/point-of-sale/resources/js/till/store/till.js)
- [plugins/webkul/point-of-sale/resources/lang/ar/filament/admin/clusters/configurations/resources/floor.php](plugins/webkul/point-of-sale/resources/lang/ar/filament/admin/clusters/configurations/resources/floor.php)
- [plugins/webkul/point-of-sale/resources/lang/ar/filament/pos/pages/terminal.php](plugins/webkul/point-of-sale/resources/lang/ar/filament/pos/pages/terminal.php)
- [plugins/webkul/point-of-sale/resources/lang/en/filament/pos/pages/terminal.php](plugins/webkul/point-of-sale/resources/lang/en/filament/pos/pages/terminal.php)
- [plugins/webkul/point-of-sale/resources/lang/es/filament/admin/clusters/configurations/resources/floor.php](plugins/webkul/point-of-sale/resources/lang/es/filament/admin/clusters/configurations/resources/floor.php)
- [plugins/webkul/point-of-sale/resources/lang/es/filament/pos/pages/terminal.php](plugins/webkul/point-of-sale/resources/lang/es/filament/pos/pages/terminal.php)
- [plugins/webkul/point-of-sale/resources/lang/fr/filament/admin/clusters/configurations/resources/floor.php](plugins/webkul/point-of-sale/resources/lang/fr/filament/admin/clusters/configurations/resources/floor.php)
- [plugins/webkul/point-of-sale/resources/lang/fr/filament/pos/pages/terminal.php](plugins/webkul/point-of-sale/resources/lang/fr/filament/pos/pages/terminal.php)
- [plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/admin/clusters/configurations/resources/floor.php](plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/admin/clusters/configurations/resources/floor.php)
- [plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/pos/pages/terminal.php](plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/pos/pages/terminal.php)
- [plugins/webkul/point-of-sale/src/Http/Requests/OrderSyncRequest.php](plugins/webkul/point-of-sale/src/Http/Requests/OrderSyncRequest.php)
- [plugins/webkul/point-of-sale/src/Services/BootLoader.php](plugins/webkul/point-of-sale/src/Services/BootLoader.php)
- [plugins/webkul/point-of-sale/src/Services/OrderProcessor.php](plugins/webkul/point-of-sale/src/Services/OrderProcessor.php)
- [plugins/webkul/point-of-sale/tests/Feature/Workflows/DraftSyncTest.php](plugins/webkul/point-of-sale/tests/Feature/Workflows/DraftSyncTest.php)
- [public/css/point-of-sale/point-of-sale.css](public/css/point-of-sale/point-of-sale.css)

</details>



## Purpose and Scope
This page provides a high-level overview of the Point of Sale (POS) plugin within AureusERP. The POS module delivers a hybrid architecture consisting of an offline-first Vue 3 single-page till application running in the browser and a robust Laravel Filament backend for administration, inventory valuation, session control, and financial accounting. 

Because this is a parent page, it summarizes the core subsystems and delegates detailed technical documentation to its child pages:
- [Till Application and Offline Sync](#12.1)
- [POS Configuration, Sessions and Payments](#12.2)
- [Restaurant Floors and Tables](#12.3)

---

## 1. Architectural Overview

The Point of Sale system bridges browser-based runtime state with server-side transaction management. When a cashier launches a terminal, the backend `BootLoader` service constructs a comprehensive bootstrap payload containing master data, currency settings, price lists, taxes, configuration parameters, and active open orders [plugins/webkul/point-of-sale/src/Services/BootLoader.php:56-87](). 

Client-side state changes, offline drafts, and sales orders are managed through reactive stores and synchronized with the backend via transactional services like `OrderProcessor` [plugins/webkul/point-of-sale/src/Services/OrderProcessor.php:45-86]().

```mermaid
graph TD
    sub5["Browser Client"]
    sub6["Laravel Backend"]
    
    sub5 -->|"BootLoader"| sub6
    sub6 -->|"BootPayload"| sub5
    sub5 -->|"OrderSyncRequest"| sub6
    sub6 -->|"OrderProcessingTransaction"| sub5

    style sub5 stroke:#000,stroke-width:1px
    style sub6 stroke:#000,stroke-width:1px
```
*Figure 1: High-level architectural synchronization between client till components and server services.*

Sources: `plugins/webkul/point-of-sale/src/Services/BootLoader.php`, `plugins/webkul/point-of-sale/src/Services/OrderProcessor.php`

---

## 2. Till Application and Offline Sync

The till application relies on an offline-first architecture powered by IndexedDB persistence and a background synchronization queue (`SyncQueue`). Cashiers can continue creating, modifying, and parking orders even when network connectivity is lost. The `BootLoader` initializes the client cache, while `OrderProcessor` and `OrderSyncRequest` handle incoming batch drafts and final settlements on the server [plugins/webkul/point-of-sale/src/Services/OrderProcessor.php:128-185](). 

Draft orders and live table states are continuously reconciled across multiple terminals, ensuring that item removals, split bills, and table assignments do not conflict [plugins/webkul/point-of-sale/tests/Feature/Workflows/DraftSyncTest.php:66-106]().

```mermaid
graph TD
    TillStore["TillStateStore"] -->|IndexedDBPersistence| LocalCache["IndexedDBDatabase"]
    LocalCache -->|SyncQueue| OrderProcessorService["OrderProcessor"]
    OrderProcessorService -->|DatabaseTransaction| DB["Database"]

    style TillStore stroke:#000,stroke-width:1px
    style LocalCache stroke:#000,stroke-width:1px
    style OrderProcessorService stroke:#000,stroke-width:1px
    style DB stroke:#000,stroke-width:1px
```
*Figure 2: Flow of offline storage, queue management, and transaction persistence.*

For details, see [Till Application and Offline Sync](#12.1).

Sources: `plugins/webkul/point-of-sale/resources/js/till/store/till.js`, `plugins/webkul/point-of-sale/src/Services/OrderProcessor.php`, `plugins/webkul/point-of-sale/tests/Feature/Workflows/DraftSyncTest.php`

---

## 3. POS Configuration, Sessions and Payments

Registers and point-of-sale configurations govern operational parameters such as tax display rules, receipt headers, discount permissions, and rounding methods [plugins/webkul/point-of-sale/src/Services/BootLoader.php:120-151](). Cashiers operate within defined sessions enforcing opening and closing controls, where cash drawer balances, cash-in/cash-out movements, and expected drawer totals are tallied against payment methods [plugins/webkul/point-of-sale/resources/lang/en/filament/pos/pages/terminal.php:129-189](). 

Completed orders transition through payment registration, automated invoicing (`PosInvoicer`), and financial move generation.

For details, see [POS Configuration, Sessions and Payments](#12.2).

Sources: `plugins/webkul/point-of-sale/src/Services/BootLoader.php`, `plugins/webkul/point-of-sale/resources/lang/en/filament/pos/pages/terminal.php`, `plugins/webkul/point-of-sale/src/Services/OrderProcessor.php`

---

## 4. Restaurant Floors and Tables

For hospitality and restaurant deployments (`is_restaurant` configuration), the POS module enables floor and table management [plugins/webkul/point-of-sale/src/Services/BootLoader.php:138](). Cashiers navigate through the `FloorScreen` component to monitor room layouts, track guest counts, assign seating, split orders across seats, and manage takeaway or delivery modes [plugins/webkul/point-of-sale/resources/js/till/App.vue:59-60](). Draft orders can be booked directly against specific table records with associated seat mapping and floating identifiers [plugins/webkul/point-of-sale/tests/Feature/Workflows/DraftSyncTest.php:47-64]().

For details, see [Restaurant Floors and Tables](#12.3).

Sources: `plugins/webkul/point-of-sale/resources/js/till/App.vue`, `plugins/webkul/point-of-sale/src/Services/BootLoader.php`, `plugins/webkul/point-of-sale/tests/Feature/Workflows/DraftSyncTest.php`

---

