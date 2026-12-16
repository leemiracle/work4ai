<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 2 Core Framework Concepts · fetched 2026-11-17 -->

# Core Framework Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [app/Providers/Filament/AdminPanelProvider.php](app/Providers/Filament/AdminPanelProvider.php)
- [plugins/webkul/inventories/src/Models/Concerns/ChecksCrossCompanyTransfer.php](plugins/webkul/inventories/src/Models/Concerns/ChecksCrossCompanyTransfer.php)
- [plugins/webkul/support/resources/css/index.css](plugins/webkul/support/resources/css/index.css)
- [plugins/webkul/support/resources/css/repeater.css](plugins/webkul/support/resources/css/repeater.css)
- [plugins/webkul/support/resources/dist/support.css](plugins/webkul/support/resources/dist/support.css)
- [plugins/webkul/support/resources/lang/ar/support.php](plugins/webkul/support/resources/lang/ar/support.php)
- [plugins/webkul/support/resources/lang/en/support.php](plugins/webkul/support/resources/lang/en/support.php)
- [plugins/webkul/support/resources/lang/es/support.php](plugins/webkul/support/resources/lang/es/support.php)
- [plugins/webkul/support/resources/lang/fr/support.php](plugins/webkul/support/resources/lang/fr/support.php)
- [plugins/webkul/support/resources/lang/pt_BR/support.php](plugins/webkul/support/resources/lang/pt_BR/support.php)
- [plugins/webkul/support/resources/views/components/column-manager.blade.php](plugins/webkul/support/resources/views/components/column-manager.blade.php)
- [plugins/webkul/support/resources/views/filament/forms/components/repeater/table.blade.php](plugins/webkul/support/resources/views/filament/forms/components/repeater/table.blade.php)
- [plugins/webkul/support/resources/views/filament/infolists/components/repeatable-entry/table.blade.php](plugins/webkul/support/resources/views/filament/infolists/components/repeatable-entry/table.blade.php)
- [plugins/webkul/support/resources/views/quick-navigation.blade.php](plugins/webkul/support/resources/views/quick-navigation.blade.php)
- [plugins/webkul/support/src/Exceptions/CrossCompanyException.php](plugins/webkul/support/src/Exceptions/CrossCompanyException.php)
- [plugins/webkul/support/src/Filament/Concerns/HandlesCrossCompanyException.php](plugins/webkul/support/src/Filament/Concerns/HandlesCrossCompanyException.php)
- [plugins/webkul/support/src/Filament/Forms/Components/Repeater.php](plugins/webkul/support/src/Filament/Forms/Components/Repeater.php)
- [plugins/webkul/support/src/Filament/Forms/Components/Repeater/TableColumn.php](plugins/webkul/support/src/Filament/Forms/Components/Repeater/TableColumn.php)
- [plugins/webkul/support/src/Filament/Infolists/Components/RepeatableEntry.php](plugins/webkul/support/src/Filament/Infolists/Components/RepeatableEntry.php)
- [plugins/webkul/support/src/Filament/Infolists/Components/Repeater/TableColumn.php](plugins/webkul/support/src/Filament/Infolists/Components/Repeater/TableColumn.php)
- [plugins/webkul/support/src/Support/CompanyConsistencyGuard.php](plugins/webkul/support/src/Support/CompanyConsistencyGuard.php)
- [plugins/webkul/support/src/SupportServiceProvider.php](plugins/webkul/support/src/SupportServiceProvider.php)
- [plugins/webkul/support/src/Traits/BelongsToCompany.php](plugins/webkul/support/src/Traits/BelongsToCompany.php)
- [plugins/webkul/support/src/Traits/ChecksCompanyConsistency.php](plugins/webkul/support/src/Traits/ChecksCompanyConsistency.php)
- [plugins/webkul/support/src/Traits/HasFilamentDefaults.php](plugins/webkul/support/src/Traits/HasFilamentDefaults.php)
- [plugins/webkul/support/src/Traits/PDFHandler.php](plugins/webkul/support/src/Traits/PDFHandler.php)
- [plugins/webkul/support/src/helpers.php](plugins/webkul/support/src/helpers.php)
- [plugins/webkul/support/tests/Feature/Workflows/CompanyWriteIsolationTest.php](plugins/webkul/support/tests/Feature/Workflows/CompanyWriteIsolationTest.php)
- [public/css/support/support.css](public/css/support/support.css)
- [resources/css/filament/admin/theme.css](resources/css/filament/admin/theme.css)
- [vite.config.js](vite.config.js)

</details>



## Purpose and Scope

This document covers the fundamental patterns and architectural components used throughout the AureusERP system. It serves as a high-level parent guide to the core framework subsystems, linking to specialized child pages for deep technical implementations. These concepts govern how data is modeled, rendered, secured, localized, and tracked across all business modules.

