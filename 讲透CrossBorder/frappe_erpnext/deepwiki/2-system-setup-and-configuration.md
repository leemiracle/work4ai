<!-- source: DeepWiki mcp.deepwiki.com · repo frappe/erpnext · page 2 System Setup and Configuration · fetched 2026-11-17 -->

# System Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [erpnext/__init__.py](erpnext/__init__.py)
- [erpnext/accounts/doctype/account/chart_of_accounts/chart_of_accounts.py](erpnext/accounts/doctype/account/chart_of_accounts/chart_of_accounts.py)
- [erpnext/accounts/doctype/account/chart_of_accounts/verified/au_standard_chart_of_accounts.json](erpnext/accounts/doctype/account/chart_of_accounts/verified/au_standard_chart_of_accounts.json)
- [erpnext/accounts/doctype/sales_taxes_and_charges_template/sales_taxes_and_charges_template.py](erpnext/accounts/doctype/sales_taxes_and_charges_template/sales_taxes_and_charges_template.py)
- [erpnext/controllers/status_updater.py](erpnext/controllers/status_updater.py)
- [erpnext/hooks.py](erpnext/hooks.py)
- [erpnext/patches.txt](erpnext/patches.txt)
- [erpnext/patches/v16_0/apply_selling_settings_section_toggles.py](erpnext/patches/v16_0/apply_selling_settings_section_toggles.py)
- [erpnext/patches/v16_0/depends_on_inv_dimensions.py](erpnext/patches/v16_0/depends_on_inv_dimensions.py)
- [erpnext/public/js/setup_wizard.js](erpnext/public/js/setup_wizard.js)
- [erpnext/public/js/utils/demo.js](erpnext/public/js/utils/demo.js)
- [erpnext/regional/australia/setup.py](erpnext/regional/australia/setup.py)
- [erpnext/regional/turkey/__init__.py](erpnext/regional/turkey/__init__.py)
- [erpnext/setup/demo.py](erpnext/setup/demo.py)
- [erpnext/setup/doctype/company/company.js](erpnext/setup/doctype/company/company.js)
- [erpnext/setup/doctype/company/company.json](erpnext/setup/doctype/company/company.json)
- [erpnext/setup/doctype/company/company.py](erpnext/setup/doctype/company/company.py)
- [erpnext/setup/doctype/company/test_company.py](erpnext/setup/doctype/company/test_company.py)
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
- [erpnext/stock/doctype/inventory_dimension/inventory_dimension.js](erpnext/stock/doctype/inventory_dimension/inventory_dimension.js)
- [erpnext/stock/doctype/inventory_dimension/inventory_dimension.json](erpnext/stock/doctype/inventory_dimension/inventory_dimension.json)
- [erpnext/stock/doctype/inventory_dimension/inventory_dimension.py](erpnext/stock/doctype/inventory_dimension/inventory_dimension.py)
- [erpnext/stock/doctype/inventory_dimension/test_inventory_dimension.py](erpnext/stock/doctype/inventory_dimension/test_inventory_dimension.py)
- [erpnext/stock/doctype/stock_ledger_entry/test_stock_ledger_entry.py](erpnext/stock/doctype/stock_ledger_entry/test_stock_ledger_entry.py)
- [erpnext/tests/test_init.py](erpnext/tests/test_init.py)
- [erpnext/tests/utils.py](erpnext/tests/utils.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the key aspects involved in initial ERPNext system setup, company configuration, and ongoing system administration. It introduces the setup wizard workflow, company DocType and hierarchy, chart of accounts and tax template configuration, the patch system for database migrations, and the extensibility mechanisms via hooks.

As a PARENT page, this section covers high-level architecture and workflows. Detailed technical information is delegated to the following child pages:
- [Installation and Setup Wizard](#2.1) — Document the setup wizard flow, initial fixture installation, and first-time configuration
- [Company Configuration](#2.2) — Explain Company DocType structure, multi-company support, nested set hierarchy, and company-specific defaults
- [Chart of Accounts and Tax Setup](#2.3) — Detail chart of accounts creation from templates, tax template configuration, and country-wise tax data
- [System Patches and Upgrades](#2.4) — Describe the patch system for version migrations, pre/post model sync patches, and data transformation, plus Transaction Deletion Record tooling
- [Hooks and Extensions](#2.5) — Explain the hooks.py system for customization, doc_events, scheduler_events, and regional_overrides

---

## Installation and Setup Wizard

ERPNext includes a guided setup wizard that runs during initial installation to bootstrap the system and create core organizational data. This wizard progresses through several stages orchestrated by `get_setup_stages()` in [erpnext/setup/setup_wizard/setup_wizard.py:12-48](), performing initialization tasks critical to readying the system.

### Setup Wizard Flow

```mermaid
graph TD
    Start["Setup Wizard Entry"] --> GetStages["erpnext.setup.setup_wizard.setup_wizard.get_setup_stages()"]
    GetStages --> Fixtures["Stage 1: Installing Presets<br/>stage_fixtures()"]
    Fixtures --> Company["Stage 2: Setting up Company<br/>setup_company()"]
    Company --> Defaults["Stage 3: Setting Defaults<br/>setup_defaults()"]
    Defaults --> Capture["Stage 4: Personalizing Setup<br/>capture_user_persona()"]
    Capture --> Finish["Setup Complete"]
```
Sources: [erpnext/setup/setup_wizard/setup_wizard.py:12-48]()

### Fixture Installation and Post-Installation

The installation includes preset master records constructed via [erpnext/setup/setup_wizard/operations/install_fixtures.py:27-150]() (e.g., item groups, territories, stock entry types). Once complete, `after_install()` in [erpnext/setup/install.py:28-54]() runs to finalize setup by creating roles, setting single defaults, and establishing print format custom fields.

```mermaid
graph LR
    AfterInstall["erpnext.setup.install.after_install()"] --> CreateRoles["Create Shop Floor Roles & Administrator Perms"]
    AfterInstall --> SetSingleDefaults["Set Single Defaults & Currency Exchange"]
    AfterInstall --> CreateCustomFields["Create Custom Fields & Incoterms"]
```
Sources: [erpnext/setup/install.py:28-54](), [erpnext/setup/setup_wizard/operations/install_fixtures.py:27-150]()

---

## Company Configuration

The `Company` DocType is the foundational definition of an organizational entity within ERPNext, driving accounting defaults, warehouse assignment, and transaction segregation.

### Company Structure and Hierarchy

ERPNext defines `Company` as a subclass of `NestedSet` [erpnext/setup/doctype/company/company.py:36-153]() to support multi-company hierarchies, parent-child relationships, and inherited tree structures.

```mermaid
classDiagram
    class NestedSet {
        +Int lft
        +Int rgt
        +rebuild_tree()
    }
    class Company {
        +String company_name
        +String abbr
        +Link country
        +Link default_currency
        +Link parent_company
        +Boolean is_group
        +Boolean enable_perpetual_inventory
        +validate()
        +check_if_transactions_exist()
    }
    NestedSet <|-- Company
```
Sources: [erpnext/setup/doctype/company/company.py:36-153]()

### Company Validation and Utilities

Company documents perform comprehensive validations on save via `validate()` [erpnext/setup/doctype/company/company.py:176-190](), checking abbreviation formats, default accounts, currency alignment, and perpetual inventory settings. Global utility functions such as `get_default_company()` [erpnext/__init__.py:11-24]() and `get_company_currency()` [erpnext/__init__.py:46-54]() provide consistent context resolution.

Sources: [erpnext/setup/doctype/company/company.py:176-190](), [erpnext/__init__.py:11-54]()

---

## Chart of Accounts and Tax Setup

When configuring a company, ERPNext initializes a chart of accounts (CoA) from templates or an existing company tree. The CoA is structured as a hierarchical tree of accounts managed under the `Account` DocType. 

Tax configuration is handled by applying templates for sales taxes, purchase taxes, and item tax templates during setup via `setup_taxes_and_charges` [erpnext/setup/doctype/company/company.py:32]() and country-specific tax fixtures.

Sources: [erpnext/setup/doctype/company/company.py:28-34]()

---

## System Patches and Upgrades

ERPNext employs a patch-based migration system defined in `patches.txt` to handle schema updates, version migrations, and data transformations.

### Patch Sequence Structure

```text
[pre_model_sync]
erpnext.patches.v12_0.update_is_cancelled_field
erpnext.patches.v11_0.rename_production_order_to_work_order
execute:frappe.reload_doc("accounts", "doctype", "POS Payment Method")
...
```
Sources: [erpnext/patches.txt:1-124]()

Pre-model sync patches execute before database schema synchronization, while standard python patches and execute commands handle incremental upgrades.

---

## Hooks and Extensions

The `hooks.py` file configures integration points, event hooks (`doc_events`, `scheduler_events`), setup wizard requirements, and regional overrides.

### Regional Overrides and Extensibility

```mermaid
graph TD
    Call["erpnext.allow_regional decorated function"] --> GetRegion["erpnext.get_region()"]
    GetRegion --> CheckOverrides["frappe.get_hooks('regional_overrides')"]
    CheckOverrides --> ExecuteOverride["Execute country-specific implementation"]
```
Sources: [erpnext/__init__.py:134-153](), [erpnext/hooks.py:1-150]()

The `@erpnext.allow_regional` decorator [erpnext/__init__.py:134-153]() intercepts core function calls and delegates to regional overrides registered in `hooks.py`, enabling localized compliance without modifying core controllers.

Sources: [erpnext/__init__.py:134-153](), [erpnext/hooks.py:1-150]()

---

For detailed technical information, please refer to the respective child pages:

- [Installation and Setup Wizard](#2.1)
- [Company Configuration](#2.2)
- [Chart of Accounts and Tax Setup](#2.3)
- [System Patches and Upgrades](#2.4)
- [Hooks and Extensions](#2.5)

---

