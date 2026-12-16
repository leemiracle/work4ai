<!-- source: DeepWiki mcp.deepwiki.com · repo frappe/erpnext · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/helper/merge_po_files.py](.github/helper/merge_po_files.py)
- [.github/helper/sync_hotfix_translations.sh](.github/helper/sync_hotfix_translations.sh)
- [.github/helper/update_pot_file.sh](.github/helper/update_pot_file.sh)
- [.github/workflows/crowdin-actions-download-translations.yml](.github/workflows/crowdin-actions-download-translations.yml)
- [.github/workflows/crowdin-actions-update-main-pot.yml](.github/workflows/crowdin-actions-update-main-pot.yml)
- [.github/workflows/generate-pot-file.yml](.github/workflows/generate-pot-file.yml)
- [.github/workflows/run-hotfix-translation-sync.yml](.github/workflows/run-hotfix-translation-sync.yml)
- [.github/workflows/sync-hotfix-translations.yml](.github/workflows/sync-hotfix-translations.yml)
- [README.md](README.md)
- [attributions.md](attributions.md)
- [crowdin.yml](crowdin.yml)
- [erpnext/__init__.py](erpnext/__init__.py)
- [erpnext/accounts/doctype/account/chart_of_accounts/chart_of_accounts.py](erpnext/accounts/doctype/account/chart_of_accounts/chart_of_accounts.py)
- [erpnext/accounts/doctype/account/chart_of_accounts/verified/au_standard_chart_of_accounts.json](erpnext/accounts/doctype/account/chart_of_accounts/verified/au_standard_chart_of_accounts.json)
- [erpnext/accounts/doctype/sales_taxes_and_charges_template/sales_taxes_and_charges_template.py](erpnext/accounts/doctype/sales_taxes_and_charges_template/sales_taxes_and_charges_template.py)
- [erpnext/accounts/workspace/accounting/accounting.json](erpnext/accounts/workspace/accounting/accounting.json)
- [erpnext/assets/workspace/assets/assets.json](erpnext/assets/workspace/assets/assets.json)
- [erpnext/buying/workspace/buying/buying.json](erpnext/buying/workspace/buying/buying.json)
- [erpnext/change_log/v6/v6_13_1.md](erpnext/change_log/v6/v6_13_1.md)
- [erpnext/change_log/v6/v6_2_0.md](erpnext/change_log/v6/v6_2_0.md)
- [erpnext/controllers/status_updater.py](erpnext/controllers/status_updater.py)
- [erpnext/crm/workspace/crm/crm.json](erpnext/crm/workspace/crm/crm.json)
- [erpnext/desktop_icon/erpnext_settings.json](erpnext/desktop_icon/erpnext_settings.json)
- [erpnext/hooks.py](erpnext/hooks.py)
- [erpnext/manufacturing/workspace/manufacturing/manufacturing.json](erpnext/manufacturing/workspace/manufacturing/manufacturing.json)
- [erpnext/patches.txt](erpnext/patches.txt)
- [erpnext/patches/v16_0/apply_selling_settings_section_toggles.py](erpnext/patches/v16_0/apply_selling_settings_section_toggles.py)
- [erpnext/projects/workspace/projects/projects.json](erpnext/projects/workspace/projects/projects.json)
- [erpnext/public/desktop_icons/erpnext_settings.svg](erpnext/public/desktop_icons/erpnext_settings.svg)
- [erpnext/public/images/pos.svg](erpnext/public/images/pos.svg)
- [erpnext/public/js/setup_wizard.js](erpnext/public/js/setup_wizard.js)
- [erpnext/quality_management/workspace/quality/quality.json](erpnext/quality_management/workspace/quality/quality.json)
- [erpnext/regional/australia/setup.py](erpnext/regional/australia/setup.py)
- [erpnext/regional/turkey/__init__.py](erpnext/regional/turkey/__init__.py)
- [erpnext/selling/workspace/selling/selling.json](erpnext/selling/workspace/selling/selling.json)
- [erpnext/setup/doctype/currency_exchange/currency_exchange.json](erpnext/setup/doctype/currency_exchange/currency_exchange.json)
- [erpnext/setup/doctype/currency_exchange/currency_exchange.py](erpnext/setup/doctype/currency_exchange/currency_exchange.py)
- [erpnext/setup/doctype/currency_exchange/test_currency_exchange.py](erpnext/setup/doctype/currency_exchange/test_currency_exchange.py)
- [erpnext/setup/doctype/currency_exchange/test_records.json](erpnext/setup/doctype/currency_exchange/test_records.json)
- [erpnext/setup/install.py](erpnext/setup/install.py)
- [erpnext/setup/setup_wizard/data/country_wise_tax.json](erpnext/setup/setup_wizard/data/country_wise_tax.json)
- [erpnext/setup/setup_wizard/operations/defaults_setup.py](erpnext/setup/setup_wizard/operations/defaults_setup.py)
- [erpnext/setup/setup_wizard/operations/install_fixtures.py](erpnext/setup/setup_wizard/operations/install_fixtures.py)
- [erpnext/setup/setup_wizard/operations/taxes_setup.py](erpnext/setup/setup_wizard/operations/taxes_setup.py)
- [erpnext/setup/setup_wizard/setup_wizard.py](erpnext/setup/setup_wizard/setup_wizard.py)
- [erpnext/setup/utils.py](erpnext/setup/utils.py)
- [erpnext/setup/workspace/erpnext_settings/erpnext_settings.json](erpnext/setup/workspace/erpnext_settings/erpnext_settings.json)
- [erpnext/setup/workspace/home/home.json](erpnext/setup/workspace/home/home.json)
- [erpnext/stock/workspace/stock/stock.json](erpnext/stock/workspace/stock/stock.json)
- [erpnext/support/workspace/support/support.json](erpnext/support/workspace/support/support.json)
- [erpnext/templates/includes/announcement/announcement_row.html](erpnext/templates/includes/announcement/announcement_row.html)
- [erpnext/templates/includes/projects/project_search_box.html](erpnext/templates/includes/projects/project_search_box.html)
- [erpnext/tests/test_init.py](erpnext/tests/test_init.py)
- [erpnext/workspace_sidebar/erpnext_settings.json](erpnext/workspace_sidebar/erpnext_settings.json)
- [erpnext/www/banking.py](erpnext/www/banking.py)
- [erpnext/www/test_banking.py](erpnext/www/test_banking.py)
- [license.txt](license.txt)

