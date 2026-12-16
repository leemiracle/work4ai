<!-- source: DeepWiki mcp.deepwiki.com · repo Dolibarr/dolibarr · page 9 Advanced Features · fetched 2026-11-17 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/accountancy/admin/account.php](htdocs/accountancy/admin/account.php)
- [htdocs/accountancy/admin/accountmodel.php](htdocs/accountancy/admin/accountmodel.php)
- [htdocs/accountancy/admin/card.php](htdocs/accountancy/admin/card.php)
- [htdocs/accountancy/admin/categories.php](htdocs/accountancy/admin/categories.php)
- [htdocs/accountancy/admin/categories_list.php](htdocs/accountancy/admin/categories_list.php)
- [htdocs/accountancy/admin/closure.php](htdocs/accountancy/admin/closure.php)
- [htdocs/accountancy/admin/defaultaccounts.php](htdocs/accountancy/admin/defaultaccounts.php)
- [htdocs/accountancy/admin/fiscalyear.php](htdocs/accountancy/admin/fiscalyear.php)
- [htdocs/accountancy/admin/fiscalyear_card.php](htdocs/accountancy/admin/fiscalyear_card.php)
- [htdocs/accountancy/admin/fiscalyear_info.php](htdocs/accountancy/admin/fiscalyear_info.php)
- [htdocs/accountancy/admin/index.php](htdocs/accountancy/admin/index.php)
- [htdocs/accountancy/admin/journals_list.php](htdocs/accountancy/admin/journals_list.php)
- [htdocs/accountancy/bookkeeping/balance.php](htdocs/accountancy/bookkeeping/balance.php)
- [htdocs/accountancy/bookkeeping/card.php](htdocs/accountancy/bookkeeping/card.php)
- [htdocs/accountancy/bookkeeping/export.php](htdocs/accountancy/bookkeeping/export.php)
- [htdocs/accountancy/bookkeeping/list.php](htdocs/accountancy/bookkeeping/list.php)
- [htdocs/accountancy/bookkeeping/listbyaccount.php](htdocs/accountancy/bookkeeping/listbyaccount.php)
- [htdocs/accountancy/class/accountancyexport.class.php](htdocs/accountancy/class/accountancyexport.class.php)
- [htdocs/accountancy/class/accountingaccount.class.php](htdocs/accountancy/class/accountingaccount.class.php)
- [htdocs/accountancy/class/accountingjournal.class.php](htdocs/accountancy/class/accountingjournal.class.php)
- [htdocs/accountancy/class/bookkeeping.class.php](htdocs/accountancy/class/bookkeeping.class.php)
- [htdocs/accountancy/closure/index.php](htdocs/accountancy/closure/index.php)
- [htdocs/accountancy/journal/bankjournal.php](htdocs/accountancy/journal/bankjournal.php)
- [htdocs/accountancy/journal/expensereportsjournal.php](htdocs/accountancy/journal/expensereportsjournal.php)
- [htdocs/accountancy/journal/purchasesjournal.php](htdocs/accountancy/journal/purchasesjournal.php)
- [htdocs/accountancy/journal/sellsjournal.php](htdocs/accountancy/journal/sellsjournal.php)
- [htdocs/accountancy/journal/variousjournal.php](htdocs/accountancy/journal/variousjournal.php)
- [htdocs/accountancy/tpl/export_journal.tpl.php](htdocs/accountancy/tpl/export_journal.tpl.php)
- [htdocs/admin/compta.php](htdocs/admin/compta.php)
- [htdocs/admin/dict.php](htdocs/admin/dict.php)
- [htdocs/admin/fckeditor.php](htdocs/admin/fckeditor.php)
- [htdocs/admin/website.php](htdocs/admin/website.php)
- [htdocs/core/class/doleditor.class.php](htdocs/core/class/doleditor.class.php)
- [htdocs/core/class/fiscalyear.class.php](htdocs/core/class/fiscalyear.class.php)
- [htdocs/core/class/genericobject.class.php](htdocs/core/class/genericobject.class.php)
- [htdocs/core/class/html.formaccounting.class.php](htdocs/core/class/html.formaccounting.class.php)
- [htdocs/core/class/html.formwebsite.class.php](htdocs/core/class/html.formwebsite.class.php)
- [htdocs/core/lib/website.lib.php](htdocs/core/lib/website.lib.php)
- [htdocs/core/lib/website2.lib.php](htdocs/core/lib/website2.lib.php)
- [htdocs/core/website.inc.php](htdocs/core/website.inc.php)
- [htdocs/install/mysql/migration/11.0.0-12.0.0.sql](htdocs/install/mysql/migration/11.0.0-12.0.0.sql)
- [htdocs/langs/en_US/accountancy.lang](htdocs/langs/en_US/accountancy.lang)
- [htdocs/langs/en_US/website.lang](htdocs/langs/en_US/website.lang)
- [htdocs/theme/eldy/ckeditor/config.js](htdocs/theme/eldy/ckeditor/config.js)
- [htdocs/theme/eldy/img/save.png](htdocs/theme/eldy/img/save.png)
- [htdocs/theme/md/ckeditor/config.js](htdocs/theme/md/ckeditor/config.js)
- [htdocs/theme/md/img/save.png](htdocs/theme/md/img/save.png)
- [htdocs/website/class/website.class.php](htdocs/website/class/website.class.php)
- [htdocs/website/class/websitepage.class.php](htdocs/website/class/websitepage.class.php)
- [htdocs/website/index.php](htdocs/website/index.php)
- [htdocs/website/lib/website.lib.php](htdocs/website/lib/website.lib.php)
- [test/phpunit/WebsiteTest.php](test/phpunit/WebsiteTest.php)