For detailed technical specifications, refer to the child pages:
- [Filament Resource Pattern](#2.1) — CRUD interfaces, schemas, tables, and resource actions.
- [UI Components and Tables](#2.2) — Custom repeaters, repeatable entries, column managers, and theming.
- [Permissions and Access Control](#2.3) — Filament Shield integration, policies, and API security.
- [Multi-Company, Localization and Branding](#2.4) — Company contexts, consistency guards, helpers, and localization.
- [Chatter, Activities and Calendars](#2.5) — Activity logging, messaging subsystems, and scheduling models.

Sources:
- [app/Providers/Filament/AdminPanelProvider.php:32-120]()
- [plugins/webkul/support/src/SupportServiceProvider.php:32-92]()

## Core Framework Architecture Overview

AureusERP is structured around a modular plugin architecture anchored by the Filament admin panel provider (`AdminPanelProvider`) and the core support provider (`SupportServiceProvider`). These providers register global UI defaults, middleware, database components, and authorization gates.

```mermaid
graph TB
    subgraph "Core Framework Architecture"
        AdminPanel["AdminPanelProvider<br/>app/Providers/Filament/AdminPanelProvider.php"]
        SupportProv["SupportServiceProvider<br/>plugins/webkul/support/src/SupportServiceProvider.php"]
        Helpers["Global Helpers<br/>plugins/webkul/support/src/helpers.php"]
    end

    subgraph "Framework Subsystems"
        Res["Filament Resources"]
        UI["UI Components & Tables"]
        Sec["Permissions & Access Control"]
        Tenant["Multi-Company & Localization"]
        Chatter["Chatter & Activities"]
    end

    AdminPanel --> Res
    SupportProv --> UI
    SupportProv --> Sec
    SupportProv --> Tenant
    SupportProv --> Chatter
    Helpers --> Tenant

    style AdminPanel fill:#fff
    style SupportProv fill:#fff
    style Helpers fill:#fff
    style Res fill:#fff
    style UI fill:#fff
    style Sec fill:#fff
    style Tenant fill:#fff
    style Chatter fill:#fff
```

Sources:
- [app/Providers/Filament/AdminPanelProvider.php:32-120]()
- [plugins/webkul/support/src/SupportServiceProvider.php:32-92]()
- [plugins/webkul/support/src/helpers.php:1-132]()

---

## 2.1 Filament Resource Pattern

AureusERP leverages Filament's resource architecture to define complete administrative interfaces for business entities. Each resource class orchestrates Form Schemas, Tables, Infolists, Pages, and Actions, providing a consistent CRUD experience across domain modules such as sales, inventory, and accounting.

For comprehensive details on resource construction, common patterns across `QuotationResource`, `InvoiceResource`, `ProductResource`, and `OperationResource`, see [Filament Resource Pattern](#2.1).

Sources:
- [app/Providers/Filament/AdminPanelProvider.php:34-59]()

---

## 2.2 UI Components and Tables

To support enterprise data entry (such as order lines and invoice items), the framework extends Filament's base form and infolist components with a custom table view (`Webkul\Support\Filament\Forms\Components\Repeater` and `Webkul\Support\Filament\Infolists\Components\RepeatableEntry`). These components integrate session-backed column managers, resizable columns, compact CSS themes, and saved preset views.

For complete documentation on custom table views, column management, and styling, see [UI Components and Tables](#2.2).

Sources:
- [plugins/webkul/support/src/Filament/Forms/Components/Repeater.php:13-38]()
- [plugins/webkul/support/src/Filament/Infolists/Components/RepeatableEntry.php:13-34]()
- [plugins/webkul/support/src/Traits/HasFilamentDefaults.php:18-31]()

---

## 2.3 Permissions and Access Control

Security and access control are managed via Filament Shield integration, Spatie permissions, and dynamic model policies. The system enforces company-scoped data isolation and bypass rules for super administrators, complemented by Sanctum token authentication for REST API endpoints.

For detailed information on role configuration, permission naming, and scoping policies, see [Permissions and Access Control](#2.3).

Sources:
- [app/Providers/Filament/AdminPanelProvider.php:77-94]()
- [plugins/webkul/support/src/SupportServiceProvider.php:96-106]()

---

## 2.4 Multi-Company, Localization and Branding

Multi-company support relies on `CompanyContext`, the `BelongsToCompany` trait, and `CompanyConsistencyGuard` to prevent cross-company data contamination. Localization is handled via the `SetLocale` middleware, Arabic/RTL text helpers, translation files, and global utility functions like `money()` and `default_currency_code()`.

For in-depth coverage of multi-tenancy guards, localization middleware, branding settings, and financial formatting helpers, see [Multi-Company, Localization and Branding](#2.4).

Sources:
- [plugins/webkul/support/src/SupportServiceProvider.php:109-126]()
- [plugins/webkul/support/src/helpers.php:24-179]()

---

## 2.5 Chatter, Activities and Calendars

Collaboration across business objects is driven by the chatter messaging and activity log subsystem (`HasChatter`, `ChatterPanel`), which manages activity types, plan templates, and automated notifications. Additionally, shared calendar and working-time models handle scheduling and time-off allocations.

For full details on activity logging, chatter traits, and calendar models, see [Chatter, Activities and Calendars](#2.5).

Sources:
- [plugins/webkul/support/src/SupportServiceProvider.php:58-61]()

---

