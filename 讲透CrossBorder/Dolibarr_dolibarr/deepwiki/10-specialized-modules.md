<!-- source: DeepWiki mcp.deepwiki.com · repo Dolibarr/dolibarr · page 10 Specialized Modules · fetched 2026-11-17 -->

# Specialized Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/stock.php](htdocs/admin/stock.php)
- [htdocs/admin/ticket.php](htdocs/admin/ticket.php)
- [htdocs/admin/ticket_public.php](htdocs/admin/ticket_public.php)
- [htdocs/core/class/html.formother.class.php](htdocs/core/class/html.formother.class.php)
- [htdocs/core/class/html.formprojet.class.php](htdocs/core/class/html.formprojet.class.php)
- [htdocs/core/class/html.formticket.class.php](htdocs/core/class/html.formticket.class.php)
- [htdocs/core/lib/product.lib.php](htdocs/core/lib/product.lib.php)
- [htdocs/core/lib/project.lib.php](htdocs/core/lib/project.lib.php)
- [htdocs/core/modules/modStock.class.php](htdocs/core/modules/modStock.class.php)
- [htdocs/core/modules/modTicket.class.php](htdocs/core/modules/modTicket.class.php)
- [htdocs/expedition/ajax/searchfrombarcode.php](htdocs/expedition/ajax/searchfrombarcode.php)
- [htdocs/langs/en_US/projects.lang](htdocs/langs/en_US/projects.lang)
- [htdocs/langs/en_US/stocks.lang](htdocs/langs/en_US/stocks.lang)
- [htdocs/langs/en_US/ticket.lang](htdocs/langs/en_US/ticket.lang)
- [htdocs/langs/fr_FR/orders.lang](htdocs/langs/fr_FR/orders.lang)
- [htdocs/langs/fr_FR/stocks.lang](htdocs/langs/fr_FR/stocks.lang)
- [htdocs/langs/fr_FR/ticket.lang](htdocs/langs/fr_FR/ticket.lang)
- [htdocs/product/class/html.formproduct.class.php](htdocs/product/class/html.formproduct.class.php)
- [htdocs/product/inventory/ajax/searchfrombarcode.php](htdocs/product/inventory/ajax/searchfrombarcode.php)
- [htdocs/product/inventory/card.php](htdocs/product/inventory/card.php)
- [htdocs/product/inventory/class/inventory.class.php](htdocs/product/inventory/class/inventory.class.php)
- [htdocs/product/inventory/inventory.php](htdocs/product/inventory/inventory.php)
- [htdocs/product/stock/card.php](htdocs/product/stock/card.php)
- [htdocs/product/stock/class/entrepot.class.php](htdocs/product/stock/class/entrepot.class.php)
- [htdocs/product/stock/class/mouvementstock.class.php](htdocs/product/stock/class/mouvementstock.class.php)
- [htdocs/product/stock/class/productlot.class.php](htdocs/product/stock/class/productlot.class.php)
- [htdocs/product/stock/info.php](htdocs/product/stock/info.php)
- [htdocs/product/stock/list.php](htdocs/product/stock/list.php)
- [htdocs/product/stock/massstockmove.php](htdocs/product/stock/massstockmove.php)
- [htdocs/product/stock/movement_list.php](htdocs/product/stock/movement_list.php)
- [htdocs/product/stock/product.php](htdocs/product/stock/product.php)
- [htdocs/product/stock/productlot_card.php](htdocs/product/stock/productlot_card.php)
- [htdocs/product/stock/productlot_document.php](htdocs/product/stock/productlot_document.php)
- [htdocs/product/stock/productlot_list.php](htdocs/product/stock/productlot_list.php)
- [htdocs/product/stock/productlot_note.php](htdocs/product/stock/productlot_note.php)
- [htdocs/product/stock/replenish.php](htdocs/product/stock/replenish.php)
- [htdocs/product/stock/replenishorders.php](htdocs/product/stock/replenishorders.php)
- [htdocs/product/stock/stockatdate.php](htdocs/product/stock/stockatdate.php)
- [htdocs/product/stock/tpl/stockcorrection.tpl.php](htdocs/product/stock/tpl/stockcorrection.tpl.php)
- [htdocs/product/stock/tpl/stocktransfer.tpl.php](htdocs/product/stock/tpl/stocktransfer.tpl.php)
- [htdocs/product/stock/valo.php](htdocs/product/stock/valo.php)
- [htdocs/projet/activity/perday.php](htdocs/projet/activity/perday.php)
- [htdocs/projet/activity/permonth.php](htdocs/projet/activity/permonth.php)
- [htdocs/projet/activity/perweek.php](htdocs/projet/activity/perweek.php)
- [htdocs/projet/card.php](htdocs/projet/card.php)
- [htdocs/projet/class/project.class.php](htdocs/projet/class/project.class.php)
- [htdocs/projet/class/task.class.php](htdocs/projet/class/task.class.php)
- [htdocs/projet/contact.php](htdocs/projet/contact.php)
- [htdocs/projet/element.php](htdocs/projet/element.php)
- [htdocs/projet/tasks.php](htdocs/projet/tasks.php)
- [htdocs/projet/tasks/comment.php](htdocs/projet/tasks/comment.php)
- [htdocs/projet/tasks/contact.php](htdocs/projet/tasks/contact.php)
- [htdocs/projet/tasks/document.php](htdocs/projet/tasks/document.php)
- [htdocs/projet/tasks/list.php](htdocs/projet/tasks/list.php)
- [htdocs/projet/tasks/note.php](htdocs/projet/tasks/note.php)
- [htdocs/projet/tasks/task.php](htdocs/projet/tasks/task.php)
- [htdocs/projet/tasks/time.php](htdocs/projet/tasks/time.php)
- [htdocs/public/ticket/create_ticket.php](htdocs/public/ticket/create_ticket.php)
- [htdocs/public/ticket/index.php](htdocs/public/ticket/index.php)
- [htdocs/public/ticket/list.php](htdocs/public/ticket/list.php)
- [htdocs/public/ticket/view.php](htdocs/public/ticket/view.php)
- [htdocs/ticket/agenda.php](htdocs/ticket/agenda.php)
- [htdocs/ticket/card.php](htdocs/ticket/card.php)
- [htdocs/ticket/class/actions_ticket.class.php](htdocs/ticket/class/actions_ticket.class.php)
- [htdocs/ticket/class/ticket.class.php](htdocs/ticket/class/ticket.class.php)
- [htdocs/ticket/contact.php](htdocs/ticket/contact.php)
- [htdocs/ticket/document.php](htdocs/ticket/document.php)
- [htdocs/ticket/index.php](htdocs/ticket/index.php)
- [htdocs/ticket/list.php](htdocs/ticket/list.php)
- [htdocs/ticket/messaging.php](htdocs/ticket/messaging.php)