</details>



This document covers specialized subsystems in Dolibarr that extend the core functionality: the Website CMS for public-facing content, the event-driven notification system, accounting integration mechanisms, membership management for foundations, the permission system architecture, multi-company support, and internationalization infrastructure.

For core business objects and workflows, see [Business Objects](#3) and [Commercial Workflow](#4). For module development and extension mechanisms, see [Module System](#8) and [Hooks and Triggers](#8.3).

---

## Website CMS

The Website CMS subsystem (`htdocs/website/`) provides complete content management capabilities for building and serving public websites. The system supports three serving modes and features dynamic PHP content execution within pages.

### Core Architecture

The CMS is built around two primary classes:

**Website Entity** [htdocs/website/class/website.class.php:38-123]()
- Represents a complete website with properties: `ref`, `description`, `lang`, `otherlang`, `virtualhost`.
- Manages website-level settings: `fk_default_home`, `use_manifest`, `position`.
- Status tracking: `STATUS_DRAFT` (0), `STATUS_VALIDATED` (1).
- CRUD operations: `create()`, `fetch()`, `update()`, `delete()`.

**WebsitePage Entity** [htdocs/website/class/websitepage.class.php:1-30]()
- Represents individual pages with: `pageurl`, `title`, `content`, `type_container`.
- Meta properties: `description`, `keywords`, `lang`, `htmlheader`.
- Page types via `type_container`: standard pages, containers, dynamic content.
- Links to parent website via `fk_website`.

**CMS Core Entity Map**
```mermaid
graph TB
    subgraph "CMS Core Classes"
        Website["Website [website.class.php]"]
        WebsitePage["WebsitePage [websitepage.class.php]"]
        
        Website -->|"fk_website"| WebsitePage
        Website -->|"fk_default_home"| WebsitePage
    end
    
    subgraph "File Generation"
        MASTER["master.inc.php [Bootstrap]"]
        TPL["page{id}.tpl.php [Templates]"]
        ALIAS["{pageurl}.php [Aliases]"]
        
        Website --> MASTER
        WebsitePage --> TPL
        WebsitePage --> ALIAS
    end
    
    subgraph "Serving Constants"
        MODE1["USEDOLIBARREDITOR [Edit]"]
        MODE2["USEDOLIBARRSERVER [Preview]"]
        MODE3["USEEXTERNALSERVER [Production]"]
    end
```
**Sources:** [htdocs/website/class/website.class.php:38-123](), [htdocs/website/index.php:177-180](), [htdocs/core/lib/website2.lib.php:32-46]()

### Serving Modes and Dynamic Content

The CMS supports three distinct serving modes and allows for embedded PHP logic.

| Mode | Constant | Purpose |
|------|----------|---------|
| Edit | `USEDOLIBARREDITOR` | Backend editing interface with CKEditor [htdocs/website/index.php:32-33]() |
| Preview | `USEDOLIBARRSERVER` | Preview via Dolibarr server [htdocs/core/lib/website.lib.php:123-127]() |
| Production | `USEEXTERNALSERVER` | Served by Apache/Nginx via generated files [htdocs/core/lib/website2.lib.php:41-43]() |

**Dynamic Execution Helpers:**
- `dolStripPhpCode()`: Removes PHP sections for safe display [htdocs/core/lib/website.lib.php:34-69]().
- `dolKeepOnlyPhpCode()`: Extracts only PHP code for execution [htdocs/core/lib/website.lib.php:78-109]().
- `dolSaveMasterFile()`: Generates the `master.inc.php` to bootstrap the Dolibarr environment on external servers [htdocs/core/lib/website2.lib.php:32-50]().

For details, see [Website CMS](#9.1).

---

## Notification System

The notification system provides event-driven notifications via email, browser alerts, or SMS when specific business events occur.

### Core Architecture

**Notify Class** [htdocs/core/class/notify.class.php:40-45]()
The `Notify` class manages notification definitions and delivery. It interacts with `llx_notify_def` for configuration and `llx_notify` for the log/queue.

**Notification Flow**
```mermaid
sequenceDiagram
    participant Obj as "Business Object (e.g. Facture)"
    participant Trigger as "Trigger System [call_trigger]"
    participant Notify as "Notify::send()"
    participant CMail as "CMailFile [SMTP Dispatch]"
    
    Obj->>Trigger: Fire Event (e.g. BILL_VALIDATE)
    Trigger->>Notify: Process Notifications
    Notify->>Notify: Resolve Recipients (User/Contact/Thirdparty)
    Notify->>CMail: Dispatch Email
```
**Sources:** [htdocs/core/class/notify.class.php:40-100]()

For details, see [Notification System](#9.2).

---

## Accounting Integration

The accounting integration system links operational documents (invoices, payments) to bookkeeping entries in the General Ledger.

### Core Concepts

- **Ventilation**: The process of dispatching document lines to specific accounting accounts [htdocs/langs/en_US/accountancy.lang:91-92]().
- **BookKeeping Class**: Manages the General Ledger and Subledger entries in `llx_accounting_bookkeeping` [htdocs/accountancy/class/bookkeeping.class.php:40-55]().
- **Piece Number**: `piece_num` is the unique transaction ID that locks a document after export [htdocs/accountancy/class/bookkeeping.class.php:172-173]().

**Accounting Entity Map**
```mermaid
graph LR
    Doc["Invoice/Expense [CommonInvoice]"]
    Line["Line Item [CommonObjectLine]"]
    AccAcc["AccountingAccount [llx_accounting_account]"]
    BK["BookKeeping [llx_accounting_bookkeeping]"]
    
    Doc --> Line
    Line -->|"fk_code_ventilation"| AccAcc
    AccAcc --> BK
    Doc -->|"piece_num"| BK
```
**Sources:** [htdocs/accountancy/class/bookkeeping.class.php:40-180](), [htdocs/accountancy/bookkeeping/list.php:148-150]()

For details, see [Accounting Integration](#9.3).

---

## Membership Management

The membership subsystem manages members (adherents) of foundations or associations, tracking lifecycles and subscriptions.

### Core Classes
- **Adherent**: Represents a member [htdocs/adherents/class/adherent.class.php:48-60]().
- **AdherentType**: Defines membership categories and fees [htdocs/adherents/class/adherent_type.class.php:40-50]().
- **Subscription**: Tracks payment periods and validity [htdocs/adherents/class/subscription.class.php:1-20]().

For details, see [Membership Management](#9.4).

---

## Permission System

The permission system controls access via a hierarchical model based on modules and individual rights.

- **hasRight()**: The core method used to check if a user has a specific permission [htdocs/website/index.php:73-75]().
- **Rights Definition**: Stored in `llx_rights_def`, mapped to users or groups.

For details, see [Permission System](#9.5).

---

## Multi-Company Support

Multi-company support enables a single Dolibarr instance to manage multiple independent entities.

- **Entity System**: Most tables use an `entity` field to isolate data [htdocs/website/class/website.class.php:133-134]().
- **getEntity()**: A helper function to determine which entities a query should target.

For details, see [Multi-Company Support](#9.6).

---

## Internationalization

The internationalization (i18n) system provides multi-language support via the `Translate` class and `.lang` files.

- **Translate Class**: Handles loading of language files and string substitution [htdocs/website/index.php:70-71]().
- **Structure**: Files are stored in `htdocs/langs/{locale}/{module}.lang`.

For details, see [Internationalization](#9.7).

---