</details>



## Purpose and Scope

This document provides a high-level introduction to ERPNext, an open-source Enterprise Resource Planning (ERP) system built on the Frappe Framework. It describes the system's layered architecture, core transaction processing mechanisms, document lifecycle, and how major functional modules interact.

This overview focuses on the architectural patterns and core abstractions that underpin the entire system. For detailed information on specific subsystems:
- System architecture and layers: see [System Architecture](#1.1)
- Functional modules: see [Key Components and Modules](#1.2)
- Document states and flow: see [Document Lifecycle and Data Flow](#1.3)

Sources: `[erpnext/hooks.py:1-10]()`, `[erpnext/__init__.py:1-10]()`

## What is ERPNext?

ERPNext is a comprehensive, open-source ERP system designed to manage all aspects of business operations, including accounting, inventory, manufacturing, and HR `[README.md:29-43]()`. The application metadata and configuration are defined in `[erpnext/hooks.py:1-11]()`:

```python
app_name = "erpnext"
app_title = "ERPNext"
app_description = """ERP made simple"""
```

ERPNext is built on the Frappe Framework, which provides the underlying infrastructure for document management, database abstraction, web server, and REST API `[README.md:54-59]()`. ERPNext extends this framework with business-specific functionality organized into functional modules.

Sources: `[erpnext/hooks.py:1-11]()`, `[erpnext/__init__.py:1-10]()`, `[README.md:29-59]()`

## System Architecture Overview

ERPNext follows a layered architecture where each layer provides specific functionality and depends on the layers below it. This architecture is bridged to code entities through controllers and ledger systems.

### Natural Language to Code Entity Mapping (System to Code)

The following diagram maps high-level system concepts to their specific implementations in the codebase, bridging from the natural language of users and administrators to concrete code entities.

```mermaid
flowchart TB
    subgraph "UI Layer"
        WebDesk["WebDeskUI<br/>(`erpnext.bundle.js`)"]
        Portal["PortalInterface<br/>(`standard_portal_menu_items`)"]
        TreeViews["TreeViews<br/>(`account_tree.js`)"]
    end
    
    subgraph "Business Logic Layer"
        Controllers["TransactionControllers<br/>(`AccountsController`, `SellingController`, `BuyingController`, `StockController`)"]
        StatusUpdater["StatusUpdater<br/>(`status_updater.py`)"]
        RegionalLogic["RegionalOverrides<br/>(`allow_regional`)"]
    end
    
    subgraph "Data and Persistence Layer"
        DocTypes["DocTypeSystem<br/>(`frappe.get_doc()`)"]
        LedgerSystems["LedgerEntries<br/>(`GL Entry`, `Stock Ledger Entry`)"]
        Settings["SettingsDocTypes<br/>(`Accounts Settings`, `Stock Settings`)"]
    end
    
    subgraph "Infrastructure Layer"
        FrappeCore["FrappeFrameworkCore"]
        Database["Database<br/>(MariaDB/PostgreSQL)"]
    end
    
    WebDesk --> Controllers
    Portal --> Controllers
    Controllers --> StatusUpdater
    Controllers --> RegionalLogic
    RegionalLogic --> DocTypes
    StatusUpdater --> LedgerSystems
    DocTypes --> LedgerSystems
    Settings --> DocTypes
    FrappeCore --> Database
    LedgerSystems --> FrappeCore
```

Sources: `[erpnext/hooks.py:25]()`, `[erpnext/hooks.py:231]()`, `[erpnext/controllers/status_updater.py:21-178]()`, `[erpnext/__init__.py:133-152]()`, `[erpnext/accounts/doctype/account/account_tree.js:3-7]()`

For a detailed description of the architecture layers, see [System Architecture](#1.1).

## Key Components and Modules

ERPNext organizes functionality into modular apps and DocTypes targeting specific business domains. Each module typically has a corresponding "Settings" DocType to configure its behavior and permissions.

| Module       | Settings DocType      | Representative Controllers / Entities                      |
|--------------|----------------------|-----------------------------------------------------------|
| **Accounts** | `Accounts Settings`   | `AccountsController`, `GL Entry`, `Payment Ledger Entry` |
| **Stock**    | `Stock Settings`      | `StockController`, `Stock Ledger Entry`, `Bin`            |
| **Selling**  | `Selling Settings`    | `SellingController`, `Quotation`, `Sales Order`            |
| **Buying**   | `Buying Settings`     | `BuyingController`, `Purchase Order`                        |
| **Setup**    | `Global Defaults`     | `Company`, `Fiscal Year`, `Currency`                        |

System defaults for these modules are initialized during installation by the `set_single_defaults` function in `erpnext.setup.install` `[erpnext/setup/install.py:53-73]()`.

For more comprehensive details, see [Key Components and Modules](#1.2).

Sources: `[erpnext/setup/install.py:53-73]()`

## Document Lifecycle and Data Flow

ERPNext enforces a consistent lifecycle across transactional documents, controlled mainly via the `docstatus` field with specific integer values representing the document state.

### Document Lifecycle State Machine

Documents transition through the following states:

- **Draft (`docstatus=0`):** Document is being created/edited but not yet finalized.
- **Submitted (`docstatus=1`):** Document is finalized, considered active and valid.
- **Cancelled (`docstatus=2`):** Document is voided or invalidated.

The `StatusUpdater` class in `erpnext.controllers.status_updater` and the `status_map` dictionary implement rules for updating document statuses based on contextual conditions like delivery or billing percentages.

```mermaid
flowchart LR
    subgraph "Document States"
        Draft["DraftDocStatus0"]
        Submitted["SubmittedDocStatus1"]
        Cancelled["CancelledDocStatus2"]
    end

    subgraph "State Transitions and Validation"
        Validate["validate()"]
        Submit["on_submit()"]
        Cancel["on_cancel()"]
        StatusUpdate["StatusUpdater<br/>(`update_prevdoc_status`)"]
    end

    Draft -->|Save| Validate
    Validate --> Draft
    Draft -->|Submit| Submit
    Submit --> Submitted
    Submitted -->|Cancel| Cancel
    Cancel --> Cancelled
    
    Submit --> StatusUpdate
    Cancel --> StatusUpdate
    StatusUpdate -.-> Draft
```

Sources: `[erpnext/controllers/status_updater.py:21-178]()`, `[erpnext/controllers/status_updater.py:189-190]()`

**Key lifecycle methods:**
- `validate()`: Ensures business rules are met before actions.
- `on_submit()`: Processes necessary ledger entries and state updates when submitting.
- `on_cancel()`: Reverses ledger entries and updates related document statuses.
- `StatusUpdater`: Framework class to update related status indicators and percentages based on transactions.

Status transitions for specific DocTypes like Sales Order, Purchase Order, Delivery Note, etc., are finely controlled using the `status_map` logic, which handles complex business conditions such as partial delivery or billing `[erpnext/controllers/status_updater.py:21-178]()`.

For further details, see [Document Lifecycle and Data Flow](#1.3).

## System Setup and Initialization

ERPNext environment initialization is triggered by hooks configured in `erpnext/hooks.py`, specifically the `after_install` hook which calls `erpnext.setup.install.after_install()` `[erpnext/hooks.py:66-70]()`. This setup process:

- Creates default roles including Shop Floor roles.
- Sets up default module settings and custom fields.
- Installs necessary print formats and default success actions.
- Configures session defaults related to company context.

The system patches listed in `erpnext/patches.txt` track incremental database schema and data changes required for smooth upgrades and migrations `[erpnext/patches.txt:1-60]()`.

Sources: `[erpnext/setup/install.py:20-42]()`, `[erpnext/hooks.py:63-70]()`, `[erpnext/patches.txt:1-60]()`

## Regional and Localization Support

ERPNext supports international and regional variations through a `regional_overrides` mechanism. Functions decorated with `@erpnext.allow_regional` can be dynamically replaced based on the company or country settings, enabling features like localized tax rules, invoice formats, and compliance behavior.

This mechanism is configured via hooks and dynamically picks the appropriate override for a region from the `hooks.py` configuration `[erpnext/__init__.py:133-152]()`, ensuring that core logic remains clean and extensible.

Sources: `[erpnext/__init__.py:133-152]()`, `[erpnext/hooks.py:50-60]()`

---

This overview introduces key concepts and subsystems of ERPNext, preparing you to delve into specific technical areas covered in the child pages for architecture, modules, and document flow.

# End of Overview

---