</details>



This section provides a high-level technical overview of the specialized business modules within Dolibarr. These modules extend the core ERP/CRM functionality into specific domains such as logistics, project management, customer support, and human resources.

### System Overview: Specialized Entities

The following diagram maps the high-level business concepts to their primary implementing classes and database tables.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Logistics"
        W["Warehouse (Entrepot)"] --> C1["Entrepot class"]
        C1 --> T1["llx_entrepot"]
        S["Stock Movement"] --> C2["MouvementStock class"]
        C2 --> T2["llx_stock_mouvement"]
    end

    subgraph "Collaboration"
        P["Project"] --> C3["Project class"]
        C3 --> T3["llx_projet"]
        TK["Task"] --> C4["Task class"]
        C4 --> T4["llx_projet_task"]
    end

    subgraph "Support"
        TC["Ticket"] --> C5["Ticket class"]
        C5 --> T5["llx_ticket"]
    end

    subgraph "Production"
        B["BOM"] --> C6["BOM class"]
        MO["Manufacturing Order"] --> C7["Mo class"]
    end
```
Sources: [htdocs/product/stock/class/mouvementstock.class.php:33-44](), [htdocs/projet/class/project.class.php:39-50](), [htdocs/projet/class/task.class.php:41-51](), [htdocs/ticket/class/ticket.class.php:40-55]().

---

### 10.1 Stock and Warehouse Management
The Stock module manages physical and virtual inventories across multiple locations. It relies on the `Entrepot` class to define storage areas and the `MouvementStock` class to record every inventory change.

*   **Key Entities**: `Entrepot` (Warehouses) and `MouvementStock` (Movements).
*   **Logic**: Stock can be increased or decreased automatically based on business rules (e.g., on invoice validation or shipment) defined in the module configuration [htdocs/langs/en_US/stocks.lang:75-85]().
*   **Tracking**: Supports lot and serial number tracking via the `batch` field in movements [htdocs/product/stock/class/mouvementstock.class.php:144-144]().

For details, see [Stock and Warehouse Management](#10.1).

### 10.2 Project and Task Management
The Project module allows for tracking complex business processes, opportunities, and internal workloads. It provides a hierarchical structure where `Project` objects contain multiple `Task` objects.

*   **Time Tracking**: Users record time spent on tasks, which is stored in the `llx_element_time` table and managed via `Task::addTimeSpent()` [htdocs/projet/class/task.class.php:190-210]().
*   **Views**: Supports per-day, per-week, and per-month activity views [htdocs/projet/tasks/time.php:30-33]().
*   **Interconnectivity**: Projects can be linked to almost any other Dolibarr element (Invoices, Orders, Proposals) to provide a 360-degree financial view [htdocs/core/lib/project.lib.php:131-175]().

For details, see [Project and Task Management](#10.2).

### 10.3 Ticket and Support System
The Ticket module provides a helpdesk interface for managing customer inquiries and technical issues.

*   **Lifecycle**: Tickets follow a status workflow from `STATUS_NOT_READ` (0) to `STATUS_CLOSED` (8) [htdocs/ticket/class/ticket.class.php:252-260]().
*   **Public Interface**: Includes a public-facing portal for ticket creation and tracking without requiring a full Dolibarr user account [htdocs/ticket/class/ticket.class.php:68-70]().
*   **Integration**: Tickets can be linked to Third Parties (`socid`) and Contracts (`fk_contract`) [htdocs/ticket/class/ticket.class.php:75-87]().

For details, see [Ticket and Support System](#10.3).

### 10.4 Point of Sale (TakePos)
The TakePos module provides a touch-optimized interface for retail operations. It interacts primarily with the `Facture` (Invoice) system but uses a specialized terminal UI.

*   **Terminal Logic**: Manages cash desk sessions, category-based product selection, and direct printing to receipt printers.
*   **Payment**: Integrated with standard Dolibarr payment methods but optimized for quick entry (Cash, Credit Card, Check).

For details, see [Point of Sale (TakePos)](#10.4).

### 10.5 Manufacturing (BOM and MRP)
The Manufacturing Resource Planning (MRP) system handles the production of finished goods from raw materials.

*   **BOM**: Defines the recipe or composition of a product.
*   **Manufacturing Order (MO)**: The execution entity that consumes components from stock and produces the finished product, managed by the `Mo` class.
*   **Workstations**: Integration for tracking production capacity and time per station.

For details, see [Manufacturing (BOM and MRP)](#10.5).

### 10.6 HR and Expense Management
This suite covers the internal management of employees and members.

*   **Expense Reports**: Managed by the `ExpenseReport` class, tracking employee reimbursements and IK (mileage) [htdocs/projet/element.php:80-82]().
*   **Leave Management**: Handling of holidays and leave requests with approval workflows.
*   **HRM**: Management of employee skills, jobs, and evaluations.

For details, see [HR and Expense Management](#10.6).

---

### Module Inter-Connectivity
Specialized modules frequently interact through the `CommonObject` linking system and shared library functions.

**Code Interaction Diagram**
```mermaid
sequenceDiagram
    participant P as Project (projet/class/project.class.php)
    participant T as Task (projet/class/task.class.php)
    participant S as Stock (product/stock/class/mouvementstock.class.php)

    Note over P,T: Project contains Tasks
    P->>T: fetch_lines()
    Note over T,S: Task execution can trigger stock use
    T->>S: _create(user, product, warehouse, qty, type=2)
    S-->>T: return movement_id
```
Sources: [htdocs/projet/class/project.class.php:54-54](), [htdocs/product/stock/class/mouvementstock.class.php:203-215](), [htdocs/projet/class/task.class.php:41-46]().

| Module | Primary Class | Table | Key Library |
| :--- | :--- | :--- | :--- |
| **Stock** | `MouvementStock` | `llx_stock_mouvement` | `product.lib.php` |
| **Project** | `Project` | `llx_projet` | `project.lib.php` |
| **Ticket** | `Ticket` | `llx_ticket` | `ticket.lib.php` |
| **Task** | `Task` | `llx_projet_task` | `project.lib.php` |

Sources: [htdocs/product/stock/class/mouvementstock.class.php:33-44](), [htdocs/projet/class/project.class.php:39-50](), [htdocs/ticket/class/ticket.class.php:40-55](), [htdocs/core/lib/project.lib.php:27-31]().

---

